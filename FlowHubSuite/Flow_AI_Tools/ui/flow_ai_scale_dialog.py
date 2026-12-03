# -*- coding: utf-8 -*-
"""
================================================================================
Script:       flow_ai_scale_dialog.py
Version:      1.37.0
Last Updated: 2026-11-27
Description:  Flow AI Tools - Floating Scale & People/Vehicle Asset Browser
              Janela de catálogo flutuante de alta definição (3 colunas, busca em tempo real,
              suporte completo a temas Dark/Light e idiomas PT / EN / ES).
================================================================================
"""
__version__ = "1.37.0"
SCRIPT_VERSION = "1.30.0"

import ctypes
import os
import sys

try:
    from PySide6 import QtCore, QtGui, QtWidgets
except ImportError:
    from PySide2 import QtCore, QtGui, QtWidgets

core_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "core")
if core_dir not in sys.path:
    sys.path.insert(0, core_dir)

import flow_ai_scale_manager
from flow_ai_floating_header import FloatingHeader, FloatingToolDialog
from flow_ai_spinbox import ScrubDoubleSpinBox
from flow_ai_styles import get_stylesheet, scale_stylesheet
from flow_ai_ui_scale import WidgetScale

# Dicionário oficial de traduções da galeria
GALLERY_TRANSLATIONS = {
    "pt": {
        "window_title": "Flow AI Tools — Placeholders de Composição",
        "search_ph": "Filtrar modelos (ex: bike, carro, sedan, sentada, pet)...",
        "main_all": "Todos ({n})",
        "main_people": "Pessoas ({n})",
        "main_vehicles": "Veículos ({n})",
        "main_vasos": "Vasos ({n})",
        "main_varanda": "Mobiliário ({n})",
        "main_arvores": "Árvores ({n})",
        "main_urbano": "Urbano ({n})",
        "main_pets": "Pets ({n})",
        "cat_all": "Todos ({n})",
        "cat_men": "Homens",
        "cat_women": "Mulheres",
        "cat_sitting": "Sentados",
        "cat_activity": "Atividades",
        "cat_vehicles": "Veículos",
        "cat_vasos": "Vasos",
        "cat_varanda": "Mobiliário",
        "lbl_floor_z": "Piso Z:",
        "tip_visibility": "Visibilidade dos modelos inseridos. 0 = invisível; 1 = totalmente visível.",
        "chk_floor_only": "Apenas Piso Z",
        "chk_floor_only_tip": "Ignora superfícies/tetos acima e posiciona direto na altura do Piso Z.",
        "chk_replace": "Substituir Seleção",
        "chk_replace_tip": "Se um elemento de escala já estiver selecionado na cena, substitui mantendo posição e rotação.",
        "chk_close": "Fechar ao Inserir",
        "btn_insert": "+ INSERIR MODELO NA CENA",
        "btn_close": "Fechar",
        "tip_search": "Digite para filtrar modelos por nome, categoria ou palavra-chave",
        "tip_spn_z": "Cota Z de referência do piso (em centímetros) para inserir o modelo",
        "tip_chk_close": "Fecha o catálogo automaticamente após inserir um modelo na cena",
        "tip_btn_insert": "Inserir o modelo selecionado na cena na cota Z configurada",
        "tip_btn_close": "Fechar o Catálogo de Assets",
        "st_hint": "Dê duplo clique ou selecione e clique em Inserir.",
        "st_selected_fmt": "Selecionado: <b>{name}</b> ({height})",
        "st_inserted_fmt": "✓ Modelo '{name}' inserido no piso Z = {z:.1f} cm!",
        "st_error_fmt": "Erro: {err}",
    },
    "en": {
        "window_title": "Flow AI Tools — Composition Placeholders",
        "search_ph": "Filter models (e.g. bike, car, sedan, sitting, pet)...",
        "main_all": "All ({n})",
        "main_people": "People ({n})",
        "main_vehicles": "Vehicles ({n})",
        "main_vasos": "Planters ({n})",
        "main_varanda": "Furniture ({n})",
        "main_arvores": "Trees ({n})",
        "main_urbano": "Urban ({n})",
        "main_pets": "Pets ({n})",
        "cat_all": "All ({n})",
        "cat_men": "Men",
        "cat_women": "Women",
        "cat_sitting": "Sitting",
        "cat_activity": "Activities",
        "cat_vehicles": "Vehicles",
        "cat_vasos": "Planters",
        "cat_varanda": "Furniture",
        "lbl_floor_z": "Floor Z:",
        "tip_visibility": "Visibility of inserted models. 0 = invisible; 1 = fully visible.",
        "chk_floor_only": "Floor Z Only",
        "chk_floor_only_tip": "Ignores overhanging roofs/surfaces and places directly on Floor Z.",
        "chk_replace": "Replace Selected",
        "chk_replace_tip": "If a scale asset is already selected in scene, replace it preserving position and rotation.",
        "chk_close": "Close on Insert",
        "btn_insert": "+ INSERT MODEL IN SCENE",
        "btn_close": "Close",
        "tip_search": "Type to filter models by name, category, or keyword",
        "tip_spn_z": "Reference floor Z elevation (in centimeters) for model placement",
        "tip_chk_close": "Automatically close catalog after inserting a model into the scene",
        "tip_btn_insert": "Insert selected model into the scene at the configured Z elevation",
        "tip_btn_close": "Close Asset Catalog",
        "st_hint": "Double click or select and click Insert.",
        "st_selected_fmt": "Selected: <b>{name}</b> ({height})",
        "st_inserted_fmt": "✓ Model '{name}' inserted on floor Z = {z:.1f} cm!",
        "st_error_fmt": "Error: {err}",
    },
    "es": {
        "window_title": "Flow AI Tools — Placeholders de Composición",
        "search_ph": "Filtrar modelos (ej: bici, auto, sedán, sentada, pet)...",
        "main_all": "Todos ({n})",
        "main_people": "Personas ({n})",
        "main_vehicles": "Vehículos ({n})",
        "main_vasos": "Macetas ({n})",
        "main_varanda": "Mobiliario ({n})",
        "main_arvores": "Árboles ({n})",
        "main_urbano": "Urbano ({n})",
        "main_pets": "Pets ({n})",
        "cat_all": "Todos ({n})",
        "cat_men": "Hombres",
        "cat_women": "Mujeres",
        "cat_sitting": "Sentados",
        "cat_activity": "Actividades",
        "cat_vehicles": "Vehículos",
        "cat_vasos": "Macetas",
        "cat_varanda": "Mobiliario",
        "lbl_floor_z": "Suelo Z:",
        "tip_visibility": "Visibilidad de los modelos insertados. 0 = invisible; 1 = totalmente visible.",
        "chk_floor_only": "Solo Suelo Z",
        "chk_floor_only_tip": "Ignora techos/superficies superiores y coloca directo en Suelo Z.",
        "chk_replace": "Reemplazar Selección",
        "chk_replace_tip": "Si un elemento de escala ya está seleccionado en la escena, lo reemplaza conservando posición y rotación.",
        "chk_close": "Cerrar al Insertar",
        "btn_insert": "+ INSERTAR MODELO EN ESCENA",
        "btn_close": "Cerrar",
        "tip_search": "Escribe para filtrar modelos por nombre, categoría o palabra clave",
        "tip_spn_z": "Cota Z de referencia del suelo (en centímetros) para insertar el modelo",
        "tip_chk_close": "Cierra el catálogo automáticamente tras insertar un modelo en la escena",
        "tip_btn_insert": "Insertar el modelo seleccionado en la escena en la cota Z configurada",
        "tip_btn_close": "Cerrar el Catálogo de Assets",
        "st_hint": "Haga doble clic o seleccione y haga clic en Insertar.",
        "st_selected_fmt": "Seleccionado: <b>{name}</b> ({height})",
        "st_inserted_fmt": "✓ Modelo '{name}' insertado en el suelo Z = {z:.1f} cm!",
        "st_error_fmt": "Error: {err}",
    }
}

