# -*- coding: utf-8 -*-
"""Flow Path Light - Isolated Master Launcher"""
import sys
import os
import importlib

current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

def show_ui():
    try:
        import flow_path_light_ui
        importlib.reload(flow_path_light_ui)
        return flow_path_light_ui.show_ui()
    except Exception as e:
        print(f"[FlowPathLight] Erro ao iniciar flow_path_light_ui: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__" or "pymxs" in sys.modules:
    show_ui()
