# -*- coding: utf-8 -*-
"""
================================================================================
Script:       flow_ai_cui_manager.py
Version:      1.21.5
Last Updated: 2026-11-24
Description:  CUI Manager oficial do Flow AI Tools.
              Injeta oficialmente o botão na Main Toolbar e garante a criação da
              toolbar dedicada em todos os arquivos CUIX ativos e do workspace.
================================================================================
"""
__version__ = "1.21.5"
SCRIPT_VERSION = "1.21.5"

import os
import glob
import xml.etree.ElementTree as ET

def register_flow_ai_tools(target_cuix=None):
    """
    Injeta o botão do Flow AI Tools nos arquivos .cuix do 3ds Max.
    Se target_cuix for informado (ex: vindo de cui.getConfigFile() no MAXScript),
    injeta prioritariamente nele, além de cobrir todos os arquivos de workspace do usuário.
    """
    local_app = os.environ.get("LOCALAPPDATA", "")

    # Atributos padrão do botão CTB_MACROBUTTON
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
        "imageName": "Flow_AI_Tools",
        "actionID": "Flow_AI_Tools`Flow Scripts",
        "tip": f"Flow AI Tools v{SCRIPT_VERSION}",
        "label": "Flow AI Tools"
    }

    files_to_update = set()

    # 1. Adiciona o arquivo ativo fornecido explicitamente pelo 3ds Max
    if target_cuix and os.path.exists(target_cuix):
        files_to_update.add(os.path.abspath(target_cuix))

    # 2. Busca abrangente por todos os arquivos CUIX relevantes no perfil do usuário
    if local_app:
        search_dirs = [
            os.path.join(local_app, "Autodesk", "3dsMax"),
        ]
        for sdir in search_dirs:
            if os.path.exists(sdir):
                for root, dirs, files in os.walk(sdir):
                    for f in files:
                        fl = f.lower()
                        if fl.endswith(".cuix") and ("workspace" in fl or "maxstart" in fl or "maxbackup" in fl):
                            files_to_update.add(os.path.abspath(os.path.join(root, f)))

    # Fallback para caminhos clássicos conhecidos se nada for encontrado
    if not files_to_update and local_app:
        patterns = [
            os.path.join(local_app, "Autodesk", "3dsMax", "*", "ENU", "en-US", "UI", "MaxStartUI.cuix"),
            os.path.join(local_app, "Autodesk", "3dsMax", "*", "ENU", "en-US", "UI", "Workspaces", "Workspace1.cuix"),
            os.path.join(local_app, "Autodesk", "3dsMax", "*", "ENU", "en-US", "UI", "Workspaces", "usersave", "Workspace1__usersave__.cuix"),
            os.path.join(local_app, "Autodesk", "3dsMax", "*", "ENU", "en-US", "UI", "Workspace1__usersave__.cuix"),
        ]
        for p in patterns:
            for cp in glob.glob(p):
                files_to_update.add(os.path.abspath(cp))

    success_count = 0
    for cuix_path in sorted(list(files_to_update)):
        try:
            with open(cuix_path, "r", encoding="utf-8-sig") as f:
                content = f.read()

            tree = ET.fromstring(content)
            modified = False

            # Injeta na Main Toolbar
            for w in tree.findall(".//Window"):
                if w.attrib.get("name") == "Main Toolbar":
                    items = w.find("Items")
                    if items is not None:
                        # Remove duplicatas existentes
                        for it in list(items):
                            aid = it.attrib.get("actionID", "")
                            img = it.attrib.get("imageName", "")
                            if "Flow_AI_Tools" in aid or "Flow_AI_Tools" in img:
                                items.remove(it)
                                modified = True

                        # Insere o botão na Main Toolbar
                        new_it = ET.Element("Item", item_attrib)
                        items.append(new_it)
                        modified = True

            # Garante também a existência de Window com Toolbar dedicada 'Flow AI Tools'
            # para que apareça em Customize User Interface > Toolbars e possa ser acoplada ou flutuada
            has_dedicated_tb = False
            for w in tree.findall(".//Window"):
                if w.attrib.get("name") in ["Flow AI Tools", "Flow AI Tools"]:
                    has_dedicated_tb = True
                    break

            if not has_dedicated_tb:
                windows_container = tree.find(".//Windows")
                if windows_container is None:
                    windows_container = tree

                tb_window = ET.SubElement(windows_container, "Window", {
                    "objectName": "Flow AI Tools",
                    "name": "Flow AI Tools",
                    "type": "T",
                    "cType": "1",
                    "toolbarRows": "1"
                })
                tb_items = ET.SubElement(tb_window, "Items")
                ET.SubElement(tb_items, "Item", item_attrib)
                modified = True

            if modified:
                xml_str = ET.tostring(tree, encoding="utf-8").decode("utf-8")
                full_xml = '<?xml version="1.0" encoding="utf-8" ?>\r\n' + xml_str
                with open(cuix_path, "w", encoding="utf-8-sig") as f:
                    f.write(full_xml)
                print(f"[CUIX] Injetado com sucesso em: {cuix_path}")
                success_count += 1
        except Exception as e:
            print(f"[CUIX] Aviso ao processar {cuix_path}: {e}")

    return success_count > 0

if __name__ == "__main__":
    register_flow_ai_tools()
