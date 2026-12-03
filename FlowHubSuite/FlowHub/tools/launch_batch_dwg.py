# -*- coding: utf-8 -*-
import os
import sys

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
if TOOLS_DIR not in sys.path:
    sys.path.insert(0, TOOLS_DIR)

import batch_importers_ui
batch_importers_ui.show_batch_dwg_ui()
