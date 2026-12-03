# -*- coding: utf-8 -*-
"""
Max Scene Manager - Modern UI (Pulze Style)
Interface modular com Quadrantes/Cards para 3ds Max 2024 e Corona Renderer.
"""

__version__ = "2.0"
SCRIPT_VERSION = "2.0"

import sys
import os
import time
import tempfile
import collections

try:
    from PySide6 import QtWidgets, QtCore, QtGui, QtSvg
    QT_VERSION = 6
except ImportError:
    from PySide2 import QtWidgets, QtCore, QtGui, QtSvg
    QT_VERSION = 5

from pymxs import runtime as rt

try:
    from .scene_flow_core import SceneManagerData, MaxSceneTools, apply_scene_setup, matrix_to_list, list_to_matrix, sync_tracked_objects, set_node_hidden_recursive, set_node_prop_recursive
except Exception:
    try:
        from scene_flow_core import SceneManagerData, MaxSceneTools, apply_scene_setup, matrix_to_list, list_to_matrix, sync_tracked_objects, set_node_hidden_recursive, set_node_prop_recursive
    except Exception:
        try:
            from .core import SceneManagerData, MaxSceneTools, apply_scene_setup, matrix_to_list, list_to_matrix, sync_tracked_objects, set_node_hidden_recursive, set_node_prop_recursive
        except Exception:
            from core import SceneManagerData, MaxSceneTools, apply_scene_setup, matrix_to_list, list_to_matrix, sync_tracked_objects, set_node_hidden_recursive, set_node_prop_recursive


def get_scene_flow_assets_dir():
    candidates = [
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets"),
        os.path.join(os.path.expanduser("~"), r"AppData\Local\Autodesk\3dsMax\2024 - 64bit\ENU\scripts\SceneFlow\MaxSceneManager\assets"),
        r"C:\Users\Nick\Documents\Antigravity\Scripts\MaxSceneManager\assets"
    ]
    for c in candidates:
        if os.path.exists(c):
            return c
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")

# =====================================================================
# ÍCONES MINIMALISTAS VETORIAIS (FILL STYLE)
# Estilo moderno com silhuetas sólidas, cantos suaves e monochrome limpo
# =====================================================================
SVG_ICONS = {
    "sun": """<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="5" fill="currentColor"/><rect x="10.5" y="1" width="3" height="4" rx="1.5" fill="currentColor"/><rect x="10.5" y="19" width="3" height="4" rx="1.5" fill="currentColor"/><rect x="1" y="10.5" width="4" height="3" rx="1.5" fill="currentColor"/><rect x="19" y="10.5" width="4" height="3" rx="1.5" fill="currentColor"/><g transform="rotate(45 12 12)"><rect x="10.5" y="1" width="3" height="4" rx="1.5" fill="currentColor"/><rect x="10.5" y="19" width="3" height="4" rx="1.5" fill="currentColor"/><rect x="1" y="10.5" width="4" height="3" rx="1.5" fill="currentColor"/><rect x="19" y="10.5" width="4" height="3" rx="1.5" fill="currentColor"/></g></svg>""",
    "camera": """<svg viewBox="0 0 24 24"><path d="M4 7C2.9 7 2 7.9 2 9V18C2 19.1 2.9 20 4 20H20C21.1 20 22 19.1 22 18V9C22 7.9 21.1 7 20 7H16.8L15.6 5.2C15.2 4.5 14.5 4 13.7 4H10.3C9.5 4 8.8 4.5 8.4 5.2L7.2 7H4Z" fill="currentColor"/><circle cx="12" cy="13.5" r="4" fill="#242427"/><circle cx="12" cy="13.5" r="2.2" fill="currentColor"/></svg>""",
    "aspect": """<svg viewBox="0 0 24 24"><path fill-rule="evenodd" clip-rule="evenodd" d="M3 5C3 3.9 3.9 3 5 3H19C20.1 3 21 3.9 21 5V19C21 20.1 20.1 21 19 21H5C3.9 21 3 20.1 3 19V5ZM6 6H18V18H6V6Z" fill="currentColor"/><rect x="9" y="10" width="6" height="4" rx="1" fill="currentColor"/></svg>""",
    "env": """<svg viewBox="0 0 24 24"><path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-1 17.93c-3.95-.49-7-3.85-7-7.93 0-.62.08-1.21.21-1.79L9 15v1c0 1.1.9 2 2 2v1.93zm6.9-2.54c-.26-.81-1-1.39-1.9-1.39h-1v-3c0-.55-.45-1-1-1H8v-2h2c.55 0 1-.45 1-1V7h2c1.1 0 2-.9 2-2v-.41c2.93 1.19 5 4.06 5 7.41 0 2.08-.8 3.97-2.1 5.39z" fill="currentColor"/></svg>""",
    "layers": """<svg viewBox="0 0 24 24"><path d="M12 2L2 7L12 12L22 7L12 2Z" fill="currentColor"/><path d="M2 12L12 17L22 12L20 11L12 15L4 11L2 12Z" fill="currentColor"/><path d="M2 17L12 22L22 17L20 16L12 20L4 16L2 17Z" fill="currentColor"/></svg>""",
    "objects": """<svg viewBox="0 0 24 24"><path d="M12 2L3 7L12 12L21 7L12 2Z" fill="currentColor"/><path d="M2.5 8.5L11.5 13.5V22L2.5 17V8.5Z" fill="currentColor" opacity="0.85"/><path d="M12.5 13.5L21.5 8.5V17L12.5 22V13.5Z" fill="currentColor" opacity="0.65"/></svg>""",
    "copy": """<svg viewBox="0 0 24 24"><path d="M4 4C2.9 4 2 4.9 2 6V15C2 16.1 2.9 17 4 17H5V7C5 5.9 5.9 5 7 5H15V4C15 2.9 14.1 2 13 2H6C4.9 2 4 2.9 4 4Z" fill="currentColor" opacity="0.5"/><path d="M8 7C6.9 7 6 7.9 6 9V19C6 20.1 6.9 21 8 21H18C19.1 21 20 20.1 20 19V9C20 7.9 19.1 7 18 7H8Z" fill="currentColor"/></svg>""",
    "paste": """<svg viewBox="0 0 24 24"><path d="M8 2C7.45 2 7 2.45 7 3V4H5C3.9 4 3 4.9 3 6V20C3 21.1 3.9 22 5 22H19C20.1 22 21 21.1 21 20V6C21 4.9 20.1 4 19 4H17V3C17 2.45 16.55 2 16 2H8ZM9 4H15V5C15 5.55 14.55 6 14 6H10C9.45 6 9 5.55 9 5V4Z" fill="currentColor"/><rect x="7" y="11" width="10" height="2" rx="1" fill="#242427"/><rect x="7" y="15" width="7" height="2" rx="1" fill="#242427"/></svg>""",
    "eye": """<svg viewBox="0 0 24 24"><path fill-rule="evenodd" clip-rule="evenodd" d="M12 4.5C7 4.5 2.73 7.61 1 12C2.73 16.39 7 19.5 12 19.5C17 19.5 21.27 16.39 23 12C21.27 7.61 17 4.5 12 4.5ZM12 16.5C9.51 16.5 7.5 14.49 7.5 12C7.5 9.51 9.51 7.5 12 7.5C14.49 7.5 16.5 9.51 16.5 12C16.5 14.49 14.49 16.5 12 16.5ZM12 9.5C10.62 9.5 9.5 10.62 9.5 12C9.5 13.38 10.62 14.5 12 14.5C13.38 14.5 14.5 13.38 14.5 12C14.5 10.62 13.38 9.5 12 9.5Z" fill="currentColor"/></svg>""",
    "cursor": """<svg viewBox="0 0 24 24"><path d="M4 2L11 20L14 13.5L20.5 10.5L4 2Z" fill="currentColor"/></svg>""",
    "lock": """<svg viewBox="0 0 24 24"><path d="M12 2C9.8 2 8 3.8 8 6V8H6C4.9 8 4 8.9 4 10V20C4 21.1 4.9 22 6 22H18C19.1 22 20 21.1 20 20V10C20 8.9 19.1 8 18 8H16V6C16 3.8 14.2 2 12 2ZM10 6C10 4.9 10.9 4 12 4C13.1 4 14 4.9 14 6V8H10V6ZM12 13C12.8 13 13.5 13.7 13.5 14.5C13.5 15.1 13.1 15.6 12.6 15.9L13 18H11L11.4 15.9C10.9 15.6 10.5 15.1 10.5 14.5C10.5 13.7 11.2 13 12 13Z" fill="currentColor"/></svg>""",
    "unlock": """<svg viewBox="0 0 24 24"><path d="M12 2C9.8 2 8 3.8 8 6H10C10 4.9 10.9 4 12 4C13.1 4 14 4.9 14 6V8H6C4.9 8 4 8.9 4 10V20C4 21.1 4.9 22 6 22H18C19.1 22 20 21.1 20 20V10C20 8.9 19.1 8 18 8H16V6C16 3.8 14.2 2 12 2ZM12 13C12.8 13 13.5 13.7 13.5 14.5C13.5 15.1 13.1 15.6 12.6 15.9L13 18H11L11.4 15.9C10.9 15.6 10.5 15.1 10.5 14.5C10.5 13.7 11.2 13 12 13Z" fill="currentColor"/></svg>""",
    "grab": """<svg viewBox="0 0 24 24"><path d="M11 2H13V12L16.5 8.5L17.9 9.9L12 15.8L6.1 9.9L7.5 8.5L11 12V2Z" fill="currentColor"/><path d="M4 17V20C4 20.6 4.4 21 5 21H19C19.6 21 20 20.6 20 20V17H22V20C22 21.7 20.7 23 19 23H5C3.3 23 2 21.7 2 20V17H4Z" fill="currentColor"/></svg>""",
    "trash": """<svg viewBox="0 0 24 24"><path d="M9 3V4H4V6H5V19C5 20.7 6.3 22 8 22H16C17.7 22 19 20.7 19 19V6H20V4H15V3C15 2.45 14.55 2 14 2H10C9.45 2 9 2.45 9 3ZM7 6H17V19C17 19.55 16.55 20 16 20H8C7.45 20 7 19.55 7 19V6Z" fill="currentColor"/><rect x="9" y="8" width="2" height="9" rx="1" fill="currentColor"/><rect x="13" y="8" width="2" height="9" rx="1" fill="currentColor"/></svg>""",
    "duplicate": """<svg viewBox="0 0 24 24"><path d="M4 4C2.9 4 2 4.9 2 6V15C2 16.1 2.9 17 4 17H5V7C5 5.9 5.9 5 7 5H15V4C15 2.9 14.1 2 13 2H6C4.9 2 4 2.9 4 4Z" fill="currentColor" opacity="0.5"/><path d="M8 7C6.9 7 6 7.9 6 9V19C6 20.1 6.9 21 8 21H18C19.1 21 20 20.1 20 19V9C20 7.9 19.1 7 18 7H8Z" fill="currentColor"/></svg>""",
    "plus": """<svg viewBox="0 0 24 24"><path d="M10.5 4C10.5 3.17 11.17 2.5 12 2.5C12.83 2.5 13.5 3.17 13.5 4V10.5H20C20.83 10.5 21.5 11.17 21.5 12C21.5 12.83 20.83 13.5 20 13.5H13.5V20C13.5 20.83 12.83 21.5 12 21.5C11.17 21.5 10.5 20.83 10.5 20V13.5H4C3.17 13.5 2.5 12.83 2.5 12C2.5 11.17 3.17 10.5 4 10.5H10.5V4Z" fill="currentColor"/></svg>""",
    "minus": """<svg viewBox="0 0 24 24"><rect x="3" y="10.5" width="18" height="3" rx="1.5" fill="currentColor"/></svg>""",
    "reset": """<svg viewBox="0 0 24 24"><path d="M12 4C7.58 4 4 7.58 4 12C4 13.04 4.2 14.04 4.57 14.95L2.83 16.11C2.3 14.86 2 13.48 2 12C2 6.48 6.48 2 12 2C15.02 2 17.73 3.35 19.59 5.46L21 4V10H15L17.8 7.2C16.33 5.25 14.32 4 12 4ZM12 20C16.42 20 20 16.42 20 12C20 10.96 19.8 9.96 19.43 9.05L21.17 7.89C21.7 9.14 22 10.52 22 12C22 17.52 17.52 22 12 22C8.98 22 6.27 20.65 4.41 18.54L3 20V14H9L6.2 16.8C7.67 18.75 9.68 20 12 20Z" fill="currentColor"/></svg>""",
    "check_all": """<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="10" fill="currentColor"/><path d="M8 12L10.5 14.5L16 9" stroke="#242427" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" fill="none"/></svg>""",
    "uncheck_all": """<svg viewBox="0 0 24 24"><path fill-rule="evenodd" clip-rule="evenodd" d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm0 18c-4.41 0-8-3.59-8-8s3.59-8 8-8 8 3.59 8 8-3.59 8-8 8z" fill="currentColor"/><rect x="7" y="11" width="10" height="2" rx="1" fill="currentColor"/></svg>""",
    "pin": """<svg viewBox="0 0 24 24"><path d="M12 2C8.13 2 5 5.13 5 9C5 14.25 12 22 12 22C12 22 19 14.25 19 9C19 5.13 15.87 2 12 2ZM12 11.5C10.62 11.5 9.5 10.38 9.5 9C9.5 7.62 10.62 6.5 12 6.5C13.38 6.5 14.5 7.62 14.5 9C14.5 10.38 13.38 11.5 12 11.5Z" fill="currentColor"/></svg>""",
    "chevron_down": """<svg viewBox="0 0 24 24"><path d="M6.3 8.3C6.7 7.9 7.3 7.9 7.7 8.3L12 12.6L16.3 8.3C16.7 7.9 17.3 7.9 17.7 8.3C18.1 8.7 18.1 9.3 17.7 9.7L12.7 14.7C12.3 15.1 11.7 15.1 11.3 14.7L6.3 9.7C5.9 9.3 5.9 8.7 6.3 8.3Z" fill="currentColor"/></svg>""",
    "chevron_right": """<svg viewBox="0 0 24 24"><path d="M8.3 6.3C7.9 6.7 7.9 7.3 8.3 7.7L12.6 12L8.3 16.3C7.9 16.7 7.9 17.3 8.3 17.7C8.7 18.1 9.3 18.1 9.7 17.7L14.7 12.7C15.1 12.3 15.1 11.7 14.7 11.3L9.7 6.3C9.3 5.9 8.7 5.9 8.3 6.3Z" fill="currentColor"/></svg>""",
    "close": """<svg viewBox="0 0 24 24"><path d="M6.3 6.3C6.7 5.9 7.3 5.9 7.7 6.3L12 10.6L16.3 6.3C16.7 5.9 17.3 5.9 17.7 6.3C18.1 6.7 18.1 7.3 17.7 7.7L13.4 12L17.7 16.3C18.1 16.7 18.1 17.3 17.7 17.7C17.3 18.1 16.7 18.1 16.3 17.7L12 13.4L7.7 17.7C7.3 18.1 6.7 18.1 6.3 17.7C5.9 17.3 5.9 16.7 6.3 16.3L10.6 12L6.3 7.7C5.9 7.3 5.9 6.7 6.3 6.3Z" fill="currentColor"/></svg>""",
    "maximize": """<svg viewBox="0 0 24 24"><rect x="4" y="4" width="16" height="16" rx="2" stroke="currentColor" stroke-width="2" fill="none"/></svg>""",
    "restore": """<svg viewBox="0 0 24 24"><rect x="7" y="4" width="13" height="13" rx="1.5" stroke="currentColor" stroke-width="1.8" fill="none"/><path d="M4 8v12h12" stroke="currentColor" stroke-width="1.8" fill="none" stroke-linejoin="round"/></svg>""",
    "check": """<svg viewBox="0 0 24 24"><path d="M9 16.2L4.8 12L3.4 13.4L9 19L21 7L19.6 5.6L9 16.2Z" fill="currentColor"/></svg>""",
    "moon": """<svg viewBox="0 0 24 24"><path d="M12.3 2a10 10 0 0 0-.19 20 10 10 0 0 0 9.89-8.5 1 1 0 0 0-1.12-1.12A7 7 0 0 1 11.62 3.32a1 1 0 0 0-1.12-1.12A10.3 10.3 0 0 0 12.3 2z" fill="currentColor"/></svg>""",
    "sun_theme": """<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="4.5" fill="currentColor"/><rect x="10.75" y="1.5" width="2.5" height="3.5" rx="1.25" fill="currentColor"/><rect x="10.75" y="19" width="2.5" height="3.5" rx="1.25" fill="currentColor"/><rect x="1.5" y="10.75" width="3.5" height="2.5" rx="1.25" fill="currentColor"/><rect x="19" y="10.75" width="3.5" height="2.5" rx="1.25" fill="currentColor"/><g transform="rotate(45 12 12)"><rect x="10.75" y="1.5" width="2.5" height="3.5" rx="1.25" fill="currentColor"/><rect x="10.75" y="19" width="2.5" height="3.5" rx="1.25" fill="currentColor"/><rect x="1.5" y="10.75" width="3.5" height="2.5" rx="1.25" fill="currentColor"/><rect x="19" y="10.75" width="3.5" height="2.5" rx="1.25" fill="currentColor"/></g></svg>""",
    "pipette": """<svg viewBox="0 0 24 24"><path d="M20.71 5.63l-2.34-2.34a1 1 0 0 0-1.41 0l-3.12 3.12-1.93-1.91-1.41 1.41 1.42 1.42L3 16.25V21h4.75l8.92-8.92 1.42 1.42 1.41-1.41-1.92-1.92 3.12-3.12c.4-.4.4-1.03.01-1.42zM6.92 19L5 17.08l8.06-8.06 1.92 1.92L6.92 19z" fill="currentColor"/></svg>""",
    "teapot": """<svg viewBox="0 0 24 24"><circle cx="12" cy="5.2" r="1.3" fill="currentColor"/><path d="M8.5 7.2h7c.6 0 1 .4 1 .9 0 .3-.2.5-.5.5h-8c-.3 0-.5-.2-.5-.5 0-.5.4-.9 1-.9z" fill="currentColor"/><path d="M5.8 13.8C5.8 10.2 8.5 9.2 12 9.2s6.2 1 6.2 4.6c0 3.4-2.7 5.2-6.2 5.2s-6.2-1.8-6.2-5.2z" fill="currentColor"/><rect x="9.5" y="19.2" width="5" height="1.2" rx="0.6" fill="currentColor"/><path d="M6.5 15.2C4.8 15 3.2 13.8 2.2 11.8c-.4-.7.2-1.4.9-1.1 1.8.7 3.5 2.4 4.4 4l-1 .5z" fill="currentColor"/><path d="M17.2 11.5c1.8-.2 4.2.4 4.8 2.5.6 2.1-.6 3.8-2 4.5-.8.4-1.9.5-3 .3l.4-1.8c.7.2 1.4.1 1.9-.2.8-.4 1.2-1.3.8-2.3-.4-1.2-1.8-1.5-3.2-1.4l.3-1.6z" fill="currentColor"/></svg>""",
    "pencil": """<svg viewBox="0 0 24 24"><path d="M3 17.25V21h3.75L17.81 9.94l-3.75-3.75L3 17.25zM20.71 7.04c.39-.39.39-1.02 0-1.41l-2.34-2.34c-.39-.39-1.02-.39-1.41 0l-1.83 1.83 3.75 3.75 1.83-1.83z" fill="currentColor"/></svg>""",
    "globe": """<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2" fill="none"/><line x1="2" y1="12" x2="22" y2="12" stroke="currentColor" stroke-width="2"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z" stroke="currentColor" stroke-width="2" fill="none"/></svg>""",
    "drag_handle": """<svg viewBox="0 0 24 24"><rect x="4" y="6" width="16" height="2" rx="1" fill="currentColor"/><rect x="4" y="11" width="16" height="2" rx="1" fill="currentColor"/><rect x="4" y="16" width="16" height="2" rx="1" fill="currentColor"/></svg>""",
    "whatsapp": """<svg viewBox="0 0 24 24"><path d="M12.04 2C6.58 2 2.13 6.45 2.13 11.91C2.13 13.66 2.59 15.36 3.45 16.86L2.05 22L7.3 20.62C8.75 21.41 10.38 21.83 12.04 21.83C17.5 21.83 21.95 17.38 21.95 11.92C21.95 9.27 20.92 6.78 19.05 4.91C17.18 3.03 14.69 2 12.04 2ZM12.04 20.15C10.56 20.15 9.11 19.76 7.85 19.01L7.55 18.83L4.43 19.65L5.26 16.61L5.06 16.29C4.24 14.99 3.81 13.47 3.81 11.91C3.81 7.37 7.5 3.69 12.04 3.69C14.25 3.69 16.31 4.55 17.87 6.11C19.42 7.67 20.28 9.74 20.28 11.92C20.28 16.46 16.58 20.15 12.04 20.15ZM16.56 14.39C16.31 14.27 15.09 13.67 14.86 13.58C14.63 13.5 14.47 13.46 14.3 13.7C14.14 13.95 13.67 14.51 13.52 14.67C13.38 14.83 13.24 14.85 12.99 14.73C12.74 14.61 11.95 14.35 11.01 13.51C10.28 12.86 9.78 12.05 9.64 11.81C9.5 11.56 9.62 11.43 9.75 11.3C9.86 11.19 10 11.03 10.12 10.89C10.24 10.75 10.28 10.65 10.36 10.48C10.44 10.32 10.4 10.18 10.34 10.06C10.28 9.94 9.8 8.74 9.6 8.25C9.4 7.78 9.2 7.84 9.05 7.83C8.91 7.83 8.75 7.83 8.59 7.83C8.42 7.83 8.16 7.89 7.93 8.14C7.71 8.39 7.07 8.98 7.07 10.2C7.07 11.42 7.96 12.6 8.08 12.76C8.21 12.93 9.82 15.4 12.28 16.46C12.87 16.71 13.32 16.86 13.68 16.98C14.27 17.16 14.81 17.14 15.23 17.07C15.7 17.01 16.66 16.49 16.86 15.92C17.06 15.35 17.06 14.86 17 14.73C16.94 14.62 16.81 14.52 16.56 14.39Z" fill="currentColor"/></svg>""",
    "telegram": """<svg viewBox="0 0 24 24"><path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm4.64 6.8c-.15 1.58-.8 5.42-1.13 7.19-.14.75-.42 1-.68 1.03-.58.05-1.02-.38-1.58-.75-.88-.58-1.38-.94-2.23-1.5-.99-.65-.35-1.01.22-1.59.15-.15 2.71-2.48 2.76-2.69a.2.2 0 0 0-.05-.18c-.06-.05-.14-.03-.21-.02-.09.02-1.49.95-4.22 2.79-.4.27-.76.41-1.08.4-.36-.01-1.04-.2-1.55-.37-.63-.2-1.12-.31-1.08-.66.02-.18.27-.36.74-.55 2.92-1.27 4.86-2.11 5.83-2.51 2.78-1.16 3.35-1.36 3.73-1.36.08 0 .27.02.39.12.1.08.13.19.14.27-.01.06.01.24 0 .38z" fill="currentColor"/></svg>""",
    "mail": """<svg viewBox="0 0 24 24"><path d="M20 4H4C2.9 4 2.01 4.9 2.01 6L2 18C2 19.1 2.9 20 4 20H20C21.1 20 22 19.1 22 18V6C22 4.9 21.1 4 20 4ZM20 8L12 13L4 8V6L12 11L20 6V8Z" fill="currentColor"/></svg>""",
    "dock": """<svg viewBox="0 0 24 24"><path d="M19 3H5C3.9 3 3 3.9 3 5V19C3 20.1 3.9 21 5 21H19C20.1 21 21 20.1 21 19V5C21 3.9 20.1 3 19 3ZM19 7H5V5H19V7ZM19 19H5V9H19V19ZM7 11H12V13H7V11ZM7 15H15V17H7V15Z" fill="currentColor"/></svg>""",
    "palette": """<svg viewBox="0 0 24 24"><path d="M12 3C6.5 3 2 6.5 2 12C2 15.8 4.2 19 7.5 20.3C8 20.5 8.5 20.1 8.5 19.5V18.2C8.5 16.5 9.9 15.1 11.6 15.1H13C16.9 15.1 20 12 20 8.1C20 5.3 16.4 3 12 3ZM6.5 11.5C5.7 11.5 5 10.8 5 10C5 9.2 5.7 8.5 6.5 8.5C7.3 8.5 8 9.2 8 10C8 10.8 7.3 11.5 6.5 11.5ZM9.5 7.5C8.7 7.5 8 6.8 8 6C8 5.2 8.7 4.5 9.5 4.5C10.3 4.5 11 5.2 11 6C11 6.8 10.3 7.5 9.5 7.5ZM14.5 7.5C13.7 7.5 13 6.8 13 6C13 5.2 13.7 4.5 14.5 4.5C15.3 4.5 16 5.2 16 6C16 6.8 15.3 7.5 14.5 7.5ZM17.5 11.5C16.7 11.5 16 10.8 16 10C16 9.2 16.7 8.5 17.5 8.5C18.3 8.5 19 9.2 19 10C19 10.8 18.3 11.5 17.5 11.5Z" fill="currentColor"/></svg>""",
    "pin": """<svg viewBox="0 0 24 24"><path d="M16 12V4H17V2H7V4H8V12L6 14V16H11V22L12 23L13 22V16H18V14L16 12Z" fill="currentColor"/></svg>""",
    "expand": """<svg viewBox="0 0 24 24"><path d="M7 14H5V19H10V17H7V14ZM5 10H7V7H10V5H5V10ZM17 17H14V19H19V14H17V17ZM14 5V7H17V10H19V5H14Z" fill="currentColor"/></svg>""",
    "sidebar": """<svg viewBox="0 0 24 24"><path d="M4 4C2.9 4 2 4.9 2 6V18C2 19.1 2.9 20 4 20H20C21.1 20 22 19.1 22 18V6C22 4.9 21.1 4 20 4H4ZM4 6H9V18H4V6ZM11 18V6H20V18H11Z" fill="currentColor"/></svg>""",
}

def get_svg_icon(name, normal_color="#d4d4d8", disabled_color="#45454a", active_color="#ffffff", size=24):
    svg_str = SVG_ICONS.get(name)
    if not svg_str:
        return QtGui.QIcon()
    icon = QtGui.QIcon()
    for state, color in [(QtGui.QIcon.Normal, normal_color), (QtGui.QIcon.Disabled, disabled_color), (QtGui.QIcon.Active, active_color)]:
        svg_data = svg_str.replace("currentColor", color).encode("utf-8")
        renderer = QtSvg.QSvgRenderer(QtCore.QByteArray(svg_data))
        img = QtGui.QImage(size, size, QtGui.QImage.Format_ARGB32_Premultiplied)
        img.fill(0)
        p = QtGui.QPainter(img)
        p.setRenderHint(QtGui.QPainter.Antialiasing)
        p.setRenderHint(QtGui.QPainter.SmoothPixmapTransform)
        renderer.render(p)
        p.end()
        pix = QtGui.QPixmap.fromImage(img)
        icon.addPixmap(pix, state)
    return icon

def get_state_pixmap(name, is_active=True, is_dark=True, size=18):
    """
    Retorna QPixmap para os estados de objetos na tabela:
    - Ativo (Aceso): Branco nítido (#f4f4f5) no escuro, escuro (#1e293b) no claro.
    - Inativo (Apagado / Esmaecido): Muted (#555562) com opacidade reduzida (0.55).
    """
    svg_str = SVG_ICONS.get(name)
    if not svg_str:
        return QtGui.QPixmap()

    if is_dark:
        color = "#f4f4f5" if is_active else "#555562"
        opacity = 1.0 if is_active else 0.55
    else:
        color = "#1e293b" if is_active else "#94a3b8"
        opacity = 1.0 if is_active else 0.45

    svg_data = svg_str.replace("currentColor", color).encode("utf-8")
    renderer = QtSvg.QSvgRenderer(QtCore.QByteArray(svg_data))
    img = QtGui.QImage(size, size, QtGui.QImage.Format_ARGB32_Premultiplied)
    img.fill(0)
    p = QtGui.QPainter(img)
    p.setRenderHint(QtGui.QPainter.Antialiasing)
    p.setRenderHint(QtGui.QPainter.SmoothPixmapTransform)
    p.setOpacity(opacity)
    renderer.render(p)
    p.end()
    return QtGui.QPixmap.fromImage(img)

class CenteredIconDelegate(QtWidgets.QStyledItemDelegate):
    """Delegate para desenhar os ícones de estado perfeitamente centralizados na célula."""
    def paint(self, painter, option, index):
        QtWidgets.QStyledItemDelegate.paint(self, painter, option, index)
        pixmap = index.data(QtCore.Qt.UserRole + 1)
        if pixmap and isinstance(pixmap, QtGui.QPixmap) and not pixmap.isNull():
            rect = option.rect
            x = rect.x() + (rect.width() - pixmap.width()) // 2
            y = rect.y() + (rect.height() - pixmap.height()) // 2
            painter.drawPixmap(x, y, pixmap)

def get_svg_pixmap(name, color="#d4d4d8", size=18):
    svg_str = SVG_ICONS.get(name)
    if not svg_str:
        return QtGui.QPixmap()
    svg_data = svg_str.replace("currentColor", color).encode("utf-8")
    renderer = QtSvg.QSvgRenderer(QtCore.QByteArray(svg_data))
    img = QtGui.QImage(size, size, QtGui.QImage.Format_ARGB32_Premultiplied)
    img.fill(0)
    p = QtGui.QPainter(img)
    p.setRenderHint(QtGui.QPainter.Antialiasing)
    p.setRenderHint(QtGui.QPainter.SmoothPixmapTransform)
    renderer.render(p)
    p.end()
    return QtGui.QPixmap.fromImage(img)


def create_thumbnail_pixmap(width=40, height=28, is_dark=True):
    img = QtGui.QImage(width, height, QtGui.QImage.Format_ARGB32_Premultiplied)
    img.fill(0)
    p = QtGui.QPainter(img)
    p.setRenderHint(QtGui.QPainter.Antialiasing)
    path = QtGui.QPainterPath()
    path.addRoundedRect(0, 0, width, height, 4, 4)
    p.setClipPath(path)

    grad = QtGui.QLinearGradient(0, 0, width, height)
    if is_dark:
        grad.setColorAt(0.0, QtGui.QColor("#242A2F"))
        grad.setColorAt(1.0, QtGui.QColor("#131618"))
    else:
        grad.setColorAt(0.0, QtGui.QColor("#E2E8F0"))
        grad.setColorAt(1.0, QtGui.QColor("#CBD5E1"))
    p.fillPath(path, grad)

    icon_color = QtGui.QColor("#454C53" if is_dark else "#94A3B8")
    p.setPen(QtGui.QPen(icon_color, 1))
    p.drawRoundedRect(width // 2 - 8, height // 2 - 6, 16, 12, 2, 2)
    p.drawEllipse(QtCore.QPoint(width // 2, height // 2), 3, 3)
    p.end()
    return QtGui.QPixmap.fromImage(img)


class SceneItemWidget(QtWidgets.QWidget):
    """Widget customizado para cada linha de cena (46px) com alça, checkbox, miniatura 40x28, nome (600), resolução + sol em #7D868D, e lápis."""
    batch_toggled = QtCore.Signal(bool)
    rename_requested = QtCore.Signal()
    thumbnail_menu_requested = QtCore.Signal(object, QtCore.QPoint)
    scene_selected_requested = QtCore.Signal(object)

    def tr(self, key, fallback=None):
        return tr_text(key, getattr(self, "lang", "pt"), fallback=fallback)

    def __init__(self, scn, formatted_text, tooltip_text, is_dark=True, lang="pt", parent=None):
        super().__init__(parent)
        self.scn = scn
        self.is_dark = is_dark
        self.lang = lang
        self.is_selected = False
        self.setFixedHeight(46)

        layout = QtWidgets.QHBoxLayout(self)
        layout.setContentsMargins(6, 4, 6, 4)
        layout.setSpacing(8)

        # 1. Alça de Arraste (Drag Handle)
        self.lbl_handle = QtWidgets.QLabel()
        self.lbl_handle.setCursor(QtCore.Qt.SizeAllCursor)
        self.lbl_handle.setToolTip(self.tr("tip_drag_handle", "Arrastar para mover e reordenar esta cena"))
        handle_col = "#5A626A" if is_dark else "#94A3B8"
        self.lbl_handle.setPixmap(get_svg_pixmap("drag_handle", color=handle_col, size=14))
        self.lbl_handle.setFixedWidth(14)
        layout.addWidget(self.lbl_handle)

        # 2. Checkbox de Batch Render
        self.chk_batch = QtWidgets.QCheckBox()
        self.chk_batch.setChecked(scn.get("batch_render", True))
        self.chk_batch.setToolTip(self.tr("tip_chk_batch", "Incluir esta cena no Batch Render"))
        self.chk_batch.toggled.connect(self.batch_toggled.emit)
        layout.addWidget(self.chk_batch)

        # 3. Miniatura (40x28) com suporte a clique direito e esquerdo inteligente
        self.lbl_thumb = QtWidgets.QLabel()
        self.lbl_thumb.setFixedSize(40, 28)
        self.lbl_thumb.setScaledContents(True)
        self.lbl_thumb.setCursor(QtCore.Qt.PointingHandCursor)
        self.lbl_thumb.setToolTip(self.tr("tip_thumb_click", "Clique direito: Capturar/Carregar Thumbnail (Viewport, VFB, Arquivo)"))
        
        def thumb_mouse_press(event):
            pos = event.globalPosition().toPoint() if hasattr(event, "globalPosition") else event.globalPos()
            if event.button() == QtCore.Qt.LeftButton:
                if not self.scn.get("preview_path"):
                    self.thumbnail_menu_requested.emit(self.scn, pos)
                else:
                    self.scene_selected_requested.emit(self.scn)
            elif event.button() == QtCore.Qt.RightButton:
                self.thumbnail_menu_requested.emit(self.scn, pos)
            event.accept()
            
        self.lbl_thumb.mousePressEvent = thumb_mouse_press
        self.update_thumbnail()
        layout.addWidget(self.lbl_thumb)
        
        # Menu de contexto no clique com botão direito em qualquer parte da linha
        self.setContextMenuPolicy(QtCore.Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(lambda pos: self.thumbnail_menu_requested.emit(self.scn, self.mapToGlobal(pos)))

        # 4. Textos: Nome (600) em cima, Resolução + Sol em baixo
        text_vbox = QtWidgets.QVBoxLayout()
        text_vbox.setContentsMargins(0, 2, 0, 2)
        text_vbox.setSpacing(1)

        self.lbl_name = QtWidgets.QLabel(scn.get("name", "Cena"))
        self.lbl_name.setToolTip(tooltip_text)
        name_color = "#E6E8EA" if is_dark else "#111827"
        self.lbl_name.setStyleSheet(f"color: {name_color}; font-size: 12px; font-weight: 600; background: transparent;")
        text_vbox.addWidget(self.lbl_name)

        sub_text = self._build_sub_text(scn, lang=lang)
        self.lbl_sub = QtWidgets.QLabel(sub_text)
        self.lbl_sub.setToolTip(tooltip_text)
        self.lbl_sub.setStyleSheet("color: #7D868D; font-size: 10px; font-weight: 400; background: transparent;")
        text_vbox.addWidget(self.lbl_sub)

        # lbl_text mantido para compatibilidade com código existente
        self.lbl_text = self.lbl_name

        layout.addLayout(text_vbox, stretch=1)

        # 5. Botão de Lápis (Renomear Cena)
        self.btn_rename = QtWidgets.QPushButton()
        self.btn_rename.setObjectName("RenameSceneBtn")
        self.btn_rename.setToolTip(self.tr("tip_rename_scene", "Renomear Cena"))
        self.btn_rename.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_rename.setFixedSize(24, 24)
        btn_col = "#7D868D" if is_dark else "#6B7280"
        self.btn_rename.setIcon(get_svg_icon("pencil", normal_color=btn_col, active_color="#3FB8AF", size=14))
        self.btn_rename.setIconSize(QtCore.QSize(13, 13))
        self.btn_rename.setStyleSheet("""
            QPushButton {
                background: transparent;
                border: 1px solid transparent;
                border-radius: 6px;
                padding: 1px;
            }
            QPushButton:hover {
                background-color: rgba(255, 255, 255, 0.08);
            }
        """)
        self.btn_rename.clicked.connect(self.rename_requested.emit)
        layout.addWidget(self.btn_rename)

    def _build_sub_text(self, scn, lang="pt"):
        res = scn.get("resolution", {})
        w = res.get("width", 1920)
        h = res.get("height", 1080)
        sun_cfg = scn.get("sun", {})
        sun_active = str(sun_cfg.get("active_sun", "") or "").strip()
        sun_enabled = sun_cfg.get("enabled", True)
        has_sun = (
            sun_enabled
            and bool(sun_active)
            and sun_active not in ("[Nenhum]", "Nenhum", "Sem Sol", "[None]", "[No Sun]", "None", "")
        )
        sun_suffix = f" · {sun_active}" if has_sun else ""
        return f"{w} × {h}{sun_suffix}"

    def update_thumbnail(self):
        preview_path = self.scn.get("preview_path")
        if preview_path and os.path.exists(preview_path):
            pix = QtGui.QPixmap(preview_path)
            if not pix.isNull():
                scaled = pix.scaled(40, 28, QtCore.Qt.KeepAspectRatioByExpanding, QtCore.Qt.SmoothTransformation)
                img = QtGui.QImage(40, 28, QtGui.QImage.Format_ARGB32_Premultiplied)
                img.fill(0)
                p = QtGui.QPainter(img)
                p.setRenderHint(QtGui.QPainter.Antialiasing)
                path = QtGui.QPainterPath()
                path.addRoundedRect(0, 0, 40, 28, 4, 4)
                p.setClipPath(path)
                sx = max(0, (scaled.width() - 40) // 2)
                sy = max(0, (scaled.height() - 28) // 2)
                p.drawPixmap(0, 0, scaled, sx, sy, 40, 28)
                p.end()
                self.lbl_thumb.setPixmap(QtGui.QPixmap.fromImage(img))
                return
        self.lbl_thumb.setPixmap(create_thumbnail_pixmap(40, 28, is_dark=self.is_dark))

    def update_scene_data(self, scn, tooltip_text="", lang="pt"):
        self.scn = scn
        self.lang = lang
        self.lbl_name.setText(scn.get("name", "Cena"))
        self.lbl_sub.setText(self._build_sub_text(scn, lang=lang))
        if tooltip_text:
            self.lbl_name.setToolTip(tooltip_text)
            self.lbl_sub.setToolTip(tooltip_text)
        self.lbl_handle.setToolTip(self.tr("tip_drag_handle", "Arrastar para mover e reordenar esta cena"))
        self.chk_batch.setToolTip(self.tr("tip_chk_batch", "Incluir esta cena no Batch Render"))
        self.lbl_thumb.setToolTip(self.tr("tip_thumb_click", "Clique direito: Capturar/Carregar Thumbnail (Viewport, VFB, Arquivo)"))
        self.btn_rename.setToolTip(self.tr("tip_rename_scene", "Renomear Cena"))
        self.update_thumbnail()

    def set_selected_style(self, selected=True):
        self.is_selected = selected
        if selected:
            bg_col = "#1C2024" if self.is_dark else "#FFFFFF"
            name_col = "#E6E8EA" if self.is_dark else "#111827"
            self.setStyleSheet(f"SceneItemWidget {{ background-color: {bg_col}; border-radius: 6px; }}")
            self.lbl_name.setStyleSheet(f"color: {name_col}; font-size: 12px; font-weight: 600; background: transparent;")
            self.lbl_sub.setStyleSheet("color: #7D868D; font-size: 10px; font-weight: 400; background: transparent;")
        else:
            name_col = "#D1D5DB" if self.is_dark else "#374151"
            self.setStyleSheet("SceneItemWidget {{ background-color: transparent; border-radius: 6px; }}")
            self.lbl_name.setStyleSheet(f"color: {name_col}; font-size: 12px; font-weight: 500; background: transparent;")
            self.lbl_sub.setStyleSheet("color: #6B7280; font-size: 10px; font-weight: 400; background: transparent;")
        self.update()

    def paintEvent(self, event):
        super().paintEvent(event)
        if getattr(self, "is_selected", False):
            p = QtGui.QPainter(self)
            p.setRenderHint(QtGui.QPainter.Antialiasing, False)
            accent_col = QtGui.QColor("#3FB8AF" if self.is_dark else "#2FA098")
            p.fillRect(QtCore.QRect(0, 4, 2, self.height() - 8), accent_col)
            p.end()

    def update_theme(self, is_dark):
        self.is_dark = is_dark
        handle_col = "#5A626A" if is_dark else "#94A3B8"
        self.lbl_handle.setPixmap(get_svg_pixmap("drag_handle", color=handle_col, size=14))
        btn_col = "#7D868D" if is_dark else "#6B7280"
        self.btn_rename.setIcon(get_svg_icon("pencil", normal_color=btn_col, active_color="#3FB8AF", size=14))
        self.update_thumbnail()
        self.set_selected_style(self.is_selected)


class SceneListWidget(QtWidgets.QListWidget):
    """QListWidget com suporte nativo a Drag & Drop e multisseleção (ExtendedSelection com Ctrl/Shift)."""
    order_changed = QtCore.Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setDragEnabled(True)
        self.setAcceptDrops(True)
        self.setDropIndicatorShown(True)
        self.setDragDropMode(QtWidgets.QAbstractItemView.InternalMove)
        self.setDefaultDropAction(QtCore.Qt.MoveAction)
        self.setSelectionMode(QtWidgets.QAbstractItemView.ExtendedSelection)

    def dropEvent(self, event):
        super().dropEvent(event)
        self.order_changed.emit()


# =====================================================================
# SISTEMA DE LOCALIZAÇÃO (PORTUGUÊS / ENGLISH / ESPAÑOL)
# =====================================================================
LOCALIZATION = {
    # App & Title
    "app_title": {"pt": "SCENE FLOW", "en": "SCENE FLOW", "es": "SCENE FLOW"},
    "app_ver": {"pt": "v2.0", "en": "v2.0", "es": "v2.0"},
    "window_title": {"pt": "Scene Flow v2.0", "en": "Scene Flow v2.0", "es": "Scene Flow v2.0"},
    "status_ready": {"pt": "Pronto", "en": "Ready", "es": "Listo"},
    "mode_simple_btn": {"pt": "Simples", "en": "Simple", "es": "Simple"},
    "mode_advanced_btn": {"pt": "Avançado", "en": "Advanced", "es": "Avanzado"},
    "mode_simple_tip": {
        "pt": "Modo Simples: Exibir somente a lista de cenas para fluxo rápido",
        "en": "Simple Mode: Show only scene list for fast workflow",
        "es": "Modo Simple: Mostrar solo la lista de escenas para flujo rápido"
    },
    "mode_advanced_tip": {
        "pt": "Modo Avançado: Exibir todas as opções e configurações detalhadas",
        "en": "Advanced Mode: Show all detailed options and settings",
        "es": "Modo Avanzado: Mostrar todas las opciones y configuraciones detalladas"
    },

    # Theme tooltips & Language
    "theme_dark_tip": {
        "pt": "Modo Escuro: Interface escura de alto contraste para conforto visual e foco.",
        "en": "Dark Mode: High-contrast dark interface for visual comfort and focus.",
        "es": "Modo Oscuro: Interfaz oscura de alto contraste para confort visual y concentración."
    },
    "theme_light_tip": {
        "pt": "Modo Claro: Interface clara de alta legibilidade para ambientes bem iluminados.",
        "en": "Light Mode: High-visibility light interface for well-lit environments.",
        "es": "Modo Claro: Interfaz clara de alta legibilidad para ambientes iluminados."
    },
    "lang_combo_tip": {
        "pt": "Idioma da Interface (Português, English, Español)",
        "en": "Interface Language (Português, English, Español)",
        "es": "Idioma de la Interfaz (Português, English, Español)"
    },

    # Top modules bar
    "modules_lbl": {"pt": "Módulos:", "en": "Modules:", "es": "Módulos:"},
    "show_all": {"pt": "Mostrar Todos", "en": "Show All", "es": "Mostrar Todos"},
    "mod_camera": {"pt": "Câmera", "en": "Camera", "es": "Cámara"},
    "mod_aspect": {"pt": "Aspecto", "en": "Aspect", "es": "Aspecto"},
    "mod_sun": {"pt": "Sol", "en": "Sun", "es": "Sol"},
    "mod_env": {"pt": "Environment", "en": "Environment", "es": "Entorno"},
    "mod_layers": {"pt": "Layers", "en": "Layers", "es": "Capas"},
    "mod_objects": {"pt": "Objetos", "en": "Objects", "es": "Objetos"},

    # Card Headers
    "card_camera": {"pt": "Câmera", "en": "Camera", "es": "Cámara"},
    "card_aspect": {"pt": "Aspecto", "en": "Aspect", "es": "Aspecto"},
    "card_sun": {"pt": "Sol", "en": "Sun", "es": "Sol"},
    "card_env": {"pt": "Environment", "en": "Environment", "es": "Entorno"},
    "card_layers": {"pt": "Layers", "en": "Layers", "es": "Capas"},
    "card_objects": {"pt": "Objetos", "en": "Objects", "es": "Objetos"},

    # Sidebar: Scenes List
    "scenes_title": {"pt": "CENAS", "en": "SCENES", "es": "ESCENAS"},
    "btn_add_scene": {"pt": "+ Nova", "en": "+ New", "es": "+ Nueva"},
    "tip_add_scene": {"pt": "Adicionar nova cena capturando o estado atual do 3ds Max", "en": "Add new scene capturing current 3ds Max state", "es": "Añadir nueva escena capturando el estado actual de 3ds Max"},
    "tip_dup_scene": {"pt": "Duplicar a cena selecionada", "en": "Duplicate selected scene", "es": "Duplicar la escena selecionada"},
    "tip_del_scene": {"pt": "Excluir cena selecionada", "en": "Delete selected scene", "es": "Eliminar escena selecionada"},
    "tip_rename_scene": {"pt": "Renomear Cena", "en": "Rename Scene", "es": "Renombrar Escena"},
    "tip_drag_scene": {"pt": "Arrastar para reordenar a ordem das cenas", "en": "Drag to reorder scenes", "es": "Arrastrar para reordenar las escenas"},
    "rename_scene_title": {"pt": "Renomear Cena", "en": "Rename Scene", "es": "Renombrar Escena"},
    "rename_scene_prompt": {"pt": "Novo nome para a cena:", "en": "New name for scene:", "es": "Nuevo nombre para la escena:"},
    "btn_auto_cams": {"pt": "Atualizar lista", "en": "Refresh list", "es": "Actualizar lista"},
    "tip_auto_cams": {"pt": "Atualizar lista escaneando todas as câmeras da cena", "en": "Refresh list scanning all cameras in the scene", "es": "Actualizar lista escaneando todas las cámaras de la escena"},
    "chk_auto_apply": {"pt": "Sincronização automática ao clicar", "en": "Auto sync on click", "es": "Sincronización automática al hacer clic"},
    "lbl_auto_hint": {"pt": "Clicou na cena na lista, atualiza tudo no 3ds Max na hora.", "en": "Select a scene to immediately update everything in 3ds Max.", "es": "Seleccione una escena para actualizar todo en 3ds Max al instante."},
    "chk_auto_select_cam": {"pt": "Seleção automática de câmera", "en": "Auto select camera", "es": "Selección automática de cámara"},
    "lbl_auto_select_cam_hint": {"pt": "Seleciona o nó da câmera ativa no 3ds Max ao clicar na cena.", "en": "Automatically selects the camera node in 3ds Max when selecting a scene.", "es": "Selecciona el nodo de la cámara en 3ds Max al hacer clic en la escena."},
    "btn_activate_scene": {"pt": "ATIVAR CENA NO MAX (MANUAL)", "en": "ACTIVATE SCENE IN MAX (MANUAL)", "es": "ACTIVAR ESCENA EN MAX (MANUAL)"},
    "btn_batch": {"pt": "Batch Render Selecionadas", "en": "Batch Render Selected", "es": "Render por Lotes Seleccionadas"},
    "scene_config_title": {"pt": "CONFIGURAÇÃO DA CENA", "en": "SCENE CONFIGURATION", "es": "CONFIGURACIÓN DE LA ESCENA"},

    # Camera Quadrant
    "lbl_camera": {"pt": "Câmera:", "en": "Camera:", "es": "Cámara:"},
    "tip_rename_cam": {"pt": "Renomear Câmera selecionada na cena e no projeto", "en": "Rename selected camera in scene and project", "es": "Renombrar Cámara seleccionada en la escena y en el proyecto"},
    "tip_refresh_cams": {"pt": "Atualizar lista de câmeras da cena", "en": "Refresh scene camera list", "es": "Actualizar lista de cámaras de la escena"},
    "tip_grab_viewport": {"pt": "Capturar câmera da viewport ativa para esta cena", "en": "Grab active viewport camera for this scene", "es": "Capturar cámara del viewport activo para esta escena"},
    "tip_view_cam": {"pt": "Ver na Viewport (Mudar visão da viewport ativa para esta câmera)", "en": "View in Viewport (Set active viewport to this camera)", "es": "Ver en Viewport (Cambiar viewport activo a esta cámara)"},
    "tip_select_cam": {"pt": "Selecionar Câmera (Selecionar o nó da câmera na cena do 3ds Max)", "en": "Select Camera (Select camera node in 3ds Max scene)", "es": "Seleccionar Cámara (Seleccionar nodo de cámara en la escena)"},
    "tip_lock_cam_locked": {"pt": "Câmera Travada (Move, Rotate e Scale bloqueados no 3ds Max). Clique para destravar.", "en": "Camera Locked (Move, Rotate and Scale blocked in 3ds Max). Click to unlock.", "es": "Cámara Bloqueada (Mover, Rotar y Escalar bloqueados). Clic para desbloquear."},
    "tip_lock_cam_unlocked": {"pt": "Câmera Destravada. Clique para travar transformações (Move, Rotate, Scale).", "en": "Camera Unlocked. Click to lock transforms (Move, Rotate, Scale).", "es": "Cámara Desbloqueada. Clic para bloquear transformaciones (Mover, Rotar, Escalar)."},
    "cam_status_select": {"pt": "Status: Selecione uma câmera", "en": "Status: Select a camera", "es": "Estado: Seleccione una cámara"},
    "cam_status_none": {"pt": "Status: [Nenhuma Câmera]", "en": "Status: [No Camera]", "es": "Estado: [Ninguna Cámara]"},
    "cam_status_ok": {"pt": "Status: Conectada", "en": "Status: Connected", "es": "Estado: Conectada"},
    "rename_cam_title": {"pt": "Renomear Câmera", "en": "Rename Camera", "es": "Renombrar Cámara"},
    "rename_cam_prompt": {"pt": "Novo nome para a câmera:", "en": "New name for camera:", "es": "Nuevo nombre para la cámara:"},
    "rename_cam_empty": {"pt": "Selecione uma câmera válida para renomear.", "en": "Select a valid camera to rename.", "es": "Seleccione una cámara válida para renombrar."},
    "rename_cam_not_found": {"pt": "Câmera '{name}' não foi encontrada na cena.", "en": "Camera '{name}' was not found in scene.", "es": "Cámara '{name}' no fue encontrada en la escena."},
    "rename_cam_duplicate": {"pt": "Já existe um objeto com o nome '{name}' na cena do 3ds Max.", "en": "An object named '{name}' already exists in 3ds Max scene.", "es": "Ya existe un objeto con el nombre '{name}' en la escena de 3ds Max."},
    "rename_cam_success": {"pt": "Câmera renomeada com sucesso para '{name}'!", "en": "Camera successfully renamed to '{name}'!", "es": "¡Cámara renombrada con éxito a '{name}'!"},

    # Aspect Quadrant
    "lbl_width": {"pt": "Largura:", "en": "Width:", "es": "Ancho:"},
    "lbl_height": {"pt": "Altura:", "en": "Height:", "es": "Alto:"},
    "lbl_aspect": {"pt": "Proporção:", "en": "Aspect:", "es": "Proporción:"},
    "tip_aspect_lock": {"pt": "Travar/Destravar Proporção (Aspect Ratio). Quando travado, a resolução respeita a proporção.", "en": "Lock/Unlock Aspect Ratio. When locked, resolution respects the ratio.", "es": "Bloquear/Desbloquear Proporción (Aspect Ratio). Cuando está bloqueado, la resolución respeta la proporción."},
    "tip_width": {"pt": "Largura em pixels", "en": "Width in pixels", "es": "Ancho en píxeles"},
    "tip_height": {"pt": "Altura em pixels", "en": "Height in pixels", "es": "Alto en píxeles"},
    "tip_aspect_input": {"pt": "Proporção Manual (Largura / Altura)", "en": "Manual Aspect Ratio (Width / Height)", "es": "Proporción Manual (Ancho / Alto)"},

    # Thumbnail Actions & Context Menu
    "thumb_menu_viewport": {"pt": "Capturar da Viewport", "en": "Capture from Viewport", "es": "Capturar del Viewport"},
    "thumb_menu_vfb": {"pt": "Capturar do Frame Buffer (VFB)", "en": "Capture from Frame Buffer (VFB)", "es": "Capturar del Frame Buffer (VFB)"},
    "thumb_menu_file": {"pt": "Carregar de Arquivo Externo...", "en": "Load from External File...", "es": "Cargar de Archivo Externo..."},
    "thumb_menu_remove": {"pt": "Remover / Limpar Thumbnail", "en": "Remove / Clear Thumbnail", "es": "Eliminar / Limpiar Miniatura"},
    "vfb_empty_warn": {
        "pt": "Nenhum render encontrado no Frame Buffer (VFB). Renderize uma cena primeiro.",
        "en": "No render found in Frame Buffer (VFB). Render a scene first.",
        "es": "Ningún render encontrado en el Frame Buffer (VFB). Renderice una escena primero."
    },
    "vp_capture_failed": {
        "pt": "Falha ao capturar a viewport do 3ds Max.",
        "en": "Failed to capture 3ds Max viewport.",
        "es": "Fallo al capturar el viewport de 3ds Max."
    },
    "thumb_captured_vp": {
        "pt": "Thumbnail capturada da Viewport para",
        "en": "Thumbnail captured from Viewport for",
        "es": "Miniatura capturada del Viewport para"
    },
    "thumb_captured_vfb": {
        "pt": "Thumbnail capturada do Frame Buffer para",
        "en": "Thumbnail captured from Frame Buffer for",
        "es": "Miniatura capturada del Frame Buffer para"
    },
    "thumb_loaded_file": {
        "pt": "Thumbnail carregada com sucesso para",
        "en": "Thumbnail successfully loaded for",
        "es": "Miniatura cargada con éxito para"
    },
    "thumb_removed": {
        "pt": "Thumbnail removida de",
        "en": "Thumbnail removed from",
        "es": "Miniatura eliminada de"
    },
    "btn_grab_f10": {"pt": "Capturar F10", "en": "Capture F10", "es": "Capturar F10"},
    "tip_win_max": {"pt": "Maximizar / Restaurar", "en": "Maximize / Restore", "es": "Maximizar / Restaurar"},
    "tip_sync_env": {
        "pt": "Sincronizar Canais: Aplica o canal ativo do Environment (GI) aos outros slots",
        "en": "Sync Channels: Apply the active Environment (GI) channel to other slots",
        "es": "Sincronizar Canales: Aplica el canal activo del Entorno (GI) a los otros slots"
    },
    "tip_grab_f10": {
        "pt": "Capturar estado atual do Environment F10 do Corona Renderer",
        "en": "Capture current Corona Renderer F10 Environment state",
        "es": "Capturar estado actual del Entorno F10 de Corona Renderer"
    },
    "status_ready": {"pt": "Pronto", "en": "Ready", "es": "Listo"},
    "cam_no_sel": {"pt": "Nenhuma câmera selecionada", "en": "No camera selected", "es": "Ninguna cámara seleccionada"},
    "cam_locked": {"pt": " · Travada", "en": " · Locked", "es": " · Bloqueada"},
    "chk_sun_enabled_tip": {"pt": "Habilitar / Desabilitar Sol", "en": "Enable / Disable Sun", "es": "Habilitar / Deshabilitar Sol"},
    "slot_main": {"pt": "Environment (GI)", "en": "Environment (GI)", "es": "Environment (GI)"},
    "slot_direct": {"pt": "Direct Visibility", "en": "Direct Visibility", "es": "Direct Visibility"},
    "slot_reflect": {"pt": "Reflections", "en": "Reflections", "es": "Reflections"},
    "slot_refract": {"pt": "Refractions", "en": "Refractions", "es": "Refractions"},
    "tip_slot_main": {
        "pt": "Iluminação global e fundo geral do Corona",
        "en": "Global illumination and general background",
        "es": "Iluminación global y fondo general"
    },
    "tip_slot_direct": {
        "pt": "Substituição para visibilidade direta (fundo)",
        "en": "Override for direct visibility (background)",
        "es": "Sustitución para visibilidad directa (fondo)"
    },
    "tip_slot_reflect": {
        "pt": "Substituição para reflexos",
        "en": "Override for reflections",
        "es": "Sustitución para reflejos"
    },
    "tip_slot_refract": {
        "pt": "Substituição para refrações/vidros",
        "en": "Override for refractions/glass",
        "es": "Sustitución para refracciones/vidrios"
    },
    "tip_pick_slate": {
        "pt": "Pipeta Slate: Capturar nó ou canal selecionado no SME",
        "en": "Slate Pipette: Pick selected node or channel in SME",
        "es": "Gotero Slate: Capturar nodo o canal seleccionado en SME"
    },
    "tip_combo_ch": {
        "pt": "Canal selecionado no mapa CoronaSelect",
        "en": "Selected channel in CoronaSelect map",
        "es": "Canal seleccionado en el mapa CoronaSelect"
    },
    "tip_lbl_scene": {"pt": "Cena", "en": "Scene", "es": "Escena"},
    "tip_lbl_camera": {"pt": "Câmera", "en": "Camera", "es": "Cámara"},
    "tip_lbl_res": {"pt": "Resolução", "en": "Resolution", "es": "Resolución"},
    "tip_lbl_sun": {"pt": "Sol", "en": "Sun", "es": "Sol"},
    "none": {"pt": "Nenhuma", "en": "None", "es": "Ninguna"},
    "no_sun": {"pt": "Sem Sol", "en": "No Sun", "es": "Sin Sol"},
    "tip_drag_handle": {"pt": "Arrastar para mover e reordenar esta cena", "en": "Drag to move and reorder this scene", "es": "Arrastrar para mover y reordenar esta escena"},
    "tip_chk_batch": {"pt": "Incluir esta cena no Batch Render", "en": "Include this scene in Batch Render", "es": "Incluir esta escena en el Batch Render"},
    "tip_thumb_click": {"pt": "Clique direito: Capturar/Carregar Thumbnail (Viewport, VFB, Arquivo)", "en": "Right click: Capture/Load Thumbnail (Viewport, VFB, File)", "es": "Clic derecho: Capturar/Cargar Miniatura (Viewport, VFB, Archivo)"},
    "tip_rename_scene": {"pt": "Renomear Cena", "en": "Rename Scene", "es": "Renombrar Escena"},
    "tip_select_sun": {"pt": "Selecionar Sol na Cena", "en": "Select Sun in Scene", "es": "Seleccionar Sol en la Escena"},

    # Sun Quadrant
    "chk_sun_enabled": {"pt": "", "en": "", "es": ""},
    "tip_refresh_suns": {"pt": "Atualizar lista de sóis da cena", "en": "Refresh scene sun list", "es": "Actualizar lista de soles de la escena"},
    "chk_isolate_sun": {"pt": "Isolar", "en": "Isolate", "es": "Aislar"},
    "tip_isolate_sun": {"pt": "Desativa automaticamente qualquer outro sol da cena ao ativar esta cena", "en": "Automatically turns off any other sun in the scene when activating this scene", "es": "Desactiva automáticamente cualquier otro sol de la escena al activar esta escena"},

    # Environment Quadrant
    "lbl_env_source": {"pt": "Origem:", "en": "Source:", "es": "Origen:"},
    "env_src_max": {"pt": "3ds Max (8)", "en": "3ds Max (8)", "es": "3ds Max (8)"},
    "env_src_corona": {"pt": "Corona (F10)", "en": "Corona (F10)", "es": "Corona (F10)"},
    "tip_env_max": {"pt": "Utiliza o mapa de Environment nativo do 3ds Max (useEnvironmentMap / Atalho 8)", "en": "Uses native 3ds Max Environment map (Shortcut 8)", "es": "Usa el mapa de Environment nativo de 3ds Max (Atajo 8)"},
    "tip_env_corona": {"pt": "Utiliza os overrides de Environment do Corona Renderer (Render Setup F10 > Scene > Environment)", "en": "Uses Corona Renderer Environment overrides (Render Setup F10 > Scene > Environment)", "es": "Usa los overrides de Environment de Corona Renderer (F10 > Scene > Environment)"},
    "chk_env_enabled": {"pt": "Usar Environment", "en": "Use Environment", "es": "Usar Entorno"},
    "tip_pick_sme_env": {"pt": "Pipeta SME: Capturar Material/Mapa ou Canal selecionado no Slate Material Editor", "en": "SME Eyedropper: Pick selected Material/Map or Channel from Slate Material Editor", "es": "Gotero SME: Capturar Material/Mapa o Canal seleccionado en Slate Material Editor"},
    "tip_grab_env": {"pt": "Capturar mapa de Environment atual da cena do 3ds Max", "en": "Grab current Environment map from 3ds Max scene", "es": "Capturar mapa de Environment actual de la escena de 3ds Max"},
    "lbl_env_channel": {"pt": "Canal:", "en": "Channel:", "es": "Canal:"},
    "tip_env_channel": {"pt": "Canal ativo do mapa de Environment (ex: CoronaSelect)", "en": "Active channel of Environment map (e.g. CoronaSelect)", "es": "Canal activo del mapa de Environment (ej: CoronaSelect)"},
    "lbl_rot": {"pt": "Rotação HDRI:", "en": "HDRI Rotation:", "es": "Rotación HDRI:"},

    # Layers Quadrant
    "tip_expand_layers": {"pt": "Expandir todas as pastas e sub-camadas", "en": "Expand all folders and sub-layers", "es": "Expandir todas las carpetas y subcapas"},
    "tip_collapse_layers": {"pt": "Recolher todas as sub-camadas (mostrar apenas principais)", "en": "Collapse all sub-layers (show top level only)", "es": "Contraer todas las subcapas (mostrar solo principales)"},
    "tip_all_on_layers": {"pt": "Marcar todas as layers (tornar visíveis)", "en": "Check all layers (make visible)", "es": "Marcar todas las capas (hacer visibles)"},
    "tip_all_off_layers": {"pt": "Desmarcar todas as layers (ocultar todas)", "en": "Uncheck all layers (hide all)", "es": "Desmarcar todas las capas (ocultar todas)"},
    "tip_grab_layers": {"pt": "Capturar estado atual das layers do 3ds Max para esta cena", "en": "Grab current 3ds Max layers state for this scene", "es": "Capturar estado actual de las capas de 3ds Max para esta escena"},

    # Objects Quadrant
    "tip_add_objs": {"pt": "Adicionar objetos: adiciona a seleção da viewport (ou clique para escolher na viewport)", "en": "Add objects: adds current viewport selection", "es": "Añadir objetos: añade la selección actual del viewport"},
    "tip_rem_obj": {"pt": "Remover objeto selecionado da lista de overrides desta cena", "en": "Remove selected object from this scene overrides", "es": "Eliminar objeto seleccionado de los overrides de esta escena"},
    "tip_save_transform": {"pt": "Gravar posição, rotação e escala atual do objeto selecionado para esta cena", "en": "Store current position, rotation and scale of selected object for this scene", "es": "Guardar posición, rotación y escala actual del objeto seleccionado para esta escena"},
    "tip_reset_transform": {"pt": "Resetar transformação do objeto selecionado de volta para a posição padrão", "en": "Reset selected object transform back to default position", "es": "Restablecer transformación del objeto seleccionado a la posición original"},
    "col_obj": {"pt": "Objeto", "en": "Object", "es": "Objeto"},
    "col_visible": {"pt": "Visível", "en": "Visible", "es": "Visible"},
    "col_cam": {"pt": "Visible Cam", "en": "Visible Cam", "es": "Visible Cam"},
    "col_render": {"pt": "Renderable", "en": "Renderable", "es": "Renderizable"},
    "col_transform": {"pt": "Transform", "en": "Transform", "es": "Transform"},
    "tip_obj_vis_on": {"pt": "Visível na viewport (clique para alternar)", "en": "Visible in viewport (click to toggle)", "es": "Visible en el viewport (clic para alternar)"},
    "tip_obj_vis_off": {"pt": "Oculto na viewport (clique para alternar)", "en": "Hidden in viewport (click to toggle)", "es": "Oculto en el viewport (clic para alternar)"},
    "tip_obj_cam_on": {"pt": "Visível para a Câmera (clique para alternar)", "en": "Visible to Camera (click to toggle)", "es": "Visible para la Cámara (clic para alternar)"},
    "tip_obj_cam_off": {"pt": "Invisível para a Câmera (clique para alternar)", "en": "Invisible to Camera (click to toggle)", "es": "Invisible para la Cámara (clic para alternar)"},
    "tip_obj_ren_on": {"pt": "Renderizável (clique para alternar)", "en": "Renderable (click to toggle)", "es": "Renderizable (clic para alternar)"},
    "tip_obj_ren_off": {"pt": "Não renderizável (clique para alternar)", "en": "Non-renderable (click to toggle)", "es": "No renderizable (clic para alternar)"},
    "tip_obj_tf_saved": {"pt": "Transformação gravada para esta cena", "en": "Transform stored for this scene", "es": "Transformación guardada para esta escena"},
    "tip_obj_tf_default": {"pt": "Transformação padrão da cena base", "en": "Default base scene transform", "es": "Transformación por defecto de la escena base"},
    "badge_tf_saved": {"pt": "● Grav", "en": "● Saved", "es": "● Grav"},
    "badge_tf_default": {"pt": "● Pad", "en": "● Def", "es": "● Def"},

    # Batch Render Dialog
    "batch_title": {"pt": "Batch Render & Export - Scene Flow v2.0", "en": "Batch Render & Export - Scene Flow v2.0", "es": "Batch Render & Exportar - Scene Flow v2.0"},
    "batch_header": {"pt": "Configurações em lote para {count} cena(s) selecionada(s)", "en": "Batch settings for {count} selected scene(s)", "es": "Configuración por lotes para {count} escena(s) seleccionada(s)"},
    "batch_sec1": {"pt": "1. Ações a Executar no Batch", "en": "1. Batch Actions to Execute", "es": "1. Acciones a Ejecutar en Batch"},
    "batch_act_render": {"pt": "Renderizar Final (Corona Renderer)", "en": "Final Render (Corona Renderer)", "es": "Render Final (Corona Renderer)"},
    "batch_act_show_vfb": {"pt": "Exibir Corona VFB && Janela de Status do Render", "en": "Show Corona VFB && Render Status Window", "es": "Mostrar Corona VFB && Ventana de Estado del Render"},
    "batch_tip_show_vfb": {
        "pt": "Mantém o Corona Frame Buffer (VFB) e a mini janela de status/progresso do render abertos para visualização em tempo real.",
        "en": "Keeps the Corona Frame Buffer (VFB) and mini render status/progress window open for real-time monitoring.",
        "es": "Mantiene el Corona Frame Buffer (VFB) y la mini ventana de estado/progreso del render abiertas para monitoreo en tiempo real."
    },
    "batch_act_ignore_elements": {"pt": "Ignorar Render Elements (Acelerar Render)", "en": "Ignore Render Elements (Faster Render)", "es": "Ignorar Render Elements (Acelerar Render)"},
    "batch_tip_ignore_elements": {
        "pt": "Desativa temporariamente o cálculo e salvamento de todos os Render Elements durante o batch, focando exclusivamente no Beauty Pass para acelerar o processo.",
        "en": "Temporarily disables calculation and saving of all Render Elements during batch, focusing exclusively on the Beauty Pass to speed up the render.",
        "es": "Desactiva temporalmente el cálculo y guardado de todos los Render Elements durante el batch, enfocándose exclusivamente en el Beauty Pass para acelerar el proceso."
    },
    "batch_act_vp": {"pt": "Salvar Captura da Viewport (Preview Snapshot Rápido)", "en": "Save Viewport Capture (Quick Snapshot)", "es": "Guardar Captura del Viewport (Captura Rápida)"},
    "batch_act_max": {"pt": "Salvar Arquivo de Cena do 3ds Max (.max) para Cada Setup", "en": "Save 3ds Max Scene File (.max) for Each Setup", "es": "Guardar Archivo de Escena 3ds Max (.max) para Cada Setup"},
    "batch_sec2": {"pt": "2. Pasta de Saída, Nome do Arquivo && Formato", "en": "2. Output Folder, File Name && Format", "es": "2. Carpeta de Salida, Nombre de Archivo && Formato"},
    "batch_lbl_dest": {"pt": "Pasta de Destino:", "en": "Destination Folder:", "es": "Carpeta de Destino:"},
    "batch_btn_browse": {"pt": "Procurar...", "en": "Browse...", "es": "Examinar..."},
    "batch_btn_open_folder": {"pt": "Abrir Pasta", "en": "Open Folder", "es": "Abrir Carpeta"},
    "batch_chk_subfolder": {"pt": "📁 Salvar cada render em sua respectiva pasta", "en": "📁 Save each render into its own folder", "es": "📁 Guardar cada render en su propia carpeta"},
    "batch_tip_subfolder": {"pt": "Cria automaticamente uma subpasta com o nome de cada cena dentro da pasta de destino.", "en": "Automatically creates a subfolder named after each scene inside the destination folder.", "es": "Crea automáticamente una subcarpeta con el nombre de cada escena dentro de la carpeta de destino."},
    "batch_lbl_filename": {"pt": "Nome do Arquivo:", "en": "File Name:", "es": "Nombre del Archivo:"},
    "batch_fn_placeholder": {"pt": "Ex: {scene} (ou digite um nome fixo, ex: Cozinha, Fachada...)", "en": "Ex: {scene} (or type a fixed name, e.g. Kitchen, Facade...)", "es": "Ej: {scene} (o escriba un nombre fijo, ej: Cocina, Fachada...)"},
    "batch_btn_tag_scene": {"pt": "+ Cena", "en": "+ Scene", "es": "+ Escena"},
    "batch_btn_tag_cam": {"pt": "+ Câmera", "en": "+ Camera", "es": "+ Cámara"},
    "batch_btn_tag_num": {"pt": "+ Número", "en": "+ Number", "es": "+ Número"},
    "batch_tip_tag_num": {"pt": "Inserir tag {num} (Número sequencial na posição desejada)", "en": "Insert tag {num} (Sequential number at desired position)", "es": "Insertar tag {num} (Número secuencial en la posición deseada)"},
    "batch_btn_clear": {"pt": "Limpar", "en": "Clear", "es": "Limpiar"},
    "batch_chk_cam_suffix": {"pt": "Sufixo com Câmera (_[Câmera])", "en": "Camera Suffix (_[Camera])", "es": "Sufijo con Cámara (_[Cámara])"},
    "batch_chk_max_prefix": {"pt": "Prefixo .max", "en": ".max Prefix", "es": "Prefijo .max"},
    "batch_chk_num_suffix": {"pt": "Sufixo Numérico Sequencial (_01, _02...)", "en": "Sequential Number Suffix (_01, _02...)", "es": "Sufijo Numérico Secuencial (_01, _02...)"},
    "batch_tip_num_suffix": {"pt": "Adiciona numeração sequencial ao final do nome de cada arquivo (ou substitui a tag {num}).", "en": "Adds sequential numbering at the end of each file name (or replaces the {num} tag).", "es": "Añade numeración secuencial al final de cada nombre de archivo (o reemplaza la tag {num})."},
    "batch_lbl_num_start": {"pt": "Iniciar em:", "en": "Start at:", "es": "Iniciar en:"},
    "batch_lbl_num_digits": {"pt": "Dígitos:", "en": "Digits:", "es": "Dígitos:"},
    "batch_digits_1": {"pt": "1 dígito (1, 2...)", "en": "1 digit (1, 2...)", "es": "1 dígito (1, 2...)"},
    "batch_digits_2": {"pt": "2 dígitos (01, 02...)", "en": "2 digits (01, 02...)", "es": "2 dígitos (01, 02...)"},
    "batch_digits_3": {"pt": "3 dígitos (001, 002...)", "en": "3 digits (001, 002...)", "es": "3 dígitos (001, 002...)"},
    "batch_digits_4": {"pt": "4 dígitos (0001, 0002...)", "en": "4 digits (0001, 0002...)", "es": "4 dígitos (0001, 0002...)"},
    "batch_lbl_format": {"pt": "Formato:", "en": "Format:", "es": "Formato:"},
    "batch_preview_label": {"pt": "Prévia do Nome", "en": "File Name Preview", "es": "Vista Previa del Nombre"},
    "batch_sec3": {"pt": "3. Resolução && Tamanho de Saída da Imagem", "en": "3. Resolution && Output Image Size", "es": "3. Resolución && Tamaño de Salida de Imagen"},
    "batch_lbl_res_scale": {"pt": "Escala / Tamanho:", "en": "Scale / Size:", "es": "Escala / Tamaño:"},
    "batch_res_50": {"pt": "50% (Metade / Rascunho Rápido)", "en": "50% (Half / Quick Draft)", "es": "50% (Mitad / Borrador Rápido)"},
    "batch_res_100": {"pt": "100% (Resolução Original da Cena)", "en": "100% (Original Scene Resolution)", "es": "100% (Resolución Original de la Escena)"},
    "batch_res_125": {"pt": "125% (1.25x Maior)", "en": "125% (1.25x Larger)", "es": "125% (1.25x Mayor)"},
    "batch_res_150": {"pt": "150% (1.5x Maior)", "en": "150% (1.5x Larger)", "es": "150% (1.5x Mayor)"},
    "batch_res_200": {"pt": "200% (2.0x Maior - Ex: 1080p ➔ 4K UHD)", "en": "200% (2.0x Larger - Ex: 1080p ➔ 4K UHD)", "es": "200% (2.0x Mayor - Ej: 1080p ➔ 4K UHD)"},
    "batch_res_250": {"pt": "250% (2.5x Maior)", "en": "250% (2.5x Larger)", "es": "250% (2.5x Mayor)"},
    "batch_res_300": {"pt": "300% (3.0x Maior)", "en": "300% (3.0x Larger)", "es": "300% (3.0x Mayor)"},
    "batch_res_400": {"pt": "400% (4.0x Maior - Ex: 8K)", "en": "400% (4.0x Larger - Ex: 8K)", "es": "400% (4.0x Mayor - Ej: 8K)"},
    "batch_res_custom": {"pt": "Personalizado (Largura x Altura Fixa)", "en": "Custom (Fixed Width x Height)", "es": "Personalizado (Ancho x Alto Fijo)"},
    "batch_sec4": {"pt": "4. Configurações do Corona Renderer (Critérios de Parada)", "en": "4. Corona Renderer Settings (Stop Criteria)", "es": "4. Configuración de Corona Renderer (Criterios de Parada)"},
    "batch_chk_noise": {"pt": "Limite de Noise Level (%):", "en": "Noise Level Limit (%):", "es": "Límite de Nivel de Ruido (%):"},
    "batch_chk_passes": {"pt": "Limite de Passes:", "en": "Pass Limit:", "es": "Límite de Pases:"},
    "batch_chk_time": {"pt": "Limite de Tempo por Cena:", "en": "Time Limit per Scene:", "es": "Límite de Tiempo por Escena:"},
    "batch_corona_note": {"pt": "* O Corona encerrará o render assim que o primeiro limite ativo for alcançado.", "en": "* Corona will stop rendering as soon as the first active limit is reached.", "es": "* Corona detendrá el render tan pronto como se alcance el primer límite activo."},
    "batch_btn_start": {"pt": "INICIAR BATCH", "en": "START BATCH", "es": "INICIAR BATCH"},
    "batch_btn_cancel": {"pt": "Cancelar", "en": "Cancel", "es": "Cancelar"},
    "batch_btn_close": {"pt": "Fechar", "en": "Close", "es": "Cerrar"},
    "batch_status_ready": {"pt": "Pronto para iniciar. {count} cena(s) na fila.", "en": "Ready to start. {count} scene(s) in queue.", "es": "Listo para iniciar. {count} escena(s) en cola."},
    "batch_no_scenes": {"pt": "Nenhuma cena marcada para render.", "en": "No scenes marked for render.", "es": "No hay escenas marcadas para render."},

    # General messages
    "msg_notice": {"pt": "Aviso", "en": "Notice", "es": "Aviso"},
    "msg_warning": {"pt": "Atenção", "en": "Warning", "es": "Atención"},
    "msg_error": {"pt": "Erro", "en": "Error", "es": "Error"},
    "msg_duplicate": {"pt": "Nome Duplicado", "en": "Duplicate Name", "es": "Nombre Duplicado"},

    # Mini Dock, Cores & Rodapé
    "mini_dock_btn_tip": {
        "pt": "Mini Dock: Alternador rápido e compacto de cenas para a viewport",
        "en": "Mini Dock: Fast compact scene switcher for viewport",
        "es": "Mini Dock: Selector rápido y compacto de escenas para el viewport"
    },
    "color_customizer_tip": {
        "pt": "Personalizar Cores: Escolha a cor de destaque (Accent) da interface",
        "en": "Customize Colors: Choose interface accent highlight color",
        "es": "Personalizar Colores: Elija el color de acento de la interfaz"
    },
    "mini_dock_title": {"pt": "Scene Flow • Mini Dock", "en": "Scene Flow • Mini Dock", "es": "Scene Flow • Mini Dock"},
    "mini_dock_prev": {"pt": "Cena Anterior", "en": "Previous Scene", "es": "Escena Anterior"},
    "mini_dock_next": {"pt": "Próxima Cena", "en": "Next Scene", "es": "Siguiente Escena"},
    "mini_dock_apply": {"pt": "Ativar Cena", "en": "Activate Scene", "es": "Activar Escena"},
    "mini_dock_batch": {"pt": "Batch Render", "en": "Batch Render", "es": "Batch Render"},
    "mini_dock_full": {"pt": "Painel Completo", "en": "Full Panel", "es": "Panel Completo"},
    "mini_dock_pin_on": {"pt": "Desafixar do Topo", "en": "Unpin from Top", "es": "Desanclar del Frente"},
    "mini_dock_pin_off": {"pt": "Fixar no Topo (Always on Top)", "en": "Pin to Top (Always on Top)", "es": "Fijar al Frente (Always on Top)"},
    "email_copied_toast": {
        "pt": "Email copiado para a área de transferência!",
        "en": "Email copied to clipboard!",
        "es": "¡Correo electrónico copiado al portapapeles!"
    },
    "tip_footer_email": {
        "pt": "Email: nicolaurauen@gmail.com (Clique para copiar)",
        "en": "Email: nicolaurauen@gmail.com (Click to copy)",
        "es": "Correo: nicolaurauen@gmail.com (Clic para copiar)"
    },
    "tip_footer_whatsapp": {
        "pt": "WhatsApp: Iniciar conversa com o autor",
        "en": "WhatsApp: Start chat with author",
        "es": "WhatsApp: Iniciar chat con el autor"
    },
    "color_dialog_title": {
        "pt": "Personalização de Cores - Scene Flow",
        "en": "Color Customization - Scene Flow",
        "es": "Personalización de Colores - Scene Flow"
    },
    "color_dialog_desc": {
        "pt": "Escolha a cor de destaque (Accent) da interface:",
        "en": "Choose the interface accent highlight color:",
        "es": "Elija el color de acento de la interfaz:"
    },
    "color_custom_btn": {
        "pt": "🎨 Escolher Cor Personalizada...",
        "en": "🎨 Choose Custom Color...",
        "es": "🎨 Elegir Color Personalizado..."
    },
    "color_reset_btn": {
        "pt": "↺ Restaurar Padrão (Teal)",
        "en": "↺ Reset Default (Teal)",
        "es": "↺ Restaurar Predeterminado (Teal)"
    },
}

def tr_text(key, lang="pt", fallback=None):
    """Retorna a tradução correspondente ao idioma ativo (pt, en, es)."""
    if key in LOCALIZATION:
        entry = LOCALIZATION[key]
        return entry.get(lang, entry.get("pt", fallback or key))
    for entry in LOCALIZATION.values():
        if entry.get("pt") == key:
            return entry.get(lang, fallback or key)
    return fallback or key


class SceneConfigTitleLabel(QtWidgets.QLabel):
    """Rótulo de título da cena ativa: 'CONFIGURAÇÕES  Nome_Da_Cena' conforme Proposta 3."""
    def __init__(self, text="", parent=None):
        super().__init__(parent)
        self.setObjectName("SceneConfigTitle")
        self.current_theme = "dark"
        self.raw_text = text
        self.render_title(text)

    def setText(self, text):
        self.raw_text = text
        self.render_title(text)

    def update_theme(self, theme="dark"):
        self.current_theme = theme
        self.render_title(self.raw_text)

    def render_title(self, raw_text):
        if not raw_text:
            raw_text = "Configurações: Nenhuma Cena"
        if ":" in raw_text:
            parts = raw_text.split(":", 1)
            prefix = parts[0].strip().upper()
            name = parts[1].strip()
        else:
            prefix = "CONFIGURAÇÕES"
            name = raw_text.strip()
        is_dark = (self.current_theme == "dark")
        sec_color = "#8B9399" if is_dark else "#5A626A"
        main_color = "#E6E8EA" if is_dark else "#14171A"
        html = (
            f'<span style="font-size: 10.5px; font-weight: 600; color: {sec_color}; '
            f' text-transform: uppercase;">{prefix}</span> &nbsp;&nbsp;'
            f'<span style="font-size: 17px; font-weight: 600; color: {main_color};">{name}</span>'
        )
        super().setText(html)


class CollapsibleCard(QtWidgets.QFrame):
    """Card modular estilizado com design minimalista (Proposta 3)."""
    closed = QtCore.Signal()
    copy_requested = QtCore.Signal()
    paste_requested = QtCore.Signal()

    def __init__(self, title, icon_name=None, parent=None):
        super().__init__(parent)
        self.setObjectName("CardFrame")
        self.title_str = title
        self.icon_name = icon_name
        self.is_collapsed = False
        self.current_theme = "dark"

        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)

        # Header minimalista (26px)
        self.header = QtWidgets.QWidget()
        self.header.setObjectName("CardHeader")
        self.header.setFixedHeight(26)
        self.header_layout = QtWidgets.QHBoxLayout(self.header)
        self.header_layout.setContentsMargins(0, 0, 0, 0)
        self.header_layout.setSpacing(4)

        # Rótulo de seção: 10.5px, caixa alta, peso 600, cor #8B9399
        self.title_label = QtWidgets.QLabel(title.upper())
        self.title_label.setObjectName("CardTitle")
        self.header_layout.addWidget(self.title_label)

        # Botões de controle legados (mantidos para retrocompatibilidade com sinais e slots, ocultos no visual)
        self.btn_copy = QtWidgets.QPushButton(self)
        self.btn_copy.setObjectName("CardCopyBtn")
        self.btn_copy.hide()
        self.btn_copy.clicked.connect(self.copy_requested.emit)

        self.btn_paste = QtWidgets.QPushButton(self)
        self.btn_paste.setObjectName("CardPasteBtn")
        self.btn_paste.hide()
        self.btn_paste.setEnabled(False)
        self.btn_paste.clicked.connect(self.paste_requested.emit)

        self.btn_minimize = QtWidgets.QPushButton(self)
        self.btn_minimize.setObjectName("CardMinBtn")
        self.btn_minimize.hide()
        self.btn_minimize.clicked.connect(self.toggle_collapse)

        self.btn_close = QtWidgets.QPushButton(self)
        self.btn_close.setObjectName("CardCloseBtn")
        self.btn_close.hide()
        self.btn_close.clicked.connect(self.close_card)

        # Menu de contexto com botão direito para Copiar e Colar (sem poluir a interface)
        self.setContextMenuPolicy(QtCore.Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self.show_card_context_menu)
        self.header.setContextMenuPolicy(QtCore.Qt.CustomContextMenu)
        self.header.customContextMenuRequested.connect(self.show_card_context_menu)

        layout.addWidget(self.header)

        # Content container
        self.content_widget = QtWidgets.QWidget()
        self.content_layout = QtWidgets.QVBoxLayout(self.content_widget)
        self.content_layout.setContentsMargins(0, 0, 0, 0)
        self.content_layout.setSpacing(6)

        layout.addWidget(self.content_widget)

    def set_title(self, new_title):
        self.title_str = new_title
        self.title_label.setText(new_title.upper())

    def update_theme(self, theme="dark"):
        self.current_theme = theme

    def show_card_context_menu(self, pos):
        menu = QtWidgets.QMenu(self)
        menu.setObjectName("CardContextMenu")
        act_copy = menu.addAction(f"Copiar Configurações de {self.title_str}")
        act_paste = menu.addAction(f"Colar Configurações em {self.title_str}")
        act_copy.triggered.connect(self.copy_requested.emit)
        act_paste.triggered.connect(self.paste_requested.emit)
        menu.exec_(self.mapToGlobal(pos))

    def notify_copied(self):
        accent = "#3FB8AF" if self.current_theme == "dark" else "#007A78"
        self.title_label.setText(f"{self.title_str.upper()}  <span style='color: {accent}; font-size: 10px; font-weight: normal;'>✓ COPIADO</span>")
        self.btn_copy.setIcon(get_svg_icon("check", normal_color="#10b981", active_color="#10b981", size=20))
        self.btn_paste.setEnabled(True)
        QtCore.QTimer.singleShot(1400, self.reset_copy_btn)

    def reset_copy_btn(self):
        self.title_label.setText(self.title_str.upper())
        is_dark = (self.current_theme == "dark")
        btn_normal = "#8e8e93" if is_dark else "#475569"
        accent_color = "#3FB8AF" if is_dark else "#007A78"
        self.btn_copy.setIcon(get_svg_icon("copy", normal_color=btn_normal, active_color=accent_color, size=20))

    def notify_pasted(self):
        accent = "#3FB8AF" if self.current_theme == "dark" else "#007A78"
        self.title_label.setText(f"{self.title_str.upper()}  <span style='color: {accent}; font-size: 10px; font-weight: normal;'>✓ COLADO</span>")
        self.btn_paste.setIcon(get_svg_icon("check", normal_color=accent, active_color=accent, size=20))
        QtCore.QTimer.singleShot(1400, self.reset_paste_btn)

    def reset_paste_btn(self):
        self.title_label.setText(self.title_str.upper())
        is_dark = (self.current_theme == "dark")
        btn_normal = "#8e8e93" if is_dark else "#475569"
        disabled_col = "#45454a" if is_dark else "#cbd5e1"
        accent_color = "#3FB8AF" if is_dark else "#007A78"
        self.btn_paste.setIcon(get_svg_icon("paste", normal_color=btn_normal, disabled_color=disabled_col, active_color=accent_color, size=20))

    def toggle_collapse(self):
        self.is_collapsed = not self.is_collapsed
        self.content_widget.setVisible(not self.is_collapsed)

    def close_card(self):
        self.setVisible(False)
        self.closed.emit()




# -----------------------------------------------------------------------------
# DIÁLOGOS ESTILIZADOS E MINIMALISTAS (DESIGN PROPOSTA 3)
# -----------------------------------------------------------------------------
class StyledMessageDialog(QtWidgets.QDialog):
    """Diálogo minimalista estilizado para avisos e instruções (ex: Pipeta SME)."""
    @classmethod
    def information(cls, parent, title, text):
        dlg = cls(parent, title=title, message=text, icon_type="info")
        return dlg.exec_()

    @classmethod
    def warning(cls, parent, title, text):
        dlg = cls(parent, title=title, message=text, icon_type="warning")
        return dlg.exec_()

    def __init__(self, parent=None, title="Informação", message="", icon_type="info"):
        super(StyledMessageDialog, self).__init__(parent)
        self.setObjectName("StyledMessageDialog")
        self.setWindowFlags(QtCore.Qt.Window | QtCore.Qt.FramelessWindowHint)
        self.setAttribute(QtCore.Qt.WA_StyledBackground, True)
        self.setFixedSize(440, 180)
        self._drag_pos = None

        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(18, 14, 18, 16)
        layout.setSpacing(12)

        header = QtWidgets.QHBoxLayout()
        lbl_title = QtWidgets.QLabel(title)
        lbl_title.setStyleSheet("font-size: 13px; font-weight: 600; color: #E6E8EA;")
        header.addWidget(lbl_title)
        header.addStretch()

        btn_close = QtWidgets.QPushButton()
        btn_close.setIcon(get_svg_icon("close", normal_color="#8B9399", active_color="#FFFFFF", size=14))
        btn_close.setIconSize(QtCore.QSize(12, 12))
        btn_close.setFixedSize(22, 22)
        btn_close.setCursor(QtCore.Qt.PointingHandCursor)
        btn_close.setStyleSheet("background: transparent; border: none; border-radius: 4px;")
        btn_close.clicked.connect(self.reject)
        header.addWidget(btn_close)
        layout.addLayout(header)

        body_box = QtWidgets.QHBoxLayout()
        body_box.setSpacing(12)
        lbl_icon = QtWidgets.QLabel()
        icon_name = "info" if icon_type == "info" else "warning"
        lbl_icon.setPixmap(get_svg_pixmap(icon_name, color="#3FB8AF" if icon_type == "info" else "#F59E0B", size=22))
        lbl_icon.setAlignment(QtCore.Qt.AlignTop)
        body_box.addWidget(lbl_icon)

        lbl_msg = QtWidgets.QLabel(message)
        lbl_msg.setWordWrap(True)
        lbl_msg.setStyleSheet("font-size: 11.5px; color: #D1D5DB; line-height: 1.4;")
        body_box.addWidget(lbl_msg, stretch=1)
        layout.addLayout(body_box, stretch=1)

        btn_row = QtWidgets.QHBoxLayout()
        btn_row.addStretch()
        btn_ok = QtWidgets.QPushButton("OK")
        btn_ok.setFixedSize(76, 26)
        btn_ok.setCursor(QtCore.Qt.PointingHandCursor)
        btn_ok.setStyleSheet("""
            QPushButton {
                background-color: #3FB8AF;
                color: #08201E;
                font-weight: 700;
                font-size: 11.5px;
                border: none;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #4cd3c8;
            }
        """)
        btn_ok.clicked.connect(self.accept)
        btn_row.addWidget(btn_ok)
        layout.addLayout(btn_row)

        self.setStyleSheet("""
            #StyledMessageDialog {
                background-color: #0F1113;
                border: 1px solid rgba(255, 255, 255, 0.12);
                border-radius: 10px;
            }
        """)

    def mousePressEvent(self, event):
        if event.button() == QtCore.Qt.LeftButton:
            self._drag_pos = event.globalPos() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() == QtCore.Qt.LeftButton and self._drag_pos is not None:
            self.move(event.globalPos() - self._drag_pos)
            event.accept()


class SceneFlowMinimizedBar(QtWidgets.QFrame):
    """Barra compacta estilizada exibida ao minimizar a janela principal (substitui a barra MDI sem botões do Windows)."""
    def __init__(self, main_window):
        super(SceneFlowMinimizedBar, self).__init__(main_window.parent())
        self.main_window = main_window
        self.setObjectName("SceneFlowMinimizedBar")
        self.setWindowFlags(QtCore.Qt.Tool | QtCore.Qt.FramelessWindowHint)
        self.setAttribute(QtCore.Qt.WA_StyledBackground, True)
        self.setFixedHeight(34)
        self.setFixedWidth(240)
        self._drag_pos = None

        layout = QtWidgets.QHBoxLayout(self)
        layout.setContentsMargins(10, 4, 8, 4)
        layout.setSpacing(8)

        self.lbl_logo = QtWidgets.QLabel()
        self.lbl_logo.setFixedSize(16, 16)
        self.lbl_logo.setScaledContents(True)
        layout.addWidget(self.lbl_logo)

        self.lbl_title = QtWidgets.QLabel("Scene Flow")
        self.lbl_title.setStyleSheet("font-size: 12px; font-weight: 600; color: #E6E8EA;")
        layout.addWidget(self.lbl_title)
        layout.addStretch()

        self.btn_restore = QtWidgets.QPushButton()
        self.btn_restore.setFixedSize(22, 22)
        self.btn_restore.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_restore.setToolTip("Restaurar Janela")
        self.btn_restore.setIcon(get_svg_icon("maximize", normal_color="#8B9399", active_color="#E6E8EA", size=13))
        self.btn_restore.setIconSize(QtCore.QSize(11, 11))
        self.btn_restore.setStyleSheet("background: transparent; border: none; border-radius: 4px;")
        self.btn_restore.clicked.connect(self.restore_main)
        layout.addWidget(self.btn_restore)

        self.btn_close = QtWidgets.QPushButton()
        self.btn_close.setFixedSize(22, 22)
        self.btn_close.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_close.setToolTip("Fechar Scene Flow")
        self.btn_close.setIcon(get_svg_icon("close", normal_color="#8B9399", active_color="#EF4444", size=13))
        self.btn_close.setIconSize(QtCore.QSize(11, 11))
        self.btn_close.setStyleSheet("background: transparent; border: none; border-radius: 4px;")
        self.btn_close.clicked.connect(self.close_main)
        layout.addWidget(self.btn_close)

        self.update_theme()

    def update_theme(self):
        is_dark = (getattr(self.main_window, "current_theme", "dark") == "dark")
        bg_col = "#0F1113" if is_dark else "#FFFFFF"
        border_col = "rgba(255, 255, 255, 0.12)" if is_dark else "rgba(0, 0, 0, 0.12)"
        text_col = "#E6E8EA" if is_dark else "#111827"
        self.setStyleSheet(f"""
            #SceneFlowMinimizedBar {{
                background-color: {bg_col};
                border: 1px solid {border_col};
                border-radius: 8px;
            }}
        """)
        self.lbl_title.setStyleSheet(f"font-size: 12px; font-weight: 600; color: {text_col};")
        logo_file = "scene_flow_logo.png" if is_dark else "scene_flow_logo_light.png"
        logo_path = os.path.join(get_scene_flow_assets_dir(), logo_file)
        if os.path.exists(logo_path):
            self.lbl_logo.setPixmap(QtGui.QPixmap(logo_path))

    def show_bar(self):
        self.update_theme()
        p = self.main_window.parent()
        if p:
            geo = p.geometry()
            self.move(geo.x() + 40, geo.y() + geo.height() - 60)
        else:
            self.move(100, 800)
        self.show()
        self.raise_()

    def restore_main(self):
        self.hide()
        self.main_window.showNormal()
        self.main_window.raise_()
        self.main_window.activateWindow()

    def close_main(self):
        self.hide()
        self.main_window.close()

    def mouseDoubleClickEvent(self, event):
        self.restore_main()

    def mousePressEvent(self, event):
        if event.button() == QtCore.Qt.LeftButton:
            self._drag_pos = event.globalPos() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() == QtCore.Qt.LeftButton and self._drag_pos is not None:
            self.move(event.globalPos() - self._drag_pos)
            event.accept()


class StyledInputDialog(QtWidgets.QDialog):
    """Diálogo minimalista e elegante para renomear cenas ou entrada de texto."""
    @classmethod
    def getText(cls, parent, title, label, text=""):
        dlg = cls(parent, title=title, label=label, initial_text=text)
        if dlg.exec_() == QtWidgets.QDialog.Accepted:
            return dlg.text_value, True
        return "", False

    def __init__(self, parent=None, title="Renomear Cena", label="Novo nome:", initial_text=""):
        super(StyledInputDialog, self).__init__(parent)
        self.setObjectName("StyledInputDialog")
        self.setWindowFlags(QtCore.Qt.Window | QtCore.Qt.FramelessWindowHint)
        self.setAttribute(QtCore.Qt.WA_StyledBackground, True)
        self.setFixedSize(380, 160)
        self.text_value = initial_text
        self._drag_pos = None

        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(18, 14, 18, 16)
        layout.setSpacing(10)

        header = QtWidgets.QHBoxLayout()
        lbl_title = QtWidgets.QLabel(title)
        lbl_title.setStyleSheet("font-size: 13px; font-weight: 600; color: #E6E8EA;")
        header.addWidget(lbl_title)
        header.addStretch()

        btn_close = QtWidgets.QPushButton("✕")
        btn_close.setObjectName("WinCloseBtn")
        btn_close.setFixedSize(22, 22)
        btn_close.setCursor(QtCore.Qt.PointingHandCursor)
        btn_close.setFocusPolicy(QtCore.Qt.NoFocus)
        btn_close.clicked.connect(self.reject)
        header.addWidget(btn_close)
        layout.addLayout(header)

        lbl_prompt = QtWidgets.QLabel(label)
        lbl_prompt.setStyleSheet("font-size: 11.5px; color: #8B9399;")
        layout.addWidget(lbl_prompt)

        self.edit = QtWidgets.QLineEdit(initial_text)
        self.edit.setObjectName("StyledInputEdit")
        self.edit.setFixedHeight(30)
        self.edit.setStyleSheet("""
            QLineEdit#StyledInputEdit {
                background-color: #1C2024;
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 7px;
                color: #E6E8EA;
                padding: 4px 8px;
                font-size: 12px;
            }
            QLineEdit#StyledInputEdit:focus {
                border-color: #3FB8AF;
            }
        """)
        self.edit.selectAll()
        self.edit.returnPressed.connect(self.on_accept)
        layout.addWidget(self.edit)

        btn_row = QtWidgets.QHBoxLayout()
        btn_row.addStretch()

        btn_cancel = QtWidgets.QPushButton("Cancelar")
        btn_cancel.setObjectName("SecondaryDialogBtn")
        btn_cancel.setFixedHeight(30)
        btn_cancel.setCursor(QtCore.Qt.PointingHandCursor)
        btn_cancel.setStyleSheet("""
            QPushButton#SecondaryDialogBtn {
                background-color: #1C2024;
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 7px;
                color: #8B9399;
                font-size: 11.5px;
                font-weight: 500;
                padding: 4px 14px;
            }
            QPushButton#SecondaryDialogBtn:hover {
                background-color: rgba(255, 255, 255, 0.08);
                color: #E6E8EA;
            }
        """)
        btn_cancel.clicked.connect(self.reject)
        btn_row.addWidget(btn_cancel)

        btn_ok = QtWidgets.QPushButton("Salvar")
        btn_ok.setObjectName("PrimaryDialogBtn")
        btn_ok.setFixedHeight(30)
        btn_ok.setCursor(QtCore.Qt.PointingHandCursor)
        btn_ok.setStyleSheet("""
            QPushButton#PrimaryDialogBtn {
                background-color: #3FB8AF;
                border: none;
                border-radius: 7px;
                color: #08201E;
                font-size: 11.5px;
                font-weight: 600;
                padding: 4px 18px;
            }
            QPushButton#PrimaryDialogBtn:hover {
                background-color: #4cd4c7;
            }
        """)
        btn_ok.clicked.connect(self.on_accept)
        btn_row.addWidget(btn_ok)

        layout.addLayout(btn_row)

        self.setStyleSheet("""
            QDialog#StyledInputDialog {
                background-color: #0F1113;
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 10px;
            }
        """)

    def on_accept(self):
        self.text_value = self.edit.text().strip()
        self.accept()

    def mousePressEvent(self, event):
        if event.button() == QtCore.Qt.LeftButton and event.pos().y() <= 36:
            self._drag_pos = event.globalPos() - self.frameGeometry().topLeft()
            event.accept()
        else:
            super(StyledInputDialog, self).mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if getattr(self, "_drag_pos", None) and event.buttons() == QtCore.Qt.LeftButton:
            self.move(event.globalPos() - self._drag_pos)
            event.accept()
        else:
            super(StyledInputDialog, self).mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        self._drag_pos = None
        super(StyledInputDialog, self).mouseReleaseEvent(event)


class StyledCameraImportDialog(QtWidgets.QDialog):
    """Diálogo minimalista e elegante para importar/sincronizar câmeras."""
    def __init__(self, parent=None, cam_count=0, cam_names=None, existing_count=0):
        super(StyledCameraImportDialog, self).__init__(parent)
        self.setObjectName("StyledCameraImportDialog")
        self.setWindowFlags(QtCore.Qt.Window | QtCore.Qt.FramelessWindowHint)
        self.setAttribute(QtCore.Qt.WA_StyledBackground, True)
        self.setFixedSize(460, 310)
        self.result_choice = "cancel"
        self._drag_pos = None

        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(18, 14, 18, 16)
        layout.setSpacing(12)

        header = QtWidgets.QHBoxLayout()
        lbl_title = QtWidgets.QLabel("Criar Cenas das Câmeras")
        lbl_title.setStyleSheet("font-size: 13.5px; font-weight: 600; color: #E6E8EA;")
        header.addWidget(lbl_title)
        header.addStretch()

        btn_close = QtWidgets.QPushButton("✕")
        btn_close.setObjectName("WinCloseBtn")
        btn_close.setFixedSize(22, 22)
        btn_close.setCursor(QtCore.Qt.PointingHandCursor)
        btn_close.setFocusPolicy(QtCore.Qt.NoFocus)
        btn_close.clicked.connect(self.reject)
        header.addWidget(btn_close)
        layout.addLayout(header)

        cams = cam_names or []
        cam_bullets = "\n".join([f"  • {name}" for name in cams[:5]])
        if len(cams) > 5:
            cam_bullets += f"\n  ... e mais {len(cams) - 5} câmeras"

        msg = (
            f"<div style='font-size: 11.5px; color: #8B9399; line-height: 140%;'>"
            f"Foram encontradas <b style='color: #E6E8EA;'>{cam_count} câmera(s)</b> no 3ds Max:<br>"
            f"<pre style='font-family: Segoe UI, sans-serif; color: #7D868D; margin: 6px 0;'>{cam_bullets}</pre>"
            f"Você já possui <b style='color: #E6E8EA;'>{existing_count} cena(s)</b> cadastradas.<br>"
            f"Como deseja criar as novas cenas?"
            f"</div>"
        )
        lbl_msg = QtWidgets.QLabel(msg)
        lbl_msg.setWordWrap(True)
        layout.addWidget(lbl_msg)
        layout.addStretch()

        btn_row = QtWidgets.QHBoxLayout()
        btn_row.setSpacing(8)

        btn_add = QtWidgets.QPushButton("+ Adicionar às Existentes")
        btn_add.setObjectName("PrimaryDialogBtn")
        btn_add.setFixedHeight(32)
        btn_add.setCursor(QtCore.Qt.PointingHandCursor)
        btn_add.setStyleSheet("""
            QPushButton#PrimaryDialogBtn {
                background-color: #3FB8AF;
                border: none;
                border-radius: 7px;
                color: #08201E;
                font-size: 11.5px;
                font-weight: 600;
                padding: 4px 12px;
            }
            QPushButton#PrimaryDialogBtn:hover {
                background-color: #4cd4c7;
            }
        """)
        btn_add.clicked.connect(lambda: self.set_choice("add"))
        btn_row.addWidget(btn_add)

        btn_replace = QtWidgets.QPushButton("Substituir Lista Atual")
        btn_replace.setObjectName("SecondaryDialogBtn")
        btn_replace.setFixedHeight(32)
        btn_replace.setCursor(QtCore.Qt.PointingHandCursor)
        btn_replace.setStyleSheet("""
            QPushButton#SecondaryDialogBtn {
                background-color: #1C2024;
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 7px;
                color: #E6E8EA;
                font-size: 11.5px;
                font-weight: 500;
                padding: 4px 12px;
            }
            QPushButton#SecondaryDialogBtn:hover {
                background-color: rgba(255, 255, 255, 0.08);
            }
        """)
        btn_replace.clicked.connect(lambda: self.set_choice("replace"))
        btn_row.addWidget(btn_replace)

        btn_cancel = QtWidgets.QPushButton("Cancelar")
        btn_cancel.setObjectName("SecondaryDialogBtn")
        btn_cancel.setFixedHeight(32)
        btn_cancel.setCursor(QtCore.Qt.PointingHandCursor)
        btn_cancel.setStyleSheet("""
            QPushButton#SecondaryDialogBtn {
                background-color: #1C2024;
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 7px;
                color: #8B9399;
                font-size: 11.5px;
                font-weight: 500;
                padding: 4px 10px;
            }
            QPushButton#SecondaryDialogBtn:hover {
                background-color: rgba(255, 255, 255, 0.08);
                color: #E6E8EA;
            }
        """)
        btn_cancel.clicked.connect(self.reject)
        btn_row.addWidget(btn_cancel)

        layout.addLayout(btn_row)

        self.setStyleSheet("""
            QDialog#StyledCameraImportDialog {
                background-color: #0F1113;
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 10px;
            }
        """)

    def set_choice(self, choice):
        self.result_choice = choice
        self.accept()

    def mousePressEvent(self, event):
        if event.button() == QtCore.Qt.LeftButton and event.pos().y() <= 36:
            self._drag_pos = event.globalPos() - self.frameGeometry().topLeft()
            event.accept()
        else:
            super(StyledCameraImportDialog, self).mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if getattr(self, "_drag_pos", None) and event.buttons() == QtCore.Qt.LeftButton:
            self.move(event.globalPos() - self._drag_pos)
            event.accept()
        else:
            super(StyledCameraImportDialog, self).mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        self._drag_pos = None
        super(StyledCameraImportDialog, self).mouseReleaseEvent(event)


class StyledConfirmDialog(QtWidgets.QDialog):
    """Diálogo minimalista e elegante para confirmações de exclusão."""
    @classmethod
    def ask(cls, parent, title, message, yes_label="Excluir", no_label="Cancelar", is_danger=True):
        dlg = cls(parent, title=title, message=message, yes_label=yes_label, no_label=no_label, is_danger=is_danger)
        return (dlg.exec_() == QtWidgets.QDialog.Accepted)

    def __init__(self, parent=None, title="Confirmação", message="", yes_label="Sim", no_label="Não", is_danger=False):
        super(StyledConfirmDialog, self).__init__(parent)
        self.setObjectName("StyledConfirmDialog")
        self.setWindowFlags(QtCore.Qt.Window | QtCore.Qt.FramelessWindowHint)
        self.setAttribute(QtCore.Qt.WA_StyledBackground, True)
        self.setFixedSize(380, 150)
        self._drag_pos = None

        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(18, 14, 18, 16)
        layout.setSpacing(12)

        header = QtWidgets.QHBoxLayout()
        lbl_title = QtWidgets.QLabel(title)
        lbl_title.setStyleSheet("font-size: 13px; font-weight: 600; color: #E6E8EA;")
        header.addWidget(lbl_title)
        header.addStretch()

        btn_close = QtWidgets.QPushButton("✕")
        btn_close.setObjectName("WinCloseBtn")
        btn_close.setFixedSize(22, 22)
        btn_close.setCursor(QtCore.Qt.PointingHandCursor)
        btn_close.setFocusPolicy(QtCore.Qt.NoFocus)
        btn_close.clicked.connect(self.reject)
        header.addWidget(btn_close)
        layout.addLayout(header)

        lbl_msg = QtWidgets.QLabel(message)
        lbl_msg.setWordWrap(True)
        lbl_msg.setStyleSheet("font-size: 11.5px; color: #8B9399;")
        layout.addWidget(lbl_msg)
        layout.addStretch()

        btn_row = QtWidgets.QHBoxLayout()
        btn_row.addStretch()

        if no_label:
            btn_no = QtWidgets.QPushButton(no_label)
            btn_no.setFixedHeight(30)
            btn_no.setCursor(QtCore.Qt.PointingHandCursor)
            btn_no.setStyleSheet("""
                QPushButton {
                    background-color: #1C2024;
                    border: 1px solid rgba(255, 255, 255, 0.08);
                    border-radius: 7px;
                    color: #8B9399;
                    font-size: 11.5px;
                    font-weight: 500;
                    padding: 4px 14px;
                }
                QPushButton:hover {
                    background-color: rgba(255, 255, 255, 0.08);
                    color: #E6E8EA;
                }
            """)
            btn_no.clicked.connect(self.reject)
            btn_row.addWidget(btn_no)

        btn_yes = QtWidgets.QPushButton(yes_label)
        btn_yes.setFixedHeight(30)
        btn_yes.setCursor(QtCore.Qt.PointingHandCursor)
        yes_bg = "#EF4444" if is_danger else "#3FB8AF"
        yes_text = "#FFFFFF" if is_danger else "#08201E"
        btn_yes.setStyleSheet(f"""
            QPushButton {{
                background-color: {yes_bg};
                border: none;
                border-radius: 7px;
                color: {yes_text};
                font-size: 11.5px;
                font-weight: 600;
                padding: 4px 16px;
            }}
            QPushButton:hover {{
                opacity: 0.9;
            }}
        """)
        btn_yes.clicked.connect(self.accept)
        btn_row.addWidget(btn_yes)

        layout.addLayout(btn_row)

        self.setStyleSheet("""
            QDialog#StyledConfirmDialog {
                background-color: #0F1113;
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 10px;
            }
        """)

    def mousePressEvent(self, event):
        if event.button() == QtCore.Qt.LeftButton and event.pos().y() <= 36:
            self._drag_pos = event.globalPos() - self.frameGeometry().topLeft()
            event.accept()
        else:
            super(StyledConfirmDialog, self).mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if getattr(self, "_drag_pos", None) and event.buttons() == QtCore.Qt.LeftButton:
            self.move(event.globalPos() - self._drag_pos)
            event.accept()
        else:
            super(StyledConfirmDialog, self).mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        self._drag_pos = None
        super(StyledConfirmDialog, self).mouseReleaseEvent(event)

class BatchRenderDialog(QtWidgets.QDialog):
    """Janela Completa de Batch Render, Captura de Viewport e Exportação do Scene Flow (Design Proposta 3)."""
    def tr(self, key, fallback=None):
        return tr_text(key, getattr(self, "lang", "pt"), fallback=fallback)

    def __init__(self, scenes_to_render, parent=None, lang=None):
        super(BatchRenderDialog, self).__init__(parent)
        self.parent_ui = parent
        self.lang = lang or getattr(parent, "current_lang", "pt")
        self.setObjectName("BatchRenderDialog")
        self.setWindowTitle(self.tr("batch_title"))
        self.setWindowFlags(QtCore.Qt.Window | QtCore.Qt.FramelessWindowHint)
        self.setAttribute(QtCore.Qt.WA_StyledBackground, True)
        self.resize(960, 750)
        self.setMinimumSize(880, 680)
        self.scenes = scenes_to_render
        self.is_rendering = False
        self.cancel_requested = False
        self._drag_pos = None

        # Cor de destaque da interface
        self.accent_color = getattr(parent, "current_accent", "#3FB8AF") or "#3FB8AF"

        main_layout = QtWidgets.QVBoxLayout(self)
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # -------------------------------------------------------------
        # 1. CABEÇALHO DA JANELA (FRAMELESS)
        # -------------------------------------------------------------
        header_widget = QtWidgets.QWidget()
        header_widget.setObjectName("BatchHeaderWidget")
        header_widget.setFixedHeight(46)
        header_layout = QtWidgets.QHBoxLayout(header_widget)
        header_layout.setContentsMargins(18, 0, 14, 0)
        header_layout.setSpacing(10)

        title_lbl = QtWidgets.QLabel("Batch Render & Export")
        title_lbl.setObjectName("BatchTitleLabel")
        title_lbl.setStyleSheet("font-size: 15px; font-weight: 600; color: #E6E8EA;")
        header_layout.addWidget(title_lbl)

        count_text = f"{len(self.scenes)} cenas selecionadas" if len(self.scenes) != 1 else "1 cena selecionada"
        self.lbl_selected_count = QtWidgets.QLabel(count_text)
        self.lbl_selected_count.setStyleSheet("font-size: 12px; color: #7D868D; font-weight: 400;")
        header_layout.addWidget(self.lbl_selected_count)

        header_layout.addStretch()

        self.btn_close_header = QtWidgets.QPushButton("✕")
        self.btn_close_header.setObjectName("WinCloseBtn")
        self.btn_close_header.setFixedSize(24, 24)
        self.btn_close_header.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_close_header.setToolTip("Fechar janela")
        self.btn_close_header.setFocusPolicy(QtCore.Qt.NoFocus)
        self.btn_close_header.clicked.connect(self.close)
        header_layout.addWidget(self.btn_close_header)

        main_layout.addWidget(header_widget)

        sep_header = QtWidgets.QFrame()
        sep_header.setFrameShape(QtWidgets.QFrame.HLine)
        sep_header.setFixedHeight(1)
        sep_header.setStyleSheet("background-color: rgba(255, 255, 255, 0.06); border: none;")
        main_layout.addWidget(sep_header)

        # -------------------------------------------------------------
        # 2. CORPO EM 2 COLUNAS
        # -------------------------------------------------------------
        body_widget = QtWidgets.QWidget()
        body_layout = QtWidgets.QHBoxLayout(body_widget)
        body_layout.setContentsMargins(20, 16, 20, 12)
        body_layout.setSpacing(24)

        # =============================================================
        # COLUNA DA ESQUERDA (AÇÕES & DESTINO/NOMENCLATURA)
        # =============================================================
        left_col = QtWidgets.QWidget()
        left_layout = QtWidgets.QVBoxLayout(left_col)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(12)

        # SEÇÃO 1: AÇÕES DO BATCH
        sec1_lbl = QtWidgets.QLabel("AÇÕES DO BATCH")
        sec1_lbl.setStyleSheet("font-size: 10.5px; font-weight: 600; color: #8B9399; letter-spacing: 1px;")
        left_layout.addWidget(sec1_lbl)

        self.chk_do_render = QtWidgets.QCheckBox("Renderizar final (Corona Renderer)")
        self.chk_do_render.setChecked(True)
        self.chk_do_render.setStyleSheet("font-size: 12px; color: #E6E8EA;")
        self.chk_do_render.setToolTip("Executa o render de produção com o Corona Renderer aplicando os setups de cada cena.")
        left_layout.addWidget(self.chk_do_render)

        # Sub-opções do Render
        sub_opts_widget = QtWidgets.QWidget()
        sub_opts_layout = QtWidgets.QVBoxLayout(sub_opts_widget)
        sub_opts_layout.setContentsMargins(24, 0, 0, 0)
        sub_opts_layout.setSpacing(6)

        self.chk_show_vfb = QtWidgets.QCheckBox("Exibir Corona VFB e janela de status")
        self.chk_show_vfb.setChecked(True)
        self.chk_show_vfb.setToolTip(self.tr('batch_tip_show_vfb'))
        self.chk_show_vfb.setStyleSheet("font-size: 11.5px; color: #8B9399;")
        self.chk_do_render.toggled.connect(self.chk_show_vfb.setEnabled)
        sub_opts_layout.addWidget(self.chk_show_vfb)

        self.chk_ignore_elements = QtWidgets.QCheckBox("Ignorar Render Elements (acelera o render)")
        self.chk_ignore_elements.setChecked(False)
        self.chk_ignore_elements.setToolTip(self.tr('batch_tip_ignore_elements'))
        self.chk_ignore_elements.setStyleSheet("font-size: 11.5px; color: #8B9399;")
        self.chk_do_render.toggled.connect(self.chk_ignore_elements.setEnabled)
        sub_opts_layout.addWidget(self.chk_ignore_elements)

        left_layout.addWidget(sub_opts_widget)

        self.chk_do_viewport = QtWidgets.QCheckBox("Salvar captura da viewport (preview rápido)")
        self.chk_do_viewport.setChecked(False)
        self.chk_do_viewport.setStyleSheet("font-size: 12px; color: #E6E8EA;")
        self.chk_do_viewport.setToolTip("Gera um print instantâneo da viewport da câmera para cada cena.")
        left_layout.addWidget(self.chk_do_viewport)

        self.chk_do_save_max = QtWidgets.QCheckBox("Salvar arquivo de cena (.max) para cada setup")
        self.chk_do_save_max.setChecked(False)
        self.chk_do_save_max.setStyleSheet("font-size: 12px; color: #E6E8EA;")
        self.chk_do_save_max.setToolTip("Salva uma cópia independente do arquivo .max da cena com todas as configurações aplicadas.")
        left_layout.addWidget(self.chk_do_save_max)

        sep_left = QtWidgets.QFrame()
        sep_left.setFrameShape(QtWidgets.QFrame.HLine)
        sep_left.setFixedHeight(1)
        sep_left.setStyleSheet("background-color: rgba(255, 255, 255, 0.06); border: none; margin: 6px 0;")
        left_layout.addWidget(sep_left)

        # SEÇÃO 2: PASTA E NOME DO ARQUIVO
        sec2_lbl = QtWidgets.QLabel("PASTA E NOME DO ARQUIVO")
        sec2_lbl.setStyleSheet("font-size: 10.5px; font-weight: 600; color: #8B9399; letter-spacing: 1px;")
        left_layout.addWidget(sec2_lbl)

        # Linha Pasta de Saída
        path_row = QtWidgets.QHBoxLayout()
        path_row.setSpacing(6)

        self.path_edit = QtWidgets.QLineEdit()
        self.path_edit.setObjectName("BatchPathEdit")
        self.path_edit.setFixedHeight(28)
        self.path_edit.setPlaceholderText("Selecione a pasta de destino...")

        current_out = str(rt.rendOutputFilename) if rt.rendOutputFilename else ""
        if current_out:
            self.path_edit.setText(os.path.dirname(current_out))
        else:
            self.path_edit.setText(os.path.expanduser("~/Pictures"))

        btn_browse = QtWidgets.QPushButton("Procurar...")
        btn_browse.setObjectName("BatchSecondaryBtn")
        btn_browse.setFixedHeight(28)
        btn_browse.setCursor(QtCore.Qt.PointingHandCursor)
        btn_browse.clicked.connect(self.browse_folder)

        btn_open_folder = QtWidgets.QPushButton()
        btn_open_folder.setObjectName("BatchIconBtn")
        btn_open_folder.setIcon(get_svg_icon("duplicate", normal_color="#8B9399", active_color="#E6E8EA", size=14))
        btn_open_folder.setIconSize(QtCore.QSize(14, 14))
        btn_open_folder.setFixedSize(28, 28)
        btn_open_folder.setCursor(QtCore.Qt.PointingHandCursor)
        btn_open_folder.setToolTip("Abrir pasta de saída no Windows Explorer")
        btn_open_folder.clicked.connect(self.open_output_folder)

        path_row.addWidget(self.path_edit, stretch=1)
        path_row.addWidget(btn_browse)
        path_row.addWidget(btn_open_folder)
        left_layout.addLayout(path_row)

        self.chk_subfolder_per_scene = QtWidgets.QCheckBox("Salvar cada render em sua respectiva pasta")
        self.chk_subfolder_per_scene.setChecked(False)
        self.chk_subfolder_per_scene.setStyleSheet("font-size: 11.5px; color: #8B9399;")
        self.chk_subfolder_per_scene.toggled.connect(self.update_filename_preview)
        left_layout.addWidget(self.chk_subfolder_per_scene)

        # Template edit
        self.filename_edit = QtWidgets.QLineEdit("{cena}")
        self.filename_edit.setObjectName("BatchTemplateEdit")
        self.filename_edit.setFixedHeight(28)
        self.filename_edit.setPlaceholderText(self.tr("batch_fn_placeholder"))
        self.filename_edit.textChanged.connect(self.update_filename_preview)
        left_layout.addWidget(self.filename_edit)

        # Botões de tags rápidos
        tags_row = QtWidgets.QHBoxLayout()
        tags_row.setSpacing(6)

        btn_tag_scene = QtWidgets.QPushButton("+ Cena")
        btn_tag_scene.setObjectName("BatchTagBtn")
        btn_tag_scene.setFixedHeight(24)
        btn_tag_scene.setCursor(QtCore.Qt.PointingHandCursor)
        btn_tag_scene.clicked.connect(lambda: self.insert_filename_tag("{cena}"))

        btn_tag_cam = QtWidgets.QPushButton("+ Câmera")
        btn_tag_cam.setObjectName("BatchTagBtn")
        btn_tag_cam.setFixedHeight(24)
        btn_tag_cam.setCursor(QtCore.Qt.PointingHandCursor)
        btn_tag_cam.clicked.connect(lambda: self.insert_filename_tag("{camera}"))

        btn_tag_num = QtWidgets.QPushButton("+ Número")
        btn_tag_num.setObjectName("BatchTagBtn")
        btn_tag_num.setFixedHeight(24)
        btn_tag_num.setCursor(QtCore.Qt.PointingHandCursor)
        btn_tag_num.clicked.connect(lambda: self.insert_filename_tag("{num}"))

        btn_tag_clear = QtWidgets.QPushButton("Limpar")
        btn_tag_clear.setObjectName("BatchLinkBtn")
        btn_tag_clear.setCursor(QtCore.Qt.PointingHandCursor)
        btn_tag_clear.clicked.connect(self.filename_edit.clear)

        tags_row.addWidget(btn_tag_scene)
        tags_row.addWidget(btn_tag_cam)
        tags_row.addWidget(btn_tag_num)
        tags_row.addSpacing(6)
        tags_row.addWidget(btn_tag_clear)
        tags_row.addStretch()
        left_layout.addLayout(tags_row)

        # Sufixos de câmera e max
        suffix_row = QtWidgets.QHBoxLayout()
        suffix_row.setSpacing(12)

        self.chk_add_cam_suffix = QtWidgets.QCheckBox("Sufixo com câmera (_[Câmera])")
        self.chk_add_cam_suffix.setChecked(True)
        self.chk_add_cam_suffix.setStyleSheet("font-size: 11.5px; color: #E6E8EA;")
        self.chk_add_cam_suffix.toggled.connect(self.update_filename_preview)
        suffix_row.addWidget(self.chk_add_cam_suffix)

        self.chk_add_max_prefix = QtWidgets.QCheckBox("Prefixo .max")
        self.chk_add_max_prefix.setChecked(False)
        self.chk_add_max_prefix.setStyleSheet("font-size: 11.5px; color: #8B9399;")
        self.chk_add_max_prefix.toggled.connect(self.update_filename_preview)
        suffix_row.addWidget(self.chk_add_max_prefix)
        suffix_row.addStretch()
        left_layout.addLayout(suffix_row)

        # Sufixo numérico
        num_row = QtWidgets.QHBoxLayout()
        num_row.setSpacing(8)

        self.chk_add_num_suffix = QtWidgets.QCheckBox("Sufixo numérico")
        self.chk_add_num_suffix.setChecked(False)
        self.chk_add_num_suffix.setStyleSheet("font-size: 11.5px; color: #8B9399;")
        self.chk_add_num_suffix.toggled.connect(self.on_num_suffix_toggled)
        num_row.addWidget(self.chk_add_num_suffix)

        lbl_start = QtWidgets.QLabel("Iniciar em")
        lbl_start.setStyleSheet("font-size: 11px; color: #7D868D;")
        num_row.addWidget(lbl_start)

        self.spin_num_start = QtWidgets.QSpinBox()
        self.spin_num_start.setObjectName("BatchSpinBox")
        self.spin_num_start.setRange(0, 99999)
        self.spin_num_start.setValue(1)
        self.spin_num_start.setFixedWidth(52)
        self.spin_num_start.setFixedHeight(24)
        self.spin_num_start.setAlignment(QtCore.Qt.AlignCenter)
        self.spin_num_start.valueChanged.connect(self.update_filename_preview)
        num_row.addWidget(self.spin_num_start)

        lbl_digits = QtWidgets.QLabel("Dígitos")
        lbl_digits.setStyleSheet("font-size: 11px; color: #7D868D;")
        num_row.addWidget(lbl_digits)

        self.combo_num_digits = QtWidgets.QComboBox()
        self.combo_num_digits.setObjectName("BatchComboBox")
        self.combo_num_digits.setFixedHeight(24)
        self.combo_num_digits.addItem("2 dígitos", 2)
        self.combo_num_digits.addItem("3 dígitos", 3)
        self.combo_num_digits.addItem("4 dígitos", 4)
        self.combo_num_digits.addItem("1 dígito", 1)
        self.combo_num_digits.currentIndexChanged.connect(self.update_filename_preview)
        num_row.addWidget(self.combo_num_digits)

        num_row.addStretch()
        left_layout.addLayout(num_row)

        # PRÉVIA
        prev_box = QtWidgets.QVBoxLayout()
        prev_box.setSpacing(2)
        lbl_prev_title = QtWidgets.QLabel("PRÉVIA")
        lbl_prev_title.setStyleSheet("font-size: 10px; font-weight: 600; color: #8B9399; letter-spacing: 1px;")
        prev_box.addWidget(lbl_prev_title)

        self.lbl_name_preview = QtWidgets.QLabel("00_Fachada_Rider_Ipanema_00_Fachada_Rider_Ipanema.jpg")
        self.lbl_name_preview.setStyleSheet(f"color: {self.accent_color}; font-size: 12px; font-weight: 500;")
        self.lbl_name_preview.setWordWrap(True)
        prev_box.addWidget(self.lbl_name_preview)
        left_layout.addLayout(prev_box)

        left_layout.addStretch()
        body_layout.addWidget(left_col, stretch=1)

        # =============================================================
        # COLUNA DA DIREITA (IMAGEM, CRITÉRIOS DE PARADA & FILA)
        # =============================================================
        right_col = QtWidgets.QWidget()
        right_layout = QtWidgets.QVBoxLayout(right_col)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(10)

        # SEÇÃO 3: IMAGEM
        sec3_lbl = QtWidgets.QLabel("IMAGEM")
        sec3_lbl.setStyleSheet("font-size: 10.5px; font-weight: 600; color: #8B9399; letter-spacing: 1px;")
        right_layout.addWidget(sec3_lbl)

        img_row = QtWidgets.QHBoxLayout()
        img_row.setSpacing(8)

        self.combo_res_scale = QtWidgets.QComboBox()
        self.combo_res_scale.setObjectName("BatchComboBox")
        self.combo_res_scale.setFixedHeight(28)
        self.combo_res_scale.addItem("100% · resolução original da cena", 1.0)
        self.combo_res_scale.addItem("50% (0.5x Menor)", 0.5)
        self.combo_res_scale.addItem("125% (1.25x Maior)", 1.25)
        self.combo_res_scale.addItem("150% (1.5x Maior)", 1.5)
        self.combo_res_scale.addItem("200% (2.0x Maior - Ex: 4K UHD)", 2.0)
        self.combo_res_scale.addItem("250% (2.5x Maior)", 2.5)
        self.combo_res_scale.addItem("300% (3.0x Maior)", 3.0)
        self.combo_res_scale.addItem("400% (4.0x Maior - Ex: 8K)", 4.0)
        self.combo_res_scale.addItem("Personalizado (Largura x Altura Fixa)", -1.0)
        self.combo_res_scale.setCurrentIndex(0)
        self.combo_res_scale.currentIndexChanged.connect(self.on_res_scale_changed)
        img_row.addWidget(self.combo_res_scale, stretch=1)

        self.fmt_combo = QtWidgets.QComboBox()
        self.fmt_combo.setObjectName("BatchComboBox")
        self.fmt_combo.setFixedHeight(28)
        self.fmt_combo.setFixedWidth(75)
        self.fmt_combo.addItems([".jpg", ".png", ".tif", ".cxr"])
        self.fmt_combo.currentIndexChanged.connect(self.update_filename_preview)
        img_row.addWidget(self.fmt_combo)

        right_layout.addLayout(img_row)

        self.lbl_res_calc = QtWidgets.QLabel("100% mantém a resolução exata configurada em cada cena.")
        self.lbl_res_calc.setStyleSheet("font-size: 10.5px; color: #7D868D;")
        right_layout.addWidget(self.lbl_res_calc)

        self.custom_res_widget = QtWidgets.QWidget()
        custom_res_layout = QtWidgets.QHBoxLayout(self.custom_res_widget)
        custom_res_layout.setContentsMargins(0, 0, 0, 0)
        custom_res_layout.addWidget(QtWidgets.QLabel("Largura:"))
        self.spin_custom_w = QtWidgets.QSpinBox()
        self.spin_custom_w.setObjectName("BatchSpinBox")
        self.spin_custom_w.setRange(320, 16384)
        self.spin_custom_w.setValue(3840)
        self.spin_custom_w.setSuffix(" px")
        custom_res_layout.addWidget(self.spin_custom_w)

        custom_res_layout.addWidget(QtWidgets.QLabel("Altura:"))
        self.spin_custom_h = QtWidgets.QSpinBox()
        self.spin_custom_h.setObjectName("BatchSpinBox")
        self.spin_custom_h.setRange(240, 16384)
        self.spin_custom_h.setValue(2160)
        self.spin_custom_h.setSuffix(" px")
        custom_res_layout.addWidget(self.spin_custom_h)
        custom_res_layout.addStretch()
        self.custom_res_widget.setVisible(False)
        right_layout.addWidget(self.custom_res_widget)

        # SEÇÃO 4: CRITÉRIOS DE PARADA · CORONA + CHIPS
        crit_header = QtWidgets.QHBoxLayout()
        crit_title = QtWidgets.QLabel("CRITÉRIOS DE PARADA · CORONA")
        crit_title.setStyleSheet("font-size: 10.5px; font-weight: 600; color: #8B9399; letter-spacing: 1px;")
        crit_header.addWidget(crit_title)
        crit_header.addStretch()

        self.btn_preset_draft = QtWidgets.QPushButton("Rascunho")
        self.btn_preset_draft.setObjectName("CriteriaChip")
        self.btn_preset_draft.setFixedSize(62, 22)
        self.btn_preset_draft.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_preset_draft.clicked.connect(lambda: self.apply_criteria_preset("draft"))

        self.btn_preset_default = QtWidgets.QPushButton("Padrão")
        self.btn_preset_default.setObjectName("CriteriaChip")
        self.btn_preset_default.setProperty("active", "true")
        self.btn_preset_default.setFixedSize(54, 22)
        self.btn_preset_default.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_preset_default.clicked.connect(lambda: self.apply_criteria_preset("default"))

        self.btn_preset_final = QtWidgets.QPushButton("Final")
        self.btn_preset_final.setObjectName("CriteriaChip")
        self.btn_preset_final.setFixedSize(50, 22)
        self.btn_preset_final.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_preset_final.clicked.connect(lambda: self.apply_criteria_preset("final"))

        crit_header.addWidget(self.btn_preset_draft)
        crit_header.addWidget(self.btn_preset_default)
        crit_header.addWidget(self.btn_preset_final)
        right_layout.addLayout(crit_header)

        # Noise Limit
        noise_row = QtWidgets.QHBoxLayout()
        self.chk_noise = QtWidgets.QCheckBox("Limite de Noise Level (%)")
        self.chk_noise.setChecked(True)
        self.chk_noise.setStyleSheet("font-size: 12px; color: #E6E8EA;")
        self.spin_noise = QtWidgets.QDoubleSpinBox()
        self.spin_noise.setObjectName("BatchSpinBox")
        self.spin_noise.setRange(0.1, 20.0)
        self.spin_noise.setSingleStep(0.5)
        self.spin_noise.setValue(6.0)
        self.spin_noise.setSuffix(" %")
        self.spin_noise.setFixedWidth(80)
        self.spin_noise.setFixedHeight(24)
        self.spin_noise.setAlignment(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)
        self.chk_noise.toggled.connect(self.spin_noise.setEnabled)
        noise_row.addWidget(self.chk_noise)
        noise_row.addStretch()
        noise_row.addWidget(self.spin_noise)
        right_layout.addLayout(noise_row)

        # Passes Limit
        passes_row = QtWidgets.QHBoxLayout()
        self.chk_passes = QtWidgets.QCheckBox("Limite de passes")
        self.chk_passes.setChecked(False)
        self.chk_passes.setStyleSheet("font-size: 12px; color: #8B9399;")
        self.spin_passes = QtWidgets.QSpinBox()
        self.spin_passes.setObjectName("BatchSpinBox")
        self.spin_passes.setRange(1, 10000)
        self.spin_passes.setSingleStep(10)
        self.spin_passes.setValue(100)
        self.spin_passes.setSuffix(" passes")
        self.spin_passes.setFixedWidth(90)
        self.spin_passes.setFixedHeight(24)
        self.spin_passes.setAlignment(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)
        self.spin_passes.setEnabled(False)
        self.chk_passes.toggled.connect(self.spin_passes.setEnabled)
        passes_row.addWidget(self.chk_passes)
        passes_row.addStretch()
        passes_row.addWidget(self.spin_passes)
        right_layout.addLayout(passes_row)

        # Time Limit
        time_row = QtWidgets.QHBoxLayout()
        self.chk_time = QtWidgets.QCheckBox("Limite de tempo por cena")
        self.chk_time.setChecked(False)
        self.chk_time.setStyleSheet("font-size: 12px; color: #8B9399;")
        self.spin_time = QtWidgets.QSpinBox()
        self.spin_time.setObjectName("BatchSpinBox")
        self.spin_time.setRange(1, 1440)
        self.spin_time.setSingleStep(5)
        self.spin_time.setValue(15)
        self.spin_time.setSuffix(" minutos")
        self.spin_time.setFixedWidth(90)
        self.spin_time.setFixedHeight(24)
        self.spin_time.setAlignment(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)
        self.spin_time.setEnabled(False)
        self.chk_time.toggled.connect(self.spin_time.setEnabled)
        self.spin_time.valueChanged.connect(self.update_footer_estimate)
        time_row.addWidget(self.chk_time)
        time_row.addStretch()
        time_row.addWidget(self.spin_time)
        right_layout.addLayout(time_row)

        lbl_corona_hint = QtWidgets.QLabel("O Corona encerra o render quando o primeiro limite ativo for atingido.")
        lbl_corona_hint.setStyleSheet("font-size: 10.5px; color: #7D868D;")
        right_layout.addWidget(lbl_corona_hint)

        sep_right = QtWidgets.QFrame()
        sep_right.setFrameShape(QtWidgets.QFrame.HLine)
        sep_right.setFixedHeight(1)
        sep_right.setStyleSheet("background-color: rgba(255, 255, 255, 0.06); border: none; margin: 4px 0;")
        right_layout.addWidget(sep_right)

        # SEÇÃO 5: FILA
        queue_header = QtWidgets.QHBoxLayout()
        lbl_fila = QtWidgets.QLabel("FILA")
        lbl_fila.setStyleSheet("font-size: 10.5px; font-weight: 600; color: #8B9399; letter-spacing: 1px;")
        queue_header.addWidget(lbl_fila)
        queue_header.addStretch()

        self.lbl_fila_count = QtWidgets.QLabel(f"{len(self.scenes)} cenas")
        self.lbl_fila_count.setStyleSheet("font-size: 11px; color: #7D868D;")
        queue_header.addWidget(self.lbl_fila_count)
        right_layout.addLayout(queue_header)

        # Tabela da Fila (Painel #14171A)
        self.table_queue = QtWidgets.QTableWidget(len(self.scenes), 4)
        self.table_queue.setObjectName("BatchQueueTable")
        self.table_queue.setHorizontalHeaderLabels(["#", "Objeto / Cena", "Resolução", "Status"])
        self.table_queue.horizontalHeader().setVisible(False)
        self.table_queue.verticalHeader().setVisible(False)
        self.table_queue.setShowGrid(False)
        self.table_queue.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        self.table_queue.setSelectionMode(QtWidgets.QAbstractItemView.NoSelection)
        self.table_queue.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.table_queue.setFocusPolicy(QtCore.Qt.NoFocus)

        self.table_queue.setColumnWidth(0, 32)
        self.table_queue.horizontalHeader().setSectionResizeMode(1, QtWidgets.QHeaderView.Stretch)
        self.table_queue.setColumnWidth(2, 95)
        self.table_queue.setColumnWidth(3, 85)

        self.populate_queue_table()
        right_layout.addWidget(self.table_queue, stretch=1)

        body_layout.addWidget(right_col, stretch=1)
        main_layout.addWidget(body_widget, stretch=1)

        # -------------------------------------------------------------
        # 3. RODAPÉ (PROGRESSO, STATUS E BOTÕES)
        # -------------------------------------------------------------
        prog_row = QtWidgets.QHBoxLayout()
        prog_row.setContentsMargins(20, 0, 20, 4)
        prog_row.setSpacing(10)

        self.progress_bar = QtWidgets.QProgressBar()
        self.progress_bar.setObjectName("BatchProgressBar")
        self.progress_bar.setFixedHeight(4)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setMaximum(max(1, len(self.scenes)))
        self.progress_bar.setValue(0)
        prog_row.addWidget(self.progress_bar, stretch=1)

        self.lbl_prog_pct = QtWidgets.QLabel("0%")
        self.lbl_prog_pct.setObjectName("BatchProgPct")
        self.lbl_prog_pct.setStyleSheet("font-size: 11px; color: #7D868D; font-weight: 500;")
        prog_row.addWidget(self.lbl_prog_pct)
        main_layout.addLayout(prog_row)

        sep_footer = QtWidgets.QFrame()
        sep_footer.setFrameShape(QtWidgets.QFrame.HLine)
        sep_footer.setFixedHeight(1)
        sep_footer.setStyleSheet("background-color: rgba(255, 255, 255, 0.06); border: none;")
        main_layout.addWidget(sep_footer)

        footer_widget = QtWidgets.QWidget()
        footer_widget.setFixedHeight(48)
        footer_layout = QtWidgets.QHBoxLayout(footer_widget)
        footer_layout.setContentsMargins(20, 0, 20, 0)
        footer_layout.setSpacing(10)

        self.status_lbl = QtWidgets.QLabel()
        self.status_lbl.setObjectName("BatchFooterStatus")
        self.status_lbl.setStyleSheet("font-size: 11px; color: #8B9399;")
        self.update_footer_estimate()
        footer_layout.addWidget(self.status_lbl, stretch=1)

        self.btn_close = QtWidgets.QPushButton("Fechar")
        self.btn_close.setObjectName("BatchFooterBtn")
        self.btn_close.setFixedHeight(34)
        self.btn_close.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_close.clicked.connect(self.close)

        self.btn_cancel_render = QtWidgets.QPushButton("⊘ Cancelar")
        self.btn_cancel_render.setObjectName("BatchFooterBtn")
        self.btn_cancel_render.setFixedHeight(34)
        self.btn_cancel_render.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_cancel_render.setEnabled(False)
        self.btn_cancel_render.clicked.connect(self.request_cancel)

        self.btn_start = QtWidgets.QPushButton("▷ Iniciar batch")
        self.btn_start.setObjectName("BatchStartBtn")
        self.btn_start.setFixedHeight(34)
        self.btn_start.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_start.clicked.connect(self.start_batch_render)

        footer_layout.addWidget(self.btn_close)
        footer_layout.addWidget(self.btn_cancel_render)
        footer_layout.addWidget(self.btn_start)
        main_layout.addWidget(footer_widget)

        self.init_corona_defaults()
        self.update_filename_preview()
        self.apply_dialog_stylesheet()

    def mousePressEvent(self, event):
        if event.button() == QtCore.Qt.LeftButton and event.pos().y() <= 46:
            self._drag_pos = event.globalPos() - self.frameGeometry().topLeft()
            event.accept()
        else:
            super(BatchRenderDialog, self).mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if getattr(self, "_drag_pos", None) and event.buttons() == QtCore.Qt.LeftButton:
            self.move(event.globalPos() - self._drag_pos)
            event.accept()
        else:
            super(BatchRenderDialog, self).mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        self._drag_pos = None
        super(BatchRenderDialog, self).mouseReleaseEvent(event)

    def apply_criteria_preset(self, preset):
        self.btn_preset_draft.setProperty("active", "true" if preset == "draft" else "false")
        self.btn_preset_default.setProperty("active", "true" if preset == "default" else "false")
        self.btn_preset_final.setProperty("active", "true" if preset == "final" else "false")
        for b in [self.btn_preset_draft, self.btn_preset_default, self.btn_preset_final]:
            b.style().unpolish(b)
            b.style().polish(b)

        if preset == "draft":
            self.chk_noise.setChecked(True)
            self.spin_noise.setValue(6.0)
            self.chk_passes.setChecked(False)
            self.spin_passes.setValue(50)
            self.chk_time.setChecked(False)
            self.spin_time.setValue(5)
        elif preset == "default":
            self.chk_noise.setChecked(True)
            self.spin_noise.setValue(3.0)
            self.chk_passes.setChecked(False)
            self.spin_passes.setValue(100)
            self.chk_time.setChecked(False)
            self.spin_time.setValue(15)
        elif preset == "final":
            self.chk_noise.setChecked(True)
            self.spin_noise.setValue(1.5)
            self.chk_passes.setChecked(False)
            self.spin_passes.setValue(250)
            self.chk_time.setChecked(False)
            self.spin_time.setValue(45)
        self.update_footer_estimate()

    def update_footer_estimate(self):
        count = len(self.scenes)
        mins_per_scene = self.spin_time.value() if self.chk_time.isChecked() else 15
        total_mins = count * mins_per_scene
        h = total_mins // 60
        m = total_mins % 60
        time_str = f"{h} h {m:02d}" if h > 0 else f"{m} min"
        self.status_lbl.setText(
            f"Pronto para iniciar · {count} cenas na fila · tempo máximo estimado {time_str} ({count} × {mins_per_scene} min)"
        )

    def populate_queue_table(self):
        for idx, scene in enumerate(self.scenes):
            sname = scene.get("name", f"Cena_{idx+1}")
            res = scene.get("resolution", {})
            w = res.get("width", 1920)
            h = res.get("height", 1080)

            item_num = QtWidgets.QTableWidgetItem(str(idx + 1))
            item_num.setTextAlignment(QtCore.Qt.AlignCenter)
            item_num.setForeground(QtGui.QColor("#7D868D"))

            item_name = QtWidgets.QTableWidgetItem(sname)
            item_name.setForeground(QtGui.QColor("#E6E8EA"))

            item_res = QtWidgets.QTableWidgetItem(f"{w} × {h}")
            item_res.setTextAlignment(QtCore.Qt.AlignCenter)
            item_res.setForeground(QtGui.QColor("#8B9399"))

            item_status = QtWidgets.QTableWidgetItem("Pendente")
            item_status.setTextAlignment(QtCore.Qt.AlignCenter)
            item_status.setForeground(QtGui.QColor("#7D868D"))

            self.table_queue.setItem(idx, 0, item_num)
            self.table_queue.setItem(idx, 1, item_name)
            self.table_queue.setItem(idx, 2, item_res)
            self.table_queue.setItem(idx, 3, item_status)
            self.table_queue.setRowHeight(idx, 28)

    def apply_dialog_stylesheet(self):
        acc = getattr(self, "accent_color", "#3FB8AF")
        qss = f"""
            QDialog#BatchRenderDialog {{
                background-color: #0F1113;
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 10px;
                color: #E6E8EA;
                font-family: 'Segoe UI', 'Inter', -apple-system, Roboto, sans-serif;
            }}
            #BatchHeaderWidget {{
                background-color: #0F1113;
                border-top-left-radius: 10px;
                border-top-right-radius: 10px;
            }}
            #WinCloseBtn {{
                background-color: transparent;
                border: none;
                border-radius: 6px;
                color: #8B9399;
                font-size: 13px;
                font-weight: 500;
            }}
            #WinCloseBtn:hover {{
                background-color: #EF4444;
                color: #ffffff;
            }}
            QLineEdit#BatchPathEdit, QLineEdit#BatchTemplateEdit {{
                background-color: #1C2024;
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 7px;
                color: #E6E8EA;
                font-size: 11.5px;
                padding: 3px 8px;
            }}
            QLineEdit#BatchPathEdit:focus, QLineEdit#BatchTemplateEdit:focus {{
                border-color: {acc};
            }}
            QPushButton#BatchSecondaryBtn {{
                background-color: #1C2024;
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 7px;
                color: #8B9399;
                font-size: 11.5px;
                font-weight: 500;
                padding: 3px 12px;
            }}
            QPushButton#BatchSecondaryBtn:hover {{
                background-color: rgba(255, 255, 255, 0.08);
                color: #E6E8EA;
            }}
            QPushButton#BatchIconBtn {{
                background-color: #1C2024;
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 7px;
            }}
            QPushButton#BatchIconBtn:hover {{
                background-color: rgba(255, 255, 255, 0.08);
            }}
            QPushButton#BatchTagBtn {{
                background-color: #1C2024;
                border: 1px solid rgba(255, 255, 255, 0.06);
                border-radius: 6px;
                color: #8B9399;
                font-size: 11px;
                font-weight: 500;
                padding: 2px 8px;
            }}
            QPushButton#BatchTagBtn:hover {{
                background-color: rgba(255, 255, 255, 0.08);
                color: #E6E8EA;
            }}
            QPushButton#BatchLinkBtn {{
                background: transparent;
                border: none;
                color: {acc};
                font-size: 11px;
                font-weight: 500;
                padding: 2px 4px;
            }}
            QPushButton#BatchLinkBtn:hover {{
                text-decoration: underline;
            }}
            QComboBox#BatchComboBox, QSpinBox#BatchSpinBox, QDoubleSpinBox#BatchSpinBox {{
                background-color: #1C2024;
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 6px;
                color: #E6E8EA;
                font-size: 11.5px;
                padding: 2px 6px;
            }}
            QComboBox#BatchComboBox:focus, QSpinBox#BatchSpinBox:focus, QDoubleSpinBox#BatchSpinBox:focus {{
                border-color: {acc};
            }}
            QPushButton#CriteriaChip {{
                background-color: #1C2024;
                border: 1px solid rgba(255, 255, 255, 0.06);
                border-radius: 6px;
                color: #8B9399;
                font-size: 11px;
                font-weight: 500;
            }}
            QPushButton#CriteriaChip:hover {{
                background-color: rgba(255, 255, 255, 0.08);
                color: #E6E8EA;
            }}
            QPushButton#CriteriaChip[active="true"] {{
                background-color: {acc};
                border: 1px solid {acc};
                color: #08201E;
                font-weight: 700;
            }}
            QTableWidget#BatchQueueTable {{
                background-color: #14171A;
                border: 1px solid rgba(255, 255, 255, 0.06);
                border-radius: 8px;
                color: #E6E8EA;
                font-size: 11.5px;
                padding: 4px;
            }}
            QTableWidget#BatchQueueTable::item {{
                padding: 4px;
                border-bottom: 1px solid rgba(255, 255, 255, 0.03);
            }}
            QProgressBar#BatchProgressBar {{
                background-color: rgba(255, 255, 255, 0.08);
                border: none;
                border-radius: 2px;
            }}
            QProgressBar#BatchProgressBar::chunk {{
                background-color: {acc};
                border-radius: 2px;
            }}
            QPushButton#BatchFooterBtn {{
                background-color: #1C2024;
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 8px;
                color: #8B9399;
                font-size: 12px;
                font-weight: 500;
                padding: 4px 16px;
            }}
            QPushButton#BatchFooterBtn:hover {{
                background-color: rgba(255, 255, 255, 0.08);
                color: #E6E8EA;
            }}
            QPushButton#BatchStartBtn {{
                background-color: {acc};
                border: none;
                border-radius: 8px;
                color: #08201E;
                font-size: 12px;
                font-weight: 700;
                padding: 4px 20px;
            }}
            QPushButton#BatchStartBtn:hover {{
                background-color: #4cd4c7;
            }}
            QCheckBox {{
                spacing: 8px;
            }}
            QCheckBox::indicator {{
                width: 16px;
                height: 16px;
                border-radius: 4px;
                border: 1px solid rgba(255, 255, 255, 0.15);
                background-color: #1C2024;
            }}
            QCheckBox::indicator:hover {{
                border-color: {acc};
            }}
            QCheckBox::indicator:checked {{
                background-color: {acc};
                border-color: {acc};
            }}
        """
        self.setStyleSheet(qss)

    def init_corona_defaults(self):
        """Lê os limites atuais do Corona Renderer da cena e preenche os controles."""
        try:
            corona = rt.renderers.current
            if "Corona" in str(rt.classOf(corona)):
                target_err = float(getattr(corona, "adaptivity_targetError", 3.0))
                pass_lim = int(getattr(corona, "progressive_passLimit", 0))
                time_lim_ms = int(getattr(corona, "progressive_timeLimit", 0))

                if target_err > 0:
                    self.chk_noise.setChecked(True)
                    self.spin_noise.setValue(target_err)
                else:
                    self.chk_noise.setChecked(False)

                if pass_lim > 0:
                    self.chk_passes.setChecked(True)
                    self.spin_passes.setValue(pass_lim)
                    self.spin_passes.setEnabled(True)

                if time_lim_ms > 0:
                    self.chk_time.setChecked(True)
                    mins = max(1, int(round(time_lim_ms / 60000.0)))
                    self.spin_time.setValue(mins)
                    self.spin_time.setEnabled(True)
        except Exception as e:
            print(f"[Batch] Erro ao carregar defaults do Corona: {e}")

    def on_res_scale_changed(self, idx):
        scale = self.combo_res_scale.currentData()
        is_custom = (scale == -1.0)
        self.custom_res_widget.setVisible(is_custom)
        if is_custom:
            self.lbl_res_calc.setText("Resolução fixa personalizada para todas as cenas.")
        elif scale == 1.0:
            self.lbl_res_calc.setText("Escala de 100%: Mantém a resolução exata configurada em cada cena.")
        else:
            pct = int(round(scale * 100))
            calc_w = int(round(1920 * scale))
            calc_h = int(round(1080 * scale))
            tag = ""
            if scale == 0.5:
                tag = " (Metade / Rascunho Rápido)"
            elif scale == 2.0:
                tag = " (Ex: 1080p ➔ 4K UHD)"
            elif scale == 1.5:
                tag = " (Ex: 1080p ➔ 2.8K)"
            elif scale == 3.0:
                tag = " (Ex: 1080p ➔ 6K)"
            elif scale == 4.0:
                tag = " (Ex: 1080p ➔ 8K)"
            self.lbl_res_calc.setText(f"Escala de {pct}%: {calc_w}x{calc_h}{tag}")

    def browse_folder(self):
        folder = QtWidgets.QFileDialog.getExistingDirectory(self, "Selecionar Pasta de Saída", self.path_edit.text())
        if folder:
            self.path_edit.setText(folder)

    def open_output_folder(self):
        out_dir = self.path_edit.text().strip()
        if out_dir and os.path.exists(out_dir):
            try:
                os.startfile(out_dir)
            except Exception as e:
                QtWidgets.QMessageBox.warning(self, "Erro", f"Não foi possível abrir a pasta: {e}")
        else:
            QtWidgets.QMessageBox.warning(self, "Aviso", "A pasta de saída ainda não existe ou não foi selecionada.")

    def request_cancel(self):
        self.cancel_requested = True
        self.status_lbl.setText("Cancelamento solicitado. Interrompendo render imediatamente...")
        self.btn_cancel_render.setEnabled(False)
        try:
            # Interrompe imediatamente qualquer render ativo no Corona Renderer
            rt.execute("try ( if (isProperty CoronaRenderer #CoronaFp) do ( CoronaRenderer.CoronaFp.stopRender() ) ) catch ()")
        except Exception:
            pass
        try:
            rt.actionMan.executeAction(0, "50032") # Cancel render action
        except Exception:
            pass
        # Cancela buffers de undo pendentes (theHold) que travam cliques na viewport
        try:
            while rt.theHold.Holding():
                rt.theHold.cancel()
        except Exception:
            pass
        # Destrava câmeras que possam ter ficado com transform locks
        try:
            active_cam = rt.viewport.getCamera()
            if active_cam and rt.isValidNode(active_cam):
                rt.setTransformLockFlags(active_cam, rt.Name("none"))
                if hasattr(active_cam, "target") and active_cam.target and rt.isValidNode(active_cam.target):
                    rt.setTransformLockFlags(active_cam.target, rt.Name("none"))
        except Exception:
            pass
        # Restaura modo de seleção, redraw e mensagens nativas
        try:
            rt.setCommandMode(rt.Name("select"))
            rt.enableSceneRedraw()
            rt.completeRedraw()
            rt.windows.processPostedMessages()
        except Exception:
            pass
        QtWidgets.QApplication.processEvents()

    def closeEvent(self, event):
        if self.is_rendering:
            reply = QtWidgets.QMessageBox.question(
                self, "Confirmar",
                "O processamento em lote ainda está em andamento. Deseja cancelar e interromper o render agora?",
                QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No
            )
            if reply == QtWidgets.QMessageBox.Yes:
                self.request_cancel()
                event.accept()
            else:
                event.ignore()
        else:
            event.accept()

    def insert_filename_tag(self, tag):
        """Insere uma tag ({scene}, {camera}, {num}, {maxfile}) na posição atual do cursor."""
        self.filename_edit.insert(tag)
        self.filename_edit.setFocus()
        if hasattr(self, "on_num_suffix_toggled"):
            self.on_num_suffix_toggled(self.chk_add_num_suffix.isChecked())

    def on_num_suffix_toggled(self, checked):
        has_tag = False
        if hasattr(self, "filename_edit"):
            txt = self.filename_edit.text()
            has_tag = any(t in txt for t in ("{num}", "{numero}", "{index}"))
        if hasattr(self, "spin_num_start"):
            self.spin_num_start.setEnabled(checked or has_tag)
        if hasattr(self, "combo_num_digits"):
            self.combo_num_digits.setEnabled(checked or has_tag)
        self.update_filename_preview()

    def get_formatted_filename(self, scene_name, cam_name, ext, is_viewport=False, index=1):
        """
        Gera o nome de arquivo final baseado na nomenclatura configurada pelo usuário.
        Suporta tags ({scene}, {camera}, {num}, {maxfile}), sufixo de câmera e sufixo de ordem numérica.
        Exemplo: [Cozinha]_[Cam01]_01.jpg ou nomenclatura customizada.
        """
        user_text = self.filename_edit.text().strip()
        max_name = rt.maxFileName if hasattr(rt, "maxFileName") else ""
        max_base = os.path.splitext(max_name)[0] if max_name else "Scene"

        sname = scene_name if scene_name else "Cena"
        cname = cam_name if cam_name and cam_name != "SemCamera" else ""

        # Formatação do número sequencial
        digits = self.combo_num_digits.currentData() if hasattr(self, "combo_num_digits") and self.combo_num_digits.currentData() else 2
        formatted_num = str(index).zfill(digits)

        # 1. Determina a base do nome e substitui tags
        if not user_text:
            base = sname
        else:
            base = user_text
            base = base.replace("{scene}", sname)
            base = base.replace("{cena}", sname)
            base = base.replace("{camera}", cname)
            base = base.replace("{cam}", cname)
            base = base.replace("{maxfile}", max_base)
            base = base.replace("{num}", formatted_num)
            base = base.replace("{numero}", formatted_num)
            base = base.replace("{index}", formatted_num)

        # 2. Prefixo do arquivo .max se solicitado e se ainda não foi incluído
        if self.chk_add_max_prefix.isChecked() and "{maxfile}" not in user_text and max_base:
            if not base.startswith(max_base):
                base = f"{max_base}_{base}"

        # 3. Sufixo com Nome/Número da Câmera se solicitado e se ainda não foi incluído
        if self.chk_add_cam_suffix.isChecked() and "{camera}" not in user_text and "{cam}" not in user_text:
            if cname:
                base = f"{base}_{cname}"

        # 4. Sufixo Numérico Sequencial automático se solicitado e não inserido manualmente
        has_num_tag = any(t in user_text for t in ("{num}", "{numero}", "{index}"))
        if hasattr(self, "chk_add_num_suffix") and self.chk_add_num_suffix.isChecked() and not has_num_tag:
            base = f"{base}_{formatted_num}"

        # 5. Sufixo _viewport para capturas de safe frame da viewport
        if is_viewport:
            base = f"{base}_viewport"

        # 6. Sanitiza caracteres inválidos no sistema de arquivos do Windows
        for c in '<>:"/\\|?*':
            base = base.replace(c, "_")

        # 7. Extensão com ponto
        clean_ext = ext if ext.startswith(".") else f".{ext}"
        return f"{base}{clean_ext}"

    def update_filename_preview(self):
        """Atualiza o label de prévia em tempo real com os dados da primeira cena da lista."""
        sample_scene = "Cozinha"
        sample_cam = "Cam01"
        if self.scenes and len(self.scenes) > 0:
            s0 = self.scenes[0]
            if isinstance(s0, dict):
                sample_scene = s0.get("name") or sample_scene
                if s0.get("camera") and s0.get("camera") != "SemCamera":
                    sample_cam = s0.get("camera")
            else:
                sample_scene = getattr(s0, "name", sample_scene) or sample_scene
                cam_val = getattr(s0, "camera", getattr(s0, "camera_name", sample_cam))
                if cam_val and cam_val != "SemCamera":
                    sample_cam = cam_val

        fmt = self.fmt_combo.currentText()
        start_num = self.spin_num_start.value() if hasattr(self, "spin_num_start") else 1
        preview_name = self.get_formatted_filename(sample_scene, sample_cam, fmt, is_viewport=False, index=start_num)

        if hasattr(self, "chk_subfolder_per_scene") and self.chk_subfolder_per_scene.isChecked():
            clean_folder = sample_scene
            for c in '<>:"/\\|?*':
                clean_folder = clean_folder.replace(c, "_")
            self.lbl_name_preview.setText(f"{self.tr('batch_preview_label')}: {clean_folder}\\{preview_name}")
        else:
            self.lbl_name_preview.setText(f"{self.tr('batch_preview_label')}: {preview_name}")

    def ensure_render_helpers(self):
        """Garante que a função de renderização síncrona esteja registrada no MAXScript com Corona VFB oficial e Janela de Status."""
        mxs_code = """
        global sceneFlowExecuteRender
        fn sceneFlowExecuteRender camNode outPath showVfb =
        (
            rendSaveFile = true
            rendOutputFilename = outPath

            -- Configuração para TIF (.tif): 16-bit e 300 DPI
            try (
                local isTif = (findString (toLower outPath) ".tif") != undefined or (findString (toLower outPath) ".tiff") != undefined
                if isTif do (
                    tif.setType #color16
                    tif.setCompression #lzw
                    tif.setDPI 300
                )
            ) catch ()

            -- Se for Corona, configura o destino do frame buffer para o Corona VFB (vfb_type = 4)
            local isCorona = (classOf renderers.current == Corona)
            if isCorona do (
                try (
                    renderers.current.vfb_type = 4
                ) catch ()
            )

            -- rendShowVFB e vfb:true permitem que o Corona VFB receba e desenhe o render em tempo real.
            -- Como vfb_type é 4 (Corona VFB), a janela aberta é o Corona VFB e não o VFB cinza nativo.
            rendShowVFB = (showVfb == true)
            rendQuiet = false

            -- Abre o Corona Frame Buffer (VFB) oficial se showVfb for verdadeiro
            if showVfb do (
                try (
                    if (isProperty CoronaRenderer #CoronaFp) do (
                        CoronaRenderer.CoronaFp.showVfb true
                    )
                ) catch ()
            )

            local bmp = undefined
            try (
                if camNode != undefined and isValidNode camNode then (
                    bmp = render camera:camNode outputFile:outPath vfb:showVfb progressDialog:true quiet:false
                ) else (
                    bmp = render outputFile:outPath vfb:showVfb progressDialog:true quiet:false
                )
            ) catch (
                -- Se o render foi cancelado pelo usuario (Esc ou Stop no VFB), para imediatamente o Corona
                try ( if (isProperty CoronaRenderer #CoronaFp) do ( CoronaRenderer.CoronaFp.stopRender() ) ) catch ()
                return false
            )

            -- Garante que o Corona VFB permaneça visível após o render
            if showVfb do (
                try (
                    if (isProperty CoronaRenderer #CoronaFp) do (
                        CoronaRenderer.CoronaFp.showVfb true
                    )
                ) catch ()
            )

            if bmp != undefined do (
                try ( save bmp; close bmp ) catch ()
            )
            -- Se for Corona e o arquivo for .cxr ou não foi salvo ainda pelo render, tenta dumpVfb
            if not (doesFileExist outPath) do (
                try (
                    local isCxr = (findString (toLower outPath) ".cxr") != undefined
                    if isCxr and (isProperty CoronaRenderer #CoronaFp) do (
                        CoronaRenderer.CoronaFp.dumpVfb outPath
                    )
                ) catch ()
            )
            doesFileExist outPath
        )
        """
        try:
            rt.execute(mxs_code)
        except Exception as e:
            print(f"[Batch] Erro ao registrar render helper: {e}")

    def capture_viewport_safe_frame(self, target_w, target_h, out_file, cam_name=None):
        """
        Captura a viewport recortando estritamente dentro do Safe Frame
        (sem bordas pretas, textos ou gizmos de viewport)
        e salva no formato e resolução exatos solicitados.
        Garante troca de câmera e sincronização total com o DirectX/Nitrous do 3ds Max.
        """
        temp_raw = ""
        try:
            # 1. Se cam_name foi fornecido, assegura que a viewport está na câmera correta
            if cam_name and cam_name != "SemCamera":
                cam_node = rt.getNodeByName(cam_name)
                if cam_node and not rt.isKindOf(cam_node, rt.Targetobject):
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
                    rt.viewport.setCamera(cam_node)

            tw = int(target_w) if target_w and int(target_w) > 0 else 1920
            th = int(target_h) if target_h and int(target_h) > 0 else 1080

            # 2. Configura resolução do render e ativa Safe Frame
            rt.renderWidth = tw
            rt.renderHeight = th
            rt.renderPixelAspect = 1.0
            rt.displaySafeFrames = True

            # 3. Força redesenho completo e processamento de mensagens nativas Win32 e Qt
            rt.completeRedraw()
            try:
                rt.windows.processPostedMessages()
            except Exception:
                pass
            QtWidgets.QApplication.processEvents()

            # Pequena pausa essencial para o swapchain do DirectX/Nitrous transferir o frame para o buffer
            time.sleep(0.08)

            vp_dib = rt.gw.getViewportDib()
            if not vp_dib:
                return False

            temp_raw = os.path.join(tempfile.gettempdir(), f"sf_vp_{int(time.time()*1000)}.jpg")
            vp_dib.filename = temp_raw
            try:
                rt.save(vp_dib)
            except Exception:
                clean_p = temp_raw.replace("\\", "/")
                rt.execute(f'save (getNamedItem "{clean_p}")')
            try:
                rt.close(vp_dib)
            except Exception:
                pass

            if not os.path.exists(temp_raw):
                return False

            img = QtGui.QImage(temp_raw)
            if img.isNull():
                return False

            vw = img.width()
            vh = img.height()
            tw = int(target_w) if target_w and int(target_w) > 0 else 1920
            th = int(target_h) if target_h and int(target_h) > 0 else 1080

            target_aspect = float(tw) / float(th)
            vp_aspect = float(vw) / float(vh)

            if vp_aspect < target_aspect:
                # Viewport mais estreita: safe frame preenche a largura
                sf_w = float(vw)
                sf_h = float(vw) / target_aspect
                sf_x = 0.0
                sf_y = (float(vh) - sf_h) / 2.0
            else:
                # Viewport mais larga: safe frame preenche a altura
                sf_h = float(vh)
                sf_w = float(vh) * target_aspect
                sf_x = (float(vw) - sf_w) / 2.0
                sf_y = 0.0

            # Inset de 1 pixel para remover a linha amarela da borda do safe frame
            crop_x = max(0, int(round(sf_x)) + 1)
            crop_y = max(0, int(round(sf_y)) + 1)
            crop_w = max(1, int(round(sf_w)) - 2)
            crop_h = max(1, int(round(sf_h)) - 2)

            cropped = img.copy(crop_x, crop_y, crop_w, crop_h)
            scaled = cropped.scaled(tw, th, QtCore.Qt.IgnoreAspectRatio, QtCore.Qt.SmoothTransformation)

            ext = os.path.splitext(out_file)[1].lower()
            if ext == ".png":
                fmt_type = "PNG"
                quality = -1
            elif ext in [".tif", ".tiff"]:
                fmt_type = "TIFF"
                quality = -1
            else:
                fmt_type = "JPG"
                quality = 95
            return scaled.save(out_file, fmt_type, quality)
        except Exception as e:
            print(f"[Batch] Erro ao capturar viewport safe frame: {e}")
            return False
        finally:
            if temp_raw and os.path.exists(temp_raw):
                try:
                    os.remove(temp_raw)
                except Exception:
                    pass

    def start_batch_render(self):
        out_dir = self.path_edit.text().strip()
        if not out_dir:
            QtWidgets.QMessageBox.warning(self, "Aviso", "Por favor, selecione uma pasta de saída válida.")
            return

        try:
            os.makedirs(out_dir, exist_ok=True)
        except Exception as e:
            QtWidgets.QMessageBox.warning(self, "Aviso", f"Não foi possível acessar ou criar a pasta de saída:\n{e}")
            return

        do_render = self.chk_do_render.isChecked()
        do_show_vfb = self.chk_show_vfb.isChecked() if hasattr(self, "chk_show_vfb") else True
        do_ignore_elements = self.chk_ignore_elements.isChecked() if hasattr(self, "chk_ignore_elements") else False
        do_viewport = self.chk_do_viewport.isChecked()
        do_save_max = self.chk_do_save_max.isChecked()

        if not do_render and not do_viewport and not do_save_max:
            QtWidgets.QMessageBox.warning(
                self, "Aviso",
                "Selecione ao menos uma ação para executar no Batch:\n"
                "- Renderizar Final\n"
                "- Capturar Viewport\n"
                "- Salvar Cena .max"
            )
            return

        corona_renderer = rt.renderers.current
        is_corona = "Corona" in str(rt.classOf(corona_renderer))

        # Validação de segurança para Corona Batch
        if do_render and is_corona:
            if not self.chk_noise.isChecked() and not self.chk_passes.isChecked() and not self.chk_time.isChecked():
                QtWidgets.QMessageBox.warning(
                    self, "Aviso",
                    "Para renderizar com o Corona Renderer em lote, selecione ao menos um limite de parada:\n"
                    "- Noise Level (%)\n"
                    "- Passes\n"
                    "- Tempo Limite (minutos)\n\n"
                    "Sem limites ativos, a primeira cena nunca finalizaria automaticamente."
                )
                return

        self.ensure_render_helpers()

        fmt = self.fmt_combo.currentText()
        self.btn_start.setEnabled(False)
        self.btn_cancel_render.setEnabled(True)
        self.is_rendering = True
        self.cancel_requested = False
        total = len(self.scenes)
        self.progress_bar.setMaximum(total)
        self.progress_bar.setValue(0)

        max_file_name = rt.maxFileName
        if not max_file_name:
            max_file_name = "Scene"
        else:
            max_file_name = os.path.splitext(max_file_name)[0]

        # Gerenciamento de Render Elements (Ignorar Elements se solicitado e backup de paths originais)
        orig_elements_active = True
        orig_element_paths = []
        try:
            rem = rt.maxOps.GetCurRenderElementMgr()
            if rem:
                orig_elements_active = bool(rem.GetElementsActive())
                num_elem = int(rem.NumRenderElements())
                for ei in range(num_elem):
                    orig_element_paths.append(rem.GetRenderElementFilename(ei))
                if do_render and do_ignore_elements:
                    rem.SetElementsActive(False)
        except Exception as e:
            print(f"[Batch] Erro ao verificar Render Elements: {e}")

        # Configura exibição do Frame Buffer (VFB) e Janela de Status
        orig_rend_show_vfb = bool(rt.rendShowVFB) if hasattr(rt, "rendShowVFB") else True
        orig_quiet = bool(rt.rendQuiet) if hasattr(rt, "rendQuiet") else False
        if do_render:
            try:
                # Com vfb_type = 4 (Corona VFB), rendShowVFB = True direciona a saída para o Corona VFB
                if is_corona:
                    try:
                        corona_renderer.vfb_type = 4
                    except Exception:
                        pass
                rt.rendShowVFB = bool(do_show_vfb)
                # Garante que quiet mode permaneça desligado para a mini janela de status (2ª imagem) aparecer obrigatoriamente
                rt.rendQuiet = False
                if do_show_vfb and is_corona:
                    try:
                        corona_fp = getattr(rt, "CoronaRenderer", None)
                        if corona_fp and hasattr(corona_fp, "CoronaFp"):
                            corona_fp.CoronaFp.showVfb(True)
                    except Exception:
                        pass
            except Exception:
                pass

        # Salva e aplica limites do Corona Renderer se o render estiver ativo
        orig_corona = {}
        if do_render and is_corona:
            orig_corona["passLimit"] = getattr(corona_renderer, "progressive_passLimit", 0)
            orig_corona["timeLimit"] = getattr(corona_renderer, "progressive_timeLimit", 0)
            orig_corona["targetError"] = getattr(corona_renderer, "adaptivity_targetError", 0.0)

            # Aplica limites configurados no Batch
            if self.chk_noise.isChecked():
                corona_renderer.adaptivity_targetError = float(self.spin_noise.value())
            else:
                corona_renderer.adaptivity_targetError = 0.0

            if self.chk_passes.isChecked():
                corona_renderer.progressive_passLimit = int(self.spin_passes.value())
            else:
                corona_renderer.progressive_passLimit = 0

            if self.chk_time.isChecked():
                corona_renderer.progressive_timeLimit = int(self.spin_time.value() * 60 * 1000)
            else:
                corona_renderer.progressive_timeLimit = 0

        scale_data = self.combo_res_scale.currentData()
        scale_val = float(scale_data) if scale_data is not None else 1.0

        start_num = self.spin_num_start.value() if hasattr(self, "spin_num_start") else 1
        use_subfolders = hasattr(self, "chk_subfolder_per_scene") and self.chk_subfolder_per_scene.isChecked()

        try:
            for idx, scene in enumerate(self.scenes):
                if self.cancel_requested:
                    self.status_lbl.setText("Operação cancelada pelo usuário.")
                    break

                sname = scene.get("name", f"Cena_{idx+1}")
                cam_name = scene.get("camera", "SemCamera")
                current_num = start_num + idx

                # Determina a pasta de destino desta cena (subpasta individual ou pasta raiz)
                if use_subfolders:
                    clean_folder = sname
                    for c in '<>:"/\\|?*':
                        clean_folder = clean_folder.replace(c, "_")
                    clean_folder = clean_folder.strip() or f"Cena_{idx+1}"
                    scene_out_dir = os.path.join(out_dir, clean_folder)
                    os.makedirs(scene_out_dir, exist_ok=True)
                else:
                    scene_out_dir = out_dir

                self.status_lbl.setText(f"Processando ({idx+1}/{total}): {sname} [{cam_name}]...")
                # Atualiza linha correspondente na tabela da fila
                if hasattr(self, "table_queue"):
                    item_st = self.table_queue.item(idx, 3)
                    if item_st:
                        item_st.setText("Render...")
                        item_st.setForeground(QtGui.QColor(getattr(self, "accent_color", "#3FB8AF")))
                if hasattr(self, "progress_bar"):
                    self.progress_bar.setValue(idx)
                if hasattr(self, "lbl_prog_pct"):
                    pct = int((idx / max(1, total)) * 100)
                    self.lbl_prog_pct.setText(f"{pct}%")

                QtWidgets.QApplication.processEvents()

                # 1. Aplica o setup completo da cena (câmera, sol, layers, overrides, etc.)
                apply_scene_setup(scene, data=getattr(self.parent_ui, "data", None))
                QtWidgets.QApplication.processEvents()

                # 2. Ajusta resolução com escala / tamanho maior se configurado
                res = scene.get("resolution", {})
                base_w = res.get("width", 1920)
                base_h = res.get("height", 1080)
                if scale_val == -1.0: # Personalizado
                    final_w = self.spin_custom_w.value()
                    final_h = self.spin_custom_h.value()
                elif scale_val > 0 and scale_val != 1.0:
                    final_w = int(round(base_w * scale_val))
                    final_h = int(round(base_h * scale_val))
                else:
                    final_w = base_w
                    final_h = base_h

                rt.renderWidth = int(final_w)
                rt.renderHeight = int(final_h)
                rt.renderPixelAspect = 1.0
                rt.redrawViews()
                QtWidgets.QApplication.processEvents()

                # 3. AÇÃO: Captura de Viewport (Safe Frame na Resolução Selecionada)
                if do_viewport:
                    self.status_lbl.setText(f"Capturando Viewport ({idx+1}/{total}): {sname} [{cam_name}] ({final_w}x{final_h})...")
                    QtWidgets.QApplication.processEvents()
                    vp_ext = fmt.lower() if fmt.lower() in [".jpg", ".jpeg", ".png", ".tif"] else ".jpg"
                    vp_file_name = self.get_formatted_filename(sname, cam_name, vp_ext, is_viewport=True, index=current_num)
                    vp_out_path = os.path.join(scene_out_dir, vp_file_name)
                    self.capture_viewport_safe_frame(final_w, final_h, vp_out_path, cam_name=cam_name)

                # 4. AÇÃO: Salvar Cena .max
                if do_save_max:
                    self.status_lbl.setText(f"Salvando cena .max ({idx+1}/{total}): {sname} [{cam_name}]...")
                    QtWidgets.QApplication.processEvents()
                    max_save_name = self.get_formatted_filename(sname, cam_name, ".max", is_viewport=False, index=current_num)
                    max_save_path = os.path.join(scene_out_dir, max_save_name)
                    try:
                        rt.saveMaxFile(max_save_path, clearNeedSaveFlag=False, useNewFile=False, quiet=True)
                    except Exception as e:
                        print(f"[Batch] Erro ao salvar arquivo .max: {e}")

                # 5. AÇÃO: Renderizar Final com Corona (Síncrono / Sequencial)
                if do_render:
                    self.status_lbl.setText(f"Renderizando ({idx+1}/{total}): {sname} [{cam_name}] ({final_w}x{final_h})...")
                    QtWidgets.QApplication.processEvents()

                    render_file_name = self.get_formatted_filename(sname, cam_name, fmt, is_viewport=False, index=current_num)
                    render_out_path = os.path.join(scene_out_dir, render_file_name)

                    # Configura cada Render Element para salvar na pasta de saída específica desta cena
                    if not do_ignore_elements:
                        try:
                            rem = rt.maxOps.GetCurRenderElementMgr()
                            if rem and rem.GetElementsActive():
                                base_render_stem = os.path.splitext(render_file_name)[0]
                                elem_ext = fmt if fmt.startswith(".") else f".{fmt}"
                                num_re = int(rem.NumRenderElements())
                                for ei in range(num_re):
                                    el_obj = rem.GetRenderElement(ei)
                                    if el_obj:
                                        el_name = str(getattr(el_obj, "elementName", f"Element_{ei+1}"))
                                        for c in '<>:"/\\|?*':
                                            el_name = el_name.replace(c, "_")
                                        elem_filename = f"{base_render_stem}_{el_name}{elem_ext}"
                                        elem_full_path = os.path.join(scene_out_dir, elem_filename)
                                        rem.SetRenderElementFilename(ei, elem_full_path)
                        except Exception as e:
                            print(f"[Batch] Erro ao configurar caminhos dos Render Elements: {e}")

                    cam_node = rt.getNodeByName(cam_name) if (cam_name and cam_name != "SemCamera") else None

                    # Executa render síncrono nativo com Corona VFB e salvamento automático
                    try:
                        rendered_ok = rt.sceneFlowExecuteRender(cam_node, render_out_path, bool(do_show_vfb))
                        if not rendered_ok and not self.cancel_requested:
                            print(f"[BatchRender] Aviso: Render concluído mas arquivo não encontrado para {sname}")
                    except Exception as e:
                        print(f"[BatchRender] Erro ao renderizar {sname}: {e}")

                if self.cancel_requested:
                    try:
                        rt.execute("try ( if (isProperty CoronaRenderer #CoronaFp) do ( CoronaRenderer.CoronaFp.stopRender() ) ) catch ()")
                    except Exception:
                        pass
                    self.status_lbl.setText("Operação cancelada pelo usuário.")
                    break

                self.progress_bar.setValue(idx + 1)
                try:
                    rt.windows.processPostedMessages()
                except Exception:
                    pass
                QtWidgets.QApplication.processEvents()

            if not self.cancel_requested:
                self.status_lbl.setText("✅ Batch concluído com sucesso!")
                QtWidgets.QMessageBox.information(
                    self, "Concluído",
                    f"Processamento em lote finalizado com sucesso!\n"
                    f"{total} cena(s) processadas na pasta:\n{out_dir}"
                )

        finally:
            # Garante que qualquer render ativo ou residual no Corona Renderer seja interrompido imediatamente
            try:
                rt.execute("try ( if (isProperty CoronaRenderer #CoronaFp) do ( CoronaRenderer.CoronaFp.stopRender() ) ) catch ()")
            except Exception:
                pass

            # Restaura estado dos Render Elements e seus caminhos originais
            try:
                rem = rt.maxOps.GetCurRenderElementMgr()
                if rem:
                    rem.SetElementsActive(orig_elements_active)
                    for ei, opath in enumerate(orig_element_paths):
                        if opath:
                            try:
                                rem.SetRenderElementFilename(ei, opath)
                            except Exception:
                                pass
            except Exception as e:
                print(f"[Batch] Erro ao restaurar Render Elements: {e}")

            # Restaura estado do VFB nativo e quiet mode do 3ds Max
            try:
                rt.rendShowVFB = orig_rend_show_vfb
                rt.rendQuiet = orig_quiet
            except Exception:
                pass

            # Restaura limites originais do Corona
            if do_render and is_corona and orig_corona:
                try:
                    corona_renderer.progressive_passLimit = orig_corona["passLimit"]
                    corona_renderer.progressive_timeLimit = orig_corona["timeLimit"]
                    corona_renderer.adaptivity_targetError = orig_corona["targetError"]
                except Exception as e:
                    print(f"[Batch] Erro ao restaurar limites do Corona: {e}")

            # Cancela qualquer buffer de undo pendente (theHold)
            try:
                while rt.theHold.Holding():
                    rt.theHold.cancel()
            except Exception:
                pass

            # Restaura modo de seleção e redraw da viewport
            try:
                rt.setCommandMode(rt.Name("select"))
                rt.enableSceneRedraw()
                rt.completeRedraw()
                rt.windows.processPostedMessages()
            except Exception:
                pass

            self.is_rendering = False
            self.btn_start.setEnabled(True)
            self.btn_cancel_render.setEnabled(False)


# =====================================================================
# PREFERÊNCIAS GLOBAIS E GESTÃO DE CORES CUSTOMIZÁVEIS
# =====================================================================
PREFS_FILE = os.path.join(
    os.environ.get("LOCALAPPDATA", os.path.expanduser("~")),
    "Autodesk", "3dsMax", "SceneFlow_prefs.json"
)

def load_global_prefs():
    try:
        if os.path.exists(PREFS_FILE):
            with open(PREFS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    return data
    except Exception:
        pass
    return {}

def save_global_prefs(prefs_dict):
    try:
        os.makedirs(os.path.dirname(PREFS_FILE), exist_ok=True)
        cur = load_global_prefs()
        cur.update(prefs_dict)
        with open(PREFS_FILE, "w", encoding="utf-8") as f:
            json.dump(cur, f, indent=2)
    except Exception:
        pass

ACCENT_PRESETS = [
    {"name": "Teal Minimal (Padrão)", "hex": "#3FB8AF", "light": "#2FA098"},
    {"name": "Ciano / Teal Suave", "hex": "#549aa6", "light": "#0e7490"},
    {"name": "Dourado / Amber (Corona)", "hex": "#f59e0b", "light": "#d97706"},
    {"name": "Azul Oceano (3ds Max)", "hex": "#38bdf8", "light": "#0284c7"},
    {"name": "Verde Esmeralda (V-Ray)", "hex": "#34d399", "light": "#059669"},
    {"name": "Ultravioleta / Roxo", "hex": "#a855f7", "light": "#7c3aed"},
    {"name": "Coral / Rose", "hex": "#fb7185", "light": "#e11d48"},
    {"name": "Laranja Criativo", "hex": "#fb923c", "light": "#ea580c"},
    {"name": "Grafite / Prata", "hex": "#a1a1aa", "light": "#52525b"},
]

def get_accent_variants(hex_color, is_dark=True):
    c = QtGui.QColor(hex_color)
    if not c.isValid():
        c = QtGui.QColor("#3FB8AF" if is_dark else "#2FA098")
    h, s, v, a = c.getHsv()
    if is_dark:
        base = c.name()
        c_hover = QtGui.QColor.fromHsv(h, max(0, int(s * 0.85)), min(255, int(v * 1.15)))
        c_dark = QtGui.QColor.fromHsv(h, min(255, int(s * 1.15)), max(0, int(v * 0.6)))
        faint = f"rgba({c.red()}, {c.green()}, {c.blue()}, 0.08)"
        faint_hover = f"rgba({c.red()}, {c.green()}, {c.blue()}, 0.16)"
    else:
        base = c.name()
        c_hover = QtGui.QColor.fromHsv(h, min(255, int(s * 1.1)), max(0, int(v * 0.88)))
        c_dark = QtGui.QColor.fromHsv(h, min(255, int(s * 1.25)), max(0, int(v * 0.55)))
        faint = f"rgba({c.red()}, {c.green()}, {c.blue()}, 0.08)"
        faint_hover = f"rgba({c.red()}, {c.green()}, {c.blue()}, 0.16)"
    return {
        "base": base,
        "hover": c_hover.name(),
        "dark": c_dark.name(),
        "faint": faint,
        "faint_hover": faint_hover,
        "text": "#08201E" if is_dark else "#ffffff"
    }


class ToastNotification(QtWidgets.QWidget):
    """Notificação flutuante temporária que fecha automaticamente após alguns segundos."""
    _current_toast = None

    def __init__(self, parent, message, duration_ms=2500, icon_name="check", icon_color="#38bdf8"):
        super(ToastNotification, self).__init__(parent)
        self.setWindowFlags(QtCore.Qt.ToolTip | QtCore.Qt.FramelessWindowHint)
        self.setAttribute(QtCore.Qt.WA_TranslucentBackground, True)
        self.setAttribute(QtCore.Qt.WA_ShowWithoutActivating, True)
        self.duration_ms = duration_ms

        layout = QtWidgets.QHBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(0)

        self.frame = QtWidgets.QFrame(self)
        self.frame.setObjectName("ToastFrame")
        self.frame.setStyleSheet("""
            QFrame#ToastFrame {
                background-color: #18181b;
                border: 1px solid #3f3f46;
                border-radius: 8px;
            }
            QLabel {
                color: #f4f4f5;
                font-size: 11.5px;
                font-weight: 500;
            }
        """)
        frame_layout = QtWidgets.QHBoxLayout(self.frame)
        frame_layout.setContentsMargins(12, 8, 14, 8)
        frame_layout.setSpacing(8)

        lbl_icon = QtWidgets.QLabel()
        lbl_icon.setPixmap(get_svg_pixmap(icon_name, color=icon_color, size=18))
        frame_layout.addWidget(lbl_icon)

        lbl_text = QtWidgets.QLabel(message)
        lbl_text.setWordWrap(True)
        frame_layout.addWidget(lbl_text)

        layout.addWidget(self.frame)

        self.timer = QtCore.QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.close)
        self.timer.start(duration_ms)

    @classmethod
    def show_toast(cls, parent, message, duration_ms=2500, icon_name="check", icon_color="#38bdf8"):
        if cls._current_toast:
            try:
                cls._current_toast.close()
            except Exception:
                pass
        toast = cls(parent, message, duration_ms, icon_name=icon_name, icon_color=icon_color)
        toast.adjustSize()
        if parent:
            global_pos = parent.mapToGlobal(QtCore.QPoint(0, 0))
            x = global_pos.x() + (parent.width() - toast.width()) // 2
            y = global_pos.y() + parent.height() - toast.height() - 40
            toast.move(x, y)
        toast.show()
        cls._current_toast = toast
        return toast


class ColorCustomizerDialog(QtWidgets.QDialog):
    """Diálogo elegante para escolha da cor de destaque (Accent) do Scene Flow."""
    def __init__(self, parent=None, current_accent="#549aa6", on_color_selected=None):
        super(ColorCustomizerDialog, self).__init__(parent)
        self.current_accent = current_accent.lower()
        self.on_color_selected = on_color_selected
        self.setWindowTitle("Personalização de Cores - Scene Flow")
        self.setFixedSize(360, 310)
        self.setWindowFlags(self.windowFlags() & ~QtCore.Qt.WindowContextHelpButtonHint)

        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(12)

        title = QtWidgets.QLabel("<b>Personalização de Cores</b>")
        title.setStyleSheet("font-size: 13.5px; font-weight: bold; color: #f4f4f5;")
        desc = QtWidgets.QLabel("Selecione a cor de destaque (Accent) da interface:")
        desc.setStyleSheet("color: #a1a1aa; font-size: 11px;")
        desc.setWordWrap(True)
        layout.addWidget(title)
        layout.addWidget(desc)

        presets_frame = QtWidgets.QFrame()
        presets_frame.setObjectName("PresetsFrame")
        presets_frame.setStyleSheet("""
            QFrame#PresetsFrame {
                background-color: #202023;
                border: 1px solid #333338;
                border-radius: 8px;
            }
        """)
        presets_layout = QtWidgets.QGridLayout(presets_frame)
        presets_layout.setContentsMargins(8, 8, 8, 8)
        presets_layout.setSpacing(8)

        self.preset_buttons = []
        for i, preset in enumerate(ACCENT_PRESETS):
            row = i // 2
            col = i % 2
            btn = QtWidgets.QPushButton(f"  {preset['name']}")
            btn.setFixedHeight(30)
            btn.setCursor(QtCore.Qt.PointingHandCursor)

            color_hex = preset["hex"]
            is_active = (color_hex.lower() == self.current_accent.lower())

            pix = QtGui.QPixmap(14, 14)
            pix.fill(QtCore.Qt.transparent)
            painter = QtGui.QPainter(pix)
            painter.setRenderHint(QtGui.QPainter.Antialiasing)
            painter.setBrush(QtGui.QBrush(QtGui.QColor(color_hex)))
            painter.setPen(QtGui.QPen(QtGui.QColor("#ffffff" if is_active else "#27272a"), 1.5))
            painter.drawEllipse(1, 1, 12, 12)
            painter.end()

            btn.setIcon(QtGui.QIcon(pix))
            btn.setIconSize(QtCore.QSize(14, 14))

            border_style = f"border: 1.5px solid {color_hex}; font-weight: bold;" if is_active else "border: 1px solid #3a3a40;"
            btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: #27272a;
                    color: #f4f4f5;
                    border-radius: 5px;
                    text-align: left;
                    padding-left: 8px;
                    font-size: 11px;
                    {border_style}
                }}
                QPushButton:hover {{
                    background-color: #323238;
                    border-color: {color_hex};
                }}
            """)
            btn.clicked.connect(lambda checked=False, h=color_hex: self.select_color(h))
            presets_layout.addWidget(btn, row, col)
            self.preset_buttons.append((btn, color_hex))

        layout.addWidget(presets_frame)

        btn_custom = QtWidgets.QPushButton("🎨 Escolher Cor Personalizada...")
        btn_custom.setFixedHeight(32)
        btn_custom.setCursor(QtCore.Qt.PointingHandCursor)
        btn_custom.setStyleSheet("""
            QPushButton {
                background-color: #27272a;
                color: #e4e4e7;
                border: 1px solid #3f3f46;
                border-radius: 6px;
                font-weight: 600;
                font-size: 11.5px;
            }
            QPushButton:hover {
                background-color: #323238;
                border-color: #71717a;
            }
        """)
        btn_custom.clicked.connect(self.choose_custom_color)
        layout.addWidget(btn_custom)

        btn_box = QtWidgets.QHBoxLayout()
        btn_box.setSpacing(8)

        btn_reset = QtWidgets.QPushButton("↺ Padrão")
        btn_reset.setToolTip("Restaurar para a cor padrão Ciano / Teal (#549aa6)")
        btn_reset.setFixedHeight(28)
        btn_reset.setCursor(QtCore.Qt.PointingHandCursor)
        btn_reset.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #a1a1aa;
                border: 1px solid #3a3a40;
                border-radius: 5px;
                font-size: 11px;
                padding: 0 10px;
            }
            QPushButton:hover {
                color: #ffffff;
                border-color: #52525b;
            }
        """)
        btn_reset.clicked.connect(lambda: self.select_color("#549aa6"))
        btn_box.addWidget(btn_reset)
        btn_box.addStretch()

        btn_close = QtWidgets.QPushButton("Concluído")
        btn_close.setFixedHeight(28)
        btn_close.setCursor(QtCore.Qt.PointingHandCursor)
        btn_close.setStyleSheet("""
            QPushButton {
                background-color: #3b82f6;
                color: #ffffff;
                border: none;
                border-radius: 5px;
                font-weight: 600;
                font-size: 11px;
                padding: 0 16px;
            }
            QPushButton:hover {
                background-color: #2563eb;
            }
        """)
        btn_close.clicked.connect(self.accept)
        btn_box.addWidget(btn_close)

        layout.addLayout(btn_box)

    def select_color(self, hex_color):
        self.current_accent = hex_color.lower()
        if self.on_color_selected:
            self.on_color_selected(hex_color)
        self.accept()

    def choose_custom_color(self):
        initial = QtGui.QColor(self.current_accent)
        color = QtWidgets.QColorDialog.getColor(initial, self, "Escolher Cor Personalizada")
        if color.isValid():
            self.select_color(color.name())


class SceneFlowMiniDock(QtWidgets.QWidget):
    """Mini Dock compacto do Scene Flow para rápida alternância de cenas na viewport."""
    def __init__(self, main_window):
        super(SceneFlowMiniDock, self).__init__(None)
        self.main_window = main_window
        self.setObjectName("SceneFlowMiniDock")
        self.setWindowTitle("Scene Flow • Mini Dock")

        self.is_pinned = True
        self.setWindowFlags(QtCore.Qt.Tool | QtCore.Qt.WindowStaysOnTopHint)
        self.setAttribute(QtCore.Qt.WA_DeleteOnClose, False)

        self.setFixedWidth(340)
        self.setFixedHeight(180)

        main_layout = QtWidgets.QVBoxLayout(self)
        main_layout.setContentsMargins(10, 8, 10, 8)
        main_layout.setSpacing(6)

        # 1. Barra de Título / Cabeçalho
        header = QtWidgets.QHBoxLayout()
        header.setContentsMargins(0, 0, 0, 0)
        header.setSpacing(6)

        self.lbl_logo = QtWidgets.QLabel()
        self.lbl_logo.setFixedSize(18, 18)
        self.lbl_logo.setScaledContents(True)
        header.addWidget(self.lbl_logo)

        self.lbl_title = QtWidgets.QLabel("<b>SCENE FLOW</b> <span style='color:#a1a1aa; font-size:10.5px;'>MINI</span>")
        self.lbl_title.setObjectName("MiniDockTitle")
        header.addWidget(self.lbl_title)
        header.addStretch()

        self.btn_pin = QtWidgets.QPushButton()
        self.btn_pin.setObjectName("MiniDockIconBtn")
        self.btn_pin.setFixedSize(22, 22)
        self.btn_pin.setCheckable(True)
        self.btn_pin.setChecked(True)
        self.btn_pin.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_pin.setToolTip("Fixar no Topo (Always on Top)")
        self.btn_pin.clicked.connect(self.toggle_pin)
        header.addWidget(self.btn_pin)

        self.btn_expand = QtWidgets.QPushButton()
        self.btn_expand.setObjectName("MiniDockIconBtn")
        self.btn_expand.setFixedSize(22, 22)
        self.btn_expand.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_expand.setToolTip("Abrir Interface Completa do Scene Flow")
        self.btn_expand.clicked.connect(self.open_full_interface)
        header.addWidget(self.btn_expand)

        self.btn_close = QtWidgets.QPushButton()
        self.btn_close.setObjectName("MiniDockIconBtn")
        self.btn_close.setFixedSize(22, 22)
        self.btn_close.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_close.setToolTip("Fechar Mini Dock")
        self.btn_close.clicked.connect(self.close)
        header.addWidget(self.btn_close)

        main_layout.addLayout(header)

        sep = QtWidgets.QFrame()
        sep.setFrameShape(QtWidgets.QFrame.HLine)
        sep.setObjectName("MiniDockSep")
        main_layout.addWidget(sep)

        # 2. Navegação de Cenas
        nav_layout = QtWidgets.QHBoxLayout()
        nav_layout.setSpacing(4)

        self.btn_prev = QtWidgets.QPushButton("◀")
        self.btn_prev.setObjectName("MiniDockNavBtn")
        self.btn_prev.setFixedSize(28, 30)
        self.btn_prev.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_prev.setToolTip("Cena Anterior")
        self.btn_prev.clicked.connect(self.select_prev_scene)
        nav_layout.addWidget(self.btn_prev)

        self.scene_combo = QtWidgets.QComboBox()
        self.scene_combo.setObjectName("MiniDockSceneCombo")
        self.scene_combo.setFixedHeight(30)
        self.scene_combo.setCursor(QtCore.Qt.PointingHandCursor)
        self.scene_combo.currentIndexChanged.connect(self.on_scene_combo_changed)
        nav_layout.addWidget(self.scene_combo, stretch=1)

        self.btn_next = QtWidgets.QPushButton("▶")
        self.btn_next.setObjectName("MiniDockNavBtn")
        self.btn_next.setFixedSize(28, 30)
        self.btn_next.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_next.setToolTip("Próxima Cena")
        self.btn_next.clicked.connect(self.select_next_scene)
        nav_layout.addWidget(self.btn_next)

        main_layout.addLayout(nav_layout)

        # 3. Card de Informações
        self.info_frame = QtWidgets.QFrame()
        self.info_frame.setObjectName("MiniDockInfoFrame")
        info_layout = QtWidgets.QHBoxLayout(self.info_frame)
        info_layout.setContentsMargins(8, 6, 8, 6)
        info_layout.setSpacing(12)

        self.lbl_info_cam = QtWidgets.QLabel("📷 -")
        self.lbl_info_cam.setObjectName("MiniDockInfoLabel")
        self.lbl_info_cam.setToolTip("Câmera da Cena Ativa")

        self.lbl_info_res = QtWidgets.QLabel("📐 -")
        self.lbl_info_res.setObjectName("MiniDockInfoLabel")
        self.lbl_info_res.setToolTip("Resolução e Aspect Ratio")

        self.lbl_info_sun = QtWidgets.QLabel("☀️ -")
        self.lbl_info_sun.setObjectName("MiniDockInfoLabel")
        self.lbl_info_sun.setToolTip("Sol da Cena")

        info_layout.addWidget(self.lbl_info_cam)
        info_layout.addWidget(self.lbl_info_res)
        info_layout.addWidget(self.lbl_info_sun)
        info_layout.addStretch()

        main_layout.addWidget(self.info_frame)

        # 4. Ações
        action_layout = QtWidgets.QHBoxLayout()
        action_layout.setSpacing(6)

        self.btn_apply = QtWidgets.QPushButton("Ativar Cena")
        self.btn_apply.setObjectName("MiniDockApplyBtn")
        self.btn_apply.setFixedHeight(28)
        self.btn_apply.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_apply.clicked.connect(self.apply_selected_scene)
        action_layout.addWidget(self.btn_apply, stretch=1)

        self.btn_batch = QtWidgets.QPushButton("Batch Render")
        self.btn_batch.setObjectName("MiniDockBatchBtn")
        self.btn_batch.setFixedHeight(28)
        self.btn_batch.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_batch.clicked.connect(self.open_batch_render)
        action_layout.addWidget(self.btn_batch)

        main_layout.addLayout(action_layout)

        self.is_updating_combo = False
        self.update_style()
        self.refresh_scenes()

    def toggle_pin(self):
        self.is_pinned = not self.is_pinned
        pos = self.pos()
        if self.is_pinned:
            self.setWindowFlags(self.windowFlags() | QtCore.Qt.WindowStaysOnTopHint)
            self.btn_pin.setToolTip("Desafixar do Topo")
        else:
            self.setWindowFlags(self.windowFlags() & ~QtCore.Qt.WindowStaysOnTopHint)
            self.btn_pin.setToolTip("Fixar no Topo (Always on Top)")
        self.move(pos)
        self.show()
        self.update_style()

    def open_full_interface(self):
        try:
            if self.main_window:
                self.main_window.showNormal()
                self.main_window.raise_()
                self.main_window.activateWindow()
        except (RuntimeError, Exception):
            pass

    def open_batch_render(self):
        try:
            if self.main_window:
                self.main_window.open_batch_render()
        except (RuntimeError, Exception):
            pass

    def refresh_scenes(self):
        if not self.main_window:
            return
        if hasattr(self.main_window, "sync_renamed_cameras"):
            try:
                self.main_window.sync_renamed_cameras()
            except Exception:
                pass
        scenes = self.main_window.data.get("scenes", [])
        curr_row = -1
        try:
            if hasattr(self.main_window, "scene_list") and self.main_window.scene_list:
                curr_row = self.main_window.scene_list.currentRow()
        except (RuntimeError, Exception):
            curr_row = -1

        self.is_updating_combo = True
        self.scene_combo.clear()

        if not scenes:
            self.scene_combo.addItem("Nenhuma cena criada", None)
            self.lbl_info_cam.setText("📷 -")
            self.lbl_info_res.setText("📐 -")
            self.lbl_info_sun.setText("☀️ -")
            self.btn_prev.setEnabled(False)
            self.btn_next.setEnabled(False)
            self.btn_apply.setEnabled(False)
            self.is_updating_combo = False
            return

        self.btn_prev.setEnabled(len(scenes) > 1)
        self.btn_next.setEnabled(len(scenes) > 1)
        self.btn_apply.setEnabled(True)

        for i, scn in enumerate(scenes):
            name = scn.get("name", f"Cena {i+1}")
            cam = scn.get("camera", "-")
            res = scn.get("resolution") or {}
            if isinstance(res, dict):
                w = res.get("width", "")
                h = res.get("height", "")
            else:
                w = scn.get("render_width", "")
                h = scn.get("render_height", "")
            res_str = f" ({w}x{h})" if w and h else ""
            label = f"{name}  [{cam}{res_str}]"
            self.scene_combo.addItem(label, i)

        if 0 <= curr_row < len(scenes):
            self.scene_combo.setCurrentIndex(curr_row)
        else:
            self.scene_combo.setCurrentIndex(0)

        self.is_updating_combo = False
        self.update_active_info()

    def update_active_info(self):
        if not self.main_window:
            return
        scenes = self.main_window.data.get("scenes", [])
        idx = self.scene_combo.currentIndex()
        if 0 <= idx < len(scenes):
            scn = scenes[idx]
            cam = scn.get("camera") or "-"
            res = scn.get("resolution") or {}
            if isinstance(res, dict):
                w = res.get("width") or "-"
                h = res.get("height") or "-"
            else:
                w = scn.get("render_width") or "-"
                h = scn.get("render_height") or "-"

            sun_cfg = scn.get("sun") or {}
            if isinstance(sun_cfg, dict):
                sun_active = sun_cfg.get("active_sun", "Sem Sol")
                if not sun_cfg.get("enabled", True) or sun_active in ("[Nenhum]", "Nenhum", "", None):
                    sun = "Sem Sol"
                else:
                    sun = sun_active
            elif isinstance(sun_cfg, str):
                sun = sun_cfg if sun_cfg else "Sem Sol"
            else:
                sun = "Sem Sol"

            cam_short = (cam[:12] + "..") if len(cam) > 14 else cam
            sun_short = (sun[:10] + "..") if len(sun) > 12 else sun

            self.lbl_info_cam.setText(f"📷 {cam_short}")
            self.lbl_info_cam.setToolTip(f"Câmera: {cam}")
            self.lbl_info_res.setText(f"📐 {w}x{h}")
            self.lbl_info_res.setToolTip(f"Resolução: {w} x {h}")
            self.lbl_info_sun.setText(f"☀️ {sun_short}")
            self.lbl_info_sun.setToolTip(f"Sol: {sun}")
        else:
            self.lbl_info_cam.setText("📷 -")
            self.lbl_info_res.setText("📐 -")
            self.lbl_info_sun.setText("☀️ -")

    def on_scene_combo_changed(self, idx):
        if self.is_updating_combo or not self.main_window:
            return
        if hasattr(self.main_window, "sync_renamed_cameras"):
            try:
                self.main_window.sync_renamed_cameras()
            except Exception:
                pass
        scenes = self.main_window.data.get("scenes", [])
        if 0 <= idx < len(scenes):
            self.update_active_info()
            try:
                if hasattr(self.main_window, "scene_list") and self.main_window.scene_list:
                    self.main_window.scene_list.setCurrentRow(idx)
            except (RuntimeError, Exception):
                pass
            auto_apply = True
            try:
                if hasattr(self.main_window, "chk_auto_apply") and self.main_window.chk_auto_apply:
                    auto_apply = self.main_window.chk_auto_apply.isChecked()
            except (RuntimeError, Exception):
                auto_apply = True
            if auto_apply:
                try:
                    self.main_window.apply_current_scene()
                except (RuntimeError, Exception):
                    pass

    def select_prev_scene(self):
        idx = self.scene_combo.currentIndex()
        if idx > 0:
            self.scene_combo.setCurrentIndex(idx - 1)
        elif self.scene_combo.count() > 0:
            self.scene_combo.setCurrentIndex(self.scene_combo.count() - 1)

    def select_next_scene(self):
        idx = self.scene_combo.currentIndex()
        if idx < self.scene_combo.count() - 1:
            self.scene_combo.setCurrentIndex(idx + 1)
        elif self.scene_combo.count() > 0:
            self.scene_combo.setCurrentIndex(0)

    def apply_selected_scene(self):
        idx = self.scene_combo.currentIndex()
        if not self.main_window:
            return
        if hasattr(self.main_window, "sync_renamed_cameras"):
            try:
                self.main_window.sync_renamed_cameras()
            except Exception:
                pass
        scenes = self.main_window.data.get("scenes", [])
        if 0 <= idx < len(scenes):
            try:
                if hasattr(self.main_window, "scene_list") and self.main_window.scene_list:
                    self.main_window.scene_list.setCurrentRow(idx)
            except (RuntimeError, Exception):
                pass
            try:
                self.main_window.apply_current_scene()
                scn_name = scenes[idx].get("name", f"Cena {idx+1}")
                ToastNotification.show_toast(
                    self,
                    message=f"🎬 Cena '{scn_name}' ativada na viewport!",
                    duration_ms=2000,
                    icon_name="check"
                )
            except (RuntimeError, Exception):
                pass

    def update_style(self):
        is_dark = (getattr(self.main_window, "current_theme", "dark") == "dark")
        accent = getattr(self.main_window, "current_accent", "#549aa6")
        variants = get_accent_variants(accent, is_dark=is_dark)
        acc_base = variants["base"]
        acc_hover = variants["hover"]
        acc_dark = variants["dark"]
        acc_faint = variants["faint"]

        assets_dir = get_scene_flow_assets_dir()
        logo_name = "scene_flow_icon_teal.png" if is_dark else "scene_flow_icon_light.png"
        logo_path = os.path.join(assets_dir, logo_name)
        if os.path.exists(logo_path):
            self.lbl_logo.setPixmap(QtGui.QPixmap(logo_path).scaled(18, 18, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation))

        icon_norm = "#a1a1aa" if is_dark else "#64748b"
        icon_act = "#ffffff" if is_dark else acc_base

        self.btn_pin.setIcon(get_svg_icon("pin", normal_color=acc_base if self.is_pinned else icon_norm, active_color=acc_hover, size=14))
        self.btn_expand.setIcon(get_svg_icon("expand", normal_color=icon_norm, active_color=icon_act, size=14))
        self.btn_close.setIcon(get_svg_icon("close", normal_color=icon_norm, active_color="#ef4444", size=14))

        if is_dark:
            self.setStyleSheet(f"""
                QWidget#SceneFlowMiniDock {{
                    background-color: #1c1c1f;
                    border: 1px solid #333338;
                    border-radius: 8px;
                }}
                QLabel#MiniDockTitle {{
                    color: #f4f4f5;
                    font-size: 11.5px;
                    
                }}
                QFrame#MiniDockSep {{
                    color: #27272a;
                    background-color: #27272a;
                    height: 1px;
                }}
                QPushButton#MiniDockIconBtn {{
                    background-color: transparent;
                    border: 1px solid transparent;
                    border-radius: 4px;
                }}
                QPushButton#MiniDockIconBtn:hover {{
                    background-color: #27272a;
                    border-color: #3f3f46;
                }}
                QPushButton#MiniDockNavBtn {{
                    background-color: #27272a;
                    color: #e4e4e7;
                    border: 1px solid #3f3f46;
                    border-radius: 5px;
                    font-size: 12px;
                    font-weight: bold;
                }}
                QPushButton#MiniDockNavBtn:hover {{
                    background-color: #323238;
                    border-color: {acc_base};
                    color: #ffffff;
                }}
                QComboBox#MiniDockSceneCombo {{
                    background-color: #242427;
                    color: #f4f4f5;
                    border: 1px solid #3a3a40;
                    border-radius: 5px;
                    padding: 2px 8px;
                    font-size: 12px;
                    font-weight: 600;
                }}
                QComboBox#MiniDockSceneCombo:hover {{
                    border-color: {acc_base};
                }}
                QComboBox#MiniDockSceneCombo QAbstractItemView {{
                    background-color: #1e1e22;
                    border: 1px solid #3a3a40;
                    color: #f4f4f5;
                    selection-background-color: {acc_dark};
                    selection-color: #ffffff;
                }}
                QFrame#MiniDockInfoFrame {{
                    background-color: #222226;
                    border: 1px solid #2e2e33;
                    border-radius: 6px;
                }}
                QLabel#MiniDockInfoLabel {{
                    color: #d4d4d8;
                    font-size: 11px;
                }}
                QPushButton#MiniDockApplyBtn {{
                    background-color: {acc_base};
                    color: #ffffff;
                    border: none;
                    border-radius: 5px;
                    font-size: 11.5px;
                    font-weight: 700;
                }}
                QPushButton#MiniDockApplyBtn:hover {{
                    background-color: {acc_hover};
                }}
                QPushButton#MiniDockBatchBtn {{
                    background-color: #27272a;
                    color: #e4e4e7;
                    border: 1px solid #3f3f46;
                    border-radius: 5px;
                    font-size: 11px;
                    font-weight: 600;
                    padding: 0 10px;
                }}
                QPushButton#MiniDockBatchBtn:hover {{
                    background-color: #323238;
                    border-color: {acc_base};
                }}
            """)
        else:
            self.setStyleSheet(f"""
                QWidget#SceneFlowMiniDock {{
                    background-color: #ffffff;
                    border: 1px solid #cbd5e1;
                    border-radius: 8px;
                }}
                QLabel#MiniDockTitle {{
                    color: #0f172a;
                    font-size: 11.5px;
                    
                }}
                QFrame#MiniDockSep {{
                    color: #e2e8f0;
                    background-color: #e2e8f0;
                    height: 1px;
                }}
                QPushButton#MiniDockIconBtn {{
                    background-color: transparent;
                    border: 1px solid transparent;
                    border-radius: 4px;
                }}
                QPushButton#MiniDockIconBtn:hover {{
                    background-color: #f1f5f9;
                    border-color: #cbd5e1;
                }}
                QPushButton#MiniDockNavBtn {{
                    background-color: #f1f5f9;
                    color: #1e293b;
                    border: 1px solid #cbd5e1;
                    border-radius: 5px;
                    font-size: 12px;
                    font-weight: bold;
                }}
                QPushButton#MiniDockNavBtn:hover {{
                    background-color: #e2e8f0;
                    border-color: {acc_base};
                    color: #0f172a;
                }}
                QComboBox#MiniDockSceneCombo {{
                    background-color: #f8fafc;
                    color: #0f172a;
                    border: 1px solid #cbd5e1;
                    border-radius: 5px;
                    padding: 2px 8px;
                    font-size: 12px;
                    font-weight: 600;
                }}
                QComboBox#MiniDockSceneCombo:hover {{
                    border-color: {acc_base};
                }}
                QComboBox#MiniDockSceneCombo QAbstractItemView {{
                    background-color: #ffffff;
                    border: 1px solid #cbd5e1;
                    color: #0f172a;
                    selection-background-color: {acc_base};
                    selection-color: #ffffff;
                }}
                QFrame#MiniDockInfoFrame {{
                    background-color: #f8fafc;
                    border: 1px solid #e2e8f0;
                    border-radius: 6px;
                }}
                QLabel#MiniDockInfoLabel {{
                    color: #334155;
                    font-size: 11px;
                }}
                QPushButton#MiniDockApplyBtn {{
                    background-color: {acc_base};
                    color: #ffffff;
                    border: none;
                    border-radius: 5px;
                    font-size: 11.5px;
                    font-weight: 700;
                }}
                QPushButton#MiniDockApplyBtn:hover {{
                    background-color: {acc_hover};
                }}
                QPushButton#MiniDockBatchBtn {{
                    background-color: #f1f5f9;
                    color: #1e293b;
                    border: 1px solid #cbd5e1;
                    border-radius: 5px;
                    font-size: 11px;
                    font-weight: 600;
                    padding: 0 10px;
                }}
                QPushButton#MiniDockBatchBtn:hover {{
                    background-color: #e2e8f0;
                    border-color: {acc_base};
                }}
            """)


def sync_active_scene_manager():
    """Função global chamada por callbacks ou MAXScript para sincronizar câmeras renomeadas instantaneamente."""
    try:
        from PySide2 import QtWidgets
        app = QtWidgets.QApplication.instance()
        if not app:
            return False
        for w in app.topLevelWidgets():
            if w.isVisible() and (w.objectName() in ("PulzeSceneManagerWindow", "SceneFlowWindow") or "Scene Flow" in w.windowTitle()):
                if hasattr(w, "sync_renamed_cameras"):
                    return w.sync_renamed_cameras()
    except Exception:
        pass
    return False


class PulzeSceneManagerUI(QtWidgets.QMainWindow):
    """Janela Principal do Scene Manager estilo Pulze."""
    def tr(self, key, fallback=None):
        return tr_text(key, getattr(self, "current_lang", "pt"), fallback=fallback)

    def changeEvent(self, event):
        if event.type() == QtCore.QEvent.ActivationChange and self.isActiveWindow():
            self.sync_renamed_cameras()
        super().changeEvent(event)

    def enterEvent(self, event):
        self.sync_renamed_cameras()
        super().enterEvent(event)

    def mousePressEvent(self, event):
        if event.button() == QtCore.Qt.LeftButton and event.pos().y() <= 52:
            self._drag_pos = event.globalPos() - self.frameGeometry().topLeft()
            event.accept()
        else:
            super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if getattr(self, "_drag_pos", None) and event.buttons() == QtCore.Qt.LeftButton:
            self.move(event.globalPos() - self._drag_pos)
            event.accept()
        else:
            super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        self._drag_pos = None
        super().mouseReleaseEvent(event)

    def mouseDoubleClickEvent(self, event):
        if event.button() == QtCore.Qt.LeftButton and event.pos().y() <= 52:
            if self.isMaximized():
                self.showNormal()
                if hasattr(self, "btn_win_max"):
                    self.btn_win_max.setIcon(get_svg_icon("maximize", normal_color="#8B9399", active_color="#E6E8EA", size=14))
            else:
                self.showMaximized()
                if hasattr(self, "btn_win_max"):
                    self.btn_win_max.setIcon(get_svg_icon("restore", normal_color="#8B9399", active_color="#E6E8EA", size=14))
            event.accept()
        else:
            super().mouseDoubleClickEvent(event)


    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("PulzeSceneManagerWindow")

        # Variáveis de Estado
        self.data = SceneManagerData.load()
        self.current_scene = None
        self.is_updating_ui = False
        self.aspect_locked = True
        self.current_aspect_ratio = 16.0 / 9.0
        self.quadrant_clipboard = {}
        self.current_theme = self.data.get("theme", "dark")
        self.current_lang = self.data.get("language") or load_global_prefs().get("language", "pt")
        self.current_accent = self.data.get("theme_accent") or load_global_prefs().get("theme_accent", "#3FB8AF")
        self.mini_dock = None
        self.saved_expanded_width = 1360
        self.ui_mode = self.data.get("ui_mode") or load_global_prefs().get("ui_mode", "advanced")

        self.setWindowTitle(self.tr("window_title"))
        self.setWindowFlags(QtCore.Qt.Window | QtCore.Qt.FramelessWindowHint)
        self.resize(1360, 820)
        self.setMinimumSize(880, 620)

        # Ícone da Janela
        icon_path = os.path.join(get_scene_flow_assets_dir(), "scene_flow_logo.png")
        if os.path.exists(icon_path):
            self.setWindowIcon(QtGui.QIcon(icon_path))

        self.setup_ui()
        self.setup_footer_info()
        self.apply_theme(self.current_theme, accent_color=self.current_accent)
        self.apply_language(self.current_lang)
        self.populate_scenes()

        # Aplica o modo de interface inicial (Simples ou Avançado)
        self.set_ui_mode(self.ui_mode, initial=True)

        # Sincroniza câmeras renomeadas e ativa listeners reativos no 3ds Max
        self.sync_renamed_cameras()
        self.install_camera_event_callback()

        # Timer leve de sincronização periódica (2.5s) para monitoramento em tempo real
        self.camera_sync_timer = QtCore.QTimer(self)
        self.camera_sync_timer.setInterval(2500)
        self.camera_sync_timer.timeout.connect(self.sync_renamed_cameras)
        self.camera_sync_timer.start()

        # Status Bar Mensagem Inicial
        if hasattr(self, "update_status_bar_ready"):
            self.update_status_bar_ready()

    def setup_footer_info(self):
        """Configura o rodapé (30px) com status à esquerda e autor, data e 3 botões de ícone (Email, WhatsApp, Telegram) à direita."""
        if not self.statusBar():
            return

        self.statusBar().setFixedHeight(30)

        # Status à esquerda: ponto na cor de destaque + 'Pronto' · 'Scene Flow v{versão}'
        self.lbl_status_left = QtWidgets.QLabel()
        self.lbl_status_left.setObjectName("StatusLeftLabel")
        self.update_status_bar_ready()
        self.statusBar().addWidget(self.lbl_status_left)

        # Redireciona showMessage para lbl_status_left para evitar sobreposição visual
        def custom_show_message(msg, timeout=3500):
            if hasattr(self, "lbl_status_left"):
                is_dark = (getattr(self, "current_theme", "dark") == "dark")
                dot_col = "#3FB8AF" if is_dark else "#007A78"
                text_col = "#E6E8EA" if is_dark else "#1A1D20"
                clean_msg = msg.replace("●", "").strip()
                html = f"<span style='color: {dot_col}; font-size: 11px;'>●</span> <span style='color: {text_col}; font-size: 11.5px;'>{clean_msg}</span>"
                self.lbl_status_left.setText(html)
                if timeout > 0:
                    QtCore.QTimer.singleShot(timeout, self.update_status_bar_ready)
        self.statusBar().showMessage = custom_show_message

        self.footer_widget = QtWidgets.QWidget()
        self.footer_widget.setObjectName("FooterWidget")
        footer_layout = QtWidgets.QHBoxLayout(self.footer_widget)
        footer_layout.setContentsMargins(0, 0, 8, 0)
        footer_layout.setSpacing(8)
        footer_layout.setAlignment(QtCore.Qt.AlignVCenter)

        # Informação 1: Nome do Autor
        self.lbl_footer_author = QtWidgets.QLabel("Nick Rauen")
        self.lbl_footer_author.setObjectName("FooterAuthor")
        self.lbl_footer_author.setToolTip("Desenvolvido por Nick Rauen")

        # Informação 3: Email
        self.btn_footer_email = QtWidgets.QPushButton()
        self.btn_footer_email.setObjectName("FooterIconBtn")
        self.btn_footer_email.setFixedSize(22, 22)
        self.btn_footer_email.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_footer_email.setToolTip(self.tr("tip_footer_email"))
        self.btn_footer_email.setIcon(get_svg_icon("mail", normal_color="#8B9399", active_color="#ffffff", size=14))
        self.btn_footer_email.setIconSize(QtCore.QSize(13, 13))
        self.btn_footer_email.clicked.connect(self.copy_author_email)

        # Informação 4: WhatsApp
        self.btn_footer_whatsapp = QtWidgets.QPushButton()
        self.btn_footer_whatsapp.setObjectName("FooterIconBtn")
        self.btn_footer_whatsapp.setFixedSize(22, 22)
        self.btn_footer_whatsapp.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_footer_whatsapp.setToolTip(self.tr("tip_footer_whatsapp"))
        self.btn_footer_whatsapp.setIcon(get_svg_icon("whatsapp", normal_color="#22c55e", active_color="#4ade80", size=14))
        self.btn_footer_whatsapp.setIconSize(QtCore.QSize(13, 13))
        self.btn_footer_whatsapp.clicked.connect(self.open_whatsapp_chat)

        # Informação 5: Telegram
        self.btn_footer_telegram = QtWidgets.QPushButton()
        self.btn_footer_telegram.setObjectName("FooterIconBtn")
        self.btn_footer_telegram.setFixedSize(22, 22)
        self.btn_footer_telegram.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_footer_telegram.setToolTip("Telegram (@nickrauen)")
        self.btn_footer_telegram.setIcon(get_svg_icon("telegram", normal_color="#229ED9", active_color="#38bdf8", size=14))
        self.btn_footer_telegram.setIconSize(QtCore.QSize(13, 13))
        self.btn_footer_telegram.clicked.connect(self.open_telegram_chat)

        self.btn_footer_feedback = None
        try:
            import flow_feedback_dialog as ffd
            lang_code = getattr(self, "current_lang", "pt")
            is_dark_fb = getattr(self, "current_theme", "dark") == "dark"
            acc_fb = getattr(self, "current_accent", "#3FB8AF" if is_dark_fb else "#2FA098")
            self.btn_footer_feedback = QtWidgets.QPushButton(ffd.get_feedback_button_label(lang_code))
            self.btn_footer_feedback.setObjectName("FooterFeedbackBtn")
            self.btn_footer_feedback.setToolTip(ffd.get_feedback_button_tooltip(lang_code))
            ffd.style_footer_feedback_button(self.btn_footer_feedback, is_dark=is_dark_fb, accent=acc_fb, compact=False)
            self.btn_footer_feedback.clicked.connect(
                lambda: ffd.show_feedback_dialog(self, tool_name="Scene Flow", version=SCRIPT_VERSION)
            )
            footer_layout.addWidget(self.btn_footer_feedback)
            footer_layout.addSpacing(4)
        except Exception:
            self.btn_footer_feedback = None

        footer_layout.addWidget(self.lbl_footer_author)
        footer_layout.addSpacing(6)
        footer_layout.addWidget(self.btn_footer_email)
        footer_layout.addWidget(self.btn_footer_whatsapp)
        footer_layout.addWidget(self.btn_footer_telegram)

        self.statusBar().addPermanentWidget(self.footer_widget)

    def update_status_bar_ready(self):
        if not hasattr(self, "lbl_status_left"):
            return
        is_dark = (getattr(self, "current_theme", "dark") == "dark")
        dot_col = "#3FB8AF" if is_dark else "#007A78"
        text_col = "#8B9399" if is_dark else "#5A626A"
        ready_txt = self.tr("status_ready", "Pronto")
        html = (
            "<span style='color: " + dot_col + "; font-size: 11px;'>●</span> "
            "<span style='color: " + text_col + "; font-size: 11.5px;'>" + ready_txt + " · Scene Flow v" + SCRIPT_VERSION + "</span>"
        )
        self.lbl_status_left.setText(html)

    def open_telegram_chat(self):
        """Abre conversa direta com o autor pelo Telegram no navegador."""
        try:
            import webbrowser
            webbrowser.open("https://t.me/nickrauen")
            if hasattr(self, "lbl_status_left"):
                is_dark = (getattr(self, "current_theme", "dark") == "dark")
                dot_col = "#3FB8AF" if is_dark else "#007A78"
                text_col = "#8B9399" if is_dark else "#5A626A"
                self.lbl_status_left.setText("<span style='color: " + dot_col + "; font-size: 11px;'>●</span> <span style='color: " + text_col + "; font-size: 11.5px;'>Abrindo Telegram...</span>")
                QtCore.QTimer.singleShot(3000, self.update_status_bar_ready)
        except Exception:
            pass

    def copy_author_email(self):
        """Copia o endereço de email para o clipboard e exibe uma notificação temporária que fecha automaticamente."""
        email_str = "nicolaurauen@gmail.com"
        try:
            clipboard = QtWidgets.QApplication.clipboard()
            if clipboard:
                clipboard.setText(email_str)
        except Exception:
            pass
        ToastNotification.show_toast(
            self,
            message=f"{self.tr('email_copied_toast')}\n{email_str}",
            duration_ms=2500,
            icon_name="check",
            icon_color="#38bdf8"
        )
        if hasattr(self, "lbl_status_left"):
            toast = self.tr("email_copied_toast")
            self.lbl_status_left.setText("<span style='color: #3FB8AF; font-size: 11px;'>●</span> <span style='color: #E6E8EA; font-size: 11.5px;'>✉ " + toast + " (" + email_str + ")</span>")
            QtCore.QTimer.singleShot(3000, self.update_status_bar_ready)

    def open_whatsapp_chat(self):
        """Abre conversa direta com o autor pelo WhatsApp no navegador."""
        try:
            import webbrowser
            webbrowser.open("https://wa.me/5547997755904")
            if self.statusBar():
                self.statusBar().showMessage("📱 Abrindo conversa do WhatsApp...", 3000)
        except Exception:
            pass

    def toggle_ui_mode(self):
        """Alterna entre Modo Simples (apenas lista de cenas compacta) e Modo Avançado (painel completo)."""
        new_mode = "simple" if getattr(self, "ui_mode", "advanced") == "advanced" else "advanced"
        self.set_ui_mode(new_mode)

    def minimize_window(self):
        """Minimiza a janela principal exibindo uma barra compacta com botões de restaurar e fechar."""
        self.hide()
        if not hasattr(self, "_mini_float_bar") or not self._mini_float_bar:
            self._mini_float_bar = SceneFlowMinimizedBar(self)
        self._mini_float_bar.show_bar()

    def changeEvent(self, event):
        if event.type() == QtCore.QEvent.WindowStateChange:
            if self.isMinimized():
                self.setWindowState(QtCore.Qt.WindowNoState)
                self.minimize_window()
                event.accept()
                return
        super(PulzeSceneManagerUI, self).changeEvent(event)

    def set_ui_mode(self, mode, initial=False):
        """Configura a interface para Modo Simples ou Modo Avançado."""
        self.ui_mode = mode
        self.data["ui_mode"] = mode
        try:
            prefs = load_global_prefs()
            prefs["ui_mode"] = mode
            save_global_prefs(prefs)
        except Exception:
            pass

        accent_color = self.get_current_accent()
        is_dark = (getattr(self, "current_theme", "dark") == "dark")
        btn_normal = "#d4d4d8" if is_dark else "#475569"
        btn_active = "#ffffff" if is_dark else "#0e7490"

        if mode == "simple":
            # Salva largura expandida antes de encolher
            if not initial and self.width() > 500:
                self.saved_expanded_width = self.width()

            # Esconde painel de cards e barra superior de módulos
            if hasattr(self, "scroll_area"):
                self.scroll_area.setVisible(False)
            if hasattr(self, "top_modules_bar"):
                self.top_modules_bar.setVisible(False)

            # Compacta rodapé para caber em janela estreita (345px)
            pass

            # No cabeçalho, oculta seletor de idiomas, tema, paleta e maximizar
            if hasattr(self, "lang_combo"):
                self.lang_combo.setVisible(False)
            if hasattr(self, "theme_frame"):
                self.theme_frame.setVisible(False)
            if hasattr(self, "btn_color_customizer"):
                self.btn_color_customizer.setVisible(False)
            if hasattr(self, "btn_win_max"):
                self.btn_win_max.setVisible(False)
            if hasattr(self, "lbl_ver"):
                self.lbl_ver.setVisible(False)

            # Atualiza o seletor em pílula [ Simples | Avançado ]
            if hasattr(self, "btn_mode_simple"):
                self.btn_mode_simple.blockSignals(True)
                self.btn_mode_simple.setChecked(True)
                self.btn_mode_simple.blockSignals(False)
            if hasattr(self, "btn_mode_advanced"):
                self.btn_mode_advanced.blockSignals(True)
                self.btn_mode_advanced.setChecked(False)
                self.btn_mode_advanced.blockSignals(False)

            # Limites e redimensionamento da janela compacta (espaço confortável sem truncar)
            self.setMinimumSize(375, 480)
            self.setMaximumWidth(440)
            self.resize(385, self.height())

            # No modo simples, ativa imediatamente a cena selecionada no 3ds Max
            if self.current_scene:
                apply_scene_setup(self.current_scene, self.data)
                if hasattr(self, "chk_auto_select_cam") and self.chk_auto_select_cam.isChecked():
                    self.select_camera_in_scene()
        else:
            # Modo Avançado: Restaura largura total e exibe todas as opções
            self.setMaximumWidth(16777215)
            self.setMinimumSize(880, 620)

            if hasattr(self, "scroll_area"):
                self.scroll_area.setVisible(True)
            if hasattr(self, "top_modules_bar"):
                self.top_modules_bar.setVisible(True)

            pass

            if hasattr(self, "lang_combo"):
                self.lang_combo.setVisible(True)
            if hasattr(self, "theme_frame"):
                self.theme_frame.setVisible(True)
            if hasattr(self, "btn_color_customizer"):
                self.btn_color_customizer.setVisible(True)
            if hasattr(self, "btn_win_max"):
                self.btn_win_max.setVisible(True)
            if hasattr(self, "lbl_ver"):
                self.lbl_ver.setVisible(True)

            # Atualiza o seletor em pílula [ Simples | Avançado ]
            if hasattr(self, "btn_mode_simple"):
                self.btn_mode_simple.blockSignals(True)
                self.btn_mode_simple.setChecked(False)
                self.btn_mode_simple.blockSignals(False)
            if hasattr(self, "btn_mode_advanced"):
                self.btn_mode_advanced.blockSignals(True)
                self.btn_mode_advanced.setChecked(True)
                self.btn_mode_advanced.blockSignals(False)

            target_w = max(1360, getattr(self, "saved_expanded_width", 1360))
            self.resize(target_w, self.height())
            if hasattr(self, "splitter"):
                self.splitter.setSizes([340, target_w - 340])

    def on_scene_item_clicked(self, item):
        """Ao clicar em qualquer cena na lista, ativa imediatamente no 3ds Max."""
        modifiers = QtWidgets.QApplication.keyboardModifiers()
        if bool(modifiers & (QtCore.Qt.ControlModifier | QtCore.Qt.ShiftModifier)):
            # Durante multisseleção com Ctrl ou Shift, não aplica a cena ao Max
            return
        row = self.scene_list.row(item)
        if 0 <= row < len(self.data.get("scenes", [])):
            scn = self.data["scenes"][row]
            if getattr(self, "ui_mode", "advanced") == "simple" or (hasattr(self, "chk_auto_apply") and self.chk_auto_apply.isChecked()):
                apply_scene_setup(scn, self.data)
                if hasattr(self, "chk_auto_select_cam") and self.chk_auto_select_cam.isChecked():
                    self.select_camera_in_scene()

    def open_mini_dock(self):
        """Alterna para o modo simples integrado na janela principal."""
        self.set_ui_mode("simple")
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def open_color_customizer(self):
        """Abre o diálogo de personalização de cores de destaque da interface."""
        if hasattr(self, "_color_dlg") and self._color_dlg:
            try:
                self._color_dlg.close()
                self._color_dlg.deleteLater()
            except Exception:
                pass
        self._color_dlg = ColorCustomizerDialog(
            parent=self,
            current_accent=self.get_current_accent(),
            on_color_selected=self.apply_accent_color
        )
        self._color_dlg.show()
        self._color_dlg.raise_()
        self._color_dlg.activateWindow()

    def apply_accent_color(self, hex_color):
        """Aplica a nova cor de destaque (Accent) na interface e persiste globalmente."""
        self.current_accent = hex_color.lower()
        self.data["theme_accent"] = self.current_accent
        SceneManagerData.save(self.data)
        save_global_prefs({"theme_accent": self.current_accent, "theme": self.current_theme, "language": self.current_lang})
        self.apply_theme(self.current_theme, accent_color=self.current_accent)
        if self.statusBar():
            self.statusBar().showMessage(f"🎨 Cor de destaque atualizada para {self.current_accent.upper()}", 3000)

    def get_current_accent(self, is_dark=None):
        if is_dark is None:
            is_dark = (self.current_theme == "dark")
        accent = getattr(self, "current_accent", None)
        if not accent:
            accent = self.data.get("theme_accent")
        if not accent:
            accent = load_global_prefs().get("theme_accent", "#3FB8AF" if is_dark else "#2FA098")
        return accent

    def apply_scene_by_index(self, idx):
        scenes = self.data.get("scenes", [])
        if 0 <= idx < len(scenes):
            if hasattr(self, "scene_list"):
                self.scene_list.setCurrentRow(idx)
            self.apply_current_scene()

    def apply_theme(self, theme_name, accent_color=None):
        """Alterna a interface entre Modo Escuro e Modo Claro, atualiza cor de destaque e persiste."""
        if theme_name not in ("dark", "light"):
            theme_name = "dark"
        self.current_theme = theme_name
        self.data["theme"] = theme_name
        if accent_color:
            self.current_accent = accent_color.lower()
            self.data["theme_accent"] = self.current_accent
        SceneManagerData.save(self.data)
        save_global_prefs({"theme": self.current_theme, "theme_accent": self.get_current_accent()})

        is_dark = (theme_name == "dark")
        accent = self.get_current_accent(is_dark=is_dark)

        # Atualiza estado dos botões do cabeçalho
        if hasattr(self, "btn_dark_theme") and hasattr(self, "btn_light_theme"):
            self.btn_dark_theme.blockSignals(True)
            self.btn_light_theme.blockSignals(True)
            self.btn_dark_theme.setChecked(is_dark)
            self.btn_light_theme.setChecked(not is_dark)
            self.btn_dark_theme.blockSignals(False)
            self.btn_light_theme.blockSignals(False)

        # Aplica folha de estilo principal
        if is_dark:
            self.setStyleSheet(self.get_dark_stylesheet(accent))
        else:
            self.setStyleSheet(self.get_light_stylesheet(accent))

        # Atualiza Status Bar
        if self.statusBar():
            if is_dark:
                self.statusBar().setStyleSheet("""
                    QStatusBar {
                        background-color: #1e1e20;
                        border-top: 1px solid #29292c;
                        color: #8e8e93;
                        font-size: 11px;
                        padding: 2px 8px;
                    }
                """)
            else:
                self.statusBar().setStyleSheet("""
                    QStatusBar {
                        background-color: #e5e7eb;
                        border-top: 1px solid #cbd5e1;
                        color: #475569;
                        font-size: 11px;
                        padding: 2px 8px;
                    }
                """)

        # Atualiza todos os cards recolhíveis
        for card in [getattr(self, 'card_camera', None),
                     getattr(self, 'card_aspect', None),
                     getattr(self, 'card_sun', None),
                     getattr(self, 'card_env', None),
                     getattr(self, 'card_layers', None),
                     getattr(self, 'card_objects', None)]:
            if card and hasattr(card, "update_theme"):
                card.update_theme(theme_name)

        # Atualiza os widgets das cenas
        if hasattr(self, "scene_list"):
            for i in range(self.scene_list.count()):
                it = self.scene_list.item(i)
                w = self.scene_list.itemWidget(it)
                if w and hasattr(w, "update_theme"):
                    w.update_theme(is_dark)
                    w.set_selected_style(selected=(i == self.scene_list.currentRow()))

        # Atualiza os ícones do restante da interface
        self.update_theme_icons(theme_name)

        # Atualiza o Mini Dock se estiver aberto
        if getattr(self, "mini_dock", None) and hasattr(self.mini_dock, "update_style"):
            self.mini_dock.update_style()

    def update_theme_icons(self, theme_name):
        """Atualiza dinamicamente as cores de todos os ícones SVG conforme o tema ativo para manter contraste impecável."""
        is_dark = (theme_name == "dark")
        btn_normal = "#d4d4d8" if is_dark else "#475569"
        btn_active = "#ffffff" if is_dark else "#0e7490"
        accent_color = self.get_current_accent(is_dark=is_dark)
        danger_active = "#fca5a5" if is_dark else "#ef4444"

        # Logotipo Oficial Scene Flow no Cabeçalho
        if hasattr(self, "header_logo_lbl"):
            assets_dir = get_scene_flow_assets_dir()
            logo_name = "scene_flow_logo.png" if is_dark else "scene_flow_logo_light.png"
            logo_path = os.path.join(assets_dir, logo_name)
            if os.path.exists(logo_path):
                pix = QtGui.QPixmap(logo_path)
                self.header_logo_lbl.setPixmap(pix.scaled(24, 24, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation))
                self.header_logo_lbl.setVisible(True)
            else:
                self.header_logo_lbl.setVisible(False)

        # Botões de Tema do Cabeçalho
        if hasattr(self, "btn_dark_theme"):
            dark_icon_color = "#ffffff" if is_dark else "#64748b"
            self.btn_dark_theme.setIcon(get_svg_icon("moon", normal_color=dark_icon_color, active_color="#ffffff", size=18))
        if hasattr(self, "btn_light_theme"):
            light_icon_color = "#ffffff" if not is_dark else "#9ca3af"
            self.btn_light_theme.setIcon(get_svg_icon("sun_theme", normal_color=light_icon_color, active_color="#ffffff", size=18))

        # Botão de Paleta de Cores no Cabeçalho
        if hasattr(self, "btn_color_customizer"):
            self.btn_color_customizer.setIcon(get_svg_icon("palette", normal_color=accent_color, active_color="#ffffff", size=18))

        # Botões de Rodapé (Feedback, Email e WhatsApp)
        if getattr(self, "btn_footer_feedback", None) is not None:
            try:
                import flow_feedback_dialog as ffd
                ffd.style_footer_feedback_button(self.btn_footer_feedback, is_dark=is_dark, accent=accent_color, compact=False)
            except Exception:
                pass
        if hasattr(self, "btn_footer_email"):
            mail_col = "#a1a1aa" if is_dark else "#64748b"
            self.btn_footer_email.setIcon(get_svg_icon("mail", normal_color=mail_col, active_color=btn_active, size=16))
        if hasattr(self, "btn_footer_whatsapp"):
            wa_col = "#22c55e"
            self.btn_footer_whatsapp.setIcon(get_svg_icon("whatsapp", normal_color=wa_col, active_color="#4ade80", size=14))
        if hasattr(self, "btn_footer_telegram"):
            tg_col = "#229ED9"
            self.btn_footer_telegram.setIcon(get_svg_icon("telegram", normal_color=tg_col, active_color="#38bdf8", size=14))
        if hasattr(self, "update_status_bar_ready"):
            self.update_status_bar_ready()

        # Botões de Cenas (painel esquerdo)
        if hasattr(self, "btn_dup_scene"):
            self.btn_dup_scene.setIcon(get_svg_icon("duplicate", normal_color=btn_normal, active_color=btn_active, size=18))
        if hasattr(self, "btn_del_scene"):
            self.btn_del_scene.setIcon(get_svg_icon("trash", normal_color=btn_normal, active_color=danger_active, size=18))

        # Módulos no Topo (Pílulas só com texto conforme Proposta 3)
        if hasattr(self, "module_toggle_buttons"):
            for mod_id, btn in self.module_toggle_buttons.items():
                btn.setIcon(QtGui.QIcon())

        # Câmera
        if hasattr(self, "btn_refresh_cams"):
            self.btn_refresh_cams.setIcon(get_svg_icon("reset", normal_color=btn_normal, active_color=btn_active, size=18))
        if hasattr(self, "btn_grab_viewport"):
            self.btn_grab_viewport.setIcon(get_svg_icon("grab", normal_color=btn_normal, active_color=btn_active, size=18))
        if hasattr(self, "btn_view_cam"):
            self.btn_view_cam.setIcon(get_svg_icon("eye", normal_color=btn_normal, active_color=btn_active, size=18))
        if hasattr(self, "btn_select_cam"):
            self.btn_select_cam.setIcon(get_svg_icon("cursor", normal_color=accent_color, active_color="#ffffff", size=18))
        if hasattr(self, "btn_lock_cam"):
            is_cam_locked = (self.btn_lock_cam.property("locked") == "true")
            cam_lock_color = "#ffffff" if is_cam_locked else ("#71717a" if is_dark else "#94a3b8")
            self.btn_lock_cam.setIcon(get_svg_icon("lock" if is_cam_locked else "unlock", normal_color=cam_lock_color, size=18))

        # Cadeado Aspecto
        if hasattr(self, "btn_lock"):
            lock_color = "#ffffff" if self.aspect_locked else ("#71717a" if is_dark else "#94a3b8")
            self.btn_lock.setIcon(get_svg_icon("lock" if self.aspect_locked else "unlock", normal_color=lock_color, size=18))

        # Sol
        if hasattr(self, "btn_refresh_suns"):
            self.btn_refresh_suns.setIcon(get_svg_icon("reset", normal_color=btn_normal, active_color=btn_active, size=18))

        # Environment
        if hasattr(self, "btn_grab_env"):
            self.btn_grab_env.setIcon(get_svg_icon("grab", normal_color=btn_normal, active_color=btn_active, size=18))

        # Layers
        if hasattr(self, "btn_expand_layers"):
            self.btn_expand_layers.setIcon(get_svg_icon("chevron_down", normal_color=btn_normal, active_color=btn_active, size=18))
        if hasattr(self, "btn_collapse_layers"):
            self.btn_collapse_layers.setIcon(get_svg_icon("chevron_right", normal_color=btn_normal, active_color=btn_active, size=18))
        if hasattr(self, "btn_all_on_layers"):
            self.btn_all_on_layers.setIcon(get_svg_icon("check_all", normal_color=btn_normal, active_color=btn_active, size=18))
        if hasattr(self, "btn_all_off_layers"):
            self.btn_all_off_layers.setIcon(get_svg_icon("uncheck_all", normal_color=btn_normal, active_color=btn_active, size=18))
        if hasattr(self, "btn_grab_layers"):
            self.btn_grab_layers.setIcon(get_svg_icon("grab", normal_color=btn_normal, active_color=btn_active, size=18))

        # Objetos
        if hasattr(self, "btn_add_objs"):
            self.btn_add_objs.setIcon(get_svg_icon("plus", normal_color=btn_normal, active_color=btn_active, size=18))
        if hasattr(self, "btn_rem_obj"):
            self.btn_rem_obj.setIcon(get_svg_icon("minus", normal_color=btn_normal, active_color=danger_active, size=18))
        if hasattr(self, "btn_save_transform"):
            self.btn_save_transform.setIcon(get_svg_icon("pin", normal_color=btn_normal, active_color=btn_active, size=18))
        if hasattr(self, "btn_reset_transform"):
            self.btn_reset_transform.setIcon(get_svg_icon("reset", normal_color=btn_normal, active_color=btn_active, size=18))
        if hasattr(self, "obj_table"):
            self.refresh_objects_table()

    def on_language_changed(self, idx):
        if self.is_updating_ui:
            return
        lang_code = self.lang_combo.itemData(idx)
        if lang_code:
            self.apply_language(lang_code)

    def apply_language(self, lang_code):
        if lang_code not in ("pt", "en", "es"):
            lang_code = "pt"
        self.current_lang = lang_code
        self.data["language"] = lang_code
        SceneManagerData.save(self.data)
        save_global_prefs({"language": lang_code, "theme": self.current_theme, "theme_accent": self.current_accent, "ui_mode": self.ui_mode})
        if hasattr(self, "lang_combo"):
            self.lang_combo.blockSignals(True)
            idx = self.lang_combo.findData(lang_code)
            if idx >= 0:
                self.lang_combo.setCurrentIndex(idx)
            self.lang_combo.blockSignals(False)
        self.retranslate_ui()

    def retranslate_ui(self):
        """Atualiza dinamicamente todos os textos, títulos e tooltips da interface para o idioma selecionado."""
        self.setWindowTitle(self.tr("window_title"))
        if hasattr(self, "lbl_ver"):
            self.lbl_ver.setText(self.tr("app_ver"))

        # Cabeçalho: Idioma e Tema
        if hasattr(self, "lang_combo"):
            self.lang_combo.setToolTip(self.tr("lang_combo_tip"))
        if hasattr(self, "btn_dark_theme"):
            self.btn_dark_theme.setToolTip(self.tr("theme_dark_tip"))
        if hasattr(self, "btn_light_theme"):
            self.btn_light_theme.setToolTip(self.tr("theme_light_tip"))
        if hasattr(self, "btn_color_customizer"):
            self.btn_color_customizer.setToolTip(self.tr("color_customizer_tip"))
        if hasattr(self, "btn_mode_simple"):
            self.btn_mode_simple.setText(self.tr("mode_simple_btn"))
            self.btn_mode_simple.setToolTip(self.tr("mode_simple_tip"))
        if hasattr(self, "btn_mode_advanced"):
            self.btn_mode_advanced.setText(self.tr("mode_advanced_btn"))
            self.btn_mode_advanced.setToolTip(self.tr("mode_advanced_tip"))
        if getattr(self, "btn_footer_feedback", None) is not None:
            try:
                import flow_feedback_dialog as ffd
                lang_code = getattr(self, "current_lang", "pt")
                self.btn_footer_feedback.setText(ffd.get_feedback_button_label(lang_code))
                self.btn_footer_feedback.setToolTip(ffd.get_feedback_button_tooltip(lang_code))
            except Exception:
                pass
        if hasattr(self, "btn_footer_email"):
            self.btn_footer_email.setToolTip(self.tr("tip_footer_email"))
        if hasattr(self, "btn_footer_whatsapp"):
            self.btn_footer_whatsapp.setToolTip(self.tr("tip_footer_whatsapp"))
        if hasattr(self, "btn_win_max"):
            self.btn_win_max.setToolTip(self.tr("tip_win_max"))

        # Barra Superior de Módulos
        if hasattr(self, "lbl_mod_txt"):
            self.lbl_mod_txt.setText(self.tr("modules_lbl"))
        if hasattr(self, "btn_show_all_mods"):
            self.btn_show_all_mods.setText(self.tr("show_all"))
        if hasattr(self, "module_toggle_buttons"):
            for mod_id, btn in self.module_toggle_buttons.items():
                mod_label = self.tr(f"mod_{mod_id}")
                btn.setText(mod_label)
                btn.setIcon(QtGui.QIcon())
                btn.setToolTip(f"{self.tr('modules_lbl')} {mod_label}")

        # Títulos dos Quadrantes (Cards)
        if hasattr(self, "card_camera"):
            self.card_camera.set_title(self.tr("card_camera"))
        if hasattr(self, "card_aspect"):
            self.card_aspect.set_title(self.tr("card_aspect"))
        if hasattr(self, "card_sun"):
            self.card_sun.set_title(self.tr("card_sun"))
        if hasattr(self, "card_env"):
            self.card_env.set_title(self.tr("card_env"))
        if hasattr(self, "card_layers"):
            self.card_layers.set_title(self.tr("card_layers"))
        if hasattr(self, "card_objects"):
            self.card_objects.set_title(self.tr("card_objects"))

        # Painel da Esquerda (Cenas)
        if hasattr(self, "lbl_scenes_title"):
            self.lbl_scenes_title.setText(f"<b>{self.tr('scenes_title')}</b>")
        if hasattr(self, "btn_add_scene"):
            self.btn_add_scene.setText(self.tr("btn_add_scene"))
            self.btn_add_scene.setToolTip(self.tr("tip_add_scene"))
        if hasattr(self, "btn_dup_scene"):
            self.btn_dup_scene.setToolTip(self.tr("tip_dup_scene"))
        if hasattr(self, "btn_del_scene"):
            self.btn_del_scene.setToolTip(self.tr("tip_del_scene"))
        if hasattr(self, "btn_auto_cams"):
            self.btn_auto_cams.setText(self.tr("btn_auto_cams"))
            self.btn_auto_cams.setToolTip(self.tr("tip_auto_cams"))
        if hasattr(self, "chk_auto_apply"):
            self.chk_auto_apply.setText(self.tr("chk_auto_apply"))
        if hasattr(self, "lbl_auto_hint"):
            self.lbl_auto_hint.setText(self.tr("lbl_auto_hint"))
        if hasattr(self, "btn_activate_scene"):
            self.btn_activate_scene.setText(self.tr("btn_activate_scene"))
        if hasattr(self, "btn_batch"):
            self.btn_batch.setText(self.tr("btn_batch"))

        # Quadrante 1: Câmera
        if hasattr(self, "lbl_camera"):
            self.lbl_camera.setText(self.tr("lbl_camera"))
        if hasattr(self, "btn_rename_cam"):
            self.btn_rename_cam.setToolTip(self.tr("tip_rename_cam"))
        if hasattr(self, "btn_refresh_cams"):
            self.btn_refresh_cams.setToolTip(self.tr("tip_refresh_cams"))
        if hasattr(self, "btn_grab_viewport"):
            self.btn_grab_viewport.setToolTip(self.tr("tip_grab_viewport"))
        if hasattr(self, "btn_view_cam"):
            self.btn_view_cam.setToolTip(self.tr("tip_view_cam"))
        if hasattr(self, "btn_select_cam"):
            self.btn_select_cam.setToolTip(self.tr("tip_select_cam"))
        if hasattr(self, "btn_lock_cam"):
            is_locked = (self.btn_lock_cam.property("locked") == "true")
            self.btn_lock_cam.setToolTip(self.tr("tip_lock_cam_locked") if is_locked else self.tr("tip_lock_cam_unlocked"))
        if hasattr(self, "cam_info_lbl"):
            cam_name = self.cam_combo.currentText() if hasattr(self, "cam_combo") else ""
            self.update_camera_info(cam_name)

        # Quadrante 2: Aspecto
        if hasattr(self, "lbl_width"):
            self.lbl_width.setText(self.tr("lbl_width"))
        if hasattr(self, "lbl_height"):
            self.lbl_height.setText(self.tr("lbl_height"))
        if hasattr(self, "lbl_aspect"):
            self.lbl_aspect.setText(self.tr("lbl_aspect"))
        if hasattr(self, "spin_width"):
            self.spin_width.setToolTip(self.tr("tip_width"))
        if hasattr(self, "spin_height"):
            self.spin_height.setToolTip(self.tr("tip_height"))
        if hasattr(self, "spin_aspect"):
            self.spin_aspect.setToolTip(self.tr("tip_aspect_input"))
        if hasattr(self, "btn_lock"):
            self.btn_lock.setToolTip(self.tr("tip_aspect_lock"))

        # Quadrante 3: Sol
        if hasattr(self, "chk_sun_enabled"):
            self.chk_sun_enabled.setToolTip(self.tr("chk_sun_enabled_tip"))
        if hasattr(self, "btn_select_sun"):
            self.btn_select_sun.setToolTip(self.tr("tip_select_sun"))
        if hasattr(self, "btn_refresh_suns"):
            self.btn_refresh_suns.setToolTip(self.tr("tip_refresh_suns"))
        if hasattr(self, "chk_isolate_sun") and self.chk_isolate_sun:
            self.chk_isolate_sun.setText(self.tr("chk_isolate_sun"))
            self.chk_isolate_sun.setToolTip(self.tr("tip_isolate_sun"))

        # Quadrante 4: Environment
        if hasattr(self, "lbl_mode"):
            self.lbl_mode.setText(self.tr("lbl_env_source"))
        if hasattr(self, "rb_env_max"):
            self.rb_env_max.setText(self.tr("env_src_max"))
            self.rb_env_max.setToolTip(self.tr("tip_env_max"))
        if hasattr(self, "rb_env_corona"):
            self.rb_env_corona.setText(self.tr("env_src_corona"))
            self.rb_env_corona.setToolTip(self.tr("tip_env_corona"))
        if hasattr(self, "btn_sync_corona_channels"):
            self.btn_sync_corona_channels.setToolTip(self.tr("tip_sync_env"))
        if hasattr(self, "btn_grab_corona"):
            self.btn_grab_corona.setText(self.tr("btn_grab_f10"))
            self.btn_grab_corona.setToolTip(self.tr("tip_grab_f10"))
        if hasattr(self, "chk_env_enabled"):
            self.chk_env_enabled.setText(self.tr("chk_env_enabled"))
        if hasattr(self, "btn_pick_sme"):
            self.btn_pick_sme.setToolTip(self.tr("tip_pick_sme_env"))
        if hasattr(self, "btn_grab_env"):
            self.btn_grab_env.setToolTip(self.tr("tip_grab_env"))
        if hasattr(self, "lbl_env_channel"):
            self.lbl_env_channel.setText(self.tr("lbl_env_channel"))
        if hasattr(self, "combo_env_channel"):
            self.combo_env_channel.setToolTip(self.tr("tip_env_channel"))
        if hasattr(self, "lbl_rot"):
            self.lbl_rot.setText(self.tr("lbl_rot"))

        if hasattr(self, "corona_env_widgets"):
            for s_id, s_data in self.corona_env_widgets.items():
                if "lbl_title" in s_data:
                    s_data["lbl_title"].setText(self.tr(f"slot_{s_id}"))
                if "chk" in s_data:
                    s_data["chk"].setToolTip(self.tr(f"tip_slot_{s_id}"))
                if "pick" in s_data:
                    s_data["pick"].setToolTip(self.tr("tip_pick_slate"))
                if "combo" in s_data:
                    s_data["combo"].setToolTip(self.tr("tip_combo_ch"))

        # Quadrante 5: Layers
        if hasattr(self, "btn_expand_layers"):
            self.btn_expand_layers.setToolTip(self.tr("tip_expand_layers"))
        if hasattr(self, "btn_collapse_layers"):
            self.btn_collapse_layers.setToolTip(self.tr("tip_collapse_layers"))
        if hasattr(self, "btn_all_on_layers"):
            self.btn_all_on_layers.setToolTip(self.tr("tip_all_on_layers"))
        if hasattr(self, "btn_all_off_layers"):
            self.btn_all_off_layers.setToolTip(self.tr("tip_all_off_layers"))
        if hasattr(self, "btn_grab_layers"):
            self.btn_grab_layers.setToolTip(self.tr("tip_grab_layers"))

        # Quadrante 6: Objetos
        if hasattr(self, "btn_add_objs"):
            self.btn_add_objs.setToolTip(self.tr("tip_add_objs"))
        if hasattr(self, "btn_rem_obj"):
            self.btn_rem_obj.setToolTip(self.tr("tip_rem_obj"))
        if hasattr(self, "btn_save_transform"):
            self.btn_save_transform.setToolTip(self.tr("tip_save_transform"))
        if hasattr(self, "btn_reset_transform"):
            self.btn_reset_transform.setToolTip(self.tr("tip_reset_transform"))
        if hasattr(self, "obj_table"):
            self.obj_table.setHorizontalHeaderLabels([
                "#", self.tr("col_obj"), self.tr("col_visible"), "Cam", "Render", "Transform"
            ])

        # Título da cena sendo configurada
        if hasattr(self, "lbl_scene_config_title"):
            if self.current_scene:
                sname = self.current_scene.get("name", "Cena")
                self.lbl_scene_config_title.setText(f"{self.tr('scene_config_title')}: {sname}")
            else:
                self.lbl_scene_config_title.setText(f"{self.tr('scene_config_title')}: [Nenhuma]")

        # Atualiza itens da lista de cenas
        if hasattr(self, "scene_list"):
            for i in range(self.scene_list.count()):
                if i < len(self.data.get("scenes", [])):
                    scn = self.data["scenes"][i]
                    item = self.scene_list.item(i)
                    if item:
                        item.setText("")
                        tip = self.format_scene_tooltip(scn)
                        item.setToolTip(tip)
                        w = self.scene_list.itemWidget(item)
                        if w and isinstance(w, SceneItemWidget):
                            w.update_scene_data(scn, tooltip_text=tip, lang=self.current_lang)

        if hasattr(self, "update_status_bar_ready"):
            self.update_status_bar_ready()

    def get_dark_stylesheet(self, accent_color=None):
        """Retorna folha de estilo para o Modo Escuro (Proposta 3 - Design Minimalista e Moderno)."""
        accent = accent_color or self.get_current_accent(is_dark=True)
        v = get_accent_variants(accent, is_dark=True)
        acc_base = v["base"]
        acc_hover = v["hover"]
        acc_dark = v["dark"]
        acc_text = v["text"]
        acc_faint = v["faint"]
        acc_faint_active = v["faint_hover"]
        assets_dir = get_scene_flow_assets_dir().replace("\\", "/")
        chk_svg = f"{assets_dir}/chk_check_dark.svg"

        qss = f"""
                        QMainWindow, #CentralWidget, #MainSplitter, #MainScrollArea, #MainScrollViewport, #RightContainer, #TopStripFrame, #BottomStripFrame {{
                background-color: #0F1113;
                color: #E6E8EA;
                font-family: 'Segoe UI', 'Inter', -apple-system, Roboto, sans-serif;
                font-size: 12.5px;
            }}
            QWidget {{
                color: #E6E8EA;
                font-family: 'Segoe UI', 'Inter', -apple-system, Roboto, sans-serif;
            }}

            /* TOPO / CABEÇALHO (52px) */
            #HeaderFrame {{
                background-color: #0F1113;
                border-bottom: 1px solid rgba(255, 255, 255, 0.06);
                min-height: 50px;
                max-height: 52px;
            }}
            #AppTitleLabel {{
                color: #E6E8EA;
                font-size: 13.5px;
                font-weight: 700;
            }}
            #AppVerLabel {{
                color: #7D868D;
                font-size: 11px;
                font-weight: 500;
                margin-left: 2px;
            }}

            /* ABAS DOS MÓDULOS (SOMENTE ESCRITAS - ATIVAS NA COR DE DESTAQUE) */
            #TopModulesBar {{
                background-color: transparent;
                border: none;
            }}
            QPushButton[is_mod_btn="true"] {{
                background-color: transparent;
                border: none;
                border-radius: 0px;
                color: #8B9399;
                font-size: 12.5px;
                font-weight: 500;
                padding: 3px 12px;
                margin: 0px 2px;
            }}
            QPushButton[is_mod_btn="true"]:hover {{
                color: #E6E8EA;
                background-color: transparent;
            }}
            QPushButton[is_mod_btn="true"]:checked {{
                background-color: transparent;
                border: none;
                color: {acc_base};
                font-weight: 600;
            }}
            #ShowAllBtn {{
                background: transparent;
                border: none;
                color: {acc_base};
                font-size: 12.5px;
                font-weight: 600;
                padding: 4px 6px;
            }}
            #ShowAllBtn:hover {{
                color: {acc_hover};
                text-decoration: underline;
                background: transparent;
            }}

            /* BOTÕES DE CONTROLE DE JANELA INTEGRADOS (FRAMELESS) */
            #WinControlBtn {{
                background-color: transparent;
                border: none;
                border-radius: 6px;
                min-width: 26px;
                max-width: 26px;
                min-height: 26px;
                max-height: 26px;
            }}
            #WinControlBtn:hover {{
                background-color: rgba(255, 255, 255, 0.08);
            }}
            #WinCloseBtn {{
                background-color: transparent;
                border: none;
                border-radius: 6px;
                min-width: 26px;
                max-width: 26px;
                min-height: 26px;
                max-height: 26px;
            }}
            #WinCloseBtn:hover {{
                background-color: #EF4444;
            }}

            /* CONTROLES SUPERIORES DIREITOS (IDIOMA, TEMA, MODO) */
            #LangSelectorCombo {{
                background-color: #1C2024;
                border: 1px solid rgba(255, 255, 255, 0.06);
                border-radius: 12px;
                color: #E6E8EA;
                font-size: 11px;
                font-weight: 600;
                padding: 2px 8px;
            }}
            #LangSelectorCombo:hover {{
                border-color: rgba(255, 255, 255, 0.12);
            }}
            #LangSelectorCombo QAbstractItemView {{
                background-color: #1C2024;
                border: 1px solid rgba(255, 255, 255, 0.08);
                color: #E6E8EA;
                selection-background-color: {acc_base};
                selection-color: {acc_text};
            }}
            #ThemeFrame {{
                background-color: #1C2024;
                border: 1px solid rgba(255, 255, 255, 0.06);
                border-radius: 12px;
                padding: 1px;
            }}
            #ThemeBtnDark, #ThemeBtnLight {{
                background-color: transparent;
                border: none;
                border-radius: 10px;
                padding: 2px 4px;
            }}
            #ThemeBtnDark:hover, #ThemeBtnLight:hover {{
                background-color: rgba(255, 255, 255, 0.06);
            }}
            #ThemeBtnDark:checked, #ThemeBtnLight:checked {{
                background-color: {acc_faint_active};
            }}
            #ModeSegmentFrame {{
                background-color: #1C2024;
                border: 1px solid rgba(255, 255, 255, 0.06);
                border-radius: 12px;
                padding: 1px;
            }}
            #ModeSegmentBtn {{
                background-color: transparent;
                border: none;
                border-radius: 10px;
                color: #8B9399;
                font-size: 11px;
                font-weight: 500;
                padding: 2px 8px;
            }}
            #ModeSegmentBtn:hover {{
                color: #E6E8EA;
            }}
            #ModeSegmentBtn:checked {{
                background-color: {acc_base};
                color: {acc_text};
                font-weight: 700;
            }}

            /* PAINEL DA ESQUERDA (340px) */
            #LeftPanel {{
                background-color: transparent;
                border: none;
            }}
            #ScenesHeaderLabel {{
                color: #8B9399;
                font-size: 10.5px;
                font-weight: 600;
                letter-spacing: 1px;
                text-transform: uppercase;
            }}
            #AddSceneBtn {{
                background-color: transparent;
                border: none;
                border-radius: 0px;
                color: {acc_base};
                font-size: 12px;
                font-weight: 600;
                padding: 2px 4px;
            }}
            #AddSceneBtn:hover {{
                background-color: transparent;
                color: #ffffff;
            }}
            #AutoCamsBtn {{
                background-color: {acc_faint};
                border: 1px solid rgba(63, 184, 175, 0.25);
                border-radius: 8px;
                color: {acc_base};
                font-size: 12px;
                font-weight: 600;
                height: 32px;
                padding: 4px 10px;
            }}
            #AutoCamsBtn:hover {{
                background-color: {acc_faint_active};
                border-color: {acc_base};
                color: #ffffff;
            }}
            #AutoCamsBtn:pressed {{
                background-color: rgba(63, 184, 175, 0.25);
            }}

            /* LISTA DE CENAS COM MINIATURAS E ITEM ATIVO */
            QListWidget#SceneListWidget {{
                background-color: transparent;
                border: none;
                outline: none;
            }}
            QListWidget#SceneListWidget::item {{
                background-color: transparent;
                border: none;
                border-radius: 6px;
                margin: 2px 0px;
                padding: 0px;
            }}
            QListWidget#SceneListWidget::item:hover {{
                background-color: rgba(255, 255, 255, 0.03);
            }}
            QListWidget#SceneListWidget::item:selected {{
                background-color: #1C2024;
                border-left: 2px solid {acc_base};
            }}

            /* RODAPÉ DO PAINEL ESQUERDO */
            #AutoSyncBox {{
                background-color: transparent;
                border: none;
                padding: 0px;
                margin: 4px 0px;
            }}
            #AutoSyncCheck, #AutoSelectCamCheck {{
                color: #8B9399;
                font-size: 11.5px;
                font-weight: 500;
                spacing: 6px;
            }}
            #AutoSyncCheck:hover, #AutoSelectCamCheck:hover {{
                color: #E6E8EA;
            }}
            #AutoSyncCheck:checked, #AutoSelectCamCheck:checked {{
                color: #E6E8EA;
            }}
            #AutoSyncHint {{
                display: none;
            }}
            #BatchBtn {{
                background-color: {acc_base};
                border: none;
                border-radius: 8px;
                color: {acc_text};
                font-size: 12.5px;
                font-weight: 700;
                height: 36px;
                padding: 4px 12px;
            }}
            #BatchBtn:hover {{
                background-color: {acc_hover};
                color: {acc_text};
            }}
            #BatchBtn:pressed {{
                background-color: {acc_dark};
            }}
            #PrimaryBtn {{
                background-color: {acc_base};
                border: none;
                border-radius: 8px;
                color: {acc_text};
                font-weight: 700;
                height: 34px;
            }}
            #PrimaryBtn:hover {{
                background-color: {acc_hover};
            }}

            /* ÁREA PRINCIPAL & TÍTULO DE CONFIGURAÇÕES */
            #SceneConfigTitle {{
                color: #8B9399;
                font-size: 10.5px;
                font-weight: 600;
                
                text-transform: uppercase;
                padding: 2px 0px 8px 0px;
            }}

            /* FAIXA SUPERIOR: MÓDULOS SEM BORDAS DE CARDS */
            #CardFrame {{
                background-color: transparent;
                border: none;
                border-radius: 0px;
            }}
            #CardHeader {{
                background-color: transparent;
                border: none;
                padding: 0px 0px 6px 0px;
            }}
            #CardTitle {{
                color: #8B9399;
                font-size: 10.5px;
                font-weight: 600;
                
                text-transform: uppercase;
            }}
            #CardCopyBtn, #CardPasteBtn, #CardMinBtn, #CardCloseBtn {{
                background-color: transparent;
                border: 1px solid transparent;
                border-radius: 7px;
                min-width: 24px;
                max-width: 24px;
                min-height: 24px;
                max-height: 24px;
                padding: 0px;
            }}
            #CardCopyBtn:hover, #CardPasteBtn:hover, #CardMinBtn:hover {{
                background-color: rgba(255, 255, 255, 0.06);
            }}

            /* BOTÕES DE ÍCONE (26x26, transparent, radius 7px) */
            #ActionSquareBtn, #RenameCamBtn, #PipetteBtn, #SelectCamBtn, #LockCamBtn, #LockBtn, #HeaderIconBtn, #FooterIconBtn {{
                background-color: transparent;
                border: 1px solid transparent;
                border-radius: 7px;
                min-width: 26px;
                max-width: 26px;
                min-height: 26px;
                max-height: 26px;
                padding: 0px;
            }}
            #ActionSquareBtn:hover, #RenameCamBtn:hover, #PipetteBtn:hover, #HeaderIconBtn:hover, #FooterIconBtn:hover {{
                background-color: rgba(255, 255, 255, 0.06);
            }}
            #ActionSquareBtn:pressed, #RenameCamBtn:pressed, #PipetteBtn:pressed {{
                background-color: {acc_faint_active};
            }}
            #SelectCamBtn:hover {{
                background-color: rgba(255, 255, 255, 0.06);
            }}
            #LockBtn[locked="true"], #LockCamBtn[locked="true"] {{
                background-color: {acc_faint_active};
                border: 1px solid rgba(63, 184, 175, 0.3);
            }}
            #LockBtn[locked="false"], #LockCamBtn[locked="false"] {{
                background-color: transparent;
                border: 1px solid transparent;
            }}

            /* CAMPOS DE ENTRADA & COMBOS (raio 7px, fundo #1C2024) */
            QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox {{
                background-color: #1C2024;
                border: 1px solid rgba(255, 255, 255, 0.06);
                border-radius: 7px;
                padding: 4px 8px;
                color: #E6E8EA;
                font-size: 11.5px;
            }}
            QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {{
                border: 1px solid {acc_base};
            }}
            QComboBox::drop-down {{
                border: none;
                width: 18px;
            }}
            QComboBox QAbstractItemView {{
                background-color: #1C2024;
                border: 1px solid rgba(255, 255, 255, 0.08);
                color: #E6E8EA;
                selection-background-color: {acc_faint_active};
                selection-color: {acc_base};
                border-radius: 6px;
            }}
            #CamInfoLabel {{
                color: #7D868D;
                font-size: 11px;
                padding: 2px 0px;
            }}

            /* CHIPS DE PROPORÇÃO (RETÂNGULO ARREDONDADO CONFORME REFERÊNCIA) */
            #PresetBtn, .preset-chip {{
                background-color: #1C2024;
                border: 1px solid rgba(255, 255, 255, 0.06);
                border-radius: 6px;
                color: #8B9399;
                font-size: 11px;
                font-weight: 500;
                padding: 0px;
                min-height: 24px;
                max-height: 24px;
                min-width: 38px;
                max-width: 38px;
            }}
            #PresetBtn:hover, .preset-chip:hover {{
                background-color: rgba(255, 255, 255, 0.08);
                color: #E6E8EA;
                border-color: rgba(255, 255, 255, 0.12);
            }}
            #PresetBtn[active="true"], .preset-chip[active="true"] {{
                background-color: {acc_base};
                border: 1px solid {acc_base};
                color: {acc_text};
                font-weight: 700;
            }}
                        #GrabEnvBtn {{
                background-color: #1C2024;
                border: 1px solid rgba(255, 255, 255, 0.06);
                border-radius: 6px;
                color: #8B9399;
                font-size: 11px;
                font-weight: 500;
                padding: 2px 5px;
                min-height: 24px;
                max-height: 24px;
            }}
            #GrabEnvBtn:hover {{
                background-color: rgba(255, 255, 255, 0.08);
                color: #E6E8EA;
                border-color: rgba(255, 255, 255, 0.12);
            }}
            QRadioButton#EnvRadioMax, QRadioButton#EnvRadioCorona {{
                background-color: #1C2024;
                border: 1px solid rgba(255, 255, 255, 0.06);
                border-radius: 12px;
                color: #8B9399;
                font-size: 11px;
                font-weight: 500;
                padding: 3px 10px;
            }}
            QRadioButton#EnvRadioMax::indicator, QRadioButton#EnvRadioCorona::indicator {{
                width: 0px;
                height: 0px;
            }}
            QRadioButton#EnvRadioMax:hover, QRadioButton#EnvRadioCorona:hover {{
                background-color: rgba(255, 255, 255, 0.06);
                color: #E6E8EA;
            }}
            QRadioButton#EnvRadioMax:checked, QRadioButton#EnvRadioCorona:checked {{
                background-color: {acc_base};
                border-color: {acc_base};
                color: {acc_text};
                font-weight: 700;
            }}

            /* PAINÉIS INTERNOS (ÁRVORE DE LAYERS & TABELA DE OBJETOS) */
            QTreeWidget, QTableWidget {{
                background-color: #14171A;
                border: 1px solid rgba(255, 255, 255, 0.06);
                border-radius: 10px;
                color: #E6E8EA;
                outline: none;
                font-size: 12px;
            }}
            QTreeWidget::item {{
                height: 28px;
                border-bottom: 1px solid rgba(255, 255, 255, 0.03);
            }}
            QTreeWidget::item:hover {{
                background-color: rgba(255, 255, 255, 0.03);
            }}
            QTreeWidget::item:selected {{
                background-color: #1C2024;
                color: {acc_base};
            }}
            QTableWidget::item {{
                height: 34px;
                border-bottom: 1px solid rgba(255, 255, 255, 0.04);
            }}
            QTableWidget::item:hover {{
                background-color: rgba(255, 255, 255, 0.03);
            }}
            QTableWidget::item:selected {{
                background-color: #1C2024;
                color: #E6E8EA;
            }}
            QHeaderView::section {{
                background-color: #14171A;
                color: #8B9399;
                padding: 6px 8px;
                border: none;
                border-bottom: 1px solid rgba(255, 255, 255, 0.06);
                font-weight: 600;
                font-size: 10.5px;
                
                text-transform: uppercase;
            }}

            /* CHECKBOXES (indicator 16x16, raio 4px) */
            QCheckBox {{
                spacing: 6px;
                font-size: 11.5px;
                color: #E6E8EA;
            }}
            QCheckBox::indicator {{
                width: 16px;
                height: 16px;
                border-radius: 4px;
                border: 1px solid rgba(255, 255, 255, 0.12);
                background-color: #1C2024;
            }}
            QCheckBox::indicator:hover {{
                border-color: {acc_base};
            }}
            QCheckBox::indicator:checked {{
                background-color: {acc_base};
                border-color: {acc_base};
                image: url("{chk_svg}");
            }}

            /* SCROLLBARS ULTRAFINAS */
            QScrollBar:vertical {{
                background: transparent;
                width: 5px;
                margin: 0px;
            }}
            QScrollBar::handle:vertical {{
                background: rgba(255, 255, 255, 0.12);
                min-height: 24px;
                border-radius: 2px;
            }}
            QScrollBar::handle:vertical:hover {{
                background: rgba(255, 255, 255, 0.24);
            }}
            QScrollBar:horizontal {{
                background: transparent;
                height: 5px;
                margin: 0px;
            }}
            QScrollBar::handle:horizontal {{
                background: rgba(255, 255, 255, 0.12);
                min-width: 24px;
                border-radius: 2px;
            }}
            QScrollBar::handle:horizontal:hover {{
                background: rgba(255, 255, 255, 0.24);
            }}

            /* RODAPÉ DE STATUS (30px) */
            QStatusBar {{
                background-color: #0F1113;
                border-top: 1px solid rgba(255, 255, 255, 0.06);
                color: #8B9399;
                font-size: 11px;
                padding: 2px 10px;
                min-height: 28px;
                max-height: 30px;
            }}
            #FooterAuthor {{
                color: #8B9399;
                font-weight: 500;
                font-size: 11px;
            }}
            #FooterDate {{
                color: #7D868D;
                font-size: 11px;
            }}
            #FooterSep {{
                color: #52525b;
                font-size: 10px;
            }}

            /* MENUS */
            QMenu, QMenu#ThumbnailContextMenu {{
                background-color: #1C2024;
                border: 1px solid rgba(255, 255, 255, 0.12);
                border-radius: 8px;
                color: #E6E8EA;
                padding: 4px;
            }}
            QMenu::item, QMenu#ThumbnailContextMenu::item {{
                padding: 6px 18px;
                border-radius: 4px;
                font-size: 11.5px;
            }}
            QMenu::item:selected, QMenu#ThumbnailContextMenu::item:selected {{
                background-color: {acc_faint_active};
                color: {acc_base};
            }}
            QMenu::separator, QMenu#ThumbnailContextMenu::separator {{
                height: 1px;
                background-color: rgba(255, 255, 255, 0.08);
                margin: 4px 6px;
            }}

            /* SPLITTERS (DIVISÓRIAS INTERATIVAS) */
            QSplitter::handle {{
                background-color: transparent;
            }}
            QSplitter::handle:horizontal {{
                background-color: rgba(255, 255, 255, 0.06);
                width: 1px;
            }}
            QSplitter::handle:horizontal:hover {{
                background-color: {acc_base};
            }}
            QSplitter::handle:vertical {{
                background-color: rgba(255, 255, 255, 0.06);
                height: 1px;
            }}
            QSplitter::handle:vertical:hover {{
                background-color: {acc_base};
            }}
            #BottomStripSplitter::handle:horizontal, #RightVSplitter::handle:vertical, #TopStripSplitter::handle:horizontal {{
                background-color: transparent;
            }}
            #TopStripSplitter::handle:horizontal {{
                width: 5px;
            }}
            #BottomStripSplitter::handle:horizontal {{
                width: 4px;
            }}
            #RightVSplitter::handle:vertical {{
                height: 4px;
            }}
            #BottomStripSplitter::handle:horizontal:hover, #RightVSplitter::handle:vertical:hover {{
                background-color: rgba(255, 255, 255, 0.08);
            }}
        """
        return qss

    def get_light_stylesheet(self, accent_color=None):
        """Retorna folha de estilo para o Modo Claro (derivada harmoniosamente dos mesmos tokens)."""
        accent = accent_color or self.get_current_accent(is_dark=False)
        v = get_accent_variants(accent, is_dark=False)
        acc_base = v["base"]
        acc_hover = v["hover"]
        acc_dark = v["dark"]
        acc_text = v["text"]
        acc_faint = v["faint"]
        acc_faint_active = v["faint_hover"]
        assets_dir = get_scene_flow_assets_dir().replace("\\", "/")
        chk_svg = f"{assets_dir}/chk_check_light.svg"

        qss = f"""
            QMainWindow, #CentralWidget, #MainSplitter, #MainScrollArea, #MainScrollViewport, #RightContainer, #TopStripFrame, #BottomStripFrame {{
                background-color: #F4F6F8;
                color: #111827;
                font-family: 'Segoe UI', 'Inter', -apple-system, Roboto, sans-serif;
                font-size: 12.5px;
            }}
            #TopStripSep {{
                background-color: rgba(0, 0, 0, 0.08);
                border: none;
            }}
            QWidget {{
                color: #111827;
                font-family: 'Segoe UI', 'Inter', -apple-system, Roboto, sans-serif;
            }}

            /* TOPO / CABEÇALHO (52px) */
            #HeaderFrame {{
                background-color: #F4F6F8;
                border-bottom: 1px solid rgba(0, 0, 0, 0.06);
                min-height: 50px;
                max-height: 52px;
            }}
            #AppTitleLabel {{
                color: #111827;
                font-size: 13.5px;
                font-weight: 700;
                
            }}
            #AppVerLabel {{
                color: #9CA3AF;
                font-size: 11px;
                font-weight: 500;
                margin-left: 2px;
            }}

            /* ABAS DOS MÓDULOS (SOMENTE ESCRITAS - ATIVAS NA COR DE DESTAQUE) */
            #TopModulesBar {{
                background-color: transparent;
                border: none;
            }}
            QPushButton[is_mod_btn="true"] {{
                background-color: transparent;
                border: none;
                border-radius: 0px;
                color: #6B7280;
                font-size: 12px;
                font-weight: 500;
                padding: 3px 12px;
                margin: 0px 2px;
            }}
            QPushButton[is_mod_btn="true"]:hover {{
                color: #111827;
                background-color: transparent;
            }}
            QPushButton[is_mod_btn="true"]:checked {{
                background-color: transparent;
                border: none;
                color: {acc_base};
                font-weight: 600;
            }}
            #ShowAllBtn {{
                background: transparent;
                border: none;
                color: {acc_base};
                font-size: 12px;
                font-weight: 600;
                padding: 3px 10px;
            }}
            #ShowAllBtn:hover {{
                color: {acc_hover};
                text-decoration: underline;
                background: transparent;
            }}

            /* BOTÕES DE CONTROLE DE JANELA INTEGRADOS (FRAMELESS) */
            #WinControlBtn {{
                background-color: transparent;
                border: none;
                border-radius: 6px;
                min-width: 26px;
                max-width: 26px;
                min-height: 26px;
                max-height: 26px;
            }}
            #WinControlBtn:hover {{
                background-color: rgba(0, 0, 0, 0.06);
            }}
            #WinCloseBtn {{
                background-color: transparent;
                border: none;
                border-radius: 6px;
                min-width: 26px;
                max-width: 26px;
                min-height: 26px;
                max-height: 26px;
            }}
            #WinCloseBtn:hover {{
                background-color: #EF4444;
            }}
            /* CONTROLES SUPERIORES DIREITOS (IDIOMA, TEMA, MODO) */
            #LangSelectorCombo {{
                background-color: #FFFFFF;
                border: 1px solid rgba(0, 0, 0, 0.08);
                border-radius: 12px;
                color: #111827;
                font-size: 11px;
                font-weight: 600;
                padding: 2px 8px;
            }}
            #LangSelectorCombo:hover {{
                border-color: rgba(0, 0, 0, 0.16);
            }}
            #LangSelectorCombo QAbstractItemView {{
                background-color: #FFFFFF;
                border: 1px solid rgba(0, 0, 0, 0.1);
                color: #111827;
                selection-background-color: {acc_base};
                selection-color: {acc_text};
            }}
            #ThemeFrame {{
                background-color: #FFFFFF;
                border: 1px solid rgba(0, 0, 0, 0.08);
                border-radius: 12px;
                padding: 1px;
            }}
            #ThemeBtnDark, #ThemeBtnLight {{
                background-color: transparent;
                border: none;
                border-radius: 10px;
                padding: 2px 4px;
            }}
            #ThemeBtnDark:hover, #ThemeBtnLight:hover {{
                background-color: rgba(0, 0, 0, 0.05);
            }}
            #ThemeBtnDark:checked, #ThemeBtnLight:checked {{
                background-color: {acc_faint_active};
            }}
            #ModeSegmentFrame {{
                background-color: #FFFFFF;
                border: 1px solid rgba(0, 0, 0, 0.08);
                border-radius: 12px;
                padding: 1px;
            }}
            #ModeSegmentBtn {{
                background-color: transparent;
                border: none;
                border-radius: 10px;
                color: #6B7280;
                font-size: 11px;
                font-weight: 500;
                padding: 2px 8px;
            }}
            #ModeSegmentBtn:hover {{
                color: #111827;
            }}
            #ModeSegmentBtn:checked {{
                background-color: {acc_base};
                color: {acc_text};
                font-weight: 700;
            }}

            /* PAINEL DA ESQUERDA (340px) */
            #LeftPanel {{
                background-color: transparent;
                border: none;
            }}
            #ScenesHeaderLabel {{
                color: #6B7280;
                font-size: 10.5px;
                font-weight: 600;
                letter-spacing: 1px;
                text-transform: uppercase;
            }}
            #AddSceneBtn {{
                background-color: transparent;
                border: none;
                border-radius: 0px;
                color: {acc_base};
                font-size: 12px;
                font-weight: 600;
                padding: 2px 4px;
            }}
            #AddSceneBtn:hover {{
                background-color: transparent;
                color: {acc_hover};
            }}
            #AutoCamsBtn {{
                background-color: {acc_faint};
                border: 1px solid rgba(47, 160, 152, 0.3);
                border-radius: 8px;
                color: {acc_base};
                font-size: 12px;
                font-weight: 600;
                height: 32px;
                padding: 4px 10px;
            }}
            #AutoCamsBtn:hover {{
                background-color: {acc_faint_active};
                border-color: {acc_base};
            }}
            #AutoCamsBtn:pressed {{
                background-color: rgba(47, 160, 152, 0.25);
            }}

            /* LISTA DE CENAS COM MINIATURAS E ITEM ATIVO */
            QListWidget#SceneListWidget {{
                background-color: transparent;
                border: none;
                outline: none;
            }}
            QListWidget#SceneListWidget::item {{
                background-color: transparent;
                border: none;
                border-radius: 6px;
                margin: 2px 0px;
                padding: 0px;
            }}
            QListWidget#SceneListWidget::item:hover {{
                background-color: rgba(0, 0, 0, 0.03);
            }}
            QListWidget#SceneListWidget::item:selected {{
                background-color: #FFFFFF;
                border-left: 2px solid {acc_base};
            }}

            /* RODAPÉ DO PAINEL ESQUERDO */
            #AutoSyncBox {{
                background-color: transparent;
                border: none;
                padding: 0px;
                margin: 4px 0px;
            }}
            #AutoSyncCheck, #AutoSelectCamCheck {{
                color: #6B7280;
                font-size: 11.5px;
                font-weight: 500;
                spacing: 6px;
            }}
            #AutoSyncCheck:hover, #AutoSelectCamCheck:hover {{
                color: #111827;
            }}
            #AutoSyncCheck:checked, #AutoSelectCamCheck:checked {{
                color: #111827;
            }}
            #AutoSyncHint {{
                display: none;
            }}
            #BatchBtn {{
                background-color: {acc_base};
                border: none;
                border-radius: 8px;
                color: {acc_text};
                font-size: 12.5px;
                font-weight: 700;
                height: 36px;
                padding: 4px 12px;
            }}
            #BatchBtn:hover {{
                background-color: {acc_hover};
            }}
            #BatchBtn:pressed {{
                background-color: {acc_dark};
            }}
            #PrimaryBtn {{
                background-color: {acc_base};
                border: none;
                border-radius: 8px;
                color: {acc_text};
                font-weight: 700;
                height: 34px;
            }}
            #PrimaryBtn:hover {{
                background-color: {acc_hover};
            }}

            /* ÁREA PRINCIPAL & TÍTULO DE CONFIGURAÇÕES */
            #SceneConfigTitle {{
                color: #6B7280;
                font-size: 10.5px;
                font-weight: 600;
                
                text-transform: uppercase;
                padding: 2px 0px 8px 0px;
            }}

            /* FAIXA SUPERIOR: MÓDULOS SEM BORDAS DE CARDS */
            #CardFrame {{
                background-color: transparent;
                border: none;
                border-radius: 0px;
            }}
            #CardHeader {{
                background-color: transparent;
                border: none;
                padding: 0px 0px 6px 0px;
            }}
            #CardTitle {{
                color: #6B7280;
                font-size: 10.5px;
                font-weight: 600;
                
                text-transform: uppercase;
            }}
            #CardCopyBtn, #CardPasteBtn, #CardMinBtn, #CardCloseBtn {{
                background-color: transparent;
                border: 1px solid transparent;
                border-radius: 7px;
                min-width: 24px;
                max-width: 24px;
                min-height: 24px;
                max-height: 24px;
                padding: 0px;
            }}
            #CardCopyBtn:hover, #CardPasteBtn:hover, #CardMinBtn:hover {{
                background-color: rgba(0, 0, 0, 0.05);
            }}

            /* BOTÕES DE ÍCONE (26x26, transparent, radius 7px) */
            #ActionSquareBtn, #RenameCamBtn, #PipetteBtn, #SelectCamBtn, #LockCamBtn, #LockBtn, #HeaderIconBtn, #FooterIconBtn {{
                background-color: transparent;
                border: 1px solid transparent;
                border-radius: 7px;
                min-width: 26px;
                max-width: 26px;
                min-height: 26px;
                max-height: 26px;
                padding: 0px;
            }}
            #ActionSquareBtn:hover, #RenameCamBtn:hover, #PipetteBtn:hover, #HeaderIconBtn:hover, #FooterIconBtn:hover {{
                background-color: rgba(0, 0, 0, 0.05);
            }}
            #ActionSquareBtn:pressed, #RenameCamBtn:pressed, #PipetteBtn:pressed {{
                background-color: {acc_faint_active};
            }}
            #SelectCamBtn:hover {{
                background-color: rgba(0, 0, 0, 0.05);
            }}
            #LockBtn[locked="true"], #LockCamBtn[locked="true"] {{
                background-color: {acc_faint_active};
                border: 1px solid rgba(47, 160, 152, 0.3);
            }}
            #LockBtn[locked="false"], #LockCamBtn[locked="false"] {{
                background-color: transparent;
                border: 1px solid transparent;
            }}

            /* CAMPOS DE ENTRADA & COMBOS (raio 7px, fundo #FFFFFF) */
            QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox {{
                background-color: #FFFFFF;
                border: 1px solid rgba(0, 0, 0, 0.08);
                border-radius: 7px;
                padding: 4px 8px;
                color: #111827;
                font-size: 11.5px;
            }}
            QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {{
                border: 1px solid {acc_base};
            }}
            QComboBox::drop-down {{
                border: none;
                width: 18px;
            }}
            QComboBox QAbstractItemView {{
                background-color: #FFFFFF;
                border: 1px solid rgba(0, 0, 0, 0.1);
                color: #111827;
                selection-background-color: {acc_faint_active};
                selection-color: {acc_base};
                border-radius: 6px;
            }}
            #CamInfoLabel {{
                color: #9CA3AF;
                font-size: 11px;
                padding: 2px 0px;
            }}

            /* CHIPS DE PROPORÇÃO E ORIGEM (RETÂNGULO ARREDONDADO) */
            #PresetBtn, .preset-chip {{
                background-color: #FFFFFF;
                border: 1px solid rgba(0, 0, 0, 0.10);
                border-radius: 6px;
                color: #6B7280;
                font-size: 11px;
                font-weight: 500;
                padding: 0px;
                min-height: 24px;
                max-height: 24px;
                min-width: 38px;
                max-width: 38px;
            }}
            #PresetBtn:hover, .preset-chip:hover {{
                background-color: rgba(0, 0, 0, 0.04);
                color: #111827;
                border-color: rgba(0, 0, 0, 0.16);
            }}
            #PresetBtn[active="true"], .preset-chip[active="true"] {{
                background-color: {acc_base};
                border: 1px solid {acc_base};
                color: {acc_text};
                font-weight: 700;
            }}
                        #GrabEnvBtn {{
                background-color: #FFFFFF;
                border: 1px solid rgba(0, 0, 0, 0.08);
                border-radius: 6px;
                color: #4B5563;
                font-size: 11px;
                font-weight: 500;
                padding: 2px 5px;
                min-height: 24px;
                max-height: 24px;
            }}
            #GrabEnvBtn:hover {{
                background-color: rgba(0, 0, 0, 0.04);
                color: #111827;
                border-color: rgba(0, 0, 0, 0.12);
            }}
            QRadioButton#EnvRadioMax, QRadioButton#EnvRadioCorona {{
                background-color: #FFFFFF;
                border: 1px solid rgba(0, 0, 0, 0.08);
                border-radius: 12px;
                color: #6B7280;
                font-size: 11px;
                font-weight: 500;
                padding: 3px 10px;
            }}
            QRadioButton#EnvRadioMax::indicator, QRadioButton#EnvRadioCorona::indicator {{
                width: 0px;
                height: 0px;
            }}
            QRadioButton#EnvRadioMax:hover, QRadioButton#EnvRadioCorona:hover {{
                background-color: rgba(0, 0, 0, 0.04);
                color: #111827;
            }}
            QRadioButton#EnvRadioMax:checked, QRadioButton#EnvRadioCorona:checked {{
                background-color: {acc_base};
                border-color: {acc_base};
                color: {acc_text};
                font-weight: 700;
            }}

            /* PAINÉIS INTERNOS (ÁRVORE DE LAYERS & TABELA DE OBJETOS) */
            QTreeWidget, QTableWidget {{
                background-color: #FFFFFF;
                border: 1px solid rgba(0, 0, 0, 0.08);
                border-radius: 10px;
                color: #111827;
                outline: none;
                font-size: 12px;
            }}
            QTreeWidget::item {{
                height: 28px;
                border-bottom: 1px solid rgba(0, 0, 0, 0.03);
            }}
            QTreeWidget::item:hover {{
                background-color: rgba(0, 0, 0, 0.02);
            }}
            QTreeWidget::item:selected {{
                background-color: #F8FAFC;
                color: {acc_base};
            }}
            QTableWidget::item {{
                height: 34px;
                border-bottom: 1px solid rgba(0, 0, 0, 0.04);
            }}
            QTableWidget::item:hover {{
                background-color: rgba(0, 0, 0, 0.02);
            }}
            QTableWidget::item:selected {{
                background-color: #F8FAFC;
                color: #111827;
            }}
            QHeaderView::section {{
                background-color: #FFFFFF;
                color: #6B7280;
                padding: 6px 8px;
                border: none;
                border-bottom: 1px solid rgba(0, 0, 0, 0.08);
                font-weight: 600;
                font-size: 10.5px;
                
                text-transform: uppercase;
            }}

            /* CHECKBOXES (indicator 16x16, raio 4px) */
            QCheckBox {{
                spacing: 6px;
                font-size: 11.5px;
                color: #111827;
            }}
            QCheckBox::indicator {{
                width: 16px;
                height: 16px;
                border-radius: 4px;
                border: 1px solid rgba(0, 0, 0, 0.16);
                background-color: #FFFFFF;
            }}
            QCheckBox::indicator:hover {{
                border-color: {acc_base};
            }}
            QCheckBox::indicator:checked {{
                background-color: {acc_base};
                border-color: {acc_base};
                image: url("{chk_svg}");
            }}

            /* SCROLLBARS ULTRAFINAS */
            QScrollBar:vertical {{
                background: transparent;
                width: 5px;
                margin: 0px;
            }}
            QScrollBar::handle:vertical {{
                background: rgba(0, 0, 0, 0.15);
                min-height: 24px;
                border-radius: 2px;
            }}
            QScrollBar::handle:vertical:hover {{
                background: rgba(0, 0, 0, 0.28);
            }}
            QScrollBar:horizontal {{
                background: transparent;
                height: 5px;
                margin: 0px;
            }}
            QScrollBar::handle:horizontal {{
                background: rgba(0, 0, 0, 0.15);
                min-width: 24px;
                border-radius: 2px;
            }}
            QScrollBar::handle:horizontal:hover {{
                background: rgba(0, 0, 0, 0.28);
            }}

            /* RODAPÉ DE STATUS (30px) */
            QStatusBar {{
                background-color: #F4F6F8;
                border-top: 1px solid rgba(0, 0, 0, 0.06);
                color: #6B7280;
                font-size: 11px;
                padding: 2px 10px;
                min-height: 28px;
                max-height: 30px;
            }}
            #FooterAuthor {{
                color: #6B7280;
                font-weight: 500;
                font-size: 11px;
            }}
            #FooterDate {{
                color: #9CA3AF;
                font-size: 11px;
            }}
            #FooterSep {{
                color: #CBD5E1;
                font-size: 10px;
            }}

            /* MENUS */
            QMenu, QMenu#ThumbnailContextMenu {{
                background-color: #FFFFFF;
                border: 1px solid rgba(0, 0, 0, 0.12);
                border-radius: 8px;
                color: #111827;
                padding: 4px;
            }}
            QMenu::item, QMenu#ThumbnailContextMenu::item {{
                padding: 6px 18px;
                border-radius: 4px;
                font-size: 11.5px;
            }}
            QMenu::item:selected, QMenu#ThumbnailContextMenu::item:selected {{
                background-color: {acc_faint_active};
                color: {acc_base};
            }}
            QMenu::separator, QMenu#ThumbnailContextMenu::separator {{
                height: 1px;
                background-color: rgba(0, 0, 0, 0.08);
                margin: 4px 6px;
            }}

            /* SPLITTERS (DIVISÓRIAS INTERATIVAS) */
            QSplitter::handle {{
                background-color: transparent;
            }}
            QSplitter::handle:horizontal {{
                background-color: rgba(0, 0, 0, 0.08);
                width: 1px;
            }}
            QSplitter::handle:horizontal:hover {{
                background-color: {acc_base};
            }}
            QSplitter::handle:vertical {{
                background-color: rgba(0, 0, 0, 0.08);
                height: 1px;
            }}
            QSplitter::handle:vertical:hover {{
                background-color: {acc_base};
            }}
            #BottomStripSplitter::handle:horizontal, #RightVSplitter::handle:vertical, #TopStripSplitter::handle:horizontal {{
                background-color: transparent;
            }}
            #TopStripSplitter::handle:horizontal {{
                width: 5px;
            }}
            #BottomStripSplitter::handle:horizontal {{
                width: 4px;
            }}
            #RightVSplitter::handle:vertical {{
                height: 4px;
            }}
            #BottomStripSplitter::handle:horizontal:hover, #RightVSplitter::handle:vertical:hover {{
                background-color: rgba(0, 0, 0, 0.08);
            }}
        """
        return qss

    def setup_ui(self):
        self.setAttribute(QtCore.Qt.WA_StyledBackground, True)
        main_widget = QtWidgets.QWidget()
        main_widget.setObjectName("CentralWidget")
        main_widget.setAttribute(QtCore.Qt.WA_StyledBackground, True)
        self.setCentralWidget(main_widget)
        main_layout = QtWidgets.QVBoxLayout(main_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # SPLITTER: Painel de Cenas (Esquerda) e Painel de Quadrantes (Direita)
        splitter = QtWidgets.QSplitter(QtCore.Qt.Horizontal)
        splitter.setObjectName("MainSplitter")
        self.splitter = splitter

        # -------------------------------------------------------------
        # PAINEL DA ESQUERDA: LISTA DE CENAS & BATCH RENDER
        # -------------------------------------------------------------
        left_panel = QtWidgets.QWidget()
        left_panel.setObjectName("LeftPanel")
        left_panel.setMinimumWidth(250)
        left_panel.setMaximumWidth(550)
        self.left_panel = left_panel
        left_layout = QtWidgets.QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(8)

        # Header Cenas (Rótulo CENAS + "+ Nova" + ícones duplicar e excluir)
        scenes_header = QtWidgets.QHBoxLayout()
        scenes_header.setContentsMargins(0, 0, 0, 0)
        scenes_header.setSpacing(6)

        self.lbl_scenes_title = QtWidgets.QLabel(self.tr("scenes_title"))
        self.lbl_scenes_title.setObjectName("ScenesHeaderLabel")
        scenes_header.addWidget(self.lbl_scenes_title)
        scenes_header.addStretch()

        self.btn_add_scene = QtWidgets.QPushButton(self.tr("btn_add_scene"))
        self.btn_add_scene.setObjectName("AddSceneBtn")
        self.btn_add_scene.setToolTip(self.tr("tip_add_scene"))
        self.btn_add_scene.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_add_scene.clicked.connect(self.add_new_scene)

        self.btn_dup_scene = QtWidgets.QPushButton()
        self.btn_dup_scene.setObjectName("ActionSquareBtn")
        self.btn_dup_scene.setIcon(get_svg_icon("duplicate", normal_color="#8B9399", active_color="#ffffff", size=16))
        self.btn_dup_scene.setIconSize(QtCore.QSize(14, 14))
        self.btn_dup_scene.setFixedSize(26, 26)
        self.btn_dup_scene.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_dup_scene.setToolTip(self.tr("tip_dup_scene"))
        self.btn_dup_scene.clicked.connect(self.duplicate_scene)

        self.btn_del_scene = QtWidgets.QPushButton()
        self.btn_del_scene.setObjectName("ActionSquareBtn")
        self.btn_del_scene.setIcon(get_svg_icon("trash", normal_color="#8B9399", active_color="#fca5a5", size=16))
        self.btn_del_scene.setIconSize(QtCore.QSize(14, 14))
        self.btn_del_scene.setFixedSize(26, 26)
        self.btn_del_scene.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_del_scene.setToolTip(self.tr("tip_del_scene"))
        self.btn_del_scene.clicked.connect(self.delete_scene)

        scenes_header.addWidget(self.btn_add_scene)
        scenes_header.addWidget(self.btn_dup_scene)
        scenes_header.addWidget(self.btn_del_scene)
        left_layout.addLayout(scenes_header)

        # BOTÃO SECUNDÁRIO: ATUALIZAR LISTA (8% fundo accent)
        self.btn_auto_cams = QtWidgets.QPushButton(self.tr("btn_auto_cams"))
        self.btn_auto_cams.setObjectName("AutoCamsBtn")
        self.btn_auto_cams.setFixedHeight(32)
        self.btn_auto_cams.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_auto_cams.setToolTip(self.tr("tip_auto_cams"))
        self.btn_auto_cams.clicked.connect(self.create_scenes_from_all_cameras)
        left_layout.addWidget(self.btn_auto_cams)

        # Lista de Cenas com Rolagem Fina
        self.scene_list = SceneListWidget()
        self.scene_list.setObjectName("SceneListWidget")
        self.scene_list.currentRowChanged.connect(self.on_scene_selected)
        self.scene_list.itemClicked.connect(self.on_scene_item_clicked)
        self.scene_list.itemDoubleClicked.connect(self.apply_current_scene)
        self.scene_list.itemSelectionChanged.connect(self.update_scene_item_selection_styles)
        self.scene_list.order_changed.connect(self.on_scene_order_changed)

        scene_del_shortcut = QtWidgets.QShortcut(QtGui.QKeySequence(QtCore.Qt.Key_Delete), self.scene_list)
        scene_del_shortcut.activated.connect(self.delete_scene)

        left_layout.addWidget(self.scene_list, stretch=1)

        # RODAPÉ DO PAINEL ESQUERDO: CHECKBOXES E BATCH RENDER
        auto_box = QtWidgets.QWidget()
        auto_box.setObjectName("AutoSyncBox")
        auto_box_layout = QtWidgets.QVBoxLayout(auto_box)
        auto_box_layout.setContentsMargins(0, 4, 0, 4)
        auto_box_layout.setSpacing(6)

        self.chk_auto_apply = QtWidgets.QCheckBox(self.tr("chk_auto_apply"))
        self.chk_auto_apply.setObjectName("AutoSyncCheck")
        self.chk_auto_apply.setChecked(True)
        self.chk_auto_apply.setCursor(QtCore.Qt.PointingHandCursor)
        self.chk_auto_apply.toggled.connect(self.on_auto_apply_toggled)

        self.lbl_auto_hint = QtWidgets.QLabel()
        self.lbl_auto_hint.setVisible(False)

        self.chk_auto_select_cam = QtWidgets.QCheckBox(self.tr("chk_auto_select_cam"))
        self.chk_auto_select_cam.setObjectName("AutoSelectCamCheck")
        self.chk_auto_select_cam.setChecked(False)
        self.chk_auto_select_cam.setCursor(QtCore.Qt.PointingHandCursor)
        self.chk_auto_select_cam.setToolTip(self.tr("lbl_auto_select_cam_hint"))

        auto_box_layout.addWidget(self.chk_auto_apply)
        auto_box_layout.addWidget(self.chk_auto_select_cam)
        left_layout.addWidget(auto_box)

        # Botão Manual (visível somente se desabilitar o automático)
        self.btn_activate_scene = QtWidgets.QPushButton(self.tr("btn_activate_scene"))
        self.btn_activate_scene.setObjectName("PrimaryBtn")
        self.btn_activate_scene.setFixedHeight(34)
        self.btn_activate_scene.clicked.connect(self.apply_current_scene)
        self.btn_activate_scene.setVisible(False)
        left_layout.addWidget(self.btn_activate_scene)

        # Botão Batch Render
        self.btn_batch = QtWidgets.QPushButton(self.tr("btn_batch"))
        self.btn_batch.setObjectName("BatchBtn")
        self.btn_batch.setFixedHeight(32)
        self.btn_batch.clicked.connect(self.open_batch_render)
        left_layout.addWidget(self.btn_batch)

        splitter.addWidget(left_panel)

        # -------------------------------------------------------------
        # PAINEL DA DIREITA: QUADRANTES (CARDS)
        # -------------------------------------------------------------
        scroll_area = QtWidgets.QScrollArea()
        scroll_area.setObjectName("MainScrollArea")
        scroll_area.setAttribute(QtCore.Qt.WA_StyledBackground, True)
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QtWidgets.QFrame.NoFrame)
        scroll_area.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        if scroll_area.viewport():
            scroll_area.viewport().setObjectName("MainScrollViewport")
            scroll_area.viewport().setAttribute(QtCore.Qt.WA_StyledBackground, True)
        self.scroll_area = scroll_area

        right_container = QtWidgets.QWidget()
        right_container.setObjectName("RightContainer")
        right_container.setAttribute(QtCore.Qt.WA_StyledBackground, True)
        right_layout = QtWidgets.QVBoxLayout(right_container)
        right_layout.setContentsMargins(12, 10, 12, 10)
        right_layout.setSpacing(12)

        # TÍTULO DE CONFIGURAÇÃO DA CENA ATUAL (Conforme Proposta 3: CONFIGURAÇÕES  Nome_Cena)
        self.lbl_scene_config_title = SceneConfigTitleLabel(f"{self.tr('scene_config_title')}: [Nenhuma]")
        right_layout.addWidget(self.lbl_scene_config_title)

        # QUADRANTE 1: CÂMERA
        self.card_camera = CollapsibleCard(self.tr("card_camera"), icon_name="camera")
        self.build_camera_quadrant(self.card_camera.content_layout)

        # QUADRANTE 2: ASPECTO & RESOLUÇÃO
        self.card_aspect = CollapsibleCard(self.tr("card_aspect"), icon_name="aspect")
        self.build_aspect_quadrant(self.card_aspect.content_layout)

        # QUADRANTE 3: SOL
        self.card_sun = CollapsibleCard(self.tr("card_sun"), icon_name="sun")
        self.build_sun_quadrant(self.card_sun.content_layout)

        # QUADRANTE 4: ENVIRONMENT
        self.card_env = CollapsibleCard(self.tr("card_env"), icon_name="env")
        self.build_env_quadrant(self.card_env.content_layout)

        # QUADRANTE 5: LAYERS
        self.card_layers = CollapsibleCard(self.tr("card_layers"), icon_name="layers")
        self.build_layers_quadrant(self.card_layers.content_layout)

        # QUADRANTE 6: OBJETOS
        self.card_objects = CollapsibleCard(self.tr("card_objects"), icon_name="objects")
        self.build_objects_quadrant(self.card_objects.content_layout)

        # Conexão de Copiar / Colar de cada quadrante
        self.card_camera.copy_requested.connect(lambda: self.copy_quadrant("camera", self.card_camera))
        self.card_camera.paste_requested.connect(lambda: self.paste_quadrant("camera", self.card_camera))

        self.card_aspect.copy_requested.connect(lambda: self.copy_quadrant("aspect", self.card_aspect))
        self.card_aspect.paste_requested.connect(lambda: self.paste_quadrant("aspect", self.card_aspect))

        self.card_sun.copy_requested.connect(lambda: self.copy_quadrant("sun", self.card_sun))
        self.card_sun.paste_requested.connect(lambda: self.paste_quadrant("sun", self.card_sun))

        self.card_env.copy_requested.connect(lambda: self.copy_quadrant("env", self.card_env))
        self.card_env.paste_requested.connect(lambda: self.paste_quadrant("env", self.card_env))

        self.card_layers.copy_requested.connect(lambda: self.copy_quadrant("layers", self.card_layers))
        self.card_layers.paste_requested.connect(lambda: self.paste_quadrant("layers", self.card_layers))

        self.card_objects.copy_requested.connect(lambda: self.copy_quadrant("objects", self.card_objects))
        self.card_objects.paste_requested.connect(lambda: self.paste_quadrant("objects", self.card_objects))

        # Size policies
        self.card_camera.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Preferred)
        self.card_aspect.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Preferred)
        self.card_sun.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Preferred)
        self.card_env.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Preferred)
        self.card_layers.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)
        self.card_objects.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)

        # FAIXA SUPERIOR COMPACTA EM 3 COLUNAS COM SPLITTER INTERATIVO
        top_strip = QtWidgets.QFrame()
        top_strip.setObjectName("TopStripFrame")
        top_strip.setAttribute(QtCore.Qt.WA_StyledBackground, True)
        top_strip_layout = QtWidgets.QHBoxLayout(top_strip)
        top_strip_layout.setContentsMargins(0, 0, 0, 0)
        top_strip_layout.setSpacing(0)

        # Coluna 1: Câmera & Sol com divisor horizontal discreto
        col1 = QtWidgets.QWidget()
        col1.setMinimumWidth(220)
        col1_layout = QtWidgets.QVBoxLayout(col1)
        col1_layout.setContentsMargins(0, 0, 8, 0)
        col1_layout.setSpacing(10)

        sep_cam_sun = QtWidgets.QFrame()
        sep_cam_sun.setObjectName("TopStripSep")
        sep_cam_sun.setFrameShape(QtWidgets.QFrame.HLine)
        sep_cam_sun.setFixedHeight(1)
        sep_cam_sun.setStyleSheet("background-color: rgba(255, 255, 255, 0.06); border: none;")

        col1_layout.addWidget(self.card_camera)
        col1_layout.addWidget(sep_cam_sun)
        col1_layout.addWidget(self.card_sun)
        col1_layout.addStretch()

        # Coluna 2: Aspecto (Largura mínima garantida 270px para não cortar nenhum botão)
        col2 = QtWidgets.QWidget()
        col2.setMinimumWidth(270)
        col2_layout = QtWidgets.QVBoxLayout(col2)
        col2_layout.setContentsMargins(6, 0, 6, 0)
        col2_layout.setSpacing(10)
        col2_layout.addWidget(self.card_aspect)
        col2_layout.addStretch()

        # Coluna 3: Environment
        col3 = QtWidgets.QWidget()
        col3.setMinimumWidth(380)
        col3_layout = QtWidgets.QVBoxLayout(col3)
        col3_layout.setContentsMargins(8, 0, 0, 0)
        col3_layout.setSpacing(10)
        col3_layout.addWidget(self.card_env)
        col3_layout.addStretch()

        class _ThinSplitterHandle(QtWidgets.QSplitterHandle):
            def __init__(self, orientation, parent, owner):
                super().__init__(orientation, parent)
                self._owner = owner

            def paintEvent(self, event):
                p = QtGui.QPainter(self)
                is_dark = (getattr(self._owner, "current_theme", "dark") == "dark")
                col = QtGui.QColor(255, 255, 255, 15) if is_dark else QtGui.QColor(0, 0, 0, 20)
                p.fillRect(self.width() // 2, 0, 1, self.height(), col)

        class _ThinSplitter(QtWidgets.QSplitter):
            def __init__(self, orientation, owner, parent=None):
                super().__init__(orientation, parent)
                self._owner = owner

            def createHandle(self):
                return _ThinSplitterHandle(self.orientation(), self, self._owner)

        top_strip_splitter = _ThinSplitter(QtCore.Qt.Horizontal, self)
        top_strip_splitter.setObjectName("TopStripSplitter")
        top_strip_splitter.setHandleWidth(5)
        top_strip_splitter.setChildrenCollapsible(False)
        top_strip_splitter.addWidget(col1)
        top_strip_splitter.addWidget(col2)
        top_strip_splitter.addWidget(col3)
        top_strip_splitter.setSizes([240, 275, 450])
        self.top_strip_splitter = top_strip_splitter
        top_strip_layout.addWidget(top_strip_splitter)

        # PAINÉIS INFERIORES COM SPLITTER HORIZONTAL: LAYERS (2fr) E OBJETOS (3fr)
        bottom_strip_splitter = QtWidgets.QSplitter(QtCore.Qt.Horizontal)
        bottom_strip_splitter.setObjectName("BottomStripSplitter")
        bottom_strip_splitter.setChildrenCollapsible(False)

        col_layers = QtWidgets.QWidget()
        col_layers.setObjectName("ColLayers")
        col_layers_layout = QtWidgets.QVBoxLayout(col_layers)
        col_layers_layout.setContentsMargins(4, 8, 8, 0)
        col_layers_layout.setSpacing(0)
        col_layers_layout.addWidget(self.card_layers)

        col_objects = QtWidgets.QWidget()
        col_objects.setObjectName("ColObjects")
        col_objects_layout = QtWidgets.QVBoxLayout(col_objects)
        col_objects_layout.setContentsMargins(8, 8, 4, 0)
        col_objects_layout.setSpacing(0)
        col_objects_layout.addWidget(self.card_objects)

        bottom_strip_splitter.addWidget(col_layers)
        bottom_strip_splitter.addWidget(col_objects)
        bottom_strip_splitter.setSizes([440, 560])
        self.bottom_strip_splitter = bottom_strip_splitter
        self.col_layers = col_layers
        self.col_objects = col_objects

        # SPLITTER VERTICAL ENTRE FAIXA SUPERIOR E PAINÉIS INFERIORES
        right_v_splitter = QtWidgets.QSplitter(QtCore.Qt.Vertical)
        right_v_splitter.setObjectName("RightVSplitter")
        right_v_splitter.setChildrenCollapsible(False)
        right_v_splitter.addWidget(top_strip)
        right_v_splitter.addWidget(bottom_strip_splitter)
        right_v_splitter.setSizes([220, 480])
        self.right_v_splitter = right_v_splitter

        right_layout.addWidget(right_v_splitter, stretch=1)
        scroll_area.setWidget(right_container)
        splitter.addWidget(scroll_area)
        splitter.setCollapsible(0, False)
        splitter.setCollapsible(1, False)
        splitter.setSizes([330, 950])

        # -------------------------------------------------------------
        # TOPO UNIFICADO (52px): LOGO, VERSÃO, ABAS DE MÓDULOS E CONTROLES
        # -------------------------------------------------------------
        header_frame = QtWidgets.QFrame()
        header_frame.setObjectName("HeaderFrame")
        header_frame.setFixedHeight(52)
        self.header_frame = header_frame
        header_layout = QtWidgets.QHBoxLayout(header_frame)
        header_layout.setContentsMargins(16, 0, 16, 0)
        header_layout.setSpacing(10)

        # Lado Esquerdo: Identidade do Software (Scene Flow v2.0)
        title_box = QtWidgets.QHBoxLayout()
        title_box.setSpacing(6)
        title_box.setAlignment(QtCore.Qt.AlignVCenter)

        self.header_logo_lbl = QtWidgets.QLabel()
        self.header_logo_lbl.setObjectName("HeaderLogoLabel")
        self.header_logo_lbl.setFixedSize(22, 22)
        self.header_logo_lbl.setScaledContents(True)
        title_box.addWidget(self.header_logo_lbl)

        lbl_app_name = QtWidgets.QLabel("Scene Flow")
        lbl_app_name.setObjectName("AppTitleLabel")
        title_box.addWidget(lbl_app_name)

        self.lbl_ver = QtWidgets.QLabel(f"v{SCRIPT_VERSION}")
        self.lbl_ver.setObjectName("AppVerLabel")
        title_box.addWidget(self.lbl_ver)

        header_layout.addLayout(title_box)
        header_layout.addSpacing(14)

        # Abas dos Módulos (Pílulas só com texto)
        top_modules_bar = QtWidgets.QWidget()
        top_modules_bar.setObjectName("TopModulesBar")
        self.top_modules_bar = top_modules_bar
        modules_layout = QtWidgets.QHBoxLayout(top_modules_bar)
        modules_layout.setContentsMargins(0, 0, 0, 0)
        modules_layout.setSpacing(14)

        self.lbl_mod_txt = QtWidgets.QLabel()
        self.lbl_mod_txt.setVisible(False)

        self.module_toggle_buttons = {}
        modules_info = [
            ("camera", "mod_camera", self.card_camera),
            ("aspect", "mod_aspect", self.card_aspect),
            ("sun", "mod_sun", self.card_sun),
            ("env", "mod_env", self.card_env),
            ("layers", "mod_layers", getattr(self, "col_layers", self.card_layers)),
            ("objects", "mod_objects", getattr(self, "col_objects", self.card_objects)),
        ]
        for mod_id, mod_key, card_widget in modules_info:
            mod_label = self.tr(mod_key)
            btn = QtWidgets.QPushButton(mod_label)
            btn.setCheckable(True)
            btn.setChecked(True)
            btn.setObjectName(f"ModBtn_{mod_id}")
            btn.setProperty("is_mod_btn", "true")
            btn.setFocusPolicy(QtCore.Qt.NoFocus)
            btn.setCursor(QtCore.Qt.PointingHandCursor)
            btn.setToolTip(f"{self.tr('modules_lbl')} {mod_label}")
            txt_w = btn.fontMetrics().width(mod_label)
            btn.setMinimumWidth(txt_w + 26)
            btn.toggled.connect(lambda chk, c=card_widget: c.setVisible(chk))
            if hasattr(card_widget, "closed"):
                card_widget.closed.connect(lambda b=btn: b.setChecked(False))
            self.module_toggle_buttons[mod_id] = btn
            modules_layout.addWidget(btn)

        if hasattr(self, "card_layers") and hasattr(self.card_layers, "closed"):
            self.card_layers.closed.connect(lambda: self.module_toggle_buttons.get("layers") and self.module_toggle_buttons["layers"].setChecked(False))
        if hasattr(self, "card_objects") and hasattr(self.card_objects, "closed"):
            self.card_objects.closed.connect(lambda: self.module_toggle_buttons.get("objects") and self.module_toggle_buttons["objects"].setChecked(False))

        modules_layout.addSpacing(6)
        self.btn_show_all_mods = QtWidgets.QPushButton(self.tr("show_all"))
        self.btn_show_all_mods.setObjectName("ShowAllBtn")
        self.btn_show_all_mods.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_show_all_mods.clicked.connect(self.show_all_modules)
        modules_layout.addWidget(self.btn_show_all_mods)

        header_layout.addWidget(top_modules_bar)
        header_layout.addStretch()

        # Lado Direito: Idioma, Tema, Personalizador e Simples/Avançado
        top_right_box = QtWidgets.QHBoxLayout()
        top_right_box.setSpacing(8)
        top_right_box.setAlignment(QtCore.Qt.AlignVCenter)

        # Seletor de Idioma em chip pílula
        self.lang_combo = QtWidgets.QComboBox()
        self.lang_combo.setObjectName("LangSelectorCombo")
        self.lang_combo.addItem("PT", "pt")
        self.lang_combo.addItem("EN", "en")
        self.lang_combo.addItem("ES", "es")
        self.lang_combo.setToolTip(self.tr("lang_combo_tip"))
        self.lang_combo.setFixedWidth(52)
        self.lang_combo.setFixedHeight(24)
        self.lang_combo.setCursor(QtCore.Qt.PointingHandCursor)
        curr_lang_idx = self.lang_combo.findData(getattr(self, "current_lang", "pt"))
        if curr_lang_idx >= 0:
            self.lang_combo.setCurrentIndex(curr_lang_idx)
        self.lang_combo.currentIndexChanged.connect(self.on_language_changed)
        top_right_box.addWidget(self.lang_combo)

        # Alternador de Tema: Lua / Sol
        self.theme_frame = QtWidgets.QFrame()
        self.theme_frame.setObjectName("ThemeFrame")
        theme_frame = self.theme_frame
        theme_frame.setFixedHeight(24)
        theme_frame_layout = QtWidgets.QHBoxLayout(theme_frame)
        theme_frame_layout.setContentsMargins(1, 1, 1, 1)
        theme_frame_layout.setSpacing(1)

        self.btn_dark_theme = QtWidgets.QPushButton()
        self.btn_dark_theme.setObjectName("ThemeBtnDark")
        self.btn_dark_theme.setIcon(get_svg_icon("moon", normal_color="#8B9399", active_color="#3FB8AF", size=15))
        self.btn_dark_theme.setIconSize(QtCore.QSize(13, 13))
        self.btn_dark_theme.setFixedSize(22, 22)
        self.btn_dark_theme.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_dark_theme.setCheckable(True)
        self.btn_dark_theme.setToolTip(self.tr("theme_dark_tip"))
        self.btn_dark_theme.clicked.connect(lambda: self.apply_theme("dark"))

        self.btn_light_theme = QtWidgets.QPushButton()
        self.btn_light_theme.setObjectName("ThemeBtnLight")
        self.btn_light_theme.setIcon(get_svg_icon("sun_theme", normal_color="#8B9399", active_color="#3FB8AF", size=15))
        self.btn_light_theme.setIconSize(QtCore.QSize(13, 13))
        self.btn_light_theme.setFixedSize(22, 22)
        self.btn_light_theme.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_light_theme.setCheckable(True)
        self.btn_light_theme.setToolTip(self.tr("theme_light_tip"))
        self.btn_light_theme.clicked.connect(lambda: self.apply_theme("light"))

        theme_frame_layout.addWidget(self.btn_dark_theme)
        theme_frame_layout.addWidget(self.btn_light_theme)
        top_right_box.addWidget(theme_frame)

        # Personalizador de Cores
        self.btn_color_customizer = QtWidgets.QPushButton()
        self.btn_color_customizer.setObjectName("HeaderIconBtn")
        self.btn_color_customizer.setIcon(get_svg_icon("palette", normal_color=self.get_current_accent(), active_color="#ffffff", size=16))
        self.btn_color_customizer.setIconSize(QtCore.QSize(14, 14))
        self.btn_color_customizer.setFixedSize(24, 24)
        self.btn_color_customizer.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_color_customizer.setToolTip(self.tr("color_customizer_tip"))
        self.btn_color_customizer.clicked.connect(self.open_color_customizer)
        top_right_box.addWidget(self.btn_color_customizer)

        # Toggle Simples / Avançado
        self.mode_segment_frame = QtWidgets.QFrame()
        self.mode_segment_frame.setObjectName("ModeSegmentFrame")
        self.mode_segment_frame.setFixedHeight(24)
        mode_frame_layout = QtWidgets.QHBoxLayout(self.mode_segment_frame)
        mode_frame_layout.setContentsMargins(1, 1, 1, 1)
        mode_frame_layout.setSpacing(1)

        self.mode_btn_group = QtWidgets.QButtonGroup(self)
        self.mode_btn_group.setExclusive(True)

        self.btn_mode_simple = QtWidgets.QPushButton(self.tr("mode_simple_btn"))
        self.btn_mode_simple.setObjectName("ModeSegmentBtn")
        self.btn_mode_simple.setFixedHeight(22)
        self.btn_mode_simple.setMinimumWidth(58)
        self.btn_mode_simple.setCheckable(True)
        self.btn_mode_simple.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_mode_simple.setToolTip(self.tr("mode_simple_tip"))
        self.btn_mode_simple.clicked.connect(lambda: self.set_ui_mode("simple"))

        self.btn_mode_advanced = QtWidgets.QPushButton(self.tr("mode_advanced_btn"))
        self.btn_mode_advanced.setObjectName("ModeSegmentBtn")
        self.btn_mode_advanced.setFixedHeight(22)
        self.btn_mode_advanced.setMinimumWidth(70)
        self.btn_mode_advanced.setCheckable(True)
        self.btn_mode_advanced.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_mode_advanced.setToolTip(self.tr("mode_advanced_tip"))
        self.btn_mode_advanced.clicked.connect(lambda: self.set_ui_mode("advanced"))

        self.mode_btn_group.addButton(self.btn_mode_simple)
        self.mode_btn_group.addButton(self.btn_mode_advanced)

        mode_frame_layout.addWidget(self.btn_mode_simple)
        mode_frame_layout.addWidget(self.btn_mode_advanced)

        top_right_box.addWidget(self.mode_segment_frame)
        self.btn_toggle_mode = self.btn_mode_advanced
        self.btn_mini_dock = self.btn_mode_simple

        # Separador fino antes dos botões de janela integrados
        win_sep = QtWidgets.QFrame()
        win_sep.setFrameShape(QtWidgets.QFrame.VLine)
        win_sep.setFixedSize(1, 16)
        win_sep.setStyleSheet("background-color: rgba(255, 255, 255, 0.08); border: none;")
        top_right_box.addWidget(win_sep)

        # Botão Minimizar integrado
        self.btn_win_min = QtWidgets.QPushButton()
        self.btn_win_min.setObjectName("WinControlBtn")
        self.btn_win_min.setFixedSize(26, 26)
        self.btn_win_min.setIcon(get_svg_icon("minus", normal_color="#8B9399", active_color="#E6E8EA", size=14))
        self.btn_win_min.setIconSize(QtCore.QSize(12, 12))
        self.btn_win_min.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_win_min.setToolTip("Minimizar")
        self.btn_win_min.clicked.connect(self.minimize_window)
        top_right_box.addWidget(self.btn_win_min)

        # Botão Maximizar / Restaurar integrado
        self.btn_win_max = QtWidgets.QPushButton()
        self.btn_win_max.setObjectName("WinControlBtn")
        self.btn_win_max.setFixedSize(26, 26)
        self.btn_win_max.setIcon(get_svg_icon("maximize", normal_color="#8B9399", active_color="#E6E8EA", size=14))
        self.btn_win_max.setIconSize(QtCore.QSize(12, 12))
        self.btn_win_max.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_win_max.setToolTip(self.tr("tip_win_max"))
        def toggle_win_max():
            if self.isMaximized():
                self.showNormal()
                self.btn_win_max.setIcon(get_svg_icon("maximize", normal_color="#8B9399", active_color="#E6E8EA", size=14))
            else:
                self.showMaximized()
                self.btn_win_max.setIcon(get_svg_icon("restore", normal_color="#8B9399", active_color="#E6E8EA", size=14))
        self.btn_win_max.clicked.connect(toggle_win_max)
        top_right_box.addWidget(self.btn_win_max)

        # Botão Fechar integrado
        self.btn_win_close = QtWidgets.QPushButton()
        self.btn_win_close.setObjectName("WinCloseBtn")
        self.btn_win_close.setFixedSize(26, 26)
        self.btn_win_close.setIcon(get_svg_icon("close", normal_color="#8B9399", active_color="#FFFFFF", size=14))
        self.btn_win_close.setIconSize(QtCore.QSize(12, 12))
        self.btn_win_close.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_win_close.setToolTip("Fechar")
        self.btn_win_close.clicked.connect(self.close)
        top_right_box.addWidget(self.btn_win_close)

        header_layout.addLayout(top_right_box)

        # Montagem do Layout Principal
        content_widget = QtWidgets.QWidget()
        content_layout = QtWidgets.QVBoxLayout(content_widget)
        content_layout.setContentsMargins(16, 10, 16, 6)
        content_layout.setSpacing(0)
        content_layout.addWidget(splitter, stretch=1)

        main_layout.addWidget(header_frame)
        main_layout.addWidget(content_widget, stretch=1)

        # Divisão inicial do splitter (esquerda 340px, direita restante)
        splitter.setSizes([340, 1020])

    def show_all_modules(self):
        for btn in self.module_toggle_buttons.values():
            btn.setChecked(True)

    # -----------------------------------------------------------------
    # CONSTRUÇÃO DOS QUADRANTES
    # -----------------------------------------------------------------
    def build_camera_quadrant(self, layout):
        self.cam_combo = QtWidgets.QComboBox()
        self.cam_combo.setFixedHeight(28)
        self.cam_combo.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Fixed)
        self.cam_combo.currentIndexChanged.connect(self.on_camera_changed)

        self.btn_rename_cam = QtWidgets.QPushButton()
        self.btn_rename_cam.setObjectName("ActionSquareBtn")
        self.btn_rename_cam.setIcon(get_svg_icon("pencil", normal_color="#8B9399", active_color="#3FB8AF", size=16))
        self.btn_rename_cam.setIconSize(QtCore.QSize(14, 14))
        self.btn_rename_cam.setFixedSize(26, 26)
        self.btn_rename_cam.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_rename_cam.setToolTip(self.tr("tip_rename_cam"))
        self.btn_rename_cam.clicked.connect(self.rename_selected_camera)

        self.btn_refresh_cams = QtWidgets.QPushButton()
        self.btn_refresh_cams.setObjectName("ActionSquareBtn")
        self.btn_refresh_cams.setIcon(get_svg_icon("reset", normal_color="#8B9399", active_color="#3FB8AF", size=16))
        self.btn_refresh_cams.setIconSize(QtCore.QSize(14, 14))
        self.btn_refresh_cams.setFixedSize(26, 26)
        self.btn_refresh_cams.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_refresh_cams.setToolTip(self.tr("tip_refresh_cams"))
        self.btn_refresh_cams.clicked.connect(self.refresh_cameras)

        self.btn_grab_viewport = QtWidgets.QPushButton()
        self.btn_grab_viewport.setObjectName("ActionSquareBtn")
        self.btn_grab_viewport.setIcon(get_svg_icon("grab", normal_color="#8B9399", active_color="#3FB8AF", size=16))
        self.btn_grab_viewport.setIconSize(QtCore.QSize(14, 14))
        self.btn_grab_viewport.setFixedSize(26, 26)
        self.btn_grab_viewport.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_grab_viewport.setToolTip(self.tr("tip_grab_viewport"))
        self.btn_grab_viewport.clicked.connect(self.grab_viewport_camera)

        self.btn_view_cam = QtWidgets.QPushButton()
        self.btn_view_cam.setObjectName("ActionSquareBtn")
        self.btn_view_cam.setIcon(get_svg_icon("eye", normal_color="#8B9399", active_color="#3FB8AF", size=16))
        self.btn_view_cam.setIconSize(QtCore.QSize(14, 14))
        self.btn_view_cam.setFixedSize(26, 26)
        self.btn_view_cam.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_view_cam.setToolTip(self.tr("tip_view_cam"))
        self.btn_view_cam.clicked.connect(self.set_viewport_to_cam)

        self.btn_select_cam = QtWidgets.QPushButton()
        self.btn_select_cam.setObjectName("ActionSquareBtn")
        self.btn_select_cam.setIcon(get_svg_icon("cursor", normal_color="#8B9399", active_color="#3FB8AF", size=16))
        self.btn_select_cam.setIconSize(QtCore.QSize(14, 14))
        self.btn_select_cam.setFixedSize(26, 26)
        self.btn_select_cam.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_select_cam.setToolTip(self.tr("tip_select_cam"))
        self.btn_select_cam.clicked.connect(self.select_camera_in_scene)

        self.btn_lock_cam = QtWidgets.QPushButton()
        self.btn_lock_cam.setObjectName("ActionSquareBtn")
        self.btn_lock_cam.setProperty("locked", "false")
        self.btn_lock_cam.setIcon(get_svg_icon("unlock", normal_color="#8B9399", size=16))
        self.btn_lock_cam.setIconSize(QtCore.QSize(14, 14))
        self.btn_lock_cam.setFixedSize(26, 26)
        self.btn_lock_cam.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_lock_cam.setToolTip(self.tr("tip_lock_cam_unlocked"))
        self.btn_lock_cam.clicked.connect(self.toggle_camera_lock)

        self.lbl_camera = QtWidgets.QLabel(self.tr("lbl_camera"))
        self.lbl_camera.hide()

        layout.addWidget(self.cam_combo)

        # Barra de ferramentas da câmera logo abaixo do combobox (libera o cabeçalho para não cortar o título)
        cam_tools_layout = QtWidgets.QHBoxLayout()
        cam_tools_layout.setContentsMargins(0, 0, 0, 0)
        cam_tools_layout.setSpacing(4)
        cam_tools_layout.addWidget(self.btn_rename_cam)
        cam_tools_layout.addWidget(self.btn_refresh_cams)
        cam_tools_layout.addWidget(self.btn_grab_viewport)
        cam_tools_layout.addWidget(self.btn_view_cam)
        cam_tools_layout.addWidget(self.btn_select_cam)
        cam_tools_layout.addWidget(self.btn_lock_cam)
        cam_tools_layout.addStretch()
        layout.addLayout(cam_tools_layout)

        self.cam_info_lbl = QtWidgets.QLabel(self.tr("cam_no_sel"))
        self.cam_info_lbl.setObjectName("CamInfoLabel")
        layout.addWidget(self.cam_info_lbl)

    def build_aspect_quadrant(self, layout):
        # Linha 1: Largura × Altura, Proporção Manual, Cadeadinho
        res_layout = QtWidgets.QHBoxLayout()
        res_layout.setContentsMargins(0, 0, 0, 0)
        res_layout.setSpacing(4)

        self.lbl_width = QtWidgets.QLabel(self.tr("lbl_width"))
        self.lbl_width.hide()
        self.spin_width = QtWidgets.QSpinBox()
        self.spin_width.setRange(100, 32000)
        self.spin_width.setValue(1920)
        self.spin_width.setSingleStep(100)
        self.spin_width.setFixedWidth(62)
        self.spin_width.setFixedHeight(26)
        self.spin_width.setAlignment(QtCore.Qt.AlignCenter)
        self.spin_width.setButtonSymbols(QtWidgets.QAbstractSpinBox.NoButtons)
        self.spin_width.setToolTip(self.tr("tip_width", "Largura em pixels"))
        self.spin_width.valueChanged.connect(self.on_width_changed)
        res_layout.addWidget(self.spin_width)

        lbl_x = QtWidgets.QLabel("×")
        lbl_x.setStyleSheet("color: #7D868D; font-size: 12px; font-weight: bold;")
        lbl_x.setAlignment(QtCore.Qt.AlignCenter)
        res_layout.addWidget(lbl_x)

        self.lbl_height = QtWidgets.QLabel(self.tr("lbl_height"))
        self.lbl_height.hide()
        self.spin_height = QtWidgets.QSpinBox()
        self.spin_height.setRange(100, 32000)
        self.spin_height.setValue(1080)
        self.spin_height.setSingleStep(100)
        self.spin_height.setFixedWidth(62)
        self.spin_height.setFixedHeight(26)
        self.spin_height.setAlignment(QtCore.Qt.AlignCenter)
        self.spin_height.setButtonSymbols(QtWidgets.QAbstractSpinBox.NoButtons)
        self.spin_height.setToolTip(self.tr("tip_height", "Altura em pixels"))
        self.spin_height.valueChanged.connect(self.on_height_changed)
        res_layout.addWidget(self.spin_height)

        res_layout.addSpacing(4)

        self.lbl_aspect = QtWidgets.QLabel(self.tr("lbl_aspect"))
        self.lbl_aspect.hide()
        self.spin_aspect = QtWidgets.QDoubleSpinBox()
        self.spin_aspect.setRange(0.010, 50.000)
        self.spin_aspect.setDecimals(3)
        self.spin_aspect.setSingleStep(0.05)
        self.spin_aspect.setValue(1.778)
        self.spin_aspect.setFixedWidth(56)
        self.spin_aspect.setFixedHeight(26)
        self.spin_aspect.setAlignment(QtCore.Qt.AlignCenter)
        self.spin_aspect.setButtonSymbols(QtWidgets.QAbstractSpinBox.NoButtons)
        
        self.spin_aspect.setToolTip(self.tr("tip_aspect_input"))
        self.spin_aspect.valueChanged.connect(self.on_aspect_changed)
        res_layout.addWidget(self.spin_aspect)

        self.btn_lock = QtWidgets.QPushButton()
        self.btn_lock.setObjectName("LockBtn")
        self.btn_lock.setProperty("locked", "true")
        self.btn_lock.setFixedSize(26, 26)
        self.btn_lock.setIcon(get_svg_icon("lock", normal_color="#ffffff", size=16))
        self.btn_lock.setIconSize(QtCore.QSize(13, 13))
        self.btn_lock.setToolTip(self.tr("tip_aspect_lock"))
        self.btn_lock.clicked.connect(self.toggle_aspect_lock)
        res_layout.addWidget(self.btn_lock)

        res_layout.addStretch()
        layout.addLayout(res_layout)

        # Presets organizados conforme Proposta 3
        presets_container = QtWidgets.QVBoxLayout()
        presets_container.setContentsMargins(0, 4, 0, 0)
        presets_container.setSpacing(4)

        self.aspect_preset_buttons = []

        def make_preset_cb(width, height, aspect):
            return lambda *args: self.apply_resolution_preset(width, height, aspect)

        def create_preset_chip(name, w, h, asp):
            btn = QtWidgets.QPushButton(name)
            btn.setObjectName("PresetBtn")
            btn.setFixedSize(38, 24)
            btn.setCursor(QtCore.Qt.PointingHandCursor)
            btn.setToolTip(f"{asp:.3f} ({w} × {h})")
            btn.clicked.connect(make_preset_cb(w, h, asp))
            self.aspect_preset_buttons.append((btn, asp))
            return btn

        # Linha 1: Horizontais (21:9, 2:1, 16:9, 3:2, 4:3, 5:4)
        h_presets = [
            ("21:9", 2520, 1080, 2.333),
            ("2:1",  2400, 1200, 2.000),
            ("16:9", 1920, 1080, 1.778),
            ("3:2",  3000, 2000, 1.500),
            ("4:3",  2400, 1800, 1.333),
            ("5:4",  2500, 2000, 1.250),
        ]
        h_layout = QtWidgets.QHBoxLayout()
        h_layout.setContentsMargins(0, 0, 0, 0)
        h_layout.setSpacing(4)
        for name, w, h, asp in h_presets:
            h_layout.addWidget(create_preset_chip(name, w, h, asp))
        h_layout.addStretch()
        presets_container.addLayout(h_layout)

        # Linha 2: Quadrado (1:1) + Verticais (4:5, 3:4, 2:3, 9:16)
        v_presets = [
            ("1:1",  2000, 2000, 1.000),
            ("4:5",  2000, 2500, 0.800),
            ("3:4",  1800, 2400, 0.750),
            ("2:3",  2000, 3000, 0.667),
            ("9:16", 1080, 1920, 0.562),
        ]
        v_layout = QtWidgets.QHBoxLayout()
        v_layout.setContentsMargins(0, 0, 0, 0)
        v_layout.setSpacing(4)
        for name, w, h, asp in v_presets:
            v_layout.addWidget(create_preset_chip(name, w, h, asp))
        v_layout.addStretch()
        presets_container.addLayout(v_layout)

        layout.addLayout(presets_container)

        # Conecta sinal para atualizar chip ativo dinamicamente
        self.spin_aspect.valueChanged.connect(self.update_aspect_preset_chips)
        self.update_aspect_preset_chips(self.spin_aspect.value())

    def update_aspect_preset_chips(self, current_aspect=None):
        if current_aspect is None and hasattr(self, "spin_aspect"):
            current_aspect = self.spin_aspect.value()
        if current_aspect is None:
            return
        for btn, asp in getattr(self, "aspect_preset_buttons", []):
            is_active = abs(float(current_aspect) - float(asp)) < 0.015
            btn.setProperty("active", "true" if is_active else "false")
            btn.style().unpolish(btn)
            btn.style().polish(btn)
    def build_sun_quadrant(self, layout):
        self.btn_select_sun = QtWidgets.QPushButton()
        self.btn_select_sun.setObjectName("ActionSquareBtn")
        self.btn_select_sun.setIcon(get_svg_icon("cursor", normal_color="#8B9399", active_color="#3FB8AF", size=16))
        self.btn_select_sun.setIconSize(QtCore.QSize(14, 14))
        self.btn_select_sun.setFixedSize(26, 26)
        self.btn_select_sun.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_select_sun.setToolTip(self.tr("tip_select_sun"))
        self.btn_select_sun.clicked.connect(self.select_sun_in_scene)

        self.btn_refresh_suns = QtWidgets.QPushButton()
        self.btn_refresh_suns.setObjectName("ActionSquareBtn")
        self.btn_refresh_suns.setIcon(get_svg_icon("reset", normal_color="#8B9399", active_color="#3FB8AF", size=16))
        self.btn_refresh_suns.setIconSize(QtCore.QSize(14, 14))
        self.btn_refresh_suns.setFixedSize(26, 26)
        self.btn_refresh_suns.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_refresh_suns.setToolTip(self.tr("tip_refresh_suns"))
        self.btn_refresh_suns.clicked.connect(self.refresh_suns)

        sun_layout = QtWidgets.QHBoxLayout()
        sun_layout.setContentsMargins(0, 0, 0, 0)
        sun_layout.setSpacing(4)

        self.chk_sun_enabled = QtWidgets.QCheckBox()
        self.chk_sun_enabled.setChecked(True)
        self.chk_sun_enabled.setFixedSize(16, 16)
        self.chk_sun_enabled.setToolTip(self.tr("chk_sun_enabled_tip"))
        self.chk_sun_enabled.stateChanged.connect(self.on_sun_changed)

        self.sun_combo = QtWidgets.QComboBox()
        self.sun_combo.setFixedHeight(28)
        self.sun_combo.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Fixed)
        self.sun_combo.currentIndexChanged.connect(self.on_sun_changed)

        sun_layout.addWidget(self.chk_sun_enabled)
        sun_layout.addWidget(self.sun_combo, stretch=1)
        sun_layout.addWidget(self.btn_select_sun)
        sun_layout.addWidget(self.btn_refresh_suns)
        layout.addLayout(sun_layout)
    def build_env_quadrant(self, layout):
        self.lbl_mode = QtWidgets.QLabel(self.tr("lbl_env_source"))
        self.lbl_mode.hide()

        # Alternador em Pílula Segmentada: Corona (F10) / 3ds Max (8)
        self.env_segment_frame = QtWidgets.QFrame()
        self.env_segment_frame.setObjectName("ModeSegmentFrame")
        self.env_segment_frame.setFixedHeight(24)
        env_frame_layout = QtWidgets.QHBoxLayout(self.env_segment_frame)
        env_frame_layout.setContentsMargins(1, 1, 1, 1)
        env_frame_layout.setSpacing(1)

        self.btn_group_env_mode = QtWidgets.QButtonGroup(self)
        self.btn_group_env_mode.setExclusive(True)

        self.rb_env_corona = QtWidgets.QPushButton(self.tr("env_src_corona"))
        self.rb_env_corona.setObjectName("ModeSegmentBtn")
        self.rb_env_corona.setFixedHeight(22)
        self.rb_env_corona.setMinimumWidth(84)
        self.rb_env_corona.setCheckable(True)
        self.rb_env_corona.setChecked(True)
        self.rb_env_corona.setCursor(QtCore.Qt.PointingHandCursor)
        self.rb_env_corona.setToolTip(self.tr("tip_env_corona"))
        self.rb_env_corona.toggled.connect(self.on_env_source_toggled)

        self.rb_env_max = QtWidgets.QPushButton(self.tr("env_src_max"))
        self.rb_env_max.setObjectName("ModeSegmentBtn")
        self.rb_env_max.setFixedHeight(22)
        self.rb_env_max.setMinimumWidth(76)
        self.rb_env_max.setCheckable(True)
        self.rb_env_max.setChecked(False)
        self.rb_env_max.setCursor(QtCore.Qt.PointingHandCursor)
        self.rb_env_max.setToolTip(self.tr("tip_env_max"))

        self.btn_group_env_mode.addButton(self.rb_env_corona)
        self.btn_group_env_mode.addButton(self.rb_env_max)

        env_frame_layout.addWidget(self.rb_env_corona)
        env_frame_layout.addWidget(self.rb_env_max)

        self.btn_sync_corona_channels = QtWidgets.QPushButton()
        self.btn_sync_corona_channels.setObjectName("ActionSquareBtn")
        self.btn_sync_corona_channels.setIcon(get_svg_icon("reset", normal_color="#8B9399", active_color="#3FB8AF", size=16))
        self.btn_sync_corona_channels.setIconSize(QtCore.QSize(13, 13))
        self.btn_sync_corona_channels.setFixedSize(26, 26)
        self.btn_sync_corona_channels.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_sync_corona_channels.setToolTip(self.tr("tip_sync_env"))
        self.btn_sync_corona_channels.clicked.connect(self.sync_all_corona_channels)

        self.btn_grab_corona = QtWidgets.QPushButton(self.tr("btn_grab_f10"))
        self.btn_grab_corona.setObjectName("GrabEnvBtn")
        self.btn_grab_corona.setIcon(get_svg_icon("grab", normal_color="#8B9399", active_color="#E6E8EA", size=14))
        self.btn_grab_corona.setIconSize(QtCore.QSize(13, 13))
        self.btn_grab_corona.setFixedHeight(26)
        self.btn_grab_corona.setFixedWidth(104)
        self.btn_grab_corona.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_grab_corona.setToolTip(self.tr("tip_grab_f10"))
        self.btn_grab_corona.clicked.connect(self.grab_current_environment)

        # Adiciona controles ao cabeçalho de Environment com alinhamento perfeito à direita
        if hasattr(self, "card_env") and hasattr(self.card_env, "header_layout"):
            self.card_env.header_layout.addSpacing(6)
            self.card_env.header_layout.addWidget(self.env_segment_frame)
            self.card_env.header_layout.addSpacing(4)
            self.card_env.header_layout.addWidget(self.btn_sync_corona_channels)
            self.card_env.header_layout.addStretch()
            self.card_env.header_layout.addWidget(self.btn_grab_corona)

        # -------------------------------------------------------------
        # PAINEL 1: Corona Renderer (F10) Environment Overrides
        # -------------------------------------------------------------
        self.panel_env_corona = QtWidgets.QWidget()
        panel_corona_layout = QtWidgets.QVBoxLayout(self.panel_env_corona)
        panel_corona_layout.setContentsMargins(0, 0, 0, 0)
        panel_corona_layout.setSpacing(2)

        self.corona_env_widgets = {}
        slots_meta = [
            ("main", "Environment (GI)", "bg_texmapUseMain", "bg_texmap", "Iluminação global e fundo geral do Corona"),
            ("direct", "Direct Visibility", "bg_overrideDirect", "bg_texmapDirect", "Substituição para visibilidade direta (fundo)"),
            ("reflect", "Reflections", "bg_overrideReflect", "bg_texmapReflect", "Substituição para reflexos"),
            ("refract", "Refractions", "bg_overrideRefract", "bg_texmapRefract", "Substituição para refrações/vidros"),
        ]

        for slot_id, slot_title, prop_chk, prop_map, tip in slots_meta:
            row_widget = QtWidgets.QWidget()
            row_widget.setFixedHeight(30)
            row = QtWidgets.QHBoxLayout(row_widget)
            row.setContentsMargins(0, 0, 0, 0)
            row.setSpacing(6)

            chk = QtWidgets.QCheckBox()
            chk.setToolTip(tip)
            chk.setFixedSize(16, 16)
            chk.stateChanged.connect(lambda state, s=slot_id: self.on_corona_slot_toggled(s))

            lbl_title = QtWidgets.QLabel(slot_title)
            lbl_title.setFixedWidth(100)
            lbl_title.setStyleSheet("color: #E6E8EA; font-size: 11.5px; font-weight: 500;")

            lbl_map = QtWidgets.QLabel("[Nenhum]")
            lbl_map.setObjectName("EnvMapLabel")
            lbl_map.setStyleSheet("color: #7D868D; font-size: 11px;")
            lbl_map.setFixedWidth(116)

            btn_pick = QtWidgets.QPushButton()
            btn_pick.setObjectName("ActionSquareBtn")
            btn_pick.setIcon(get_svg_icon("pencil", normal_color="#8B9399", active_color="#3FB8AF", size=16))
            btn_pick.setIconSize(QtCore.QSize(13, 13))
            btn_pick.setFixedSize(26, 26)
            btn_pick.setCursor(QtCore.Qt.PointingHandCursor)
            btn_pick.setToolTip(f"Pipeta Slate: Capturar nó ou canal selecionado para '{slot_title}'")
            btn_pick.clicked.connect(lambda *args, s=slot_id: self.pick_environment_from_sme(s))

            combo_ch = QtWidgets.QComboBox()
            combo_ch.setObjectName("EnvChannelCombo")
            combo_ch.setFixedWidth(104)
            combo_ch.setFixedHeight(26)
            combo_ch.setToolTip(f"Canal selecionado no mapa CoronaSelect de '{slot_title}'")
            combo_ch.currentIndexChanged.connect(lambda idx, s=slot_id: self.on_corona_channel_changed(s, idx))

            lbl_map.setFixedWidth(116)
            row.addWidget(chk)
            row.addWidget(lbl_title)
            row.addWidget(lbl_map)
            row.addWidget(btn_pick)
            row.addStretch()
            row.addWidget(combo_ch)

            panel_corona_layout.addWidget(row_widget)

            self.corona_env_widgets[slot_id] = {
                "chk": chk,
                "lbl": lbl_map,
                "lbl_title": lbl_title,
                "pick": btn_pick,
                "combo": combo_ch,
                "prop_chk": prop_chk,
                "prop_map": prop_map,
                "title": slot_title
            }

        layout.addWidget(self.panel_env_corona)

        # -------------------------------------------------------------
        # PAINEL 2: 3ds Max Environment
        # -------------------------------------------------------------
        self.panel_env_max = QtWidgets.QWidget()
        panel_max_layout = QtWidgets.QVBoxLayout(self.panel_env_max)
        panel_max_layout.setContentsMargins(0, 0, 0, 0)
        panel_max_layout.setSpacing(4)

        row_max_1_w = QtWidgets.QWidget()
        row_max_1_w.setFixedHeight(30)
        row_max_1 = QtWidgets.QHBoxLayout(row_max_1_w)
        row_max_1.setContentsMargins(0, 0, 0, 0)
        row_max_1.setSpacing(6)

        self.chk_env_enabled = QtWidgets.QCheckBox()
        self.chk_env_enabled.setFixedSize(16, 16)
        self.chk_env_enabled.setChecked(True)
        self.chk_env_enabled.stateChanged.connect(self.on_env_changed)

        lbl_max_title = QtWidgets.QLabel("Environment Map")
        lbl_max_title.setFixedWidth(100)
        lbl_max_title.setStyleSheet("color: #E6E8EA; font-size: 11.5px; font-weight: 500;")

        self.lbl_env_map = QtWidgets.QLabel("[Nenhum mapa capturado]")
        self.lbl_env_map.setObjectName("EnvMapLabel")
        self.lbl_env_map.setStyleSheet("color: #7D868D; font-size: 11px;")
        self.lbl_env_map.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Preferred)

        self.btn_pick_sme_env = QtWidgets.QPushButton()
        self.btn_pick_sme_env.setObjectName("ActionSquareBtn")
        self.btn_pick_sme_env.setIcon(get_svg_icon("pencil", normal_color="#8B9399", active_color="#3FB8AF", size=16))
        self.btn_pick_sme_env.setIconSize(QtCore.QSize(13, 13))
        self.btn_pick_sme_env.setFixedSize(26, 26)
        self.btn_pick_sme_env.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_pick_sme_env.setToolTip(self.tr("tip_pick_sme_env"))
        self.btn_pick_sme_env.clicked.connect(lambda *args: self.pick_environment_from_sme("max"))

        self.btn_grab_env = QtWidgets.QPushButton()
        self.btn_grab_env.setObjectName("ActionSquareBtn")
        self.btn_grab_env.setIcon(get_svg_icon("grab", normal_color="#8B9399", active_color="#3FB8AF", size=16))
        self.btn_grab_env.setIconSize(QtCore.QSize(13, 13))
        self.btn_grab_env.setFixedSize(26, 26)
        self.btn_grab_env.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_grab_env.setToolTip(self.tr("tip_grab_env"))
        self.btn_grab_env.clicked.connect(self.grab_current_environment)

        row_max_1.addWidget(self.chk_env_enabled)
        row_max_1.addWidget(lbl_max_title)
        row_max_1.addWidget(self.lbl_env_map, stretch=1)
        row_max_1.addWidget(self.btn_pick_sme_env)
        row_max_1.addWidget(self.btn_grab_env)
        panel_max_layout.addWidget(row_max_1_w)

        row_max_2_w = QtWidgets.QWidget()
        row_max_2_w.setFixedHeight(30)
        row_max_2 = QtWidgets.QHBoxLayout(row_max_2_w)
        row_max_2.setContentsMargins(0, 0, 0, 0)
        row_max_2.setSpacing(6)

        self.lbl_env_channel = QtWidgets.QLabel(self.tr("lbl_env_channel"))
        self.lbl_env_channel.setObjectName("EnvChannelLabel")
        self.lbl_env_channel.setFixedWidth(100)
        self.combo_env_channel = QtWidgets.QComboBox()
        self.combo_env_channel.setObjectName("EnvChannelCombo")
        self.combo_env_channel.setFixedHeight(26)
        self.combo_env_channel.setToolTip(self.tr("tip_env_channel"))
        self.combo_env_channel.currentIndexChanged.connect(self.on_env_channel_changed)

        lbl_rot = QtWidgets.QLabel("Rotação HDRI:")
        lbl_rot.setObjectName("EnvRotLabel")

        self.spin_env_rot = QtWidgets.QDoubleSpinBox()
        self.spin_env_rot.setRange(0.0, 360.0)
        self.spin_env_rot.setSingleStep(15.0)
        self.spin_env_rot.setValue(0.0)
        self.spin_env_rot.setSuffix("°")
        self.spin_env_rot.setFixedHeight(26)
        self.spin_env_rot.setFixedWidth(75)
        self.spin_env_rot.valueChanged.connect(self.on_env_changed)

        row_max_2.addWidget(self.lbl_env_channel)
        row_max_2.addWidget(self.combo_env_channel, stretch=1)
        row_max_2.addWidget(lbl_rot)
        row_max_2.addWidget(self.spin_env_rot)
        panel_max_layout.addWidget(row_max_2_w)

        layout.addWidget(self.panel_env_max)
        self.panel_env_max.setVisible(False)
    def build_layers_quadrant(self, layout):
        self.btn_collapse_layers = QtWidgets.QPushButton()
        self.btn_collapse_layers.setObjectName("ActionSquareBtn")
        self.btn_collapse_layers.setIcon(get_svg_icon("chevron_right", normal_color="#8B9399", active_color="#3FB8AF", size=16))
        self.btn_collapse_layers.setIconSize(QtCore.QSize(13, 13))
        self.btn_collapse_layers.setFixedSize(26, 26)
        self.btn_collapse_layers.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_collapse_layers.setToolTip(self.tr("tip_collapse_layers"))
        self.btn_collapse_layers.clicked.connect(self.collapse_all_layers)

        self.btn_expand_layers = QtWidgets.QPushButton()
        self.btn_expand_layers.setObjectName("ActionSquareBtn")
        self.btn_expand_layers.setIcon(get_svg_icon("chevron_down", normal_color="#8B9399", active_color="#3FB8AF", size=16))
        self.btn_expand_layers.setIconSize(QtCore.QSize(13, 13))
        self.btn_expand_layers.setFixedSize(26, 26)
        self.btn_expand_layers.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_expand_layers.setToolTip(self.tr("tip_expand_layers"))
        self.btn_expand_layers.clicked.connect(self.expand_all_layers)

        self.btn_all_on_layers = QtWidgets.QPushButton()
        self.btn_all_on_layers.setObjectName("ActionSquareBtn")
        self.btn_all_on_layers.setIcon(get_svg_icon("check_all", normal_color="#8B9399", active_color="#3FB8AF", size=16))
        self.btn_all_on_layers.setIconSize(QtCore.QSize(13, 13))
        self.btn_all_on_layers.setFixedSize(26, 26)
        self.btn_all_on_layers.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_all_on_layers.setToolTip(self.tr("tip_all_on_layers"))
        self.btn_all_on_layers.clicked.connect(lambda: self.set_all_layers_state(True))

        self.btn_all_off_layers = QtWidgets.QPushButton()
        self.btn_all_off_layers.setObjectName("ActionSquareBtn")
        self.btn_all_off_layers.setIcon(get_svg_icon("uncheck_all", normal_color="#8B9399", active_color="#3FB8AF", size=16))
        self.btn_all_off_layers.setIconSize(QtCore.QSize(13, 13))
        self.btn_all_off_layers.setFixedSize(26, 26)
        self.btn_all_off_layers.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_all_off_layers.setToolTip(self.tr("tip_all_off_layers"))
        self.btn_all_off_layers.clicked.connect(lambda: self.set_all_layers_state(False))

        self.btn_grab_layers = QtWidgets.QPushButton()
        self.btn_grab_layers.setObjectName("ActionSquareBtn")
        self.btn_grab_layers.setIcon(get_svg_icon("grab", normal_color="#8B9399", active_color="#3FB8AF", size=16))
        self.btn_grab_layers.setIconSize(QtCore.QSize(13, 13))
        self.btn_grab_layers.setFixedSize(26, 26)
        self.btn_grab_layers.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_grab_layers.setToolTip(self.tr("tip_grab_layers"))
        self.btn_grab_layers.clicked.connect(self.grab_scene_layers)

        # Adiciona botões no cabeçalho do módulo Layers
        if hasattr(self, "card_layers") and hasattr(self.card_layers, "header_layout"):
            self.card_layers.header_layout.addWidget(self.btn_collapse_layers)
            self.card_layers.header_layout.addWidget(self.btn_expand_layers)
            self.card_layers.header_layout.addWidget(self.btn_all_on_layers)
            self.card_layers.header_layout.addWidget(self.btn_all_off_layers)
            self.card_layers.header_layout.addWidget(self.btn_grab_layers)
            self.card_layers.header_layout.addStretch()

        self.layers_tree = QtWidgets.QTreeWidget()
        self.layers_tree.setHeaderHidden(True)
        self.layers_tree.setMinimumHeight(180)
        self.layers_tree.setAnimated(True)
        self.layers_tree.setIndentation(18)
        self.layers_tree.itemChanged.connect(self.on_layer_tree_item_changed)
        layout.addWidget(self.layers_tree)
    def build_objects_quadrant(self, layout):
        self.btn_add_objs = QtWidgets.QPushButton()
        self.btn_add_objs.setObjectName("ActionSquareBtn")
        self.btn_add_objs.setIcon(get_svg_icon("plus", normal_color="#8B9399", active_color="#3FB8AF", size=16))
        self.btn_add_objs.setIconSize(QtCore.QSize(13, 13))
        self.btn_add_objs.setFixedSize(26, 26)
        self.btn_add_objs.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_add_objs.setToolTip(self.tr("tip_add_objs"))
        self.btn_add_objs.clicked.connect(self.add_selected_objects)

        self.btn_rem_obj = QtWidgets.QPushButton()
        self.btn_rem_obj.setObjectName("ActionSquareBtn")
        self.btn_rem_obj.setIcon(get_svg_icon("minus", normal_color="#8B9399", active_color="#fca5a5", size=16))
        self.btn_rem_obj.setIconSize(QtCore.QSize(13, 13))
        self.btn_rem_obj.setFixedSize(26, 26)
        self.btn_rem_obj.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_rem_obj.setToolTip(self.tr("tip_rem_obj"))
        self.btn_rem_obj.clicked.connect(self.remove_selected_override_object)

        self.btn_save_transform = QtWidgets.QPushButton()
        self.btn_save_transform.setObjectName("ActionSquareBtn")
        self.btn_save_transform.setIcon(get_svg_icon("pin", normal_color="#8B9399", active_color="#3FB8AF", size=16))
        self.btn_save_transform.setIconSize(QtCore.QSize(13, 13))
        self.btn_save_transform.setFixedSize(26, 26)
        self.btn_save_transform.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_save_transform.setToolTip(self.tr("tip_save_transform"))
        self.btn_save_transform.clicked.connect(self.save_object_current_transform)

        self.btn_reset_transform = QtWidgets.QPushButton()
        self.btn_reset_transform.setObjectName("ActionSquareBtn")
        self.btn_reset_transform.setIcon(get_svg_icon("reset", normal_color="#8B9399", active_color="#3FB8AF", size=16))
        self.btn_reset_transform.setIconSize(QtCore.QSize(13, 13))
        self.btn_reset_transform.setFixedSize(26, 26)
        self.btn_reset_transform.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_reset_transform.setToolTip(self.tr("tip_reset_transform"))
        self.btn_reset_transform.clicked.connect(self.reset_object_transform)

        # Adiciona botões no cabeçalho do módulo Objetos
        if hasattr(self, "card_objects") and hasattr(self.card_objects, "header_layout"):
            self.card_objects.header_layout.addWidget(self.btn_add_objs)
            self.card_objects.header_layout.addWidget(self.btn_rem_obj)
            self.card_objects.header_layout.addWidget(self.btn_save_transform)
            self.card_objects.header_layout.addWidget(self.btn_reset_transform)
            self.card_objects.header_layout.addStretch()

        # Tabela de Objetos com 6 colunas conforme Proposta 3
        self.obj_table = QtWidgets.QTableWidget(0, 6)
        self.obj_table.setHorizontalHeaderLabels([
            "#", "Objeto", "Visível", "Cam", "Render", "Transform"
        ])
        self.obj_table.horizontalHeader().setStretchLastSection(False)
        self.obj_table.horizontalHeader().setSectionResizeMode(0, QtWidgets.QHeaderView.Fixed)
        self.obj_table.horizontalHeader().setSectionResizeMode(1, QtWidgets.QHeaderView.Stretch)
        self.obj_table.horizontalHeader().setSectionResizeMode(2, QtWidgets.QHeaderView.Fixed)
        self.obj_table.horizontalHeader().setSectionResizeMode(3, QtWidgets.QHeaderView.Fixed)
        self.obj_table.horizontalHeader().setSectionResizeMode(4, QtWidgets.QHeaderView.Fixed)
        self.obj_table.horizontalHeader().setSectionResizeMode(5, QtWidgets.QHeaderView.Fixed)
        self.obj_table.setColumnWidth(0, 32)
        self.obj_table.setColumnWidth(2, 60)
        self.obj_table.setColumnWidth(3, 46)
        self.obj_table.setColumnWidth(4, 60)
        self.obj_table.setColumnWidth(5, 115)
        self.obj_table.verticalHeader().setVisible(False)
        self.obj_table.verticalHeader().setDefaultSectionSize(34)
        self.obj_table.setShowGrid(False)
        self.obj_table.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        self.obj_table.setSelectionMode(QtWidgets.QAbstractItemView.ExtendedSelection)
        self.obj_table.setMinimumHeight(180)

        self.icon_delegate = CenteredIconDelegate(self.obj_table)
        self.obj_table.setItemDelegateForColumn(2, self.icon_delegate)
        self.obj_table.setItemDelegateForColumn(3, self.icon_delegate)
        self.obj_table.setItemDelegateForColumn(4, self.icon_delegate)
        self.obj_table.viewport().setCursor(QtCore.Qt.PointingHandCursor)
        self.obj_table.cellClicked.connect(self.on_object_cell_clicked)

        obj_del_shortcut = QtWidgets.QShortcut(QtGui.QKeySequence(QtCore.Qt.Key_Delete), self.obj_table)
        obj_del_shortcut.activated.connect(self.remove_selected_override_object)

        layout.addWidget(self.obj_table)
    # -----------------------------------------------------------------
    # CONTROLE DE ESTADO & SINCRONIZAÇÃO
    # -----------------------------------------------------------------
    def format_scene_label(self, scn):
        """Formata o texto exibido no item da lista de cenas: Nome da Cena [Resolução] ou [Resolução | Sol]."""
        sname = scn.get("name", "Cena")
        cam = scn.get("camera", "")

        clean_cam = cam.split("@")[0].strip() if cam else ""
        clean_sname = sname.split("@")[0].strip() if sname else ""

        # Remove qualquer formatação residual com parênteses (ex: 'Cam04 (Cam04_old)')
        if "(" in sname and ")" in sname:
            import re
            m = re.match(r'^(.*?)\s*\((.*?)\)$', sname)
            if m:
                part1, part2 = m.group(1).strip(), m.group(2).strip()
                if part2 == clean_cam or part1 == clean_cam:
                    clean_sname = clean_cam
                elif part2:
                    clean_sname = part1

        import re
        is_cam_pattern = bool(re.match(r'^(cam|c[aâ]mera)\s*\d*.*$', clean_sname, re.I))

        if not sname or clean_sname == clean_cam:
            disp_name = clean_cam or sname or "Cena"
        elif is_cam_pattern:
            # Se for formato de câmera padrão (ex: Cam04, Cam05), prioriza o nome real da câmera atual
            disp_name = clean_cam or sname
        else:
            # Nome personalizado pelo usuário (ex: Fachada, Living, Cozinha, etc.)
            disp_name = sname

        # Resolução
        res = scn.get("resolution", {})
        w = res.get("width", 1920)
        h = res.get("height", 1080)
        res_str = f"{w}x{h}"

        # Sol Selecionado (somente se houver um sol específico ativo; não exibe 'Sem Sol')
        sun_cfg = scn.get("sun", {})
        sun_active = sun_cfg.get("active_sun", "")
        sun_enabled = sun_cfg.get("enabled", True)

        has_sun = sun_enabled and sun_active and sun_active not in ("[Nenhum]", "Nenhum", "Sem Sol", "")

        if has_sun:
            return f"{disp_name}  [{res_str} | {sun_active}]"
        else:
            return f"{disp_name}  [{res_str}]"

    def format_scene_tooltip(self, scn):
        """Tooltip rico em HTML para cada cena da lista."""
        sname = scn.get("name", "Cena")
        cam = scn.get("camera", "Sem Câmera")
        res = scn.get("resolution", {})
        w = res.get("width", 1920)
        h = res.get("height", 1080)
        sun_cfg = scn.get("sun", {})
        sun_active = sun_cfg.get("active_sun", "Sem Sol")
        sun_enabled = sun_cfg.get("enabled", True)
        sun_str = sun_active if (sun_enabled and sun_active and sun_active not in ("[Nenhum]", "Nenhum", "[None]")) else self.tr("no_sun", "Sem Sol")
        lbl_scn = self.tr("tip_lbl_scene", "Cena")
        lbl_cam = self.tr("tip_lbl_camera", "Câmera")
        lbl_res = self.tr("tip_lbl_res", "Resolução")
        lbl_sun = self.tr("tip_lbl_sun", "Sol")
        return f"<b>{lbl_scn}:</b> {sname}<br><b>{lbl_cam}:</b> {cam}<br><b>{lbl_res}:</b> {w}x{h}<br><b>{lbl_sun}:</b> {sun_str}"

    def populate_scenes(self):
        self.is_updating_ui = True
        self.scene_list.clear()

        scenes = self.data.get("scenes", [])
        is_dark = (getattr(self, "current_theme", "dark") == "dark")

        for idx, scn in enumerate(scenes):
            item_text = self.format_scene_label(scn)
            tip_text = self.format_scene_tooltip(scn)

            item = QtWidgets.QListWidgetItem()
            item.setText("")
            item.setSizeHint(QtCore.QSize(0, 46))
            item.setData(QtCore.Qt.UserRole, scn)

            # Instancia o widget customizado para esta linha
            widget = SceneItemWidget(scn, item_text, tip_text, is_dark=is_dark, lang=self.current_lang)
            widget.batch_toggled.connect(lambda state, s=scn: self.on_scene_batch_toggled(s, state))
            widget.rename_requested.connect(lambda s=scn, it=item, w=widget: self.rename_specific_scene(s, it, w))
            widget.thumbnail_menu_requested.connect(self.show_thumbnail_menu)
            widget.scene_selected_requested.connect(lambda s=scn, it=item: self.select_scene_by_item(it))

            self.scene_list.addItem(item)
            self.scene_list.setItemWidget(item, widget)

        self.refresh_cameras()
        self.refresh_suns()

        if scenes:
            self.scene_list.setCurrentRow(0)
            self.update_scene_item_selection_styles(0)
        else:
            self.current_scene = None

        self.is_updating_ui = False
        if getattr(self, "mini_dock", None) and hasattr(self.mini_dock, "refresh_scenes"):
            self.mini_dock.refresh_scenes()

    def on_scene_batch_toggled(self, scene_dict, is_checked):
        """Atualiza a flag de batch_render da cena quando a checkbox da linha for clicada."""
        scene_dict["batch_render"] = is_checked
        SceneManagerData.save(self.data)

    def on_scene_order_changed(self):
        """Atualiza a ordem interna em self.data['scenes'] após o usuário arrastar e soltar itens na lista."""
        new_scenes = []
        for i in range(self.scene_list.count()):
            item = self.scene_list.item(i)
            widget = self.scene_list.itemWidget(item)
            if widget and hasattr(widget, "scn"):
                new_scenes.append(widget.scn)
            else:
                scn_data = item.data(QtCore.Qt.UserRole)
                if scn_data:
                    new_scenes.append(scn_data)

        if new_scenes:
            self.data["scenes"] = new_scenes
            SceneManagerData.save(self.data)
            # Reassocia current_scene à posição selecionada
            row = self.scene_list.currentRow()
            if 0 <= row < len(self.data["scenes"]):
                self.current_scene = self.data["scenes"][row]
            if hasattr(self, "statusBar") and self.statusBar():
                self.statusBar().showMessage("↕️ Ordem das cenas atualizada com sucesso!", 3000)

    def rename_specific_scene(self, scn, item, widget):
        """Abre diálogo para renomear a cena quando o usuário clica no botão de lápis."""
        current_name = scn.get("name", "Cena")
        new_name, ok = StyledInputDialog.getText(
            self,
            self.tr("rename_scene_title"),
            self.tr("rename_scene_prompt"),
            text=current_name
        )
        if not ok or not new_name.strip():
            return

        new_name = new_name.strip()
        if new_name == current_name:
            return

        scn["name"] = new_name
        SceneManagerData.save(self.data)

        # Atualiza o rótulo do widget visual e título de configuração
        formatted_text = self.format_scene_label(scn)
        tip_text = self.format_scene_tooltip(scn)
        widget.lbl_text.setText(formatted_text)
        widget.lbl_text.setToolTip(tip_text)
        widget.lbl_text.repaint()

        if self.current_scene == scn and hasattr(self, "lbl_scene_config_title"):
            self.lbl_scene_config_title.setText(f"{self.tr('scene_config_title')}: {new_name}")

        if hasattr(self, "statusBar") and self.statusBar():
            self.statusBar().showMessage(f"✏️ Cena renomeada para '{new_name}' com sucesso!", 3500)

    def update_scene_item_selection_styles(self, selected_row=None):
        """Atualiza o destaque visual dos widgets filhos conforme as linhas selecionadas (suporta multisseleção com Ctrl/Shift)."""
        if not hasattr(self, "scene_list") or not self.scene_list:
            return
        selected_items = self.scene_list.selectedItems()
        has_selection = bool(selected_items)
        for i in range(self.scene_list.count()):
            it = self.scene_list.item(i)
            if not it:
                continue
            w = self.scene_list.itemWidget(it)
            if w and hasattr(w, "set_selected_style"):
                is_sel = it.isSelected() if has_selection else (i == selected_row)
                w.set_selected_style(selected=is_sel)

    def on_scene_selected(self, row):
        modifiers = QtWidgets.QApplication.keyboardModifiers()
        if bool(modifiers & (QtCore.Qt.ControlModifier | QtCore.Qt.ShiftModifier)):
            self.update_scene_item_selection_styles()
            return

        if row < 0 or row >= len(self.data.get("scenes", [])):
            self.current_scene = None
            return

        self.update_scene_item_selection_styles(row)
        self.current_scene = self.data["scenes"][row]

        # Valida previamente se a câmera associada mudou de nome
        self.sync_renamed_cameras()

        self.load_scene_into_ui(self.current_scene)

        # Auto-aplicar imediatamente no 3ds Max ao trocar de cena na barra lateral (sempre ativo no Modo Simples)
        auto_apply = True if getattr(self, "ui_mode", "advanced") == "simple" else (hasattr(self, "chk_auto_apply") and self.chk_auto_apply.isChecked())
        if auto_apply:
            apply_scene_setup(self.current_scene, self.data)

        # Seleção automática da câmera no 3ds Max ao clicar na cena
        if hasattr(self, "chk_auto_select_cam") and self.chk_auto_select_cam.isChecked():
            self.select_camera_in_scene()

        # Sincroniza o Mini Dock se estiver aberto
        if getattr(self, "mini_dock", None) and hasattr(self.mini_dock, "refresh_scenes"):
            self.mini_dock.refresh_scenes()

    def load_scene_into_ui(self, scene):
        self.is_updating_ui = True

        # Atualiza título da cena ativa sendo configurada
        if hasattr(self, "lbl_scene_config_title"):
            sname = scene.get("name", "Cena")
            self.lbl_scene_config_title.setText(f"{self.tr('scene_config_title')}: {sname}")

        # 1. Câmera
        cam_name = scene.get("camera", "")
        cam_handle = scene.get("camera_handle")
        if cam_handle is not None:
            try:
                anim = rt.getAnimByHandle(int(cam_handle))
                if anim and rt.isValidNode(anim):
                    real_cam = str(anim.name)
                    if real_cam != cam_name:
                        scene["camera"] = real_cam
                        cam_name = real_cam
            except Exception:
                pass
        idx = self.cam_combo.findText(cam_name)
        if idx >= 0:
            self.cam_combo.setCurrentIndex(idx)
        else:
            self.cam_combo.setCurrentIndex(0)
        self.update_camera_info(cam_name)

        # 2. Resolução
        res = scene.get("resolution", {"width": 1920, "height": 1080})
        w = res.get("width", 1920)
        h = res.get("height", 1080)
        self.spin_width.setValue(w)
        self.spin_height.setValue(h)
        self.current_aspect_ratio = float(w) / float(h if h > 0 else 1)
        self.spin_aspect.setValue(self.current_aspect_ratio)

        # 3. Sol
        sun_cfg = scene.get("sun", {})
        self.chk_sun_enabled.setChecked(sun_cfg.get("enabled", True))
        active_sun = sun_cfg.get("active_sun", "[Nenhum]")
        sun_idx = self.sun_combo.findText(active_sun)
        if sun_idx >= 0:
            self.sun_combo.setCurrentIndex(sun_idx)
        if hasattr(self, "chk_isolate_sun") and self.chk_isolate_sun:
            self.chk_isolate_sun.setChecked(sun_cfg.get("isolate", True))

        # 4. Environment
        env_cfg = scene.get("environment", {})
        source = env_cfg.get("source", "max")
        is_corona = (source == "corona")
        if is_corona:
            self.rb_env_corona.setChecked(True)
            self.panel_env_corona.setVisible(True)
            self.panel_env_max.setVisible(False)
        else:
            self.rb_env_max.setChecked(True)
            self.panel_env_corona.setVisible(False)
            self.panel_env_max.setVisible(True)

        self.chk_env_enabled.setChecked(env_cfg.get("use_env", True))
        map_name = env_cfg.get("map_name", "")
        self.lbl_env_map.setText(map_name if map_name else "[Padrão do Max]")
        self.spin_env_rot.setValue(env_cfg.get("rotation", 0.0))
        self.refresh_env_channels(target_channel=env_cfg.get("channel", None))
        self.refresh_corona_env_ui(env_cfg.get("corona", None))

        # 5. Layers
        self.refresh_layers_ui(scene.get("layers", {}))

        # 6. Objetos
        self.refresh_objects_table()

        # 7. Sincroniza estado dos botões Colar com a memória
        self.update_paste_buttons_state()

        self.is_updating_ui = False

    def update_paste_buttons_state(self):
        """Habilita ou desabilita o botão Colar em cada quadrante de acordo com o clipboard."""
        cards_map = {
            "camera": getattr(self, "card_camera", None),
            "aspect": getattr(self, "card_aspect", None),
            "sun": getattr(self, "card_sun", None),
            "env": getattr(self, "card_env", None),
            "layers": getattr(self, "card_layers", None),
            "objects": getattr(self, "card_objects", None),
        }
        for mod_id, card in cards_map.items():
            if card and hasattr(card, "btn_paste"):
                card.btn_paste.setEnabled(mod_id in self.quadrant_clipboard)

    def copy_quadrant(self, mod_id, card_widget):
        """Copia os dados de um quadrante específico da cena atual para o clipboard."""
        if not self.current_scene:
            QtWidgets.QMessageBox.warning(self, "Aviso", "Selecione uma cena para copiar as configurações.")
            return

        import copy
        sname = self.current_scene.get("name", "Cena")

        if mod_id == "camera":
            self.quadrant_clipboard["camera"] = self.current_scene.get("camera", "")
            self.quadrant_clipboard["camera_handle"] = self.current_scene.get("camera_handle", None)
            self.quadrant_clipboard["camera_locked"] = self.current_scene.get("camera_locked", False)
            msg = f"Câmera '{self.quadrant_clipboard['camera']}' copiada de '{sname}'!"

        elif mod_id == "aspect":
            self.quadrant_clipboard["aspect"] = {
                "resolution": copy.deepcopy(self.current_scene.get("resolution", {"width": 1920, "height": 1080})),
                "aspect_ratio": self.current_aspect_ratio,
                "locked": self.aspect_locked
            }
            msg = f"Resolução & Aspecto copiados de '{sname}'!"

        elif mod_id == "sun":
            self.quadrant_clipboard["sun"] = copy.deepcopy(self.current_scene.get("sun", {
                "enabled": True, "active_sun": "[Nenhum]", "isolate": True
            }))
            msg = f"Configurações do Sol copiadas de '{sname}'!"

        elif mod_id == "env":
            self.quadrant_clipboard["env"] = copy.deepcopy(self.current_scene.get("environment", {
                "source": "max", "use_env": True, "map_name": "", "rotation": 0.0, "channel": 0
            }))
            msg = f"Environment copiado de '{sname}'!"

        elif mod_id == "layers":
            self.quadrant_clipboard["layers"] = copy.deepcopy(self.current_scene.get("layers", {}))
            msg = f"Estado das Layers copiado de '{sname}'!"

        elif mod_id == "objects":
            self.quadrant_clipboard["objects"] = copy.deepcopy(self.current_scene.get("object_states", {}))
            msg = f"Overrides de Objetos copiados de '{sname}'!"

        else:
            return

        card_widget.notify_copied()
        self.update_paste_buttons_state()
        if hasattr(self, "statusBar") and self.statusBar():
            self.statusBar().showMessage(f"📋 {msg}", 4000)

    def paste_quadrant(self, mod_id, card_widget):
        """Cola os dados do clipboard no quadrante correspondente da cena atual."""
        if not self.current_scene:
            QtWidgets.QMessageBox.warning(self, "Aviso", "Selecione uma cena para colar as configurações.")
            return

        if mod_id not in self.quadrant_clipboard:
            QtWidgets.QMessageBox.information(self, "Aviso", "Nenhuma configuração foi copiada para este quadrante ainda.")
            return

        import copy
        sname = self.current_scene.get("name", "Cena")

        if mod_id == "camera":
            cam = self.quadrant_clipboard["camera"]
            self.current_scene["camera"] = cam
            self.current_scene["camera_handle"] = self.quadrant_clipboard.get("camera_handle", None)
            cam_locked = self.quadrant_clipboard.get("camera_locked", False)
            self.current_scene["camera_locked"] = cam_locked
            self.is_updating_ui = True
            idx = self.cam_combo.findText(cam)
            if idx >= 0:
                self.cam_combo.setCurrentIndex(idx)
            else:
                self.cam_combo.setCurrentIndex(0)
            self.is_updating_ui = False
            self.update_camera_info(cam)
            node = MaxSceneTools.get_node(name=cam)
            if node:
                self.set_camera_transform_locks(node, cam_locked)
                self.update_camera_lock_button(cam_locked)
            self.update_scene_list_item_text()
            if cam and cam != "[Nenhuma Câmera]":
                MaxSceneTools.set_viewport_camera(cam)
            msg = f"Câmera '{cam}' colada na cena '{sname}'!"

        elif mod_id == "aspect":
            asp_data = self.quadrant_clipboard["aspect"]
            res = copy.deepcopy(asp_data["resolution"])
            self.current_scene["resolution"] = res
            self.is_updating_ui = True
            w = res.get("width", 1920)
            h = res.get("height", 1080)
            self.spin_width.setValue(w)
            self.spin_height.setValue(h)
            self.current_aspect_ratio = asp_data.get("aspect_ratio", float(w) / float(h if h > 0 else 1))
            self.spin_aspect.setValue(self.current_aspect_ratio)
            self.btn_lock.setText("")
            self.btn_lock.setIcon(get_svg_icon("lock" if self.aspect_locked else "unlock", normal_color="#ffffff" if self.aspect_locked else "#71717a", size=18))
            self.btn_lock.setProperty("locked", "true" if self.aspect_locked else "false")
            self.btn_lock.style().unpolish(self.btn_lock)
            self.btn_lock.style().polish(self.btn_lock)
            self.is_updating_ui = False
            self.save_resolution()
            msg = f"Resolução & Aspecto colados na cena '{sname}'!"

        elif mod_id == "sun":
            sun_data = copy.deepcopy(self.quadrant_clipboard["sun"])
            self.current_scene["sun"] = sun_data
            self.is_updating_ui = True
            self.chk_sun_enabled.setChecked(sun_data.get("enabled", True))
            active_sun = sun_data.get("active_sun", "[Nenhum]")
            s_idx = self.sun_combo.findText(active_sun)
            if s_idx >= 0:
                self.sun_combo.setCurrentIndex(s_idx)
            if hasattr(self, "chk_isolate_sun") and self.chk_isolate_sun:
                self.chk_isolate_sun.setChecked(sun_data.get("isolate", True))
            self.is_updating_ui = False
            self.on_sun_changed()
            msg = f"Configurações do Sol coladas na cena '{sname}'!"

        elif mod_id == "env":
            env_data = copy.deepcopy(self.quadrant_clipboard["env"])
            self.current_scene["environment"] = env_data
            self.is_updating_ui = True
            source = env_data.get("source", "max")
            is_corona = (source == "corona")
            if is_corona:
                self.rb_env_corona.setChecked(True)
                self.panel_env_corona.setVisible(True)
                self.panel_env_max.setVisible(False)
            else:
                self.rb_env_max.setChecked(True)
                self.panel_env_corona.setVisible(False)
                self.panel_env_max.setVisible(True)

            self.chk_env_enabled.setChecked(env_data.get("use_env", True))
            map_name = env_data.get("map_name", "")
            self.lbl_env_map.setText(map_name if map_name else "[Padrão do Max]")
            self.spin_env_rot.setValue(env_data.get("rotation", 0.0))
            self.refresh_env_channels(target_channel=env_data.get("channel", None))
            self.refresh_corona_env_ui(env_data.get("corona", None))
            self.is_updating_ui = False
            MaxSceneTools.apply_scene(self.current_scene, self.data)
            msg = f"Environment colado na cena '{sname}'!"

        elif mod_id == "layers":
            layers_data = copy.deepcopy(self.quadrant_clipboard["layers"])
            self.current_scene["layers"] = layers_data
            self.refresh_layers_ui(layers_data)
            for l_name, is_on in layers_data.items():
                MaxSceneTools.set_layer_state(l_name, is_on)
            rt.redrawViews()
            msg = f"Estado das Layers colado na cena '{sname}'!"

        elif mod_id == "objects":
            obj_data = copy.deepcopy(self.quadrant_clipboard["objects"])
            self.current_scene["object_states"] = obj_data
            self.refresh_objects_table()
            tracked_objects = self.data.get("tracked_objects", {})
            for obj_name, tracked_info in tracked_objects.items():
                node = MaxSceneTools.get_node(name=tracked_info.get("name", obj_name), handle=tracked_info.get("handle"))
                if not node:
                    continue
                state = obj_data.get(obj_name, {})
                if "visible" in state:
                    node.isHidden = not bool(state["visible"])
                else:
                    node.isHidden = bool(state.get("hidden", tracked_info.get("base_hidden", False)))
                if hasattr(node, "primaryVisibility"):
                    node.primaryVisibility = bool(state.get("primary_visibility", tracked_info.get("base_primary_visibility", True)))
                if hasattr(node, "renderable"):
                    node.renderable = bool(state.get("renderable", tracked_info.get("base_renderable", True)))
                if state.get("use_transform") and state.get("transform"):
                    m = list_to_matrix(state["transform"])
                    if m:
                        node.transform = m
                else:
                    base_tf = tracked_info.get("base_transform")
                    if base_tf:
                        bm = list_to_matrix(base_tf)
                        if bm:
                            node.transform = bm
            rt.redrawViews()
            msg = f"Overrides de Objetos colados na cena '{sname}'!"

        SceneManagerData.save(self.data)
        card_widget.notify_pasted()
        if hasattr(self, "statusBar") and self.statusBar():
            self.statusBar().showMessage(f"📥 {msg}", 4000)

    def add_new_scene(self):
        """Cria uma nova cena capturando o estado atual do 3ds Max."""
        # Pergunta nome da cena
        name, ok = QtWidgets.QInputDialog.getText(self, "Nova Cena", "Nome da Cena:", text=f"Cena {len(self.data.get('scenes', [])) + 1}")
        if not ok or not name.strip():
            return

        name = name.strip()
        cam = MaxSceneTools.get_current_viewport_camera()
        if not cam:
            all_cams = MaxSceneTools.get_cameras()
            cam = all_cams[0]["name"] if all_cams else "Sem Câmera"

        cam_node = MaxSceneTools.get_node(name=cam) if cam and cam != "Sem Câmera" else None
        cam_handle = None
        if cam_node and rt.isValidNode(cam_node):
            try:
                cam_handle = int(rt.getHandleByAnim(cam_node))
            except Exception:
                cam_handle = None

        # Captura layers atuais
        layers_dict = {}
        for l in MaxSceneTools.get_layers():
            layers_dict[l["name"]] = l["on"]

        # Captura sol ativo
        all_suns = MaxSceneTools.get_suns()
        active_sun = "[Nenhum]"
        for s in all_suns:
            if s["enabled"]:
                active_sun = s["name"]
                break

        env_info = MaxSceneTools.capture_environment()

        obj_states = {}
        for t_name in self.data.get("tracked_objects", {}).keys():
            obj_states[t_name] = {
                "hidden": False,
                "primary_visibility": True,
                "renderable": True,
                "use_transform": False,
                "transform": None
            }

        new_scene = {
            "name": name,
            "camera": cam,
            "camera_handle": cam_handle,
            "batch_render": True,
            "resolution": {
                "width": int(rt.renderWidth) if rt.renderWidth > 0 else 1920,
                "height": int(rt.renderHeight) if rt.renderHeight > 0 else 1080
            },
            "sun": {
                "enabled": True,
                "active_sun": active_sun,
                "isolate": True
            },
            "environment": env_info,
            "layers": layers_dict,
            "object_states": obj_states
        }

        self.data.setdefault("scenes", []).append(new_scene)
        SceneManagerData.save(self.data)
        self.populate_scenes()
        self.scene_list.setCurrentRow(len(self.data["scenes"]) - 1)

    def create_scenes_from_all_cameras(self):
        """Cria automaticamente uma cena para cada câmera existente no 3ds Max."""
        all_cams = MaxSceneTools.get_cameras()
        if not all_cams:
            QtWidgets.QMessageBox.warning(
                self, "Aviso",
                "Nenhuma câmera encontrada na cena do 3ds Max!\n"
                "Crie uma CoronaCamera ou PhysicalCamera primeiro."
            )
            return

        existing_scenes = self.data.get("scenes", [])
        replace_mode = False

        if existing_scenes:
            cam_names_str = "\n".join([f"  • {c['name']}" for c in all_cams[:6]])
            if len(all_cams) > 6:
                cam_names_str += f"\n  ... e mais {len(all_cams) - 6} câmeras"

            msg = (
                f"Foram encontradas {len(all_cams)} câmera(s) no 3ds Max:\n\n"
                f"{cam_names_str}\n\n"
                f"Você já possui {len(existing_scenes)} cena(s) cadastradas.\n"
                "Como deseja criar as novas cenas?"
            )
            cam_names = [c["name"] for c in all_cams]
            dlg = StyledCameraImportDialog(
                self, cam_count=len(all_cams), cam_names=cam_names, existing_count=len(existing_scenes)
            )
            if dlg.exec_() != QtWidgets.QDialog.Accepted:
                return
            if dlg.result_choice == "replace":
                replace_mode = True
            elif dlg.result_choice != "add":
                return

        if replace_mode:
            self.data["scenes"] = []

        # Captura estado base atual da cena (Layers, Sol, Env, Resolução)
        layers_dict = {l["name"]: l["on"] for l in MaxSceneTools.get_layers()}

        all_suns = MaxSceneTools.get_suns()
        active_sun = "[Nenhum]"
        for s in all_suns:
            if s["enabled"]:
                active_sun = s["name"]
                break

        env_info = MaxSceneTools.capture_environment()
        w = int(rt.renderWidth) if rt.renderWidth > 0 else 1920
        h = int(rt.renderHeight) if rt.renderHeight > 0 else 1080

        existing_names = [s.get("name") for s in self.data.get("scenes", [])]
        existing_cams = [s.get("camera") for s in self.data.get("scenes", [])]
        added_count = 0

        for cam in all_cams:
            cam_name = cam["name"]
            
            # Se a câmera já possui uma cena associada, pula para não duplicar
            if not replace_mode and cam_name in existing_cams:
                continue

            scene_name = cam_name
            counter = 1
            while scene_name in existing_names:
                scene_name = f"{cam_name}_{counter}"
                counter += 1

            obj_states = {}
            for t_name in self.data.get("tracked_objects", {}).keys():
                obj_states[t_name] = {
                    "hidden": False,
                    "primary_visibility": True,
                    "renderable": True,
                    "use_transform": False,
                    "transform": None
                }

            cam_handle = cam.get("handle")
            new_scene = {
                "name": scene_name,
                "camera": cam_name,
                "camera_handle": cam_handle,
                "batch_render": True,
                "resolution": {
                    "width": w,
                    "height": h
                },
                "sun": {
                    "enabled": True,
                    "active_sun": active_sun,
                    "isolate": True
                },
                "environment": dict(env_info),
                "layers": dict(layers_dict),
                "object_states": obj_states
            }
            self.data.setdefault("scenes", []).append(new_scene)
            existing_names.append(scene_name)
            added_count += 1

        SceneManagerData.save(self.data)
        self.populate_scenes()

        if self.data["scenes"]:
            self.scene_list.setCurrentRow(0)

        QtWidgets.QMessageBox.information(
            self, "Cenas Criadas",
            f"✅ {added_count} cena(s) foram criadas automaticamente com base nas câmeras da cena!"
        )

    def duplicate_scene(self):
        """Duplica a cena selecionada ou todas as cenas selecionadas via Ctrl/Shift."""
        selected_items = self.scene_list.selectedItems()
        selected_rows = sorted([self.scene_list.row(item) for item in selected_items])
        if not selected_rows:
            if self.current_scene:
                for i, scn in enumerate(self.data.get("scenes", [])):
                    if scn == self.current_scene:
                        selected_rows = [i]
                        break
        if not selected_rows:
            return

        import copy
        new_indices = []
        for row in selected_rows:
            if 0 <= row < len(self.data.get("scenes", [])):
                src_scene = self.data["scenes"][row]
                dup = copy.deepcopy(src_scene)
                orig_name = dup.get("name", "Cena")
                dup["name"] = f"{orig_name} (Cópia)"
                self.data["scenes"].append(dup)
                new_indices.append(len(self.data["scenes"]) - 1)

        SceneManagerData.save(self.data)
        self.populate_scenes()

        # Seleciona as novas cenas duplicadas
        self.scene_list.clearSelection()
        for idx in new_indices:
            item = self.scene_list.item(idx)
            if item:
                item.setSelected(True)
        if new_indices:
            self.scene_list.setCurrentRow(new_indices[-1])

        if hasattr(self, "statusBar") and self.statusBar():
            count = len(new_indices)
            msg = f"📋 {count} cena(s) duplicada(s) com sucesso!" if count > 1 else "📋 Cena duplicada com sucesso!"
            self.statusBar().showMessage(msg, 3500)

    def delete_scene(self):
        """Exclui a cena selecionada ou todas as cenas selecionadas via Ctrl/Shift."""
        selected_items = self.scene_list.selectedItems()
        selected_rows = sorted([self.scene_list.row(item) for item in selected_items])
        if not selected_rows:
            row = self.scene_list.currentRow()
            if 0 <= row < len(self.data.get("scenes", [])):
                selected_rows = [row]
            elif self.current_scene:
                for i, scn in enumerate(self.data.get("scenes", [])):
                    if scn == self.current_scene:
                        selected_rows = [i]
                        break
        if not selected_rows:
            return

        count = len(selected_rows)
        if count == 1:
            scene_name = self.data["scenes"][selected_rows[0]].get("name", "Cena")
            question_text = f"Deseja realmente excluir a cena '{scene_name}'?"
        else:
            names = [self.data["scenes"][r].get("name", "Cena") for r in selected_rows[:3]]
            names_preview = ", ".join(names)
            if count > 3:
                names_preview += f" e mais {count - 3} cena(s)"
            question_text = f"Deseja realmente excluir as {count} cenas selecionadas?\n({names_preview})"

        reply = StyledConfirmDialog.ask(
            self,
            "Excluir Cena" if count == 1 else "Excluir Cenas Selecionadas",
            question_text,
            yes_label="Excluir",
            no_label="Cancelar",
            is_danger=True
        )
        if reply:
            # Remove de trás para frente para preservar os índices
            for row in reversed(selected_rows):
                if 0 <= row < len(self.data.get("scenes", [])):
                    self.data["scenes"].pop(row)

            SceneManagerData.save(self.data)
            self.populate_scenes()

            # Mantém a seleção em uma cena válida próxima
            total = len(self.data.get("scenes", []))
            if total > 0:
                first_del = selected_rows[0]
                new_row = min(first_del, total - 1)
                self.scene_list.setCurrentRow(new_row)
            else:
                self.current_scene = None

            if hasattr(self, "statusBar") and self.statusBar():
                msg = f"🗑️ {count} cena(s) excluída(s) com sucesso!" if count > 1 else f"🗑️ Cena '{scene_name}' excluída com sucesso!"
                self.statusBar().showMessage(msg, 3500)

    def on_auto_apply_toggled(self, checked):
        self.btn_activate_scene.setVisible(not checked)
        if checked and self.current_scene:
            apply_scene_setup(self.current_scene, self.data)

    def apply_current_scene(self):
        if not self.current_scene:
            return
        self.btn_activate_scene.setText("⏳ APLICANDO...")
        QtWidgets.QApplication.processEvents()

        success = apply_scene_setup(self.current_scene, self.data)

        self.btn_activate_scene.setText("▶️ ATIVAR CENA NO MAX")
        if success:
            self.btn_activate_scene.setStyleSheet("background-color: #10b981; color: white;")
            QtCore.QTimer.singleShot(1000, lambda: self.btn_activate_scene.setStyleSheet(""))

    # -----------------------------------------------------------------
    # CÂMERA MÉTODOS
    # -----------------------------------------------------------------
    def rename_selected_camera(self):
        """Renomeia a câmera selecionada no 3ds Max e atualiza todas as referências nas cenas salvas."""
        current_cam = self.cam_combo.currentText().strip()
        if not current_cam or current_cam in ("[Nenhuma Câmera]", "Sem Câmeras", "[No Camera]", "[Ninguna Cámara]"):
            QtWidgets.QMessageBox.information(
                self, self.tr("rename_cam_title"), self.tr("rename_cam_empty")
            )
            return

        cam_node = MaxSceneTools.get_node(name=current_cam)
        if not cam_node or not rt.isValidNode(cam_node):
            QtWidgets.QMessageBox.warning(
                self, self.tr("rename_cam_title"), self.tr("rename_cam_not_found").format(name=current_cam)
            )
            return

        new_name, ok = StyledInputDialog.getText(
            self,
            self.tr("rename_cam_title"),
            self.tr("rename_cam_prompt"),
            text=current_cam
        )
        if not ok or not new_name.strip():
            return

        new_name = new_name.strip()
        if new_name == current_cam:
            return

        # Verifica se já existe um nó com esse nome no 3ds Max
        existing_node = MaxSceneTools.get_node(name=new_name)
        if existing_node and existing_node != cam_node:
            QtWidgets.QMessageBox.warning(
                self,
                self.tr("rename_cam_title"),
                self.tr("rename_cam_duplicate").format(name=new_name)
            )
            return

        # Renomeia o nó no 3ds Max
        try:
            old_name = str(cam_node.name)
            cam_node.name = new_name
            cam_handle = None
            try:
                cam_handle = int(rt.getHandleByAnim(cam_node))
            except Exception:
                pass

            # Se a câmera tiver target e o nome do target seguir padrão, renomeia também
            if hasattr(cam_node, "target") and cam_node.target and rt.isValidNode(cam_node.target):
                if cam_node.target.name == f"{old_name}.Target":
                    cam_node.target.name = f"{new_name}.Target"

            # Atualiza a cena atual se estiver ativa
            if self.current_scene:
                if self.current_scene.get("camera") == old_name or (cam_handle and self.current_scene.get("camera_handle") == cam_handle):
                    self.current_scene["camera"] = new_name
                    if cam_handle:
                        self.current_scene["camera_handle"] = cam_handle
                    if self.current_scene.get("name") == old_name:
                        self.current_scene["name"] = new_name

            # Atualiza todas as cenas salvas que apontavam para old_name
            for scn in self.data.get("scenes", []):
                if scn.get("camera") == old_name or (cam_handle and scn.get("camera_handle") == cam_handle):
                    scn["camera"] = new_name
                    if cam_handle:
                        scn["camera_handle"] = cam_handle
                    if scn.get("name") == old_name:
                        scn["name"] = new_name

            SceneManagerData.save(self.data)

            # Atualiza a lista de câmeras no combo e seleciona o new_name
            self.refresh_cameras()
            idx = self.cam_combo.findText(new_name)
            if idx >= 0:
                self.cam_combo.blockSignals(True)
                self.cam_combo.setCurrentIndex(idx)
                self.cam_combo.blockSignals(False)

            self.update_camera_info(new_name)
            self.update_all_scene_list_items()
            if getattr(self, "mini_dock", None) and hasattr(self.mini_dock, "refresh_scenes"):
                self.mini_dock.refresh_scenes()

            rt.redrawViews()

            if hasattr(self, "statusBar") and self.statusBar():
                self.statusBar().showMessage(
                    f"✏️ {self.tr('rename_cam_success').format(name=new_name)}",
                    4000
                )
        except Exception as e:
            QtWidgets.QMessageBox.critical(
                self, self.tr("rename_cam_title"), f"{self.tr('msg_error')}: {e}"
            )

    def sync_renamed_cameras(self):
        """Verifica todas as cenas salvas contra os nós reais de câmera no 3ds Max.
        Identifica através do handle persistente (AnimHandle) que é a mesma câmera,
        e atualiza automaticamente no Scene Flow:
        - Nome da câmera associada
        - Nome exibido da cena
        - Dropdown de câmeras (cam_combo) e seleção ativa
        - Lista interativa de cenas
        - Cabeçalho de configurações
        """
        scenes = self.data.get("scenes", [])
        if not scenes:
            return False

        changed = False

        # 1. Indexa handles para cenas que ainda não possuam
        for scn in scenes:
            cam_name = scn.get("camera")
            cam_handle = scn.get("camera_handle")
            if cam_handle is None and cam_name and cam_name != "Sem Câmera":
                try:
                    node = MaxSceneTools.get_node(name=cam_name)
                    if node and rt.isValidNode(node):
                        scn["camera_handle"] = int(rt.getHandleByAnim(node))
                        changed = True
                except Exception:
                    pass

        # 2. Varre as cenas e detecta câmeras renomeadas pelo handle persistente do 3ds Max
        import re
        for scn in scenes:
            cam_handle = scn.get("camera_handle")
            saved_cam = scn.get("camera", "")
            saved_name = scn.get("name", "")

            if cam_handle is not None:
                try:
                    node = rt.getAnimByHandle(int(cam_handle))
                    if node and rt.isValidNode(node):
                        current_max_name = str(node.name)
                        clean_cam = current_max_name.split("@")[0].strip()
                        clean_saved_name = saved_name.split("@")[0].strip() if saved_name else ""
                        old_base = saved_cam.split("@")[0].strip() if saved_cam else ""

                        # 2a. O nó no 3ds Max mudou de nome
                        if current_max_name != saved_cam:
                            scn["camera"] = current_max_name
                            changed = True

                        # 2b. Sincroniza o nome da cena se for baseado na câmera
                        is_cam_pattern = bool(re.match(r'^(cam|c[aâ]mera)\s*\d*.*$', clean_saved_name, re.I))
                        has_parens = "(" in saved_name and ")" in saved_name

                        if (not saved_name or 
                            saved_name == saved_cam or 
                            clean_saved_name == old_base or 
                            has_parens or 
                            (is_cam_pattern and clean_saved_name != clean_cam)):
                            if scn.get("name") != clean_cam:
                                scn["name"] = clean_cam
                                changed = True
                except Exception:
                    pass

        if changed:
            SceneManagerData.save(self.data)

            # Atualiza combo de câmeras
            self.refresh_cameras()

            # Atualiza info e seleção da cena atual
            if self.current_scene:
                current_cam = self.current_scene.get("camera", "")
                idx = self.cam_combo.findText(current_cam)
                if idx >= 0:
                    self.cam_combo.blockSignals(True)
                    self.cam_combo.setCurrentIndex(idx)
                    self.cam_combo.blockSignals(False)
                self.update_camera_info(current_cam)

                if hasattr(self, "lbl_scene_config_title"):
                    sname = self.current_scene.get("name", "Cena")
                    self.lbl_scene_config_title.setText(f"{self.tr('scene_config_title')}: {sname}")

            # Atualiza todos os itens visuais da lista de cenas
            self.update_all_scene_list_items()

            if getattr(self, "mini_dock", None) and hasattr(self.mini_dock, "refresh_scenes"):
                self.mini_dock.refresh_scenes()

            if hasattr(self, "statusBar") and self.statusBar():
                self.statusBar().showMessage("🔄 Câmera renomeada detectada e sincronizada no Scene Flow!", 3500)

            return True

        return False

    def update_all_scene_list_items(self):
        """Atualiza rapidamente os textos e tooltips de todos os itens da lista de cenas sem recriar widgets."""
        if not hasattr(self, "scene_list") or not self.scene_list:
            return
        scenes = self.data.get("scenes", [])
        for i in range(self.scene_list.count()):
            item = self.scene_list.item(i)
            if not item:
                continue
            if i < len(scenes):
                scn = scenes[i]
                item.setData(QtCore.Qt.UserRole, scn)
            else:
                scn = item.data(QtCore.Qt.UserRole)
            if scn:
                lbl_str = self.format_scene_label(scn)
                tip_str = self.format_scene_tooltip(scn)
                w = self.scene_list.itemWidget(item)
                if w and hasattr(w, "update_scene_data"):
                    w.update_scene_data(self.current_scene, tip_str)
                elif w and hasattr(w, "lbl_text"):
                    w.lbl_text.setText(lbl_str)
                    w.lbl_text.setToolTip(tip_str)
                item.setText("")
                item.setToolTip(tip_str)

    def install_camera_event_callback(self):
        """Instala um NodeEventCallback leve e de alta performance no 3ds Max para detectar
        imediatamente quando o usuário renomear qualquer câmera no 3ds Max (Scene Explorer, Modify, etc.)."""
        try:
            mxs_code = """
global SceneFlow_NodeEventCallback
try (
    if SceneFlow_NodeEventCallback != undefined do (
        SceneFlow_NodeEventCallback = undefined
        gc light:true
    )
) catch ()

fn SceneFlow_OnNodeNameChanged ev handles = (
    try (
        python.Execute "import ui; ui.sync_active_scene_manager()"
    ) catch ()
)

SceneFlow_NodeEventCallback = NodeEventCallback delay:0 nameChanged:SceneFlow_OnNodeNameChanged
"""
            rt.execute(mxs_code)
        except Exception as e:
            logger.warning(f"Não foi possível registrar SceneFlow_NodeEventCallback: {e}")

    def remove_camera_event_callback(self):
        """Remove o NodeEventCallback ao fechar a interface para garantir limpeza absoluta."""
        try:
            mxs_cleanup = """
try (
    if SceneFlow_NodeEventCallback != undefined do (
        SceneFlow_NodeEventCallback = undefined
        gc light:true
    )
) catch ()
"""
            rt.execute(mxs_cleanup)
        except Exception:
            pass

    def refresh_cameras(self):
        current_text = self.cam_combo.currentText()
        if self.current_scene:
            saved_cam = self.current_scene.get("camera")
            if saved_cam:
                current_text = saved_cam
        self.cam_combo.blockSignals(True)
        self.cam_combo.clear()
        cams = MaxSceneTools.get_cameras()
        self.cam_combo.addItem("[Nenhuma Câmera]")
        for c in cams:
            self.cam_combo.addItem(c["name"])

        idx = self.cam_combo.findText(current_text)
        if idx >= 0:
            self.cam_combo.setCurrentIndex(idx)
        else:
            self.cam_combo.setCurrentIndex(0)
        self.cam_combo.blockSignals(False)

        # Atualiza o status visual e o painel de informações da câmera
        active_cam = self.cam_combo.currentText()
        self.update_camera_info(active_cam)

        if hasattr(self, "statusBar") and self.statusBar():
            cam_count = len(cams)
            self.statusBar().showMessage(f"📷 Lista de câmeras atualizada ({cam_count} câmera(s) encontrada(s)).", 3000)

    def on_camera_changed(self):
        if self.is_updating_ui or not self.current_scene:
            return
        cam_name = self.cam_combo.currentText()
        self.current_scene["camera"] = cam_name

        cam_node = MaxSceneTools.get_node(name=cam_name) if cam_name and cam_name != "[Nenhuma Câmera]" else None
        if cam_node and rt.isValidNode(cam_node):
            try:
                self.current_scene["camera_handle"] = int(rt.getHandleByAnim(cam_node))
            except Exception:
                self.current_scene["camera_handle"] = None
        else:
            self.current_scene["camera_handle"] = None

        self.update_camera_info(cam_name)
        SceneManagerData.save(self.data)
        self.update_scene_list_item_text()

        # Atualiza a viewport imediatamente para a câmera selecionada
        if cam_name and cam_name != "[Nenhuma Câmera]":
            MaxSceneTools.set_viewport_camera(cam_name, cam_handle=self.current_scene.get("camera_handle"))

    def grab_viewport_camera(self):
        cam = MaxSceneTools.get_current_viewport_camera()
        if cam:
            idx = self.cam_combo.findText(cam)
            if idx >= 0:
                self.cam_combo.setCurrentIndex(idx)
        else:
            QtWidgets.QMessageBox.information(self, "Aviso", "A viewport ativa não está em uma câmera.")

    def set_viewport_to_cam(self):
        cam_name = self.cam_combo.currentText()
        cam_handle = self.current_scene.get("camera_handle") if self.current_scene else None
        if cam_name and cam_name != "[Nenhuma Câmera]":
            MaxSceneTools.set_viewport_camera(cam_name, cam_handle=cam_handle)

    def select_sun_in_scene(self):
        """Seleciona o nó de Sol ativo na viewport do 3ds Max."""
        sun_name = self.sun_combo.currentText()
        if not sun_name or sun_name in ("[Nenhum]", "[Nenhum Sol]", "[No Sun]", "[Ninguno]"):
            self.show_toast("Nenhum sol selecionado.")
            return
        node = MaxSceneTools.get_node(name=sun_name)
        if node and rt.isValidNode(node):
            try:
                try:
                    rt.subObjectLevel = 0
                except Exception:
                    pass
                try:
                    rt.toolMode.commandMode = rt.Name("select")
                except Exception:
                    pass
                rt.select(node)
                self.show_toast(f"Sol '{sun_name}' selecionado.")
            except Exception as e:
                self.show_toast(f"Erro ao selecionar: {e}")
        else:
            self.show_toast(f"Sol '{sun_name}' não encontrado na cena.")

    def select_camera_in_scene(self):
        cam_name = self.cam_combo.currentText()
        if not cam_name or cam_name in ("[Nenhuma Câmera]", "Sem Câmeras", "[No Camera]", "[Ninguna Cámara]"):
            QtWidgets.QMessageBox.information(self, "Aviso", "Nenhuma câmera selecionada na lista.")
            return
        cam_handle = self.current_scene.get("camera_handle") if self.current_scene else None
        node = MaxSceneTools.get_node(name=cam_name, handle=cam_handle)
        if node and rt.isValidNode(node):
            try:
                # Garante que o 3ds Max saia de qualquer sub-objeto ou modo de comando travado
                try:
                    rt.subObjectLevel = 0
                except Exception:
                    pass
                try:
                    rt.toolMode.commandMode = rt.Name("select")
                except Exception:
                    pass
                rt.clearSelection()
                rt.select(node)
                rt.completeRedraw()
                try:
                    rt.windows.processPostedMessages()
                except Exception:
                    pass
            except Exception as e:
                print(f"[SceneFlow] Erro ao selecionar câmera: {e}")
            if hasattr(self, "statusBar") and self.statusBar():
                self.statusBar().showMessage(f"🎯 Câmera '{cam_name}' selecionada no 3ds Max!", 3500)
        else:
            QtWidgets.QMessageBox.warning(self, "Aviso", f"Câmera '{cam_name}' não foi encontrada na cena do 3ds Max.")

    def is_camera_locked(self, node):
        """Verifica se o nó possui travas de transformação ativas."""
        if not node or not rt.isValidNode(node):
            return False
        try:
            flags = str(rt.getTransformLockFlags(node))
            return flags != "#{}"
        except Exception:
            return False

    def set_camera_transform_locks(self, node, locked):
        """Aplica ou remove travas de Move, Rotate e Scale no nó da câmera e seu target."""
        if not node or not rt.isValidNode(node):
            return False
        try:
            flag = rt.Name("all") if locked else rt.Name("none")
            rt.setTransformLockFlags(node, flag)
            if hasattr(node, "target") and node.target and rt.isValidNode(node.target):
                rt.setTransformLockFlags(node.target, flag)
            return True
        except Exception as e:
            print(f"[SceneFlow] Erro ao alterar travas da câmera: {e}")
            return False

    def update_camera_lock_button(self, is_locked):
        """Atualiza o ícone e tooltip do botão de trava da câmera."""
        if not hasattr(self, "btn_lock_cam"):
            return
        is_dark = (self.current_theme == "dark")
        icon_name = "lock" if is_locked else "unlock"
        lock_col = "#ffffff" if is_locked else ("#71717a" if is_dark else "#94a3b8")
        self.btn_lock_cam.setIcon(get_svg_icon(icon_name, normal_color=lock_col, size=18))
        self.btn_lock_cam.setProperty("locked", "true" if is_locked else "false")
        self.btn_lock_cam.style().unpolish(self.btn_lock_cam)
        self.btn_lock_cam.style().polish(self.btn_lock_cam)
        if is_locked:
            self.btn_lock_cam.setToolTip(self.tr("tip_lock_cam_locked"))
        else:
            self.btn_lock_cam.setToolTip(self.tr("tip_lock_cam_unlocked"))

    def toggle_camera_lock(self):
        """Alterna as travas de transformação da câmera selecionada."""
        cam_name = self.cam_combo.currentText().strip()
        if not cam_name or cam_name in ("[Nenhuma Câmera]", "Sem Câmeras"):
            QtWidgets.QMessageBox.information(self, "Aviso", "Selecione uma câmera válida para travar.")
            return

        node = MaxSceneTools.get_node(name=cam_name)
        if not node:
            QtWidgets.QMessageBox.warning(self, "Aviso", f"Câmera '{cam_name}' não encontrada na cena.")
            return

        currently_locked = self.is_camera_locked(node)
        new_state = not currently_locked
        self.set_camera_transform_locks(node, new_state)
        self.update_camera_lock_button(new_state)

        # Atualiza a legenda de status
        self.update_camera_info(cam_name)

        # Salva o estado da câmera travada na cena ativa
        if self.current_scene:
            self.current_scene["camera_locked"] = new_state
            SceneManagerData.save(self.data)

        status_msg = "🔒 Câmera travada (Move, Rotate, Scale bloqueados)" if new_state else "🔓 Câmera destravada"
        if hasattr(self, "statusBar") and self.statusBar():
            self.statusBar().showMessage(f"{status_msg}: '{cam_name}'", 3500)

    def update_camera_info(self, cam_name):
        node = MaxSceneTools.get_node(name=cam_name)
        if node:
            cname = str(rt.classOf(node))
            clean_cname = cname.replace("Camera", "Cam") if "Corona" in cname else cname
            fl = getattr(node, "focal_length", None)
            fl_str = f" · Focal {float(fl):.1f} mm" if (fl is not None and isinstance(fl, (int, float))) else ""
            is_locked = self.is_camera_locked(node)
            lock_str = self.tr("cam_locked") if is_locked else ""
            self.cam_info_lbl.setText(f"{clean_cname}{fl_str}{lock_str}")
            self.update_camera_lock_button(is_locked)
        else:
            self.cam_info_lbl.setText(self.tr("cam_no_sel"))
            self.update_camera_lock_button(False)

    # -----------------------------------------------------------------
    # THUMBNAIL MANAGEMENT & CAPTURE (PROPOSTA VFB / VIEWPORT / ARQUIVO)
    # -----------------------------------------------------------------
    def select_scene_by_item(self, item):
        if hasattr(self, "scene_list") and item:
            self.scene_list.setCurrentItem(item)

    def show_thumbnail_menu(self, scn, global_pos):
        if not scn:
            return

        menu = QtWidgets.QMenu(self)
        menu.setObjectName("ThumbnailContextMenu")

        act_vp = menu.addAction(get_svg_icon("camera", normal_color="#E6E8EA", size=16), f"📷  {self.tr('thumb_menu_viewport', 'Capturar da Viewport')}")
        act_vfb = menu.addAction(get_svg_icon("aspect", normal_color="#E6E8EA", size=16), f"🖼️  {self.tr('thumb_menu_vfb', 'Capturar do Frame Buffer (VFB)')}")
        act_file = menu.addAction(get_svg_icon("folder", normal_color="#E6E8EA", size=16), f"📁  {self.tr('thumb_menu_file', 'Carregar de Arquivo Externo...')}")
        menu.addSeparator()
        act_del = menu.addAction(get_svg_icon("trash", normal_color="#fca5a5", size=16), f"🗑️  {self.tr('thumb_menu_remove', 'Remover / Limpar Thumbnail')}")

        if not scn.get("preview_path"):
            act_del.setEnabled(False)

        chosen = menu.exec_(global_pos)
        if chosen == act_vp:
            self.capture_thumbnail_from_viewport(scn)
        elif chosen == act_vfb:
            self.capture_thumbnail_from_vfb(scn)
        elif chosen == act_file:
            self.load_thumbnail_from_file(scn)
        elif chosen == act_del:
            self.remove_thumbnail(scn)

    def get_scene_thumbnail_dir(self):
        try:
            max_dir = str(rt.maxFilePath) if rt.maxFilePath else ""
            if max_dir and os.path.isdir(max_dir):
                d = os.path.join(max_dir, "_SceneFlow_Thumbs")
                os.makedirs(d, exist_ok=True)
                return d
        except Exception:
            pass
        local_app = os.environ.get("LOCALAPPDATA", os.path.expanduser("~"))
        d = os.path.join(local_app, "Autodesk", "3dsMax", "SceneFlow", "thumbnails")
        os.makedirs(d, exist_ok=True)
        return d

    def get_scene_thumbnail_path(self, scn):
        thumb_dir = self.get_scene_thumbnail_dir()
        safe_name = "".join(c for c in scn.get("name", "scene") if c.isalnum() or c in ("-", "_")).strip()
        if not safe_name:
            safe_name = "scene"
        s_id = scn.get("id")
        if not s_id:
            s_id = str(abs(hash(scn.get("name", ""))))[:8]
            scn["id"] = s_id
        filename = f"thumb_{safe_name}_{s_id}.jpg"
        return os.path.join(thumb_dir, filename)

    def update_scene_item_thumbnail(self, scn):
        if not hasattr(self, "scene_list"):
            return
        for i in range(self.scene_list.count()):
            item = self.scene_list.item(i)
            if item:
                w = self.scene_list.itemWidget(item)
                if w and hasattr(w, "scn") and w.scn == scn:
                    w.update_thumbnail()
                    break

    def capture_thumbnail_from_viewport(self, scn):
        import time, tempfile
        try:
            cam_name = scn.get("camera")
            if cam_name:
                cam_node = MaxSceneTools.get_node(name=cam_name)
                if cam_node:
                    try:
                        rt.viewport.setCamera(cam_node)
                    except Exception:
                        pass

            old_grid = rt.viewport.getGridVisibility(rt.viewport.activeViewport)
            old_helpers = rt.hideByCategory.helpers
            old_lights = rt.hideByCategory.lights
            old_cameras = rt.hideByCategory.cameras
            old_shapes = rt.hideByCategory.shapes

            try:
                rt.viewport.setGridVisibility(rt.viewport.activeViewport, False)
                rt.hideByCategory.helpers = True
                rt.hideByCategory.lights = True
                rt.hideByCategory.cameras = True
                rt.hideByCategory.shapes = True
                rt.completeRedraw()

                raw_bmp = rt.gw.getViewportDib()
                if not raw_bmp:
                    if self.statusBar():
                        self.statusBar().showMessage(self.tr("vp_capture_failed", "Falha ao capturar a viewport do 3ds Max."), 3500)
                    return

                temp_path = os.path.join(tempfile.gettempdir(), f"sf_vp_{os.getpid()}_{int(time.time())}.bmp")
                raw_bmp.filename = temp_path
                rt.save(raw_bmp)
                rt.close(raw_bmp)
            finally:
                rt.viewport.setGridVisibility(rt.viewport.activeViewport, old_grid)
                rt.hideByCategory.helpers = old_helpers
                rt.hideByCategory.lights = old_lights
                rt.hideByCategory.cameras = old_cameras
                rt.hideByCategory.shapes = old_shapes
                rt.completeRedraw()

            if os.path.exists(temp_path):
                qimg = QtGui.QImage(temp_path)
                if not qimg.isNull():
                    res = scn.get("resolution", {})
                    w_target = float(res.get("width", 1920))
                    h_target = float(res.get("height", 1080))
                    target_asp = w_target / h_target if h_target > 0 else (16.0 / 9.0)

                    cur_asp = float(qimg.width()) / float(qimg.height()) if qimg.height() > 0 else target_asp
                    if abs(cur_asp - target_asp) > 0.02:
                        if cur_asp > target_asp:
                            crop_h = qimg.height()
                            crop_w = int(round(crop_h * target_asp))
                            crop_x = int((qimg.width() - crop_w) / 2)
                            crop_y = 0
                        else:
                            crop_w = qimg.width()
                            crop_h = int(round(crop_w / target_asp))
                            crop_x = 0
                            crop_y = int((qimg.height() - crop_h) / 2)
                        qimg = qimg.copy(crop_x, crop_y, crop_w, crop_h)

                    scaled_img = qimg.scaled(320, 224, QtCore.Qt.KeepAspectRatioByExpanding, QtCore.Qt.SmoothTransformation)
                    cx = max(0, (scaled_img.width() - 320) // 2)
                    cy = max(0, (scaled_img.height() - 224) // 2)
                    final_thumb = scaled_img.copy(cx, cy, 320, 224)

                    out_path = self.get_scene_thumbnail_path(scn)
                    final_thumb.save(out_path, "JPG", 85)

                    try:
                        os.remove(temp_path)
                    except Exception:
                        pass

                    scn["preview_path"] = out_path
                    SceneManagerData.save(self.data)
                    self.update_scene_item_thumbnail(scn)
                    if self.statusBar():
                        self.statusBar().showMessage(f"✓ {self.tr('thumb_captured_vp', 'Thumbnail capturada da Viewport para')} '{scn.get('name')}'!", 3500)
        except Exception as e:
            print(f"[SceneFlow] Erro ao capturar thumbnail da viewport: {e}")
            if self.statusBar():
                self.statusBar().showMessage(f"Erro ao capturar da viewport: {e}", 4000)

    def capture_thumbnail_from_vfb(self, scn):
        import time, tempfile
        try:
            temp_path = os.path.join(tempfile.gettempdir(), f"sf_vfb_{os.getpid()}_{int(time.time())}.bmp")
            got_bmp = False

            vfb_bmp = rt.getLastRenderedImage()
            if vfb_bmp and vfb_bmp.width > 0 and vfb_bmp.height > 0:
                vfb_bmp.filename = temp_path
                rt.save(vfb_bmp)
                rt.close(vfb_bmp)
                got_bmp = True

            if not got_bmp:
                try:
                    if hasattr(rt, "CoronaRenderer") and hasattr(rt.CoronaRenderer, "CoronaFp"):
                        if hasattr(rt.CoronaRenderer.CoronaFp, "dumpVfb"):
                            temp_png = temp_path.replace(".bmp", ".png")
                            res = rt.CoronaRenderer.CoronaFp.dumpVfb(temp_png)
                            if res and os.path.exists(temp_png):
                                temp_path = temp_png
                                got_bmp = True
                except Exception:
                    pass

            if not got_bmp or not os.path.exists(temp_path):
                if self.statusBar():
                    self.statusBar().showMessage(self.tr("vfb_empty_warn", "Nenhum render encontrado no Frame Buffer (VFB). Renderize uma cena primeiro."), 4000)
                return

            qimg = QtGui.QImage(temp_path)
            if not qimg.isNull():
                scaled_img = qimg.scaled(320, 224, QtCore.Qt.KeepAspectRatioByExpanding, QtCore.Qt.SmoothTransformation)
                cx = max(0, (scaled_img.width() - 320) // 2)
                cy = max(0, (scaled_img.height() - 224) // 2)
                final_thumb = scaled_img.copy(cx, cy, 320, 224)

                out_path = self.get_scene_thumbnail_path(scn)
                final_thumb.save(out_path, "JPG", 85)

                try:
                    os.remove(temp_path)
                except Exception:
                    pass

                scn["preview_path"] = out_path
                SceneManagerData.save(self.data)
                self.update_scene_item_thumbnail(scn)
                if self.statusBar():
                    self.statusBar().showMessage(f"✓ {self.tr('thumb_captured_vfb', 'Thumbnail capturada do Frame Buffer para')} '{scn.get('name')}'!", 3500)
        except Exception as e:
            print(f"[SceneFlow] Erro ao capturar thumbnail do VFB: {e}")
            if self.statusBar():
                self.statusBar().showMessage(f"Erro ao capturar do Frame Buffer: {e}", 4000)

    def load_thumbnail_from_file(self, scn):
        try:
            start_dir = str(rt.maxFilePath) if rt.maxFilePath else os.path.expanduser("~")
            file_path, _ = QtWidgets.QFileDialog.getOpenFileName(
                self,
                self.tr("thumb_menu_file", "Carregar de Arquivo Externo..."),
                start_dir,
                "Imagens (*.jpg *.jpeg *.png *.bmp *.tga *.tif *.tiff);;Todos os Arquivos (*.*)"
            )
            if not file_path or not os.path.exists(file_path):
                return

            qimg = QtGui.QImage(file_path)
            if qimg.isNull():
                if self.statusBar():
                    self.statusBar().showMessage("Não foi possível carregar a imagem selecionada.", 3500)
                return

            scaled_img = qimg.scaled(320, 224, QtCore.Qt.KeepAspectRatioByExpanding, QtCore.Qt.SmoothTransformation)
            cx = max(0, (scaled_img.width() - 320) // 2)
            cy = max(0, (scaled_img.height() - 224) // 2)
            final_thumb = scaled_img.copy(cx, cy, 320, 224)

            out_path = self.get_scene_thumbnail_path(scn)
            final_thumb.save(out_path, "JPG", 85)

            scn["preview_path"] = out_path
            SceneManagerData.save(self.data)
            self.update_scene_item_thumbnail(scn)
            if self.statusBar():
                self.statusBar().showMessage(f"✓ {self.tr('thumb_loaded_file', 'Thumbnail carregada com sucesso para')} '{scn.get('name')}'!", 3500)
        except Exception as e:
            print(f"[SceneFlow] Erro ao carregar arquivo de thumbnail: {e}")

    def remove_thumbnail(self, scn):
        prev_path = scn.get("preview_path")
        scn["preview_path"] = None
        SceneManagerData.save(self.data)
        if prev_path and os.path.exists(prev_path):
            try:
                os.remove(prev_path)
            except Exception:
                pass
        self.update_scene_item_thumbnail(scn)
        if self.statusBar():
            self.statusBar().showMessage(f"✓ {self.tr('thumb_removed', 'Thumbnail removida de')} '{scn.get('name')}'", 3000)

    def update_scene_list_item_text(self):
        row = self.scene_list.currentRow()
        if row >= 0 and self.current_scene:
            item = self.scene_list.item(row)
            if item:
                item.setData(QtCore.Qt.UserRole, self.current_scene)
                w = self.scene_list.itemWidget(item)
                lbl_str = self.format_scene_label(self.current_scene)
                tip_str = self.format_scene_tooltip(self.current_scene)
                if w and isinstance(w, SceneItemWidget):
                    w.update_scene_data(self.current_scene, tooltip_text=tip_str, lang=self.current_lang)
                elif w and hasattr(w, "lbl_text"):
                    w.lbl_text.setText(lbl_str)
                    w.lbl_text.setToolTip(tip_str)
                item.setText("")
                item.setToolTip(tip_str)

    # -----------------------------------------------------------------
    # RESOLUÇÃO & CADEADINHO
    # -----------------------------------------------------------------
    def toggle_aspect_lock(self):
        self.aspect_locked = not self.aspect_locked
        self.btn_lock.setText("")
        is_dark = (self.current_theme == "dark")
        lock_col = "#ffffff" if self.aspect_locked else ("#71717a" if is_dark else "#94a3b8")
        self.btn_lock.setIcon(get_svg_icon("lock" if self.aspect_locked else "unlock", normal_color=lock_col, size=18))
        self.btn_lock.setProperty("locked", "true" if self.aspect_locked else "false")
        self.btn_lock.style().unpolish(self.btn_lock)
        self.btn_lock.style().polish(self.btn_lock)

        if self.aspect_locked:
            asp = self.spin_aspect.value()
            if asp > 0.001:
                self.current_aspect_ratio = asp
            else:
                w = self.spin_width.value()
                h = self.spin_height.value()
                self.current_aspect_ratio = float(w) / float(h if h > 0 else 1)
                self.spin_aspect.setValue(self.current_aspect_ratio)

    def on_aspect_changed(self, new_aspect):
        if self.is_updating_ui:
            return
        if new_aspect <= 0.001:
            return
        self.current_aspect_ratio = float(new_aspect)
        if self.aspect_locked:
            w = self.spin_width.value()
            new_h = int(round(float(w) / self.current_aspect_ratio))
            new_h = max(100, min(32000, new_h))
            self.is_updating_ui = True
            self.spin_height.setValue(new_h)
            self.is_updating_ui = False
            self.save_resolution()

    def on_width_changed(self, new_width):
        if self.is_updating_ui:
            return
        if self.aspect_locked and self.current_aspect_ratio > 0:
            self.is_updating_ui = True
            new_height = int(round(float(new_width) / self.current_aspect_ratio))
            new_height = max(100, min(32000, new_height))
            self.spin_height.setValue(new_height)
            self.is_updating_ui = False
        else:
            h = self.spin_height.value()
            if h > 0:
                self.current_aspect_ratio = float(new_width) / float(h)
                self.is_updating_ui = True
                self.spin_aspect.setValue(self.current_aspect_ratio)
                self.is_updating_ui = False

        self.save_resolution()

    def on_height_changed(self, new_height):
        if self.is_updating_ui:
            return
        if self.aspect_locked and self.current_aspect_ratio > 0:
            self.is_updating_ui = True
            new_width = int(round(float(new_height) * self.current_aspect_ratio))
            new_width = max(100, min(32000, new_width))
            self.spin_width.setValue(new_width)
            self.is_updating_ui = False
        else:
            w = self.spin_width.value()
            if new_height > 0:
                self.current_aspect_ratio = float(w) / float(new_height)
                self.is_updating_ui = True
                self.spin_aspect.setValue(self.current_aspect_ratio)
                self.is_updating_ui = False

        self.save_resolution()

    def apply_resolution_preset(self, width, height, aspect=None):
        self.is_updating_ui = True
        self.spin_width.setValue(width)
        self.spin_height.setValue(height)
        if aspect is not None:
            self.current_aspect_ratio = float(aspect)
        else:
            self.current_aspect_ratio = float(width) / float(height if height > 0 else 1)
        self.spin_aspect.setValue(self.current_aspect_ratio)
        self.is_updating_ui = False
        if not self.aspect_locked:
            self.toggle_aspect_lock()
        else:
            self.current_aspect_ratio = float(aspect) if aspect is not None else (float(width) / float(height if height > 0 else 1))
        self.save_resolution()
        if hasattr(self, "statusBar") and self.statusBar():
            self.statusBar().showMessage(f"✓ Resolução aplicada: {width}x{height} (Aspecto: {self.current_aspect_ratio:.3f})", 3000)

    def save_resolution(self):
        w = self.spin_width.value()
        h = self.spin_height.value()
        try:
            rt.renderWidth = int(w)
            rt.renderHeight = int(h)
            rt.renderPixelAspect = 1.0
            rt.completeRedraw()
        except Exception as e:
            logger.warning(f"Erro ao definir resolução no 3ds Max: {e}")

        if self.current_scene:
            self.current_scene["resolution"] = {"width": w, "height": h}
            SceneManagerData.save(self.data)
            self.update_scene_list_item_text()

    # -----------------------------------------------------------------
    # SOL MÉTODOS
    # -----------------------------------------------------------------
    def refresh_suns(self):
        current = self.sun_combo.currentText()
        self.sun_combo.blockSignals(True)
        self.sun_combo.clear()
        self.sun_combo.addItem("[Nenhum]")
        for s in MaxSceneTools.get_suns():
            self.sun_combo.addItem(s["name"])

        idx = self.sun_combo.findText(current)
        if idx >= 0:
            self.sun_combo.setCurrentIndex(idx)
        self.sun_combo.blockSignals(False)

    def on_sun_changed(self):
        if self.is_updating_ui or not self.current_scene:
            return
        sun_cfg = {
            "enabled": self.chk_sun_enabled.isChecked(),
            "active_sun": self.sun_combo.currentText(),
            "isolate": True
        }
        self.current_scene["sun"] = sun_cfg
        SceneManagerData.save(self.data)
        self.update_scene_list_item_text()

        # Atualiza sol em tempo real no 3ds Max
        active_sun = sun_cfg["active_sun"]
        sun_enabled = sun_cfg["enabled"]
        isolate_sun = True

        all_suns = MaxSceneTools.get_suns()
        for s in all_suns:
            node = MaxSceneTools.get_node(name=s["name"], handle=s.get("handle"))
            if not node:
                continue
            if s["name"] == active_sun:
                MaxSceneTools.set_sun_state(node, sun_enabled)
            elif isolate_sun:
                MaxSceneTools.set_sun_state(node, False)
        rt.redrawViews()

    # -----------------------------------------------------------------
    # ENVIRONMENT MÉTODOS
    # -----------------------------------------------------------------
    def on_env_source_toggled(self):
        """Alterna a exibição e a fonte ativa entre 3ds Max Environment e Corona F10 Environment."""
        if self.is_updating_ui:
            return

        is_corona = self.rb_env_corona.isChecked()
        self.panel_env_max.setVisible(not is_corona)
        self.panel_env_corona.setVisible(is_corona)

        cur_rnd = getattr(rt.renderers, "current", None)
        if cur_rnd and hasattr(cur_rnd, "bg_source"):
            try:
                cur_rnd.bg_source = 1 if is_corona else 0
            except Exception as e:
                logger.warning(f"Erro ao alternar bg_source: {e}")

        if self.current_scene:
            env_cfg = self.current_scene.setdefault("environment", {})
            env_cfg["source"] = "corona" if is_corona else "max"
            SceneManagerData.save(self.data)

        if is_corona:
            self.refresh_corona_env_ui()
        else:
            m_name = str(rt.environmentMap.name) if rt.environmentMap else "[Padrão do Max]"
            self.lbl_env_map.setText(m_name)
            self.refresh_env_channels()

        try:
            rt.completeRedraw()
        except Exception:
            pass

        mode_name = "Corona (F10)" if is_corona else "3ds Max (8)"
        if hasattr(self, "statusBar") and self.statusBar():
            self.statusBar().showMessage(f"✓ Origem do Environment alterada para: {mode_name}", 3000)

    def refresh_env_channels(self, env_map=None, target_channel=None):
        """Atualiza a lista de canais do Environment no combobox do 3ds Max (ex: CoronaSelect)."""
        if env_map is None:
            env_map = rt.environmentMap

        self.combo_env_channel.blockSignals(True)
        self.combo_env_channel.clear()

        has_channels = False
        if env_map and hasattr(env_map, "mapCount") and hasattr(env_map, "texmaps"):
            try:
                cnt = int(env_map.mapCount)
                if cnt > 0:
                    has_channels = True
                    for i in range(1, cnt + 1):
                        sub = env_map.texmaps[i - 1]
                        sub_name = str(sub.name) if sub else f"[Vazio {i-1}]"
                        self.combo_env_channel.addItem(f"Canal {i-1}: {sub_name}", i - 1)

                    self.combo_env_channel.setEnabled(True)
                    self.lbl_env_channel.setEnabled(True)

                    cur_ch = target_channel
                    if cur_ch is None and hasattr(env_map, "selected"):
                        cur_ch = int(env_map.selected)
                    if cur_ch is not None and 0 <= cur_ch < cnt:
                        self.combo_env_channel.setCurrentIndex(cur_ch)
            except Exception as e:
                logger.warning(f"Erro ao ler canais do mapa: {e}")

        if not has_channels:
            self.combo_env_channel.addItem("[Canal Único]", 0)
            self.combo_env_channel.setEnabled(False)
            self.lbl_env_channel.setEnabled(False)

        self.combo_env_channel.blockSignals(False)

    def on_env_channel_changed(self, idx):
        """Disparado quando o usuário escolhe um canal diferente no combo do 3ds Max."""
        if self.is_updating_ui:
            return
        ch = self.combo_env_channel.currentData()
        if ch is None:
            ch = idx
        if ch < 0:
            return

        if rt.environmentMap and hasattr(rt.environmentMap, "selected"):
            try:
                rt.environmentMap.selected = int(ch)
            except Exception as e:
                logger.warning(f"Erro ao selecionar canal no environmentMap: {e}")

        if self.current_scene:
            env_cfg = self.current_scene.setdefault("environment", {})
            env_cfg["channel"] = int(ch)
            SceneManagerData.save(self.data)

        try:
            rt.completeRedraw()
        except Exception:
            pass

        ch_name = self.combo_env_channel.currentText()
        if hasattr(self, "statusBar") and self.statusBar():
            self.statusBar().showMessage(f"✓ Environment: {ch_name} ativado!", 3000)

    def refresh_corona_env_ui(self, corona_data=None):
        """Atualiza os controles do painel Corona F10 (checkboxes, labels e dropdowns de canal)."""
        cur_rnd = getattr(rt.renderers, "current", None)
        is_corona = (cur_rnd is not None and "Corona" in str(rt.classOf(cur_rnd)))

        # Se corona_data não foi fornecido, tenta extrair da cena atual ou capturar da cena ao vivo
        if corona_data is None:
            if self.current_scene and "environment" in self.current_scene:
                corona_data = self.current_scene["environment"].get("corona", {})
            elif is_corona:
                env_cap = MaxSceneTools.capture_environment()
                corona_data = env_cap.get("corona", {})
            else:
                corona_data = {}

        for slot_id, widgets in self.corona_env_widgets.items():
            slot_info = corona_data.get(slot_id, {})
            chk = widgets["chk"]
            lbl = widgets["lbl"]
            combo = widgets["combo"]

            # 1. Checkbox
            chk.blockSignals(True)
            if slot_id == "main":
                en = slot_info.get("enabled", True)
                if not slot_info and is_corona and hasattr(cur_rnd, "bg_texmapUseMain"):
                    en = bool(cur_rnd.bg_texmapUseMain)
                chk.setChecked(bool(en))
            else:
                ov = slot_info.get("override", False)
                if not slot_info and is_corona and hasattr(cur_rnd, widgets["prop_chk"]):
                    ov = bool(getattr(cur_rnd, widgets["prop_chk"], False))
                chk.setChecked(bool(ov))
            chk.blockSignals(False)

            # 2. Label do Mapa
            m_name = slot_info.get("map_name", "")
            if not m_name and is_corona and hasattr(cur_rnd, widgets["prop_map"]):
                m = getattr(cur_rnd, widgets["prop_map"], None)
                if m:
                    m_name = str(getattr(m, "name", ""))
            lbl.setText(m_name if m_name else "[Nenhum]")
            lbl.setToolTip(f"Mapa ativo: {m_name}" if m_name else "Nenhum mapa atribuído neste slot")

            # 3. Canais do Dropdown
            combo.blockSignals(True)
            combo.clear()

            channels = slot_info.get("channels", [])
            target_ch = slot_info.get("channel", 0)

            # Se canais não vieram no dict, lê direto do texmap no Max
            if not channels and is_corona and hasattr(cur_rnd, widgets["prop_map"]):
                m = getattr(cur_rnd, widgets["prop_map"], None)
                if m and hasattr(m, "mapCount") and hasattr(m, "texmaps"):
                    cnt = int(m.mapCount)
                    channels = []
                    for i in range(1, cnt + 1):
                        sub = m.texmaps[i - 1]
                        sub_n = str(sub.name) if sub else f"Canal {i-1}"
                        channels.append(sub_n)
                    if hasattr(m, "selected"):
                        target_ch = int(m.selected)

            if channels and len(channels) > 0:
                for idx, cname in enumerate(channels):
                    combo.addItem(f"Ch {idx}: {cname}", idx)
                combo.setEnabled(True)
                if 0 <= target_ch < len(channels):
                    combo.setCurrentIndex(target_ch)
            else:
                combo.addItem("[Canal Único]", 0)
                combo.setEnabled(False)

            combo.blockSignals(False)

    def on_corona_slot_toggled(self, slot_id):
        """Disparado quando o checkbox de um dos 4 slots do Corona é alterado."""
        if self.is_updating_ui:
            return
        chk_val = self.corona_env_widgets[slot_id]["chk"].isChecked()
        cur_rnd = getattr(rt.renderers, "current", None)
        if cur_rnd and hasattr(cur_rnd, self.corona_env_widgets[slot_id]["prop_chk"]):
            try:
                setattr(cur_rnd, self.corona_env_widgets[slot_id]["prop_chk"], chk_val)
            except Exception as e:
                logger.warning(f"Erro ao setar {self.corona_env_widgets[slot_id]['prop_chk']}: {e}")

        if self.current_scene:
            env_cfg = self.current_scene.setdefault("environment", {})
            corona_cfg = env_cfg.setdefault("corona", {})
            s_dict = corona_cfg.setdefault(slot_id, {})
            if slot_id == "main":
                s_dict["enabled"] = chk_val
            else:
                s_dict["override"] = chk_val
            SceneManagerData.save(self.data)

        try:
            rt.completeRedraw()
        except Exception:
            pass

    def on_corona_channel_changed(self, slot_id, idx):
        """Disparado quando o usuário seleciona um canal em um dos slots do Corona."""
        if self.is_updating_ui:
            return
        combo = self.corona_env_widgets[slot_id]["combo"]
        ch = combo.currentData()
        if ch is None:
            ch = idx
        if ch < 0:
            return

        cur_rnd = getattr(rt.renderers, "current", None)
        prop_map = self.corona_env_widgets[slot_id]["prop_map"]
        if cur_rnd and hasattr(cur_rnd, prop_map):
            m = getattr(cur_rnd, prop_map, None)
            if m and hasattr(m, "selected"):
                try:
                    m.selected = int(ch)
                except Exception as e:
                    logger.warning(f"Erro ao setar canal no {prop_map}: {e}")

        if self.current_scene:
            env_cfg = self.current_scene.setdefault("environment", {})
            corona_cfg = env_cfg.setdefault("corona", {})
            s_dict = corona_cfg.setdefault(slot_id, {})
            s_dict["channel"] = int(ch)
            SceneManagerData.save(self.data)

        try:
            rt.completeRedraw()
        except Exception:
            pass

        title = self.corona_env_widgets[slot_id]["title"]
        ch_name = combo.currentText()
        if hasattr(self, "statusBar") and self.statusBar():
            self.statusBar().showMessage(f"✓ {title}: {ch_name} ativado!", 3000)

    def sync_all_corona_channels(self):
        """Sincroniza o canal ativo do Environment (GI) para todos os outros slots CoronaSelect."""
        main_combo = self.corona_env_widgets["main"]["combo"]
        target_ch = main_combo.currentData()
        if target_ch is None or target_ch < 0:
            target_ch = main_combo.currentIndex()
        if target_ch < 0:
            target_ch = 0

        cur_rnd = getattr(rt.renderers, "current", None)
        updated_count = 0

        self.is_updating_ui = True
        for slot_id, widgets in self.corona_env_widgets.items():
            prop_map = widgets["prop_map"]
            combo = widgets["combo"]

            m = getattr(cur_rnd, prop_map, None) if cur_rnd else None
            if m and hasattr(m, "mapCount") and hasattr(m, "selected"):
                cnt = int(m.mapCount)
                if 0 <= target_ch < cnt:
                    try:
                        m.selected = int(target_ch)
                    except Exception:
                        pass
                    idx_to_set = combo.findData(target_ch)
                    if idx_to_set >= 0:
                        combo.setCurrentIndex(idx_to_set)

                    if self.current_scene:
                        env_cfg = self.current_scene.setdefault("environment", {})
                        corona_cfg = env_cfg.setdefault("corona", {})
                        corona_cfg.setdefault(slot_id, {})["channel"] = int(target_ch)
                    updated_count += 1
        self.is_updating_ui = False

        if self.current_scene:
            SceneManagerData.save(self.data)

        try:
            rt.completeRedraw()
        except Exception:
            pass

        ch_text = main_combo.currentText()
        if hasattr(self, "statusBar") and self.statusBar():
            self.statusBar().showMessage(f"✓ Sincronização: {updated_count} slots Corona atualizados para {ch_text}!", 4000)

    def pick_environment_from_sme(self, slot="max"):
        """Pipeta: Captura o mapa ou canal selecionado no Slate Material Editor para o slot desejado ('max', 'main', 'direct', 'reflect', 'refract')."""
        slot_titles = {
            "max": "3ds Max Environment",
            "main": "Corona Environment (GI)",
            "direct": "Corona Direct Visibility",
            "reflect": "Corona Reflections",
            "refract": "Corona Refractions",
        }
        target_title = slot_titles.get(slot, "Environment")

        # 1. Verifica se o Slate Material Editor está aberto
        if not rt.sme.IsOpen():
            try:
                rt.sme.Open()
            except Exception:
                pass
            if hasattr(self, "statusBar") and self.statusBar():
                self.statusBar().showMessage(f"Slate Material Editor aberto. Selecione o nó para {target_title} e clique na pipeta.", 4500)
            StyledMessageDialog.information(
                self,
                f"Pipeta - {target_title}",
                f"O Slate Material Editor foi aberto.\n\n"
                f"1. Clique com o botão esquerdo no nó do material, mapa ou canal desejado no Slate.\n"
                f"2. Clique novamente no botão da Pipeta para aplicar em '{target_title}'!"
            )
            return

        active_v_idx = rt.sme.activeView
        if active_v_idx <= 0:
            QtWidgets.QMessageBox.warning(self, "Pipeta SME", "Nenhuma visualização (View) ativa encontrada no Slate Material Editor.")
            return

        view = rt.sme.GetView(active_v_idx)
        sel_nodes = view.GetSelectedNodes()
        if not sel_nodes or len(sel_nodes) == 0:
            if hasattr(self, "statusBar") and self.statusBar():
                self.statusBar().showMessage("⚠ Nenhum nó selecionado no Slate Material Editor!", 4000)
            QtWidgets.QMessageBox.information(
                self,
                f"Pipeta - {target_title}",
                f"Nenhum nó está selecionado no Slate Material Editor.\n\n"
                f"Selecione o mapa, material ou canal que deseja usar para '{target_title}' e clique na Pipeta novamente."
            )
            return

        node = sel_nodes[0]
        ref = node.reference
        if not ref:
            QtWidgets.QMessageBox.warning(self, "Pipeta SME", "O nó selecionado no Slate não possui uma referência válida de material ou mapa.")
            return

        ref_name = str(getattr(ref, "name", node.name))
        cur_rnd = getattr(rt.renderers, "current", None)

        # Determina o mapa atualmente atribuído a este slot
        cur_map = None
        if slot == "max":
            cur_map = rt.environmentMap
        elif cur_rnd:
            prop_map = self.corona_env_widgets.get(slot, {}).get("prop_map")
            if prop_map and hasattr(cur_rnd, prop_map):
                cur_map = getattr(cur_rnd, prop_map, None)

        # CENÁRIO 1: O mapa atual é um CoronaSelect (ou multi-canal) e o nó selecionado é um dos canais ou dependente de um canal
        matched_channel = None
        if cur_map and hasattr(cur_map, "mapCount") and hasattr(cur_map, "texmaps"):
            cnt = int(cur_map.mapCount)
            for i in range(1, cnt + 1):
                sub = cur_map.texmaps[i - 1]
                if sub and (sub == ref or str(getattr(sub, "name", "")) == ref_name):
                    matched_channel = i - 1
                    break

            if matched_channel is None:
                # Tenta localizar por dependência de nós
                try:
                    deps = rt.refs.dependents(ref)
                    if deps:
                        for i in range(1, cnt + 1):
                            sub = cur_map.texmaps[i - 1]
                            if sub and sub in deps:
                                matched_channel = i - 1
                                break
                except Exception:
                    pass

        if matched_channel is not None:
            # Ativa o canal correspondente
            if hasattr(cur_map, "selected"):
                cur_map.selected = matched_channel

            if slot == "max":
                self.refresh_env_channels(cur_map, target_channel=matched_channel)
                self.combo_env_channel.setCurrentIndex(matched_channel)
                self.on_env_channel_changed(matched_channel)
            else:
                self.refresh_corona_env_ui()
                combo = self.corona_env_widgets[slot]["combo"]
                idx_to_set = combo.findData(matched_channel)
                if idx_to_set >= 0:
                    combo.setCurrentIndex(idx_to_set)
                self.on_corona_channel_changed(slot, matched_channel)

            try:
                rt.completeRedraw()
            except Exception:
                pass

            if hasattr(self, "statusBar") and self.statusBar():
                self.statusBar().showMessage(f"✓ Pipeta: Canal {matched_channel} ('{ref_name}') ativado para {target_title}!", 4000)
            return

        # CENÁRIO 2: O nó selecionado é um novo mapa para o slot
        if slot == "max":
            rt.environmentMap = ref
            rt.useEnvironmentMap = True
            self.lbl_env_map.setText(ref_name)
            self.chk_env_enabled.setChecked(True)
            self.refresh_env_channels(ref)
            if self.current_scene:
                env_info = MaxSceneTools.capture_environment()
                self.current_scene["environment"] = env_info
                SceneManagerData.save(self.data)
        elif cur_rnd:
            prop_map = self.corona_env_widgets[slot]["prop_map"]
            prop_chk = self.corona_env_widgets[slot]["prop_chk"]
            if hasattr(cur_rnd, prop_map):
                setattr(cur_rnd, prop_map, ref)
            if hasattr(cur_rnd, prop_chk):
                setattr(cur_rnd, prop_chk, True)

            # Atualiza dados da cena
            if self.current_scene:
                env_info = MaxSceneTools.capture_environment()
                self.current_scene["environment"] = env_info
                SceneManagerData.save(self.data)

            self.refresh_corona_env_ui()

        try:
            rt.completeRedraw()
        except Exception:
            pass

        if hasattr(self, "statusBar") and self.statusBar():
            self.statusBar().showMessage(f"✓ Pipeta: Novo mapa '{ref_name}' capturado para {target_title}!", 4000)

    def grab_current_environment(self):
        env_info = MaxSceneTools.capture_environment()
        is_corona = (env_info.get("source") == "corona")

        self.is_updating_ui = True
        if is_corona:
            self.rb_env_corona.setChecked(True)
            self.panel_env_corona.setVisible(True)
            self.panel_env_max.setVisible(False)
        else:
            self.rb_env_max.setChecked(True)
            self.panel_env_corona.setVisible(False)
            self.panel_env_max.setVisible(True)

        # Atualiza controles Max
        self.chk_env_enabled.setChecked(env_info.get("use_env", True))
        self.lbl_env_map.setText(env_info["map_name"] if env_info["map_name"] else "[Padrão do Max]")
        self.spin_env_rot.setValue(env_info.get("rotation", 0.0))
        self.refresh_env_channels(target_channel=env_info.get("channel", 0))

        # Atualiza controles Corona
        self.refresh_corona_env_ui(env_info.get("corona", {}))
        self.is_updating_ui = False

        if self.current_scene:
            self.current_scene["environment"] = env_info
            SceneManagerData.save(self.data)

        if hasattr(self, "statusBar") and self.statusBar():
            src_lbl = "Corona F10" if is_corona else "3ds Max"
            self.statusBar().showMessage(f"✓ Configurações de Environment ({src_lbl}) capturadas com sucesso!", 3000)

    def on_env_changed(self):
        if self.is_updating_ui or not self.current_scene:
            return
        env_cfg = self.current_scene.setdefault("environment", {})
        env_cfg["use_env"] = self.chk_env_enabled.isChecked()
        env_cfg["rotation"] = self.spin_env_rot.value()
        SceneManagerData.save(self.data)

        # Atualiza environment em tempo real no 3ds Max
        rt.useEnvironmentMap = bool(env_cfg["use_env"])
        if rt.environmentMap:
            rot_deg = float(env_cfg["rotation"])
            try:
                coords = rt.environmentMap.coords
                if hasattr(coords, "U_Offset"):
                    coords.U_Offset = float((rot_deg % 360.0) / 360.0)
                elif hasattr(coords, "angle"):
                    coords.angle = rot_deg
            except Exception:
                pass
            rt.redrawViews()

    # -----------------------------------------------------------------
    # LAYERS MÉTODOS
    # -----------------------------------------------------------------
    def refresh_layers_ui(self, scene_layers_dict):
        self.layers_tree.blockSignals(True)
        self.layers_tree.clear()

        all_layers = MaxSceneTools.get_layers()
        layers_by_name = {lyr["name"]: lyr for lyr in all_layers}

        # Agrupa filhos por camada pai
        children_map = collections.defaultdict(list)
        root_layers = []

        for lyr in all_layers:
            name = lyr["name"]
            parent = lyr.get("parent")
            # Se parent não existir ou for o próprio nome, é root
            if not parent or parent not in layers_by_name or parent == name:
                root_layers.append(lyr)
            else:
                children_map[parent].append(lyr)

        # Ordena alfabeticamente
        root_layers.sort(key=lambda x: x["name"].lower())
        for p in children_map:
            children_map[p].sort(key=lambda x: x["name"].lower())

        def add_tree_item(lyr_info, parent_widget_or_item):
            name = lyr_info["name"]
            is_on = scene_layers_dict.get(name, lyr_info["on"])
            has_kids = bool(children_map.get(name))

            item = QtWidgets.QTreeWidgetItem(parent_widget_or_item)
            item.setData(0, QtCore.Qt.UserRole, name)
            
            icon_str = "📁 " if has_kids else "📄 "
            item.setText(0, f"{icon_str}{name}")
            item.setCheckState(0, QtCore.Qt.Checked if is_on else QtCore.Qt.Unchecked)

            if has_kids:
                font = item.font(0)
                font.setBold(True)
                item.setFont(0, font)

            for child_lyr in children_map.get(name, []):
                add_tree_item(child_lyr, item)

            return item

        for root_lyr in root_layers:
            add_tree_item(root_lyr, self.layers_tree)

        # Por padrão, deixa todas as camadas recolhidas (conforme solicitado!)
        self.layers_tree.collapseAll()

        self.layers_tree.blockSignals(False)

    def on_layer_tree_item_changed(self, item, column):
        if self.is_updating_ui or not self.current_scene:
            return
        layer_name = item.data(0, QtCore.Qt.UserRole)
        if not layer_name:
            layer_name = item.text(0).replace("📁 ", "").replace("📄 ", "").strip()

        is_on = (item.checkState(0) == QtCore.Qt.Checked)
        self.current_scene.setdefault("layers", {})[layer_name] = is_on

        # Se for camada pai com filhos, cascateia a seleção para as sub-camadas
        if item.childCount() > 0:
            self.is_updating_ui = True
            def cascade(parent_item, state):
                for i in range(parent_item.childCount()):
                    child = parent_item.child(i)
                    child.setCheckState(0, QtCore.Qt.Checked if state else QtCore.Qt.Unchecked)
                    c_name = child.data(0, QtCore.Qt.UserRole) or child.text(0).replace("📁 ", "").replace("📄 ", "").strip()
                    self.current_scene.setdefault("layers", {})[c_name] = state
                    clayer = rt.layerManager.getLayerFromName(c_name)
                    if clayer:
                        clayer.on = bool(state)
                    cascade(child, state)
            cascade(item, is_on)
            self.is_updating_ui = False

        SceneManagerData.save(self.data)

        # Atualização interativa imediata no 3ds Max
        layer = rt.layerManager.getLayerFromName(layer_name)
        if layer:
            layer.on = bool(is_on)
            rt.redrawViews()

    def expand_all_layers(self):
        self.layers_tree.expandAll()

    def collapse_all_layers(self):
        self.layers_tree.collapseAll()

    def set_all_layers_state(self, state):
        self.layers_tree.blockSignals(True)
        layers_cfg = self.current_scene.setdefault("layers", {})

        def set_item_rec(item):
            item.setCheckState(0, QtCore.Qt.Checked if state else QtCore.Qt.Unchecked)
            lname = item.data(0, QtCore.Qt.UserRole) or item.text(0).replace("📁 ", "").replace("📄 ", "").strip()
            if lname:
                layers_cfg[lname] = state
                layer = rt.layerManager.getLayerFromName(lname)
                if layer:
                    layer.on = bool(state)
            for i in range(item.childCount()):
                set_item_rec(item.child(i))

        for i in range(self.layers_tree.topLevelItemCount()):
            set_item_rec(self.layers_tree.topLevelItem(i))

        self.layers_tree.blockSignals(False)
        SceneManagerData.save(self.data)
        rt.redrawViews()

    def grab_scene_layers(self):
        all_layers = MaxSceneTools.get_layers()
        layers_dict = {l["name"]: l["on"] for l in all_layers}
        if self.current_scene:
            self.current_scene["layers"] = layers_dict
            self.refresh_layers_ui(layers_dict)
            SceneManagerData.save(self.data)

    # -----------------------------------------------------------------
    # OBJETOS (OVERRIDES) MÉTODOS
    # -----------------------------------------------------------------
    def refresh_objects_table(self, overrides=None):
        self.obj_table.blockSignals(True)
        try:
            self.obj_table.setRowCount(0)

            sync_tracked_objects(self.data)
            tracked = self.data.get("tracked_objects", {})
            scene_states = self.current_scene.setdefault("object_states", {}) if self.current_scene else {}
            is_dark = (self.current_theme == "dark")

            for row_idx, (name, tracked_info) in enumerate(sorted(tracked.items())):
                self.obj_table.insertRow(row_idx)

                state = scene_states.setdefault(name, {
                    "visible": True,
                    "hidden": False,
                    "primary_visibility": True,
                    "renderable": True,
                    "use_transform": False,
                    "transform": None
                })

                if "visible" not in state:
                    state["visible"] = not bool(state.get("hidden", False))
                state["hidden"] = not bool(state["visible"])

                # Col 0: #
                num_item = QtWidgets.QTableWidgetItem(str(row_idx + 1))
                num_item.setFlags(QtCore.Qt.ItemIsEnabled | QtCore.Qt.ItemIsSelectable)
                num_item.setTextAlignment(QtCore.Qt.AlignCenter)
                num_item.setForeground(QtGui.QBrush(QtGui.QColor("#8B9399" if is_dark else "#64748B")))
                self.obj_table.setItem(row_idx, 0, num_item)

                # Col 1: Objeto
                name_item = QtWidgets.QTableWidgetItem(name)
                name_item.setFlags(QtCore.Qt.ItemIsEnabled | QtCore.Qt.ItemIsSelectable)
                self.obj_table.setItem(row_idx, 1, name_item)

                # Col 2: Visível
                is_vis = bool(state.get("visible", True))
                vis_item = QtWidgets.QTableWidgetItem()
                vis_item.setFlags(QtCore.Qt.ItemIsEnabled | QtCore.Qt.ItemIsSelectable)
                vis_item.setData(QtCore.Qt.UserRole + 1, get_state_pixmap("eye", is_vis, is_dark=is_dark))
                vis_item.setData(QtCore.Qt.UserRole + 2, is_vis)
                vis_item.setToolTip(self.tr("tip_obj_vis_on") if is_vis else self.tr("tip_obj_vis_off"))
                self.obj_table.setItem(row_idx, 2, vis_item)

                # Col 3: Cam
                is_cam = bool(state.get("primary_visibility", True))
                cam_item = QtWidgets.QTableWidgetItem()
                cam_item.setFlags(QtCore.Qt.ItemIsEnabled | QtCore.Qt.ItemIsSelectable)
                cam_item.setData(QtCore.Qt.UserRole + 1, get_state_pixmap("camera", is_cam, is_dark=is_dark))
                cam_item.setData(QtCore.Qt.UserRole + 2, is_cam)
                cam_item.setToolTip(self.tr("tip_obj_cam_on") if is_cam else self.tr("tip_obj_cam_off"))
                self.obj_table.setItem(row_idx, 3, cam_item)

                # Col 4: Render
                is_ren = bool(state.get("renderable", True))
                ren_item = QtWidgets.QTableWidgetItem()
                ren_item.setFlags(QtCore.Qt.ItemIsEnabled | QtCore.Qt.ItemIsSelectable)
                ren_item.setData(QtCore.Qt.UserRole + 1, get_state_pixmap("teapot", is_ren, is_dark=is_dark))
                ren_item.setData(QtCore.Qt.UserRole + 2, is_ren)
                ren_item.setToolTip(self.tr("tip_obj_ren_on") if is_ren else self.tr("tip_obj_ren_off"))
                self.obj_table.setItem(row_idx, 4, ren_item)

                # Col 5: Transform Status com botões rápidos por linha
                has_tf = state.get("use_transform", False)
                cell_widget = QtWidgets.QWidget()
                cell_widget.setAttribute(QtCore.Qt.WA_StyledBackground, False)
                cell_layout = QtWidgets.QHBoxLayout(cell_widget)
                cell_layout.setContentsMargins(4, 2, 4, 2)
                cell_layout.setSpacing(4)
                cell_layout.setAlignment(QtCore.Qt.AlignCenter)

                badge_text = self.tr("badge_tf_saved") if has_tf else self.tr("badge_tf_default")
                lbl_badge = QtWidgets.QLabel(badge_text)
                badge_col = "#3FB8AF" if has_tf else ("#8B9399" if is_dark else "#64748B")
                lbl_badge.setStyleSheet(f"color: {badge_col}; font-size: 11px; font-weight: {'600' if has_tf else '500'}; background: transparent;")
                lbl_badge.setFixedWidth(44)
                lbl_badge.setToolTip(self.tr("tip_obj_tf_saved") if has_tf else self.tr("tip_obj_tf_default"))

                btn_row_save = QtWidgets.QPushButton()
                btn_row_save.setObjectName("RowActionBtn")
                btn_row_save.setFixedSize(22, 22)
                btn_row_save.setCursor(QtCore.Qt.PointingHandCursor)
                btn_row_save.setIcon(get_svg_icon("pin", normal_color="#8B9399", active_color="#3FB8AF", size=14))
                btn_row_save.setIconSize(QtCore.QSize(12, 12))
                btn_row_save.setToolTip(f"{self.tr('tip_save_transform')} ({name})")
                btn_row_save.clicked.connect(lambda _, n=name: self.save_single_object_transform(n))

                btn_row_reset = QtWidgets.QPushButton()
                btn_row_reset.setObjectName("RowActionBtn")
                btn_row_reset.setFixedSize(22, 22)
                btn_row_reset.setCursor(QtCore.Qt.PointingHandCursor)
                btn_row_reset.setIcon(get_svg_icon("reset", normal_color="#8B9399", active_color="#3FB8AF", size=14))
                btn_row_reset.setIconSize(QtCore.QSize(12, 12))
                btn_row_reset.setToolTip(f"{self.tr('tip_reset_transform')} ({name})")
                btn_row_reset.clicked.connect(lambda _, n=name: self.reset_single_object_transform(n))

                cell_layout.addWidget(lbl_badge)
                cell_layout.addWidget(btn_row_save)
                cell_layout.addWidget(btn_row_reset)
                self.obj_table.setCellWidget(row_idx, 5, cell_widget)
        finally:
            self.obj_table.blockSignals(False)

    def on_object_cell_clicked(self, row, col):
        if not self.current_scene:
            return
        name_item = self.obj_table.item(row, 1)
        if not name_item:
            return
        obj_name = name_item.text()
        scene_states = self.current_scene.setdefault("object_states", {})
        state = scene_states.setdefault(obj_name, {})
        
        tracked_info = self.data.get("tracked_objects", {}).get(obj_name, {})
        handle = tracked_info.get("handle")
        node = None
        try:
            node = MaxSceneTools.get_node(name=obj_name, handle=handle)
        except Exception:
            pass

        is_dark = (self.current_theme == "dark")

        if col == 2:
            # Coluna 2: Alternar Visível / Oculto
            cur_vis = state.get("visible", not state.get("hidden", False))
            new_vis = not cur_vis
            state["visible"] = new_vis
            state["hidden"] = not new_vis

            if node and rt.isValidNode(node):
                try:
                    set_node_hidden_recursive(node, not new_vis)
                    rt.redrawViews()
                except Exception as e:
                    print(f"[SceneFlow] Erro ao alterar isHidden: {e}")

            it = self.obj_table.item(row, 2)
            if it:
                it.setData(QtCore.Qt.UserRole + 1, get_state_pixmap("eye", new_vis, is_dark=is_dark))
                it.setData(QtCore.Qt.UserRole + 2, new_vis)
                it.setToolTip(self.tr("tip_obj_vis_on") if new_vis else self.tr("tip_obj_vis_off"))

            SceneManagerData.save(self.data)
            self.obj_table.viewport().update()

        elif col == 3:
            # Coluna 3: Alternar Visible Cam
            cur_cam = state.get("primary_visibility", True)
            new_cam = not cur_cam
            state["primary_visibility"] = new_cam

            if node and rt.isValidNode(node):
                try:
                    set_node_prop_recursive(node, "primaryVisibility", new_cam)
                    rt.redrawViews()
                except Exception as e:
                    print(f"[SceneFlow] Erro ao alterar primaryVisibility: {e}")

            it = self.obj_table.item(row, 3)
            if it:
                it.setData(QtCore.Qt.UserRole + 1, get_state_pixmap("camera", new_cam, is_dark=is_dark))
                it.setData(QtCore.Qt.UserRole + 2, new_cam)
                it.setToolTip(self.tr("tip_obj_cam_on") if new_cam else self.tr("tip_obj_cam_off"))

            SceneManagerData.save(self.data)
            self.obj_table.viewport().update()

        elif col == 4:
            # Coluna 4: Alternar Renderable
            cur_ren = state.get("renderable", True)
            new_ren = not cur_ren
            state["renderable"] = new_ren

            if node and rt.isValidNode(node):
                try:
                    set_node_prop_recursive(node, "renderable", new_ren)
                    rt.redrawViews()
                except Exception as e:
                    print(f"[SceneFlow] Erro ao alterar renderable: {e}")

            it = self.obj_table.item(row, 4)
            if it:
                it.setData(QtCore.Qt.UserRole + 1, get_state_pixmap("teapot", new_ren, is_dark=is_dark))
                it.setData(QtCore.Qt.UserRole + 2, new_ren)
                it.setToolTip(self.tr("tip_obj_ren_on") if new_ren else self.tr("tip_obj_ren_off"))

            SceneManagerData.save(self.data)
            self.obj_table.viewport().update()

    def add_selected_objects(self):
        if not self.current_scene:
            return

        sel_nodes = MaxSceneTools.get_selected_nodes()

        # Se nenhum objeto estava selecionado previamente na viewport, ativa o modo de escolha (Pick Object)
        if not sel_nodes:
            picked = None
            try:
                if hasattr(self, "statusBar") and self.statusBar():
                    self.statusBar().showMessage("● Clique em um objeto na viewport para adicionar aos overrides...")
                QtWidgets.QApplication.processEvents()
                picked = rt.pickObject(prompt="Clique em um objeto na viewport para adicionar aos overrides:")
            except Exception as e:
                print(f"[SceneManager] Erro no pickObject: {e}")

            if picked and rt.isValidNode(picked) and not rt.isKindOf(picked, rt.Targetobject):
                sel_nodes = [{
                    "name": str(picked.name),
                    "handle": int(rt.getHandleByAnim(picked)),
                    "hidden": False,
                    "visible": True,
                    "primary_visibility": bool(getattr(picked, "primaryVisibility", True)),
                    "renderable": bool(getattr(picked, "renderable", True)),
                    "transform": matrix_to_list(picked.transform)
                }]

        if not sel_nodes:
            if hasattr(self, "statusBar") and self.statusBar():
                self.statusBar().showMessage("● Nenhum objeto selecionado.", 3000)
            return

        sync_tracked_objects(self.data)
        tracked = self.data.setdefault("tracked_objects", {})
        scene_states = self.current_scene.setdefault("object_states", {})

        added_count = 0
        for node_info in sel_nodes:
            name = node_info["name"]
            is_new = (name not in tracked)
            if is_new:
                tracked[name] = {
                    "name": name,
                    "handle": node_info["handle"],
                    "base_hidden": False, # Padrão da cena é visível
                    "base_visible": True,
                    "base_primary_visibility": True,
                    "base_renderable": True,
                    "base_transform": node_info["transform"]
                }
                added_count += 1
                # Inicializa em todas as outras cenas como padrão: visível
                for scn in self.data.get("scenes", []):
                    scn.setdefault("object_states", {})[name] = {
                        "visible": True,
                        "hidden": False,
                        "primary_visibility": True,
                        "renderable": True,
                        "use_transform": False,
                        "transform": None
                    }

            # Para a cena ativa, define visível por padrão (ou o estado do nó)
            scene_states[name] = {
                "visible": True,
                "hidden": False,
                "primary_visibility": node_info.get("primary_visibility", True),
                "renderable": node_info.get("renderable", True),
                "use_transform": False,
                "transform": node_info["transform"]
            }

        SceneManagerData.save(self.data)
        self.refresh_objects_table()

        if hasattr(self, "statusBar") and self.statusBar():
            if added_count > 0:
                self.statusBar().showMessage(f"● {added_count} objeto(s) adicionado(s) com sucesso!", 4000)
            else:
                self.statusBar().showMessage(f"● {len(sel_nodes)} objeto(s) atualizado(s) na cena!", 4000)

    def remove_selected_override_object(self):
        """Remove o objeto ou todos os objetos selecionados via Ctrl/Shift do rastreamento de overrides."""
        if not self.current_scene:
            return
        selected_rows = sorted(list(set(idx.row() for idx in self.obj_table.selectedIndexes())))
        if not selected_rows:
            row = self.obj_table.currentRow()
            if row >= 0:
                selected_rows = [row]
        if not selected_rows:
            return

        obj_names = []
        for r in selected_rows:
            it = self.obj_table.item(r, 1)
            if it and it.text():
                obj_names.append(it.text())

        if not obj_names:
            return

        count = len(obj_names)
        if count > 1:
            reply = QtWidgets.QMessageBox.question(
                self, "Remover Objetos Rastreados",
                f"Deseja remover os {count} objetos selecionados do rastreamento de overrides?",
                QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No
            )
            if reply != QtWidgets.QMessageBox.Yes:
                return

        tracked = self.data.get("tracked_objects", {})
        for obj_name in obj_names:
            tracked_info = tracked.pop(obj_name, None)
            # Remove de todas as cenas
            for scn in self.data.get("scenes", []):
                scn.get("object_states", {}).pop(obj_name, None)

            # Restaura objeto ao estado base original na cena do Max
            node = MaxSceneTools.get_node(name=obj_name)
            if node and tracked_info:
                is_h = tracked_info.get("base_hidden", False)
                if "base_visible" in tracked_info:
                    is_h = not bool(tracked_info["base_visible"])
                set_node_hidden_recursive(node, is_h)
                set_node_prop_recursive(node, "primaryVisibility", bool(tracked_info.get("base_primary_visibility", True)))
                set_node_prop_recursive(node, "renderable", bool(tracked_info.get("base_renderable", True)))
                if tracked_info.get("base_transform"):
                    bm = list_to_matrix(tracked_info["base_transform"])
                    if bm:
                        node.transform = bm

        rt.redrawViews()
        SceneManagerData.save(self.data)
        self.refresh_objects_table()

        if hasattr(self, "statusBar") and self.statusBar():
            msg = f"🗑️ {count} objeto(s) removido(s) do rastreamento!" if count > 1 else f"🗑️ Objeto '{obj_names[0]}' removido do rastreamento!"
            self.statusBar().showMessage(msg, 3500)

    def save_single_object_transform(self, obj_name):
        """Grava a posição/transformação de um objeto individual para a cena ativa."""
        if not self.current_scene:
            self.show_toast("Nenhuma cena selecionada.")
            return
        node = MaxSceneTools.get_node(name=obj_name)
        if node and rt.isValidNode(node):
            scene_states = self.current_scene.setdefault("object_states", {})
            state = scene_states.setdefault(obj_name, {})
            state["use_transform"] = True
            try:
                state["transform"] = MaxSceneTools.serialize_transform(node.transform)
            except Exception:
                try:
                    state["transform"] = list(node.transform)
                except Exception:
                    pass
            SceneManagerData.save(self.data)
            self.refresh_objects_table()
            self.show_toast(f"Posição de '{obj_name}' gravada para esta cena!")
        else:
            self.show_toast(f"Objeto '{obj_name}' não encontrado na cena.")

    def reset_single_object_transform(self, obj_name):
        """Reseta a posição/transformação de um objeto individual para o padrão da cena base."""
        if not self.current_scene:
            return
        node = MaxSceneTools.get_node(name=obj_name)
        tracked = self.data.get("tracked_objects", {})
        state = self.current_scene.setdefault("object_states", {}).setdefault(obj_name, {})
        state["use_transform"] = False
        state["transform"] = None
        orig_tf = tracked.get(obj_name, {}).get("default_transform")
        if node and rt.isValidNode(node) and orig_tf:
            try:
                tf_mat = MaxSceneTools.deserialize_transform(orig_tf)
                node.transform = tf_mat
                rt.redrawViews()
            except Exception:
                pass
        SceneManagerData.save(self.data)
        self.refresh_objects_table()
        self.show_toast(f"Posição de '{obj_name}' resetada para o padrão.")

    def save_object_current_transform(self):
        """Salva a transformação atual dos objetos selecionados para a cena ativa."""
        if not self.current_scene:
            return
        selected_rows = sorted(list(set(idx.row() for idx in self.obj_table.selectedIndexes())))
        if not selected_rows:
            row = self.obj_table.currentRow()
            if row >= 0:
                selected_rows = [row]
        if not selected_rows:
            QtWidgets.QMessageBox.information(self, "Aviso", "Selecione uma ou mais linhas na tabela de objetos.")
            return

        obj_names = []
        for r in selected_rows:
            it = self.obj_table.item(r, 1)
            if it and it.text():
                obj_names.append(it.text())

        saved_count = 0
        scene_states = self.current_scene.setdefault("object_states", {})
        for obj_name in obj_names:
            node = MaxSceneTools.get_node(name=obj_name)
            if node:
                state = scene_states.setdefault(obj_name, {})
                state["use_transform"] = True
                state["transform"] = matrix_to_list(node.transform)
                saved_count += 1

        if saved_count > 0:
            SceneManagerData.save(self.data)
            self.refresh_objects_table()
            if hasattr(self, "statusBar") and self.statusBar():
                msg = f"📌 Transformação salva para {saved_count} objeto(s) nesta cena!" if saved_count > 1 else f"● Transformação gravada para '{obj_names[0]}' nesta cena!"
                self.statusBar().showMessage(msg, 3500)

    def reset_object_transform(self):
        """Reseta a transformação dos objetos selecionados de volta para o padrão original."""
        if not self.current_scene:
            return
        selected_rows = sorted(list(set(idx.row() for idx in self.obj_table.selectedIndexes())))
        if not selected_rows:
            row = self.obj_table.currentRow()
            if row >= 0:
                selected_rows = [row]
        if not selected_rows:
            QtWidgets.QMessageBox.information(self, "Aviso", "Selecione uma ou mais linhas na tabela de objetos.")
            return

        obj_names = []
        for r in selected_rows:
            it = self.obj_table.item(r, 1)
            if it and it.text():
                obj_names.append(it.text())

        reset_count = 0
        tracked = self.data.get("tracked_objects", {})
        for obj_name in obj_names:
            node = MaxSceneTools.get_node(name=obj_name)
            state = self.current_scene.setdefault("object_states", {}).setdefault(obj_name, {})
            state["use_transform"] = False
            state["transform"] = None

            base_tf = tracked.get(obj_name, {}).get("base_transform")
            if base_tf and node:
                node.transform = list_to_matrix(base_tf)
                reset_count += 1

        if reset_count > 0:
            rt.redrawViews()

        SceneManagerData.save(self.data)
        self.refresh_objects_table()
        if hasattr(self, "statusBar") and self.statusBar():
            msg = f"● Transformação resetada para {len(obj_names)} objeto(s)!" if len(obj_names) > 1 else f"● Transformação de '{obj_names[0]}' resetada para a posição padrão!"
            self.statusBar().showMessage(msg, 3500)

    def on_object_table_item_changed(self, item):
        if self.is_updating_ui or not self.current_scene:
            return
        row = item.row()
        col = item.column()
        name_item = self.obj_table.item(row, 0)
        if not name_item:
            return
        obj_name = name_item.text()

        scene_states = self.current_scene.setdefault("object_states", {})
        state = scene_states.setdefault(obj_name, {})
        is_checked = (item.checkState() == QtCore.Qt.Checked)

        node = MaxSceneTools.get_node(name=obj_name)

        if col == 1:
            state["visible"] = is_checked
            state["hidden"] = not is_checked
            if node:
                node.isHidden = not is_checked
                rt.redrawViews()
        elif col == 2:
            state["primary_visibility"] = is_checked
            if node and hasattr(node, "primaryVisibility"):
                node.primaryVisibility = is_checked
                rt.redrawViews()
        elif col == 3:
            state["renderable"] = is_checked
            if node and hasattr(node, "renderable"):
                node.renderable = is_checked
                rt.redrawViews()

        SceneManagerData.save(self.data)

    # -----------------------------------------------------------------
    # BATCH RENDER DIALOG
    # -----------------------------------------------------------------
    def open_batch_render(self):
        self.sync_renamed_cameras()
        scenes_to_render = [s for s in self.data.get("scenes", []) if s.get("batch_render", True)]
        if not scenes_to_render:
            QtWidgets.QMessageBox.information(self, self.tr("msg_notice"), self.tr("batch_no_scenes"))
            return

        if hasattr(self, "_batch_dlg") and self._batch_dlg is not None:
            try:
                self._batch_dlg.close()
            except Exception:
                pass

        self._batch_dlg = BatchRenderDialog(scenes_to_render, parent=self, lang=self.current_lang)
        self._batch_dlg.setWindowModality(QtCore.Qt.NonModal)
        self._batch_dlg.show()
        self._batch_dlg.raise_()
        self._batch_dlg.activateWindow()

    def changeEvent(self, event):
        if event.type() == QtCore.QEvent.ActivationChange and self.isActiveWindow():
            self.sync_renamed_cameras()
        super().changeEvent(event)

    def closeEvent(self, event):
        """Ao fechar a janela principal, encerra timers, remove callbacks e fecha o Mini Dock associado."""
        if hasattr(self, "camera_sync_timer") and self.camera_sync_timer:
            try:
                self.camera_sync_timer.stop()
            except Exception:
                pass
        self.remove_camera_event_callback()
        if getattr(self, "mini_dock", None):
            try:
                self.mini_dock.close()
                self.mini_dock.deleteLater()
                self.mini_dock = None
            except Exception:
                pass
        event.accept()
