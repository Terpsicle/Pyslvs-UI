# -*- coding: utf-8 -*-

"""The vector animation dialog."""

from typing import Sequence, Tuple, Mapping
from math import cos, sin, atan2, hypot, degrees
from qtpy.QtCore import Qt, Slot, QTimer
from qtpy.QtWidgets import (
    QWidget, QDialog, QVBoxLayout, QHBoxLayout, QSlider, QPushButton, QLabel,
    QSpacerItem, QSizePolicy, QDoubleSpinBox, QComboBox,
)
from qtpy.QtGui import QColor, QPaintEvent, QPen, QPixmap, QIcon
from numpy import hypot as np_hypot, isclose, isfinite, isnan, ndarray
from pyslvs import VPoint, VLink, VJoint
from pyslvs_ui.graphics import AnimationCanvas, convex_hull
from .motion import get_motion

_Coord = Tuple[float, float]
_Paths = Sequence[Sequence[_Coord]]
_SliderPaths = Mapping[int, Sequence[_Coord]]
_Vecs = Mapping[int, ndarray]


def _longest(*vectors: _Vecs) -> float:
    """The length of the longest vector."""
    longest = 0.
    for vecs in vectors:
        for vec in vecs.values():
            size = np_hypot(vec[:, 0], vec[:, 1])
            size = size[isfinite(size)]
            if len(size):
                longest = max(longest, float(size.max()))
    return longest


class _DynamicCanvas(AnimationCanvas):
    vel: _Vecs
    vel_slider: _Vecs
    acc: _Vecs
    acc_slider: _Vecs

    def __init__(
        self,
        vpoints: Sequence[VPoint],
        vlinks: Sequence[VLink],
        path: _Paths,
        slider_path: _SliderPaths,
        inputs: Sequence[Tuple[int, int]],
        interval: float,
        parent: QWidget
    ):
        super(_DynamicCanvas, self).__init__(parent)
        self.ind = 0
        self.vpoints = vpoints
        self.vlinks = vlinks
        self.path.path = path
        self.path.slider_path = slider_path
        # At one turn per second, other speeds only change the scale
        motion = get_motion(vpoints, inputs, path, slider_path, 60, interval)
        self.vel = motion.vel
        self.vel_slider = motion.vel_slot
        self.acc = motion.acc
        self.acc_slider = motion.acc_slot
        self.exact = motion.exact
        self.turn_time = 1.
        # The arrows are scaled to fit the size of the drawing
        points = [c for p in path for c in p if not isnan(c[0])]
        size = max((max(c[k] for c in points) - min(c[k] for c in points)
                    for k in (0, 1)), default=0.) if points else 0.
        self.vel_zoom = size / 2 / (_longest(self.vel, self.vel_slider) or 1.)
        self.acc_zoom = size / 2 / (_longest(self.acc, self.acc_slider) or 1.)

    @Slot(int)
    def set_index(self, ind: int):
        """Set current index."""
        self.ind = ind
        self.update()

    @Slot(float)
    def set_turn_time(self, seconds: float):
        """Set the time of an input turn."""
        self.turn_time = seconds

    def get_vel(self, ind: int) -> Tuple[float, float]:
        """Get the magnitude and angle from velocity."""
        return self.__polar(self.vel[ind], self.turn_time)

    def get_acc(self, ind: int) -> Tuple[float, float]:
        """Get the magnitude and angle from acceleration."""
        return self.__polar(self.acc[ind], self.turn_time ** 2)

    def __polar(self, vec: ndarray, scale: float) -> Tuple[float, float]:
        if self.ind >= len(vec):
            return float('nan'), float('nan')
        vx, vy = vec[self.ind]
        return hypot(vx, vy) / scale, degrees(atan2(vy, vx))

    def paintEvent(self, event: QPaintEvent) -> None:
        """Drawing function."""
        super(_DynamicCanvas, self).paintEvent(event)
        pen = QPen()
        pen.setWidth(self.link_width)
        skin = self.skin
        pen.setJoinStyle(Qt.RoundJoin)
        self.painter.setBrush(skin.fill(self.monochrome))
        for vlink in self.vlinks:
            if vlink.name == VLink.FRAME or not vlink.points:
                continue
            points = []
            for i in vlink.points:
                vpoint = self.vpoints[i]
                if (vpoint.type == VJoint.R
                        or not vpoint.is_slot_link(vlink.name)):
                    x, y = self.path.path[i][self.ind]
                else:
                    x, y = self.path.slider_path[i][self.ind]
                points.append((x * self.zoom, y * -self.zoom))
            qpoints = convex_hull(points, as_qpoint=True)
            pen.setColor(QColor(skin.ink) if self.monochrome
                         else skin.color(vlink.color))
            self.painter.setPen(pen)
            self.painter.drawPolygon(*qpoints)
        self.painter.setBrush(Qt.NoBrush)
        pen.setWidth(self.path_width)
        for paths, vel, acc in [
            (enumerate(self.path.path), self.vel, self.acc),
            (self.path.slider_path.items(), self.vel_slider, self.acc_slider),
        ]:
            for i, path in paths:
                vpoint = self.vpoints[i]
                if self.monochrome:
                    color = skin.color('gray')
                else:
                    color = skin.color(vpoint.color)
                pen.setColor(color)
                self.painter.setPen(pen)
                self.draw_curve(path)
                x, y = path[self.ind]
                for vec, zoom, color in [
                    (vel[i], self.vel_zoom, QColor(skin.select)),
                    (acc[i], self.acc_zoom, skin.color('red')),
                ]:
                    if self.ind >= len(vec):
                        break
                    vx, vy = vec[self.ind]
                    if isnan(vx) or isnan(vy):
                        break
                    r = hypot(vx, vy) * zoom
                    if isclose(r, 0, atol=1e-6):
                        continue
                    th = atan2(vy, vx)
                    pen.setColor(color)
                    self.painter.setPen(pen)
                    self.draw_arrow(x, y, x + r * cos(th), y + r * sin(th))
                self.draw_point(i, x, y, vpoint.grounded(), vpoint.color)
        self.draw_labels([])
        self.painter.end()


