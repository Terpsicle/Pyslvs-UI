# -*- coding: utf-8 -*-

"""Pyslvs-UI module."""

__version__ = "26.12.0"
__author__ = "Yuan Chang"
__copyright__ = "Copyright (C) 2016-2022"
__license__ = "AGPL"
__email__ = "pyslvs@gmail.com"
# The home of this modified version, see README.md
__url__ = "https://github.com/Terpsicle/Pyslvs-UI"
__original_url__ = "https://github.com/KmolYuan/Pyslvs-UI"

from warnings import warn
from pyslvs import __version__ as __kernel_version__

if __kernel_version__ != __version__:
    warn(Warning(f"Warning: Use kernel version {__kernel_version__}"))
