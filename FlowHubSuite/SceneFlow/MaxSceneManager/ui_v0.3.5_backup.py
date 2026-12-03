# -*- coding: utf-8 -*-
"""
Max Scene Manager - Modern UI (Pulze Style)
Interface modular com Quadrantes/Cards para 3ds Max 2024 e Corona Renderer.
"""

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
    from .core import SceneManagerData, MaxSceneTools, apply_scene_setup, matrix_to_list, list_to_matrix, sync_tracked_objects
except ImportError:
    from core import SceneManagerData, MaxSceneTools, apply_scene_setup, matrix_to_list, list_to_matrix, sync_tracked_objects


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
    "check": """<svg viewBox="0 0 24 24"><path d="M9 16.2L4.8 12L3.4 13.4L9 19L21 7L19.6 5.6L9 16.2Z" fill="currentColor"/></svg>""",
    "moon": """<svg viewBox="0 0 24 24"><path d="M12.3 2a10 10 0 0 0-.19 20 10 10 0 0 0 9.89-8.5 1 1 0 0 0-1.12-1.12A7 7 0 0 1 11.62 3.32a1 1 0 0 0-1.12-1.12A10.3 10.3 0 0 0 12.3 2z" fill="currentColor"/></svg>""",
    "sun_theme": """<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="4.5" fill="currentColor"/><rect x="10.75" y="1.5" width="2.5" height="3.5" rx="1.25" fill="currentColor"/><rect x="10.75" y="19" width="2.5" height="3.5" rx="1.25" fill="currentColor"/><rect x="1.5" y="10.75" width="3.5" height="2.5" rx="1.25" fill="currentColor"/><rect x="19" y="10.75" width="3.5" height="2.5" rx="1.25" fill="currentColor"/><g transform="rotate(45 12 12)"><rect x="10.75" y="1.5" width="2.5" height="3.5" rx="1.25" fill="currentColor"/><rect x="10.75" y="19" width="2.5" height="3.5" rx="1.25" fill="currentColor"/><rect x="1.5" y="10.75" width="3.5" height="2.5" rx="1.25" fill="currentColor"/><rect x="19" y="10.75" width="3.5" height="2.5" rx="1.25" fill="currentColor"/></g></svg>""",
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


class CollapsibleCard(QtWidgets.QFrame):
    """Card modular estilizado com cabeçalho recolhível e design minimalista (Estilo Pulze)."""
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
        layout.setContentsMargins(10, 8, 10, 10)
        layout.setSpacing(8)

        # Header
        self.header = QtWidgets.QWidget()
        self.header.setObjectName("CardHeader")
        header_layout = QtWidgets.QHBoxLayout(self.header)
        header_layout.setContentsMargins(6, 4, 6, 4)
        header_layout.setSpacing(6)

        # Ícone do Quadrante (Minimalista Fill Style)
        if icon_name:
            self.icon_lbl = QtWidgets.QLabel()
            pix = get_svg_pixmap(icon_name, color="#6ca5b0", size=15)
            if not pix.isNull():
                self.icon_lbl.setPixmap(pix)
                self.icon_lbl.setFixedSize(16, 16)
                header_layout.addWidget(self.icon_lbl)

        self.title_label = QtWidgets.QLabel(f"<b>{title}</b>")
        self.title_label.setObjectName("CardTitle")
        header_layout.addWidget(self.title_label)
        header_layout.addStretch()

        # Botão Copiar Configurações
        self.btn_copy = QtWidgets.QPushButton()
        self.btn_copy.setObjectName("CardCopyBtn")
        self.btn_copy.setIcon(get_svg_icon("copy", normal_color="#8e8e93", active_color="#6ca5b0", size=20))
        self.btn_copy.setIconSize(QtCore.QSize(13, 13))
        self.btn_copy.setFixedSize(22, 20)
        self.btn_copy.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_copy.setToolTip(f"Copiar configurações de {title} da cena atual")
        self.btn_copy.clicked.connect(self.copy_requested.emit)
        header_layout.addWidget(self.btn_copy)

        # Botão Colar Configurações
        self.btn_paste = QtWidgets.QPushButton()
        self.btn_paste.setObjectName("CardPasteBtn")
        self.btn_paste.setIcon(get_svg_icon("paste", normal_color="#8e8e93", disabled_color="#45454a", active_color="#6ca5b0", size=20))
        self.btn_paste.setIconSize(QtCore.QSize(13, 13))
        self.btn_paste.setFixedSize(22, 20)
        self.btn_paste.setEnabled(False)
        self.btn_paste.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_paste.setToolTip(f"Colar configurações copiadas de {title} nesta cena")
        self.btn_paste.clicked.connect(self.paste_requested.emit)
        header_layout.addWidget(self.btn_paste)

        # Botão Minimizar / Recolher
        self.btn_minimize = QtWidgets.QPushButton()
        self.btn_minimize.setObjectName("CardMinBtn")
        self.btn_minimize.setIcon(get_svg_icon("chevron_down", normal_color="#8e8e93", active_color="#ffffff", size=20))
        self.btn_minimize.setIconSize(QtCore.QSize(12, 12))
        self.btn_minimize.setFixedSize(22, 20)
        self.btn_minimize.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_minimize.setToolTip("Minimizar / Expandir")
        self.btn_minimize.clicked.connect(self.toggle_collapse)
        header_layout.addWidget(self.btn_minimize)

        # Botão Fechar
        self.btn_close = QtWidgets.QPushButton()
        self.btn_close.setObjectName("CardCloseBtn")
        self.btn_close.setIcon(get_svg_icon("close", normal_color="#8e8e93", active_color="#fca5a5", size=20))
        self.btn_close.setIconSize(QtCore.QSize(12, 12))
        self.btn_close.setFixedSize(22, 20)
        self.btn_close.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_close.setToolTip("Fechar este módulo")
        self.btn_close.clicked.connect(self.close_card)
        header_layout.addWidget(self.btn_close)

        # Menu de contexto com botão direito para Copiar e Colar (sem poluir a interface)
        self.header.setContextMenuPolicy(QtCore.Qt.CustomContextMenu)
        self.header.customContextMenuRequested.connect(self.show_card_context_menu)

        layout.addWidget(self.header)

        # Content container
        self.content_widget = QtWidgets.QWidget()
        self.content_layout = QtWidgets.QVBoxLayout(self.content_widget)
        self.content_layout.setContentsMargins(4, 4, 4, 4)
        self.content_layout.setSpacing(6)

        layout.addWidget(self.content_widget)

    def update_theme(self, theme="dark"):
        self.current_theme = theme
        is_dark = (theme == "dark")
        icon_color = "#6ca5b0" if is_dark else "#0e7490"
        btn_normal = "#8e8e93" if is_dark else "#475569"
        btn_active = "#ffffff" if is_dark else "#0e7490"
        disabled_col = "#45454a" if is_dark else "#cbd5e1"

        if hasattr(self, 'icon_lbl') and self.icon_name:
            pix = get_svg_pixmap(self.icon_name, color=icon_color, size=15)
            if not pix.isNull():
                self.icon_lbl.setPixmap(pix)

        self.btn_copy.setIcon(get_svg_icon("copy", normal_color=btn_normal, active_color=icon_color, size=20))
        self.btn_paste.setIcon(get_svg_icon("paste", normal_color=btn_normal, disabled_color=disabled_col, active_color=icon_color, size=20))
        icon_name = "chevron_right" if self.is_collapsed else "chevron_down"
        self.btn_minimize.setIcon(get_svg_icon(icon_name, normal_color=btn_normal, active_color=btn_active, size=20))
        self.btn_close.setIcon(get_svg_icon("close", normal_color=btn_normal, active_color="#ef4444", size=20))

    def show_card_context_menu(self, pos):
        menu = QtWidgets.QMenu(self)
        menu.setObjectName("CardContextMenu")
        act_copy = menu.addAction(f"Copiar Configurações de {self.title_str}")
        act_paste = menu.addAction(f"Colar Configurações em {self.title_str}")
        act_copy.triggered.connect(self.copy_requested.emit)
        act_paste.triggered.connect(self.paste_requested.emit)
        menu.exec_(self.header.mapToGlobal(pos))

    def notify_copied(self):
        accent = "#6ca5b0" if self.current_theme == "dark" else "#0e7490"
        self.title_label.setText(f"<b>{self.title_str}</b>  <span style='color: {accent}; font-size: 10px; font-weight: normal;'>✓ Copiado</span>")
        self.btn_copy.setIcon(get_svg_icon("check", normal_color="#10b981", active_color="#10b981", size=20))
        self.btn_paste.setEnabled(True)
        QtCore.QTimer.singleShot(1400, self.reset_copy_btn)

    def reset_copy_btn(self):
        self.title_label.setText(f"<b>{self.title_str}</b>")
        is_dark = (self.current_theme == "dark")
        btn_normal = "#8e8e93" if is_dark else "#475569"
        accent_color = "#6ca5b0" if is_dark else "#0e7490"
        self.btn_copy.setIcon(get_svg_icon("copy", normal_color=btn_normal, active_color=accent_color, size=20))

    def notify_pasted(self):
        accent = "#6ca5b0" if self.current_theme == "dark" else "#0e7490"
        self.title_label.setText(f"<b>{self.title_str}</b>  <span style='color: {accent}; font-size: 10px; font-weight: normal;'>✓ Colado</span>")
        self.btn_paste.setIcon(get_svg_icon("check", normal_color=accent, active_color=accent, size=20))
        QtCore.QTimer.singleShot(1400, self.reset_paste_btn)

    def reset_paste_btn(self):
        self.title_label.setText(f"<b>{self.title_str}</b>")
        is_dark = (self.current_theme == "dark")
        btn_normal = "#8e8e93" if is_dark else "#475569"
        disabled_col = "#45454a" if is_dark else "#cbd5e1"
        accent_color = "#6ca5b0" if is_dark else "#0e7490"
        self.btn_paste.setIcon(get_svg_icon("paste", normal_color=btn_normal, disabled_color=disabled_col, active_color=accent_color, size=20))

    def toggle_collapse(self):
        self.is_collapsed = not self.is_collapsed
        self.content_widget.setVisible(not self.is_collapsed)
        icon_name = "chevron_right" if self.is_collapsed else "chevron_down"
        is_dark = (self.current_theme == "dark")
        btn_normal = "#8e8e93" if is_dark else "#475569"
        btn_active = "#ffffff" if is_dark else "#0e7490"
        self.btn_minimize.setIcon(get_svg_icon(icon_name, normal_color=btn_normal, active_color=btn_active, size=20))

    def close_card(self):
        self.setVisible(False)
        self.closed.emit()


