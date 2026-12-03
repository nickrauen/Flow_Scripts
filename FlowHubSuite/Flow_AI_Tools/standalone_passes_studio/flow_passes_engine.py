# -*- coding: utf-8 -*-

"""
================================================================================
Script:       flow_passes_engine.py
Version:      1.0.1
Last Updated: 2026-11-19
Description:  Motor de geração de passes ControlNet, Máscaras e Auto-Prompt (100% Non-Destructive)
================================================================================
"""
__version__ = "1.0.1"
SCRIPT_VERSION = "1.0.1"

import os
import sys
import math
import json
import datetime
from PIL import Image

try:
    from pymxs import runtime as rt
except ImportError:
    rt = None

# -----------------------------------------------------------------------------
# SHADER DEFINITIONS (OSL NATIVER NITUS)
# -----------------------------------------------------------------------------
OSL_DEPTH_CODE = """shader DepthMap
[[ string label = "ControlNet Depth" ]]
(
    float Near = 10.0,
    float Far = 1000.0,
    int Invert = 0,
    output color Out = 0.0
)
{
    point Pcam = transform("camera", P);
    float d = -Pcam[2];
    float val = clamp((d - Near) / (Far - Near), 0.0, 1.0);
    if (Invert == 0) {
        val = 1.0 - val; // Near = White (1.0), Far = Black (0.0)
    }
    Out = color(val, val, val);
}
"""

OSL_NORMAL_CODE = """shader ControlNetNormal
[[ string label = "ControlNet Surface Normals" ]]
(
    string Coordspace = "camera"
        [[ string widget="popup", string options="camera|world" ]],
    int InvertGreen = 0
        [[ string widget="checkBox" ]],
    output color Out = 0.0
)
{
    vector n = normalize(transform(Coordspace, N));
    float r = n[0] * 0.5 + 0.5;
    float g = (InvertGreen ? -n[1] : n[1]) * 0.5 + 0.5;
    float b = n[2] * 0.5 + 0.5;
    Out = color(r, g, b);
}
"""

# Palette for Clown/ID Pass (High contrast saturated colors)
CLOWN_PALETTE = [
    (255, 0, 0),       # Red
    (0, 255, 0),       # Lime Green
    (0, 0, 255),       # Blue
    (255, 255, 0),     # Yellow
    (255, 0, 255),     # Magenta
    (0, 255, 255),     # Cyan
    (255, 128, 0),     # Orange
    (128, 0, 255),     # Purple
    (0, 255, 128),     # Spring Green
    (255, 0, 128),     # Rose
    (128, 255, 0),     # Chartreuse
    (0, 128, 255),     # Azure
    (255, 192, 203),   # Pink
    (139, 69, 19),     # Brown
    (0, 128, 128),     # Teal
    (128, 128, 0),     # Olive
    (75, 0, 130),      # Indigo
    (240, 230, 140),   # Khaki
    (220, 20, 60),     # Crimson
    (0, 191, 255),     # Deep Sky Blue
]

# State tracker for non-destructive preview
_saved_viewport_state = {
    "is_active": False,
    "mode": "none",
    "override_option": "none",
    "override_mtl": None,
    "visual_style": "Shaded"
}

def get_active_camera():
    """Retorna a câmera ativa na viewport atual."""
    if not rt:
        return None
    cam = rt.viewport.getCamera()
    if not cam:
        for c in rt.cameras:
            if not rt.isKindOf(c, rt.TargetObject):
                cam = c
                break
    return cam

def calculate_depth_bounds():
    """
    Calcula automaticamente a distância mínima (Near) e máxima (Far)
    dos objetos visíveis em relação à câmera ativa com alta precisão.
    """
    if not rt:
        return 10.0, 1000.0, 10.0, 1000.0
    
    code = """
    (
        local cam = viewport.getCamera()
        local minZ = 1e9
        local maxZ = 0.0
        if cam != undefined then (
            for obj in geometry where not obj.isHiddenInVpt do (
                local pCam = in coordsys cam obj.pos
                local z = -pCam.z
                if z > 0.1 do (
                    if z < minZ do minZ = z
                    if z > maxZ do maxZ = z
                )
            )
        )
        if minZ > maxZ or minZ == 1e9 do (
            minZ = 20.0
            maxZ = 1000.0
        )
        #(minZ, maxZ)
    )
    """
    res = rt.execute(code)
    min_z = float(res[0])
    max_z = float(res[1])
    
    # Margem confortável
    rec_near = max(1.0, min_z * 0.90)
    rec_far = max_z * 1.10
    return min_z, max_z, rec_near, rec_far