class ScaleCardWidget(QtWidgets.QFrame):
    """Card individual com thumbnail PNG transparente de alta definição e suporte a Drag & Drop na Viewport."""
    
    clicked = QtCore.Signal(str)                   # model_id
    double_clicked = QtCore.Signal(str)            # model_id
    viewport_drop_requested = QtCore.Signal(str, int, int)  # model_id, screen_x, screen_y
    
    def __init__(self, model_info, is_dark=True, lang="pt", parent=None):
        super(ScaleCardWidget, self).__init__(parent)
        self.raw_info = model_info
        self.model_id = model_info["id"]
        self.is_dark = is_dark
        self.lang = lang
        self.is_selected = False
        self.ui_scale = 1.0
        self._drag_start_pos = None
        
        self.setObjectName("ScaleCard")
        self.setCursor(QtCore.Qt.PointingHandCursor)
        self.setMinimumSize(125, 155)
        self.setMaximumWidth(150)
        
        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(4)
        
        # Container da Thumbnail com fundo sutil
        self.img_container = QtWidgets.QFrame()
        self.img_container.setObjectName("ImgBox")
        img_box_layout = QtWidgets.QVBoxLayout(self.img_container)
        img_box_layout.setContentsMargins(2, 2, 2, 2)
        img_box_layout.setAlignment(QtCore.Qt.AlignCenter)
        
        self.lbl_thumb = QtWidgets.QLabel()
        self.lbl_thumb.setAlignment(QtCore.Qt.AlignCenter)
        self.lbl_thumb.setFixedSize(110, 105)
        
        img_box_layout.addWidget(self.lbl_thumb)
        layout.addWidget(self.img_container)
        self.refresh_thumbnail()

        # Labels de Título e Metadados com Tradução
        loc = flow_ai_scale_manager.get_localized_model_info(self.model_id, lang=self.lang)
        self.lbl_name = QtWidgets.QLabel(loc["name"])
        self.lbl_name.setObjectName("CardTitle")
        self.lbl_name.setAlignment(QtCore.Qt.AlignCenter)
        self.lbl_name.setWordWrap(True)
        layout.addWidget(self.lbl_name)

        self.lbl_meta = QtWidgets.QLabel(f"{loc['height']} • {loc['tag']}")
        self.lbl_meta.setObjectName("CardMeta")
        self.lbl_meta.setAlignment(QtCore.Qt.AlignCenter)
        layout.addWidget(self.lbl_meta)
        self.update_style()

    def refresh_thumbnail(self):
        thumb_path = flow_ai_scale_manager.get_model_thumbnail_path(self.model_id, style="trans")
        if thumb_path and os.path.exists(thumb_path):
            pix = QtGui.QPixmap(thumb_path)
            scaled_pix = pix.scaled(
                self.lbl_thumb.size(),
                QtCore.Qt.KeepAspectRatio, 
                QtCore.Qt.SmoothTransformation
            )
            self.lbl_thumb.setPixmap(scaled_pix)
        else:
            self.lbl_thumb.setText("No Preview")

    def update_language(self, lang):
        self.lang = lang
        loc = flow_ai_scale_manager.get_localized_model_info(self.model_id, lang=lang)
        if loc:
            self.lbl_name.setText(loc["name"])
            self.lbl_meta.setText(f"{loc['height']} • {loc['tag']}")

    def update_theme(self, is_dark):
        self.is_dark = is_dark
        self.update_style()

    def update_style(self):
        accent = "#3FB8AF" if self.is_dark else "#2FA098"
        if self.is_dark:
            bg_card = "#1C2024" if not self.is_selected else "rgba(63, 184, 175, 0.16)"
            bg_img = "#16191D"
            border = accent if self.is_selected else "rgba(255, 255, 255, 0.09)"
            text_title = "#E6E8EA"
            text_meta = "#8B9399"
        else:
            bg_card = "#FFFFFF" if not self.is_selected else "rgba(47, 160, 152, 0.10)"
            bg_img = "#F4F6F8"
            border = accent if self.is_selected else "rgba(0, 0, 0, 0.11)"
            text_title = "#111827"
            text_meta = "#6B7280"
            
        style = f"""
            QFrame#ScaleCard {{
                background-color: {bg_card};
                border: 1px solid {border};
                border-radius: 8px;
            }}
            QFrame#ScaleCard:hover {{
                border: 1px solid {accent};
            }}
            QFrame#ImgBox {{
                background-color: {bg_img};
                border-radius: 6px;
                border: none;
            }}
            QLabel#CardTitle {{
                color: {text_title};
                font-family: 'Segoe UI', Arial, sans-serif;
                font-size: 10px;
                font-weight: 600;
                background: transparent;
            }}
            QLabel#CardMeta {{
                color: {text_meta};
                font-family: 'Segoe UI', Arial, sans-serif;
                font-size: 8.5px;
                background: transparent;
            }}
        """
        self.setStyleSheet(scale_stylesheet(style, self.ui_scale))

    def set_selected(self, selected=True):
        self.is_selected = selected
        self.update_style()

    def mousePressEvent(self, event):
        if event.button() == QtCore.Qt.LeftButton:
            self._drag_start_pos = event.pos()
        super(ScaleCardWidget, self).mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if not (event.buttons() & QtCore.Qt.LeftButton):
            return
        if hasattr(self, "_drag_start_pos") and self._drag_start_pos:
            dist = (event.pos() - self._drag_start_pos).manhattanLength()
            if dist >= QtWidgets.QApplication.startDragDistance():
                self._start_drag()
                return
        super(ScaleCardWidget, self).mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() == QtCore.Qt.LeftButton:
            if hasattr(self, "_drag_start_pos") and self._drag_start_pos:
                dist = (event.pos() - self._drag_start_pos).manhattanLength()
                if dist < QtWidgets.QApplication.startDragDistance():
                    self.clicked.emit(self.model_id)
            self._drag_start_pos = None
        super(ScaleCardWidget, self).mouseReleaseEvent(event)

    def _get_physical_cursor_pos(self):
        """Retorna (x, y) em pixels físicos da tela (compatível com windows.getWindowPos do 3ds Max)."""
        try:
            class _POINT(ctypes.Structure):
                _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]
            pt = _POINT()
            if ctypes.windll.user32.GetCursorPos(ctypes.byref(pt)):
                return int(pt.x), int(pt.y)
        except Exception:
            pass
        p = QtGui.QCursor.pos()
        return p.x(), p.y()

    def _start_drag(self):
        drag = QtGui.QDrag(self)
        mime = QtCore.QMimeData()
        mime.setText(f"FLOW_SCALE_MODEL:{self.model_id}")
        drag.setMimeData(mime)
        
        if hasattr(self, "lbl_thumb") and self.lbl_thumb.pixmap():
            pix = self.lbl_thumb.pixmap()
            if not pix.isNull():
                drag.setPixmap(pix.scaled(60, 60, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation))
                drag.setHotSpot(QtCore.QPoint(30, 55))

        floor_z = 0.0
        floor_only = False
        win = self.window()
        if win is not None:
            if hasattr(win, "spn_z"):
                floor_z = win.spn_z.value()
            if hasattr(win, "chk_floor_only"):
                floor_only = win.chk_floor_only.isChecked()

        preview_active = flow_ai_scale_manager.begin_drag_preview(self.model_id)
        last_pos = [None]
        timer = None
        if preview_active:
            timer = QtCore.QTimer(self)
            timer.setInterval(33)
            def _on_tick():
                cur = self._get_physical_cursor_pos()
                if cur != last_pos[0]:
                    last_pos[0] = cur
                    flow_ai_scale_manager.update_drag_preview(cur[0], cur[1], floor_z=floor_z, floor_only=floor_only)
            timer.timeout.connect(_on_tick)
            timer.start()

        try:
            drag.exec_(QtCore.Qt.CopyAction)
        finally:
            if timer is not None:
                timer.stop()
                timer.deleteLater()
            if preview_active:
                flow_ai_scale_manager.end_drag_preview()
        
        drop_x, drop_y = self._get_physical_cursor_pos()
        self.viewport_drop_requested.emit(self.model_id, drop_x, drop_y)

    def mouseDoubleClickEvent(self, event):
        if event.button() == QtCore.Qt.LeftButton:
            self.double_clicked.emit(self.model_id)
        super(ScaleCardWidget, self).mouseDoubleClickEvent(event)


