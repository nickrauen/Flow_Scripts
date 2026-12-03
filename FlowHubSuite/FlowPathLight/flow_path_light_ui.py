# -*- coding: utf-8 -*-
"""
Flow Path Light 1.0 (Corona Renderer)
Interface moderna com Qt (PySide6 / PySide2), tema Dark idêntico ao Scene Flow,
Logotipo oficial Flow, Seletor de Idioma (EN padrão / PT / ES),
e Rodapé com número de telefone clicável direto para o WhatsApp.
"""

import sys
import os
import webbrowser

try:
    from PySide6 import QtWidgets, QtCore, QtGui
except ImportError:
    from PySide2 import QtWidgets, QtCore, QtGui

from pymxs import runtime as rt

try:
    from . import flow_theme_v2 as ft2
except Exception:
    import flow_theme_v2 as ft2

# =============================================================================
# LOCALIZAÇÃO (EN / PT / ES - EN sendo o padrão)
# =============================================================================
LOCALIZATION = {
    "win_title": {
        "en": "Flow Path Light 1.0",
        "pt": "Flow Path Light 1.0",
        "es": "Flow Path Light 1.0"
    },
    "sec_path": {
        "en": "1. Path Selection (Spline)",
        "pt": "1. Selecionar Caminho (Spline)",
        "es": "1. Selección de Camino (Spline)"
    },
    "btn_pick": {
        "en": "Select Spline Path...",
        "pt": "Selecionar Spline...",
        "es": "Seleccionar Spline..."
    },
    "lbl_no_spline": {
        "en": "No spline selected",
        "pt": "Nenhuma spline selecionada",
        "es": "Ninguna spline seleccionada"
    },
    "sec_adaptive": {
        "en": "2. Adaptive Distribution && Orientation",
        "pt": "2. Parâmetros Adaptativos && Orientação",
        "es": "2. Parámetros Adaptativos y Orientación"
    },
    "lbl_curve_seg": {
        "en": "Curve Seg. Length:",
        "pt": "Comp. Curva (Seg):",
        "es": "Long. Curva (Seg):"
    },
    "lbl_width": {
        "en": "Light/Strip Width:",
        "pt": "Largura da Fita/Luz:",
        "es": "Ancho Cinta/Luz:"
    },
    "lbl_offset_z": {
        "en": "Vertical Offset (Z):",
        "pt": "Offset Vertical (Z):",
        "es": "Desplazamiento (Z):"
    },
    "chk_rotate": {
        "en": "Rotate Light Emission",
        "pt": "Rotacionar Luzes",
        "es": "Rotar Emisión de Luz"
    },
    "lbl_rot_angle": {
        "en": "Angle (°):",
        "pt": "Ângulo (°):",
        "es": "Ángulo (°):"
    },
    "sec_props": {
        "en": "3. CoronaLight Properties",
        "pt": "3. Propriedades da Luz (CoronaLight)",
        "es": "3. Propiedades de CoronaLight"
    },
    "lbl_intensity": {
        "en": "Intensity:",
        "pt": "Intensidade:",
        "es": "Intensidad:"
    },
    "lbl_color_mode": {
        "en": "Color Mode:",
        "pt": "Modo de Cor:",
        "es": "Modo de Color:"
    },
    "opt_direct": {
        "en": "Direct Color",
        "pt": "Cor Direta",
        "es": "Color Directo"
    },
    "opt_kelvin": {
        "en": "Kelvin (Temp)",
        "pt": "Kelvin (Temperatura)",
        "es": "Kelvin (Temp)"
    },
    "lbl_kelvin": {
        "en": "Kelvin Temp:",
        "pt": "Temp. Kelvin:",
        "es": "Temp. Kelvin:"
    },
    "chk_vis_direct": {
        "en": "Visible Directly",
        "pt": "Visível Diretamente",
        "es": "Visible Directamente"
    },
    "chk_occlude": {
        "en": "Occlude Other Lights",
        "pt": "Ocluir Outras Luzes",
        "es": "Ocluir Otras Luces"
    },
    "chk_group": {
        "en": "Group Created Lights",
        "pt": "Agrupar Luzes Criadas",
        "es": "Agrupar Luces Creadas"
    },
    "sec_generate": {
        "en": "4. Execution",
        "pt": "4. Gerar",
        "es": "4. Ejecución"
    },
    "btn_generate": {
        "en": "GENERATE PATH LIGHTS",
        "pt": "GERAR LUZES NO CAMINHO",
        "es": "GENERAR LUCES EN CAMINO"
    },
    "status_ready": {
        "en": "Ready.",
        "pt": "Pronto.",
        "es": "Listo."
    },
    "err_pick_title": {
        "en": "Spline Not Selected",
        "pt": "Spline não selecionada",
        "es": "Spline No Seleccionada"
    },
    "err_pick_msg": {
        "en": "Please select a valid Spline in the viewport first.",
        "pt": "Por favor, selecione uma Spline válida na viewport primeiro.",
        "es": "Por favor seleccione una Spline válida en el viewport primero."
    }
}

