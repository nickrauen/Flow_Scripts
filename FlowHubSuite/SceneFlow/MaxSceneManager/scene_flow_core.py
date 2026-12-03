# -*- coding: utf-8 -*-

"""
================================================================================
Script:       core.py
Version:      1.2.1
Last Updated: 2026-11-14
Description:  Engine central do Scene Flow
================================================================================
"""
__version__ = "1.2.1"
SCRIPT_VERSION = "1.2.1"

import json
import os
from pymxs import runtime as rt

# Identificador único para salvar dados no rootNode da cena (.max)
APP_DATA_ID = 0x5C301  # 377601 decimal


def matrix_to_list(m):
    """Converte um Matrix3 do 3ds Max em lista JSON-serializável."""
    if m is None:
        return None
    try:
        return [
            [float(m.row1.x), float(m.row1.y), float(m.row1.z)],
            [float(m.row2.x), float(m.row2.y), float(m.row2.z)],
            [float(m.row3.x), float(m.row3.y), float(m.row3.z)],
            [float(m.row4.x), float(m.row4.y), float(m.row4.z)]
        ]
    except Exception:
        return None


def list_to_matrix(l):
    """Converte uma lista 4x3 de volta para Matrix3 do 3ds Max."""
    if not l or len(l) != 4:
        return None
    try:
        return rt.matrix3(
            rt.point3(l[0][0], l[0][1], l[0][2]),
            rt.point3(l[1][0], l[1][1], l[1][2]),
            rt.point3(l[2][0], l[2][1], l[2][2]),
            rt.point3(l[3][0], l[3][1], l[3][2])
        )
    except Exception:
        return None


def set_node_hidden_recursive(node, is_hidden):
    """Define isHidden em um nó e recursivamente em todos os seus filhos (essencial para Grupos)."""
    if not node or not rt.isValidNode(node):
        return
    try:
        node.isHidden = bool(is_hidden)
    except Exception:
        pass
    try:
        for c in getattr(node, "children", []):
            set_node_hidden_recursive(c, is_hidden)
    except Exception:
        pass


def set_node_prop_recursive(node, prop, val):
    """Define uma propriedade (ex: primaryVisibility, renderable) em um nó e seus filhos."""
    if not node or not rt.isValidNode(node):
        return
    try:
        if hasattr(node, prop):
            setattr(node, prop, val)
    except Exception:
        pass
    try:
        for c in getattr(node, "children", []):
            set_node_prop_recursive(c, prop, val)
    except Exception:
        pass


class SceneManagerData:
    """Gerencia a persistência de dados das cenas no arquivo .max."""

    @staticmethod
    def load():
        """Carrega todos os dados de cena salvos no rootNode."""
        raw = rt.getAppData(rt.rootNode, APP_DATA_ID)
        if raw:
            try:
                data = json.loads(str(raw))
                if isinstance(data, dict):
                    return data
            except Exception as e:
                print(f"[SceneManager] Erro ao carregar AppData: {e}")
        return {"version": 1, "active_scene": None, "scenes": []}

    @staticmethod
    def save(data):
        """Salva a estrutura completa de dados no rootNode da cena."""
        try:
            json_str = json.dumps(data, indent=2)
            rt.setAppData(rt.rootNode, APP_DATA_ID, json_str)
            return True
        except Exception as e:
            print(f"[SceneManager] Erro ao salvar AppData: {e}")
            return False


