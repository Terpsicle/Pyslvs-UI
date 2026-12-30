# -*- coding: utf-8 -*-

"""Output dialog for slvs format."""

__author__ = "Yuan Chang"
__copyright__ = "Copyright (C) 2016-2022"
__license__ = "AGPL"
__email__ = "pyslvs@gmail.com"

from abc import abstractmethod
from typing import Tuple, Callable, Sequence, Iterable, Set, Dict
from os.path import isdir, isfile
from shutil import which
from subprocess import Popen, DEVNULL
from qtpy.QtCore import Slot, Qt, QDir
from qtpy.QtWidgets import (
    QDialog,
    QMessageBox,
    QFileDialog,
    QLineEdit,
    QWidget,
    QLabel,
    QComboBox,
    QCheckBox,
    QDoubleSpinBox,
    QHBoxLayout,
    QSizePolicy,
    QSpacerItem,
)
from qtpy.QtGui import QIcon, QPixmap
from pyslvs import VPoint, VLink
from pyslvs_ui.qt_patch import QABCMeta
from .slvs import slvs2_frame, slvs2_part
from .dxf import DXF_VERSIONS, DXF_VERSIONS_MAP, dxf_frame, dxf_boundary
from .output_option_ui import Ui_Dialog


def _get_name(widget: QLineEdit, *, ispath: bool = False) -> str:
    """Return the file name of widget."""
    text = widget.text()
    place_text = widget.placeholderText()
    if ispath:
        return text if isdir(text) else place_text
    return ''.join(x for x in text if x.isalnum() or x in "._- ") or place_text


class OutputDialog(QDialog, Ui_Dialog, metaclass=QABCMeta):
    """Output dialog template."""
    format_name: str = ""
    format_icon: str = ""
    format_suffix: str = ""
    assembly_description: str = ""
    frame_description: str = ""

    @abstractmethod
    def __init__(
        self,
        env: str,
        file_name: str,
        vpoints: Sequence[VPoint],
        v_to_slvs: Callable[[], Iterable[Tuple[int, int]]],
        parent: QWidget
    ):
        """Comes in environment variable and project name."""
        super(OutputDialog, self).__init__(parent)
        self.setupUi(self)
        self.setWindowFlags(self.windowFlags()
                            & ~Qt.WindowContextHelpButtonHint)
        self.setWindowTitle(f"Export to {self.format_name}")
        self.setWindowIcon(QIcon(QPixmap(f"icons:{self.format_icon}")))
        self.filename_suffix_label.setText(self.format_suffix)
        self.assembly_label.setText(self.assembly_description)
        self.frame_label.setText(self.frame_description)
        self.path_edit.setPlaceholderText(env)
        self.filename_edit.setPlaceholderText(file_name)
        self.vpoints = vpoints
        self.v_to_slvs = v_to_slvs

    @Slot(name='on_choose_dir_btn_clicked')
    def __set_dir(self) -> None:
        """Choose path and it will be set as environment variable
         if accepted.
         """
        path = self.path_edit.text()
        if not isdir(path):
            path = self.path_edit.placeholderText()
        path = QFileDialog.getExistingDirectory(self, "Choose a directory",
                                                path)
        if path:
            self.path_edit.setText(path)

    @Slot(name='on_btn_box_accepted')
    def __accepted(self) -> None:
        """Use the file path to export the project."""
        if (
            self.assembly_radio.isChecked()
            and self.hole_diameter.value() >= self.link_radius.value() * 2
        ):
            QMessageBox.warning(
                self,
                "Holes are too big",
                "The hole diameter must be smaller than the link width, which "
                "is twice the corner radius."
            )
            return
        qdir = QDir(_get_name(self.path_edit, ispath=True))
        if self.newfolder_option.isChecked():
            new_folder = self.filename_edit.placeholderText()
            if (not qdir.mkdir(new_folder)) and self.warn_radio.isChecked():
                self.exist_warning(new_folder, folder=True)
                return
            qdir.cd(new_folder)
        try:
            ok = self.do(qdir)
        except PermissionError as error:
            QMessageBox.warning(self, "Permission error", str(error))
        else:
            if ok:
                self.accept()

    @abstractmethod
    def do(self, dir_str: QDir) -> bool:
        """Do the saving work here, return True if done."""
        raise NotImplementedError

    def exist_warning(self, name: str, *, folder: bool = False) -> None:
        """Show the "file already exists" message box."""
        QMessageBox.warning(
            self,
            f"{'Folder' if folder else 'File'} already exists",
            f"The {'folder' if folder else 'file'} \"{name}\" already exists."
        )


