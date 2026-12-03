# -*- coding: utf-8 -*-
"""
Flow Theme v2.0 — Shared Design System matching Scene Flow v2.0
Provides:
- Global preferences sync (SceneFlow_prefs.json: theme, theme_accent, language)
- Scene Flow 2.0 Color Tokens (Dark #0F1113 / #1C2024, Light #F4F6F8 / #FFFFFF)
- SVG Icon Renderer (QtSvg)
- Frameless Window Header (52px) & Footer (30px) builders
- Accent Color Customizer Dialog
"""

import os
import json
import webbrowser

try:
    from PySide6 import QtWidgets, QtCore, QtGui, QtSvg
    QT_VERSION = 6
except ImportError:
    from PySide2 import QtWidgets, QtCore, QtGui, QtSvg
    QT_VERSION = 5

PREFS_FILE = os.path.join(
    os.environ.get("LOCALAPPDATA", os.path.expanduser("~")),
    "Autodesk", "3dsMax", "SceneFlow_prefs.json"
)

ACCENT_PRESETS = [
    {"name": "Teal Minimal (Padrão)", "hex": "#3FB8AF", "light": "#2FA098"},
    {"name": "Ciano / Teal Suave", "hex": "#549aa6", "light": "#0e7490"},
    {"name": "Dourado / Amber", "hex": "#f59e0b", "light": "#d97706"},
    {"name": "Azul Oceano", "hex": "#38bdf8", "light": "#0284c7"},
    {"name": "Verde Esmeralda", "hex": "#34d399", "light": "#059669"},
    {"name": "Ultravioleta / Roxo", "hex": "#a855f7", "light": "#7c3aed"},
    {"name": "Coral / Rose", "hex": "#fb7185", "light": "#e11d48"},
    {"name": "Laranja Criativo", "hex": "#fb923c", "light": "#ea580c"},
    {"name": "Grafite / Prata", "hex": "#a1a1aa", "light": "#52525b"},
]

