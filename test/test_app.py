# -*- coding: utf-8 -*-

"""Open the real main window without a screen and use it."""

__author__ = "Pyslvs contributors"
__license__ = "AGPL"

import sys
from math import hypot, pi
from os import environ, mkdir, pathsep
from os.path import abspath, dirname, join
from subprocess import PIPE, STDOUT, run
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

environ.setdefault('QT_QPA_PLATFORM', 'offscreen')

import ezdxf
from numpy import hypot as np_hypot
from qtpy.QtCore import QSettings
from qtpy.QtWidgets import QApplication, QInputDialog, QMessageBox
from pyslvs import VPoint, all_examples
from pyslvs_ui.io.format_editor import OverviewDialog, ProjectFormat
from pyslvs_ui.io.dxf import dxf_boundary
from pyslvs_ui.main_window import MainWindow
from pyslvs_ui.main_window.io import IOMethodInterface
from pyslvs_ui.widgets.inputs.motion import get_motion

app = QApplication.instance() or QApplication(['pyslvs'])


class AppTest(TestCase):

    def setUp(self) -> None:
        self.dir = TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        # An error in a button does not reach the test, so collect it
        self.errors = []
        for p in (
            patch.object(sys, 'excepthook',
                         lambda t, e, tb: self.errors.append(repr(e))),
            patch.object(QMessageBox, 'question',
                         lambda *_, **__: QMessageBox.Discard),
            patch.object(QMessageBox, 'information', lambda *_, **__: None),
            patch.object(QMessageBox, 'warning',
                         lambda *a, **_: self.errors.append(str(a[2]))),
            patch.object(IOMethodInterface, 'show_expr', lambda _: None),
            patch.object(OverviewDialog, 'exec_', lambda _: 1),
        ):
            p.start()
            self.addCleanup(p.stop)
        self.window = MainWindow.new()
        self.window.settings = QSettings(
            join(self.dir.name, "settings.ini"), QSettings.IniFormat)

    def tearDown(self) -> None:
        app.processEvents()
        self.assertEqual([], self.errors)

    def test_start_folder(self) -> None:
        """The program starts in a folder where it can not write its log.

        Windows can start it from a protected folder, such as System32.
        A folder with the name of the log file blocks it in the same way.
        """
        mkdir(join(self.dir.name, "pyslvs.log"))
        root = dirname(dirname(abspath(__file__)))
        env = dict(environ)
        env['PYTHONPATH'] = root + pathsep + env.get('PYTHONPATH', '')
        done = run([sys.executable, '-m', 'pyslvs_ui', 'test'],
                   cwd=self.dir.name, env=env, stdout=PIPE, stderr=STDOUT)
        self.assertEqual(0, done.returncode, done.stdout.decode(errors='replace'))

    def load(self, name: str) -> None:
        with patch.object(QInputDialog, 'getItem', lambda *_, **__: (name, True)):
            self.window.action_example.trigger()
        app.processEvents()

    def test_examples(self):
        """Every example loads, and it is ready to play."""
        for name in all_examples():
            with self.subTest(name=name):
                self.load(name)
                self.assertTrue(self.window.inputs_widget.variable_play.isEnabled())
                self.assertTrue(self.window.conflict.isHidden())
                self.assertTrue(self.window.main_canvas.path_preview)

    def test_crank_speed(self):
        """The pin of a crank moves at 2 pi r in a turn."""
        self.load("Jansen's linkage (Single)")
        vpoints = self.window.vpoint_list
        canvas = self.window.main_canvas
        motion = get_motion(vpoints, [(0, 1)], canvas.path_preview,
                            canvas.slider_path_preview, 60, 1)
        self.assertTrue(motion.exact)
        r = hypot(vpoints[1].x - vpoints[0].x, vpoints[1].y - vpoints[0].y)
        for v, a in zip(np_hypot(*motion.vel[1].T), np_hypot(*motion.acc[1].T)):
            self.assertAlmostEqual(2 * pi * r, v, 6)
            self.assertAlmostEqual(4 * pi ** 2 * r, a, 5)

    def test_project_formats(self):
        """A project is the same after saving and opening."""
        for file_format in ProjectFormat:
            with self.subTest(format=file_format):
                self.load("Crank slider (P joint)")
                before = [p.expr() for p in self.window.vpoint_list]
                self.window.prefer.file_type_option = file_format
                path = join(self.dir.name, f"{file_format.name}.pyslvs")
                self.window.project_widget.save(path)
                self.load("Arm")
                self.window.project_widget.read(path)
                self.assertEqual(
                    before, [p.expr() for p in self.window.vpoint_list])

    def test_dxf_part(self):
        """The holes of a part are the asked size, in the asked place."""
        path = join(self.dir.name, "part.dxf")
        holes = [(0., 0.), (15., 0.), (5., 20.)]
        dxf_boundary([VPoint.r_joint(['L1'], *hole) for hole in holes],
                     10., 3., 5., 'AC1032', path)
        doc = ezdxf.readfile(path)
        self.assertEqual(4, doc.header['$INSUNITS'], "not in millimetres")
        circles = [c for c in doc.modelspace().query('CIRCLE')]
        self.assertEqual([1.5] * 3, [c.dxf.radius for c in circles])
        a, b = circles[0].dxf.center, circles[1].dxf.center
        self.assertAlmostEqual(15, hypot(a.x - b.x, a.y - b.y), 6)