def get_depth_material(near_val=None, far_val=None, invert=False):
    """Cria e retorna o material OSL de Depth calibrado."""
    if not rt:
        return None
    
    if near_val is None or far_val is None:
        _, _, near_val, far_val = calculate_depth_bounds()
    
    clean_depth = OSL_DEPTH_CODE.replace("\n", "\\n").replace('"', '\\"')
    inv_str = '1' if invert else '0'
    code = f"""
    (
        local dMap = OSLMap()
        dMap.OSLCode = "{clean_depth}"
        dMap.Near = {float(near_val)}
        dMap.Far = {float(far_val)}
        dMap.Invert = {inv_str}
        local mtl = Standardmaterial diffuseMap:dMap
        mtl
    )
    """
    return rt.execute(code)

def get_normal_material(coordspace="camera", invert_green=False):
    """Cria e retorna o material OSL de Surface Normals."""
    if not rt:
        return None
    
    clean_normal = OSL_NORMAL_CODE.replace("\n", "\\n").replace('"', '\\"')
    inv_green_str = '1' if invert_green else '0'
    code = f"""
    (
        local nMap = OSLMap()
        nMap.OSLCode = "{clean_normal}"
        nMap.Coordspace = "{coordspace}"
        nMap.InvertGreen = {inv_green_str}
        local mtl = Standardmaterial diffuseMap:nMap
        mtl
    )
    """
    return rt.execute(code)

def set_viewport_pass_preview(mode="none", near_val=None, far_val=None, coordspace="camera", invert_green=False, invert_depth=False):
    """
    Ativa ou desativa a pré-visualização de passes em tempo real na Viewport:
    - mode: "none", "depth", "normals"
    Não altera os materiais da cena (usa hardware override do Nitrous).
    """
    if not rt:
        return False
    
    global _saved_viewport_state
    
    code_save = """
    (
        local s = NitrousGraphicsManager.GetActiveViewportSetting()
        local curOpt = s.OverrideMaterialOption as string
        local curMtl = NitrousGraphicsManager.OverrideShadingMtl
        local curStyle = s.VisualStyleMode as string
        #(curOpt, curMtl, curStyle)
    )
    """
    
    if mode == "none":
        # Restaura
        code_restore = """
        (
            local s = NitrousGraphicsManager.GetActiveViewportSetting()
            s.OverrideMaterialOption = #None
            s.VisualStyleMode = #Shaded
            redrawViews()
        )
        """
        rt.execute(code_restore)
        _saved_viewport_state["is_active"] = False
        _saved_viewport_state["mode"] = "none"
        return True
    
    # Salva estado atual antes de aplicar se ainda não estiver ativo
    if not _saved_viewport_state["is_active"]:
        saved = rt.execute(code_save)
        _saved_viewport_state["is_active"] = True
        _saved_viewport_state["override_option"] = str(saved[0])
        _saved_viewport_state["override_mtl"] = saved[1]
        _saved_viewport_state["visual_style"] = str(saved[2])
    
    if mode == "depth":
        mtl = get_depth_material(near_val=near_val, far_val=far_val, invert=invert_depth)
        rt.NitrousGraphicsManager.OverrideShadingMtl = mtl
        code_apply = """
        (
            local s = NitrousGraphicsManager.GetActiveViewportSetting()
            s.OverrideMaterialOption = #FastShader
            s.VisualStyleMode = #ConsistentColors
            redrawViews()
        )
        """
        rt.execute(code_apply)
        _saved_viewport_state["mode"] = "depth"
        return True
        
    elif mode == "normals":
        mtl = get_normal_material(coordspace=coordspace, invert_green=invert_green)
        rt.NitrousGraphicsManager.OverrideShadingMtl = mtl
        code_apply = """
        (
            local s = NitrousGraphicsManager.GetActiveViewportSetting()
            s.OverrideMaterialOption = #FastShader
            s.VisualStyleMode = #ConsistentColors
            redrawViews()
        )
        """
        rt.execute(code_apply)
        _saved_viewport_state["mode"] = "normals"
        return True

    return False