def tr(key, lang="en"):
    return LOCALIZATION.get(key, {}).get(lang, "")


# =============================================================================
# FOLHA DE ESTILO MODERNA (IDÊNTICA AO SCENE FLOW)
# =============================================================================
DARK_STYLESHEET = """
QMainWindow {
    background-color: #252528;
    color: #e4e4e7;
    font-family: 'Segoe UI', 'Inter', -apple-system, Roboto, sans-serif;
    font-size: 11.5px;
}
QWidget {
    color: #e4e4e7;
    font-family: 'Segoe UI', 'Inter', -apple-system, Roboto, sans-serif;
}

/* CABEÇALHO */
#HeaderFrame {
    background-color: #202023;
    border-bottom: 1px solid #333338;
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

/* GROUPBOXES / CARDS */
QGroupBox {
    background-color: #242427;
    border: 1px solid #35353b;
    border-radius: 6px;
    margin-top: 18px;
    font-weight: 600;
    font-size: 11px;
    padding-top: 14px;
}
QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    left: 10px;
    top: 2px;
    color: #38bdf8;
    background: transparent;
    padding: 0 4px;
}

/* BOTÕES */
QPushButton {
    background-color: #2a2a2e;
    border: 1px solid #3c3c44;
    border-radius: 4px;
    color: #e4e4e7;
    font-weight: 600;
    padding: 6px 12px;
    min-height: 20px;
}
QPushButton:hover {
    background-color: #35353c;
    border-color: #0284c7;
    color: #ffffff;
}
QPushButton:pressed {
    background-color: #0369a1;
    border-color: #38bdf8;
}

/* BOTÃO DE EXECUÇÃO PRINCIPAL */
#BtnGenerate {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0284c7, stop:1 #0891b2);
    border: 1px solid #38bdf8;
    border-radius: 5px;
    color: #ffffff;
    font-size: 12px;
    font-weight: 700;
    padding: 10px;
    letter-spacing: 0.5px;
}
#BtnGenerate:hover {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0369a1, stop:1 #0e7490);
    border-color: #7dd3fc;
}
#BtnGenerate:pressed {
    background-color: #075985;
}

/* CAMPOS DE ENTRADA, SPINNERS E COMBOS */
QDoubleSpinBox, QSpinBox, QComboBox, QLineEdit {
    background-color: #1a1a1c;
    border: 1px solid #3a3a40;
    border-radius: 4px;
    color: #f4f4f5;
    padding: 4px 6px;
    selection-background-color: #0284c7;
}
QDoubleSpinBox:hover, QSpinBox:hover, QComboBox:hover {
    border-color: #0284c7;
}
QDoubleSpinBox:focus, QSpinBox:focus, QComboBox:focus {
    border-color: #38bdf8;
}

QComboBox QAbstractItemView {
    background-color: #242427;
    border: 1px solid #3c3c44;
    color: #f4f4f5;
    selection-background-color: #0284c7;
}

/* CHECKBOXES */
QCheckBox {
    spacing: 7px;
    color: #d4d4d8;
    font-size: 11px;
}
QCheckBox::indicator {
    width: 15px;
    height: 15px;
    border-radius: 3px;
    border: 1px solid #4a4a54;
    background-color: #1c1c1f;
}
QCheckBox::indicator:hover {
    border-color: #0284c7;
}
QCheckBox::indicator:checked {
    background-color: #0284c7;
    border-color: #38bdf8;
}

/* STATUS BAR & RODAPÉ */
QStatusBar {
    background-color: #1e1e20;
    border-top: 1px solid #29292c;
    color: #8e8e93;
    font-size: 11px;
    padding: 2px 8px;
}
#FooterAuthor {
    color: #d1d5db;
    font-weight: 600;
    font-size: 11px;
}
#FooterSep {
    color: #52525b;
    font-size: 10px;
}
#FooterEmail {
    color: #9ca3af;
    font-size: 11px;
}
#FooterEmail:hover {
    color: #38bdf8;
}
#FooterPhone {
    color: #22c55e;
    font-size: 11px;
    font-weight: 600;
}
#FooterPhone:hover {
    color: #4ade80;
    text-decoration: underline;
}
"""


