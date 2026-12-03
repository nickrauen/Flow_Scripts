# -*- coding: utf-8 -*-
"""
Scene Manager - Official CUI Manager & Qt Cleanup
Garante o registro oficial no CUI (Custom User Interface) nativo do 3ds Max 2024+,
removendo qualquer botão ou ação avulsa do Qt da Menu Bar e Toolbars.
"""

import os
import sys
import xml.etree.ElementTree as ET
import glob

try:
    from PySide2 import QtWidgets, QtCore, QtGui
except ImportError:
    try:
        from PySide6 import QtWidgets, QtCore, QtGui
    except ImportError:
        QtWidgets = None


def find_base_dir():
    """Localiza o diretório base do MaxSceneManager dinamicamente em qualquer máquina."""
    curr = os.path.dirname(os.path.abspath(__file__))
    if os.path.exists(os.path.join(curr, "launcher.py")):
        return curr
    if os.path.exists(os.path.join(curr, "MaxSceneManager", "launcher.py")):
        return os.path.join(curr, "MaxSceneManager")

    # Verifica UserScripts do 3ds Max
    try:
        import pymxs
        user_scripts = pymxs.runtime.getDir(pymxs.runtime.Name("userScripts"))
        for sub in [os.path.join("SceneFlow", "MaxSceneManager"), "MaxSceneManager", "SceneFlow"]:
            cand = os.path.join(user_scripts, sub)
            if os.path.exists(os.path.join(cand, "launcher.py")):
                return cand
    except Exception:
        pass

    # Caminho fallback desenvolvimento
    dev_path = r"c:\Users\Nick\Documents\Antigravity\Scripts\MaxSceneManager"
    if os.path.exists(dev_path):
        return dev_path

    return curr


BASE_DIR = find_base_dir()
LAUNCHER_PATH = os.path.join(BASE_DIR, "launcher.py")


def remove_loose_qt_buttons():
    """Remove qualquer botão ou ação avulsa injetada via Qt na Menu Bar ou Toolbars."""
    if not QtWidgets:
        return

    app = QtWidgets.QApplication.instance()
    if not app:
        return

    # 1. Encerra e remove timers persistentes
    for attr in ["_scene_flow_ui_timer", "_scene_manager_ui_timer", "_sf_timer"]:
        timer = getattr(app, attr, None)
        if timer is not None:
            try:
                timer.stop()
                timer.deleteLater()
                delattr(app, attr)
                print(f"[SceneManager] Timer persistente '{attr}' desativado.")
            except Exception:
                pass

    # 2. Localiza a janela principal do 3ds Max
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

    # 3. Remove ações avulsas injetadas na Menu Bar nativa
    menubar = main_win.menuBar()
    if menubar:
        for act in list(menubar.actions()):
            obj_name = act.objectName() or ""
            txt = (act.text() or "").strip()
            if obj_name in ["act_top_scene_flow", "act_top_scene_manager"] or \
               txt in ["Scene Flow", "🎬 Scene Flow", "Scene Manager", "🎬 Scene Manager"]:
                menubar.removeAction(act)
                print(f"[SceneManager] Botão avulso do Qt removido da Menu Bar: '{txt}'")

    # 4. Remove widgets avulsos das Toolbars
    for tb in main_win.findChildren(QtWidgets.QToolBar):
        for b in tb.findChildren(QtWidgets.QToolButton):
            obj_name = b.objectName() or ""
            if obj_name in ["btn_scene_manager_main", "btn_scene_flow_main", "btn_scene_flow"]:
                b.setVisible(False)
                b.setParent(None)
                b.deleteLater()
                print(f"[SceneManager] Botão avulso do Qt removido da Toolbar: '{obj_name}'")

        for act in list(tb.actions()):
            obj_name = act.objectName() or ""
            if obj_name in ["act_tb_scene_flow", "act_tb_scene_manager"]:
                tb.removeAction(act)
                print(f"[SceneManager] Ação avulsa do Qt removida da Toolbar: '{obj_name}'")


def ensure_cui_button():
    """Garante o registro oficial do botão nativo do Scene Manager nos arquivos CUI (.cuix) do 3ds Max."""
    try:
        local_app = os.environ.get("LOCALAPPDATA", "")
        if not local_app:
            return

        patterns = [
            os.path.join(local_app, "Autodesk", "3dsMax", "*", "ENU", "en-US", "UI", "MaxStartUI.cuix"),
            os.path.join(local_app, "Autodesk", "3dsMax", "*", "ENU", "en-US", "UI", "Workspaces", "Workspace1.cuix"),
            os.path.join(local_app, "Autodesk", "3dsMax", "*", "ENU", "en-US", "UI", "Workspaces", "usersave", "Workspace1__usersave__.cuix"),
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
                                # Verifica se já existe um botão de Scene Manager ou Scene Flow
                                existing_items = [
                                    it for it in items 
                                    if "Corona_SceneManager" in it.attrib.get("actionID", "") or "Corona_SceneFlow" in it.attrib.get("actionID", "") or "Scene_Flow" in it.attrib.get("actionID", "")
                                ]
                                if existing_items:
                                    # Atualiza para o padrão oficial v1.0.8 e categoria Flow_Scripts
                                    for it in existing_items:
                                        it.attrib["tip"] = "Scene Flow v1.0.8: Câmeras, Sol, Aspecto, Layers e Overrides"
                                        it.attrib["label"] = "Scene Flow"
                                        it.attrib["imageName"] = "SceneFlow"
                                        it.attrib["actionID"] = "Corona_SceneFlow`Flow_Scripts"
                                        modified = True
                                else:
                                    new_item = ET.Element("Item", {
                                        "typeID": "2",
                                        "type": "CTB_MACROBUTTON",
                                        "width": "0",
                                        "height": "0",
                                        "controlID": "0",
                                        "macroTypeID": "4",
                                        "macroType": "MB_TYPE_ACTION_CUSTOM",
                                        "actionTableID": "647394",
                                        "imageID": "0",
                                        "imageName": "SceneFlow",
                                        "actionID": "Corona_SceneFlow`Flow_Scripts",
                                        "tip": "Scene Flow v1.0.8: Câmeras, Sol, Aspecto, Layers e Overrides",
                                        "label": "Scene Flow"
                                    })
                                    items.append(new_item)
                                    modified = True
                    if modified:
                        xml_str = ET.tostring(tree, encoding="utf-8").decode("utf-8")
                        full_xml = '<?xml version="1.0" encoding="utf-8" ?>\r\n' + xml_str
                        with open(cuix_path, "w", encoding="utf-8-sig") as f:
                            f.write(full_xml)
                        print(f"[SceneManager] Registro CUI oficial atualizado em: {cuix_path}")
                except Exception as ex:
                    print(f"[SceneManager] Erro ao atualizar CUI {cuix_path}: {ex}")
    except Exception as e:
        print(f"[SceneManager] Erro em ensure_cui_button: {e}")


# 1. Remove qualquer botão/ação avulsa do Qt
remove_loose_qt_buttons()

# 2. Registra o botão nativo no sistema CUI oficial do 3ds Max
ensure_cui_button()
