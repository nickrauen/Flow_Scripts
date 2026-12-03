# -*- coding: utf-8 -*-
"""
================================================================================
Flow Hub - Multi-Layout UI Engine
Author: Nick Rauen (2026)
Contact: nicolaurauen@gmail.com | WhatsApp: +55 (47) 9.9775-5904
Category: Flow_Scripts
================================================================================
"""

import sys
import os
import webbrowser

try:
    from PySide6 import QtWidgets, QtCore, QtGui
except ImportError:
    try:
        from PySide2 import QtWidgets, QtCore, QtGui
    except ImportError:
        pass

import flow_hub_core

_hub_window_instance = None


def render_tool_svg(svg_code, width=32, height=32):
    """Auxiliar para renderizar SVG flat em QPixmap com antialiasing."""
    if not svg_code:
        return QtGui.QPixmap()
    try:
        svg_bytes = QtCore.QByteArray(svg_code.encode("utf-8"))
        renderer = None
        try:
            from PySide6 import QtSvg
            renderer = QtSvg.QSvgRenderer(svg_bytes)
        except Exception:
            try:
                from PySide2 import QtSvg
                renderer = QtSvg.QSvgRenderer(svg_bytes)
            except Exception:
                pass

        if renderer and renderer.isValid():
            pix = QtGui.QPixmap(width, height)
            pix.fill(QtCore.Qt.transparent)
            p = QtGui.QPainter(pix)
            p.setRenderHint(QtGui.QPainter.Antialiasing, True)
            p.setRenderHint(QtGui.QPainter.SmoothPixmapTransform, True)
            renderer.render(p)
            p.end()
            return pix
    except Exception:
        pass
    return QtGui.QPixmap()


def get_tool_pixmap(tool_id, width=32, height=32, fallback_svg=""):
    """Carrega o ícone PNG oficial de alta resolução de icons/ ou renderiza SVG como fallback."""
    icons_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icons")
    png_path = os.path.join(icons_dir, f"tool_{tool_id}.png")
    if os.path.exists(png_path):
        pix = QtGui.QPixmap(png_path)
        if not pix.isNull():
            return pix.scaled(width, height, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation)
    return render_tool_svg(fallback_svg, width, height)


# ==============================================================================
# 1. WIDGETS DO MODO COMPLETO (DASHBOARD)
# ==============================================================================

class ToolCardWidget(QtWidgets.QFrame):
    clicked = QtCore.Signal(str)

    def __init__(self, tool_data, parent=None):
        super(ToolCardWidget, self).__init__(parent)
        self.tool_data = tool_data
        self.tool_id = tool_data.get("id", "")
        self.accent_color = tool_data.get("accent", "#00d2ff")
        self.bg_accent = tool_data.get("bg_accent", "rgba(0, 210, 255, 0.12)")

        self.setObjectName("ToolCardWidget")
        self.setCursor(QtCore.Qt.PointingHandCursor)
        self.setFixedHeight(148)
        self.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Fixed)
        self._hovered = False

        self.setup_ui()
        self.update_style()

    def setup_ui(self):
        main_layout = QtWidgets.QVBoxLayout(self)
        main_layout.setContentsMargins(16, 14, 16, 14)
        main_layout.setSpacing(10)

        top_layout = QtWidgets.QHBoxLayout()
        top_layout.setSpacing(12)

        self.icon_box = QtWidgets.QLabel(self)
        self.icon_box.setFixedSize(48, 48)
        self.icon_box.setAlignment(QtCore.Qt.AlignCenter)
        pix = get_tool_pixmap(self.tool_id, 42, 42, self.tool_data.get("svg_icon", ""))
        if not pix.isNull():
            self.icon_box.setPixmap(pix)
        else:
            self.icon_box.setText("⚡")

        top_layout.addWidget(self.icon_box)

        text_layout = QtWidgets.QVBoxLayout()
        text_layout.setSpacing(2)
        text_layout.setAlignment(QtCore.Qt.AlignVCenter)

        title_row = QtWidgets.QHBoxLayout()
        title_row.setSpacing(6)

        self.title_label = QtWidgets.QLabel(self.tool_data.get("name", "Tool"))
        self.title_label.setStyleSheet("font-size: 13px; font-weight: 700; color: #ffffff;")
        title_row.addWidget(self.title_label)

        ver_badge = QtWidgets.QLabel(self.tool_data.get("version", ""))
        ver_badge.setStyleSheet(f"""
            background: {self.bg_accent};
            color: {self.accent_color};
            font-size: 9px;
            font-weight: 700;
            padding: 1px 5px;
            border-radius: 6px;
            border: 1px solid {self.accent_color}40;
        """)
        title_row.addWidget(ver_badge)
        title_row.addStretch()

        text_layout.addLayout(title_row)

        cat_label = QtWidgets.QLabel(self.tool_data.get("category", ""))
        cat_label.setStyleSheet("font-size: 10px; color: #7e8799; text-transform: uppercase; letter-spacing: 0.5px;")
        text_layout.addWidget(cat_label)

        top_layout.addLayout(text_layout)
        main_layout.addLayout(top_layout)

        desc_label = QtWidgets.QLabel(self.tool_data.get("description", ""))
        desc_label.setWordWrap(True)
        desc_label.setStyleSheet("font-size: 11px; color: #9aa1b2; line-height: 1.35;")
        main_layout.addWidget(desc_label)

        main_layout.addStretch()

    def update_style(self):
        border_col = "rgba(255, 255, 255, 0.35)" if self._hovered else "rgba(255, 255, 255, 0.07)"
        bg_col = "#2a2f3c" if self._hovered else "#222631"
        top_bar_col = "#ffffff" if self._hovered else "transparent"

        self.setStyleSheet(f"""
            QFrame#ToolCardWidget {{
                background-color: {bg_col};
                border: 1px solid {border_col};
                border-radius: 12px;
                border-top: 3px solid {top_bar_col};
            }}
        """)
        self.icon_box.setStyleSheet("""
            background-color: transparent;
            border: none;
        """)

    def enterEvent(self, event):
        self._hovered = True
        self.update_style()
        super(ToolCardWidget, self).enterEvent(event)

    def leaveEvent(self, event):
        self._hovered = False
        self.update_style()
        super(ToolCardWidget, self).leaveEvent(event)

    def mousePressEvent(self, event):
        if event.button() == QtCore.Qt.LeftButton:
            self.clicked.emit(self.tool_id)
            event.accept()