class FlowScaleGalleryDialog(FloatingToolDialog):
    """Catálogo flutuante completo de modelos de escalas e veículos (33 assets)."""
    
    person_inserted = QtCore.Signal(str, float) # name, floor_z
    
    def __init__(self, current_floor_z=0.0, theme="dark", lang="pt", parent=None, ui_scale=1.0):
        super(FlowScaleGalleryDialog, self).__init__(parent)
        self.current_floor_z = float(current_floor_z)
        self.theme = theme
        self.lang = lang if lang in ["pt", "en", "es"] else "pt"
        self.is_dark = (theme == "dark")
        self.selected_model_id = "Homem_em_Pe"
        self.card_widgets = []
        
        self.setWindowFlags(QtCore.Qt.Tool | QtCore.Qt.FramelessWindowHint)
        self._widget_scale = WidgetScale()
        self.ui_scale = 1.0
        self.resize(550, 680)
        self.setMinimumSize(460, 520)
        
        self.init_ui()
        self.apply_theme_styling()
        self.retranslate_dialog()
        self.filter_cards()
        self.set_ui_scale(ui_scale)

    def set_ui_scale(self, scale):
        previous = self.ui_scale
        size = self.size()
        self.ui_scale = scale
        self._widget_scale.apply(self, scale)
        self.apply_theme_styling()
        self.header.refresh_icon()
        for card in self.card_widgets:
            card.ui_scale = scale
            card.update_style()
            card.refresh_thumbnail()
        self.resize(size * (scale / previous))

    def _tr(self, key, default=None, **kwargs):
        t = GALLERY_TRANSLATIONS.get(self.lang, GALLERY_TRANSLATIONS["pt"])
        val = t.get(key, default if default is not None else key)
        if kwargs:
            try:
                val = val.format(**kwargs)
            except Exception:
                pass
        return val

    def init_ui(self):
        outer = QtWidgets.QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)
        self.header = FloatingHeader(self, pin=False)
        outer.addWidget(self.header)
        self.body = QtWidgets.QWidget()
        outer.addWidget(self.body, 1)
        main_layout = QtWidgets.QVBoxLayout(self.body)
        main_layout.setContentsMargins(12, 12, 12, 12)
        main_layout.setSpacing(8)
        
        # --- HEADER / SEARCH BAR ---
        header_row = QtWidgets.QHBoxLayout()
        header_row.setSpacing(6)
        
        self.txt_search = QtWidgets.QLineEdit()
        self.txt_search.setObjectName("SearchInput")
        self.txt_search.setClearButtonEnabled(True)
        self.txt_search.textChanged.connect(self.filter_cards)
        header_row.addWidget(self.txt_search)
        
        main_layout.addLayout(header_row)
        
        # --- MAIN DIVISION TABS (2x4 Grid) ---
        self.main_tabs_row = QtWidgets.QGridLayout()
        self.main_tabs_row.setSpacing(4)

        self.main_cat_group = QtWidgets.QButtonGroup(self)
        self.main_cat_group.setExclusive(True)
        self.main_cat_buttons = {}
        for idx, mcid in enumerate(["all", "pessoas", "veiculos", "vasos", "arvores", "varanda", "urbano", "pets"]):
            btn = QtWidgets.QPushButton("")
            btn.setObjectName("MainCatTab")
            btn.setCheckable(True)
            btn.setProperty("main_cat_id", mcid)
            btn.setCursor(QtCore.Qt.PointingHandCursor)
            btn.setFixedHeight(26)
            if idx == 0:
                btn.setChecked(True)
            self.main_cat_group.addButton(btn, idx)
            btn.toggled.connect(self._on_main_cat_changed)
            self.main_tabs_row.addWidget(btn, idx // 4, idx % 4)
            self.main_cat_buttons[mcid] = btn

        main_layout.addLayout(self.main_tabs_row)

        # --- SUB-CATEGORY CHIPS (Pessoas) ---
        self.chips_widget = QtWidgets.QWidget()
        self.chips_row = QtWidgets.QHBoxLayout(self.chips_widget)
        self.chips_row.setContentsMargins(0, 0, 0, 0)
        self.chips_row.setSpacing(4)

        self.cat_group = QtWidgets.QButtonGroup(self)
        self.cat_group.setExclusive(True)

        self.cat_buttons = {}
        cat_ids = ["all", "homem", "mulher", "sentado", "atividade"]

        for idx, cid in enumerate(cat_ids):
            btn = QtWidgets.QPushButton("")
            btn.setCheckable(True)
            btn.setProperty("cat_id", cid)
            btn.setCursor(QtCore.Qt.PointingHandCursor)
            if idx == 0:
                btn.setChecked(True)
            self.cat_group.addButton(btn, idx)
            btn.toggled.connect(self.filter_cards)
            self.chips_row.addWidget(btn)
            self.cat_buttons[cid] = btn

        self.chips_widget.setVisible(False)
        main_layout.addWidget(self.chips_widget)
        
        # --- SCROLLABLE GRID DE CARDS ---
        self.scroll_area = QtWidgets.QScrollArea()
        self.scroll_area.setObjectName("CardsScrollArea")
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        
        self.grid_container = QtWidgets.QWidget()
        self.grid_container.setObjectName("GridContainer")
        self.grid_layout = QtWidgets.QGridLayout(self.grid_container)
        self.grid_layout.setContentsMargins(4, 4, 4, 4)
        self.grid_layout.setSpacing(8)
        
        # Criar os 19 cards
        for model in flow_ai_scale_manager.MODELS_METADATA:
            card = ScaleCardWidget(model, is_dark=self.is_dark, lang=self.lang)
            card.clicked.connect(self.on_card_clicked)
            card.double_clicked.connect(self.on_card_double_clicked)
            card.viewport_drop_requested.connect(self.on_card_viewport_drop)
            self.card_widgets.append(card)
            
        self.scroll_area.setWidget(self.grid_container)
        main_layout.addWidget(self.scroll_area)
        
        # --- FOOTER / ACTION BAR ---
        footer_frame = QtWidgets.QFrame()
        footer_frame.setObjectName("FooterFrame")
        footer_layout = QtWidgets.QVBoxLayout(footer_frame)
        footer_layout.setContentsMargins(6, 6, 6, 6)
        footer_layout.setSpacing(6)
        
        # Linha de Opções (Piso, Substituição e Fechar)
        opts_row = QtWidgets.QHBoxLayout()
        opts_row.setSpacing(6)
        
        self.lbl_piso = QtWidgets.QLabel("Piso Z:")
        self.lbl_piso.setStyleSheet("font-weight: bold; font-size: 10px;")
        self.spn_z = ScrubDoubleSpinBox(1.0, default=0.0)
        self.spn_z.setRange(-10000.0, 10000.0)
        self.spn_z.setValue(self.current_floor_z)
        self.spn_z.setSuffix(" cm")
        self.spn_z.setFixedWidth(85)
        
        self.chk_floor_only = QtWidgets.QCheckBox("")
        self.chk_floor_only.setChecked(False)

        self.chk_replace = QtWidgets.QCheckBox("")
        self.chk_replace.setChecked(True)

        self.lbl_visibility = QtWidgets.QLabel("Vis.")
        self.spn_visibility = ScrubDoubleSpinBox(0.01, default=1.0)
        self.spn_visibility.setRange(0.0, 1.0)
        self.spn_visibility.setDecimals(2)
        self.spn_visibility.setSingleStep(0.05)
        self.spn_visibility.setValue(1.0)
        self.spn_visibility.setFixedWidth(60)
        self.lbl_visibility.setBuddy(self.spn_visibility)
        
        self.chk_close_on_insert = QtWidgets.QCheckBox("")
        self.chk_close_on_insert.setChecked(False)
        
        opts_row.addWidget(self.lbl_piso)
        opts_row.addWidget(self.spn_z)
        opts_row.addWidget(self.chk_floor_only)
        opts_row.addWidget(self.chk_replace)
        opts_row.addStretch()
        opts_row.addWidget(self.lbl_visibility)
        opts_row.addWidget(self.spn_visibility)
        opts_row.addWidget(self.chk_close_on_insert)
        footer_layout.addLayout(opts_row)
        
        # Botões Principais de Ação
        act_row = QtWidgets.QHBoxLayout()
        act_row.setSpacing(6)
        
        self.lbl_status = QtWidgets.QLabel("")
        self.lbl_status.setStyleSheet("color: #8e8a80; font-size: 9.5px;")
        
        self.btn_insert = QtWidgets.QPushButton("")
        self.btn_insert.setObjectName("PrimaryAccentBtn")
        self.btn_insert.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_insert.setFixedHeight(30)
        self.btn_insert.clicked.connect(self.insert_selected)
        
        self.btn_close = QtWidgets.QPushButton("")
        self.btn_close.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_close.setFixedWidth(70)
        self.btn_close.setFixedHeight(30)
        self.btn_close.clicked.connect(self.close)
        
        act_row.addWidget(self.lbl_status, 1)
        act_row.addWidget(self.btn_insert)
        act_row.addWidget(self.btn_close)
        footer_layout.addLayout(act_row)
        
        main_layout.addWidget(footer_frame)

    def retranslate_dialog(self):
        """Atualiza todos os textos para o idioma ativo (PT / EN / ES)."""
        self.setWindowTitle(self._tr("window_title"))
        title, subtitle = {
            "pt": ("CATÁLOGO DE ASSETS", "Placeholders de composição"),
            "en": ("ASSET CATALOG", "Composition Placeholders"),
            "es": ("CATÁLOGO DE ASSETS", "Marcadores de composición"),
        }[self.lang]
        self.header.title.setText(title)
        self.header.subtitle.setText(subtitle)
        self.header.badge.setText(str(len(self.card_widgets)))
        self.header.badge.show()
        self.header.close_button.setToolTip(self._tr("btn_close"))
        self.txt_search.setPlaceholderText(self._tr("search_ph"))
        
        # Main Division Tabs
        people_cats = {"homem", "mulher", "sentado", "atividade", "outros"}
        people_count = sum(1 for c in self.card_widgets if c.raw_info.get("cat") in people_cats)
        vehicle_count = sum(1 for c in self.card_widgets if c.raw_info.get("cat") == "veiculo")
        vasos_count = sum(1 for c in self.card_widgets if c.raw_info.get("cat") == "vasos")
        varanda_count = sum(1 for c in self.card_widgets if c.raw_info.get("cat") == "varanda")
        arvores_count = sum(1 for c in self.card_widgets if c.raw_info.get("cat") == "arvores")
        urbano_count = sum(1 for c in self.card_widgets if c.raw_info.get("cat") == "urbano")
        pets_count = sum(1 for c in self.card_widgets if c.raw_info.get("cat") == "pets")
        if "all" in getattr(self, "main_cat_buttons", {}):
            self.main_cat_buttons["all"].setText(self._tr("main_all", n=len(self.card_widgets)))
        if "pessoas" in getattr(self, "main_cat_buttons", {}):
            self.main_cat_buttons["pessoas"].setText(self._tr("main_people", n=people_count))
        if "veiculos" in getattr(self, "main_cat_buttons", {}):
            self.main_cat_buttons["veiculos"].setText(self._tr("main_vehicles", n=vehicle_count))
        if "vasos" in getattr(self, "main_cat_buttons", {}):
            self.main_cat_buttons["vasos"].setText(self._tr("main_vasos", n=vasos_count))
        if "varanda" in getattr(self, "main_cat_buttons", {}):
            self.main_cat_buttons["varanda"].setText(self._tr("main_varanda", n=varanda_count))
        if "arvores" in getattr(self, "main_cat_buttons", {}):
            self.main_cat_buttons["arvores"].setText(self._tr("main_arvores", n=arvores_count))
        if "urbano" in getattr(self, "main_cat_buttons", {}):
            self.main_cat_buttons["urbano"].setText(self._tr("main_urbano", n=urbano_count))
        if "pets" in getattr(self, "main_cat_buttons", {}):
            self.main_cat_buttons["pets"].setText(self._tr("main_pets", n=pets_count))

        # Category Buttons (Sub-chips de Pessoas)
        if "all" in self.cat_buttons:
            self.cat_buttons["all"].setText(self._tr("cat_all", n=people_count))
        if "homem" in self.cat_buttons:
            self.cat_buttons["homem"].setText(self._tr("cat_men"))
        if "mulher" in self.cat_buttons:
            self.cat_buttons["mulher"].setText(self._tr("cat_women"))
        if "sentado" in self.cat_buttons:
            self.cat_buttons["sentado"].setText(self._tr("cat_sitting"))
        if "atividade" in self.cat_buttons:
            self.cat_buttons["atividade"].setText(self._tr("cat_activity"))
            
        self.txt_search.setToolTip(self._tr("tip_search"))
        self.lbl_piso.setText(self._tr("lbl_floor_z"))
        self.spn_z.setToolTip(self._tr("tip_spn_z"))
        self.lbl_visibility.setToolTip(self._tr("tip_visibility"))
        self.spn_visibility.setToolTip(self._tr("tip_visibility"))
        self.spn_visibility.setAccessibleName(self._tr("tip_visibility"))
        self.chk_floor_only.setText(self._tr("chk_floor_only"))
        self.chk_floor_only.setToolTip(self._tr("chk_floor_only_tip"))
        self.chk_replace.setText(self._tr("chk_replace"))
        self.chk_replace.setToolTip(self._tr("chk_replace_tip"))
        self.chk_close_on_insert.setText(self._tr("chk_close"))
        self.chk_close_on_insert.setToolTip(self._tr("tip_chk_close"))
        self.btn_insert.setText(self._tr("btn_insert"))
        self.btn_insert.setToolTip(self._tr("tip_btn_insert"))
        self.btn_close.setText(self._tr("btn_close"))
        self.btn_close.setToolTip(self._tr("tip_btn_close"))
        
        # Status Label
        if self.selected_model_id:
            loc = flow_ai_scale_manager.get_localized_model_info(self.selected_model_id, lang=self.lang)
            if loc:
                self.lbl_status.setText(self._tr("st_selected_fmt", name=loc["name"], height=loc["height"]))
        else:
            self.lbl_status.setText(self._tr("st_hint"))
            
        # Update Cards
        for card in self.card_widgets:
            card.update_language(self.lang)

    def set_language(self, lang):
        """Altera dinamicamente o idioma da janela."""
        if lang in ["pt", "en", "es"] and lang != self.lang:
            self.lang = lang
            self.retranslate_dialog()

    def set_theme(self, theme):
        """Altera dinamicamente o tema (dark / light)."""
        self.theme = theme
        self.is_dark = (theme == "dark")
        self.apply_theme_styling()
        for card in self.card_widgets:
            card.update_theme(self.is_dark)

    def apply_theme_styling(self):
        if self.is_dark:
            accent = "#3FB8AF"
            accent_hover = "#55CBC2"
            accent_text = "#0F1113"
            bg = "#0F1113"
            surface = "#1C2024"
            text = "#E6E8EA"
            input_bg = "#16191D"
            border = "rgba(255, 255, 255, 0.09)"
        else:
            accent = "#2FA098"
            accent_hover = "#278A83"
            accent_text = "#ffffff"
            bg = "#F4F6F8"
            surface = "#EAECEF"
            text = "#111827"
            input_bg = "#FFFFFF"
            border = "rgba(0, 0, 0, 0.11)"

        local_style = f"""
            QDialog {{
                background-color: {bg};
                color: {text};
                font-family: 'Segoe UI', Arial, sans-serif;
            }}
            QLineEdit#SearchInput {{
                background-color: {input_bg};
                color: {text};
                border: 1px solid {border};
                border-radius: 6px;
                padding: 6px 8px;
                font-size: 11px;
            }}
            QLineEdit#SearchInput:focus {{
                border: 1px solid {accent};
            }}
            QPushButton {{
                background-color: {surface};
                color: {text};
                border: 1px solid {border};
                border-radius: 6px;
                padding: 4px 10px;
                font-size: 10px;
                font-weight: 600;
            }}
            QPushButton:checked {{
                background-color: {accent};
                color: {accent_text};
                border: 1px solid {accent};
            }}
            QPushButton#PrimaryAccentBtn {{
                background-color: {accent};
                color: {accent_text};
                border: none;
                border-radius: 6px;
                font-weight: bold;
                font-size: 11px;
                padding: 6px 14px;
            }}
            QPushButton#PrimaryAccentBtn:hover {{
                background-color: {accent_hover};
            }}
            QScrollArea#CardsScrollArea {{
                background-color: transparent;
                border: 1px solid {border};
                border-radius: 8px;
            }}
            QWidget#GridContainer {{
                background-color: transparent;
            }}
            QFrame#FooterFrame {{
                background-color: {surface};
                border: 1px solid {border};
                border-radius: 8px;
            }}
            QCheckBox {{
                color: {text};
                font-size: 9.5px;
            }}
            QDoubleSpinBox {{
                background-color: {input_bg};
                color: {text};
                border: 1px solid {border};
                border-radius: 4px;
                padding: 2px 4px;
            }}
        """
        self.setStyleSheet(get_stylesheet(self.theme, self.ui_scale) +
                           scale_stylesheet(local_style, self.ui_scale))

    def _on_main_cat_changed(self, checked=False):
        selected_main = self.main_cat_group.checkedButton()
        mcid = selected_main.property("main_cat_id") if selected_main else "all"
        if hasattr(self, "chips_widget"):
            self.chips_widget.setVisible(mcid == "pessoas")
        if mcid != "pessoas" and "all" in self.cat_buttons:
            self.cat_buttons["all"].setChecked(True)
        self.filter_cards()

    def filter_cards(self):
        query = self.txt_search.text().lower().strip()
        selected_main = self.main_cat_group.checkedButton() if hasattr(self, "main_cat_group") else None
        mcid = selected_main.property("main_cat_id") if selected_main else "all"
        selected_btn = self.cat_group.checkedButton()
        cat_id = selected_btn.property("cat_id") if selected_btn else "all"
        
        # Limpar layout de grid
        for i in reversed(range(self.grid_layout.count())):
            item = self.grid_layout.itemAt(i)
            if item.widget():
                item.widget().hide()
                self.grid_layout.removeWidget(item.widget())
                
        visible_cards = []
        for card in self.card_widgets:
            m = card.raw_info
            loc = flow_ai_scale_manager.get_localized_model_info(m["id"], lang=self.lang)
            name_text = loc["name"].lower() if loc else m["id"].lower()
            tag_text = loc["tag"].lower() if loc else ""
            
            match_search = (query in name_text) or (query in tag_text) or (query in m["id"].lower())
            if mcid == "pessoas":
                match_main = (m["cat"] in {"homem", "mulher", "sentado", "atividade", "outros"})
                match_cat = (cat_id == "all") or (m["cat"] == cat_id)
            elif mcid == "veiculos":
                match_main = (m["cat"] == "veiculo")
                match_cat = True
            elif mcid == "vasos":
                match_main = (m["cat"] == "vasos")
                match_cat = True
            elif mcid == "varanda":
                match_main = (m["cat"] == "varanda")
                match_cat = True
            elif mcid == "arvores":
                match_main = (m["cat"] == "arvores")
                match_cat = True
            elif mcid == "urbano":
                match_main = (m["cat"] == "urbano")
                match_cat = True
            elif mcid == "pets":
                match_main = (m["cat"] == "pets")
                match_cat = True
            else:
                match_main = True
                match_cat = True
            if match_search and match_main and match_cat:
                visible_cards.append(card)
                
        cols = 3
        for idx, card in enumerate(visible_cards):
            r = idx // cols
            c = idx % cols
            self.grid_layout.addWidget(card, r, c)
            card.show()
            
        # Selecionar o primeiro se nada estiver selecionado
        if visible_cards:
            found_sel = any(c.model_id == self.selected_model_id for c in visible_cards)
            if not found_sel:
                self.selected_model_id = visible_cards[0].model_id
            for c in visible_cards:
                c.set_selected(c.model_id == self.selected_model_id)

    def on_card_clicked(self, model_id):
        self.selected_model_id = model_id
        for card in self.card_widgets:
            card.set_selected(card.model_id == model_id)
        loc = flow_ai_scale_manager.get_localized_model_info(model_id, lang=self.lang)
        if loc:
            self.lbl_status.setText(self._tr("st_selected_fmt", name=loc["name"], height=loc["height"]))

    def on_card_double_clicked(self, model_id):
        self.selected_model_id = model_id
        for card in self.card_widgets:
            card.set_selected(card.model_id == model_id)
        self.insert_selected()

    def on_card_viewport_drop(self, model_id, screen_x, screen_y):
        floor_z = self.spn_z.value()
        floor_only = self.chk_floor_only.isChecked()
        res = flow_ai_scale_manager.drop_scale_model_at_screen_pos(
            model_id, screen_x, screen_y, floor_z=floor_z, lang=self.lang,
            floor_only=floor_only, visibility=self.spn_visibility.value()
        )
        if res.get("success"):
            name = res.get("dummy_name", model_id)
            msg = self._tr("st_inserted_fmt", name=name, z=floor_z)
            self.lbl_status.setStyleSheet("color: #3FB8AF; font-weight: bold; font-size: 10px;")
            self.lbl_status.setText(msg)
            self.person_inserted.emit(name, floor_z)
            if self.chk_close_on_insert.isChecked():
                self.accept()
        else:
            err = res.get("error", "Unknown error")
            if "fora da viewport" not in err.lower():
                self.lbl_status.setStyleSheet("color: #ff4d4f; font-size: 9.5px;")
                self.lbl_status.setText(self._tr("st_error_fmt", err=err))

    def insert_selected(self):
        if not self.selected_model_id:
            return
            
        floor_z = self.spn_z.value()
        replace = self.chk_replace.isChecked()
        
        res = flow_ai_scale_manager.merge_scale_model(
            model_id=self.selected_model_id,
            floor_z=floor_z,
            replace_selected=replace,
            lang=self.lang,
            visibility=self.spn_visibility.value()
        )
        
        if res.get("success"):
            name = res.get("dummy_name", self.selected_model_id)
            msg = self._tr("st_inserted_fmt", name=name, z=floor_z)
            self.lbl_status.setStyleSheet("color: #3FB8AF; font-weight: bold; font-size: 10px;")
            self.lbl_status.setText(msg)
            self.person_inserted.emit(name, floor_z)
            
            if self.chk_close_on_insert.isChecked():
                self.accept()
        else:
            err = res.get("error", "Unknown error")
            self.lbl_status.setStyleSheet("color: #ff4d4f; font-size: 9.5px;")
            self.lbl_status.setText(self._tr("st_error_fmt", err=err))