def get_current_preview_mode():
    """Retorna o modo de preview ativo atualmente."""
    return _saved_viewport_state.get("mode", "none")

# -----------------------------------------------------------------------------
# SMART MASKING & CLOWN PASS ENGINE
# -----------------------------------------------------------------------------

def capture_clean_frame(output_path, max_side=2048, safe_crop=True):
    """
    Captura o frame limpo da viewport ativa na resolução exata da câmera,
    removendo HUD, brackets e grids com crop preciso via Hardware Buffer (gw.getViewportDib).
    """
    if not rt:
        return False
    
    tmp_jpg = output_path + ".tmp.jpg"
    clean_tmp_jpg = tmp_jpg.replace("\\", "/")
    
    code = f"""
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
        
        clearSelection()
        
        local oldShapes = hideByCategory.shapes
        local oldLights = hideByCategory.lights
        local oldCameras = hideByCategory.cameras
        local oldHelpers = hideByCategory.helpers
        local oldSF = displaySafeFrames
        
        hideByCategory.shapes = true
        hideByCategory.lights = true
        hideByCategory.cameras = true
        hideByCategory.helpers = true
        viewport.setGridVisibility #all false
        displaySafeFrames = false
        completeRedraw()
        
        local renW = renderWidth as float
        local renH = renderHeight as float
        local renAsp = (renW / renH) * (renderPixelAspect)
        
        local targetMax = {int(max_side)}
        local targetW = targetMax
        local targetH = targetMax
        if renAsp >= 1.0 then (
            targetW = targetMax
            targetH = (targetMax / renAsp + 0.5) as integer
        ) else (
            targetH = targetMax
            targetW = (targetMax * renAsp + 0.5) as integer
        )
        
        local padY = 120
        local pinW = targetW
        local pinH = targetH + padY
        
        NitrousGraphicsManager.PinViewPanelSize pinW pinH
        completeRedraw()
        
        local dib = gw.getViewportDib()
        NitrousGraphicsManager.UnpinViewPanelSize()
        
        hideByCategory.shapes = oldShapes
        hideByCategory.lights = oldLights
        hideByCategory.cameras = oldCameras
        hideByCategory.helpers = oldHelpers
        displaySafeFrames = oldSF
        completeRedraw()
        
        if dib != undefined then (
            dib.filename = "{clean_tmp_jpg}"
            save dib quiet:true
            close dib
            #(true, targetW, targetH, padY, renAsp)
        ) else (
            #(false, 0, 0, 0, 1.0)
        )
    )
    """
    res = rt.execute(code)
    if not res or not bool(res[0]) or not os.path.exists(tmp_jpg):
        return False
    
    ren_asp = float(res[4])
    
    # Crop pelo Pillow
    try:
        with Image.open(tmp_jpg) as img:
            raw_w, raw_h = img.size
            if safe_crop:
                cam_h = int(raw_w / ren_asp + 0.5)
                crop_y = int((raw_h - cam_h) / 2)
                crop_x = 0
                crop_w = raw_w
                if crop_y < 0:
                    crop_y = 0
                    cam_h = raw_h
                cropped = img.crop((crop_x, crop_y, crop_x + crop_w, crop_y + cam_h))
            else:
                cropped = img
            cropped.save(output_path, "PNG")
        
        if os.path.exists(tmp_jpg):
            try:
                os.remove(tmp_jpg)
            except Exception:
                pass
        return True
    except Exception as e:
        print(f"[Flow Passes Engine] Erro ao salvar frame: {e}")
        return False

