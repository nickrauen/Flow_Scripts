# -*- coding: utf-8 -*-

"""
================================================================================
Script:       flow_passes_studio_window.py
Version:      1.0.1
Last Updated: 2026-11-19
Description:  Interface gráfica oficial do Flow AI Passes & Vision Studio
================================================================================
"""
__version__ = "1.0.1"
SCRIPT_VERSION = "1.0.1"

import os
import sys

# Garante inclusão de diretórios locais
pkg_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.abspath(os.path.join(pkg_dir, ".."))
for p in [pkg_dir, parent_dir]:
    if p not in sys.path:
        sys.path.insert(0, p)

try:
    from PySide6 import QtWidgets, QtCore, QtGui
except ImportError:
    from PySide2 import QtWidgets, QtCore, QtGui

import flow_passes_engine as engine

try:
    from pymxs import runtime as rt
except ImportError:
    rt = None

# -----------------------------------------------------------------------------
# PALETA DE CORES FLOW SCRIPTS OFICIAL
# -----------------------------------------------------------------------------
BRAND_ACCENT_DARK = "#3FB8AF"
BRAND_ACCENT_LIGHT = "#2FA098"

def get_studio_stylesheet(theme="dark"):
    is_dark = (theme == "dark")
    
    if is_dark:
        accent = BRAND_ACCENT_DARK
        accent_hover = "#55CBC2"
        accent_active = "#2B8F88"
        accent_text = "#0F1113"
        bg = "#0F1113"
        bg_surface = "#1C2024"
        bg_card = "#16191D"
        text = "#E6E8EA"
        text_soft = "#CBD5E1"
        text_muted = "#8B9399"
        line = "rgba(255, 255, 255, 0.09)"
        line_hover = "rgba(255, 255, 255, 0.24)"
        input_bg = "#16191D"
        input_border = "#262A30"
    else:
        accent = BRAND_ACCENT_LIGHT
        accent_hover = "#278A83"
        accent_active = "#1F6E68"
        accent_text = "#ffffff"
        bg = "#F4F6F8"
        bg_surface = "#EAECEF"
        bg_card = "#FFFFFF"
        text = "#111827"
        text_soft = "#374151"
        text_muted = "#6B7280"
        line = "rgba(0, 0, 0, 0.11)"
        line_hover = "rgba(0, 0, 0, 0.28)"
        input_bg = "#FFFFFF"
        input_border = "#CBD5E1"

    return f"""
    QWidget {{
        background-color: {bg};
        color: {text};
        font-family: "Segoe UI", Arial, sans-serif;
        font-size: 11px;
    }}

    #MainWindow {{
        background-color: {bg};
        border: 1px solid {line};
    }}

    /* Header */
    #HeaderFrame {{
        background-color: {bg_surface};
        border-bottom: 1px solid {line};
        padding: 8px 12px;
    }}

    #TitleLabel {{
        font-family: "Segoe UI Semibold", "Segoe UI", Arial, sans-serif;
        font-size: 13px;
        font-weight: 700;
        color: {text};
        letter-spacing: 0.05em;
    }}

    #SubtitleLabel {{
        font-family: "Segoe UI", Arial, sans-serif;
        font-size: 9px;
        color: {accent};
        font-weight: 700;
        letter-spacing: 0.12em;
        text-transform: uppercase;
    }}

    #VersionBadge {{
        background-color: {"rgba(63, 184, 175, 0.15)" if is_dark else "rgba(63, 184, 175, 0.10)"};
        border: 1px solid {"rgba(63, 184, 175, 0.40)" if is_dark else "rgba(63, 184, 175, 0.30)"};
        border-radius: 9px;
        color: {accent};
        font-family: "Segoe UI Semibold", "Segoe UI", Arial, sans-serif;
        font-size: 9px;
        font-weight: 700;
        padding: 2px 8px;
    }}

    /* Card Frame */
    .CardFrame, #CardFrame {{
        background-color: {bg_card};
        border: 1px solid {line};
        border-radius: 8px;
        padding: 10px;
    }}

    .SectionTitle {{
        font-family: "Segoe UI Semibold", "Segoe UI", Arial, sans-serif;
        font-size: 11.5px;
        font-weight: 700;
        color: {text};
        margin-bottom: 4px;
    }}

    /* Tab Widget & Tab Bar (Pill System) */
    QTabWidget::pane {{
        border: 1px solid {line};
        border-radius: 8px;
        background-color: {bg_surface};
        padding: 10px;
    }}

    QTabBar::tab {{
        background-color: {bg_card};
        color: {text_soft};
        border: 1px solid {line};
        border-radius: 13px;
        padding: 5px 12px;
        margin-right: 6px;
        margin-bottom: 8px;
        font-weight: 600;
        font-size: 10.5px;
    }}

    QTabBar::tab:selected {{
        background-color: {accent};
        color: {accent_text};
        border: 1px solid {accent};
    }}

    QTabBar::tab:hover:!selected {{
        border: 1px solid {line_hover};
        color: {text};
    }}

    /* Botões Pill */
    QPushButton {{
        background-color: {bg_card};
        color: {text};
        border: 1px solid {line};
        border-radius: 13px;
        padding: 4px 12px;
        min-height: 20px;
        font-weight: 600;
    }}

    QPushButton:hover {{
        border: 1px solid {line_hover};
        background-color: {"#23282E" if is_dark else "#E2E6EB"};
    }}

    QPushButton:pressed {{
        background-color: {"#16191D" if is_dark else "#D8DEE6"};
    }}

    QPushButton:checked {{
        background-color: {accent};
        color: {accent_text};
        border: 1px solid {accent};
    }}

    /* Botão Primário (Teal Accent) */
    QPushButton#PrimaryButton, .PrimaryButton {{
        background-color: {accent};
        color: {accent_text};
        border: 1px solid {accent};
        font-weight: 700;
    }}

    QPushButton#PrimaryButton:hover, .PrimaryButton:hover {{
        background-color: {accent_hover};
        border: 1px solid {accent_hover};
    }}

    QPushButton#PrimaryButton:pressed, .PrimaryButton:pressed {{
        background-color: {accent_active};
    }}

    /* Campos de Entrada */
    QLineEdit, QDoubleSpinBox, QSpinBox, QComboBox {{
        background-color: {input_bg};
        border: 1px solid {input_border};
        border-radius: 6px;
        color: {text};
        padding: 3px 6px;
        min-height: 20px;
    }}

    QLineEdit:focus, QDoubleSpinBox:focus, QSpinBox:focus, QComboBox:focus {{
        border: 1px solid {accent};
    }}

    QTextEdit {{
        background-color: {input_bg};
        border: 1px solid {input_border};
        border-radius: 6px;
        color: {text};
        padding: 6px;
        font-family: "Consolas", "Courier New", monospace;
        font-size: 10px;
    }}

    QTextEdit:focus {{
        border: 1px solid {accent};
    }}

    QComboBox::drop-down {{
        border: none;
        width: 18px;
    }}

    /* Sliders */
    QSlider::groove:horizontal {{
        height: 4px;
        background: {line};
        border-radius: 2px;
    }}

    QSlider::sub-page:horizontal {{
        background: {accent};
        border-radius: 2px;
    }}

    QSlider::handle:horizontal {{
        background: #ffffff;
        border: 1px solid {accent};
        width: 12px;
        height: 12px;
        margin: -4px 0;
        border-radius: 6px;
    }}

    /* CheckBox */
    QCheckBox {{
        color: {text_soft};
        spacing: 6px;
    }}

    QCheckBox::indicator {{
        width: 14px;
        height: 14px;
        border: 1px solid {input_border};
        border-radius: 3px;
        background-color: {input_bg};
    }}

    QCheckBox::indicator:checked {{
        background-color: {accent};
        border: 1px solid {accent};
    }}

    /* Status Bar */
    #StatusBar {{
        background-color: {bg_surface};
        border-top: 1px solid {line};
        padding: 4px 8px;
        font-size: 9.5px;
        color: {text_muted};
    }}
    """