SVG_ICONS = {
    "moon": """<svg viewBox="0 0 24 24"><path d="M12.3 2a10 10 0 0 0-.19 20 10 10 0 0 0 9.89-8.5 1 1 0 0 0-1.12-1.12A7 7 0 0 1 11.62 3.32a1 1 0 0 0-1.12-1.12A10.3 10.3 0 0 0 12.3 2z" fill="currentColor"/></svg>""",
    "sun_theme": """<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="4.5" fill="currentColor"/><rect x="10.75" y="1.5" width="2.5" height="3.5" rx="1.25" fill="currentColor"/><rect x="10.75" y="19" width="2.5" height="3.5" rx="1.25" fill="currentColor"/><rect x="1.5" y="10.75" width="3.5" height="2.5" rx="1.25" fill="currentColor"/><rect x="19" y="10.75" width="3.5" height="2.5" rx="1.25" fill="currentColor"/><g transform="rotate(45 12 12)"><rect x="10.75" y="1.5" width="2.5" height="3.5" rx="1.25" fill="currentColor"/><rect x="10.75" y="19" width="2.5" height="3.5" rx="1.25" fill="currentColor"/><rect x="1.5" y="10.75" width="3.5" height="2.5" rx="1.25" fill="currentColor"/><rect x="19" y="10.75" width="3.5" height="2.5" rx="1.25" fill="currentColor"/></g></svg>""",
    "palette": """<svg viewBox="0 0 24 24"><path d="M12 3C6.5 3 2 6.5 2 12C2 15.8 4.2 19 7.5 20.3C8 20.5 8.5 20.1 8.5 19.5V18.2C8.5 16.5 9.9 15.1 11.6 15.1H13C16.9 15.1 20 12 20 8.1C20 5.3 16.4 3 12 3ZM6.5 11.5C5.7 11.5 5 10.8 5 10C5 9.2 5.7 8.5 6.5 8.5C7.3 8.5 8 9.2 8 10C8 10.8 7.3 11.5 6.5 11.5ZM9.5 7.5C8.7 7.5 8 6.8 8 6C8 5.2 8.7 4.5 9.5 4.5C10.3 4.5 11 5.2 11 6C11 6.8 10.3 7.5 9.5 7.5ZM14.5 7.5C13.7 7.5 13 6.8 13 6C13 5.2 13.7 4.5 14.5 4.5C15.3 4.5 16 5.2 16 6C16 6.8 15.3 7.5 14.5 7.5ZM17.5 11.5C16.7 11.5 16 10.8 16 10C16 9.2 16.7 8.5 17.5 8.5C18.3 8.5 19 9.2 19 10C19 10.8 18.3 11.5 17.5 11.5Z" fill="currentColor"/></svg>""",
    "minus": """<svg viewBox="0 0 24 24"><rect x="4" y="11" width="16" height="2.4" rx="1.2" fill="currentColor"/></svg>""",
    "maximize": """<svg viewBox="0 0 24 24"><rect x="4.5" y="4.5" width="15" height="15" rx="2" stroke="currentColor" stroke-width="2" fill="none"/></svg>""",
    "restore": """<svg viewBox="0 0 24 24"><rect x="7" y="4.5" width="12.5" height="12.5" rx="1.5" stroke="currentColor" stroke-width="1.8" fill="none"/><path d="M4.5 8v11.5h11.5" stroke="currentColor" stroke-width="1.8" fill="none" stroke-linejoin="round"/></svg>""",
    "close": """<svg viewBox="0 0 24 24"><path d="M6.3 6.3C6.7 5.9 7.3 5.9 7.7 6.3L12 10.6L16.3 6.3C16.7 5.9 17.3 5.9 17.7 6.3C18.1 6.7 18.1 7.3 17.7 7.7L13.4 12L17.7 16.3C18.1 16.7 18.1 17.3 17.7 17.7C17.3 18.1 16.7 18.1 16.3 17.7L12 13.4L7.7 17.7C7.3 18.1 6.7 18.1 6.3 17.7C5.9 17.3 5.9 16.7 6.3 16.3L10.6 12L6.3 7.7C5.9 7.3 5.9 6.7 6.3 6.3Z" fill="currentColor"/></svg>""",
    "mail": """<svg viewBox="0 0 24 24"><path d="M20 4H4C2.9 4 2.01 4.9 2.01 6L2 18C2 19.1 2.9 20 4 20H20C21.1 20 22 19.1 22 18V6C22 4.9 21.1 4 20 4ZM20 8L12 13L4 8V6L12 11L20 6V8Z" fill="currentColor"/></svg>""",
    "whatsapp": """<svg viewBox="0 0 24 24"><path d="M12.04 2C6.58 2 2.13 6.45 2.13 11.91C2.13 13.66 2.59 15.36 3.45 16.86L2.05 22L7.3 20.62C8.75 21.41 10.38 21.83 12.04 21.83C17.5 21.83 21.95 17.38 21.95 11.92C21.95 9.27 20.92 6.78 19.05 4.91C17.18 3.03 14.69 2 12.04 2ZM12.04 20.15C10.56 20.15 9.11 19.76 7.85 19.01L7.55 18.83L4.43 19.65L5.26 16.61L5.06 16.29C4.24 14.99 3.81 13.47 3.81 11.91C3.81 7.37 7.5 3.69 12.04 3.69C14.25 3.69 16.31 4.55 17.87 6.11C19.42 7.67 20.28 9.74 20.28 11.92C20.28 16.46 16.58 20.15 12.04 20.15ZM16.56 14.39C16.31 14.27 15.09 13.67 14.86 13.58C14.63 13.5 14.47 13.46 14.3 13.7C14.14 13.95 13.67 14.51 13.52 14.67C13.38 14.83 13.24 14.85 12.99 14.73C12.74 14.61 11.95 14.35 11.01 13.51C10.28 12.86 9.78 12.05 9.64 11.81C9.5 11.56 9.62 11.43 9.75 11.3C9.86 11.19 10 11.03 10.12 10.89C10.24 10.75 10.28 10.65 10.36 10.48C10.44 10.32 10.4 10.18 10.34 10.06C10.28 9.94 9.8 8.74 9.6 8.25C9.4 7.78 9.2 7.84 9.05 7.83C8.91 7.83 8.75 7.83 8.59 7.83C8.42 7.83 8.16 7.89 7.93 8.14C7.71 8.39 7.07 8.98 7.07 10.2C7.07 11.42 7.96 12.6 8.08 12.76C8.21 12.93 9.82 15.4 12.28 16.46C12.87 16.71 13.32 16.86 13.68 16.98C14.27 17.16 14.81 17.14 15.23 17.07C15.7 17.01 16.66 16.49 16.86 15.92C17.06 15.35 17.06 14.86 17 14.73C16.94 14.62 16.81 14.52 16.56 14.39Z" fill="currentColor"/></svg>""",
    "telegram": """<svg viewBox="0 0 24 24"><path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm4.64 6.8c-.15 1.58-.8 5.42-1.13 7.19-.14.75-.42 1-.68 1.03-.58.05-1.02-.38-1.58-.75-.88-.58-1.38-.94-2.23-1.5-.99-.65-.35-1.01.22-1.59.15-.15 2.71-2.48 2.76-2.69a.2.2 0 0 0-.05-.18c-.06-.05-.14-.03-.21-.02-.09.02-1.49.95-4.22 2.79-.4.27-.76.41-1.08.4-.36-.01-1.04-.2-1.55-.37-.63-.2-1.12-.31-1.08-.66.02-.18.27-.36.74-.55 2.92-1.27 4.86-2.11 5.83-2.51 2.78-1.16 3.35-1.36 3.73-1.36.08 0 .27.02.39.12.1.08.13.19.14.27-.01.06.01.24 0 .38z" fill="currentColor"/></svg>""",
    "reset": """<svg viewBox="0 0 24 24"><path d="M12 4C7.58 4 4 7.58 4 12C4 13.04 4.2 14.04 4.57 14.95L2.83 16.11C2.3 14.86 2 13.48 2 12C2 6.48 6.48 2 12 2C15.02 2 17.73 3.35 19.59 5.46L21 4V10H15L17.8 7.2C16.33 5.25 14.32 4 12 4ZM12 20C16.42 20 20 16.42 20 12C20 10.96 19.8 9.96 19.43 9.05L21.17 7.89C21.7 9.14 22 10.52 22 12C22 17.52 17.52 22 12 22C8.98 22 6.27 20.65 4.41 18.54L3 20V14H9L6.2 16.8C7.67 18.75 9.68 20 12 20Z" fill="currentColor"/></svg>""",
    "folder": """<svg viewBox="0 0 24 24"><path d="M10 4H4C2.9 4 2 4.9 2 6V18C2 19.1 2.9 20 4 20H20C21.1 20 22 19.1 22 18V8C22 6.9 21.1 6 20 6H12L10 4Z" fill="currentColor"/></svg>""",
    "trash": """<svg viewBox="0 0 24 24"><path d="M9 3V4H4V6H5V19C5 20.7 6.3 22 8 22H16C17.7 22 19 20.7 19 19V6H20V4H15V3C15 2.45 14.55 2 14 2H10C9.45 2 9 2.45 9 3ZM7 6H17V19C17 19.55 16.55 20 16 20H8C7.45 20 7 19.55 7 19V6Z" fill="currentColor"/><rect x="9" y="8" width="2" height="9" rx="1" fill="currentColor"/><rect x="13" y="8" width="2" height="9" rx="1" fill="currentColor"/></svg>""",
    "check": """<svg viewBox="0 0 24 24"><path d="M9 16.2L4.8 12L3.4 13.4L9 19L21 7L19.6 5.6L9 16.2Z" fill="currentColor"/></svg>""",
}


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


