# -*- coding: utf-8 -*-
"""
================================================================================
Flow Hub - Core Engine & Tool Registry
Author: Nick Rauen (2026)
Contact: nicolaurauen@gmail.com | WhatsApp: +55 (47) 9.9775-5904
Category: Flow_Scripts
Version: 1.0.7
Last Updated: 2026-11-27
================================================================================
"""

import os
import sys
import json
import importlib
import subprocess
import webbrowser

# Qt / PySide Detection
try:
    from PySide6 import QtWidgets, QtCore, QtGui
except ImportError:
    try:
        from PySide2 import QtWidgets, QtCore, QtGui
    except ImportError:
        pass

# 3ds Max Integration Detection
IN_MAX = False
rt = None
try:
    import pymxs
    rt = pymxs.runtime
    IN_MAX = True
except Exception:
    IN_MAX = False

__version__ = "1.0.7"
SCRIPT_VERSION = __version__

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_FILE = os.path.join(BASE_DIR, "flow_hub_config.json")


def get_max_main_window():
    """Retorna a QMainWindow do 3ds Max como parent para as janelas Qt."""
    try:
        import qtmax
        return qtmax.GetQMaxMainWindow()
    except Exception:
        pass

    try:
        app = QtWidgets.QApplication.instance()
        if app:
            for widget in app.topLevelWidgets():
                if "3ds Max" in widget.windowTitle() or widget.inherits("QMainWindow"):
                    return widget
    except Exception:
        pass
    return None


def execute_maxscript(code):
    """Executa comando MaxScript de forma segura."""
    if IN_MAX and rt:
        try:
            return rt.execute(code)
        except Exception as e:
            print(f"[FlowHub] Erro executando MaxScript: {e}")
    return None


def load_config():
    """Carrega as configurações salvas do Flow Hub (posição do HUD, tema, idioma)."""
    default_config = {
        "hud_pos_x": 100,
        "hud_pos_y": 100,
        "hud_visible": True,
        "theme": "dark",
        "language": "pt",
        "window_x": -1,
        "window_y": -1
    }
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                default_config.update(data)
        except Exception:
            pass
    return default_config


def save_config(config_dict):
    """Salva as configurações do Flow Hub no disco."""
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(config_dict, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"[FlowHub] Erro ao salvar config: {e}")

# ==============================================================================
# CATALOGO OFICIAL DOS 7 SCRIPTS FLOW (METADATA & EXECUCAO)
# ==============================================================================

