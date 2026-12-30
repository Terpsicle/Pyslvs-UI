# -*- coding: utf-8 -*-

"""Chart dialog of Pyslvs.

This part is using PyQtChart module.
"""

__author__ = "Yuan Chang"
__copyright__ = "Copyright (C) 2016-2022"
__license__ = "AGPL"
__email__ = "pyslvs@gmail.com"

from typing import Sequence, List
from qtpy.QtCore import Qt
from qtpy.QtWidgets import QWidget, QVBoxLayout, QDialog
from cycler import cycler
from matplotlib import rcParams
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.backends.backend_qt5agg import (
    FigureCanvasQTAgg,
    NavigationToolbar2QT,
)
from .theme import UI

_CHART_STYLE = {
    'figure.facecolor': UI['panel'],
    'axes.facecolor': UI['field'],
    'axes.edgecolor': UI['edge'],
    'axes.labelcolor': UI['text'],
    'axes.titlecolor': UI['text'],
    'axes.grid': True,
    'grid.color': UI['line'],
    'xtick.color': UI['dim'],
    'ytick.color': UI['dim'],
    'text.color': UI['text'],
    'legend.facecolor': UI['raised'],
    'legend.edgecolor': UI['edge'],
    'axes.prop_cycle': cycler(color=[
        UI['accent_line'], "#dba84f", "#8fbc93", "#d97b76", "#b79adb",
    ]),
}
rcParams.update(_CHART_STYLE)


class DataChart(QWidget):
    """Chart widget."""
    _ax: List[Axes]

    def __init__(self, parent: QWidget, row: int = 1, col: int = 1,
                 polar: bool = False):
        """Input title and two axises, QChart class has no parent."""
        super(DataChart, self).__init__(parent)
        layout = QVBoxLayout(self)
        figure = Figure(layout='constrained')
        canvas = FigureCanvasQTAgg(figure)
        layout.addWidget(NavigationToolbar2QT(canvas, self))
        layout.addWidget(canvas)
        self._ax = []
        for i in range(1, row * col + 1):
            self._ax.append(figure.add_subplot(row, col, i, polar=polar))

        def set_margin(m: float) -> None:
            # The unit is the font size, and there are 72 points in an inch
            pad = m * rcParams['font.size'] / 72
            figure.get_layout_engine().set(w_pad=pad, h_pad=pad)

        self.set_margin = set_margin

    def ax(self) -> Sequence[Axes]:
        """Return figure."""
        return self._ax


class DataChartDialog(QDialog):
    """Dialog container."""

    def __init__(self, parent: QWidget, title: str, row: int = 1, col: int = 1,
                 polar: bool = False):
        super(DataChartDialog, self).__init__(parent)
        self.setWindowFlags(self.windowFlags() | Qt.WindowMaximizeButtonHint
                            & ~Qt.WindowContextHelpButtonHint)
        self.setWindowTitle(title)
        self.setModal(True)
        layout = QVBoxLayout(self)
        self._chart = DataChart(self, row, col, polar)
        layout.addWidget(self._chart)
        # Leave enough height for every row
        height = self.screen().availableGeometry().height() * 9 // 10
        self.resize(820, min(height, 170 + 190 * row))

    def ax(self) -> Sequence[Axes]:
        """Wrapper method."""
        return self._chart.ax()

    def set_margin(self, m: float) -> None:
        """Wrapper method."""
        self._chart.set_margin(m)
