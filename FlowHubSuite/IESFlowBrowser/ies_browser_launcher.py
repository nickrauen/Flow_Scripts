# -*- coding: utf-8 -*-
"""IES Flow Browser - Isolated Master Launcher"""
import sys
import os
import importlib

try:
    from PySide6 import QtWidgets, QtCore, QtGui
except ImportError:
    try:
        from PySide2 import QtWidgets, QtCore, QtGui
    except ImportError:
        pass

current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

_ies_browser_window = None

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

def show_ies_browser():
    global _ies_browser_window
    try:
        app = QtWidgets.QApplication.instance()
        if not app:
            app = QtWidgets.QApplication(sys.argv)

        for widget in app.topLevelWidgets():
            if widget.objectName() in ("IESFlowBrowserWindow", "IESQuickBrowserWindow") or "IES Flow Browser" in widget.windowTitle():
                try:
                    widget.close()
                    widget.deleteLater()
                except Exception:
                    pass
        _ies_browser_window = None

        import ies_core
        importlib.reload(ies_core)
    except Exception as e:
        print(f"[IESFlowBrowser] Erro ao preparar ambiente: {e}")

    try:
        import ies_browser_ui
        importlib.reload(ies_browser_ui)

        parent = get_max_main_window()
        _ies_browser_window = ies_browser_ui.IESFlowBrowserUI(parent=parent)
        _ies_browser_window.show()
        _ies_browser_window.raise_()
        _ies_browser_window.activateWindow()
        print("[IESFlowBrowser] IES Flow Browser v1.0 inicializado com sucesso!")
        return _ies_browser_window
    except Exception as e:
        print(f"[IESFlowBrowser] Erro ao iniciar ies_browser_ui: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__" or "pymxs" in sys.modules:
    show_ies_browser()
