# -*- coding: utf-8 -*-

"""The appearance of the application: palette, style sheet and canvas colors.

The interface is dark. Pictures that leave the application (saved, copied)
use the "PAPER" colors, so that they can be printed or put in a report.
"""

from __future__ import annotations

__author__ = "Yuan Chang"
__copyright__ = "Copyright (C) 2016-2022"
__license__ = "AGPL"
__email__ = "pyslvs@gmail.com"

from typing import Optional
from dataclasses import dataclass
from platform import system
from string import Template
from qtpy.QtCore import QEvent, QObject
from qtpy.QtGui import QColor, QFont, QPalette
from qtpy.QtWidgets import QApplication, QFrame, QWidget
from .color import color_qt, _Color

# Interface colors
UI = {
    'window': "#1b1d20",
    'panel': "#25282c",
    'field': "#1b1d20",
    'raised': "#30343a",
    'hover': "#3a3f46",
    'line': "#383d44",
    'edge': "#4a5059",
    'text': "#f0f2f4",
    'dim': "#a7afb9",
    'off': "#767e88",
    'accent': "#2f74bd",
    'accent_hover': "#3b84d1",
    'accent_soft': "#263c54",
    'accent_line': "#5b9fe3",
    'warn': "#dba84f",
}
_UI_FONT = "Segoe UI"
_LINES = (QFrame.HLine, QFrame.VLine)


@dataclass(frozen=True)
class Skin:
    """Colors of a canvas."""
    back: str
    grid: str
    grid_major: str
    axis: str
    ink: str
    label: str
    label_dim: str
    link_fill: str
    fill_alpha: float
    mono_fill: str
    select: str
    dark: bool

    def color(self, color: _Color) -> QColor:
        """Adjust a color of the mechanism to be readable on this canvas."""
        c = color_qt(color)
        if not self.dark:
            return c
        known = _DARK_COLORS.get(c.name())
        if known is not None:
            return QColor(known)
        hue, saturation, light, alpha = c.getHslF()
        # The hue of the gray scale is -1
        return QColor.fromHslF(max(hue, 0.), min(saturation, .55),
                               max(light, .62), alpha)

    def fill(self, monochrome: bool, opacity: float = 1.) -> QColor:
        """Color inside of the links."""
        c = QColor(self.mono_fill if monochrome else self.link_fill)
        c.setAlphaF(self.fill_alpha * opacity)
        return c


# The default link (blue) and joint (green) colors, and the plain ones
_DARK_COLORS = {
    '#4478ac': "#86a6c8",
    '#6ebe1e': "#8fbc93",
    '#000000': "#d3d8de",
    '#ac4444': "#d97b76",
    '#800000': "#d97b76",
    '#000080': "#7fb2e8",
}
SCREEN = Skin(
    back="#17191c", grid="#1f2226", grid_major="#292d32", axis="#444a52",
    ink="#d3d8de", label="#e8ebee", label_dim="#9aa3ae",
    link_fill="#5b7a99", fill_alpha=.26, mono_fill="#8a9199",
    select="#4f9fee", dark=True
)
PAPER = Skin(
    back="#ffffff", grid="", grid_major="", axis="#a0a0a4",
    ink="#000000", label="#404040", label_dim="#808080",
    link_fill="#e2dbbe", fill_alpha=1., mono_fill="#a9a9a9",
    select="#a110ef", dark=False
)