def get_svg_icon(name, normal_color="#d4d4d8", disabled_color="#45454a", active_color="#ffffff", size=24):
    svg_str = SVG_ICONS.get(name)
    if not svg_str:
        return QtGui.QIcon()
    icon = QtGui.QIcon()
    for state, color in [
        (QtGui.QIcon.Normal, normal_color),
        (QtGui.QIcon.Disabled, disabled_color),
        (QtGui.QIcon.Active, active_color),
    ]:
        svg_data = svg_str.replace("currentColor", color).encode("utf-8")
        renderer = QtSvg.QSvgRenderer(QtCore.QByteArray(svg_data))
        img = QtGui.QImage(size, size, QtGui.QImage.Format_ARGB32_Premultiplied)
        img.fill(0)
        p = QtGui.QPainter(img)
        p.setRenderHint(QtGui.QPainter.Antialiasing)
        p.setRenderHint(QtGui.QPainter.SmoothPixmapTransform)
        renderer.render(p)
        p.end()
        icon.addPixmap(QtGui.QPixmap.fromImage(img), state)
    return icon


def get_accent_variants(hex_color, is_dark=True):
    c = QtGui.QColor(hex_color or ("#3FB8AF" if is_dark else "#2FA098"))
    if not c.isValid():
        c = QtGui.QColor("#3FB8AF" if is_dark else "#2FA098")
    h, s, v, _ = c.getHsv()
    base = c.name()
    if is_dark:
        c_hover = QtGui.QColor.fromHsv(h, max(0, int(s * 0.85)), min(255, int(v * 1.15)))
        c_dark = QtGui.QColor.fromHsv(h, min(255, int(s * 1.15)), max(0, int(v * 0.6)))
    else:
        c_hover = QtGui.QColor.fromHsv(h, min(255, int(s * 1.1)), max(0, int(v * 0.85)))
        c_dark = QtGui.QColor.fromHsv(h, min(255, int(s * 1.2)), max(0, int(v * 0.65)))
    lum = (0.299 * c.red() + 0.587 * c.green() + 0.114 * c.blue()) / 255.0
    text_on = "#0F1113" if lum > 0.55 else "#ffffff"
    return {
        "base": base,
        "hover": c_hover.name(),
        "dark": c_dark.name(),
        "text": text_on,
        "faint": f"rgba({c.red()}, {c.green()}, {c.blue()}, 0.12)",
        "faint_hover": f"rgba({c.red()}, {c.green()}, {c.blue()}, 0.22)",
        "border": f"rgba({c.red()}, {c.green()}, {c.blue()}, 0.35)",
    }


