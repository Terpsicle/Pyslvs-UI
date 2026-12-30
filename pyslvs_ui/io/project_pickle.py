# -*- coding: utf-8 -*-

"""Pickle format processing function."""

__author__ = "Yuan Chang"
__copyright__ = "Copyright (C) 2016-2022"
__license__ = "AGPL"
__email__ = "pyslvs@gmail.com"

from typing import Any, Mapping
from io import BytesIO
from pickle import Unpickler, UnpicklingError, dumps, HIGHEST_PROTOCOL
from .format_editor import FormatEditor


class _DataUnpickler(Unpickler):
    """Read plain data only.

    A pickle file can name any function to be called when it is opened.
    Allow only what a saved project contains.
    """
    allowed = {
        ('pyslvs_ui.io.format_editor', 'ProjectFormat'),
        ('numpy', 'dtype'),
        ('numpy.core.multiarray', 'scalar'),
        ('numpy._core.multiarray', 'scalar'),
    }

    def find_class(self, module: str, name: str) -> Any:
        if (module, name) not in self.allowed:
            raise UnpicklingError(f"{module}.{name} is not allowed")
        return super(_DataUnpickler, self).find_class(module, name)


class PickleEditor(FormatEditor):
    """Pickle reader and writer."""

    def __init__(self, *args):
        super(PickleEditor, self).__init__(*args)

    def dump(self, data: Mapping[str, Any]) -> bytes:
        """Turn the project data into pickle bytes."""
        return dumps(data, HIGHEST_PROTOCOL)

    def parse(self, content: bytes) -> Any:
        """Read pickle bytes."""
        return _DataUnpickler(BytesIO(content)).load()