def capture_pass_depth(output_path, near_val=None, far_val=None, invert=False, max_side=2048):
    """Gera e salva o passe Z-Depth em alta resolução."""
    cur_mode = get_current_preview_mode()
    set_viewport_pass_preview("depth", near_val=near_val, far_val=far_val, invert_depth=invert)
    res = capture_clean_frame(output_path, max_side=max_side)
    set_viewport_pass_preview(cur_mode)
    return res

def capture_pass_normals(output_path, coordspace="camera", invert_green=False, max_side=2048):
    """Gera e salva o passe Surface Normals em alta resolução."""
    cur_mode = get_current_preview_mode()
    set_viewport_pass_preview("normals", coordspace=coordspace, invert_green=invert_green)
    res = capture_clean_frame(output_path, max_side=max_side)
    set_viewport_pass_preview(cur_mode)
    return res

def capture_pass_mask(output_path, node_handles=None, invert=False, max_side=2048):
    """
    Gera e salva a máscara P&B 100% NÃO-DESTRUTIVA:
    - Utiliza o canal gbufferChannel (apenas identificador numérico, ZERO alteração em materiais)
    - Aplica o shader OSL SelectionMask via NitrousGraphicsManager.OverrideShadingMtl
    - Selecionados = Branco (RGB 255, 255, 255) / Demais = Preto (RGB 0, 0, 0)
    - Restaura o viewport e gbufferChannels garantidamente em bloco de proteção.
    """
    if not rt:
        return False
    
    if node_handles is not None and len(node_handles) > 0:
        handles_str = "#(" + ", ".join(str(int(h)) for h in node_handles) + ")"
        target_expr = f"(for h in {handles_str} collect (maxOps.getNodeByHandle h))"
    else:
        target_expr = "(selection as array)"
    
    inv_str = '1' if invert else '0'
    code_apply = f"""
    (
        local sel = {target_expr}
        
        -- Salva canais gBuffer anteriores APENAS dos nós selecionados
        local origGBufs = for o in sel where isValidNode o collect (dataPair node:o gbuf:o.gbufferChannel)
        
        -- Marca gBuffer = 1 apenas nos nós selecionados (SEM TOCAR EM MATERIAIS)
        for dp in origGBufs do dp.node.gbufferChannel = 1
        
        local maskMap = OSLMap()
        maskMap.OSLCode = "shader SelectionMask
        (
            int Invert = 0,
            output color Col = 0.0
        )
        {{
            int id = 0;
            getattribute(\\"gBufID\\", id);
            float val = (id == 1) ? 1.0 : 0.0;
            if (Invert == 1) val = 1.0 - val;
            Col = color(val, val, val);
        }}"
        maskMap.Invert = {inv_str}
        
        local mtl = Standardmaterial diffuseMap:maskMap
        NitrousGraphicsManager.OverrideShadingMtl = mtl
        local s = NitrousGraphicsManager.GetActiveViewportSetting()
        s.OverrideMaterialOption = #FastShader
        s.VisualStyleMode = #ConsistentColors
        redrawViews()
        
        origGBufs
    )
    """
    
    orig_gbufs = rt.execute(code_apply)
    res = False
    try:
        res = capture_clean_frame(output_path, max_side=max_side)
    finally:
        # Garante restauração absoluta do viewport e dos gBufferChannels
        code_restore = """
        (
            local s = NitrousGraphicsManager.GetActiveViewportSetting()
            s.OverrideMaterialOption = #None
            s.VisualStyleMode = #Shaded
            
            if origGBufs != undefined do (
                for dp in origGBufs where isValidNode dp.node do (
                    dp.node.gbufferChannel = dp.gbuf
                )
            )
            redrawViews()
        )
        """
        rt.origGBufs = orig_gbufs
        rt.execute(code_restore)
    
    return res