class BatchRenderDialog(QtWidgets.QDialog):
    """Janela Completa de Batch Render, Captura de Viewport e Exportação do Scene Flow."""
    def __init__(self, scenes_to_render, parent=None):
        super().__init__(parent)
        self.parent_ui = parent
        self.setObjectName("BatchRenderDialog")
        self.setWindowTitle("Batch Render & Export - Scene Flow v0.3.5 BETA")
        self.resize(590, 720)
        self.setMinimumWidth(550)
        self.scenes = scenes_to_render
        self.is_rendering = False
        self.cancel_requested = False

        main_layout = QtWidgets.QVBoxLayout(self)
        main_layout.setSpacing(10)
        main_layout.setContentsMargins(14, 14, 14, 14)

        # 1. CABEÇALHO
        header_layout = QtWidgets.QHBoxLayout()
        header_info = QtWidgets.QVBoxLayout()
        header_info.setSpacing(2)

        lbl_title = QtWidgets.QLabel("🎬 Batch Render & Export")
        lbl_title.setStyleSheet("font-size: 15px; font-weight: 700; color: #38bdf8;")
        header_info.addWidget(lbl_title)

        lbl_sub = QtWidgets.QLabel(f"Configurações em lote para {len(self.scenes)} cena(s) selecionada(s) • Corona Edition")
        lbl_sub.setStyleSheet("font-size: 11px; color: #a1a1aa;")
        header_info.addWidget(lbl_sub)
        header_layout.addLayout(header_info)
        header_layout.addStretch()

        main_layout.addLayout(header_layout)

        # 2. SEÇÃO DE FLUXOS / AÇÕES A EXECUTAR
        group_actions = QtWidgets.QGroupBox("1. Ações a Executar no Batch")
        actions_layout = QtWidgets.QVBoxLayout(group_actions)
        actions_layout.setSpacing(6)

        self.chk_do_render = QtWidgets.QCheckBox("🎬 Renderizar Final (Corona Renderer)")
        self.chk_do_render.setChecked(True)
        self.chk_do_render.setToolTip("Executa o render de produção com o Corona Renderer aplicando os setups de cada cena.")
        actions_layout.addWidget(self.chk_do_render)

        self.chk_do_viewport = QtWidgets.QCheckBox("📸 Salvar Captura da Viewport (Preview Snapshot Rápido)")
        self.chk_do_viewport.setChecked(False)
        self.chk_do_viewport.setToolTip("Gera um print instantâneo da viewport da câmera para cada cena (ideal para aprovação rápida de ângulos sem renderizar).")
        actions_layout.addWidget(self.chk_do_viewport)

        self.chk_do_save_max = QtWidgets.QCheckBox("💾 Salvar Arquivo de Cena do 3ds Max (.max) para Cada Setup")
        self.chk_do_save_max.setChecked(False)
        self.chk_do_save_max.setToolTip("Salva uma cópia independente do arquivo .max da cena com todas as configurações (câmera, sol, layers, etc.) aplicadas.")
        actions_layout.addWidget(self.chk_do_save_max)

        main_layout.addWidget(group_actions)

        # 3. DESTINO E FORMATO DE SAÍDA
        group_output = QtWidgets.QGroupBox("2. Pasta de Saída & Formatos")
        output_layout = QtWidgets.QVBoxLayout(group_output)
        output_layout.setSpacing(8)

        path_row = QtWidgets.QHBoxLayout()
        self.path_edit = QtWidgets.QLineEdit()
        self.path_edit.setPlaceholderText("Selecione a pasta de destino...")

        current_out = str(rt.rendOutputFilename) if rt.rendOutputFilename else ""
        if current_out:
            self.path_edit.setText(os.path.dirname(current_out))
        else:
            self.path_edit.setText(os.path.expanduser("~/Pictures"))

        btn_browse = QtWidgets.QPushButton("Procurar...")
        btn_browse.clicked.connect(self.browse_folder)

        btn_open_folder = QtWidgets.QPushButton("📁 Abrir Pasta")
        btn_open_folder.setToolTip("Abrir pasta de saída no Windows Explorer")
        btn_open_folder.clicked.connect(self.open_output_folder)

        path_row.addWidget(self.path_edit)
        path_row.addWidget(btn_browse)
        path_row.addWidget(btn_open_folder)
        output_layout.addLayout(path_row)

        fmt_row = QtWidgets.QHBoxLayout()
        fmt_row.addWidget(QtWidgets.QLabel("Formato de Imagem do Render:"))
        self.fmt_combo = QtWidgets.QComboBox()
        self.fmt_combo.addItems([".jpg", ".png", ".exr", ".tif"])
        fmt_row.addWidget(self.fmt_combo)
        fmt_row.addStretch()
        output_layout.addLayout(fmt_row)

        main_layout.addWidget(group_output)

        # 4. RESOLUÇÃO / TAMANHO MAIOR DA IMAGEM
        group_res = QtWidgets.QGroupBox("3. Resolução & Tamanho de Saída da Imagem")
        res_layout = QtWidgets.QVBoxLayout(group_res)
        res_layout.setSpacing(6)

        res_row = QtWidgets.QHBoxLayout()
        res_row.addWidget(QtWidgets.QLabel("Escala / Tamanho:"))
        self.combo_res_scale = QtWidgets.QComboBox()
        self.combo_res_scale.addItem("100% (Resolução Original da Cena)", 1.0)
        self.combo_res_scale.addItem("125% (1.25x Maior)", 1.25)
        self.combo_res_scale.addItem("150% (1.5x Maior)", 1.5)
        self.combo_res_scale.addItem("200% (2.0x Maior - Ex: 1080p ➔ 4K UHD)", 2.0)
        self.combo_res_scale.addItem("250% (2.5x Maior)", 2.5)
        self.combo_res_scale.addItem("300% (3.0x Maior)", 3.0)
        self.combo_res_scale.addItem("400% (4.0x Maior - Ex: 8K)", 4.0)
        self.combo_res_scale.addItem("Personalizado (Largura x Altura Fixa)", -1.0)
        self.combo_res_scale.currentIndexChanged.connect(self.on_res_scale_changed)
        res_row.addWidget(self.combo_res_scale)
        res_row.addStretch()
        res_layout.addLayout(res_row)

        # Widget para Resolução Personalizada (oculto por padrão)
        self.custom_res_widget = QtWidgets.QWidget()
        custom_res_layout = QtWidgets.QHBoxLayout(self.custom_res_widget)
        custom_res_layout.setContentsMargins(0, 0, 0, 0)
        custom_res_layout.addWidget(QtWidgets.QLabel("Largura:"))
        self.spin_custom_w = QtWidgets.QSpinBox()
        self.spin_custom_w.setRange(320, 16384)
        self.spin_custom_w.setValue(3840)
        self.spin_custom_w.setSuffix(" px")
        custom_res_layout.addWidget(self.spin_custom_w)

        custom_res_layout.addWidget(QtWidgets.QLabel("Altura:"))
        self.spin_custom_h = QtWidgets.QSpinBox()
        self.spin_custom_h.setRange(240, 16384)
        self.spin_custom_h.setValue(2160)
        self.spin_custom_h.setSuffix(" px")
        custom_res_layout.addWidget(self.spin_custom_h)
        custom_res_layout.addStretch()
        self.custom_res_widget.setVisible(False)
        res_layout.addWidget(self.custom_res_widget)

        self.lbl_res_calc = QtWidgets.QLabel("Escala de 100%: Mantém a resolução exata configurada em cada cena.")
        self.lbl_res_calc.setStyleSheet("font-size: 10.5px; color: #38bdf8; font-style: italic;")
        res_layout.addWidget(self.lbl_res_calc)

        main_layout.addWidget(group_res)

        # 5. LIMITES DO CORONA RENDERER (NOISE, TEMPO, PASSES)
        group_corona = QtWidgets.QGroupBox("4. Configurações do Corona Renderer (Critérios de Parada)")
        corona_layout = QtWidgets.QVBoxLayout(group_corona)
        corona_layout.setSpacing(6)

        # Linha Noise Limit
        noise_row = QtWidgets.QHBoxLayout()
        self.chk_noise = QtWidgets.QCheckBox("Limite de Noise Level (%):")
        self.chk_noise.setChecked(True)
        self.chk_noise.setToolTip("O render finaliza quando o ruído da imagem atingir este valor (valores menores = mais limpo).")
        self.spin_noise = QtWidgets.QDoubleSpinBox()
        self.spin_noise.setRange(0.1, 20.0)
        self.spin_noise.setSingleStep(0.5)
        self.spin_noise.setValue(3.0)
        self.spin_noise.setSuffix(" %")
        self.spin_noise.setToolTip("Recomendado: 2.0% a 3.0% para produção final, 5.0% a 7.0% para testes rápidos.")
        self.chk_noise.toggled.connect(self.spin_noise.setEnabled)
        noise_row.addWidget(self.chk_noise)
        noise_row.addWidget(self.spin_noise)
        noise_row.addStretch()
        corona_layout.addLayout(noise_row)

        # Linha Passes Limit
        passes_row = QtWidgets.QHBoxLayout()
        self.chk_passes = QtWidgets.QCheckBox("Limite de Passes:")
        self.chk_passes.setChecked(False)
        self.chk_passes.setToolTip("O render finaliza após calcular este número de passes.")
        self.spin_passes = QtWidgets.QSpinBox()
        self.spin_passes.setRange(1, 10000)
        self.spin_passes.setSingleStep(10)
        self.spin_passes.setValue(100)
        self.spin_passes.setSuffix(" passes")
        self.spin_passes.setEnabled(False)
        self.chk_passes.toggled.connect(self.spin_passes.setEnabled)
        passes_row.addWidget(self.chk_passes)
        passes_row.addWidget(self.spin_passes)
        passes_row.addStretch()
        corona_layout.addLayout(passes_row)

        # Linha Tempo Limite
        time_row = QtWidgets.QHBoxLayout()
        self.chk_time = QtWidgets.QCheckBox("Limite de Tempo por Cena:")
        self.chk_time.setChecked(False)
        self.chk_time.setToolTip("O render finaliza após transcorrer este tempo máximo por cena.")
        self.spin_time = QtWidgets.QSpinBox()
        self.spin_time.setRange(1, 1440)
        self.spin_time.setSingleStep(5)
        self.spin_time.setValue(15)
        self.spin_time.setSuffix(" minutos")
        self.spin_time.setEnabled(False)
        self.chk_time.toggled.connect(self.spin_time.setEnabled)
        time_row.addWidget(self.chk_time)
        time_row.addWidget(self.spin_time)
        time_row.addStretch()
        corona_layout.addLayout(time_row)

        lbl_corona_hint = QtWidgets.QLabel("* O Corona encerrará o render assim que o primeiro limite ativo for alcançado.")
        lbl_corona_hint.setStyleSheet("font-size: 10px; color: #71717a;")
        corona_layout.addWidget(lbl_corona_hint)

        # Inicializa com as configurações atuais do Corona na cena, se disponível
        self.init_corona_defaults()

        main_layout.addWidget(group_corona)

        # 6. PROGRESSO & STATUS
        self.progress_bar = QtWidgets.QProgressBar()
        self.progress_bar.setValue(0)
        self.progress_bar.setFixedHeight(18)
        main_layout.addWidget(self.progress_bar)

        self.status_lbl = QtWidgets.QLabel(f"Pronto para iniciar. {len(self.scenes)} cena(s) na fila.")
        self.status_lbl.setStyleSheet("font-size: 11px; color: #d4d4d8; font-weight: 500;")
        main_layout.addWidget(self.status_lbl)

        # 7. BOTÕES DE AÇÃO
        btn_layout = QtWidgets.QHBoxLayout()
        self.btn_start = QtWidgets.QPushButton("🚀 INICIAR BATCH")
        self.btn_start.setObjectName("PrimaryBtn")
        self.btn_start.setFixedHeight(38)
        self.btn_start.clicked.connect(self.start_batch_render)

        self.btn_cancel_render = QtWidgets.QPushButton("⛔ Cancelar")
        self.btn_cancel_render.setFixedHeight(38)
        self.btn_cancel_render.setEnabled(False)
        self.btn_cancel_render.clicked.connect(self.request_cancel)

        self.btn_close = QtWidgets.QPushButton("Fechar")
        self.btn_close.setFixedHeight(38)
        self.btn_close.clicked.connect(self.close)

        btn_layout.addWidget(self.btn_start, stretch=3)
        btn_layout.addWidget(self.btn_cancel_render, stretch=2)
        btn_layout.addWidget(self.btn_close, stretch=1)
        main_layout.addLayout(btn_layout)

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
            if scale == 2.0:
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
        self.status_lbl.setText("Cancelamento solicitado. Finalizando cena atual...")
        self.btn_cancel_render.setEnabled(False)

    def closeEvent(self, event):
        if self.is_rendering:
            reply = QtWidgets.QMessageBox.question(
                self, "Confirmar",
                "O processamento em lote ainda está em andamento. Deseja cancelar?",
                QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No
            )
            if reply == QtWidgets.QMessageBox.Yes:
                self.cancel_requested = True
                event.accept()
            else:
                event.ignore()
        else:
            event.accept()

    def ensure_render_helpers(self):
        """Garante que a função de renderização síncrona esteja registrada no MAXScript."""
        mxs_code = """
        global sceneFlowExecuteRender
        fn sceneFlowExecuteRender camNode outPath showVfb =
        (
            rendSaveFile = true
            rendOutputFilename = outPath
            local bmp = undefined
            if camNode != undefined and isValidNode camNode then (
                bmp = render camera:camNode outputFile:outPath vfb:showVfb
            ) else (
                bmp = render outputFile:outPath vfb:showVfb
            )
            if bmp != undefined do (
                try ( save bmp; close bmp ) catch ()
            )
            doesFileExist outPath
        )
        """
        try:
            rt.execute(mxs_code)
        except Exception as e:
            print(f"[Batch] Erro ao registrar render helper: {e}")

    def capture_viewport_safe_frame(self, target_w, target_h, out_file):
        """
        Captura a viewport recortando estritamente dentro do Safe Frame
        (sem bordas pretas, textos ou gizmos de viewport)
        e salva no formato e resolução exatos solicitados.
        """
        temp_raw = ""
        try:
            rt.displaySafeFrames = True
            rt.redrawViews()
            QtWidgets.QApplication.processEvents()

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
            fmt_type = "PNG" if ext == ".png" else "JPG"
            quality = -1 if fmt_type == "PNG" else 95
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

        try:
            for idx, scene in enumerate(self.scenes):
                if self.cancel_requested:
                    self.status_lbl.setText("Operação cancelada pelo usuário.")
                    break

                sname = scene.get("name", f"Cena_{idx+1}")
                cam_name = scene.get("camera", "SemCamera")

                self.status_lbl.setText(f"Processando ({idx+1}/{total}): {sname} [{cam_name}]...")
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
                    vp_ext = fmt.lower() if fmt.lower() in [".jpg", ".jpeg", ".png"] else ".jpg"
                    vp_file_name = f"{max_file_name}_{sname}_{cam_name}_viewport{vp_ext}"
                    for c in '<>:"/\\|?*':
                        vp_file_name = vp_file_name.replace(c, "_")
                    vp_out_path = os.path.join(out_dir, vp_file_name)
                    self.capture_viewport_safe_frame(final_w, final_h, vp_out_path)

                # 4. AÇÃO: Salvar Cena .max
                if do_save_max:
                    self.status_lbl.setText(f"Salvando cena .max ({idx+1}/{total}): {sname} [{cam_name}]...")
                    QtWidgets.QApplication.processEvents()
                    max_save_name = f"{max_file_name}_{sname}_{cam_name}.max"
                    for c in '<>:"/\\|?*':
                        max_save_name = max_save_name.replace(c, "_")
                    max_save_path = os.path.join(out_dir, max_save_name)
                    try:
                        rt.saveMaxFile(max_save_path, clearNeedSaveFlag=False, useNewFile=False, quiet=True)
                    except Exception as e:
                        print(f"[Batch] Erro ao salvar arquivo .max: {e}")

                # 5. AÇÃO: Renderizar Final com Corona (Síncrono / Sequencial)
                if do_render:
                    self.status_lbl.setText(f"Renderizando ({idx+1}/{total}): {sname} [{cam_name}] ({final_w}x{final_h})...")
                    QtWidgets.QApplication.processEvents()

                    render_file_name = f"{max_file_name}_{sname}_{cam_name}{fmt}"
                    for c in '<>:"/\\|?*':
                        render_file_name = render_file_name.replace(c, "_")
                    render_out_path = os.path.join(out_dir, render_file_name)

                    cam_node = rt.getNodeByName(cam_name) if (cam_name and cam_name != "SemCamera") else None

                    # Executa render síncrono e bloqueante nativo do 3ds Max
                    try:
                        rendered_ok = rt.sceneFlowExecuteRender(cam_node, render_out_path, True)
                        if not rendered_ok:
                            print(f"[BatchRender] Aviso: Render concluído mas arquivo não encontrado para {sname}")
                    except Exception as e:
                        print(f"[BatchRender] Erro ao renderizar {sname}: {e}")

                self.progress_bar.setValue(idx + 1)
                QtWidgets.QApplication.processEvents()
                QtWidgets.QApplication.processEvents()

            if not self.cancel_requested:
                self.status_lbl.setText("✅ Batch concluído com sucesso!")
                QtWidgets.QMessageBox.information(
                    self, "Concluído",
                    f"Processamento em lote finalizado com sucesso!\n"
                    f"{total} cena(s) processadas na pasta:\n{out_dir}"
                )

        finally:
            # Restaura limites originais do Corona
            if do_render and is_corona and orig_corona:
                try:
                    corona_renderer.progressive_passLimit = orig_corona["passLimit"]
                    corona_renderer.progressive_timeLimit = orig_corona["timeLimit"]
                    corona_renderer.adaptivity_targetError = orig_corona["targetError"]
                except Exception as e:
                    print(f"[Batch] Erro ao restaurar limites do Corona: {e}")

            self.is_rendering = False
            self.btn_start.setEnabled(True)
            self.btn_cancel_render.setEnabled(False)