def get_flow_v2_stylesheet(is_dark=True, accent_color=None, extra_qss=""):
    accent = accent_color or ("#3FB8AF" if is_dark else "#2FA098")
    v = get_accent_variants(accent, is_dark=is_dark)
    acc_base = v["base"]
    acc_hover = v["hover"]
    acc_dark = v["dark"]
    acc_text = v["text"]
    acc_faint = v["faint"]
    acc_faint_hover = v["faint_hover"]
    acc_border = v["border"]

    if is_dark:
        bg_main = "#0F1113"
        bg_surface = "#1C2024"
        bg_surface_alt = "#16191D"
        bg_status = "#1e1e20"
        border_subtle = "rgba(255, 255, 255, 0.06)"
        border_strong = "rgba(255, 255, 255, 0.12)"
        border_status = "#29292c"
        text_primary = "#E6E8EA"
        text_muted = "#8B9399"
        text_dim = "#7D868D"
        hover_subtle = "rgba(255, 255, 255, 0.06)"
        scroll_handle = "rgba(255, 255, 255, 0.16)"
        scroll_hover = "rgba(255, 255, 255, 0.28)"
        win_border = "#262A30"
    else:
        bg_main = "#F4F6F8"
        bg_surface = "#FFFFFF"
        bg_surface_alt = "#EAECEF"
        bg_status = "#E5E7EB"
        border_subtle = "rgba(0, 0, 0, 0.08)"
        border_strong = "rgba(0, 0, 0, 0.16)"
        border_status = "#CBD5E1"
        text_primary = "#111827"
        text_muted = "#6B7280"
        text_dim = "#9CA3AF"
        hover_subtle = "rgba(0, 0, 0, 0.05)"
        scroll_handle = "rgba(0, 0, 0, 0.18)"
        scroll_hover = "rgba(0, 0, 0, 0.32)"
        win_border = "#CBD5E1"

    return f"""
        QMainWindow, QDialog {{
            background-color: {bg_main};
            color: {text_primary};
            font-family: 'Segoe UI', 'Inter', -apple-system, Roboto, sans-serif;
            font-size: 12.5px;
            border: 1px solid {win_border};
        }}
        #CentralWidget, #MainScrollArea, #MainScrollViewport, #ContentContainer {{
            background-color: {bg_main};
            color: {text_primary};
            font-family: 'Segoe UI', 'Inter', -apple-system, Roboto, sans-serif;
            font-size: 12.5px;
        }}
        QWidget {{
            color: {text_primary};
            font-family: 'Segoe UI', 'Inter', -apple-system, Roboto, sans-serif;
        }}

        /* HEADER (52px - Scene Flow v2.0) */
        #HeaderFrame {{
            background-color: {bg_main};
            border-bottom: 1px solid {border_subtle};
            min-height: 50px;
            max-height: 52px;
        }}
        #AppTitleLabel {{
            color: {text_primary};
            font-size: 13.5px;
            font-weight: 700;
        }}
        #AppVerLabel {{
            color: {text_dim};
            font-size: 11px;
            font-weight: 500;
            margin-left: 2px;
        }}

        /* WINDOW CONTROLS */
        #WinControlBtn, #WinCloseBtn {{
            background-color: transparent;
            border: none;
            border-radius: 6px;
            min-width: 26px; max-width: 26px;
            min-height: 26px; max-height: 26px;
        }}
        #WinControlBtn:hover {{
            background-color: {hover_subtle};
        }}
        #WinCloseBtn:hover {{
            background-color: #EF4444;
        }}

        /* HEADER RIGHT PILLS */
        #LangSelectorCombo {{
            background-color: {bg_surface};
            border: 1px solid {border_subtle};
            border-radius: 12px;
            color: {text_primary};
            font-size: 11px;
            font-weight: 600;
            padding: 2px 8px;
        }}
        #LangSelectorCombo:hover {{
            border-color: {border_strong};
        }}
        #LangSelectorCombo QAbstractItemView {{
            background-color: {bg_surface};
            border: 1px solid {border_strong};
            color: {text_primary};
            selection-background-color: {acc_base};
            selection-color: {acc_text};
        }}
        #ThemeFrame {{
            background-color: {bg_surface};
            border: 1px solid {border_subtle};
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
            background-color: {hover_subtle};
        }}
        #ThemeBtnDark:checked, #ThemeBtnLight:checked {{
            background-color: {acc_faint_hover};
        }}
        #HeaderIconBtn, #FooterIconBtn, #ActionSquareBtn {{
            background-color: transparent;
            border: 1px solid transparent;
            border-radius: 7px;
            padding: 0px;
        }}
        #HeaderIconBtn:hover, #FooterIconBtn:hover, #ActionSquareBtn:hover {{
            background-color: {hover_subtle};
        }}
        #FooterAuthor {{
            color: {text_muted};
            font-size: 11px;
            font-weight: 500;
        }}

        /* STATUS BAR */
        QStatusBar {{
            background-color: {bg_status};
            border-top: 1px solid {border_status};
            color: {text_muted};
            font-size: 11px;
            padding: 2px 8px;
        }}

        /* CARDS & GROUPBOXES */
        QGroupBox, #FlowCard {{
            background-color: {bg_surface_alt};
            border: 1px solid {border_subtle};
            border-radius: 10px;
            margin-top: 14px;
            padding: 12px 12px 10px 12px;
            font-size: 10.5px;
            font-weight: 600;
        }}
        QGroupBox::title {{
            subcontrol-origin: margin;
            subcontrol-position: top left;
            left: 12px;
            top: 2px;
            padding: 0 6px;
            color: {text_muted};
            font-size: 10.5px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.6px;
        }}
        #SectionLabel {{
            color: {text_muted};
            font-size: 10.5px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.6px;
        }}

        /* INPUTS & COMBOS */
        QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox {{
            background-color: {bg_surface};
            border: 1px solid {border_subtle};
            border-radius: 7px;
            padding: 4px 8px;
            color: {text_primary};
            font-size: 11.5px;
            min-height: 22px;
        }}
        QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {{
            border: 1px solid {acc_base};
        }}
        QComboBox::drop-down {{
            border: none;
            width: 18px;
        }}
        QComboBox QAbstractItemView {{
            background-color: {bg_surface};
            border: 1px solid {border_strong};
            color: {text_primary};
            selection-background-color: {acc_faint_hover};
            selection-color: {acc_base};
            border-radius: 6px;
        }}

        /* BUTTONS */
        QPushButton {{
            background-color: {bg_surface};
            border: 1px solid {border_subtle};
            border-radius: 7px;
            color: {text_primary};
            font-size: 11.5px;
            font-weight: 600;
            padding: 5px 12px;
        }}
        QPushButton:hover {{
            border-color: {border_strong};
            background-color: {hover_subtle};
        }}
        QPushButton:disabled {{
            opacity: 0.45;
        }}
        #PrimaryBtn {{
            background-color: {acc_base};
            border: none;
            border-radius: 8px;
            color: {acc_text};
            font-size: 12.5px;
            font-weight: 700;
            padding: 7px 14px;
        }}
        #PrimaryBtn:hover {{
            background-color: {acc_hover};
        }}
        #PrimaryBtn:pressed {{
            background-color: {acc_dark};
        }}
        #SecondaryAccentBtn {{
            background-color: {acc_faint};
            border: 1px solid {acc_border};
            border-radius: 8px;
            color: {acc_base};
            font-size: 12px;
            font-weight: 600;
            padding: 6px 12px;
        }}
        #SecondaryAccentBtn:hover {{
            background-color: {acc_faint_hover};
            border-color: {acc_base};
        }}
        #DangerBtn {{
            background-color: rgba(239, 68, 68, 0.12);
            border: 1px solid rgba(239, 68, 68, 0.3);
            border-radius: 7px;
            color: #f87171;
            font-weight: 600;
        }}
        #DangerBtn:hover {{
            background-color: rgba(239, 68, 68, 0.24);
        }}

        /* CHECKBOX & RADIO */
        QCheckBox, QRadioButton {{
            color: {text_primary};
            font-size: 11.5px;
            spacing: 7px;
        }}
        QCheckBox::indicator, QRadioButton::indicator {{
            width: 15px;
            height: 15px;
            border-radius: 4px;
            border: 1px solid {border_strong};
            background-color: {bg_surface};
        }}
        QRadioButton::indicator {{
            border-radius: 8px;
        }}
        QCheckBox::indicator:checked, QRadioButton::indicator:checked {{
            background-color: {acc_base};
            border-color: {acc_base};
        }}

        /* LISTS, TREES, TABLES */
        QListWidget, QTreeWidget, QTableWidget {{
            background-color: {bg_surface};
            border: 1px solid {border_subtle};
            border-radius: 8px;
            color: {text_primary};
            outline: none;
        }}
        QListWidget::item, QTreeWidget::item {{
            padding: 3px 6px;
            border-radius: 4px;
        }}
        QListWidget::item:selected, QTreeWidget::item:selected {{
            background-color: {acc_faint_hover};
            color: {text_primary};
        }}
        QHeaderView::section {{
            background-color: {bg_surface_alt};
            color: {text_muted};
            border: none;
            border-bottom: 1px solid {border_subtle};
            padding: 4px 8px;
            font-size: 10.5px;
            font-weight: 700;
            text-transform: uppercase;
        }}

        /* SLIDERS & PROGRESSBAR */
        QSlider::groove:horizontal {{
            height: 4px;
            background: {border_strong};
            border-radius: 2px;
        }}
        QSlider::handle:horizontal {{
            background: {acc_base};
            width: 14px;
            height: 14px;
            margin: -5px 0;
            border-radius: 7px;
        }}
        QProgressBar {{
            background-color: {bg_surface};
            border: 1px solid {border_subtle};
            border-radius: 5px;
            height: 8px;
            text-align: center;
            font-size: 10px;
            color: {text_muted};
        }}
        QProgressBar::chunk {{
            background-color: {acc_base};
            border-radius: 4px;
        }}

        /* SPLITTER & SCROLLBARS */
        QSplitter::handle {{
            background-color: {border_subtle};
        }}
        QScrollBar:vertical {{
            background: transparent;
            width: 7px;
            margin: 2px;
        }}
        QScrollBar::handle:vertical {{
            background: {scroll_handle};
            border-radius: 3px;
            min-height: 24px;
        }}
        QScrollBar::handle:vertical:hover {{
            background: {scroll_hover};
        }}
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
            height: 0px;
        }}
        QScrollBar:horizontal {{
            background: transparent;
            height: 7px;
            margin: 2px;
        }}
        QScrollBar::handle:horizontal {{
            background: {scroll_handle};
            border-radius: 3px;
            min-width: 24px;
        }}
        QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
            width: 0px;
        }}

        QToolTip {{
            background-color: {bg_surface};
            color: {text_primary};
            border: 1px solid {border_strong};
            border-radius: 6px;
            padding: 4px 8px;
            font-size: 11px;
        }}

        {extra_qss}
    """


