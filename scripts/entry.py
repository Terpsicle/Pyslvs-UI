# -*- coding: utf-8 -*-
from pyslvs_ui.__main__ import _close_boot_splash, main

try:
    main()
except Exception:
    # The picture stays on top, so it would hide the error message
    _close_boot_splash()
    raise