class PassesStudioWindow(QtWidgets.QMainWindow):
    """Janela independente do Flow AI Passes & Vision Studio."""
    
    def __init__(self, parent=None):
        super(PassesStudioWindow, self).__init__(parent)
        self.setObjectName("MainWindow")
        self.setWindowTitle("Flow AI - Passes & Vision Studio v1.0.1")
        self.resize(520, 680)
        self.setMinimumSize(460, 560)
        
        # Garante que fique no topo da viewport no 3ds Max
        self.setWindowFlags(QtCore.Qt.Window)
        
        self.cur_theme = "dark"
        self._init_ui()
        self._apply_theme()
        self._refresh_camera_info()
        self._auto_fit_depth_range()

    def _init_ui(self):
        main_widget = QtWidgets.QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QtWidgets.QVBoxLayout(main_widget)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(8)

        # ---------------------------------------------------------------------
        # 1. HEADER BRANDING
        # ---------------------------------------------------------------------
        header = QtWidgets.QFrame()
        header.setObjectName("HeaderFrame")
        header_layout = QtWidgets.QHBoxLayout(header)
        header_layout.setContentsMargins(4, 4, 4, 4)
        
        title_box = QtWidgets.QVBoxLayout()
        title_box.setSpacing(1)
        self.lbl_title = QtWidgets.QLabel("FLOW SCRIPTS")
        self.lbl_title.setObjectName("TitleLabel")
        self.lbl_subtitle = QtWidgets.QLabel("AI PASSES & VISION STUDIO")
        self.lbl_subtitle.setObjectName("SubtitleLabel")
        title_box.addWidget(self.lbl_title)
        title_box.addWidget(self.lbl_subtitle)
        header_layout.addLayout(title_box)

        header_layout.addStretch()

        self.lbl_version = QtWidgets.QLabel("v1.0.1")
        self.lbl_version.setObjectName("VersionBadge")
        header_layout.addWidget(self.lbl_version)

        self.btn_theme = QtWidgets.QPushButton("🌙")
        self.btn_theme.setFixedSize(28, 26)
        self.btn_theme.setToolTip("Alternar tema Dark / Light")
        self.btn_theme.clicked.connect(self._toggle_theme)
        header_layout.addWidget(self.btn_theme)

        main_layout.addWidget(header)

        # ---------------------------------------------------------------------
        # 2. CAMERA CONTEXT BAR
        # ---------------------------------------------------------------------
        cam_bar = QtWidgets.QHBoxLayout()
        self.lbl_active_cam = QtWidgets.QLabel("📷 Câmera Ativa: Detectando...")
        self.lbl_active_cam.setStyleSheet("font-weight: 600; color: #CBD5E1;")
        cam_bar.addWidget(self.lbl_active_cam)
        cam_bar.addStretch()
        
        self.btn_ref_cam = QtWidgets.QPushButton("Atualizar")
        self.btn_ref_cam.setFixedSize(70, 24)
        self.btn_ref_cam.clicked.connect(self._refresh_camera_info)
        cam_bar.addWidget(self.btn_ref_cam)
        main_layout.addLayout(cam_bar)

        # ---------------------------------------------------------------------
        # 3. TAB WIDGET
        # ---------------------------------------------------------------------
        self.tabs = QtWidgets.QTabWidget()
        
        # Criação das 4 Abas
        self.tab_passes = self._build_tab_passes()
        self.tab_mask = self._build_tab_mask()
        self.tab_prompt = self._build_tab_prompt()
        self.tab_export = self._build_tab_export()

        self.tabs.addTab(self.tab_passes, "🎯 Passes ControlNet")
        self.tabs.addTab(self.tab_mask, "✂️ Smart Masking")
        self.tabs.addTab(self.tab_prompt, "🧠 Prompt & Vision")
        self.tabs.addTab(self.tab_export, "🚀 Export & Pipeline")

        main_layout.addWidget(self.tabs, 1)

        # ---------------------------------------------------------------------
        # 4. STATUS BAR
        # ---------------------------------------------------------------------
        self.lbl_status = QtWidgets.QLabel("Pronto. Selecione um passe ou exporte o lote.")
        self.lbl_status.setObjectName("StatusBar")
        main_layout.addWidget(self.lbl_status)

    # =========================================================================
    # TAB 1: PASSES CONTROLNET (DEPTH & NORMALS)
    # =========================================================================
    def _build_tab_passes(self):
        w = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(w)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(10)

        # Card: Viewport Live Preview
        card_preview = QtWidgets.QFrame()
        card_preview.setObjectName("CardFrame")
        cp_layout = QtWidgets.QVBoxLayout(card_preview)
        
        lbl_p_title = QtWidgets.QLabel("Pré-Visualização em Tempo Real na Viewport:")
        lbl_p_title.setStyleSheet("font-weight: bold;")
        cp_layout.addWidget(lbl_p_title)

        btns_preview = QtWidgets.QHBoxLayout()
        self.btn_prev_none = QtWidgets.QPushButton("Shaded (Original)")
        self.btn_prev_none.setCheckable(True)
        self.btn_prev_none.setChecked(True)
        self.btn_prev_none.clicked.connect(lambda: self._set_preview_mode("none"))

        self.btn_prev_depth = QtWidgets.QPushButton("🎯 Z-Depth Map")
        self.btn_prev_depth.setCheckable(True)
        self.btn_prev_depth.clicked.connect(lambda: self._set_preview_mode("depth"))

        self.btn_prev_norm = QtWidgets.QPushButton("🌐 Surface Normals")
        self.btn_prev_norm.setCheckable(True)
        self.btn_prev_norm.clicked.connect(lambda: self._set_preview_mode("normals"))

        # Grupo exclusivo
        self.prev_group = QtWidgets.QButtonGroup(self)
        self.prev_group.addButton(self.btn_prev_none)
        self.prev_group.addButton(self.btn_prev_depth)
        self.prev_group.addButton(self.btn_prev_norm)

        btns_preview.addWidget(self.btn_prev_none)
        btns_preview.addWidget(self.btn_prev_depth)
        btns_preview.addWidget(self.btn_prev_norm)
        cp_layout.addLayout(btns_preview)
        layout.addWidget(card_preview)

        # Card: Z-Depth Controls
        card_depth = QtWidgets.QFrame()
        card_depth.setObjectName("CardFrame")
        cd_layout = QtWidgets.QVBoxLayout(card_depth)
        
        lbl_d_title = QtWidgets.QLabel("Calibração de Z-Depth (Profundidade):")
        lbl_d_title.setStyleSheet("font-weight: bold; color: #3FB8AF;")
        cd_layout.addWidget(lbl_d_title)

        near_row = QtWidgets.QHBoxLayout()
        near_row.addWidget(QtWidgets.QLabel("Near Clip (Branco):"))
        self.spn_near = QtWidgets.QDoubleSpinBox()
        self.spn_near.setRange(0.1, 100000.0)
        self.spn_near.setValue(20.0)
        self.spn_near.valueChanged.connect(self._on_depth_params_changed)
        near_row.addWidget(self.spn_near)
        cd_layout.addLayout(near_row)

        far_row = QtWidgets.QHBoxLayout()
        far_row.addWidget(QtWidgets.QLabel("Far Clip (Preto):"))
        self.spn_far = QtWidgets.QDoubleSpinBox()
        self.spn_far.setRange(1.0, 1000000.0)
        self.spn_far.setValue(1000.0)
        self.spn_far.valueChanged.connect(self._on_depth_params_changed)
        far_row.addWidget(self.spn_far)
        cd_layout.addLayout(far_row)

        depth_actions = QtWidgets.QHBoxLayout()
        self.btn_autofit = QtWidgets.QPushButton("⚡ Auto-Fit Câmera & Cena")
        self.btn_autofit.clicked.connect(self._auto_fit_depth_range)
        depth_actions.addWidget(self.btn_autofit)

        self.chk_invert_depth = QtWidgets.QCheckBox("Inverter (Preto próximo / Branco distante)")
        self.chk_invert_depth.stateChanged.connect(self._on_depth_params_changed)
        depth_actions.addWidget(self.chk_invert_depth)
        cd_layout.addLayout(depth_actions)

        layout.addWidget(card_depth)

        # Card: Surface Normals Controls
        card_norm = QtWidgets.QFrame()
        card_norm.setObjectName("CardFrame")
        cn_layout = QtWidgets.QVBoxLayout(card_norm)
        
        lbl_n_title = QtWidgets.QLabel("Configurações de Surface Normals:")
        lbl_n_title.setStyleSheet("font-weight: bold; color: #3FB8AF;")
        cn_layout.addWidget(lbl_n_title)

        norm_row = QtWidgets.QHBoxLayout()
        norm_row.addWidget(QtWidgets.QLabel("Espaço de Coordenadas:"))
        self.cmb_coordspace = QtWidgets.QComboBox()
        self.cmb_coordspace.addItems(["Camera Space (Padrão ComfyUI / ControlNet)", "World Space"])
        self.cmb_coordspace.currentIndexChanged.connect(self._on_normal_params_changed)
        norm_row.addWidget(self.cmb_coordspace)
        cn_layout.addLayout(norm_row)

        self.chk_invert_green = QtWidgets.QCheckBox("Inverter Canal Verde (Compatibilidade DirectX / OpenGL)")
        self.chk_invert_green.stateChanged.connect(self._on_normal_params_changed)
        cn_layout.addWidget(self.chk_invert_green)

        layout.addWidget(card_norm)

        # Quick Capture Button
        self.btn_quick_pass_cap = QtWidgets.QPushButton("📸 Capturar Passe Ativo Agora")
        self.btn_quick_pass_cap.setObjectName("PrimaryButton")
        self.btn_quick_pass_cap.setFixedHeight(30)
        self.btn_quick_pass_cap.clicked.connect(self._capture_active_pass)
        layout.addWidget(self.btn_quick_pass_cap)

        layout.addStretch()
        return w

    # =========================================================================
    # TAB 2: SMART MASKING & INPAINTING
    # =========================================================================
    def _build_tab_mask(self):
        w = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(w)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(10)

        card_mask = QtWidgets.QFrame()
        card_mask.setObjectName("CardFrame")
        cm_layout = QtWidgets.QVBoxLayout(card_mask)

        lbl_m_title = QtWidgets.QLabel("Máscaras de Inpainting (ComfyUI / Photoshop):")
        lbl_m_title.setStyleSheet("font-weight: bold; color: #3FB8AF;")
        cm_layout.addWidget(lbl_m_title)

        self.lbl_sel_count = QtWidgets.QLabel("Objetos Selecionados na Cena: 0")
        self.lbl_sel_count.setStyleSheet("color: #CBD5E1; font-weight: 600;")
        cm_layout.addWidget(self.lbl_sel_count)

        self.chk_invert_mask = QtWidgets.QCheckBox("Inverter Máscara (Preto = Selecionado, Branco = Resto)")
        cm_layout.addWidget(self.chk_invert_mask)

        btn_mask_cap = QtWidgets.QPushButton("✂️ Capturar Máscara P&B de Seleção")
        btn_mask_cap.setObjectName("PrimaryButton")
        btn_mask_cap.setFixedHeight(32)
        btn_mask_cap.clicked.connect(self._capture_selection_mask)
        cm_layout.addWidget(btn_mask_cap)

        cm_layout.addSpacing(6)
        lbl_mask_tip = QtWidgets.QLabel("Dica: Selecione paredes, piso, mobiliário ou paisagismo para regenerar apenas essa região via IA sem alterar o restante da imagem.")
        lbl_mask_tip.setWordWrap(True)
        lbl_mask_tip.setStyleSheet("color: #8e8a80; font-size: 9.5px;")
        cm_layout.addWidget(lbl_mask_tip)
        layout.addWidget(card_mask)

        # Card Clown Pass
        card_clown = QtWidgets.QFrame()
        card_clown.setObjectName("CardFrame")
        cc_layout = QtWidgets.QVBoxLayout(card_clown)

        lbl_c_title = QtWidgets.QLabel("Clown Pass / Material ID Pass:")
        lbl_c_title.setStyleSheet("font-weight: bold; color: #3FB8AF;")
        cc_layout.addWidget(lbl_c_title)

        lbl_c_desc = QtWidgets.QLabel("Aplica cores sólidas chapadas distintas por ID para isolamento e seleção rápida de qualquer elemento no Photoshop ou ComfyUI.")
        lbl_c_desc.setWordWrap(True)
        lbl_c_desc.setStyleSheet("color: #8e8a80; font-size: 9.5px;")
        cc_layout.addWidget(lbl_c_desc)

        btn_clown_cap = QtWidgets.QPushButton("🎭 Capturar Clown / ID Pass")
        btn_clown_cap.setFixedHeight(30)
        btn_clown_cap.clicked.connect(self._capture_clown_pass)
        cc_layout.addWidget(btn_clown_cap)

        layout.addWidget(card_clown)
        layout.addStretch()
        return w

    # =========================================================================
    # TAB 3: ARCHVIZ PROMPT & SCENE VISION
    # =========================================================================
    def _build_tab_prompt(self):
        w = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(w)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(8)

        # Top Button: Parse Scene
        btn_parse = QtWidgets.QPushButton("⚡ Analisar Cena & Gerar Prompt ArchViz")
        btn_parse.setObjectName("PrimaryButton")
        btn_parse.setFixedHeight(30)
        btn_parse.clicked.connect(self._generate_scene_prompt)
        layout.addWidget(btn_parse)

        # Meta indicators
        self.lbl_prompt_meta = QtWidgets.QLabel("📷 Lente: N/A | ☀️ Iluminação: N/A | 🧱 Materiais: N/A")
        self.lbl_prompt_meta.setStyleSheet("color: #CBD5E1; font-size: 9.5px;")
        self.lbl_prompt_meta.setWordWrap(True)
        layout.addWidget(self.lbl_prompt_meta)

        # Positive Prompt
        layout.addWidget(QtWidgets.QLabel("Positive Prompt (Descrição Técnica Especializada):"))
        self.txt_pos_prompt = QtWidgets.QTextEdit()
        self.txt_pos_prompt.setPlaceholderText("Clique em 'Analisar Cena' para extrair dados técnicos automaticamente...")
        self.txt_pos_prompt.setFixedHeight(110)
        layout.addWidget(self.txt_pos_prompt)

        # Negative Prompt
        layout.addWidget(QtWidgets.QLabel("Negative Prompt (Filtros de Qualidade ArchViz):"))
        self.txt_neg_prompt = QtWidgets.QTextEdit()
        self.txt_neg_prompt.setFixedHeight(55)
        layout.addWidget(self.txt_neg_prompt)

        # Copy Buttons
        copy_bar = QtWidgets.QHBoxLayout()
        btn_copy_pos = QtWidgets.QPushButton("📋 Copiar Positivo")
        btn_copy_pos.clicked.connect(lambda: self._copy_to_clip(self.txt_pos_prompt.toPlainText()))
        
        btn_copy_all = QtWidgets.QPushButton("📋 Copiar Tudo (.txt)")
        btn_copy_all.clicked.connect(self._copy_all_prompts)

        copy_bar.addWidget(btn_copy_pos)
        copy_bar.addWidget(btn_copy_all)
        layout.addLayout(copy_bar)

        layout.addStretch()
        return w

    # =========================================================================
    # TAB 4: EXPORT & PIPELINE
    # =========================================================================
    def _build_tab_export(self):
        w = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(w)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(8)

        # Output Folder
        card_dir = QtWidgets.QFrame()
        card_dir.setObjectName("CardFrame")
        cd_layout = QtWidgets.QVBoxLayout(card_dir)
        
        cd_layout.addWidget(QtWidgets.QLabel("Pasta de Exportação:"))
        f_row = QtWidgets.QHBoxLayout()
        default_dir = os.path.join(os.path.expanduser("~"), "Documents", "Flow_AI_Passes")
        os.makedirs(default_dir, exist_ok=True)
        self.txt_out_dir = QtWidgets.QLineEdit(default_dir)
        f_row.addWidget(self.txt_out_dir)

        btn_browse = QtWidgets.QPushButton("Procurar...")
        btn_browse.clicked.connect(self._browse_output_dir)
        f_row.addWidget(btn_browse)
        cd_layout.addLayout(f_row)

        comfy_row = QtWidgets.QHBoxLayout()
        btn_comfy = QtWidgets.QPushButton("📂 Usar Pasta ComfyUI/input")
        btn_comfy.clicked.connect(self._set_comfyui_folder)
        comfy_row.addWidget(btn_comfy)
        
        btn_open = QtWidgets.QPushButton("Abrir Pasta")
        btn_open.clicked.connect(self._open_output_folder)
        comfy_row.addWidget(btn_open)
        cd_layout.addLayout(comfy_row)

        layout.addWidget(card_dir)

        # Passes Selection Checkboxes
        card_passes = QtWidgets.QFrame()
        card_passes.setObjectName("CardFrame")
        cp_layout = QtWidgets.QVBoxLayout(card_passes)
        cp_layout.addWidget(QtWidgets.QLabel("Passes a Exportar no Lote:"))

        self.chk_exp_rgb = QtWidgets.QCheckBox("RGB Beauty Pass (Captura limpa da câmera)")
        self.chk_exp_rgb.setChecked(True)
        cp_layout.addWidget(self.chk_exp_rgb)

        self.chk_exp_depth = QtWidgets.QCheckBox("Z-Depth Map Pass (ControlNet Depth)")
        self.chk_exp_depth.setChecked(True)
        cp_layout.addWidget(self.chk_exp_depth)

        self.chk_exp_norm = QtWidgets.QCheckBox("Surface Normals Pass (ControlNet Normals)")
        self.chk_exp_norm.setChecked(True)
        cp_layout.addWidget(self.chk_exp_norm)

        self.chk_exp_mask = QtWidgets.QCheckBox("Selection Mask (se houver objetos selecionados)")
        self.chk_exp_mask.setChecked(True)
        cp_layout.addWidget(self.chk_exp_mask)

        self.chk_exp_prompt = QtWidgets.QCheckBox("ArchViz Prompt & Metadata (.txt / .json)")
        self.chk_exp_prompt.setChecked(True)
        cp_layout.addWidget(self.chk_exp_prompt)

        res_row = QtWidgets.QHBoxLayout()
        res_row.addWidget(QtWidgets.QLabel("Resolução Máxima:"))
        self.cmb_res = QtWidgets.QComboBox()
        self.cmb_res.addItems(["1024 px", "2048 px (Recomendado)", "3000 px (Ultra-Res)"])
        self.cmb_res.setCurrentIndex(1)
        res_row.addWidget(self.cmb_res)
        cp_layout.addLayout(res_row)

        layout.addWidget(card_passes)

        # Large Batch Export Button
        self.btn_batch_export = QtWidgets.QPushButton("🚀 EXPORTAR LOTE COMPLETO (1 CLIQUE)")
        self.btn_batch_export.setObjectName("PrimaryButton")
        self.btn_batch_export.setFixedHeight(36)
        self.btn_batch_export.clicked.connect(self._execute_batch_export)
        layout.addWidget(self.btn_batch_export)

        layout.addStretch()
        return w

    # =========================================================================
    # EVENT HANDLERS & ACTIONS
    # =========================================================================

    def _toggle_theme(self):
        self.cur_theme = "light" if self.cur_theme == "dark" else "dark"
        self.btn_theme.setText("☀️" if self.cur_theme == "dark" else "🌙")
        self._apply_theme()

    def _apply_theme(self):
        self.setStyleSheet(get_studio_stylesheet(self.cur_theme))

    def _refresh_camera_info(self):
        cam = engine.get_active_camera()
        if cam:
            self.lbl_active_cam.setText(f"📷 Câmera Ativa: {cam.name}")
        else:
            self.lbl_active_cam.setText("📷 Câmera Ativa: Nenhuma (Perspectiva)")
            
        try:
            sel_count = rt.selection.count if rt else 0
        except Exception:
            sel_count = 0
        self.lbl_sel_count.setText(f"Objetos Selecionados na Cena: {sel_count}")

    def _auto_fit_depth_range(self):
        min_z, max_z, rec_near, rec_far = engine.calculate_depth_bounds()
        self.spn_near.blockSignals(True)
        self.spn_far.blockSignals(True)
        self.spn_near.setValue(round(rec_near, 1))
        self.spn_far.setValue(round(rec_far, 1))
        self.spn_near.blockSignals(False)
        self.spn_far.blockSignals(False)
        self.lbl_status.setText(f"Depth calibrado: Near={rec_near:.1f}, Far={rec_far:.1f}")
        if self.btn_prev_depth.isChecked():
            self._set_preview_mode("depth")

    def _set_preview_mode(self, mode):
        coord = "camera" if self.cmb_coordspace.currentIndex() == 0 else "world"
        inv_green = self.chk_invert_green.isChecked()
        inv_depth = self.chk_invert_depth.isChecked()
        near = self.spn_near.value()
        far = self.spn_far.value()

        if mode == "none":
            self.btn_prev_none.setChecked(True)
            engine.set_viewport_pass_preview("none")
            self.lbl_status.setText("Viewport restaurada para Shaded padrão.")
        elif mode == "depth":
            self.btn_prev_depth.setChecked(True)
            engine.set_viewport_pass_preview("depth", near_val=near, far_val=far, invert_depth=inv_depth)
            self.lbl_status.setText("Preview Z-Depth ativo no Nitrous.")
        elif mode == "normals":
            self.btn_prev_norm.setChecked(True)
            engine.set_viewport_pass_preview("normals", coordspace=coord, invert_green=inv_green)
            self.lbl_status.setText("Preview Surface Normals ativo no Nitrous.")

    def _on_depth_params_changed(self):
        if self.btn_prev_depth.isChecked():
            self._set_preview_mode("depth")

    def _on_normal_params_changed(self):
        if self.btn_prev_norm.isChecked():
            self._set_preview_mode("normals")

    def _capture_active_pass(self):
        out_dir = self.txt_out_dir.text()
        mode = "depth" if self.btn_prev_depth.isChecked() else ("normals" if self.btn_prev_norm.isChecked() else "rgb")
        
        cam = engine.get_active_camera()
        cam_name = cam.name if cam else "Camera"
        filename = f"{cam_name}_{mode.capitalize()}.png"
        out_path = os.path.join(out_dir, filename)

        self.lbl_status.setText(f"Capturando passe {mode}...")
        QtWidgets.QApplication.processEvents()

        success = False
        if mode == "depth":
            success = engine.capture_pass_depth(out_path, near_val=self.spn_near.value(), far_val=self.spn_far.value(), invert=self.chk_invert_depth.isChecked())
        elif mode == "normals":
            coord = "camera" if self.cmb_coordspace.currentIndex() == 0 else "world"
            success = engine.capture_pass_normals(out_path, coordspace=coord, invert_green=self.chk_invert_green.isChecked())
        else:
            success = engine.capture_clean_frame(out_path)

        if success:
            self._copy_image_to_clipboard(out_path)
            self.lbl_status.setText(f"Passe '{filename}' capturado e copiado para o Clipboard!")
        else:
            self.lbl_status.setText("Falha na captura do passe.")

    def _capture_selection_mask(self):
        out_dir = self.txt_out_dir.text()
        cam = engine.get_active_camera()
        cam_name = cam.name if cam else "Camera"
        out_path = os.path.join(out_dir, f"{cam_name}_Mask.png")

        self.lbl_status.setText("Capturando máscara P&B...")
        QtWidgets.QApplication.processEvents()

        success = engine.capture_pass_mask(out_path, invert=self.chk_invert_mask.isChecked())
        if success:
            self._copy_image_to_clipboard(out_path)
            self.lbl_status.setText("Máscara P&B capturada e copiada para o Clipboard!")
        else:
            self.lbl_status.setText("Falha na captura da máscara (certifique-se de que há objetos selecionados).")

    def _capture_clown_pass(self):
        out_dir = self.txt_out_dir.text()
        cam = engine.get_active_camera()
        cam_name = cam.name if cam else "Camera"
        out_path = os.path.join(out_dir, f"{cam_name}_ClownID.png")

        self.lbl_status.setText("Capturando Clown / ID Pass...")
        QtWidgets.QApplication.processEvents()

        success = engine.capture_pass_clown(out_path)
        if success:
            self._copy_image_to_clipboard(out_path)
            self.lbl_status.setText("Clown Pass capturado e copiado para o Clipboard!")
        else:
            self.lbl_status.setText("Falha na captura do Clown Pass.")

    def _generate_scene_prompt(self):
        self.lbl_status.setText("Varrendo a cena e gerando prompt...")
        QtWidgets.QApplication.processEvents()

        data = engine.parse_scene_for_prompt()
        self.txt_pos_prompt.setPlainText(data["positive_prompt"])
        self.txt_neg_prompt.setPlainText(data["negative_prompt"])
        
        mats_str = ", ".join(data["materials_detected"][:4]) if data["materials_detected"] else "Vários"
        self.lbl_prompt_meta.setText(f"📷 {data['camera_meta']} | ☀️ {data['sun_condition']} | 🧱 Materiais: {mats_str}")
        self.lbl_status.setText("Prompt ArchViz gerado com sucesso!")

    def _browse_output_dir(self):
        folder = QtWidgets.QFileDialog.getExistingDirectory(self, "Selecionar Pasta de Exportação", self.txt_out_dir.text())
        if folder:
            self.txt_out_dir.setText(folder)

    def _set_comfyui_folder(self):
        common_paths = [
            r"C:\ComfyUI\input",
            r"C:\ComfyUI_windows_portable\ComfyUI\input",
            os.path.join(os.path.expanduser("~"), "ComfyUI", "input"),
            r"D:\ComfyUI\input",
            r"D:\ComfyUI_windows_portable\ComfyUI\input"
        ]
        found = False
        for p in common_paths:
            if os.path.exists(p):
                self.txt_out_dir.setText(p)
                self.lbl_status.setText(f"Pasta do ComfyUI encontrada: {p}")
                found = True
                break
        if not found:
            self.lbl_status.setText("Pasta do ComfyUI padrão não encontrada. Selecione manualmente.")
            self._browse_output_dir()

    def _open_output_folder(self):
        folder = self.txt_out_dir.text()
        if os.path.exists(folder):
            os.startfile(folder)

    def _execute_batch_export(self):
        passes = []
        if self.chk_exp_rgb.isChecked(): passes.append("rgb")
        if self.chk_exp_depth.isChecked(): passes.append("depth")
        if self.chk_exp_norm.isChecked(): passes.append("normals")
        if self.chk_exp_mask.isChecked(): passes.append("mask")
        if self.chk_exp_prompt.isChecked(): passes.append("prompt")

        res_map = [1024, 2048, 3000]
        max_side = res_map[self.cmb_res.currentIndex()]
        out_dir = self.txt_out_dir.text()

        self.lbl_status.setText(f"Exportando {len(passes)} passes em lote ({max_side}px)...")
        QtWidgets.QApplication.processEvents()

        coord = "camera" if self.cmb_coordspace.currentIndex() == 0 else "world"
        res = engine.batch_export_multi_pass(
            output_dir=out_dir,
            passes_to_export=passes,
            near_val=self.spn_near.value(),
            far_val=self.spn_far.value(),
            invert_depth=self.chk_invert_depth.isChecked(),
            coordspace=coord,
            invert_green=self.chk_invert_green.isChecked(),
            max_side=max_side
        )

        if res:
            count = len(res)
            self.lbl_status.setText(f"Lote concluído com sucesso! {count} arquivos exportados.")
        else:
            self.lbl_status.setText("Falha na exportação do lote.")

    def _copy_to_clip(self, text):
        clipboard = QtWidgets.QApplication.clipboard()
        clipboard.setText(text)
        self.lbl_status.setText("Copiado para a Área de Transferência!")

    def _copy_all_prompts(self):
        full = f"=== POSITIVE PROMPT ===\n{self.txt_pos_prompt.toPlainText()}\n\n=== NEGATIVE PROMPT ===\n{self.txt_neg_prompt.toPlainText()}"
        self._copy_to_clip(full)

    def _copy_image_to_clipboard(self, img_path):
        if os.path.exists(img_path):
            img = QtGui.QImage(img_path)
            if not img.isNull():
                clipboard = QtWidgets.QApplication.clipboard()
                clipboard.setImage(img)

    def closeEvent(self, event):
        # Restaura viewport ao fechar
        engine.set_viewport_pass_preview("none")
        event.accept()

# Instância global singleton
_studio_window_instance = None

def show_studio_window():
    global _studio_window_instance
    if _studio_window_instance is None:
        _studio_window_instance = PassesStudioWindow()
    _studio_window_instance.show()
    _studio_window_instance.raise_()
    _studio_window_instance.activateWindow()
    return _studio_window_instance

if __name__ == "__main__":
    app = QtWidgets.QApplication.instance()
    if not app:
        app = QtWidgets.QApplication(sys.argv)
    win = show_studio_window()
    if not rt:
        sys.exit(app.exec_())