class WindowDragFilter(QtCore.QObject):
    """Allows dragging a frameless window by its header frame."""
    def __init__(self, window, header_widget, allow_maximize=False, on_maximize=None):
        super(WindowDragFilter, self).__init__(header_widget)
        self.win = window
        self.header = header_widget
        self.allow_maximize = allow_maximize
        self.on_maximize = on_maximize
        self._drag_pos = None

    def eventFilter(self, obj, event):
        if obj is self.header:
            t = event.type()
            if t == QtCore.QEvent.MouseButtonPress and event.button() == QtCore.Qt.LeftButton:
                gp = event.globalPosition().toPoint() if hasattr(event, "globalPosition") else event.globalPos()
                self._drag_pos = gp - self.win.frameGeometry().topLeft()
                return False
            elif t == QtCore.QEvent.MouseMove and self._drag_pos is not None:
                if event.buttons() & QtCore.Qt.LeftButton and not self.win.isMaximized():
                    gp = event.globalPosition().toPoint() if hasattr(event, "globalPosition") else event.globalPos()
                    self.win.move(gp - self._drag_pos)
                    return True
            elif t == QtCore.QEvent.MouseButtonRelease:
                self._drag_pos = None
            elif t == QtCore.QEvent.MouseButtonDblClick and self.allow_maximize and self.on_maximize:
                self.on_maximize()
                return True
        return False


