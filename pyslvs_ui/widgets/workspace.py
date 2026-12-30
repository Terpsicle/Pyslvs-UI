# -*- coding: utf-8 -*-

"""The frame around the canvas: navigation rail, toolbar and view controls."""

from __future__ import annotations

__author__ = "Yuan Chang"
__copyright__ = "Copyright (C) 2016-2022"
__license__ = "AGPL"
__email__ = "pyslvs@gmail.com"

from typing import TYPE_CHECKING, Sequence, Optional
from qtpy.QtCore import Qt, Slot, QEvent, QObject, QSize
from qtpy.QtWidgets import (
    QAbstractButton, QAction, QButtonGroup, QFrame, QHBoxLayout, QLabel, QLayout,
    QScrollArea, QTabWidget, QToolBar, QToolButton, QVBoxLayout, QWidget,
)
from qtpy.QtGui import QIcon, QPixmap

if TYPE_CHECKING:
    from .main_base import MainWindowBase

_PANEL_WIDTH = 448


class NavigationRail(QFrame):
    """The main pages as upright buttons.

    Clicking the current page hides the panel, to give the space to the canvas.
    """

    def __init__(self, parent: MainWindowBase):
        super(NavigationRail, self).__init__(parent)
        self.setObjectName("rail")
        self.setFixedWidth(89)
        self.panel = parent.main_panel
        self.panel.tabBar().hide()
        self.buttons = QButtonGroup(self)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 6, 1, 6)
        layout.setSpacing(2)
        for i in range(self.panel.count()):
            name = self.panel.tabText(i)
            button = QToolButton(self)
            button.setObjectName(f"rail_{name.lower()}")
            button.setText(name)
            button.setIcon(self.panel.tabIcon(i))
            button.setIconSize(QSize(22, 22))
            button.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
            button.setCheckable(True)
            button.setFixedSize(88, 58)
            tip = f"{name}: click again to hide or show the panel."
            button.setToolTip(tip)
            button.setStatusTip(tip)
            self.buttons.addButton(button, i)
            layout.addWidget(button)
        layout.addStretch()
        self.buttons.button(self.panel.currentIndex()).setChecked(True)
        self.buttons.buttonClicked[int].connect(self.__open_page)
        self.panel.currentChanged.connect(self.__page_changed)

    @Slot(int)
    def __open_page(self, index: int) -> None:
        """Open a page, or switch the panel if it is the current one."""
        if index == self.panel.currentIndex():
            self.panel.setVisible(self.panel.isHidden())
        else:
            self.panel.setCurrentIndex(index)
            self.panel.show()

    @Slot(int)
    def __page_changed(self, index: int) -> None:
        """The page was changed by the other functions."""
        self.buttons.button(index).setChecked(True)


class _Mirror(QObject):
    """Keep a button available together with another one."""

    def __init__(self, source: QAbstractButton, target: QAbstractButton):
        super(_Mirror, self).__init__(target)
        self.source = source
        self.target = target
        source.installEventFilter(self)
        target.setEnabled(source.isEnabled())

    def eventFilter(self, obj: QObject, event: QEvent) -> bool:
        """Copy the state."""
        if event.type() == QEvent.EnabledChange:
            self.target.setEnabled(self.source.isEnabled())
        return False


def _icon(name: str) -> QIcon:
    return QIcon(QPixmap(f"icons:{name}.png"))


def _toolbar(win: MainWindowBase, undo: QAction, redo: QAction) -> None:
    """The most used functions, always visible."""
    bar = QToolBar("Toolbar", win)
    bar.setObjectName("quick_toolbar")
    bar.setMovable(False)
    bar.setIconSize(QSize(18, 18))
    # The toolbar should not be hidden by the default context menu
    bar.setContextMenuPolicy(Qt.PreventContextMenu)
    win.action_save.setIcon(_icon("save_file"))
    win.action_new_fourbar.setIcon(_icon("fourbar"))
    actions: Sequence[Optional[QAction]] = (
        win.action_new_project, win.action_load_file, win.action_save, None,
        undo, redo, None,
        win.action_new_point, win.action_new_link, win.action_new_fourbar,
        None, win.action_example, win.action_screenshot,
    )
    for action in actions:
        if action is None:
            bar.addSeparator()
            continue
        bar.addAction(action)
        name = action.text().replace('&', '').rstrip('.')
        keys = action.shortcut().toString()
        action.setToolTip(f"{name} ({keys})" if keys else name)
    win.addToolBar(bar)


