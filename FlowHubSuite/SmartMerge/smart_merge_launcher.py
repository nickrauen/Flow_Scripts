# -*- coding: utf-8 -*-
"""Merge Flow (Smart Merge) - Isolated Master Launcher"""
import sys
import os
import importlib

current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

def show_smart_merge():
    try:
        import smart_merge_ui
        importlib.reload(smart_merge_ui)
        return smart_merge_ui.show_smart_merge()
    except Exception as e:
        print(f"[MergeFlow] Erro ao iniciar smart_merge_ui: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__" or "pymxs" in sys.modules:
    show_smart_merge()
