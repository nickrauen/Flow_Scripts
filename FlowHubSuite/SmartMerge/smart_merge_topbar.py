# -*- coding: utf-8 -*-
"""
Merge Flow v1.0 - CUI & Top Bar Injection
Injects Merge Flow icon and button directly into:
1. 3ds Max Main Toolbar (via CUIX and live Qt toolbar)
2. Top Menu Bar (under 'Flow Scripts' or 'Scene Flow')
"""

import os
import sys
import glob
import xml.etree.ElementTree as ET

try:
    from PySide2 import QtWidgets, QtGui, QtCore
except ImportError:
    try:
        from PySide6 import QtWidgets, QtGui, QtCore
    except ImportError:
        QtWidgets = None


def inject_into_cuix():
    """Injects native MacroButton into 3ds Max CUIX files so it stays permanently on the Main Toolbar."""
    local_app = os.environ.get("LOCALAPPDATA", "")
    if not local_app:
        return

    patterns = [
        os.path.join(local_app, "Autodesk", "3dsMax", "*", "ENU", "en-US", "UI", "MaxStartUI.cuix"),
        os.path.join(local_app, "Autodesk", "3dsMax", "*", "ENU", "en-US", "UI", "Workspaces", "*.cuix"),
        os.path.join(local_app, "Autodesk", "3dsMax", "*", "ENU", "en-US", "UI", "Workspaces", "usersave", "*.cuix"),
        os.path.join(local_app, "Autodesk", "3dsMax", "*", "ENU", "en-US", "UI", "*.cuix"),
    ]

    for p in patterns:
        for cuix_path in glob.glob(p):
            try:
                with open(cuix_path, "r", encoding="utf-8-sig") as f:
                    content = f.read()
                tree = ET.fromstring(content)
                modified = False

                for w in tree.findall(".//Window"):
                    if w.attrib.get("name") == "Main Toolbar":
                        items = w.find("Items")
                        if items is not None:
                            existing = [it for it in items if "Merge_Flow" in it.attrib.get("actionID", "") or "Smart_Merge" in it.attrib.get("actionID", "")]
                            if existing:
                                for it in existing:
                                    it.attrib["tip"] = "Merge Flow v1.0 - Filtered .MAX Import by Layer & Block"
                                    it.attrib["label"] = "Merge Flow"
                                    it.attrib["imageName"] = "Merge_Flow"
                                    it.attrib["macroTypeID"] = "3"
                                    it.attrib["macroType"] = "MB_TYPE_ACTION"
                                    it.attrib["imageID"] = "-1"
                                    it.attrib["actionID"] = "Merge_Flow`Flow_Scripts"
                                    modified = True
                            else:
                                new_item = ET.Element("Item", {
                                    "typeID": "2",
                                    "type": "CTB_MACROBUTTON",
                                    "width": "0",
                                    "height": "0",
                                    "controlID": "0",
                                    "macroTypeID": "3",
                                    "macroType": "MB_TYPE_ACTION",
                                    "actionTableID": "647394",
                                    "imageID": "-1",
                                    "imageName": "Merge_Flow",
                                    "actionID": "Merge_Flow`Flow_Scripts",
                                    "tip": "Merge Flow v1.0 - Filtered .MAX Import by Layer & Block",
                                    "label": "Merge Flow"
                                })
                                items.append(new_item)
                                modified = True

                if modified:
                    xml_str = ET.tostring(tree, encoding="utf-8").decode("utf-8")
                    full_xml = '<?xml version="1.0" encoding="utf-8" ?>\r\n' + xml_str
                    with open(cuix_path, "w", encoding="utf-8-sig") as f:
                        f.write(full_xml)
                    print(f"[MergeFlow] Injected into CUIX: {cuix_path}")
            except Exception as e:
                print(f"[MergeFlow] Error processing {cuix_path}: {e}")


def inject_live_toolbar_button():
    """Injects button directly into active Main Toolbar in current 3ds Max session."""
    if not QtWidgets:
        return

    app = QtWidgets.QApplication.instance()
    if not app:
        return

    main_win = None
    try:
        import qtmax
        main_win = qtmax.GetQMaxMainWindow()
    except Exception:
        for w in app.topLevelWidgets():
            if "3ds Max" in w.windowTitle() or w.inherits("QMainWindow"):
                main_win = w
                break

    if not main_win:
        return

    # Find Main Toolbar
    for tb in main_win.findChildren(QtWidgets.QToolBar):
        tb_name = tb.windowTitle() or tb.objectName() or ""
        if "Main Toolbar" in tb_name or "Main" in tb_name or tb.findChildren(QtWidgets.QToolButton):
            # Check if button already exists
            existing_btn = tb.findChild(QtWidgets.QToolButton, "btn_merge_flow_toolbar")
            if not existing_btn:
                existing_btn = tb.findChild(QtWidgets.QToolButton, "btn_smart_merge_toolbar")
            if existing_btn:
                return

            btn = QtWidgets.QToolButton()
            btn.setObjectName("btn_merge_flow_toolbar")
            btn.setToolTip("Merge Flow v1.0 - Filtered .MAX Import by Layer & Block")
            btn.setCursor(QtCore.Qt.PointingHandCursor)

            # Icon
            icon_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
            icon_path = os.path.join(icon_dir, "Merge_Flow.png")
            if not os.path.exists(icon_path):
                icon_path = os.path.join(icon_dir, "Smart_Merge.png")

            if os.path.exists(icon_path):
                btn.setIcon(QtGui.QIcon(icon_path))
                btn.setIconSize(QtCore.QSize(24, 24))
            else:
                btn.setText("Merge Flow")

            btn.setStyleSheet("""
                QToolButton#btn_merge_flow_toolbar {
                    background-color: transparent;
                    border: 1px solid transparent;
                    border-radius: 3px;
                    padding: 2px;
                }
                QToolButton#btn_merge_flow_toolbar:hover {
                    background-color: rgba(84, 154, 166, 0.25);
                    border: 1px solid #549aa6;
                }
            """)

            def on_click():
                try:
                    cur_dir = os.path.dirname(os.path.abspath(__file__))
                    if cur_dir not in sys.path:
                        sys.path.insert(0, cur_dir)
                    import launcher
                    import importlib
                    importlib.reload(launcher)
                    launcher.launch()
                except Exception as ex:
                    print(f"[MergeFlow] Error opening: {ex}")

            btn.clicked.connect(on_click)
            tb.addWidget(btn)
            print("[MergeFlow] Live button injected into Main Toolbar!")
            break


def setup_topbar_and_cui():
    inject_into_cuix()
    inject_live_toolbar_button()


if __name__ == "__main__":
    setup_topbar_and_cui()
