# -*- coding: utf-8 -*-
"""
Vector Flow 1.0 - CUI Manager
Injeta oficialmente o botão do Vector Flow 1.0 na Main Toolbar de todos os workspaces do 3ds Max.
"""

import os
import glob
import xml.etree.ElementTree as ET


def register_vector_flow():
    local_app = os.environ.get("LOCALAPPDATA", "")
    if not local_app:
        return False

    # Item oficial para a Main Toolbar no CUIX
    item_attrib = {
        "typeID": "2",
        "type": "CTB_MACROBUTTON",
        "width": "0",
        "height": "0",
        "controlID": "0",
        "macroTypeID": "3",
        "macroType": "MB_TYPE_ACTION",
        "actionTableID": "647394",
        "imageID": "-1",
        "imageName": "VectorFlow",
        "actionID": "VectorFlow`Flow_Scripts",
        "tip": "Vector Flow 1.0: Vector & Image to Splines",
        "label": "Vector Flow"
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
                if btn.objectName() in ["btn_vector_flow", "btn_image_to_spline"]:
                    btn.setVisible(False)
                    btn.setParent(None)
                    btn.deleteLater()
    except Exception:
        pass

    success_any = False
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
                            # Remove duplicatas e versões legadas
                            for it in list(items):
                                a_id = it.attrib.get("actionID", "")
                                img = it.attrib.get("imageName", "")
                                if (
                                    "VectorFlow" in a_id
                                    or "ImageToSpline" in a_id
                                    or "Vector_to_Spline" in a_id
                                    or "Vector_to_Spline" in img
                                    or "VectorFlow" in img
                                ):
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
                    success_any = True
            except Exception as e:
                print(f"[CUIX] Erro ao gravar {cuix_path}: {e}")

    return success_any


if __name__ == "__main__":
    register_vector_flow()