class MaxSceneTools:
    """Funções utilitárias de inspeção e manipulação do 3ds Max."""

    @staticmethod
    def get_cameras():
        """Retorna lista de dicionários com as câmeras da cena."""
        cams = []
        try:
            for cam in rt.cameras:
                if rt.isKindOf(cam, rt.Targetobject):
                    continue
                cname = str(rt.classOf(cam))
                handle = int(rt.getHandleByAnim(cam))
                cams.append({
                    "name": str(cam.name),
                    "class": cname,
                    "handle": handle
                })
        except Exception as e:
            print(f"[SceneManager] Erro ao listar câmeras: {e}")
        return sorted(cams, key=lambda x: x["name"].lower())

    @staticmethod
    def get_current_viewport_camera():
        """Retorna o nome da câmera na viewport ativa, ou None."""
        try:
            active_cam = rt.viewport.getCamera()
            if active_cam and not rt.isKindOf(active_cam, rt.Targetobject):
                return str(active_cam.name)
        except Exception:
            pass
        return None

    @staticmethod
    def set_viewport_camera(cam_name, cam_handle=None):
        """Muda a viewport ativa para a câmera especificada de forma confiável (por handle ou nome)."""
        node = None
        if cam_handle is not None:
            try:
                anim = rt.getAnimByHandle(int(cam_handle))
                if anim and rt.isValidNode(anim):
                    node = anim
            except Exception:
                node = None
        if node is None and cam_name:
            node = rt.getNodeByName(cam_name)

        if not node or rt.isKindOf(node, rt.Targetobject):
            return False

        try:
            num_vps = rt.viewport.numViews
            cam_vp_idx = None
            for i in range(1, num_vps + 1):
                rt.viewport.activeViewport = i
                if rt.viewport.getType() == rt.Name("view_camera"):
                    cam_vp_idx = i
                    break

            if cam_vp_idx is not None:
                rt.viewport.activeViewport = cam_vp_idx
            else:
                rt.viewport.activeViewport = 1

            rt.viewport.setCamera(node)
            rt.displaySafeFrames = True
            rt.completeRedraw()
            try:
                rt.windows.processPostedMessages()
            except Exception:
                pass
            return True
        except Exception as e:
            print(f"[SceneManager] Erro ao mudar câmera: {e}")
            return False

    @staticmethod
    def get_sun_state(node):
        """Verifica se o Sol está ligado (compatível com CoronaSun, CoronaLight, VRaySun, etc.)."""
        if not node:
            return False
        # CoronaSun e CoronaLight usam a propriedade .on
        if hasattr(node, "on"):
            try:
                return bool(node.on)
            except Exception:
                pass
        # VRaySun e Standard / Photometric lights usam .enabled
        if hasattr(node, "enabled"):
            try:
                return bool(node.enabled)
            except Exception:
                pass
        return False

    @staticmethod
    def set_sun_state(node, is_active):
        """Liga ou desliga o Sol de forma confiável em CoronaSun, CoronaLight, VRay, etc."""
        if not node:
            return
        is_active = bool(is_active)
        # CoronaSun e CoronaLight utilizam .on no 3ds Max
        if hasattr(node, "on"):
            try:
                node.on = is_active
            except Exception:
                pass
        # VRaySun, Standard e Photometric lights utilizam .enabled
        if hasattr(node, "enabled"):
            try:
                node.enabled = is_active
            except Exception:
                pass

    @staticmethod
    def get_suns():
        """Retorna todos os nós de Sol da cena (CoronaSun, etc.) apenas se forem do tipo Luz."""
        suns = []
        try:
            for obj in rt.objects:
                if rt.isKindOf(obj, rt.Targetobject):
                    continue
                # Garante que o objeto é efetivamente uma Luz
                try:
                    if str(rt.SuperClassOf(obj)).lower() != "light":
                        continue
                except Exception:
                    continue

                cname = str(rt.classOf(obj))
                cname_lower = cname.lower()
                name_lower = str(obj.name).lower()
                # CoronaSun, CoronaLight, Directional, VRaySun, etc.
                if (
                    "coronasun" in cname_lower
                    or "vraysun" in cname_lower
                    or "directional" in cname_lower
                    or "sun" in name_lower
                    or "sol" in name_lower
                ):
                    suns.append({
                        "name": str(obj.name),
                        "class": cname,
                        "handle": int(rt.getHandleByAnim(obj)),
                        "enabled": MaxSceneTools.get_sun_state(obj)
                    })
        except Exception as e:
            print(f"[SceneManager] Erro ao listar sóis: {e}")
        return sorted(suns, key=lambda x: x["name"].lower())

    @staticmethod
    def get_layers():
        """Retorna lista de todas as camadas com hierarquia (parent) e seus estados on/off atuais."""
        layers = []
        try:
            count = rt.layerManager.count
            for i in range(count):
                layer = rt.layerManager.getLayer(i)
                parent_name = None
                try:
                    p = layer.getParent()
                    if p:
                        parent_name = str(p.name)
                except Exception:
                    parent_name = None

                layers.append({
                    "name": str(layer.name),
                    "parent": parent_name,
                    "on": bool(layer.on)
                })
        except Exception as e:
            print(f"[SceneManager] Erro ao listar layers: {e}")
        return layers

    @staticmethod
    def get_node(name=None, handle=None):
        """Busca um nó por handle ou fallback para nome."""
        node = None
        if handle is not None:
            try:
                node = rt.getAnimByHandle(handle)
            except Exception:
                node = None
        if node is None and name:
            node = rt.getNodeByName(name)
        return node

    @staticmethod
    def get_selected_nodes():
        """Retorna os nós selecionados na viewport de forma robusta, suportando grupos como uma unidade."""
        nodes = []
        try:
            cur_sel = []
            try:
                cur_sel = list(rt.getCurrentSelection())
            except Exception:
                try:
                    cur_sel = list(rt.selection)
                except Exception:
                    pass

            resolved_objects = []
            seen_handles = set()

            for obj in cur_sel:
                if not obj or not rt.isValidNode(obj) or rt.isKindOf(obj, rt.Targetobject):
                    continue

                # Se o objeto é membro de um grupo, resolve até a raiz do grupo (Group Head)
                target_obj = obj
                try:
                    if rt.isGroupMember(target_obj):
                        # Percorre a hierarquia de pais para encontrar a cabeça do grupo fechado/aberto
                        curr = target_obj
                        while curr and rt.isValidNode(curr) and hasattr(curr, "parent") and curr.parent:
                            if rt.isGroupHead(curr):
                                target_obj = curr
                                break
                            curr = curr.parent
                            if curr and rt.isGroupHead(curr):
                                target_obj = curr
                                break
                except Exception:
                    pass

                h = int(rt.getHandleByAnim(target_obj))
                if h in seen_handles:
                    continue
                seen_handles.add(h)
                resolved_objects.append(target_obj)

            for obj in resolved_objects:
                nodes.append({
                    "name": str(obj.name),
                    "handle": int(rt.getHandleByAnim(obj)),
                    "hidden": bool(obj.isHidden),
                    "visible": not bool(obj.isHidden),
                    "primary_visibility": bool(getattr(obj, "primaryVisibility", True)),
                    "renderable": bool(getattr(obj, "renderable", True)),
                    "transform": matrix_to_list(obj.transform)
                })
        except Exception as e:
            print(f"[SceneManager] Erro ao obter nós selecionados: {e}")
        return nodes

    @staticmethod
    def _get_map_slot_info(texmap, is_active=True):
        info = {
            "enabled": bool(is_active),
            "map_name": "",
            "channel": 0,
            "channels": []
        }
        if texmap:
            try:
                info["map_name"] = str(texmap.name)
            except Exception:
                pass
            try:
                if hasattr(texmap, "selected"):
                    info["channel"] = int(texmap.selected)
                if hasattr(texmap, "mapCount") and hasattr(texmap, "texmaps"):
                    cnt = int(texmap.mapCount)
                    ch_list = []
                    for i in range(1, cnt + 1):
                        sub = texmap.texmaps[i - 1]
                        sub_name = str(sub.name) if sub else f"Canal {i-1}"
                        ch_list.append(sub_name)
                    info["channels"] = ch_list
            except Exception:
                pass
        return info

    @staticmethod
    def capture_environment():
        """Captura o estado completo do Environment (3ds Max e Corona F10)."""
        cur_rnd = getattr(rt.renderers, "current", None)
        is_corona = False
        source = "max"
        if cur_rnd and hasattr(cur_rnd, "bg_source"):
            is_corona = True
            source = "corona" if int(cur_rnd.bg_source) == 1 else "max"

        env_info = {
            "source": source,
            "use_env": bool(rt.useEnvironmentMap),
            "map_name": "",
            "rotation": 0.0,
            "channel": 0,
            "channels": [],
            "corona": {
                "main": {"enabled": True, "map_name": "", "channel": 0, "channels": []},
                "direct": {"override": False, "map_name": "", "channel": 0, "channels": []},
                "reflect": {"override": False, "map_name": "", "channel": 0, "channels": []},
                "refract": {"override": False, "map_name": "", "channel": 0, "channels": []}
            }
        }

        # 3ds Max Environment
        if rt.environmentMap:
            env_map = rt.environmentMap
            env_info["map_name"] = str(env_map.name)
            try:
                if hasattr(env_map, "selected"):
                    env_info["channel"] = int(env_map.selected)
                if hasattr(env_map, "mapCount") and hasattr(env_map, "texmaps"):
                    cnt = int(env_map.mapCount)
                    ch_list = []
                    for i in range(1, cnt + 1):
                        sub = env_map.texmaps[i - 1]
                        sub_name = str(sub.name) if sub else f"Canal {i-1}"
                        ch_list.append(sub_name)
                    env_info["channels"] = ch_list
            except Exception:
                pass

            try:
                if hasattr(env_map, "coords"):
                    coords = env_map.coords
                    if hasattr(coords, "U_Offset"):
                        env_info["rotation"] = float(coords.U_Offset * 360.0)
                    elif hasattr(coords, "angle"):
                        env_info["rotation"] = float(coords.angle)
            except Exception:
                pass

        # Corona F10 Overrides
        if is_corona and cur_rnd:
            try:
                if hasattr(cur_rnd, "bg_texmap"):
                    main_en = bool(getattr(cur_rnd, "bg_texmapUseMain", True))
                    m_info = MaxSceneTools._get_map_slot_info(cur_rnd.bg_texmap, main_en)
                    m_info["enabled"] = main_en
                    env_info["corona"]["main"] = m_info

                if hasattr(cur_rnd, "bg_texmapDirect"):
                    dir_ov = bool(getattr(cur_rnd, "bg_overrideDirect", False))
                    d_info = MaxSceneTools._get_map_slot_info(cur_rnd.bg_texmapDirect, dir_ov)
                    d_info["override"] = dir_ov
                    env_info["corona"]["direct"] = d_info

                if hasattr(cur_rnd, "bg_texmapReflect"):
                    ref_ov = bool(getattr(cur_rnd, "bg_overrideReflect", False))
                    r_info = MaxSceneTools._get_map_slot_info(cur_rnd.bg_texmapReflect, ref_ov)
                    r_info["override"] = ref_ov
                    env_info["corona"]["reflect"] = r_info

                if hasattr(cur_rnd, "bg_texmapRefract"):
                    refr_ov = bool(getattr(cur_rnd, "bg_overrideRefract", False))
                    rf_info = MaxSceneTools._get_map_slot_info(cur_rnd.bg_texmapRefract, refr_ov)
                    rf_info["override"] = refr_ov
                    env_info["corona"]["refract"] = rf_info
            except Exception as e:
                logger.warning(f"Erro ao capturar dados de environment do Corona: {e}")

        return env_info


