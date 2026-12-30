# -*- coding: utf-8 -*-

"""Draw the line icons of the dark interface.

Every icon is drawn on a 24 x 24 grid with the same line width and color.
The results are stored in "pyslvs_ui/icons/line" with the same names as the
original icons, which are still used for any name that is missing there.

Usage: python scripts/line_icons.py
"""

from os import makedirs
from os.path import abspath, dirname, join



from PyQt5.QtCore import QByteArray, QRectF, Qt
from PyQt5.QtGui import QColor, QFont, QGuiApplication, QImage, QPainter
from PyQt5.QtSvg import QSvgRenderer

ICONS = join(dirname(dirname(abspath(__file__))), "pyslvs_ui", "icons")
OUT = join(ICONS, "line")
SIZE = 96
INK = "#d3d8de"
RED = "#e0736d"
AMBER = "#dba84f"
GREEN = "#7dbb87"


def p(d: str, extra: str = "") -> str:
    """Path."""
    return f'<path d="{d}" {extra}/>'


def c(x: float, y: float, r: float, extra: str = "") -> str:
    """Circle."""
    return f'<circle cx="{x}" cy="{y}" r="{r}" {extra}/>'


def r(x: float, y: float, w: float, h: float, extra: str = "") -> str:
    """Rounded rectangle."""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="1.5" '
            f'{extra}/>')


FILL = f'fill="{INK}" stroke="none"'
PAGE = p("M13.5 3H7a1.5 1.5 0 0 0-1.5 1.5v15A1.5 1.5 0 0 0 7 21h10"
         "a1.5 1.5 0 0 0 1.5-1.5V8zM13.5 3v5h5")
LINKAGE = p("M6.2 16.3 8.8 8.7M10.9 7.3l5.4 1.9M17.5 11.9 16.9 16") \
    + c(5.5, 18.3, 2) + c(9.4, 6.7, 2) + c(18, 9.9, 2) + c(16.6, 18, 2)