# ==============================================================================
# 2. WIDGETS DO MODO COMPACTO 1: LISTA SLIM VERTICAL
# ==============================================================================

class CompactListRowWidget(QtWidgets.QFrame):
    clicked = QtCore.Signal(str)

    def __init__(self, tool_data, parent=None):
        super(CompactListRowWidget, self).__init__(parent)
        self.tool_data = tool_data
        self.tool_id = tool_data.get("id", "")
        self.accent_color = tool_data.get("accent", "#00d2ff")
        self.bg_accent = tool_data.get("bg_accent", "rgba(0, 210, 255, 0.12)")

        self.setObjectName("CompactListRowWidget")
        self.setCursor(QtCore.Qt.PointingHandCursor)
        self.setFixedHeight(50)
        self.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Fixed)
        self._hovered = False

        self.setup_ui()
        self.update_style()

    def setup_ui(self):
        layout = QtWidgets.QHBoxLayout(self)
        layout.setContentsMargins(10, 6, 12, 6)
        layout.setSpacing(10)

        self.icon_box = QtWidgets.QLabel(self)
        self.icon_box.setFixedSize(36, 36)
        self.icon_box.setAlignment(QtCore.Qt.AlignCenter)
        pix = get_tool_pixmap(self.tool_id, 28, 28, self.tool_data.get("svg_icon", ""))
        if not pix.isNull():
            self.icon_box.setPixmap(pix)
        else:
            self.icon_box.setText("⚡")
        layout.addWidget(self.icon_box)

        text_layout = QtWidgets.QVBoxLayout()
        text_layout.setSpacing(1)
        text_layout.setAlignment(QtCore.Qt.AlignVCenter)

        title_row = QtWidgets.QHBoxLayout()
        title_row.setSpacing(6)

        title_lbl = QtWidgets.QLabel(self.tool_data.get("name", "Tool"))
        title_lbl.setStyleSheet("font-size: 13px; font-weight: 700; color: #ffffff;")
        title_row.addWidget(title_lbl)

        ver_badge = QtWidgets.QLabel(self.tool_data.get("version", ""))
        ver_badge.setStyleSheet(f"""
            background: {self.bg_accent};
            color: {self.accent_color};
            font-size: 9px;
            font-weight: 700;
            padding: 1px 4px;
            border-radius: 4px;
        """)
        title_row.addWidget(ver_badge)
        title_row.addStretch()

        text_layout.addLayout(title_row)

        cat_lbl = QtWidgets.QLabel(self.tool_data.get("category", ""))
        cat_lbl.setStyleSheet("font-size: 10px; color: #7e8799;")
        text_layout.addWidget(cat_lbl)

        layout.addLayout(text_layout)
        layout.addStretch()

        arrow = QtWidgets.QLabel("›", self)
        arrow.setStyleSheet(f"font-size: 18px; font-weight: bold; color: {self.accent_color};")
        layout.addWidget(arrow)

    def update_style(self):
        border_col = "rgba(255, 255, 255, 0.35)" if self._hovered else "rgba(255, 255, 255, 0.06)"
        bg_col = "#2a2f3c" if self._hovered else "#222631"

        self.setStyleSheet(f"""
            QFrame#CompactListRowWidget {{
                background-color: {bg_col};
                border: 1px solid {border_col};
                border-radius: 10px;
            }}
        """)
        self.icon_box.setStyleSheet("""
            background-color: transparent;
            border: none;
        """)

    def enterEvent(self, event):
        self._hovered = True
        self.update_style()
        super(CompactListRowWidget, self).enterEvent(event)

    def leaveEvent(self, event):
        self._hovered = False
        self.update_style()
        super(CompactListRowWidget, self).leaveEvent(event)

    def mousePressEvent(self, event):
        if event.button() == QtCore.Qt.LeftButton:
            self.clicked.emit(self.tool_id)
            event.accept()


# ==============================================================================
# 3. WIDGETS DO MODO COMPACTO 2: RÉGUA DOCK HORIZONTAL
# ==============================================================================