def sync_tracked_objects(data):
    """
    Garante integridade e sincronização dos objetos monitorados:
    1. data['tracked_objects']: Dicionário com cada objeto monitorado e seu estado base original.
    2. Cada cena possui scene['object_states'][obj_name] definindo os estados para AQUELA cena.
    """
    if not data:
        return data

    tracked = data.setdefault("tracked_objects", {})
    if isinstance(tracked, list):
        tracked = {o["name"]: o for o in tracked if "name" in o}
        data["tracked_objects"] = tracked

    # Migra object_base_states se houver
    if "object_base_states" in data and isinstance(data["object_base_states"], dict):
        for name, bs in data["object_base_states"].items():
            if name not in tracked:
                tracked[name] = {
                    "name": name,
                    "handle": bs.get("handle", 0),
                    "base_hidden": bs.get("hidden", bs.get("base_hidden", False)),
                    "base_primary_visibility": bs.get("primary_visibility", bs.get("base_primary_visibility", True)),
                    "base_renderable": bs.get("renderable", bs.get("base_renderable", True)),
                    "base_transform": bs.get("transform", bs.get("base_transform"))
                }

    # Migra dados legados de 'object_overrides' para 'object_states' se houver
    for scn in data.get("scenes", []):
        obj_states = scn.setdefault("object_states", {})
        if "object_overrides" in scn and isinstance(scn["object_overrides"], list):
            for ov in scn["object_overrides"]:
                name = ov.get("name")
                if not name:
                    continue
                if name not in tracked:
                    node = MaxSceneTools.get_node(name=name, handle=ov.get("handle"))
                    tracked[name] = {
                        "name": name,
                        "handle": ov.get("handle", int(rt.getHandleByAnim(node)) if node else 0),
                        "base_hidden": False,
                        "base_primary_visibility": True,
                        "base_renderable": True,
                        "base_transform": matrix_to_list(node.transform) if node else ov.get("transform")
                    }
                if name not in obj_states:
                    is_h = ov.get("hidden", False)
                    is_v = ov.get("visible", not is_h)
                    obj_states[name] = {
                        "visible": is_v,
                        "hidden": not is_v,
                        "primary_visibility": ov.get("primary_visibility", True),
                        "renderable": ov.get("renderable", True),
                        "use_transform": ov.get("use_transform", False),
                        "transform": ov.get("transform")
                    }

    return data


