# -*- coding: utf-8 -*-

"""
================================================================================
Script:       flow_ai_hub_window.py
Version:      1.37.2
Last Updated: 2026-11-27
Description:  Janela principal e interface oficial do Flow AI Tools
              Cobertura universal de balões explicativos (tooltips) em todos os
              botões de ação, sub-abas, padrões, rotações, opções e checkboxes.
              Fluxo das abas ordenado conforme o manual oficial de produção:
              1. Câmera e Proporção
              2. Guias de Composição
              3. Background (2D e 360°)
              4. Shaders
              5. Luz Indireta
              6. Placeholders de Composição
              7. Espelho
              8. Configurações de Prévia
================================================================================
"""
import importlib
import json
import os
import tempfile
import sys

def _load_hub_version():
    try:
        vpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "version.json")
        if os.path.exists(vpath):
            with open(vpath, "r", encoding="utf-8") as f:
                return json.load(f).get("version", "1.37.2")
    except Exception:
        pass
    return "1.37.2"

__version__ = _load_hub_version()
SCRIPT_VERSION = __version__

pkg_dir = os.path.dirname(os.path.abspath(__file__))
for sub in ["", "core", "ui"]:
    sub_p = os.path.join(pkg_dir, sub)
    if sub_p not in sys.path:
        sys.path.insert(0, sub_p)

try:
    from PySide6 import QtWidgets, QtCore, QtGui
except ImportError:
    from PySide2 import QtWidgets, QtCore, QtGui

import flow_ai_max_bridge as max_bridge
from flow_ai_updates import UpdateBanner
from flow_ai_styles import get_stylesheet, scale_stylesheet
# Installed toolbar macros reload this module when the Hub is reopened.
if "FlowAIToolsWindow" in globals():
    for module_name in (
        "flow_ai_max_bridge", "flow_ai_ui_scale", "flow_ai_floating_header", "flow_ai_spinbox",
        "flow_ai_camera_bridge", "flow_ai_camera_settings", "flow_ai_scale_dialog", "flow_ai_camera_objects",
        "flow_ai_viewport_mirror", "flow_ai_hub_pin", "flow_feedback_dialog",
    ):
        if module_name in sys.modules:
            importlib.reload(sys.modules[module_name])

import flow_ai_camera_objects as camera_objects
from flow_ai_ui_scale import SCALE_OPTIONS, WidgetScale, screen_scale
from flow_ai_floating_header import FloatingHeader, FloatingToolDialog, ICONS, docked_tool_rects
from flow_ai_spinbox import ScrubDoubleSpinBox, ScrubSpinBox
from flow_ai_hub_pin import ALL_WINDOWS, MAX_ONLY, HubWindowPin

# -----------------------------------------------------------------------------
# CARREGADOR DE ÍCONES FLAT FLOW SCRIPTS
# -----------------------------------------------------------------------------
def load_hub_icon(name, size=24, state_accent=False, checkable=False, dualtone=False):
    """
    Carrega o ícone oficial Flat da Flow Scripts na pasta buttons_flat.
    Se checkable=True, configura QIcon.Off (white) e QIcon.On (accent).
    Se dualtone=True, prioriza a versão com paleta dualtone oficial (White + Teal #3FB8AF).
    """
    ALIAS_MAP = {
        "guide_golden": "guide_golden_ratio",
        "guide_triangle": "guide_golden_triangle",
        "guide_spiral": "guide_golden_spiral",
        "guide_cross": "guide_center_cross",
        "guide_diagthirds": "guide_diag_thirds",
        "guide_custom": "guide_custom_grid",
    }
    name = ALIAS_MAP.get(name, name)

    pkg_dir = os.path.dirname(os.path.abspath(__file__))
    flat_icons_dir = os.path.join(pkg_dir, "icons", "buttons_flat")
    if not os.path.exists(flat_icons_dir):
        enu_flat = r"C:\Users\Nick\AppData\Local\Autodesk\3dsMax\2024 - 64bit\ENU\scripts\Flow_AI_Tools\icons\buttons_flat"
        if os.path.exists(enu_flat):
            flat_icons_dir = enu_flat

    icon = QtGui.QIcon()
    if checkable:
        w_p = os.path.join(flat_icons_dir, "png_white", f"{name}_{size}.png")
        if not os.path.exists(w_p):
            w_p = os.path.join(flat_icons_dir, "png_white", f"{name}.png")
        if not os.path.exists(w_p):
            w_p = os.path.join(flat_icons_dir, "white", f"{name}.svg")
        p_p = os.path.join(flat_icons_dir, "png_accent", f"{name}_{size}.png")
        if not os.path.exists(p_p):
            p_p = os.path.join(flat_icons_dir, "png_accent", f"{name}.png")
        if not os.path.exists(p_p):
            p_p = os.path.join(flat_icons_dir, "accent", f"{name}.svg")

        if os.path.exists(w_p):
            icon.addFile(w_p, QtCore.QSize(), QtGui.QIcon.Normal, QtGui.QIcon.Off)
            icon.addFile(w_p, QtCore.QSize(size, size), QtGui.QIcon.Normal, QtGui.QIcon.Off)
        if os.path.exists(p_p):
            icon.addFile(p_p, QtCore.QSize(), QtGui.QIcon.Normal, QtGui.QIcon.On)
            icon.addFile(p_p, QtCore.QSize(size, size), QtGui.QIcon.Normal, QtGui.QIcon.On)
    else:
        if dualtone:
            folder = "png_dualtone"
        elif state_accent:
            folder = "png_accent"
        else:
            folder = "png_white"
        p = os.path.join(flat_icons_dir, folder, f"{name}_{size}.png")
        if not os.path.exists(p):
            p = os.path.join(flat_icons_dir, folder, f"{name}.png")
        if not os.path.exists(p):
            # Fallback direto ao SVG se disponível
            svg_sub = "dualtone" if dualtone else ("accent" if state_accent else "white")
            svg_p = os.path.join(flat_icons_dir, svg_sub, f"{name}.svg")
            if os.path.exists(svg_p):
                p = svg_p
        if os.path.exists(p):
            icon.addFile(p, QtCore.QSize())
            icon.addFile(p, QtCore.QSize(size, size))
    return icon

# -----------------------------------------------------------------------------
# DICIONÁRIO DE IDIOMAS (PT-BR / EN / ES)
# -----------------------------------------------------------------------------
PRESET_TOOLTIPS = {
    2.333: {"pt": "21:9 (2.333) — Ultra-Wide", "en": "21:9 (2.333) — Ultra-Wide", "es": "21:9 (2.333) — Ultra-Panorámico"},
    2.000: {"pt": "2:1 (2.000) — Univisium", "en": "2:1 (2.000) — Univisium", "es": "2:1 (2.000) — Univisium"},
    1.778: {"pt": "16:9 (1.778) — Widescreen", "en": "16:9 (1.778) — Widescreen", "es": "16:9 (1.778) — Panorámico"},
    1.500: {"pt": "3:2 (1.500) — 35mm", "en": "3:2 (1.500) — 35mm Photo", "es": "3:2 (1.500) — 35mm Foto"},
    1.333: {"pt": "4:3 (1.333) — Padrão", "en": "4:3 (1.333) — Standard", "es": "4:3 (1.333) — Estándar"},
    1.250: {"pt": "5:4 (1.250) — Médio", "en": "5:4 (1.250) — Medium Format", "es": "5:4 (1.250) — Formato Medio"},
    1.000: {"pt": "1:1 (1.000) — Quadrado", "en": "1:1 (1.000) — Square", "es": "1:1 (1.000) — Cuadrado"},
    0.800: {"pt": "4:5 (0.800) — Vertical Feed", "en": "4:5 (0.800) — Vertical Feed", "es": "4:5 (0.800) — Feed Vertical"},
    0.750: {"pt": "3:4 (0.750) — Retrato", "en": "3:4 (0.750) — Portrait", "es": "3:4 (0.750) — Retrato"},
    0.667: {"pt": "2:3 (0.667) — 35mm Vertical", "en": "2:3 (0.667) — 35mm Vertical", "es": "2:3 (0.667) — 35mm Vertical"},
    0.562: {"pt": "9:16 (0.562) — Stories / Reels", "en": "9:16 (0.562) — Stories / Reels", "es": "9:16 (0.562) — Stories / Reels"},
}

TRANSLATIONS = {
    "pt": {
        
        # Section 01: Câmera & Formato
        "sec_aspect": "Câmera e Proporção",
        "lbl_cam_list": "Câmeras da Cena:",
        "lbl_cam_name": "Nome:",
        "cam_name_ph": "Selecione ou renomeie...",
        "lbl_ready": "Pronto",
        "lbl_w": "W:",
        "lbl_h": "H:",
        "lbl_asp": "Aspect:",
        "lock_tip": "Bloquear Proporção de Aspecto",
        "aspect_presets_label": "Proporções (@aspect):",
        "btn_apply_cam": "Aplicar (@aspect)",
        "btn_ref_cams": "Atualizar Câmeras",
        
        # Section 07: Captura Limpa
        "sec_capture": "Configurações de Prévia",
        "lbl_capture_texture_size": "Texturas da viewport",
        "btn_capture_refresh_textures": "Atualizar",
        "tip_capture_refresh_textures": "Recarrega as texturas da viewport com a resolução selecionada.",
        "lbl_capture_long_edge": "Lado maior da imagem",
        "btn_capture": "CAPTURAR VIEWPORT",
        "btn_quick_capture": "Capturar",
        "tip_quick_capture": "Captura rápida da viewport limpa em alta resolução (1 clique)",
        "lbl_dest_folder": "Pasta de Destino:",
        "btn_browse": "Browse...",
        "btn_open": "Abrir",
        "lbl_filters": "Filtros de Captura Limpa:",
        "chk_hide_cams": "Câmeras",
        "chk_hide_lights": "Luzes",
        "chk_hide_shapes": "Shapes",
        "chk_hide_helpers": "Helpers",
        "chk_hide_grid": "Grid",
        "chk_safe_crop": "Safe Frame",
        "chk_clipboard": "Copiar Clipboard",
        "chk_save_disk": "Salvar JPG",
        "lbl_vp_preset": "Preset de Viewport (.json):",
        "btn_load_preset": "Carregar Preset",
        "btn_apply_preset": "Aplicar",
        "tip_load_preset": "Carregar arquivo .json de Preset de Viewport e aplicar na cena",
        "tip_apply_preset": "Reaplicar o preset na viewport ativa",
        "dlg_select_preset": "Selecionar Preset de Viewport (.json)",
        "st_preset_loaded": "Preset '{name}' carregado e aplicado na viewport!",
        "st_preset_applied": "Preset '{name}' reaplicado na viewport!",
        "st_preset_err": "Erro ao carregar preset: {err}",
        "chk_auto_open": "Abrir Imagem",
        "chk_close_groups": "Fechar todos os grupos",
        "tip_close_groups": "Fecha os grupos durante a captura e reabre os que estavam abertos.",
        "btn_max_vp": "Maximizar Viewport (Alt+W)",
        "cam_info_free": "Livre (Viewport)",
        "cam_info_fmt": "Câmera: {name} | {w}x{h} (Aspect: {aspect:.3f})",
        
        # Section 03
        "sec_background": "Background",
        "dlg_bg_6k_title": "Imagem acima de 6K",
        "dlg_bg_6k_message": "Esta imagem tem {width} × {height} px. Recomendamos criar uma cópia proporcional de {target_w} × {target_h} px para a viewport. O arquivo original será preservado.",
        "btn_bg_6k_copy": "Criar cópia em 6K",
        "btn_bg_6k_original": "Usar original",
        "dlg_bg_6k_save": "Salvar cópia em 6K",
        "err_bg_6k_exists": "A cópia precisa ter um nome de arquivo novo.",
        "st_bg_6k_ready": "Cópia selecionada: {name}",
        "lbl_panorama_180": "Imagem panorâmica 180°",
        "lbl_panorama": "Panorama equiretangular 2:1",
        "lbl_panorama_radius": "Raio",
        "lbl_panorama_height": "Ajuste de altura",
        "lbl_panorama_heading": "Rotação horizontal",
        "btn_panorama_apply": "Criar / Atualizar panorama",
        "btn_panorama_remove": "Remover panorama",
        "st_panorama_applied": "Panorama 360° aplicado na viewport.",
        "st_panorama_180_applied": "Panorama 180° aplicado na viewport.",
        "st_panorama_removed": "Panorama 360° removido.",
        "lbl_bg_img": "Imagem de Fundo (Backdrop):",
        "bg_path_ph": "Selecione uma imagem...",
        "drop_bg_hint": "Arraste a imagem aqui ou clique",
        "btn_browse_tip": "Escolher arquivo de imagem...",
        "bg_none": "Nenhuma imagem selecionada.",
        "lbl_bg_distance": "Distância:",
        "chk_bg_flip_horizontal": "Inverter horizontalmente",
        "st_bg_scene_reused": "Fundo atualizado com a imagem da cena.",
        "bg_scene_image": "Imagem atual da cena: {name}",
        "lbl_bg_size": "Tamanho:",
        "lbl_bg_offset_x": "Horizontal:",
        "lbl_bg_offset_y": "Vertical:",
        "btn_create_bg": "Criar / Atualizar Background",
        "btn_align_cam": "Alinhar à Câmera",
        "btn_delete_bg": "Remover Background",
        
        # Section 02: Guias de Composição
        "sec_compguides": "Guias de Composição",
        "cg_thirds": "Terços",
        "cg_diagonals": "Diagonais",
        "cg_golden": "Razão Áurea",
        "cg_triangle": "Triângulo Áureo",
        "cg_spiral": "Espiral Áurea",
        "cg_cross": "Cruz Central",
        "cg_diagthirds": "Terços Diag.",
        "cg_custom_grid": "Grade Custom",
        "cg_custom": "Custom Grid:",
        "cg_x_divs": "X:",
        "cg_y_divs": "Y:",
        "cg_rot_spiral": "Girar Orientação da Espiral",
        "cg_safe_frame": "Safe Frame",
        "cg_lock_viewport": "Travar",
        "cg_locked_viewport": "Travado",
        "cg_lock_viewport_tip": "Travar guias na Viewport escolhida (permanecem sempre ativas nela e desativadas nas demais)",
        "cg_cmb_lock_tip": "Escolha qual viewport manter travada com as guias (Auto = Câmera/Render)",
        "cg_hide_guides": "Ocultar",
        "cg_unhide_guides": "Desocultar",
        "cg_hide_guides_tip": "Ocultar / Desocultar guias selecionadas na viewport sem perder a seleção",
        "cg_clear_guides": "Limpar",
        "swatch_tip": "Alterar cor de {guide}",
        
        # Section 04: Viewport Shader
        "sec_materials": "Shaders",
        "tab_floor_3d": "Piso 3D",
        "tab_multisub": "Multi-Sub",
        "tab_shader_vp": "Shader VP",
        "lbl_pat_select": "Selecione o Padrão do Piso:",
        "pat_regua": "Régua",
        "pat_quadrado": "Quadrado",
        "pat_herringbone": "Espinha",
        "pat_chevron": "Chevron",
        "pat_basket": "Trançado",
        "pat_hexagon": "Hexágono",
        "lbl_floor_title": "1. Floor Generator (Geometria):",
        "lbl_presets_title": "Presets Rápidos:",
        "pre_porc_120": "Porc. 120x120",
        "pre_porc_90": "Porc. 90x90",
        "pre_regua": "Régua 20x120",
        "pre_espinha": "Espinha 15x90",
        "pre_tijolo": "Tijolinho 7x23",
        "pre_hex": "Hexagonal 25",
        "lbl_floor_pat": "Padrão:",
        "lbl_floor_len": "Comp. (cm):",
        "lbl_floor_wid": "Larg. (cm):",
        "lbl_floor_grout": "Rejunte (cm):",
        "lbl_floor_offset": "Offset (%):",
        "lbl_floor_extrude": "Extrusão (cm):",
        "chk_floor_extrude": "Extrusão:",
        "lbl_floor_bevel": "Chanfro (cm):",
        "chk_floor_bevel": "Chanfro:",
        "btn_pick_face_floor": "PICK FACE && GERAR",
        "tip_pick_face_floor": "Clique em qualquer face na viewport (parede, forro ou piso). O HUB agrupa automaticamente faces contíguas por ângulo (By Angle 45°), faz o detach como cópia e gera o piso/revestimento na hora!",
        "st_floor_pick_active": "Posicione a mira verde-azulada sobre a face desejada e clique para gerar...",
        "st_wall_picked_fmt": "Revestimento de Parede '{name}' gerado com sucesso ({n} faces agrupadas por ângulo)!",
        "st_floor_picked_fmt": "Piso '{name}' gerado com sucesso ({n} faces agrupadas por ângulo)!",
        "lbl_floor_ang": "Direção (°):",
        "pill_target_floor": "Piso (+Z)",
        "tip_target_floor": "Modo padrão: filtra e nivela automaticamente faces voltadas para cima (+Z) em world space para pisos e lajes.",
        "pill_target_wall": "Parede",
        "tip_target_wall": "Modo Parede: agrupa todas as faces coplanares no mesmo eixo (mesmo com subdivisões/linhas).",
        "chk_floor_hide_orig": "Ocultar piso original",
        "btn_generate_floor": "GERAR FLOOR",
        "tip_btn_generate_floor": "Gera geometria paramétrica com FloorGenerator a partir da seleção",
        "lbl_ms_title": "2. Corona Multi-Sub (Material):",
        "btn_ms_select_files": "Carregar Texturas (Multi)...",
        "btn_ms_folder": "Pasta",
        "btn_ms_clipboard": "Colar",
        "btn_ms_clear": "Limpar",
        "ms_status_empty": "Nenhuma textura carregada (0)",
        "ms_status_loaded": "{n} textura(s) carregada(s)",
        "ms_status_folder": "{n} textura(s) carregada(s) da pasta",
        "ms_status_clip": "{n} textura(s) coladas do Clipboard",
        "chk_ms_filter": "Apenas Diffuse (Ignorar sufixos)",
        "chk_ms_mbe": "MaterialByElement (Random IDs)",
        "chk_ms_sme": "Abrir no Slate Editor",
        "btn_create_multisub": "APLICAR MULTI-SUB",
        "btn_floor_seed": "Seed",
        "tip_floor_seed": "Randomizar Seed no FloorGenerator e MaterialByElement",
        "lbl_vp_title": "3. Viewport Shader (Nitrous):",
        "btn_vp_mode_viewport": "VIEWPORT",
        "btn_vp_mode_render": "RENDER",
        "btn_generate_vp_shader": "GERAR / ATUALIZAR VIEWPORT SHADER",
        "btn_restore_vp_shader": "Restaurar Material Original",
        "vp_status_idle": "Selecione objetos ou nós no Slate Editor para aplicar o shader leve de viewport.",
        "vp_status_success": "{n} material(is) convertidos para Viewport Shader! ({src})",
        "vp_status_restored": "{n} material(is) restaurados para o shader original!",
        "vp_status_no_mtl": "Nenhum material Corona compatível encontrado na seleção ou no SME.",
        "vp_mode_switched": "Modo alternado para {mode} em {n} material(is)!",
        "vp_mix_warning": "⚠️ Alerta ({count}): nós CoronaMix/CoronaTile mesclados com fallback base diffuse.",
        
        # Section 05: Luz Indireta (LEDs)
        "sec_led": "Luz Indireta",
        "btn_pick_face_led": "Selecionar Face do Objeto (Pick)",
        "tip_pick_face_led": "Clique em qualquer face ou geometria na viewport para capturar o contorno como caminho do LED",
        "btn_pick_spline": "Escolher Spline (Pick)",
        "btn_use_sel_spline": "Usar Selecionada",
        "led_spline_empty": "Nenhuma spline selecionada",
        "led_spline_sel": "Spline: {name}",
        "lbl_led_dim": "Ângulos & Direção:",
        "ang_planar_tip": "Planar (0°)",
        "ang_down_tip": "Para Baixo (-90°)",
        "ang_up_tip": "Para Cima (+90°)",
        "ang_inward_tip": "Para Dentro (180°)",
        "tip_led_flip_dir": "Inverte a direção dos vértices e a orientação da luz LED (MirrorXZ) em tempo real",
        "lbl_ang": "Ângulo:",
        "lbl_reach": "Alcance:",
        "lbl_zoff": "Offset Z:",
        "chk_led_flip_uv": "Inverter Degradê (Flip UV)",
        "lbl_led_prof": "Perfil de Falloff (Degradê):",
        "btn_browse_led_png": "Escolher PNG...",
        "led_png_ph": "Caminho do PNG...",
        "chk_led_live": "Prévia em tempo real na viewport",
        "btn_generate_led": "GERAR VIEWPORT LED",
        "btn_new_led": "Novo LED",
        "tip_new_led": "Finaliza o processo atual e limpa a seleção para iniciar uma nova fita LED",
        "btn_remove_led": "Remover LED Effect",
        
        # Section 06: Composition Placeholders
        "sec_dummies": "Placeholders de Composição",
        "dummy_tip": "Placeholders 3D com base nivelada no piso:",
        "btn_pick_floor": "Escolher Piso",
        "btn_use_sel_floor": "Usar Selecionado",
        "lbl_floor_z": "Piso Z:",
        "btn_snap_floor": "Nivelar",
        "floor_default": "Piso: Padrão (Z = 0.0 cm)",
        "floor_detected_fmt": "Piso ({node}): Z = {z:.1f} cm",
        "lbl_shortcuts": "ATALHOS MAIS USADOS:",
        "short_man_standing": "Homem em Pé",
        "short_car_sedan": "Sedan Executivo",
        "short_man_laptop": "Homem c/ Laptop",
        "short_cyclist": "Ciclista",
        "btn_open_gallery": "Catálogo de Assets (76) ↗",
        "btn_random": "Sortear",
        "btn_cam_align": "Câmera",
        "btn_del_dummies": "Limpar",
        
        # Header Controls
        "tip_check_updates": "Verificar Atualizações: Acessar pasta de novas versões no Google Drive",
        "dlg_update_title": "Verificar Atualizações - Flow AI Tools",
        "dlg_update_text": "Você será redirecionado para a pasta oficial de atualizações no Google Drive.",
        "dlg_update_info": "Deseja abrir o link externo no seu navegador de internet?\n\nDestino:\nhttps://drive.google.com/drive/folders/1ckSmBC5G10ZhmECK1CVZdFOgI3VDjH9_",
        "dlg_update_btn_open": "Abrir no Navegador",
        "dlg_update_btn_cancel": "Cancelar",
        "st_update_opened": "✓ Abrindo pasta de atualizações no Google Drive...",
        "tip_lang_pt": "Alternar idioma para Português",
        "tip_lang_en": "Switch language to English",
        "tip_lang_es": "Cambiar idioma a Español",
        "tip_help": "Manual do Usuário: Acessar documentação oficial",
        "tip_collapse_rollup": "Recolher Hub: Dobra a janela para economizar espaço de tela no 3ds Max",
        "tip_collapse_expand": "Expandir Hub: Restaura o painel completo de ferramentas",
        "tip_close": "Fechar o Flow AI Tools",
        "help_dialog_title": "Flow AI Tools — Manual do Usuário",

        # Section 07 Tooltips & Drag Hint Pill
        "drag_hint_pill": "⇄ Dica: Arraste o card direto para a viewport",
        "tip_drag_hint_pill": "Arraste qualquer card diretamente sobre superfícies, calçadas ou rampas na viewport para posicionar a pessoa de pé no solo.",
        "tip_pick_floor": "Escolher Piso: Clique em qualquer superfície na viewport para medir a cota Z exata.",
        "tip_use_sel_floor": "Usar Selecionado: Lê a cota Z inferior da geometria atualmente selecionada.",
        "tip_snap_floor": "Nivelar: Ajusta a sola dos pés dos manequins selecionados na altura do piso Z, mantendo o corpo perfeitamente vertical.",
        "tip_open_gallery": "Abrir Catálogo de Assets: Navegue pelos 50 placeholders (pessoas, veículos, vasos e varanda) com filtros e busca.",
        "tip_dum_random": "Sortear Manequim: Insere ou substitui aleatoriamente uma das 33 escalas no solo.",
        "tip_dum_cam": "Alinhar à Câmera: Gira a pessoa selecionada de frente para a câmera ativa na viewport.",
        "tip_dum_del": "Limpar Manequins: Remove todos os objetos de escala da layer _AI_Reference_Dummies.",
        "card_male_tip": "Homem em Pé (1.79m): Clique para inserir/substituir ou arraste para a viewport.",
        "card_car_tip": "Sedan Executivo (4.85m): Clique para inserir/substituir ou arraste para a viewport.",
        "card_sit_tip": "Homem Sentado c/ Laptop (1.30m): Clique para inserir/substituir ou arraste para a viewport.",
        "card_bike_tip": "Ciclista (1.65m): Clique para inserir/substituir ou arraste para a viewport.",
        
        # Footer & General
        "chk_auto_close": "Auto-Close Tabs",
        "status_prefix": "Status",
        "theme_toggle_tip": "Alternar Modo Claro / Escuro",
        
        # Status Messages
        "st_ready": "Pronto",
        "st_theme": "Tema: {theme}",
        "st_lang": "Idioma: {lang}",
        "st_no_cams": "Nenhuma câmera encontrada na cena.",
        "st_active_cam": "Câmera ativa: {name} | Proporção: {aspect:.3f}",
        "st_cam_renamed": "Câmera renomeada para '{name}'",
        "st_cam_rename_err": "Erro ao renomear: {err}",
        "st_aspect_applied": "Aspecto {aspect:.3f} aplicado à câmera '{name}' e ao Render Setup ({w}x{h})!",
        "st_aspect_setup": "Aspecto {aspect:.3f} aplicado ao Render Setup!",
        "st_no_cam_to_apply": "Nenhuma câmera selecionada para aplicar.",
        "st_aspect_fixed": "Aspecto {aspect:.3f} fixado na câmera '{name}'!",
        "st_capturing": "Capturando viewport...",
        "st_captured": "Captura da câmera '{cam}' realizada! ({w}x{h}) Copiada!",
        "st_capture_err": "Falha na captura: {err}",
        "st_bg_loaded": "Imagem carregada: {name}",
        "st_bg_selected": "Imagem selecionada: {name}",
        "st_bg_need_img": "Selecione uma imagem para o background.",
        "st_bg_created": "Backdrop 2D criado! Proporção: {w:.1f}x{h:.1f} cm com CoronaLightMtl.",
        "st_bg_aligned": "Backdrop 2D alinhado perfeitamente paralelo à câmera ativa!",
        "st_bg_removed": "Backdrop 2D removido da cena.",
        "st_spiral_rotated": "Espiral áurea rotacionada.",
        "st_viewport_locked": "Guias travadas na Viewport {vp}.",
        "st_viewport_unlocked": "Guias de composição destravadas (desenham na Viewport ativa).",
        "st_guides_hidden": "Guias de composição ocultadas ({count} salvas).",
        "st_guides_restored": "Guias de composição restauradas ({count} ativas).",
        "st_no_guides_active": "Nenhuma guia de composição ativa para ocultar.",
        "st_guides_cleared": "Todas as guias de composição foram desativadas.",
        "st_textures_added": "{n} textura(s) adicionada(s) à lista do Multi-Sub.",
        "st_textures_found": "{n} textura(s) encontradas na pasta.",
        "st_textures_no_valid": "Nenhuma imagem válida encontrada na pasta.",
        "st_textures_pasted": "{n} textura(s) coladas do Clipboard.",
        "st_textures_no_clip": "Nenhum caminho de arquivo válido encontrado no Clipboard.",
        "st_textures_cleared": "Lista de texturas limpa.",
        "st_textures_need": "Selecione texturas primeiro para criar o Multi-Sub.",
        "st_multisub_created": "Corona Multi-Sub '{name}' aplicado com {n} textura(s)!",
        "st_floor_generated": "Piso '{name}' gerado com sucesso!",
        "st_floor_applied_both": "Piso '{name}' gerado e Multi-Sub aplicado com {n} textura(s)!",
        "st_wall_generated": "Revestimento de Parede '{name}' gerado com sucesso!",
        "st_wall_applied_both": "Revestimento de Parede '{name}' gerado e Multi-Sub aplicado com {n} textura(s)!",
        "st_floor_warning_fmt": "⚠️ Desnível de {z:.2f} cm detectado. Faces niveladas automaticamente na cota máxima.",
        "st_floor_seed_fmt": "🎲 Seed randomizado para #{seed} no FloorGenerator e MaterialByElement.",
        "st_floor_seed_need_sel": "Selecione um objeto com FloorGenerator ou MaterialByElement.",
        "st_spline_need": "Selecione um objeto Spline/Shape no 3ds Max.",
        "st_spline_invalid": "'{name}' não é uma Spline válida.",
        "st_spline_set": "Spline '{name}' definida para o LED.",
        "st_spline_pick_hint": "Clique em uma Spline no viewport do 3ds Max...",
        "st_spline_selected": "Spline '{name}' selecionada com sucesso.",
        "st_spline_cancelled": "Seleção de spline cancelada.",
        "st_pick_face_hint": "Clique em qualquer face ou geometria na viewport...",
        "st_pick_face_ok": "✓ Contorno extraído da face ({ctx}) para '{name}'!",
        "st_pick_cancelled": "Seleção interativa cancelada.",
        "st_led_flipped": "Direção do LED invertida (Flip)!",
        "st_spline_extracted": "✓ Contorno extraído ({ctx}) para '{name}'!",
        "st_led_live_on": "Prévia em tempo real na viewport ativada.",
        "st_led_live_off": "Prévia em tempo real na viewport desativada.",
        "st_led_need_spline": "Selecione uma Spline primeiro.",
        "st_led_generated": "{tag}LED '{name}' gerado com sucesso!",
        "st_led_baked_new": "✓ LED '{name}' finalizado com sucesso! Pronto para criar novo LED.",
        "st_led_reset": "Processo de LED resetado. Selecione uma nova spline ou face.",
        "st_led_removed": "Efeito LED removido da cena.",
        "st_floor_pick_hint": "Clique no piso na viewport do 3ds Max...",
        "st_floor_detected": "Piso detectado: '{name}' a Z = {z:.1f} cm",
        "st_floor_cancelled": "Seleção de piso cancelada.",
        "st_floor_none_sel": "Nenhum objeto selecionado para piso.",
        "st_floor_set": "Piso definido a partir de '{name}' (Z = {z:.1f} cm).",
        "st_floor_snapped": "{n} objeto(s) nivelado(s) perfeitamente no piso Z = {z:.1f} cm!",
        "st_dummy_injected": "Manequim '{name}' inserido no piso Z = {z:.1f} cm!",
        "st_dummies_removed": "{n} manequim(ns) removido(s) da cena.",
        "guide_toggle_tip": "Ativar / Desativar {name}",
        "dlg_pick_guide_color": "Selecionar Cor para a Guia",
        "dlg_select_capture_dir": "Selecionar Pasta de Capturas",
        "lbl_capture_dir": "Pasta de captura",
        "dlg_select_bg": "Selecionar Imagem de Fundo (Backdrop)",
        "dlg_img_filter": "Imagens (*.png *.jpg *.jpeg *.tif *.tiff *.exr *.hdr *.bmp *.webp);;Todos os Arquivos (*.*)",
        "dlg_select_textures": "Selecionar Texturas para Corona Multi-Sub",
        "dlg_select_tex_folder": "Selecionar Pasta de Texturas",
        "dlg_select_led_png": "Selecionar Perfil de Falloff PNG para LED",
        "st_mirror_simulated": "Reflexo de espelho simulado com sucesso na viewport!",
        "st_mirror_removed": "Reflexo de espelho removido.",
        "tag_preview": "[PRÉVIA] ",
        "st_error_fmt": "Erro: {err}",
        "st_err_align": "Erro ao alinhar: {err}",
        "st_err_select": "Erro ao selecionar: {err}",
        "st_err_led": "Erro ao gerar LED: {err}",
        # Tooltips adicionais e balões explicativos (v1.20.1)
        "tip_ref_cams": "Atualizar lista de câmeras presentes na cena",
        "tip_apply_cam": "Aplica a proporção (aspect ratio) e a resolução configuradas à câmera ativa e ao Render Setup",
        "tip_spn_width": "Largura da imagem em pixels (Render Width)",
        "tip_spn_height": "Altura da imagem em pixels (Render Height)",
        "tip_spn_aspect": "Proporção da imagem (Aspect Ratio = Largura / Altura)",
        "tip_safe_frame": "Ativar / Desativar Safe Frame (Shift+F) na Viewport ativa",
        "tip_clear_guides": "Limpar e desativar todas as guias de composição da viewport",
        "tip_create_bg": "Criar ou atualizar o plano de fundo 2D (Backdrop) com a proporção exata da imagem",
        "tip_align_cam": "Alinhar e enquadrar o Backdrop frontalmente à câmera ativa na distância configurada",
        "tip_delete_bg": "Remover plano de fundo Backdrop da cena",
        "tip_spn_bg_dist": "Distância do plano de fundo (Backdrop) em relação à câmera ativa",
        "tip_subtab_floor": "Piso 3D: Geração paramétrica de pisos e réguas com FloorGenerator",
        "tip_subtab_multisub": "Multi-Sub: Criação e atribuição automática de materiais Corona MultiMap por elemento",
        "tip_subtab_viewport": "Shader VP: Conversão leve de materiais Corona para exibição nítida na viewport",
        "tip_pat_regua": "Padrão Régua: Tábuas corridas clássicas com offset desencontrado para pisos e decks",
        "tip_pat_quadrado": "Padrão Quadrado: Grelha alinhada ou desencontrada para porcelanatos e azulejos",
        "tip_pat_herringbone": "Padrão Espinha de Peixe (Herringbone): Peças a 90° entre si em padrão zigue-zague contínuo",
        "tip_pat_chevron": "Padrão Chevron: Peças cortadas a 45° alinhadas em linha contínua de ponta a ponta",
        "tip_pat_basket": "Padrão Trançado (Basket Weave): Conjuntos alternados verticais e horizontais",
        "tip_pat_hexagon": "Padrão Hexagonal: Ladrilhos hexagonais colmeia para pisos e revestimentos",
        "tip_rot_0": "Girar direção para 0° (Alinhamento Horizontal)",
        "tip_rot_45": "Girar direção para 45° (Alinhamento Diagonal)",
        "tip_rot_90": "Girar direção para 90° (Alinhamento Vertical)",
        "tip_chk_floor_extrude": "Habilitar extrusão 3D e espessura real do piso",
        "tip_chk_floor_bevel": "Habilitar chanfro (bisel) suave nas bordas das peças",
        "tip_chk_floor_hide_orig": "Oculta a malha/face original selecionada após gerar a geometria do piso",
        "tip_ms_select_files": "Selecionar múltiplos arquivos de textura (.jpg, .png, .tif, .exr) para o Multi-Sub",
        "tip_ms_folder": "Carregar todas as texturas contidas em uma pasta selecionada",
        "tip_ms_clipboard": "Colar caminhos de imagens copiados da área de transferência (Clipboard)",
        "tip_ms_clear": "Limpar lista de texturas selecionadas",
        "tip_chk_ms_filter": "Filtra apenas texturas de cor base/diffuse, ignorando mapas de bump, normal, rough, etc.",
        "tip_chk_ms_mbe": "Aplica o modificador MaterialByElement no objeto para randomizar os IDs por peça/tábua",
        "tip_chk_ms_sme": "Abre o material gerado em uma nova aba no Slate Material Editor (SME)",
        "tip_create_multisub": "Criar material CoronaPhysicalMaterial com CoronaMultiMap e aplicar nos objetos selecionados",
        "tip_vp_mode_viewport": "Modo Viewport: Configuração otimizada para máxima nitidez e performance no Nitrous",
        "tip_vp_mode_render": "Modo Render: Mantém shading e propriedades para renderização final de alta fidelidade",
        "tip_generate_vp_shader": "Substitui os materiais Corona complexos por shaders leves na viewport sem perder os originais",
        "tip_restore_vp_shader": "Restaura os materiais originais anteriores à conversão do Viewport Shader",
        "tip_pick_spline": "Clique interativamente em qualquer spline ou linha na viewport para usá-la como guia do LED",
        "tip_use_sel_spline": "Usar a spline atualmente selecionada na cena como caminho da fita LED",
        "tip_chk_led_flip_uv": "Inverte a direção do degradê de luz na fita LED (inverte eixo V da textura)",
        "tip_browse_led_png": "Escolher arquivo de imagem PNG com perfil personalizado de degradê/falloff",
        "tip_chk_led_live": "Atualiza em tempo real a geometria e visualização do LED conforme os parâmetros são ajustados",
        "tip_generate_led": "Gerar plano de emissão de LED ao longo da spline com shader e falloff configurados",
        "tip_remove_led": "Remover a fita LED selecionada ou todas as fitas da layer _AI_LED_Effects",
        "tip_capture": "Oculta automaticamente elementos auxiliares, aplica enquadramento seguro e captura o viewport em alta definição",
        "tip_browse_folder": "Selecionar pasta de destino para salvar as capturas de viewport",
        "tip_open_folder": "Abrir a pasta de destino das capturas no Windows Explorer",
        "tip_chk_hide_cameras": "Ocultar todas as câmeras da viewport durante a captura",
        "tip_chk_hide_lights": "Ocultar todas as luzes da viewport durante a captura",
        "tip_chk_hide_shapes": "Ocultar todas as formas e splines (Shapes) durante a captura",
        "tip_chk_hide_helpers": "Ocultar todos os helpers, dummies e grids auxiliares durante a captura",
        "tip_chk_hide_grid": "Ocultar a grade da viewport (Grid - tecla G) durante a captura",
        "tip_chk_safe_crop": "Recortar a imagem capturada exatamente na área do Safe Frame (proporção de render)",
        "tip_chk_clipboard": "Copiar automaticamente a imagem capturada para a área de transferência do Windows (Ctrl+V)",
        "tip_chk_save_disk": "Salvar arquivo da imagem capturada em disco na pasta especificada",
        "tip_chk_auto_open": "Abrir a imagem capturada no visualizador padrão do Windows imediatamente após a captura",
        "tip_max_vp": "Alternar maximização da viewport ativa em tela cheia (Alt+W)",
        "tip_auto_close": "Modo Acordeom: Mantém apenas uma seção aberta por vez, fechando as outras automaticamente",
        "tip_accordion_toggle": "Clique para expandir ou recolher esta seção",
        "st_autogrid_armed": "AutoGrid ativado! Clique e arraste na parede ou objeto na viewport.",
        "tip_asp_21_9": "21:9 (2.333) — Ultra-Wide",
        "tip_asp_2_1": "2:1 (2.000) — Univisium",
        "tip_asp_16_9": "16:9 (1.778) — Widescreen",
        "tip_asp_3_2": "3:2 (1.500) — 35mm",
        "tip_asp_4_3": "4:3 (1.333) — Padrão",
        "tip_asp_5_4": "5:4 (1.250) — Médio",
        "tip_asp_1_1": "1:1 (1.000) — Quadrado",
        "tip_asp_4_5": "4:5 (0.800) — Feed Vertical",
        "tip_asp_3_4": "3:4 (0.750) — Retrato",
        "tip_asp_2_3": "2:3 (0.667) — 35mm Vertical",
        "tip_asp_9_16": "9:16 (0.562) — Stories / Reels",
        "tip_guide_toggle_fmt": "Ativar / Desativar {name}",
        "tip_guide_color_fmt": "Alterar cor de {name}",
        "tip_txt_cam_name": "Digite para renomear a câmera selecionada na cena",
        "tip_cg_x": "Número de divisões horizontais (colunas) da grade customizada",
        "tip_cg_y": "Número de divisões verticais (linhas) da grade customizada",
        "tip_txt_bg_path": "Caminho do arquivo de imagem de fundo (Backdrop)",
        "tip_floor_len": "Comprimento das peças/tábuas do piso em centímetros",
        "tip_floor_wid": "Largura das peças/tábuas do piso em centímetros",
        "tip_floor_grout": "Espessura do rejunte/espaçamento entre peças em centímetros",
        "tip_floor_offset": "Deslocamento (amarração) entre fileiras em porcentagem",
        "tip_floor_extrude": "Altura de extrusão 3D das peças em centímetros",
        "tip_floor_bevel": "Tamanho do chanfro (bisel) nas bordas das peças em centímetros",
        "tip_floor_angle": "Ângulo de rotação da paginação do piso em graus",
        "tip_ms_suffixes": "Sufixos ignorados no filtro de Diffuse (separados por vírgula)",
        "tip_led_angle": "Ângulo de projeção do plano de LED em graus",
        "tip_led_reach": "Alcance (largura) da projeção da luz LED em centímetros",
        "tip_led_z_off": "Deslocamento vertical (Offset Z) da fita LED em centímetros",
        "tip_led_profile": "Perfil de degradê/falloff aplicado à transparência da luz LED",
        "tip_led_custom_png": "Caminho da imagem PNG customizada para o perfil de falloff do LED",
        "tip_spn_floor_z": "Cota Z de referência do piso (em metros) para posicionamento das escalas",
        "tip_txt_capture_dir": "Pasta de destino onde as capturas de viewport serão salvas",
        "tip_active_preset_empty": "Nenhum preset de viewport (.json) carregado",
    },
    "en": {
        
        # Section 01: Camera & Format
        "sec_aspect": "Camera & Aspect",
        "lbl_cam_list": "Scene Cameras:",
        "lbl_cam_name": "Name:",
        "cam_name_ph": "Select or rename...",
        "lbl_ready": "Ready",
        "lbl_w": "W:",
        "lbl_h": "H:",
        "lbl_asp": "Aspect:",
        "lock_tip": "Lock Aspect Ratio",
        "aspect_presets_label": "Aspect Ratios (@aspect):",
        "btn_apply_cam": "Apply (@aspect)",
        "btn_ref_cams": "Refresh Cameras",
        
        # Section 07: Clean Capture
        "sec_capture": "Preview Settings",
        "lbl_capture_texture_size": "Viewport Texture Resolution",
        "btn_capture_refresh_textures": "Refresh",
        "tip_capture_refresh_textures": "Reloads viewport textures at the selected resolution.",
        "lbl_capture_long_edge": "Image Long Edge",
        "btn_capture": "CAPTURE VIEWPORT",
        "btn_quick_capture": "Quick Capture",
        "tip_quick_capture": "Clean viewport capture in high resolution (1 click)",
        "lbl_dest_folder": "Destination Folder:",
        "btn_browse": "Browse...",
        "btn_open": "Open",
        "lbl_filters": "Clean Capture Filters:",
        "chk_hide_cams": "Cameras",
        "chk_hide_lights": "Lights",
        "chk_hide_shapes": "Shapes",
        "chk_hide_helpers": "Helpers",
        "chk_hide_grid": "Grid",
        "chk_safe_crop": "Safe Frame",
        "chk_clipboard": "Copy Clipboard",
        "chk_save_disk": "Save JPG",
        "lbl_vp_preset": "Viewport Preset (.json):",
        "btn_load_preset": "Load Preset",
        "btn_apply_preset": "Apply",
        "tip_load_preset": "Load Viewport Preset .json file and apply to scene",
        "tip_apply_preset": "Reapply preset to active viewport",
        "dlg_select_preset": "Select Viewport Preset (.json)",
        "st_preset_loaded": "Preset '{name}' loaded and applied to viewport!",
        "st_preset_applied": "Preset '{name}' reapplied to viewport!",
        "st_preset_err": "Error loading preset: {err}",
        "chk_auto_open": "Open Image",
        "chk_close_groups": "Close All Groups",
        "tip_close_groups": "Closes groups during capture and reopens those that were open.",
        "btn_max_vp": "Maximize Viewport (Alt+W)",
        "cam_info_free": "Free (Viewport)",
        "cam_info_fmt": "Camera: {name} | {w}x{h} (Aspect: {aspect:.3f})",
        
        # Section 03
        "sec_background": "Background",
        "dlg_bg_6k_title": "Image exceeds 6K",
        "dlg_bg_6k_message": "This image is {width} × {height} px. We recommend a proportional {target_w} × {target_h} px copy for the viewport. The source file will be preserved.",
        "btn_bg_6k_copy": "Create 6K copy",
        "btn_bg_6k_original": "Use original",
        "dlg_bg_6k_save": "Save 6K copy",
        "err_bg_6k_exists": "Choose a new filename for the copy.",
        "st_bg_6k_ready": "Copy selected: {name}",
        "lbl_panorama_180": "180° panoramic image",
        "lbl_panorama": "2:1 equirectangular panorama",
        "lbl_panorama_radius": "Radius",
        "lbl_panorama_height": "Height offset",
        "lbl_panorama_heading": "Horizontal rotation",
        "btn_panorama_apply": "Create / Update panorama",
        "btn_panorama_remove": "Remove panorama",
        "st_panorama_applied": "360° panorama applied in the viewport.",
        "st_panorama_180_applied": "180° panorama applied in the viewport.",
        "st_panorama_removed": "360° panorama removed.",
        "lbl_bg_img": "Background Image (Backdrop):",
        "bg_path_ph": "Select an image...",
        "drop_bg_hint": "Drag & drop image here or click",
        "btn_browse_tip": "Browse image file...",
        "bg_none": "No image selected.",
        "lbl_bg_distance": "Distance:",
        "chk_bg_flip_horizontal": "Flip horizontally",
        "st_bg_scene_reused": "Background updated with the scene image.",
        "bg_scene_image": "Current scene image: {name}",
        "lbl_bg_size": "Size:",
        "lbl_bg_offset_x": "Horizontal:",
        "lbl_bg_offset_y": "Vertical:",
        "btn_create_bg": "Create / Update Background",
        "btn_align_cam": "Align to Camera",
        "btn_delete_bg": "Remove Background",
        
        # Section 02: Composition Guides
        "sec_compguides": "Composition Guides",
        "cg_thirds": "Thirds",
        "cg_diagonals": "Diagonals",
        "cg_golden": "Golden Ratio",
        "cg_triangle": "Triangle",
        "cg_spiral": "Spiral",
        "cg_cross": "Center Cross",
        "cg_diagthirds": "Diag. Thirds",
        "cg_custom_grid": "Custom Grid",
        "cg_custom": "Custom Grid:",
        "cg_x_divs": "X:",
        "cg_y_divs": "Y:",
        "cg_rot_spiral": "Rotate Spiral Orientation",
        "cg_safe_frame": "Safe Frame",
        "cg_lock_viewport": "Lock",
        "cg_locked_viewport": "Locked",
        "cg_lock_viewport_tip": "Lock composition guides to the chosen Viewport (always active there, inactive in others)",
        "cg_cmb_lock_tip": "Select which viewport to lock composition guides to (Auto = Camera/Render)",
        "cg_hide_guides": "Hide",
        "cg_unhide_guides": "Unhide",
        "cg_hide_guides_tip": "Hide / Unhide selected composition guides in viewport without losing selection",
        "cg_clear_guides": "Clear",
        "swatch_tip": "Change color of {guide}",
        
        # Section 04: Viewport Shader
        "sec_materials": "Shaders",
        "tab_floor_3d": "3D Floor",
        "tab_multisub": "Multi-Sub",
        "tab_shader_vp": "VP Shader",
        "lbl_pat_select": "Select Floor Pattern:",
        "pat_regua": "Plank",
        "pat_quadrado": "Square",
        "pat_herringbone": "Herringbone",
        "pat_chevron": "Chevron",
        "pat_basket": "Basket Weave",
        "pat_hexagon": "Hexagonal",
        "lbl_floor_title": "1. Floor Generator (Geometry):",
        "lbl_presets_title": "Quick Presets:",
        "pre_porc_120": "Porc. 120x120",
        "pre_porc_90": "Porc. 90x90",
        "pre_regua": "Plank 20x120",
        "pre_espinha": "Herringbone 15x90",
        "pre_tijolo": "Brick 7x23",
        "pre_hex": "Hexagon 25",
        "lbl_floor_pat": "Pattern:",
        "lbl_floor_len": "Length (cm):",
        "lbl_floor_wid": "Width (cm):",
        "lbl_floor_grout": "Grout (cm):",
        "lbl_floor_offset": "Offset (%):",
        "lbl_floor_extrude": "Extrude (cm):",
        "chk_floor_extrude": "Extrude:",
        "lbl_floor_bevel": "Bevel (cm):",
        "chk_floor_bevel": "Bevel:",
        "btn_pick_face_floor": "PICK FACE && GENERATE",
        "tip_pick_face_floor": "Click on any face in the viewport (wall, ceiling soffit, or floor). The HUB auto-groups adjacent faces by angle (By Angle 45°), detaches as clone, and generates the floor/wall cladding instantly!",
        "st_floor_pick_active": "Hover teal reticle over target face and click to generate...",
        "st_wall_picked_fmt": "Wall Cladding '{name}' generated successfully ({n} faces grouped by angle)!",
        "st_floor_picked_fmt": "Floor '{name}' generated successfully ({n} faces grouped by angle)!",
        "lbl_floor_ang": "Direction (°):",
        "pill_target_floor": "Floor (+Z)",
        "tip_target_floor": "Standard mode: filters and auto-levels upward faces (+Z) in world space for floors and slabs.",
        "pill_target_wall": "Wall",
        "tip_target_wall": "Wall mode: groups all coplanar faces in the same axis (even with lines/divisions).",
        "chk_floor_hide_orig": "Hide original floor",
        "btn_generate_floor": "GENERATE FLOOR",
        "tip_btn_generate_floor": "Generates parametric FloorGenerator geometry from selection",
        "lbl_ms_title": "2. Corona Multi-Sub (Material):",
        "btn_ms_select_files": "Load Textures (Multi)...",
        "btn_ms_folder": "Folder",
        "btn_ms_clipboard": "Paste",
        "btn_ms_clear": "Clear",
        "ms_status_empty": "No textures loaded (0)",
        "ms_status_loaded": "{n} texture(s) loaded",
        "ms_status_folder": "{n} texture(s) loaded from folder",
        "ms_status_clip": "{n} texture(s) pasted from Clipboard",
        "chk_ms_filter": "Diffuse Only (Ignore Suffixes)",
        "chk_ms_mbe": "MaterialByElement (Random IDs)",
        "chk_ms_sme": "Open in Slate Editor",
        "btn_create_multisub": "APPLY MULTI-SUB",
        "btn_floor_seed": "Seed",
        "tip_floor_seed": "Randomize Seed on FloorGenerator and MaterialByElement",
        "lbl_vp_title": "3. Viewport Shader (Nitrous):",
        "btn_vp_mode_viewport": "VIEWPORT",
        "btn_vp_mode_render": "RENDER",
        "btn_generate_vp_shader": "GENERATE / UPDATE VIEWPORT SHADER",
        "btn_restore_vp_shader": "Restore Original Material",
        "vp_status_idle": "Select objects or Slate nodes to apply lightweight viewport shader.",
        "vp_status_success": "{n} material(s) converted to Viewport Shader! ({src})",
        "vp_status_restored": "{n} material(s) restored to original render shader!",
        "vp_status_no_mtl": "No Corona materials found in selection or SME.",
        "vp_mode_switched": "Mode switched to {mode} across {n} scene materials.",
        "vp_mix_warning": "⚠️ Warning ({count}): CoronaMix/CoronaTile nodes merged with base diffuse fallback.",
        
        # Section 05: Indirect Light (LEDs)
        "sec_led": "Indirect Light",
        "btn_pick_face_led": "Select Object Face (Pick)",
        "tip_pick_face_led": "Click directly on any face or object in viewport to extract contour as LED path",
        "btn_pick_spline": "Pick Spline",
        "btn_use_sel_spline": "Use Selected",
        "led_spline_empty": "No spline selected",
        "led_spline_sel": "Spline: {name}",
        "lbl_led_dim": "Angles & Direction:",
        "ang_planar_tip": "Planar (0°)",
        "ang_down_tip": "Down (-90°)",
        "ang_up_tip": "Up (+90°)",
        "ang_inward_tip": "Inward (180°)",
        "tip_led_flip_dir": "Reverses spline knots and Sweep projection (MirrorXZ) in real time",
        "lbl_ang": "Angle:",
        "lbl_reach": "Reach:",
        "lbl_zoff": "Offset Z:",
        "chk_led_flip_uv": "Invert Gradient (Flip UV)",
        "lbl_led_prof": "Falloff Profile (Gradient):",
        "btn_browse_led_png": "Browse PNG...",
        "led_png_ph": "PNG file path...",
        "chk_led_live": "Live Viewport Preview",
        "btn_generate_led": "GENERATE VIEWPORT LED",
        "btn_new_led": "New LED",
        "tip_new_led": "Finalizes current process and resets selection to start a new LED strip",
        "btn_remove_led": "Remove LED Effect",
        
        # Section 06: Composition Placeholders
        "sec_dummies": "Composition Placeholders",
        "dummy_tip": "3D placeholders snapped to floor elevation:",
        "btn_pick_floor": "Pick Floor",
        "btn_use_sel_floor": "Use Selected",
        "lbl_floor_z": "Floor Z:",
        "btn_snap_floor": "Snap Floor",
        "floor_default": "Floor: Default (Z = 0.0 cm)",
        "floor_detected_fmt": "Floor ({node}): Z = {z:.1f} cm",
        "lbl_shortcuts": "MOST USED SHORTCUTS:",
        "short_man_standing": "Standing Man",
        "short_car_sedan": "Executive Sedan",
        "short_man_laptop": "Man w/ Laptop",
        "short_cyclist": "Cyclist",
        "btn_open_gallery": "Asset Catalog (76) ↗",
        "btn_random": "Random",
        "btn_cam_align": "Camera",
        "btn_del_dummies": "Clear",
        
        # Header Controls
        "tip_check_updates": "Check for Updates: Access official installers and new versions folder on Google Drive",
        "dlg_update_title": "Check for Updates - Flow AI Tools",
        "dlg_update_text": "You will be redirected to the official updates folder on Google Drive.",
        "dlg_update_info": "Do you want to open this external link in your web browser?\n\nDestination:\nhttps://drive.google.com/drive/folders/1ckSmBC5G10ZhmECK1CVZdFOgI3VDjH9_",
        "dlg_update_btn_open": "Open in Browser",
        "dlg_update_btn_cancel": "Cancel",
        "st_update_opened": "✓ Opening Google Drive updates folder in browser...",
        "tip_lang_pt": "Switch language to Portuguese",
        "tip_lang_en": "Switch language to English",
        "tip_lang_es": "Switch language to Spanish",
        "tip_help": "User Manual: Access official documentation",
        "tip_collapse_rollup": "Roll up Hub: Collapses the window to save viewport screen space",
        "tip_collapse_expand": "Expand Hub: Restores full tools panel",
        "tip_close": "Close Flow AI Tools",
        "help_dialog_title": "Flow AI Tools — User Manual",

        # Section 07 Tooltips & Drag Hint Pill
        "drag_hint_pill": "⇄ Tip: Drag card directly into viewport",
        "tip_drag_hint_pill": "Drag any card directly onto surfaces, sidewalks, or ramps in viewport to drop mannequins standing on the ground.",
        "tip_pick_floor": "Pick Floor: Click on any surface in the viewport to measure exact floor Z elevation.",
        "tip_use_sel_floor": "Use Selected: Reads the bottom Z elevation of the currently selected geometry.",
        "tip_snap_floor": "Snap to Floor: Aligns the soles of selected mannequins to the floor Z elevation, keeping the body strictly vertical.",
        "tip_open_gallery": "Open Asset Catalog: Browse all 50 placeholders (people, vehicles, planters, and balcony furniture) with filters and search.",
        "tip_dum_random": "Random Dummy: Randomly inserts or replaces one of the 33 scale models on the floor.",
        "tip_dum_cam": "Align to Camera: Rotates the selected person to face the active camera in the viewport.",
        "tip_dum_del": "Clear Dummies: Removes all scale dummy objects in the _AI_Reference_Dummies layer.",
        "card_male_tip": "Standing Man (1.79m): Click to insert/replace or drag to viewport.",
        "card_car_tip": "Executive Sedan (4.85m): Click to insert/replace or drag to viewport.",
        "card_sit_tip": "Sitting Man w/ Laptop (1.30m): Click to insert/replace or drag to viewport.",
        "card_bike_tip": "Cyclist (1.65m): Click to insert/replace or drag to viewport.",
        
        # Footer & General
        "chk_auto_close": "Auto-Close Tabs",
        "status_prefix": "Status",
        "theme_toggle_tip": "Toggle Light / Dark Mode",
        
        # Status Messages
        "st_ready": "Ready",
        "st_theme": "Theme: {theme}",
        "st_lang": "Language: {lang}",
        "st_no_cams": "No cameras found in scene.",
        "st_active_cam": "Active camera: {name} | Aspect: {aspect:.3f}",
        "st_cam_renamed": "Camera renamed to '{name}'",
        "st_cam_rename_err": "Rename error: {err}",
        "st_aspect_applied": "Aspect {aspect:.3f} applied to camera '{name}' and Render Setup ({w}x{h})!",
        "st_aspect_setup": "Aspect {aspect:.3f} applied to Render Setup!",
        "st_no_cam_to_apply": "No camera selected to apply.",
        "st_aspect_fixed": "Aspect {aspect:.3f} locked on camera '{name}'!",
        "st_capturing": "Capturing viewport...",
        "st_captured": "Camera '{cam}' captured! ({w}x{h}) Copied!",
        "st_capture_err": "Capture failed: {err}",
        "st_bg_loaded": "Image loaded: {name}",
        "st_bg_selected": "Image selected: {name}",
        "st_bg_need_img": "Please select an image for backdrop.",
        "st_bg_created": "2D Backdrop created! Dimensions: {w:.1f}x{h:.1f} cm with CoronaLightMtl.",
        "st_bg_aligned": "2D Backdrop aligned parallel to active camera!",
        "st_bg_removed": "2D Backdrop removed from scene.",
        "st_spiral_rotated": "Golden Spiral orientation rotated.",
        "st_viewport_locked": "Composition guides locked to Viewport {vp}.",
        "st_viewport_unlocked": "Composition guides unlocked (drawing in active viewport).",
        "st_guides_hidden": "Composition guides hidden ({count} saved).",
        "st_guides_restored": "Composition guides restored ({count} active).",
        "st_no_guides_active": "No active composition guides to hide.",
        "st_guides_cleared": "All composition guides deactivated.",
        "st_textures_added": "{n} texture(s) added to Multi-Sub list.",
        "st_textures_found": "{n} texture(s) found in folder.",
        "st_textures_no_valid": "No valid images found in folder.",
        "st_textures_pasted": "{n} texture(s) pasted from Clipboard.",
        "st_textures_no_clip": "No valid file paths found in Clipboard.",
        "st_textures_cleared": "Texture list cleared.",
        "st_textures_need": "Select textures first to create Multi-Sub.",
        "st_multisub_created": "Corona Multi-Sub '{name}' applied with {n} texture(s)!",
        "st_floor_generated": "Floor '{name}' successfully generated!",
        "st_floor_applied_both": "Floor '{name}' generated and Multi-Sub applied with {n} texture(s)!",
        "st_wall_generated": "Wall Cladding '{name}' successfully generated!",
        "st_wall_applied_both": "Wall Cladding '{name}' generated and Multi-Sub applied with {n} texture(s)!",
        "st_floor_warning_fmt": "⚠️ Multi-level variance of {z:.2f} cm detected. Faces auto-leveled to max Z.",
        "st_floor_seed_fmt": "🎲 Seed randomized to #{seed} on FloorGenerator and MaterialByElement.",
        "st_floor_seed_need_sel": "Select an object with FloorGenerator or MaterialByElement.",
        "st_spline_need": "Select a Spline/Shape object in 3ds Max.",
        "st_spline_invalid": "'{name}' is not a valid Spline.",
        "st_spline_set": "Spline '{name}' assigned to LED.",
        "st_spline_pick_hint": "Click on a Spline in 3ds Max viewport...",
        "st_spline_selected": "Spline '{name}' selected successfully.",
        "st_spline_cancelled": "Spline selection cancelled.",
        "st_pick_face_hint": "Click on any face or geometry in 3ds Max viewport...",
        "st_pick_face_ok": "✓ Contour extracted from face ({ctx}) to '{name}'!",
        "st_pick_cancelled": "Interactive pick cancelled.",
        "st_led_flipped": "LED direction flipped!",
        "st_spline_extracted": "✓ Outline extracted ({ctx}) to '{name}'!",
        "st_led_live_on": "Live Viewport Preview enabled.",
        "st_led_live_off": "Live Viewport Preview disabled.",
        "st_led_need_spline": "Select a Spline first.",
        "st_led_generated": "{tag}LED '{name}' generated successfully!",
        "st_led_baked_new": "✓ LED '{name}' generated successfully! Ready for a new LED.",
        "st_led_reset": "LED process reset. Select a new spline or face.",
        "st_led_removed": "LED effect removed from scene.",
        "st_floor_pick_hint": "Click on the floor in 3ds Max viewport...",
        "st_floor_detected": "Floor detected: '{name}' at Z = {z:.1f} cm",
        "st_floor_cancelled": "Floor selection cancelled.",
        "st_floor_none_sel": "No object selected for floor.",
        "st_floor_set": "Floor defined from '{name}' (Z = {z:.1f} cm).",
        "st_floor_snapped": "{n} object(s) snapped to floor Z = {z:.1f} cm!",
        "st_dummy_injected": "Mannequin '{name}' inserted on floor Z = {z:.1f} cm!",
        "st_dummies_removed": "{n} mannequin(s) removed from scene.",
        "guide_toggle_tip": "Toggle {name}",
        "dlg_pick_guide_color": "Select Guide Color",
        "dlg_select_capture_dir": "Select Capture Folder",
        "lbl_capture_dir": "Capture folder",
        "dlg_select_bg": "Select Background Image (Backdrop)",
        "dlg_img_filter": "Images (*.png *.jpg *.jpeg *.tif *.tiff *.exr *.hdr *.bmp *.webp);;All Files (*.*)",
        "dlg_select_textures": "Select Textures for Corona Multi-Sub",
        "dlg_select_tex_folder": "Select Texture Folder",
        "dlg_select_led_png": "Select PNG Falloff Profile for LED",
        "st_mirror_simulated": "Mirror reflection simulated in viewport successfully!",
        "st_mirror_removed": "Mirror reflection removed.",
        "tag_preview": "[PREVIEW] ",
        "st_error_fmt": "Error: {err}",
        "st_err_align": "Alignment error: {err}",
        "st_err_select": "Selection error: {err}",
        "st_err_led": "LED generation error: {err}",
        # Additional tooltips and explanatory bubbles (v1.20.1)
        "tip_ref_cams": "Refresh scene cameras list",
        "tip_apply_cam": "Apply configured aspect ratio and resolution to active camera and Render Setup",
        "tip_spn_width": "Image width in pixels (Render Width)",
        "tip_spn_height": "Image height in pixels (Render Height)",
        "tip_spn_aspect": "Aspect ratio (Width / Height)",
        "tip_safe_frame": "Toggle Safe Frame (Shift+F) in active Viewport",
        "tip_clear_guides": "Clear and disable all composition guides in viewport",
        "tip_create_bg": "Create or update 2D background plane (Backdrop) with exact image aspect ratio",
        "tip_align_cam": "Align and frame Backdrop facing the active camera at the configured distance",
        "tip_delete_bg": "Remove Backdrop background plane from scene",
        "tip_spn_bg_dist": "Distance of Backdrop background plane from active camera",
        "tip_subtab_floor": "3D Floor: Parametric floor and plank generation with FloorGenerator",
        "tip_subtab_multisub": "Multi-Sub: Automatic Corona MultiMap creation and assignment by element",
        "tip_subtab_viewport": "Viewport Shader: Lightweight Corona material conversion for crisp viewport display",
        "tip_pat_regua": "Standard Planks: Classic offset running planks for floors and decking",
        "tip_pat_quadrado": "Square Tiles: Aligned or grid tiles for porcelain and ceramics",
        "tip_pat_herringbone": "Herringbone: 90° interlocking pieces in a continuous zigzag pattern",
        "tip_pat_chevron": "Chevron: 45° angle cut pieces aligned in a continuous straight seam",
        "tip_pat_basket": "Basket Weave: Alternating sets of vertical and horizontal tiles",
        "tip_pat_hexagon": "Hexagon: Honeycomb hexagonal tiles for modern flooring and walls",
        "tip_rot_0": "Set direction angle to 0° (Horizontal alignment)",
        "tip_rot_45": "Set direction angle to 45° (Diagonal alignment)",
        "tip_rot_90": "Set direction angle to 90° (Vertical alignment)",
        "tip_chk_floor_extrude": "Enable 3D extrusion and real floor thickness",
        "tip_chk_floor_bevel": "Enable smooth edge beveling on tile edges",
        "tip_chk_floor_hide_orig": "Hides original selected mesh/face after generating floor geometry",
        "tip_ms_select_files": "Select multiple texture files (.jpg, .png, .tif, .exr) for Multi-Sub",
        "tip_ms_folder": "Load all textures contained in a selected folder",
        "tip_ms_clipboard": "Paste image paths copied to clipboard",
        "tip_ms_clear": "Clear selected textures list",
        "tip_chk_ms_filter": "Filter only diffuse/base color textures, ignoring bump, normal, rough, etc.",
        "tip_chk_ms_mbe": "Apply MaterialByElement modifier to object to randomize IDs per plank/tile",
        "tip_chk_ms_sme": "Open generated material in a new tab in Slate Material Editor (SME)",
        "tip_create_multisub": "Create CoronaPhysicalMaterial with CoronaMultiMap and apply to selected objects",
        "tip_vp_mode_viewport": "Viewport Mode: Optimized configuration for maximum clarity and Nitrous performance",
        "tip_vp_mode_render": "Render Mode: Maintains shading and properties for high-fidelity final rendering",
        "tip_generate_vp_shader": "Replaces complex Corona materials with lightweight viewport shaders without losing originals",
        "tip_restore_vp_shader": "Restore original materials applied prior to Viewport Shader conversion",
        "tip_pick_spline": "Click any spline or line in viewport to use as LED path guide",
        "tip_use_sel_spline": "Use currently selected spline in scene as LED strip path",
        "tip_chk_led_flip_uv": "Invert LED light gradient direction (flips texture V axis)",
        "tip_browse_led_png": "Choose custom PNG image file for gradient/falloff profile",
        "tip_chk_led_live": "Live update of LED geometry and viewport display as parameters are adjusted",
        "tip_generate_led": "Generate LED emission plane along spline with configured shader and falloff",
        "tip_remove_led": "Remove selected LED strip or all strips in _AI_LED_Effects layer",
        "tip_capture": "Automatically hides helpers, applies safe crop, and captures viewport in high definition",
        "tip_browse_folder": "Browse and select destination folder for viewport captures",
        "tip_open_folder": "Open viewport captures destination folder in Windows Explorer",
        "tip_chk_hide_cameras": "Hide all cameras from viewport during capture",
        "tip_chk_hide_lights": "Hide all lights from viewport during capture",
        "tip_chk_hide_shapes": "Hide all shapes and splines during capture",
        "tip_chk_hide_helpers": "Hide all helpers, dummies, and auxiliary grids during capture",
        "tip_chk_hide_grid": "Hide viewport ground grid (Grid - key G) during capture",
        "tip_chk_safe_crop": "Crop captured image strictly to Safe Frame area (render aspect ratio)",
        "tip_chk_clipboard": "Automatically copy captured image to Windows clipboard (Ctrl+V)",
        "tip_chk_save_disk": "Save captured image file to disk in specified folder",
        "tip_chk_auto_open": "Open captured image in default Windows image viewer immediately after capture",
        "tip_max_vp": "Toggle active viewport fullscreen maximize (Alt+W)",
        "tip_auto_close": "Accordion Mode: Keeps only one section open at a time, automatically closing others",
        "tip_accordion_toggle": "Click to expand or collapse this section",
        "st_autogrid_armed": "AutoGrid armed! Click and drag on the wall or object in the viewport.",
        "tip_asp_21_9": "21:9 (2.333) — Ultra-Wide",
        "tip_asp_2_1": "2:1 (2.000) — Univisium",
        "tip_asp_16_9": "16:9 (1.778) — Widescreen",
        "tip_asp_3_2": "3:2 (1.500) — 35mm",
        "tip_asp_4_3": "4:3 (1.333) — Standard",
        "tip_asp_5_4": "5:4 (1.250) — Medium",
        "tip_asp_1_1": "1:1 (1.000) — Square",
        "tip_asp_4_5": "4:5 (0.800) — Vertical Feed",
        "tip_asp_3_4": "3:4 (0.750) — Portrait",
        "tip_asp_2_3": "2:3 (0.667) — 35mm Vertical",
        "tip_asp_9_16": "9:16 (0.562) — Stories / Reels",
        "tip_guide_toggle_fmt": "Toggle {name}",
        "tip_guide_color_fmt": "Change color of {name}",
        "tip_txt_cam_name": "Type to rename the selected scene camera",
        "tip_cg_x": "Number of horizontal divisions (columns) for Custom Grid",
        "tip_cg_y": "Number of vertical divisions (rows) for Custom Grid",
        "tip_txt_bg_path": "Background image file path (Backdrop)",
        "tip_floor_len": "Floor tile/plank length in centimeters",
        "tip_floor_wid": "Floor tile/plank width in centimeters",
        "tip_floor_grout": "Grout/gap thickness between pieces in centimeters",
        "tip_floor_offset": "Row offset (staggering) percentage",
        "tip_floor_extrude": "3D extrusion height of pieces in centimeters",
        "tip_floor_bevel": "Edge bevel/chamfer size in centimeters",
        "tip_floor_angle": "Floor pattern rotation angle in degrees",
        "tip_ms_suffixes": "Suffixes ignored by Diffuse filter (comma-separated)",
        "tip_led_angle": "LED plane projection angle in degrees",
        "tip_led_reach": "LED light projection reach (width) in centimeters",
        "tip_led_z_off": "LED strip vertical offset (Z) in centimeters",
        "tip_led_profile": "Falloff/gradient profile applied to LED light transparency",
        "tip_led_custom_png": "Custom PNG image path for LED falloff profile",
        "tip_spn_floor_z": "Reference floor Z elevation (in meters) for scale placement",
        "tip_txt_capture_dir": "Destination folder where viewport captures will be saved",
        "tip_active_preset_empty": "No viewport preset (.json) loaded",
    },
    "es": {
        
        # Section 01: Cámara & Formato
        "sec_aspect": "Cámara y Proporción",
        "lbl_cam_list": "Cámaras de la Escena:",
        "lbl_cam_name": "Nombre:",
        "cam_name_ph": "Seleccionar o renombrar...",
        "lbl_ready": "Listo",
        "lbl_w": "W:",
        "lbl_h": "H:",
        "lbl_asp": "Aspect:",
        "lock_tip": "Bloquear Proporción de Aspecto",
        "aspect_presets_label": "Proporciones (@aspect):",
        "btn_apply_cam": "Aplicar (@aspect)",
        "btn_ref_cams": "Actualizar Cámaras",
        
        # Section 07: Captura Limpia
        "sec_capture": "Configuración de Vista Previa",
        "lbl_capture_texture_size": "Texturas del visor",
        "btn_capture_refresh_textures": "Actualizar",
        "tip_capture_refresh_textures": "Vuelve a cargar las texturas del visor con la resolución seleccionada.",
        "lbl_capture_long_edge": "Lado mayor de la imagen",
        "btn_capture": "CAPTURAR VIEWPORT",
        "btn_quick_capture": "Capturar",
        "tip_quick_capture": "Captura rápida de la viewport limpia en alta resolución (1 clic)",
        "lbl_dest_folder": "Carpeta de Destino:",
        "btn_browse": "Explorar...",
        "btn_open": "Abrir",
        "lbl_filters": "Filtros de Captura Limpia:",
        "chk_hide_cams": "Cámaras",
        "chk_hide_lights": "Luces",
        "chk_hide_shapes": "Shapes",
        "chk_hide_helpers": "Helpers",
        "chk_hide_grid": "Grid",
        "chk_safe_crop": "Safe Frame",
        "chk_clipboard": "Copiar Portapapeles",
        "chk_save_disk": "Guardar JPG",
        "lbl_vp_preset": "Preset de Viewport (.json):",
        "btn_load_preset": "Cargar Preset",
        "btn_apply_preset": "Aplicar",
        "tip_load_preset": "Cargar archivo .json de Preset de Viewport y aplicar a la escena",
        "tip_apply_preset": "Reaplicar el preset en la viewport activa",
        "dlg_select_preset": "Seleccionar Preset de Viewport (.json)",
        "st_preset_loaded": "¡Preset '{name}' cargado y aplicado a la viewport!",
        "st_preset_applied": "¡Preset '{name}' reaplicado a la viewport!",
        "st_preset_err": "Error al cargar preset: {err}",
        "chk_auto_open": "Abrir Imagen",
        "chk_close_groups": "Cerrar todos los grupos",
        "tip_close_groups": "Cierra los grupos durante la captura y vuelve a abrir los que estaban abiertos.",
        "btn_max_vp": "Maximizar Viewport (Alt+W)",
        "cam_info_free": "Libre (Viewport)",
        "cam_info_fmt": "Cámara: {name} | {w}x{h} (Aspect: {aspect:.3f})",
        
        # Section 03
        "sec_background": "Background",
        "dlg_bg_6k_title": "Imagen superior a 6K",
        "dlg_bg_6k_message": "Esta imagen tiene {width} × {height} px. Recomendamos una copia proporcional de {target_w} × {target_h} px para el visor. Se conservará el archivo original.",
        "btn_bg_6k_copy": "Crear copia en 6K",
        "btn_bg_6k_original": "Usar original",
        "dlg_bg_6k_save": "Guardar copia en 6K",
        "err_bg_6k_exists": "Elige un nombre de archivo nuevo para la copia.",
        "st_bg_6k_ready": "Copia seleccionada: {name}",
        "lbl_panorama_180": "Imagen panorámica 180°",
        "lbl_panorama": "Panorama equirectangular 2:1",
        "lbl_panorama_radius": "Radio",
        "lbl_panorama_height": "Desplazamiento vertical",
        "lbl_panorama_heading": "Rotación horizontal",
        "btn_panorama_apply": "Crear / Actualizar panorama",
        "btn_panorama_remove": "Eliminar panorama",
        "st_panorama_applied": "Panorama de 360° aplicado en el visor.",
        "st_panorama_180_applied": "Panorama de 180° aplicado en el visor.",
        "st_panorama_removed": "Panorama de 360° eliminado.",
        "lbl_bg_img": "Imagen de Fondo (Backdrop):",
        "bg_path_ph": "Seleccione una imagen...",
        "drop_bg_hint": "Arrastra la imagen aquí o haz clic",
        "btn_browse_tip": "Seleccionar archivo de imagen...",
        "bg_none": "Ninguna imagen seleccionada.",
        "lbl_bg_distance": "Distancia:",
        "chk_bg_flip_horizontal": "Voltear horizontalmente",
        "st_bg_scene_reused": "Fondo actualizado con la imagen de la escena.",
        "bg_scene_image": "Imagen actual de la escena: {name}",
        "lbl_bg_size": "Tamaño:",
        "lbl_bg_offset_x": "Horizontal:",
        "lbl_bg_offset_y": "Vertical:",
        "btn_create_bg": "Crear / Actualizar Fondo",
        "btn_align_cam": "Alinear a la Cámara",
        "btn_delete_bg": "Eliminar Fondo",
        
        # Section 02: Guías de Composición
        "sec_compguides": "Guías de Composición",
        "cg_thirds": "Tercios",
        "cg_diagonals": "Diagonales",
        "cg_golden": "Razón Áurea",
        "cg_triangle": "Triángulo Áureo",
        "cg_spiral": "Espiral Áurea",
        "cg_cross": "Cruz Central",
        "cg_diagthirds": "Tercios Diag.",
        "cg_custom_grid": "Cuadrícula Custom",
        "cg_custom": "Cuadrícula Custom:",
        "cg_x_divs": "X:",
        "cg_y_divs": "Y:",
        "cg_rot_spiral": "Girar Orientación de la Espiral",
        "cg_safe_frame": "Safe Frame",
        "cg_lock_viewport": "Bloquear",
        "cg_locked_viewport": "Bloqueado",
        "cg_lock_viewport_tip": "Bloquear guías en el Viewport seleccionado (siempre activas en él y desactivadas en los demás)",
        "cg_cmb_lock_tip": "Elija qué viewport bloquear con las guías (Auto = Cámara/Render)",
        "cg_hide_guides": "Ocultar",
        "cg_unhide_guides": "Mostrar",
        "cg_hide_guides_tip": "Ocultar / Mostrar guías seleccionadas en el viewport sin perder la selección",
        "cg_clear_guides": "Limpiar",
        "swatch_tip": "Cambiar color de {guide}",
        
        # Section 04: Viewport Shader
        "sec_materials": "Shaders",
        "tab_floor_3d": "Piso 3D",
        "tab_multisub": "Multi-Sub",
        "tab_shader_vp": "Shader VP",
        "lbl_pat_select": "Seleccione el Patrón de Piso:",
        "pat_regua": "Listón",
        "pat_quadrado": "Cuadrado",
        "pat_herringbone": "Espiga",
        "pat_chevron": "Chevron",
        "pat_basket": "Trenzado",
        "pat_hexagon": "Hexágono",
        "lbl_floor_title": "1. Floor Generator (Geometría):",
        "lbl_presets_title": "Presets Rápidos:",
        "pre_porc_120": "Porc. 120x120",
        "pre_porc_90": "Porc. 90x90",
        "pre_regua": "Listón 20x120",
        "pre_espinha": "Espiga 15x90",
        "pre_tijolo": "Ladrillo 7x23",
        "pre_hex": "Hexagonal 25",
        "lbl_floor_pat": "Patrón:",
        "lbl_floor_len": "Long. (cm):",
        "lbl_floor_wid": "Ancho (cm):",
        "lbl_floor_grout": "Junta (cm):",
        "lbl_floor_offset": "Offset (%):",
        "lbl_floor_extrude": "Extrusión (cm):",
        "chk_floor_extrude": "Extrusión:",
        "lbl_floor_bevel": "Bisel (cm):",
        "chk_floor_bevel": "Bisel:",
        "btn_pick_face_floor": "PICK FACE && GENERAR",
        "tip_pick_face_floor": "Haga clic en cualquier cara en el viewport (pared, falso techo o suelo). El HUB agrupa automáticamente caras contiguas por ángulo (By Angle 45°), hace el detach como copia y genera el suelo/revestimiento al instante!",
        "st_floor_pick_active": "Posicione la mira verde azulada sobre la cara deseada y haga clic para generar...",
        "st_wall_picked_fmt": "¡Revestimiento de Pared '{name}' generado con éxito ({n} caras agrupadas por ángulo)!",
        "st_floor_picked_fmt": "¡Piso '{name}' generado con éxito ({n} caras agrupadas por ángulo)!",
        "lbl_floor_ang": "Dirección (°):",
        "pill_target_floor": "Piso (+Z)",
        "tip_target_floor": "Modo estándar: filtra y nivela automáticamente caras hacia arriba (+Z) en world space para pisos y losas.",
        "pill_target_wall": "Pared",
        "tip_target_wall": "Modo Pared: agrupa todas las caras coplanares en el mismo eje (incluso con líneas/divisiones).",
        "chk_floor_hide_orig": "Ocultar piso original",
        "btn_generate_floor": "GENERAR FLOOR",
        "tip_btn_generate_floor": "Genera geometría paramétrica con FloorGenerator a partir de la selección",
        "lbl_ms_title": "2. Corona Multi-Sub (Material):",
        "btn_ms_select_files": "Cargar Texturas (Multi)...",
        "btn_ms_folder": "Carpeta",
        "btn_ms_clipboard": "Pegar",
        "btn_ms_clear": "Limpiar",
        "ms_status_empty": "Ninguna textura cargada (0)",
        "ms_status_loaded": "{n} textura(s) cargada(s)",
        "ms_status_folder": "{n} textura(s) cargada(s) de la carpeta",
        "ms_status_clip": "{n} textura(s) pegadas del Portapapeles",
        "chk_ms_filter": "Solo Diffuse (Ignorar sufijos)",
        "chk_ms_mbe": "MaterialByElement (Random IDs)",
        "chk_ms_sme": "Abrir en Slate Editor",
        "btn_create_multisub": "APLICAR MULTI-SUB",
        "btn_floor_seed": "Seed",
        "tip_floor_seed": "Aleatorizar Seed en FloorGenerator y MaterialByElement",
        "lbl_vp_title": "3. Viewport Shader (Nitrous):",
        "btn_vp_mode_viewport": "VIEWPORT",
        "btn_vp_mode_render": "RENDER",
        "btn_generate_vp_shader": "GENERAR / ACTUALIZAR VIEWPORT SHADER",
        "btn_restore_vp_shader": "Restaurar Material Original",
        "vp_status_idle": "Seleccione objetos o nodos en Slate para aplicar shader liviano de viewport.",
        "vp_status_success": "¡{n} material(es) convertidos a Viewport Shader! ({src})",
        "vp_status_restored": "¡{n} material(es) restaurados al shader original!",
        "vp_status_no_mtl": "No se encontraron materiales Corona en la selección o en SME.",
        "vp_mode_switched": "Modo cambiado a {mode} en {n} materiales de la escena.",
        "vp_mix_warning": "⚠️ Advertencia ({count}): nodos CoronaMix/CoronaTile combinados con fallback diffuse.",
        
        # Section 05: Luz Indirecta (LEDs)
        "sec_led": "Luz Indirecta",
        "btn_pick_face_led": "Seleccionar Cara del Objeto (Pick)",
        "tip_pick_face_led": "Haga clic directamente en cualquier cara u objeto en la viewport para capturar el contorno como camino del LED",
        "btn_pick_spline": "Elegir Spline (Pick)",
        "btn_use_sel_spline": "Usar Seleccionada",
        "led_spline_empty": "Ninguna spline seleccionada",
        "led_spline_sel": "Spline: {name}",
        "lbl_led_dim": "Ángulos & Dirección:",
        "ang_planar_tip": "Planar (0°)",
        "ang_down_tip": "Hacia Abajo (-90°)",
        "ang_up_tip": "Hacia Arriba (+90°)",
        "ang_inward_tip": "Hacia Adentro (180°)",
        "tip_led_flip_dir": "Invierte la dirección de los vértices y la orientación del Sweep (MirrorXZ) en tiempo real",
        "lbl_ang": "Ángulo:",
        "lbl_reach": "Alcance:",
        "lbl_zoff": "Offset Z:",
        "chk_led_flip_uv": "Invertir Degradé (Flip UV)",
        "lbl_led_prof": "Perfil de Falloff (Degradé):",
        "btn_browse_led_png": "Elegir PNG...",
        "led_png_ph": "Ruta del archivo PNG...",
        "chk_led_live": "Vista previa en tiempo real en el visor",
        "btn_generate_led": "GENERAR VIEWPORT LED",
        "btn_new_led": "Nuevo LED",
        "tip_new_led": "Finaliza el proceso actual y restablece la selección para iniciar una nueva tira LED",
        "btn_remove_led": "Eliminar LED Effect",
        
        # Section 06: Composition Placeholders
        "sec_dummies": "Placeholders de Composición",
        "dummy_tip": "Placeholders 3D nivelados en el suelo:",
        "btn_pick_floor": "Elegir Suelo",
        "btn_use_sel_floor": "Usar Seleccionado",
        "lbl_floor_z": "Suelo Z:",
        "btn_snap_floor": "Nivelar",
        "floor_default": "Suelo: Predeterminado (Z = 0.0 cm)",
        "floor_detected_fmt": "Suelo ({node}): Z = {z:.1f} cm",
        "lbl_shortcuts": "ACCESOS DIRECTOS:",
        "short_man_standing": "Hombre de Pie",
        "short_car_sedan": "Sedán Ejecutivo",
        "short_man_laptop": "Hombre c/ Laptop",
        "short_cyclist": "Ciclista",
        "btn_open_gallery": "Catálogo de Assets (76) ↗",
        "btn_random": "Aleatorio",
        "btn_cam_align": "Cámara",
        "btn_del_dummies": "Limpiar",
        
        # Header Controls
        "tip_check_updates": "Buscar Actualizaciones: Acceder a la carpeta de nuevas versiones en Google Drive",
        "dlg_update_title": "Buscar Actualizaciones - Flow AI Tools",
        "dlg_update_text": "Será redirigido a la carpeta oficial de actualizaciones en Google Drive.",
        "dlg_update_info": "¿Desea abrir este enlace externo en su navegador de internet?\n\nDestino:\nhttps://drive.google.com/drive/folders/1ckSmBC5G10ZhmECK1CVZdFOgI3VDjH9_",
        "dlg_update_btn_open": "Abrir en el Navegador",
        "dlg_update_btn_cancel": "Cancelar",
        "st_update_opened": "✓ Abriendo la carpeta de actualizaciones de Google Drive en el navegador...",
        "tip_lang_pt": "Alternar idioma a Portugués",
        "tip_lang_en": "Cambiar idioma a Inglés",
        "tip_lang_es": "Cambiar idioma a Español",
        "tip_help": "Manual de Usuario: Acceder a la documentación oficial",
        "tip_collapse_rollup": "Plegar Hub: Pliega la ventana para ahorrar espacio en la pantalla",
        "tip_collapse_expand": "Desplegar Hub: Restaura el panel de herramientas completo",
        "tip_close": "Cerrar Flow AI Tools",
        "help_dialog_title": "Flow AI Tools — Manual de Usuario",

        # Section 07 Tooltips & Drag Hint Pill
        "drag_hint_pill": "⇄ Consejo: Arrastre la tarjeta al viewport",
        "tip_drag_hint_pill": "Arrastre cualquier tarjeta directamente sobre superficies, aceras o rampas en el viewport para colocar la persona de pie en el suelo.",
        "tip_pick_floor": "Capturar Suelo: Haga clic en cualquier superficie en el viewport para medir la cota Z exacta.",
        "tip_use_sel_floor": "Usar Seleccionado: Lee la cota Z inferior de la geometría actualmente seleccionada.",
        "tip_snap_floor": "Nivelar al Suelo: Ajusta la suela de los pies de los maniquíes seleccionados a la altura Z, manteniendo el cuerpo vertical.",
        "tip_open_gallery": "Abrir Catálogo de Assets: Explore los 50 placeholders (personas, vehículos, macetas y terraza) con filtros y búsqueda.",
        "tip_dum_random": "Sortear Maniquí: Inserta o reemplaza aleatoriamente una de las 33 escalas en el suelo.",
        "tip_dum_cam": "Alinear a Cámara: Rota la persona seleccionada de frente a la cámara activa en el viewport.",
        "tip_dum_del": "Limpiar Maniquíes: Elimina todos los maniquíes de escala en la capa _AI_Reference_Dummies.",
        "card_male_tip": "Hombre de Pie (1.79m): Haga clic para insertar/reemplazar o arrastre al viewport.",
        "card_car_tip": "Sedán Ejecutivo (4.85m): Haga clic para insertar/reemplazar o arrastre al viewport.",
        "card_sit_tip": "Hombre Sentado c/ Laptop (1.30m): Haga clic para insertar/reemplazar o arrastre al viewport.",
        "card_bike_tip": "Ciclista (1.65m): Haga clic para insertar/reemplazar o arrastre al viewport.",
        
        # Footer & General
        "chk_auto_close": "Auto-Close Tabs",
        "status_prefix": "Estado",
        "theme_toggle_tip": "Alternar Modo Claro / Oscuro",
        
        # Status Messages
        "st_ready": "Listo",
        "st_theme": "Tema: {theme}",
        "st_lang": "Idioma: {lang}",
        "st_no_cams": "Ninguna cámara encontrada en la escena.",
        "st_active_cam": "Cámara activa: {name} | Proporción: {aspect:.3f}",
        "st_cam_renamed": "Cámara renombrada a '{name}'",
        "st_cam_rename_err": "Error al renombrar: {err}",
        "st_aspect_applied": "¡Proporción {aspect:.3f} aplicada a la cámara '{name}' y Render Setup ({w}x{h})!",
        "st_aspect_setup": "¡Proporción {aspect:.3f} aplicada al Render Setup!",
        "st_no_cam_to_apply": "Ninguna cámara seleccionada para aplicar.",
        "st_aspect_fixed": "¡Proporción {aspect:.3f} bloqueada en la cámara '{name}'!",
        "st_capturing": "Capturando viewport...",
        "st_captured": "¡Captura de la cámara '{cam}' realizada! ({w}x{h}) ¡Copiada!",
        "st_capture_err": "Fallo en la captura: {err}",
        "st_bg_loaded": "Imagen cargada: {name}",
        "st_bg_selected": "Imagen seleccionada: {name}",
        "st_bg_need_img": "Seleccione una imagen para el fondo.",
        "st_bg_created": "¡Fondo 2D creado! Dimensiones: {w:.1f}x{h:.1f} cm con CoronaLightMtl.",
        "st_bg_aligned": "¡Fondo 2D alineado perfectamente paralelo a la cámara activa!",
        "st_bg_removed": "Fondo 2D eliminado de la escena.",
        "st_spiral_rotated": "Espiral áurea rotada.",
        "st_viewport_locked": "Guías bloqueadas en el Viewport {vp}.",
        "st_viewport_unlocked": "Guías de composición desbloqueadas (se dibujan en el viewport activo).",
        "st_guides_hidden": "Guías de composición ocultadas ({count} guardadas).",
        "st_guides_restored": "Guías de composición restauradas ({count} activas).",
        "st_no_guides_active": "Ninguna guía de composición activa para ocultar.",
        "st_guides_cleared": "Todas las guías de composición han sido desactivadas.",
        "st_textures_added": "{n} textura(s) agregada(s) a la lista de Multi-Sub.",
        "st_textures_found": "{n} textura(s) encontradas en la carpeta.",
        "st_textures_no_valid": "Ninguna imagen válida encontrada en la carpeta.",
        "st_textures_pasted": "{n} textura(s) pegadas del Portapapeles.",
        "st_textures_no_clip": "Ninguna ruta de archivo válida encontrada en el Portapapeles.",
        "st_textures_cleared": "Lista de texturas limpia.",
        "st_textures_need": "Seleccione texturas primero para crear el Multi-Sub.",
        "st_multisub_created": "¡Corona Multi-Sub '{name}' aplicado con {n} textura(s)!",
        "st_floor_generated": "¡Piso '{name}' generado con éxito!",
        "st_floor_applied_both": "¡Piso '{name}' generado y Multi-Sub aplicado con {n} textura(s)!",
        "st_wall_generated": "¡Revestimiento de Pared '{name}' generado con éxito!",
        "st_wall_applied_both": "¡Revestimiento de Pared '{name}' generado y Multi-Sub aplicado con {n} textura(s)!",
        "st_floor_warning_fmt": "⚠️ Desnivel de {z:.2f} cm detectado. Caras niveladas automáticamente a la cota máxima.",
        "st_floor_seed_fmt": "🎲 Seed aleatorizado a #{seed} en FloorGenerator y MaterialByElement.",
        "st_floor_seed_need_sel": "Seleccione un objeto con FloorGenerator o MaterialByElement.",
        "st_spline_need": "Seleccione un objeto Spline/Shape en 3ds Max.",
        "st_spline_invalid": "'{name}' no es una Spline válida.",
        "st_spline_set": "Spline '{name}' asignada al LED.",
        "st_spline_pick_hint": "Haga clic en una Spline en el viewport de 3ds Max...",
        "st_spline_selected": "Spline '{name}' seleccionada con éxito.",
        "st_spline_cancelled": "Selección de spline cancelada.",
        "st_pick_face_hint": "Haga clic en cualquier cara o geometría en la viewport...",
        "st_pick_face_ok": "✓ ¡Contorno extraído de la cara ({ctx}) para '{name}'!",
        "st_pick_cancelled": "Selección interactiva cancelada.",
        "st_led_flipped": "¡Dirección del LED invertida (Flip)!",
        "st_spline_extracted": "✓ ¡Contorno extraído ({ctx}) para '{name}'!",
        "st_led_live_on": "Vista previa en tiempo real en el visor activada.",
        "st_led_live_off": "Vista previa en tiempo real en el visor desactivada.",
        "st_led_need_spline": "Seleccione una Spline primero.",
        "st_led_generated": "{tag}¡LED '{name}' generado con éxito!",
        "st_led_baked_new": "✓ ¡LED '{name}' generado con éxito! Listo para crear un nuevo LED.",
        "st_led_reset": "Proceso de LED reiniciado. Seleccione una nueva spline o cara.",
        "st_led_removed": "Efecto LED eliminado de la escena.",
        "st_floor_pick_hint": "Haga clic en el suelo en el viewport de 3ds Max...",
        "st_floor_detected": "Suelo detectado: '{name}' en Z = {z:.1f} cm",
        "st_floor_cancelled": "Selección de suelo cancelada.",
        "st_floor_none_sel": "Ningún objeto seleccionado para suelo.",
        "st_floor_set": "Suelo definido a partir de '{name}' (Z = {z:.1f} cm).",
        "st_floor_snapped": "¡{n} objeto(s) nivelado(s) en el suelo Z = {z:.1f} cm!",
        "st_dummy_injected": "¡Maniquí '{name}' insertado en el suelo Z = {z:.1f} cm!",
        "st_dummies_removed": "{n} maniquí(es) eliminado(s) de la escena.",
        "guide_toggle_tip": "Activar / Desactivar {name}",
        "dlg_pick_guide_color": "Seleccionar Color de la Guía",
        "dlg_select_capture_dir": "Seleccionar Carpeta de Capturas",
        "lbl_capture_dir": "Carpeta de captura",
        "dlg_select_bg": "Seleccionar Imagen de Fondo (Backdrop)",
        "dlg_img_filter": "Imágenes (*.png *.jpg *.jpeg *.tif *.tiff *.exr *.hdr *.bmp *.webp);;Todos los Archivos (*.*)",
        "dlg_select_textures": "Seleccionar Texturas para Corona Multi-Sub",
        "dlg_select_tex_folder": "Seleccionar Carpeta de Texturas",
        "dlg_select_led_png": "Seleccionar Perfil de Falloff PNG para LED",
        "st_mirror_simulated": "¡Reflejo de espejo simulado en el viewport con éxito!",
        "st_mirror_removed": "Reflejo de espejo eliminado.",
        "tag_preview": "[VISTA PREVIA] ",
        "st_error_fmt": "Error: {err}",
        "st_err_align": "Error al alinear: {err}",
        "st_err_select": "Error al seleccionar: {err}",
        "st_err_led": "Error al generar LED: {err}",
        # Tooltips adicionales y globos explicativos (v1.20.1)
        "tip_ref_cams": "Actualizar lista de cámaras de la escena",
        "tip_apply_cam": "Aplica la proporción y resolución configuradas a la cámara activa y al Render Setup",
        "tip_spn_width": "Ancho de imagen en píxeles (Render Width)",
        "tip_spn_height": "Alto de imagen en píxeles (Render Height)",
        "tip_spn_aspect": "Proporción de aspecto (Ancho / Alto)",
        "tip_safe_frame": "Activar / Desactivar Safe Frame (Shift+F) en la Viewport activa",
        "tip_clear_guides": "Limpiar y desactivar todas las guías de composición en la viewport",
        "tip_create_bg": "Crear o actualizar plano de fondo 2D (Backdrop) con la proporción exacta de la imagen",
        "tip_align_cam": "Alinear y encuadrar Backdrop frente a la cámara activa a la distancia configurada",
        "tip_delete_bg": "Eliminar plano de fondo Backdrop de la escena",
        "tip_spn_bg_dist": "Distancia del plano de fondo (Backdrop) respecto a la cámara activa",
        "tip_subtab_floor": "Piso 3D: Generación paramétrica de pisos y tablas con FloorGenerator",
        "tip_subtab_multisub": "Multi-Sub: Creación y asignación automática de materiales Corona MultiMap por elemento",
        "tip_subtab_viewport": "Shader VP: Conversión ligera de materiales Corona para visualización nítida en viewport",
        "tip_pat_regua": "Patrón Tablas: Tablas corridas clásicas con desplazamiento para pisos y decks",
        "tip_pat_quadrado": "Patrón Cuadrado: Rejilla alineada para porcelanatos y baldosas",
        "tip_pat_herringbone": "Espiga (Herringbone): Piezas a 90° entre sí en patrón zigzag continuo",
        "tip_pat_chevron": "Chevron: Piezas cortadas a 45° alineadas en línea continua punta a punta",
        "tip_pat_basket": "Trenzado (Basket Weave): Conjuntos alternados verticales y horizontales",
        "tip_pat_hexagon": "Hexagonal: Baldosas hexagonales tipo panal para pisos y revestimientos",
        "tip_rot_0": "Fijar dirección a 0° (Alineación horizontal)",
        "tip_rot_45": "Fijar dirección a 45° (Alineación diagonal)",
        "tip_rot_90": "Fijar dirección a 90° (Alineación vertical)",
        "tip_chk_floor_extrude": "Habilitar extrusión 3D y grosor real del piso",
        "tip_chk_floor_bevel": "Habilitar biselado suave en los bordes de las piezas",
        "tip_chk_floor_hide_orig": "Oculta la malla/cara original seleccionada después de generar el piso",
        "tip_ms_select_files": "Seleccionar múltiples archivos de textura (.jpg, .png, .tif, .exr) para Multi-Sub",
        "tip_ms_folder": "Cargar todas las texturas contenidas en una carpeta seleccionada",
        "tip_ms_clipboard": "Pegar rutas de imágenes copiadas del portapapeles",
        "tip_ms_clear": "Limpiar lista de texturas seleccionadas",
        "tip_chk_ms_filter": "Filtra solo texturas difusas/color base, ignorando mapas de relieve, normales, rugosidad, etc.",
        "tip_chk_ms_mbe": "Aplica el modificador MaterialByElement en el objeto para aleatorizar IDs por pieza",
        "tip_chk_ms_sme": "Abre el material generado en una nueva pestaña del Slate Material Editor (SME)",
        "tip_create_multisub": "Crear material CoronaPhysicalMaterial con CoronaMultiMap y aplicar a los objetos seleccionados",
        "tip_vp_mode_viewport": "Modo Viewport: Configuración optimizada para máxima nitidez y rendimiento en Nitrous",
        "tip_vp_mode_render": "Modo Render: Mantiene sombreado y propiedades para renderizado final de alta fidelidad",
        "tip_generate_vp_shader": "Reemplaza los materiales Corona complejos por shaders ligeros en viewport sin perder los originales",
        "tip_restore_vp_shader": "Restaura los materiales originales anteriores a la conversión de Viewport Shader",
        "tip_pick_spline": "Haz clic interactivamente en cualquier spline o línea en la viewport para usarla como guía de LED",
        "tip_use_sel_spline": "Usar la spline actualmente seleccionada en la escena como trayectoria del LED",
        "tip_chk_led_flip_uv": "Invierte la dirección del degradado de luz en la tira LED (invierte eje V de textura)",
        "tip_browse_led_png": "Elegir archivo de imagen PNG con perfil personalizado de degradado/falloff",
        "tip_chk_led_live": "Actualización en tiempo real de la geometría y visualización del LED al ajustar los controles",
        "tip_generate_led": "Generar plano de emisión LED a lo largo de la spline con shader y degradado configurados",
        "tip_remove_led": "Eliminar la tira LED seleccionada o todas las tiras de la capa _AI_LED_Effects",
        "tip_capture": "Oculta automáticamente elementos auxiliares, aplica encuadre seguro y captura el viewport en alta definición",
        "tip_browse_folder": "Seleccionar carpeta de destino para guardar las capturas de viewport",
        "tip_open_folder": "Abrir la carpeta de destino de las capturas en el Explorador de Windows",
        "tip_chk_hide_cameras": "Ocultar todas las cámaras de la viewport durante la captura",
        "tip_chk_hide_lights": "Ocultar todas las luces de la viewport durante la captura",
        "tip_chk_hide_shapes": "Ocultar todas las formas y splines durante la captura",
        "tip_chk_hide_helpers": "Ocultar todos los helpers, dummies y rejillas auxiliares durante la captura",
        "tip_chk_hide_grid": "Ocultar la cuadrícula del viewport (Grid - tecla G) durante la captura",
        "tip_chk_safe_crop": "Recortar la imagen capturada exactamente en el área de Safe Frame (proporción de render)",
        "tip_chk_clipboard": "Copiar automáticamente la imagen capturada al portapapeles de Windows (Ctrl+V)",
        "tip_chk_save_disk": "Guardar archivo de imagen capturada en disco en la carpeta especificada",
        "tip_chk_auto_open": "Abrir la imagen capturada en el visor predeterminado de Windows inmediatamente tras la captura",
        "tip_max_vp": "Alternar maximización de la viewport activa a pantalla completa (Alt+W)",
        "tip_auto_close": "Modo Acordeón: Mantiene solo una sección abierta a la vez, cerrando las demás automáticamente",
        "tip_accordion_toggle": "Haz clic para expandir o contraer esta sección",
        "st_autogrid_armed": "¡AutoGrid activado! Haz clic y arrastra sobre la pared u objeto en la viewport.",
        "tip_asp_21_9": "21:9 (2.333) — Ultra-Wide",
        "tip_asp_2_1": "2:1 (2.000) — Univisium",
        "tip_asp_16_9": "16:9 (1.778) — Widescreen",
        "tip_asp_3_2": "3:2 (1.500) — 35mm",
        "tip_asp_4_3": "4:3 (1.333) — Estándar",
        "tip_asp_5_4": "5:4 (1.250) — Medio",
        "tip_asp_1_1": "1:1 (1.000) — Cuadrado",
        "tip_asp_4_5": "4:5 (0.800) — Feed Vertical",
        "tip_asp_3_4": "3:4 (0.750) — Retrato",
        "tip_asp_2_3": "2:3 (0.667) — 35mm Vertical",
        "tip_asp_9_16": "9:16 (0.562) — Stories / Reels",
        "tip_guide_toggle_fmt": "Activar / Desactivar {name}",
        "tip_guide_color_fmt": "Cambiar color de {name}",
        "tip_txt_cam_name": "Escribe para renombrar la cámara seleccionada en la escena",
        "tip_cg_x": "Número de divisiones horizontales (columnas) de la rejilla personalizada",
        "tip_cg_y": "Número de divisiones verticales (filas) de la rejilla personalizada",
        "tip_txt_bg_path": "Ruta del archivo de imagen de fondo (Backdrop)",
        "tip_floor_len": "Longitud de las piezas/tablas del suelo en centímetros",
        "tip_floor_wid": "Ancho de las piezas/tablas del suelo en centímetros",
        "tip_floor_grout": "Grosor de la junta/separación entre piezas en centímetros",
        "tip_floor_offset": "Desfase (trabado) entre filas en porcentaje",
        "tip_floor_extrude": "Altura de extrusión 3D de las piezas en centímetros",
        "tip_floor_bevel": "Tamaño del bisel/chaflán en los bordes en centímetros",
        "tip_floor_angle": "Ángulo de rotación del patrón del suelo en grados",
        "tip_ms_suffixes": "Sufijos ignorados en el filtro Diffuse (separados por coma)",
        "tip_led_angle": "Ángulo de proyección del plano LED en grados",
        "tip_led_reach": "Alcance (ancho) de la proyección de luz LED en centímetros",
        "tip_led_z_off": "Desplazamiento vertical (Offset Z) de la tira LED en centímetros",
        "tip_led_profile": "Perfil de degradado/falloff aplicado a la transparencia del LED",
        "tip_led_custom_png": "Ruta de imagen PNG personalizada para el perfil de falloff del LED",
        "tip_spn_floor_z": "Cota Z de referencia del suelo (en metros) para posicionar escalas",
        "tip_txt_capture_dir": "Carpeta de destino donde se guardarán las capturas de viewport",
        "tip_active_preset_empty": "Ningún preset de viewport (.json) cargado",

    }
}

# -----------------------------------------------------------------------------
class PillToggle(QtWidgets.QAbstractButton):
    """
    Interruptor Toggle Switch tipo pílula no padrão oficial Flow Scripts:
    - Trilho arredondado (30x16px) estilo cápsula
    - Indicador circular deslizante branco (12px)
    - Rótulo à direita com tipografia Segoe UI nítida
    - Cor ativa: Teal oficial #3FB8AF com thumb branco puro
    - Cor inativa: Grafite escuro #24262C com borda #3D414B
    - Utilizado exclusivamente para a função de controle de abas Auto-Close
    """
    def __init__(self, text="", checked=False, parent=None):
        super(PillToggle, self).__init__(parent)
        self.setCheckable(True)
        self.setChecked(checked)
        self.setCursor(QtCore.Qt.PointingHandCursor)
        self._text = text
        self.ui_scale = 1.0
        self.theme = "dark"
        self.setFixedHeight(22)
        self.setSizePolicy(QtWidgets.QSizePolicy.Minimum, QtWidgets.QSizePolicy.Fixed)

    def _label_font(self, bold=True):
        font = QtGui.QFont(self.font())
        font.setFamily("Segoe UI")
        font.setPixelSize(round(11 * self.ui_scale))
        font.setBold(bold)
        return font

    def setText(self, text):
        self._text = text
        self.updateGeometry()
        self.update()

    def text(self):
        return self._text

    def sizeHint(self):
        fm = QtGui.QFontMetrics(self._label_font(bold=True))
        txt_w = fm.horizontalAdvance(self._text) if hasattr(fm, "horizontalAdvance") else fm.width(self._text)
        return QtCore.QSize(round(46 * self.ui_scale) + txt_w, round(22 * self.ui_scale))

    def minimumSizeHint(self):
        return self.sizeHint()

    def hitButton(self, pos):
        return self.rect().contains(pos)

    def paintEvent(self, event):
        painter = QtGui.QPainter(self)
        painter.setRenderHint(QtGui.QPainter.Antialiasing)
        
        track_w = round(30 * self.ui_scale)
        track_h = round(16 * self.ui_scale)
        track_x = 0
        track_y = (self.height() - track_h) // 2
        radius = track_h / 2.0
        
        thumb_pad = round(2 * self.ui_scale)
        thumb_d = track_h - (thumb_pad * 2) # 12px
        
        is_chk = self.isChecked()
        
        if is_chk:
            track_color = QtGui.QColor("#3FB8AF" if self.theme == "dark" else "#2FA098")
            border_color = QtGui.QColor("#3FB8AF" if self.theme == "dark" else "#2FA098")
        else:
            track_color = QtGui.QColor("#1C2024" if self.theme == "dark" else "#CBD5E1")
            border_color = QtGui.QColor("#262A30" if self.theme == "dark" else "#94A3B8")
            
        painter.setBrush(QtGui.QBrush(track_color))
        painter.setPen(QtGui.QPen(border_color, 1))
        painter.drawRoundedRect(track_x, track_y, track_w, track_h, radius, radius)
        
        if is_chk:
            thumb_x = track_x + track_w - thumb_d - thumb_pad
            thumb_color = QtGui.QColor("#FFFFFF")
        else:
            thumb_x = track_x + thumb_pad
            thumb_color = QtGui.QColor("#C8CCD4")
            
        thumb_y = track_y + thumb_pad
        painter.setBrush(QtGui.QBrush(thumb_color))
        painter.setPen(QtCore.Qt.NoPen)
        painter.drawEllipse(thumb_x, thumb_y, thumb_d, thumb_d)
        
        if self._text:
            text_x = track_x + track_w + round(8 * self.ui_scale)
            text_rect = QtCore.QRect(text_x, 0, max(0, self.width() - text_x), self.height())
            text_color = QtGui.QColor("#111827" if self.theme == "light" else "#E6E8EA")
            painter.setPen(text_color)
            font = self.font()
            font.setFamily("Segoe UI")
            font.setPixelSize(round(11 * self.ui_scale))
            font.setBold(is_chk)
            painter.setFont(font)
            painter.drawText(text_rect, QtCore.Qt.AlignVCenter | QtCore.Qt.AlignLeft, self._text)
            
        painter.end()


# -----------------------------------------------------------------------------
# SEÇÃO EXPANSÍVEL (ACCORDION SECTION) COM ÍCONES SVG & ESTILO ARREDONDADO
# -----------------------------------------------------------------------------
class CameraObjectRow(QtWidgets.QWidget):
    def __init__(self, hub, key):
        super().__init__()
        layout = QtWidgets.QHBoxLayout(self)
        layout.setContentsMargins(5, 1, 2, 1)
        layout.setSpacing(2)
        self.name = QtWidgets.QLabel()
        self.name.setTextFormat(QtCore.Qt.PlainText)
        self.name.setMinimumWidth(0)
        self.name.setSizePolicy(QtWidgets.QSizePolicy.Ignored, QtWidgets.QSizePolicy.Preferred)
        self.name.setAttribute(QtCore.Qt.WA_TransparentForMouseEvents)
        layout.addWidget(self.name, 1)

        self.eye = QtWidgets.QToolButton()
        self.eye.setCheckable(True)
        self.pin = QtWidgets.QToolButton()
        self.reset = QtWidgets.QToolButton()
        self.pin.setIcon(QtGui.QIcon(str(ICONS / "pin.svg")))
        self.reset.setIcon(self.style().standardIcon(QtWidgets.QStyle.SP_BrowserReload))
        for button, action in ((self.eye, "toggle"), (self.pin, "pin"), (self.reset, "reset")):
            button.setAutoRaise(True)
            button.setCursor(QtCore.Qt.PointingHandCursor)
            button.clicked[bool].connect(lambda checked, action=action: hub._edit_camera_objects(action, key))
            layout.addWidget(button)

    @staticmethod
    def eye_icon(visible, color):
        pixmap = QtGui.QPixmap(32, 32)
        pixmap.setDevicePixelRatio(2)
        pixmap.fill(QtCore.Qt.transparent)
        painter = QtGui.QPainter(pixmap)
        painter.setRenderHint(QtGui.QPainter.Antialiasing)
        painter.setPen(QtGui.QPen(color, 1.35, QtCore.Qt.SolidLine, QtCore.Qt.RoundCap, QtCore.Qt.RoundJoin))
        outline = QtGui.QPainterPath(QtCore.QPointF(1.5, 8))
        outline.quadTo(8, -0.5, 14.5, 8)
        outline.quadTo(8, 16.5, 1.5, 8)
        painter.drawPath(outline)
        if visible:
            painter.drawEllipse(QtCore.QPointF(8, 8), 2, 2)
        else:
            painter.drawLine(QtCore.QPointF(3, 3), QtCore.QPointF(13, 13))
        painter.end()
        return QtGui.QIcon(pixmap)

    def update_state(self, hub, name, hidden):
        size = max(12, round(16 * hub.ui_scale))
        self.name.setText(self.name.fontMetrics().elidedText(name, QtCore.Qt.ElideRight, self.name.width()))
        self.name.setToolTip(name)
        self._full_name = name
        self.eye.setChecked(not hidden)
        color = self.palette().color(QtGui.QPalette.WindowText) if hidden else QtGui.QColor("#3FB8AF")
        self.eye.setIcon(self.eye_icon(not hidden, color))
        actions = (
            (self.eye, hub._localized("Exibir objeto", "Show object", "Mostrar objeto") if hidden else
             hub._localized("Ocultar objeto", "Hide object", "Ocultar objeto")),
            (self.pin, hub._localized("Salvar transformação", "Save transform", "Guardar transformación")),
            (self.reset, hub._localized("Restaurar posição original", "Restore original position", "Restaurar posición original")),
        )
        for button, label in actions:
            button.setToolTip(label)
            button.setAccessibleName(label)
            button.setIconSize(QtCore.QSize(size, size))

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, "_full_name"):
            available = event.size().width() - sum(button.sizeHint().width()
                                                   for button in (self.eye, self.pin, self.reset)) - 13
            self.name.setText(self.name.fontMetrics().elidedText(self._full_name, QtCore.Qt.ElideRight, max(0, available)))


class AccordionSection(QtWidgets.QWidget):
    """Uma seção expansível/colapsável no padrão oficial da Flow Scripts com ícones SVG e cantos arredondados."""
    toggled = QtCore.Signal(bool)

    def __init__(self, title_key, icon_filename="", number_prefix="01", parent=None):
        super(AccordionSection, self).__init__(parent)
        self.title_key = title_key
        self.icon_filename = icon_filename
        self.number_prefix = number_prefix
        self._is_expanded = False
        
        self.layout = QtWidgets.QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 4)
        self.layout.setSpacing(0)
        
        # Botão Header Estilizado
        self.header_btn = QtWidgets.QPushButton()
        self.header_btn.setObjectName("AccordionHeader")
        self.header_btn.setCheckable(True)
        self.header_btn.setChecked(False)
        self.header_btn.setFixedHeight(30)
        self.header_btn.setCursor(QtCore.Qt.PointingHandCursor)
        self.header_btn.setToolTip("Clique para expandir ou recolher esta seção")
        self.header_btn.clicked.connect(self._toggle_content)
        
        # Layout interno do Header: Chevron + SVG Icon + Título
        header_layout = QtWidgets.QHBoxLayout(self.header_btn)
        header_layout.setContentsMargins(8, 0, 8, 0)
        header_layout.setSpacing(7)
        
        self.lbl_chevron = QtWidgets.QLabel("▶")
        self.lbl_chevron.setObjectName("AccordionChevron")
        self.lbl_chevron.setAttribute(QtCore.Qt.WA_TransparentForMouseEvents, True)
        
        self.lbl_icon = QtWidgets.QLabel()
        self.lbl_icon.setObjectName("AccordionIcon")
        self.lbl_icon.setFixedSize(16, 16)
        self.lbl_icon.setAttribute(QtCore.Qt.WA_TransparentForMouseEvents, True)
        
        self._load_icon()
        
        self.lbl_title = QtWidgets.QLabel()
        self.lbl_title.setObjectName("AccordionTitle")
        self.lbl_title.setAttribute(QtCore.Qt.WA_TransparentForMouseEvents, True)
        
        header_layout.addWidget(self.lbl_chevron)
        header_layout.addWidget(self.lbl_icon)
        header_layout.addWidget(self.lbl_title)
        header_layout.addStretch()
        
        self.layout.addWidget(self.header_btn)
        
        # Conteúdo (recolhido por padrão)
        self.content_widget = QtWidgets.QWidget()
        self.content_widget.setObjectName("AccordionContent")
        self.content_layout = QtWidgets.QVBoxLayout(self.content_widget)
        self.content_layout.setContentsMargins(5, 5, 5, 5)
        self.content_layout.setSpacing(4)
        self.content_widget.setVisible(False)
        self.layout.addWidget(self.content_widget)

    def _load_icon(self):
        if not self.icon_filename:
            self.lbl_icon.hide()
            return
        pkg_dir = os.path.dirname(os.path.abspath(__file__))
        icons_dir = os.path.join(pkg_dir, "icons")
        icon_path = os.path.join(icons_dir, self.icon_filename)
        if not os.path.exists(icon_path):
            enu_icons = r"C:\Users\Nick\AppData\Local\Autodesk\3dsMax\2024 - 64bit\ENU\scripts\Flow_AI_Tools\icons"
            icon_path = os.path.join(enu_icons, self.icon_filename)
        
        if os.path.exists(icon_path):
            qicon = QtGui.QIcon(icon_path)
            pix = qicon.pixmap(self.lbl_icon.size())
            if not pix.isNull():
                self.lbl_icon.setPixmap(pix)
                self.lbl_icon.show()
                return
        self.lbl_icon.hide()

    def _toggle_content(self):
        self.set_expanded(self.header_btn.isChecked())

    def set_expanded(self, expanded):
        self._is_expanded = expanded
        self.header_btn.setChecked(expanded)
        self.content_widget.setVisible(expanded)
        self.lbl_chevron.setText("▼" if expanded else "▶")
        self.header_btn.style().unpolish(self.header_btn)
        self.header_btn.style().polish(self.header_btn)
        self.header_btn.update()
        self.update_title()
        self.toggled.emit(expanded)

    def is_expanded(self):
        return self._is_expanded

    def add_widget(self, widget):
        self.content_layout.addWidget(widget)

    def add_layout(self, layout):
        self.content_layout.addLayout(layout)

    def update_title(self, text=None, tip_text=None):
        if text:
            self._cached_title = text
        if tip_text is not None:
            self._cached_tip = tip_text
        t = getattr(self, "_cached_title", self.title_key)
        tip = getattr(self, "_cached_tip", "Clique para expandir ou recolher")
        self.lbl_chevron.setText("▼" if self._is_expanded else "▶")
        display_t = t.replace("&&", "&").strip()
        if not (len(display_t) >= 2 and display_t[:2].isdigit()):
            display_t = f"{self.number_prefix} {display_t}"
        self.lbl_title.setText(display_t.upper())
        if hasattr(self, "header_btn"):
            self.header_btn.setToolTip(f"{display_t}: {tip}")


# -----------------------------------------------------------------------------
# JANELA PRINCIPAL DO HUB (FLOW AI TOOLS WINDOW)
# -----------------------------------------------------------------------------
class ImageDropZone(QtWidgets.QFrame):
    """Quadro interativo para arrastar e soltar (drag & drop) imagens direto para o backdrop."""
    imageDropped = QtCore.Signal(str)
    clicked = QtCore.Signal()

    def __init__(self, parent=None):
        super(ImageDropZone, self).__init__(parent)
        self.setObjectName("ImageDropZone")
        self.setAcceptDrops(True)
        self.setCursor(QtCore.Qt.PointingHandCursor)
        self.setFixedHeight(50)

        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(1)
        layout.setAlignment(QtCore.Qt.AlignCenter)

        self.lbl_icon = QtWidgets.QLabel()
        self.lbl_icon.setAlignment(QtCore.Qt.AlignCenter)
        self.lbl_icon.setStyleSheet("background: transparent;")
        self.lbl_icon.setPixmap(load_hub_icon("btn_folder_browse", size=24).pixmap(QtCore.QSize(18, 18)))

        self.lbl_text = QtWidgets.QLabel("Arraste a imagem aqui ou clique")
        self.lbl_text.setAlignment(QtCore.Qt.AlignCenter)
        self.lbl_text.setStyleSheet("font-size: 8.5px; color: #8B9399; font-weight: 600; background: transparent;")
        self.lbl_text.setWordWrap(True)

        layout.addWidget(self.lbl_icon)
        layout.addWidget(self.lbl_text)
        self._current_file = ""

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            for url in event.mimeData().urls():
                fn = url.toLocalFile().lower()
                if fn.endswith(('.png', '.jpg', '.jpeg', '.exr', '.hdr', '.tif', '.tiff', '.bmp', '.tga', '.webp')):
                    event.acceptProposedAction()
                    self.setStyleSheet("#ImageDropZone { border: 1px dashed #3FB8AF; background-color: rgba(63, 184, 175, 0.12); }")
                    return
        event.ignore()

    def dragLeaveEvent(self, event):
        self.setStyleSheet("")
        event.accept()

    def dropEvent(self, event):
        self.setStyleSheet("")
        if event.mimeData().hasUrls():
            for url in event.mimeData().urls():
                local_path = url.toLocalFile()
                if os.path.exists(local_path):
                    self.imageDropped.emit(local_path)
                    event.acceptProposedAction()
                    return
        event.ignore()

    def mousePressEvent(self, event):
        if event.button() == QtCore.Qt.LeftButton:
            self.clicked.emit()
            event.accept()
        else:
            super(ImageDropZone, self).mousePressEvent(event)

    def set_file_info(self, file_path):
        self._current_file = file_path if file_path else ""
        if file_path and os.path.exists(file_path):
            name = os.path.basename(file_path)
            self.lbl_icon.setPixmap(load_hub_icon("btn_create_backdrop", size=24, state_accent=True).pixmap(QtCore.QSize(18, 18)))
            self.lbl_text.setText(name)
            self.lbl_text.setStyleSheet("font-size: 8.5px; color: #3FB8AF; font-weight: 700; background: transparent;")
        else:
            self.lbl_icon.setPixmap(load_hub_icon("btn_folder_browse", size=24).pixmap(QtCore.QSize(18, 18)))
            self.lbl_text.setText("Arraste a imagem aqui ou clique")
            self.lbl_text.setStyleSheet("font-size: 8.5px; color: #8B9399; font-weight: 600; background: transparent;")

    def update_placeholder(self, text):
        if not self._current_file or not os.path.exists(self._current_file):
            self.lbl_text.setText(text)


class QuickScaleCard(QtWidgets.QFrame):
    """
    Mini card visual para os atalhos de escalas mais usadas na Seção 07:
    - Thumbnail PNG transparente renderizada do manequim à esquerda
    - Nome do modelo e altura à direita
    - Efeito hover com borda de destaque teal (#3FB8AF)
    - Suporte a temas Dark e Light
    - Clique dispara o sinal clicked(model_id)
    - Arraste para a Viewport dispara viewport_drop_requested(model_id, x, y)
    """
    clicked = QtCore.Signal(str)
    viewport_drop_requested = QtCore.Signal(str, int, int)

    def __init__(self, model_id, default_title, height_str, is_dark=True, parent=None):
        super(QuickScaleCard, self).__init__(parent)
        self.model_id = model_id
        self.title_text = default_title
        self.height_str = height_str
        self.is_dark = is_dark
        self._drag_start_pos = None

        self.setObjectName("QuickScaleCard")
        self.setCursor(QtCore.Qt.PointingHandCursor)
        self.setFixedHeight(46)
        self.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Fixed)

        layout = QtWidgets.QHBoxLayout(self)
        layout.setContentsMargins(5, 3, 5, 3)
        layout.setSpacing(5)

        # Thumbnail do Manequim
        self.lbl_thumb = QtWidgets.QLabel()
        self.lbl_thumb.setFixedSize(26, 38)
        self.lbl_thumb.setAlignment(QtCore.Qt.AlignCenter)
        self.lbl_thumb.setStyleSheet("background: transparent; border: none;")
        self.lbl_thumb.setAttribute(QtCore.Qt.WA_TransparentForMouseEvents, True)
        self._load_thumbnail()
        layout.addWidget(self.lbl_thumb)

        # Informações de Texto
        info_col = QtWidgets.QVBoxLayout()
        info_col.setContentsMargins(0, 0, 0, 0)
        info_col.setSpacing(1)
        info_col.setAlignment(QtCore.Qt.AlignVCenter)

        self.lbl_title = QtWidgets.QLabel(default_title)
        self.lbl_title.setWordWrap(False)
        self.lbl_title.setAttribute(QtCore.Qt.WA_TransparentForMouseEvents, True)

        self.lbl_height = QtWidgets.QLabel(height_str)
        self.lbl_height.setAttribute(QtCore.Qt.WA_TransparentForMouseEvents, True)

        info_col.addWidget(self.lbl_title)
        info_col.addWidget(self.lbl_height)
        layout.addLayout(info_col)

        self.update_style()

    def _load_thumbnail(self):
        try:
            import flow_ai_scale_manager
            thumb_path = flow_ai_scale_manager.get_model_thumbnail_path(self.model_id, style="trans")
            if thumb_path and os.path.exists(thumb_path):
                pix = QtGui.QPixmap(thumb_path)
                if not pix.isNull():
                    scaled_pix = pix.scaled(
                        self.lbl_thumb.size(),
                        QtCore.Qt.KeepAspectRatio,
                        QtCore.Qt.SmoothTransformation
                    )
                    self.lbl_thumb.setPixmap(scaled_pix)
                    return
        except Exception:
            pass
        self.lbl_thumb.setPixmap(load_hub_icon("btn_catalog_people").pixmap(self.lbl_thumb.size()))

    def set_localized_text(self, title, height_str=None):
        self.title_text = title
        self.lbl_title.setText(title)
        if height_str:
            self.height_str = height_str
            self.lbl_height.setText(height_str)

    def set_theme(self, is_dark):
        self.is_dark = is_dark
        self.update_style()

    def update_style(self):
        if self.is_dark:
            self.setStyleSheet("""
                QFrame#QuickScaleCard {
                    background-color: #16191D;
                    border: 1px solid #262A30;
                    border-radius: 6px;
                }
                QFrame#QuickScaleCard:hover {
                    background-color: #1C2024;
                    border: 1px solid #3FB8AF;
                }
            """)
            self.lbl_title.setStyleSheet("color: #E6E8EA; font-size: 9px; font-weight: bold; background: transparent; border: none;")
            self.lbl_height.setStyleSheet("color: #8B9399; font-size: 8.5px; background: transparent; border: none;")
        else:
            self.setStyleSheet("""
                QFrame#QuickScaleCard {
                    background-color: #FFFFFF;
                    border: 1px solid #CBD5E1;
                    border-radius: 6px;
                }
                QFrame#QuickScaleCard:hover {
                    background-color: #EAECEF;
                    border: 1px solid #2FA098;
                }
            """)
            self.lbl_title.setStyleSheet("color: #111827; font-size: 9px; font-weight: bold; background: transparent; border: none;")
            self.lbl_height.setStyleSheet("color: #6B7280; font-size: 8.5px; background: transparent; border: none;")

    def mousePressEvent(self, event):
        if event.button() == QtCore.Qt.LeftButton:
            self._drag_start_pos = event.pos()
        super(QuickScaleCard, self).mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if not (event.buttons() & QtCore.Qt.LeftButton):
            return
        if hasattr(self, "_drag_start_pos") and self._drag_start_pos:
            dist = (event.pos() - self._drag_start_pos).manhattanLength()
            if dist >= QtWidgets.QApplication.startDragDistance():
                self._start_drag()
                return
        super(QuickScaleCard, self).mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() == QtCore.Qt.LeftButton:
            if hasattr(self, "_drag_start_pos") and self._drag_start_pos:
                dist = (event.pos() - self._drag_start_pos).manhattanLength()
                if dist < QtWidgets.QApplication.startDragDistance():
                    self.clicked.emit(self.model_id)
            self._drag_start_pos = None
        super(QuickScaleCard, self).mouseReleaseEvent(event)

    def _start_drag(self):
        drag = QtGui.QDrag(self)
        mime = QtCore.QMimeData()
        mime.setText(f"FLOW_SCALE_MODEL:{self.model_id}")
        drag.setMimeData(mime)
        
        if hasattr(self, "lbl_thumb") and self.lbl_thumb.pixmap():
            pix = self.lbl_thumb.pixmap()
            if not pix.isNull():
                drag.setPixmap(pix.scaled(40, 50, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation))
                drag.setHotSpot(QtCore.QPoint(20, 48))
                
        drag.exec_(QtCore.Qt.CopyAction)
        
        drop_pos = QtGui.QCursor.pos()
        self.viewport_drop_requested.emit(self.model_id, drop_pos.x(), drop_pos.y())


class SceneCameraWindow(FloatingToolDialog):
    def __init__(self, hub):
        # Own the selector by Max so it does not inherit the Hub's topmost state.
        super().__init__(hub.parentWidget(), QtCore.Qt.Tool | QtCore.Qt.FramelessWindowHint)
        self.hub = hub
        self.setAttribute(QtCore.Qt.WA_ShowWithoutActivating)
        self.setObjectName("MainHubWindow")
        self.setFixedWidth(218)
        self.widget_scale = WidgetScale()
        self.header = FloatingHeader(self, pin=False)
        self.header.subtitle.hide()
        self.refresh_button = QtWidgets.QPushButton(objectName="TopUpdateBtn")
        self.refresh_button.setIcon(QtGui.QIcon(str(ICONS / "refresh.svg")))
        self.refresh_button.setIconSize(QtCore.QSize(11, 11))
        self.refresh_button.setFixedSize(18, 18)
        self.refresh_button.setCursor(QtCore.Qt.PointingHandCursor)
        self.refresh_button.clicked.connect(lambda: hub._refresh_camera_list(activate=False))
        header_layout = self.header.layout()
        header_layout.insertWidget(header_layout.indexOf(self.header.close_button), self.refresh_button)
        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(4)
        layout.addWidget(self.header)
        self.cameras = QtWidgets.QListView()
        self.cameras.setModel(hub.cam_list.model())
        self.cameras.setSelectionModel(hub.cam_list.selectionModel())
        self.cameras.setUniformItemSizes(True)
        self.cameras.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.cameras.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        self.cameras.clicked.connect(self._activate)
        self.cameras.installEventFilter(self)
        layout.addWidget(self.cameras)
        self.empty = QtWidgets.QLabel()
        layout.addWidget(self.empty)

    def _activate(self, index):
        self.hub._on_cam_list_clicked(self.hub.cam_list.item(index.row()))

    def eventFilter(self, watched, event):
        if (watched is self.cameras and event.type() == QtCore.QEvent.KeyPress
                and event.key() in (QtCore.Qt.Key_Return, QtCore.Qt.Key_Enter)):
            index = self.cameras.currentIndex()
            if index.isValid():
                self._activate(index)
                return True
        return super().eventFilter(watched, event)

    def update_appearance(self):
        hub = self.hub
        self.setStyleSheet(get_stylesheet(hub.current_theme, hub.ui_scale).replace("QListWidget", "QListView"))
        self.widget_scale.apply(self, hub.ui_scale)
        self.header.refresh_icon()
        title = hub._localized("Câmeras da cena", "Scene cameras", "Cámaras de la escena")
        self.header.title.setText(title)
        self.setWindowTitle(title)
        self.header.close_button.setAccessibleName(hub._localized("Fechar", "Close", "Cerrar"))
        refresh_label = hub._localized("Atualizar lista de câmeras", "Refresh camera list", "Actualizar lista de cámaras")
        self.refresh_button.setAccessibleName(refresh_label)
        self.refresh_button.setToolTip(refresh_label)
        self.empty.setText(hub._tr("st_no_cams", "Nenhuma câmera encontrada na cena."))
        self.fit_rows()

    def fit_rows(self):
        count = self.cameras.model().rowCount()
        self.empty.setVisible(count == 0)
        self.cameras.setVisible(count > 0)
        if count:
            row_height = max(1, self.cameras.sizeHintForRow(0))
            padding = round(8 * self.hub.ui_scale)
            screen = QtGui.QGuiApplication.screenAt(self.hub.frameGeometry().center())
            height = count * row_height + padding
            if screen:
                chrome = self.header.sizeHint().height() + round(16 * self.hub.ui_scale)
                available = screen.availableGeometry().height() - chrome - padding
                visible_rows = max(1, available // row_height)
                height = min(count, visible_rows) * row_height + padding
            self.cameras.setFixedHeight(height)
        self.adjustSize()


class FlowAIToolsWindow(QtWidgets.QWidget):
    """Janela principal do Flow AI Tools (Locked Width 270px & Pure Vertical)."""
    
    WINDOW_TITLE = "Flow AI Tools"
    VERSION = f"v{SCRIPT_VERSION}"

    def __init__(self, parent=None):
        super(FlowAIToolsWindow, self).__init__(parent)
        self.setObjectName("MainHubWindow")
        self.setWindowTitle(f"{self.WINDOW_TITLE} {self.VERSION}")
        
        # Paleta flutuante dedicada (Qt.Tool) com Topo Frameless AAA integrado
        self.setWindowTitle("Flow AI Tools")
        self.setWindowFlags(QtCore.Qt.Tool | QtCore.Qt.FramelessWindowHint)
        self._drag_pos = None
        self._is_collapsed = False
        self._expanded_height = 780
        
        # Ícone oficial da janela
        logo_icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icons", "flow_ai_logo.png")
        if os.path.exists(logo_icon_path):
            self.setWindowIcon(QtGui.QIcon(logo_icon_path))
        
        # Bloqueio estrito de largura em 275px (expansível somente na vertical)
        FIXED_WIDTH = 275
        self.setFixedWidth(FIXED_WIDTH)
        self.setSizePolicy(QtWidgets.QSizePolicy.Fixed, QtWidgets.QSizePolicy.Expanding)
        self.setMinimumHeight(400)
        self.setMaximumHeight(16777215)
        self.resize(FIXED_WIDTH, 780)
        
        # Carrega preferências salvas do usuário (persistência de idioma, tema e auto-close)
        cfg = max_bridge.load_user_config()
        saved_lang = cfg.get("language", "pt")
        self.current_lang = saved_lang if saved_lang in TRANSLATIONS else "pt"
        self.current_theme = cfg.get("theme", "dark")
        self._auto_close_tabs = bool(cfg.get("auto_close_tabs", True))
        self._window_pin = HubWindowPin(self, cfg.get("window_pin_mode", MAX_ONLY))
        
        saved_scale = cfg.get("ui_scale", "auto")
        self._scale_setting = saved_scale if saved_scale in SCALE_OPTIONS else "auto"
        self.ui_scale = 1.0
        self._widget_scale = WidgetScale()
        self._camera_settings = None
        self._scene_camera_window = None
        self._dock_timer = QtCore.QTimer(self)
        self._dock_timer.setSingleShot(True)
        self._dock_timer.timeout.connect(self._position_tools)
        self._scene_camera_timer = QtCore.QTimer(self)
        self._scene_camera_timer.setInterval(1000)
        self._scene_camera_timer.timeout.connect(self._poll_scene_cameras)
        self._settings_scale = WidgetScale()
        self._mirror_panel = None
        # 1.27.x could leave the viewport callback active after closing the Hub.
        mirror_runtime = max_bridge.rt
        if getattr(mirror_runtime, "Flow_AI_Hub_Mirror_SourceVersion", None):
            prior_engine = getattr(mirror_runtime, "MirrorFlow_Rollout", None)
            if prior_engine is not None:
                prior_engine.setupAutoSyncCallback(False)
        self.accordion_sections = []
        self.preset_buttons = {}
        self.comp_buttons = {}
        self.guide_colors = {}
        self.guide_swatches = {}
        self.selected_multisub_textures = []
        self.target_spline_name = ""
        self.is_led_flipped = False
        self.detected_led_normal_z = 0.0
        
        self.setStyleSheet(get_stylesheet(self.current_theme, self.ui_scale))
        self._setup_ui()
        self._apply_ui_scale()
        self._setup_drag_scroll()
        self._init_capture_dir()
        self._init_floor_level()
        self.retranslate_ui()
        self._refresh_camera_list()
        self._refresh_led_splines()
        
        max_bridge.create_flow_ai_menu()
        max_bridge.ensure_user_defined_viewport()

    def showEvent(self, event):
        super().showEvent(event)
        if not getattr(self, "_screen_signal_connected", False):
            window = self.windowHandle()
            if window:
                window.screenChanged.connect(self._apply_ui_scale)
                self._screen_signal_connected = True
        self._apply_ui_scale()
        self._window_pin.start()
        if self._scene_camera_window and self.btn_scene_cameras.isChecked():
            self._scene_camera_window.show()
            self._scene_camera_timer.start()
            self._position_tools()

    def hideEvent(self, event):
        self._window_pin.stop()
        self._scene_camera_timer.stop()
        if self._scene_camera_window:
            self._scene_camera_window.hide()
        super().hideEvent(event)

    def _localized(self, pt, en, es):
        return {"pt": pt, "en": en, "es": es}[self.current_lang]

    def _set_window_pin_mode(self, mode):
        if mode != self._window_pin.mode:
            self._window_pin.set_mode(mode)
            cfg = max_bridge.load_user_config()
            cfg["window_pin_mode"] = mode
            max_bridge.save_user_config(cfg)
        self._update_window_pin_labels()

    def _update_window_pin_labels(self):
        self.pin_max_action.setText(self._localized(
            "Somente no 3ds Max", "3ds Max windows only", "Solo en 3ds Max"))
        self.pin_all_action.setText(self._localized(
            "Sobre todas as janelas", "Above all windows", "Sobre todas las ventanas"))
        title = self._localized("Sempre no topo", "Always on top", "Siempre visible")
        active = self.pin_actions.checkedAction().text()
        self.btn_window_pin.setAccessibleName(title)
        self.btn_window_pin.setToolTip(f"{title} · {active}")

    def _apply_ui_scale(self, screen=None):
        screen = screen or (self.windowHandle().screen() if self.windowHandle() else None)
        screen = screen or QtGui.QGuiApplication.screenAt(self.frameGeometry().center())
        old_scale = self.ui_scale
        self.ui_scale = screen_scale(self._scale_setting, screen)
        expanded_height = self.height() if not self._is_collapsed else self._expanded_height
        self.setStyleSheet(get_stylesheet(self.current_theme, self.ui_scale))
        self._widget_scale.apply(self, self.ui_scale)
        if self._mirror_panel:
            self._mirror_panel.set_ui_scale(self.ui_scale)
        if self._is_collapsed:
            self.setFixedHeight(self.header_frame.sizeHint().height())
        else:
            height = round(expanded_height * self.ui_scale / old_scale)
            if screen:
                height = min(height, screen.availableGeometry().height())
            self.resize(self.width(), height)
        self._expanded_height = round(expanded_height * self.ui_scale / old_scale)
        self.pill_auto_close_tabs.ui_scale = self.ui_scale
        self.pill_auto_close_tabs.theme = self.current_theme
        self.pill_auto_close_tabs.updateGeometry()
        logo = QtGui.QIcon(str(ICONS / "flow_ai_logo.png"))
        self.lbl_logo.setPixmap(logo.pixmap(self.lbl_logo.size()))
        for section in self.accordion_sections:
            section._load_icon()
        for card in self.findChildren(QuickScaleCard):
            card._load_thumbnail()
        if hasattr(self, "_scale_gallery_dlg"):
            self._scale_gallery_dlg.set_ui_scale(self.ui_scale)
        if self._camera_settings:
            self._camera_settings.update_appearance()
        self._update_auxiliary_appearance()
        self._scale_camera_list()
        self._refresh_camera_objects()
        self._sync_camera_settings()

    def _scale_camera_list(self):
        count = self.cam_list.count()
        height = 55 if count <= 2 else min(220, max(55, count * 20 + 8))
        self.cam_list.setFixedHeight(round(height * self.ui_scale))

    def _set_scale(self, index):
        self._scale_setting = self.ui_scale_select.itemData(index)
        cfg = max_bridge.load_user_config()
        cfg["ui_scale"] = self._scale_setting
        max_bridge.save_user_config(cfg)
        self._apply_ui_scale()

    def _dock_tool(self, tool, header):
        header.dock_host = self
        tool.installEventFilter(self)
        self.destroyed.connect(tool.deleteLater)

    def eventFilter(self, watched, event):
        if event.type() in (QtCore.QEvent.Show, QtCore.QEvent.Hide, QtCore.QEvent.Resize):
            self._dock_timer.start(0)
        return super().eventFilter(watched, event)

    def _position_tools(self):
        panels = (
            (getattr(self, "_scene_camera_window", None), False),
            (getattr(self, "_camera_settings", None), True),
            (getattr(self, "_scale_gallery_dlg", None), False),
            (getattr(self, "_hub_settings", None), False),
        )
        visible = [(tool, left) for tool, left in panels if tool is not None and tool.isVisible()]
        if not visible:
            return
        hub = self.frameGeometry()
        screen = QtGui.QGuiApplication.screenAt(hub.center()) or QtGui.QGuiApplication.primaryScreen()
        if screen is None:
            return
        bounds = screen.availableGeometry()
        sizes = [(tool.frameGeometry().size(), left) for tool, left in visible]
        positions = docked_tool_rects(hub, sizes, bounds, max(4, round(4 * self.ui_scale)))
        for (tool, _), rect in zip(visible, positions):
            if tool.frameGeometry().topLeft() != rect.topLeft():
                tool.move(rect.topLeft())

    def _toggle_camera_settings(self):
        from flow_ai_camera_settings import CameraSettings
        if self._camera_settings and self._camera_settings.isVisible():
            self._camera_settings.hide()
            return
        if self._camera_settings is None:
            self._camera_settings = CameraSettings(self, PillToggle)
            self._dock_tool(self._camera_settings, self._camera_settings.header)
        self._camera_settings.update_appearance()
        self._sync_camera_settings()
        self._camera_settings.show()
        self._position_tools()
        self._camera_settings.raise_()

    def _sync_camera_settings(self):
        item = self.cam_list.currentItem()
        name = item.data(QtCore.Qt.UserRole)["name"] if item else ""
        title = self._localized("Ajustes de câmera", "Camera Settings", "Ajustes de cámara")
        text = f"{title} · {name}" if name else title
        button = self.btn_camera_settings
        tip = self._localized("Abre ou recolhe os ajustes da câmera selecionada.",
                              "Opens or hides the selected camera's settings.",
                              "Abre u oculta los ajustes de la cámara seleccionada.")
        button.setToolTip(f"{tip} {name}" if name else tip)
        button.setText(button.fontMetrics().elidedText(text, QtCore.Qt.ElideRight, round(210 * self.ui_scale)))
        button.setEnabled(bool(name))
        if self._camera_settings:
            camera = max_bridge.rt.getNodeByName(name, exact=True) if name else None
            self._camera_settings.set_camera(camera)

    def _create_camera_from_view(self):
        from flow_ai_camera_bridge import create_camera_from_view
        try:
            create_camera_from_view()
            self._refresh_camera_list()
        except Exception as exc:
            self._set_status(str(exc), is_error=True)

    def _open_viewport_mirror(self, expanded):
        if not expanded:
            return
        try:
            if self._mirror_panel is None:
                from flow_ai_viewport_mirror import ViewportMirrorPanel
                self._mirror_panel = ViewportMirrorPanel(self)
                self.sec_mirror.add_widget(self._mirror_panel)
                self._widget_scale.apply(self, self.ui_scale)
                self._scale_camera_list()
            self._mirror_panel.set_ui_scale(self.ui_scale)
            self._mirror_panel.refresh_mirrors()
        except Exception as exc:
            self._set_status(str(exc), is_error=True)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._position_tools()

    def moveEvent(self, event):
        super().moveEvent(event)
        self._position_tools()

    def closeEvent(self, event):
        if self._scene_camera_window:
            self._scene_camera_window.close()
            self._scene_camera_window.deleteLater()
            self._scene_camera_window = None
        self._hub_settings.close()
        if self._camera_settings:
            self._camera_settings.close()
        if hasattr(self, "_scale_gallery_dlg") and self._scale_gallery_dlg:
            try:
                self._scale_gallery_dlg.close()
            except Exception:
                pass
        super(FlowAIToolsWindow, self).closeEvent(event)

    def mousePressEvent(self, event):
        if event.button() == QtCore.Qt.LeftButton and hasattr(self, "header_frame"):
            header_rect = self.header_frame.rect()
            header_top_left = self.header_frame.mapTo(self, QtCore.QPoint(0, 0))
            header_global_rect = QtCore.QRect(header_top_left, self.header_frame.size())
            if header_global_rect.contains(event.pos()):
                child = self.childAt(event.pos())
                if child and isinstance(child, QtWidgets.QAbstractButton):
                    super(FlowAIToolsWindow, self).mousePressEvent(event)
                    return
                g_pos = event.globalPosition().toPoint() if hasattr(event, "globalPosition") else event.globalPos()
                self._drag_pos = g_pos - self.frameGeometry().topLeft()
                event.accept()
                return
        super(FlowAIToolsWindow, self).mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if hasattr(self, "_drag_pos") and self._drag_pos is not None and (event.buttons() & QtCore.Qt.LeftButton):
            g_pos = event.globalPosition().toPoint() if hasattr(event, "globalPosition") else event.globalPos()
            new_pos = g_pos - self._drag_pos
            self.move(new_pos)
            event.accept()
            return
        super(FlowAIToolsWindow, self).mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        self._drag_pos = None
        super(FlowAIToolsWindow, self).mouseReleaseEvent(event)

    def mouseDoubleClickEvent(self, event):
        if event.button() == QtCore.Qt.LeftButton and hasattr(self, "header_frame"):
            header_rect = self.header_frame.rect()
            header_top_left = self.header_frame.mapTo(self, QtCore.QPoint(0, 0))
            header_global_rect = QtCore.QRect(header_top_left, self.header_frame.size())
            if header_global_rect.contains(event.pos()):
                child = self.childAt(event.pos())
                if not child or not isinstance(child, QtWidgets.QAbstractButton):
                    self._toggle_collapse()
                    event.accept()
                    return
        super(FlowAIToolsWindow, self).mouseDoubleClickEvent(event)

    def _toggle_collapse(self):
        self._is_collapsed = not getattr(self, "_is_collapsed", False)
        t = TRANSLATIONS.get(self.current_lang, TRANSLATIONS["pt"])
        if self._is_collapsed:
            self._expanded_height = self.height()
            if hasattr(self, "scroll_area"):
                self.scroll_area.hide()
            if hasattr(self, "footer_frame"):
                self.footer_frame.hide()
            h_h = self.header_frame.sizeHint().height() if hasattr(self, "header_frame") else 46
            if h_h < 40:
                h_h = 46
            self.setMinimumHeight(h_h)
            self.setMaximumHeight(h_h)
            self.resize(self.width(), h_h)
            if hasattr(self, "btn_collapse"):
                self.btn_collapse.setText("▼")
                self.btn_collapse.setToolTip(t.get("tip_collapse_expand", "Expandir Hub: Restaura o painel completo de ferramentas"))
        else:
            self.setMinimumHeight(round(400 * self.ui_scale))
            self.setMaximumHeight(16777215)
            if hasattr(self, "scroll_area"):
                self.scroll_area.show()
            if hasattr(self, "footer_frame"):
                self.footer_frame.show()
            exp_h = getattr(self, "_expanded_height", 780)
            if exp_h < 400:
                exp_h = 780
            self.resize(self.width(), exp_h)
            if hasattr(self, "btn_collapse"):
                self.btn_collapse.setText("▲")
                self.btn_collapse.setToolTip(t.get("tip_collapse_rollup", "Recolher Hub: Dobra a janela para economizar espaço de tela no 3ds Max"))

    def _on_check_updates(self):
        """Verifica o manifesto, com a pasta oficial como alternativa."""
        if self.update_banner.check(manual=True):
            return
        drive_url = "https://drive.google.com/drive/folders/1ckSmBC5G10ZhmECK1CVZdFOgI3VDjH9_"
        t = TRANSLATIONS.get(self.current_lang, TRANSLATIONS["pt"])
        
        msg_box = QtWidgets.QMessageBox(self._hub_settings)
        msg_box.setWindowTitle(t.get("dlg_update_title", "Verificar Atualizações - Flow AI Tools"))
        msg_box.setText(f"<b>{t.get('dlg_update_text', 'Você será redirecionado para a pasta oficial de atualizações no Google Drive.')}</b>")
        msg_box.setInformativeText(t.get("dlg_update_info", f"Deseja abrir o link externo no seu navegador de internet?\n\nDestino:\n{drive_url}"))
        msg_box.setIcon(QtWidgets.QMessageBox.Information)
        
        btn_open = msg_box.addButton(t.get("dlg_update_btn_open", "Abrir no Navegador"), QtWidgets.QMessageBox.AcceptRole)
        btn_cancel = msg_box.addButton(t.get("dlg_update_btn_cancel", "Cancelar"), QtWidgets.QMessageBox.RejectRole)
        msg_box.setDefaultButton(btn_open)
        
        logo_icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icons", "flow_ai_logo.png")
        if os.path.exists(logo_icon_path):
            msg_box.setWindowIcon(QtGui.QIcon(logo_icon_path))
        msg_box.setStyleSheet(get_stylesheet(self.current_theme))
        
        msg_box.exec_()
        
        if msg_box.clickedButton() == btn_open:
            self._set_status(t.get("st_update_opened", "✓ Abrindo pasta de atualizações no Google Drive..."))
            QtGui.QDesktopServices.openUrl(QtCore.QUrl(drive_url))

    def _on_click_help(self):
        language = self.current_lang if self.current_lang in ("pt", "en", "es") else "pt"
        filename = f"Flow-AI-Tools-Manual-{language.upper()}.pdf"
        manual_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "manuals", filename)
        if os.path.isfile(manual_path) and QtGui.QDesktopServices.openUrl(QtCore.QUrl.fromLocalFile(manual_path)):
            return
        title = TRANSLATIONS[language]["help_dialog_title"]
        message = self._localized(
            "Não foi possível abrir o PDF do manual. Confira a instalação do Hub e o leitor de PDF.",
            "The manual PDF could not be opened. Check the Hub installation and your PDF viewer.",
            "No se pudo abrir el PDF del manual. Comprueba la instalación del Hub y el lector de PDF.",
        )
        QtWidgets.QMessageBox.warning(self, title, message)

    def _setup_ui(self):
        main_layout = QtWidgets.QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # 1. HEADER COM LOGO OFICIAL FLOW SCRIPTS + FLOW AI TOOLS (FRAMELESS AAA)
        self.header_frame = QtWidgets.QFrame()
        self.header_frame.setObjectName("HeaderFrame")
        h_main_layout = QtWidgets.QVBoxLayout(self.header_frame)
        h_main_layout.setContentsMargins(8, 5, 8, 5)
        h_main_layout.setSpacing(4)

        # LINHA 1: Top Bar Strip (Logo + Brand à esquerda, Controles de Janela à direita)
        row1 = QtWidgets.QHBoxLayout()
        row1.setContentsMargins(0, 0, 0, 0)
        row1.setSpacing(6)

        # Logo Oficial da Flow Scripts
        self.lbl_logo = QtWidgets.QLabel()
        self.lbl_logo.setObjectName("HeaderLogo")
        self.lbl_logo.setFixedSize(22, 22)
        logo_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icons", "flow_ai_logo.png")
        if os.path.exists(logo_path):
            self.lbl_logo.setPixmap(QtGui.QIcon(logo_path).pixmap(QtCore.QSize(22, 22)))
        row1.addWidget(self.lbl_logo)

        # Branding: FLOW AI TOOLS & FLOW SCRIPTS
        brand_box = QtWidgets.QVBoxLayout()
        brand_box.setContentsMargins(0, 0, 0, 0)
        brand_box.setSpacing(0)

        self.lbl_title = QtWidgets.QLabel("FLOW AI TOOLS")
        self.lbl_title.setObjectName("TitleLabel")

        self.lbl_subtitle = QtWidgets.QLabel("FLOW SCRIPTS")
        self.lbl_subtitle.setObjectName("SubtitleLabel")
        brand_box.addWidget(self.lbl_title)
        brand_box.addWidget(self.lbl_subtitle)
        row1.addLayout(brand_box)
        row1.addStretch()

        # Janela: Ajuda, Configurações, Pin, Recolher e Fechar
        win_btns = QtWidgets.QHBoxLayout()
        win_btns.setContentsMargins(0, 0, 0, 0)
        win_btns.setSpacing(3)

        # Botão de Ajuda (?) - Placeholder para o Manual do Usuário
        self.btn_help = QtWidgets.QPushButton("?")
        self.btn_help.setObjectName("TopHelpBtn")
        self.btn_help.setProperty("class", "TopIconBtn")
        self.btn_help.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_help.setFixedSize(18, 18)
        self.btn_help.clicked.connect(self._on_click_help)
        win_btns.addWidget(self.btn_help)

        self.btn_hub_settings = QtWidgets.QPushButton()
        self.btn_hub_settings.setObjectName("TopThemeBtn")
        self.btn_hub_settings.setIcon(QtGui.QIcon(str(ICONS / "camera_settings.svg")))
        self.btn_hub_settings.setIconSize(QtCore.QSize(12, 12))
        self.btn_hub_settings.setFixedSize(18, 18)
        self.btn_hub_settings.clicked.connect(self._toggle_hub_settings)
        win_btns.addWidget(self.btn_hub_settings)

        self.btn_window_pin = QtWidgets.QPushButton(objectName="TopPinBtn")
        self.btn_window_pin.setProperty("class", "TopIconBtn")
        self.btn_window_pin.setIcon(QtGui.QIcon(str(ICONS / "pin.svg")))
        self.btn_window_pin.setIconSize(QtCore.QSize(11, 11))
        self.btn_window_pin.setFixedSize(18, 18)
        self.btn_window_pin.setCursor(QtCore.Qt.PointingHandCursor)
        pin_menu = QtWidgets.QMenu(self.btn_window_pin)
        pin_menu.setObjectName("TopPinMenu")
        action_group = getattr(QtGui, "QActionGroup", None) or QtWidgets.QActionGroup
        self.pin_actions = action_group(pin_menu)
        self.pin_max_action = pin_menu.addAction("")
        self.pin_all_action = pin_menu.addAction("")
        for action, mode in ((self.pin_max_action, MAX_ONLY), (self.pin_all_action, ALL_WINDOWS)):
            action.setCheckable(True)
            action.setData(mode)
            self.pin_actions.addAction(action)
            action.setChecked(mode == self._window_pin.mode)
        self.pin_actions.triggered.connect(lambda action: self._set_window_pin_mode(action.data()))
        self.btn_window_pin.setMenu(pin_menu)
        win_btns.addWidget(self.btn_window_pin)

        # Botão de Recolher (▲ / ▼)
        self.btn_collapse = QtWidgets.QPushButton("▲")
        self.btn_collapse.setObjectName("TopCollapseBtn")
        self.btn_collapse.setProperty("class", "TopIconBtn")
        self.btn_collapse.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_collapse.setFixedSize(18, 18)
        self.btn_collapse.clicked.connect(self._toggle_collapse)
        win_btns.addWidget(self.btn_collapse)

        # Botão de Fechar Frameless (✕)
        self.btn_close = QtWidgets.QPushButton("✕")
        self.btn_close.setObjectName("TopCloseBtn")
        self.btn_close.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_close.setFixedSize(18, 18)
        self.btn_close.clicked.connect(self.close)
        win_btns.addWidget(self.btn_close)

        row1.addLayout(win_btns)
        h_main_layout.addLayout(row1)

        # LINHA 2: Captura rápida e câmeras
        row2 = QtWidgets.QHBoxLayout()
        row2.setContentsMargins(0, 0, 0, 0)
        row2.setSpacing(4)

        row2.addStretch()
        self.btn_scene_cameras = QtWidgets.QPushButton()
        self.btn_scene_cameras.setCheckable(True)
        self.btn_scene_cameras.setProperty("class", "TopPillBtn")
        self.btn_scene_cameras.setFixedHeight(18)
        self.btn_scene_cameras.setIcon(QtGui.QIcon(str(ICONS / "camera_view.svg")))
        self.btn_scene_cameras.setIconSize(QtCore.QSize(11, 11))
        self.btn_scene_cameras.clicked.connect(self._toggle_scene_cameras)

        # Botão de Captura Rápida Estratégico (1 clique - Acessível mesmo com Hub recolhido)
        self.btn_quick_capture = QtWidgets.QPushButton(self._tr("btn_quick_capture", "Capturar"))
        self.btn_quick_capture.setObjectName("QuickCaptureBtn")
        self.btn_quick_capture.setIcon(load_hub_icon("btn_capture_viewport", size=24))
        self.btn_quick_capture.setIconSize(QtCore.QSize(11, 11))
        self.btn_quick_capture.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_quick_capture.setFixedHeight(18)
        self.btn_quick_capture.setToolTip(self._tr("tip_quick_capture", "Captura rápida da viewport limpa em alta resolução (1 clique)"))
        self.btn_quick_capture.clicked.connect(self._on_clean_capture_clicked)
        row2.addWidget(self.btn_quick_capture)
        row2.addWidget(self.btn_scene_cameras)

        h_main_layout.addLayout(row2)

        main_layout.addWidget(self.header_frame)

        # 2. SCROLLABLE ACCORDION AREA (ESTRITAMENTE VERTICAL)
        self.scroll_area = QtWidgets.QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QtWidgets.QFrame.NoFrame)
        self.scroll_area.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        self.scroll_area.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        
        self.scroll_widget = QtWidgets.QWidget()
        self.scroll_layout = QtWidgets.QVBoxLayout(self.scroll_widget)
        self.scroll_layout.setContentsMargins(4, 4, 4, 4)
        self.scroll_layout.setSpacing(3)

        # ---------------------------------------------------------------------
        # SEÇÃO 01: Câmera & Formato (Camera Aspect Lister Nativo)
        # ---------------------------------------------------------------------
        self.sec_aspect = AccordionSection("sec_aspect", icon_filename="sec_01_aspecto.svg", number_prefix="01")
        self.accordion_sections.append(self.sec_aspect)

        self.lbl_cams_title = QtWidgets.QLabel("Câmeras da Cena:")
        self.lbl_cams_title.setProperty("class", "EyebrowLabel")
        self.sec_aspect.add_widget(self.lbl_cams_title)

        self.cam_list = QtWidgets.QListWidget()
        self.cam_list.setMinimumHeight(55)
        self.cam_list.setMaximumHeight(220)
        self.cam_list.setFixedHeight(65)
        self.cam_list.setSelectionMode(QtWidgets.QAbstractItemView.SingleSelection)
        self.cam_list.itemClicked.connect(self._on_cam_list_clicked)
        self.cam_list.itemActivated.connect(self._on_cam_list_clicked)
        self.cam_list.currentItemChanged.connect(lambda *_: self._sync_camera_settings())
        self.sec_aspect.add_widget(self.cam_list)

        self.btn_ref_cams = QtWidgets.QPushButton(self._tr("btn_ref_cams", "Atualizar Câmeras"))
        self.btn_ref_cams.setIcon(load_hub_icon("btn_refresh_cameras", size=24))
        self.btn_ref_cams.setIconSize(QtCore.QSize(15, 15))
        self.btn_ref_cams.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_ref_cams.setToolTip(self._tr("tip_ref_cams", "Atualizar Câmeras: Lê e recarrega a lista de todas as câmeras da cena ativa"))
        self.btn_ref_cams.clicked.connect(self._refresh_camera_list)
        camera_actions = QtWidgets.QHBoxLayout()
        camera_actions.setSpacing(4)
        self.btn_ref_cams.setObjectName("RefreshCameraCompact")
        camera_actions.addWidget(self.btn_ref_cams, 1)
        self.btn_cam_from_view = QtWidgets.QPushButton(objectName="CameraFromView")
        self.btn_cam_from_view.setIcon(QtGui.QIcon(str(ICONS / "camera_view.svg")))
        self.btn_cam_from_view.setIconSize(QtCore.QSize(13, 13))
        self.btn_cam_from_view.clicked.connect(self._create_camera_from_view)
        camera_actions.addWidget(self.btn_cam_from_view, 1)
        self.sec_aspect.add_layout(camera_actions)
        self.btn_camera_settings = QtWidgets.QPushButton(objectName="CameraSettingsButton")
        self.btn_camera_settings.setIcon(QtGui.QIcon(str(ICONS / "camera_settings.svg")))
        self.btn_camera_settings.setIconSize(QtCore.QSize(13, 13))
        self.btn_camera_settings.setSizePolicy(QtWidgets.QSizePolicy.Ignored, QtWidgets.QSizePolicy.Fixed)
        self.btn_camera_settings.clicked.connect(self._toggle_camera_settings)
        self.sec_aspect.add_widget(self.btn_camera_settings)

        cam_edit_box = QtWidgets.QHBoxLayout()
        cam_edit_box.setSpacing(3)
        self.lbl_cam_name = QtWidgets.QLabel("Nome:")
        self.lbl_cam_name.setFixedWidth(34)
        self.lbl_cam_name.setProperty("class", "EyebrowLabel")
        self.txt_cam_name = QtWidgets.QLineEdit()
        self.txt_cam_name.setPlaceholderText("Selecione ou renomeie...")
        self.txt_cam_name.textChanged.connect(self._on_cam_name_edited)
        cam_edit_box.addWidget(self.lbl_cam_name)
        cam_edit_box.addWidget(self.txt_cam_name)
        self.sec_aspect.add_layout(cam_edit_box)

        # Spinners empilhados
        spin_row1 = QtWidgets.QHBoxLayout()
        spin_row1.setSpacing(3)
        self.lbl_w = QtWidgets.QLabel("W:")
        self.lbl_w.setFixedWidth(16)
        self.lbl_w.setProperty("class", "EyebrowLabel")
        self.spn_width = ScrubSpinBox(4, default=1920)
        self.spn_width.setRange(128, 16384)
        self.spn_width.setSingleStep(10)
        self.spn_width.setValue(1920)
        self.spn_width.valueChanged.connect(self._on_width_changed)

        self.lbl_h = QtWidgets.QLabel("H:")
        self.lbl_h.setFixedWidth(16)
        self.lbl_h.setProperty("class", "EyebrowLabel")
        self.spn_height = ScrubSpinBox(4, default=1080)
        self.spn_height.setRange(128, 16384)
        self.spn_height.setSingleStep(10)
        self.spn_height.setValue(1080)
        self.spn_height.valueChanged.connect(self._on_height_changed)

        self.btn_lock = QtWidgets.QPushButton()
        self.btn_lock.setObjectName("LockBtn")
        self.btn_lock.setCheckable(True)
        self.btn_lock.setChecked(True)
        self.btn_lock.setIcon(load_hub_icon("btn_lock_aspect", size=24, checkable=True))
        self.btn_lock.setIconSize(QtCore.QSize(13, 13))
        self.btn_lock.setFixedSize(24, 21)
        self.btn_lock.setCursor(QtCore.Qt.PointingHandCursor)

        spin_row1.addWidget(self.lbl_w)
        spin_row1.addWidget(self.spn_width)
        spin_row1.addWidget(self.lbl_h)
        spin_row1.addWidget(self.spn_height)
        spin_row1.addWidget(self.btn_lock)
        self.sec_aspect.add_layout(spin_row1)

        spin_row2 = QtWidgets.QHBoxLayout()
        spin_row2.setSpacing(6)
        self.lbl_asp = QtWidgets.QLabel("Aspect:")
        self.lbl_asp.setFixedWidth(50)
        self.lbl_asp.setProperty("class", "EyebrowLabel")
        self.spn_aspect = ScrubDoubleSpinBox(0.005, default=1.778)
        self.spn_aspect.setRange(0.1, 10.0)
        self.spn_aspect.setDecimals(3)
        self.spn_aspect.setSingleStep(0.01)
        self.spn_aspect.setValue(1.778)
        self.spn_aspect.setFixedWidth(80)
        self.spn_aspect.valueChanged.connect(self._on_aspect_changed)
        spin_row2.addWidget(self.lbl_asp)
        spin_row2.addWidget(self.spn_aspect)
        spin_row2.addStretch()
        self.sec_aspect.add_layout(spin_row2)

        self.btn_apply_to_cam = QtWidgets.QPushButton("Aplicar (@aspect)")
        self.btn_apply_to_cam.setObjectName("AccentGhostBtn")
        self.btn_apply_to_cam.setIcon(load_hub_icon("btn_apply_aspect", size=24))
        self.btn_apply_to_cam.setIconSize(QtCore.QSize(15, 15))
        self.btn_apply_to_cam.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_apply_to_cam.setToolTip(self._tr("tip_apply_cam", "Aplicar Proporção: Sincroniza a proporção (@aspect) e resolução com a câmera selecionada e o Render Setup"))
        self.btn_apply_to_cam.clicked.connect(self._on_apply_active_cam_clicked)
        self.sec_aspect.add_widget(self.btn_apply_to_cam)

        # Presets Unificados em Grid de 4 colunas (do mais horizontal ao mais vertical)
        self.lbl_presets = QtWidgets.QLabel("Proporções (@aspect):")
        self.lbl_presets.setProperty("class", "EyebrowLabel")
        self.sec_aspect.add_widget(self.lbl_presets)

        grid_asp = QtWidgets.QGridLayout()
        grid_asp.setSpacing(2)
        all_presets = [
            ("21:9", 2.333, "21:9 (2.333) — Ultra-Wide"),
            ("2:1",  2.000, "2:1 (2.000) — Univisium"),
            ("16:9", 1.778, "16:9 (1.778) — Widescreen"),
            ("3:2",  1.500, "3:2 (1.500) — 35mm"),
            ("4:3",  1.333, "4:3 (1.333) — Padrão"),
            ("5:4",  1.250, "5:4 (1.250) — Médio"),
            ("1:1",  1.000, "1:1 (1.000) — Quadrado"),
            ("4:5",  0.800, "4:5 (0.800) — Vertical Feed"),
            ("3:4",  0.750, "3:4 (0.750) — Retrato"),
            ("2:3",  0.667, "2:3 (0.667) — 35mm Vertical"),
            ("9:16", 0.562, "9:16 (0.562) — Stories / Reels"),
        ]
        for idx, (label, asp, tooltip) in enumerate(all_presets):
            btn = QtWidgets.QPushButton(label)
            btn.setObjectName("AspectPresetBtn")
            btn.setProperty("class", "AspectPresetBtn")
            btn.setCursor(QtCore.Qt.PointingHandCursor)
            btn.setToolTip(tooltip)
            btn.clicked.connect(lambda *args, a=asp: self._on_aspect_preset_clicked(a))
            grid_asp.addWidget(btn, idx // 4, idx % 4)
            self.preset_buttons[round(asp, 3)] = btn
        self.sec_aspect.add_layout(grid_asp)

        self.lbl_msg = QtWidgets.QLabel("Pronto")
        self.lbl_msg.setObjectName("TipLabel")
        self.sec_aspect.add_widget(self.lbl_msg)

        self.scroll_layout.addWidget(self.sec_aspect)

        # ---------------------------------------------------------------------
        # SEÇÃO 02: Guias de Composição (2 Colunas Compactas)
        # ---------------------------------------------------------------------
        self.sec_compguides = AccordionSection("sec_compguides", icon_filename="sec_04_composicao.svg", number_prefix="02")
        self.accordion_sections.append(self.sec_compguides)

        cg_layout = QtWidgets.QVBoxLayout()
        cg_layout.setSpacing(4)

        # Grade de 2 Colunas para as 8 guias (Botões Toggle Modernos)
        guides_grid = QtWidgets.QGridLayout()
        guides_grid.setContentsMargins(0, 0, 0, 0)
        guides_grid.setSpacing(3)

        col1_guides = [
            ("thirds",     "Rule of Thirds",   "#FFFF00"),
            ("diagonals",  "Diagonals",        "#FF0000"),
            ("golden",     "Golden Ratio",     "#FFA500"),
            ("triangle",   "Golden Triangle",  "#00FFFF"),
        ]
        col2_guides = [
            ("spiral",     "Golden Spiral",    "#FFFFFF"),
            ("cross",      "Center Cross",     "#0066FF"),
            ("diagthirds", "Diag. Thirds",     "#FF00FF"),
            ("custom",     "Custom Grid",      "#00FF00"),
        ]

        # Coluna 1 (Esquerda)
        for row, (g_id, g_label, g_color) in enumerate(col1_guides):
            self.guide_colors[g_id] = QtGui.QColor(g_color)
            item_box = QtWidgets.QHBoxLayout()
            item_box.setContentsMargins(0, 0, 0, 0)
            item_box.setSpacing(3)

            swatch_btn = QtWidgets.QPushButton()
            swatch_btn.setObjectName("ColorSwatchBtn")
            swatch_btn.setFixedSize(12, 12)
            swatch_btn.setStyleSheet(f"background-color: {g_color}; border-radius: 6px; border: 1.5px solid rgba(255,255,255,0.4);")
            swatch_btn.setCursor(QtCore.Qt.PointingHandCursor)
            swatch_btn.setToolTip(f"Alterar cor de {g_label}")
            swatch_btn.clicked.connect(lambda *_, gid=g_id, sb=swatch_btn: self._on_pick_guide_color(gid, sb))
            self.guide_swatches[g_id] = swatch_btn

            btn = QtWidgets.QPushButton(g_label)
            btn.setObjectName("GuideToggleBtn")
            btn.setProperty("class", "GuideToggleBtn")
            btn.setCheckable(True)
            btn.setCursor(QtCore.Qt.PointingHandCursor)
            btn.setIcon(load_hub_icon(f"guide_{g_id}", size=24, checkable=True))
            btn.setIconSize(QtCore.QSize(20, 20))
            btn.setFixedHeight(28)
            btn.setToolTip(f"Ativar / Desativar {g_label}")
            btn.toggled.connect(lambda chk_val, gid=g_id: self._on_guide_btn_toggled(gid, chk_val))
            self.comp_buttons[g_id] = btn

            item_box.addWidget(swatch_btn)
            item_box.addWidget(btn)
            guides_grid.addLayout(item_box, row, 0)

        # Coluna 2 (Direita)
        for row, (g_id, g_label, g_color) in enumerate(col2_guides):
            self.guide_colors[g_id] = QtGui.QColor(g_color)
            item_box = QtWidgets.QHBoxLayout()
            item_box.setContentsMargins(0, 0, 0, 0)
            item_box.setSpacing(3)

            swatch_btn = QtWidgets.QPushButton()
            swatch_btn.setObjectName("ColorSwatchBtn")
            swatch_btn.setFixedSize(12, 12)
            swatch_btn.setStyleSheet(f"background-color: {g_color}; border-radius: 6px; border: 1.5px solid rgba(255,255,255,0.4);")
            swatch_btn.setCursor(QtCore.Qt.PointingHandCursor)
            swatch_btn.setToolTip(f"Alterar cor de {g_label}")
            swatch_btn.clicked.connect(lambda *_, gid=g_id, sb=swatch_btn: self._on_pick_guide_color(gid, sb))
            self.guide_swatches[g_id] = swatch_btn

            btn = QtWidgets.QPushButton(g_label)
            btn.setObjectName("GuideToggleBtn")
            btn.setProperty("class", "GuideToggleBtn")
            btn.setCheckable(True)
            btn.setCursor(QtCore.Qt.PointingHandCursor)
            btn.setIcon(load_hub_icon(f"guide_{g_id}", size=24, checkable=True))
            btn.setIconSize(QtCore.QSize(20, 20))
            btn.setFixedHeight(28)
            btn.setToolTip(f"Ativar / Desativar {g_label}")
            btn.toggled.connect(lambda chk_val, gid=g_id: self._on_guide_btn_toggled(gid, chk_val))
            self.comp_buttons[g_id] = btn

            item_box.addWidget(swatch_btn)
            item_box.addWidget(btn)

            if g_id == "spiral":
                self.btn_rotate_spiral = QtWidgets.QPushButton()
                self.btn_rotate_spiral.setObjectName("AspectPresetBtn")
                self.btn_rotate_spiral.setIcon(load_hub_icon("btn_rotate_spiral", size=24))
                self.btn_rotate_spiral.setIconSize(QtCore.QSize(14, 14))
                self.btn_rotate_spiral.setFixedSize(22, 22)
                self.btn_rotate_spiral.setToolTip("Girar Orientação da Espiral")
                self.btn_rotate_spiral.clicked.connect(self._on_rotate_spiral_clicked)
                item_box.addWidget(self.btn_rotate_spiral)

            guides_grid.addLayout(item_box, row, 1)

        cg_layout.addLayout(guides_grid)

        # Parâmetros do Custom Grid posicionados logo abaixo do botão de Custom Grid
        custom_params_box = QtWidgets.QHBoxLayout()
        custom_params_box.setContentsMargins(0, 2, 0, 2)
        custom_params_box.setSpacing(4)
        custom_params_box.addStretch()

        self.lbl_cg_custom = QtWidgets.QLabel("Custom Grid:")
        self.lbl_cg_custom.setProperty("class", "EyebrowLabel")
        custom_params_box.addWidget(self.lbl_cg_custom)

        self.lbl_cg_x = QtWidgets.QLabel("X:")
        self.lbl_cg_x.setProperty("class", "EyebrowLabel")
        self.spn_cg_x = ScrubSpinBox(0.25, default=4)
        self.spn_cg_x.setRange(1, 32)
        self.spn_cg_x.setValue(4)
        self.spn_cg_x.setFixedWidth(36)
        self.spn_cg_x.valueChanged.connect(self._on_comp_custom_divs_changed)

        self.lbl_cg_y = QtWidgets.QLabel("Y:")
        self.lbl_cg_y.setProperty("class", "EyebrowLabel")
        self.spn_cg_y = ScrubSpinBox(0.25, default=4)
        self.spn_cg_y.setRange(1, 32)
        self.spn_cg_y.setValue(4)
        self.spn_cg_y.setFixedWidth(36)
        self.spn_cg_y.valueChanged.connect(self._on_comp_custom_divs_changed)

        custom_params_box.addWidget(self.lbl_cg_x)
        custom_params_box.addWidget(self.spn_cg_x)
        custom_params_box.addWidget(self.lbl_cg_y)
        custom_params_box.addWidget(self.spn_cg_y)
        cg_layout.addLayout(custom_params_box)

        # Controles de Suporte: 2 linhas harmoniosas (v1.18.2)
        # Linha 1: Safe Frame & Travar Viewport com Seletor Dedicado (Auto / VP 1 / VP 2...)
        row_misc1 = QtWidgets.QHBoxLayout()
        row_misc1.setSpacing(4)
        self.btn_safe_frame = QtWidgets.QPushButton("Safe Frame")
        self.btn_safe_frame.setIcon(load_hub_icon("btn_safe_frame", size=24))
        self.btn_safe_frame.setIconSize(QtCore.QSize(15, 15))
        self.btn_safe_frame.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_safe_frame.setToolTip(self._tr("tip_safe_frame", "Ativar / Desativar Safe Frame (Shift+F) na Viewport ativa"))
        self.btn_safe_frame.clicked.connect(self._on_toggle_safe_frame_clicked)

        self.btn_lock_viewport = QtWidgets.QPushButton(self._tr("cg_locked_viewport", "Travado"))
        self.btn_lock_viewport.setObjectName("LockViewportBtn")
        self.btn_lock_viewport.setCheckable(True)
        self.btn_lock_viewport.setChecked(True)
        self.btn_lock_viewport.setIcon(load_hub_icon("btn_lock_viewport", size=24, checkable=True))
        self.btn_lock_viewport.setIconSize(QtCore.QSize(14, 14))
        self.btn_lock_viewport.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_lock_viewport.setToolTip(self._tr("cg_lock_viewport_tip", "Travar guias na Viewport escolhida (permanecem sempre ativas nela e desativadas nas demais)"))
        self.btn_lock_viewport.toggled.connect(self._on_toggle_lock_viewport)

        self.cmb_lock_viewport = QtWidgets.QComboBox()
        self.cmb_lock_viewport.setFixedWidth(78)
        self.cmb_lock_viewport.addItem("Auto", 0)
        self.cmb_lock_viewport.addItem("VP 1", 1)
        self.cmb_lock_viewport.addItem("VP 2", 2)
        self.cmb_lock_viewport.addItem("VP 3", 3)
        self.cmb_lock_viewport.addItem("VP 4", 4)
        self.cmb_lock_viewport.setCurrentIndex(1)  # Default: VP 1!
        self.cmb_lock_viewport.setToolTip(self._tr("cg_cmb_lock_tip", "Escolha qual viewport manter travada com as guias (Auto = Câmera/Render)"))
        self.cmb_lock_viewport.currentIndexChanged.connect(self._on_lock_viewport_index_changed)

        row_misc1.addWidget(self.btn_safe_frame)
        row_misc1.addWidget(self.btn_lock_viewport)
        row_misc1.addWidget(self.cmb_lock_viewport)
        cg_layout.addLayout(row_misc1)

        # Linha 2: Ocultar/Desocultar Selecionadas & Limpar Tudo
        row_misc2 = QtWidgets.QHBoxLayout()
        row_misc2.setSpacing(4)
        self.btn_hide_guides = QtWidgets.QPushButton(self._tr("cg_hide_guides", "Ocultar"))
        self.btn_hide_guides.setIcon(load_hub_icon("btn_hide_guides", size=24))
        self.btn_hide_guides.setIconSize(QtCore.QSize(15, 15))
        self.btn_hide_guides.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_hide_guides.setToolTip(self._tr("cg_hide_guides_tip", "Ocultar / Desocultar guias selecionadas na viewport sem perder a seleção"))
        self.btn_hide_guides.clicked.connect(self._on_toggle_hide_guides)

        self.btn_clear_guides = QtWidgets.QPushButton("Limpar")
        self.btn_clear_guides.setObjectName("DangerBtn")
        self.btn_clear_guides.setIcon(load_hub_icon("btn_clear_cross", size=24))
        self.btn_clear_guides.setIconSize(QtCore.QSize(13, 13))
        self.btn_clear_guides.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_clear_guides.setToolTip(self._tr("tip_clear_guides", "Limpar Guias: Desativa todas as guias de composição e limpa os overlays da viewport"))
        self.btn_clear_guides.clicked.connect(self._on_clear_all_guides_clicked)

        row_misc2.addWidget(self.btn_hide_guides)
        row_misc2.addWidget(self.btn_clear_guides)
        cg_layout.addLayout(row_misc2)

        self.sec_compguides.add_layout(cg_layout)
        self.scroll_layout.addWidget(self.sec_compguides)

        # ---------------------------------------------------------------------
        # SEÇÃO 03: Background
        # ---------------------------------------------------------------------
        self.sec_background = AccordionSection("sec_background", icon_filename="sec_03_backdrop.svg", number_prefix="03")
        self.accordion_sections.append(self.sec_background)

        background_layout = QtWidgets.QVBoxLayout()
        mode_bar = QtWidgets.QFrame()
        mode_bar.setObjectName("SubTabContainer")
        mode_layout = QtWidgets.QHBoxLayout(mode_bar)
        mode_layout.setContentsMargins(3, 3, 3, 3)
        mode_layout.setSpacing(3)
        self.bg_modes = QtWidgets.QButtonGroup(self)
        self.bg_pages = QtWidgets.QStackedWidget()
        self._panorama_coverage = 360
        self._panorama_inputs = {}
        for index, label in enumerate(("2D", "360°", "180°")):
            button = QtWidgets.QPushButton(label)
            button.setObjectName("SubTabPillBtn")
            button.setCheckable(True)
            button.setChecked(index == 0)
            self.bg_modes.addButton(button, index)
            mode_layout.addWidget(button)
        self.bg_modes.buttonClicked.connect(self._on_background_mode_clicked)
        background_layout.addWidget(mode_bar)
        background_layout.addWidget(self.bg_pages)

        bg_2d = QtWidgets.QWidget()
        bg_layout = QtWidgets.QVBoxLayout(bg_2d)
        bg_layout.setContentsMargins(0, 0, 0, 0)
        self.bg_pages.addWidget(bg_2d)
        bg_layout.setSpacing(3)

        self.lbl_bg_title = QtWidgets.QLabel("Imagem de Fundo (Backdrop):")
        self.lbl_bg_title.setProperty("class", "EyebrowLabel")
        bg_layout.addWidget(self.lbl_bg_title)

        # Linha compacta: Caminho + Botão Browse ao lado
        bg_path_row = QtWidgets.QHBoxLayout()
        bg_path_row.setSpacing(3)
        self.txt_bg_path = QtWidgets.QLineEdit()
        self.txt_bg_path.setPlaceholderText("Selecione uma imagem...")
        self.txt_bg_path.setText("")
        self.txt_bg_path.textChanged.connect(self._on_bg_path_changed)

        self.btn_browse_bg = QtWidgets.QPushButton()
        self.btn_browse_bg.setIcon(load_hub_icon("btn_folder_browse", size=24))
        self.btn_browse_bg.setIconSize(QtCore.QSize(15, 15))
        self.btn_browse_bg.setFixedSize(28, 21)
        self.btn_browse_bg.setToolTip("Escolher arquivo de imagem...")
        self.btn_browse_bg.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_browse_bg.clicked.connect(self._on_browse_background_image)

        bg_path_row.addWidget(self.txt_bg_path)
        bg_path_row.addWidget(self.btn_browse_bg)
        bg_layout.addLayout(bg_path_row)

        # Quadro Drag-and-Drop para arrastar imagem direto
        self.drop_zone_bg = ImageDropZone()
        self.drop_zone_bg.imageDropped.connect(self._on_bg_image_dropped)
        self.drop_zone_bg.clicked.connect(self._on_browse_background_image)
        bg_layout.addWidget(self.drop_zone_bg)

        self.lbl_bg_info = QtWidgets.QLabel("Nenhuma imagem selecionada.")
        self.lbl_bg_info.setStyleSheet("color: #888888; font-size: 9.5px;")
        self.lbl_bg_info.setWordWrap(True)
        bg_layout.addWidget(self.lbl_bg_info)
        self.txt_bg_path.setText(max_bridge.get_background_plane_image_path())

        plane_settings = QtWidgets.QFormLayout()
        self._bg_plane_labels = {}
        self._bg_plane_controls = {}
        plane_controls = (
            ("distance", 0.5, 10.0, 50000.0, " cm", 1000.0),
            ("size", 0.1, 1.0, 1000.0, " %", 100.0),
            ("offset_x", 0.25, -100000.0, 100000.0, " cm", 0.0),
            ("offset_y", 0.25, -100000.0, 100000.0, " cm", 0.0),
        )
        for spec, value in zip(plane_controls, max_bridge.get_background_plane_settings()):
            key, sensitivity, minimum, maximum, suffix, default = spec
            label = QtWidgets.QLabel()
            label.setProperty("class", "EyebrowLabel")
            control = ScrubDoubleSpinBox(sensitivity, default=default)
            control.setRange(minimum, maximum)
            control.setSuffix(suffix)
            control.setValue(value)
            self._bg_plane_labels[key] = label
            self._bg_plane_controls[key] = control
            plane_settings.addRow(label, control)
        for control in self._bg_plane_controls.values():
            control.valueChanged.connect(self._on_background_plane_changed)
        bg_layout.addLayout(plane_settings)
        self.chk_bg_flip_horizontal = QtWidgets.QCheckBox()
        self.chk_bg_flip_horizontal.setChecked(max_bridge.get_background_horizontal_flip())
        self.chk_bg_flip_horizontal.toggled.connect(self._on_background_flip_changed)
        bg_layout.addWidget(self.chk_bg_flip_horizontal)

        self.btn_create_bg = QtWidgets.QPushButton("Criar / Atualizar Background")
        self.btn_create_bg.setObjectName("PrimaryBtn")
        self.btn_create_bg.setIcon(load_hub_icon("btn_create_backdrop", size=24))
        self.btn_create_bg.setIconSize(QtCore.QSize(16, 16))
        self.btn_create_bg.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_create_bg.setToolTip(self._tr("tip_create_bg", "Criar / Atualizar Background: Gera ou atualiza o plano 2D com a imagem de fundo na cena"))
        self.btn_create_bg.clicked.connect(self._on_create_background_clicked)
        bg_layout.addWidget(self.btn_create_bg)

        self.btn_align_cam = QtWidgets.QPushButton("Alinhar à Câmera")
        self.btn_align_cam.setObjectName("AccentGhostBtn")
        self.btn_align_cam.setIcon(load_hub_icon("btn_align_camera", size=24))
        self.btn_align_cam.setIconSize(QtCore.QSize(15, 15))
        self.btn_align_cam.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_align_cam.setToolTip(self._tr("tip_align_cam", "Alinhar à Câmera: Posiciona e orienta perfeitamente o Backdrop 2D de frente para a câmera ativa"))
        self.btn_align_cam.clicked.connect(self._on_align_bg_to_camera_clicked)
        bg_layout.addWidget(self.btn_align_cam)

        self.btn_delete_bg = QtWidgets.QPushButton("Remover Background")
        self.btn_delete_bg.setObjectName("DangerBtn")
        self.btn_delete_bg.setIcon(load_hub_icon("btn_delete_trash", size=24))
        self.btn_delete_bg.setIconSize(QtCore.QSize(14, 14))
        self.btn_delete_bg.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_delete_bg.setToolTip(self._tr("tip_delete_bg", "Remover Background: Exclui o plano do Backdrop 2D e seus materiais da cena"))
        self.btn_delete_bg.clicked.connect(self._on_delete_bg_clicked)
        bg_layout.addWidget(self.btn_delete_bg)

        bg_3d = QtWidgets.QWidget()
        panorama_layout = QtWidgets.QVBoxLayout(bg_3d)
        panorama_layout.setContentsMargins(0, 0, 0, 0)
        panorama_layout.setSpacing(3)
        self.lbl_panorama = QtWidgets.QLabel()
        self.lbl_panorama.setProperty("class", "EyebrowLabel")
        panorama_layout.addWidget(self.lbl_panorama)

        path_row = QtWidgets.QHBoxLayout()
        self.txt_panorama_path = QtWidgets.QLineEdit()
        path_row.addWidget(self.txt_panorama_path)
        browse_panorama = QtWidgets.QPushButton()
        browse_panorama.setIcon(load_hub_icon("btn_folder_browse", size=24))
        browse_panorama.setFixedSize(28, 21)
        browse_panorama.clicked.connect(self._on_browse_panorama)
        path_row.addWidget(browse_panorama)
        panorama_layout.addLayout(path_row)

        self.drop_zone_panorama = ImageDropZone()
        self.drop_zone_panorama.imageDropped.connect(self._on_panorama_image_dropped)
        self.drop_zone_panorama.clicked.connect(self._on_browse_panorama)
        self.txt_panorama_path.textChanged.connect(self.drop_zone_panorama.set_file_info)
        self.txt_panorama_path.setText(max_bridge.get_background_panorama_image_path())
        panorama_layout.addWidget(self.drop_zone_panorama)

        settings = QtWidgets.QFormLayout()
        self.lbl_panorama_radius = QtWidgets.QLabel()
        radius, height = max_bridge.get_background_panorama_dimensions()
        self.spn_panorama_radius = ScrubDoubleSpinBox(
            lambda: max(0.05, self.spn_panorama_radius.value() * 0.0005), default=10000.0
        )
        self.spn_panorama_radius.setRange(10, 1000000)
        self.spn_panorama_radius.setValue(radius)
        self.spn_panorama_radius.setSingleStep(1)
        self.spn_panorama_radius.setSuffix(" cm")
        self.spn_panorama_radius.valueChanged.connect(self._on_panorama_radius_changed)
        settings.addRow(self.lbl_panorama_radius, self.spn_panorama_radius)
        self.lbl_panorama_height = QtWidgets.QLabel()
        self.spn_panorama_height = ScrubDoubleSpinBox(
            lambda: max(0.01, self.spn_panorama_radius.value() * 0.0001), default=0.0
        )
        self.spn_panorama_height.setRange(-1000000, 1000000)
        self.spn_panorama_height.setSuffix(" cm")
        self.spn_panorama_height.setValue(height)
        self.spn_panorama_height.valueChanged.connect(self._on_panorama_height_changed)
        settings.addRow(self.lbl_panorama_height, self.spn_panorama_height)
        self.lbl_panorama_heading = QtWidgets.QLabel()
        self.spn_panorama_heading = ScrubDoubleSpinBox(0.1, default=0.0)
        self.spn_panorama_heading.setRange(-360, 360)
        self.spn_panorama_heading.setSuffix("°")
        heading = max_bridge.get_background_panorama_heading()
        if heading is not None:
            self.spn_panorama_heading.setValue(heading)
        self.spn_panorama_heading.valueChanged.connect(self._on_panorama_heading_changed)
        settings.addRow(self.lbl_panorama_heading, self.spn_panorama_heading)
        panorama_layout.addLayout(settings)
        self.chk_panorama_flip_horizontal = QtWidgets.QCheckBox()
        self.chk_panorama_flip_horizontal.setChecked(max_bridge.get_background_horizontal_flip(panorama=True))
        self.chk_panorama_flip_horizontal.toggled.connect(self._on_panorama_flip_changed)
        panorama_layout.addWidget(self.chk_panorama_flip_horizontal)

        self.btn_panorama_apply = QtWidgets.QPushButton()
        self.btn_panorama_apply.setObjectName("PrimaryBtn")
        self.btn_panorama_apply.clicked.connect(self._on_apply_panorama)
        panorama_layout.addWidget(self.btn_panorama_apply)
        self.btn_panorama_remove = QtWidgets.QPushButton()
        self.btn_panorama_remove.setObjectName("DangerBtn")
        self.btn_panorama_remove.clicked.connect(self._on_remove_panorama)
        panorama_layout.addWidget(self.btn_panorama_remove)
        panorama_layout.addStretch()
        self.bg_pages.addWidget(bg_3d)

        self.sec_background.add_layout(background_layout)
        self.scroll_layout.addWidget(self.sec_background)

        # ---------------------------------------------------------------------
        # SEÇÃO 04: Viewport Shader (Floor Flow, Multi-Sub & Viewport Shader)
        # ---------------------------------------------------------------------
        self.sec_materials = AccordionSection("sec_materials", icon_filename="sec_05_materiais.svg", number_prefix="04")
        self.accordion_sections.append(self.sec_materials)

        mat_layout = QtWidgets.QVBoxLayout()
        mat_layout.setSpacing(4)

        # Barra de Sub-Abas: [ Piso 3D ] [ Multi-Sub ] [ Shader VP ] (Proposta A)
        subtab_container = QtWidgets.QFrame()
        subtab_container.setObjectName("SubTabContainer")
        subtab_layout = QtWidgets.QHBoxLayout(subtab_container)
        subtab_layout.setContentsMargins(1, 1, 1, 1)
        subtab_layout.setSpacing(2)

        self.btn_subtab_floor = QtWidgets.QPushButton(self._tr("tab_floor_3d", "Piso 3D"))
        self.btn_subtab_floor.setObjectName("SubTabPillBtn")
        self.btn_subtab_floor.setCheckable(True)
        self.btn_subtab_floor.setChecked(True)
        self.btn_subtab_floor.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_subtab_floor.setToolTip(self._tr("tip_subtab_floor", "Piso 3D: Geração paramétrica de tábuas e pisos contínuos via FloorGenerator"))

        self.btn_subtab_multisub = QtWidgets.QPushButton(self._tr("tab_multisub", "Multi-Sub"))
        self.btn_subtab_multisub.setObjectName("SubTabPillBtn")
        self.btn_subtab_multisub.setCheckable(True)
        self.btn_subtab_multisub.setChecked(False)
        self.btn_subtab_multisub.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_subtab_multisub.setToolTip(self._tr("tip_subtab_multisub", "Multi-Sub: Distribuição aleatória de texturas em elementos via Corona Multi-Sub"))

        self.btn_subtab_viewport = QtWidgets.QPushButton(self._tr("tab_shader_vp", "Shader VP"))
        self.btn_subtab_viewport.setObjectName("SubTabPillBtn")
        self.btn_subtab_viewport.setCheckable(True)
        self.btn_subtab_viewport.setChecked(False)
        self.btn_subtab_viewport.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_subtab_viewport.setToolTip(self._tr("tip_subtab_viewport", "Shader VP: Conversão leve de materiais Corona complexos para exibição nítida na viewport"))

        self.subtab_group = QtWidgets.QButtonGroup(self)
        self.subtab_group.setExclusive(True)
        self.subtab_group.addButton(self.btn_subtab_floor, 0)
        self.subtab_group.addButton(self.btn_subtab_multisub, 1)
        self.subtab_group.addButton(self.btn_subtab_viewport, 2)
        self.subtab_group.buttonClicked[int].connect(self._on_subtab_clicked)

        subtab_layout.addWidget(self.btn_subtab_floor)
        subtab_layout.addWidget(self.btn_subtab_multisub)
        subtab_layout.addWidget(self.btn_subtab_viewport)
        mat_layout.addWidget(subtab_container)

        self.stack_materials = QtWidgets.QStackedWidget()
        mat_layout.addWidget(self.stack_materials)

        # -------------------------------------------------------------
        # SUB-ABA 1: PISO 3D (FLOOR GENERATOR GEOMETRIA)
        # -------------------------------------------------------------
        self.page_floor = QtWidgets.QWidget()
        page_floor_layout = QtWidgets.QVBoxLayout(self.page_floor)
        page_floor_layout.setContentsMargins(0, 2, 0, 0)
        page_floor_layout.setSpacing(4)

        # Botão Destaque 1-Clique: PICK FACE & GERAR
        self.btn_pick_face_floor = QtWidgets.QPushButton(self._tr("btn_pick_face_floor", "PICK FACE && GERAR"))
        self.btn_pick_face_floor.setObjectName("PrimaryBtn")
        self.btn_pick_face_floor.setIcon(load_hub_icon("btn_pick_face", size=24, state_accent=False))
        self.btn_pick_face_floor.setIconSize(QtCore.QSize(15, 15))
        self.btn_pick_face_floor.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_pick_face_floor.setToolTip(self._tr("tip_pick_face_floor", "Clique em qualquer face na viewport (parede, forro ou piso). O HUB agrupa automaticamente faces contíguas por ângulo (By Angle 45°), faz o detach como cópia e gera o piso/revestimento na hora!"))
        self.btn_pick_face_floor.clicked.connect(self._on_pick_face_floor_clicked)
        page_floor_layout.addWidget(self.btn_pick_face_floor)

        # Cabeçalho do Padrão
        pat_header = QtWidgets.QHBoxLayout()
        self.lbl_pat_select = QtWidgets.QLabel(self._tr("lbl_pat_select", "Selecione o Padrão do Piso:"))
        self.lbl_pat_select.setStyleSheet("color: #888888; font-size: 8.5px; font-weight: 600; text-transform: uppercase;")
        pat_header.addWidget(self.lbl_pat_select)
        page_floor_layout.addLayout(pat_header)

        # Grid 3x2 de Padrões com Desenho Vetorial Técnico (QToolButton)
        grid_patterns = QtWidgets.QGridLayout()
        grid_patterns.setContentsMargins(0, 0, 0, 0)
        grid_patterns.setSpacing(2)

        self.btn_pat_regua = QtWidgets.QToolButton()
        self.btn_pat_quadrado = QtWidgets.QToolButton()
        self.btn_pat_herringbone = QtWidgets.QToolButton()
        self.btn_pat_chevron = QtWidgets.QToolButton()
        self.btn_pat_basket = QtWidgets.QToolButton()
        self.btn_pat_hexagon = QtWidgets.QToolButton()

        pattern_items = [
            (self.btn_pat_regua, "regua", self._tr("pat_regua", "Régua"), "fp_regua", 0, 0, "tip_pat_regua", "Padrão Régua: Tábuas corridas clássicas com offset desencontrado para pisos e decks"),
            (self.btn_pat_quadrado, "quadrado", self._tr("pat_quadrado", "Quadrado"), "fp_quadrado", 0, 1, "tip_pat_quadrado", "Padrão Quadrado: Grelha alinhada ou desencontrada para porcelanatos e azulejos"),
            (self.btn_pat_herringbone, "herringbone", self._tr("pat_herringbone", "Espinha"), "fp_herringbone", 0, 2, "tip_pat_herringbone", "Padrão Espinha de Peixe (Herringbone): Peças a 90° entre si em padrão zigue-zague contínuo"),
            (self.btn_pat_chevron, "chevron", self._tr("pat_chevron", "Chevron"), "fp_chevron", 1, 0, "tip_pat_chevron", "Padrão Chevron: Peças cortadas a 45° alinhadas em linha contínua de ponta a ponta"),
            (self.btn_pat_basket, "basket", self._tr("pat_basket", "Trançado"), "fp_basket", 1, 1, "tip_pat_basket", "Padrão Trançado (Basket Weave): Conjuntos alternados verticais e horizontais"),
            (self.btn_pat_hexagon, "hexagon", self._tr("pat_hexagon", "Hexágono"), "fp_hexagon", 1, 2, "tip_pat_hexagon", "Padrão Hexagonal: Ladrilhos hexagonais colmeia para pisos e revestimentos"),
        ]

        self.pattern_btn_group = QtWidgets.QButtonGroup(self)
        self.pattern_btn_group.setExclusive(True)

        for btn, key, label, icon_name, r, c, tip_key, tip_def in pattern_items:
            btn.setObjectName("PatternCardBtn")
            btn.setToolButtonStyle(QtCore.Qt.ToolButtonTextUnderIcon)
            btn.setText(label)
            btn.setIcon(load_hub_icon(icon_name, size=32, checkable=True))
            btn.setIconSize(QtCore.QSize(28, 18))
            btn.setCheckable(True)
            btn.setCursor(QtCore.Qt.PointingHandCursor)
            btn.setToolTip(self._tr(tip_key, tip_def))
            btn.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Fixed)
            self.pattern_btn_group.addButton(btn)
            btn.clicked.connect(lambda checked=False, k=key: self._select_floor_pattern(k))
            grid_patterns.addWidget(btn, r, c)

        self.btn_pat_regua.setChecked(True)
        self.current_floor_pattern_key = "regua"
        page_floor_layout.addLayout(grid_patterns)

        # Spinners de Dimensões em Grid (2 colunas)
        grid_params = QtWidgets.QGridLayout()
        grid_params.setSpacing(3)

        self.lbl_floor_len = QtWidgets.QLabel("Comp. (cm):")
        self.lbl_floor_len.setStyleSheet("color: #aaaaaa; font-size: 9.5px;")
        self.spn_floor_len = ScrubDoubleSpinBox(1, default=120.0)
        self.spn_floor_len.setRange(max_bridge.MIN_FLOOR_DIMENSION_CM, 10000.0)
        self.spn_floor_len.setValue(120.0)
        self.spn_floor_len.setSingleStep(5.0)
        self.spn_floor_len.valueChanged.connect(self._on_floor_param_changed)

        self.lbl_floor_wid = QtWidgets.QLabel("Larg. (cm):")
        self.lbl_floor_wid.setStyleSheet("color: #aaaaaa; font-size: 9.5px;")
        self.spn_floor_wid = ScrubDoubleSpinBox(1, default=20.0)
        self.spn_floor_wid.setRange(max_bridge.MIN_FLOOR_DIMENSION_CM, 10000.0)
        self.spn_floor_wid.setValue(20.0)
        self.spn_floor_wid.setSingleStep(5.0)
        self.spn_floor_wid.valueChanged.connect(self._on_floor_param_changed)

        self.lbl_floor_grout = QtWidgets.QLabel("Rejunte (cm):")
        self.lbl_floor_grout.setStyleSheet("color: #aaaaaa; font-size: 9.5px;")
        self.spn_floor_grout = ScrubDoubleSpinBox(0.01, default=0.1)
        self.spn_floor_grout.setRange(0.0, 100.0)
        self.spn_floor_grout.setValue(0.10)
        self.spn_floor_grout.setSingleStep(0.05)
        self.spn_floor_grout.valueChanged.connect(self._on_floor_param_changed)

        self.lbl_floor_offset = QtWidgets.QLabel("Offset (%):")
        self.lbl_floor_offset.setStyleSheet("color: #aaaaaa; font-size: 9.5px;")
        self.spn_floor_offset = ScrubDoubleSpinBox(1, default=33.3)
        self.spn_floor_offset.setRange(0.0, 100.0)
        self.spn_floor_offset.setValue(33.3)
        self.spn_floor_offset.setSingleStep(5.0)
        self.spn_floor_offset.valueChanged.connect(self._on_floor_param_changed)

        # Checkbox + Spinner para Extrusão (Extrude)
        self.chk_floor_extrude = QtWidgets.QCheckBox("Extrusão:")
        self.chk_floor_extrude.setStyleSheet("color: #aaaaaa; font-size: 9px;")
        self.chk_floor_extrude.setChecked(True)
        self.chk_floor_extrude.setToolTip(self._tr("tip_chk_floor_extrude", "Habilitar extrusão 3D e espessura real do piso"))
        self.chk_floor_extrude.toggled.connect(self._on_floor_extrude_toggled)

        self.spn_floor_extrude = ScrubDoubleSpinBox(0.01, default=0.1)
        self.spn_floor_extrude.setRange(0.0, 100.0)
        self.spn_floor_extrude.setValue(0.10)
        self.spn_floor_extrude.setSingleStep(0.05)
        self.spn_floor_extrude.valueChanged.connect(self._on_floor_param_changed)

        # Checkbox + Spinner para Chanfro (Bevel)
        self.chk_floor_bevel = QtWidgets.QCheckBox(self._tr("chk_floor_bevel", "Chanfro:"))
        self.chk_floor_bevel.setStyleSheet("color: #aaaaaa; font-size: 9px;")
        self.chk_floor_bevel.setChecked(True)
        self.chk_floor_bevel.setToolTip(self._tr("tip_chk_floor_bevel", "Habilitar chanfro (bisel) suave nas bordas das peças"))
        self.chk_floor_bevel.toggled.connect(self._on_floor_bevel_toggled)

        self.spn_floor_bevel = ScrubDoubleSpinBox(0.01, default=0.1)
        self.spn_floor_bevel.setRange(0.0, 10.0)
        self.spn_floor_bevel.setValue(0.10)
        self.spn_floor_bevel.setSingleStep(0.05)
        self.spn_floor_bevel.valueChanged.connect(self._on_floor_param_changed)

        grid_params.addWidget(self.lbl_floor_len, 0, 0)
        grid_params.addWidget(self.spn_floor_len, 0, 1)
        grid_params.addWidget(self.lbl_floor_wid, 0, 2)
        grid_params.addWidget(self.spn_floor_wid, 0, 3)

        grid_params.addWidget(self.lbl_floor_grout, 1, 0)
        grid_params.addWidget(self.spn_floor_grout, 1, 1)
        grid_params.addWidget(self.lbl_floor_offset, 1, 2)
        grid_params.addWidget(self.spn_floor_offset, 1, 3)

        grid_params.addWidget(self.chk_floor_extrude, 2, 0)
        grid_params.addWidget(self.spn_floor_extrude, 2, 1)
        grid_params.addWidget(self.chk_floor_bevel, 2, 2)
        grid_params.addWidget(self.spn_floor_bevel, 2, 3)

        page_floor_layout.addLayout(grid_params)

        # Rotação / Direção
        rot_row = QtWidgets.QHBoxLayout()
        rot_row.setSpacing(2)
        self.lbl_floor_ang = QtWidgets.QLabel("Direção (°):")
        self.lbl_floor_ang.setStyleSheet("color: #aaaaaa; font-size: 9.5px;")
        self.spn_floor_angle = ScrubDoubleSpinBox(1, default=0.0)
        self.spn_floor_angle.setRange(-360.0, 360.0)
        self.spn_floor_angle.setValue(0.0)
        self.spn_floor_angle.setSingleStep(15.0)
        self.spn_floor_angle.setFixedWidth(54)
        self.spn_floor_angle.valueChanged.connect(self._on_floor_param_changed)

        self.btn_rot_0 = QtWidgets.QPushButton("0")
        self.btn_rot_45 = QtWidgets.QPushButton("45")
        self.btn_rot_90 = QtWidgets.QPushButton("90")
        self.btn_rot_0.setToolTip(self._tr("tip_rot_0", "Girar direção para 0° (Alinhamento Horizontal)"))
        self.btn_rot_45.setToolTip(self._tr("tip_rot_45", "Girar direção para 45° (Alinhamento Diagonal)"))
        self.btn_rot_90.setToolTip(self._tr("tip_rot_90", "Girar direção para 90° (Alinhamento Vertical)"))
        for rb in [self.btn_rot_0, self.btn_rot_45, self.btn_rot_90]:
            rb.setFixedWidth(24)
            rb.setFixedHeight(20)
            rb.setStyleSheet("QPushButton { padding: 0px; font-size: 9.5px; font-weight: bold; border-radius: 3px; background-color: #242426; border: 1px solid #3d3d40; color: #dddddd; } QPushButton:hover { background-color: #353538; border-color: #3FB8AF; color: #ffffff; }")
            rb.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_rot_0.clicked.connect(lambda: self.spn_floor_angle.setValue(0.0))
        self.btn_rot_45.clicked.connect(lambda: self.spn_floor_angle.setValue(45.0))
        self.btn_rot_90.clicked.connect(lambda: self.spn_floor_angle.setValue(90.0))

        rot_row.addWidget(self.lbl_floor_ang)
        rot_row.addWidget(self.spn_floor_angle)
        rot_row.addSpacing(4)
        rot_row.addWidget(self.btn_rot_0)
        rot_row.addWidget(self.btn_rot_45)
        rot_row.addWidget(self.btn_rot_90)
        rot_row.addStretch()
        page_floor_layout.addLayout(rot_row)

        # Pílula Segmentada de Alvo: [ Piso (+Z) ] [ Parede ] (idêntica ao padrão SubTabPillBtn)
        self.current_surface_target = "floor"
        target_container = QtWidgets.QFrame()
        target_container.setObjectName("SubTabContainer")
        target_layout = QtWidgets.QHBoxLayout(target_container)
        target_layout.setContentsMargins(1, 1, 1, 1)
        target_layout.setSpacing(2)

        self.btn_target_floor = QtWidgets.QPushButton(self._tr("pill_target_floor", "Piso (+Z)"))
        self.btn_target_floor.setObjectName("SubTabPillBtn")
        self.btn_target_floor.setCheckable(True)
        self.btn_target_floor.setChecked(True)
        self.btn_target_floor.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_target_floor.setIcon(load_hub_icon("btn_mode_floor_z", size=24, state_accent=True, dualtone=True))
        self.btn_target_floor.setIconSize(QtCore.QSize(13, 13))
        self.btn_target_floor.setToolTip(self._tr("tip_target_floor", "Modo padrão: filtra e nivela automaticamente faces voltadas para cima (+Z) em world space para pisos e lajes."))
        self.btn_target_floor.clicked.connect(lambda: self._on_surface_target_toggle("floor"))

        self.btn_target_wall = QtWidgets.QPushButton(self._tr("pill_target_wall", "Parede"))
        self.btn_target_wall.setObjectName("SubTabPillBtn")
        self.btn_target_wall.setCheckable(True)
        self.btn_target_wall.setChecked(False)
        self.btn_target_wall.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_target_wall.setIcon(load_hub_icon("btn_mode_wall_autogrid", size=24, dualtone=True))
        self.btn_target_wall.setIconSize(QtCore.QSize(13, 13))
        self.btn_target_wall.setToolTip(self._tr("tip_target_wall", "Modo Parede: agrupa todas as faces coplanares no mesmo eixo (mesmo com subdivisões/linhas)."))
        self.btn_target_wall.clicked.connect(lambda: self._on_surface_target_toggle("wall"))

        target_layout.addWidget(self.btn_target_floor)
        target_layout.addWidget(self.btn_target_wall)
        page_floor_layout.addWidget(target_container)

        self.chk_floor_hide_orig = QtWidgets.QCheckBox(self._tr("chk_floor_hide_orig", "Ocultar piso original"))
        self.chk_floor_hide_orig.setChecked(False)
        self.chk_floor_hide_orig.setToolTip(self._tr("tip_chk_floor_hide_orig", "Oculta a malha/face original selecionada após gerar a geometria do piso"))
        page_floor_layout.addWidget(self.chk_floor_hide_orig)

        # Botão Principal GERAR FLOOR
        self.btn_generate_floor = QtWidgets.QPushButton("GERAR FLOOR")
        self.btn_generate_floor.setObjectName("PrimaryBtn")
        self.btn_generate_floor.setIcon(load_hub_icon("btn_generate_floor", size=24, state_accent=False))
        self.btn_generate_floor.setIconSize(QtCore.QSize(15, 15))
        self.btn_generate_floor.setToolTip(self._tr("tip_btn_generate_floor", "Gera geometria paramétrica com FloorGenerator (Piso horizontal ou Parede inteligente) a partir da seleção"))
        self.btn_generate_floor.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_generate_floor.clicked.connect(self._on_generate_floor_clicked)
        page_floor_layout.addWidget(self.btn_generate_floor)

        # Warning banner para desnível
        self.lbl_floor_warning = QtWidgets.QLabel("")
        self.lbl_floor_warning.setStyleSheet(
            "background-color: #2a1f0a; color: #f59e0b; border: 1px solid #78350f; "
            "border-radius: 4px; padding: 4px; font-size: 9px; font-weight: 500;"
        )
        self.lbl_floor_warning.setWordWrap(True)
        self.lbl_floor_warning.setVisible(False)
        page_floor_layout.addWidget(self.lbl_floor_warning)

        self.stack_materials.addWidget(self.page_floor)

        # -------------------------------------------------------------
        # SUB-ABA 2: CORONA MULTI-SUB (MATERIAL)
        # -------------------------------------------------------------
        self.page_multisub = QtWidgets.QWidget()
        page_ms_layout = QtWidgets.QVBoxLayout(self.page_multisub)
        page_ms_layout.setContentsMargins(0, 2, 0, 0)
        page_ms_layout.setSpacing(4)

        self.btn_ms_select_files = QtWidgets.QPushButton("Carregar Texturas (Multi)...")
        self.btn_ms_select_files.setIcon(load_hub_icon("btn_load_textures", size=24))
        self.btn_ms_select_files.setIconSize(QtCore.QSize(15, 15))
        self.btn_ms_select_files.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_ms_select_files.setToolTip(self._tr("tip_ms_select_files", "Selecionar múltiplos arquivos de textura (.jpg, .png, .tif, .exr) para o Multi-Sub"))
        self.btn_ms_select_files.clicked.connect(self._on_ms_select_files_clicked)
        page_ms_layout.addWidget(self.btn_ms_select_files)

        ms_btns_row = QtWidgets.QHBoxLayout()
        ms_btns_row.setSpacing(2)
        self.btn_ms_folder = QtWidgets.QPushButton("Pasta")
        self.btn_ms_folder.setIcon(load_hub_icon("btn_folder_browse", size=24))
        self.btn_ms_folder.setIconSize(QtCore.QSize(13, 13))
        self.btn_ms_folder.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_ms_folder.setToolTip(self._tr("tip_ms_folder", "Carregar todas as texturas contidas em uma pasta selecionada"))
        self.btn_ms_folder.clicked.connect(self._on_ms_folder_clicked)

        self.btn_ms_clipboard = QtWidgets.QPushButton("Colar")
        self.btn_ms_clipboard.setIcon(load_hub_icon("btn_clipboard_paste", size=24))
        self.btn_ms_clipboard.setIconSize(QtCore.QSize(13, 13))
        self.btn_ms_clipboard.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_ms_clipboard.setToolTip(self._tr("tip_ms_clipboard", "Colar caminhos de imagens copiados da área de transferência (Clipboard)"))
        self.btn_ms_clipboard.clicked.connect(self._on_ms_clipboard_clicked)

        self.btn_ms_clear = QtWidgets.QPushButton("Limpar")
        self.btn_ms_clear.setObjectName("DangerBtn")
        self.btn_ms_clear.setIcon(load_hub_icon("btn_clear_cross", size=24))
        self.btn_ms_clear.setIconSize(QtCore.QSize(13, 13))
        self.btn_ms_clear.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_ms_clear.setToolTip(self._tr("tip_ms_clear", "Limpar lista de texturas selecionadas"))
        self.btn_ms_clear.clicked.connect(self._on_ms_clear_clicked)

        ms_btns_row.addWidget(self.btn_ms_folder)
        ms_btns_row.addWidget(self.btn_ms_clipboard)
        ms_btns_row.addWidget(self.btn_ms_clear)
        page_ms_layout.addLayout(ms_btns_row)

        self.lbl_ms_status = QtWidgets.QLabel("Nenhuma textura carregada (0)")
        self.lbl_ms_status.setStyleSheet("color: #888888; font-size: 9.5px;")
        self.lbl_ms_status.setWordWrap(True)
        page_ms_layout.addWidget(self.lbl_ms_status)

        # Filtro de Sufixos
        self.chk_ms_filter = QtWidgets.QCheckBox("Apenas Diffuse (Ignorar sufixos)")
        self.chk_ms_filter.setChecked(True)
        page_ms_layout.addWidget(self.chk_ms_filter)

        self.txt_ms_suffixes = QtWidgets.QLineEdit("_rb, bump, displace, normal, rough, gloss, refl")
        page_ms_layout.addWidget(self.txt_ms_suffixes)

        # Opções Multi-Sub
        self.chk_ms_mbe = QtWidgets.QCheckBox("MaterialByElement (Random IDs)")
        self.chk_ms_mbe.setChecked(True)
        self.chk_ms_sme = QtWidgets.QCheckBox("Abrir no Slate Editor")
        self.chk_ms_sme.setChecked(True)

        page_ms_layout.addWidget(self.chk_ms_mbe)
        page_ms_layout.addWidget(self.chk_ms_sme)

        # Botões de Ação do Multi-Sub (Aplicar + Seed)
        ms_actions_row = QtWidgets.QHBoxLayout()
        ms_actions_row.setSpacing(3)

        self.btn_create_multisub = QtWidgets.QPushButton("APLICAR MULTI-SUB")
        self.btn_create_multisub.setObjectName("AccentGhostBtn")
        self.btn_create_multisub.setIcon(load_hub_icon("btn_create_multisub", size=24, dualtone=True))
        self.btn_create_multisub.setIconSize(QtCore.QSize(15, 15))
        self.btn_create_multisub.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_create_multisub.setToolTip(self._tr("tip_create_multisub", "Criar material CoronaPhysicalMaterial com CoronaMultiMap e aplicar nos objetos selecionados"))
        self.btn_create_multisub.clicked.connect(self._on_create_multisub_clicked)

        self.btn_floor_seed = QtWidgets.QPushButton("Seed")
        self.btn_floor_seed.setObjectName("AccentGhostBtn")
        self.btn_floor_seed.setIcon(load_hub_icon("btn_floor_seed", size=24, dualtone=True))
        self.btn_floor_seed.setIconSize(QtCore.QSize(13, 13))
        self.btn_floor_seed.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_floor_seed.setToolTip("Randomizar Seed no FloorGenerator e MaterialByElement")
        self.btn_floor_seed.clicked.connect(self._on_floor_seed_clicked)

        ms_actions_row.addWidget(self.btn_create_multisub, 1)
        ms_actions_row.addWidget(self.btn_floor_seed)
        page_ms_layout.addLayout(ms_actions_row)

        self.stack_materials.addWidget(self.page_multisub)

        # -------------------------------------------------------------
        # SUB-ABA 3: VIEWPORT SHADER (NITROUS)
        # -------------------------------------------------------------
        self.page_viewport = QtWidgets.QWidget()
        page_vp_layout = QtWidgets.QVBoxLayout(self.page_viewport)
        page_vp_layout.setContentsMargins(0, 2, 0, 0)
        page_vp_layout.setSpacing(4)

        # Seletor de Modo Global (Pill Segmentada)
        vp_mode_row = QtWidgets.QHBoxLayout()
        vp_mode_row.setSpacing(3)

        self.btn_vp_mode_viewport = QtWidgets.QPushButton("VIEWPORT")
        self.btn_vp_mode_viewport.setObjectName("ModePillBtn")
        self.btn_vp_mode_viewport.setCheckable(True)
        self.btn_vp_mode_viewport.setChecked(True)
        self.btn_vp_mode_viewport.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_vp_mode_viewport.setIcon(load_hub_icon("btn_mode_viewport", size=24, state_accent=True, dualtone=True))
        self.btn_vp_mode_viewport.setIconSize(QtCore.QSize(13, 13))
        self.btn_vp_mode_viewport.setToolTip(self._tr("tip_vp_mode_viewport", "Modo Viewport: Configuração otimizada para máxima nitidez e performance no Nitrous"))
        self.btn_vp_mode_viewport.clicked.connect(lambda: self._on_vp_mode_toggle("viewport"))

        self.btn_vp_mode_render = QtWidgets.QPushButton("RENDER")
        self.btn_vp_mode_render.setObjectName("ModePillBtn")
        self.btn_vp_mode_render.setCheckable(True)
        self.btn_vp_mode_render.setChecked(False)
        self.btn_vp_mode_render.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_vp_mode_render.setIcon(load_hub_icon("btn_mode_render", size=24, dualtone=True))
        self.btn_vp_mode_render.setIconSize(QtCore.QSize(13, 13))
        self.btn_vp_mode_render.setToolTip(self._tr("tip_vp_mode_render", "Modo Render: Mantém shading e propriedades para renderização final de alta fidelidade"))
        self.btn_vp_mode_render.clicked.connect(lambda: self._on_vp_mode_toggle("render"))

        vp_mode_row.addWidget(self.btn_vp_mode_viewport)
        vp_mode_row.addWidget(self.btn_vp_mode_render)
        page_vp_layout.addLayout(vp_mode_row)

        # Botão Principal: Gerar / Atualizar Viewport Shader
        self.btn_generate_vp_shader = QtWidgets.QPushButton("GERAR / ATUALIZAR VIEWPORT SHADER")
        self.btn_generate_vp_shader.setObjectName("AccentGhostBtn")
        self.btn_generate_vp_shader.setIcon(load_hub_icon("btn_viewport_shader", size=24, dualtone=True))
        self.btn_generate_vp_shader.setIconSize(QtCore.QSize(15, 15))
        self.btn_generate_vp_shader.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_generate_vp_shader.setToolTip(self._tr("tip_generate_vp_shader", "Substitui os materiais Corona complexos por shaders leves na viewport sem perder os originais"))
        self.btn_generate_vp_shader.clicked.connect(self._on_generate_vp_shader_clicked)
        page_vp_layout.addWidget(self.btn_generate_vp_shader)

        # Botão Secundário: Restaurar Material Original
        self.btn_restore_vp_shader = QtWidgets.QPushButton("Restaurar Material Original")
        self.btn_restore_vp_shader.setIcon(load_hub_icon("btn_restore_material", size=24, dualtone=True))
        self.btn_restore_vp_shader.setIconSize(QtCore.QSize(13, 13))
        self.btn_restore_vp_shader.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_restore_vp_shader.setToolTip(self._tr("tip_restore_vp_shader", "Restaura os materiais originais anteriores à conversão do Viewport Shader"))
        self.btn_restore_vp_shader.clicked.connect(self._on_restore_vp_shader_clicked)
        page_vp_layout.addWidget(self.btn_restore_vp_shader)

        # Label de Status / Alertas de Mesclagem
        self.lbl_vp_shader_status = QtWidgets.QLabel("Selecione objetos ou nós no SME...")
        self.lbl_vp_shader_status.setStyleSheet("color: #888888; font-size: 9px; padding: 2px 2px;")
        self.lbl_vp_shader_status.setWordWrap(True)
        page_vp_layout.addWidget(self.lbl_vp_shader_status)

        self.stack_materials.addWidget(self.page_viewport)

        self.sec_materials.add_layout(mat_layout)
        self.scroll_layout.addWidget(self.sec_materials)

        # ---------------------------------------------------------------------
        # SEÇÃO 05: Luz Indireta (LEDs) (Flow Viewport LED Nativo)
        # ---------------------------------------------------------------------
        self.sec_led = AccordionSection("sec_led", icon_filename="sec_06_iluminacao.svg", number_prefix="05")
        self.accordion_sections.append(self.sec_led)

        led_layout = QtWidgets.QVBoxLayout()
        led_layout.setSpacing(3)

        # 1. Modo Interativo: Selecionar Face (Pick Face)
        self.btn_pick_face_led = QtWidgets.QPushButton(self._tr("btn_pick_face_led", "Selecionar Face do Objeto (Pick)"))
        self.btn_pick_face_led.setObjectName("AccentGhostBtn")
        self.btn_pick_face_led.setIcon(load_hub_icon("btn_pick_face", size=24))
        self.btn_pick_face_led.setIconSize(QtCore.QSize(15, 15))
        self.btn_pick_face_led.setFixedHeight(28)
        self.btn_pick_face_led.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_pick_face_led.setToolTip(self._tr("tip_pick_face_led", "Clique em qualquer face ou geometria na viewport para capturar o contorno como caminho do LED"))
        self.btn_pick_face_led.clicked.connect(self._on_pick_face_led_clicked)
        led_layout.addWidget(self.btn_pick_face_led)

        # Spline Selection manual / contextual
        spline_row = QtWidgets.QHBoxLayout()
        spline_row.setSpacing(2)
        self.btn_pick_spline = QtWidgets.QPushButton(self._tr("btn_pick_spline", "Escolher Spline (Pick)"))
        self.btn_pick_spline.setObjectName("AccentGhostBtn")
        self.btn_pick_spline.setIcon(load_hub_icon("btn_pick_spline", size=24))
        self.btn_pick_spline.setIconSize(QtCore.QSize(13, 13))
        self.btn_pick_spline.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_pick_spline.setToolTip(self._tr("tip_pick_spline", "Clique interativamente em qualquer spline ou linha na viewport para usá-la como guia do LED"))
        self.btn_pick_spline.clicked.connect(self._on_pick_spline_clicked)

        self.btn_use_sel_spline = QtWidgets.QPushButton(self._tr("btn_use_sel_spline", "Usar Selecionada"))
        self.btn_use_sel_spline.setIcon(load_hub_icon("btn_use_selection", size=24))
        self.btn_use_sel_spline.setIconSize(QtCore.QSize(13, 13))
        self.btn_use_sel_spline.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_use_sel_spline.setToolTip(self._tr("tip_use_sel_spline", "Usar a spline atualmente selecionada na cena como caminho da fita LED"))
        self.btn_use_sel_spline.clicked.connect(self._on_use_sel_spline_clicked)

        spline_row.addWidget(self.btn_pick_spline)
        spline_row.addWidget(self.btn_use_sel_spline)
        led_layout.addLayout(spline_row)

        self.lbl_led_spline = QtWidgets.QLabel(self._tr("led_spline_empty", "Nenhuma spline selecionada"))
        self.lbl_led_spline.setStyleSheet("color: #3FB8AF; font-weight: 600; font-size: 9.5px;")
        self.lbl_led_spline.setWordWrap(True)
        led_layout.addWidget(self.lbl_led_spline)

        # 2. Direção & Ângulos
        self.lbl_led_dim = QtWidgets.QLabel(self._tr("lbl_led_dim", "Ângulos & Direção:"))
        self.lbl_led_dim.setProperty("class", "EyebrowLabel")
        led_layout.addWidget(self.lbl_led_dim)

        ang_row = QtWidgets.QHBoxLayout()
        ang_row.setSpacing(2)
        self.btn_ang_planar = QtWidgets.QPushButton("0°")
        self.btn_ang_planar.setObjectName("AspectPresetBtn")
        self.btn_ang_planar.setProperty("class", "AspectPresetBtn")
        self.btn_ang_planar.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_ang_planar.setToolTip("Planar (0°)")
        self.btn_ang_planar.clicked.connect(lambda: self._on_led_preset_angle(0.0))

        self.btn_ang_down = QtWidgets.QPushButton("-90°")
        self.btn_ang_down.setObjectName("AspectPresetBtn")
        self.btn_ang_down.setProperty("class", "AspectPresetBtn")
        self.btn_ang_down.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_ang_down.setToolTip("Down (-90°)")
        self.btn_ang_down.clicked.connect(lambda: self._on_led_preset_angle(-90.0))

        self.btn_ang_up = QtWidgets.QPushButton("+90°")
        self.btn_ang_up.setObjectName("AspectPresetBtn")
        self.btn_ang_up.setProperty("class", "AspectPresetBtn")
        self.btn_ang_up.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_ang_up.setToolTip("Up (+90°)")
        self.btn_ang_up.clicked.connect(lambda: self._on_led_preset_angle(90.0))

        self.btn_ang_inward = QtWidgets.QPushButton("180°")
        self.btn_ang_inward.setObjectName("AspectPresetBtn")
        self.btn_ang_inward.setProperty("class", "AspectPresetBtn")
        self.btn_ang_inward.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_ang_inward.setToolTip("Inward (180°)")
        self.btn_ang_inward.clicked.connect(lambda: self._on_led_preset_angle(180.0))

        self.btn_led_flip_dir = QtWidgets.QPushButton("⇄ Flip")
        self.btn_led_flip_dir.setObjectName("AspectPresetBtn")
        self.btn_led_flip_dir.setProperty("class", "AspectPresetBtn")
        self.btn_led_flip_dir.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_led_flip_dir.setToolTip(self._tr("tip_led_flip_dir", "Inverte a direção dos vértices e a orientação da luz LED (MirrorXZ)"))
        self.btn_led_flip_dir.clicked.connect(self._on_led_flip_dir_clicked)

        ang_row.addWidget(self.btn_ang_planar)
        ang_row.addWidget(self.btn_ang_down)
        ang_row.addWidget(self.btn_ang_up)
        ang_row.addWidget(self.btn_ang_inward)
        ang_row.addWidget(self.btn_led_flip_dir)
        led_layout.addLayout(ang_row)

        # Entrada Manual do Ângulo logo abaixo
        dim_box1 = QtWidgets.QHBoxLayout()
        dim_box1.setSpacing(3)
        self.lbl_ang = QtWidgets.QLabel("Ângulo:")
        self.lbl_ang.setFixedWidth(54)
        self.lbl_ang.setProperty("class", "EyebrowLabel")
        self.spn_led_angle = ScrubDoubleSpinBox(1, default=0.0)
        self.spn_led_angle.setRange(-360.0, 360.0)
        self.spn_led_angle.setValue(0.0)
        self.spn_led_angle.setSuffix("°")
        self.spn_led_angle.valueChanged.connect(self._on_led_param_changed)
        dim_box1.addWidget(self.lbl_ang)
        dim_box1.addWidget(self.spn_led_angle)
        led_layout.addLayout(dim_box1)

        dim_box2 = QtWidgets.QHBoxLayout()
        dim_box2.setSpacing(3)
        self.lbl_reach = QtWidgets.QLabel("Alcance:")
        self.lbl_reach.setFixedWidth(54)
        self.lbl_reach.setProperty("class", "EyebrowLabel")
        self.spn_led_reach = ScrubDoubleSpinBox(1, default=20.0)
        self.spn_led_reach.setRange(1.0, 1000.0)
        self.spn_led_reach.setValue(20.0)
        self.spn_led_reach.setSuffix(" cm")
        self.spn_led_reach.valueChanged.connect(self._on_led_param_changed)
        dim_box2.addWidget(self.lbl_reach)
        dim_box2.addWidget(self.spn_led_reach)
        led_layout.addLayout(dim_box2)

        dim_box3 = QtWidgets.QHBoxLayout()
        dim_box3.setSpacing(3)
        self.lbl_zoff = QtWidgets.QLabel("Offset Z:")
        self.lbl_zoff.setFixedWidth(54)
        self.lbl_zoff.setProperty("class", "EyebrowLabel")
        self.spn_led_z_off = ScrubDoubleSpinBox(1, default=0.0)
        self.spn_led_z_off.setRange(-500.0, 500.0)
        self.spn_led_z_off.setValue(0.0)
        self.spn_led_z_off.setSuffix(" cm")
        self.spn_led_z_off.valueChanged.connect(self._on_led_param_changed)
        dim_box3.addWidget(self.lbl_zoff)
        dim_box3.addWidget(self.spn_led_z_off)
        led_layout.addLayout(dim_box3)

        self.chk_led_flip_uv = QtWidgets.QCheckBox("Inverter Degradê (Flip UV)")
        self.chk_led_flip_uv.setChecked(False)
        self.chk_led_flip_uv.toggled.connect(self._on_led_param_changed)
        led_layout.addWidget(self.chk_led_flip_uv)

        # 3. Perfil de Falloff
        self.lbl_led_prof = QtWidgets.QLabel("Perfil de Falloff (Degradê):")
        self.lbl_led_prof.setProperty("class", "EyebrowLabel")
        led_layout.addWidget(self.lbl_led_prof)

        self.cmb_led_profile = QtWidgets.QComboBox()
        self.cmb_led_profile.addItems([
            "Medium Soft (Standard Flow)",
            "Linear Crisp",
            "Ultra Soft",
            "Neon Punch",
            "Scene Reference",
            "Custom PNG..."
        ])
        self.cmb_led_profile.currentTextChanged.connect(self._on_led_profile_changed)
        led_layout.addWidget(self.cmb_led_profile)

        self.led_custom_box = QtWidgets.QWidget()
        custom_l = QtWidgets.QVBoxLayout(self.led_custom_box)
        custom_l.setContentsMargins(0, 0, 0, 0)
        custom_l.setSpacing(2)
        self.txt_led_custom_png = QtWidgets.QLineEdit()
        self.txt_led_custom_png.setPlaceholderText("Caminho do PNG...")
        self.btn_browse_led_png = QtWidgets.QPushButton("Escolher PNG...")
        self.btn_browse_led_png.setIcon(load_hub_icon("btn_folder_browse", size=24))
        self.btn_browse_led_png.setIconSize(QtCore.QSize(14, 14))
        self.btn_browse_led_png.setToolTip(self._tr("tip_browse_led_png", "Escolher arquivo de imagem PNG com perfil personalizado de degradê/falloff"))
        self.btn_browse_led_png.clicked.connect(self._on_browse_led_custom_png)
        custom_l.addWidget(self.txt_led_custom_png)
        custom_l.addWidget(self.btn_browse_led_png)
        self.led_custom_box.setVisible(False)
        led_layout.addWidget(self.led_custom_box)

        # 4. Execução & Live Preview
        self.chk_led_live = QtWidgets.QCheckBox("Live Viewport Preview")
        self.chk_led_live.setChecked(True)
        self.chk_led_live.toggled.connect(self._on_led_live_toggled)
        led_layout.addWidget(self.chk_led_live)

        self.btn_generate_led = QtWidgets.QPushButton("GERAR VIEWPORT LED")
        self.btn_generate_led.setObjectName("PrimaryBtn")
        self.btn_generate_led.setIcon(load_hub_icon("btn_generate_led", size=24))
        self.btn_generate_led.setIconSize(QtCore.QSize(18, 18))
        self.btn_generate_led.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_generate_led.setToolTip(self._tr("tip_generate_led", "Gerar plano de emissão de LED ao longo da spline com shader e falloff configurados"))
        self.btn_generate_led.clicked.connect(self._on_generate_led_clicked)
        led_layout.addWidget(self.btn_generate_led)

        led_actions_row = QtWidgets.QHBoxLayout()
        led_actions_row.setSpacing(2)

        self.btn_new_led = QtWidgets.QPushButton(self._tr("btn_new_led", "Novo LED"))
        self.btn_new_led.setObjectName("AccentGhostBtn")
        self.btn_new_led.setIcon(load_hub_icon("btn_new_led", size=24))
        self.btn_new_led.setIconSize(QtCore.QSize(13, 13))
        self.btn_new_led.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_new_led.setToolTip(self._tr("tip_new_led", "Finaliza o processo atual e limpa a seleção para iniciar uma nova fita LED"))
        self.btn_new_led.clicked.connect(self._on_new_led_clicked)

        self.btn_remove_led = QtWidgets.QPushButton(self._tr("btn_remove_led", "Remover LED Effect"))
        self.btn_remove_led.setObjectName("DangerBtn")
        self.btn_remove_led.setIcon(load_hub_icon("btn_delete_trash", size=24))
        self.btn_remove_led.setIconSize(QtCore.QSize(13, 13))
        self.btn_remove_led.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_remove_led.setToolTip(self._tr("tip_remove_led", "Remover LED Effect: Exclui a simulação de LED associada à spline selecionada"))
        self.btn_remove_led.clicked.connect(self._on_remove_led_clicked)

        led_actions_row.addWidget(self.btn_new_led)
        led_actions_row.addWidget(self.btn_remove_led)
        led_layout.addLayout(led_actions_row)

        self.sec_led.add_layout(led_layout)
        self.scroll_layout.addWidget(self.sec_led)

        # ---------------------------------------------------------------------
        # SEÇÃO 06: Composition Placeholders (Escala, Veículos & Props)
        # ---------------------------------------------------------------------
        self.sec_dummies = AccordionSection("sec_dummies", icon_filename="sec_07_escala.svg", number_prefix="06")
        self.accordion_sections.append(self.sec_dummies)

        self.lbl_dummy_sub = QtWidgets.QLabel("Placeholders 3D com base nivelada no piso:")
        self.lbl_dummy_sub.setObjectName("TipLabel")
        self.lbl_dummy_sub.setWordWrap(True)
        self.sec_dummies.add_widget(self.lbl_dummy_sub)

        floor_btns_row = QtWidgets.QHBoxLayout()
        floor_btns_row.setSpacing(4)

        self.btn_pick_floor = QtWidgets.QPushButton("Escolher Piso")
        self.btn_pick_floor.setIcon(load_hub_icon("btn_pick_floor", size=24))
        self.btn_pick_floor.setIconSize(QtCore.QSize(14, 14))
        self.btn_pick_floor.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_pick_floor.clicked.connect(self._on_pick_floor_clicked)

        self.btn_use_sel_floor = QtWidgets.QPushButton("Usar Selecionado")
        self.btn_use_sel_floor.setIcon(load_hub_icon("btn_use_selection", size=24))
        self.btn_use_sel_floor.setIconSize(QtCore.QSize(14, 14))
        self.btn_use_sel_floor.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_use_sel_floor.clicked.connect(self._on_use_sel_floor_clicked)

        floor_btns_row.addWidget(self.btn_pick_floor)
        floor_btns_row.addWidget(self.btn_use_sel_floor)
        self.sec_dummies.add_layout(floor_btns_row)

        floor_row = QtWidgets.QHBoxLayout()
        floor_row.setSpacing(3)
        self.lbl_fz = QtWidgets.QLabel("Piso Z:")
        self.lbl_fz.setFixedWidth(34)
        self.lbl_fz.setProperty("class", "EyebrowLabel")
        self.spn_floor_z = ScrubDoubleSpinBox(1, default=0.0)
        self.spn_floor_z.setRange(-10000.0, 10000.0)
        self.spn_floor_z.setValue(0.0)
        self.spn_floor_z.setSuffix(" cm")

        self.btn_snap_floor = QtWidgets.QPushButton("Nivelar")
        self.btn_snap_floor.setIcon(load_hub_icon("btn_snap_floor", size=24))
        self.btn_snap_floor.setIconSize(QtCore.QSize(15, 15))
        self.btn_snap_floor.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_snap_floor.clicked.connect(self._on_snap_floor_clicked)

        floor_row.addWidget(self.lbl_fz)
        floor_row.addWidget(self.spn_floor_z)
        floor_row.addWidget(self.btn_snap_floor)
        self.sec_dummies.add_layout(floor_row)

        self.lbl_floor_detected = QtWidgets.QLabel("Piso: Padrão (Z = 0.0 cm)")
        self.lbl_floor_detected.setStyleSheet("color: #888888; font-size: 9.5px;")
        self.lbl_floor_detected.setWordWrap(True)
        self.sec_dummies.add_widget(self.lbl_floor_detected)

        # CTA Principal em destaque: Abrir Catálogo Flutuante
        self.btn_open_gallery = QtWidgets.QPushButton(self._tr("btn_open_gallery", "Catálogo de Assets (76) ↗"))
        self.btn_open_gallery.setObjectName("PrimaryBtn")
        self.btn_open_gallery.setIcon(load_hub_icon("btn_catalog_people", size=24))
        self.btn_open_gallery.setIconSize(QtCore.QSize(16, 16))
        self.btn_open_gallery.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_open_gallery.setFixedHeight(32)
        self.btn_open_gallery.clicked.connect(self._on_open_scale_gallery)
        self.sec_dummies.add_widget(self.btn_open_gallery)

        # Eyebrow dos atalhos mais usados
        sc_color = "#4FC3F7" if (self.current_theme == "dark") else "#0288D1"
        self.lbl_shortcuts = QtWidgets.QLabel("ATALHOS MAIS USADOS:")
        self.lbl_shortcuts.setStyleSheet(
            f"font-size: 9.5px; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase; color: {sc_color}; margin-top: 4px; margin-bottom: 0px;"
        )
        self.sec_dummies.add_widget(self.lbl_shortcuts)

        # Micro-dica discreta de Drag & Drop (sem parecer botão)
        self.lbl_drag_hint_pill = QtWidgets.QLabel("⇄ Dica: Arraste o card direto para a viewport")
        self.lbl_drag_hint_pill.setObjectName("TipLabel")
        self.lbl_drag_hint_pill.setAlignment(QtCore.Qt.AlignLeft)
        self.lbl_drag_hint_pill.setWordWrap(True)
        self.sec_dummies.add_widget(self.lbl_drag_hint_pill)

        dum_grid = QtWidgets.QGridLayout()
        dum_grid.setSpacing(4)
        dum_grid.setContentsMargins(0, 0, 0, 0)

        is_dark = (self.current_theme == "dark")
        self.card_dum_male = QuickScaleCard("Homem_em_Pe", "Homem em Pé", "1.79m", is_dark=is_dark)
        self.card_dum_male.clicked.connect(lambda mid="Homem_em_Pe": self._on_inject_dummy(mid))
        self.card_dum_male.viewport_drop_requested.connect(self._on_card_viewport_drop)

        self.card_dum_car = QuickScaleCard("Veiculo_Sedan_Executivo", "Sedan Executivo", "4.85m", is_dark=is_dark)
        self.card_dum_car.clicked.connect(lambda mid="Veiculo_Sedan_Executivo": self._on_inject_dummy(mid))
        self.card_dum_car.viewport_drop_requested.connect(self._on_card_viewport_drop)

        self.card_dum_sit = QuickScaleCard("Homem_Sentado_Laptop", "Homem c/ Laptop", "1.30m", is_dark=is_dark)
        self.card_dum_sit.clicked.connect(lambda mid="Homem_Sentado_Laptop": self._on_inject_dummy(mid))
        self.card_dum_sit.viewport_drop_requested.connect(self._on_card_viewport_drop)

        self.card_dum_bike = QuickScaleCard("Ciclista", "Ciclista", "1.65m", is_dark=is_dark)
        self.card_dum_bike.clicked.connect(lambda mid="Ciclista": self._on_inject_dummy(mid))
        self.card_dum_bike.viewport_drop_requested.connect(self._on_card_viewport_drop)

        # Aliases para compatibilidade reversa
        self.btn_dum_male = self.card_dum_male
        self.btn_dum_car = self.card_dum_car
        self.btn_dum_sit = self.card_dum_sit
        self.btn_dum_bike = self.card_dum_bike

        dum_grid.addWidget(self.card_dum_male, 0, 0)
        dum_grid.addWidget(self.card_dum_car, 0, 1)
        dum_grid.addWidget(self.card_dum_sit, 1, 0)
        dum_grid.addWidget(self.card_dum_bike, 1, 1)
        self.sec_dummies.add_layout(dum_grid)

        # Barra de utilitários no rodapé da seção
        dum_actions = QtWidgets.QHBoxLayout()
        dum_actions.setSpacing(2)

        self.btn_dum_random = QtWidgets.QPushButton("Sortear")
        self.btn_dum_random.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_dum_random.clicked.connect(self._on_random_dummy)

        self.btn_dum_cam = QtWidgets.QPushButton("Câmera")
        self.btn_dum_cam.setIcon(load_hub_icon("btn_align_camera", size=24))
        self.btn_dum_cam.setIconSize(QtCore.QSize(14, 14))
        self.btn_dum_cam.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_dum_cam.clicked.connect(self._on_rotate_dummy_to_camera)

        self.btn_dum_del = QtWidgets.QPushButton("Limpar")
        self.btn_dum_del.setObjectName("DangerBtn")
        self.btn_dum_del.setIcon(load_hub_icon("btn_delete_trash", size=24))
        self.btn_dum_del.setIconSize(QtCore.QSize(14, 14))
        self.btn_dum_del.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_dum_del.clicked.connect(self._on_delete_dummies_clicked)

        dum_actions.addWidget(self.btn_dum_random)
        dum_actions.addWidget(self.btn_dum_cam)
        dum_actions.addWidget(self.btn_dum_del)
        self.sec_dummies.add_layout(dum_actions)

        self.scroll_layout.addWidget(self.sec_dummies)


        # ---------------------------------------------------------------------
        # SEÇÃO 07: Captura Limpa (Clean Viewport Capture - Magnific Prep)
        # ---------------------------------------------------------------------
        self.sec_capture = AccordionSection("sec_capture", icon_filename="sec_02_captura.svg", number_prefix="09")

        # Viewport Preset Row (Carregar Preset .json)
        self.lbl_vp_preset = QtWidgets.QLabel(self._tr("lbl_vp_preset", "Preset de Viewport (.json):"))
        self.lbl_vp_preset.setProperty("class", "EyebrowLabel")

        preset_row = QtWidgets.QHBoxLayout()
        preset_row.setSpacing(3)

        self.txt_active_preset = QtWidgets.QLineEdit()
        self.txt_active_preset.setReadOnly(True)
        active_preset = max_bridge.get_active_preset_path()
        preset_name = os.path.basename(active_preset) if active_preset else "Flow_AI_Preset.json"
        self.txt_active_preset.setText(preset_name)
        self.txt_active_preset.setToolTip(active_preset or "")

        self.btn_load_preset = QtWidgets.QPushButton(self._tr("btn_load_preset", "Carregar Preset"))
        self.btn_load_preset.setIcon(load_hub_icon("btn_folder_browse", size=24))
        self.btn_load_preset.setIconSize(QtCore.QSize(14, 14))
        self.btn_load_preset.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_load_preset.setToolTip(self._tr("tip_load_preset", "Carregar arquivo .json de Preset de Viewport e aplicar na cena"))
        self.btn_load_preset.clicked.connect(self._on_load_viewport_preset)

        self.btn_apply_preset = QtWidgets.QPushButton(self._tr("btn_apply_preset", "Aplicar"))
        self.btn_apply_preset.setIcon(load_hub_icon("btn_apply_aspect", size=24))
        self.btn_apply_preset.setIconSize(QtCore.QSize(14, 14))
        self.btn_apply_preset.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_apply_preset.setToolTip(self._tr("tip_apply_preset", "Reaplicar o preset na viewport ativa"))
        self.btn_apply_preset.clicked.connect(self._on_apply_viewport_preset)

        preset_row.addWidget(self.txt_active_preset, stretch=1)
        preset_row.addWidget(self.btn_load_preset)
        preset_row.addWidget(self.btn_apply_preset)
        
        self.btn_capture = QtWidgets.QPushButton("CAPTURAR VIEWPORT")
        self.btn_capture.setObjectName("PrimaryBtn")
        self.btn_capture.setIcon(load_hub_icon("btn_capture_viewport", size=24))
        self.btn_capture.setIconSize(QtCore.QSize(18, 18))
        self.btn_capture.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_capture.setToolTip(self._tr("tip_capture", "CAPTURAR VIEWPORT: Disparo limpo em alta resolução, sem helpers ou luzes, recortado no Safe Frame e copiado para Ctrl+V"))
        self.btn_capture.clicked.connect(self._on_clean_capture_clicked)
        self.sec_capture.add_widget(self.btn_capture)

        texture_size_row = QtWidgets.QHBoxLayout()
        self.lbl_capture_texture_size = QtWidgets.QLabel()
        self.cmb_capture_texture_size = QtWidgets.QComboBox()
        self.lbl_capture_texture_size.setBuddy(self.cmb_capture_texture_size)
        for size in (512, 1024, 2048, 4096):
            self.cmb_capture_texture_size.addItem(f"{size} px", size)
        self.cmb_capture_texture_size.activated.connect(self._apply_capture_texture_size)
        self.btn_capture_refresh_textures = QtWidgets.QPushButton()
        self.btn_capture_refresh_textures.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_capture_refresh_textures.clicked.connect(self._apply_capture_texture_size)
        texture_size_row.addWidget(self.lbl_capture_texture_size, 1)
        texture_size_row.addWidget(self.cmb_capture_texture_size)
        texture_size_row.addWidget(self.btn_capture_refresh_textures)
        self.sec_capture.add_layout(texture_size_row)

        capture_size_row = QtWidgets.QHBoxLayout()
        self.lbl_capture_long_edge = QtWidgets.QLabel()
        self.spn_capture_long_edge = ScrubSpinBox(4, default=0)
        self.spn_capture_long_edge.setRange(0, 16384)
        self.spn_capture_long_edge.setSuffix(" px")
        self.spn_capture_long_edge.setKeyboardTracking(False)
        self.lbl_capture_long_edge.setBuddy(self.spn_capture_long_edge)
        capture_size_row.addWidget(self.lbl_capture_long_edge, 1)
        capture_size_row.addWidget(self.spn_capture_long_edge)
        self.sec_capture.add_layout(capture_size_row)

        self.lbl_folder_title = QtWidgets.QLabel("Pasta de Destino:")
        self.lbl_folder_title.setProperty("class", "EyebrowLabel")
        self.sec_capture.add_widget(self.lbl_folder_title)

        self.txt_capture_dir = QtWidgets.QLineEdit()
        self.txt_capture_dir.setReadOnly(True)
        self.sec_capture.add_widget(self.txt_capture_dir)

        folder_btns = QtWidgets.QHBoxLayout()
        folder_btns.setSpacing(3)
        self.btn_browse_folder = QtWidgets.QPushButton("Browse...")
        self.btn_browse_folder.setIcon(load_hub_icon("btn_folder_browse", size=24))
        self.btn_browse_folder.setIconSize(QtCore.QSize(14, 14))
        self.btn_browse_folder.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_browse_folder.setToolTip(self._tr("tip_browse_folder", "Escolher Pasta: Define o diretório onde as capturas de viewport serão salvas no disco"))
        self.btn_browse_folder.clicked.connect(self._on_browse_capture_folder)

        self.btn_open_folder = QtWidgets.QPushButton("Abrir")
        self.btn_open_folder.setIcon(load_hub_icon("btn_folder_open", size=24))
        self.btn_open_folder.setIconSize(QtCore.QSize(14, 14))
        self.btn_open_folder.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_open_folder.setToolTip(self._tr("tip_open_folder", "Abrir Pasta: Abre a pasta de destino das capturas diretamente no Windows Explorer"))
        self.btn_open_folder.clicked.connect(self._on_open_captures_folder)

        folder_btns.addWidget(self.btn_browse_folder)
        folder_btns.addWidget(self.btn_open_folder)
        self.sec_capture.add_layout(folder_btns)

        # Filtros de Captura com CHECKBOXES NATIVOS
        self.lbl_filters = QtWidgets.QLabel("Filtros de Captura Limpa:")
        self.lbl_filters.setProperty("class", "EyebrowLabel")
        self.sec_capture.add_widget(self.lbl_filters)

        filters_grid = QtWidgets.QGridLayout()
        filters_grid.setSpacing(3)

        self.chk_hide_cameras = QtWidgets.QCheckBox("Câmeras")
        self.chk_hide_cameras.setChecked(True)
        self.chk_hide_cameras.setToolTip(self._tr("tip_chk_hide_cameras", "Ocultar todas as câmeras da viewport durante a captura"))
        self.chk_hide_lights = QtWidgets.QCheckBox("Luzes")
        self.chk_hide_lights.setChecked(True)
        self.chk_hide_lights.setToolTip(self._tr("tip_chk_hide_lights", "Ocultar todas as luzes da viewport durante a captura"))
        self.chk_hide_shapes = QtWidgets.QCheckBox("Shapes")
        self.chk_hide_shapes.setChecked(True)
        self.chk_hide_shapes.setToolTip(self._tr("tip_chk_hide_shapes", "Ocultar todas as formas e splines (Shapes) durante a captura"))
        self.chk_hide_helpers = QtWidgets.QCheckBox("Helpers")
        self.chk_hide_helpers.setChecked(True)
        self.chk_hide_helpers.setToolTip(self._tr("tip_chk_hide_helpers", "Ocultar todos os helpers, dummies e grids auxiliares durante a captura"))
        self.chk_hide_grid = QtWidgets.QCheckBox("Grid")
        self.chk_hide_grid.setChecked(True)
        self.chk_hide_grid.setToolTip(self._tr("tip_chk_hide_grid", "Ocultar a grade da viewport (Grid - tecla G) durante a captura"))
        self.chk_safe_crop = QtWidgets.QCheckBox("Safe Frame")
        self.chk_safe_crop.setChecked(True)
        self.chk_safe_crop.setToolTip(self._tr("tip_chk_safe_crop", "Recortar a imagem capturada exatamente na área do Safe Frame (proporção de render)"))
        self.chk_clipboard = QtWidgets.QCheckBox("Clipboard")
        self.chk_clipboard.setChecked(True)
        self.chk_clipboard.setToolTip(self._tr("tip_chk_clipboard", "Copiar automaticamente a imagem capturada para a área de transferência do Windows (Ctrl+V)"))
        self.chk_save_disk = QtWidgets.QCheckBox("Salvar PNG")
        self.chk_save_disk.setChecked(True)
        self.chk_save_disk.setToolTip(self._tr("tip_chk_save_disk", "Salvar arquivo da imagem capturada em disco na pasta especificada"))
        self.chk_auto_open = QtWidgets.QCheckBox("Abrir Imagem")
        self.chk_auto_open.setChecked(False)
        self.chk_auto_open.setToolTip(self._tr("tip_chk_auto_open", "Abrir a imagem capturada no visualizador padrão do Windows imediatamente após a captura"))

        self.chk_close_groups = QtWidgets.QCheckBox()
        self.chk_close_groups.setChecked(True)

        filters_grid.addWidget(self.chk_hide_cameras, 0, 0)
        filters_grid.addWidget(self.chk_hide_lights, 0, 1)
        filters_grid.addWidget(self.chk_hide_shapes, 1, 0)
        filters_grid.addWidget(self.chk_hide_helpers, 1, 1)
        filters_grid.addWidget(self.chk_hide_grid, 2, 0)
        filters_grid.addWidget(self.chk_safe_crop, 2, 1)
        filters_grid.addWidget(self.chk_clipboard, 3, 0)
        filters_grid.addWidget(self.chk_save_disk, 3, 1)
        filters_grid.addWidget(self.chk_auto_open, 4, 0, 1, 2)
        filters_grid.addWidget(self.chk_close_groups, 5, 0, 1, 2)
        self.sec_capture.add_layout(filters_grid)

        self.btn_max_vp = QtWidgets.QPushButton("Maximizar Viewport (Alt+W)")
        self.btn_max_vp.setIcon(load_hub_icon("btn_maximize_viewport", size=24))
        self.btn_max_vp.setIconSize(QtCore.QSize(15, 15))
        self.btn_max_vp.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_max_vp.setToolTip(self._tr("tip_max_vp", "Maximizar Viewport: Alterna entre tela cheia da viewport ativa e visualização em quadrantes (Alt+W)"))
        self.btn_max_vp.clicked.connect(self._on_toggle_maximize_viewport)
        self.sec_capture.add_widget(self.btn_max_vp)

        self.lbl_cam_info = QtWidgets.QLabel("Camera: N/A | Safe Frame: Ativo")
        self.lbl_cam_info.setStyleSheet("color: #888888; font-size: 9.5px;")
        self.lbl_cam_info.setWordWrap(True)
        self.sec_capture.add_widget(self.lbl_cam_info)
        self.spn_capture_long_edge.valueChanged.connect(self._refresh_scene_info)


        self.sec_objects = AccordionSection("sec_objects", "sec_09_objetos.svg", "07")
        self.accordion_sections.append(self.sec_objects)
        self.objects_camera_label = QtWidgets.QLabel()
        self.objects_camera_label.setWordWrap(True)
        self.sec_objects.add_widget(self.objects_camera_label)
        self.camera_objects_list = QtWidgets.QListWidget()
        self.camera_objects_list.setSelectionMode(QtWidgets.QAbstractItemView.ExtendedSelection)
        self.camera_objects_list.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        self.camera_objects_list.setResizeMode(QtWidgets.QListView.Adjust)
        self.camera_objects_list.setMinimumHeight(95)
        self.camera_objects_list.setMaximumHeight(155)
        self.objects_add = QtWidgets.QPushButton()
        self.objects_add.clicked.connect(lambda: self._edit_camera_objects("add"))
        self.sec_objects.add_widget(self.objects_add)
        self.sec_objects.add_widget(self.camera_objects_list)

        self.objects_reset = QtWidgets.QPushButton()
        self.objects_reset_all = QtWidgets.QPushButton()
        self.objects_remove = QtWidgets.QPushButton()
        self.objects_remove_all = QtWidgets.QPushButton()
        self.objects_reset.clicked.connect(lambda: self._edit_camera_objects("reset"))
        self.objects_reset_all.clicked.connect(lambda: self._edit_camera_objects("reset", all_objects=True))
        self.objects_remove.clicked.connect(lambda: self._edit_camera_objects("remove"))
        self.objects_remove_all.clicked.connect(lambda: self._edit_camera_objects("remove", all_objects=True))
        self.camera_objects_list.itemDoubleClicked.connect(self._select_camera_object)
        self.camera_objects_list.itemSelectionChanged.connect(self._update_camera_object_actions)
        for buttons in ((self.objects_reset, self.objects_reset_all),
                        (self.objects_remove, self.objects_remove_all)):
            row = QtWidgets.QHBoxLayout()
            for button in buttons:
                row.addWidget(button, 1)
            self.sec_objects.add_layout(row)
        self._objects_scene_selection = ()
        self._objects_selection_timer = QtCore.QTimer(self)
        self._objects_selection_timer.setInterval(150)
        self._objects_selection_timer.timeout.connect(self._poll_camera_object_selection)
        self.sec_objects.toggled.connect(self._toggle_objects_selection_monitor)
        self.scroll_layout.addWidget(self.sec_objects)

        self.sec_mirror = AccordionSection("sec_mirror", "viewport_mirror.svg", "08")
        self.accordion_sections.append(self.sec_mirror)
        self.sec_mirror.toggled.connect(self._open_viewport_mirror)
        self.scroll_layout.addWidget(self.sec_mirror)

        self.sec_capture.add_widget(self.lbl_vp_preset)
        self.sec_capture.add_layout(preset_row)
        self.accordion_sections.append(self.sec_capture)
        self.scroll_layout.addWidget(self.sec_capture)

        self._preview_resolution_timer = QtCore.QTimer(self)
        self._preview_resolution_timer.setInterval(500)
        self._preview_resolution_timer.timeout.connect(self._refresh_preview_resolution)
        self.sec_capture.toggled.connect(self._toggle_preview_resolution_poll)

        # Finaliza Scroll
        self.scroll_layout.addStretch()
        self.scroll_area.setWidget(self.scroll_widget)
        main_layout.addWidget(self.scroll_area)

        for s in self.accordion_sections:
            s.toggled.connect(lambda exp, current=s: self._on_accordion_toggled(current, exp))

        # ---------------------------------------------------------------------
        # 3. FOOTER FRAME (PÍLULA EXCLUSIVA NO AUTO-CLOSE TABS + VERSÃO + STATUS)
        # ---------------------------------------------------------------------
        self.footer_frame = QtWidgets.QFrame()
        self.footer_frame.setObjectName("FooterFrame")
        foot_layout = QtWidgets.QVBoxLayout(self.footer_frame)
        foot_layout.setContentsMargins(6, 4, 6, 4)
        foot_layout.setSpacing(3)

        # Linha superior do rodapé: Pílula Toggle Switch + Badge de Versão
        foot_top_row = QtWidgets.QHBoxLayout()
        foot_top_row.setContentsMargins(0, 0, 0, 0)
        foot_top_row.setSpacing(4)

        self.pill_auto_close_tabs = PillToggle("Auto-Close Tabs", checked=getattr(self, "_auto_close_tabs", True))
        self.pill_auto_close_tabs.setToolTip(self._tr("tip_auto_close", "Modo Acordeom: Mantém apenas uma seção aberta por vez, fechando as outras automaticamente"))
        self.pill_auto_close_tabs.toggled.connect(self._on_auto_close_toggled)
        foot_top_row.addWidget(self.pill_auto_close_tabs)
        foot_top_row.addStretch()

        self.lbl_footer_version = QtWidgets.QLabel(f"v{SCRIPT_VERSION}")
        self.lbl_footer_version.setObjectName("FooterVersionBadge")
        self.lbl_footer_version.setAlignment(QtCore.Qt.AlignCenter)
        self.lbl_footer_version.setToolTip(f"Flow AI Tools v{SCRIPT_VERSION}")

        foot_layout.addLayout(foot_top_row)

        self.lbl_status = QtWidgets.QLabel("Status: Pronto")
        self.lbl_status.setObjectName("StatusLabel")
        self.lbl_status.setWordWrap(True)
        foot_status_row = QtWidgets.QHBoxLayout()
        foot_status_row.addWidget(self.lbl_status, 1)

        foot_status_row.addWidget(self.lbl_footer_version)
        foot_layout.addLayout(foot_status_row)

        main_layout.addWidget(self.footer_frame)
        self.update_banner = UpdateBanner(self, SCRIPT_VERSION)
        foot_layout.insertWidget(0, self.update_banner)
        self.update_banner.check()
        self._build_hub_settings()

    def _build_hub_settings(self):
        self._hub_settings = FloatingToolDialog(self.parentWidget(), QtCore.Qt.Tool | QtCore.Qt.FramelessWindowHint)
        self._hub_settings.setObjectName("MainHubWindow")
        self._hub_settings.setMinimumWidth(235)
        layout = QtWidgets.QVBoxLayout(self._hub_settings)
        layout.setContentsMargins(6, 6, 6, 6)
        self._settings_header = FloatingHeader(self._hub_settings, pin=False)
        self._settings_header.subtitle.hide()
        self._dock_tool(self._hub_settings, self._settings_header)
        layout.addWidget(self._settings_header)
        form = QtWidgets.QFormLayout()
        layout.addLayout(form)

        self.lbl_hub_language = QtWidgets.QLabel()
        self.language_select = QtWidgets.QComboBox(objectName="UiScaleSelect")
        for code, name in (("pt", "Português"), ("en", "English"), ("es", "Español")):
            self.language_select.addItem(name, code)
        self.language_select.setCurrentIndex(self.language_select.findData(self.current_lang))
        self.language_select.currentIndexChanged[int].connect(
            lambda index: self._set_language(self.language_select.itemData(index))
        )
        self.lbl_hub_language.setBuddy(self.language_select)
        form.addRow(self.lbl_hub_language, self.language_select)

        self.ui_scale_select = QtWidgets.QComboBox(objectName="UiScaleSelect")
        for option in SCALE_OPTIONS:
            self.ui_scale_select.addItem("Auto" if option == "auto" else option, option)
        self.ui_scale_select.setCurrentIndex(SCALE_OPTIONS.index(self._scale_setting))
        self.ui_scale_select.activated[int].connect(self._set_scale)
        self.lbl_ui_scale = QtWidgets.QLabel()
        self.lbl_ui_scale.setBuddy(self.ui_scale_select)
        form.addRow(self.lbl_ui_scale, self.ui_scale_select)

        self.lbl_hub_theme = QtWidgets.QLabel()
        self.theme_select = QtWidgets.QComboBox(objectName="UiScaleSelect")
        self.theme_select.addItem("", "dark")
        self.theme_select.addItem("", "light")
        self.theme_select.setCurrentIndex(1 if self.current_theme == "light" else 0)
        self.theme_select.currentIndexChanged[int].connect(
            lambda index: self._set_theme(self.theme_select.itemData(index))
        )
        self.lbl_hub_theme.setBuddy(self.theme_select)
        form.addRow(self.lbl_hub_theme, self.theme_select)

        self.btn_check_updates = QtWidgets.QPushButton()
        self.btn_check_updates.setIcon(load_hub_icon("btn_check_updates", size=24))
        self.btn_check_updates.setIconSize(QtCore.QSize(12, 12))
        self.btn_check_updates.clicked.connect(self._on_check_updates)
        layout.addWidget(self.btn_check_updates)
        self.lbl_hub_support = QtWidgets.QLabel()
        self.lbl_hub_support.setProperty("class", "EyebrowLabel")
        layout.addWidget(self.lbl_hub_support)
        self.btn_feedback = QtWidgets.QPushButton()
        self.btn_report_error = QtWidgets.QPushButton()
        self.btn_feedback.clicked.connect(lambda: self._open_hub_feedback("cat_general"))
        self.btn_report_error.clicked.connect(lambda: self._open_hub_feedback("cat_bug"))
        layout.addWidget(self.btn_feedback)
        layout.addWidget(self.btn_report_error)

    def _open_hub_feedback(self, category):
        from flow_feedback_dialog import show_feedback_dialog

        show_feedback_dialog(
            self._hub_settings, tool_name="Flow AI Tools", version=SCRIPT_VERSION,
            lang=self.current_lang, theme=self.current_theme,
            accent="#3FB8AF" if self.current_theme == "dark" else "#2FA098",
            category=category,
        )

    def _toggle_hub_settings(self):
        settings = self._hub_settings
        if settings.isVisible():
            settings.close()
            return
        settings.adjustSize()
        settings.show()
        self._position_tools()
        settings.raise_()
        settings.activateWindow()

    def _update_auxiliary_appearance(self):
        self._hub_settings.setStyleSheet(get_stylesheet(self.current_theme, self.ui_scale))
        self._settings_scale.apply(self._hub_settings, self.ui_scale)
        self._settings_header.refresh_icon()
        self._hub_settings.adjustSize()
        if self._scene_camera_window:
            self._scene_camera_window.update_appearance()
        self._position_tools()

    def _translate_hub_settings(self):
        tr = self._localized
        title = tr("Configurações", "Settings", "Configuración")
        close = tr("Fechar", "Close", "Cerrar")
        self.btn_hub_settings.setToolTip(title)
        self.btn_hub_settings.setAccessibleName(title)
        self._hub_settings.setWindowTitle(title)
        self._settings_header.title.setText(title)
        self._settings_header.close_button.setAccessibleName(close)
        cameras_label = tr("Câmeras", "Cameras", "Cámaras")
        self.btn_scene_cameras.setText(f"{cameras_label} ›")
        self.btn_scene_cameras.setAccessibleName(cameras_label)
        self.lbl_hub_language.setText(tr("Idioma", "Language", "Idioma"))
        self.lbl_hub_theme.setText(tr("Tema", "Theme", "Tema"))
        self.theme_select.setItemText(0, tr("Escuro", "Dark", "Oscuro"))
        self.theme_select.setItemText(1, tr("Claro", "Light", "Claro"))
        self.btn_check_updates.setText(tr("Verificar atualizações", "Check for updates", "Buscar actualizaciones"))
        self.lbl_hub_support.setText(tr("Suporte", "Support", "Soporte"))
        self.btn_feedback.setText(tr("Enviar feedback", "Send feedback", "Enviar comentarios"))
        self.btn_report_error.setText(tr("Reportar erro", "Report a bug", "Informar de un error"))
        if self._scene_camera_window:
            self._scene_camera_window.update_appearance()

    def _toggle_scene_cameras(self, checked):
        if not checked:
            if self._scene_camera_window:
                self._scene_camera_window.close()
            return
        if self._scene_camera_window is None:
            self._scene_camera_window = SceneCameraWindow(self)
            self._dock_tool(self._scene_camera_window, self._scene_camera_window.header)
            self._scene_camera_window.finished.connect(self._on_scene_camera_window_closed)
        self._poll_scene_cameras()
        self._scene_camera_window.update_appearance()
        self._scene_camera_window.show()
        self._scene_camera_timer.start()
        self._position_tools()

    def _on_scene_camera_window_closed(self):
        self._scene_camera_timer.stop()
        self.btn_scene_cameras.setChecked(False)
        self._position_tools()

    def _poll_scene_cameras(self):
        cameras = max_bridge.get_scene_cameras_with_aspect()
        current = [self.cam_list.item(i).data(QtCore.Qt.UserRole) for i in range(self.cam_list.count())]
        if [(c["handle"], c["name"], c["aspect"]) for c in cameras] != [
                (c["handle"], c["name"], c["aspect"]) for c in current]:
            self._refresh_camera_list(cameras=cameras, activate=False)
        elif self.camera_objects_list.isVisible():
            self._refresh_camera_objects()

    # =========================================================================
    # KINETIC DRAG SCROLL (BLOQUEIO TOTAL DE ROLAGEM HORIZONTAL)
    # =========================================================================

    def _setup_drag_scroll(self):
        try:
            self.scroll_area.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
            self.scroll_area.horizontalScrollBar().setEnabled(False)
            self.scroll_area.horizontalScrollBar().setRange(0, 0)
            self.scroll_area.horizontalScrollBar().rangeChanged.connect(lambda *_: self.scroll_area.horizontalScrollBar().setRange(0, 0))
            
            scroller = QtWidgets.QScroller.scroller(self.scroll_area.viewport())
            QtWidgets.QScroller.grabGesture(self.scroll_area.viewport(), QtWidgets.QScroller.MiddleMouseButtonGesture)
            props = scroller.scrollerProperties()
            props.setScrollMetric(QtWidgets.QScrollerProperties.HorizontalOvershootPolicy, QtWidgets.QScrollerProperties.OvershootAlwaysOff)
            scroller.setScrollerProperties(props)
        except Exception:
            pass

    # =========================================================================
    # TEMAS E IDIOMAS
    # =========================================================================

    def _set_theme(self, theme):
        self.current_theme = theme
        self._translate_hub_settings()
        self._update_auxiliary_appearance()
            
        self.setStyleSheet(get_stylesheet(self.current_theme, self.ui_scale))
        self._highlight_preset_button(self.spn_aspect.value())
        self._set_status(self._tr("st_theme", f"Tema: {self.current_theme.upper()}", theme=self.current_theme.upper()))
        
        cfg = max_bridge.load_user_config()
        self.pill_auto_close_tabs.theme = self.current_theme
        self.pill_auto_close_tabs.update()
        if self._camera_settings:
            self._camera_settings.update_appearance()
        cfg["theme"] = self.current_theme
        max_bridge.save_user_config(cfg)

        if hasattr(self, "_scale_gallery_dlg") and self._scale_gallery_dlg and self._scale_gallery_dlg.isVisible():
            self._scale_gallery_dlg.set_theme(self.current_theme)

        is_dark = (self.current_theme == "dark")
        for card in [getattr(self, "card_dum_male", None), getattr(self, "card_dum_car", None),
                     getattr(self, "card_dum_sit", None), getattr(self, "card_dum_bike", None)]:
            if card:
                card.set_theme(is_dark)
        if hasattr(self, "lbl_shortcuts"):
            sc_color = "#3FB8AF" if is_dark else "#2FA098"
            self.lbl_shortcuts.setStyleSheet(
                f"font-size: 9.5px; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase; color: {sc_color}; margin-top: 5px; margin-bottom: 2px;"
            )

    def _on_auto_close_toggled(self, checked):
        self._auto_close_tabs = bool(checked)
        cfg = max_bridge.load_user_config()
        cfg["auto_close_tabs"] = self._auto_close_tabs
        max_bridge.save_user_config(cfg)

    def _set_language(self, lang_code):
        self.current_lang = lang_code
        self.retranslate_ui()
        self._set_status(self._tr("st_lang", f"Language: {lang_code.upper()}", lang=lang_code.upper()))
        
        cfg = max_bridge.load_user_config()
        cfg["language"] = lang_code
        max_bridge.save_user_config(cfg)

        if hasattr(self, "_scale_gallery_dlg") and self._scale_gallery_dlg and self._scale_gallery_dlg.isVisible():
            self._scale_gallery_dlg.set_language(lang_code)

    def retranslate_ui(self):
        t = TRANSLATIONS.get(self.current_lang, TRANSLATIONS["pt"])
        lang = self.current_lang
        
        self._translate_hub_settings()
        # Header tooltips
        self._update_window_pin_labels()
        if hasattr(self, "btn_check_updates"):
            self.btn_check_updates.setToolTip(t.get("tip_check_updates", "Verificar Atualizações: Acessar pasta no Google Drive"))
        if hasattr(self, "btn_help"):
            self.btn_help.setToolTip(t.get("tip_help", "Manual do Usuário: Acessar documentação oficial"))
        if hasattr(self, "btn_collapse"):
            if getattr(self, "_is_collapsed", False):
                self.btn_collapse.setToolTip(t.get("tip_collapse_expand", "Expandir Hub: Restaura o painel completo de ferramentas"))
            else:
                self.btn_collapse.setToolTip(t.get("tip_collapse_rollup", "Recolher Hub: Dobra a janela para economizar espaço de tela no 3ds Max"))
        if hasattr(self, "btn_close"):
            self.btn_close.setToolTip(t.get("tip_close", "Fechar o Flow AI Tools"))
        
        # Section 01: Câmera & Formato
        self.sec_mirror.update_title(self._localized("Espelho", "Mirror", "Espejo"),
                                     t.get("tip_accordion_toggle"))
        self.lbl_ui_scale.setText(self._localized("Escala UI", "UI Scale", "Escala UI"))
        scale_tip = self._localized("Escala da interface", "Interface scale", "Escala de la interfaz")
        self.ui_scale_select.setAccessibleName(scale_tip)
        self.ui_scale_select.setToolTip(scale_tip)
        self.btn_cam_from_view.setText(self._localized("Criar da vista", "Cam from View", "Cám. desde vista"))
        self.btn_cam_from_view.setToolTip(self._localized("Criar câmera Corona da vista ativa, se o Corona estiver instalado",
                                                         "Create a Corona camera from the active view when Corona is installed",
                                                         "Crear cámara Corona desde la vista activa si Corona está instalado"))
        self._sync_camera_settings()
        if self._camera_settings:
            self._camera_settings.update_appearance()
        if self._mirror_panel:
            self._mirror_panel.retranslate()
        self.sec_aspect.update_title(t["sec_aspect"], t.get("tip_accordion_toggle"))
        self.lbl_cams_title.setText(t["lbl_cam_list"])
        self.lbl_cam_name.setText(t["lbl_cam_name"])
        self.txt_cam_name.setPlaceholderText(t.get("cam_name_ph", "Selecione ou renomeie..."))
        self.txt_cam_name.setToolTip(t.get("tip_txt_cam_name", "Digite para renomear a câmera selecionada na cena"))
        self.lbl_w.setText(t["lbl_w"])
        self.lbl_h.setText(t["lbl_h"])
        self.lbl_asp.setText(t["lbl_asp"])
        self.btn_lock.setToolTip(t["lock_tip"])
        if hasattr(self, "lbl_presets"):
            self.lbl_presets.setText(t.get("aspect_presets_label", "Proporções (@aspect):"))
        self.btn_apply_to_cam.setText(t["btn_apply_cam"])
        self.btn_apply_to_cam.setToolTip(t.get("tip_apply_cam", "Aplica a proporção (aspect ratio) e a resolução configuradas à câmera ativa e ao Render Setup"))
        self.btn_ref_cams.setText(t["btn_ref_cams"])
        self.btn_ref_cams.setToolTip(t.get("tip_ref_cams", "Atualizar lista de câmeras presentes na cena"))
        if hasattr(self, "spn_width"):
            self.spn_width.setToolTip(t.get("tip_spn_width", "Largura da imagem em pixels (Render Width)"))
        if hasattr(self, "spn_height"):
            self.spn_height.setToolTip(t.get("tip_spn_height", "Altura da imagem em pixels (Render Height)"))
        if hasattr(self, "spn_aspect"):
            self.spn_aspect.setToolTip(t.get("tip_spn_aspect", "Proporção da imagem (Aspect Ratio = Largura / Altura)"))
        self.lbl_msg.setText(t.get("lbl_ready", "Pronto"))
        
        for asp_val, btn in self.preset_buttons.items():
            if asp_val in PRESET_TOOLTIPS:
                btn.setToolTip(PRESET_TOOLTIPS[asp_val].get(lang, ""))

        # Section 02: Guias de Composição
        self.sec_compguides.update_title(t["sec_compguides"], t.get("tip_accordion_toggle"))
        guide_trans_map = {
            "thirds": ("cg_thirds", "Rule of Thirds"),
            "diagonals": ("cg_diagonals", "Diagonals"),
            "golden": ("cg_golden", "Golden Ratio"),
            "triangle": ("cg_triangle", "Golden Triangle"),
            "spiral": ("cg_spiral", "Golden Spiral"),
            "cross": ("cg_cross", "Center Cross"),
            "diagthirds": ("cg_diagthirds", "Diag. Thirds"),
            "custom": ("cg_custom_grid", "Custom Grid"),
        }
        tip_fmt = t.get("guide_toggle_tip", "Ativar / Desativar {name}")
        for gid, (t_key, default_lbl) in guide_trans_map.items():
            if gid in self.comp_buttons:
                translated_label = t.get(t_key, default_lbl)
                self.comp_buttons[gid].setText(translated_label)
                self.comp_buttons[gid].setToolTip(tip_fmt.format(name=translated_label))
                if gid in self.guide_swatches:
                    self.guide_swatches[gid].setToolTip(self._tr("swatch_tip", f"Alterar cor de {translated_label}", guide=translated_label))

        self.lbl_cg_x.setText(t.get("cg_x_divs", "X:"))
        self.lbl_cg_y.setText(t.get("cg_y_divs", "Y:"))
        if hasattr(self, "spn_cg_x"):
            self.spn_cg_x.setToolTip(t.get("tip_cg_x", "Número de divisões horizontais (colunas) da grade customizada"))
        if hasattr(self, "spn_cg_y"):
            self.spn_cg_y.setToolTip(t.get("tip_cg_y", "Número de divisões verticais (linhas) da grade customizada"))
        if hasattr(self, "lbl_cg_custom"):
            self.lbl_cg_custom.setText(t.get("cg_custom", "Custom Grid:"))
        if hasattr(self, "btn_rotate_spiral"):
            self.btn_rotate_spiral.setToolTip(t.get("cg_rot_spiral", "Girar Orientação da Espiral"))
        self.btn_safe_frame.setText(t.get("cg_safe_frame", "Safe Frame"))
        self.btn_safe_frame.setToolTip(t.get("tip_safe_frame", "Ativar / Desativar Safe Frame (Shift+F) na Viewport ativa"))
        if hasattr(self, "btn_lock_viewport"):
            lock_text = t.get("cg_locked_viewport", "Travado") if self.btn_lock_viewport.isChecked() else t.get("cg_lock_viewport", "Travar")
            self.btn_lock_viewport.setText(lock_text)
            self.btn_lock_viewport.setToolTip(t.get("cg_lock_viewport_tip", "Travar guias na Viewport escolhida (permanecem sempre ativas nela e desativadas nas demais)"))
        if hasattr(self, "cmb_lock_viewport"):
            self.cmb_lock_viewport.setToolTip(t.get("cg_cmb_lock_tip", "Escolha qual viewport manter travada com as guias (Auto = Câmera/Render)"))
        if hasattr(self, "btn_hide_guides"):
            if getattr(self, "_guides_hidden", False):
                self.btn_hide_guides.setText(t.get("cg_unhide_guides", "Desocultar"))
            else:
                self.btn_hide_guides.setText(t.get("cg_hide_guides", "Ocultar"))
            self.btn_hide_guides.setToolTip(t.get("cg_hide_guides_tip", "Ocultar / Desocultar guias selecionadas na viewport sem perder a seleção"))
        self.btn_clear_guides.setText(t.get("cg_clear_guides", "Limpar"))
        self.btn_clear_guides.setToolTip(t.get("tip_clear_guides", "Limpar e desativar todas as guias de composição da viewport"))

        # Section 03: Background
        self.sec_background.update_title(t["sec_background"], t.get("tip_accordion_toggle"))
        self.lbl_panorama.setText(t["lbl_panorama_180" if self._panorama_coverage == 180 else "lbl_panorama"])
        self.txt_panorama_path.setPlaceholderText(t.get("bg_path_ph", "Selecione uma imagem..."))
        self.drop_zone_panorama.update_placeholder(t.get("drop_bg_hint", "Arraste a imagem aqui ou clique"))
        self.lbl_panorama_radius.setText(t["lbl_panorama_radius"])
        self.lbl_panorama_height.setText(t["lbl_panorama_height"])
        self.lbl_panorama_heading.setText(t["lbl_panorama_heading"])
        self.chk_bg_flip_horizontal.setText(t["chk_bg_flip_horizontal"])
        self.chk_panorama_flip_horizontal.setText(t["chk_bg_flip_horizontal"])
        self.btn_panorama_apply.setText(t["btn_panorama_apply"])
        self.btn_panorama_remove.setText(t["btn_panorama_remove"])
        self.lbl_bg_title.setText(t.get("lbl_bg_img", "Imagem de Fundo (Backdrop):"))
        self.txt_bg_path.setPlaceholderText(t.get("bg_path_ph", "Selecione uma imagem..."))
        self.txt_bg_path.setToolTip(t.get("tip_txt_bg_path", "Caminho do arquivo de imagem de fundo (Backdrop)"))
        self.btn_create_bg.setText(t.get("btn_create_bg", "Criar / Atualizar Background"))
        self.btn_create_bg.setToolTip(t.get("tip_create_bg", "Criar ou atualizar o plano de fundo 2D (Backdrop) com a proporção exata da imagem"))
        self.btn_align_cam.setText(t.get("btn_align_cam", "Alinhar à Câmera"))
        self.btn_align_cam.setToolTip(t.get("tip_align_cam", "Alinhar e enquadrar o Backdrop frontalmente à câmera ativa na distância configurada"))
        self.btn_delete_bg.setText(t.get("btn_delete_bg", "Remover Background"))
        self.btn_delete_bg.setToolTip(t.get("tip_delete_bg", "Remover plano de fundo Backdrop da cena"))
        for key, label in self._bg_plane_labels.items():
            label.setText(t[f"lbl_bg_{key}"])
        self._bg_plane_controls["distance"].setToolTip(t["tip_spn_bg_dist"])
        if hasattr(self, "drop_zone_bg"):
            self.drop_zone_bg.update_placeholder(t.get("drop_bg_hint", "Arraste a imagem aqui ou clique"))
        if hasattr(self, "btn_browse_bg"):
            self.btn_browse_bg.setToolTip(t.get("btn_browse_tip", "Escolher arquivo de imagem..."))
        if hasattr(self, "lbl_bg_info") and not self.txt_bg_path.text():
            self.lbl_bg_info.setText(t.get("bg_none", "Nenhuma imagem selecionada."))

        # Section 04: Viewport Shader
        self.sec_materials.update_title(t["sec_materials"], t.get("tip_accordion_toggle"))
        if hasattr(self, "btn_subtab_floor"):
            self.btn_subtab_floor.setText(t.get("tab_floor_3d", "Piso 3D"))
            self.btn_subtab_floor.setToolTip(t.get("tip_subtab_floor", "Piso 3D: Geração paramétrica de pisos e réguas com FloorGenerator"))
        if hasattr(self, "btn_subtab_multisub"):
            self.btn_subtab_multisub.setText(t.get("tab_multisub", "Multi-Sub"))
            self.btn_subtab_multisub.setToolTip(t.get("tip_subtab_multisub", "Multi-Sub: Criação e atribuição automática de materiais Corona MultiMap por elemento"))
        if hasattr(self, "btn_subtab_viewport"):
            self.btn_subtab_viewport.setText(t.get("tab_shader_vp", "Shader VP"))
            self.btn_subtab_viewport.setToolTip(t.get("tip_subtab_viewport", "Shader VP: Conversão leve de materiais Corona para exibição nítida na viewport"))
        if hasattr(self, "lbl_pat_select"):
            self.lbl_pat_select.setText(t.get("lbl_pat_select", "Selecione o Padrão do Piso:"))
        if hasattr(self, "btn_pat_regua"):
            self.btn_pat_regua.setText(t.get("pat_regua", "Régua"))
            self.btn_pat_regua.setToolTip(t.get("tip_pat_regua", "Padrão Régua: Tábuas corridas clássicas com offset desencontrado para pisos e decks"))
        if hasattr(self, "btn_pat_quadrado"):
            self.btn_pat_quadrado.setText(t.get("pat_quadrado", "Quadrado"))
            self.btn_pat_quadrado.setToolTip(t.get("tip_pat_quadrado", "Padrão Quadrado: Grelha alinhada ou desencontrada para porcelanatos e azulejos"))
        if hasattr(self, "btn_pat_herringbone"):
            self.btn_pat_herringbone.setText(t.get("pat_herringbone", "Espinha"))
            self.btn_pat_herringbone.setToolTip(t.get("tip_pat_herringbone", "Padrão Espinha de Peixe (Herringbone): Peças a 90° entre si em padrão zigue-zague contínuo"))
        if hasattr(self, "btn_pat_chevron"):
            self.btn_pat_chevron.setText(t.get("pat_chevron", "Chevron"))
            self.btn_pat_chevron.setToolTip(t.get("tip_pat_chevron", "Padrão Chevron: Peças cortadas a 45° alinhadas em linha contínua de ponta a ponta"))
        if hasattr(self, "btn_pat_basket"):
            self.btn_pat_basket.setText(t.get("pat_basket", "Trançado"))
            self.btn_pat_basket.setToolTip(t.get("tip_pat_basket", "Padrão Trançado (Basket Weave): Conjuntos alternados verticais e horizontais"))
        if hasattr(self, "btn_pat_hexagon"):
            self.btn_pat_hexagon.setText(t.get("pat_hexagon", "Hexágono"))
            self.btn_pat_hexagon.setToolTip(t.get("tip_pat_hexagon", "Padrão Hexagonal: Ladrilhos hexagonais colmeia para pisos e revestimentos"))
        if hasattr(self, "lbl_floor_title"):
            self.lbl_floor_title.setText(t.get("lbl_floor_title", "1. Floor Generator (Geometria):"))
        if hasattr(self, "lbl_presets_title"):
            self.lbl_presets_title.setText(t.get("lbl_presets_title", "Presets Rápidos:"))
        if hasattr(self, "lbl_floor_pat"):
            self.lbl_floor_pat.setText(t.get("lbl_floor_pat", "Padrão:"))
        if hasattr(self, "lbl_floor_len"):
            self.lbl_floor_len.setText(t.get("lbl_floor_len", "Comp. (cm):"))
        if hasattr(self, "spn_floor_len"):
            self.spn_floor_len.setToolTip(t.get("tip_floor_len", "Comprimento das peças/tábuas do piso em centímetros"))
        if hasattr(self, "lbl_floor_wid"):
            self.lbl_floor_wid.setText(t.get("lbl_floor_wid", "Larg. (cm):"))
        if hasattr(self, "spn_floor_wid"):
            self.spn_floor_wid.setToolTip(t.get("tip_floor_wid", "Largura das peças/tábuas do piso em centímetros"))
        if hasattr(self, "lbl_floor_grout"):
            self.lbl_floor_grout.setText(t.get("lbl_floor_grout", "Rejunte (cm):"))
        if hasattr(self, "spn_floor_grout"):
            self.spn_floor_grout.setToolTip(t.get("tip_floor_grout", "Espessura do rejunte/espaçamento entre peças em centímetros"))
        if hasattr(self, "lbl_floor_offset"):
            self.lbl_floor_offset.setText(t.get("lbl_floor_offset", "Offset (%):"))
        if hasattr(self, "spn_floor_offset"):
            self.spn_floor_offset.setToolTip(t.get("tip_floor_offset", "Deslocamento (amarração) entre fileiras em porcentagem"))
        if hasattr(self, "lbl_floor_extrude"):
            self.lbl_floor_extrude.setText(t.get("lbl_floor_extrude", "Extrusão (cm):"))
        if hasattr(self, "spn_floor_extrude"):
            self.spn_floor_extrude.setToolTip(t.get("tip_floor_extrude", "Altura de extrusão 3D das peças em centímetros"))
        if hasattr(self, "chk_floor_extrude"):
            self.chk_floor_extrude.setText(t.get("chk_floor_extrude", "Extrusão:"))
            self.chk_floor_extrude.setToolTip(t.get("tip_chk_floor_extrude", "Habilitar extrusão 3D e espessura real do piso"))
        if hasattr(self, "lbl_floor_bevel"):
            self.lbl_floor_bevel.setText(t.get("lbl_floor_bevel", "Chanfro (cm):"))
        if hasattr(self, "spn_floor_bevel"):
            self.spn_floor_bevel.setToolTip(t.get("tip_floor_bevel", "Tamanho do chanfro (bisel) nas bordas das peças em centímetros"))
        if hasattr(self, "chk_floor_bevel"):
            self.chk_floor_bevel.setText(t.get("chk_floor_bevel", "Chanfro:"))
            self.chk_floor_bevel.setToolTip(t.get("tip_chk_floor_bevel", "Habilitar chanfro (bisel) suave nas bordas das peças"))
        if hasattr(self, "lbl_floor_ang"):
            self.lbl_floor_ang.setText(t.get("lbl_floor_ang", "Direção (°):"))
        if hasattr(self, "spn_floor_angle"):
            self.spn_floor_angle.setToolTip(t.get("tip_floor_angle", "Ângulo de rotação da paginação do piso em graus"))
        if hasattr(self, "btn_rot_0"):
            self.btn_rot_0.setToolTip(t.get("tip_rot_0", "Girar direção para 0° (Alinhamento Horizontal)"))
        if hasattr(self, "btn_rot_45"):
            self.btn_rot_45.setToolTip(t.get("tip_rot_45", "Girar direção para 45° (Alinhamento Diagonal)"))
        if hasattr(self, "btn_rot_90"):
            self.btn_rot_90.setToolTip(t.get("tip_rot_90", "Girar direção para 90° (Alinhamento Vertical)"))
        if hasattr(self, "btn_pick_face_floor"):
            self.btn_pick_face_floor.setText(t.get("btn_pick_face_floor", "PICK FACE && GERAR"))
            self.btn_pick_face_floor.setToolTip(t.get("tip_pick_face_floor", "Clique em qualquer face na viewport (parede, forro ou piso). O HUB agrupa automaticamente faces contíguas por ângulo (By Angle 45°), faz o detach como cópia e gera o piso/revestimento na hora!"))
        if hasattr(self, "btn_target_floor"):
            self.btn_target_floor.setText(t.get("pill_target_floor", "Piso (+Z)"))
            self.btn_target_floor.setToolTip(t.get("tip_target_floor", "Modo padrão: filtra e nivela automaticamente faces voltadas para cima (+Z) em world space para pisos e lajes."))
        if hasattr(self, "btn_target_wall"):
            self.btn_target_wall.setText(t.get("pill_target_wall", "Parede"))
            self.btn_target_wall.setToolTip(t.get("tip_target_wall", "Modo Parede: agrupa todas as faces coplanares no mesmo eixo (mesmo com subdivisões/linhas)."))
        if hasattr(self, "chk_floor_hide_orig"):
            self.chk_floor_hide_orig.setText(t.get("chk_floor_hide_orig", "Ocultar piso original"))
            self.chk_floor_hide_orig.setToolTip(t.get("tip_chk_floor_hide_orig", "Oculta a malha/face original selecionada após gerar a geometria do piso"))
        if hasattr(self, "btn_generate_floor"):
            self.btn_generate_floor.setText(t.get("btn_generate_floor", "GERAR FLOOR"))
            self.btn_generate_floor.setToolTip(t.get("tip_btn_generate_floor", "Gera geometria paramétrica com FloorGenerator a partir da seleção"))

        if hasattr(self, "lbl_ms_title"):
            self.lbl_ms_title.setText(t.get("lbl_ms_title", "2. Corona Multi-Sub (Material):"))
        self.btn_ms_select_files.setText(t.get("btn_ms_select_files", "Carregar Texturas (Multi)..."))
        self.btn_ms_select_files.setToolTip(t.get("tip_ms_select_files", "Selecionar múltiplos arquivos de textura (.jpg, .png, .tif, .exr) para o Multi-Sub"))
        self.btn_ms_folder.setText(t.get("btn_ms_folder", "Pasta"))
        self.btn_ms_folder.setToolTip(t.get("tip_ms_folder", "Carregar todas as texturas contidas em uma pasta selecionada"))
        self.btn_ms_clipboard.setText(t.get("btn_ms_clipboard", "Colar"))
        self.btn_ms_clipboard.setToolTip(t.get("tip_ms_clipboard", "Colar caminhos de imagens copiados da área de transferência (Clipboard)"))
        self.btn_ms_clear.setText(t.get("btn_ms_clear", "Limpar"))
        self.btn_ms_clear.setToolTip(t.get("tip_ms_clear", "Limpar lista de texturas selecionadas"))
        self.chk_ms_filter.setText(t.get("chk_ms_filter", "Apenas Diffuse (Ignorar sufixos)"))
        self.chk_ms_filter.setToolTip(t.get("tip_chk_ms_filter", "Filtra apenas texturas de cor base/diffuse, ignorando mapas de bump, normal, rough, etc."))
        if hasattr(self, "txt_ms_suffixes"):
            self.txt_ms_suffixes.setToolTip(t.get("tip_ms_suffixes", "Sufixos ignorados no filtro de Diffuse (separados por vírgula)"))
        self.chk_ms_mbe.setText(t.get("chk_ms_mbe", "MaterialByElement (Random IDs)"))
        self.chk_ms_mbe.setToolTip(t.get("tip_chk_ms_mbe", "Aplica o modificador MaterialByElement no objeto para randomizar os IDs por peça/tábua"))
        self.chk_ms_sme.setText(t.get("chk_ms_sme", "Abrir no Slate Editor"))
        self.chk_ms_sme.setToolTip(t.get("tip_chk_ms_sme", "Abre o material gerado em uma nova aba no Slate Material Editor (SME)"))
        self.btn_create_multisub.setText(t.get("btn_create_multisub", "APLICAR MULTI-SUB"))
        self.btn_create_multisub.setToolTip(t.get("tip_create_multisub", "Criar material CoronaPhysicalMaterial com CoronaMultiMap e aplicar nos objetos selecionados"))
        if hasattr(self, "btn_floor_seed"):
            self.btn_floor_seed.setText(t.get("btn_floor_seed", "Seed"))
            self.btn_floor_seed.setToolTip(t.get("tip_floor_seed", "Randomizar Seed no FloorGenerator e MaterialByElement"))
        if hasattr(self, "lbl_ms_status"):
            if not self.selected_multisub_textures:
                self.lbl_ms_status.setText(t.get("ms_status_empty", "Nenhuma textura carregada (0)"))
            else:
                self.lbl_ms_status.setText(self._tr("ms_status_loaded", f"{len(self.selected_multisub_textures)} textura(s) carregada(s)", n=len(self.selected_multisub_textures)))

        # Section 04 Part 3: Viewport Shader
        if hasattr(self, "lbl_vp_title"):
            self.lbl_vp_title.setText(t.get("lbl_vp_title", "3. Viewport Shader (Nitrous):"))
        if hasattr(self, "btn_vp_mode_viewport"):
            self.btn_vp_mode_viewport.setText(t.get("btn_vp_mode_viewport", "VIEWPORT"))
            self.btn_vp_mode_viewport.setToolTip(t.get("tip_vp_mode_viewport", "Modo Viewport: Configuração otimizada para máxima nitidez e performance no Nitrous"))
        if hasattr(self, "btn_vp_mode_render"):
            self.btn_vp_mode_render.setText(t.get("btn_vp_mode_render", "RENDER"))
            self.btn_vp_mode_render.setToolTip(t.get("tip_vp_mode_render", "Modo Render: Mantém shading e propriedades para renderização final de alta fidelidade"))
        if hasattr(self, "btn_generate_vp_shader"):
            self.btn_generate_vp_shader.setText(t.get("btn_generate_vp_shader", "GERAR / ATUALIZAR VIEWPORT SHADER"))
            self.btn_generate_vp_shader.setToolTip(t.get("tip_generate_vp_shader", "Substitui os materiais Corona complexos por shaders leves na viewport sem perder os originais"))
        if hasattr(self, "btn_restore_vp_shader"):
            self.btn_restore_vp_shader.setText(t.get("btn_restore_vp_shader", "Restaurar Material Original"))
            self.btn_restore_vp_shader.setToolTip(t.get("tip_restore_vp_shader", "Restaura os materiais originais anteriores à conversão do Viewport Shader"))
        if hasattr(self, "lbl_vp_shader_status") and not getattr(self, "_vp_has_run", False):
            self.lbl_vp_shader_status.setText(t.get("vp_status_idle", "Selecione objetos ou nós no SME..."))

        # Section 05: Luz Indireta (LEDs)
        self.sec_led.update_title(t["sec_led"], t.get("tip_accordion_toggle"))
        if hasattr(self, "btn_pick_face_led"):
            self.btn_pick_face_led.setText(t.get("btn_pick_face_led", "Selecionar Face do Objeto (Pick)"))
            self.btn_pick_face_led.setToolTip(t.get("tip_pick_face_led", "Clique em qualquer face ou geometria na viewport para capturar o contorno como caminho do LED"))
        self.btn_pick_spline.setText(t.get("btn_pick_spline", "Escolher Spline (Pick)"))
        self.btn_pick_spline.setToolTip(t.get("tip_pick_spline", "Clique interativamente em qualquer spline ou linha na viewport para usá-la como guia do LED"))
        self.btn_use_sel_spline.setText(t.get("btn_use_sel_spline", "Usar Selecionada"))
        self.btn_use_sel_spline.setToolTip(t.get("tip_use_sel_spline", "Usar a spline atualmente selecionada na cena como caminho da fita LED"))
        if hasattr(self, "lbl_led_spline"):
            if not self.target_spline_name:
                self.lbl_led_spline.setText(t.get("led_spline_empty", "Nenhuma spline selecionada"))
            else:
                self.lbl_led_spline.setText(self._tr("led_spline_sel", f"Spline: {self.target_spline_name}", name=self.target_spline_name))
        if hasattr(self, "lbl_led_dim"):
            self.lbl_led_dim.setText(t.get("lbl_led_dim", "Ângulos & Direção:"))
        if hasattr(self, "btn_ang_planar"):
            self.btn_ang_planar.setToolTip(t.get("ang_planar_tip", "Planar (0°)"))
        if hasattr(self, "btn_ang_down"):
            self.btn_ang_down.setToolTip(t.get("ang_down_tip", "Para Baixo (-90°)"))
        if hasattr(self, "btn_ang_up"):
            self.btn_ang_up.setToolTip(t.get("ang_up_tip", "Para Cima (+90°)") )
        if hasattr(self, "btn_ang_inward"):
            self.btn_ang_inward.setToolTip(t.get("ang_inward_tip", "Para Dentro (180°)"))
        if hasattr(self, "btn_led_flip_dir"):
            self.btn_led_flip_dir.setToolTip(t.get("tip_led_flip_dir", "Inverte a direção dos vértices e a orientação da luz LED (MirrorXZ)"))
        if hasattr(self, "lbl_ang"):
            self.lbl_ang.setText(t.get("lbl_ang", "Ângulo:"))
        if hasattr(self, "spn_led_angle"):
            self.spn_led_angle.setToolTip(t.get("tip_led_angle", "Ângulo de projeção do plano de LED em graus"))
        if hasattr(self, "lbl_reach"):
            self.lbl_reach.setText(t.get("lbl_reach", "Alcance:"))
        if hasattr(self, "spn_led_reach"):
            self.spn_led_reach.setToolTip(t.get("tip_led_reach", "Alcance (largura) da projeção da luz LED em centímetros"))
        if hasattr(self, "lbl_zoff"):
            self.lbl_zoff.setText(t.get("lbl_zoff", "Offset Z:"))
        if hasattr(self, "spn_led_z_off"):
            self.spn_led_z_off.setToolTip(t.get("tip_led_z_off", "Deslocamento vertical (Offset Z) da fita LED em centímetros"))
        self.chk_led_flip_uv.setText(t.get("chk_led_flip_uv", "Inverter Degradê (Flip UV)"))
        self.chk_led_flip_uv.setToolTip(t.get("tip_chk_led_flip_uv", "Inverte a direção do degradê de luz na fita LED (inverte eixo V da textura)"))
        if hasattr(self, "lbl_led_prof"):
            self.lbl_led_prof.setText(t.get("lbl_led_prof", "Perfil de Falloff (Degradê):"))
        if hasattr(self, "cmb_led_profile"):
            self.cmb_led_profile.setToolTip(t.get("tip_led_profile", "Perfil de degradê/falloff aplicado à transparência da luz LED"))
        if hasattr(self, "btn_browse_led_png"):
            self.btn_browse_led_png.setText(t.get("btn_browse_led_png", "Escolher PNG..."))
            self.btn_browse_led_png.setToolTip(t.get("tip_browse_led_png", "Escolher arquivo de imagem PNG com perfil personalizado de degradê/falloff"))
        if hasattr(self, "txt_led_custom_png"):
            self.txt_led_custom_png.setPlaceholderText(t.get("led_png_ph", "Caminho do PNG..."))
            self.txt_led_custom_png.setToolTip(t.get("tip_led_custom_png", "Caminho da imagem PNG customizada para o perfil de falloff do LED"))
        self.chk_led_live.setText(t.get("chk_led_live", "Live Viewport Preview"))
        self.chk_led_live.setToolTip(t.get("tip_chk_led_live", "Atualiza em tempo real a geometria e visualização do LED conforme os parâmetros são ajustados"))
        self.btn_generate_led.setText(t.get("btn_generate_led", "GERAR VIEWPORT LED"))
        self.btn_generate_led.setToolTip(t.get("tip_generate_led", "Gerar plano de emissão de LED ao longo da spline com shader e falloff configurados"))
        if hasattr(self, "btn_new_led"):
            self.btn_new_led.setText(t.get("btn_new_led", "Novo LED"))
            self.btn_new_led.setToolTip(t.get("tip_new_led", "Finaliza o processo atual e limpa a seleção para iniciar uma nova fita LED"))
        self.btn_remove_led.setText(t.get("btn_remove_led", "Remover LED Effect"))
        self.btn_remove_led.setToolTip(t.get("tip_remove_led", "Remover a fita LED selecionada ou todas as fitas da layer _AI_LED_Effects"))

        # Section 06: Escala Humana
        self.sec_dummies.update_title(t["sec_dummies"], t.get("tip_accordion_toggle"))
        self.lbl_dummy_sub.setText(t["dummy_tip"])
        self.btn_pick_floor.setText(t["btn_pick_floor"])
        self.btn_pick_floor.setToolTip(t.get("tip_pick_floor", "Escolher Piso: Clique em qualquer superfície na viewport para medir a cota Z exata."))
        self.btn_use_sel_floor.setText(t["btn_use_sel_floor"])
        self.btn_use_sel_floor.setToolTip(t.get("tip_use_sel_floor", "Usar Selecionado: Lê a cota Z inferior da geometria atualmente selecionada."))
        self.lbl_fz.setText(t["lbl_floor_z"])
        if hasattr(self, "spn_floor_z"):
            self.spn_floor_z.setToolTip(t.get("tip_spn_floor_z", "Cota Z de referência do piso (em metros) para posicionamento das escalas"))
        self.btn_snap_floor.setText(t["btn_snap_floor"])
        self.btn_snap_floor.setToolTip(t.get("tip_snap_floor", "Nivelar: Ajusta a sola dos pés dos manequins selecionados na altura do piso Z, mantendo o corpo perfeitamente vertical."))
        self._refresh_floor_label()
        if hasattr(self, "lbl_shortcuts"):
            self.lbl_shortcuts.setText(t.get("lbl_shortcuts", "ATALHOS MAIS USADOS:"))
        if hasattr(self, "lbl_drag_hint_pill"):
            self.lbl_drag_hint_pill.setText(t.get("drag_hint_pill", "⇄ Dica: Arraste o card direto para a viewport"))
            self.lbl_drag_hint_pill.setToolTip(t.get("tip_drag_hint_pill", "Arraste qualquer card diretamente sobre superfícies, calçadas ou rampas na viewport para posicionar a pessoa de pé no solo."))
        if hasattr(self, "card_dum_male"):
            self.card_dum_male.set_localized_text(t.get("short_man_standing", "Homem em Pé"), "1.79m")
            self.card_dum_male.setToolTip(t.get("card_male_tip", "Homem em Pé (1.79m): Clique para inserir/substituir ou arraste para a viewport."))
        if hasattr(self, "card_dum_car"):
            self.card_dum_car.set_localized_text(t.get("short_car_sedan", "Sedan Executivo"), "4.85m")
            self.card_dum_car.setToolTip(t.get("card_car_tip", "Sedan Executivo (4.85m): Clique para inserir/substituir ou arraste para a viewport."))
        if hasattr(self, "card_dum_sit"):
            self.card_dum_sit.set_localized_text(t.get("short_man_laptop", "Homem c/ Laptop"), "1.30m")
            self.card_dum_sit.setToolTip(t.get("card_sit_tip", "Homem Sentado c/ Laptop (1.30m): Clique para inserir/substituir ou arraste para a viewport."))
        if hasattr(self, "card_dum_bike"):
            self.card_dum_bike.set_localized_text(t.get("short_cyclist", "Ciclista"), "1.65m")
            self.card_dum_bike.setToolTip(t.get("card_bike_tip", "Ciclista (1.65m): Clique para inserir/substituir ou arraste para a viewport."))
        if hasattr(self, "btn_open_gallery"):
            self.btn_open_gallery.setText(t.get("btn_open_gallery", "Catálogo de Assets (76) ↗"))
            self.btn_open_gallery.setToolTip(t.get("tip_open_gallery", "Abrir Catálogo de Assets: Navegue pelos 50 placeholders com filtros e busca."))
        if hasattr(self, "btn_dum_random"):
            self.btn_dum_random.setText(t.get("btn_random", "Sortear"))
            self.btn_dum_random.setToolTip(t.get("tip_dum_random", "Sortear Manequim: Insere ou substitui aleatoriamente uma das 33 escalas no solo."))
        if hasattr(self, "btn_dum_cam"):
            self.btn_dum_cam.setText(t.get("btn_cam_align", "Câmera"))
            self.btn_dum_cam.setToolTip(t.get("tip_dum_cam", "Alinhar à Câmera: Gira a pessoa selecionada de frente para a câmera ativa na viewport."))
        self.btn_dum_del.setText(t["btn_del_dummies"])
        self.btn_dum_del.setToolTip(t.get("tip_dum_del", "Limpar Manequins: Remove todos os objetos de escala da layer _AI_Reference_Dummies."))
        
        # Section 07: Captura Limpa
        self.sec_objects.update_title(self._localized("Objetos", "Objects", "Objetos"), t.get("tip_accordion_toggle"))
        self.objects_add.setText(self._localized("Adicionar seleção", "Add selection", "Añadir selección"))
        self.objects_reset.setText(self._localized("Restaurar seleção", "Restore selected", "Restaurar selección"))
        self.objects_reset_all.setText(self._localized("Restaurar todos", "Restore all", "Restaurar todos"))
        self.objects_remove.setText(self._localized("Remover seleção", "Remove selected", "Quitar selección"))
        self.objects_remove_all.setText(self._localized("Remover todos", "Remove all", "Quitar todos"))
        self._refresh_camera_objects()

        self.sec_capture.update_title(t["sec_capture"], t.get("tip_accordion_toggle"))
        if hasattr(self, "lbl_vp_preset"):
            self.lbl_vp_preset.setText(t.get("lbl_vp_preset", "Preset de Viewport (.json):"))
        if hasattr(self, "txt_active_preset") and not self.txt_active_preset.toolTip():
            self.txt_active_preset.setToolTip(t.get("tip_active_preset_empty", "Nenhum preset de viewport (.json) carregado"))
        if hasattr(self, "btn_load_preset"):
            self.btn_load_preset.setText(t.get("btn_load_preset", "Carregar Preset"))
            self.btn_load_preset.setToolTip(t.get("tip_load_preset", "Carregar arquivo .json de Preset de Viewport e aplicar na cena"))
        if hasattr(self, "btn_apply_preset"):
            self.btn_apply_preset.setText(t.get("btn_apply_preset", "Aplicar"))
            self.btn_apply_preset.setToolTip(t.get("tip_apply_preset", "Reaplicar o preset na viewport ativa"))
        self.btn_capture.setText(t["btn_capture"])
        self.btn_capture.setToolTip(t.get("tip_capture", "Oculta automaticamente elementos auxiliares, aplica enquadramento seguro e captura o viewport em alta definição"))
        if hasattr(self, "btn_quick_capture"):
            self.btn_quick_capture.setText(t.get("btn_quick_capture", "Capturar"))
            self.btn_quick_capture.setToolTip(t.get("tip_quick_capture", "Captura rápida da viewport limpa em alta resolução (1 clique)"))
        self.lbl_capture_texture_size.setText(t["lbl_capture_texture_size"])
        self.cmb_capture_texture_size.setAccessibleName(t["lbl_capture_texture_size"])
        self.btn_capture_refresh_textures.setText(t["btn_capture_refresh_textures"])
        self.btn_capture_refresh_textures.setToolTip(t["tip_capture_refresh_textures"])
        self.lbl_capture_long_edge.setText(t["lbl_capture_long_edge"])
        self.spn_capture_long_edge.setAccessibleName(t["lbl_capture_long_edge"])
        self._refresh_preview_resolution()
        self.lbl_folder_title.setText(t["lbl_dest_folder"])
        if hasattr(self, "txt_capture_dir"):
            self.txt_capture_dir.setToolTip(t.get("tip_txt_capture_dir", "Pasta de destino onde as capturas de viewport serão salvas"))
        self.btn_browse_folder.setText(t["btn_browse"])
        self.btn_browse_folder.setToolTip(t.get("tip_browse_folder", "Selecionar pasta de destino para salvar as capturas de viewport"))
        self.btn_open_folder.setText(t["btn_open"])
        self.btn_open_folder.setToolTip(t.get("tip_open_folder", "Abrir a pasta de destino das capturas no Windows Explorer"))
        self.lbl_filters.setText(t["lbl_filters"])
        self.chk_hide_cameras.setText(t["chk_hide_cams"])
        self.chk_hide_cameras.setToolTip(t.get("tip_chk_hide_cameras", "Ocultar todas as câmeras da viewport durante a captura"))
        self.chk_hide_lights.setText(t["chk_hide_lights"])
        self.chk_hide_lights.setToolTip(t.get("tip_chk_hide_lights", "Ocultar todas as luzes da viewport durante a captura"))
        self.chk_hide_shapes.setText(t["chk_hide_shapes"])
        self.chk_hide_shapes.setToolTip(t.get("tip_chk_hide_shapes", "Ocultar todas as formas e splines (Shapes) durante a captura"))
        self.chk_hide_helpers.setText(t["chk_hide_helpers"])
        self.chk_hide_helpers.setToolTip(t.get("tip_chk_hide_helpers", "Ocultar todos os helpers, dummies e grids auxiliares durante a captura"))
        self.chk_hide_grid.setText(t["chk_hide_grid"])
        self.chk_hide_grid.setToolTip(t.get("tip_chk_hide_grid", "Ocultar a grade da viewport (Grid - tecla G) durante a captura"))
        self.chk_safe_crop.setText(t["chk_safe_crop"])
        self.chk_safe_crop.setToolTip(t.get("tip_chk_safe_crop", "Recortar a imagem capturada exatamente na área do Safe Frame (proporção de render)"))
        self.chk_clipboard.setText(t["chk_clipboard"])
        self.chk_clipboard.setToolTip(t.get("tip_chk_clipboard", "Copiar automaticamente a imagem capturada para a área de transferência do Windows (Ctrl+V)"))
        self.chk_save_disk.setText(t["chk_save_disk"])
        self.chk_save_disk.setToolTip(t.get("tip_chk_save_disk", "Salvar arquivo da imagem capturada em disco na pasta especificada"))
        self.chk_close_groups.setText(t["chk_close_groups"])
        self.chk_close_groups.setToolTip(t["tip_close_groups"])
        self.chk_auto_open.setText(t["chk_auto_open"])
        self.chk_auto_open.setToolTip(t.get("tip_chk_auto_open", "Abrir a imagem capturada no visualizador padrão do Windows imediatamente após a captura"))
        self.btn_max_vp.setText(t["btn_max_vp"])
        self.btn_max_vp.setToolTip(t.get("tip_max_vp", "Alternar maximização da viewport ativa em tela cheia (Alt+W)"))
        self._refresh_scene_info()

        # Footer
        self.pill_auto_close_tabs.setText(t["chk_auto_close"])
        self.pill_auto_close_tabs.setToolTip(t.get("tip_auto_close", "Modo Acordeom: Mantém apenas uma seção aberta por vez, fechando as outras automaticamente"))
        self._set_status(t.get("st_ready", "Pronto"))

    def _toggle_preview_resolution_poll(self, expanded):
        if expanded:
            self._refresh_preview_resolution()
            self._preview_resolution_timer.start()
        else:
            self._preview_resolution_timer.stop()

    def _refresh_preview_resolution(self):
        try:
            width, height = max_bridge.get_capture_output_size()
        except Exception:
            return
        field = self.spn_capture_long_edge
        label = f"{max(width, height)} px"
        if field.specialValueText() != label:
            field.setSpecialValueText(label)
        tip = self._localized(
            "Segue a resolução atual da cena. Use 0 para voltar ao automático.",
            "Follows the current scene resolution. Enter 0 to return to automatic.",
            "Sigue la resolución actual de la escena. Usa 0 para volver al modo automático.",
        ) if field.value() == 0 else self._localized(
            "Tamanho fixo para a prévia. Use 0 para voltar ao automático.",
            "Fixed preview size. Enter 0 to return to automatic.",
            "Tamaño fijo de vista previa. Usa 0 para volver al modo automático.",
        )
        if field.toolTip() != tip:
            field.setToolTip(tip)

    def _refresh_scene_info(self):
        self._refresh_preview_resolution()
        self._refresh_capture_texture_size()
        try:
            cam = max_bridge.rt.viewport.getCamera()
            free_word = self._tr("cam_info_free", "Livre (Viewport)")
            cam_name = cam.name if cam else free_word
            rw, rh = max_bridge.get_capture_output_size(self.spn_capture_long_edge.value())
            aspect = float(rw) / float(rh)
            self.lbl_cam_info.setText(self._tr("cam_info_fmt", f"Camera: {cam_name} | {rw}x{rh} (Aspect: {aspect:.3f})", name=cam_name, w=rw, h=rh, aspect=aspect))

            # Sincroniza dinamicamente a pasta padrão de captura com a pasta do arquivo .max
            if hasattr(self, "txt_capture_dir") and not getattr(self, "_has_custom_capture_dir", False):
                cur_def_dir = max_bridge.get_default_capture_output_dir()
                if cur_def_dir and self.txt_capture_dir.text() != cur_def_dir:
                    self.txt_capture_dir.setText(cur_def_dir)
        except Exception:
            pass

    def _refresh_floor_label(self):
        z = self.spn_floor_z.value() if hasattr(self, "spn_floor_z") else 0.0
        node = getattr(self, "_last_floor_node", None)
        if node:
            self.lbl_floor_detected.setText(self._tr("floor_detected_fmt", f"Piso ({node}): Z = {z:.1f} cm", node=node, z=z))
        else:
            self.lbl_floor_detected.setText(self._tr("floor_default", "Piso: Padrão (Z = 0.0 cm)"))

    # =========================================================================
    # ASPECTO & RESOLUÇÃO
    # =========================================================================

    def _camera_object_key(self):
        item = self.cam_list.currentItem()
        return str(item.data(QtCore.Qt.UserRole)["handle"]) if item else None

    def _scene_object_selection(self):
        rt = max_bridge.rt
        return tuple(dict.fromkeys(
            camera_objects.node_key(camera_objects.group_root(node))
            for node in rt.selection
            if rt.isValidNode(node) and rt.superClassOf(node) != rt.camera
            and not rt.isKindOf(node, rt.TargetObject)
        ))

    def _toggle_objects_selection_monitor(self, expanded):
        if expanded:
            self._poll_camera_object_selection()
            self._refresh_camera_objects()
            self._objects_selection_timer.start()
        else:
            self._objects_selection_timer.stop()

    def _poll_camera_object_selection(self):
        selection = self._scene_object_selection()
        if selection != self._objects_scene_selection:
            self._objects_scene_selection = selection
            self.camera_objects_list.clearSelection()
        self._update_camera_object_actions()

    def _camera_object_targets(self, tracked_keys):
        listed = [item.data(QtCore.Qt.UserRole) for item in self.camera_objects_list.selectedItems()]
        return [key for key in (listed or self._objects_scene_selection) if key in tracked_keys]

    def _update_camera_object_actions(self):
        has_camera = self._camera_object_key() is not None
        tracked = {self.camera_objects_list.item(i).data(QtCore.Qt.UserRole)
                   for i in range(self.camera_objects_list.count())}
        self.objects_add.setEnabled(has_camera and bool(set(self._objects_scene_selection) - tracked))
        enabled = has_camera and bool(self._camera_object_targets(tracked))
        self.objects_reset.setEnabled(enabled)
        self.objects_remove.setEnabled(enabled)
        self.objects_reset_all.setEnabled(has_camera and bool(tracked))
        self.objects_remove_all.setEnabled(has_camera and bool(tracked))

    def _refresh_camera_objects(self, data=None):
        item = self.cam_list.currentItem()
        camera_name = item.data(QtCore.Qt.UserRole)["name"] if item else ""
        self.objects_camera_label.setText(camera_name or self._localized(
            "Selecione uma câmera.", "Select a camera.", "Selecciona una cámara."))
        try:
            data = camera_objects.load() if data is None else data
            states = data["cameras"].get(self._camera_object_key(), {})
            rows = []
            for key, state in states.items():
                node = camera_objects.find_node(key)
                if node is not None:
                    rows.append((key, node.name, state["hidden"]))
        except (RuntimeError, ValueError, KeyError, TypeError) as exc:
            self._set_status(str(exc), is_error=True)
            rows = []
        widget = self.camera_objects_list
        existing = [widget.item(i).data(QtCore.Qt.UserRole) for i in range(widget.count())]
        if [key for key, _, _ in rows] != existing:
            selected = {item.data(QtCore.Qt.UserRole) for item in widget.selectedItems()}
            widget.clear()
            for key, _, _ in rows:
                item = QtWidgets.QListWidgetItem()
                item.setData(QtCore.Qt.UserRole, key)
                widget.addItem(item)
                widget.setItemWidget(item, CameraObjectRow(self, key))
                item.setSelected(key in selected)
        for index, (_, name, hidden) in enumerate(rows):
            item = widget.item(index)
            row = widget.itemWidget(item)
            row.update_state(self, name, hidden)
            item.setData(QtCore.Qt.AccessibleTextRole, name)
            item.setSizeHint(row.sizeHint())
        self._update_camera_object_actions()

    def _select_camera_object(self, row):
        node = camera_objects.find_node(row.data(QtCore.Qt.UserRole))
        if node is not None:
            max_bridge.rt.select(node)

    def _edit_camera_objects(self, action, object_key=None, *, all_objects=False):
        camera_key = self._camera_object_key()
        if camera_key is None:
            return
        try:
            data = camera_objects.load()
            states = data["cameras"].setdefault(camera_key, {})
            self._poll_camera_object_selection()
            if action == "add":
                keys = [key for key in self._objects_scene_selection if key not in states]
            elif all_objects:
                keys = list(states)
            elif object_key is not None:
                keys = [object_key] if object_key in states else []
            else:
                keys = self._camera_object_targets(states)
            if action != "remove":
                keys = [key for key in keys if camera_objects.find_node(key) is not None]
            if not keys:
                self._set_status(self._localized("Selecione objetos.", "Select objects.", "Selecciona objetos."))
                return

            affected = {}
            for key in keys:
                if action == "add":
                    current = camera_objects.tracking_snapshot(camera_objects.find_node(key))
                    data["base"].setdefault(key, current)
                    states.setdefault(key, current.copy())
                elif action == "pin":
                    states[key]["transform"] = camera_objects.snapshot(camera_objects.find_node(key))["transform"]
                elif action == "reset":
                    original = data["base"][key]["transform"]
                    states[key]["transform"] = original
                    affected[key] = {"transform": original}
                elif action == "remove":
                    states.pop(key, None)
                    affected[key] = data["base"][key]
                elif action == "toggle":
                    states[key]["hidden"] = not states[key]["hidden"]
                    affected[key] = {
                        "hidden": states[key]["hidden"],
                        "member_visibility": data["base"][key].get("member_visibility", {}),
                    }

            if not states:
                data["cameras"].pop(camera_key)
            if action == "remove":
                for key in affected:
                    if not any(key in saved for saved in data["cameras"].values()):
                        del data["base"][key]
            camera_objects.apply({"base": affected, "cameras": {}}, camera_key, save_data=data)
            self._refresh_camera_objects(data)
            self._set_status(self._localized("Estado salvo para a câmera.", "Camera state saved.", "Estado guardado para la cámara."))
        except (RuntimeError, ValueError, KeyError, TypeError) as exc:
            self._refresh_camera_objects()
            self._set_status(str(exc), is_error=True)

    def _refresh_camera_list(self, *, cameras=None, activate=True):
        previous = self.cam_list.currentItem()
        previous_handle = previous.data(QtCore.Qt.UserRole)["handle"] if previous else None
        self.cam_list.clear()
        cams = max_bridge.get_scene_cameras_with_aspect() if cameras is None else cameras
        active_idx = -1
        active_cam = max_bridge.rt.viewport.getCamera()
        active_handle = int(active_cam.handle) if active_cam else None

        for idx, c in enumerate(cams):
            item_text = f"{c['name']}  ({c['aspect']:.3f})"
            item = QtWidgets.QListWidgetItem(item_text)
            item.setToolTip(item_text)
            item.setData(QtCore.Qt.UserRole, c)
            self.cam_list.addItem(item)
            if c["handle"] == active_handle:
                active_idx = idx

        self._scale_camera_list()
        if self._scene_camera_window:
            self._scene_camera_window.fit_rows()
        if active_idx < 0 and not activate:
            active_idx = next((i for i, camera in enumerate(cams) if camera["handle"] == previous_handle), -1)
        if active_idx >= 0:
            self.cam_list.setCurrentRow(active_idx)
            self._on_cam_list_clicked(self.cam_list.item(active_idx), activate=activate, apply_objects=False)
        elif cams:
            self.cam_list.setCurrentRow(0)
            self._on_cam_list_clicked(self.cam_list.item(0), activate=False)
        else:
            self.txt_cam_name.setText("")
            self._refresh_camera_objects()
            self._sync_camera_settings()
            self._set_status(self._tr("st_no_cams", "Nenhuma câmera encontrada na cena."))

    def _on_cam_list_clicked(self, item, activate=True, apply_objects=True):
        if not item:
            return
        self.cam_list.setCurrentItem(item)
        self._refresh_camera_objects()
        data = item.data(QtCore.Qt.UserRole)
        cam_name = data.get("name", "")
        self.txt_cam_name.blockSignals(True)
        self.txt_cam_name.setText(cam_name)
        self.txt_cam_name.blockSignals(False)

        if not activate:
            self._sync_camera_settings()
            return
        result = max_bridge.select_and_set_active_camera(cam_name, handle=data.get("handle"))
        if not result.get("success"):
            self._set_status(str(result.get("error")), is_error=True)
            return

        asp = data.get("aspect", 1.778)
        self.spn_aspect.blockSignals(True)
        self.spn_aspect.setValue(asp)
        self.spn_aspect.blockSignals(False)

        w = self.spn_width.value()
        new_h = int(round(w / asp))
        self.spn_height.blockSignals(True)
        self.spn_height.setValue(new_h)
        self.spn_height.blockSignals(False)

        self._highlight_preset_button(asp)
        self._apply_render_resolution_live()
        self._set_status(self._tr("st_active_cam", f"Câmera ativa: {cam_name} | Proporção: {asp:.3f}", name=cam_name, aspect=asp))
        self._refresh_scene_info()
        max_bridge.refresh_comp_guides()
        self._sync_camera_settings()
        if apply_objects:
            try:
                camera_objects.apply(camera_objects.load(), str(data["handle"]))
            except (RuntimeError, ValueError, KeyError, TypeError) as exc:
                self._set_status(str(exc), is_error=True)

    def _on_cam_name_edited(self, new_text):
        new_name = new_text.strip()
        if not new_name:
            return
        cur_item = self.cam_list.currentItem()
        if not cur_item:
            return
        data = cur_item.data(QtCore.Qt.UserRole)
        old_name = data.get("name", "")
        if old_name == new_name:
            return

        res = max_bridge.rename_camera(old_name, new_name)
        if res.get("success"):
            data["name"] = new_name
            cur_item.setData(QtCore.Qt.UserRole, data)
            self._sync_camera_settings()
            cur_item.setText(f"{new_name}  ({data.get('aspect', 1.778):.3f})")
            cur_item.setToolTip(cur_item.text())
            self._set_status(self._tr("st_cam_renamed", f"Câmera renomeada para '{new_name}'", name=new_name))
        else:
            self._set_status(self._tr("st_cam_rename_err", f"Erro ao renomear: {res.get('error')}", err=res.get("error")), is_error=True)

    def _on_aspect_preset_clicked(self, aspect_val):
        self.spn_aspect.blockSignals(True)
        self.spn_aspect.setValue(aspect_val)
        self.spn_aspect.blockSignals(False)

        w = self.spn_width.value()
        new_h = int(round(w / aspect_val))
        self.spn_height.blockSignals(True)
        self.spn_height.setValue(new_h)
        self.spn_height.blockSignals(False)

        self._highlight_preset_button(aspect_val)
        self._apply_render_resolution_live()

        active_cam = max_bridge.rt.viewport.getCamera()
        if active_cam:
            cam_name = active_cam.name
            cur_w = self.spn_width.value()
            cur_h = self.spn_height.value()
            max_bridge.set_camera_aspect(cam_name, aspect_val, width=cur_w, height=cur_h)
            
            cur_item = self.cam_list.currentItem()
            if cur_item:
                data = cur_item.data(QtCore.Qt.UserRole)
                data["aspect"] = aspect_val
                new_display_name = max_bridge.rt.viewport.getCamera().name
                data["name"] = new_display_name
                cur_item.setData(QtCore.Qt.UserRole, data)
                cur_item.setText(f"{new_display_name}  ({aspect_val:.3f})")
                self.txt_cam_name.blockSignals(True)
                self.txt_cam_name.setText(new_display_name)
                self.txt_cam_name.blockSignals(False)

            self._set_status(self._tr("st_aspect_applied", f"Aspecto {aspect_val:.3f} aplicado à câmera '{cam_name}' e ao Render Setup ({cur_w}x{cur_h})!", aspect=aspect_val, name=cam_name, w=cur_w, h=cur_h))
        else:
            self._set_status(self._tr("st_aspect_setup", f"Aspecto {aspect_val:.3f} aplicado ao Render Setup!", aspect=aspect_val))

        self._refresh_scene_info()

    def _on_apply_active_cam_clicked(self):
        cur_item = self.cam_list.currentItem()
        cam_name = ""
        if cur_item:
            cam_name = cur_item.data(QtCore.Qt.UserRole).get("name", "")
        if not cam_name:
            active_cam = max_bridge.rt.viewport.getCamera()
            if active_cam:
                cam_name = active_cam.name

        if not cam_name:
            self._set_status(self._tr("st_no_cam_to_apply", "Nenhuma câmera selecionada para aplicar."), is_error=True)
            return

        aspect_val = self.spn_aspect.value()
        w = self.spn_width.value()
        h = self.spn_height.value()
        
        res = max_bridge.set_camera_aspect(cam_name, aspect_val, width=w, height=h)
        if res.get("success"):
            new_name = res.get("new_name", cam_name)
            self._set_status(self._tr("st_aspect_fixed", f"Aspecto {aspect_val:.3f} fixado na câmera '{new_name}'!", aspect=aspect_val, name=new_name))
            self._refresh_camera_list()
        else:
            self._set_status(self._tr("st_error_fmt", f"Erro: {res.get('error')}", err=res.get('error')), is_error=True)

    def _on_width_changed(self, new_w):
        if self.btn_lock.isChecked():
            asp = self.spn_aspect.value()
            if asp > 0:
                new_h = int(round(new_w / asp))
                self.spn_height.blockSignals(True)
                self.spn_height.setValue(new_h)
                self.spn_height.blockSignals(False)
        else:
            h = self.spn_height.value()
            if h > 0:
                new_asp = float(new_w) / float(h)
                self.spn_aspect.blockSignals(True)
                self.spn_aspect.setValue(new_asp)
                self.spn_aspect.blockSignals(False)
                self._highlight_preset_button(new_asp)
        self._apply_render_resolution_live()

    def _on_height_changed(self, new_h):
        if self.btn_lock.isChecked():
            asp = self.spn_aspect.value()
            if asp > 0:
                new_w = int(round(new_h * asp))
                self.spn_width.blockSignals(True)
                self.spn_width.setValue(new_w)
                self.spn_width.blockSignals(False)
        else:
            w = self.spn_width.value()
            if new_h > 0:
                new_asp = float(w) / float(new_h)
                self.spn_aspect.blockSignals(True)
                self.spn_aspect.setValue(new_asp)
                self.spn_aspect.blockSignals(False)
                self._highlight_preset_button(new_asp)
        self._apply_render_resolution_live()

    def _on_aspect_changed(self, new_asp):
        if new_asp <= 0:
            return
        w = self.spn_width.value()
        new_h = int(round(w / new_asp))
        self.spn_height.blockSignals(True)
        self.spn_height.setValue(new_h)
        self.spn_height.blockSignals(False)
        self._highlight_preset_button(new_asp)
        self._apply_render_resolution_live()

    def _apply_render_resolution_live(self):
        w = self.spn_width.value()
        h = self.spn_height.value()
        max_bridge.set_render_output_size(w, h)
        active_cam = max_bridge.rt.viewport.getCamera()
        if active_cam:
            try:
                active_cam.aspect = float(w) / float(h)
            except Exception:
                pass
        max_bridge.rt.displaySafeFrames = True
        self._refresh_scene_info()
        max_bridge.refresh_comp_guides()

    def _highlight_preset_button(self, aspect_val):
        target = round(aspect_val, 3)
        for asp, btn in self.preset_buttons.items():
            btn.setChecked(abs(asp - target) < 0.015)

    # =========================================================================
    # CAPTURA DE VIEWPORT
    # =========================================================================

    def _refresh_capture_texture_size(self):
        combo = self.cmb_capture_texture_size
        try:
            settings = max_bridge.rt.NitrousGraphicsManager.GetActiveViewportSetting()
            size = int(settings.TextureSizeLimit)
        except Exception:
            combo.setCurrentIndex(-1)
            combo.setEnabled(False)
            self.btn_capture_refresh_textures.setEnabled(False)
            return

        index = combo.findData(size)
        if index == -1:
            combo.addItem(f"{size} px", size)
            index = combo.count() - 1
        combo.setCurrentIndex(index)
        combo.setEnabled(True)
        self.btn_capture_refresh_textures.setEnabled(True)

    def _apply_capture_texture_size(self):
        size = self.cmb_capture_texture_size.currentData()
        if size is None:
            return

        rt = max_bridge.rt
        try:
            settings = rt.NitrousGraphicsManager.GetActiveViewportSetting()
            settings.TextureSizeLimit = size
            if int(settings.TextureSizeLimit) != size:
                raise RuntimeError(f"Texture Maps: {settings.TextureSizeLimit} px")
            # Reload file-backed maps, including background and mirror previews.
            rt.execute("""
                with redraw off (
                    for texture in (getClassInstances BitmapTexture)
                        where doesFileExist texture.filename do texture.reload()
                )
            """)
            rt.completeRedraw()
        except Exception as exc:
            self._set_status(self._tr("st_error_fmt", err=str(exc)), is_error=True)
        self._refresh_capture_texture_size()

    def _init_capture_dir(self):
        d = max_bridge.get_default_capture_output_dir()
        self.txt_capture_dir.setText(d)

    def _on_load_viewport_preset(self):
        default_dir = max_bridge.get_user_viewport_presets_dir()
        if not os.path.exists(default_dir):
            default_dir = os.path.dirname(max_bridge.ensure_viewport_preset_installed())
            
        chosen, _ = QtWidgets.QFileDialog.getOpenFileName(
            self,
            self._tr("dlg_select_preset", "Selecionar Preset de Viewport (.json)"),
            default_dir,
            "Presets JSON (*.json);;Todos os Arquivos (*.*)"
        )
        if chosen:
            res = max_bridge.set_active_preset_path(chosen)
            if res.get("success"):
                name = res.get("name", os.path.basename(chosen))
                self.txt_active_preset.setText(name)
                self.txt_active_preset.setToolTip(chosen)
                self._set_status(self._tr("st_preset_loaded", f"Preset '{name}' carregado e aplicado na viewport!", name=name))
            else:
                self._set_status(self._tr("st_preset_err", f"Erro ao carregar preset: {res.get('error', '')}", err=res.get("error", "")), is_error=True)

    def _on_apply_viewport_preset(self):
        active_path = max_bridge.get_active_preset_path()
        res = max_bridge.apply_viewport_preset(active_path)
        if res.get("success"):
            name = res.get("name", os.path.basename(active_path))
            self._set_status(self._tr("st_preset_applied", f"Preset '{name}' reaplicado na viewport!", name=name))
        else:
            self._set_status(self._tr("st_preset_err", f"Erro ao aplicar preset: {res.get('error', '')}", err=res.get("error", "")), is_error=True)

    def _on_browse_capture_folder(self):
        cur = self.txt_capture_dir.text()
        chosen = QtWidgets.QFileDialog.getExistingDirectory(self, self._tr("dlg_select_capture_dir", "Selecionar Pasta de Capturas"), cur)
        if chosen:
            self._has_custom_capture_dir = True
            self.txt_capture_dir.setText(chosen)
            self._set_status(f"{self._tr('lbl_capture_dir', 'Pasta de captura')}: {chosen}")

    def _on_open_captures_folder(self):
        d = self.txt_capture_dir.text()
        if os.path.exists(d):
            os.startfile(d)

    def _on_toggle_maximize_viewport(self):
        max_bridge.toggle_viewport_maximize()
        self._refresh_scene_info()

    def _preview_visibility_filters(self):
        return dict(
            hide_lights=self.chk_hide_lights.isChecked(),
            hide_cameras=self.chk_hide_cameras.isChecked(),
            hide_shapes=self.chk_hide_shapes.isChecked(),
            hide_helpers=self.chk_hide_helpers.isChecked(),
            hide_grid=self.chk_hide_grid.isChecked(),
            close_groups=self.chk_close_groups.isChecked(),
        )

    def _on_clean_capture_clicked(self):
        self._set_status(self._tr("st_capturing", "Capturando viewport..."))
        QtWidgets.QApplication.processEvents()
        
        out_dir = self.txt_capture_dir.text()
        res = max_bridge.clean_viewport_capture(
            output_dir=out_dir,
            max_side=self.spn_capture_long_edge.value(),
            safe_crop=self.chk_safe_crop.isChecked(),
            copy_to_clipboard=self.chk_clipboard.isChecked(),
            save_to_disk=self.chk_save_disk.isChecked(),
            auto_open=self.chk_auto_open.isChecked(),
            **self._preview_visibility_filters(),
        )
        
        if res.get("success"):
            w = res["width"]
            h = res["height"]
            cam = res.get("camera", "")
            self._set_status(self._tr("st_captured", f"Captura da câmera '{cam}' realizada! ({w}x{h}) Copiada!", cam=cam, w=w, h=h))
        else:
            self._set_status(self._tr("st_capture_err", f"Falha na captura: {res.get('error', '')}", err=res.get("error", "Falha na captura")), is_error=True)

    # =========================================================================
    # BACKGROUND
    # =========================================================================

    def _on_background_mode_clicked(self, button):
        index = self.bg_modes.id(button)
        if index:
            self._switch_panorama_coverage(360 if index == 1 else 180)
        self.bg_pages.setCurrentIndex(1 if index else 0)

    def _switch_panorama_coverage(self, coverage):
        if coverage == self._panorama_coverage:
            return
        controls = (self.spn_panorama_radius, self.spn_panorama_height, self.spn_panorama_heading)
        self._panorama_inputs[self._panorama_coverage] = (
            self.txt_panorama_path.text(),
            tuple(control.value() for control in controls),
            self.chk_panorama_flip_horizontal.isChecked(),
        )
        self._panorama_coverage = coverage
        saved = self._panorama_inputs.get(coverage)
        if saved is None:
            radius, height = max_bridge.get_background_panorama_dimensions(coverage)
            heading = max_bridge.get_background_panorama_heading(coverage)
            saved = (
                max_bridge.get_background_panorama_image_path(coverage),
                (radius, height, heading if heading is not None else 0.0),
                max_bridge.get_background_horizontal_flip(panorama=True, coverage=coverage),
            )
        path, values, flip = saved
        self.txt_panorama_path.setText(path)
        blockers = [QtCore.QSignalBlocker(control) for control in (*controls, self.chk_panorama_flip_horizontal)]
        try:
            for control, value in zip(controls, values):
                control.setValue(value)
            self.chk_panorama_flip_horizontal.setChecked(flip)
        finally:
            for blocker in blockers:
                blocker.unblock()
        self.lbl_panorama.setText(self._tr("lbl_panorama_180" if coverage == 180 else "lbl_panorama"))

    def _background_plane_parameters(self):
        return {
            key: control.value() for key, control in self._bg_plane_controls.items()
        }

    def _on_background_plane_changed(self, _value):
        try:
            max_bridge.update_background_plane_settings(**self._background_plane_parameters())
        except Exception as exc:
            self._set_status(self._tr("st_error_fmt", err=str(exc)), is_error=True)

    def _on_background_flip_changed(self, enabled):
        self._update_background_horizontal_flip(enabled, panorama=False)

    def _on_panorama_flip_changed(self, enabled):
        self._update_background_horizontal_flip(enabled, panorama=True)

    def _update_background_horizontal_flip(self, enabled, *, panorama):
        try:
            max_bridge.set_background_horizontal_flip(enabled, panorama=panorama, coverage=self._panorama_coverage)
        except Exception as exc:
            self._set_status(self._tr("st_error_fmt", err=str(exc)), is_error=True)

    def _on_panorama_radius_changed(self, radius):
        self._update_panorama_value(max_bridge.set_background_panorama_radius, radius)

    def _on_panorama_height_changed(self, height):
        self._update_panorama_value(max_bridge.set_background_panorama_height, height)

    def _on_panorama_heading_changed(self, heading):
        self._update_panorama_value(max_bridge.set_background_panorama_heading, heading)

    def _update_panorama_value(self, setter, value):
        try:
            setter(value, coverage=self._panorama_coverage)
        except Exception as exc:
            self._set_status(self._tr("st_error_fmt", err=str(exc)), is_error=True)

    def _prepare_background_image(self, path, path_field):
        if not path or not os.path.isfile(path):
            return path
        if path_field.property("checkedBackgroundPath") == path:
            return path

        reader = QtGui.QImageReader(path)
        size = reader.size()
        if not size.isValid():
            info = max_bridge.get_image_info(path)
            if info:
                size = QtCore.QSize(info["width"], info["height"])

        if max(size.width(), size.height()) > 6000:
            target = size.scaled(6000, 6000, QtCore.Qt.KeepAspectRatio)
            target.setWidth(max(1, target.width()))
            target.setHeight(max(1, target.height()))
            prompt = QtWidgets.QMessageBox(self)
            prompt.setWindowTitle(self._tr("dlg_bg_6k_title"))
            prompt.setText(self._tr(
                "dlg_bg_6k_message", width=size.width(), height=size.height(),
                target_w=target.width(), target_h=target.height(),
            ))
            reduce_button = prompt.addButton(self._tr("btn_bg_6k_copy"), QtWidgets.QMessageBox.AcceptRole)
            original_button = prompt.addButton(self._tr("btn_bg_6k_original"), QtWidgets.QMessageBox.ActionRole)
            prompt.addButton(QtWidgets.QMessageBox.Cancel)
            prompt.setDefaultButton(reduce_button)
            prompt.exec_()
            if prompt.clickedButton() == reduce_button:
                path = self._save_background_6k_copy(path, target)
                if not path:
                    return ""
                self._set_status(self._tr("st_bg_6k_ready", name=os.path.basename(path)))
            elif prompt.clickedButton() != original_button:
                return ""

        path_field.setProperty("checkedBackgroundPath", path)
        path_field.setText(path)
        return path

    def _save_background_6k_copy(self, source, target):
        stem, suffix = os.path.splitext(source)
        suffix = suffix.lower()
        if suffix not in (".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".hdr", ".exr"):
            suffix = ".png"

        output, _ = QtWidgets.QFileDialog.getSaveFileName(
            self, self._tr("dlg_bg_6k_save"), stem + "_6K" + suffix, f"{suffix[1:].upper()} (*{suffix})",
            options=QtWidgets.QFileDialog.DontConfirmOverwrite,
        )
        if not output:
            return ""
        if not output.lower().endswith(suffix):
            output += suffix
        if os.path.lexists(output):
            self._set_status(self._tr("err_bg_6k_exists"), is_error=True)
            return ""

        try:
            with tempfile.TemporaryDirectory(dir=os.path.dirname(output)) as work:
                pending = os.path.join(work, "background" + suffix)
                reader = QtGui.QImageReader(source)
                saved = False
                if suffix in (".jpg", ".jpeg", ".png", ".bmp") and reader.canRead():
                    if reader.format() == b"jpeg":
                        reader.setScaledSize(target)
                    image = reader.read()
                    if not image.isNull():
                        if image.size() != target:
                            image = image.scaled(target, QtCore.Qt.IgnoreAspectRatio, QtCore.Qt.SmoothTransformation)
                        saved = image.save(pending, quality=95)
                if not saved:
                    max_bridge.save_resized_background_bitmap(source, pending, target.width(), target.height())
                os.rename(pending, output)
            return output
        except Exception as exc:
            self._set_status(self._tr("st_error_fmt", err=str(exc)), is_error=True)
            return ""

    def _on_panorama_image_dropped(self, path):
        self._prepare_background_image(path, self.txt_panorama_path)

    def _on_browse_panorama(self):
        current = self.txt_panorama_path.text() or self.txt_bg_path.text()
        start_dir = os.path.dirname(current) if os.path.isfile(current) else os.path.expanduser("~/Desktop")
        chosen, _ = QtWidgets.QFileDialog.getOpenFileName(
            self, self.lbl_panorama.text(), start_dir, self._tr("dlg_img_filter")
        )
        if chosen:
            self._prepare_background_image(chosen, self.txt_panorama_path)

    def _background_image_for_update(self, field, scene_path, browse):
        entered = field.text().strip()
        if not entered and not scene_path:
            browse()
            entered = field.text().strip()
        if scene_path and (not entered or os.path.normcase(entered) == os.path.normcase(scene_path)):
            field.setText(scene_path)
            return True, None
        if not entered:
            return False, None
        new_path = self._prepare_background_image(entered, field)
        return bool(new_path), new_path

    def _on_apply_panorama(self):
        ready, image_path = self._background_image_for_update(
            self.txt_panorama_path, max_bridge.get_background_panorama_image_path(self._panorama_coverage),
            self._on_browse_panorama,
        )
        if not ready:
            return
        result = max_bridge.create_or_update_background_panorama(
            image_path, self.spn_panorama_radius.value(), self.spn_panorama_heading.value(),
            self.spn_panorama_height.value(), flip_horizontal=self.chk_panorama_flip_horizontal.isChecked(),
            coverage=self._panorama_coverage, camera_handle=self._camera_object_key(),
        )
        if image_path is None:
            success_key = "st_bg_scene_reused"
        else:
            success_key = "st_panorama_180_applied" if self._panorama_coverage == 180 else "st_panorama_applied"
        self._show_panorama_result(result, success_key)

    def _on_remove_panorama(self):
        self._show_panorama_result(max_bridge.remove_background_panorama(self._panorama_coverage), "st_panorama_removed")

    def _show_panorama_result(self, result, success_key):
        if result["success"]:
            self._set_status(self._tr(success_key))
        else:
            self._set_status(self._tr("st_error_fmt", err=result["error"]), is_error=True)

    def _on_bg_image_dropped(self, file_path):
        self._prepare_background_image(file_path, self.txt_bg_path)

    def _on_bg_path_changed(self, text):
        if hasattr(self, "drop_zone_bg"):
            self.drop_zone_bg.set_file_info(text)
        if text:
            name = os.path.basename(text)
            current = max_bridge.get_background_plane_image_path()
            if os.path.normcase(text) == os.path.normcase(current):
                name = self._tr("bg_scene_image", name=name)
            self.lbl_bg_info.setText(name)
        else:
            self.lbl_bg_info.setText(self._tr("bg_none"))

    def _on_browse_background_image(self):
        cur = self.txt_bg_path.text()
        start_dir = os.path.dirname(cur) if cur and os.path.exists(cur) else os.path.expanduser("~/Desktop")
        chosen, _ = QtWidgets.QFileDialog.getOpenFileName(
            self, self._tr("dlg_select_bg", "Selecionar Imagem de Fundo (Backdrop)"), start_dir,
            self._tr("dlg_img_filter", "Imagens (*.png *.jpg *.jpeg *.tif *.tiff *.exr *.hdr *.bmp *.webp);;Todos os Arquivos (*.*)")
        )
        if chosen:
            self._prepare_background_image(chosen, self.txt_bg_path)

    def _on_create_background_clicked(self):
        ready, img_path = self._background_image_for_update(
            self.txt_bg_path, max_bridge.get_background_plane_image_path(), self._on_browse_background_image,
        )
        if not ready:
            return
        res = max_bridge.create_or_update_background_plane(
            img_path, flip_horizontal=self.chk_bg_flip_horizontal.isChecked(),
            camera_handle=self._camera_object_key(), **self._background_plane_parameters()
        )
        if res.get("success"):
            if img_path is None:
                self._set_status(self._tr("st_bg_scene_reused"))
                return
            w = res.get("plane_width", 0)
            h = res.get("plane_height", 0)
            self._set_status(self._tr("st_bg_created", f"Background Plane criado! Proporção: {w:.1f}x{h:.1f} cm com CoronaLightMtl.", w=w, h=h))
        else:
            self._set_status(self._tr("st_error_fmt", f"Erro: {res.get('error')}", err=res.get('error')), is_error=True)

    def _on_align_bg_to_camera_clicked(self):
        res = max_bridge.align_background_plane_to_camera(
            camera_handle=self._camera_object_key(), **self._background_plane_parameters()
        )
        if res.get("success"):
            self._set_status(self._tr("st_bg_aligned", "Background Plane alinhado perfeitamente paralelo à câmera ativa!"))
        else:
            self._set_status(self._tr("st_err_align", f"Erro ao alinhar: {res.get('error')}", err=res.get('error')), is_error=True)

    def _on_delete_bg_clicked(self):
        res = max_bridge.remove_background_plane()
        if res.get("success"):
            self._set_status(self._tr("st_bg_removed", "Background Plane removido da cena."))
        else:
            self._set_status(self._tr("st_error_fmt", f"Erro: {res.get('error')}", err=res.get('error')), is_error=True)

    # =========================================================================
    # COMP GUIDES
    # =========================================================================

    def _on_comp_custom_divs_changed(self):
        x = self.spn_cg_x.value()
        y = self.spn_cg_y.value()
        max_bridge.set_comp_custom_divs(x, y)

    def _on_pick_guide_color(self, g_id, swatch_btn):
        cur_c = self.guide_colors.get(g_id, QtGui.QColor("#FFFF00"))
        new_c = QtWidgets.QColorDialog.getColor(cur_c, self, self._tr("dlg_pick_guide_color", "Selecionar Cor para a Guia"))
        if new_c.isValid():
            self.guide_colors[g_id] = new_c
            hex_c = new_c.name()
            swatch_btn.setStyleSheet(f"background-color: {hex_c}; border-radius: 6px; border: 1px solid rgba(255,255,255,0.3);")
            max_bridge.set_comp_guide_color(g_id, new_c.red(), new_c.green(), new_c.blue())

    def _on_comp_spiral_params_changed(self):
        z = self.spn_cg_zoom.value()
        ox = self.spn_cg_offx.value()
        oy = self.spn_cg_offy.value()
        max_bridge.set_comp_spiral_params(zoom=z, shift_x=ox, shift_y=oy)

    def _on_rotate_spiral_clicked(self):
        max_bridge.rotate_comp_spiral()
        self._set_status(self._tr("st_spiral_rotated", "Espiral áurea rotacionada."))

    def _on_guide_btn_toggled(self, gid, chk_val):
        if chk_val and getattr(self, "_guides_hidden", False):
            self._guides_hidden = False
            self.btn_hide_guides.setText(self._tr("cg_hide_guides", "Ocultar"))
            self.btn_hide_guides.setProperty("class", "")
            self.btn_hide_guides.style().unpolish(self.btn_hide_guides)
            self.btn_hide_guides.style().polish(self.btn_hide_guides)
        max_bridge.set_comp_guide(gid, chk_val)

    def _on_toggle_lock_viewport(self, chk_val):
        if chk_val:
            self.btn_lock_viewport.setText(self._tr("cg_locked_viewport", "Travado"))
            vp_idx = self.cmb_lock_viewport.currentData() if hasattr(self, "cmb_lock_viewport") else 1
            if vp_idx is None:
                vp_idx = 1
            max_bridge.set_comp_locked_viewport(vp_idx)
            info = max_bridge.get_comp_target_viewport_info()
            desc = info.get("description", "Render View")
            idx = info.get("index", vp_idx)
            label_vp = f"{idx} ({desc})" if idx > 0 else desc
            msg = self._tr("st_viewport_locked", f"Guias travadas na Viewport {label_vp}.", vp=label_vp)
            self._set_status(msg)
        else:
            self.btn_lock_viewport.setText(self._tr("cg_lock_viewport", "Travar"))
            max_bridge.set_comp_locked_viewport(-1)
            self._set_status(self._tr("st_viewport_unlocked", "Guias de composição destravadas (desenham na Viewport ativa)."))

    def _on_lock_viewport_index_changed(self, idx):
        vp_idx = self.cmb_lock_viewport.currentData()
        if vp_idx is None:
            vp_idx = idx
        if hasattr(self, "btn_lock_viewport"):
            if not self.btn_lock_viewport.isChecked():
                self.btn_lock_viewport.blockSignals(True)
                self.btn_lock_viewport.setChecked(True)
                self.btn_lock_viewport.blockSignals(False)
            self.btn_lock_viewport.setText(self._tr("cg_locked_viewport", "Travado"))
        max_bridge.set_comp_locked_viewport(vp_idx)
        info = max_bridge.get_comp_target_viewport_info()
        desc = info.get("description", "Render View")
        target_idx = info.get("index", vp_idx)
        label_vp = f"{target_idx} ({desc})" if target_idx > 0 else desc
        msg = self._tr("st_viewport_locked", f"Guias travadas na Viewport {label_vp}.", vp=label_vp)
        self._set_status(msg)

    def _on_toggle_hide_guides(self):
        if getattr(self, "_guides_hidden", False):
            # Restaurar guias que estavam ativas
            saved = getattr(self, "_saved_active_guides", [])
            if not saved:
                saved = max_bridge.unhide_comp_guides()
            else:
                max_bridge.unhide_comp_guides()

            for gid in saved:
                if gid in self.comp_buttons:
                    self.comp_buttons[gid].blockSignals(True)
                    self.comp_buttons[gid].setChecked(True)
                    self.comp_buttons[gid].blockSignals(False)
                    max_bridge.set_comp_guide(gid, True)

            self._guides_hidden = False
            self.btn_hide_guides.setText(self._tr("cg_hide_guides", "Ocultar"))
            self.btn_hide_guides.setProperty("class", "")
            self.btn_hide_guides.style().unpolish(self.btn_hide_guides)
            self.btn_hide_guides.style().polish(self.btn_hide_guides)
            self._set_status(self._tr("st_guides_restored", f"Guias de composição restauradas ({len(saved)} ativas).", count=len(saved)))
        else:
            active_guides = [gid for gid, btn in self.comp_buttons.items() if btn.isChecked()]
            if not active_guides:
                self._set_status(self._tr("st_no_guides_active", "Nenhuma guia de composição ativa para ocultar."))
                return

            self._saved_active_guides = active_guides
            for gid in active_guides:
                if gid in self.comp_buttons:
                    self.comp_buttons[gid].blockSignals(True)
                    self.comp_buttons[gid].setChecked(False)
                    self.comp_buttons[gid].blockSignals(False)
                    max_bridge.set_comp_guide(gid, False)

            max_bridge.hide_comp_guides()
            self._guides_hidden = True
            self.btn_hide_guides.setText(self._tr("cg_unhide_guides", "Desocultar"))
            self.btn_hide_guides.setProperty("class", "AccentGhostBtn")
            self.btn_hide_guides.style().unpolish(self.btn_hide_guides)
            self.btn_hide_guides.style().polish(self.btn_hide_guides)
            self._set_status(self._tr("st_guides_hidden", f"Guias de composição ocultadas ({len(active_guides)} salvas).", count=len(active_guides)))

    def _on_toggle_safe_frame_clicked(self):
        max_bridge.toggle_safe_frame()
        self._refresh_scene_info()

    def _on_clear_all_guides_clicked(self):
        max_bridge.clear_all_comp_guides()
        for g_id, btn in self.comp_buttons.items():
            btn.blockSignals(True)
            btn.setChecked(False)
            btn.blockSignals(False)
        self._guides_hidden = False
        self._saved_active_guides = []
        if hasattr(self, "btn_hide_guides"):
            self.btn_hide_guides.setText(self._tr("cg_hide_guides", "Ocultar"))
            self.btn_hide_guides.setProperty("class", "")
            self.btn_hide_guides.style().unpolish(self.btn_hide_guides)
            self.btn_hide_guides.style().polish(self.btn_hide_guides)
        self._set_status(self._tr("st_guides_cleared", "Todas as guias de composição foram desativadas."))

    # =========================================================================
    # FLOOR FLOW & CORONA MULTI-SUB (INTEGRAÇÃO NATIVA v1.9.0)
    # =========================================================================

    def _on_subtab_clicked(self, idx):
        """Alterna a sub-aba ativa na seção de Materiais."""
        self.stack_materials.setCurrentIndex(idx)

    def _on_floor_extrude_toggled(self, checked):
        """Habilita/desabilita o spinner de extrusão e atualiza o FloorGenerator."""
        self.spn_floor_extrude.setEnabled(checked)
        self._on_floor_param_changed()

    def _on_floor_bevel_toggled(self, checked):
        """Habilita/desabilita o spinner de bisel e atualiza o FloorGenerator."""
        self.spn_floor_bevel.setEnabled(checked)
        self._on_floor_param_changed()

    def _select_floor_pattern(self, pattern_key):
        """Seleciona o padrão visual e ajusta dimensões recomendadas com padrão 0.10 cm para extrude/bevel/grout."""
        self.current_floor_pattern_key = pattern_key
        presets = {
            "regua":       {"pat": 2,  "len": 120.0, "wid": 20.0,  "grout": 0.10, "off": 33.3, "ext": 0.10, "bev": 0.10, "ang": 0.0},
            "quadrado":    {"pat": 2,  "len": 120.0, "wid": 120.0, "grout": 0.10, "off": 0.0,  "ext": 0.10, "bev": 0.10, "ang": 0.0},
            "herringbone": {"pat": 4,  "len": 90.0,  "wid": 15.0,  "grout": 0.10, "off": 0.0,  "ext": 0.10, "bev": 0.10, "ang": 45.0},
            "chevron":     {"pat": 8,  "len": 90.0,  "wid": 15.0,  "grout": 0.10, "off": 0.0,  "ext": 0.10, "bev": 0.10, "ang": 0.0},
            "basket":      {"pat": 16, "len": 120.0, "wid": 20.0,  "grout": 0.10, "off": 0.0,  "ext": 0.10, "bev": 0.10, "ang": 0.0},
            "hexagon":     {"pat": 32, "len": 25.0,  "wid": 25.0,  "grout": 0.10, "off": 0.0,  "ext": 0.10, "bev": 0.10, "ang": 0.0},
        }
        cfg = presets.get(pattern_key)
        if not cfg:
            return

        # Sincroniza o botão visual correspondente no painel
        btn = getattr(self, f"btn_pat_{pattern_key}", None)
        if btn and not btn.isChecked():
            btn.blockSignals(True)
            btn.setChecked(True)
            btn.blockSignals(False)

        self.spn_floor_len.blockSignals(True)
        self.spn_floor_len.setValue(cfg["len"])
        self.spn_floor_len.blockSignals(False)

        self.spn_floor_wid.blockSignals(True)
        self.spn_floor_wid.setValue(cfg["wid"])
        self.spn_floor_wid.blockSignals(False)

        self.spn_floor_grout.blockSignals(True)
        self.spn_floor_grout.setValue(cfg["grout"])
        self.spn_floor_grout.blockSignals(False)

        self.spn_floor_offset.blockSignals(True)
        self.spn_floor_offset.setValue(cfg["off"])
        self.spn_floor_offset.blockSignals(False)

        self.spn_floor_extrude.blockSignals(True)
        self.spn_floor_extrude.setValue(cfg["ext"])
        self.spn_floor_extrude.blockSignals(False)

        self.spn_floor_bevel.blockSignals(True)
        self.spn_floor_bevel.setValue(cfg["bev"])
        self.spn_floor_bevel.blockSignals(False)

        self.spn_floor_angle.blockSignals(True)
        self.spn_floor_angle.setValue(cfg["ang"])
        self.spn_floor_angle.blockSignals(False)

        self._on_floor_param_changed()

    def _apply_floor_preset(self, preset_key):
        """Compatibilidade reversa: mapeia chaves antigas de preset para o novo seletor de padrões."""
        key_map = {
            "porc120": "quadrado",
            "porc90": "quadrado",
            "regua": "regua",
            "espinha": "herringbone",
            "tijolo": "regua",
            "hex": "hexagon"
        }
        target_key = key_map.get(preset_key, "regua")
        self._select_floor_pattern(target_key)

    def _get_current_floor_pattern_idx(self):
        """Retorna o índice FloorPattern nativo do modificador FloorGenerator no 3ds Max (Bitmask: 2=Std, 4=Herringbone, 8=Chevron, 16=Basket, 32=Hex)."""
        pat_map = {
            "regua": 2,
            "quadrado": 2,
            "herringbone": 4,
            "chevron": 8,
            "basket": 16,
            "hexagon": 32,
        }
        return pat_map.get(getattr(self, "current_floor_pattern_key", "regua"), 2)

    def _on_floor_param_changed(self):
        """Sincroniza os parâmetros com a geometria FloorGenerator selecionada no 3ds Max."""
        pat = self._get_current_floor_pattern_idx()
        l = self.spn_floor_len.value()
        w = self.spn_floor_wid.value()
        g = self.spn_floor_grout.value()
        off = self.spn_floor_offset.value()
        ext = self.spn_floor_extrude.value()
        bev = self.spn_floor_bevel.value()
        ang = self.spn_floor_angle.value()
        do_ext = self.chk_floor_extrude.isChecked()
        do_bev = self.chk_floor_bevel.isChecked()
        has_tex = bool(self.selected_multisub_textures)
        max_bridge.sync_live_floor(pat, l, w, g, off, ext, bev, ang, has_textures=has_tex, do_extrude=do_ext, do_bevel=do_bev)

    def _on_pick_face_floor_clicked(self):
        """Ativa seleção interativa por face na viewport: agrupa por ângulo 45°, faz detach como cópia e gera FloorGenerator."""
        pat = self._get_current_floor_pattern_idx()
        l = self.spn_floor_len.value()
        w = self.spn_floor_wid.value()
        g = self.spn_floor_grout.value()
        off = self.spn_floor_offset.value()
        ext = self.spn_floor_extrude.value()
        bev = self.spn_floor_bevel.value()
        ang = self.spn_floor_angle.value()
        do_ext = self.chk_floor_extrude.isChecked()
        do_bev = self.chk_floor_bevel.isChecked()
        hide_orig = self.chk_floor_hide_orig.isChecked()
        apply_mbe = self.chk_ms_mbe.isChecked()
        open_sme = self.chk_ms_sme.isChecked()
        filter_en = self.chk_ms_filter.isChecked()
        suffixes = self.txt_ms_suffixes.text()

        self._set_status(self._tr("st_floor_pick_active", "Clique na face desejada (parede, forro ou piso) na viewport do 3ds Max..."))
        QtWidgets.QApplication.processEvents()

        res = max_bridge.pick_face_and_generate_floor(
            pat, l, w, g, off, ext, bev, ang,
            hide_orig=hide_orig,
            apply_mbe=apply_mbe,
            open_sme=open_sme,
            raw_textures=self.selected_multisub_textures,
            suffix_filter=suffixes,
            filter_enabled=filter_en,
            do_extrude=do_ext,
            do_bevel=do_bev,
            max_angle=45.0
        )

        if res.get("success"):
            nm = res.get("floor_name", "Floor")
            cnt = res.get("faces_count", 1)
            is_wall = res.get("is_wall", False)
            tex_cnt = res.get("textures_applied", 0)

            if is_wall:
                self._set_status(self._tr("st_wall_picked_fmt", f"Revestimento de Parede '{nm}' gerado com sucesso ({cnt} faces agrupadas por ângulo)!", name=nm, n=cnt))
            else:
                self._set_status(self._tr("st_floor_picked_fmt", f"Piso '{nm}' gerado com sucesso ({cnt} faces agrupadas por ângulo)!", name=nm, n=cnt))
        elif res.get("cancelled"):
            self._set_status(self._tr("st_floor_cancelled", "Seleção de piso/face cancelada."))
        else:
            self._set_status(self._tr("st_error_fmt", f"Erro: {res.get('error')}", err=res.get('error')), is_error=True)

    def _on_surface_target_toggle(self, mode):
        """Alterna o alvo da superfície entre Piso (+Z) e Parede."""
        self.current_surface_target = mode
        if mode == "floor":
            self.btn_target_floor.setChecked(True)
            self.btn_target_wall.setChecked(False)
            self.btn_target_floor.setIcon(load_hub_icon("btn_mode_floor_z", size=24, state_accent=True, dualtone=True))
            self.btn_target_wall.setIcon(load_hub_icon("btn_mode_wall_autogrid", size=24, dualtone=True))
        else:
            self.btn_target_floor.setChecked(False)
            self.btn_target_wall.setChecked(True)
            self.btn_target_floor.setIcon(load_hub_icon("btn_mode_floor_z", size=24, dualtone=True))
            self.btn_target_wall.setIcon(load_hub_icon("btn_mode_wall_autogrid", size=24, state_accent=True, dualtone=True))

    def _on_draw_autogrid_clicked(self):
        """Inicia a criação interativa de Plane com AutoGrid ativo no 3ds Max."""
        res = max_bridge.start_autogrid_plane()
        if res:
            self._set_status(self._tr("st_autogrid_armed", "AutoGrid ativado! Clique e arraste na parede na viewport para desenhar o plano e clique em GERAR FLOOR."))

    def _on_generate_floor_clicked(self):
        """Gera o piso paramétrico e opcionalmente aplica o Multi-Sub automaticamente."""
        pat = self._get_current_floor_pattern_idx()
        l = self.spn_floor_len.value()
        w = self.spn_floor_wid.value()
        g = self.spn_floor_grout.value()
        off = self.spn_floor_offset.value()
        ext = self.spn_floor_extrude.value()
        bev = self.spn_floor_bevel.value()
        ang = self.spn_floor_angle.value()
        do_ext = self.chk_floor_extrude.isChecked()
        do_bev = self.chk_floor_bevel.isChecked()
        hide_orig = self.chk_floor_hide_orig.isChecked()
        apply_mbe = self.chk_ms_mbe.isChecked()
        open_sme = self.chk_ms_sme.isChecked()
        filter_en = self.chk_ms_filter.isChecked()
        suffixes = self.txt_ms_suffixes.text()
        target_mode = getattr(self, "current_surface_target", "floor")

        res = max_bridge.generate_floor(
            pat, l, w, g, off, ext, bev, ang,
            target_mode=target_mode,
            hide_orig=hide_orig,
            apply_mbe=apply_mbe,
            open_sme=open_sme,
            raw_textures=self.selected_multisub_textures,
            suffix_filter=suffixes,
            filter_enabled=filter_en,
            do_extrude=do_ext,
            do_bevel=do_bev
        )

        if res.get("success"):
            nm = res.get("floor_name", "Floor")
            tex_cnt = res.get("textures_applied", 0)
            is_wall = res.get("is_wall", False)

            # Banner de alerta se houve desnível (apenas para pisos)
            if not is_wall and res.get("has_multi_levels"):
                z = res.get("z_diff", 0.0)
                warn_msg = self._tr("st_floor_warning_fmt", f"⚠️ Desnível de {z:.2f} cm detectado. Faces niveladas automaticamente na cota máxima.", z=z)
                self.lbl_floor_warning.setText(warn_msg)
                self.lbl_floor_warning.setVisible(True)
            else:
                self.lbl_floor_warning.setVisible(False)

            if is_wall:
                if tex_cnt > 0:
                    self._set_status(self._tr("st_wall_applied_both", f"Revestimento de Parede '{nm}' gerado e Multi-Sub aplicado com {tex_cnt} textura(s)!", name=nm, n=tex_cnt))
                else:
                    self._set_status(self._tr("st_wall_generated", f"Revestimento de Parede '{nm}' gerado com sucesso!", name=nm))
            else:
                if tex_cnt > 0:
                    self._set_status(self._tr("st_floor_applied_both", f"Piso '{nm}' gerado e Multi-Sub aplicado com {tex_cnt} textura(s)!", name=nm, n=tex_cnt))
                else:
                    self._set_status(self._tr("st_floor_generated", f"Piso '{nm}' gerado com sucesso!", name=nm))
        else:
            self.lbl_floor_warning.setVisible(False)
            self._set_status(self._tr("st_error_fmt", f"Erro: {res.get('error')}", err=res.get('error')), is_error=True)

    def _on_floor_seed_clicked(self):
        """Randomiza simultaneamente os seeds do FloorGenerator e MaterialByElement."""
        res = max_bridge.randomize_floor_seeds()
        if res.get("success"):
            sd = res.get("seed", 0)
            self._set_status(self._tr("st_floor_seed_fmt", f"🎲 Seed randomizado para #{sd} no FloorGenerator e MaterialByElement.", seed=sd))
        else:
            self._set_status(self._tr("st_floor_seed_need_sel", "Selecione um objeto com FloorGenerator ou MaterialByElement."), is_error=True)

    def _on_ms_select_files_clicked(self):
        files, _ = QtWidgets.QFileDialog.getOpenFileNames(
            self, self._tr("dlg_select_textures", "Selecionar Texturas para Corona Multi-Sub"),
            os.path.expanduser("~/Desktop"),
            self._tr("dlg_img_filter", "Imagens (*.png *.jpg *.jpeg *.tif *.tiff *.exr *.hdr *.bmp *.tga);;Todos os Arquivos (*.*)")
        )
        if files:
            self.selected_multisub_textures = files
            self.lbl_ms_status.setText(self._tr("ms_status_loaded", f"{len(files)} textura(s) carregada(s)", n=len(files)))
            self._set_status(self._tr("st_textures_added", f"{len(files)} textura(s) adicionada(s) à lista do Multi-Sub.", n=len(files)))

    def _on_ms_folder_clicked(self):
        folder = QtWidgets.QFileDialog.getExistingDirectory(self, self._tr("dlg_select_tex_folder", "Selecionar Pasta de Texturas"))
        if folder:
            valid_exts = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".exr", ".hdr", ".bmp", ".tga"}
            found = []
            for fname in os.listdir(folder):
                ext = os.path.splitext(fname)[1].lower()
                if ext in valid_exts:
                    found.append(os.path.join(folder, fname))
            if found:
                self.selected_multisub_textures = found
                self.lbl_ms_status.setText(self._tr("ms_status_folder", f"{len(found)} textura(s) carregada(s) da pasta", n=len(found)))
                self._set_status(self._tr("st_textures_found", f"{len(found)} textura(s) encontradas na pasta.", n=len(found)))
            else:
                self._set_status(self._tr("st_textures_no_valid", "Nenhuma imagem válida encontrada na pasta."), is_error=True)

    def _on_ms_clipboard_clicked(self):
        clipboard = QtWidgets.QApplication.clipboard()
        text = clipboard.text().strip()
        lines = [line.strip().strip('"') for line in text.splitlines() if line.strip()]
        valid_files = [f for f in lines if os.path.exists(f)]
        if valid_files:
            self.selected_multisub_textures = valid_files
            self.lbl_ms_status.setText(self._tr("ms_status_clip", f"{len(valid_files)} textura(s) coladas do Clipboard", n=len(valid_files)))
            self._set_status(self._tr("st_textures_pasted", f"{len(valid_files)} textura(s) coladas do Clipboard.", n=len(valid_files)))
        else:
            self._set_status(self._tr("st_textures_no_clip", "Nenhum caminho de arquivo válido encontrado no Clipboard."), is_error=True)

    def _on_ms_clear_clicked(self):
        self.selected_multisub_textures = []
        self.lbl_ms_status.setText(self._tr("ms_status_empty", "Nenhuma textura carregada (0)"))
        self._set_status(self._tr("st_textures_cleared", "Lista de texturas limpa."))

    def _on_create_multisub_clicked(self):
        if not self.selected_multisub_textures:
            self._on_ms_select_files_clicked()
            if not self.selected_multisub_textures:
                self._set_status(self._tr("st_textures_need", "Selecione texturas primeiro para criar o Multi-Sub."), is_error=True)
                return

        ignore_suffs = self.chk_ms_filter.isChecked()
        suffs_text = self.txt_ms_suffixes.text()
        use_mbe = self.chk_ms_mbe.isChecked()

        res = max_bridge.create_corona_multisub(
            self.selected_multisub_textures,
            apply_to_sel=True,
            apply_mbe=use_mbe,
            hide_unused=True,
            suffix_filter=suffs_text,
            filter_enabled=ignore_suffs
        )
        if res.get("success"):
            cnt = res.get("texture_count", 0)
            mat_name = res.get("material_name", "MultiSub")
            self._set_status(self._tr("st_multisub_created", f"Corona Multi-Sub '{mat_name}' aplicado com {cnt} textura(s)!", name=mat_name, n=cnt))
        else:
            self._set_status(self._tr("st_error_fmt", f"Erro: {res.get('error')}", err=res.get('error')), is_error=True)

    # =========================================================================
    # VIEWPORT SHADER (NITROUS OTIMIZADO v1.10.0)
    # =========================================================================

    def _on_vp_mode_toggle(self, mode):
        is_vp = (mode == "viewport")
        self.btn_vp_mode_viewport.setChecked(is_vp)
        self.btn_vp_mode_render.setChecked(not is_vp)
        res = max_bridge.set_viewport_shader_mode(mode)
        cnt = res.get("count", 0)
        mode_label = "VIEWPORT" if is_vp else "RENDER"
        msg = self._tr("vp_mode_switched", f"Modo alternado para {mode_label} em {cnt} material(is)!", mode=mode_label, n=cnt)
        self.lbl_vp_shader_status.setText(msg)
        self._set_status(msg)

    def _on_generate_vp_shader_clicked(self):
        self._vp_has_run = True
        res = max_bridge.generate_viewport_shader()
        if res.get("success"):
            cnt = res.get("count", 0)
            src = res.get("source", "viewport")
            src_label = "Viewport" if src == "viewport" else ("Slate SME" if src == "sme" else "Cena")
            msg = self._tr("vp_status_success", f"{cnt} material(is) convertidos para Viewport Shader! ({src_label})", n=cnt, src=src_label)

            warns = res.get("warnings", [])
            if warns:
                warn_msg = self._tr("vp_mix_warning", f"⚠️ Alerta ({len(warns)}): nós CoronaMix/CoronaTile mesclados com fallback base diffuse.", count=len(warns))
                msg = f"{msg}\n{warn_msg}"
                self.lbl_vp_shader_status.setStyleSheet("color: #f59e0b; font-size: 9px; padding: 2px 2px;")
            else:
                self.lbl_vp_shader_status.setStyleSheet("color: #4ade80; font-size: 9px; padding: 2px 2px;")

            self.lbl_vp_shader_status.setText(msg)
            self._set_status(self._tr("vp_status_success", f"{cnt} material(is) convertidos para Viewport Shader!", n=cnt, src=src_label))
            self.btn_vp_mode_viewport.setChecked(True)
            self.btn_vp_mode_render.setChecked(False)
        else:
            if res.get("error"):
                self.lbl_vp_shader_status.setStyleSheet("color: #f87171; font-size: 9px; padding: 2px 2px;")
                err_msg = self._tr("st_error_fmt", f"Erro: {res.get('error')}", err=res.get('error'))
                self.lbl_vp_shader_status.setText(err_msg)
                self._set_status(err_msg, is_error=True)
            else:
                self.lbl_vp_shader_status.setStyleSheet("color: #f59e0b; font-size: 9px; padding: 2px 2px;")
                no_mtl_msg = self._tr("vp_status_no_mtl", "Nenhum material Corona compatível encontrado na seleção ou no SME.")
                self.lbl_vp_shader_status.setText(no_mtl_msg)
                self._set_status(no_mtl_msg, is_error=True)

    def _on_restore_vp_shader_clicked(self):
        self._vp_has_run = True
        res = max_bridge.restore_original_material()
        if res.get("success"):
            cnt = res.get("count", 0)
            msg = self._tr("vp_status_restored", f"{cnt} material(is) restaurados para o shader original!", n=cnt)
            self.lbl_vp_shader_status.setStyleSheet("color: #4ade80; font-size: 9px; padding: 2px 2px;")
            self.lbl_vp_shader_status.setText(msg)
            self._set_status(msg)
        else:
            if res.get("error"):
                self.lbl_vp_shader_status.setStyleSheet("color: #f87171; font-size: 9px; padding: 2px 2px;")
                err_msg = self._tr("st_error_fmt", f"Erro: {res.get('error')}", err=res.get('error'))
                self.lbl_vp_shader_status.setText(err_msg)
                self._set_status(err_msg, is_error=True)
            else:
                self.lbl_vp_shader_status.setStyleSheet("color: #888888; font-size: 9px; padding: 2px 2px;")
                idle_msg = self._tr("vp_status_idle", "Nenhum material gerenciado encontrado na seleção para restaurar.")
                self.lbl_vp_shader_status.setText(idle_msg)
                self._set_status(idle_msg)

    def _on_generate_reflection_clicked(self):
        res = max_bridge.generate_simulated_reflection()
        if res.get("success"):
            self._set_status(self._tr("st_mirror_simulated", "Reflexo de espelho simulado com sucesso na viewport!"))
        else:
            self._set_status(self._tr("st_error_fmt", f"Erro: {res.get('error')}", err=res.get('error')), is_error=True)

    def _on_clear_reflection_clicked(self):
        res = max_bridge.clear_simulated_reflections()
        if res.get("success"):
            self._set_status(self._tr("st_mirror_removed", "Reflexo de espelho removido."))
        else:
            self._set_status(self._tr("st_error_fmt", f"Erro: {res.get('error')}", err=res.get('error')), is_error=True)

    # =========================================================================
    # ILUMINAÇÃO & LEDS (FLOW VIEWPORT LED GENERATOR NATIVO v1.8.0)
    # =========================================================================

    def _refresh_led_splines(self):
        cur_sel = max_bridge.rt.selection
        if cur_sel and len(cur_sel) > 0:
            first_obj = cur_sel[0]
            if max_bridge.rt.isKindOf(first_obj, max_bridge.rt.Shape):
                self.target_spline_name = first_obj.name
                self.lbl_led_spline.setText(f"Spline: {first_obj.name}")
                self.lbl_led_spline.setStyleSheet("color: #4ade80; font-weight: 600; font-size: 9.5px;")

    def _on_pick_face_led_clicked(self):
        """Ativa mouseTrack na viewport, extrai o contorno da face clicada e define como spline alvo com live preview."""
        self._set_status(self._tr("st_pick_face_hint", "Clique em qualquer face ou geometria na viewport..."))
        QtWidgets.QApplication.processEvents()
        
        res = max_bridge.pick_face_and_extract_spline()
        
        if res.get("success"):
            shp_name = res.get("spline_name", "")
            ctx = res.get("context", "face")
            self.target_spline_name = shp_name
            self.detected_led_normal_z = res.get("normal_z", 0.0)
            self.lbl_led_spline.setText(f"Spline: {shp_name}")
            self.lbl_led_spline.setStyleSheet("color: #4ade80; font-weight: 600; font-size: 9.5px;")
            if "angle" in res:
                self.spn_led_angle.blockSignals(True)
                self.spn_led_angle.setValue(res["angle"])
                self.spn_led_angle.blockSignals(False)
            self._set_status(self._tr("st_pick_face_ok", f"✓ Contorno extraído ({ctx}) para '{shp_name}'!", name=shp_name, ctx=ctx))
            if self.chk_led_live.isChecked():
                self._call_create_led(is_preview=True)
        elif res.get("cancelled"):
            self._set_status(self._tr("st_pick_cancelled", "Seleção interativa cancelada."))
        else:
            err = res.get("error", "Erro ao executar Pick na Face.")
            self._set_status(self._tr("st_error_fmt", f"Erro: {err}", err=err), is_error=True)

    def _on_led_flip_dir_clicked(self):
        """Inverte a direção dos vértices da spline e o plano MirrorXZ do Sweep em tempo real."""
        self.is_led_flipped = not self.is_led_flipped
        if self.target_spline_name:
            res = max_bridge.flip_viewport_led(self.target_spline_name)
            if res.get("success"):
                self._set_status(self._tr("st_led_flipped", "Direção do LED invertida (Flip)!"))
            else:
                self._set_status(self._tr("st_error_fmt", f"Erro: {res.get('error')}", err=res.get('error')), is_error=True)
        else:
            self._set_status(self._tr("st_led_flipped", "Direção do LED invertida (Flip)!"))

    def _on_use_sel_spline_clicked(self):
        """Detecção Inteligente Contextual: Spline, Arestas (sub 2), Faces/Elemento (sub 4/5) ou Malha Aberta/Fechada."""
        # 1. Tenta extração inteligente contextual
        res = max_bridge.analyze_selection_for_led()
        if res.get("success"):
            shp_name = res.get("spline_name")
            ctx = res.get("context", "seleção")
            self.target_spline_name = shp_name
            self.detected_led_normal_z = res.get("normal_z", 0.0)
            self.lbl_led_spline.setText(f"Spline: {shp_name}")
            self.lbl_led_spline.setStyleSheet("color: #4ade80; font-weight: 600; font-size: 9.5px;")
            if "normal_z" in res:
                nz = res["normal_z"]
                if nz < -0.7:
                    self.spn_led_angle.setValue(-90.0)
                elif nz > 0.7:
                    self.spn_led_angle.setValue(90.0)
            self._set_status(self._tr("st_spline_extracted", f"✓ Contorno extraído ({ctx}) para '{shp_name}'!", name=shp_name, ctx=ctx))
            if self.chk_led_live.isChecked():
                self._call_create_led(is_preview=True)
            return

        # 2. Fallback para seleção de Spline direta existente
        cur_sel = max_bridge.rt.selection
        if not cur_sel or len(cur_sel) == 0:
            self._set_status(self._tr("st_spline_need", "Selecione um objeto, aresta ou face no 3ds Max."), is_error=True)
            return
        first_obj = cur_sel[0]
        if not max_bridge.rt.isKindOf(first_obj, max_bridge.rt.Shape):
            self._set_status(self._tr("st_spline_invalid", f"'{first_obj.name}' não é uma Spline válida.", name=first_obj.name), is_error=True)
            return
        self.target_spline_name = first_obj.name
        self.lbl_led_spline.setText(f"Spline: {first_obj.name}")
        self.lbl_led_spline.setStyleSheet("color: #4ade80; font-weight: 600; font-size: 9.5px;")
        self._set_status(self._tr("st_spline_set", f"Spline '{first_obj.name}' definida para o LED.", name=first_obj.name))
        if self.chk_led_live.isChecked():
            self._call_create_led(is_preview=True)

    def _on_pick_spline_clicked(self):
        self._set_status(self._tr("st_spline_pick_hint", "Clique em uma Spline no viewport do 3ds Max..."))
        QtWidgets.QApplication.processEvents()
        ms_code = """
        (
            local picked = pickObject message:"Clique em uma Spline para o LED" filter:(fn f obj = isKindOf obj Shape)
            if isValidNode picked then picked.name else ""
        )
        """
        try:
            res = str(max_bridge.rt.execute(ms_code))
            if res and res != "":
                self.target_spline_name = res
                self.lbl_led_spline.setText(f"Spline: {res}")
                self.lbl_led_spline.setStyleSheet("color: #4ade80; font-weight: 600; font-size: 9.5px;")
                self._set_status(self._tr("st_spline_selected", f"Spline '{res}' selecionada com sucesso.", name=res))
                if self.chk_led_live.isChecked():
                    self._call_create_led(is_preview=True)
            else:
                self._set_status(self._tr("st_spline_cancelled", "Seleção de spline cancelada."))
        except Exception as e:
            self._set_status(self._tr("st_err_select", f"Erro ao selecionar: {e}", err=str(e)), is_error=True)

    def _on_led_preset_angle(self, angle_val):
        self.spn_led_angle.setValue(angle_val)
        self._on_led_param_changed()

    def _on_led_param_changed(self):
        if self.chk_led_live.isChecked():
            self._call_create_led(is_preview=True)

    def _on_led_live_toggled(self, checked):
        if checked:
            self._set_status(self._tr("st_led_live_on", "Live Viewport Preview ativado."))
            self._call_create_led(is_preview=True)
        else:
            self._set_status(self._tr("st_led_live_off", "Live Viewport Preview desativado."))

    def _on_led_profile_changed(self, text):
        is_custom = (text == "Custom PNG...")
        self.led_custom_box.setVisible(is_custom)
        if is_custom and not self.txt_led_custom_png.text():
            self._on_browse_led_custom_png()
        self._on_led_param_changed()

    def _on_browse_led_custom_png(self):
        chosen, _ = QtWidgets.QFileDialog.getOpenFileName(
            self, self._tr("dlg_select_led_png", "Selecionar Perfil de Falloff PNG para LED"),
            os.path.expanduser("~/Desktop"),
            "Imagens PNG (*.png);;Todos os Arquivos (*.*)"
        )
        if chosen:
            self.txt_led_custom_png.setText(chosen)
            self._on_led_param_changed()

    def _call_create_led(self, is_preview=False):
        if not self.target_spline_name:
            self._on_use_sel_spline_clicked()
            if not self.target_spline_name:
                self._set_status(self._tr("st_led_need_spline", "Selecione uma Spline primeiro."), is_error=True)
                return
                
        reach = self.spn_led_reach.value()
        ang = self.spn_led_angle.value()
        z_off = self.spn_led_z_off.value()
        flip = self.chk_led_flip_uv.isChecked()
        prof = self.cmb_led_profile.currentText()
        custom_png = self.txt_led_custom_png.text().strip()
        
        res = max_bridge.generate_viewport_led(
            self.target_spline_name,
            reach=reach,
            angle=ang,
            z_offset=z_off,
            flip_uv=flip,
            profile_name=prof,
            custom_png=custom_png,
            is_preview=is_preview,
            is_flipped=self.is_led_flipped,
            detected_normal_z=self.detected_led_normal_z
        )
        if res.get("success"):
            nm = res.get("object_name", "LED")
            if is_preview:
                tag = self._tr("tag_preview", "[PRÉVIA] ")
                self._set_status(self._tr("st_led_generated", f"{tag}LED '{nm}' gerado com sucesso!", tag=tag, name=nm))
            else:
                self._set_status(self._tr("st_led_baked_new", f"✓ LED '{nm}' finalizado com sucesso! Pronto para criar novo LED.", name=nm))
                # Limpa a spline alvo para permitir imediatamente selecionar outra spline ou face e iniciar um novo processo limpo
                self.target_spline_name = None
                self.lbl_led_spline.setText(self._tr("led_spline_empty", "Nenhuma spline selecionada"))
                self.lbl_led_spline.setStyleSheet("color: #3FB8AF; font-weight: 600; font-size: 9.5px;")
        else:
            self._set_status(self._tr("st_err_led", f"Erro ao gerar LED: {res.get('error', '')}", err=res.get('error', '')), is_error=True)

    def _on_generate_led_clicked(self):
        self._call_create_led(is_preview=False)

    def _on_new_led_clicked(self):
        """Reseta o processo atual para permitir selecionar uma nova spline ou face do zero."""
        self.target_spline_name = None
        self.lbl_led_spline.setText(self._tr("led_spline_empty", "Nenhuma spline selecionada"))
        self.lbl_led_spline.setStyleSheet("color: #3FB8AF; font-weight: 600; font-size: 9.5px;")
        self._set_status(self._tr("st_led_reset", "Processo de LED resetado. Selecione uma nova spline ou face."))

    def _on_remove_led_clicked(self):
        res = max_bridge.remove_viewport_led(self.target_spline_name)
        if res.get("success"):
            self.target_spline_name = None
            self.lbl_led_spline.setText(self._tr("led_spline_empty", "Nenhuma spline selecionada"))
            self.lbl_led_spline.setStyleSheet("color: #3FB8AF; font-weight: 600; font-size: 9.5px;")
            self._set_status(self._tr("st_led_removed", "Efeito LED removido da cena."))
        else:
            self._set_status(self._tr("st_error_fmt", f"Erro: {res.get('error')}", err=res.get('error')), is_error=True)

    # =========================================================================
    # ESCALA & MANEQUINS HUMANOS (AI DUMMIES)
    # =========================================================================

    def _init_floor_level(self):
        res = max_bridge.get_detected_floor()
        if isinstance(res, dict):
            z = res.get("floor_z", 0.0)
            nm = res.get("floor_name", "Padrão")
        else:
            z = float(res) if res is not None else 0.0
            nm = "Padrão"
        self.spn_floor_z.setValue(z)
        self.lbl_floor_detected.setText(f"Piso: {nm} (Z = {z:.1f} cm)")

    def _on_pick_floor_clicked(self):
        self._set_status(self._tr("st_floor_pick_hint", "Clique no piso na viewport do 3ds Max..."))
        QtWidgets.QApplication.processEvents()
        res = max_bridge.pick_floor_surface()
        if res.get("success"):
            z = res.get("floor_z", 0.0)
            node = res.get("floor_name", "Objeto")
            self._last_floor_node = node
            self.spn_floor_z.setValue(z)
            self._refresh_floor_label()
            self._set_status(self._tr("st_floor_detected", f"Piso detectado: '{node}' a Z = {z:.1f} cm", name=node, z=z))
        else:
            self._set_status(self._tr("st_floor_cancelled", "Seleção de piso cancelada."))

    def _on_use_sel_floor_clicked(self):
        cur_sel = max_bridge.rt.selection
        if not cur_sel or len(cur_sel) == 0:
            self._set_status(self._tr("st_floor_none_sel", "Nenhum objeto selecionado para piso."), is_error=True)
            return
        node = cur_sel[0]
        z = float(node.min.z)
        self.spn_floor_z.setValue(z)
        self.lbl_floor_detected.setText(f"Piso ({node.name}): Z = {z:.1f} cm")
        self._set_status(self._tr("st_floor_set", f"Piso definido a partir de '{node.name}' (Z = {z:.1f} cm).", name=node.name, z=z))

    def _on_snap_floor_clicked(self):
        z = self.spn_floor_z.value()
        res = max_bridge.snap_selected_to_floor(z)
        if res.get("success"):
            cnt = res.get("count", 0)
            self._set_status(self._tr("st_floor_snapped", f"{cnt} objeto(s) nivelado(s) perfeitamente no piso Z = {z:.1f} cm!", n=cnt, z=z))
        else:
            self._set_status(self._tr("st_error_fmt", f"Erro: {res.get('error')}", err=res.get('error')), is_error=True)

    def _on_card_viewport_drop(self, model_id, screen_x, screen_y):
        z = self.spn_floor_z.value()
        res = max_bridge.drop_scale_model_at_screen_pos(model_id, screen_x, screen_y, floor_z=z, lang=self.current_lang)
        if res.get("success"):
            nm = res.get("dummy_name", "Dummy")
            self._set_status(f"✓ Manequim '{nm}' posicionado na superfície!")
        else:
            err = res.get("error", "")
            if "fora da viewport" not in err.lower():
                self._set_status(f"Erro: {err}", is_error=True)

    def _on_inject_dummy(self, dummy_type):
        z = self.spn_floor_z.value()
        res = max_bridge.inject_reference_dummy(dummy_type=dummy_type, floor_z=z, lang=self.current_lang)
        if res.get("success"):
            nm = res.get("dummy_name", "Dummy")
            self._set_status(self._tr("st_dummy_injected", f"Manequim '{nm}' inserido no piso Z = {z:.1f} cm!", name=nm, z=z))
        else:
            self._set_status(self._tr("st_error_fmt", f"Erro: {res.get('error')}", err=res.get('error')), is_error=True)

    def _on_open_scale_gallery(self):
        try:
            import flow_ai_scale_dialog
            if hasattr(self, "_scale_gallery_dlg") and self._scale_gallery_dlg:
                self._scale_gallery_dlg.close()
                self._scale_gallery_dlg.deleteLater()
            z = self.spn_floor_z.value()
            self._scale_gallery_dlg = flow_ai_scale_dialog.FlowScaleGalleryDialog(
                current_floor_z=z, 
                theme=self.current_theme,
                lang=self.current_lang,
                parent=self.parentWidget(),
                ui_scale=self.ui_scale,
            )
            self._scale_gallery_dlg.person_inserted.connect(self._on_person_inserted_from_gallery)
            self._dock_tool(self._scale_gallery_dlg, self._scale_gallery_dlg.header)
            self._scale_gallery_dlg.show()
            self._position_tools()
        except Exception as e:
            self._set_status(f"Erro ao abrir catálogo: {e}", is_error=True)

    def _on_person_inserted_from_gallery(self, name, floor_z):
        self._set_status(self._tr("st_dummy_injected", f"Manequim '{name}' inserido no piso Z = {floor_z:.1f} cm!", name=name, z=floor_z))

    def _on_random_dummy(self):
        try:
            import flow_ai_scale_manager
            import random
            models = flow_ai_scale_manager.MODELS_METADATA
            chosen = random.choice(models)["id"]
            self._on_inject_dummy(chosen)
        except Exception as e:
            self._set_status(f"Erro ao sortear: {e}", is_error=True)

    def _on_rotate_dummy_to_camera(self):
        res = max_bridge.rotate_scale_to_camera()
        if res.get("success"):
            self._set_status("Pessoa selecionada alinhada de frente para a câmera!")
        else:
            self._set_status("Nenhuma pessoa selecionada ou câmera ativa.", is_error=True)

    def _on_delete_dummies_clicked(self):
        res = max_bridge.delete_reference_dummies()
        if res.get("success"):
            cnt = res.get("deleted_count", 0)
            self._set_status(self._tr("st_dummies_removed", f"{cnt} manequim(ns) removido(s) da cena.", n=cnt))
        else:
            self._set_status(self._tr("st_error_fmt", f"Erro: {res.get('error')}", err=res.get('error')), is_error=True)

    # =========================================================================
    # AUXILIARES DE STATUS & SCENE INFO
    # =========================================================================

    def _tr(self, key, default=None, **kwargs):
        t = TRANSLATIONS.get(self.current_lang, TRANSLATIONS["pt"])
        val = t.get(key, default if default is not None else key)
        if kwargs:
            try:
                return val.format(**kwargs)
            except Exception:
                return val
        return val

    def _set_status(self, msg, is_error=False):
        prefix = self._tr("status_prefix", "Status")
        color = "#F87171" if is_error else ("#3FB8AF" if self.current_theme == "dark" else "#2FA098")
        self.lbl_status.setText(f"{prefix}: {msg}")
        self.lbl_status.setStyleSheet(scale_stylesheet(f"color: {color}; font-size: 8.5px; font-weight: 600;", self.ui_scale))

    def _on_accordion_toggled(self, active_section, is_expanded):
        if is_expanded and self.pill_auto_close_tabs.isChecked():
            for s in self.accordion_sections:
                if s != active_section:
                    s.set_expanded(False)


_GLOBAL_HUB_INSTANCE = None

def show_hub():
    global _GLOBAL_HUB_INSTANCE
    parent = None
    try:
        import qtmax
        parent = qtmax.GetQMaxMainWindow()
    except Exception:
        pass
        
    app = QtWidgets.QApplication.instance()
    if app:
        for w in app.topLevelWidgets():
            if (isinstance(w, FlowAIToolsWindow) or
                    w.windowTitle() in ("Flow AI Tools", "Flow AI Tools")):
                try:
                    w.close()
                    w.deleteLater()
                except Exception:
                    pass
                    
    _GLOBAL_HUB_INSTANCE = FlowAIToolsWindow(parent=parent)
    _GLOBAL_HUB_INSTANCE.show()
    _GLOBAL_HUB_INSTANCE.raise_()
    _GLOBAL_HUB_INSTANCE.activateWindow()
    return _GLOBAL_HUB_INSTANCE


if __name__ == "__main__":
    app = QtWidgets.QApplication.instance()
    standalone = False
    if not app:
        app = QtWidgets.QApplication(sys.argv)
        standalone = True
    win = show_hub()
    if standalone:
        sys.exit(app.exec_())