_STYLE = Template("""
QMainWindow, QDialog, QMessageBox { background: $window; }
QWidget { color: $text; }
QWidget:disabled { color: $off; }
QToolTip { background: $raised; color: $text; border: 1px solid $edge;
    padding: 4px 6px; }

QMenuBar { background: $window; padding: 2px 4px; }
QMenuBar::item { background: transparent; padding: 5px 10px;
    border-radius: 3px; }
QMenuBar::item:selected { background: $hover; }
QMenu { background: $panel; border: 1px solid $edge; padding: 4px 0; }
QMenu::item { padding: 6px 28px 6px 12px; }
QMenu::item:selected { background: $accent; }
QMenu::item:disabled { color: $off; background: transparent; }
QMenu::separator { height: 1px; background: $line; margin: 4px 0; }
QMenu::icon { padding-left: 8px; }

QToolBar { background: $window; border: none; padding: 2px 8px 5px 8px;
    border-bottom: 1px solid $line; spacing: 2px; }
QToolBar::separator { width: 1px; background: $line; margin: 5px 7px; }
QToolBar QToolButton { background: transparent; border: 1px solid transparent;
    padding: 5px; border-radius: 4px; }
QToolBar QToolButton:hover { background: $hover; }
QToolBar QToolButton:pressed { background: $accent_soft; }
QToolBar QToolButton:disabled { background: transparent;
    border-color: transparent; }

#rail { background: $window; border: none; border-right: 1px solid $line; }
#rail QToolButton { background: transparent; color: $dim; border: none;
    border-left: 2px solid transparent; border-radius: 0; padding: 7px 0; }
#rail QToolButton:hover { background: $raised; color: $text; }
#rail QToolButton:checked { background: $panel; color: $text;
    border-left: 2px solid $accent_line; }

QTabWidget::pane { border: none; border-top: 1px solid $line; }
QTabWidget, QStackedWidget, #main_panel, #main_panel > QStackedWidget,
#main_panel > QStackedWidget > QWidget { background: $panel; }
QTabBar { background: transparent; }
QTabBar::tab { background: transparent; color: $dim; padding: 8px 11px;
    border: none; border-bottom: 2px solid transparent; }
QTabBar::tab:hover { color: $text; }
QTabBar::tab:selected { color: $text; border-bottom: 2px solid $accent_line; }
QTabBar::scroller { width: 34px; }
QTabBar QToolButton { background: $raised; border: none; }

QGroupBox { border: none; border-top: 1px solid $line; margin-top: 22px;
    padding: 8px 0 2px 0; background: transparent; font-weight: 600; }
QGroupBox::title { subcontrol-origin: margin; subcontrol-position: top left;
    padding: 3px 0; color: $text; }
QGroupBox:disabled { color: $off; }

QPushButton, QToolButton { background: $raised; border: 1px solid $edge;
    border-radius: 4px; padding: 5px 9px; }
QPushButton:hover, QToolButton:hover { background: $hover; }
QPushButton:pressed, QToolButton:pressed { background: $accent_soft; }
QPushButton:focus, QToolButton:focus { border-color: $accent_line; }
QPushButton:checked, QToolButton:checked { background: $accent_soft;
    border-color: $accent_line; }
QPushButton:disabled, QToolButton:disabled { background: transparent;
    border-color: $line; }
QDialog QPushButton:default, #variable_play { background: $accent;
    border-color: $accent; }
QDialog QPushButton:default:hover, #variable_play:hover { background: $accent_hover; }
QDialog QPushButton:default:disabled, #variable_play:disabled {
    background: transparent; border-color: $line; }
QPushButton::menu-indicator { image: url(icons:mark_down.png); width: 9px;
    height: 9px; subcontrol-position: right center; right: 5px; }
QToolButton::menu-button { border: none; width: 16px; }
QToolButton::menu-arrow { image: url(icons:mark_down.png); width: 9px;
    height: 9px; }

#nav_toolbar, #zoom_widget { background: $window;
    border-top: 1px solid $line; }
#nav_toolbar QPushButton, #nav_toolbar QToolButton { background: transparent;
    border: 1px solid transparent; padding: 4px 7px; }
#nav_toolbar QPushButton:hover, #nav_toolbar QToolButton:hover {
    background: $hover; }
#nav_toolbar QPushButton:checked { background: $accent_soft;
    border-color: transparent; }
#nav_toolbar QPushButton#free_move_btn { padding-right: 18px; }
#nav_toolbar QToolButton#alignment_btn { padding-right: 18px; }
#nav_toolbar QToolButton#view_play { background: $accent; padding: 4px 12px; }
#nav_toolbar QToolButton#view_play:hover { background: $accent_hover; }
#nav_toolbar QToolButton#view_play:disabled { background: transparent; }
#dof_view { color: $dim; padding: 0 6px; }

QLineEdit, QTextEdit, QPlainTextEdit, QTextBrowser, QAbstractSpinBox,
QComboBox { background: $field; border: 1px solid $edge; border-radius: 3px;
    padding: 4px 6px; selection-background-color: $accent;
    selection-color: #ffffff; }
QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus, QAbstractSpinBox:focus,
QComboBox:focus { border-color: $accent_line; }
QLineEdit:disabled, QAbstractSpinBox:disabled, QComboBox:disabled {
    background: transparent; border-color: $line; }
QAbstractSpinBox { padding-right: 18px; }
QAbstractSpinBox::up-button, QAbstractSpinBox::down-button {
    subcontrol-origin: border; width: 18px; border: none;
    background: transparent; }
QAbstractSpinBox::up-button { subcontrol-position: top right; }
QAbstractSpinBox::down-button { subcontrol-position: bottom right; }
QAbstractSpinBox::up-button:hover, QAbstractSpinBox::down-button:hover {
    background: $hover; }
QAbstractSpinBox::up-arrow { image: url(icons:mark_up.png); width: 9px;
    height: 9px; }
QAbstractSpinBox::down-arrow { image: url(icons:mark_down.png); width: 9px;
    height: 9px; }
QComboBox::drop-down { border: none; width: 20px; }
QComboBox::down-arrow { image: url(icons:mark_down.png); width: 9px;
    height: 9px; }
QComboBox QAbstractItemView { background: $panel; border: 1px solid $edge;
    selection-background-color: $accent; }

QCheckBox, QRadioButton { spacing: 7px; }
QCheckBox::indicator, QRadioButton::indicator, QGroupBox::indicator {
    width: 14px; height: 14px; border: 1px solid $off; background: $field; }
QCheckBox::indicator, QGroupBox::indicator { border-radius: 3px; }
QRadioButton::indicator { border-radius: 8px; }
QCheckBox::indicator:hover, QRadioButton::indicator:hover {
    border-color: $accent_line; }
QCheckBox::indicator:checked, QGroupBox::indicator:checked {
    background: $accent; border-color: $accent;
    image: url(icons:mark_check.png); }
QRadioButton::indicator:checked { background: $accent; border-color: $accent;
    image: url(icons:mark_dot.png); }
QCheckBox::indicator:disabled, QRadioButton::indicator:disabled {
    border-color: $line; background: transparent; }

QListWidget, QListView, QTableWidget, QTableView, QTreeWidget, QTreeView,
QUndoView { background: $field; border: 1px solid $line; border-radius: 3px;
    gridline-color: $line; outline: none; alternate-background-color: $panel;
    selection-background-color: $accent_soft; selection-color: $text; }
QListWidget::item, QUndoView::item, QTreeWidget::item { padding: 4px 6px; }
QListWidget::item:hover, QUndoView::item:hover, QTreeWidget::item:hover {
    background: $raised; }
QListWidget::item:selected, QUndoView::item:selected, QTableView::item:selected,
QTreeWidget::item:selected { background: $accent_soft; color: $text; }
QHeaderView { background: $panel; }
QHeaderView::section { background: $panel; color: $dim; border: none;
    border-bottom: 1px solid $line; border-right: 1px solid $line;
    padding: 5px 6px; }
QTableCornerButton::section { background: $panel; border: none; }

QScrollBar:vertical { background: transparent; width: 11px; margin: 0; }
QScrollBar:horizontal { background: transparent; height: 11px; margin: 0; }
QScrollBar::handle { background: $edge; border-radius: 3px; margin: 2px; }
QScrollBar::handle:hover { background: $off; }
QScrollBar::handle:vertical { min-height: 28px; }
QScrollBar::handle:horizontal { min-width: 28px; }
QScrollBar::add-line, QScrollBar::sub-line { width: 0; height: 0; }
QScrollBar::add-page, QScrollBar::sub-page { background: transparent; }
QAbstractScrollArea::corner { background: transparent; }
QScrollArea { border: none; background: $panel; }

QSlider::groove:horizontal { height: 4px; background: $edge;
    border-radius: 2px; }
QSlider::sub-page:horizontal { background: $accent; border-radius: 2px; }
QSlider::handle:horizontal { width: 14px; height: 14px; margin: -5px 0;
    border-radius: 7px; background: $text; }
QProgressBar { background: $field; border: 1px solid $edge;
    border-radius: 3px; text-align: center; }
QProgressBar::chunk { background: $accent; }

QSplitter::handle { background: $line; }
QSplitter::handle:hover { background: $accent_line; }
QSplitter::handle:horizontal { width: 3px; }
QSplitter::handle:vertical { height: 3px; }
QStatusBar { background: $window; color: $dim; border-top: 1px solid $line; }
QStatusBar::item { border: none; }
QStatusBar QLabel { color: $dim; padding: 0 8px; }
#play_hint { color: $dim; }
""")