def capture_pass_clown(output_path, max_side=2048):
    """
    Gera o Clown Pass / Material ID Pass rápido 100% NÃO-DESTRUTIVO:
    - Utiliza o shader nativo osl_GetMtlID() via NitrousGraphicsManager.OverrideShadingMtl
    - Atribui cores distintas por Material ID automaticamente
    - ZERO alteração em materiais de cena
    """
    if not rt:
        return False
    
    code_apply = """
    (
        local clownMap = osl_GetMtlID()
        local mtl = Standardmaterial diffuseMap:clownMap
        NitrousGraphicsManager.OverrideShadingMtl = mtl
        local s = NitrousGraphicsManager.GetActiveViewportSetting()
        s.OverrideMaterialOption = #FastShader
        s.VisualStyleMode = #ConsistentColors
        redrawViews()
        true
    )
    """
    rt.execute(code_apply)
    res = False
    try:
        res = capture_clean_frame(output_path, max_side=max_side)
    finally:
        code_restore = """
        (
            local s = NitrousGraphicsManager.GetActiveViewportSetting()
            s.OverrideMaterialOption = #None
            s.VisualStyleMode = #Shaded
            redrawViews()
        )
        """
        rt.execute(code_restore)
    
    return res

# -----------------------------------------------------------------------------
# ARCHVIZ SCENE PARSER & PROMPT ENGINE (100% OFFLINE)
# -----------------------------------------------------------------------------