TOOLS_CATALOG = [
    {
        "id": "scene_flow",
        "name": "Scene Flow",
        "version": "v1.21",
        "category": "Scene & Camera",
        "accent": "#22c55e",
        "bg_accent": "rgba(34, 197, 94, 0.12)",
        "description": "O gerenciador mestre de cenas para 3ds Max e Corona: Câmeras, Sol, HDRI, Layers, Overrides e Batch Render.",
        "search_terms": "scene flow camera sun hdri layers batch render overrides corona",
        "svg_icon": """<svg viewBox="0 0 64 64" fill="none">
            <path d="M32 12L12 22l20 10 20-10-20-10z" stroke="#22c55e" stroke-width="3" fill="rgba(34,197,94,0.15)"/>
            <path d="M12 32l20 10 20-10" stroke="#22c55e" stroke-width="3" stroke-linecap="round"/>
            <path d="M12 42l20 10 20-10" stroke="#22c55e" stroke-width="3" stroke-linecap="round"/>
            <circle cx="48" cy="16" r="5" fill="#facc15"/>
        </svg>""",
        "launch_type": "python_module",
        "paths": [
            r"C:\Users\Nick\Documents\Antigravity\Scripts\MaxSceneManager",
            os.path.join(os.path.expanduser("~"), r"AppData\Local\Autodesk\3dsMax\2024 - 64bit\ENU\scripts\SceneFlow\MaxSceneManager"),
            os.path.join(os.path.expanduser("~"), r"AppData\Local\Autodesk\3dsMax\2024 - 64bit\ENU\scripts\MaxSceneManager")
        ],
        "module_name": "scene_flow_launcher",
        "launch_func": "show_scene_manager"
    },
    {
        "id": "flow_path_light",
        "name": "Flow Path Light",
        "version": "v1.0",
        "category": "Lighting Studio",
        "accent": "#eab308",
        "bg_accent": "rgba(234, 179, 8, 0.12)",
        "description": "Distribuição e orientação adaptativa de luzes Corona ao longo de splines e caminhos 3D com curvatura dinâmica.",
        "search_terms": "path light spline curve distribution corona light rail neon",
        "svg_icon": """<svg viewBox="0 0 64 64" fill="none">
            <path d="M12 48 C 18 16, 46 16, 52 48" stroke="#eab308" stroke-width="3.5" stroke-linecap="round"/>
            <circle cx="12" cy="48" r="5" fill="#eab308"/>
            <circle cx="24" cy="28" r="4.5" fill="#eab308"/>
            <circle cx="40" cy="28" r="4.5" fill="#eab308"/>
            <circle cx="52" cy="48" r="5" fill="#eab308"/>
            <line x1="24" y1="28" x2="20" y2="44" stroke="#fff" stroke-width="2" stroke-linecap="round"/>
            <line x1="40" y1="28" x2="44" y2="44" stroke="#fff" stroke-width="2" stroke-linecap="round"/>
        </svg>""",
        "launch_type": "python_module",
        "paths": [
            r"C:\Users\Nick\Documents\Antigravity\Scripts\FlowPathLight_Package",
            os.path.join(os.path.expanduser("~"), r"AppData\Local\Autodesk\3dsMax\2024 - 64bit\ENU\scripts\FlowPathLight")
        ],
        "module_name": "flow_path_light_launcher",
        "launch_func": "show_ui"
    },
    {
        "id": "merge_flow",
        "name": "Merge Flow",
        "version": "v1.0",
        "category": "Asset Management",
        "accent": "#38bdf8",
        "bg_accent": "rgba(56, 189, 248, 0.12)",
        "description": "Substituto moderno do Merge nativo do 3ds Max com filtros, organização por layers e multisseleção avançada.",
        "search_terms": "merge import asset file layers matching smart merge",
        "svg_icon": """<svg viewBox="0 0 64 64" fill="none">
            <path d="M14 16l18 18M14 16h14M14 16v14" stroke="#38bdf8" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M50 16L32 34M50 16H36M50 16v14" stroke="#38bdf8" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>
            <rect x="22" y="30" width="20" height="24" rx="4" fill="rgba(56, 189, 248, 0.15)" stroke="#38bdf8" stroke-width="3.5"/>
            <line x1="32" y1="38" x2="32" y2="46" stroke="#fff" stroke-width="3" stroke-linecap="round"/>
            <line x1="28" y1="42" x2="36" y2="42" stroke="#fff" stroke-width="3" stroke-linecap="round"/>
        </svg>""",
        "launch_type": "python_module",
        "paths": [
            r"C:\Users\Nick\Documents\Antigravity\Scripts\SmartMerge",
            os.path.join(os.path.expanduser("~"), r"AppData\Local\Autodesk\3dsMax\2024 - 64bit\ENU\scripts\SmartMerge"),
            os.path.join(os.path.expanduser("~"), r"AppData\Local\Autodesk\3dsMax\2025 - 64bit\ENU\scripts\SmartMerge")
        ],
        "module_name": "smart_merge_launcher",
        "launch_func": "show_smart_merge"
    },
    {
        "id": "vector_flow",
        "name": "Vector Flow",
        "version": "v1.0",
        "category": "Geometry & Spline",
        "accent": "#d946ef",
        "bg_accent": "rgba(217, 70, 239, 0.12)",
        "description": "Conversor profissional de vetores e imagens (AI, SVG, PDF, CDR, PNG) em Splines editáveis nativas (SplineShape).",
        "search_terms": "vector spline image to spline png svg ai cdr pdf logo text",
        "svg_icon": """<svg viewBox="0 0 64 64" fill="none">
            <path d="M12 50 C 16 16, 48 16, 52 50" stroke="#d946ef" stroke-width="3.5" stroke-linecap="round"/>
            <line x1="20" y1="24" x2="44" y2="24" stroke="#e879f9" stroke-width="2" stroke-dasharray="2 2"/>
            <circle cx="20" cy="24" r="3.5" fill="#e879f9"/>
            <circle cx="44" cy="24" r="3.5" fill="#e879f9"/>
            <rect x="28" y="20" width="8" height="8" rx="1.5" fill="#fff" stroke="#c026d3" stroke-width="2"/>
            <rect x="8" y="46" width="8" height="8" rx="1.5" fill="#fff" stroke="#c026d3" stroke-width="2"/>
            <rect x="48" y="46" width="8" height="8" rx="1.5" fill="#fff" stroke="#c026d3" stroke-width="2"/>
        </svg>""",
        "launch_type": "python_module",
        "paths": [
            r"C:\Users\Nick\Documents\Antigravity\PNG para Spline",
            os.path.join(os.path.expanduser("~"), r"AppData\Local\Autodesk\3dsMax\2024 - 64bit\ENU\scripts\VectorFlow")
        ],
        "module_name": "VectorFlow",
        "launch_func": "show_ui"
    },
    {
        "id": "ies_flow_browser",
        "name": "IES Flow Browser",
        "version": "v1.0",
        "category": "Lighting Studio",
        "accent": "#f97316",
        "bg_accent": "rgba(249, 115, 22, 0.12)",
        "description": "Estúdio e navegador fotométrico com preview em tempo real de Wall Wash (3D) e Curva Polar Candela.",
        "search_terms": "ies light lights photometric wall wash candela corona vray",
        "svg_icon": """<svg viewBox="0 0 64 64" fill="none">
            <line x1="28" y1="22" x2="10" y2="52" stroke="#fed7aa" stroke-width="3" stroke-linecap="round"/>
            <line x1="36" y1="22" x2="54" y2="52" stroke="#fed7aa" stroke-width="3" stroke-linecap="round"/>
            <polygon points="32,38 52,48 32,58 12,48" stroke="#f97316" stroke-width="3" fill="rgba(249,115,22,0.15)"/>
            <rect x="28" y="10" width="8" height="34" rx="2" fill="#f97316"/>
            <rect x="28" y="10" width="8" height="8" rx="2" fill="#fed7aa"/>
            <circle cx="32" cy="48" r="3" fill="#fff"/>
        </svg>""",
        "launch_type": "python_module",
        "paths": [
            r"C:\Users\Nick\Documents\Antigravity\Scripts\IESFlowBrowser",
            os.path.join(os.path.expanduser("~"), r"AppData\Local\Autodesk\3dsMax\2024 - 64bit\ENU\scripts\IESFlowBrowser"),
            os.path.join(os.path.expanduser("~"), r"AppData\Local\Autodesk\3dsMax\2025 - 64bit\ENU\scripts\IESFlowBrowser")
        ],
        "module_name": "ies_browser_launcher",
        "launch_func": "show_ies_browser"
    },
    {
        "id": "batch_fbx",
        "name": "Batch FBX Importer",
        "version": "v1.0",
        "category": "Import & Assets",
        "accent": "#3b82f6",
        "bg_accent": "rgba(59, 130, 246, 0.12)",
        "description": "Importação em lote de múltiplos arquivos FBX com conversão automática para materiais Corona PBR e organização.",
        "search_terms": "fbx batch import corona pbr materials models mesh",
        "svg_icon": """<svg viewBox="0 0 64 64" fill="none">
            <polygon points="32,14 48,24 32,34 16,24" fill="#60a5fa" stroke="#93c5fd" stroke-width="1.8"/>
            <polygon points="16,24 32,34 32,52 16,42" fill="#2563eb" stroke="#3b82f6" stroke-width="1.8"/>
            <polygon points="32,34 48,24 48,42 32,52" fill="#1d4ed8" stroke="#3b82f6" stroke-width="1.8"/>
            <polygon points="32,20 40,30 35,30 35,42 29,42 29,30 24,30" fill="#ffffff"/>
        </svg>""",
        "launch_type": "maxscript",
        "macro_category": "Flow Tools",
        "macro_name": "BatchFBXImporter",
        "file_name": "Batch_FBX_Importer.ms",
        "paths": [
            r"C:\Users\Nick\Documents\Antigravity\Scripts",
            os.path.join(os.path.expanduser("~"), r"AppData\Local\Autodesk\3dsMax\2024 - 64bit\ENU\scripts\FlowHub\tools"),
            os.path.join(os.path.expanduser("~"), r"AppData\Local\Autodesk\3dsMax\2024 - 64bit\ENU\scripts")
        ]
    },
    {
        "id": "batch_dwg",
        "name": "Batch DWG Importer",
        "version": "v1.0",
        "category": "Import & CAD",
        "accent": "#ef4444",
        "bg_accent": "rgba(239, 68, 68, 0.12)",
        "description": "Importação automatizada e organização em lote de arquivos DWG no 3ds Max sem substituição acidental de layers.",
        "search_terms": "dwg autocad cad batch import layers architecture blueprint",
        "svg_icon": """<svg viewBox="0 0 64 64" fill="none">
            <polygon points="32,14 50,26 32,38 14,26" fill="#b91c1c" stroke="#ef4444" stroke-width="1.8"/>
            <polygon points="14,26 32,38 32,52 14,40" fill="#dc2626" stroke="#ef4444" stroke-width="1.8"/>
            <polygon points="32,38 50,26 50,40 32,52" fill="#991b1b" stroke="#ef4444" stroke-width="1.8"/>
            <polygon points="32,20 40,30 35,30 35,42 29,42 29,30 24,30" fill="#ffffff"/>
        </svg>""",
        "launch_type": "maxscript",
        "macro_category": "Flow Tools",
        "macro_name": "BatchDWGImporter",
        "file_name": "Batch_DWG_Importer.ms",
        "paths": [
            r"C:\Users\Nick\Documents\Antigravity\Scripts",
            os.path.join(os.path.expanduser("~"), r"AppData\Local\Autodesk\3dsMax\2024 - 64bit\ENU\scripts\FlowHub\tools"),
            os.path.join(os.path.expanduser("~"), r"AppData\Local\Autodesk\3dsMax\2024 - 64bit\ENU\scripts")
        ]
    },
    {
        "id": "flow_ai_tools",
        "name": "Flow AI Tools",
        "version": "",
        "category": "AI & Viewport Studio",
        "accent": "#3FB8AF",
        "bg_accent": "rgba(63, 184, 175, 0.12)",
        "description": "Fluxo AI Viewport completo: Câmera, Guias de Composição, Backdrop 2D, Viewport Shader, Mirror, LEDs e Placeholders.",
        "search_terms": "flow ai tools viewport shader mirror guides backdrop led scale placeholders camera",
        "svg_icon": """<svg viewBox="0 0 64 64" fill="none">
            <rect x="6" y="6" width="52" height="52" rx="14" fill="#3FB8AF"/>
            <path d="M22 44V20h18v5H28v5h10v5H28v9h-6z" fill="#ffffff"/>
            <path d="M47 12l2 5 5 2-5 2-2 5-2-5-5-2 5-2 2-5z" fill="#ffffff"/>
        </svg>""",
        "launch_type": "python_module",
        "paths": [
            os.path.join(
                str(rt.getDir(rt.Name("userScripts"))) if IN_MAX else os.path.dirname(BASE_DIR),
                "Flow_AI_Tools",
            ),
        ],
        "module_name": "flow_ai_hub_window",
        "launch_func": "show_hub"
    }
]