class DockIconButton(QtWidgets.QFrame):
    clicked = QtCore.Signal(str)

    def __init__(self, tool_data, parent=None):
        super(DockIconButton, self).__init__(parent)
        self.tool_data = tool_data
        self.tool_id = tool_data.get("id", "")
        self.accent_color = tool_data.get("accent", "#00d2ff")
        self.bg_accent = tool_data.get("bg_accent", "rgba(0, 210, 255, 0.12)")

        self.setObjectName("DockIconButton")
        self.setCursor(QtCore.Qt.PointingHandCursor)
        self.setFixedSize(46, 46)
        self._hovered = False

        self.setup_ui()
        self.update_style()
        self.setToolTip(f"{self.tool_data.get('name')} {self.tool_data.get('version')}\n{self.tool_data.get('description')}")

    def setup_ui(self):
        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setAlignment(QtCore.Qt.AlignCenter)

        self.icon_box = QtWidgets.QLabel(self)
        self.icon_box.setFixedSize(30, 30)
        self.icon_box.setAlignment(QtCore.Qt.AlignCenter)
        pix = get_tool_pixmap(self.tool_id, 30, 30, self.tool_data.get("svg_icon", ""))
        if not pix.isNull():
            self.icon_box.setPixmap(pix)
        layout.addWidget(self.icon_box)

    def update_style(self):
        border_col = "#ffffff" if self._hovered else "rgba(255, 255, 255, 0.08)"
        bg_col = "#2c3242" if self._hovered else "#20242f"

        self.setStyleSheet(f"""
            QFrame#DockIconButton {{
                background-color: {bg_col};
                border: 1px solid {border_col};
                border-radius: 10px;
            }}
        """)
        self.icon_box.setStyleSheet("""
            background-color: transparent;
            border: none;
        """)

    def enterEvent(self, event):
        self._hovered = True
        self.update_style()
        super(DockIconButton, self).enterEvent(event)

    def leaveEvent(self, event):
        self._hovered = False
        self.update_style()
        super(DockIconButton, self).leaveEvent(event)

    def mousePressEvent(self, event):
        if event.button() == QtCore.Qt.LeftButton:
            self.clicked.emit(self.tool_id)
            event.accept()


# ==============================================================================
# 4. WIDGETS DO MODO COMPACTO 3: GRADE BOLSO 2x3 (STREAM DECK)
# ==============================================================================

class PocketTileWidget(QtWidgets.QFrame):
    clicked = QtCore.Signal(str)

    def __init__(self, tool_data, parent=None):
        super(PocketTileWidget, self).__init__(parent)
        self.tool_data = tool_data
        self.tool_id = tool_data.get("id", "")
        self.accent_color = tool_data.get("accent", "#00d2ff")
        self.bg_accent = tool_data.get("bg_accent", "rgba(0, 210, 255, 0.12)")

        self.setObjectName("PocketTileWidget")
        self.setCursor(QtCore.Qt.PointingHandCursor)
        self.setFixedHeight(68)
        self._hovered = False

        self.setup_ui()
        self.update_style()
        self.setToolTip(f"{self.tool_data.get('name')} {self.tool_data.get('version')}\n{self.tool_data.get('description')}")

    def setup_ui(self):
        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(4)
        layout.setAlignment(QtCore.Qt.AlignCenter)

        self.icon_box = QtWidgets.QLabel(self)
        self.icon_box.setFixedSize(32, 32)
        self.icon_box.setAlignment(QtCore.Qt.AlignCenter)
        pix = get_tool_pixmap(self.tool_id, 26, 26, self.tool_data.get("svg_icon", ""))
        if not pix.isNull():
            self.icon_box.setPixmap(pix)
        layout.addWidget(self.icon_box)

        self.name_lbl = QtWidgets.QLabel(self.tool_data.get("name", "Tool"), self)
        self.name_lbl.setAlignment(QtCore.Qt.AlignCenter)
        self.name_lbl.setStyleSheet("font-size: 11px; font-weight: 700; color: #ffffff;")
        layout.addWidget(self.name_lbl)

    def update_style(self):
        border_col = "#ffffff" if self._hovered else "rgba(255, 255, 255, 0.12)"
        bg_col = "#2c3242" if self._hovered else "#222631"

        self.setStyleSheet(f"""
            QFrame#PocketTileWidget {{
                background-color: {bg_col};
                border: 1px solid {border_col};
                border-radius: 10px;
            }}
        """)
        self.icon_box.setStyleSheet("""
            background-color: transparent;
            border: none;
        """)

    def enterEvent(self, event):
        self._hovered = True
        self.update_style()
        super(PocketTileWidget, self).enterEvent(event)

    def leaveEvent(self, event):
        self._hovered = False
        self.update_style()
        super(PocketTileWidget, self).leaveEvent(event)

    def mousePressEvent(self, event):
        if event.button() == QtCore.Qt.LeftButton:
            self.clicked.emit(self.tool_id)
            event.accept()


# ==============================================================================
# 5. WIDGETS DO MODO COMPACTO 4: TRILHO LATERAL ULTRA-FINO (62px)
# ==============================================================================

