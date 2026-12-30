# -*- coding: utf-8 -*-

"""YAML format processing function."""

__author__ = "Yuan Chang"
__copyright__ = "Copyright (C) 2016-2022"
__license__ = "AGPL"
__email__ = "pyslvs@gmail.com"

from typing import Any, Mapping
from numpy import floating, integer
from yaml import safe_load, safe_dump
from yaml.error import YAMLError
from yaml.representer import SafeRepresenter
from qtpy.QtWidgets import QMessageBox
from .format_editor import FormatEditor, ProjectFormat

# Write numpy numbers as plain numbers
SafeRepresenter.add_multi_representer(
    floating, lambda dumper, v: dumper.represent_float(float(v)))
SafeRepresenter.add_multi_representer(
    integer, lambda dumper, v: dumper.represent_int(int(v)))


class YamlEditor(FormatEditor):
    """YAML reader and writer."""

    def __init__(self, *args):
        super(YamlEditor, self).__init__(*args)

    @staticmethod
    def test(file_name: str) -> bool:
        """Test the file is valid."""
        with open(file_name, 'r', encoding='utf-8') as f:
            try:
                yaml_script = f.read()
                safe_load(yaml_script)
            except (OSError, UnicodeError, YAMLError):
                return False
            else:
                return True

    def dump(self, data: Mapping[str, Any]) -> bytes:
        """Turn the project data into YAML text."""
        # Without a line limit the compressed style is a single line
        compressed = self.prefer.file_type_option == ProjectFormat.C_YAML
        return safe_dump(
            data,
            default_flow_style=compressed,
            width=float('inf') if compressed else 80,
            sort_keys=False
        ).encode('utf-8')

    def load(self, file_name: str) -> None:
        """Load a YAML file."""
        with open(file_name, 'r', encoding='utf-8') as f:
            yaml_script = f.read()
        try:
            data = safe_load(yaml_script)
        except (OSError, UnicodeError, YAMLError) as e:
            QMessageBox.warning(self._parent, "Loader Error", f"{e}")
            return
        self.load_data(file_name, data)
