# -*- coding: utf-8 -*-
"""
================================================================================
Flow Hub - CUI Manager (Robust CUIX Toolbar Manager)
Author: Nick Rauen (2026)
Category: Flow_Scripts
================================================================================
"""

import os
import sys
import glob
import xml.etree.ElementTree as ET

LOOSE_KEYWORDS = [
    "batchdwg", "batchfbx", "batch_dwg", "batch_fbx",
    "corona_sceneflow", "sceneflow", "scene_flow",
    "corona_scenemanager", "scenemanager", "scene_manager",
    "flowpathlight", "flow_path_light", "flow_viewport_led",
    "mergeflow", "merge_flow", "smartmerge", "smart_merge",
    "vectorflow", "vector_flow",
    "iesflowbrowser", "ies_flow_browser"
]

LOOSE_PHRASES = [
    "batch dwg", "batch fbx", "scene flow", "scene manager",
    "flow path light", "merge flow", "vector flow",
    "ies flow browser"
]

FLOW_HUB_ITEM_ATTRIB = {
    "typeID": "2",
    "type": "CTB_MACROBUTTON",
    "width": "0",
    "height": "0",
    "controlID": "0",
    "macroTypeID": "4",
    "macroType": "MB_TYPE_ACTION_CUSTOM",
    "actionTableID": "647394",
    "imageID": "0",
    "imageName": "FlowHub",
    "actionID": "FlowHub`Flow_Scripts",
    "tip": "Flow Hub v1.0.1 • Central Oficial de Scripts Flow",
    "label": "Flow Hub"
}


def is_loose_action(item):
    """Verifica se um item da toolbar e um script avulso que deve ser retirado."""
    act_id = (item.get("actionID") or "").lower().strip()
    tip = (item.get("tip") or "").lower().strip()
    label = (item.get("label") or "").lower().strip()
    img_name = (item.get("imageName") or "").lower().strip()

    # Flow Hub principal nunca deve ser removido
    if "flowhub" in act_id or "flowhub" in img_name:
        return False

    # 1. Verifica keywords no imageName
    if img_name in [
        "scenemanager", "sceneflow", "scene_flow",
        "flowpathlight", "flow_path_light",
        "smartmerge", "mergeflow",
        "vectorflow", "iesflowbrowser",
        "batchfbx", "batchdwg"
    ]:
        return True

    # 2. Verifica keywords na actionID
    for kw in LOOSE_KEYWORDS:
        if kw in act_id:
            return True

    # 3. Verifica categorias especificas do Flow ou Corona Tools legadas
    if "`" in act_id:
        parts = act_id.split("`", 1)
        name = parts[0].strip()
        cat = parts[1].strip()
        if cat in ["flow tools", "flow_scripts", "flowtools", "flow", "corona tools"]:
            if name != "flowhub":
                for kw in LOOSE_KEYWORDS:
                    if kw in name:
                        return True
                if "scene" in name or "merge" in name or "light" in name or "vector" in name or "ies" in name or "batch" in name:
                    return True

    # 4. Verifica tooltips ou labels
    for phrase in LOOSE_PHRASES:
        if phrase in tip or phrase in label:
            return True

    return False


def get_cuix_files():
    local_app = os.environ.get("LOCALAPPDATA", "")
    if not local_app:
        return []

    patterns = [
        os.path.join(local_app, "Autodesk", "3dsMax", "*", "ENU", "en-US", "UI", "Workspaces", "usersave", "*.cuix"),
        os.path.join(local_app, "Autodesk", "3dsMax", "*", "ENU", "en-US", "UI", "Workspaces", "*.cuix"),
        os.path.join(local_app, "Autodesk", "3dsMax", "*", "ENU", "en-US", "UI", "MaxStartUI.cuix"),
        os.path.join(local_app, "Autodesk", "3dsMax", "*", "ENU", "en-US", "UI", "MaxBackupUI.cuix"),
        os.path.join(local_app, "Autodesk", "3dsMax", "*", "ENU", "en-US", "UI", "*.cuix"),
    ]
    files = []
    for p in patterns:
        for f in glob.glob(p):
            if os.path.exists(f) and f not in files:
                files.append(f)
    return files


def cleanup_legacy_startup_scripts():
    """Remove scripts legados que reinjetavam botoes avulsos do Scene Flow / Scene Manager."""
    local_app = os.environ.get("LOCALAPPDATA", "")
    if local_app:
        patterns = [
            os.path.join(local_app, "Autodesk", "3dsMax", "*", "ENU", "scripts", "startup", "Scene_Manager_TopBar.py"),
            os.path.join(local_app, "Autodesk", "3dsMax", "*", "ENU", "scripts", "startup", "Scene_Flow_Startup.ms"),
        ]
        for p in patterns:
            for f in glob.glob(p):
                try:
                    os.remove(f)
                    print(f"[CUI Manager] Removido script legado do startup: {f}")
                except Exception as e:
                    print(f"[CUI Manager] Nao foi possivel remover {f}: {e}")

    # Desativa pacote legado em ApplicationPlugins se presente
    app_plugins = r"C:\ProgramData\Autodesk\ApplicationPlugins\SceneFlow"
    if os.path.exists(app_plugins):
        pkg_xml = os.path.join(app_plugins, "PackageContents.xml")
        pkg_xml_disabled = os.path.join(app_plugins, "PackageContents.xml.disabled")
        if os.path.exists(pkg_xml):
            try:
                if os.path.exists(pkg_xml_disabled):
                    os.remove(pkg_xml_disabled)
                os.rename(pkg_xml, pkg_xml_disabled)
                print(f"[CUI Manager] Desativado PackageContents.xml do SceneFlow legado em ApplicationPlugins.")
            except Exception as e:
                print(f"[CUI Manager] Nao foi possivel desativar PackageContents.xml: {e}")


