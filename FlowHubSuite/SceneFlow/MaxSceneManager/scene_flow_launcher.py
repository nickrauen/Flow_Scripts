# -*- coding: utf-8 -*-
"""
================================================================================
Scene Flow - Master Launcher (Namespaced)
Version:      2.0.0
Author:       Nick Rauen (2026)
================================================================================
"""
__version__ = "2.0"
SCRIPT_VERSION = "2.0"

import sys
import os
import importlib

current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

try:
    from PySide6 import QtWidgets, QtCore
except ImportError:
    from PySide2 import QtWidgets, QtCore

_scene_manager_window = None

def get_max_main_window():
    try:
        import qtmax
        return qtmax.GetQMaxMainWindow()
    except Exception:
        pass
    app = QtWidgets.QApplication.instance()
    if app:
        for widget in app.topLevelWidgets():
            if "3ds Max" in widget.windowTitle() or widget.inherits("QMainWindow"):
                return widget
    return None

def show_scene_manager():
    global _scene_manager_window
    app = QtWidgets.QApplication.instance()
    if not app:
        app = QtWidgets.QApplication(sys.argv)

    for widget in app.topLevelWidgets():
        if widget.objectName() in ("PulzeSceneManagerWindow", "SceneFlowWindow") or "Scene Flow" in widget.windowTitle() or "Scene Manager" in widget.windowTitle():
            try:
                widget.close()
                widget.deleteLater()
            except Exception:
                pass
    _scene_manager_window = None

    # Recarrega modulos com namespace proprio
    try:
        import scene_flow_core
        importlib.reload(scene_flow_core)
    except Exception as e:
        print(f"[SceneFlow] Erro ao recarregar scene_flow_core: {e}")

    try:
        import scene_flow_ui
        importlib.reload(scene_flow_ui)
    except Exception as e:
        print(f"[SceneFlow] Erro ao recarregar scene_flow_ui: {e}")

    parent = get_max_main_window()
    _scene_manager_window = scene_flow_ui.PulzeSceneManagerUI(parent=parent)
    _scene_manager_window.show()
    _scene_manager_window.raise_()
    _scene_manager_window.activateWindow()
    print("[SceneFlow] Scene Flow v2.0 inicializado com sucesso!")
    return _scene_manager_window

if __name__ == "__main__" or "pymxs" in sys.modules:
    show_scene_manager()
