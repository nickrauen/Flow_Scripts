# -*- coding: utf-8 -*-
"""
Cleanup script to remove loose Qt buttons and stop unwanted background timers in 3ds Max.
"""
import sys

try:
    from PySide2 import QtWidgets, QtCore
except ImportError:
    try:
        from PySide6 import QtWidgets, QtCore
    except ImportError:
        QtWidgets = None

if QtWidgets:
    app = QtWidgets.QApplication.instance()
    if app:
        # 1. Stop and remove persistent QTimer
        for attr in ['_scene_flow_ui_timer', '_scene_manager_ui_timer', '_sf_timer']:
            timer = getattr(app, attr, None)
            if timer is not None:
                try:
                    timer.stop()
                    timer.deleteLater()
                    delattr(app, attr)
                    print(f"[Cleanup] Removed timer {attr}")
                except Exception as e:
                    print(f"[Cleanup] Error removing {attr}: {e}")

        # 2. Get 3ds Max Main Window
        main_win = None
        try:
            import qtmax
            main_win = qtmax.GetQMaxMainWindow()
        except Exception:
            for w in app.topLevelWidgets():
                if "3ds Max" in w.windowTitle() or w.inherits("QMainWindow"):
                    main_win = w
                    break

        if main_win:
            # 3. Remove loose QAction from menuBar
            menubar = main_win.menuBar()
            if menubar:
                for act in list(menubar.actions()):
                    obj_name = act.objectName() or ""
                    txt = act.text() or ""
                    if obj_name in ["act_top_scene_flow", "act_top_scene_manager"] or \
                       "Scene Flow" in txt or "Scene Manager" in txt:
                        menubar.removeAction(act)
                        print(f"[Cleanup] Removed loose menuBar QAction: {txt} (objectName: {obj_name})")

            # 4. Remove loose QToolButtons from Toolbars
            for tb in main_win.findChildren(QtWidgets.QToolBar):
                for b in tb.findChildren(QtWidgets.QToolButton):
                    obj_name = b.objectName() or ""
                    if obj_name in ["btn_scene_manager_main", "btn_scene_flow_main", "btn_scene_flow"]:
                        b.setVisible(False)
                        b.setParent(None)
                        b.deleteLater()
                        print(f"[Cleanup] Removed loose QToolButton: {obj_name}")
                for act in list(tb.actions()):
                    obj_name = act.objectName() or ""
                    if obj_name in ["act_tb_scene_flow", "act_tb_scene_manager"]:
                        tb.removeAction(act)
                        print(f"[Cleanup] Removed loose toolbar QAction: {obj_name}")

print("[Cleanup] Loose Qt buttons removed successfully.")