def parse_scene_for_prompt():
    """
    Varre a cena ativa e analisa Câmera, Lentes, Materiais e Iluminação,
    gerando um prompt arquitetônico profissional estruturado para ComfyUI/Flux/SDXL.
    """
    if not rt:
        return {
            "positive_prompt": "High-end contemporary architectural photography, highly detailed photorealistic render, 8k.",
            "negative_prompt": "blurry, distorted perspective, oversaturated, deformed geometry, artifacts.",
            "camera_meta": "Standard 35mm lens",
            "materials_detected": [],
            "sun_condition": "Daylight"
        }
    
    code = """
    (
        local cam = viewport.getCamera()
        local camName = "Perspective"
        local focalLength = 35.0
        local fStop = 8.0
        local hasTiltShift = false
        
        if cam != undefined do (
            camName = cam.name
            if isProperty cam #focalLength do focalLength = cam.focalLength
            if isProperty cam #fStop do fStop = cam.fStop
            if isProperty cam #autoVerticalTilt and cam.autoVerticalTilt do hasTiltShift = true
            if isProperty cam #verticalTilt and abs(cam.verticalTilt) > 0.001 do hasTiltShift = true
        )
        
        -- Materiais da cena
        local matNames = #()
        for o in geometry where o.material != undefined and not o.isHiddenInVpt do (
            appendIfUnique matNames (o.material.name as string)
        )
        
        -- Detecção de Sol / Iluminação
        local sunElevation = 45.0
        local hasSun = false
        local sunType = "None"
        for l in lights where not l.isHiddenInVpt do (
            local sName = toLower (l.name as string)
            local sClass = toLower ((classOf l) as string)
            if matchPattern sClass pattern:"*sun*" or matchPattern sName pattern:"*sun*" do (
                hasSun = true
                sunType = (classOf l) as string
                -- Calcula ângulo vertical do sol em graus
                local p = l.transform.pos
                local t = (try l.target.transform.pos catch [0,0,0])
                local dir = normalize (p - t)
                sunElevation = (asin dir.z) as float
                exit
            )
        )
        
        #(camName, focalLength, fStop, hasTiltShift, matNames, hasSun, sunElevation, sunType)
    )
    """
    data = rt.execute(code)
    cam_name = str(data[0])
    focal_length = float(data[1])
    f_stop = float(data[2])
    has_tilt_shift = bool(data[3])
    raw_mats = [str(m) for m in data[4]]
    has_sun = bool(data[5])
    sun_elev = float(data[6])
    sun_type = str(data[7])
    
    # 1. Análise de Câmera e Lente
    lens_type = "35mm architectural lens"
    if focal_length <= 18:
        lens_type = f"{focal_length:.0f}mm ultra-wide angle lens"
    elif focal_length <= 28:
        lens_type = f"{focal_length:.0f}mm wide angle interior lens"
    elif focal_length <= 55:
        lens_type = f"{focal_length:.0f}mm standard natural perspective lens"
    else:
        lens_type = f"{focal_length:.0f}mm telephoto architectural detail lens"
    
    tilt_desc = ", vertical perspective corrected (tilt-shift)" if has_tilt_shift else ""
    camera_meta = f"Shot on {lens_type}, f/{f_stop:.1f}{tilt_desc}, eye-level composition"
    
    # 2. Análise de Iluminação / Sol
    sun_desc = "soft diffuse overcast natural lighting"
    if has_sun:
        if sun_elev < 10.0:
            sun_desc = "golden hour sunrise/sunset, warm low-angle raking sunlight, dramatic long architectural shadows"
        elif sun_elev < 25.0:
            sun_elev_name = "warm late afternoon sunlight with soft directional shadows"
            sun_desc = sun_elev_name
        elif sun_elev < 60.0:
            sun_desc = "bright clear daylight, crisp defined architectural shadows"
        else:
            sun_desc = "high noon overhead sun, intense clean ambient daylight"
    
    # 3. Categorização Inteligente de Materiais
    detected_materials = []
    mat_keywords = {
        "wood": ["madeira", "wood", "mdf", "freijo", "oak", "carvalho", "ripado", "tauari", "walnut"],
        "concrete": ["concreto", "concrete", "cimento", "cement"],
        "stone": ["marmore", "marble", "travertino", "granito", "granite", "pedra", "stone", "quartz"],
        "metal": ["metal", "aco", "steel", "aluminio", "aluminum", "brass", "bronze", "ferro", "iron"],
        "glass": ["vidro", "glass", "espelho", "mirror", "canelado", "cristal"],
        "plaster": ["gesso", "plaster", "drywall", "stucco", "branco"],
        "fabric": ["tecido", "fabric", "linho", "linen", "veludo", "couro", "leather", "sofa"]
    }
    
    found_types = set()
    for m in raw_mats:
        low = m.lower()
        for cat, kws in mat_keywords.items():
            if any(k in low for k in kws):
                found_types.add(cat)
                if len(detected_materials) < 8:
                    detected_materials.append(m)
    
    mat_phrases = []
    if "wood" in found_types: mat_phrases.append("refined warm wood cabinetry and panels")
    if "stone" in found_types: mat_phrases.append("polished natural travertine and marble surfaces")
    if "concrete" in found_types: mat_phrases.append("smooth architectural exposed concrete")
    if "metal" in found_types: mat_phrases.append("matte metallic accents and fixtures")
    if "glass" in found_types: mat_phrases.append("clean clear glass and reflective mirrors")
    if "plaster" in found_types: mat_phrases.append("seamless crisp white plaster finishes")
    if "fabric" in found_types: mat_phrases.append("textured natural fabric upholstery")
    
    mat_summary = ", ".join(mat_phrases) if mat_phrases else "contemporary luxury interior finishes"
    
    # 4. Construção do Prompt Positivo
    positive_prompt = (
        f"Masterpiece architectural photography of {cam_name.replace('_', ' ')}, "
        f"featuring {mat_summary}, illuminated by {sun_desc}, "
        f"{camera_meta}, high-end editorial aesthetic, award-winning ArchViz design, "
        f"physically accurate lighting, crisp details, 8k resolution, highly realistic."
    )
    
    # 5. Prompt Negativo Arquitetônico Especializado
    negative_prompt = (
        "blurry, out of focus, distorted architecture, tilted vertical lines, "
        "grainy, noise, oversaturated, deformed perspective, floating artifacts, "
        "poor lighting, low resolution, watermark, amateur rendering, cartoonish."
    )
    
    return {
        "positive_prompt": positive_prompt,
        "negative_prompt": negative_prompt,
        "camera_meta": camera_meta,
        "materials_detected": detected_materials,
        "sun_condition": sun_desc,
        "camera_name": cam_name,
        "focal_length": focal_length,
        "suggested_denoising": 0.38
    }