def update_toolbar_in_cuix():
    """
    Atualiza todos os CUIX do 3ds Max:
    1. Remove qualquer botao avulso (DWG, FBX, Scene Flow antigo, etc).
    2. Garante EXATAMENTE 1 botao do Flow Hub na Main Toolbar.
    3. Remove duplicidades do Flow Hub.
    4. Remove toolbar dedicada 'Flow Hub' para evitar criacao de linha extra/abaixo.
    """
    cuix_files = get_cuix_files()
    modified_count = 0

    for cuix_path in cuix_files:
        try:
            tree = ET.parse(cuix_path)
            root = tree.getroot()
            modified = False

            # Processa Main Toolbar
            for win in root.iter("Window"):
                w_name = win.get("name") or win.get("objectName") or ""
                if "Main Toolbar" in w_name:
                    items_elem = win.find("Items")
                    if items_elem is None:
                        items_elem = ET.SubElement(win, "Items")

                    items = list(items_elem)
                    insert_idx = -1
                    flow_hub_seen = False
                    to_remove = []

                    for i, item in enumerate(items):
                        act_id = (item.get("actionID") or "").lower().strip()

                        if is_loose_action(item):
                            if insert_idx == -1:
                                insert_idx = i
                            to_remove.append(item)
                            print(f"[CUI Manager] Removendo botao avulso: {act_id} de {os.path.basename(cuix_path)}")
                        elif "flowhub`flow_scripts" in act_id or "flowhub" in act_id:
                            if flow_hub_seen:
                                # Duplicata detectada, remove!
                                to_remove.append(item)
                                print(f"[CUI Manager] Removendo Flow Hub duplicado de {os.path.basename(cuix_path)}")
                            else:
                                flow_hub_seen = True

                    if to_remove:
                        for it in to_remove:
                            items_elem.remove(it)
                        modified = True

                    # Se nao tem Flow Hub na toolbar principal, insere 1 unico
                    if not flow_hub_seen:
                        new_item = ET.Element("Item", attrib=FLOW_HUB_ITEM_ATTRIB)
                        # Tenta inserir logo apos ElephantSkin se existir
                        es_idx = -1
                        for idx, it in enumerate(items_elem):
                            if "elephantskin" in (it.get("actionID") or "").lower():
                                es_idx = idx
                                break

                        if es_idx != -1:
                            items_elem.insert(es_idx + 1, new_item)
                        elif insert_idx != -1 and insert_idx < len(items_elem):
                            items_elem.insert(insert_idx, new_item)
                        else:
                            items_elem.append(new_item)
                        modified = True
                        print(f"[CUI Manager] Inserido botao unico Flow Hub na Main Toolbar de {os.path.basename(cuix_path)}")

            # Remove qualquer toolbar dedicada 'Flow Hub' em CUIWindows para não criar linha extra abaixo
            cui_windows = root.find("CUIWindows")
            if cui_windows is not None:
                to_remove_win = []
                for win in list(cui_windows):
                    if win.get("name") == "Flow Hub" or win.get("objectName") == "Flow Hub":
                        to_remove_win.append(win)
                if to_remove_win:
                    for win in to_remove_win:
                        cui_windows.remove(win)
                        print(f"[CUI Manager] Removida toolbar dedicada 'Flow Hub' de {os.path.basename(cuix_path)}")
                    modified = True

            if modified:
                tree.write(cuix_path, encoding="utf-8", xml_declaration=True)
                modified_count += 1
                print(f"[CUI Manager] Salvo: {cuix_path}")

        except Exception as e:
            print(f"[CUI Manager] Erro ao processar {cuix_path}: {e}")

    return modified_count


def clean_qt_toolbar_buttons():
    """Remove quaisquer barras e botoes redundantes injetados via Qt para evitar duplicidade ou linha extra."""
    try:
        try:
            from PySide6 import QtWidgets
        except ImportError:
            from PySide2 import QtWidgets

        import qtmax
        main_win = qtmax.GetQMaxMainWindow()
        if not main_win:
            return False

        for tb in main_win.findChildren(QtWidgets.QToolBar):
            if tb.windowTitle() == "Flow Hub" or tb.objectName() == "Flow Hub":
                tb.setVisible(False)
                tb.setParent(None)
                tb.deleteLater()
                print("[CUI Manager] Toolbar Qt 'Flow Hub' redundante removida.")
            elif tb.windowTitle() == "Main Toolbar" or tb.objectName() == "Main Toolbar":
                for child in tb.findChildren(QtWidgets.QToolButton):
                    obj_n = child.objectName() or ""
                    if obj_n in ["FlowHubLiveToolbarBtn", "btn_scene_manager_main", "btn_scene_flow_main", "btn_scene_flow"]:
                        child.setVisible(False)
                        child.setParent(None)
                        child.deleteLater()
                        print(f"[CUI Manager] Botao Qt redundante removido: {obj_n}")
        return True
    except Exception:
        return False


def register_flow_hub():
    """Executa a higienizacao dos CUIX e limpa redundancias do Qt e scripts de startup legados."""
    cleanup_legacy_startup_scripts()
    c = update_toolbar_in_cuix()
    clean_qt_toolbar_buttons()
    return c


if __name__ == "__main__":
    try:
        register_flow_hub()
    except Exception as e:
        print(f"[CUI Manager] Erro na execucao: {e}")