# =============================================================================
# JANELA PRINCIPAL FLOW PATH LIGHT 1.0 (SCENE FLOW v2.0 STYLE)
# =============================================================================
class FlowPathLightWindow(QtWidgets.QMainWindow):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("FlowPathLightWindow")
        self.setWindowFlags(QtCore.Qt.Window | QtCore.Qt.FramelessWindowHint)

        prefs = ft2.load_global_prefs()
        self.current_theme = prefs.get("theme", "dark")
        self.current_accent = prefs.get("theme_accent", "#3FB8AF")
        self.current_lang = prefs.get("language", "en")
        self.target_spline = None
        self.picked_color = QtGui.QColor(255, 240, 220)

        self.setWindowTitle(tr("win_title", self.current_lang))
        self.resize(430, 650)
        self.setMinimumWidth(415)

        # Ícone da janela
        assets_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
        logo_path = os.path.join(assets_dir, "flow_path_light_logo.png")
        if not os.path.exists(logo_path):
            logo_path = os.path.join(assets_dir, "tool_flow_path_light.png")
        if os.path.exists(logo_path):
            self.setWindowIcon(QtGui.QIcon(logo_path))

        self.setup_ui(logo_path)
        self.setup_footer()
        self.apply_theme(self.current_theme, self.current_accent)
        self.update_texts()

    def setup_ui(self, logo_path):
        root = QtWidgets.QWidget()
        root.setObjectName("CentralWidget")
        self.setCentralWidget(root)
        root_layout = QtWidgets.QVBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # -----------------------------------------------------------------
        # 1. CABEÇALHO SCENE FLOW v2.0 (52px FRAMELESS)
        # -----------------------------------------------------------------
        self.hdr_widgets = ft2.build_flow_header(
            self,
            title="Flow Path Light",
            version="1.0",
            logo_path=logo_path,
            has_lang=True,
            has_maximize=False,
            on_theme=self.apply_theme,
            on_accent=self.open_color_customizer,
            on_lang=self.on_lang_combo_changed,
        )
        self.combo_lang = self.hdr_widgets["lang_combo"]
        lang_idx = self.combo_lang.findData(self.current_lang)
        if lang_idx >= 0:
            self.combo_lang.blockSignals(True)
            self.combo_lang.setCurrentIndex(lang_idx)
            self.combo_lang.blockSignals(False)
        root_layout.addWidget(self.hdr_widgets["header"])

        # Área de conteúdo com margens limpas
        content = QtWidgets.QWidget()
        content.setObjectName("ContentContainer")
        main_layout = QtWidgets.QVBoxLayout(content)
        main_layout.setContentsMargins(14, 12, 14, 10)
        main_layout.setSpacing(10)
        root_layout.addWidget(content, 1)

        # -----------------------------------------------------------------
        # 2. SEÇÃO 1: SELEÇÃO DA SPLINE
        # -----------------------------------------------------------------
        self.grp_path = QtWidgets.QGroupBox()
        path_layout = QtWidgets.QVBoxLayout(self.grp_path)
        path_layout.setSpacing(6)

        self.btn_pick_spline = QtWidgets.QPushButton()
        self.btn_pick_spline.setObjectName("SecondaryAccentBtn")
        self.btn_pick_spline.setFixedHeight(32)
        self.btn_pick_spline.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_pick_spline.clicked.connect(self.pick_spline_from_scene)
        path_layout.addWidget(self.btn_pick_spline)

        self.lbl_spline_info = QtWidgets.QLabel()
        self.lbl_spline_info.setStyleSheet("color: #8B9399; font-size: 11px;")
        path_layout.addWidget(self.lbl_spline_info)
        main_layout.addWidget(self.grp_path)

        # -----------------------------------------------------------------
        # 3. SEÇÃO 2: PARÂMETROS ADAPTATIVOS & ORIENTAÇÃO
        # -----------------------------------------------------------------
        self.grp_adaptive = QtWidgets.QGroupBox()
        adapt_layout = QtWidgets.QFormLayout(self.grp_adaptive)
        adapt_layout.setSpacing(8)
        adapt_layout.setLabelAlignment(QtCore.Qt.AlignLeft)

        self.spn_curve_len = QtWidgets.QDoubleSpinBox()
        self.spn_curve_len.setRange(1.0, 500.0)
        self.spn_curve_len.setValue(15.0)
        self.spn_curve_len.setSuffix(" cm")

        self.spn_light_width = QtWidgets.QDoubleSpinBox()
        self.spn_light_width.setRange(0.1, 500.0)
        self.spn_light_width.setValue(2.5)
        self.spn_light_width.setSuffix(" cm")

        self.spn_offset_z = QtWidgets.QDoubleSpinBox()
        self.spn_offset_z.setRange(-1000.0, 1000.0)
        self.spn_offset_z.setValue(0.0)
        self.spn_offset_z.setSuffix(" cm")

        self.lbl_curve_seg = QtWidgets.QLabel()
        self.lbl_width = QtWidgets.QLabel()
        self.lbl_offset_z = QtWidgets.QLabel()

        adapt_layout.addRow(self.lbl_curve_seg, self.spn_curve_len)
        adapt_layout.addRow(self.lbl_width, self.spn_light_width)
        adapt_layout.addRow(self.lbl_offset_z, self.spn_offset_z)

        # Rotação
        rot_row = QtWidgets.QHBoxLayout()
        self.chk_rotate = QtWidgets.QCheckBox()
        self.spn_angle = QtWidgets.QDoubleSpinBox()
        self.spn_angle.setRange(-360.0, 360.0)
        self.spn_angle.setValue(90.0)
        self.spn_angle.setSuffix(" °")
        self.spn_angle.setEnabled(False)
        self.chk_rotate.toggled.connect(self.spn_angle.setEnabled)

        rot_row.addWidget(self.chk_rotate)
        rot_row.addWidget(self.spn_angle)
        adapt_layout.addRow(rot_row)

        main_layout.addWidget(self.grp_adaptive)

        # -----------------------------------------------------------------
        # 4. SEÇÃO 3: PROPRIEDADES DA CORONALIGHT
        # -----------------------------------------------------------------
        self.grp_props = QtWidgets.QGroupBox()
        props_layout = QtWidgets.QFormLayout(self.grp_props)
        props_layout.setSpacing(8)

        self.spn_intensity = QtWidgets.QDoubleSpinBox()
        self.spn_intensity.setRange(0.0, 100000.0)
        self.spn_intensity.setValue(50.0)

        # Modo de Cor / Kelvin
        color_row = QtWidgets.QHBoxLayout()
        self.combo_color_mode = QtWidgets.QComboBox()
        self.combo_color_mode.addItems(["Direct Color", "Kelvin (Temp)"])
        self.combo_color_mode.setCurrentIndex(1)

        self.btn_color = QtWidgets.QPushButton()
        self.btn_color.setFixedSize(46, 26)
        self.update_color_button()
        self.btn_color.clicked.connect(self.pick_color)
        color_row.addWidget(self.combo_color_mode)
        color_row.addWidget(self.btn_color)

        self.spn_kelvin = QtWidgets.QSpinBox()
        self.spn_kelvin.setRange(1000, 12000)
        self.spn_kelvin.setValue(3500)
        self.spn_kelvin.setSuffix(" K")

        self.combo_color_mode.currentIndexChanged.connect(self.on_color_mode_changed)

        self.chk_vis_direct = QtWidgets.QCheckBox()
        self.chk_occlude = QtWidgets.QCheckBox()
        self.chk_group = QtWidgets.QCheckBox()
        self.chk_group.setChecked(True)

        self.lbl_intensity = QtWidgets.QLabel()
        self.lbl_color_mode = QtWidgets.QLabel()
        self.lbl_kelvin = QtWidgets.QLabel()

        props_layout.addRow(self.lbl_intensity, self.spn_intensity)
        props_layout.addRow(self.lbl_color_mode, color_row)
        props_layout.addRow(self.lbl_kelvin, self.spn_kelvin)
        props_layout.addRow(self.chk_vis_direct)
        props_layout.addRow(self.chk_occlude)
        props_layout.addRow(self.chk_group)

        main_layout.addWidget(self.grp_props)

        # -----------------------------------------------------------------
        # 5. SEÇÃO 4: EXECUÇÃO
        # -----------------------------------------------------------------
        self.grp_generate = QtWidgets.QGroupBox()
        gen_layout = QtWidgets.QVBoxLayout(self.grp_generate)
        gen_layout.setSpacing(8)

        self.btn_generate = QtWidgets.QPushButton()
        self.btn_generate.setObjectName("PrimaryBtn")
        self.btn_generate.setFixedHeight(36)
        self.btn_generate.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_generate.clicked.connect(self.generate_path_lights)
        gen_layout.addWidget(self.btn_generate)

        self.progress_bar = QtWidgets.QProgressBar()
        self.progress_bar.setFixedHeight(6)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        gen_layout.addWidget(self.progress_bar)

        self.lbl_status = QtWidgets.QLabel("Ready.")
        self.lbl_status.setAlignment(QtCore.Qt.AlignCenter)
        self.lbl_status.setStyleSheet("color: #8B9399; font-size: 11px;")
        gen_layout.addWidget(self.lbl_status)

        main_layout.addWidget(self.grp_generate)
        main_layout.addStretch()

    def setup_footer(self):
        self.footer_widgets = ft2.setup_flow_footer(
            self, tool_name="Flow Path Light", version="1.0", status_text=tr("status_ready", self.current_lang)
        )

    def apply_theme(self, theme_name, accent_color=None):
        if theme_name not in ("dark", "light"):
            theme_name = "dark"
        self.current_theme = theme_name
        if accent_color:
            self.current_accent = accent_color
        is_dark = (theme_name == "dark")
        ft2.save_global_prefs({"theme": theme_name, "theme_accent": self.current_accent})
        self.setStyleSheet(ft2.get_flow_v2_stylesheet(is_dark=is_dark, accent_color=self.current_accent))
        all_widgets = dict(self.hdr_widgets)
        all_widgets.update(getattr(self, "footer_widgets", {}))
        ft2.update_header_footer_icons(all_widgets, is_dark=is_dark, accent_color=self.current_accent)
        if hasattr(self, "footer_widgets") and self.footer_widgets.get("set_status"):
            self.footer_widgets["set_status"](tr("status_ready", self.current_lang))

    def open_color_customizer(self):
        dlg = ft2.AccentCustomizerDialog(
            current_accent=self.current_accent,
            is_dark=(self.current_theme == "dark"),
            on_select=lambda hx: self.apply_theme(self.current_theme, hx),
            parent=self,
        )
        dlg.exec_() if hasattr(dlg, "exec_") else dlg.exec()

    def on_lang_combo_changed(self, idx):
        lang_code = self.combo_lang.itemData(idx) or "en"
        self.change_language(lang_code)

    def change_language(self, lang_code):
        self.current_lang = lang_code.lower()
        ft2.save_global_prefs({"language": self.current_lang})
        self.update_texts()
        if hasattr(self, "footer_widgets") and self.footer_widgets.get("set_status"):
            self.footer_widgets["set_status"](tr("status_ready", self.current_lang))

    def update_texts(self):
        l = self.current_lang
        self.setWindowTitle(tr("win_title", l))
        self.grp_path.setTitle(tr("sec_path", l))
        if not self.target_spline:
            self.btn_pick_spline.setText(tr("btn_pick", l))
            self.lbl_spline_info.setText(tr("lbl_no_spline", l))

        self.grp_adaptive.setTitle(tr("sec_adaptive", l))
        self.lbl_curve_seg.setText(tr("lbl_curve_seg", l))
        self.lbl_width.setText(tr("lbl_width", l))
        self.lbl_offset_z.setText(tr("lbl_offset_z", l))
        self.chk_rotate.setText(tr("chk_rotate", l))

        self.grp_props.setTitle(tr("sec_props", l))
        self.lbl_intensity.setText(tr("lbl_intensity", l))
        self.lbl_color_mode.setText(tr("lbl_color_mode", l))
        self.lbl_kelvin.setText(tr("lbl_kelvin", l))

        cur_idx = self.combo_color_mode.currentIndex()
        self.combo_color_mode.blockSignals(True)
        self.combo_color_mode.clear()
        self.combo_color_mode.addItems([tr("opt_direct", l), tr("opt_kelvin", l)])
        self.combo_color_mode.setCurrentIndex(cur_idx)
        self.combo_color_mode.blockSignals(False)

        self.chk_vis_direct.setText(tr("chk_vis_direct", l))
        self.chk_occlude.setText(tr("chk_occlude", l))
        self.chk_group.setText(tr("chk_group", l))

        self.grp_generate.setTitle(tr("sec_generate", l))
        self.btn_generate.setText(tr("btn_generate", l))
        self.lbl_status.setText(tr("status_ready", l))

    def on_color_mode_changed(self, idx):
        self.spn_kelvin.setEnabled(idx == 1)
        self.btn_color.setEnabled(idx == 0)

    def update_color_button(self):
        c = self.picked_color
        self.btn_color.setStyleSheet(f"""
            QPushButton {{
                background-color: rgb({c.red()}, {c.green()}, {c.blue()});
                border: 1px solid #4a4a50;
                border-radius: 3px;
            }}
        """)

    def pick_color(self):
        color = QtWidgets.QColorDialog.getColor(self.picked_color, self, "Pick Light Color")
        if color.isValid():
            self.picked_color = color
            self.update_color_button()

    def pick_spline_from_scene(self):
        """Seleciona a spline ativa na cena ou inicia o pickbutton no Max."""
        try:
            sel = list(rt.selection)
            if sel and len(sel) > 0:
                node = sel[0]
                if rt.isKindOf(node, rt.SplineShape) or rt.isKindOf(node, rt.line) or rt.canConvertTo(node, rt.SplineShape):
                    self.target_spline = node
                    self.btn_pick_spline.setText(f"Spline: {node.name}")
                    num_s = rt.numSplines(node)
                    self.lbl_spline_info.setText(f"OK: {node.name} ({num_s} spline(s))")
                    return
        except Exception:
            pass

        # Executa MAXScript para selecionar
        res = rt.execute("""
            select (selectByName title:"Select Path Spline" filter:(fn f o = (isKindOf o SplineShape or isKindOf o line or canConvertTo o SplineShape)) single:true)
        """)
        try:
            sel = list(rt.selection)
            if sel:
                node = sel[0]
                self.target_spline = node
                self.btn_pick_spline.setText(f"Spline: {node.name}")
                num_s = rt.numSplines(node)
                self.lbl_spline_info.setText(f"OK: {node.name} ({num_s} spline(s))")
        except Exception as e:
            print(f"[FlowPathLight] Erro ao selecionar spline: {e}")

    def generate_path_lights(self):
        if not self.target_spline:
            QtWidgets.QMessageBox.warning(
                self, tr("err_pick_title", self.current_lang),
                tr("err_pick_msg", self.current_lang)
            )
            return

        self.lbl_status.setText("Processing path...")
        self.progress_bar.setValue(20)
        QtWidgets.QApplication.processEvents()

        # Executa geração via MAXScript com instanciamento e escala proporcional
        sp_name = self.target_spline.name
        curve_len = self.spn_curve_len.value()
        light_width = self.spn_light_width.value()
        offset_z = self.spn_offset_z.value()
        enable_rot = "true" if self.chk_rotate.isChecked() else "false"
        rot_angle = self.spn_angle.value()
        intensity = self.spn_intensity.value()
        col_mode = self.combo_color_mode.currentIndex() + 1
        kelvin = self.spn_kelvin.value()
        c = self.picked_color
        r, g, b = c.red(), c.green(), c.blue()
        vis_direct = "true" if self.chk_vis_direct.isChecked() else "false"
        occlude = "true" if self.chk_occlude.isChecked() else "false"
        do_group = "true" if self.chk_group.isChecked() else "false"

        ms_code = f"""
        (
            local spObj = getNodeByName "{sp_name}"
            if not isValidNode spObj do return 0

            local baseUnitLen = 100.0
            local masterLight = CoronaLight()
            try ( masterLight.shapeType = 1 ) catch ()
            try ( masterLight.shape = 1 ) catch ()
            try ( masterLight.width = {light_width}; masterLight.height = baseUnitLen ) catch ( try ( masterLight.length = baseUnitLen ) catch () )
            try ( masterLight.intensity = {intensity} ) catch ()
            
            if {col_mode} == 2 then (
                try ( masterLight.colorType = 1; masterLight.temperature = {kelvin} ) catch ()
            ) else (
                try ( masterLight.colorType = 0; masterLight.color = color {r} {g} {b} ) catch ()
            )
            try ( masterLight.visDirectly = {vis_direct} ) catch ()
            try ( masterLight.occludeOthers = {occlude} ) catch ()

            local totalSplines = 1
            try ( totalSplines = numSplines spObj ) catch ()

            local createdLights = #()
            local curveSegLen = {curve_len}
            local zOff = {offset_z}
            local rotAngleDeg = if {enable_rot} then {rot_angle} else 0.0

            for s = 1 to totalSplines do (
                local numK = numKnots spObj s
                if numK >= 2 do (
                    local isClosedPath = isClosed spObj s
                    local numSegs = if isClosedPath then numK else (numK - 1)

                    for k = 1 to numSegs do (
                        local kNext = if k == numK then 1 else (k + 1)
                        local segType = getSegmentType spObj s k
                        local pKnot1 = getKnotPoint spObj s k
                        local pKnot2 = getKnotPoint spObj s kNext

                        local isLinear = (segType == #linear)
                        if not isLinear do (
                            local p0 = interpBezier3D spObj s k 0.0
                            local p1 = interpBezier3D spObj s k 1.0
                            local sDir = normalize (p1 - p0)
                            local maxDev = 0.0
                            for t = 1 to 5 do (
                                local u = t / 6.0
                                local pt = interpBezier3D spObj s k u
                                local v = pt - p0
                                local dev = length (v - (dot v sDir) * sDir)
                                if dev > maxDev do maxDev = dev
                            )
                            if maxDev < 0.1 do isLinear = true
                        )

                        fn makeInst masterObj baseLen pStart pEnd zOff rotDeg = (
                            local segVec = pEnd - pStart
                            local sLen = length segVec
                            if sLen < 0.001 do return undefined
                            local dirNorm = normalize segVec
                            local cPos = (pStart + pEnd) * 0.5
                            cPos.z += zOff
                            local wUp = [0,0,1]
                            local sNorm = normalize (cross dirNorm wUp)
                            if length sNorm < 0.001 do ( wUp = [0,1,0]; sNorm = normalize (cross dirNorm wUp) )
                            local nNorm = normalize (cross sNorm dirNorm)
                            local sFacY = sLen / (baseLen as float)
                            local tm = matrix3 (sNorm) (dirNorm * sFacY) (nNorm) cPos
                            if rotDeg != 0.0 do prerotateY tm rotDeg
                            local inst = instance masterObj
                            inst.transform = tm
                            inst
                        )

                        if isLinear then (
                            local l = makeInst masterLight baseUnitLen pKnot1 pKnot2 zOff rotAngleDeg
                            if isValidNode l do (
                                l.name = uniqueName ("FlowPathLight_Straight_")
                                append createdLights l
                            )
                        ) else (
                            local segSamples = 20
                            local approxLen = 0.0
                            local prevP = pKnot1
                            for t = 1 to segSamples do (
                                local curP = interpBezier3D spObj s k (t as float / segSamples)
                                approxLen += length (curP - prevP)
                                prevP = curP
                            )
                            local numDivs = aMax (ceil (approxLen / curveSegLen)) as integer 2
                            local uStep = 1.0 / numDivs
                            local segStartP = pKnot1
                            for step = 1 to numDivs do (
                                local curU = if step == numDivs then 1.0 else (step * uStep)
                                local segEndP = if step == numDivs then pKnot2 else (interpBezier3D spObj s k curU)
                                local l = makeInst masterLight baseUnitLen segStartP segEndP zOff rotAngleDeg
                                if isValidNode l do (
                                    l.name = uniqueName ("FlowPathLight_Curve_")
                                    append createdLights l
                                )
                                segStartP = segEndP
                            )
                        )
                    )
                )
            )

            delete masterLight

            if createdLights.count > 0 do (
                if {do_group} do (
                    group createdLights name:(uniqueName ("Grp_FlowPathLights_" + spObj.name + "_"))
                )
                select createdLights
            )
            createdLights.count
        )
        """
        result_count = 0
        try:
            result_count = rt.execute(ms_code)
        except Exception as ex:
            print(f"[FlowPathLight] Erro: {ex}")

        self.progress_bar.setValue(100)
        if result_count and result_count > 0:
            self.lbl_status.setText(f"Success! {result_count} lights instanced.")
        else:
            self.lbl_status.setText("No lights generated. Check spline.")


# =============================================================================
# SINGLETON LAUNCHER
# =============================================================================
_flow_path_light_window = None

def get_max_main_window():
    try:
        import qtmax
        return qtmax.GetQMaxMainWindow()
    except Exception:
        app = QtWidgets.QApplication.instance()
        if app:
            for w in app.topLevelWidgets():
                if "3ds Max" in w.windowTitle() or w.inherits("QMainWindow"):
                    return w
    return None

def show_ui():
    global _flow_path_light_window
    app = QtWidgets.QApplication.instance()
    if not app:
        app = QtWidgets.QApplication(sys.argv)

    for w in app.topLevelWidgets():
        if w.objectName() == "FlowPathLightWindow":
            try:
                w.close()
                w.deleteLater()
            except Exception:
                pass
    _flow_path_light_window = None

    parent = get_max_main_window()
    _flow_path_light_window = FlowPathLightWindow(parent=parent)
    _flow_path_light_window.show()
    _flow_path_light_window.raise_()
    _flow_path_light_window.activateWindow()
    return _flow_path_light_window

if __name__ == "__main__":
    show_ui()
