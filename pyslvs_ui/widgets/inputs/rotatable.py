# -*- coding: utf-8 -*-

"""A QGraphics widget to rotate the QDial widget."""

__author__ = "Yuan Chang"
__copyright__ = "Copyright (C) 2016-2022"
__license__ = "AGPL"
__email__ = "pyslvs@gmail.com"

from qtpy.QtCore import Qt, Signal, Slot, QSize, QPointF, QLineF
from qtpy.QtWidgets import QWidget, QDial, QGraphicsView, QGraphicsScene
from qtpy.QtGui import QColor, QPainter, QPaintEvent, QPen
from pyslvs_ui.graphics import UI


class _FlatDial(QDial):
    """A flat dial that shows the angle like a protractor."""

    def paintEvent(self, event: QPaintEvent) -> None:
        """Draw the dial. This widget is turned 90 degrees by the view."""
        enabled = self.isEnabled()
        center = QPointF(self.width() / 2, self.height() / 2)
        r = min(self.width(), self.height()) / 2 - 12
        part = ((self.value() - self.minimum())
                / ((self.maximum() - self.minimum()) or 1))
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.fillRect(self.rect(), QColor(UI['panel']))
        painter.setPen(QPen(QColor(UI['edge']), 1.5))
        painter.setBrush(QColor(UI['field']))
        painter.drawEllipse(center, r, r)
        for i in range(12):
            line = QLineF.fromPolar(r + 8, i * 30).translated(center)
            line.setP1(center + QLineF.fromPolar(r + 4, i * 30).p2())
            painter.drawLine(line)
        color = QColor(UI['accent_line'] if enabled else UI['off'])
        end = center + QLineF.fromPolar(r - 9, part * 360 - 90).p2()
        painter.setPen(QPen(color, 2))
        painter.drawLine(center, end)
        painter.setBrush(color)
        painter.drawEllipse(end, 4.5, 4.5)
        painter.drawEllipse(center, 2, 2)


class QRotatableView(QGraphicsView):
    """Rotate QDial widget."""
    value_changed = Signal(float)

    def __init__(self, parent: QWidget):
        super(QRotatableView, self).__init__(parent)
        scene = QGraphicsScene(self)
        self.setScene(scene)
        self.dial = _FlatDial()
        self.dial.setMinimumSize(QSize(120, 120))
        self.dial.setSingleStep(100)
        self.dial.setPageStep(100)
        self.dial.setInvertedAppearance(True)
        self.dial.setWrapping(True)
        self.dial.setNotchTarget(0.1)
        self.dial.setNotchesVisible(True)
        self.dial.valueChanged.connect(self.__value_changed)
        self.set_maximum(360)
        graphics_item = scene.addWidget(self.dial)
        graphics_item.setRotation(-90)
        # Make the QGraphicsView invisible
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setFixedHeight(self.dial.height())
        self.setFixedWidth(self.dial.width())
        self.setStyleSheet("border: 0px;")

    @Slot(int)
    def __value_changed(self, value: int) -> None:
        """Value changed signal."""
        self.value_changed.emit(value / 100)

    def value(self) -> float:
        """Get value method."""
        return self.dial.value() / 100

    @Slot(float)
    def set_value(self, value: float) -> None:
        """Set value method."""
        self.dial.setValue(int(value % 360 * 100))

    def minimum(self) -> float:
        """Set maximum method."""
        return self.dial.minimum() / 100

    @Slot(float)
    def set_minimum(self, value: float) -> None:
        """Set minimum."""
        self.dial.setMinimum(int(value * 100))

    def maximum(self) -> float:
        """Set maximum method."""
        return self.dial.maximum() / 100

    @Slot(float)
    def set_maximum(self, value: float) -> None:
        """Set minimum."""
        self.dial.setMaximum(int(value * 100))

    def setEnabled(self, enabled: bool) -> None:
        """Set enabled."""
        super(QRotatableView, self).setEnabled(enabled)
        self.dial.setEnabled(enabled)