def _view_controls(win: MainWindowBase) -> None:
    """Small view controls under the canvas, with the play button."""
    for button in win.nav_toolbar.findChildren(QAbstractButton):
        button.setIconSize(QSize(18, 18))
    win.nav_toolbar.setFixedHeight(38)
    win.nav_layout.setContentsMargins(8, 3, 8, 3)
    win.nav_layout.setSpacing(2)
    source = win.inputs_widget.variable_play
    play = QToolButton(win.nav_toolbar)
    play.setObjectName("view_play")
    play.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
    play.setIconSize(QSize(16, 16))
    play.setFixedWidth(84)
    play.setStatusTip("Play or pause the motion of the selected input.")
    play.setToolTip(play.statusTip())

    def show_state(playing: bool) -> None:
        play.setText("Pause" if playing else "Play")
        play.setIcon(_icon("pause" if playing else "play"))

    show_state(False)
    play.clicked.connect(source.click)
    source.toggled.connect(show_state)
    _Mirror(source, play)
    index = win.nav_layout.indexOf(win.grid_mode_btn)
    win.nav_layout.insertWidget(index, play)
    win.nav_layout.insertStretch(index + 1)


def _coordinates(win: MainWindowBase) -> None:
    """Show the position of the cursor in the status bar."""
    label = QLabel(win)
    label.setMinimumWidth(170)
    label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)

    @Slot(float, float)
    def show_position(x: float, y: float) -> None:
        label.setText(f"X {x:.2f}   Y {y:.2f} mm")

    show_position(0, 0)
    win.main_canvas.tracking.connect(show_position)
    win.status_bar.addPermanentWidget(label)


def _scroll_pages(panel: QTabWidget) -> None:
    """Scroll the pages instead of asking for a taller window."""
    for i in range(panel.count()):
        page = panel.widget(i)
        content = QWidget()
        content.setObjectName(f"{page.objectName()}_content")
        # This moves the layout, together with its widgets
        content.setLayout(page.layout())
        # The margins of the nested pages add up
        for inner in content.findChildren(QLayout):
            m = inner.contentsMargins()
            inner.setContentsMargins(min(m.left(), 5), min(m.top(), 6),
                                     min(m.right(), 5), min(m.bottom(), 6))
        area = QScrollArea(panel)
        area.setObjectName(f"{page.objectName()}_area")
        area.viewport().setObjectName(f"{page.objectName()}_view")
        area.setWidgetResizable(True)
        area.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        area.setWidget(content)
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(area)
        # The icons of the main pages are enough
        for tabs in page.findChildren(QTabWidget):
            for j in range(tabs.count()):
                tabs.setTabIcon(j, QIcon())


def build_workspace(win: MainWindowBase, undo: QAction, redo: QAction) -> None:
    """Arrange the main window."""
    _toolbar(win, undo, redo)
    _view_controls(win)
    _coordinates(win)
    # Rail | panel | canvas
    layout = win.verticalLayout_2
    layout.setContentsMargins(0, 0, 0, 0)
    layout.removeWidget(win.main_splitter)
    row = QHBoxLayout()
    row.setSpacing(0)
    row.addWidget(NavigationRail(win))
    row.addWidget(win.main_splitter, 1)
    layout.addLayout(row)
    win.middle_line.hide()
    _scroll_pages(win.main_panel)
    win.main_panel.setMinimumWidth(_PANEL_WIDTH)
    win.main_splitter.setCollapsible(1, False)
    win.main_splitter.setHandleWidth(3)
    win.main_splitter.setStretchFactor(0, 0)
    win.main_splitter.setStretchFactor(1, 1)
    win.main_splitter.setSizes([_PANEL_WIDTH, 3 * _PANEL_WIDTH])
    small_buttons: Sequence[QWidget] = win.main_panel.findChildren(
        QAbstractButton)
    for button in small_buttons:
        if button.iconSize().width() < 24:
            button.setIconSize(QSize(16, 16))