def apply_scene_setup(scene, data=None):
    """
    Aplica todos os parâmetros da cena no 3ds Max:
    Câmera, Resolução, Sol, Environment, Layers e Overrides de Objetos.
    Garante que os overrides de objetos só afetem a cena ativa!
    """
    if not scene:
        return False

    if data is None:
        data = SceneManagerData.load()

    sync_tracked_objects(data)

    if rt.theHold.Holding():
        try:
            rt.theHold.accept("Scene Manager Auto Accept")
        except Exception:
            try:
                rt.theHold.cancel()
            except Exception:
                pass

    rt.theHold.begin()
    try:
        # 1. Câmera
        cam_name = scene.get("camera")
        cam_handle = scene.get("camera_handle")

        # Validação dinâmica de renomeação no 3ds Max via handle
        if cam_handle is not None:
            try:
                cam_anim = rt.getAnimByHandle(int(cam_handle))
                if cam_anim and rt.isValidNode(cam_anim):
                    real_cam_name = str(cam_anim.name)
                    if real_cam_name != cam_name:
                        scene["camera"] = real_cam_name
                        cam_name = real_cam_name
            except Exception:
                pass

        if cam_name or cam_handle:
            MaxSceneTools.set_viewport_camera(cam_name, cam_handle=cam_handle)
            if "camera_locked" in scene:
                cam_node = MaxSceneTools.get_node(name=cam_name, handle=cam_handle)
                if cam_node and rt.isValidNode(cam_node):
                    try:
                        flag = rt.Name("all") if scene["camera_locked"] else rt.Name("none")
                        rt.setTransformLockFlags(cam_node, flag)
                        if hasattr(cam_node, "target") and cam_node.target and rt.isValidNode(cam_node.target):
                            rt.setTransformLockFlags(cam_node.target, flag)
                    except Exception:
                        pass

        # 2. Resolução & Aspect Ratio
        res = scene.get("resolution", {})
        width = res.get("width", 1920)
        height = res.get("height", 1080)
        if width > 0 and height > 0:
            rt.renderWidth = int(width)
            rt.renderHeight = int(height)
            rt.renderPixelAspect = 1.0

        # 3. Sol (Corona Sun / VRay / etc.)
        sun_cfg = scene.get("sun", {})
        active_sun = sun_cfg.get("active_sun")
        sun_enabled = sun_cfg.get("enabled", True)
        isolate_sun = sun_cfg.get("isolate", True)

        all_suns = MaxSceneTools.get_suns()
        for s in all_suns:
            node = MaxSceneTools.get_node(name=s["name"], handle=s.get("handle"))
            if not node:
                continue
            if s["name"] == active_sun:
                MaxSceneTools.set_sun_state(node, sun_enabled)
            elif isolate_sun:
                MaxSceneTools.set_sun_state(node, False)

        # 4. Environment
        env_cfg = scene.get("environment", {})
        source = env_cfg.get("source", "max")
        cur_rnd = getattr(rt.renderers, "current", None)

        if source == "corona" and cur_rnd and hasattr(cur_rnd, "bg_source"):
            try:
                cur_rnd.bg_source = 1
            except Exception:
                pass
            corona_cfg = env_cfg.get("corona", {})

            # Main
            main_cfg = corona_cfg.get("main", {})
            if "enabled" in main_cfg and hasattr(cur_rnd, "bg_texmapUseMain"):
                try:
                    cur_rnd.bg_texmapUseMain = bool(main_cfg["enabled"])
                except Exception:
                    pass
            if "channel" in main_cfg and cur_rnd.bg_texmap and hasattr(cur_rnd.bg_texmap, "selected"):
                try:
                    cur_rnd.bg_texmap.selected = int(main_cfg["channel"])
                except Exception:
                    pass

            # Direct
            dir_cfg = corona_cfg.get("direct", {})
            if "override" in dir_cfg and hasattr(cur_rnd, "bg_overrideDirect"):
                try:
                    cur_rnd.bg_overrideDirect = bool(dir_cfg["override"])
                except Exception:
                    pass
            if "channel" in dir_cfg and cur_rnd.bg_texmapDirect and hasattr(cur_rnd.bg_texmapDirect, "selected"):
                try:
                    cur_rnd.bg_texmapDirect.selected = int(dir_cfg["channel"])
                except Exception:
                    pass

            # Reflect
            ref_cfg = corona_cfg.get("reflect", {})
            if "override" in ref_cfg and hasattr(cur_rnd, "bg_overrideReflect"):
                try:
                    cur_rnd.bg_overrideReflect = bool(ref_cfg["override"])
                except Exception:
                    pass
            if "channel" in ref_cfg and cur_rnd.bg_texmapReflect and hasattr(cur_rnd.bg_texmapReflect, "selected"):
                try:
                    cur_rnd.bg_texmapReflect.selected = int(ref_cfg["channel"])
                except Exception:
                    pass

            # Refract
            refr_cfg = corona_cfg.get("refract", {})
            if "override" in refr_cfg and hasattr(cur_rnd, "bg_overrideRefract"):
                try:
                    cur_rnd.bg_overrideRefract = bool(refr_cfg["override"])
                except Exception:
                    pass
            if "channel" in refr_cfg and cur_rnd.bg_texmapRefract and hasattr(cur_rnd.bg_texmapRefract, "selected"):
                try:
                    cur_rnd.bg_texmapRefract.selected = int(refr_cfg["channel"])
                except Exception:
                    pass

        else:
            # Modo 3ds Max Environment
            if cur_rnd and hasattr(cur_rnd, "bg_source"):
                try:
                    cur_rnd.bg_source = 0
                except Exception:
                    pass
            if "use_env" in env_cfg:
                rt.useEnvironmentMap = bool(env_cfg["use_env"])

            # Canal CoronaSelect no environmentMap
            if "channel" in env_cfg and env_cfg["channel"] is not None:
                ch_idx = int(env_cfg["channel"])
                if rt.environmentMap and hasattr(rt.environmentMap, "selected"):
                    try:
                        rt.environmentMap.selected = ch_idx
                    except Exception:
                        pass

        # Rotação HDRI
        if "rotation" in env_cfg and rt.environmentMap:
            rot_deg = float(env_cfg["rotation"])
            try:
                env_map = rt.environmentMap
                if hasattr(env_map, "coords"):
                    coords = env_map.coords
                    if hasattr(coords, "U_Offset"):
                        coords.U_Offset = float((rot_deg % 360.0) / 360.0)
                    elif hasattr(coords, "angle"):
                        coords.angle = rot_deg
            except Exception:
                pass

        # 5. Layers
        layers_cfg = scene.get("layers", {})
        for layer_name, is_on in layers_cfg.items():
            layer = rt.layerManager.getLayerFromName(layer_name)
            if layer:
                layer.on = bool(is_on)

        # 6. APLICAÇÃO DE ESTADOS DE OBJETOS
        # Restaura cada objeto para o seu estado nesta cena (ou para a base se a cena não alterar)
        tracked_objects = data.get("tracked_objects", {})
        scene_obj_states = scene.setdefault("object_states", {})

        for obj_name, tracked_info in tracked_objects.items():
            node = MaxSceneTools.get_node(name=tracked_info.get("name", obj_name), handle=tracked_info.get("handle"))
            if not node:
                continue

            state = scene_obj_states.get(obj_name, {})

            # Visível / Ocultar: se a cena tem estado definido, usa ele; senão usa base (visível)
            if "visible" in state:
                is_hidden = not bool(state["visible"])
            elif "hidden" in state:
                is_hidden = bool(state["hidden"])
            else:
                is_hidden = bool(tracked_info.get("base_hidden", False))
            set_node_hidden_recursive(node, is_hidden)

            # Visible to Camera
            primary_vis = state.get("primary_visibility", tracked_info.get("base_primary_visibility", True))
            set_node_prop_recursive(node, "primaryVisibility", bool(primary_vis))

            # Renderable
            is_ren = state.get("renderable", tracked_info.get("base_renderable", True))
            set_node_prop_recursive(node, "renderable", bool(is_ren))

            # Transform (Move / Rotate / Scale)
            if state.get("use_transform") and state.get("transform"):
                # Aplica transformação gravada desta cena
                m = list_to_matrix(state["transform"])
                if m:
                    node.transform = m
            else:
                # Restaura para a posição padrão/base original da cena
                base_tf = tracked_info.get("base_transform")
                if base_tf:
                    bm = list_to_matrix(base_tf)
                    if bm:
                        node.transform = bm

        rt.theHold.accept("Scene Manager Apply Scene")
        rt.completeRedraw()
        try:
            rt.windows.processPostedMessages()
        except Exception:
            pass
        return True
    except Exception as e:
        try:
            if rt.theHold.Holding():
                rt.theHold.cancel()
        except Exception:
            pass
        print(f"[SceneManager] Erro ao aplicar cena: {e}")
        return False