CHART = p("M4 4v16h16")
ICON = {
    'aim': p("M4 9V5.5A1.5 1.5 0 0 1 5.5 4H9M15 4h3.5A1.5 1.5 0 0 1 20 5.5V9"
             "M20 15v3.5a1.5 1.5 0 0 1-1.5 1.5H15M9 20H5.5A1.5 1.5 0 0 1 4 "
             "18.5V15") + r(8.5, 8.5, 7, 7),
    'arrow_down': p("M12 5v14M6.5 13.5 12 19l5.5-5.5"),
    'arrow_up': p("M12 19V5M6.5 10.5 12 5l5.5 5.5"),
    'bearing': c(12, 12, 8) + c(12, 12, 3),
    'calculator': r(5, 3, 14, 18) + p("M8.5 7h7M8.5 12h.01M12 12h.01M15.5 12"
                                      "h.01M8.5 16h.01M12 16h.01M15.5 16h.01"),
    'capture': p("M4 8.5A1.5 1.5 0 0 1 5.5 7H8l1.5-2.5h5L16 7h2.5A1.5 1.5 0 0"
                 " 1 20 8.5v9a1.5 1.5 0 0 1-1.5 1.5h-13A1.5 1.5 0 0 1 4 17.5z")
    + c(12, 13, 3.3),
    'clean': p("M9 20 3.8 14.8a1.5 1.5 0 0 1 0-2.1l8.4-8.4a1.5 1.5 0 0 1 2.1 "
               "0l5.4 5.4a1.5 1.5 0 0 1 0 2.1L11.5 20zM8 8.5l7.5 7.5M9 20h11"),
    'collections': r(4, 4, 6.5, 6.5) + r(13.5, 4, 6.5, 6.5)
    + r(4, 13.5, 6.5, 6.5) + r(13.5, 13.5, 6.5, 6.5),
    'configure': p("M4 7h8M16 7h4M4 12h2M10 12h10M4 17h10M18 17h2")
    + c(14, 7, 2) + c(8, 12, 2) + c(16, 17, 2),
    'conflict': f'<g stroke="{AMBER}">' + p(
        "M12 4 3 19.5h18zM12 10v4.5M12 17v.01") + '</g>',
    'connect': p("M9 7V3.5M15 7V3.5M6.5 7h11v4a5.5 5.5 0 0 1-11 0zM12 16.5V21"),
    'copy': r(8.5, 8.5, 11.5, 11.5)
    + p("M15.5 5.5V5A1.5 1.5 0 0 0 14 3.5H5A1.5 1.5 0 0 0 3.5 5v9A1.5 1.5 0 0"
        " 0 5 15.5h.5"),
    'data': r(4, 4, 16, 16) + p("M4 9.3h16M4 14.6h16M10 4v16"),
    'data_update': p("M19.5 11A7.6 7.6 0 0 0 5.8 7.8L4 10M4 5v5h5M4.5 13a7.6 "
                     "7.6 0 0 0 13.7 3.2L20 14M20 19v-5h-5"),
    'delete': p("M4.5 6.5h15M9 6.5V4.5a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v2M6.5 "
                "6.5 7.3 19a1.5 1.5 0 0 0 1.5 1.5h6.4a1.5 1.5 0 0 0 1.5-1.5"
                "l.8-12.5M10 10.5v6M14 10.5v6"),
    'dimensional_synthesis': p("M4 17C7 5 11 5 13 11s5 5 7-4",
                               'stroke-dasharray="2.6 2.8"')
    + c(4.5, 17.5, 1.6) + c(12.7, 10.6, 1.6) + c(20, 6, 1.6),
    'disconnect': p("M9 7V3.5M15 7V3.5M9.5 7h8v4a5.5 5.5 0 0 1-1.2 3.4M13.5 "
                    "16.3A5.5 5.5 0 0 1 6.5 11V8M12 16.5V21M4 4l16 16"),
    'dxf': PAGE + p("M8.5 17.5v-3l3-2.5 3 2.5v3z"),
    'edges_to_atlas': c(6, 6, 2) + c(6, 18, 2) + p(
        "M6 8v8M11 12h8.5M16 8.5l3.5 3.5-3.5 3.5"),
    'example': p("M4.5 5.5A1.5 1.5 0 0 1 6 4h4.5A1.5 1.5 0 0 1 12 5.5V20a2 2 "
                 "0 0 0-2-1.5H4.5zM19.5 5.5A1.5 1.5 0 0 0 18 4h-4.5A1.5 1.5 0 "
                 "0 0 12 5.5V20a2 2 0 0 1 2-1.5h5.5z"),
    'excel': r(4, 4, 16, 16) + p("M4 9.3h16M4 14.6h16M12 4v16"),
    'exit': p("M10 4H5.5A1.5 1.5 0 0 0 4 5.5v13A1.5 1.5 0 0 0 5.5 20H10M15 "
              "16l4.5-4L15 8M19.5 12H9.5"),
    'fitting': CHART + p("M6.5 16.5C11 16 11 8 19 7") + c(9, 13, .9, FILL)
    + c(12.5, 12.2, .9, FILL) + c(16, 6, .9, FILL),
    'formula': p("M15.5 4.5h-1.2a2.3 2.3 0 0 0-2.3 2L10 17.5a2.3 2.3 0 0 1-2.3"
                 " 2H7M8 10h6M15 12.5l4.5 6M19.5 12.5l-4.5 6"),
    'fourbar': p("M5.6 16 7 8.8M9.4 6.6l6.2-.4M18.1 8l1 8M7 18h10.5")
    + c(5.2, 18, 2) + c(7.4, 6.8, 2) + c(17.7, 6, 2) + c(19.4, 18, 2),
    'free_move_off': r(5.5, 10.5, 13, 9.5) + p(
        "M8.5 10.5V7.5a3.5 3.5 0 0 1 7 0v3M12 14.5v2"),
    'fullscreen': p("M14.5 4H20v5.5M9.5 20H4v-5.5M20 4l-6.5 6.5M4 20l6.5-6.5"),
    'grid': r(4, 4, 16, 16) + p("M9.3 4v16M14.6 4v16M4 9.3h16M4 14.6h16"),
    'guide': p("M4.5 5.5A1.5 1.5 0 0 1 6 4h13.5v14H6a1.5 1.5 0 0 0 0 3h13.5"
               "M9 8.5h6"),
    'history': p("M4 5.5V10h4.5M4.4 10A8 8 0 1 1 4 13M12 8v4.5l3 2"),
    'horizontal_align': p("M4 12h16M8 5v14M16 8v8"),
    'id': r(3.5, 5, 17, 14) + c(8.7, 10.6, 1.8)
    + p("M5.8 16a3 3 0 0 1 5.8 0M14 10h3.5M14 14h3.5"),
    'interrupted': r(6, 6, 12, 12),
    'konsole': r(3.5, 5, 17, 14) + p("M7 9.5l3 2.5-3 2.5M12.5 15h4"),
    'link': c(6.5, 17.5, 2.5) + c(17.5, 6.5, 2.5) + p("M8.3 15.7l7.4-7.4"),
    'loadfile': p("M4 18.5v-12A1.5 1.5 0 0 1 5.5 5H9l2 2.5h6.5A1.5 1.5 0 0 1 "
                  "19 9v1.5M4 18.5 6.6 11.6a1.5 1.5 0 0 1 1.4-1.1h12.5a.8.8 0"
                  " 0 1 .8 1.1l-2.4 6.9a1 1 0 0 1-1 .7H4.6a.6.6 0 0 1-.6-.7z"),
    'mechanism': LINKAGE,
    'merge': p("M6 4v3.5C6 12 12 11.5 12 16v4M18 4v3.5C18 12 12 11.5 12 16"
               "M8.5 16.8 12 20.3l3.5-3.5"),
    'merge_from': p("M12 4v10M8 10.5l4 4 4-4M4.5 15.5v3A1.5 1.5 0 0 0 6 20h12"
                    "a1.5 1.5 0 0 0 1.5-1.5v-3"),
    'motor': c(12, 12, 8.2) + p("M8.5 15.5v-7l3.5 4.2 3.5-4.2v7"),
    'new_file': PAGE + p("M12 11.5v6M9 14.5h6"),
    'new_window': r(3.5, 5, 17, 14) + p("M3.5 9h17M12 11.3v5.4M9.3 14h5.4"),
    'normal_size': r(4, 5, 16, 14) + p("M8 9.5v5M16 9.5v5M12 10.5v.01M12 "
                                       "13.5v.01"),
    'normalization': CHART + p("M7 16c2.5 0 3-8 5.5-8s3 8 5.5 8"),
    'number': p("M9.5 4 7.5 20M16.5 4l-2 16M4.5 9h15.5M4 15h15.5"),
    'paste': r(5, 5, 14, 15.5) + r(9, 3, 6, 4),
    'pause': r(6.5, 5, 3.6, 14, FILL) + r(13.9, 5, 3.6, 14, FILL),
    'picture': r(3.5, 4.5, 17, 15) + c(8.5, 9.5, 1.6)
    + p("M4 17.5l4.8-4 3 2.4 4-4.4 4.7 5"),
    'play': p("M8 5.3v13.4a.6.6 0 0 0 .9.5l10.6-6.7a.6.6 0 0 0 0-1L8.9 4.8a"
              ".6.6 0 0 0-.9.5z", FILL),
    'pmks': c(12, 12, 8.2) + p("M3.8 12h16.4M12 3.8c5 5 5 11.4 0 16.4M12 3.8c"
                               "-5 5-5 11.4 0 16.4"),
    'properties': PAGE + p("M9 12.5h6M9 16.5h6"),
    'question': c(12, 12, 8.2) + p(
        "M9.6 9.6a2.4 2.4 0 1 1 3.4 2.2c-.7.3-1 .8-1 1.7M12 16.3v.01"),
    'record': c(12, 12, 8.2) + c(12, 12, 4, f'fill="{RED}" stroke="none"'),
    'redo': p("M15 5l4.5 4.5L15 14M19.5 9.5H9.8a5.3 5.3 0 0 0 0 10.5H13"),
    'reflect': p("M12 3.5v17", 'stroke-dasharray="2.6 2.6"')
    + p("M9 7v10H3.5zM15 7v10h5.5z"),
    'rename': p("M4 20l1-4.2L15.8 5a1.8 1.8 0 0 1 2.6 0l.6.6a1.8 1.8 0 0 1 0 "
                "2.6L8.2 19zM14 6.8 17.2 10"),
    'rotate': p("M19.5 5v5h-5M19 10a7.8 7.8 0 1 0 .7 4") + c(12, 12, 1.2, FILL),
    'save_file': p("M4 5.5A1.5 1.5 0 0 1 5.5 4h10.6L20 7.9v10.6a1.5 1.5 0 0 1"
                   "-1.5 1.5h-13A1.5 1.5 0 0 1 4 18.5zM8 4v4.5h7V4M7.5 20v-6."
                   "5h9V20"),
    'script': p("M8.5 7 3.5 12l5 5M15.5 7l5 5-5 5M13.5 5l-3 14"),
    'select_all': r(4, 4, 16, 16, 'stroke-dasharray="2.8 2.6"')
    + p("M8.5 12l2.5 2.5 4.5-5"),
    'settings': c(12, 12, 3) + p(
        "M12 3.5v2.8M12 17.7v2.8M3.5 12h2.8M17.7 12h2.8M6 6l2 2M16 16l2 2M18 6"
        "l-2 2M8 16l-2 2") + c(12, 12, 5.7),
    'solvespace': r(5, 5, 14, 14) + c(5, 5, 1.5, FILL) + c(19, 5, 1.5, FILL)
    + c(5, 19, 1.5, FILL) + c(19, 19, 1.5, FILL),
    'structure': p("M12 7.2 6.8 15.3M12 7.2l5.2 8.1M7.5 17.5h9")
    + c(12, 5.2, 2) + c(5.5, 17.5, 2) + c(18.5, 17.5, 2),
    'synthesis': p("M12 3.5l1.9 5.1 5.1 1.9-5.1 1.9L12 17.5l-1.9-5.1L5 10.5l"
                   "5.1-1.9zM18.5 16v4.5M16.3 18.3h4.4"),
    'task_completed': f'<g stroke="{GREEN}">' + c(12, 12, 8.2)
    + p("M8.3 12.3l2.6 2.6 4.8-5.3") + '</g>',
    'translate': p("M12 3.5v17M3.5 12h17M9.5 6 12 3.5 14.5 6M9.5 18l2.5 2.5 "
                   "2.5-2.5M6 9.5 3.5 12 6 14.5M18 9.5l2.5 2.5-2.5 2.5"),
    'undo': p("M9 5 4.5 9.5 9 14M4.5 9.5h9.7a5.3 5.3 0 0 1 0 10.5H11"),
    'vertical_align': p("M12 4v16M5 8h14M8 16h8"),
    'warning': f'<g stroke="{AMBER}">' + p(
        "M12 4 3 19.5h18zM12 10v4.5M12 17v.01") + '</g>',
    'yaml': PAGE + p("M10.5 12c-1.2 0-1 .8-1 1.5s-.3 1-1 1c.7 0 1 .4 1 1s-.2 "
                     "1.5 1 1.5M13.5 12c1.2 0 1 .8 1 1.5s.3 1 1 1c-.7 0-1 .4-1"
                     " 1s.2 1.5-1 1.5"),
    # Small marks for the style sheet
    'mark_up': p("M6 15l6-6 6 6", 'stroke-width="2.6"'),
    'mark_down': p("M6 9l6 6 6-6", 'stroke-width="2.6"'),
    'mark_check': p("M5 12.5l4.6 4.6L19 7.5",
                    'stroke="#ffffff" stroke-width="3"'),
    'mark_dot': c(12, 12, 5, 'fill="#ffffff" stroke="none"'),
}


