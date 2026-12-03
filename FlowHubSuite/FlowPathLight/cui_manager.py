# -*- coding: utf-8 -*-
"""
Flow Path Light 1.0 - CUI Manager
Injeta oficialmente o botão do Flow Path Light 1.0 na Main Toolbar de todos os workspaces do 3ds Max.
"""

import os
import glob
import xml.etree.ElementTree as ET

def register_flow_path_light():
    local_app = os.environ.get("LOCALAPPDATA", "")
    if not local_app:
        return

    # Item oficial para a Main Toolbar no CUIX
    item_attrib = {
        "typeID": "2",
        "type": "CTB_MACROBUTTON",
        "width": "0",
        "height": "0",
        "controlID": "0",
        "macroTypeID": "4",
        "macroType": "MB_TYPE_ACTION_CUSTOM",
        "actionTableID": "647394",
        "imageID": "0",
        "imageName": "FlowPathLight",
        "actionID": "FlowPathLight`Flow_Scripts",
        "tip": "Flow Path Light 1.0: Corona Light Adaptive Array",
        "label": "Flow Path Light"
    }

    patterns = [
        os.path.join(local_app, "Autodesk", "3dsMax", "*", "ENU", "en-US", "UI", "MaxStartUI.cuix"),
        os.path.join(local_app, "Autodesk", "3dsMax", "*", "ENU", "en-US", "UI", "Workspaces", "Workspace1.cuix"),
        os.path.join(local_app, "Autodesk", "3dsMax", "*", "ENU", "en-US", "UI", "Workspaces", "usersave", "Workspace1__usersave__.cuix"),
        os.path.join(local_app, "Autodesk", "3dsMax", "*", "ENU", "en-US", "UI", "Workspace1__usersave__.cuix"),
    ]

    # Limpar qualquer botão temporário Qt avulso caso esteja na memória
    try:
        import qtmax
        from PySide2 import QtWidgets
        main_win = qtmax.GetQMaxMainWindow()
        if main_win:
            for btn in main_win.findChildren(QtWidgets.QToolButton):
                if btn.objectName() in ["btn_corona_path_light", "btn_flow_path_light"]:
                    btn.setVisible(False)
                    btn.setParent(None)
                    btn.deleteLater()
    except Exception:
        pass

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
                            # Remove duplicatas
                            for it in list(items):
                                if "FlowPathLight" in it.attrib.get("actionID", "") or "FlowPathLight" in it.attrib.get("imageName", ""):
                                    items.remove(it)
                                    modified = True
                            
                            # Adiciona no final da Main Toolbar
                            new_it = ET.Element("Item", item_attrib)
                            items.append(new_it)
                            modified = True
                if modified:
                    xml_str = ET.tostring(tree, encoding="utf-8").decode("utf-8")
                    full_xml = '<?xml version="1.0" encoding="utf-8" ?>\r\n' + xml_str
                    with open(cuix_path, "w", encoding="utf-8-sig") as f:
                        f.write(full_xml)
                    print(f"[CUIX] Injetado oficialmente em: {cuix_path}")
            except Exception as e:
                print(f"[CUIX] Erro ao gravar {cuix_path}: {e}")

if __name__ == "__main__":
    register_flow_path_light()