# -----------------------------------------------------------------------------
# BATCH MULTI-PASS EXPORT BRIDGE
# -----------------------------------------------------------------------------

def batch_export_multi_pass(
    output_dir,
    base_name=None,
    passes_to_export=None,
    near_val=None,
    far_val=None,
    invert_depth=False,
    coordspace="camera",
    invert_green=False,
    max_side=2048
):
    """
    Executa o lote de exportação de passes em 1 clique:
    Gera e salva sincronizadamente:
    - RGB Beauty
    - Z-Depth
    - Surface Normals
    - Selection Mask (se houver objetos selecionados)
    - Prompt.txt
    """
    if not output_dir or not os.path.exists(output_dir):
        os.makedirs(output_dir, exist_ok=True)
    
    if passes_to_export is None:
        passes_to_export = ["rgb", "depth", "normals", "mask", "prompt"]
    
    cam = get_active_camera()
    cam_name = cam.name if cam else "Camera"
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    
    if not base_name:
        base_name = f"{cam_name}_{timestamp}"
    
    # Salva a seleção inicial de objetos para a máscara antes de qualquer operação
    saved_sel_handles = []
    if rt and rt.selection:
        try:
            for obj in rt.selection:
                if hasattr(obj, 'inode') and hasattr(obj.inode, 'handle'):
                    saved_sel_handles.append(int(obj.inode.handle))
        except Exception:
            pass
            
    exported_files = {}
    
    # 1. RGB Beauty Pass
    if "rgb" in passes_to_export:
        rgb_path = os.path.join(output_dir, f"{base_name}_RGB.png")
        cur_mode = get_current_preview_mode()
        set_viewport_pass_preview("none")
        if capture_clean_frame(rgb_path, max_side=max_side):
            exported_files["rgb"] = rgb_path
        set_viewport_pass_preview(cur_mode)
    
    # 2. Z-Depth Pass
    if "depth" in passes_to_export:
        depth_path = os.path.join(output_dir, f"{base_name}_Depth.png")
        if capture_pass_depth(depth_path, near_val=near_val, far_val=far_val, invert=invert_depth, max_side=max_side):
            exported_files["depth"] = depth_path
            
    # 3. Surface Normals Pass
    if "normals" in passes_to_export:
        norm_path = os.path.join(output_dir, f"{base_name}_Normals.png")
        if capture_pass_normals(norm_path, coordspace=coordspace, invert_green=invert_green, max_side=max_side):
            exported_files["normals"] = norm_path
            
    # 4. Selection Mask Pass (se houver objetos selecionados)
    if "mask" in passes_to_export:
        if len(saved_sel_handles) > 0:
            mask_path = os.path.join(output_dir, f"{base_name}_Mask.png")
            if capture_pass_mask(mask_path, node_handles=saved_sel_handles, max_side=max_side):
                exported_files["mask"] = mask_path
                
    # 5. Prompt Text & Meta
    if "prompt" in passes_to_export:
        prompt_data = parse_scene_for_prompt()
        prompt_path = os.path.join(output_dir, f"{base_name}_Prompt.txt")
        json_path = os.path.join(output_dir, f"{base_name}_Meta.json")
        try:
            with open(prompt_path, "w", encoding="utf-8") as f:
                f.write(f"=== POSITIVE PROMPT ===\n{prompt_data['positive_prompt']}\n\n")
                f.write(f"=== NEGATIVE PROMPT ===\n{prompt_data['negative_prompt']}\n\n")
                f.write(f"=== CAMERA & LIGHTING ===\n{prompt_data['camera_meta']}\n{prompt_data['sun_condition']}\n\n")
                f.write(f"=== SUGGESTED DENOISING ===\n{prompt_data['suggested_denoising']}\n")
            exported_files["prompt"] = prompt_path
            
            with open(json_path, "w", encoding="utf-8") as f:
                json.dump(prompt_data, f, indent=2, ensure_ascii=False)
            exported_files["meta"] = json_path
        except Exception as e:
            print(f"[Flow Passes Engine] Erro ao salvar prompt: {e}")
            
    return exported_files
