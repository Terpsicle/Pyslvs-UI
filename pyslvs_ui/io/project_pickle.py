# -*- coding: utf-8 -*-

"""Pickle format processing function."""

__author__ = "Yuan Chang"
__copyright__ = "Copyright (C) 2016-2022"
__license__ = "AGPL"
__email__ = "pyslvs@gmail.com"

from typing import Any, Mapping
from pickle import loads, dumps, HIGHEST_PROTOCOL
from .format_editor import FormatEditor


class PickleEditor(FormatEditor):
    """Pickle reader and writer."""

    def __init__(self, *args):
        super(PickleEditor, self).__init__(*args)

    def dump(self, data: Mapping[str, Any]) -> bytes:
        """Turn the project data into pickle bytes."""
        return dumps(data, HIGHEST_PROTOCOL)

    def parse(self, content: bytes) -> Any:
        """Read pickle bytes."""
        return loads(content)