class AccentCustomizerDialog(QtWidgets.QDialog):
    """Compact Scene Flow v2.0 Accent Color Picker."""
    def __init__(self, current_accent="#3FB8AF", is_dark=True, on_select=None, parent=None):
        super(AccentCustomizerDialog, self).__init__(parent)
        self.setWindowFlags(QtCore.Qt.Dialog | QtCore.Qt.FramelessWindowHint)
        self.setModal(True)
        self.is_dark = is_dark
        self.on_select = on_select
        self.selected_hex = current_accent

        bg = "#141619" if is_dark else "#FFFFFF"
        brd = "rgba(255,255,255,0.12)" if is_dark else "rgba(0,0,0,0.12)"
        txt = "#E6E8EA" if is_dark else "#111827"
        self.setStyleSheet(f"QDialog {{ background-color: {bg}; border: 1px solid {brd}; border-radius: 10px; color: {txt}; }}")

        lay = QtWidgets.QVBoxLayout(self)
        lay.setContentsMargins(14, 12, 14, 12)
        lay.setSpacing(10)

        top = QtWidgets.QHBoxLayout()
        lbl = QtWidgets.QLabel("ACCENT COLOR")
        lbl.setStyleSheet(f"font-size: 11px; font-weight: 700; color: {'#8B9399' if is_dark else '#6B7280'}; letter-spacing: 0.6px;")
        top.addWidget(lbl)
        top.addStretch()
        btn_x = QtWidgets.QPushButton()
        btn_x.setFixedSize(22, 22)
        btn_x.setIcon(get_svg_icon("close", normal_color="#8B9399", active_color="#ffffff", size=14))
        btn_x.setStyleSheet("background: transparent; border: none;")
        btn_x.clicked.connect(self.reject)
        top.addWidget(btn_x)
        lay.addLayout(top)

        grid = QtWidgets.QGridLayout()
        grid.setSpacing(8)
        for idx, preset in enumerate(ACCENT_PRESETS):
            hx = preset["hex"] if is_dark else preset["light"]
            btn = QtWidgets.QPushButton()
            btn.setFixedSize(28, 28)
            btn.setCursor(QtCore.Qt.PointingHandCursor)
            btn.setToolTip(preset["name"])
            is_cur = hx.lower() == (current_accent or "").lower()
            ring = "#ffffff" if is_dark else "#111827"
            btn.setStyleSheet(
                f"QPushButton {{ background-color: {hx}; border-radius: 14px; "
                f"border: {'2px solid ' + ring if is_cur else '1px solid rgba(255,255,255,0.15)'}; }}"
                f"QPushButton:hover {{ border: 2px solid {ring}; }}"
            )
            btn.clicked.connect(lambda _=False, c=hx: self._pick(c))
            grid.addWidget(btn, idx // 5, idx % 5)
        lay.addLayout(grid)

    def _pick(self, hex_col):
        self.selected_hex = hex_col
        if self.on_select:
            self.on_select(hex_col)
        self.accept()


def _resolve_light_logo_path(logo_path):
    if not logo_path:
        return None
    base, ext = os.path.splitext(logo_path)
    candidates = [
        f"{base}_light{ext}",
        logo_path.replace("_white.png", "_dark.png") if "_white.png" in logo_path else "",
    ]
    for c in candidates:
        if c and os.path.exists(c):
            return c
    return logo_path


def build_flow_header(window, title, version="1.0", logo_path=None, has_lang=True, has_maximize=True, on_theme=None, on_accent=None, on_lang=None):
    """Builds a Scene Flow v2.0 52px frameless HeaderFrame and returns a dict of widgets."""
    header = QtWidgets.QFrame()
    header.setObjectName("HeaderFrame")
    header.setFixedHeight(52)
    h_lay = QtWidgets.QHBoxLayout(header)
    h_lay.setContentsMargins(14, 0, 10, 0)
    h_lay.setSpacing(6)

    # Left: Logo + Title + Version
    logo_lbl = QtWidgets.QLabel()
    logo_lbl.setObjectName("HeaderLogoLabel")
    logo_lbl.setFixedSize(22, 22)
    logo_lbl.setScaledContents(True)
    logo_dark_path = logo_path if (logo_path and os.path.exists(logo_path)) else None
    logo_light_path = _resolve_light_logo_path(logo_dark_path)
    if logo_dark_path:
        pix = QtGui.QPixmap(logo_dark_path)
        logo_lbl.setPixmap(pix.scaled(22, 22, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation))
    else:
        logo_lbl.setVisible(False)
    h_lay.addWidget(logo_lbl)

    title_lbl = QtWidgets.QLabel(title)
    title_lbl.setObjectName("AppTitleLabel")
    title_lbl.setSizePolicy(QtWidgets.QSizePolicy.Minimum, QtWidgets.QSizePolicy.Preferred)
    h_lay.addWidget(title_lbl)

    ver_lbl = QtWidgets.QLabel(f"v{version}" if not str(version).startswith("v") else str(version))
    ver_lbl.setObjectName("AppVerLabel")
    ver_lbl.setSizePolicy(QtWidgets.QSizePolicy.Minimum, QtWidgets.QSizePolicy.Preferred)
    h_lay.addWidget(ver_lbl)

    h_lay.addStretch()

    # Right controls
    lang_combo = None
    if has_lang:
        lang_combo = QtWidgets.QComboBox()
        lang_combo.setObjectName("LangSelectorCombo")
        lang_combo.addItem("EN", "en")
        lang_combo.addItem("PT", "pt")
        lang_combo.addItem("ES", "es")
        lang_combo.setFixedSize(52, 24)
        lang_combo.setCursor(QtCore.Qt.PointingHandCursor)
        if on_lang:
            lang_combo.currentIndexChanged.connect(on_lang)
        h_lay.addWidget(lang_combo)

    theme_frame = QtWidgets.QFrame()
    theme_frame.setObjectName("ThemeFrame")
    theme_frame.setFixedHeight(24)
    tf_lay = QtWidgets.QHBoxLayout(theme_frame)
    tf_lay.setContentsMargins(1, 1, 1, 1)
    tf_lay.setSpacing(1)

    btn_dark = QtWidgets.QPushButton()
    btn_dark.setObjectName("ThemeBtnDark")
    btn_dark.setFixedSize(22, 22)
    btn_dark.setCheckable(True)
    btn_dark.setCursor(QtCore.Qt.PointingHandCursor)
    btn_dark.setToolTip("Dark Mode")

    btn_light = QtWidgets.QPushButton()
    btn_light.setObjectName("ThemeBtnLight")
    btn_light.setFixedSize(22, 22)
    btn_light.setCheckable(True)
    btn_light.setCursor(QtCore.Qt.PointingHandCursor)
    btn_light.setToolTip("Light Mode")

    if on_theme:
        btn_dark.clicked.connect(lambda: on_theme("dark"))
        btn_light.clicked.connect(lambda: on_theme("light"))

    tf_lay.addWidget(btn_dark)
    tf_lay.addWidget(btn_light)
    h_lay.addWidget(theme_frame)

    btn_palette = QtWidgets.QPushButton()
    btn_palette.setObjectName("HeaderIconBtn")
    btn_palette.setFixedSize(24, 24)
    btn_palette.setIconSize(QtCore.QSize(14, 14))
    btn_palette.setCursor(QtCore.Qt.PointingHandCursor)
    btn_palette.setToolTip("Accent Color")
    if on_accent:
        btn_palette.clicked.connect(on_accent)
    h_lay.addWidget(btn_palette)

    h_lay.addSpacing(4)

    btn_min = QtWidgets.QPushButton()
    btn_min.setObjectName("WinControlBtn")
    btn_min.setFixedSize(26, 26)
    btn_min.setIconSize(QtCore.QSize(13, 13))
    btn_min.setCursor(QtCore.Qt.PointingHandCursor)
    btn_min.clicked.connect(window.showMinimized)
    h_lay.addWidget(btn_min)

    btn_max = None
    def _toggle_max():
        if window.isMaximized():
            window.showNormal()
        else:
            window.showMaximized()

    if has_maximize:
        btn_max = QtWidgets.QPushButton()
        btn_max.setObjectName("WinControlBtn")
        btn_max.setFixedSize(26, 26)
        btn_max.setIconSize(QtCore.QSize(13, 13))
        btn_max.setCursor(QtCore.Qt.PointingHandCursor)
        btn_max.clicked.connect(_toggle_max)
        h_lay.addWidget(btn_max)

    btn_close = QtWidgets.QPushButton()
    btn_close.setObjectName("WinCloseBtn")
    btn_close.setFixedSize(26, 26)
    btn_close.setIconSize(QtCore.QSize(14, 14))
    btn_close.setCursor(QtCore.Qt.PointingHandCursor)
    btn_close.clicked.connect(window.close)
    h_lay.addWidget(btn_close)

    drag_filter = WindowDragFilter(window, header, allow_maximize=has_maximize, on_maximize=_toggle_max if has_maximize else None)
    header.installEventFilter(drag_filter)

    return {
        "header": header,
        "logo_lbl": logo_lbl,
        "logo_dark_path": logo_dark_path,
        "logo_light_path": logo_light_path,
        "title_lbl": title_lbl,
        "ver_lbl": ver_lbl,
        "lang_combo": lang_combo,
        "btn_dark": btn_dark,
        "btn_light": btn_light,
        "btn_palette": btn_palette,
        "btn_min": btn_min,
        "btn_max": btn_max,
        "btn_close": btn_close,
        "drag_filter": drag_filter,
    }


def setup_flow_footer(main_window, tool_name, version="1.0", status_text="Ready"):
    """Configures a 30px Scene Flow v2.0 status bar with status dot on left and Feedback button + Nick Rauen + social icons on right."""
    sb = main_window.statusBar()
    if not sb:
        return {}
    sb.setFixedHeight(30)

    lbl_left = QtWidgets.QLabel()
    lbl_left.setObjectName("StatusLeftLabel")
    sb.addWidget(lbl_left)

    footer_w = QtWidgets.QWidget()
    f_lay = QtWidgets.QHBoxLayout(footer_w)
    f_lay.setContentsMargins(0, 0, 8, 0)
    f_lay.setSpacing(6)
    f_lay.setAlignment(QtCore.Qt.AlignVCenter)

    btn_feedback = None
    try:
        import flow_feedback_dialog as ffd
        lang_code = getattr(main_window, "current_lang", "pt")
        btn_feedback = QtWidgets.QPushButton(ffd.get_feedback_button_label(lang_code))
        btn_feedback.setObjectName("FooterFeedbackBtn")
        btn_feedback.setCursor(QtCore.Qt.PointingHandCursor)
        btn_feedback.setToolTip(ffd.get_feedback_button_tooltip(lang_code))
        is_dark = getattr(main_window, "current_theme", "dark") == "dark"
        accent_col = getattr(main_window, "current_accent", "#3FB8AF" if is_dark else "#2FA098")
        ffd.style_footer_feedback_button(btn_feedback, is_dark=is_dark, accent=accent_col, compact=False)
        btn_feedback.clicked.connect(
            lambda: ffd.show_feedback_dialog(main_window, tool_name=tool_name, version=version)
        )
        f_lay.addWidget(btn_feedback)
        f_lay.addSpacing(4)
    except Exception:
        btn_feedback = None

    lbl_author = QtWidgets.QLabel("Nick Rauen")
    lbl_author.setObjectName("FooterAuthor")
    f_lay.addWidget(lbl_author)
    f_lay.addSpacing(4)

    btn_email = QtWidgets.QPushButton()
    btn_email.setObjectName("FooterIconBtn")
    btn_email.setFixedSize(22, 22)
    btn_email.setIconSize(QtCore.QSize(13, 13))
    btn_email.setCursor(QtCore.Qt.PointingHandCursor)
    btn_email.setToolTip("Email: nicolaurauen@gmail.com")
    btn_email.clicked.connect(lambda: QtWidgets.QApplication.clipboard().setText("nicolaurauen@gmail.com"))

    btn_wa = QtWidgets.QPushButton()
    btn_wa.setObjectName("FooterIconBtn")
    btn_wa.setFixedSize(22, 22)
    btn_wa.setIconSize(QtCore.QSize(13, 13))
    btn_wa.setCursor(QtCore.Qt.PointingHandCursor)
    btn_wa.setToolTip("WhatsApp: +55 (47) 9.9775-5904")
    btn_wa.clicked.connect(lambda: webbrowser.open("https://wa.me/5547997755904"))

    btn_tg = QtWidgets.QPushButton()
    btn_tg.setObjectName("FooterIconBtn")
    btn_tg.setFixedSize(22, 22)
    btn_tg.setIconSize(QtCore.QSize(13, 13))
    btn_tg.setCursor(QtCore.Qt.PointingHandCursor)
    btn_tg.setToolTip("Telegram (@nickrauen)")
    btn_tg.clicked.connect(lambda: webbrowser.open("https://t.me/nickrauen"))

    f_lay.addWidget(btn_email)
    f_lay.addWidget(btn_wa)
    f_lay.addWidget(btn_tg)
    sb.addPermanentWidget(footer_w)

    def set_status(msg):
        is_dark = getattr(main_window, "current_theme", "dark") == "dark"
        dot_col = getattr(main_window, "current_accent", "#3FB8AF" if is_dark else "#2FA098")
        text_col = "#8B9399" if is_dark else "#5A626A"
        ver_str = f"v{version}" if not str(version).startswith("v") else str(version)
        lbl_left.setText(
            f"<span style='color:{dot_col}; font-size:11px;'>●</span> "
            f"<span style='color:{text_col}; font-size:11.5px;'>{msg} · {tool_name} {ver_str}</span>"
        )

    set_status(status_text)

    return {
        "lbl_left": lbl_left,
        "btn_feedback": btn_feedback,
        "btn_email": btn_email,
        "btn_wa": btn_wa,
        "btn_tg": btn_tg,
        "set_status": set_status,
    }


def update_header_footer_icons(widgets, is_dark=True, accent_color="#3FB8AF"):
    """Updates SVG icon colors and theme-aware logo in header & footer for Dark/Light mode."""
    btn_norm = "#d4d4d8" if is_dark else "#475569"
    btn_act = "#ffffff" if is_dark else "#0F1113"

    if widgets.get("logo_lbl"):
        lpath = widgets.get("logo_dark_path") if is_dark else widgets.get("logo_light_path")
        if lpath and os.path.exists(lpath):
            pix = QtGui.QPixmap(lpath)
            widgets["logo_lbl"].setPixmap(pix.scaled(22, 22, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation))
            widgets["logo_lbl"].setVisible(True)

    if widgets.get("btn_dark"):
        widgets["btn_dark"].setIcon(get_svg_icon("moon", normal_color="#ffffff" if is_dark else "#64748b", active_color="#ffffff", size=14))
        widgets["btn_dark"].setChecked(is_dark)
    if widgets.get("btn_light"):
        widgets["btn_light"].setIcon(get_svg_icon("sun_theme", normal_color="#ffffff" if not is_dark else "#9ca3af", active_color="#ffffff", size=14))
        widgets["btn_light"].setChecked(not is_dark)
    if widgets.get("btn_palette"):
        widgets["btn_palette"].setIcon(get_svg_icon("palette", normal_color=accent_color, active_color="#ffffff", size=15))
    if widgets.get("btn_min"):
        widgets["btn_min"].setIcon(get_svg_icon("minus", normal_color=btn_norm, active_color=btn_act, size=14))
    if widgets.get("btn_max"):
        widgets["btn_max"].setIcon(get_svg_icon("maximize", normal_color=btn_norm, active_color=btn_act, size=13))
    if widgets.get("btn_close"):
        widgets["btn_close"].setIcon(get_svg_icon("close", normal_color=btn_norm, active_color="#ffffff", size=14))
    if widgets.get("btn_feedback"):
        try:
            import flow_feedback_dialog as ffd
            bf = widgets["btn_feedback"]
            win = bf.window()
            lang_code = getattr(win, "current_lang", "pt") if win else "pt"
            bf.setText(ffd.get_feedback_button_label(lang_code))
            bf.setToolTip(ffd.get_feedback_button_tooltip(lang_code))
            ffd.style_footer_feedback_button(bf, is_dark=is_dark, accent=accent_color, compact=False)
        except Exception:
            pass
    if widgets.get("btn_email"):
        widgets["btn_email"].setIcon(get_svg_icon("mail", normal_color="#a1a1aa" if is_dark else "#64748b", active_color=btn_act, size=14))
    if widgets.get("btn_wa"):
        widgets["btn_wa"].setIcon(get_svg_icon("whatsapp", normal_color="#22c55e", active_color="#4ade80", size=14))
    if widgets.get("btn_tg"):
        widgets["btn_tg"].setIcon(get_svg_icon("telegram", normal_color="#229ED9", active_color="#38bdf8", size=14))