class RailIconButton(QtWidgets.QFrame):
    clicked = QtCore.Signal(str)

    def __init__(self, tool_data, parent=None):
        super(RailIconButton, self).__init__(parent)
        self.tool_data = tool_data
        self.tool_id = tool_data.get("id", "")
        self.accent_color = tool_data.get("accent", "#00d2ff")
        self.bg_accent = tool_data.get("bg_accent", "rgba(0, 210, 255, 0.12)")

        self.setObjectName("RailIconButton")
        self.setCursor(QtCore.Qt.PointingHandCursor)
        self.setFixedSize(46, 46)
        self._hovered = False

        self.setup_ui()
        self.update_style()
        self.setToolTip(f"{self.tool_data.get('name')} {self.tool_data.get('version')}\n{self.tool_data.get('description')}")

    def setup_ui(self):
        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setAlignment(QtCore.Qt.AlignCenter)

        self.icon_box = QtWidgets.QLabel(self)
        self.icon_box.setFixedSize(30, 30)
        self.icon_box.setAlignment(QtCore.Qt.AlignCenter)
        pix = get_tool_pixmap(self.tool_id, 30, 30, self.tool_data.get("svg_icon", ""))
        if not pix.isNull():
            self.icon_box.setPixmap(pix)
        layout.addWidget(self.icon_box)

    def update_style(self):
        border_col = "#ffffff" if self._hovered else "rgba(255, 255, 255, 0.12)"
        bg_col = "#2c3242" if self._hovered else "#222631"

        self.setStyleSheet(f"""
            QFrame#RailIconButton {{
                background-color: {bg_col};
                border: 1px solid {border_col};
                border-radius: 10px;
            }}
        """)
        self.icon_box.setStyleSheet("""
            background-color: transparent;
            border: none;
        """)

    def enterEvent(self, event):
        self._hovered = True
        self.update_style()
        super(RailIconButton, self).enterEvent(event)

    def leaveEvent(self, event):
        self._hovered = False
        self.update_style()
        super(RailIconButton, self).leaveEvent(event)

    def mousePressEvent(self, event):
        if event.button() == QtCore.Qt.LeftButton:
            self.clicked.emit(self.tool_id)
            event.accept()


# ==============================================================================
# JANELA PRINCIPAL COM MOTOR DE MÚLTIPLOS LAYOUTS
# ==============================================================================