class PulzeSceneManagerUI(QtWidgets.QMainWindow):
    """Janela Principal do Scene Manager estilo Pulze."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("PulzeSceneManagerWindow")
        self.setWindowTitle("Scene Flow v0.3.5 BETA - Corona Edition")
        self.resize(1200, 820)
        self.setMinimumSize(880, 620)

        # Ícone da Janela
        icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "scene_flow_logo.png")
        if os.path.exists(icon_path):
            self.setWindowIcon(QtGui.QIcon(icon_path))

        # Variáveis de Estado
        self.data = SceneManagerData.load()
        self.current_scene = None
        self.is_updating_ui = False
        self.aspect_locked = True
        self.current_aspect_ratio = 16.0 / 9.0
        self.quadrant_clipboard = {}
        self.current_theme = self.data.get("theme", "dark")

        self.setup_ui()
        self.setup_footer_info()
        self.apply_theme(self.current_theme)
        self.populate_scenes()

        # Status Bar Mensagem Inicial
        if self.statusBar():
            self.statusBar().showMessage("● Scene Flow v0.3.5 BETA - Pronto | Corona Edition")

    def setup_footer_info(self):
        """Configura o rodapé com informações horizontais do autor (Nick Rauen, 2026, email, telefone)."""
        if not self.statusBar():
            return

        self.footer_widget = QtWidgets.QWidget()
        self.footer_widget.setObjectName("FooterWidget")
        footer_layout = QtWidgets.QHBoxLayout(self.footer_widget)
        footer_layout.setContentsMargins(0, 0, 8, 0)
        footer_layout.setSpacing(12)
        footer_layout.setAlignment(QtCore.Qt.AlignVCenter)

        # Informação 1: Nome do Autor e Ano
        self.lbl_footer_author = QtWidgets.QLabel("Nick Rauen (2026)")
        self.lbl_footer_author.setObjectName("FooterAuthor")
        self.lbl_footer_author.setToolTip("Desenvolvido por Nick Rauen (2026)")

        # Divisor 1
        self.lbl_footer_sep1 = QtWidgets.QLabel("•")
        self.lbl_footer_sep1.setObjectName("FooterSep")

        # Informação 2: Email (selecionável por mouse)
        self.lbl_footer_email = QtWidgets.QLabel("✉ nicolaurauen@gmail.com")
        self.lbl_footer_email.setObjectName("FooterEmail")
        self.lbl_footer_email.setTextInteractionFlags(QtCore.Qt.TextSelectableByMouse)
        self.lbl_footer_email.setToolTip("Email: nicolaurauen@gmail.com (selecione para copiar)")

        # Divisor 2
        self.lbl_footer_sep2 = QtWidgets.QLabel("•")
        self.lbl_footer_sep2.setObjectName("FooterSep")

        # Informação 3: Telefone / WhatsApp (selecionável por mouse)
        self.lbl_footer_phone = QtWidgets.QLabel("📱 +55 (47) 9.9775-5904")
        self.lbl_footer_phone.setObjectName("FooterPhone")
        self.lbl_footer_phone.setTextInteractionFlags(QtCore.Qt.TextSelectableByMouse)
        self.lbl_footer_phone.setToolTip("WhatsApp / Telefone: +55 (47) 9.9775-5904 (selecione para copiar)")

        footer_layout.addWidget(self.lbl_footer_author)
        footer_layout.addWidget(self.lbl_footer_sep1)
        footer_layout.addWidget(self.lbl_footer_email)
        footer_layout.addWidget(self.lbl_footer_sep2)
        footer_layout.addWidget(self.lbl_footer_phone)

        self.statusBar().addPermanentWidget(self.footer_widget)

    def apply_theme(self, theme_name):
        """Alterna a interface entre Modo Escuro e Modo Claro e persiste nas preferências."""
        if theme_name not in ("dark", "light"):
            theme_name = "dark"
        self.current_theme = theme_name
        self.data["theme"] = theme_name
        SceneManagerData.save(self.data)

        is_dark = (theme_name == "dark")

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
            self.setStyleSheet(self.get_dark_stylesheet())
        else:
            self.setStyleSheet(self.get_light_stylesheet())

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

        # Atualiza os ícones do restante da interface
        self.update_theme_icons(theme_name)

    def update_theme_icons(self, theme_name):
        """Atualiza dinamicamente as cores de todos os ícones SVG conforme o tema ativo para manter contraste impecável."""
        is_dark = (theme_name == "dark")
        btn_normal = "#d4d4d8" if is_dark else "#475569"
        btn_active = "#ffffff" if is_dark else "#0e7490"
        accent_color = "#6ca5b0" if is_dark else "#0e7490"
        danger_active = "#fca5a5" if is_dark else "#ef4444"

        # Logotipo Oficial Scene Flow no Cabeçalho
        if hasattr(self, "header_logo_lbl"):
            assets_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
            logo_name = "scene_flow_icon_teal.png" if is_dark else "scene_flow_icon_light.png"
            logo_path = os.path.join(assets_dir, logo_name)
            if os.path.exists(logo_path):
                pix = QtGui.QPixmap(logo_path)
                self.header_logo_lbl.setPixmap(pix.scaled(30, 30, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation))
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

        # Botões de Cenas (painel esquerdo)
        if hasattr(self, "btn_dup_scene"):
            self.btn_dup_scene.setIcon(get_svg_icon("duplicate", normal_color=btn_normal, active_color=btn_active, size=18))
        if hasattr(self, "btn_del_scene"):
            self.btn_del_scene.setIcon(get_svg_icon("trash", normal_color=btn_normal, active_color=danger_active, size=18))

        # Módulos no Topo
        if hasattr(self, "module_toggle_buttons"):
            for mod_id, btn in self.module_toggle_buttons.items():
                mod_normal = "#9ca3af" if is_dark else "#64748b"
                mod_active = "#6ca5b0" if is_dark else "#0e7490"
                btn.setIcon(get_svg_icon(mod_id, normal_color=mod_normal, active_color=mod_active, size=18))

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

    def get_dark_stylesheet(self):
        """Retorna folha de estilo para o Modo Escuro."""
        return """
            QMainWindow {
                background-color: #252528;
                color: #e4e4e7;
                font-family: 'Segoe UI', 'Inter', -apple-system, Roboto, 'Helvetica Neue', Arial, sans-serif;
                font-size: 11.5px;
            }
            QWidget {
                color: #e4e4e7;
                font-family: 'Segoe UI', 'Inter', -apple-system, Roboto, 'Helvetica Neue', Arial, sans-serif;
            }

            /* CABEÇALHO */
            #HeaderFrame {
                background-color: #252528;
                border-bottom: 1px solid #333338;
                border-radius: 0px;
            }
            #AppTitleLabel {
                color: #f5f5f7;
                font-size: 13.5px;
                font-weight: 700;
                letter-spacing: 0.5px;
            }
            #AppVerLabel {
                color: #8e8e93;
                font-size: 11.5px;
                font-weight: 400;
            }

            /* BOTÕES DE TEMA */
            #ThemeFrame {
                background-color: #202023;
                border: 1px solid #35353a;
                border-radius: 5px;
            }
            #ThemeBtnDark, #ThemeBtnLight {
                background-color: transparent;
                border: 1px solid transparent;
                border-radius: 4px;
                color: #9ca3af;
                font-size: 11px;
                font-weight: 500;
                padding: 4px 10px;
            }
            #ThemeBtnDark:hover, #ThemeBtnLight:hover {
                background-color: #2c2c31;
                color: #ffffff;
            }
            #ThemeBtnDark:checked, #ThemeBtnLight:checked {
                background-color: #3b5b63;
                border: 1px solid #549aa6;
                color: #ffffff;
                font-weight: 600;
            }

            /* BARRA DE MÓDULOS NO TOPO */
            #TopModulesBar {
                background-color: #28282b;
                border: 1px solid #35353a;
                border-radius: 4px;
            }
            #TopModulesLabel {
                color: #ffffff;
                font-size: 11.5px;
                font-weight: 600;
                margin-left: 4px;
                margin-right: 12px;
            }
            QPushButton[is_mod_btn="true"] {
                background-color: transparent;
                border: none;
                border-right: 1px solid #38383f;
                border-bottom: 2px solid transparent;
                border-radius: 0px;
                color: #d1d5db;
                font-size: 11.5px;
                font-weight: 500;
                padding: 5px 14px;
            }
            QPushButton[is_mod_btn="true"]:checked {
                color: #6ca5b0;
                border-bottom: 2px solid #549aa6;
                font-weight: 600;
            }
            QPushButton[is_mod_btn="true"]:hover {
                color: #ffffff;
            }
            #ShowAllBtn {
                background: transparent;
                border: none;
                color: #6ca5b0;
                font-size: 11px;
                font-weight: 600;
                padding: 4px 8px;
            }
            #ShowAllBtn:hover {
                color: #ffffff;
            }

            /* PAINEL DA ESQUERDA */
            #LeftPanel {
                background-color: #2e2e32;
                border: 1px solid #38383e;
                border-radius: 6px;
            }
            #ScenesHeaderLabel {
                color: #ffffff;
                font-size: 12.5px;
                font-weight: 700;
            }
            #AutoCamsBtn {
                background-color: #31444b;
                border: 1px solid #4a6c76;
                border-radius: 4px;
                color: #e5f2f5;
                font-weight: 600;
                font-size: 11px;
                letter-spacing: 0.3px;
            }
            #AutoCamsBtn:hover {
                background-color: #3d5861;
                border-color: #5ea2ad;
                color: #ffffff;
            }
            #AutoCamsBtn:pressed {
                background-color: #27373d;
            }
            #AutoSyncBox {
                background-color: #242427;
                border: 1px solid #35353a;
                border-radius: 4px;
            }
            #AutoSyncCheck {
                color: #6ca5b0;
                font-weight: 600;
                font-size: 11px;
            }
            #AutoSyncHint {
                color: #8e8e93;
                font-size: 9.5px;
                margin-left: 22px;
            }
            #BatchBtn {
                background-color: #2c2c31;
                border: 1px solid #3c3c44;
                border-radius: 4px;
                color: #e4e4e7;
                font-weight: 600;
                font-size: 11px;
            }
            #BatchBtn:hover {
                background-color: #383840;
                border-color: #5ea2ad;
                color: #ffffff;
            }

            /* CARDS / QUADRANTES */
            #SceneConfigTitle {
                color: #f0f0f0;
                font-size: 13px;
                font-weight: 600;
                padding: 4px 6px;
            }
            #CardFrame {
                background-color: #2e2e32;
                border: 1px solid #3a3a40;
                border-radius: 6px;
            }
            #CardHeader {
                background-color: #262629;
                border-top-left-radius: 5px;
                border-top-right-radius: 5px;
                border-bottom: 1px solid #333338;
                padding: 4px 6px;
            }
            #CardTitle {
                color: #f0f0f0;
                font-size: 12px;
                font-weight: 700;
                letter-spacing: 0.3px;
            }
            #CardCopyBtn, #CardPasteBtn, #CardMinBtn, #CardCloseBtn {
                background-color: transparent;
                border: none;
                border-radius: 3px;
                color: #8e8e93;
                font-size: 11px;
                font-weight: normal;
                padding: 1px;
                margin: 0px 1px;
            }
            #CardCopyBtn:hover, #CardPasteBtn:hover {
                background-color: rgba(255, 255, 255, 0.08);
                color: #6ca5b0;
            }
            #CardPasteBtn:disabled {
                color: #4a4a50;
                background-color: transparent;
            }
            #CardMinBtn:hover {
                background-color: rgba(255, 255, 255, 0.08);
                color: #ffffff;
            }
            #CardCloseBtn:hover {
                background-color: rgba(239, 68, 68, 0.25);
                color: #fca5a5;
            }
            #CamInfoLabel {
                color: #8e8e93;
                font-size: 11px;
            }
            #EnvMapLabel {
                color: #a1a1aa;
            }
            #PresetCategoryLabel {
                color: #8e8e93;
                font-size: 10.5px;
                font-weight: 600;
                min-width: 65px;
            }
            #PresetBtn {
                background-color: #27272a;
                border: 1px solid #3c3c44;
                border-radius: 3px;
                color: #d4d4d8;
                font-size: 10.5px;
                font-weight: 500;
                padding: 3px 6px;
            }
            #PresetBtn:hover {
                background-color: #383840;
                border-color: #5ea2ad;
                color: #ffffff;
            }

            /* LISTAS & TABELAS */
            QListWidget, QTableWidget, QTreeWidget {
                background-color: #242427;
                border: 1px solid #35353b;
                border-radius: 4px;
                color: #e0e0e0;
                selection-background-color: #273438;
                selection-color: #6ca5b0;
                outline: none;
                font-size: 11.5px;
            }
            QListWidget::item {
                padding: 7px 8px;
                border-bottom: 1px solid #2c2c30;
                border-radius: 2px;
                margin: 1px 2px;
                color: #d1d5db;
            }
            QListWidget::item:hover {
                background-color: #2b2b2f;
                color: #ffffff;
            }
            QListWidget::item:selected {
                background-color: #273438;
                color: #6ca5b0;
                font-weight: 600;
                border-bottom: 1px solid #4a6f76;
            }
            QTreeWidget::item {
                padding: 3px 4px;
            }
            QTreeWidget::item:hover {
                background-color: #2b2b2f;
            }
            QTreeWidget::item:selected {
                background-color: #273438;
                color: #6ca5b0;
            }
            QHeaderView::section {
                background-color: #26262a;
                color: #9ca3af;
                padding: 4px 6px;
                border: 1px solid #35353b;
                font-weight: 600;
                font-size: 10.5px;
            }

            /* BOTÕES */
            QPushButton {
                background-color: #2e2e33;
                border: 1px solid #3c3c44;
                border-radius: 4px;
                padding: 4px 10px;
                color: #e4e4e7;
                font-weight: 500;
                font-size: 11px;
            }
            QPushButton:hover {
                background-color: #383840;
                border-color: #4f4f5a;
                color: #ffffff;
            }
            QPushButton:pressed {
                background-color: #1f1f23;
            }
            #PrimaryBtn {
                background-color: #3b5b63;
                border: 1px solid #518a93;
                color: #ffffff;
                font-weight: 600;
            }
            #PrimaryBtn:hover {
                background-color: #476d77;
                border-color: #6598a0;
            }
            #SelectCamBtn {
                background-color: #273338;
                border: 1px solid #3e555e;
                color: #6ca5b0;
                font-weight: 600;
                font-size: 11px;
                border-radius: 4px;
            }
            #SelectCamBtn:hover {
                background-color: #3b5b63;
                border-color: #518a93;
                color: #ffffff;
            }
            #LockBtn, #LockCamBtn {
                font-size: 12px;
                border-radius: 4px;
                padding: 0px;
                margin: 0px;
                text-align: center;
            }
            #LockBtn[locked="true"], #LockCamBtn[locked="true"] {
                background-color: #3b5b63;
                border: 1px solid #518a93;
                color: #ffffff;
            }
            #LockBtn[locked="false"], #LockCamBtn[locked="false"] {
                background-color: #27272c;
                border: 1px solid #3a3a40;
                color: #71717a;
            }

            /* INPUTS & COMBOS */
            QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox {
                background-color: #222225;
                border: 1px solid #38383e;
                border-radius: 4px;
                padding: 3px 6px;
                color: #f4f4f5;
                font-size: 11px;
            }
            QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {
                border: 1px solid #549aa6;
            }
            QComboBox::drop-down {
                border: none;
                width: 18px;
            }

            /* CHECKBOXES */
            QCheckBox {
                spacing: 6px;
                font-size: 11px;
                color: #e4e4e7;
            }
            QCheckBox::indicator {
                width: 14px;
                height: 14px;
                border-radius: 3px;
                border: 1px solid #4a4a54;
                background-color: #222225;
            }
            QCheckBox::indicator:hover {
                border-color: #549aa6;
            }
            QCheckBox::indicator:checked {
                background-color: #4a727c;
                border-color: #5ea2ad;
            }

            /* SCROLLBARS */
            QScrollBar:vertical {
                background: #1e1e20;
                width: 6px;
                margin: 0px;
            }
            QScrollBar::handle:vertical {
                background: #35353d;
                min-height: 20px;
                border-radius: 3px;
            }
            QScrollBar::handle:vertical:hover {
                background: #4a4a56;
            }
            QScrollBar:horizontal {
                background: #1e1e20;
                height: 6px;
                margin: 0px;
            }
            QScrollBar::handle:horizontal {
                background: #35353d;
                min-width: 20px;
                border-radius: 3px;
            }
            QScrollBar::handle:horizontal:hover {
                background: #4a4a56;
            }

            /* MENU DE CONTEXTO */
            QMenu {
                background-color: #27272a;
                border: 1px solid #3c3c42;
                color: #e0e0e0;
                padding: 4px;
            }
            QMenu::item {
                padding: 5px 18px;
                border-radius: 3px;
                font-size: 11px;
            }
            QMenu::item:selected {
                background-color: #3b5b63;
                color: #ffffff;
            }

            /* RODAPÉ INFORMATIVO */
            #FooterAuthor {
                color: #d1d5db;
                font-weight: 600;
                font-size: 11px;
            }
            #FooterSep {
                color: #52525b;
                font-size: 10px;
            }
            #FooterEmail, #FooterPhone {
                color: #9ca3af;
                font-size: 11px;
            }
            #FooterEmail:hover, #FooterPhone:hover {
                color: #6ca5b0;
            }
        """

    def get_light_stylesheet(self):
        """Retorna folha de estilo profissional para o Modo Claro."""
        return """
            QMainWindow {
                background-color: #f1f3f5;
                color: #1e293b;
                font-family: 'Segoe UI', 'Inter', -apple-system, Roboto, 'Helvetica Neue', Arial, sans-serif;
                font-size: 11.5px;
            }
            QWidget {
                color: #1e293b;
                font-family: 'Segoe UI', 'Inter', -apple-system, Roboto, 'Helvetica Neue', Arial, sans-serif;
            }

            /* CABEÇALHO */
            #HeaderFrame {
                background-color: #ffffff;
                border-bottom: 1px solid #e2e8f0;
                border-radius: 0px;
            }
            #AppTitleLabel {
                color: #0f172a;
                font-size: 13.5px;
                font-weight: 700;
                letter-spacing: 0.5px;
            }
            #AppVerLabel {
                color: #64748b;
                font-size: 11.5px;
                font-weight: 400;
            }

            /* BOTÕES DE TEMA */
            #ThemeFrame {
                background-color: #f1f5f9;
                border: 1px solid #cbd5e1;
                border-radius: 5px;
            }
            #ThemeBtnDark, #ThemeBtnLight {
                background-color: transparent;
                border: 1px solid transparent;
                border-radius: 4px;
                color: #64748b;
                font-size: 11px;
                font-weight: 500;
                padding: 4px 10px;
            }
            #ThemeBtnDark:hover, #ThemeBtnLight:hover {
                background-color: #e2e8f0;
                color: #0f172a;
            }
            #ThemeBtnDark:checked, #ThemeBtnLight:checked {
                background-color: #0e7490;
                border: 1px solid #0891b2;
                color: #ffffff;
                font-weight: 600;
            }

            /* BARRA DE MÓDULOS NO TOPO */
            #TopModulesBar {
                background-color: #ffffff;
                border: 1px solid #e2e8f0;
                border-radius: 4px;
            }
            #TopModulesLabel {
                color: #0f172a;
                font-size: 11.5px;
                font-weight: 600;
                margin-left: 4px;
                margin-right: 12px;
            }
            QPushButton[is_mod_btn="true"] {
                background-color: transparent;
                border: none;
                border-right: 1px solid #e2e8f0;
                border-bottom: 2px solid transparent;
                border-radius: 0px;
                color: #475569;
                font-size: 11.5px;
                font-weight: 500;
                padding: 5px 14px;
            }
            QPushButton[is_mod_btn="true"]:checked {
                color: #0e7490;
                border-bottom: 2px solid #0e7490;
                font-weight: 600;
            }
            QPushButton[is_mod_btn="true"]:hover {
                color: #0f172a;
            }
            #ShowAllBtn {
                background: transparent;
                border: none;
                color: #0e7490;
                font-size: 11px;
                font-weight: 600;
                padding: 4px 8px;
            }
            #ShowAllBtn:hover {
                color: #0891b2;
            }

            /* PAINEL DA ESQUERDA */
            #LeftPanel {
                background-color: #ffffff;
                border: 1px solid #e2e8f0;
                border-radius: 6px;
            }
            #ScenesHeaderLabel {
                color: #0f172a;
                font-size: 12.5px;
                font-weight: 700;
            }
            #AutoCamsBtn {
                background-color: #e0f2fe;
                border: 1px solid #7dd3fc;
                border-radius: 4px;
                color: #0369a1;
                font-weight: 600;
                font-size: 11px;
                letter-spacing: 0.3px;
            }
            #AutoCamsBtn:hover {
                background-color: #bae6fd;
                border-color: #38bdf8;
                color: #0284c7;
            }
            #AutoCamsBtn:pressed {
                background-color: #7dd3fc;
            }
            #AutoSyncBox {
                background-color: #f8fafc;
                border: 1px solid #e2e8f0;
                border-radius: 4px;
            }
            #AutoSyncCheck {
                color: #0e7490;
                font-weight: 600;
                font-size: 11px;
            }
            #AutoSyncHint {
                color: #64748b;
                font-size: 9.5px;
                margin-left: 22px;
            }
            #BatchBtn {
                background-color: #ffffff;
                border: 1px solid #cbd5e1;
                border-radius: 4px;
                color: #1e293b;
                font-weight: 600;
                font-size: 11px;
            }
            #BatchBtn:hover {
                background-color: #f1f5f9;
                border-color: #0e7490;
                color: #0e7490;
            }

            /* CARDS / QUADRANTES */
            #SceneConfigTitle {
                color: #0f172a;
                font-size: 13px;
                font-weight: 600;
                padding: 4px 6px;
            }
            #CardFrame {
                background-color: #ffffff;
                border: 1px solid #e2e8f0;
                border-radius: 6px;
            }
            #CardHeader {
                background-color: #f8fafc;
                border-top-left-radius: 5px;
                border-top-right-radius: 5px;
                border-bottom: 1px solid #e2e8f0;
                padding: 4px 6px;
            }
            #CardTitle {
                color: #0f172a;
                font-size: 12px;
                font-weight: 700;
                letter-spacing: 0.3px;
            }
            #CardCopyBtn, #CardPasteBtn, #CardMinBtn, #CardCloseBtn {
                background-color: transparent;
                border: none;
                border-radius: 3px;
                color: #64748b;
                font-size: 11px;
                font-weight: normal;
                padding: 1px;
                margin: 0px 1px;
            }
            #CardCopyBtn:hover, #CardPasteBtn:hover {
                background-color: rgba(0, 0, 0, 0.05);
                color: #0e7490;
            }
            #CardPasteBtn:disabled {
                color: #cbd5e1;
                background-color: transparent;
            }
            #CardMinBtn:hover {
                background-color: rgba(0, 0, 0, 0.05);
                color: #0f172a;
            }
            #CardCloseBtn:hover {
                background-color: rgba(239, 68, 68, 0.15);
                color: #ef4444;
            }
            #CamInfoLabel {
                color: #64748b;
                font-size: 11px;
            }
            #EnvMapLabel {
                color: #475569;
            }
            #PresetCategoryLabel {
                color: #64748b;
                font-size: 10.5px;
                font-weight: 600;
                min-width: 65px;
            }
            #PresetBtn {
                background-color: #ffffff;
                border: 1px solid #cbd5e1;
                border-radius: 3px;
                color: #334155;
                font-size: 10.5px;
                font-weight: 500;
                padding: 3px 6px;
            }
            #PresetBtn:hover {
                background-color: #f1f5f9;
                border-color: #0e7490;
                color: #0e7490;
            }

            /* LISTAS & TABELAS */
            QListWidget, QTableWidget, QTreeWidget {
                background-color: #ffffff;
                border: 1px solid #cbd5e1;
                border-radius: 4px;
                color: #1e293b;
                selection-background-color: #e0f2fe;
                selection-color: #0369a1;
                outline: none;
                font-size: 11.5px;
            }
            QListWidget::item {
                padding: 7px 8px;
                border-bottom: 1px solid #f1f5f9;
                border-radius: 2px;
                margin: 1px 2px;
                color: #334155;
            }
            QListWidget::item:hover {
                background-color: #f8fafc;
                color: #0f172a;
            }
            QListWidget::item:selected {
                background-color: #e0f2fe;
                color: #0369a1;
                font-weight: 600;
                border-bottom: 1px solid #7dd3fc;
            }
            QTreeWidget::item {
                padding: 3px 4px;
            }
            QTreeWidget::item:hover {
                background-color: #f8fafc;
            }
            QTreeWidget::item:selected {
                background-color: #e0f2fe;
                color: #0369a1;
            }
            QHeaderView::section {
                background-color: #f8fafc;
                color: #475569;
                padding: 4px 6px;
                border: 1px solid #e2e8f0;
                font-weight: 600;
                font-size: 10.5px;
            }

            /* BOTÕES */
            QPushButton {
                background-color: #ffffff;
                border: 1px solid #cbd5e1;
                border-radius: 4px;
                padding: 4px 10px;
                color: #1e293b;
                font-weight: 500;
                font-size: 11px;
            }
            QPushButton:hover {
                background-color: #f8fafc;
                border-color: #94a3b8;
                color: #0f172a;
            }
            QPushButton:pressed {
                background-color: #e2e8f0;
            }
            #PrimaryBtn {
                background-color: #0e7490;
                border: 1px solid #0891b2;
                color: #ffffff;
                font-weight: 600;
            }
            #PrimaryBtn:hover {
                background-color: #155e75;
                border-color: #0e7490;
            }
            #SelectCamBtn {
                background-color: #e0f2fe;
                border: 1px solid #7dd3fc;
                color: #0369a1;
                font-weight: 600;
                font-size: 11px;
                border-radius: 4px;
            }
            #SelectCamBtn:hover {
                background-color: #0e7490;
                border-color: #0891b2;
                color: #ffffff;
            }
            #LockBtn, #LockCamBtn {
                font-size: 12px;
                border-radius: 4px;
                padding: 0px;
                margin: 0px;
                text-align: center;
            }
            #LockBtn[locked="true"], #LockCamBtn[locked="true"] {
                background-color: #0e7490;
                border: 1px solid #0891b2;
                color: #ffffff;
            }
            #LockBtn[locked="false"], #LockCamBtn[locked="false"] {
                background-color: #f1f5f9;
                border: 1px solid #cbd5e1;
                color: #94a3b8;
            }

            /* INPUTS & COMBOS */
            QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox {
                background-color: #ffffff;
                border: 1px solid #cbd5e1;
                border-radius: 4px;
                padding: 3px 6px;
                color: #0f172a;
                font-size: 11px;
            }
            QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {
                border: 1px solid #0e7490;
            }
            QComboBox::drop-down {
                border: none;
                width: 18px;
            }

            /* CHECKBOXES */
            QCheckBox {
                spacing: 6px;
                font-size: 11px;
                color: #1e293b;
            }
            QCheckBox::indicator {
                width: 14px;
                height: 14px;
                border-radius: 3px;
                border: 1px solid #94a3b8;
                background-color: #ffffff;
            }
            QCheckBox::indicator:hover {
                border-color: #0e7490;
            }
            QCheckBox::indicator:checked {
                background-color: #0e7490;
                border-color: #0891b2;
            }

            /* SCROLLBARS */
            QScrollBar:vertical {
                background: #f1f3f5;
                width: 6px;
                margin: 0px;
            }
            QScrollBar::handle:vertical {
                background: #cbd5e1;
                min-height: 20px;
                border-radius: 3px;
            }
            QScrollBar::handle:vertical:hover {
                background: #94a3b8;
            }
            QScrollBar:horizontal {
                background: #f1f3f5;
                height: 6px;
                margin: 0px;
            }
            QScrollBar::handle:horizontal {
                background: #cbd5e1;
                min-width: 20px;
                border-radius: 3px;
            }
            QScrollBar::handle:horizontal:hover {
                background: #94a3b8;
            }

            /* MENU DE CONTEXTO */
            QMenu {
                background-color: #ffffff;
                border: 1px solid #cbd5e1;
                color: #1e293b;
                padding: 4px;
            }
            QMenu::item {
                padding: 5px 18px;
                border-radius: 3px;
                font-size: 11px;
            }
            QMenu::item:selected {
                background-color: #e0f2fe;
                color: #0369a1;
            }

            /* RODAPÉ INFORMATIVO */
            #FooterAuthor {
                color: #1e293b;
                font-weight: 600;
                font-size: 11px;
            }
            #FooterSep {
                color: #cbd5e1;
                font-size: 10px;
            }
            #FooterEmail, #FooterPhone {
                color: #475569;
                font-size: 11px;
            }
            #FooterEmail:hover, #FooterPhone:hover {
                color: #0e7490;
            }
        """

    def setup_ui(self):
        main_widget = QtWidgets.QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QtWidgets.QVBoxLayout(main_widget)
        main_layout.setContentsMargins(8, 8, 8, 8)
        main_layout.setSpacing(8)

        # SPLITTER: Painel de Cenas (Esquerda) e Painel de Quadrantes (Direita)
        splitter = QtWidgets.QSplitter(QtCore.Qt.Horizontal)

        # -------------------------------------------------------------
        # PAINEL DA ESQUERDA: LISTA DE CENAS & BATCH RENDER
        # -------------------------------------------------------------
        left_panel = QtWidgets.QWidget()
        left_layout = QtWidgets.QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(8)

        # Header Cenas
        scenes_header = QtWidgets.QHBoxLayout()
        lbl_scenes = QtWidgets.QLabel("<b>Cenas / Setups</b>")
        lbl_scenes.setObjectName("ScenesHeaderLabel")
        scenes_header.addWidget(lbl_scenes)
        scenes_header.addStretch()

        btn_add_scene = QtWidgets.QPushButton("+ Nova")
        btn_add_scene.setToolTip("Adicionar nova cena capturando o estado atual do 3ds Max")
        btn_add_scene.clicked.connect(self.add_new_scene)

        self.btn_dup_scene = QtWidgets.QPushButton()
        self.btn_dup_scene.setIcon(get_svg_icon("duplicate", normal_color="#d4d4d8", active_color="#ffffff", size=18))
        self.btn_dup_scene.setIconSize(QtCore.QSize(13, 13))
        self.btn_dup_scene.setFixedSize(26, 24)
        self.btn_dup_scene.setToolTip("Duplicar a cena selecionada")
        self.btn_dup_scene.clicked.connect(self.duplicate_scene)

        self.btn_del_scene = QtWidgets.QPushButton()
        self.btn_del_scene.setIcon(get_svg_icon("trash", normal_color="#d4d4d8", active_color="#fca5a5", size=18))
        self.btn_del_scene.setIconSize(QtCore.QSize(13, 13))
        self.btn_del_scene.setFixedSize(26, 24)
        self.btn_del_scene.setToolTip("Excluir cena selecionada")
        self.btn_del_scene.clicked.connect(self.delete_scene)

        scenes_header.addWidget(btn_add_scene)
        scenes_header.addWidget(self.btn_dup_scene)
        scenes_header.addWidget(self.btn_del_scene)
        left_layout.addLayout(scenes_header)

        # BOTÃO EM DESTAQUE: CRIAR CENAS DE TODAS AS CÂMERAS DA CENA
        btn_auto_cams = QtWidgets.QPushButton("CRIAR CENAS DE TODAS AS CÂMERAS")
        btn_auto_cams.setObjectName("AutoCamsBtn")
        btn_auto_cams.setFixedHeight(32)
        btn_auto_cams.setToolTip("Escaneia todas as câmeras da cena (CoronaCamera, PhysicalCamera, etc.) e cria uma cena pronta para cada uma!")
        btn_auto_cams.clicked.connect(self.create_scenes_from_all_cameras)
        left_layout.addWidget(btn_auto_cams)

        # Lista de Cenas
        self.scene_list = QtWidgets.QListWidget()
        self.scene_list.currentRowChanged.connect(self.on_scene_selected)
        self.scene_list.itemDoubleClicked.connect(self.apply_current_scene)
        left_layout.addWidget(self.scene_list)

        # CONTAINER DE AUTO-SINCRONIZAÇÃO (Substituindo o botão 'Ativar Cena')
        auto_box = QtWidgets.QFrame()
        auto_box.setObjectName("AutoSyncBox")
        auto_box_layout = QtWidgets.QVBoxLayout(auto_box)
        auto_box_layout.setContentsMargins(10, 8, 10, 8)
        auto_box_layout.setSpacing(2)

        self.chk_auto_apply = QtWidgets.QCheckBox("⚡ Sincronização Automática ao Clicar")
        self.chk_auto_apply.setObjectName("AutoSyncCheck")
        self.chk_auto_apply.setChecked(True)
        self.chk_auto_apply.toggled.connect(self.on_auto_apply_toggled)

        lbl_auto_hint = QtWidgets.QLabel("Clicou na cena na lista, atualiza tudo no 3ds Max na hora.")
        lbl_auto_hint.setObjectName("AutoSyncHint")

        auto_box_layout.addWidget(self.chk_auto_apply)
        auto_box_layout.addWidget(lbl_auto_hint)
        left_layout.addWidget(auto_box)

        # Botão Manual (visível somente se desabilitar o automático)
        self.btn_activate_scene = QtWidgets.QPushButton("ATIVAR CENA NO MAX (MANUAL)")
        self.btn_activate_scene.setObjectName("PrimaryBtn")
        self.btn_activate_scene.setFixedHeight(34)
        self.btn_activate_scene.clicked.connect(self.apply_current_scene)
        self.btn_activate_scene.setVisible(False)
        left_layout.addWidget(self.btn_activate_scene)

        # Botão Batch Render
        btn_batch = QtWidgets.QPushButton("Batch Render Selecionadas")
        btn_batch.setObjectName("BatchBtn")
        btn_batch.setFixedHeight(32)
        btn_batch.clicked.connect(self.open_batch_render)
        left_layout.addWidget(btn_batch)

        splitter.addWidget(left_panel)

        # -------------------------------------------------------------
        # PAINEL DA DIREITA: QUADRANTES (CARDS)
        # -------------------------------------------------------------
        scroll_area = QtWidgets.QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QtWidgets.QFrame.NoFrame)

        right_container = QtWidgets.QWidget()
        right_layout = QtWidgets.QVBoxLayout(right_container)
        right_layout.setContentsMargins(4, 0, 4, 4)
        right_layout.setSpacing(10)

        # TÍTULO DE CONFIGURAÇÃO DA CENA ATUAL (Conforme referência: Configurações: Cam01@1.5)
        self.lbl_scene_config_title = QtWidgets.QLabel("Configurações: Nenhuma Cena")
        self.lbl_scene_config_title.setObjectName("SceneConfigTitle")
        self.lbl_scene_config_title.setStyleSheet("""
            QLabel#SceneConfigTitle {
                color: #f0f0f0;
                font-size: 13px;
                font-weight: 600;
                padding: 4px 6px 4px 6px;
            }
        """)
        right_layout.addWidget(self.lbl_scene_config_title)

        # QUADRANTE 1: CÂMERA
        self.card_camera = CollapsibleCard("Câmera", icon_name="camera")
        self.build_camera_quadrant(self.card_camera.content_layout)
        right_layout.addWidget(self.card_camera)

        # QUADRANTE 2: ASPECTO & RESOLUÇÃO
        self.card_aspect = CollapsibleCard("Aspecto & Resolução", icon_name="aspect")
        self.build_aspect_quadrant(self.card_aspect.content_layout)
        right_layout.addWidget(self.card_aspect)

        # QUADRANTE 3: SOL
        self.card_sun = CollapsibleCard("Sol", icon_name="sun")
        self.build_sun_quadrant(self.card_sun.content_layout)
        right_layout.addWidget(self.card_sun)

        # QUADRANTE 4: ENVIRONMENT
        self.card_env = CollapsibleCard("Environment", icon_name="env")
        self.build_env_quadrant(self.card_env.content_layout)
        right_layout.addWidget(self.card_env)

        # QUADRANTE 5: LAYERS
        self.card_layers = CollapsibleCard("Layers", icon_name="layers")
        self.build_layers_quadrant(self.card_layers.content_layout)
        right_layout.addWidget(self.card_layers)

        # QUADRANTE 6: OBJETOS
        self.card_objects = CollapsibleCard("Objetos", icon_name="objects")
        self.build_objects_quadrant(self.card_objects.content_layout)
        right_layout.addWidget(self.card_objects)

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

        right_layout.addStretch()
        scroll_area.setWidget(right_container)
        splitter.addWidget(scroll_area)

        # -------------------------------------------------------------
        # CABEÇALHO SUPERIOR: LOGO, VERSÃO E ALTERNÂNCIA DE TEMA
        # -------------------------------------------------------------
        header_frame = QtWidgets.QFrame()
        header_frame.setObjectName("HeaderFrame")
        header_layout = QtWidgets.QHBoxLayout(header_frame)
        header_layout.setContentsMargins(14, 8, 14, 8)
        header_layout.setSpacing(10)

        # Lado Esquerdo: Identidade do Software (Scene Flow)
        title_box = QtWidgets.QHBoxLayout()
        title_box.setSpacing(10)
        title_box.setAlignment(QtCore.Qt.AlignVCenter)

        # Logotipo Oficial Scene Flow
        self.header_logo_lbl = QtWidgets.QLabel()
        self.header_logo_lbl.setObjectName("HeaderLogoLabel")
        self.header_logo_lbl.setFixedSize(30, 30)
        self.header_logo_lbl.setScaledContents(True)
        title_box.addWidget(self.header_logo_lbl)

        lbl_app_name = QtWidgets.QLabel("SCENE FLOW")
        lbl_app_name.setObjectName("AppTitleLabel")
        title_box.addWidget(lbl_app_name)

        lbl_ver = QtWidgets.QLabel("v0.3.5 BETA | Corona Edition")
        lbl_ver.setObjectName("AppVerLabel")
        title_box.addWidget(lbl_ver)

        header_layout.addLayout(title_box)
        header_layout.addStretch()

        # Lado Direito: Alternância de Tema (Modo Escuro / Modo Claro)
        theme_frame = QtWidgets.QFrame()
        theme_frame.setObjectName("ThemeFrame")
        theme_frame_layout = QtWidgets.QHBoxLayout(theme_frame)
        theme_frame_layout.setContentsMargins(4, 2, 4, 2)
        theme_frame_layout.setSpacing(4)

        self.btn_dark_theme = QtWidgets.QPushButton(" Modo Escuro")
        self.btn_dark_theme.setObjectName("ThemeBtnDark")
        self.btn_dark_theme.setIcon(get_svg_icon("moon", normal_color="#d4d4d8", active_color="#ffffff", size=18))
        self.btn_dark_theme.setIconSize(QtCore.QSize(13, 13))
        self.btn_dark_theme.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_dark_theme.setCheckable(True)
        self.btn_dark_theme.setToolTip("Alternar para Modo Escuro")
        self.btn_dark_theme.clicked.connect(lambda: self.apply_theme("dark"))

        self.btn_light_theme = QtWidgets.QPushButton(" Modo Claro")
        self.btn_light_theme.setObjectName("ThemeBtnLight")
        self.btn_light_theme.setIcon(get_svg_icon("sun_theme", normal_color="#9ca3af", active_color="#ffffff", size=18))
        self.btn_light_theme.setIconSize(QtCore.QSize(13, 13))
        self.btn_light_theme.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_light_theme.setCheckable(True)
        self.btn_light_theme.setToolTip("Alternar para Modo Claro")
        self.btn_light_theme.clicked.connect(lambda: self.apply_theme("light"))

        theme_frame_layout.addWidget(self.btn_dark_theme)
        theme_frame_layout.addWidget(self.btn_light_theme)

        header_layout.addWidget(theme_frame)

        # -------------------------------------------------------------
        # BARRA SUPERIOR DE MÓDULOS (ESTILO PULZE / REFERÊNCIA)
        # -------------------------------------------------------------
        top_modules_bar = QtWidgets.QFrame()
        top_modules_bar.setObjectName("TopModulesBar")
        top_bar_layout = QtWidgets.QHBoxLayout(top_modules_bar)
        top_bar_layout.setContentsMargins(10, 3, 10, 3)
        top_bar_layout.setSpacing(0)

        lbl_mod_txt = QtWidgets.QLabel("Módulos:")
        lbl_mod_txt.setObjectName("TopModulesLabel")
        top_bar_layout.addWidget(lbl_mod_txt)

        self.module_toggle_buttons = {}
        modules_info = [
            ("camera", "Câmera", self.card_camera),
            ("aspect", "Aspecto", self.card_aspect),
            ("sun", "Sol", self.card_sun),
            ("env", "Environment", self.card_env),
            ("layers", "Layers", self.card_layers),
            ("objects", "Objetos", self.card_objects),
        ]
        for mod_id, mod_label, card_widget in modules_info:
            btn = QtWidgets.QPushButton(f"  {mod_label}")
            btn.setIcon(get_svg_icon(mod_id, normal_color="#9ca3af", active_color="#ffffff", size=18))
            btn.setIconSize(QtCore.QSize(14, 14))
            btn.setCheckable(True)
            btn.setChecked(True)
            btn.setObjectName(f"ModBtn_{mod_id}")
            btn.setProperty("is_mod_btn", "true")
            btn.setCursor(QtCore.Qt.PointingHandCursor)
            btn.setToolTip(f"Habilitar / Desabilitar módulo {mod_label}")
            btn.toggled.connect(lambda chk, c=card_widget: c.setVisible(chk))
            card_widget.closed.connect(lambda b=btn: b.setChecked(False))
            self.module_toggle_buttons[mod_id] = btn
            top_bar_layout.addWidget(btn)

        top_bar_layout.addStretch()

        btn_show_all = QtWidgets.QPushButton("Mostrar Todos")
        btn_show_all.setObjectName("ShowAllBtn")
        btn_show_all.setCursor(QtCore.Qt.PointingHandCursor)
        btn_show_all.clicked.connect(self.show_all_modules)
        top_bar_layout.addWidget(btn_show_all)

        # Adiciona o cabeçalho e a barra de módulos no topo do main_layout
        main_layout.addWidget(header_frame)
        main_layout.addWidget(top_modules_bar)

        # Divisão inicial do splitter (esquerda 300px, direita restante)
        splitter.setSizes([300, 850])
        main_layout.addWidget(splitter, stretch=1)

    def show_all_modules(self):
        for btn in self.module_toggle_buttons.values():
            btn.setChecked(True)

    # -----------------------------------------------------------------
    # CONSTRUÇÃO DOS QUADRANTES
    # -----------------------------------------------------------------
    def build_camera_quadrant(self, layout):
        cam_layout = QtWidgets.QHBoxLayout()
        self.cam_combo = QtWidgets.QComboBox()
        self.cam_combo.currentIndexChanged.connect(self.on_camera_changed)

        self.btn_refresh_cams = QtWidgets.QPushButton()
        self.btn_refresh_cams.setIcon(get_svg_icon("reset", normal_color="#d4d4d8", active_color="#ffffff", size=18))
        self.btn_refresh_cams.setIconSize(QtCore.QSize(13, 13))
        self.btn_refresh_cams.setFixedSize(26, 24)
        self.btn_refresh_cams.setToolTip("Atualizar lista de câmeras da cena")
        self.btn_refresh_cams.clicked.connect(self.refresh_cameras)

        self.btn_grab_viewport = QtWidgets.QPushButton()
        self.btn_grab_viewport.setIcon(get_svg_icon("grab", normal_color="#d4d4d8", active_color="#ffffff", size=18))
        self.btn_grab_viewport.setIconSize(QtCore.QSize(13, 13))
        self.btn_grab_viewport.setFixedSize(26, 24)
        self.btn_grab_viewport.setToolTip("Capturar câmera da viewport ativa para esta cena")
        self.btn_grab_viewport.clicked.connect(self.grab_viewport_camera)

        self.btn_view_cam = QtWidgets.QPushButton()
        self.btn_view_cam.setIcon(get_svg_icon("eye", normal_color="#d4d4d8", active_color="#ffffff", size=18))
        self.btn_view_cam.setIconSize(QtCore.QSize(14, 14))
        self.btn_view_cam.setFixedSize(26, 24)
        self.btn_view_cam.setToolTip("Ver na Viewport (Mudar visão da viewport ativa para esta câmera)")
        self.btn_view_cam.clicked.connect(self.set_viewport_to_cam)

        self.btn_select_cam = QtWidgets.QPushButton()
        self.btn_select_cam.setObjectName("SelectCamBtn")
        self.btn_select_cam.setIcon(get_svg_icon("cursor", normal_color="#6ca5b0", active_color="#ffffff", size=18))
        self.btn_select_cam.setIconSize(QtCore.QSize(13, 13))
        self.btn_select_cam.setFixedSize(26, 24)
        self.btn_select_cam.setToolTip("Selecionar Câmera (Selecionar o nó da câmera na cena do 3ds Max)")
        self.btn_select_cam.clicked.connect(self.select_camera_in_scene)

        self.btn_lock_cam = QtWidgets.QPushButton()
        self.btn_lock_cam.setObjectName("LockCamBtn")
        self.btn_lock_cam.setProperty("locked", "false")
        self.btn_lock_cam.setIcon(get_svg_icon("unlock", normal_color="#71717a", size=18))
        self.btn_lock_cam.setIconSize(QtCore.QSize(13, 13))
        self.btn_lock_cam.setFixedSize(26, 24)
        self.btn_lock_cam.setToolTip("Travar Câmera (Bloquear Move, Rotate e Scale no 3ds Max)")
        self.btn_lock_cam.clicked.connect(self.toggle_camera_lock)

        cam_layout.addWidget(QtWidgets.QLabel("Câmera:"))
        cam_layout.addWidget(self.cam_combo, stretch=2)
        cam_layout.addWidget(self.btn_refresh_cams)
        cam_layout.addWidget(self.btn_grab_viewport)
        cam_layout.addWidget(self.btn_view_cam)
        cam_layout.addWidget(self.btn_select_cam)
        cam_layout.addWidget(self.btn_lock_cam)
        layout.addLayout(cam_layout)

        self.cam_info_lbl = QtWidgets.QLabel("Status: Selecione uma câmera")
        self.cam_info_lbl.setObjectName("CamInfoLabel")
        layout.addWidget(self.cam_info_lbl)

    def build_aspect_quadrant(self, layout):
        # Linha 1: Largura, Altura, Proporção Manual, Cadeadinho
        res_layout = QtWidgets.QHBoxLayout()
        res_layout.setSpacing(8)

        res_layout.addWidget(QtWidgets.QLabel("Largura:"))
        self.spin_width = QtWidgets.QSpinBox()
        self.spin_width.setRange(100, 32000)
        self.spin_width.setValue(1920)
        self.spin_width.setSingleStep(100)
        self.spin_width.valueChanged.connect(self.on_width_changed)
        res_layout.addWidget(self.spin_width)

        res_layout.addWidget(QtWidgets.QLabel("Altura:"))
        self.spin_height = QtWidgets.QSpinBox()
        self.spin_height.setRange(100, 32000)
        self.spin_height.setValue(1080)
        self.spin_height.setSingleStep(100)
        self.spin_height.valueChanged.connect(self.on_height_changed)
        res_layout.addWidget(self.spin_height)

        res_layout.addWidget(QtWidgets.QLabel("Proporção:"))
        self.spin_aspect = QtWidgets.QDoubleSpinBox()
        self.spin_aspect.setRange(0.010, 50.000)
        self.spin_aspect.setDecimals(3)
        self.spin_aspect.setSingleStep(0.05)
        self.spin_aspect.setValue(1.778)
        self.spin_aspect.setFixedWidth(85)
        self.spin_aspect.setToolTip("Aspect Ratio manual. Digite um valor (ex: 1.778, 2.000, 1.000). Quando travado pelo cadeado, a resolução respeita esta proporção.")
        self.spin_aspect.valueChanged.connect(self.on_aspect_changed)
        res_layout.addWidget(self.spin_aspect)

        # O CADEADINHO APÓS A ALTURA E PROPORÇÃO
        self.btn_lock = QtWidgets.QPushButton()
        self.btn_lock.setObjectName("LockBtn")
        self.btn_lock.setProperty("locked", "true")
        self.btn_lock.setFixedSize(28, 24)
        self.btn_lock.setIcon(get_svg_icon("lock", normal_color="#ffffff", size=18))
        self.btn_lock.setIconSize(QtCore.QSize(13, 13))
        self.btn_lock.setToolTip("Travar/Destravar Proporção (Aspect Ratio). Quando travado, a resolução respeita a proporção.")
        self.btn_lock.clicked.connect(self.toggle_aspect_lock)
        res_layout.addWidget(self.btn_lock)

        res_layout.addStretch()
        layout.addLayout(res_layout)

        # Presets organizados: Horizontais e Verticais
        presets_container = QtWidgets.QVBoxLayout()
        presets_container.setSpacing(4)

        # Linha 1: Horizontais & Quadrado (21:9, 2:1, 16:9, 3:2, 4:3, 5:4, 1:1)
        h_layout = QtWidgets.QHBoxLayout()
        h_layout.setSpacing(4)
        lbl_h = QtWidgets.QLabel("Horizontal:")
        lbl_h.setObjectName("PresetCategoryLabel")
        h_layout.addWidget(lbl_h)

        h_presets = [
            ("21:9 (2.333)", 2520, 1080, 2.333),
            ("2:1 (2.000)",  2400, 1200, 2.000),
            ("16:9 (1.778)", 1920, 1080, 1.778),
            ("3:2 (1.500)",  3000, 2000, 1.500),
            ("4:3 (1.333)",  2400, 1800, 1.333),
            ("5:4 (1.250)",  2500, 2000, 1.250),
            ("1:1 (1.000)",  2000, 2000, 1.000),
        ]
        for name, w, h, asp in h_presets:
            btn = QtWidgets.QPushButton(name)
            btn.setObjectName("PresetBtn")
            btn.setCursor(QtCore.Qt.PointingHandCursor)
            btn.setToolTip(f"Definir resolução para {w}x{h} ({name})")
            btn.clicked.connect(lambda _, w=w, h=h, asp=asp: self.apply_resolution_preset(w, h, asp))
            h_layout.addWidget(btn)
        h_layout.addStretch()
        presets_container.addLayout(h_layout)

        # Linha 2: Verticais (4:5, 3:4, 2:3, 9:16)
        v_layout = QtWidgets.QHBoxLayout()
        v_layout.setSpacing(4)
        lbl_v = QtWidgets.QLabel("Vertical:")
        lbl_v.setObjectName("PresetCategoryLabel")
        v_layout.addWidget(lbl_v)

        v_presets = [
            ("4:5 (0.800)",  2000, 2500, 0.800),
            ("3:4 (0.750)",  1800, 2400, 0.750),
            ("2:3 (0.667)",  2000, 3000, 0.667),
            ("9:16 (0.562)", 1080, 1920, 0.562),
        ]
        for name, w, h, asp in v_presets:
            btn = QtWidgets.QPushButton(name)
            btn.setObjectName("PresetBtn")
            btn.setCursor(QtCore.Qt.PointingHandCursor)
            btn.setToolTip(f"Definir resolução para {w}x{h} ({name})")
            btn.clicked.connect(lambda _, w=w, h=h, asp=asp: self.apply_resolution_preset(w, h, asp))
            v_layout.addWidget(btn)
        v_layout.addStretch()
        presets_container.addLayout(v_layout)

        layout.addLayout(presets_container)

    def build_sun_quadrant(self, layout):
        sun_layout = QtWidgets.QHBoxLayout()
        self.chk_sun_enabled = QtWidgets.QCheckBox("Sol Habilitado")
        self.chk_sun_enabled.setChecked(True)
        self.chk_sun_enabled.stateChanged.connect(self.on_sun_changed)

        self.sun_combo = QtWidgets.QComboBox()
        self.sun_combo.currentIndexChanged.connect(self.on_sun_changed)

        self.btn_refresh_suns = QtWidgets.QPushButton()
        self.btn_refresh_suns.setIcon(get_svg_icon("reset", normal_color="#d4d4d8", active_color="#ffffff", size=18))
        self.btn_refresh_suns.setIconSize(QtCore.QSize(13, 13))
        self.btn_refresh_suns.setFixedSize(26, 24)
        self.btn_refresh_suns.setToolTip("Atualizar lista de sóis da cena")
        self.btn_refresh_suns.clicked.connect(self.refresh_suns)

        self.chk_isolate_sun = QtWidgets.QCheckBox("Isolar (Desligar outros sóis)")
        self.chk_isolate_sun.setChecked(True)
        self.chk_isolate_sun.setToolTip("Desativa automaticamente qualquer outro sol da cena ao ativar esta cena")
        self.chk_isolate_sun.stateChanged.connect(self.on_sun_changed)

        sun_layout.addWidget(self.chk_sun_enabled)
        sun_layout.addWidget(self.sun_combo, stretch=2)
        sun_layout.addWidget(self.btn_refresh_suns)
        sun_layout.addWidget(self.chk_isolate_sun)
        layout.addLayout(sun_layout)

    def build_env_quadrant(self, layout):
        env_layout = QtWidgets.QHBoxLayout()
        self.chk_env_enabled = QtWidgets.QCheckBox("Usar Environment")
        self.chk_env_enabled.setChecked(True)
        self.chk_env_enabled.stateChanged.connect(self.on_env_changed)

        self.lbl_env_map = QtWidgets.QLabel("[Nenhum mapa capturado]")
        self.lbl_env_map.setObjectName("EnvMapLabel")

        self.btn_grab_env = QtWidgets.QPushButton()
        self.btn_grab_env.setIcon(get_svg_icon("grab", normal_color="#d4d4d8", active_color="#ffffff", size=18))
        self.btn_grab_env.setIconSize(QtCore.QSize(13, 13))
        self.btn_grab_env.setFixedSize(26, 24)
        self.btn_grab_env.setToolTip("Capturar mapa de Environment atual da cena do 3ds Max")
        self.btn_grab_env.clicked.connect(self.grab_current_environment)

        env_layout.addWidget(self.chk_env_enabled)
        env_layout.addWidget(self.lbl_env_map, stretch=2)
        env_layout.addWidget(self.btn_grab_env)
        layout.addLayout(env_layout)

        # Rotação Horizontal HDRI
        rot_layout = QtWidgets.QHBoxLayout()
        rot_layout.addWidget(QtWidgets.QLabel("Rotação HDRI (Graus):"))
        self.spin_env_rot = QtWidgets.QDoubleSpinBox()
        self.spin_env_rot.setRange(0.0, 360.0)
        self.spin_env_rot.setSingleStep(15.0)
        self.spin_env_rot.setValue(0.0)
        self.spin_env_rot.valueChanged.connect(self.on_env_changed)
        rot_layout.addWidget(self.spin_env_rot)
        rot_layout.addStretch()
        layout.addLayout(rot_layout)

    def build_layers_quadrant(self, layout):
        top_bar = QtWidgets.QHBoxLayout()
        top_bar.setSpacing(6)

        self.btn_expand_layers = QtWidgets.QPushButton()
        self.btn_expand_layers.setIcon(get_svg_icon("chevron_down", normal_color="#d4d4d8", active_color="#ffffff", size=18))
        self.btn_expand_layers.setIconSize(QtCore.QSize(12, 12))
        self.btn_expand_layers.setFixedSize(26, 24)
        self.btn_expand_layers.setToolTip("Expandir todas as pastas e sub-camadas")
        self.btn_expand_layers.clicked.connect(self.expand_all_layers)

        self.btn_collapse_layers = QtWidgets.QPushButton()
        self.btn_collapse_layers.setIcon(get_svg_icon("chevron_right", normal_color="#d4d4d8", active_color="#ffffff", size=18))
        self.btn_collapse_layers.setIconSize(QtCore.QSize(12, 12))
        self.btn_collapse_layers.setFixedSize(26, 24)
        self.btn_collapse_layers.setToolTip("Recolher todas as sub-camadas (mostrar apenas principais)")
        self.btn_collapse_layers.clicked.connect(self.collapse_all_layers)

        self.btn_all_on_layers = QtWidgets.QPushButton()
        self.btn_all_on_layers.setIcon(get_svg_icon("check_all", normal_color="#d4d4d8", active_color="#ffffff", size=18))
        self.btn_all_on_layers.setIconSize(QtCore.QSize(13, 13))
        self.btn_all_on_layers.setFixedSize(26, 24)
        self.btn_all_on_layers.setToolTip("Marcar todas as layers (tornar visíveis)")
        self.btn_all_on_layers.clicked.connect(lambda: self.set_all_layers_state(True))

        self.btn_all_off_layers = QtWidgets.QPushButton()
        self.btn_all_off_layers.setIcon(get_svg_icon("uncheck_all", normal_color="#d4d4d8", active_color="#ffffff", size=18))
        self.btn_all_off_layers.setIconSize(QtCore.QSize(13, 13))
        self.btn_all_off_layers.setFixedSize(26, 24)
        self.btn_all_off_layers.setToolTip("Desmarcar todas as layers (ocultar todas)")
        self.btn_all_off_layers.clicked.connect(lambda: self.set_all_layers_state(False))

        self.btn_grab_layers = QtWidgets.QPushButton()
        self.btn_grab_layers.setIcon(get_svg_icon("grab", normal_color="#d4d4d8", active_color="#ffffff", size=18))
        self.btn_grab_layers.setIconSize(QtCore.QSize(13, 13))
        self.btn_grab_layers.setFixedSize(26, 24)
        self.btn_grab_layers.setToolTip("Capturar estado atual das layers do 3ds Max para esta cena")
        self.btn_grab_layers.clicked.connect(self.grab_scene_layers)

        top_bar.addWidget(self.btn_expand_layers)
        top_bar.addWidget(self.btn_collapse_layers)
        top_bar.addWidget(self.btn_all_on_layers)
        top_bar.addWidget(self.btn_all_off_layers)
        top_bar.addWidget(self.btn_grab_layers)
        top_bar.addStretch()
        layout.addLayout(top_bar)

        self.layers_tree = QtWidgets.QTreeWidget()
        self.layers_tree.setHeaderHidden(True)
        self.layers_tree.setMinimumHeight(180)
        self.layers_tree.setAnimated(True)
        self.layers_tree.setIndentation(20)
        self.layers_tree.itemChanged.connect(self.on_layer_tree_item_changed)
        layout.addWidget(self.layers_tree)

    def build_objects_quadrant(self, layout):
        top_bar = QtWidgets.QHBoxLayout()
        self.btn_add_objs = QtWidgets.QPushButton()
        self.btn_add_objs.setIcon(get_svg_icon("plus", normal_color="#d4d4d8", active_color="#ffffff", size=18))
        self.btn_add_objs.setIconSize(QtCore.QSize(12, 12))
        self.btn_add_objs.setFixedSize(26, 24)
        self.btn_add_objs.setToolTip("Adicionar objetos selecionados na viewport para overrides desta cena")
        self.btn_add_objs.clicked.connect(self.add_selected_objects)

        self.btn_rem_obj = QtWidgets.QPushButton()
        self.btn_rem_obj.setIcon(get_svg_icon("minus", normal_color="#d4d4d8", active_color="#ffffff", size=18))
        self.btn_rem_obj.setIconSize(QtCore.QSize(12, 12))
        self.btn_rem_obj.setFixedSize(26, 24)
        self.btn_rem_obj.setToolTip("Remover objeto selecionado da lista de overrides desta cena")
        self.btn_rem_obj.clicked.connect(self.remove_selected_override_object)

        self.btn_save_transform = QtWidgets.QPushButton()
        self.btn_save_transform.setIcon(get_svg_icon("pin", normal_color="#d4d4d8", active_color="#ffffff", size=18))
        self.btn_save_transform.setIconSize(QtCore.QSize(13, 13))
        self.btn_save_transform.setFixedSize(26, 24)
        self.btn_save_transform.setToolTip("Gravar posição, rotação e escala atual do objeto selecionado para esta cena")
        self.btn_save_transform.clicked.connect(self.save_object_current_transform)

        self.btn_reset_transform = QtWidgets.QPushButton()
        self.btn_reset_transform.setIcon(get_svg_icon("reset", normal_color="#d4d4d8", active_color="#ffffff", size=18))
        self.btn_reset_transform.setIconSize(QtCore.QSize(13, 13))
        self.btn_reset_transform.setFixedSize(26, 24)
        self.btn_reset_transform.setToolTip("Resetar transformação do objeto selecionado de volta para a posição padrão")
        self.btn_reset_transform.clicked.connect(self.reset_object_transform)

        top_bar.addWidget(self.btn_add_objs)
        top_bar.addWidget(self.btn_rem_obj)
        top_bar.addWidget(self.btn_save_transform)
        top_bar.addWidget(self.btn_reset_transform)
        top_bar.addStretch()
        layout.addLayout(top_bar)

        # Tabela de Overrides
        self.obj_table = QtWidgets.QTableWidget(0, 5)
        self.obj_table.setHorizontalHeaderLabels([
            "Objeto", "Ocultar", "Visible Cam", "Renderable", "Transform"
        ])
        self.obj_table.horizontalHeader().setStretchLastSection(True)
        self.obj_table.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        self.obj_table.setFixedHeight(180)
        self.obj_table.itemChanged.connect(self.on_object_table_item_changed)
        layout.addWidget(self.obj_table)

    # -----------------------------------------------------------------
    # CONTROLE DE ESTADO & SINCRONIZAÇÃO
    # -----------------------------------------------------------------
    def format_scene_label(self, scn):
        """Formata o texto exibido no item da lista de cenas: Nome da Câmera [Resolução | Sol Selecionado]."""
        sname = scn.get("name", "Cena")
        cam = scn.get("camera", "")

        # Nome principal: Câmera ou Nome da Cena
        if cam and cam != "Sem Câmera" and sname != cam:
            disp_name = f"{sname} ({cam})"
        elif cam and cam != "Sem Câmera":
            disp_name = cam
        else:
            disp_name = sname

        # Resolução
        res = scn.get("resolution", {})
        w = res.get("width", 1920)
        h = res.get("height", 1080)
        res_str = f"{w}x{h}"

        # Sol Selecionado
        sun_cfg = scn.get("sun", {})
        sun_active = sun_cfg.get("active_sun", "[Nenhum]")
        sun_enabled = sun_cfg.get("enabled", True)

        if not sun_enabled or not sun_active or sun_active in ("[Nenhum]", "Nenhum"):
            sun_str = "Sem Sol"
        else:
            sun_str = sun_active

        return f"{disp_name}  [{res_str} | {sun_str}]"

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
        sun_str = sun_active if (sun_enabled and sun_active and sun_active not in ("[Nenhum]", "Nenhum")) else "Sem Sol"
        return f"<b>Cena:</b> {sname}<br><b>Câmera:</b> {cam}<br><b>Resolução:</b> {w}x{h}<br><b>Sol:</b> {sun_str}"

    def populate_scenes(self):
        self.is_updating_ui = True
        self.scene_list.clear()

        scenes = self.data.get("scenes", [])
        for idx, scn in enumerate(scenes):
            item_text = self.format_scene_label(scn)
            item = QtWidgets.QListWidgetItem(item_text)
            item.setCheckState(QtCore.Qt.Checked if scn.get("batch_render", True) else QtCore.Qt.Unchecked)
            item.setToolTip(self.format_scene_tooltip(scn))
            self.scene_list.addItem(item)

        self.refresh_cameras()
        self.refresh_suns()

        if scenes:
            self.scene_list.setCurrentRow(0)
        else:
            self.current_scene = None

        self.is_updating_ui = False

    def on_scene_selected(self, row):
        if row < 0 or row >= len(self.data.get("scenes", [])):
            self.current_scene = None
            return

        self.current_scene = self.data["scenes"][row]
        self.load_scene_into_ui(self.current_scene)

        # Auto-aplicar imediatamente no 3ds Max ao trocar de cena na barra lateral
        if hasattr(self, "chk_auto_apply") and self.chk_auto_apply.isChecked():
            apply_scene_setup(self.current_scene, self.data)

    def load_scene_into_ui(self, scene):
        self.is_updating_ui = True

        # Atualiza título da cena ativa sendo configurada
        if hasattr(self, "lbl_scene_config_title"):
            sname = scene.get("name", "Cena")
            self.lbl_scene_config_title.setText(f"Configurações: {sname}")

        # 1. Câmera
        cam_name = scene.get("camera", "")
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
        self.chk_isolate_sun.setChecked(sun_cfg.get("isolate", True))

        # 4. Environment
        env_cfg = scene.get("environment", {})
        self.chk_env_enabled.setChecked(env_cfg.get("use_env", True))
        map_name = env_cfg.get("map_name", "")
        self.lbl_env_map.setText(map_name if map_name else "[Padrão do Max]")
        self.spin_env_rot.setValue(env_cfg.get("rotation", 0.0))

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
                "use_env": True, "map_name": "", "rotation": 0.0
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
            self.chk_isolate_sun.setChecked(sun_data.get("isolate", True))
            self.is_updating_ui = False
            self.on_sun_changed()
            msg = f"Configurações do Sol coladas na cena '{sname}'!"

        elif mod_id == "env":
            env_data = copy.deepcopy(self.quadrant_clipboard["env"])
            self.current_scene["environment"] = env_data
            self.is_updating_ui = True
            self.chk_env_enabled.setChecked(env_data.get("use_env", True))
            map_name = env_data.get("map_name", "")
            self.lbl_env_map.setText(map_name if map_name else "[Padrão do Max]")
            self.spin_env_rot.setValue(env_data.get("rotation", 0.0))
            self.is_updating_ui = False
            self.on_env_changed()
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
            box = QtWidgets.QMessageBox(self)
            box.setWindowTitle("Criar Cenas das Câmeras")
            box.setText(msg)
            btn_add = box.addButton("➕ Adicionar às Existentes", QtWidgets.QMessageBox.AcceptRole)
            btn_replace = box.addButton("🔄 Substituir Lista Atual", QtWidgets.QMessageBox.DestructiveRole)
            btn_cancel = box.addButton("Cancelar", QtWidgets.QMessageBox.RejectRole)
            box.exec_()

            clicked = box.clickedButton()
            if clicked == btn_cancel:
                return
            elif clicked == btn_replace:
                replace_mode = True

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
        added_count = 0

        for cam in all_cams:
            cam_name = cam["name"]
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

            new_scene = {
                "name": scene_name,
                "camera": cam_name,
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
        if not self.current_scene:
            return
        import copy
        dup = copy.deepcopy(self.current_scene)
        dup["name"] = f"{dup.get('name', 'Cena')} (Cópia)"
        self.data["scenes"].append(dup)
        SceneManagerData.save(self.data)
        self.populate_scenes()
        self.scene_list.setCurrentRow(len(self.data["scenes"]) - 1)

    def delete_scene(self):
        row = self.scene_list.currentRow()
        if row < 0 or row >= len(self.data.get("scenes", [])):
            return

        reply = QtWidgets.QMessageBox.question(
            self, "Excluir Cena",
            f"Deseja realmente excluir a cena '{self.data['scenes'][row].get('name')}'?",
            QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No
        )
        if reply == QtWidgets.QMessageBox.Yes:
            self.data["scenes"].pop(row)
            SceneManagerData.save(self.data)
            self.populate_scenes()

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
    def refresh_cameras(self):
        current_text = self.cam_combo.currentText()
        self.cam_combo.blockSignals(True)
        self.cam_combo.clear()
        cams = MaxSceneTools.get_cameras()
        self.cam_combo.addItem("[Nenhuma Câmera]")
        for c in cams:
            self.cam_combo.addItem(c["name"])

        idx = self.cam_combo.findText(current_text)
        if idx >= 0:
            self.cam_combo.setCurrentIndex(idx)
        self.cam_combo.blockSignals(False)

    def on_camera_changed(self):
        if self.is_updating_ui or not self.current_scene:
            return
        cam_name = self.cam_combo.currentText()
        self.current_scene["camera"] = cam_name
        self.update_camera_info(cam_name)
        SceneManagerData.save(self.data)
        self.update_scene_list_item_text()

        # Atualiza a viewport imediatamente para a câmera selecionada
        if cam_name and cam_name != "[Nenhuma Câmera]":
            MaxSceneTools.set_viewport_camera(cam_name)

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
        if cam_name and cam_name != "[Nenhuma Câmera]":
            MaxSceneTools.set_viewport_camera(cam_name)

    def select_camera_in_scene(self):
        cam_name = self.cam_combo.currentText()
        if not cam_name or cam_name == "[Nenhuma Câmera]":
            QtWidgets.QMessageBox.information(self, "Aviso", "Nenhuma câmera selecionada na lista.")
            return
        node = MaxSceneTools.get_node(name=cam_name)
        if node:
            rt.select(node)
            rt.redrawViews()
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
            self.btn_lock_cam.setToolTip("Câmera Travada (Move, Rotate e Scale bloqueados no 3ds Max). Clique para destravar.")
        else:
            self.btn_lock_cam.setToolTip("Câmera Destravada. Clique para travar transformações (Move, Rotate, Scale).")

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
            fl = getattr(node, "focal_length", None)
            fl_str = f" | Focal: {fl:.1f}mm" if fl else ""
            is_locked = self.is_camera_locked(node)
            lock_str = " | 🔒 Travada" if is_locked else ""
            self.cam_info_lbl.setText(f"Tipo: {cname}{fl_str}{lock_str}")
            self.update_camera_lock_button(is_locked)
        else:
            self.cam_info_lbl.setText("Status: Nenhuma câmera selecionada")
            self.update_camera_lock_button(False)

    def update_scene_list_item_text(self):
        row = self.scene_list.currentRow()
        if row >= 0 and self.current_scene:
            item = self.scene_list.item(row)
            if item:
                item.setText(self.format_scene_label(self.current_scene))
                item.setToolTip(self.format_scene_tooltip(self.current_scene))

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
            if new_h < 100:
                new_h = 100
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
        self.save_resolution()

    def save_resolution(self):
        w = self.spin_width.value()
        h = self.spin_height.value()
        if self.current_scene:
            self.current_scene["resolution"] = {"width": w, "height": h}
            SceneManagerData.save(self.data)
            # Atualiza renderWidth e renderHeight imediatamente no 3ds Max
            rt.renderWidth = int(w)
            rt.renderHeight = int(h)
            rt.renderPixelAspect = 1.0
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
            "isolate": self.chk_isolate_sun.isChecked()
        }
        self.current_scene["sun"] = sun_cfg
        SceneManagerData.save(self.data)
        self.update_scene_list_item_text()

        # Atualiza sol em tempo real no 3ds Max
        active_sun = sun_cfg["active_sun"]
        sun_enabled = sun_cfg["enabled"]
        isolate_sun = sun_cfg["isolate"]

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
    def grab_current_environment(self):
        env_info = MaxSceneTools.capture_environment()
        self.lbl_env_map.setText(env_info["map_name"] if env_info["map_name"] else "[Padrão do Max]")
        self.spin_env_rot.setValue(env_info["rotation"])
        if self.current_scene:
            self.current_scene["environment"] = env_info
            SceneManagerData.save(self.data)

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
        self.obj_table.setRowCount(0)

        sync_tracked_objects(self.data)
        tracked = self.data.get("tracked_objects", {})
        scene_states = self.current_scene.setdefault("object_states", {}) if self.current_scene else {}

        for row_idx, (name, tracked_info) in enumerate(sorted(tracked.items())):
            self.obj_table.insertRow(row_idx)

            state = scene_states.setdefault(name, {
                "hidden": False,
                "primary_visibility": True,
                "renderable": True,
                "use_transform": False,
                "transform": None
            })

            # Col 0: Nome
            name_item = QtWidgets.QTableWidgetItem(name)
            name_item.setFlags(QtCore.Qt.ItemIsEnabled | QtCore.Qt.ItemIsSelectable)
            self.obj_table.setItem(row_idx, 0, name_item)

            # Col 1: Ocultar (isHidden)
            chk_hide = QtWidgets.QTableWidgetItem()
            is_hidden = state.get("hidden", False)
            chk_hide.setCheckState(QtCore.Qt.Checked if is_hidden else QtCore.Qt.Unchecked)
            chk_hide.setTextAlignment(QtCore.Qt.AlignCenter)
            self.obj_table.setItem(row_idx, 1, chk_hide)

            # Col 2: Visible to Camera (primaryVisibility)
            chk_vis = QtWidgets.QTableWidgetItem()
            is_vis = state.get("primary_visibility", True)
            chk_vis.setCheckState(QtCore.Qt.Checked if is_vis else QtCore.Qt.Unchecked)
            chk_vis.setTextAlignment(QtCore.Qt.AlignCenter)
            self.obj_table.setItem(row_idx, 2, chk_vis)

            # Col 3: Renderable
            chk_ren = QtWidgets.QTableWidgetItem()
            is_ren = state.get("renderable", True)
            chk_ren.setCheckState(QtCore.Qt.Checked if is_ren else QtCore.Qt.Unchecked)
            chk_ren.setTextAlignment(QtCore.Qt.AlignCenter)
            self.obj_table.setItem(row_idx, 3, chk_ren)

            # Col 4: Transform Status
            has_tf = state.get("use_transform", False)
            tf_item = QtWidgets.QTableWidgetItem("🎯 Gravada" if has_tf else "⚪ Padrão")
            tf_item.setFlags(QtCore.Qt.ItemIsEnabled | QtCore.Qt.ItemIsSelectable)
            tf_item.setTextAlignment(QtCore.Qt.AlignCenter)
            if has_tf:
                tf_item.setForeground(QtGui.QBrush(QtGui.QColor("#38bdf8")))
            self.obj_table.setItem(row_idx, 4, tf_item)

        self.obj_table.blockSignals(False)

    def add_selected_objects(self):
        if not self.current_scene:
            return
        sel_nodes = MaxSceneTools.get_selected_nodes()
        if not sel_nodes:
            QtWidgets.QMessageBox.information(self, "Aviso", "Selecione um ou mais objetos na viewport do 3ds Max.")
            return

        sync_tracked_objects(self.data)
        tracked = self.data.setdefault("tracked_objects", {})
        scene_states = self.current_scene.setdefault("object_states", {})

        added_count = 0
        for node_info in sel_nodes:
            name = node_info["name"]
            if name not in tracked:
                tracked[name] = {
                    "name": name,
                    "handle": node_info["handle"],
                    "base_hidden": False, # Estado base padrão da cena é visível
                    "base_primary_visibility": True,
                    "base_renderable": True,
                    "base_transform": node_info["transform"]
                }
                added_count += 1
                # Inicializa em todas as outras cenas como padrão (não oculto, sem transform)
                for scn in self.data.get("scenes", []):
                    scn.setdefault("object_states", {})[name] = {
                        "hidden": False,
                        "primary_visibility": True,
                        "renderable": True,
                        "use_transform": False,
                        "transform": None
                    }

            # Define o estado específico para a cena atualmente selecionada
            scene_states[name] = {
                "hidden": node_info["hidden"],
                "primary_visibility": node_info["primary_visibility"],
                "renderable": node_info["renderable"],
                "use_transform": False,
                "transform": node_info["transform"]
            }

        SceneManagerData.save(self.data)
        self.refresh_objects_table()

    def remove_selected_override_object(self):
        if not self.current_scene:
            return
        row = self.obj_table.currentRow()
        if row < 0:
            return
        name_item = self.obj_table.item(row, 0)
        if not name_item:
            return
        obj_name = name_item.text()

        tracked = self.data.get("tracked_objects", {})
        tracked_info = tracked.pop(obj_name, None)

        # Remove de todas as cenas
        for scn in self.data.get("scenes", []):
            scn.get("object_states", {}).pop(obj_name, None)

        # Restaura objeto ao estado base original na cena do Max
        node = MaxSceneTools.get_node(name=obj_name)
        if node and tracked_info:
            node.isHidden = bool(tracked_info.get("base_hidden", False))
            if hasattr(node, "primaryVisibility"):
                node.primaryVisibility = bool(tracked_info.get("base_primary_visibility", True))
            if hasattr(node, "renderable"):
                node.renderable = bool(tracked_info.get("base_renderable", True))
            if tracked_info.get("base_transform"):
                bm = list_to_matrix(tracked_info["base_transform"])
                if bm:
                    node.transform = bm
            rt.redrawViews()

        SceneManagerData.save(self.data)
        self.refresh_objects_table()

    def save_object_current_transform(self):
        if not self.current_scene:
            return
        row = self.obj_table.currentRow()
        if row < 0:
            QtWidgets.QMessageBox.information(self, "Aviso", "Selecione uma linha na tabela de objetos.")
            return

        name_item = self.obj_table.item(row, 0)
        if not name_item:
            return
        obj_name = name_item.text()
        node = MaxSceneTools.get_node(name=obj_name)
        if not node:
            QtWidgets.QMessageBox.warning(self, "Erro", f"Objeto '{obj_name}' não encontrado na cena.")
            return

        state = self.current_scene.setdefault("object_states", {}).setdefault(obj_name, {})
        state["use_transform"] = True
        state["transform"] = matrix_to_list(node.transform)

        SceneManagerData.save(self.data)
        self.refresh_objects_table()
        QtWidgets.QMessageBox.information(self, "Gravado", f"Transformação gravada para '{obj_name}' EXCLUSIVAMENTE nesta cena!")

    def reset_object_transform(self):
        if not self.current_scene:
            return
        row = self.obj_table.currentRow()
        if row < 0:
            QtWidgets.QMessageBox.information(self, "Aviso", "Selecione uma linha na tabela de objetos.")
            return

        name_item = self.obj_table.item(row, 0)
        if not name_item:
            return
        obj_name = name_item.text()
        node = MaxSceneTools.get_node(name=obj_name)

        state = self.current_scene.setdefault("object_states", {}).setdefault(obj_name, {})
        state["use_transform"] = False
        state["transform"] = None

        tracked = self.data.get("tracked_objects", {})
        base_tf = tracked.get(obj_name, {}).get("base_transform")
        if base_tf and node:
            node.transform = list_to_matrix(base_tf)
            rt.redrawViews()

        SceneManagerData.save(self.data)
        self.refresh_objects_table()
        QtWidgets.QMessageBox.information(self, "Resetado", f"Transformação de '{obj_name}' resetada para a posição padrão nesta cena!")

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
            state["hidden"] = is_checked
            if node:
                node.isHidden = is_checked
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
        scenes_to_render = [s for s in self.data.get("scenes", []) if s.get("batch_render", True)]
        if not scenes_to_render:
            QtWidgets.QMessageBox.information(self, "Aviso", "Nenhuma cena marcada para render.")
            return

        dlg = BatchRenderDialog(scenes_to_render, parent=self)
        dlg.exec_()