class SlvsOutputDialog(OutputDialog):
    """Dialog for Solvespace format."""
    format_name = "Solvespace"
    format_icon = "solvespace.png"
    format_suffix = ".slvs"
    assembly_description = ("One file for each link, plus one for the whole "
                            "mechanism.")
    frame_description = "One file with the center lines of the mechanism."

    def __init__(self, *args):
        super(SlvsOutputDialog, self).__init__(*args)

    def do(self, dir_str: QDir) -> bool:
        """Output types:

        + Assembly
        + Only wire frame
        """
        file_name = dir_str.filePath(_get_name(self.filename_edit) + '.slvs')
        if isfile(file_name) and self.warn_radio.isChecked():
            self.exist_warning(file_name)
            return False
        # Wire frame
        slvs2_frame(self.vpoints, self.v_to_slvs, file_name)
        # Open Solvespace by commend line if available
        cmd = which("solvespace")
        if cmd:
            Popen([cmd, file_name], stdout=DEVNULL, stderr=DEVNULL)
        if self.frame_radio.isChecked():
            self.accept()
            return False
        # Assembly
        vlinks: Dict[str, Set[int]] = {}
        for i, vpoint in enumerate(self.vpoints):
            for link in vpoint.links:
                if link in vlinks:
                    vlinks[link].add(i)
                else:
                    vlinks[link] = {i}
        for name, points in vlinks.items():
            # A part needs two joints at least
            if name == VLink.FRAME or len(points) < 2:
                continue
            file_name = dir_str.filePath(name + '.slvs')
            if isfile(file_name) and self.warn_radio.isChecked():
                self.exist_warning(file_name)
                return False
            slvs2_part([
                self.vpoints[i] for i in points
            ], self.link_radius.value(), self.hole_diameter.value(), file_name)
        return True


class DxfOutputDialog(OutputDialog):
    """Dialog for DXF format."""
    format_name = "DXF"
    format_icon = "dxf.png"
    format_suffix = ".dxf"
    assembly_description = ("The outline and holes of every moving link, laid "
                            "out side by side.")
    frame_description = "The center lines of the mechanism."

    def __init__(self, *args):
        """Type name: "DXF module"."""
        super(DxfOutputDialog, self).__init__(*args)
        # DXF version option
        version_label = QLabel("DXF version:", self)
        self.version_option = QComboBox(self)
        self.version_option.addItems(sorted((
            f"{name} - {DXF_VERSIONS_MAP[name]}" for name in DXF_VERSIONS
        ), key=lambda v: v.split()[-1]))
        self.version_option.setCurrentIndex(self.version_option.count() - 1)
        self.version_option.setSizePolicy(QSizePolicy.Expanding,
                                          QSizePolicy.Preferred)
        layout = QHBoxLayout()
        layout.addWidget(version_label)
        layout.addWidget(self.version_option)
        self.main_layout.insertLayout(3, layout)
        # Parts interval
        self.use_interval = QCheckBox("Gap between parts:", self)
        self.use_interval.setCheckState(Qt.Checked)
        self.use_interval.setSizePolicy(QSizePolicy.Fixed,
                                        QSizePolicy.Preferred)
        self.interval_option = QDoubleSpinBox(self)
        self.interval_option.setValue(10)
        self.interval_option.setSuffix(" mm")
        self.use_interval.stateChanged.connect(self.interval_option.setEnabled)
        layout = QHBoxLayout()
        layout.addWidget(self.use_interval)
        layout.addWidget(self.interval_option)
        layout.addItem(
            QSpacerItem(40, 20, QSizePolicy.Expanding, QSizePolicy.Preferred)
        )
        self.assembly_layout.insertLayout(3, layout)
        # Fixed frame
        self.frame_part_option = QCheckBox("Include the fixed frame", self)
        self.frame_part_option.setChecked(True)
        self.frame_part_option.setToolTip(
            "Add the plate that holds the fixed joints.\n"
            "Sliding joints are drawn as plain holes, not slots."
        )
        self.assembly_layout.insertWidget(4, self.frame_part_option)

    def do(self, dir_str: QDir) -> bool:
        """Output types:

        + Boundary
        + Frame
        """
        file_name = dir_str.filePath(_get_name(self.filename_edit) + '.dxf')
        if isfile(file_name) and self.warn_radio.isChecked():
            self.exist_warning(file_name)
            return False
        version = self.version_option.currentText().split()[0]
        if self.frame_radio.isChecked():
            # Frame
            dxf_frame(self.vpoints, self.v_to_slvs, version, file_name)
        elif self.assembly_radio.isChecked():
            # Boundary
            dxf_boundary(
                self.vpoints,
                self.link_radius.value(),
                self.hole_diameter.value(),
                self.interval_option.value()
                if self.use_interval.isChecked() else 0.,
                version,
                file_name,
                self.frame_part_option.isChecked()
            )
        return True