class FlowHubUI(QtWidgets.QMainWindow):
    """
    Janela Principal do Flow Hub com alternância de 5 Layouts customizáveis.
    """
    LAYOUTS = {
        "full":  {"name": "◫ Completo (Dashboard)", "size": (860, 560), "index": 0},
        "list":  {"name": "☷ Lista Slim (Vertical)", "size": (360, 585), "index": 1},
        "dock":  {"name": "▬ Régua Dock (Horizontal)", "size": (558, 62), "index": 2},
        "grid":  {"name": "⊞ Grade Bolso (2x4)", "size": (315, 485), "index": 3},
        "rail":  {"name": "▮ Trilho Lateral (Fino)", "size": (66, 545), "index": 4}
    }

    def __init__(self, parent=None):
        super(FlowHubUI, self).__init__(parent)

        self.setObjectName("FlowHubMainWindow")
        self.setWindowTitle("Flow Hub v1.0.7 • Suíte Oficial de Scripts")
        self.setWindowFlags(
            QtCore.Qt.Tool |
            QtCore.Qt.FramelessWindowHint
        )
        self.setAttribute(QtCore.Qt.WA_TranslucentBackground, True)

        self._drag_pos = None
        self.config = flow_hub_core.load_config()

        # Layout ativo (salvo no config)
        self.current_layout = self.config.get("active_layout", "full")
        if self.current_layout not in self.LAYOUTS:
            self.current_layout = "full"

        self.cards_full = []
        self.setup_ui()
        self.apply_layout(self.current_layout, save=False)
        self.center_or_restore()

    def center_or_restore(self):
        x = self.config.get("window_x")
        y = self.config.get("window_y")
        if type(x) is int and type(y) is int and (x, y) != (-1, -1):
            position = QtCore.QPoint(x, y)
            header_rect = QtCore.QRect(position, QtCore.QSize(self.width(), 32))
            for screen in QtGui.QGuiApplication.screens():
                visible = screen.availableGeometry().intersected(header_rect)
                if visible.width() >= 24 and visible.height() >= 24:
                    self.move(position)
                    return

        screen = QtGui.QGuiApplication.primaryScreen()
        if screen:
            screen_geo = screen.availableGeometry()
            x = (screen_geo.width() - self.width()) // 2 + screen_geo.left()
            y = (screen_geo.height() - self.height()) // 2 + screen_geo.top()
            self.move(x, y)

    def setup_ui(self):
        self.central_widget = QtWidgets.QWidget(self)
        self.central_widget.setObjectName("CentralContainer")
        self.setCentralWidget(self.central_widget)

        self.root_layout = QtWidgets.QVBoxLayout(self.central_widget)
        self.root_layout.setContentsMargins(18, 16, 18, 14)
        self.root_layout.setSpacing(12)

        # =====================================================================
        # HEADER UNIFICADO COM SELETOR DE LAYOUT
        # =====================================================================
        self.header_widget = QtWidgets.QWidget(self)
        header_layout = QtWidgets.QHBoxLayout(self.header_widget)
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(8)

        # Monograma F (Ícone Oficial Flow Hub)
        f_badge = QtWidgets.QLabel(self)
        f_badge.setFixedSize(30, 30)
        f_badge.setAlignment(QtCore.Qt.AlignCenter)
        pix_f = get_tool_pixmap("flow_hub", 30, 30)
        if not pix_f.isNull():
            f_badge.setPixmap(pix_f)
        f_badge.setStyleSheet("background: transparent; border: none;")
        header_layout.addWidget(f_badge)

        self.app_title = QtWidgets.QLabel("FLOW HUB", self)
        self.app_title.setStyleSheet("font-size: 14px; font-weight: 800; color: #ffffff; letter-spacing: 0.5px;")
        header_layout.addWidget(self.app_title)

        header_layout.addStretch()

        # Botão Seletor de Layout (Dropdown com os 5 formatos)
        self.btn_layout_menu = QtWidgets.QPushButton(self)
        self.btn_layout_menu.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_layout_menu.clicked.connect(lambda: self.show_layout_menu())
        self.btn_layout_menu.setStyleSheet("""
            QPushButton {
                background: #151821;
                color: #00d2ff;
                border: 1px solid rgba(0, 210, 255, 0.35);
                border-radius: 12px;
                padding: 4px 10px;
                font-size: 11px;
                font-weight: 700;
            }
            QPushButton:hover {
                background: rgba(0, 210, 255, 0.15);
                border-color: #00d2ff;
            }
        """)
        header_layout.addWidget(self.btn_layout_menu)

        # Barra de Pesquisa Rápida (só no modo full)
        self.search_input = QtWidgets.QLineEdit(self)
        self.search_input.setPlaceholderText("🔍 Filtrar...")
        self.search_input.setFixedWidth(130)
        self.search_input.setFixedHeight(26)
        self.search_input.textChanged.connect(self.filter_tools)
        self.search_input.setStyleSheet("""
            QLineEdit {
                background: #171920;
                color: #e5e9f0;
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 8px;
                padding: 2px 8px;
                font-size: 11px;
            }
            QLineEdit:focus {
                border-color: #00d2ff;
                background: #1b1e27;
            }
        """)
        header_layout.addWidget(self.search_input)

        # Botão Fechar
        close_btn = QtWidgets.QPushButton("✕", self)
        close_btn.setFixedSize(26, 26)
        close_btn.setCursor(QtCore.Qt.PointingHandCursor)
        close_btn.clicked.connect(self.hide)
        close_btn.setStyleSheet("""
            QPushButton {
                background: rgba(255, 255, 255, 0.05);
                color: #8892a4;
                border: none;
                border-radius: 6px;
                font-size: 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: rgba(239, 68, 68, 0.25);
                color: #ef4444;
            }
        """)
        header_layout.addWidget(close_btn)

        self.root_layout.addWidget(self.header_widget)

        # Linha Divisória
        self.sep = QtWidgets.QFrame(self)
        self.sep.setFrameShape(QtWidgets.QFrame.HLine)
        self.sep.setStyleSheet("background: rgba(255, 255, 255, 0.07); height: 1px;")
        self.root_layout.addWidget(self.sep)

        # =====================================================================
        # QSTACKEDWIDGET: OS 5 FORMATOS DE LAYOUT
        # =====================================================================
        self.stack = QtWidgets.QStackedWidget(self)

        # ---------------------------------------------------------------------
        # 0. VIEW FULL: DASHBOARD 2x3 COM CARDS GRANDES
        # ---------------------------------------------------------------------
        self.view_full = QtWidgets.QWidget(self)
        grid_full = QtWidgets.QGridLayout(self.view_full)
        grid_full.setContentsMargins(0, 0, 0, 0)
        grid_full.setHorizontalSpacing(14)
        grid_full.setVerticalSpacing(14)

        row, col = 0, 0
        for tool in flow_hub_core.TOOLS_CATALOG:
            card = ToolCardWidget(tool, parent=self)
            card.clicked.connect(self.on_tool_clicked)
            self.cards_full.append((card, tool))
            grid_full.addWidget(card, row, col)
            col += 1
            if col > 2:
                col = 0
                row += 1

        # Slot Add Full
        add_full = QtWidgets.QFrame(self)
        add_full.setCursor(QtCore.Qt.PointingHandCursor)
        add_full.setFixedHeight(148)
        add_full.setStyleSheet("border: 1px dashed rgba(255,255,255,0.14); border-radius: 12px;")
        add_full_layout = QtWidgets.QVBoxLayout(add_full)
        add_full_layout.setAlignment(QtCore.Qt.AlignCenter)
        add_full_lbl = QtWidgets.QLabel("+ Novo Flow\n(Slot Modular)", add_full)
        add_full_lbl.setAlignment(QtCore.Qt.AlignCenter)
        add_full_lbl.setStyleSheet("color: #6a7487; font-size: 11px;")
        add_full_layout.addWidget(add_full_lbl)
        add_full.mousePressEvent = lambda e: webbrowser.open(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        grid_full.addWidget(add_full, row, col)

        self.stack.addWidget(self.view_full)

        # ---------------------------------------------------------------------
        # 1. VIEW LIST: LISTA SLIM VERTICAL (340px)
        # ---------------------------------------------------------------------
        self.view_list = QtWidgets.QWidget(self)
        layout_list = QtWidgets.QVBoxLayout(self.view_list)
        layout_list.setContentsMargins(0, 0, 0, 0)
        layout_list.setSpacing(8)

        for tool in flow_hub_core.TOOLS_CATALOG:
            row_item = CompactListRowWidget(tool, parent=self)
            row_item.clicked.connect(self.on_tool_clicked)
            layout_list.addWidget(row_item)

        layout_list.addStretch()
        self.stack.addWidget(self.view_list)

        # ---------------------------------------------------------------------
        # 2. VIEW DOCK: RÉGUA DOCK HORIZONTAL
        # ---------------------------------------------------------------------
        self.view_dock = QtWidgets.QWidget(self)
        layout_dock = QtWidgets.QHBoxLayout(self.view_dock)
        layout_dock.setContentsMargins(0, 0, 0, 0)
        layout_dock.setSpacing(8)
        layout_dock.setAlignment(QtCore.Qt.AlignCenter)

        # Botão esquerdo da régua: Badge Flow Hub e atalho de layout
        dock_top = QtWidgets.QPushButton(self.view_dock)
        dock_top.setFixedSize(46, 46)
        dock_top.setCursor(QtCore.Qt.PointingHandCursor)
        dock_top.setToolTip("Flow Hub • Clique para trocar de Layout")
        pix_hub = get_tool_pixmap("flow_hub", 30, 30)
        if not pix_hub.isNull():
            dock_top.setIcon(QtGui.QIcon(pix_hub))
            dock_top.setIconSize(QtCore.QSize(30, 30))
        dock_top.setStyleSheet('''
            QPushButton {
                background-color: #222631;
                border: 1px solid rgba(255, 255, 255, 0.15);
                border-radius: 10px;
                padding: 0px;
                outline: none;
            }
            QPushButton:hover {
                background-color: #2c3242;
                border: 1px solid #ffffff;
            }
            QPushButton:focus {
                outline: none;
            }
        ''')
        dock_top.clicked.connect(lambda: self.show_layout_menu(pos=dock_top.mapToGlobal(QtCore.QPoint(0, dock_top.height() + 4))))
        layout_dock.addWidget(dock_top)

        sep_d1 = QtWidgets.QFrame(self.view_dock)
        sep_d1.setFixedSize(1, 26)
        sep_d1.setStyleSheet("background-color: rgba(255, 255, 255, 0.1);")
        layout_dock.addWidget(sep_d1)

        for tool in flow_hub_core.TOOLS_CATALOG:
            dock_btn = DockIconButton(tool, parent=self)
            dock_btn.clicked.connect(self.on_tool_clicked)
            layout_dock.addWidget(dock_btn)

        sep_d2 = QtWidgets.QFrame(self.view_dock)
        sep_d2.setFixedSize(1, 26)
        sep_d2.setStyleSheet("background-color: rgba(255, 255, 255, 0.1);")
        layout_dock.addWidget(sep_d2)

        # Botão de fechar direito da régua
        dock_close = QtWidgets.QPushButton("✕", self.view_dock)
        dock_close.setFixedSize(24, 24)
        dock_close.setCursor(QtCore.Qt.PointingHandCursor)
        dock_close.setToolTip("Fechar Flow Hub")
        dock_close.setStyleSheet('''
            QPushButton {
                background: rgba(255, 255, 255, 0.05);
                color: #8a94a6;
                font-size: 11px;
                border: none;
                border-radius: 12px;
            }
            QPushButton:hover {
                background: rgba(255, 50, 50, 0.4);
                color: #ffffff;
            }
        ''')
        dock_close.clicked.connect(self.close)
        layout_dock.addWidget(dock_close)

        self.stack.addWidget(self.view_dock)

        # ---------------------------------------------------------------------
        # 3. VIEW GRID: GRADE BOLSO 2x3 (280px)
        # ---------------------------------------------------------------------
        self.view_grid = QtWidgets.QWidget(self)
        layout_grid = QtWidgets.QGridLayout(self.view_grid)
        layout_grid.setContentsMargins(0, 0, 0, 0)
        layout_grid.setHorizontalSpacing(8)
        layout_grid.setVerticalSpacing(8)

        r, c = 0, 0
        for tool in flow_hub_core.TOOLS_CATALOG:
            tile = PocketTileWidget(tool, parent=self)
            tile.clicked.connect(self.on_tool_clicked)
            layout_grid.addWidget(tile, r, c)
            c += 1
            if c > 1:
                c = 0
                r += 1

        # Slot Add Pocket
        add_pocket = QtWidgets.QFrame(self)
        add_pocket.setCursor(QtCore.Qt.PointingHandCursor)
        add_pocket.setFixedHeight(68)
        add_pocket.setStyleSheet("border: 1px dashed rgba(255,255,255,0.14); border-radius: 10px;")
        add_p_lay = QtWidgets.QVBoxLayout(add_pocket)
        add_p_lay.setAlignment(QtCore.Qt.AlignCenter)
        add_p_lbl = QtWidgets.QLabel("+ Novo", add_pocket)
        add_p_lbl.setStyleSheet("color: #6a7487; font-size: 11px;")
        add_p_lay.addWidget(add_p_lbl)
        add_pocket.mousePressEvent = lambda e: webbrowser.open(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        layout_grid.addWidget(add_pocket, r, c)

        self.stack.addWidget(self.view_grid)

        # ---------------------------------------------------------------------
        # 4. VIEW RAIL: TRILHO LATERAL ULTRA-FINO (64px)
        # ---------------------------------------------------------------------
        self.view_rail = QtWidgets.QWidget(self)
        layout_rail = QtWidgets.QVBoxLayout(self.view_rail)
        layout_rail.setContentsMargins(0, 4, 0, 4)
        layout_rail.setSpacing(8)
        layout_rail.setAlignment(QtCore.Qt.AlignCenter)

        # Botão superior da fita: Badge Flow Hub e atalho de layout
        rail_top = QtWidgets.QPushButton(self.view_rail)
        rail_top.setFixedSize(46, 46)
        rail_top.setCursor(QtCore.Qt.PointingHandCursor)
        rail_top.setToolTip("Flow Hub • Clique para trocar de Layout")
        pix_hub = get_tool_pixmap("flow_hub", 30, 30)
        if not pix_hub.isNull():
            rail_top.setIcon(QtGui.QIcon(pix_hub))
            rail_top.setIconSize(QtCore.QSize(30, 30))
        rail_top.setStyleSheet('''
            QPushButton {
                background-color: #222631;
                border: 1px solid rgba(255, 255, 255, 0.15);
                border-radius: 10px;
                padding: 0px;
                outline: none;
            }
            QPushButton:hover {
                background-color: #2c3242;
                border: 1px solid #ffffff;
            }
            QPushButton:focus {
                outline: none;
            }
        ''')
        rail_top.clicked.connect(lambda: self.show_layout_menu(pos=rail_top.mapToGlobal(QtCore.QPoint(rail_top.width() + 4, 0))))
        layout_rail.addWidget(rail_top)

        for tool in flow_hub_core.TOOLS_CATALOG:
            rail_btn = RailIconButton(tool, parent=self)
            rail_btn.clicked.connect(self.on_tool_clicked)
            layout_rail.addWidget(rail_btn)

        # Botão de fechar inferior do trilho
        rail_close = QtWidgets.QPushButton("✕", self.view_rail)
        rail_close.setFixedSize(24, 24)
        rail_close.setCursor(QtCore.Qt.PointingHandCursor)
        rail_close.setToolTip("Fechar Flow Hub")
        rail_close.setStyleSheet('''
            QPushButton {
                background: rgba(255, 255, 255, 0.05);
                color: #8a94a6;
                font-size: 11px;
                border: none;
                border-radius: 12px;
            }
            QPushButton:hover {
                background: rgba(255, 50, 50, 0.4);
                color: #ffffff;
            }
        ''')
        rail_close.clicked.connect(self.close)
        layout_rail.addWidget(rail_close)

        self.stack.addWidget(self.view_rail)

        self.root_layout.addWidget(self.stack)

        # =====================================================================
        # STATUS BAR / FOOTER (Aparece nos modos completos e lista)
        # =====================================================================
        self.footer_widget = QtWidgets.QWidget(self)
        footer_layout = QtWidgets.QHBoxLayout(self.footer_widget)
        footer_layout.setContentsMargins(0, 0, 0, 0)

        self.status_label = QtWidgets.QLabel(f"Pronto • {len(flow_hub_core.TOOLS_CATALOG)} Ferramentas", self)
        self.status_label.setStyleSheet("font-size: 11px; color: #6a7487;")
        footer_layout.addWidget(self.status_label)

        footer_layout.addStretch()

        try:
            import flow_feedback_dialog as ffd
            self.btn_feedback = QtWidgets.QPushButton(ffd.get_feedback_button_label("pt"), self)
            self.btn_feedback.setToolTip(ffd.get_feedback_button_tooltip("pt"))
            ffd.style_footer_feedback_button(self.btn_feedback, is_dark=True, accent="#3FB8AF", compact=False)
            self.btn_feedback.clicked.connect(
                lambda: ffd.show_feedback_dialog(self, tool_name="Flow Hub", version="1.0.7", lang="pt", theme="dark", accent="#3FB8AF")
            )
            footer_layout.addWidget(self.btn_feedback)
        except Exception:
            contact_btn = QtWidgets.QPushButton("WhatsApp", self)
            contact_btn.setCursor(QtCore.Qt.PointingHandCursor)
            contact_btn.clicked.connect(lambda: webbrowser.open("https://wa.me/5547997755904"))
            contact_btn.setStyleSheet("background: transparent; color: #3FB8AF; border: none; font-size: 11px; text-decoration: underline;")
            footer_layout.addWidget(contact_btn)

        self.root_layout.addWidget(self.footer_widget)

        self.central_widget.setStyleSheet("""
            QWidget#CentralContainer {
                background-color: rgba(22, 25, 33, 0.96);
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 16px;
            }
        """)

    # =========================================================================
    # APLICAÇÃO DINÂMICA DE LAYOUT
    # =========================================================================
    def apply_layout(self, layout_key, save=True):
        if layout_key not in self.LAYOUTS:
            layout_key = "full"

        self.current_layout = layout_key
        meta = self.LAYOUTS[layout_key]
        idx = meta["index"]
        w, h = meta["size"]

        # Atualiza o índice do StackedWidget
        self.stack.setCurrentIndex(idx)
        self.btn_layout_menu.setText(f"{meta['name']} ▾")

        # Ajusta elementos específicos para cada layout
        if layout_key == "dock":
            # Régua Horizontal Ultra-Fina (sem header padrão para manter o formato régua dock compacto)
            self.header_widget.hide()
            self.footer_widget.hide()
            self.sep.hide()
            self.root_layout.setContentsMargins(8, 8, 8, 8)
            self.root_layout.setSpacing(0)
        elif layout_key == "rail":
            # Trilho Lateral Ultra-Fino (sem header padrão para não estrangular os botões)
            self.header_widget.hide()
            self.footer_widget.hide()
            self.sep.hide()
            self.root_layout.setContentsMargins(8, 8, 8, 8)
            self.root_layout.setSpacing(0)
        elif layout_key in ["list", "grid"]:
            # Modos Compactos Verticais
            self.header_widget.show()
            self.root_layout.setContentsMargins(16, 14, 16, 12)
            self.root_layout.setSpacing(10)
            self.sep.show()
            self.footer_widget.show()
            self.search_input.hide()
            self.app_title.show()
            self.app_title.setText("FLOW HUB")
        else:
            # Modo Full Dashboard
            self.header_widget.show()
            self.root_layout.setContentsMargins(18, 16, 18, 14)
            self.root_layout.setSpacing(12)
            self.sep.show()
            self.footer_widget.show()
            self.search_input.show()
            self.app_title.show()
            self.app_title.setText("FLOW HUB")

        self.setFixedSize(w, h)

        if save:
            self.config["active_layout"] = layout_key
            flow_hub_core.save_config(self.config)

    def show_layout_menu(self, pos=None):
        """Menu popup elegante para escolher entre qualquer um dos 5 layouts."""
        if not isinstance(pos, QtCore.QPoint):
            pos = None
        menu = QtWidgets.QMenu(self)
        menu.setStyleSheet("""
            QMenu {
                background-color: #1a1d24;
                color: #f0f3f8;
                border: 1px solid rgba(0, 210, 255, 0.35);
                border-radius: 8px;
                padding: 6px;
                font-size: 12px;
            }
            QMenu::item {
                padding: 6px 20px;
                border-radius: 4px;
            }
            QMenu::item:selected {
                background-color: rgba(0, 210, 255, 0.2);
                color: #00d2ff;
            }
            QMenu::separator {
                height: 1px;
                background: rgba(255, 255, 255, 0.08);
                margin: 4px 6px;
            }
        """)

        for key, meta in self.LAYOUTS.items():
            prefix = "✓  " if key == self.current_layout else "    "
            act = menu.addAction(f"{prefix}{meta['name']}")
            act.triggered.connect(lambda checked=False, k=key: self.apply_layout(k))

        menu.addSeparator()
        act_close = menu.addAction("✕  Fechar Flow Hub")
        act_close.triggered.connect(self.close)

        if pos is not None:
            menu.exec_(pos)
        elif self.btn_layout_menu and self.btn_layout_menu.isVisible():
            menu.exec_(self.btn_layout_menu.mapToGlobal(QtCore.QPoint(0, self.btn_layout_menu.height() + 4)))
        else:
            menu.exec_(QtGui.QCursor.pos())

    def contextMenuEvent(self, event):
        self.show_layout_menu(pos=event.globalPos())
        event.accept()

    def on_tool_clicked(self, tool_id):
        tool = next((t for t in flow_hub_core.TOOLS_CATALOG if t["id"] == tool_id), None)
        if tool:
            self.status_label.setText(f"Iniciando {tool['name']}...")
            QtWidgets.QApplication.processEvents()

            success = flow_hub_core.launch_tool(tool_id)
            if success:
                self.status_label.setText(f"✓ {tool['name']} aberto!")
            else:
                self.status_label.setText(f"Aviso: erro ao abrir {tool['name']}.")

    def filter_tools(self, query):
        q = query.strip().lower()
        for card, tool_data in self.cards_full:
            name = tool_data.get("name", "").lower()
            desc = tool_data.get("description", "").lower()
            terms = tool_data.get("search_terms", "").lower()

            if not q or (q in name or q in desc or q in terms):
                card.show()
            else:
                card.hide()

    def mousePressEvent(self, event):
        if event.button() == QtCore.Qt.LeftButton:
            self._drag_pos = event.globalPos() - self.frameGeometry().topLeft()
            event.accept()
        elif event.button() == QtCore.Qt.RightButton:
            self.show_layout_menu(pos=event.globalPos())
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() & QtCore.Qt.LeftButton and self._drag_pos is not None:
            self.move(event.globalPos() - self._drag_pos)
            event.accept()

    def mouseReleaseEvent(self, event):
        if self._drag_pos is not None and event.button() == QtCore.Qt.LeftButton:
            self._drag_pos = None
            self._save_window_position()
        super().mouseReleaseEvent(event)

    def hideEvent(self, event):
        self._save_window_position()
        super().hideEvent(event)

    def _save_window_position(self):
        x, y = self.x(), self.y()
        config = flow_hub_core.load_config()
        if (config.get("window_x"), config.get("window_y")) != (x, y):
            config.update(window_x=x, window_y=y)
            flow_hub_core.save_config(config)
        self.config.update(window_x=x, window_y=y)


def get_hub_window(parent=None):
    global _hub_window_instance
    app = QtWidgets.QApplication.instance()
    if not app:
        app = QtWidgets.QApplication(sys.argv)

    try:
        if _hub_window_instance is not None:
            _hub_window_instance.isVisible()
    except Exception:
        _hub_window_instance = None

    if _hub_window_instance is None:
        if app:
            for w in app.topLevelWidgets():
                if w.objectName() == "FlowHubMainWindow":
                    try:
                        w.close()
                        w.deleteLater()
                    except Exception:
                        pass
        if not parent:
            parent = flow_hub_core.get_max_main_window()
        _hub_window_instance = FlowHubUI(parent=parent)

    return _hub_window_instance


def show_hub():
    win = get_hub_window()
    win.show()
    win.raise_()
    win.activateWindow()
    return win


def toggle_hub():
    win = get_hub_window()
    if win.isVisible():
        win.hide()
    else:
        win.show()
        win.raise_()
        win.activateWindow()


def close_hub():
    global _hub_window_instance
    if _hub_window_instance:
        _hub_window_instance.close()
        _hub_window_instance = None
