# -*- coding: utf-8 -*-

"""
================================================================================
Script:       flow_ai_max_bridge.py
Version:      1.14.1
Last Updated: 2026-11-15
Description:  Ponte de comunicação MaxScript/Python para AI Hub
================================================================================
"""
__version__ = "1.14.1"
SCRIPT_VERSION = "1.14.1"

import os
import sys
import math
import json
import datetime
import shutil

try:
    from PySide6 import QtWidgets, QtGui, QtCore
except ImportError:
    from PySide2 import QtWidgets, QtGui, QtCore

from pymxs import runtime as rt

# Constantes de Camadas e AppData
SCENE_FLOW_APP_DATA_ID = 0x5C301
REFLECTION_LAYER_NAME = "_AI_Simulated_Reflections"
DUMMY_LAYER_NAME = "_AI_Reference_Dummies"
GLOW_LAYER_NAME = "_AI_Viewport_Glow_LEDs"
CONFIG_FILE_PATH = os.path.join(os.path.expanduser("~"), ".flow_ai_tools_config.json")

def get_or_create_layer(layer_name):
    layer = rt.LayerManager.getLayerFromName(layer_name)
    if not layer:
        layer = rt.LayerManager.newLayerFromName(layer_name)
    return layer

def load_user_config():
    """Carrega preferências salvas do usuário (ex: pasta de captura)."""
    if os.path.exists(CONFIG_FILE_PATH):
        try:
            with open(CONFIG_FILE_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {}

def save_user_config(cfg):
    """Salva preferências do usuário."""
    try:
        with open(CONFIG_FILE_PATH, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2)
    except Exception:
        pass

def create_flow_ai_menu():
    """Cria o menu Flow Scripts na barra de menus principal do 3ds Max."""
    try:
        code = """
        (
            local mainBar = menuMan.getMainMenuBar()
            if mainBar != undefined do (
                local esMenu = menuMan.findMenu "Flow Scripts"
                if esMenu == undefined do (
                    esMenu = menuMan.createMenu "Flow Scripts"
                    local item = menuMan.createActionItem "Flow_AI_Tools" "Flow Scripts"
                    esMenu.addItem item -1
                    local sub = menuMan.createSubMenuItem "Flow Scripts" esMenu
                    local cnt = mainBar.numItems()
                    mainBar.addItem sub cnt
                    menuMan.updateMenuBar()
                )
            )
        )
        """
        rt.execute(code)
        return True
    except Exception:
        return False

def toggle_viewport_maximize():
    """Alterna maximizar/minimizar a viewport ativa (Alt+W)."""
    try:
        rt.execute("max tool maximize")
        rt.completeRedraw()
        return True
    except Exception as e:
        print(f"[Hub Maximize Viewport Error] {e}")
        return False

def get_user_viewport_presets_dir():
    """Retorna o diretório oficial de Viewport Settings Presets do usuário para a versão ativa do 3ds Max."""
    user_home = os.path.expanduser("~")
    max_year = 2024
    try:
        max_ver = int(rt.maxVersion()[0])
        max_year = (max_ver // 1000) + 1998
    except Exception:
        pass
    return os.path.join(user_home, "Autodesk", f"3ds Max {max_year}", "User Settings", "Viewport Settings Presets")

def ensure_viewport_preset_installed():
    """
    Garante que o Flow_AI_Preset.json esteja instalado no disco do usuário atual.
    Se não existir, copia automaticamente da pasta presets/ do pacote.
    """
    vp_dir = get_user_viewport_presets_dir()
    os.makedirs(vp_dir, exist_ok=True)
    dst_file = os.path.join(vp_dir, "Flow_AI_Preset.json")
    
    pkg_dir = os.path.dirname(os.path.abspath(__file__))
    src_file = os.path.join(pkg_dir, "presets", "Flow_AI_Preset.json")
    
    if not os.path.exists(dst_file) and os.path.exists(src_file):
        try:
            shutil.copy2(src_file, dst_file)
        except Exception:
            pass
    return dst_file if os.path.exists(dst_file) else src_file

def get_active_preset_path():
    """Retorna o caminho completo do arquivo JSON de preset ativo."""
    cfg = load_user_config()
    custom_path = cfg.get("active_preset_json")
    if custom_path and os.path.exists(custom_path):
        return custom_path
    return ensure_viewport_preset_installed()

def load_flow_ai_preset_config(preset_path=None):
    """Carrega dinamicamente os parâmetros do preset JSON ativo."""
    path = preset_path or get_active_preset_path()
    if path and os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return None

def apply_viewport_preset(preset_path=None):
    """
    Aplica as configurações completas do preset JSON na viewport ativa do 3ds Max:
    - Baseia-se estritamente em Standard (#standard)
    - NUNCA ativa High Quality (#quality / Shift+F3)
    - Suporta Smooth Shading (#Realistic) ou Facets conforme 'Rendering Level'
    """
    try:
        path = preset_path or get_active_preset_path()
        if not path or not os.path.exists(path):
            path = ensure_viewport_preset_installed()
            
        preset_cfg = load_flow_ai_preset_config(path) or {}
        render_level = preset_cfg.get("Rendering Level", "Advanced")
        is_advanced = "Advanced" in str(render_level)
        visual_style = "#Realistic" if is_advanced else "#facets"
        
        ls_cfg = preset_cfg.get("Lighting And Shadows", {})
        ao_cfg = ls_cfg.get("Ambient Occlusion", {})
        
        ao_enabled = "true" if ao_cfg.get("Enabled", True) else "false"
        ao_intensity = float(ao_cfg.get("Intensity", 0.7))
        ao_radius = float(ao_cfg.get("Radius", 23.0))
        ao_samples = int(ao_cfg.get("Samples", 32))
        
        default_light_mode = "#TwoLights" if "2" in str(ls_cfg.get("Default Light Mode", "2")) else "#OneLight"
        light_option = "#DefaultLight" if "Default" in str(ls_cfg.get("Light Option", "Default")) else "#SceneLight"
        
        q_raw = str(ls_cfg.get("Quality", "8.0X"))
        quality_mode = "#8X" if "8" in q_raw else ("#4X" if "4" in q_raw else ("#2X" if "2" in q_raw else "#1X"))
        
        shadows_enabled = "true" if ls_cfg.get("Shadows", {}).get("Enabled", False) else "false"
        highlights_enabled = "true" if ls_cfg.get("Highlights", True) else "false"
        reflection_enabled = "true" if ls_cfg.get("Reflections from Environment", True) else "false"
        sky_ambient = "true" if ls_cfg.get("Skylights as Ambient Color", True) else "false"
        fade_factor = int(ls_cfg.get("Progressive Fading Factor", 4))
        
        bloom_cfg = preset_cfg.get("Bloom", {})
        bloom_enabled = "true" if bloom_cfg.get("Enabled", False) else "false"
        bloom_bg = "true" if bloom_cfg.get("ApplyOnBackground", True) else "false"
        
        add_cfg = preset_cfg.get("Additional Settings", {})
        transp_enabled = "true" if add_cfg.get("Transparency", True) else "false"
        override_mtl = "#None" if "Off" in str(add_cfg.get("Material Override", "Off")) else "#RenderingSetting"

        code = f"""
        (
            local vs = NitrousGraphicsManager.GetActiveViewportSetting()
            if vs != undefined do (
                vs.ViewportPreset = #standard
                vs.VisualStyleMode = {visual_style}
                vs.UseTextureEnabled = true
                vs.ShowEdgedFacesEnabled = false
                
                vs.OverrideMaterialOption = {override_mtl}
                vs.ShowMaterialOption = #Default
                vs.TransparencyEnabled = {transp_enabled}
                
                vs.BloomEnabled = {bloom_enabled}
                vs.BloomApplyOnBackground = {bloom_bg}
                
                vs.LightOption = {light_option}
                vs.DefaultLightMode = {default_light_mode}
                vs.AutoDisplaySelectedLightEnabled = false
                vs.ShowHighlightEnabled = {highlights_enabled}
                vs.ReflectionEnabled = {reflection_enabled}
                vs.UseSimplifiedSkyLight = {sky_ambient}
                vs.ProgressiveFadingFactor = {fade_factor}
                vs.LightingAndShadowQualityMode = {quality_mode}
                vs.ShadowsEnabled = {shadows_enabled}
                
                vs.AmbientOcclusionEnabled = {ao_enabled}
                vs.AmbientOcclusionIntensity = {ao_intensity}
                vs.AmbientOcclusionRadius = {ao_radius}
                vs.AmbientOcclusionSamples = {ao_samples}
            )
            completeRedraw()
            true
        )
        """
        rt.execute(code)
        return {"success": True, "path": path, "name": os.path.basename(path)}
    except Exception as e:
        return {"success": False, "error": str(e)}

def set_active_preset_path(preset_path):
    """Define o preset JSON ativo, salva nas configurações e aplica na viewport."""
    if not preset_path or not os.path.exists(preset_path):
        return {"success": False, "error": "Arquivo de preset não encontrado."}
    try:
        with open(preset_path, "r", encoding="utf-8") as f:
            test_json = json.load(f)
    except Exception as e:
        return {"success": False, "error": f"Arquivo JSON inválido: {e}"}
        
    cfg = load_user_config()
    cfg["active_preset_json"] = preset_path
    save_user_config(cfg)
    return apply_viewport_preset(preset_path)

def ensure_user_defined_viewport():
    """Garante que a viewport esteja configurada estritamente com o preset JSON ativo (NUNCA High Quality)."""
    res = apply_viewport_preset()
    return bool(res.get("success"))

# =============================================================================
# 1. CLEAN VIEWPORT CAPTURE
# =============================================================================

def get_default_capture_output_dir():
    cfg = load_user_config()
    custom_dir = cfg.get("custom_capture_dir")
    if custom_dir and os.path.exists(custom_dir):
        return custom_dir

    max_path = rt.maxFilePath
    if max_path and os.path.exists(max_path):
        out_dir = os.path.join(max_path, "_AI_Captures")
    else:
        desktop = os.path.join(os.path.expanduser("~"), "Desktop")
        test_dir = os.path.join(desktop, "TESTE_HUB_AI")
        if os.path.exists(test_dir):
            out_dir = os.path.join(test_dir, "_AI_Captures")
        else:
            out_dir = os.path.join(desktop, "_AI_Captures")
            
    os.makedirs(out_dir, exist_ok=True)
    return out_dir

def get_capture_output_dir():
    return get_default_capture_output_dir()

def set_capture_output_dir(new_dir):
    """Define e salva um diretório customizado para capturas."""
    if new_dir and os.path.exists(new_dir):
        cfg = load_user_config()
        cfg["custom_capture_dir"] = new_dir
        save_user_config(cfg)
        return True
    return False

def clean_viewport_capture(
    output_dir=None,
    hide_lights=True,
    hide_cameras=True,
    hide_shapes=True,
    hide_helpers=True,
    hide_grid=True,
    max_side=3000,
    safe_crop=True,
    copy_to_clipboard=True,
    save_to_disk=True,
    auto_open=False
):
    """
    Captura a viewport limpa em Alta Resolução Nativa (3000px) diretamente via Hardware Buffer do Nitrous:
    - 100% Fiel ao que o usuário vê na tela (Zero alucinação, Zero ativação de High Quality).
    - Preserva rigorosamente o modo Standard* (Default Shading + 1 Default Light + AO suave do preset Flow).
    - Renderiza nativamente no Nitrous em alta resolução via NitrousGraphicsManager.PinViewPanelSize (Zero upscaling / Zero serrilhado).
    - Elimina completamente o texto/HUD da viewport ([+] [Camera] [Standard*]) aplicando padding vertical estratégico fora do enquadramento da câmera.
    - Oculta temporariamente categorias marcadas (Luzes, Câmeras, Shapes, Helpers, Grid).
    - Remove a exibição da linha amarela do Safe Frame durante a captura para não queimar na imagem.
    - Calcula o enquadramento exato da câmera ativa (renderWidth/renderHeight) e faz crop preciso via Pillow.
    - Salva na pasta com SOMENTE o nome da câmera em formato JPG de alta qualidade (ex: Cam01.jpg).
    - Copia para a área de transferência do Windows (QClipboard) para Ctrl+V imediato.
    """
    try:
        out_dir = output_dir if (output_dir and os.path.exists(output_dir)) else get_default_capture_output_dir()
        os.makedirs(out_dir, exist_ok=True)
        clean_out_dir = out_dir.replace("\\", "/")

        # 1. Garante que o preset JSON ativo esteja aplicado em Standard (NUNCA High Quality)
        apply_viewport_preset()

        # 2. Executa a captura do hardware buffer limpo em alta resolução no MAXScript
        tmp_raw_path = os.path.join(out_dir, "_tmp_raw_vp.jpg").replace("\\", "/")
        target_max = int(max_side) if (max_side and max_side > 0) else 3000

        ms_code = f"""
        (
            local activeCam = viewport.getCamera()
            if activeCam == undefined and cameras.count > 0 do (
                for c in cameras where not isKindOf c TargetObject do (
                    activeCam = c
                    exit
                )
            )
            if activeCam != undefined do (
                viewport.setCamera activeCam
            )
            
            -- Desmarca seleção para não sair linhas/brackets de bounding box
            clearSelection()
            
            -- Salva estados de ocultação anteriores
            local oldShapes = hideByCategory.shapes
            local oldLights = hideByCategory.lights
            local oldCameras = hideByCategory.cameras
            local oldHelpers = hideByCategory.helpers
            local oldSF = displaySafeFrames
            
            if ({'true' if hide_shapes else 'false'}) do hideByCategory.shapes = true
            if ({'true' if hide_lights else 'false'}) do hideByCategory.lights = true
            if ({'true' if hide_cameras else 'false'}) do hideByCategory.cameras = true
            if ({'true' if hide_helpers else 'false'}) do hideByCategory.helpers = true
            if ({'true' if hide_grid else 'false'}) do viewport.setGridVisibility #all false
            
            -- Desativa linha amarela de safe frame para captura limpa
            displaySafeFrames = false
            completeRedraw()
            
            -- Proporção e dimensões exatas de render da câmera
            local renW = renderWidth as float
            local renH = renderHeight as float
            local renAsp = (renW / renH) * (renderPixelAspect)
            
            local targetW = {target_max}
            local targetH = {target_max}
            if renAsp >= 1.0 then (
                targetW = {target_max}
                targetH = ({target_max}.0 / renAsp + 0.5) as integer
            ) else (
                targetH = {target_max}
                targetW = ({target_max}.0 * renAsp + 0.5) as integer
            )
            
            -- Adiciona margem vertical para que o HUD text do viewport ([+] [Cam] [Standard*])
            -- desenhado no topo Y=0..35 fique 100% FORA da área segura da câmera
            local padY = 120
            local pinW = targetW
            local pinH = targetH + padY
            
            -- PIN no Nitrous: rasteriza a viewport inteira na GPU em resolução nativa alta
            NitrousGraphicsManager.PinViewPanelSize pinW pinH
            completeRedraw()
            
            -- Acumula passes progressivos para convergir Ambient Occlusion (32 samples) e Anti-Aliasing
            local tStart = timeStamp()
            while (timeStamp() - tStart < 2500) do (
                NitrousGraphicsManager.ProgressiveRendering()
                NitrousGraphicsManager.RunMessageLoop()
                windows.processPostedMessages()
            )
            
            -- Captura direta do buffer de hardware em resolução nativa completa e com AO pleno
            local dib = gw.getViewportDib()
            
            -- Restaura imediatamente o painel da viewport ao tamanho normal do usuário
            NitrousGraphicsManager.UnpinViewPanelSize()
            
            -- Restaura estados da viewport
            displaySafeFrames = oldSF
            hideByCategory.shapes = oldShapes
            hideByCategory.lights = oldLights
            hideByCategory.cameras = oldCameras
            hideByCategory.helpers = oldHelpers
            completeRedraw()
            
            dib.filename = "{tmp_raw_path}"
            save dib quiet:true
            local actualW = dib.width
            local actualH = dib.height
            close dib
            
            local camName = if activeCam != undefined then activeCam.name else "Viewport"
            #(camName, actualW, actualH, targetW, targetH, padY, renAsp)
        )
        """
        res = rt.execute(ms_code)
        if not res or len(res) < 7:
            return {"success": False, "error": "Falha na captura do Hardware Buffer do Viewport."}
            
        cam_name = str(res[0])
        actual_w = int(res[1])
        actual_h = int(res[2])
        target_w = int(res[3])
        target_h = int(res[4])
        pad_y = int(res[5])
        ren_asp = float(res[6])

        if not os.path.exists(tmp_raw_path):
            return {"success": False, "error": "Arquivo temporário de captura não foi gerado no disco."}

        # 3. Processamento de Imagem via Pillow (Crop preciso que elimina o HUD e preserva resolução nativa)
        from PIL import Image
        im = Image.open(tmp_raw_path)
        raw_w, raw_h = im.size

        if safe_crop:
            cam_h = int(raw_w / ren_asp + 0.5)
            crop_y = int((raw_h - cam_h) / 2)
            crop_x = 0
            crop_w = raw_w
            if crop_y < 0:
                crop_y = 0
                cam_h = raw_h
            img_to_save = im.crop((crop_x, crop_y, crop_x + crop_w, crop_y + cam_h))
        else:
            img_to_save = im

        final_w, final_h = img_to_save.size

        # Nome exato da câmera (sem prefixos ou sufixos adicionais)
        illegal_chars = r'\/:*?"<>|'
        cam_name_clean = "".join("_" if c in illegal_chars else c for c in cam_name).strip()
        if not cam_name_clean:
            cam_name_clean = "Camera"
        final_filename = f"{cam_name_clean}.jpg"
        final_out_path = os.path.join(out_dir, final_filename)

        if os.path.exists(final_out_path):
            try:
                os.remove(final_out_path)
            except Exception:
                pass

        img_to_save.save(final_out_path, "JPEG", quality=95)

        # Remove arquivo temporário bruto
        try:
            im.close()
            os.remove(tmp_raw_path)
        except Exception:
            pass

        # 4. Copia para a Área de Transferência do Windows (QClipboard)
        if copy_to_clipboard:
            q_app = QtWidgets.QApplication.instance()
            if q_app:
                clipboard = q_app.clipboard()
                q_img = QtGui.QImage(final_out_path)
                if not q_img.isNull():
                    clipboard.setImage(q_img)

        if not save_to_disk:
            try:
                os.remove(final_out_path)
            except Exception:
                pass

        if auto_open and os.path.exists(final_out_path):
            try:
                os.startfile(final_out_path)
            except Exception:
                pass

        return {"success": True, "path": final_out_path, "camera": cam_name, "width": final_w, "height": final_h}
    except Exception as e:
        return {"success": False, "error": str(e)}

def get_image_info(image_path):
    """Retorna largura, altura e aspecto de uma imagem."""
    if not image_path or not os.path.exists(image_path):
        return None
    try:
        clean_p = image_path.replace("\\", "/")
        code = f"""
        (
            local bm = openBitmap "{clean_p}"
            if bm != undefined then (
                local res = #(bm.width, bm.height)
                close bm
                res
            ) else undefined
        )
        """
        res = rt.execute(code)
        if res and len(res) >= 2:
            w, h = int(res[0]), int(res[1])
            asp = round(float(w) / float(h), 3) if h > 0 else 1.0
            return {"width": w, "height": h, "aspect": asp}
    except Exception:
        pass
    return None

def create_or_update_background_plane(image_path, distance=1000.0, base_width=None):
    """
    Cria ou atualiza um objeto Plane no 3ds Max com a imagem de fundo:
    - Lê proporção exata da imagem.
    - Se houver câmera na viewport, alinha paralelamente e calcula largura pelo FOV.
    - Aplica CoronaLightMtl (emitLight:false) ou PhysicalMaterial.
    - Ativa exibição da textura na viewport.
    """
    if not image_path or not os.path.exists(image_path):
        return {"success": False, "error": "Arquivo de imagem não encontrado."}
        
    try:
        clean_p = image_path.replace("\\", "/")
        ms_code = f"""
        (
            local imgPath = "{clean_p}"
            local bm = openBitmap imgPath
            if bm == undefined do return #(false, "Não foi possível abrir a imagem.")
            local imgW = bm.width as float
            local imgH = bm.height as float
            close bm
            local aspect = imgW / imgH
            
            local targetCam = viewport.getCamera()
            if targetCam == undefined and selection.count > 0 and (isKindOf selection[1] Camera) do (
                targetCam = selection[1]
            )
            if targetCam == undefined and cameras.count > 0 do (
                for c in cameras where not isKindOf c TargetObject do (
                    targetCam = c
                    exit
                )
            )
            
            local dist = {distance} as float
            if dist <= 0 do dist = 1000.0
            
            local planeW = 1500.0
            local planeH = planeW / aspect
            
            if targetCam != undefined then (
                local fovVal = 45.0
                try ( fovVal = targetCam.fov ) catch ()
                if fovVal <= 0 or fovVal == undefined do fovVal = 45.0
                planeW = 2.0 * dist * (tan (fovVal / 2.0))
                planeH = planeW / aspect
            )
            
            local p = getNodeByName "Flow_AI_Background_Plane"
            if p == undefined then (
                p = Plane name:"Flow_AI_Background_Plane" lengthsegs:1 widthsegs:1
            )
            p.width = planeW
            p.length = planeH
            
            local bmt = BitmapTexture filename:imgPath
            local mat = undefined
            if (CoronaLightMtl != undefined) then (
                mat = CoronaLightMtl name:"Flow_AI_Background_Mtl"
                mat.color = (color 0 0 0)
                mat.intensity = 1.0
                mat.texmap = bmt
                mat.texmapOn = true
                mat.emitLight = false
                mat.occludeOther = true
                try (mat.nondirectionalFake = true) catch ()
                mat.visibleDirect = true
                mat.visibleRefl = true
                mat.visibleRefract = true
                mat.affectAlpha = true
                mat.visibleInMasks = true
                mat.visibleCaustics = true
            ) else (
                mat = PhysicalMaterial name:"Flow_AI_Background_Mtl"
                mat.base_color_map = bmt
                mat.roughness = 1.0
            )
            p.material = mat
            showTextureMap mat bmt true
            
            if targetCam != undefined then (
                local camTm = targetCam.transform
                local camPos = camTm.translation
                local camDir = -camTm.row3
                local planePos = camPos + camDir * dist
                p.transform = matrix3 camTm.row1 camTm.row2 camTm.row3 planePos
            ) else (
                p.pos = [0, 0, planeH / 2.0]
                rotate p (EulerAngles 90 0 0)
            )
            
            select p
            completeRedraw()
            #(true, p.name, imgW as integer, imgH as integer, aspect, p.width, p.length)
        )
        """
        res = rt.execute(ms_code)
        if res and len(res) >= 7 and res[0] is True:
            return {
                "success": True,
                "node_name": str(res[1]),
                "img_width": int(res[2]),
                "img_height": int(res[3]),
                "aspect": float(res[4]),
                "plane_width": float(res[5]),
                "plane_height": float(res[6])
            }
        else:
            return {"success": False, "error": "Erro ao criar plane de background."}
    except Exception as e:
        return {"success": False, "error": str(e)}

def align_background_plane_to_camera(distance=1000.0):
    """Alinha o Flow_AI_Background_Plane existente para ficar 100% paralelo à câmera ativa."""
    try:
        ms_code = f"""
        (
            local p = getNodeByName "Flow_AI_Background_Plane"
            if p == undefined do return #(false, "Objeto Flow_AI_Background_Plane não encontrado na cena.")
            
            local targetCam = viewport.getCamera()
            if targetCam == undefined and selection.count > 0 and (isKindOf selection[1] Camera) do (
                targetCam = selection[1]
            )
            if targetCam == undefined and cameras.count > 0 do (
                for c in cameras where not isKindOf c TargetObject do (
                    targetCam = c
                    exit
                )
            )
            if targetCam == undefined do return #(false, "Nenhuma câmera ativa encontrada na viewport.")
            
            local dist = {distance} as float
            if dist <= 0 do dist = 1000.0
            
            local fovVal = 45.0
            try ( fovVal = targetCam.fov ) catch ()
            if fovVal <= 0 or fovVal == undefined do fovVal = 45.0
            
            local aspect = (p.width as float) / (p.length as float)
            local planeW = 2.0 * dist * (tan (fovVal / 2.0))
            local planeH = planeW / aspect
            p.width = planeW
            p.length = planeH
            
            local camTm = targetCam.transform
            local camPos = camTm.translation
            local camDir = -camTm.row3
            local planePos = camPos + camDir * dist
            p.transform = matrix3 camTm.row1 camTm.row2 camTm.row3 planePos
            
            select p
            completeRedraw()
            #(true, targetCam.name)
        )
        """
        res = rt.execute(ms_code)
        if res and len(res) >= 2 and res[0] is True:
            return {"success": True, "camera": str(res[1])}
        return {"success": False, "error": str(res[1]) if res and len(res) > 1 else "Falha ao alinhar."}
    except Exception as e:
        return {"success": False, "error": str(e)}

def remove_background_plane():
    """Remove o objeto de background da cena."""
    try:
        code = """
        (
            local p = getNodeByName "Flow_AI_Background_Plane"
            if p != undefined then (
                delete p
                completeRedraw()
                true
            ) else false
        )
        """
        res = rt.execute(code)
        return {"success": True, "deleted": bool(res)}
    except Exception as e:
        return {"success": False, "error": str(e)}

# =============================================================================
# 2. ASPECTO & RESOLUÇÃO (CAMERA ASPECT LISTER REFINED)
# =============================================================================

def apply_resolution_and_aspect(width, height, aspect=None, rename_active_cam=True):
    """
    Aplica imediatamente Width e Height no Render Setup do 3ds Max,
    força atualização do diálogo e redesenha a viewport Safe Frame.
    Opcionalmente renomeia a câmera ativa para BaseName@Aspect.
    """
    try:
        width = int(round(width))
        height = int(round(height))
        if width <= 0 or height <= 0:
            return {"success": False, "error": "Dimensões inválidas."}
            
        if aspect is None:
            aspect = round(float(width) / float(height), 3)
            
        rt.renderWidth = width
        rt.renderHeight = height
        rt.renderPixelAspect = 1.0
        
        try:
            rt.renderSceneDialog.update()
        except Exception:
            pass
            
        renamed_to = None
        active_cam = rt.viewport.getCamera()
        if rename_active_cam and active_cam:
            base_name = active_cam.name.split("@")[0]
            new_name = f"{base_name}@{aspect:.3f}"
            if active_cam.name != new_name:
                active_cam.name = new_name
                renamed_to = new_name
                
        rt.displaySafeFrames = True
        rt.completeRedraw()
        
        return {
            "success": True,
            "width": width,
            "height": height,
            "aspect": aspect,
            "renamed_camera": renamed_to
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

def get_scene_cameras_with_aspect():
    """Retorna lista de câmeras com seus aspectos detectados."""
    cameras_info = []
    try:
        active_cam = rt.viewport.getCamera()
        active_cam_name = active_cam.name if active_cam else ""
        
        scene_flow_aspects = {}
        raw = rt.getAppData(rt.rootNode, SCENE_FLOW_APP_DATA_ID)
        if raw:
            try:
                sf_data = json.loads(str(raw))
                for s in sf_data.get("scenes", []):
                    c_n = s.get("camera", "")
                    w = s.get("resolution", {}).get("width", 0)
                    h = s.get("resolution", {}).get("height", 0)
                    if c_n and h > 0:
                        scene_flow_aspects[c_n] = round(float(w) / float(h), 3)
            except Exception:
                pass
                
        def_w = rt.renderWidth
        def_h = rt.renderHeight
        def_aspect = round(float(def_w) / float(def_h), 3) if def_h > 0 else 1.778
        
        for c in rt.cameras:
            if rt.isKindOf(c, rt.TargetObject):
                continue
            
            c_name = c.name
            base_name = c_name
            aspect_val = def_aspect
            has_tag = False
            
            if "@" in c_name:
                parts = c_name.split("@")
                base_name = parts[0]
                try:
                    aspect_val = round(float(parts[1]), 3)
                    has_tag = True
                except Exception:
                    pass
            elif c_name in scene_flow_aspects:
                aspect_val = scene_flow_aspects[c_name]
            elif base_name in scene_flow_aspects:
                aspect_val = scene_flow_aspects[base_name]
                
            is_active = (c_name == active_cam_name)
            
            cameras_info.append({
                "name": c_name,
                "base_name": base_name,
                "aspect": aspect_val,
                "has_aspect_tag": has_tag,
                "is_active": is_active,
                "fov": round(float(c.fov), 1) if hasattr(c, "fov") else 60.0
            })
            
        cameras_info.sort(key=lambda x: x["name"])
        return cameras_info
    except Exception as e:
        print(f"[Flow AI Tools] Erro ao listar câmeras: {e}")
        return cameras_info

def select_camera_and_apply_aspect(cam_name, aspect=None):
    """Ativa a câmera na viewport, atualiza o Safe Frame e aplica a resolução correspondente."""
    try:
        cam_node = rt.getNodeByName(cam_name)
        if not cam_node:
            return {"success": False, "error": f"Câmera '{cam_name}' não encontrada."}
            
        if aspect is None:
            if "@" in cam_name:
                try:
                    aspect = float(cam_name.split("@")[1])
                except Exception:
                    aspect = 1.778
            else:
                raw = rt.getAppData(rt.rootNode, SCENE_FLOW_APP_DATA_ID)
                if raw:
                    try:
                        sf_data = json.loads(str(raw))
                        for s in sf_data.get("scenes", []):
                            if s.get("camera") in (cam_name, cam_name.split("@")[0]):
                                w = s.get("resolution", {}).get("width", 0)
                                h = s.get("resolution", {}).get("height", 0)
                                if h > 0:
                                    aspect = round(float(w) / float(h), 3)
                                    break
                    except Exception:
                        pass
                        
        if aspect is None or aspect <= 0:
            aspect = 1.778
            
        rt.select(cam_node)
        rt.viewport.setCamera(cam_node)
        rt.displaySafeFrames = True
        
        cur_h = rt.renderHeight
        if cur_h <= 0:
            cur_h = 1080
        new_w = int(round(cur_h * aspect))
        rt.renderWidth = new_w
        
        try:
            rt.renderSceneDialog.update()
        except Exception:
            pass
            
        rt.completeRedraw()
        return {
            "success": True,
            "camera": cam_node.name,
            "aspect": aspect,
            "render_width": new_w,
            "render_height": cur_h
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

def rename_camera_aspect(cam_name, aspect_val):
    try:
        cam_node = rt.getNodeByName(cam_name)
        if not cam_node:
            return {"success": False, "error": f"Câmera '{cam_name}' não encontrada."}
            
        base_name = cam_name.split("@")[0]
        new_name = f"{base_name}@{aspect_val:.3f}"
        cam_node.name = new_name
        
        cur_h = rt.renderHeight
        if cur_h <= 0:
            cur_h = 1080
        rt.renderWidth = int(round(cur_h * aspect_val))
        
        try:
            rt.renderSceneDialog.update()
        except Exception:
            pass
            
        rt.completeRedraw()
        return {"success": True, "old_name": cam_name, "new_name": new_name, "aspect": aspect_val}
    except Exception as e:
        return {"success": False, "error": str(e)}

def batch_sync_cameras_from_scene_flow():
    try:
        raw = rt.getAppData(rt.rootNode, SCENE_FLOW_APP_DATA_ID)
        if not raw:
            return {"success": False, "error": "Nenhuma configuração do Scene Flow encontrada na cena."}
            
        data = json.loads(str(raw))
        renamed_count = 0
        
        for s in data.get("scenes", []):
            c_name = s.get("camera", "")
            if not c_name:
                continue
                
            w = s.get("resolution", {}).get("width", 1920)
            h = s.get("resolution", {}).get("height", 1080)
            if h <= 0:
                continue
            asp = round(float(w) / float(h), 3)
            
            cam_node = rt.getNodeByName(c_name)
            if not cam_node:
                base = c_name.split("@")[0]
                for c in rt.cameras:
                    if c.name.split("@")[0] == base:
                        cam_node = c
                        break
                        
            if cam_node:
                base = cam_node.name.split("@")[0]
                new_n = f"{base}@{asp:.3f}"
                if cam_node.name != new_n:
                    cam_node.name = new_n
                    renamed_count += 1
                    
        rt.completeRedraw()
        return {"success": True, "renamed_count": renamed_count}
    except Exception as e:
        return {"success": False, "error": str(e)}

# =============================================================================
# 3. SIMULATED REFLECTION GENERATOR (ESPELHOS FALSOS)
# =============================================================================

def generate_simulated_reflection():
    try:
        mirror_obj = None
        sel = rt.getCurrentSelection()
        if sel and len(sel) > 0:
            mirror_obj = sel[0]
        else:
            for o in rt.geometry:
                n = o.name.lower()
                if "espelho" in n or "mirror" in n:
                    mirror_obj = o
                    break
        
        if not mirror_obj:
            return {"success": False, "error": "Nenhum espelho selecionado ou encontrado na cena."}
        
        b_min = mirror_obj.min
        b_max = mirror_obj.max
        b_center = (b_min + b_max) * 0.5
        b_size = b_max - b_min
        
        sizes = [abs(b_size.x), abs(b_size.y), abs(b_size.z)]
        min_idx = sizes.index(min(sizes))
        
        ref_layer = get_or_create_layer(REFLECTION_LAYER_NAME)
        
        room_objs = []
        for o in rt.geometry:
            if o == mirror_obj:
                continue
            if o.layer.name == REFLECTION_LAYER_NAME:
                continue
            dist = rt.distance(o.pos, b_center)
            if dist < 2000.0:
                room_objs.append(o)
        
        if not room_objs:
            return {"success": False, "error": "Nenhum objeto ao redor do espelho para refletir."}
        
        room_objs.sort(key=lambda o: rt.distance(o.pos, b_center))
        room_objs = room_objs[:90]
        
        cloned_count = 0
        rt.theHold.Begin()
        
        ref_mat = rt.PhysicalMaterial()
        ref_mat.name = "AI_FakeReflection_Mtl"
        ref_mat.base_color = rt.color(180, 180, 190)
        ref_mat.roughness = 0.35
        
        for orig in room_objs:
            try:
                c = rt.copy(orig)
                c.name = f"Refl_{orig.name}"
                ref_layer.addNode(c)
                
                p = c.pos
                if min_idx == 0:
                    mirrored_x = 2.0 * b_center.x - p.x
                    c.pos = rt.point3(mirrored_x, p.y, p.z)
                    c.scale = rt.point3(-c.scale.x, c.scale.y, c.scale.z)
                elif min_idx == 1:
                    mirrored_y = 2.0 * b_center.y - p.y
                    c.pos = rt.point3(p.x, mirrored_y, p.z)
                    c.scale = rt.point3(c.scale.x, -c.scale.y, c.scale.z)
                else:
                    mirrored_z = 2.0 * b_center.z - p.z
                    c.pos = rt.point3(p.x, p.y, mirrored_z)
                    c.scale = rt.point3(c.scale.x, c.scale.y, -c.scale.z)
                
                c.material = ref_mat
                cloned_count += 1
            except Exception:
                continue
        
        mirror_obj.xray = True
        rt.theHold.Accept("Generate Fake Reflections")
        rt.completeRedraw()
        
        return {
            "success": True,
            "mirror_name": mirror_obj.name,
            "cloned_count": cloned_count,
            "layer": REFLECTION_LAYER_NAME
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

def clear_simulated_reflections():
    try:
        layer = rt.LayerManager.getLayerFromName(REFLECTION_LAYER_NAME)
        count = 0
        if layer:
            code = f"""
            (
                local l = LayerManager.getLayerFromName "{REFLECTION_LAYER_NAME}"
                if l != undefined do (
                    local nodesArr = #()
                    l.nodes &nodesArr
                    local c = nodesArr.count
                    delete nodesArr
                    c
                )
            )
            """
            count = rt.execute(code)
            
        for o in rt.geometry:
            n = o.name.lower()
            if "espelho" in n or "mirror" in n:
                o.xray = False
                
        rt.completeRedraw()
        return {"success": True, "deleted_count": count or 0}
    except Exception as e:
        return {"success": False, "error": str(e)}

# =============================================================================
# 4. VIEWPORT GLOWS (ILUMINAÇÃO LINEAR INDIRETA PARA IA)
# =============================================================================

def simulate_linear_viewport_lights():
    """
    O QUE FAZ:
    Na viewport, luzes CoronaLights só aparecem como caixas de arame (wireframe amarelo),
    sem projetar luminosidade real.
    Esta função gera planos com degradê suave e auto-iluminação nas posições das luzes
    lineares (sancas, cortineiros e painéis de parede).
    Ao tirar a captura para a IA (Magnific), ela reconhece esse halo e gera o efeito
    de luz rebatida/indireta foto-realista.
    """
    try:
        glow_layer = get_or_create_layer(GLOW_LAYER_NAME)
        
        assets_dir = r"C:\Users\Nick\Documents\Antigravity\Scripts\FlowViewportLed_Package\assets"
        gradient_img = os.path.join(assets_dir, "flow_led_gradient.png")
        has_gradient = os.path.exists(gradient_img)
        
        glow_mat = rt.PhysicalMaterial()
        glow_mat.name = "AI_LinearGlow_Mtl"
        glow_mat.base_color = rt.color(255, 235, 200)
        glow_mat.roughness = 0.9
        glow_mat.emission = 1.0
        glow_mat.emission_color = rt.color(255, 230, 190)
        
        if has_gradient:
            try:
                b_map = rt.Bitmaptexture(filename=gradient_img)
                glow_mat.base_color_map = b_map
                glow_mat.emission_map = b_map
            except Exception:
                pass
                
        target_lights = []
        for l in rt.lights:
            if not rt.isKindOf(l, rt.CoronaLight):
                continue
            ln = l.name.lower()
            if any(k in ln for k in ["cortin", "sanca", "forro", "painel", "led", "linear", "light00"]):
                target_lights.append(l)
                
        if not target_lights:
            return {"success": False, "error": "Nenhuma luz linear encontrada na cena."}
            
        created_count = 0
        rt.theHold.Begin()
        
        for l in target_lights:
            try:
                l_w = float(l.width) if hasattr(l, "width") else 10.0
                l_h = float(l.height) if hasattr(l, "height") else 200.0
                length_dim = max(l_w, l_h)
                glow_depth = 28.0
                
                p = rt.plane(length=glow_depth, width=length_dim, lengthsegs=2, widthsegs=4, material=glow_mat)
                p.name = f"Glow_{l.name}"
                p.transform = l.transform
                
                if l.transform.row3.z > 0.5:
                    p.pos = l.pos + rt.point3(0, 0, 5.0)
                else:
                    p.pos = l.pos - rt.point3(0, 0, 5.0)
                    
                glow_layer.addNode(p)
                created_count += 1
            except Exception:
                continue
                
        rt.theHold.Accept("Simulate Linear Viewport Lights")
        rt.completeRedraw()
        return {"success": True, "created_count": created_count, "layer": GLOW_LAYER_NAME}
    except Exception as e:
        return {"success": False, "error": str(e)}

def clear_linear_viewport_lights():
    """Remove os halos temporários de iluminação da cena."""
    try:
        layer = rt.LayerManager.getLayerFromName(GLOW_LAYER_NAME)
        count = 0
        if layer:
            code = f"""
            (
                local l = LayerManager.getLayerFromName "{GLOW_LAYER_NAME}"
                if l != undefined do (
                    local nodesArr = #()
                    l.nodes &nodesArr
                    local c = nodesArr.count
                    delete nodesArr
                    c
                )
            )
            """
            count = rt.execute(code)
            
        rt.completeRedraw()
        return {"success": True, "deleted_count": count or 0}
    except Exception as e:
        return {"success": False, "error": str(e)}

def rotate_scale_to_camera():
    """Gira a pessoa/escala selecionada de frente para a câmera ativa."""
    try:
        import flow_ai_scale_manager
        return flow_ai_scale_manager.rotate_selected_to_camera()
    except Exception as e:
        return {"success": False, "error": str(e)}

# =============================================================================
# 5. GLASS & WATER TRANSPARENCY FIXER
# =============================================================================

def toggle_glass_transparency(force_state=None):
    try:
        code = """
        (
            local glassKeywords = #("*glass*", "*vidro*", "*water*", "*pool*", "*agua*", "*cristal*", "*pele_vidro*")
            local targetObjs = #()
            
            for o in geometry do (
                local hit = false
                local oName = toLower o.name
                for kw in glassKeywords do (
                    if matchPattern oName pattern:kw do hit = true
                )
                if not hit and o.material != undefined do (
                    local mName = toLower o.material.name
                    for kw in glassKeywords do (
                        if matchPattern mName pattern:kw do hit = true
                    )
                )
                if hit do append targetObjs o
            )
            
            local currentState = false
            if targetObjs.count > 0 do (
                currentState = targetObjs[1].xray
            )
            
            local newState = not currentState
            for o in targetObjs do (
                o.xray = newState
            )
            completeRedraw()
            
            #(targetObjs.count, newState)
        )
        """
        res = rt.execute(code)
        count = int(res[0])
        new_state = bool(res[1])
        return {
            "success": True,
            "count": count,
            "xray_active": new_state
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

# =============================================================================
# 6. REFINED 3D ANATOMICAL MANNEQUIN & FLOOR PICKER
# =============================================================================

def get_detected_floor():
    try:
        code = """
        (
            local sel = for s in getCurrentSelection() where s.layer.name != "_AI_Reference_Dummies" and s.layer.name != "_AI_Simulated_Reflections" collect s
            local res = undefined
            if sel.count > 0 then (
                res = #(sel[1].name, sel[1].max.z as float)
            ) else (
                local kw = #("*piso*", "*floor*", "*laje*", "*ground*")
                for kwItem in kw while res == undefined do (
                    for o in geometry while res == undefined do (
                        if o.layer.name != "_AI_Reference_Dummies" and o.layer.name != "_AI_Simulated_Reflections" do (
                            if matchPattern (toLower o.name) pattern:kwItem do (
                                res = #(o.name, o.max.z as float)
                            )
                        )
                    )
                )
            )
            if res == undefined do res = #("Default (0.0)", 0.0)
            res
        )
        """
        res = rt.execute(code)
        return {
            "floor_name": str(res[0]),
            "floor_z": round(float(res[1]), 2)
        }
    except Exception as e:
        return {"floor_name": "Default (0.0)", "floor_z": 0.0}

def pick_floor_surface():
    try:
        code = """
        (
            local picked = pickObject message:"Clique na superfície do piso na viewport..." filter:(fn f o = o.layer.name != "_AI_Reference_Dummies" and o.layer.name != "_AI_Simulated_Reflections")
            if picked != undefined then (
                #(picked.name, picked.max.z as float)
            ) else (
                #("cancelled", 0.0)
            )
        )
        """
        res = rt.execute(code)
        if res and str(res[0]) != "cancelled":
            return {
                "success": True,
                "floor_name": str(res[0]),
                "floor_z": round(float(res[1]), 2)
            }
        return {"success": False, "cancelled": True}
    except Exception as e:
        return {"success": False, "error": str(e)}

def snap_selected_to_floor(target_floor_z=None):
    """
    Nivela a seleção no piso.
    Se o objeto estiver sobre uma superfície (plana ou inclinada como calçada/rampa),
    faz raycast vertical para baixo para pousar a sola exatamente na face inclinada da malha,
    mantendo a postura 100% vertical (Z-Up, sem tombar a pessoa).
    Caso não haja malha diretamente embaixo, posiciona no target_floor_z padrão.
    """
    try:
        if target_floor_z is None:
            target_floor_z = get_detected_floor().get("floor_z", 0.0)

        ms_code = f"""
        (
            theHold.Begin()
            local targets = selection as array
            if targets.count == 0 do (
                local l = LayerManager.getLayerFromName "{DUMMY_LAYER_NAME}"
                if l != undefined do l.nodes &targets
            )
            
            local adjustedCount = 0
            for obj in targets where isValidNode obj do (
                -- Alinha o pivot na base absoluta dos sapatos/rodas
                obj.pivot = [obj.pos.x, obj.pos.y, obj.min.z]
                
                -- Raycast vertical para detectar superfície inclinada logo abaixo
                local downRay = ray [obj.pos.x, obj.pos.y, 100000.0] [0, 0, -1]
                local bestHitZ = -1e9
                local foundHit = false
                
                for s in geometry where s != obj and not (matchPattern s.name pattern:"AI_*") do (
                    local h = intersectRay s downRay
                    if h != undefined and h.pos.z > bestHitZ do (
                        bestHitZ = h.pos.z
                        foundHit = true
                    )
                )
                
                if foundHit then (
                    obj.pos.z = bestHitZ
                ) else (
                    obj.pos.z = {float(target_floor_z)}
                )
                
                -- Trava rotação em Z-Up (humano sempre vertical na gravidade, nunca torto!)
                local curRotZ = obj.rotation.z_rotation
                obj.rotation = eulerangles 0 0 curRotZ
                adjustedCount += 1
            )
            theHold.Accept "Smart Snap to Floor"
            completeRedraw()
            adjustedCount
        )
        """
        cnt = rt.execute(ms_code)
        return {"success": True, "count": int(cnt) if cnt else 0, "floor_z": float(target_floor_z)}
    except Exception as e:
        return {"success": False, "error": str(e)}

def inject_reference_dummy(dummy_type="male_standing", floor_z=None, replace_selected=True, lang="pt"):
    """
    Insere uma pessoa / escala 3D com sola dos pés no solo (Z=floor_z) e pivot na base.
    Tenta mesclar o arquivo .max da biblioteca oficial e, caso não exista, gera o manequim procedural.
    Nomeia o objeto conforme o idioma selecionado (PT, EN ou ES).
    """
    try:
        if floor_z is None:
            detected = get_detected_floor()
            floor_z = detected.get("floor_z", 0.0)

        # Mapeamento para os novos modelos .max
        model_map = {
            "male_standing": "Homem_em_Pe",
            "female_standing": "Mulher_em_Pe",
            "sitting": "Homem_Sentado_Laptop",
            "bike": "Ciclista"
        }
        model_id = model_map.get(dummy_type, dummy_type)

        try:
            import flow_ai_scale_manager
            res = flow_ai_scale_manager.merge_scale_model(model_id, floor_z=floor_z, replace_selected=replace_selected, lang=lang)
            if res.get("success"):
                return res
        except Exception:
            pass
            
        pos_x = 0.0
        pos_y = 0.0
        sel = rt.getCurrentSelection()
        if sel and len(sel) > 0 and sel[0].layer.name != DUMMY_LAYER_NAME:
            pos_x = float(sel[0].pos.x)
            pos_y = float(sel[0].pos.y)
        else:
            cam = rt.viewport.getCamera()
            if cam:
                cam_tm = cam.transform
                fwd = -cam_tm.row3
                target_pt = cam.pos + fwd * 350.0
                pos_x = float(target_pt.x)
                pos_y = float(target_pt.y)
                
        ms_code = f"""
        (
            theHold.Begin()
            local isMale = ("{dummy_type}" == "male_standing")
            local isSitting = ("{dummy_type}" == "sitting")
            local h = if isMale then 178.0 else (if isSitting then 130.0 else 168.0)
            local sW = if isMale then 44.0 else 38.0
            local wW = if isMale then 30.0 else 26.0
            local hipW = if isMale then 34.0 else 36.0
            
            local mat = physicalMaterial name:"AI_Mtl_Mannequin_Clay" base_color:(color 225 228 232) roughness:0.55
            local parts = #()
            
            if isSitting then (
                local footL = box length:24.0 width:8.5 height:5.0 pos:[-sW*0.25, -28.0, 0.0] material:mat
                local footR = box length:24.0 width:8.5 height:5.0 pos:[ sW*0.25, -28.0, 0.0] material:mat
                local calfL = cylinder radius1:4.8 radius2:4.0 height:42.0 sides:16 pos:[-sW*0.25, -28.0, 5.0] material:mat
                local calfR = cylinder radius1:4.8 radius2:4.0 height:42.0 sides:16 pos:[ sW*0.25, -28.0, 5.0] material:mat
                local kneeL = sphere radius:5.2 segs:14 pos:[-sW*0.25, -28.0, 48.0] material:mat
                local kneeR = sphere radius:5.2 segs:14 pos:[ sW*0.25, -28.0, 48.0] material:mat
                local thighL = box length:40.0 width:11.0 height:10.0 pos:[-sW*0.25, -8.0, 44.0] material:mat
                local thighR = box length:40.0 width:11.0 height:10.0 pos:[ sW*0.25, -8.0, 44.0] material:mat
                local hip = box length:20.0 width:hipW height:12.0 pos:[0, 8.0, 44.0] material:mat
                local torso = box length:22.0 width:sW height:42.0 pos:[0, 8.0, 56.0] material:mat
                local shL = sphere radius:5.5 segs:14 pos:[-sW*0.52, 8.0, 94.0] material:mat
                local shR = sphere radius:5.5 segs:14 pos:[ sW*0.52, 8.0, 94.0] material:mat
                local armL = cylinder radius1:4.4 radius2:3.6 height:26.0 sides:14 pos:[-sW*0.52, 8.0, 68.0] material:mat
                local armR = cylinder radius1:4.4 radius2:3.6 height:26.0 sides:14 pos:[ sW*0.52, 8.0, 68.0] material:mat
                local neck = cylinder radius:5.0 height:8.0 sides:14 pos:[0, 8.0, 98.0] material:mat
                local head = sphere radius:11.0 segs:16 pos:[0, 8.0, 115.0] material:mat
                local nose = cone radius1:2.0 radius2:0.5 height:5.0 sides:10 pos:[0, -3.0, 115.0] material:mat
                rotate nose (angleaxis -90 [1,0,0])
                join parts #(footL, footR, calfL, calfR, kneeL, kneeR, thighL, thighR, hip, torso, shL, shR, armL, armR, neck, head, nose)
            ) else (
                local footLen = if isMale then 27.0 else 24.0
                local footW = if isMale then 9.5 else 8.5
                local footH = 5.0
                local footL = box length:footLen width:footW height:footH pos:[-sW*0.25, -footLen*0.25, 0.0] material:mat
                local footR = box length:footLen width:footW height:footH pos:[ sW*0.25, -footLen*0.25, 0.0] material:mat
                local ankleL = sphere radius:4.0 segs:14 pos:[-sW*0.25, 0.0, footH + 2.0] material:mat
                local ankleR = sphere radius:4.0 segs:14 pos:[ sW*0.25, 0.0, footH + 2.0] material:mat
                local calfH = 38.0
                local calfL = cylinder radius1:5.2 radius2:4.0 height:calfH sides:16 pos:[-sW*0.25, 0.0, footH + 4.0] material:mat
                local calfR = cylinder radius1:5.2 radius2:4.0 height:calfH sides:16 pos:[ sW*0.25, 0.0, footH + 4.0] material:mat
                local kneeZ = footH + 4.0 + calfH + 2.0
                local kneeL = sphere radius:5.2 segs:14 pos:[-sW*0.25, 0.0, kneeZ] material:mat
                local kneeR = sphere radius:5.2 segs:14 pos:[ sW*0.25, 0.0, kneeZ] material:mat
                local thighH = 40.0
                local thighL = cylinder radius1:7.2 radius2:5.2 height:thighH sides:16 pos:[-sW*0.25, 0.0, kneeZ + 3.0] material:mat
                local thighR = cylinder radius1:7.2 radius2:5.2 height:thighH sides:16 pos:[ sW*0.25, 0.0, kneeZ + 3.0] material:mat
                local hipZ = kneeZ + 3.0 + thighH + 3.0
                local hipL = sphere radius:6.0 segs:14 pos:[-sW*0.25, 0.0, hipZ] material:mat
                local hipR = sphere radius:6.0 segs:14 pos:[ sW*0.25, 0.0, hipZ] material:mat
                local pelvis = box length:20.0 width:hipW height:14.0 pos:[0, 0, hipZ - 3.0] material:mat
                local torsoZ = hipZ + 12.0
                local torsoH = 42.0
                local torso = box length:22.0 width:sW height:torsoH pos:[0, 0, torsoZ] material:mat
                local shZ = torsoZ + torsoH - 4.0
                local shL = sphere radius:5.5 segs:14 pos:[-sW*0.52, 0.0, shZ] material:mat
                local shR = sphere radius:5.5 segs:14 pos:[ sW*0.52, 0.0, shZ] material:mat
                local armH = 28.0
                local armL = cylinder radius1:4.6 radius2:3.8 height:armH sides:14 pos:[-sW*0.52, 0.0, shZ - armH] material:mat
                local armR = cylinder radius1:4.6 radius2:3.8 height:armH sides:14 pos:[ sW*0.52, 0.0, shZ - armH] material:mat
                local elbZ = shZ - armH - 2.0
                local elbL = sphere radius:4.0 segs:14 pos:[-sW*0.52, 0.0, elbZ] material:mat
                local elbR = sphere radius:4.0 segs:14 pos:[ sW*0.52, 0.0, elbZ] material:mat
                local foreH = 26.0
                local foreL = cylinder radius1:3.8 radius2:3.0 height:foreH sides:14 pos:[-sW*0.52, 0.0, elbZ - foreH] material:mat
                local foreR = cylinder radius1:3.8 radius2:3.0 height:foreH sides:14 pos:[ sW*0.52, 0.0, elbZ - foreH] material:mat
                local handZ = elbZ - foreH - 3.0
                local handL = box length:8.0 width:4.5 height:10.0 pos:[-sW*0.52, -2.0, handZ - 10.0] material:mat
                local handR = box length:8.0 width:4.5 height:10.0 pos:[ sW*0.52, -2.0, handZ - 10.0] material:mat
                local neckZ = torsoZ + torsoH
                local neck = cylinder radius:5.0 height:9.0 sides:14 pos:[0, 0, neckZ] material:mat
                local headZ = neckZ + 8.0 + 11.0
                local head = sphere radius:11.0 segs:16 pos:[0, 0, headZ] material:mat
                local nose = cone radius1:2.0 radius2:0.5 height:5.0 sides:10 pos:[0, -11.0, headZ] material:mat
                rotate nose (angleaxis -90 [1,0,0])
                join parts #(footL, footR, ankleL, ankleR, calfL, calfR, kneeL, kneeR, thighL, thighR, hipL, hipR, pelvis, torso, shL, shR, armL, armR, elbL, elbR, foreL, foreR, handL, handR, neck, head, nose)
            )
            
            local mainObj = parts[1]
            convertToPoly mainObj
            for i = 2 to parts.count do (
                mainObj.attach parts[i] mainObj
            )
            
            mainObj.name = uniqueName ("AI_Mannequin_" + "{dummy_type}")
            mainObj.pivot = [mainObj.pos.x, mainObj.pos.y, 0.0]
            mainObj.pos = [{pos_x}, {pos_y}, {floor_z}]
            
            local l = LayerManager.getLayerFromName "{DUMMY_LAYER_NAME}"
            if l == undefined do l = LayerManager.newLayerFromName "{DUMMY_LAYER_NAME}"
            l.addNode mainObj
            
            theHold.Accept "Inject AI Dummy"
            select mainObj
            completeRedraw()
            mainObj.name
        )
        """
        dummy_name = rt.execute(ms_code)
        
        return {
            "success": True,
            "dummy_name": str(dummy_name),
            "floor_z": floor_z,
            "pos": (pos_x, pos_y, floor_z)
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

def delete_reference_dummies():
    try:
        code = f"""
        (
            local l = LayerManager.getLayerFromName "{DUMMY_LAYER_NAME}"
            if l != undefined do (
                local nodesArr = #()
                l.nodes &nodesArr
                local c = nodesArr.count
                delete nodesArr
                c
            )
        )
        """
        count = rt.execute(code)
        rt.completeRedraw()
        return {"success": True, "deleted_count": count or 0}
    except Exception as e:
        return {"success": False, "error": str(e)}

def drop_scale_model_at_screen_pos(model_id, screen_x, screen_y, floor_z=0.0, lang="pt"):
    """Realiza o drop da escala humana na viewport em coordenadas globais de tela."""
    try:
        import flow_ai_scale_manager
        return flow_ai_scale_manager.drop_scale_model_at_screen_pos(model_id, screen_x, screen_y, floor_z=floor_z, lang=lang)
    except Exception as e:
        return {"success": False, "error": str(e)}

def rotate_scale_to_camera():
    """Gira a pessoa/escala selecionada de frente para a câmera ativa."""
    try:
        import flow_ai_scale_manager
        return flow_ai_scale_manager.rotate_selected_to_camera()
    except Exception as e:
        return {"success": False, "error": str(e)}

# =============================================================================
# 7. PROMPT & METADATA ASSISTANT
# =============================================================================

def generate_prompt_metadata(camera_name=None):
    try:
        cam = None
        if camera_name:
            cam = rt.getNodeByName(camera_name)
        if not cam:
            cam = rt.viewport.getCamera()
        if not cam:
            for obj in rt.selection:
                if rt.isKindOf(obj, rt.Camera):
                    cam = obj
                    break
        if not cam and rt.cameras.count > 0:
            for c in rt.cameras:
                if not rt.isKindOf(c, rt.TargetObject):
                    cam = c
                    break

        cam_text = "eye-level perspective"
        lens_text = "50mm prime architectural lens"
        
        if cam:
            fl = None
            for prop in ["focalLength", "focal_length", "focal"]:
                try:
                    val = rt.getProperty(cam, prop)
                    if val and float(val) > 0:
                        fl = float(val)
                        break
                except Exception:
                    pass
            
            if fl is None:
                for prop in ["focalLength", "focal_length"]:
                    if hasattr(cam, prop):
                        try:
                            v = getattr(cam, prop)
                            if v and float(v) > 0:
                                fl = float(v)
                                break
                        except Exception:
                            pass
            
            if fl is None:
                try:
                    fov = float(cam.fov)
                    if fov > 0:
                        fl = 18.0 / math.tan(math.radians(fov / 2.0))
                except Exception:
                    pass
            
            if fl is not None:
                fl_int = int(round(fl))
                if fl_int <= 20:
                    lens_text = f"{fl_int}mm ultra-wide architectural lens"
                elif fl_int <= 30:
                    lens_text = f"{fl_int}mm wide-angle interior lens"
                elif fl_int <= 55:
                    lens_text = f"{fl_int}mm natural perspective architectural lens"
                elif fl_int <= 90:
                    lens_text = f"{fl_int}mm portrait & architectural detail lens"
                else:
                    lens_text = f"{fl_int}mm telephoto architectural detail lens"
                
            try:
                z_pos = float(cam.pos.z)
                if z_pos < 680.0:
                    cam_text = "low-angle dramatic perspective"
                elif z_pos > 850.0:
                    cam_text = "elevated architectural perspective"
                else:
                    cam_text = "human eye-level straight architectural shot"
            except Exception:
                pass
        
        light_text = "soft ambient interior lighting with warm recessed architectural LEDs"
        has_sun = False
        sun_elevation = 45.0
        
        for l in rt.lights:
            n = l.name.lower()
            if "sun" in n or "corona_sun" in n or "sol" in n:
                has_sun = True
                try:
                    target = l.target
                    if target:
                        dir_v = l.pos - target.pos
                        horiz_dist = math.sqrt(dir_v.x**2 + dir_v.y**2)
                        sun_elevation = math.degrees(math.atan2(dir_v.z, max(1.0, horiz_dist)))
                except Exception:
                    pass
                break
                
        if has_sun:
            if sun_elevation < 20.0:
                light_text = "warm golden hour direct sunlight casting long soft shadows, balanced with ambient architectural LED accents"
            elif sun_elevation < 50.0:
                light_text = "natural bright daylight streaming through openings, clear soft shadows, elegant interior lighting"
            else:
                light_text = "overhead midday daylight, crisp clean architectural illumination"
                
        prompt = (
            f"Award-winning architectural photograph, high-end luxury pilates/wellness space, {lens_text}, {cam_text}, "
            f"{light_text}, realistic material textures, subtle depth of field, photorealistic, 8k resolution, "
            f"architectural digest style, cinematic atmosphere, perfectly balanced exposure."
        )
        
        q_app = QtWidgets.QApplication.instance()
        if q_app:
            q_app.clipboard().setText(prompt)
            
        return {
            "success": True,
            "prompt": prompt,
            "camera": cam.name if cam else "Perspective",
            "lens": lens_text,
            "lighting": light_text
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

# =============================================================================
# 8. FLOOR FLOW & CORONA MULTI-SUB (INTEGRAÇÃO NATIVA v1.9.0)
# =============================================================================

MAXSCRIPT_FLOORFLOW_ENGINE = """
global flowHub_isFGInstalled = fn flowHub_isFGInstalled = (
    local fgClass = execute "FloorGenerator"
    (fgClass != undefined and isKindOf fgClass MAXClass)
)

global flowHub_getFGModifier = fn flowHub_getFGModifier nodeObj = (
    if nodeObj == undefined or not (isValidNode nodeObj) do return undefined
    for m in nodeObj.modifiers do (
        if (classOf m as string) == "FloorGenerator" do return m
    )
    undefined
)

global flowHub_applyPropertiesToFG = fn flowHub_applyPropertiesToFG fgMod patIdx lenVal widVal groutVal offVal extVal bevVal angVal hasTextures:false doExtrude:true doBevel:true = (
    if fgMod == undefined do return false

    local pIndex = patIdx
    if isProperty fgMod #FloorPattern then fgMod.FloorPattern = pIndex
    else if isProperty fgMod #floorPattern then fgMod.floorPattern = pIndex
    else if isProperty fgMod #pattern then fgMod.pattern = pIndex

    if isProperty fgMod #Length then fgMod.Length = lenVal
    else if isProperty fgMod #length then fgMod.length = lenVal
    else if isProperty fgMod #maxLength then fgMod.maxLength = lenVal
    else if isProperty fgMod #boardLength then fgMod.boardLength = lenVal
    if isProperty fgMod #minLength do fgMod.minLength = lenVal

    if isProperty fgMod #Width then fgMod.Width = widVal
    else if isProperty fgMod #width then fgMod.width = widVal
    else if isProperty fgMod #maxWidth then fgMod.maxWidth = widVal
    else if isProperty fgMod #boardWidth then fgMod.boardWidth = widVal
    if isProperty fgMod #minWidth do fgMod.minWidth = widVal

    if isProperty fgMod #GroutLength then fgMod.GroutLength = groutVal
    else if isProperty fgMod #groutLen then fgMod.groutLen = groutVal
    else if isProperty fgMod #grout then fgMod.grout = groutVal

    if isProperty fgMod #GroutWidth then fgMod.GroutWidth = groutVal
    else if isProperty fgMod #groutWid then fgMod.groutWid = groutVal

    if isProperty fgMod #Grout_L do fgMod.Grout_L = true

    if isProperty fgMod #MinRowOffset then fgMod.MinRowOffset = offVal
    else if isProperty fgMod #minOffset then fgMod.minOffset = offVal
    else if isProperty fgMod #rowOffset then fgMod.rowOffset = offVal
    else if isProperty fgMod #offset then fgMod.offset = offVal

    if isProperty fgMod #MaxRowOffset then fgMod.MaxRowOffset = offVal
    if isProperty fgMod #RowOffset_L do fgMod.RowOffset_L = true

    if isProperty fgMod #DoExtrude do fgMod.DoExtrude = doExtrude
    if isProperty fgMod #Extrude then fgMod.Extrude = extVal
    else if isProperty fgMod #extrude then fgMod.extrude = extVal
    else if isProperty fgMod #extrudeHeight then fgMod.extrudeHeight = extVal

    if isProperty fgMod #DoBevel do fgMod.DoBevel = doBevel
    if isProperty fgMod #Bevel then fgMod.Bevel = bevVal
    else if isProperty fgMod #bevel then fgMod.bevel = bevVal
    else if isProperty fgMod #bevelHeight then fgMod.bevelHeight = bevVal

    if isProperty fgMod #Direction then fgMod.Direction = angVal
    else if isProperty fgMod #direction then fgMod.direction = angVal
    else if isProperty fgMod #floorAngle then fgMod.floorAngle = angVal
    else if isProperty fgMod #angle then fgMod.angle = angVal
    else if isProperty fgMod #rotation then fgMod.rotation = angVal

    if hasTextures do (
        if isProperty fgMod #FlipU do fgMod.FlipU = true
        if isProperty fgMod #FlipV do fgMod.FlipV = true
        if isProperty fgMod #RandomOffsetU do fgMod.RandomOffsetU = true
        if isProperty fgMod #RandomOffsetV do fgMod.RandomOffsetV = true
    )

    true
)

global flowHub_syncLiveFG = fn flowHub_syncLiveFG patIdx lenVal widVal groutVal offVal extVal bevVal angVal hasTextures:false doExtrude:true doBevel:true = (
    if selection.count == 1 do (
        local fgMod = flowHub_getFGModifier selection[1]
        if fgMod != undefined do (
            flowHub_applyPropertiesToFG fgMod patIdx lenVal widVal groutVal offVal extVal bevVal angVal hasTextures:hasTextures doExtrude:doExtrude doBevel:doBevel
            redrawViews()
            return true
        )
    )
    false
)

global flowHub_createCoronaMultiSub = fn flowHub_createCoronaMultiSub effectiveFiles targetNodes:undefined applyMbe:true openSme:true = (
    if effectiveFiles == undefined or effectiveFiles.count == 0 do return undefined

    local firstFile = effectiveFiles[1]
    local folderPath = trimRight (getFilenamePath firstFile) "\\/"
    local leafName = filenameFromPath folderPath
    if (toLower leafName == "maps" or toLower leafName == "textures" or toLower leafName == "map" or toLower leafName == "texture") do (
        local parentDir = trimRight (getFilenamePath folderPath) "\\/"
        local parentName = filenameFromPath parentDir
        if parentName != "" then leafName = parentName
        else leafName = (getFilenameFile firstFile)
    )
    if leafName == "" do leafName = "Floor_MultiSub"
    local multiMatName = "MultiSub_" + leafName

    local multiMat = MultiMaterial name:multiMatName numsubs:effectiveFiles.count

    for i = 1 to effectiveFiles.count do (
        local texPath = effectiveFiles[i]
        local subName = getFilenameFile texPath

        local subMtl = if CoronaPhysicalMtl != undefined then (
            local pm = CoronaPhysicalMtl name:subName
            if isProperty pm #roughness do pm.roughness = 0.40
            pm
        ) else if CoronaLegacyMtl != undefined then (
            CoronaLegacyMtl name:subName
        ) else (
            StandardMaterial name:subName
        )

        local bmpMap = if CoronaBitmap != undefined then (
            CoronaBitmap filename:texPath
        ) else (
            BitmapTexture filename:texPath
        )

        if isProperty subMtl #baseTexmap then subMtl.baseTexmap = bmpMap
        else if isProperty subMtl #texmapDiffuse then subMtl.texmapDiffuse = bmpMap
        else if isProperty subMtl #diffuseMap then subMtl.diffuseMap = bmpMap

        try (showTextureMap subMtl bmpMap true) catch ()

        multiMat.materialList[i] = subMtl
        multiMat.names[i] = subName
    )

    try (showTextureMap multiMat true) catch ()

    if openSme do (
        try (
            if not (sme.isOpen()) do sme.Open()
            if sme.GetNumViews() == 0 do sme.CreateView "Floor MultiSub"
            local view = sme.GetView (sme.activeView)
            if view != undefined do (
                local numNodes = view.GetNumNodes()
                local posX = 0
                if numNodes > 0 do (
                    for nIdx = 1 to numNodes do (
                        local n = view.GetNode nIdx
                        if n != undefined and n.position != undefined and n.position.x > posX do (
                            posX = n.position.x
                        )
                    )
                    posX += 450
                )
                local nodePos = [posX, 0]
                view.CreateNode multiMat &nodePos
                local rootNode = view.GetNodeByRef multiMat
                if rootNode != undefined do ( try(rootNode.hideUnusedNodeSlots = true) catch() )
                try (view.ZoomExtents()) catch()
            )
        ) catch ()
    )

    if targetNodes != undefined do (
        local nodeList = if isKindOf targetNodes Array then targetNodes else #(targetNodes)
        for obj in nodeList where (isValidNode obj) do (
            obj.material = multiMat
            
            local fg = flowHub_getFGModifier obj
            if fg != undefined do (
                if isProperty fg #FlipU do fg.FlipU = true
                if isProperty fg #FlipV do fg.FlipV = true
                if isProperty fg #RandomOffsetU do fg.RandomOffsetU = true
                if isProperty fg #RandomOffsetV do fg.RandomOffsetV = true
            )

            if applyMbe do (
                local existingMbe = undefined
                for m in obj.modifiers where (classof m == MaterialByElement) do (
                    existingMbe = m
                    exit
                )
                if existingMbe != undefined then (
                    existingMbe.method = 0
                    existingMbe.Material_ID_Count = effectiveFiles.count
                ) else (
                    local newMbe = MaterialByElement()
                    newMbe.method = 0
                    newMbe.Material_ID_Count = effectiveFiles.count
                    addModifier obj newMbe
                )
            )
        )
    )

    multiMat
)

global flowHub_randomizeSeeds = fn flowHub_randomizeSeeds = (
    if selection.count == 0 do return 0
    local anyChanged = false
    local newSeedVal = random 1 99999
    for obj in selection do (
        local fg = flowHub_getFGModifier obj
        if fg != undefined do (
            if isProperty fg #Seed then fg.Seed = newSeedVal
            else if isProperty fg #seed then fg.seed = newSeedVal
            anyChanged = true
        )
        for m in obj.modifiers where (classof m == MaterialByElement) do (
            if isProperty m #Random_Seed do (
                m.Random_Seed = random 1 99999
                anyChanged = true
            )
        )
    )
    if anyChanged do redrawViews()
    newSeedVal
)

global flowHub_generateFloor = fn flowHub_generateFloor origObj patIdx lenVal widVal groutVal offVal extVal bevVal angVal hideOrig:false doExtrude:true doBevel:true = (
    if not (flowHub_isFGInstalled()) do (
        return #("error", "FG_NOT_INSTALLED", false, 0.0)
    )

    if origObj == undefined or not (isValidNode origObj) or not (canConvertTo origObj Editable_Poly) do (
        return #("error", "INVALID_SELECTION", false, 0.0)
    )

    local fgClass = execute "FloorGenerator"
    local baseMat = origObj.material
    local baseCopy = copy origObj
    baseCopy.name = uniqueName (origObj.name + "_FloorGen_")
    baseCopy.wirecolor = color 80 160 220
    convertTo baseCopy Editable_Poly

    -- 1. Filtra faces voltadas para cima (+Z) em coordenadas de mundo (World Space)
    local numFaces = polyop.getNumFaces baseCopy
    local topFaces = #{}

    for f = 1 to numFaces do (
        local fNormal = in coordsys world (polyop.getFaceNormal baseCopy f)
        if fNormal.z > 0.90 do topFaces[f] = true
    )

    if topFaces.numberset == 0 do (
        delete baseCopy
        return #("error", "NO_TOP_FACES", false, 0.0)
    )

    -- 2. Deleta faces laterais e inferiores
    local facesToDelete = #{1..numFaces} - topFaces
    if facesToDelete.numberset > 0 do (
        polyop.deleteFaces baseCopy facesToDelete delIsoVerts:true
    )

    -- 3. ResetXForm e soldagem
    ResetXForm baseCopy
    convertTo baseCopy Editable_Poly

    baseCopy.weldThreshold = 0.1
    polyop.weldVertsByThreshold baseCopy #{1..(polyop.getNumVerts baseCopy)}

    -- 4. Análise e nivelamento em Z
    local numVerts = polyop.getNumVerts baseCopy
    local minZ = 1e9
    local maxZ = -1e9
    for v = 1 to numVerts do (
        local p = polyop.getVert baseCopy v
        if p.z < minZ do minZ = p.z
        if p.z > maxZ do maxZ = p.z
    )

    local zDiff = maxZ - minZ
    local hasMultiLevels = (zDiff > 0.05)

    for v = 1 to numVerts do (
        local p = polyop.getVert baseCopy v
        polyop.setVert baseCopy v [p.x, p.y, maxZ]
    )

    baseCopy.DeleteIsoVerts()

    -- 5. Aplica FloorGenerator
    local fgMod = fgClass()
    flowHub_applyPropertiesToFG fgMod patIdx lenVal widVal groutVal offVal extVal bevVal angVal hasTextures:false doExtrude:doExtrude doBevel:doBevel
    addModifier baseCopy fgMod

    if baseMat != undefined do baseCopy.material = baseMat

    if hideOrig do hide origObj

    select baseCopy
    redrawViews()

    #("ok", baseCopy.name, hasMultiLevels, zDiff)
)
"""

def init_floorflow_engine():
    """Inicializa os métodos globais MaxScript do Floor Flow no runtime do 3ds Max."""
    try:
        rt.execute(MAXSCRIPT_FLOORFLOW_ENGINE)
        return True
    except Exception as e:
        print(f"[Flow AI Tools] Erro ao inicializar Floor Flow Engine: {e}")
        return False

# Inicialização automática do motor Floor Flow
init_floorflow_engine()

import re

def natural_sort_key(s):
    """Chave para ordenação natural alfanumérica (ex: tile_2 antes de tile_10)."""
    return [int(text) if text.isdigit() else text.lower() for text in re.split(r'(\d+)', s)]

def filter_texture_files(files_list, suffix_filter="_rb, bump, displace, normal, rough, gloss, refl", filter_enabled=True):
    """
    Filtra a lista de texturas mantendo apenas os mapas Diffuse/Base se filter_enabled=True,
    removendo arquivos que contenham sufixos como _rb, bump, normal, rough, etc.
    Retorna a lista com ordenação alfanumérica natural.
    """
    if not files_list:
        return []
    valid_exts = {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".tga", ".bmp", ".webp", ".exr"}
    tokens = [t.strip().lower() for t in re.split(r'[,;]', suffix_filter) if t.strip()]

    filtered = []
    for f in files_list:
        if not os.path.exists(f):
            continue
        ext = os.path.splitext(f)[1].lower()
        if ext not in valid_exts:
            continue
        basename = os.path.splitext(os.path.basename(f))[0].lower()

        if filter_enabled and tokens:
            matched = any(tok in basename for tok in tokens)
            if matched:
                continue
        filtered.append(f.replace("\\", "/"))

    filtered.sort(key=natural_sort_key)
    return filtered

def is_floor_generator_installed():
    """Verifica se o plugin FloorGenerator está instalado no 3ds Max."""
    try:
        init_floorflow_engine()
        res = rt.execute("flowHub_isFGInstalled()")
        return bool(res)
    except Exception:
        return False

def generate_floor(pattern_idx, length, width, grout, offset, extrude, bevel, angle,
                   hide_orig=False, apply_mbe=True, open_sme=True,
                   raw_textures=None, suffix_filter="_rb, bump, displace, normal, rough, gloss, refl", filter_enabled=True,
                   do_extrude=True, do_bevel=True):
    """
    Gera geometria paramétrica com FloorGenerator a partir da seleção atual:
    - Filtra faces voltadas para cima (+Z) em world space.
    - Analisa e nivela automaticamente desníveis (> 0.05 cm) na cota máxima.
    - Aplica modificador FloorGenerator com os parâmetros e presets calibrados.
    - Se houver texturas carregadas, cria e aplica o Corona Multi-Sub + MaterialByElement.
    """
    init_floorflow_engine()

    sel = rt.selection
    if not sel or len(sel) == 0:
        return {"success": False, "error": "Selecione uma geometria base (Plane/Box) primeiro."}

    orig_obj = sel[0]
    escaped_orig = orig_obj.name.replace('"', '\\"').replace("'", "\\'")

    ms_cmd = f"flowHub_generateFloor (getNodeByName \"{escaped_orig}\") {pattern_idx} {length} {width} {grout} {offset} {extrude} {bevel} {angle} hideOrig:{'true' if hide_orig else 'false'} doExtrude:{'true' if do_extrude else 'false'} doBevel:{'true' if do_bevel else 'false'}"
    res = rt.execute(ms_cmd)

    if not res or len(res) < 4:
        return {"success": False, "error": "Falha na execução do gerador de piso."}

    status = str(res[0])
    if status != "ok":
        err_code = str(res[1])
        if err_code == "FG_NOT_INSTALLED":
            return {"success": False, "error": "FloorGenerator não encontrado no 3ds Max. Verifique se o plugin está instalado."}
        elif err_code == "NO_TOP_FACES":
            return {"success": False, "error": "Nenhuma face voltada para cima (+Z) encontrada na geometria selecionada."}
        else:
            return {"success": False, "error": f"Erro na seleção: {err_code}"}

    floor_name = str(res[1])
    has_multi_levels = bool(res[2])
    z_diff = float(res[3])

    textures_applied = 0
    mat_name = ""

    # Se houver texturas carregadas, cria e aplica o Corona Multi-Sub automaticamente
    if raw_textures:
        clean_files = filter_texture_files(raw_textures, suffix_filter, filter_enabled)
        if clean_files:
            files_str = '#("' + '", "'.join(clean_files) + '")'
            escaped_floor = floor_name.replace('"', '\\"').replace("'", "\\'")
            ms_mat = f"flowHub_createCoronaMultiSub {files_str} targetNodes:(getNodeByName \"{escaped_floor}\") applyMbe:{'true' if apply_mbe else 'false'} openSme:{'true' if open_sme else 'false'}"
            mat_res = rt.execute(ms_mat)
            if mat_res:
                textures_applied = len(clean_files)
                try:
                    mat_name = str(mat_res.name)
                except Exception:
                    mat_name = "MultiSub"

    return {
        "success": True,
        "floor_name": floor_name,
        "has_multi_levels": has_multi_levels,
        "z_diff": z_diff,
        "textures_applied": textures_applied,
        "material_name": mat_name
    }

def sync_live_floor(pattern_idx, length, width, grout, offset, extrude, bevel, angle, has_textures=False, do_extrude=True, do_bevel=True):
    """Sincroniza em tempo real as propriedades do FloorGenerator no objeto selecionado na viewport."""
    init_floorflow_engine()
    try:
        ms_cmd = f"flowHub_syncLiveFG {pattern_idx} {length} {width} {grout} {offset} {extrude} {bevel} {angle} hasTextures:{'true' if has_textures else 'false'} doExtrude:{'true' if do_extrude else 'false'} doBevel:{'true' if do_bevel else 'false'}"
        res = rt.execute(ms_cmd)
        return bool(res)
    except Exception:
        return False

def create_corona_multisub(files_list, apply_to_sel=True, apply_mbe=True, hide_unused=True, suffix_filter="_rb, bump, displace, normal, rough, gloss, refl", filter_enabled=True):
    """
    Cria material Multi/Sub com CoronaPhysicalMtl (roughness 0.40) ou CoronaLegacyMtl:
    - Filtra sufixos secundários mantendo apenas mapas Diffuse quando habilitado.
    - Ordena nomes alfanumericamente de forma natural.
    - Aplica na seleção atual e configura modificador MaterialByElement (Random Distribution).
    - Ativa espelhamentos e offsets aleatórios de UV se houver FloorGenerator.
    - Exibe organizado no Slate Material Editor.
    """
    if not files_list:
        return {"success": False, "error": "Nenhuma textura fornecida."}

    init_floorflow_engine()

    clean_files = filter_texture_files(files_list, suffix_filter, filter_enabled)
    if not clean_files:
        return {"success": False, "error": "Nenhuma textura restou após a filtragem de sufixos ou arquivos inexistentes."}

    try:
        files_str = '#("' + '", "'.join(clean_files) + '")'
        target_clause = "targetNodes:(selection as array)" if apply_to_sel else "targetNodes:undefined"
        ms_mat = f"flowHub_createCoronaMultiSub {files_str} {target_clause} applyMbe:{'true' if apply_mbe else 'false'} openSme:true"

        mat_res = rt.execute(ms_mat)
        if mat_res:
            applied_cnt = len(rt.selection) if apply_to_sel else 0
            mat_name = getattr(mat_res, "name", "Floor_MultiSub")
            return {
                "success": True,
                "material_name": str(mat_name),
                "texture_count": len(clean_files),
                "applied_objects": applied_cnt
            }
        else:
            return {"success": False, "error": "Erro ao criar Corona Multi-Sub no 3ds Max."}
    except Exception as e:
        return {"success": False, "error": str(e)}

def randomize_floor_seeds():
    """Randomiza simultaneamente o Seed do FloorGenerator e do MaterialByElement nos objetos selecionados."""
    init_floorflow_engine()
    try:
        res = rt.execute("flowHub_randomizeSeeds()")
        seed_val = int(res) if res is not None else 0
        return {
            "success": (seed_val > 0),
            "seed": seed_val
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

# =============================================================================
# 8B. VIEWPORT SHADER ENGINE (NITROUS OTIMIZADO v1.10.0)
# =============================================================================

MAXSCRIPT_VIEWPORTSHADER_ENGINE = """
global Flow_AI_ViewportShader_CA
if Flow_AI_ViewportShader_CA == undefined do (
    Flow_AI_ViewportShader_CA = attributes Flow_AI_ViewportShader_CA
    attribID:#(0x4a91b23f, 0x18e7456c)
    (
        parameters main
        (
            isESViewportShader type:#boolean default:true
            hasMixWarning type:#boolean default:false
            sourceMatName type:#string default:""
        )
    )
)

global Flow_AI_ViewportShader_Core
struct Flow_AI_ViewportShader_Core_Def
(
    fn isManagedSelectMtl mtl = (
        if mtl == undefined or not (isKindOf mtl CoronaSelectMtl) do return false
        (isProperty mtl #isESViewportShader) and (mtl.isESViewportShader == true)
    ),

    fn getVisibleMtl mtl = (
        if mtl == undefined do return undefined
        if CoronaRaySwitchMtl != undefined and isKindOf mtl CoronaRaySwitchMtl then (
            if isProperty mtl #directMtl and mtl.directMtl != undefined then mtl.directMtl
            else if isProperty mtl #giMtl and mtl.giMtl != undefined then mtl.giMtl
            else (
                local res = undefined
                for i = 1 to (getNumSubMtls mtl) while res == undefined do (
                    local s = getSubMtl mtl i
                    if s != undefined do res = s
                )
                res
            )
        ) else mtl
    ),

    fn isCoronaMtl mtl = (
        if mtl == undefined do return false
        (isKindOf mtl CoronaPhysicalMtl) or (isKindOf mtl CoronaLegacyMtl) or \\
        (CoronaMtl != undefined and isKindOf mtl CoronaMtl) or \\
        (CoronaRaySwitchMtl != undefined and isKindOf mtl CoronaRaySwitchMtl)
    ),

    fn getMtlColor mtl = (
        if mtl == undefined do return (color 128 128 128)
        local src = getVisibleMtl mtl
        if src == undefined do return (color 128 128 128)
        if isProperty src #baseColor then src.baseColor
        else if isProperty src #colorDiffuse then src.colorDiffuse
        else (color 128 128 128)
    ),

    fn getMtlTexmap mtl = (
        if mtl == undefined do return undefined
        local src = getVisibleMtl mtl
        if src == undefined do return undefined
        if isProperty src #baseTexmap then src.baseTexmap
        else if isProperty src #texmapDiffuse then src.texmapDiffuse
        else undefined
    ),

    fn isMixNode tex = (
        if tex == undefined do return false
        local cName = classOf tex as string
        (matchPattern cName pattern:"*CoronaMix*") or \\
        (matchPattern cName pattern:"*Composite*") or \\
        (matchPattern cName pattern:"*Mix*") or \\
        (matchPattern cName pattern:"*RGB_Multiply*") or \\
        (matchPattern cName pattern:"*CoronaTile*")
    ),

    fn crawlMap tex &foundMap &hasMix = (
        if tex == undefined do return false
        local cName = classOf tex as string

        if (isKindOf tex CoronaBitmap or isKindOf tex BitmapTexture or \\
           (isProperty tex #filename and matchPattern cName pattern:"*Bitmap*")) then (
            foundMap = tex
            return true
        )

        if (isMixNode tex) do hasMix = true

        local nextTex = undefined
        if (isProperty tex #tileTexmap and tex.tileTexmap != undefined) then nextTex = tex.tileTexmap
        else if (isProperty tex #texmapBottom and tex.texmapBottom != undefined) then nextTex = tex.texmapBottom
        else if (isProperty tex #texmapX and tex.texmapX != undefined) then nextTex = tex.texmapX
        else if (isProperty tex #inputTexmap and tex.inputTexmap != undefined) then nextTex = tex.inputTexmap
        else if (isProperty tex #input and (getProperty tex #input) != undefined) then nextTex = (getProperty tex #input)
        else if (isProperty tex #mapList and isProperty tex.mapList #count and tex.mapList.count > 0 and tex.mapList[1] != undefined) then nextTex = tex.mapList[1]
        else if (isProperty tex #map1 and tex.map1 != undefined) then nextTex = tex.map1
        else if (isProperty tex #map and tex.map != undefined) then nextTex = tex.map

        if nextTex != undefined do (
            if (crawlMap nextTex &foundMap &hasMix) do return true
        )

        local numSubs = getNumSubTexmaps tex
        for i = 1 to numSubs do (
            local sub = getSubTexmap tex i
            if sub != undefined do (
                if (crawlMap sub &foundMap &hasMix) do return true
            )
        )
        false
    ),

    fn setSelectMode selMtl mode = (
        if not (isProperty selMtl #selected) do return false
        try (
            if mode == #viewport then selMtl.selected = 1 else selMtl.selected = 0
            true
        ) catch (
            try (
                if mode == #viewport then selMtl.selected = 2 else selMtl.selected = 1
                true
            ) catch (false)
        )
    ),

    fn createOrUpdateViewportShader targetMtl &warnings = (
        if targetMtl == undefined do return undefined

        if (isManagedSelectMtl targetMtl) then (
            local origMtl = try (targetMtl.materials[1]) catch (undefined)
            if origMtl == undefined do return undefined

            local foundMap = undefined
            local hasMix = false
            local origMap = getMtlTexmap origMtl
            if origMap != undefined do (
                crawlMap origMap &foundMap &hasMix
            )

            if hasMix do (
                targetMtl.hasMixWarning = true
                appendIfUnique warnings origMtl.name
            )

            local vpMtl = try (targetMtl.materials[2]) catch (undefined)
            if vpMtl != undefined and (isKindOf vpMtl CoronaPhysicalMtl) then (
                vpMtl.baseRoughness = 0.6
                if foundMap != undefined then (
                    if vpMtl.baseTexmap != undefined and (isKindOf vpMtl.baseTexmap CoronaColorCorrect) then (
                        vpMtl.baseTexmap.inputTexmap = foundMap
                    ) else (
                        local cc = CoronaColorCorrect()
                        cc.name = origMtl.name + "_VP_CC"
                        cc.inputTexmap = foundMap
                        vpMtl.baseTexmap = cc
                    )
                    showTextureMap vpMtl vpMtl.baseTexmap true
                ) else (
                    vpMtl.baseTexmap = undefined
                    vpMtl.baseColor = getMtlColor origMtl
                )
            ) else (
                vpMtl = CoronaPhysicalMtl()
                vpMtl.name = origMtl.name + "_VPShader"
                vpMtl.baseRoughness = 0.6
                if foundMap != undefined then (
                    local cc = CoronaColorCorrect()
                    cc.name = origMtl.name + "_VP_CC"
                    cc.inputTexmap = foundMap
                    vpMtl.baseTexmap = cc
                    showTextureMap vpMtl cc true
                ) else (
                    vpMtl.baseTexmap = undefined
                    vpMtl.baseColor = getMtlColor origMtl
                )
                targetMtl.materials[2] = vpMtl
            )

            setSelectMode targetMtl #viewport
            showTextureMap targetMtl vpMtl true
            return targetMtl
        )

        if (isCoronaMtl targetMtl) then (
            local foundMap = undefined
            local hasMix = false
            local origMap = getMtlTexmap targetMtl
            if origMap != undefined do (
                crawlMap origMap &foundMap &hasMix
            )

            local selMtl = CoronaSelectMtl()
            selMtl.name = targetMtl.name + "_VPSelect"
            custAttributes.add selMtl Flow_AI_ViewportShader_CA
            selMtl.sourceMatName = targetMtl.name
            selMtl.hasMixWarning = hasMix

            if hasMix do appendIfUnique warnings targetMtl.name

            local vpMtl = CoronaPhysicalMtl()
            vpMtl.name = targetMtl.name + "_VPShader"
            vpMtl.baseRoughness = 0.6

            if foundMap != undefined then (
                local cc = CoronaColorCorrect()
                cc.name = targetMtl.name + "_VP_CC"
                cc.inputTexmap = foundMap
                vpMtl.baseTexmap = cc
                showTextureMap vpMtl cc true
            ) else (
                vpMtl.baseTexmap = undefined
                vpMtl.baseColor = getMtlColor targetMtl
            )

            selMtl.materials[2] = vpMtl
            setSelectMode selMtl #viewport
            showTextureMap selMtl vpMtl true

            replaceInstances targetMtl selMtl
            selMtl.materials[1] = targetMtl

            return selMtl
        )

        undefined
    ),

    fn restoreOriginalMaterial targetMtl = (
        if not (isManagedSelectMtl targetMtl) do return undefined
        local orig = try (targetMtl.materials[1]) catch (undefined)
        if orig != undefined do (
            replaceInstances targetMtl orig
            return orig
        )
        undefined
    ),

    fn collectNodeMaterials n &res = (
        if isValidNode n do (
            if isGroupHead n then (
                for c in n.children do collectNodeMaterials c &res
            ) else if n.material != undefined do (
                if isKindOf n.material Multimaterial then (
                    for sub in n.material.materialList do (
                        if sub != undefined and (isKindOf sub Material) do appendIfUnique res sub
                    )
                ) else (
                    appendIfUnique res n.material
                )
            )
        )
    ),

    fn getTargetMaterials &sourceInfo:unsupplied = (
        local result = #()
        local src = #none

        if selection.count > 0 do (
            for o in selection do collectNodeMaterials o &result
            if result.count > 0 do src = #viewport
        )

        if result.count == 0 and (sme.IsOpen()) do (
            local vIndex = sme.activeView
            if vIndex > 0 do (
                local v = sme.GetView vIndex
                local selNodes = v.GetSelectedNodes()
                for n in selNodes do (
                    if n.reference != undefined and (isKindOf n.reference Material) do (
                        appendIfUnique result n.reference
                    )
                )
                if result.count > 0 do src = #sme
            )
        )

        if sourceInfo != unsupplied do sourceInfo = src
        result
    ),

    fn setGlobalMode mode = (
        local allSelects = getClassInstances CoronaSelectMtl
        local count = 0
        for s in allSelects do (
            if isManagedSelectMtl s do (
                setSelectMode s mode
                count += 1
            )
        )
        count
    ),

    fn countManagedShaders = (
        local allSelects = getClassInstances CoronaSelectMtl
        local count = 0
        for s in allSelects do (
            if isManagedSelectMtl s do count += 1
        )
        count
    )
)

Flow_AI_ViewportShader_Core = Flow_AI_ViewportShader_Core_Def()

global flowHub_generateViewportShader = fn flowHub_generateViewportShader = (
    local warned = #()
    local src = #none
    local targets = Flow_AI_ViewportShader_Core.getTargetMaterials sourceInfo:&src
    if targets.count == 0 do return #("none", 0, #())

    local count = 0
    for m in targets do (
        local res = Flow_AI_ViewportShader_Core.createOrUpdateViewportShader m &warned
        if res != undefined do count += 1
    )
    redrawViews()
    #(src as string, count, warned)
)

global flowHub_restoreOriginalMaterial = fn flowHub_restoreOriginalMaterial = (
    local targets = Flow_AI_ViewportShader_Core.getTargetMaterials()
    if targets.count == 0 do return 0
    local count = 0
    for m in targets do (
        local res = Flow_AI_ViewportShader_Core.restoreOriginalMaterial m
        if res != undefined do count += 1
    )
    redrawViews()
    count
)

global flowHub_setViewportShaderMode = fn flowHub_setViewportShaderMode modeStr = (
    local m = if modeStr == "render" then #render else #viewport
    local count = Flow_AI_ViewportShader_Core.setGlobalMode m
    redrawViews()
    count
)

global flowHub_getViewportShaderStatus = fn flowHub_getViewportShaderStatus = (
    local count = Flow_AI_ViewportShader_Core.countManagedShaders()
    count
)
"""

def init_viewportshader_engine():
    """Inicializa as rotinas MaxScript do Viewport Shader Engine no runtime do 3ds Max."""
    try:
        rt.execute(MAXSCRIPT_VIEWPORTSHADER_ENGINE)
        return True
    except Exception as e:
        print(f"[Flow AI Tools] Erro ao inicializar Viewport Shader Engine: {e}")
        return False

# Inicialização automática do motor Viewport Shader
init_viewportshader_engine()

def generate_viewport_shader():
    """Gera ou atualiza os Viewport Shaders na seleção ativa ou no Slate Material Editor."""
    init_viewportshader_engine()
    try:
        res = rt.execute("flowHub_generateViewportShader()")
        if res is not None:
            src = str(res[0])
            count = int(res[1])
            warned = [str(w) for w in res[2]]
            return {
                "success": (count > 0),
                "count": count,
                "source": src,
                "warnings": warned
            }
        return {"success": False, "count": 0, "source": "none", "warnings": []}
    except Exception as e:
        return {"success": False, "count": 0, "error": str(e), "warnings": []}

def restore_original_material():
    """Restaura os materiais originais a partir do Slot 1 dos CoronaSelectMtl selecionados."""
    init_viewportshader_engine()
    try:
        res = rt.execute("flowHub_restoreOriginalMaterial()")
        count = int(res) if res is not None else 0
        return {"success": (count > 0), "count": count}
    except Exception as e:
        return {"success": False, "count": 0, "error": str(e)}

def set_viewport_shader_mode(mode="viewport"):
    """Alterna globalmente todos os CoronaSelectMtl gerenciados entre 'viewport' (Slot 2) e 'render' (Slot 1)."""
    init_viewportshader_engine()
    try:
        res = rt.execute(f'flowHub_setViewportShaderMode "{mode}"')
        count = int(res) if res is not None else 0
        return {"success": True, "count": count, "mode": mode}
    except Exception as e:
        return {"success": False, "count": 0, "error": str(e)}

def get_viewport_shader_status():
    """Retorna a contagem de Viewport Shaders ativos na cena."""
    init_viewportshader_engine()
    try:
        res = rt.execute("flowHub_getViewportShaderStatus()")
        count = int(res) if res is not None else 0
        return {"count": count}
    except Exception as e:
        return {"count": 0, "error": str(e)}

# =============================================================================
# 9. FLOW VIEWPORT LED GENERATOR (INTEGRAÇÃO NATIVA v1.8.0)
# =============================================================================

MAXSCRIPT_FLOWLED_ENGINE = """
global flowLED_edgesToCleanSpline = fn flowLED_edgesToCleanSpline poly edgeBitArray spName:"FlowLED_Path" =
(
    if edgeBitArray == undefined or edgeBitArray.isEmpty do return undefined
    local numVerts = polyop.getNumVerts poly
    local vertEdges = #()
    for v = 1 to numVerts do vertEdges[v] = #()
    local usedVerts = #{}
    
    for e in edgeBitArray do (
        local ev = polyop.getEdgeVerts poly e
        append vertEdges[ev[1]] ev[2]
        append vertEdges[ev[2]] ev[1]
        usedVerts[ev[1]] = true
        usedVerts[ev[2]] = true
    )
    
    local uName = uniqueName spName
    local sp = SplineShape name:uName pos:[0,0,0]
    local visited = #{}
    
    -- 1. Caminhos abertos (vértices com grau 1)
    for v in usedVerts where (vertEdges[v].count == 1 and not visited[v]) do (
        local sIdx = addNewSpline sp
        local currV = v
        local prevV = undefined
        while currV != undefined and not visited[currV] do (
            visited[currV] = true
            local pt = polyop.getVert poly currV
            addKnot sp sIdx #corner #line pt
            local nextV = undefined
            for nb in vertEdges[currV] where nb != prevV and not visited[nb] do (
                nextV = nb; exit
            )
            prevV = currV
            currV = nextV
        )
    )
    
    -- 2. Loops fechados (vértices restantes com grau >= 2)
    for v in usedVerts where not visited[v] do (
        local sIdx = addNewSpline sp
        local currV = v
        local prevV = undefined
        local firstV = v
        while currV != undefined and not visited[currV] do (
            visited[currV] = true
            local pt = polyop.getVert poly currV
            addKnot sp sIdx #corner #line pt
            local nextV = undefined
            for nb in vertEdges[currV] where nb != prevV and not visited[nb] do (
                nextV = nb; exit
            )
            prevV = currV
            currV = nextV
        )
        if prevV != undefined and (findItem vertEdges[prevV] firstV) > 0 do (
            close sp sIdx
        )
    )
    
    updateShape sp
    sp
)

global flowLED_extractFromObjectLevel = fn flowLED_extractFromObjectLevel node =
(
    if not (isValidNode node) do return undefined
    if isKindOf node Shape or isKindOf node SplineShape do return #(node.name, "spline", 0.0)
    
    local tempPoly = snapshot node
    tempPoly.isHidden = true
    convertToPoly tempPoly
    
    local openEdges = polyop.getOpenEdges tempPoly
    if not openEdges.isEmpty then (
        local avgNorm = [0,0,1]
        local faces = polyop.getFacesUsingEdge tempPoly openEdges
        if not faces.isEmpty do (
            local sumN = [0,0,0]
            for f in faces do sumN += polyop.getFaceNormal tempPoly f
            avgNorm = normalize sumN
        )
        local sp = flowLED_edgesToCleanSpline tempPoly openEdges spName:(node.name + "_BorderLEDPath")
        delete tempPoly
        if isValidNode sp do return #(sp.name, "open_border", avgNorm.z)
    ) else (
        -- Malha fechada: detecta eixo local de menor espessura
        local invTm = inverse tempPoly.transform
        local minL = [1e9, 1e9, 1e9]; local maxL = [-1e9, -1e9, -1e9]
        for v = 1 to (polyop.getNumVerts tempPoly) do (
            local lv = (polyop.getVert tempPoly v) * invTm
            if lv.x < minL.x do minL.x = lv.x; if lv.x > maxL.x do maxL.x = lv.x
            if lv.y < minL.y do minL.y = lv.y; if lv.y > maxL.y do maxL.y = lv.y
            if lv.z < minL.z do minL.z = lv.z; if lv.z > maxL.z do maxL.z = lv.z
        )
        local dimX = maxL.x - minL.x
        local dimY = maxL.y - minL.y
        local dimZ = maxL.z - minL.z
        
        local axis = 3
        local minVal = minL.z; local maxVal = maxL.z; local localDir = [0,0,1]
        if dimX <= dimY and dimX <= dimZ then (
            axis = 1; minVal = minL.x; maxVal = maxL.x; localDir = [1,0,0]
        ) else if dimY <= dimX and dimY <= dimZ then (
            axis = 2; minVal = minL.y; maxVal = maxL.y; localDir = [0,1,0]
        ) else (
            axis = 3; minVal = minL.z; maxVal = maxL.z; localDir = [0,0,1]
        )
        
        local cutPosL = (minL + maxL) * 0.5
        if axis == 1 do cutPosL.x = minVal + (maxVal - minVal) * 0.1
        if axis == 2 do cutPosL.y = minVal + (maxVal - minVal) * 0.1
        if axis == 3 do cutPosL.z = minVal + (maxVal - minVal) * 0.1
        
        local worldCutPos = cutPosL * tempPoly.transform
        local worldCutDir = normalize (localDir * tempPoly.transform.rotationPart)
        
        local edgesBefore = polyop.getNumEdges tempPoly
        polyop.slice tempPoly #{1..(polyop.getNumFaces tempPoly)} (ray worldCutPos worldCutDir)
        local edgesAfter = polyop.getNumEdges tempPoly
        
        local cutEdges = #{}
        for e = (edgesBefore + 1) to edgesAfter do (
            local vList = polyop.getEdgeVerts tempPoly e
            local v1 = polyop.getVert tempPoly vList[1]
            local v2 = polyop.getVert tempPoly vList[2]
            local d1 = abs (dot (v1 - worldCutPos) worldCutDir)
            local d2 = abs (dot (v2 - worldCutPos) worldCutDir)
            if d1 < 0.05 and d2 < 0.05 do cutEdges[e] = true
        )
        
        local sp = flowLED_edgesToCleanSpline tempPoly cutEdges spName:(node.name + "_SectionLEDPath")
        delete tempPoly
        if isValidNode sp do return #(sp.name, "section_cut", worldCutDir.z)
    )
    undefined
)

global flowLED_processHitNode = fn flowLED_processHitNode node hitPos hitNorm =
(
    if not (isValidNode node) do return undefined
    if isKindOf node Shape or isKindOf node SplineShape do return #(node.name, "spline", hitNorm.z)
    
    local tempPoly = snapshot node
    tempPoly.isHidden = true
    convertToPoly tempPoly
    
    local bestFace = undefined
    local bestDist = 1e9
    for f = 1 to (polyop.getNumFaces tempPoly) do (
        local fnorm = polyop.getFaceNormal tempPoly f
        if (dot fnorm hitNorm) > 0.4 do (
            local fc = polyop.getFaceCenter tempPoly f
            local d = distance fc hitPos
            if d < bestDist do (
                bestDist = d
                bestFace = f
            )
        )
    )
    
    if bestFace != undefined then (
        local fEdges = (polyop.getFaceEdges tempPoly bestFace) as bitArray
        local sp = flowLED_edgesToCleanSpline tempPoly fEdges spName:(node.name + "_FaceLEDPath")
        delete tempPoly
        if isValidNode sp do return #(sp.name, "face_hit", hitNorm.z)
    )
    
    delete tempPoly
    flowLED_extractFromObjectLevel node
)

global flowLED_analyzeSelection = fn flowLED_analyzeSelection =
(
    if selection.count == 0 do return #()
    local node = selection[1]
    if not (isValidNode node) do return #()
    if (matchPattern node.name pattern:"*_FlowLED") or (matchPattern node.name pattern:"FlowSec_*") do return #()
    
    if (isKindOf node Shape or isKindOf node SplineShape) and (subobjectLevel == 0 or subobjectLevel == undefined) do (
        return #(node.name, "spline", 0.0)
    )
    
    -- Subobject Edge
    if subobjectLevel == 2 or subobjectLevel == 3 then (
        local edgeSel = #{}
        if isKindOf node Editable_Poly then (
            edgeSel = polyop.getEdgeSelection node
        ) else if node.modifiers[#Edit_Poly] != undefined then (
            edgeSel = node.modifiers[#Edit_Poly].GetSelection #Edge
        )
        
        if not edgeSel.isEmpty then (
            local faces = if isKindOf node Editable_Poly then (polyop.getFacesUsingEdge node edgeSel) else #{}
            local avgNorm = [0,0,1]
            if not faces.isEmpty do (
                local sumN = [0,0,0]
                for f in faces do sumN += polyop.getFaceNormal node f
                avgNorm = normalize sumN
            )
            local shp = flowLED_edgesToCleanSpline node edgeSel spName:(node.name + "_EdgeLEDPath")
            if isValidNode shp do (
                subobjectLevel = 0
                return #(shp.name, "edge", avgNorm.z)
            )
        )
    )
    
    -- Subobject Polygon / Element
    if subobjectLevel == 4 or subobjectLevel == 5 then (
        local faceSel = #{}
        if isKindOf node Editable_Poly then (
            faceSel = polyop.getFaceSelection node
        ) else if node.modifiers[#Edit_Poly] != undefined then (
            faceSel = node.modifiers[#Edit_Poly].GetSelection #Face
        )
        
        if not faceSel.isEmpty then (
            local allEdges = polyop.getEdgesUsingFace node faceSel
            local borderEdges = #{}
            for e in allEdges do (
                local edgeFaces = (polyop.getEdgeFaces node e) as bitArray
                if (edgeFaces * faceSel).numberSet == 1 do borderEdges[e] = true
            )
            local avgNorm = [0,0,0]
            for f in faceSel do avgNorm += polyop.getFaceNormal node f
            avgNorm = normalize avgNorm
            
            local shp = flowLED_edgesToCleanSpline node borderEdges spName:(node.name + "_FaceLEDPath")
            if isValidNode shp do (
                subobjectLevel = 0
                return #(shp.name, "face", avgNorm.z)
            )
        )
    )
    
    -- Nível de Objeto (subobjectLevel == 0 ou undefined)
    if subobjectLevel == 0 or subobjectLevel == undefined then (
        return flowLED_extractFromObjectLevel node
    )
    #()
)

global flowLED_InteractiveResult = undefined

global flowLED_interactivePick = fn flowLED_interactivePick =
(
    global flowLED_InteractiveResult = undefined
    
    fn _pickCb msg ir obj faceNum shift ctrl alt =
    (
        case msg of
        (
            #mousePoint:
            (
                local r = mapScreenToWorldRay mouse.pos
                local hits = intersectRayScene r
                local validNode = undefined
                local hitRay = undefined
                for h in hits while validNode == undefined do (
                    local n = h[1]
                    if isValidNode n and not (matchPattern n.name pattern:"*_FlowLED") and not (matchPattern n.name pattern:"FlowSec_*") and not (matchPattern n.name pattern:"[PREVIA]*") do (
                        validNode = n
                        hitRay = h[2]
                    )
                )
                if validNode != undefined then (
                    local res = flowLED_processHitNode validNode hitRay.pos hitRay.dir
                    if res != undefined and res.count >= 2 do (
                        global flowLED_InteractiveResult = res
                    )
                    #stop
                ) else (
                    #continue
                )
            )
            #mouseAbort:
            (
                global flowLED_InteractiveResult = undefined
                #abort
            )
            default: #continue
        )
    )
    
    mouseTrack prompt:"Flow LED: Clique em qualquer face ou objeto na viewport para capturar o contorno..." trackCallback:_pickCb
    global flowLED_InteractiveResult
)

global flowLED_autoOrientSweep = fn flowLED_autoOrientSweep ledObj spNode normalZ:0.0 =
(
    if not (isValidNode ledObj) or not (isValidNode spNode) do return false
    local swMod = ledObj.modifiers[#Sweep]
    if swMod == undefined do return false
    
    local nK = numKnots spNode 1
    if nK == 0 do return false
    local centroid = [0,0,0]
    for k = 1 to nK do centroid += getKnotPoint spNode 1 k
    centroid /= nK
    local avgKnotDist = 0.0
    for k = 1 to nK do avgKnotDist += distance (getKnotPoint spNode 1 k) centroid
    avgKnotDist /= nK
    
    if isClosed spNode 1 then (
        local tempMesh = snapshotAsMesh ledObj
        if tempMesh != undefined then (
            local avgMeshDist = 0.0
            local nV = tempMesh.numVerts
            if nV > 0 do (
                for v = 1 to nV do avgMeshDist += distance (getVert tempMesh v) centroid
                avgMeshDist /= nV
            )
            delete tempMesh
            if avgMeshDist < avgKnotDist do (
                swMod.MirrorXZPlane = not swMod.MirrorXZPlane
            )
        )
    ) else (
        if normalZ < -0.7 then (
            swMod.Angle = -90.0
        ) else if normalZ > 0.7 then (
            swMod.Angle = 90.0
        )
    )
    true
)

global flowLED_flipDirection = fn flowLED_flipDirection spName ledName =
(
    local sp = getNodeByName spName
    if isValidNode sp and (isKindOf sp Shape or isKindOf sp SplineShape) and (numSplines sp > 0) do (
        reverse sp 1
        updateShape sp
    )
    local names = #(ledName, (spName + "_FlowLED"), ("[PREVIA]_" + spName + "_FlowLED"))
    local processed = #()
    for nm in names do (
        if nm != undefined and (findItem processed nm) == 0 do (
            append processed nm
            local ledObj = getNodeByName nm
            if isValidNode ledObj and ledObj.modifiers[#Sweep] != undefined do (
                local sw = ledObj.modifiers[#Sweep]
                sw.MirrorXZPlane = not sw.MirrorXZPlane
            )
        )
    )
    completeRedraw()
    true
)
"""

def init_flowled_engine():
    """Garante que as funções MaxScript do Flow LED estejam carregadas no escopo global."""
    try:
        rt.execute(MAXSCRIPT_FLOWLED_ENGINE)
        return True
    except Exception as e:
        print(f"[Flow AI Tools] Erro ao inicializar Flow LED Engine: {e}")
        return False

# Inicialização automática do motor Flow LED
init_flowled_engine()

def get_scene_splines():
    """Retorna lista com os nomes de todas as splines/shapes na cena."""
    try:
        code = """
        (for o in shapes where (isKindOf o SplineShape or isKindOf o line or isKindOf o Shape) and not isHidden o collect o.name)
        """
        res = rt.execute(code)
        if res:
            return [str(s) for s in res]
        return []
    except Exception:
        return []

def get_led_preset_texture_path(profile_name, custom_png=""):
    """Retorna o caminho absoluto da textura PNG do perfil de LED."""
    if profile_name == "Custom" and custom_png and os.path.exists(custom_png):
        return custom_png.replace("\\", "/")
        
    hub_dir = os.path.dirname(os.path.abspath(__file__))
    presets_dir = os.path.join(hub_dir, "assets", "led_presets")
    
    mapping = {
        "Medium Soft (Standard Flow)": "led_medium_soft.png",
        "Linear Crisp": "led_hard_edge.png",
        "Ultra Soft": "led_ultra_soft.png",
        "Neon Punch": "led_neon_punch.png",
        "Scene Reference": "led_scene_reference.png"
    }
    fname = mapping.get(profile_name, "led_medium_soft.png")
    
    p = os.path.join(presets_dir, fname)
    if os.path.exists(p):
        return p.replace("\\", "/")
        
    alt_p = os.path.join(r"C:\Users\Nick\Documents\Antigravity\Scripts\FlowViewportLed_Package\assets\presets", fname)
    if os.path.exists(alt_p):
        return alt_p.replace("\\", "/")
        
    fallback = os.path.join(presets_dir, "flow_led_gradient.png")
    return fallback.replace("\\", "/")

def generate_viewport_led(spline_name, reach=20.0, angle=0.0, z_offset=0.0, flip_uv=False, profile_name="Medium Soft (Standard Flow)", custom_png="", is_preview=False, is_flipped=False, detected_normal_z=0.0):
    """
    Gera fita LED na viewport via Sweep + Smart Dual Shell Material (Corona Light + Standard Real-Time Hardware Viewport Alpha).
    Auto Viewport Shading, Parametric Stack e Banking=true são mantidos ativados por padrão no código.
    """
    if not spline_name:
        return {"success": False, "error": "Nenhuma spline especificada."}

    init_flowled_engine()

    try:
        tex_path = get_led_preset_texture_path(profile_name, custom_png)
        is_prev_str = "true" if is_preview else "false"
        flip_uv_val = 1 if flip_uv else 0
        is_flipped_str = "true" if is_flipped else "false"

        ms_code = f"""
        (
            local spNode = getNodeByName "{spline_name}"
            if not (isValidNode spNode) do return #(false, "Spline não encontrada na cena.")

            local isPrev = {is_prev_str}
            local prefix = if isPrev then "[PREVIA]_" else ""
            local targetName = prefix + spNode.name + "_FlowLED"
            local secName = "FlowSec_" + targetName

            local oldObj = (for o in objects where o.name == targetName collect o)[1]
            if isValidNode oldObj do delete oldObj
            local oldSec = (for o in objects where o.name == secName collect o)[1]
            if isValidNode oldSec do delete oldSec

            if not isPrev do (
                local pObj = (for o in objects where o.name == ("[PREVIA]_" + spNode.name + "_FlowLED") collect o)[1]
                if isValidNode pObj do delete pObj
                local pSec = (for o in objects where o.name == ("FlowSec_[PREVIA]_" + spNode.name + "_FlowLED") collect o)[1]
                if isValidNode pSec do delete pSec
            )

            local sec = splineShape name:secName
            local sIdx = addNewSpline sec
            addKnot sec sIdx #corner #line [0, 0, 0]
            addKnot sec sIdx #corner #line [{reach}, 0, 0]
            updateShape sec
            sec.isHidden = true

            local ledObj = copy spNode
            ledObj.name = targetName
            ledObj.wirecolor = if isPrev then (color 255 160 30) else (color 255 220 50)
            if {z_offset} != 0.0 do ledObj.pos.z += {z_offset}

            local sw = sweep()
            sw.CustomShape = 1
            sw.shapes[1] = sec
            sw.GenerateMappingCoords = true
            sw.Banking = true
            sw.Angle = {angle}
            addModifier ledObj sw

            local uxf = UVW_Xform()
            uxf.Rotation_Angle = 90.0
            uxf.V_Flip = {flip_uv_val}
            addModifier ledObj uxf

            local tPath = "{tex_path}"
            local bm = Bitmaptexture fileName:tPath
            bm.monoOutput = 1
            bm.alphaSource = 0
            bm.coords.U_Offset = 0.0
            bm.coords.V_Offset = 0.0
            bm.coords.U_Tiling = 1.0
            bm.coords.V_Tiling = 0.9
            bm.coords.V_Tile = false
            bm.coords.U_Tile = true

            local stdMat = Standardmaterial name:("FlowLED_VP_" + spNode.name)
            stdMat.diffuseMap = bm
            stdMat.opacityMap = bm
            stdMat.selfIllumMap = bm
            stdMat.selfIllumAmount = 100.0
            stdMat.diffuse = color 255 235 170
            stdMat.ambient = color 255 235 170
            stdMat.showInViewport = true
            showTextureMap stdMat bm true
            showHWTextureMap stdMat bm true

            local corMat = CoronaLightMtl name:("FlowLED_CoronaLight_" + spNode.name)
            corMat.texmap = bm
            corMat.opacityTexmap = bm
            corMat.emitLight = true
            corMat.visibleDirect = true
            corMat.intensity = 1.0

            local sm = Shell_Material name:("FlowLED_DualMat_" + spNode.name)
            sm.originalMaterial = corMat
            sm.bakedMaterial = stdMat
            sm.viewportMtlIndex = 1
            sm.renderMtlIndex = 0
            sm.showInViewport = true
            showTextureMap sm stdMat true
            showHWTextureMap sm stdMat true

            ledObj.material = sm
            showTextureMap sm true
            showHWTextureMap sm true
            sm.showInViewport = true

            flowLED_autoOrientSweep ledObj spNode normalZ:{detected_normal_z}

            if {is_flipped_str} do (
                sw.MirrorXZPlane = not sw.MirrorXZPlane
            )

            sec.parent = ledObj

            local lyr = LayerManager.getLayerFromName "{GLOW_LAYER_NAME}"
            if lyr == undefined do lyr = LayerManager.newLayerFromName "{GLOW_LAYER_NAME}"
            lyr.addNode ledObj
            lyr.addNode sec

            select ledObj
            completeRedraw()
            #(true, ledObj.name)
        )
        """
        res = rt.execute(ms_code)
        if res and len(res) >= 2 and res[0] is True:
            return {"success": True, "object_name": str(res[1])}
        else:
            err = str(res[1]) if res and len(res) > 1 else "Erro ao gerar LED."
            return {"success": False, "error": err}
    except Exception as e:
        return {"success": False, "error": str(e)}

def pick_face_and_extract_spline():
    """
    Ativa mouseTrack interativo para clicar diretamente em qualquer face ou objeto na viewport,
    extrai o contorno limpo da face/objeto e retorna o nome da nova spline gerada e sua orientação normal.
    Não gera o LED final imediatamente, permitindo ajuste prévio e preview live.
    """
    init_flowled_engine()
    try:
        res = rt.flowLED_interactivePick()
        if res and len(res) >= 2:
            shp_name = str(res[0])
            ctx_type = str(res[1])
            norm_z = float(res[2]) if len(res) > 2 else 0.0

            calc_angle = 0.0
            if norm_z < -0.7:
                calc_angle = -90.0
            elif norm_z > 0.7:
                calc_angle = 90.0

            return {
                "success": True,
                "spline_name": shp_name,
                "context": ctx_type,
                "normal_z": norm_z,
                "angle": calc_angle
            }
        else:
            return {"success": False, "cancelled": True}
    except Exception as e:
        return {"success": False, "error": str(e)}

def pick_face_and_create_led(reach=20.0, angle=0.0, z_offset=0.0, flip_uv=False, profile_name="Medium Soft (Standard Flow)", custom_png="", is_preview=False, is_flipped=False):
    """
    Ativa mouseTrack interativo para clicar diretamente em qualquer face ou objeto na viewport,
    extrai o contorno limpo da face/objeto e imediatamente aplica o Sweep + Dual Shell Material.
    """
    init_flowled_engine()
    try:
        res = rt.flowLED_interactivePick()
        if res and len(res) >= 2:
            shp_name = str(res[0])
            ctx_type = str(res[1])
            norm_z = float(res[2]) if len(res) > 2 else 0.0

            calc_angle = angle
            if norm_z < -0.7:
                calc_angle = -90.0
            elif norm_z > 0.7:
                calc_angle = 90.0

            gen_res = generate_viewport_led(
                shp_name,
                reach=reach,
                angle=calc_angle,
                z_offset=z_offset,
                flip_uv=flip_uv,
                profile_name=profile_name,
                custom_png=custom_png,
                is_preview=is_preview,
                is_flipped=is_flipped,
                detected_normal_z=norm_z
            )

            if gen_res.get("success"):
                return {
                    "success": True,
                    "spline_name": shp_name,
                    "context": ctx_type,
                    "normal_z": norm_z,
                    "angle": calc_angle,
                    "object_name": gen_res.get("object_name", "")
                }
            else:
                return {
                    "success": False,
                    "spline_name": shp_name,
                    "error": gen_res.get("error", "Erro ao aplicar Sweep na spline gerada.")
                }
        else:
            return {"success": False, "cancelled": True}
    except Exception as e:
        return {"success": False, "error": str(e)}

def analyze_selection_for_led():
    """
    Analisa a seleção atual no 3ds Max:
    - Se for Shape/Spline: usa diretamente.
    - Se estiver em Edge (subobjectLevel 2/3): extrai arestas selecionadas para Spline limpa.
    - Se estiver em Face/Polygon (subobjectLevel 4/5): extrai contorno das faces selecionadas.
    - Se estiver em Nível de Objeto (subobjectLevel 0): detecta bordas abertas ou faz corte section na menor espessura.
    """
    init_flowled_engine()
    try:
        res = rt.flowLED_analyzeSelection()
        if res and len(res) >= 2:
            shp_name = str(res[0])
            ctx_type = str(res[1])
            norm_z = float(res[2]) if len(res) > 2 else 0.0
            return {
                "success": True,
                "spline_name": shp_name,
                "context": ctx_type,
                "normal_z": norm_z
            }
        return {"success": False, "error": "Nenhum objeto, aresta ou face compatível selecionada."}
    except Exception as e:
        return {"success": False, "error": str(e)}

def flip_viewport_led(spline_name, led_name=None):
    """Inverte os nós da spline e o plano MirrorXZPlane do Sweep em tempo real."""
    init_flowled_engine()
    try:
        ln = led_name if led_name else (spline_name + "_FlowLED")
        ms_code = f'flowLED_flipDirection "{spline_name}" "{ln}"'
        rt.execute(ms_code)
        return {"success": True}
    except Exception as e:
        return {"success": False, "error": str(e)}

def remove_viewport_led(spline_name=None):
    """Remove objetos de LED gerados."""
    try:
        sp_filter = f'"{spline_name}"' if spline_name else "undefined"
        ms_code = f"""
        (
            local targetSpline = {sp_filter}
            local toDelete = #()
            for o in objects do (
                local n = o.name
                local isLed = (findString n "_FlowLED" != undefined) or (findString n "FlowSec_" != undefined)
                if isLed do (
                    if targetSpline != undefined then (
                        if (findString n targetSpline != undefined) do append toDelete o
                    ) else (
                        append toDelete o
                    )
                )
            )
            local cnt = toDelete.count
            for o in toDelete where isValidNode o do delete o
            completeRedraw()
            cnt
        )
        """
        cnt = int(rt.execute(ms_code) or 0)
        return {"success": True, "deleted_count": cnt}
    except Exception as e:
        return {"success": False, "error": str(e)}

# =============================================================================
# COMPOSITION GUIDES (THE FACTION CGI ADAPTATION)
# =============================================================================

def ensure_comp_guides_loaded():
    """Garante que o script de Comp Guides esteja carregado no 3ds Max."""
    try:
        code = r"""
        (
            if Flow_AI_CompGuides == undefined do (
                local msPath = (getDir #userScripts) + "\\Flow_AI_Tools\\flow_ai_comp_guides.ms"
                if not (doesFileExist msPath) do (
                    msPath = @"C:\Users\Nick\Documents\Antigravity\Scripts\Flow_AI_Tools_Package\flow_ai_comp_guides.ms"
                )
                if doesFileExist msPath do fileIn msPath
            )
            (Flow_AI_CompGuides != undefined)
        )
        """
        return bool(rt.execute(code))
    except Exception:
        return False

def set_comp_guide(guide_name, is_enabled):
    """Ativa ou desativa uma guia de composição específica (ex: 'thirds', 'golden', etc)."""
    ensure_comp_guides_loaded()
    try:
        state_str = "true" if is_enabled else "false"
        code = f"""
        (
            if Flow_AI_CompGuides != undefined do (
                Flow_AI_CompGuides.{guide_name} = {state_str}
                completeRedraw()
            )
        )
        """
        rt.execute(code)
        return True
    except Exception:
        return False

def set_comp_guide_color(guide_name, r, g, b):
    """Atualiza interativamente a cor de uma guia de composição no 3ds Max."""
    ensure_comp_guides_loaded()
    try:
        code = f"""
        (
            if Flow_AI_CompGuides != undefined do (
                Flow_AI_CompGuides.clr_{guide_name} = (color {r} {g} {b})
                completeRedraw()
            )
        )
        """
        rt.execute(code)
        return True
    except Exception:
        return False

def set_comp_custom_divs(x_divs, y_divs):
    """Define divisões customizadas X e Y."""
    ensure_comp_guides_loaded()
    try:
        code = f"""
        (
            if Flow_AI_CompGuides != undefined do (
                Flow_AI_CompGuides.custom_x = {x_divs}
                Flow_AI_CompGuides.custom_y = {y_divs}
                completeRedraw()
            )
        )
        """
        rt.execute(code)
        return True
    except Exception:
        return False

def set_comp_spiral_params(zoom, shift_x, shift_y):
    """Define zoom e offsets da Espiral de Ouro."""
    ensure_comp_guides_loaded()
    try:
        code = f"""
        (
            if Flow_AI_CompGuides != undefined do (
                Flow_AI_CompGuides.spiral_zoom = {zoom}
                Flow_AI_CompGuides.spiral_shift_x = {shift_x}
                Flow_AI_CompGuides.spiral_shift_y = {shift_y}
                completeRedraw()
            )
        )
        """
        rt.execute(code)
        return True
    except Exception:
        return False

def rotate_comp_spiral():
    """Rotaciona a orientação da Espiral de Ouro (4 modos)."""
    ensure_comp_guides_loaded()
    try:
        code = """
        (
            if Flow_AI_CompGuides != undefined then (
                Flow_AI_CompGuides.rotateSpiral()
            ) else 0
        )
        """
        return int(rt.execute(code) or 0)
    except Exception:
        return 0

def clear_all_comp_guides():
    """Desativa todas as guias de composição."""
    ensure_comp_guides_loaded()
    try:
        code = """
        (
            if Flow_AI_CompGuides != undefined do (
                Flow_AI_CompGuides.clearAll()
            )
        )
        """
        rt.execute(code)
        return True
    except Exception:
        return False

def toggle_safe_frame():
    """Alterna Safe Frames na viewport ativa."""
    try:
        code = """
        (
            displaySafeFrames = not displaySafeFrames
            completeRedraw()
            displaySafeFrames
        )
        """
        return bool(rt.execute(code))
    except Exception:
        return False


# =========================================================================
# COMPATIBILITY ALIASES & HELPERS
# =========================================================================

def rename_camera(old_name, new_name):
    try:
        cam_node = rt.getNodeByName(old_name)
        if not cam_node:
            return {"success": False, "error": f"Camera '{old_name}' nao encontrada."}
        cam_node.name = new_name
        return {"success": True, "old_name": old_name, "new_name": new_name}
    except Exception as e:
        return {"success": False, "error": str(e)}

def set_render_output_size(w, h):
    return apply_resolution_and_aspect(w, h, rename_active_cam=False)

def select_and_set_active_camera(cam_name, aspect=None):
    return select_camera_and_apply_aspect(cam_name, aspect)

def set_camera_aspect(cam_name, aspect_val, width=None, height=None):
    if width is not None and height is not None:
        apply_resolution_and_aspect(width, height, aspect=aspect_val, rename_active_cam=False)
    return rename_camera_aspect(cam_name, aspect_val)

delete_background_plane = remove_background_plane
get_floor_level = get_detected_floor
pick_floor_object = pick_floor_surface
snap_selection_to_floor = snap_selected_to_floor
inject_human_dummy = inject_reference_dummy
delete_all_dummies = delete_reference_dummies
collect_scene_metadata = generate_prompt_metadata
generate_mirror_reflection_plane = generate_simulated_reflection
remove_mirror_reflection_plane = clear_simulated_reflections
set_comp_custom_divisions = set_comp_custom_divs