_flow_ai_tool = next(tool for tool in TOOLS_CATALOG if tool["id"] == "flow_ai_tools")
try:
    with open(os.path.join(_flow_ai_tool["paths"][0], "version.json"), encoding="utf-8-sig") as version_file:
        _flow_ai_version = json.load(version_file).get("version")
    if isinstance(_flow_ai_version, str) and _flow_ai_version:
        _flow_ai_tool["version"] = f"v{_flow_ai_version}"
except (OSError, ValueError, AttributeError):
    pass


def launch_tool(tool_id):
    """Localiza e executa a ferramenta especificada de forma segura."""
    tool_meta = next((t for t in TOOLS_CATALOG if t["id"] == tool_id), None)
    if not tool_meta:
        print(f"[FlowHub] Ferramenta '{tool_id}' não encontrada no catálogo.")
        return False

    launch_type = tool_meta.get("launch_type", "python_module")

    # Caso 1: Script MaxScript (.ms ou MacroScript)
    if launch_type == "maxscript":
        macro_cat = tool_meta.get("macro_category")
        macro_nm = tool_meta.get("macro_name")
        if macro_cat and macro_nm and IN_MAX:
            try:
                rt.macros.run(macro_cat, macro_nm)
                print(f"[FlowHub] MacroScript '{macro_cat}:{macro_nm}' disparada com sucesso!")
                return True
            except Exception as e:
                print(f"[FlowHub] Tentando fileIn após fallback em macros.run: {e}")

        # Fallback via fileIn
        ms_file = tool_meta.get("file_name")
        for p in tool_meta.get("paths", []):
            candidate = os.path.join(p, ms_file) if ms_file else p
            if os.path.exists(candidate):
                clean_path = candidate.replace("\\", "/")
                execute_maxscript(f'fileIn "{clean_path}"')
                print(f"[FlowHub] Ferramenta MaxScript '{tool_meta['name']}' carregada de '{clean_path}'.")
                return True
        print(f"[FlowHub] Script MaxScript '{tool_meta['name']}' não encontrado.")
        return False

    # Caso 2: Módulo Python
    target_dir = None
    for p in tool_meta.get("paths", []):
        if os.path.exists(p):
            target_dir = p
            break

    if not target_dir:
        msg = f"Diretório da ferramenta '{tool_meta['name']}' não encontrado nos caminhos configurados."
        print(f"[FlowHub] {msg}")
        try:
            QtWidgets.QMessageBox.warning(None, "Flow Hub - Aviso", msg)
        except Exception:
            pass
        return False

    if tool_id == "flow_ai_tools":
        target_key = os.path.normcase(os.path.realpath(target_dir))
        for name, module in list(sys.modules.items()):
            if not name.startswith("flow_ai_"):
                continue
            origin = getattr(module, "__file__", None)
            if origin and os.path.normcase(os.path.realpath(os.path.dirname(origin))) != target_key:
                # The AI package also has modules nested beneath its own folder.
                if not os.path.normcase(os.path.realpath(origin)).startswith(target_key + os.sep):
                    del sys.modules[name]
        if target_dir in sys.path:
            sys.path.remove(target_dir)
        sys.path.insert(0, target_dir)
    elif target_dir not in sys.path:
        sys.path.insert(0, target_dir)

    module_name = tool_meta.get("module_name")
    launch_func_name = tool_meta.get("launch_func")

    try:
        mod = importlib.import_module(module_name)
        importlib.reload(mod)

        if hasattr(mod, launch_func_name):
            func = getattr(mod, launch_func_name)
            func()
            print(f"[FlowHub] Ferramenta '{tool_meta['name']}' disparada com sucesso!")
            return True
        else:
            print(f"[FlowHub] Função '{launch_func_name}' não encontrada no módulo '{module_name}'.")
            return False

    except Exception as e:
        print(f"[FlowHub] Erro ao disparar '{tool_meta['name']}': {e}")
        try:
            QtWidgets.QMessageBox.critical(
                None, "Flow Hub - Erro",
                f"Erro ao disparar '{tool_meta['name']}':\n{str(e)}"
            )
        except Exception:
            pass
        return False
