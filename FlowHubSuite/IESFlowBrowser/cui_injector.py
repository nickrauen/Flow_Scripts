# -*- coding: utf-8 -*-
"""
IES Flow Browser - Direct CUI XML Toolbar Injector
Injects the native MacroButton directly into 3ds Max CUI configuration files (.cuix)
for the active workspace and usersave, making the button appear automatically upon drag & drop!
"""

import os
import glob
import xml.etree.ElementTree as ET


def inject_cui_button():
    """
    Inserts or updates the IES Flow Browser item in the 3ds Max Main Toolbar
    inside MaxStartUI.cuix and Workspace1.cuix files.
    """
    local_app = os.environ.get("LOCALAPPDATA", "")
    if not local_app:
        return False

    patterns = [
        os.path.join(local_app, "Autodesk", "3dsMax", "*", "ENU", "en-US", "UI", "MaxStartUI.cuix"),
        os.path.join(local_app, "Autodesk", "3dsMax", "*", "ENU", "en-US", "UI", "Workspaces", "Workspace1.cuix"),
        os.path.join(local_app, "Autodesk", "3dsMax", "*", "ENU", "en-US", "UI", "Workspaces", "usersave", "Workspace1__usersave__.cuix"),
    ]

    action_id = "IES_Flow_Browser`Flow_Scripts"
    image_name = "IES_Flow_Browser"
    tip = "IES Flow Browser v1.0: Visual IES Library & Instant Assignment"
    label = "IES Flow Browser"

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
                            existing = [
                                it for it in items
                                if "IES_Flow_Browser" in it.attrib.get("actionID", "")
                                or "IES_Quick_Browser" in it.attrib.get("actionID", "")
                            ]
                            if existing:
                                for it in existing:
                                    it.attrib["tip"] = tip
                                    it.attrib["label"] = label
                                    it.attrib["imageName"] = image_name
                                    it.attrib["actionID"] = action_id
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
                                    "imageName": image_name,
                                    "actionID": action_id,
                                    "tip": tip,
                                    "label": label
                                })
                                items.append(new_item)
                                modified = True

                if modified:
                    xml_str = ET.tostring(tree, encoding="utf-8").decode("utf-8")
                    full_xml = '<?xml version="1.0" encoding="utf-8" ?>\r\n' + xml_str
                    with open(cuix_path, "w", encoding="utf-8-sig") as f:
                        f.write(full_xml)
                    success_any = True
            except Exception as e:
                print(f"[IESFlowBrowser] CUI inject error on {cuix_path}: {e}")

    return success_any


if __name__ == "__main__":
    inject_cui_button()