class AnimateDialog(QDialog):

    def __init__(
        self,
        vpoints: Sequence[VPoint],
        vlinks: Sequence[VLink],
        path: _Paths,
        slider_path: _SliderPaths,
        monochrome: bool,
        inputs: Sequence[Tuple[int, int]],
        rpm: float,
        interval: float,
        parent: QWidget
    ):
        super(AnimateDialog, self).__init__(parent)
        self.setWindowTitle("Vector Animation")
        self.setWindowFlags(self.windowFlags() | Qt.WindowMaximizeButtonHint
                            & ~Qt.WindowContextHelpButtonHint)
        self.setMinimumSize(800, 600)
        self.setModal(True)
        main_layout = QVBoxLayout(self)
        self.canvas = _DynamicCanvas(vpoints, vlinks, path, slider_path,
                                     inputs, interval, self)
        self.canvas.set_monochrome_mode(monochrome)
        self.canvas.update_pos.connect(self.__set_pos)
        layout = QHBoxLayout(self)
        pt_option = QComboBox(self)
        pt_option.addItems([f"P{p}" for p in range(len(vpoints))])
        layout.addWidget(pt_option)
        value_label = QLabel(self)

        def show_values(_=None):
            ind = pt_option.currentIndex()
            vel, vel_deg = self.canvas.get_vel(ind)
            acc, acc_deg = self.canvas.get_acc(ind)
            if isnan(vel):
                value_label.setText("No velocity at this position")
                return
            value_label.setText(
                f"Velocity: {vel:.6g} mm/s ({vel_deg:.02f}\u00b0) | "
                f"Acceleration: {acc:.6g} mm/s\u00b2 ({acc_deg:.02f}\u00b0)"
                + ("" if self.canvas.exact else " | Estimated from the path"))

        pt_option.currentIndexChanged.connect(show_values)
        layout.addWidget(value_label)
        self.pos_label = QLabel(self)
        layout.addItem(QSpacerItem(40, 20, QSizePolicy.Expanding,
                                   QSizePolicy.Minimum))
        layout.addWidget(self.pos_label)
        main_layout.addLayout(layout)
        main_layout.addWidget(self.canvas)
        layout = QHBoxLayout(self)
        self.play = QPushButton(QIcon(QPixmap("icons:play.png")), "", self)
        self.play.setCheckable(True)
        self.play.clicked.connect(self.__play)
        layout.addWidget(self.play)
        self.slider = QSlider(Qt.Horizontal, self)
        self.slider.setMaximum(max(len(p) for p in path) - 1)
        self.slider.valueChanged.connect(self.canvas.set_index)
        self.slider.valueChanged.connect(show_values)
        layout.addWidget(self.slider)
        layout.addWidget(QLabel("Time per turn:", self))
        factor = QDoubleSpinBox(self)
        factor.setDecimals(4)
        factor.setSuffix(' s')
        factor.setRange(0.0001, 999999)
        factor.setToolTip("Changes the values. The arrows always fit the drawing.")
        factor.valueChanged.connect(self.canvas.set_turn_time)
        factor.valueChanged.connect(show_values)
        factor.setValue(60 / rpm)
        show_values()
        layout.addWidget(factor)
        main_layout.addLayout(layout)
        self.timer = QTimer()
        self.timer.setInterval(10)
        self.timer.timeout.connect(self.__move_ind)

    @Slot()
    def __move_ind(self):
        """Move indicator."""
        value = self.slider.value() + 1
        self.slider.setValue(value)
        if value > self.slider.maximum():
            self.slider.setValue(0)

    @Slot(float, float)
    def __set_pos(self, x: float, y: float) -> None:
        """Set mouse position."""
        self.pos_label.setText(f"({x:.04f}, {y:.04f})")

    @Slot()
    def __play(self):
        """Start playing."""
        if self.play.isChecked():
            self.timer.start()
        else:
            self.timer.stop()