def svg(body: str) -> QByteArray:
    """Wrap the body with the shared style."""
    return QByteArray((
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">'
        f'<g fill="none" stroke="{INK}" stroke-width="1.6" '
        f'stroke-linecap="round" stroke-linejoin="round">{body}</g></svg>'
    ).encode())


def draw_splash() -> None:
    """The start up picture: the original logo on the dark background."""
    logo = QImage(join(ICONS, "main.png"))
    image = QImage(600, 262, QImage.Format_RGB32)
    image.fill(QColor("#1f2226"))
    painter = QPainter(image)
    painter.setRenderHints(QPainter.Antialiasing | QPainter.TextAntialiasing
                           | QPainter.SmoothPixmapTransform)
    painter.drawImage(QRectF(48, 66, 130, 130), logo)
    painter.setPen(QColor("#f2f4f6"))
    font = QFont("Segoe UI")
    font.setPixelSize(74)
    painter.setFont(font)
    painter.drawText(QRectF(212, 60, 380, 100), Qt.AlignVCenter, "Pyslvs")
    painter.setPen(QColor("#a4acb6"))
    font.setPixelSize(20)
    painter.setFont(font)
    painter.drawText(QRectF(216, 158, 380, 30), Qt.AlignVCenter,
                     "Linkage design and simulation")
    painter.fillRect(0, 258, 600, 4, QColor("#4a8fd6"))
    painter.end()
    image.save(join(OUT, "splash.png"))


def main() -> None:
    """Draw all of the icons."""
    makedirs(OUT, exist_ok=True)
    for name, body in ICON.items():
        renderer = QSvgRenderer(svg(body))
        if not renderer.isValid():
            raise ValueError(f"wrong drawing: {name}")
        image = QImage(SIZE, SIZE, QImage.Format_ARGB32_Premultiplied)
        image.fill(Qt.transparent)
        painter = QPainter(image)
        renderer.render(painter)
        painter.end()
        image.save(join(OUT, f"{name}.png"))
    draw_splash()
    print(f"{len(ICON)} icons")


if __name__ == '__main__':
    app = QGuiApplication([])
    main()