class _Finish(QObject):
    """Finish the things that can not be done by a style sheet."""

    def eventFilter(self, obj: QObject, event: QEvent) -> bool:
        """Set the title bars and the separate lines."""
        if event.type() == QEvent.Show and isinstance(obj, QWidget):
            if obj.isWindow() and system() == 'Windows':
                _dark_title_bar(int(obj.winId()))
            elif type(obj) is QFrame and obj.frameShape() in _LINES:
                obj.setFrameShadow(QFrame.Plain)
                obj.setStyleSheet(f"color: {UI['line']};")
        return False


def _dark_title_bar(handle: int) -> None:
    """Set the title bar, older Windows systems just ignore this."""
    from ctypes import byref, c_int, c_void_p, sizeof, windll
    value = c_int(1)
    # The number of the option was 19 before Windows 10 version 2004
    for option in (20, 19):
        if windll.dwmapi.DwmSetWindowAttribute(
                c_void_p(handle), option, byref(value), sizeof(value)) == 0:
            break


_finish: Optional[_Finish] = None


def apply_theme(app: QApplication) -> None:
    """Apply the dark appearance to the application."""
    global _finish
    app.setStyle('fusion')
    if system() == 'Windows':
        app.setFont(QFont(_UI_FONT, 9))
    _finish = _Finish()
    app.installEventFilter(_finish)
    palette = QPalette()
    for role, name in (
        (QPalette.Window, 'panel'),
        (QPalette.WindowText, 'text'),
        (QPalette.Base, 'field'),
        (QPalette.AlternateBase, 'panel'),
        (QPalette.Text, 'text'),
        (QPalette.Button, 'raised'),
        (QPalette.ButtonText, 'text'),
        (QPalette.BrightText, 'text'),
        (QPalette.ToolTipBase, 'raised'),
        (QPalette.ToolTipText, 'text'),
        (QPalette.Highlight, 'accent'),
        (QPalette.HighlightedText, 'text'),
        (QPalette.Link, 'accent_line'),
        (QPalette.LinkVisited, 'accent_line'),
        (QPalette.PlaceholderText, 'off'),
    ):
        palette.setColor(role, QColor(UI[name]))
    for role in (QPalette.WindowText, QPalette.Text, QPalette.ButtonText):
        palette.setColor(QPalette.Disabled, role, QColor(UI['off']))
    app.setPalette(palette)
    app.setStyleSheet(_STYLE.substitute(UI))
