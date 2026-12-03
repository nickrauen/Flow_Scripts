# -*- coding: utf-8 -*-
"""
Vector Flow 1.0 (Autodesk 3ds Max 2024)
Developed by: Nick Rauen (2026)
WhatsApp: +55 (47) 9.9775-5904 | Email: nicolaurauen@gmail.com

Converts raster images (PNG, JPG, BMP) and vector files (SVG, AI, PDF, CDR)
into native editable 3ds Max Splines (SplineShape) with intelligent sharp corner
vs smooth curve classification, automatic hole/counter-shape detection, and 3D Extrusion.
"""

import os
import sys
import math
import json
import zipfile
import webbrowser

# Qt / PySide2 or PySide6
try:
    from PySide6 import QtWidgets, QtCore, QtGui
except ImportError:
    from PySide2 import QtWidgets, QtCore, QtGui

try:
    from . import flow_theme_v2 as ft2
except Exception:
    import flow_theme_v2 as ft2

# 3ds Max Integration
IN_MAX = False
rt = None
try:
    import pymxs
    rt = pymxs.runtime
    IN_MAX = True
except Exception:
    IN_MAX = False

max_main_window = None
if IN_MAX:
    try:
        import qtmax
        max_main_window = qtmax.GetQMaxMainWindow()
    except Exception:
        pass

# Image Processing: OpenCV
CV2_AVAILABLE = False
try:
    import cv2
    import numpy as np
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False

# SVG Support
SVG_AVAILABLE = False
try:
    try:
        from PySide6 import QtSvg
    except ImportError:
        from PySide2 import QtSvg
    SVG_AVAILABLE = True
except ImportError:
    SVG_AVAILABLE = False

# PDF & Adobe Illustrator (.AI) Support
PDF_AVAILABLE = False
try:
    import pypdfium2 as pdfium
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(SCRIPT_DIR, "vector_flow_config.json")
ASSETS_DIR = os.path.join(SCRIPT_DIR, "assets")
LOGO_PATH = os.path.join(ASSETS_DIR, "vector_flow_logo.png")
if not os.path.exists(LOGO_PATH):
    LOGO_PATH = os.path.join(SCRIPT_DIR, "vector_flow_logo.png")

# ==============================================================================
# LOCALIZATION / MULTILINGUAL DICTIONARY (EN default / ES / PT-BR)
# ==============================================================================
LOCALIZATION = {
    'en': {
        'win_title': 'Vector Flow 1.0',
        'app_title': 'VECTOR FLOW',
        'app_subtitle': 'Vector & Image to Splines • 3ds Max 2024',
        'group_file': '1. Image or Vector Selection',
        'drop_hint': 'Drag & drop a file here (PNG, JPG, SVG, AI, PDF, CDR)\nor click "Browse File"',
        'drop_loaded': '✓ File loaded: {name}',
        'btn_browse': '📁 Browse File (PNG, JPG, SVG, AI, PDF, CDR)...',
        'no_file': 'No file loaded',
        'group_preview': '2. Preview & Detection',
        'mode_side_by_side': '🔲 Side by Side',
        'mode_mask_large': '🔍 Large Mask',
        'lbl_orig': 'Original Image:',
        'lbl_mask': 'Detected Binary Mask:',
        'group_vector': '3. Vectorization Settings',
        'lbl_thresh': 'Sensitivity (Threshold):',
        'lbl_simpl': 'Smoothing / Tolerance:',
        'chk_alpha': 'Use Transparency (Alpha Channel)',
        'chk_invert': 'Invert Colors (Black/White)',
        'chk_aa': 'Anti-Aliasing (Smooth Pixel Edges)',
        'chk_aa_tip': 'Applies pre-filtering to eliminate pixel staircasing on diagonal edges',
        'lbl_noise': 'Noise Filter (Min Area):',
        'group_3d': '4. 3D Parameters in 3ds Max',
        'lbl_size': 'Major Dimension Size:',
        'lbl_plane': 'Alignment Plane:',
        'plane_xy': 'XY Plane (Top / Horizontal)',
        'plane_xz': 'XZ Plane (Front / Vertical)',
        'lbl_knot_mode': 'Vertex Knot Mode:',
        'knot_hybrid': 'Smart Hybrid (Sharp Corners + Smooth Curves)',
        'knot_corner': 'Corner Only (Sharp Knots Everywhere)',
        'knot_smooth': 'Smooth Only (Smooth Everywhere)',
        'lbl_corner_angle': 'Corner Angle Threshold:',
        'lbl_straight_prune': 'Straighten Edges:',
        'lbl_straight_prune_tip': 'Eliminates pixel stair-stepping along straight edges between sharp corners',
        'chk_center': 'Center to Origin (0, 0, 0)',
        'chk_adaptive': 'Ultra-Smooth Curves (Adaptive Steps in Max)',
        'chk_adaptive_tip': 'Enables adaptive steps on 3ds Max SplineShape, making curves 100% round and facet-free',
        'chk_extrude': 'Apply Extrude Modifier:',
        'btn_reset': '🔄 Reset Defaults',
        'btn_reset_tip': 'Reset all parameters and options back to factory defaults',
        'btn_generate': '🚀 GENERATE SPLINES IN 3DS MAX',
        'status_ready': 'Ready. Load an image or vector file to begin.',
        'status_stats': '✓ Contours: {c} | Corners: {cr} | Smooths: {sm} | Total Knots: {k}',
        'msg_no_contours': 'No contours detected to create spline.\nAdjust Threshold or image contrast.',
        'msg_demo_title': 'Demo Mode',
        'msg_demo_body': 'Contours vectorized successfully outside 3ds Max!\n- Total contours: {c}\n- Total vertices: {v}\n\n(Run inside 3ds Max 2024 to generate scene objects).',
        'msg_success_title': 'Success',
        'msg_success_body': "Spline '{name}' created successfully in 3ds Max!\n- Closed contours: {c}\n- Vertices: {v}\n- Extrude applied: {ext}",
        'msg_error_title': 'Error creating Spline',
        'yes': 'Yes',
        'no': 'No',
    },
    'es': {
        'win_title': 'Vector Flow 1.0',
        'app_title': 'VECTOR FLOW',
        'app_subtitle': 'Conversor de Imagen y Vector a Splines • 3ds Max 2024',
        'group_file': '1. Selección de Imagen o Vector',
        'drop_hint': 'Arrastre un archivo aquí (PNG, JPG, SVG, AI, PDF, CDR)\no haga clic en "Seleccionar Archivo"',
        'drop_loaded': '✓ Archivo cargado: {name}',
        'btn_browse': '📁 Seleccionar Archivo (PNG, JPG, SVG, AI, PDF, CDR)...',
        'no_file': 'Ningún archivo cargado',
        'group_preview': '2. Vista Previa y Detección',
        'mode_side_by_side': '🔲 Lado a Lado',
        'mode_mask_large': '🔍 Máscara Grande',
        'lbl_orig': 'Imagen Original:',
        'lbl_mask': 'Máscara Binaria Detectada:',
        'group_vector': '3. Ajustes de Vectorización',
        'lbl_thresh': 'Sensibilidad (Threshold):',
        'lbl_simpl': 'Suavizado / Tolerancia:',
        'chk_alpha': 'Usar Transparencia (Canal Alfa)',
        'chk_invert': 'Invertir Colores (Blanco/Negro)',
        'chk_aa': 'Anti-Aliasing (Suavizar Bordes)',
        'chk_aa_tip': 'Aplica prefiltrado para eliminar escalonado de píxeles en líneas inclinadas',
        'lbl_noise': 'Filtro de Ruido (Área Mínima):',
        'group_3d': '4. Parámetros 3D en 3ds Max',
        'lbl_size': 'Tamaño Dimensión Mayor:',
        'lbl_plane': 'Plano de Alineación:',
        'plane_xy': 'Plano XY (Superior / Horizontal)',
        'plane_xz': 'Plano XZ (Frontal / Vertical)',
        'lbl_knot_mode': 'Modo de Vértices:',
        'knot_hybrid': 'Híbrido Inteligente (Esquinas Vivas + Curvas Suaves)',
        'knot_corner': 'Solo Esquinas (Vértices Vivos)',
        'knot_smooth': 'Solo Suave (Curvas Suaves)',
        'lbl_corner_angle': 'Sensibilidad de Esquina:',
        'lbl_straight_prune': 'Rectificar Líneas Rectas:',
        'lbl_straight_prune_tip': 'Elimina el escalonado de píxeles en líneas rectas entre esquinas vivas',
        'chk_center': 'Centrar en el Origen (0, 0, 0)',
        'chk_adaptive': 'Curvas Ultra-Suaves (Adaptive Steps en Max)',
        'chk_adaptive_tip': 'Activa pasos adaptativos en la SplineShape del Max, haciendo curvas perfectamente suaves',
        'chk_extrude': 'Aplicar Modificador Extrude:',
        'btn_reset': '🔄 Restablecer Valores',
        'btn_reset_tip': 'Restaura todos los parámetros a sus valores predeterminados de fábrica',
        'btn_generate': '🚀 GENERAR SPLINES EN 3DS MAX',
        'status_ready': 'Listo. Cargue una imagen o vector para comenzar.',
        'status_stats': '✓ Contornos: {c} | Esquinas (Corner): {cr} | Curvas (Smooth): {sm} | Nudos: {k}',
        'msg_no_contours': 'No se detectaron contornos para crear la spline.\nAjuste el Umbral o la Imagen.',
        'msg_demo_title': 'Modo de Demostración',
        'msg_demo_body': '¡Contornos vectorizados con éxito fuera de 3ds Max!\n- Total contornos: {c}\n- Total vértices: {v}\n\n(Ejecute dentro de 3ds Max 2024 para crear objetos en la escena).',
        'msg_success_title': 'Éxito',
        'msg_success_body': "¡Spline '{name}' creada con éxito en 3ds Max!\n- Contornos cerrados: {c}\n- Vértices: {v}\n- Extrude aplicado: {ext}",
        'msg_error_title': 'Error al crear Spline',
        'yes': 'Sí',
        'no': 'No',
    },
    'pt-br': {
        'win_title': 'Vector Flow 1.0',
        'app_title': 'VECTOR FLOW',
        'app_subtitle': 'Conversor de Imagens e Vetores para Splines • 3ds Max 2024',
        'group_file': '1. Seleção da Imagem ou Vetor',
        'drop_hint': 'Arraste um arquivo aqui (PNG, JPG, SVG, AI, PDF, CDR)\nou clique em "Selecionar Arquivo"',
        'drop_loaded': '✓ Arquivo carregado: {name}',
        'btn_browse': '📁 Selecionar Arquivo (PNG, JPG, SVG, AI, PDF, CDR)...',
        'no_file': 'Nenhum arquivo carregado',
        'group_preview': '2. Visualização e Detecção',
        'mode_side_by_side': '🔲 Lado a Lado',
        'mode_mask_large': '🔍 Máscara Grande',
        'lbl_orig': 'Imagem Original:',
        'lbl_mask': 'Máscara Binária Detectada:',
        'group_vector': '3. Ajustes de Vetorização',
        'lbl_thresh': 'Sensibilidade (Threshold):',
        'lbl_simpl': 'Suavização / Tolerância:',
        'chk_alpha': 'Usar Transparência (Canal Alpha)',
        'chk_invert': 'Inverter Cores (Preto/Branco)',
        'chk_aa': 'Anti-Aliasing (Suavizar Bordas)',
        'chk_aa_tip': 'Aplica pré-filtragem para eliminar degraus de pixel em linhas inclinadas',
        'lbl_noise': 'Filtro de Ruído (Área Mínima):',
        'group_3d': '4. Parâmetros 3D no 3ds Max',
        'lbl_size': 'Tamanho Maior Dimensão:',
        'lbl_plane': 'Plano de Alinhamento:',
        'plane_xy': 'Plano XY (Top / Horizontal)',
        'plane_xz': 'Plano XZ (Front / Vertical)',
        'lbl_knot_mode': 'Modo de Vértices:',
        'knot_hybrid': 'Híbrido Inteligente (Quinas Corner + Curvas Smooth)',
        'knot_corner': 'Apenas Corner (Cantos Vivos em Tudo)',
        'knot_smooth': 'Apenas Smooth (Suave em Tudo)',
        'lbl_corner_angle': 'Sensibilidade de Quina:',
        'lbl_straight_prune': 'Retificar Linhas Retas:',
        'lbl_straight_prune_tip': 'Elimina degraus de pixel ao longo de arestas retas entre quinas secas',
        'chk_center': 'Centralizar no Ponto Zero (0, 0, 0)',
        'chk_adaptive': 'Curvas Ultra-Suaves (Adaptive Steps no Max)',
        'chk_adaptive_tip': 'Ativa o modo adaptativo na SplineShape do Max, eliminando qualquer facetação nas curvas',
        'chk_extrude': 'Aplicar Modificador Extrude:',
        'btn_reset': '🔄 Restaurar Padrões',
        'btn_reset_tip': 'Restaura todos os parâmetros e opções para os valores padrão de fábrica',
        'btn_generate': '🚀 GERAR SPLINES NO 3DS MAX',
        'status_ready': 'Pronto. Carregue uma imagem ou vetor para iniciar.',
        'status_stats': '✓ Contornos: {c} | Quinas (Corner): {cr} | Curvas (Smooth): {sm} | Nós: {k}',
        'msg_no_contours': 'Nenhum contorno detectado para criar a spline.\nAjuste a Sensibilidade ou a Imagem.',
        'msg_demo_title': 'Modo de Demonstração',
        'msg_demo_body': 'Contornos vetorizados com sucesso fora do 3ds Max!\n- Total de contornos: {c}\n- Total de vértices: {v}\n\n(Para criar na cena, execute dentro do 3ds Max 2024).',
        'msg_success_title': 'Sucesso',
        'msg_success_body': "Spline '{name}' criada com sucesso no 3ds Max!\n- Contornos fechados: {c}\n- Vértices: {v}\n- Extrude aplicado: {ext}",
        'msg_error_title': 'Erro ao gerar Spline',
        'yes': 'Sim',
        'no': 'Não',
    }
}

DARK_STYLESHEET = """
QDialog {
    background-color: #1e1e20;
    color: #e4e4e7;
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 12px;
}
#HeaderFrame {
    background-color: #242427;
    border: 1px solid #333338;
    border-radius: 6px;
}
#AppTitleLabel {
    font-size: 14px;
    font-weight: 700;
    color: #f4f4f5;
    letter-spacing: 0.5px;
}
#AppVerLabel {
    font-size: 10px;
    font-weight: 600;
    color: #0284c7;
    background-color: #0c4a6e;
    padding: 1px 5px;
    border-radius: 3px;
}
#AppSubtitleLabel {
    font-size: 10px;
    color: #71717a;
}
QGroupBox {
    border: 1px solid #333338;
    border-radius: 6px;
    margin-top: 10px;
    padding-top: 14px;
    font-weight: 600;
    color: #38bdf8;
    background-color: #222225;
}
QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding-left: 8px;
    padding-right: 8px;
    background-color: #1e1e20;
}
QLabel {
    color: #d4d4d8;
}
QPushButton {
    background-color: #2d2d32;
    color: #f4f4f5;
    border: 1px solid #3f3f46;
    border-radius: 4px;
    padding: 6px 12px;
    font-size: 12px;
    font-weight: 500;
}
QPushButton:hover {
    background-color: #38383f;
    border-color: #0284c7;
}
QPushButton:pressed {
    background-color: #18181b;
}
QPushButton#btnReset {
    background-color: #2c2522;
    border: 1px solid #7c4a32;
    color: #fbd38d;
    font-weight: 600;
}
QPushButton#btnReset:hover {
    background-color: #3d3029;
    border-color: #ea580c;
}
QPushButton#btnGenerate {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0284c7, stop:1 #0ea5e9);
    border: 1px solid #38bdf8;
    color: #ffffff;
    font-size: 13px;
    font-weight: 700;
    padding: 9px;
    border-radius: 5px;
}
QPushButton#btnGenerate:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0369a1, stop:1 #0284c7);
}
QPushButton#btnGenerate:disabled {
    background-color: #27272a;
    border-color: #3f3f46;
    color: #71717a;
}
QSlider::groove:horizontal {
    height: 5px;
    background: #333338;
    border-radius: 2px;
}
QSlider::sub-page:horizontal {
    background: #0284c7;
    border-radius: 2px;
}
QSlider::handle:horizontal {
    background: #f4f4f5;
    border: 1px solid #71717a;
    width: 14px;
    margin-top: -5px;
    margin-bottom: -5px;
    border-radius: 7px;
}
QCheckBox {
    color: #d4d4d8;
    spacing: 7px;
}
QCheckBox::indicator {
    width: 15px;
    height: 15px;
    border-radius: 3px;
    border: 1px solid #4a4a54;
    background: #1c1c1f;
}
QCheckBox::indicator:hover {
    border-color: #0284c7;
}
QCheckBox::indicator:checked {
    background: #0284c7;
    border-color: #38bdf8;
}
QComboBox, QSpinBox, QDoubleSpinBox, QLineEdit {
    background-color: #1a1a1c;
    border: 1px solid #3a3a40;
    border-radius: 4px;
    padding: 4px 8px;
    color: #f4f4f5;
}
QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus, QLineEdit:focus {
    border-color: #38bdf8;
}
QComboBox::drop-down {
    border: none;
}
/* Footer Bar */
#FooterWidget {
    background-color: #18181a;
    border-top: 1px solid #29292c;
    border-radius: 0 0 6px 6px;
    padding: 6px 8px;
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


class DropArea(QtWidgets.QLabel):
    """Visual drop area for image and vector files."""
    fileDropped = QtCore.Signal(str)

    def __init__(self, parent=None):
        super(DropArea, self).__init__(parent)
        self.setAcceptDrops(True)
        self.setAlignment(QtCore.Qt.AlignCenter)
        self.setWordWrap(True)
        self.setStyleSheet("""
            QLabel {
                border: 2px dashed #44444c;
                border-radius: 8px;
                background-color: #18181b;
                color: #a1a1aa;
                font-size: 11px;
                padding: 10px;
            }
            QLabel:hover {
                border-color: #0284c7;
                color: #ffffff;
                background-color: #202024;
            }
        """)
        self.setMinimumHeight(75)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            urls = event.mimeData().urls()
            if urls:
                path = urls[0].toLocalFile()
                ext = os.path.splitext(path)[1].lower()
                if ext in ['.png', '.jpg', '.jpeg', '.bmp', '.tif', '.tiff', '.webp', '.svg', '.ai', '.pdf', '.cdr', '.eps']:
                    event.acceptProposedAction()
                    return
        event.ignore()

    def dropEvent(self, event):
        urls = event.mimeData().urls()
        if urls:
            path = urls[0].toLocalFile()
            self.fileDropped.emit(path)
            event.acceptProposedAction()


class VectorFlowTool(QtWidgets.QDialog):
    """Vector Flow 1.0 Main Dialog."""

    def __init__(self, parent=max_main_window):
        super(VectorFlowTool, self).__init__(parent)
        self.setObjectName("VectorFlowWindow")
        self.setWindowFlags(QtCore.Qt.Window | QtCore.Qt.FramelessWindowHint)

        # State
        self.current_image_path = ""
        self.raw_image = None
        self.has_alpha = False
        self.binary_mask = None
        self.cached_contours = []
        self.cached_hierarchy = None
        self.last_qimg_orig = None
        self.last_qimg_mask = None
        self.preview_mode = "side_by_side"

        prefs = ft2.load_global_prefs()
        self.current_theme = prefs.get("theme", "dark")
        self.current_accent = prefs.get("theme_accent", "#3FB8AF")
        self.current_lang = prefs.get("language") or self._load_saved_language()
        if self.current_lang == "pt":
            self.current_lang = "pt-br"

        self.resize(650, 880)
        self.setMinimumWidth(580)
        self.setMinimumHeight(740)

        # Window icon
        if os.path.exists(LOGO_PATH):
            self.setWindowIcon(QtGui.QIcon(LOGO_PATH))

        self._status_bar = QtWidgets.QStatusBar(self)
        self._init_ui()
        self.footer_widgets = ft2.setup_flow_footer(
            self, tool_name="Vector Flow", version="1.0", status_text="Ready"
        )
        self.apply_theme(self.current_theme, self.current_accent)
        self.apply_language(self.current_lang)

    def statusBar(self):
        return self._status_bar

    def _load_saved_language(self):
        try:
            if os.path.exists(CONFIG_PATH):
                with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                    cfg = json.load(f)
                    return cfg.get("language", "en")
        except Exception:
            pass
        return "en"

    def _save_language(self, lang_code):
        try:
            with open(CONFIG_PATH, "w", encoding="utf-8") as f:
                json.dump({"language": lang_code}, f, indent=2)
        except Exception:
            pass

    def t(self, key):
        lang_dict = LOCALIZATION.get(self.current_lang, LOCALIZATION['en'])
        return lang_dict.get(key, key)

    def prune_straight_edges(self, contour, corner_threshold_deg, max_deviation):
        pts = [p[0] for p in contour]
        n = len(pts)
        if n < 4:
            return contour

        is_corner = [False] * n
        for i in range(n):
            p0 = np.array(pts[(i - 1) % n], dtype=float)
            p1 = np.array(pts[i], dtype=float)
            p2 = np.array(pts[(i + 1) % n], dtype=float)

            v1 = p1 - p0
            v2 = p2 - p1
            l1 = math.hypot(v1[0], v1[1])
            l2 = math.hypot(v2[0], v2[1])

            if l1 > 1e-5 and l2 > 1e-5:
                dot = v1[0] * v2[0] + v1[1] * v2[1]
                cos_a = max(-1.0, min(1.0, dot / (l1 * l2)))
                ang = math.degrees(math.acos(cos_a))
                if ang >= corner_threshold_deg:
                    is_corner[i] = True

        corner_indices = [i for i, c in enumerate(is_corner) if c]
        if len(corner_indices) < 2:
            return contour

        keep = [True] * n
        num_corners = len(corner_indices)
        for k in range(num_corners):
            idx_start = corner_indices[k]
            idx_end = corner_indices[(k + 1) % num_corners]

            span_indices = []
            curr = (idx_start + 1) % n
            while curr != idx_end:
                span_indices.append(curr)
                curr = (curr + 1) % n

            if not span_indices:
                continue

            p_start = np.array(pts[idx_start], dtype=float)
            p_end = np.array(pts[idx_end], dtype=float)
            chord_vec = p_end - p_start
            chord_len = math.hypot(chord_vec[0], chord_vec[1])

            if chord_len < 1e-5:
                continue

            max_dist = 0.0
            for idx in span_indices:
                p = np.array(pts[idx], dtype=float)
                dist = abs(chord_vec[0] * (p_start[1] - p[1]) - chord_vec[1] * (p_start[0] - p[0])) / chord_len
                if dist > max_dist:
                    max_dist = dist

            if max_dist <= max_deviation:
                for idx in span_indices:
                    keep[idx] = False

        pruned = [contour[i] for i in range(n) if keep[i]]
        return np.array(pruned, dtype=contour.dtype) if len(pruned) >= 3 else contour

    def classify_contour_knots(self, contour, corner_threshold_deg, knot_mode):
        n = len(contour)
        if knot_mode == 1:
            return (['corner'] * n, ['line'] * n, [90.0] * n)
        elif knot_mode == 2:
            return (['smooth'] * n, ['curve'] * n, [0.0] * n)

        angles = []
        crosses = []
        for i in range(n):
            p_prev = contour[(i - 1) % n][0]
            p_curr = contour[i][0]
            p_next = contour[(i + 1) % n][0]

            v1 = (float(p_curr[0] - p_prev[0]), float(p_curr[1] - p_prev[1]))
            v2 = (float(p_next[0] - p_curr[0]), float(p_next[1] - p_curr[1]))

            l1 = math.hypot(v1[0], v1[1])
            l2 = math.hypot(v2[0], v2[1])

            if l1 < 1e-5 or l2 < 1e-5:
                ang = 0.0
                cross = 0.0
            else:
                dot = v1[0] * v2[0] + v1[1] * v2[1]
                cross = v1[0] * v2[1] - v1[1] * v2[0]
                cos_a = max(-1.0, min(1.0, dot / (l1 * l2)))
                ang = math.degrees(math.acos(cos_a))

            angles.append(ang)
            crosses.append(cross)

        knot_types = []
        for i in range(n):
            ang = angles[i]
            c_prev = crosses[(i - 1) % n]
            c_curr = crosses[i]
            c_next = crosses[(i + 1) % n]
            is_continuous_arc = (c_prev * c_curr > 0) and (c_curr * c_next > 0)

            if is_continuous_arc and ang < 75.0:
                knot_types.append('smooth')
            elif ang >= corner_threshold_deg:
                knot_types.append('corner')
            else:
                knot_types.append('smooth')

        line_types = []
        for i in range(n):
            k1 = knot_types[i]
            k2 = knot_types[(i + 1) % n]
            if k1 == 'corner' and k2 == 'corner':
                line_types.append('line')
            else:
                line_types.append('curve')

        return knot_types, line_types, angles

    def _init_ui(self):
        root_layout = QtWidgets.QVBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # -----------------------------------------------------------------
        # 1. SCENE FLOW v2.0 HEADER (52px FRAMELESS)
        # -----------------------------------------------------------------
        self.hdr_widgets = ft2.build_flow_header(
            self,
            title="Vector Flow",
            version="1.0",
            logo_path=LOGO_PATH,
            has_lang=True,
            has_maximize=True,
            on_theme=self.apply_theme,
            on_accent=self.open_color_customizer,
            on_lang=self._on_lang_combo_idx,
        )
        self.lbl_app_title = self.hdr_widgets["title_lbl"]
        self.lbl_app_subtitle = QtWidgets.QLabel("")
        self.lbl_app_subtitle.setVisible(False)
        self.combo_lang = self.hdr_widgets["lang_combo"]
        lang_key = "pt" if "pt" in self.current_lang else self.current_lang
        idx = self.combo_lang.findData(lang_key)
        if idx >= 0:
            self.combo_lang.blockSignals(True)
            self.combo_lang.setCurrentIndex(idx)
            self.combo_lang.blockSignals(False)
        root_layout.addWidget(self.hdr_widgets["header"])

        content_widget = QtWidgets.QWidget()
        content_widget.setObjectName("ContentContainer")
        main_layout = QtWidgets.QVBoxLayout(content_widget)
        main_layout.setContentsMargins(14, 10, 14, 10)
        main_layout.setSpacing(10)
        root_layout.addWidget(content_widget, 1)

        # ----------------- 2. FILE SELECTION -----------------
        self.file_group = QtWidgets.QGroupBox()
        file_layout = QtWidgets.QVBoxLayout(self.file_group)
        file_layout.setContentsMargins(10, 12, 10, 8)
        file_layout.setSpacing(6)

        self.drop_area = DropArea()
        self.drop_area.fileDropped.connect(self.load_image)
        file_layout.addWidget(self.drop_area)

        btn_row = QtWidgets.QHBoxLayout()
        self.btn_browse = QtWidgets.QPushButton()
        self.btn_browse.setObjectName("SecondaryAccentBtn")
        self.btn_browse.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_browse.clicked.connect(self.on_browse_file)
        btn_row.addWidget(self.btn_browse)

        self.lbl_file_info = QtWidgets.QLabel()
        self.lbl_file_info.setStyleSheet("color: #71717a; font-style: italic;")
        btn_row.addWidget(self.lbl_file_info)
        btn_row.setStretch(0, 0)
        btn_row.setStretch(1, 1)

        file_layout.addLayout(btn_row)
        main_layout.addWidget(self.file_group)

        # ----------------- 3. PREVIEW & DETECTION -----------------
        self.preview_group = QtWidgets.QGroupBox()
        preview_vbox = QtWidgets.QVBoxLayout(self.preview_group)
        preview_vbox.setContentsMargins(10, 10, 10, 8)
        preview_vbox.setSpacing(6)

        mode_row = QtWidgets.QHBoxLayout()
        mode_row.setSpacing(6)
        self.btn_mode_side = QtWidgets.QPushButton()
        self.btn_mode_side.setCheckable(True)
        self.btn_mode_side.setChecked(True)
        self.btn_mode_side.clicked.connect(lambda: self._set_preview_mode("side_by_side"))

        self.btn_mode_large = QtWidgets.QPushButton()
        self.btn_mode_large.setCheckable(True)
        self.btn_mode_large.setChecked(False)
        self.btn_mode_large.clicked.connect(lambda: self._set_preview_mode("mask_large"))

        mode_row.addWidget(self.btn_mode_side)
        mode_row.addWidget(self.btn_mode_large)
        mode_row.addStretch()
        preview_vbox.addLayout(mode_row)

        self.preview_container = QtWidgets.QHBoxLayout()
        self.preview_container.setSpacing(10)

        # Original Preview
        self.orig_widget = QtWidgets.QWidget()
        orig_box = QtWidgets.QVBoxLayout(self.orig_widget)
        orig_box.setContentsMargins(0, 0, 0, 0)
        orig_box.setSpacing(4)
        self.lbl_orig_title = QtWidgets.QLabel()
        self.lbl_orig_title.setStyleSheet("font-weight: 600; color: #a1a1aa; font-size: 11px;")
        self.preview_orig = QtWidgets.QLabel()
        self.preview_orig.setAlignment(QtCore.Qt.AlignCenter)
        self.preview_orig.setMinimumSize(240, 150)
        self.preview_orig.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)
        self.preview_orig.setStyleSheet("background-color: #141416; border: 1px solid #2e2e34; border-radius: 4px;")
        orig_box.addWidget(self.lbl_orig_title)
        orig_box.addWidget(self.preview_orig)
        self.preview_container.addWidget(self.orig_widget)

        # Mask Preview
        self.mask_widget = QtWidgets.QWidget()
        mask_box = QtWidgets.QVBoxLayout(self.mask_widget)
        mask_box.setContentsMargins(0, 0, 0, 0)
        mask_box.setSpacing(4)
        self.lbl_mask_title = QtWidgets.QLabel()
        self.lbl_mask_title.setStyleSheet("font-weight: 600; color: #a1a1aa; font-size: 11px;")
        self.preview_mask = QtWidgets.QLabel()
        self.preview_mask.setAlignment(QtCore.Qt.AlignCenter)
        self.preview_mask.setMinimumSize(240, 150)
        self.preview_mask.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)
        self.preview_mask.setStyleSheet("background-color: #141416; border: 1px solid #2e2e34; border-radius: 4px;")
        mask_box.addWidget(self.lbl_mask_title)
        mask_box.addWidget(self.preview_mask)
        self.preview_container.addWidget(self.mask_widget)

        preview_vbox.addLayout(self.preview_container)
        main_layout.addWidget(self.preview_group)

        # ----------------- 4. VECTORIZATION SETTINGS -----------------
        self.settings_group = QtWidgets.QGroupBox()
        settings_layout = QtWidgets.QVBoxLayout(self.settings_group)
        settings_layout.setContentsMargins(10, 10, 10, 8)
        settings_layout.setSpacing(6)

        # Threshold
        thresh_row = QtWidgets.QHBoxLayout()
        self.lbl_thresh_title = QtWidgets.QLabel()
        self.lbl_thresh_title.setFixedWidth(165)
        self.slider_thresh = QtWidgets.QSlider(QtCore.Qt.Horizontal)
        self.slider_thresh.setRange(1, 254)
        self.slider_thresh.setValue(128)
        self.slider_thresh.valueChanged.connect(self.on_settings_changed)
        self.lbl_thresh_val = QtWidgets.QLabel("128")
        self.lbl_thresh_val.setFixedWidth(35)
        thresh_row.addWidget(self.lbl_thresh_title)
        thresh_row.addWidget(self.slider_thresh)
        thresh_row.addWidget(self.lbl_thresh_val)
        settings_layout.addLayout(thresh_row)

        # Douglas-Peucker
        simpl_row = QtWidgets.QHBoxLayout()
        self.lbl_simpl_title = QtWidgets.QLabel()
        self.lbl_simpl_title.setFixedWidth(165)
        self.slider_simpl = QtWidgets.QSlider(QtCore.Qt.Horizontal)
        self.slider_simpl.setRange(1, 50)
        self.slider_simpl.setValue(15)
        self.slider_simpl.valueChanged.connect(self.on_settings_changed)
        self.lbl_simpl_val = QtWidgets.QLabel("1.5 px")
        self.lbl_simpl_val.setFixedWidth(45)
        simpl_row.addWidget(self.lbl_simpl_title)
        simpl_row.addWidget(self.slider_simpl)
        simpl_row.addWidget(self.lbl_simpl_val)
        settings_layout.addLayout(simpl_row)

        # Checkboxes
        chk_row = QtWidgets.QHBoxLayout()
        self.chk_use_alpha = QtWidgets.QCheckBox()
        self.chk_use_alpha.setChecked(True)
        self.chk_use_alpha.stateChanged.connect(self.on_settings_changed)

        self.chk_invert = QtWidgets.QCheckBox()
        self.chk_invert.setChecked(False)
        self.chk_invert.stateChanged.connect(self.on_settings_changed)

        self.chk_antialiasing = QtWidgets.QCheckBox()
        self.chk_antialiasing.setChecked(True)
        self.chk_antialiasing.stateChanged.connect(self.on_settings_changed)

        chk_row.addWidget(self.chk_use_alpha)
        chk_row.addWidget(self.chk_invert)
        chk_row.addWidget(self.chk_antialiasing)
        settings_layout.addLayout(chk_row)

        # Noise Area
        noise_row = QtWidgets.QHBoxLayout()
        self.lbl_noise = QtWidgets.QLabel()
        self.lbl_noise.setFixedWidth(165)
        self.spin_min_area = QtWidgets.QSpinBox()
        self.spin_min_area.setRange(0, 1000)
        self.spin_min_area.setValue(6)
        self.spin_min_area.setSuffix(" px")
        self.spin_min_area.valueChanged.connect(self.on_settings_changed)
        noise_row.addWidget(self.lbl_noise)
        noise_row.addWidget(self.spin_min_area)
        noise_row.addStretch()
        settings_layout.addLayout(noise_row)

        main_layout.addWidget(self.settings_group)

        # ----------------- 5. 3D PARAMETERS -----------------
        self.max_group = QtWidgets.QGroupBox()
        max_layout = QtWidgets.QGridLayout(self.max_group)
        max_layout.setContentsMargins(10, 10, 10, 8)
        max_layout.setSpacing(8)

        # Target Size
        self.lbl_size = QtWidgets.QLabel()
        max_layout.addWidget(self.lbl_size, 0, 0)
        self.spin_target_size = QtWidgets.QDoubleSpinBox()
        self.spin_target_size.setRange(0.1, 100000.0)
        self.spin_target_size.setValue(100.0)
        self.spin_target_size.setDecimals(1)
        self.spin_target_size.setSuffix(" un")
        max_layout.addWidget(self.spin_target_size, 0, 1)

        # Alignment Plane
        self.lbl_plane = QtWidgets.QLabel()
        max_layout.addWidget(self.lbl_plane, 0, 2)
        self.combo_plane = QtWidgets.QComboBox()
        max_layout.addWidget(self.combo_plane, 0, 3)

        # Knot Mode
        self.lbl_knot_mode = QtWidgets.QLabel()
        max_layout.addWidget(self.lbl_knot_mode, 1, 0)
        self.combo_knot_type = QtWidgets.QComboBox()
        self.combo_knot_type.currentIndexChanged.connect(self._on_knot_mode_changed)
        max_layout.addWidget(self.combo_knot_type, 1, 1)

        # Corner Sensitivity
        self.lbl_corner_angle = QtWidgets.QLabel()
        max_layout.addWidget(self.lbl_corner_angle, 1, 2)

        corner_row = QtWidgets.QHBoxLayout()
        self.slider_corner_angle = QtWidgets.QSlider(QtCore.Qt.Horizontal)
        self.slider_corner_angle.setRange(20, 85)
        self.slider_corner_angle.setValue(45)
        self.slider_corner_angle.valueChanged.connect(self.on_settings_changed)
        self.lbl_corner_val = QtWidgets.QLabel("45°")
        self.lbl_corner_val.setFixedWidth(30)
        corner_row.addWidget(self.slider_corner_angle)
        corner_row.addWidget(self.lbl_corner_val)
        max_layout.addLayout(corner_row, 1, 3)

        # Straight Edge Prune
        self.lbl_straight_prune = QtWidgets.QLabel()
        max_layout.addWidget(self.lbl_straight_prune, 2, 0)

        prune_row = QtWidgets.QHBoxLayout()
        self.slider_straight_prune = QtWidgets.QSlider(QtCore.Qt.Horizontal)
        self.slider_straight_prune.setRange(5, 60)
        self.slider_straight_prune.setValue(25)
        self.slider_straight_prune.valueChanged.connect(self.on_settings_changed)
        self.lbl_straight_val = QtWidgets.QLabel("2.5 px")
        self.lbl_straight_val.setFixedWidth(45)
        prune_row.addWidget(self.slider_straight_prune)
        prune_row.addWidget(self.lbl_straight_val)
        max_layout.addLayout(prune_row, 2, 1)

        # Center to Origin
        self.chk_center_origin = QtWidgets.QCheckBox()
        self.chk_center_origin.setChecked(True)
        max_layout.addWidget(self.chk_center_origin, 2, 2, 1, 2)

        # Adaptive Steps
        self.chk_adaptive = QtWidgets.QCheckBox()
        self.chk_adaptive.setChecked(True)
        max_layout.addWidget(self.chk_adaptive, 3, 2, 1, 2)

        # Extrude
        self.chk_extrude = QtWidgets.QCheckBox()
        self.chk_extrude.setChecked(True)
        self.chk_extrude.toggled.connect(self._toggle_extrude_spin)
        max_layout.addWidget(self.chk_extrude, 3, 0)

        self.spin_extrude_amount = QtWidgets.QDoubleSpinBox()
        self.spin_extrude_amount.setRange(0.01, 5000.0)
        self.spin_extrude_amount.setValue(5.0)
        self.spin_extrude_amount.setSuffix(" un")
        max_layout.addWidget(self.spin_extrude_amount, 3, 1)

        main_layout.addWidget(self.max_group)

        # ----------------- 6. STATUS & ACTIONS -----------------
        self.lbl_stats = QtWidgets.QLabel()
        self.lbl_stats.setStyleSheet("color: #38bdf8; font-weight: 500;")
        main_layout.addWidget(self.lbl_stats)

        actions_row = QtWidgets.QHBoxLayout()
        actions_row.setSpacing(8)

        self.btn_reset = QtWidgets.QPushButton()
        self.btn_reset.setObjectName("btnReset")
        self.btn_reset.setFixedWidth(160)
        self.btn_reset.clicked.connect(self.reset_to_defaults)
        actions_row.addWidget(self.btn_reset)

        self.btn_generate = QtWidgets.QPushButton()
        self.btn_generate.setObjectName("PrimaryBtn")
        self.btn_generate.setFixedHeight(36)
        self.btn_generate.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_generate.setEnabled(False)
        self.btn_generate.clicked.connect(self.generate_spline_in_max)
        actions_row.addWidget(self.btn_generate)

        main_layout.addLayout(actions_row)

        # ----------------- 7. SCENE FLOW v2.0 FOOTER -----------------
        root_layout.addWidget(self._status_bar)

    def apply_theme(self, theme_name, accent_color=None):
        if theme_name not in ("dark", "light"):
            theme_name = "dark"
        self.current_theme = theme_name
        if accent_color:
            self.current_accent = accent_color
        is_dark = (theme_name == "dark")
        ft2.save_global_prefs({"theme": theme_name, "theme_accent": self.current_accent})
        bg_preview = "#16191D" if is_dark else "#EAECEF"
        brd_preview = "rgba(255,255,255,0.08)" if is_dark else "rgba(0,0,0,0.12)"
        extra_qss = f"""
            QLabel#DropArea, QLabel#PreviewBox {{
                background-color: {bg_preview};
                border: 1px dashed {brd_preview};
                border-radius: 8px;
            }}
        """
        self.setStyleSheet(ft2.get_flow_v2_stylesheet(is_dark=is_dark, accent_color=self.current_accent, extra_qss=extra_qss))
        all_widgets = dict(self.hdr_widgets)
        all_widgets.update(getattr(self, "footer_widgets", {}))
        ft2.update_header_footer_icons(all_widgets, is_dark=is_dark, accent_color=self.current_accent)
        if hasattr(self, "footer_widgets") and self.footer_widgets.get("set_status"):
            self.footer_widgets["set_status"]("Ready")

    def open_color_customizer(self):
        dlg = ft2.AccentCustomizerDialog(
            current_accent=self.current_accent,
            is_dark=(self.current_theme == "dark"),
            on_select=lambda hx: self.apply_theme(self.current_theme, hx),
            parent=self,
        )
        dlg.exec_() if hasattr(dlg, "exec_") else dlg.exec()

    def _on_lang_combo_idx(self, idx):
        code = self.combo_lang.itemData(idx) or "en"
        if code == "pt":
            code = "pt-br"
        if code in LOCALIZATION:
            self.apply_language(code)

    def _set_preview_mode(self, mode):
        self.preview_mode = mode
        if mode == "side_by_side":
            self.btn_mode_side.setChecked(True)
            self.btn_mode_large.setChecked(False)
            self.orig_widget.setVisible(True)
            self.preview_mask.setMinimumSize(240, 150)
        else:
            self.btn_mode_side.setChecked(False)
            self.btn_mode_large.setChecked(True)
            self.orig_widget.setVisible(False)
            self.preview_mask.setMinimumSize(520, 260)
        QtCore.QTimer.singleShot(50, self._refresh_preview_pixmaps)

    def _on_language_changed(self, lang_text):
        lang_code = lang_text.strip().lower()
        if lang_code in LOCALIZATION:
            self.apply_language(lang_code)

    def apply_language(self, lang_code):
        self.current_lang = lang_code
        self._save_language(lang_code)

        self.setWindowTitle(self.t('win_title'))
        self.lbl_app_subtitle.setText(self.t('app_subtitle'))

        # Group 1
        self.file_group.setTitle(self.t('group_file'))
        if not self.current_image_path:
            self.drop_area.setText(self.t('drop_hint'))
            self.lbl_file_info.setText(self.t('no_file'))
        else:
            fname = os.path.basename(self.current_image_path)
            self.drop_area.setText(self.t('drop_loaded').format(name=fname))
        self.btn_browse.setText(self.t('btn_browse'))

        # Group 2
        self.preview_group.setTitle(self.t('group_preview'))
        self.btn_mode_side.setText(self.t('mode_side_by_side'))
        self.btn_mode_large.setText(self.t('mode_mask_large'))
        self.lbl_orig_title.setText(self.t('lbl_orig'))
        self.lbl_mask_title.setText(self.t('lbl_mask'))

        # Group 3
        self.settings_group.setTitle(self.t('group_vector'))
        self.lbl_thresh_title.setText(self.t('lbl_thresh'))
        self.lbl_simpl_title.setText(self.t('lbl_simpl'))
        self.chk_use_alpha.setText(self.t('chk_alpha'))
        self.chk_invert.setText(self.t('chk_invert'))
        self.chk_antialiasing.setText(self.t('chk_aa'))
        self.chk_antialiasing.setToolTip(self.t('chk_aa_tip'))
        self.lbl_noise.setText(self.t('lbl_noise'))

        # Group 4
        self.max_group.setTitle(self.t('group_3d'))
        self.lbl_size.setText(self.t('lbl_size'))
        self.lbl_plane.setText(self.t('lbl_plane'))
        curr_plane = self.combo_plane.currentIndex()
        self.combo_plane.blockSignals(True)
        self.combo_plane.clear()
        self.combo_plane.addItems([self.t('plane_xy'), self.t('plane_xz')])
        self.combo_plane.setCurrentIndex(curr_plane if curr_plane >= 0 else 0)
        self.combo_plane.blockSignals(False)

        self.lbl_knot_mode.setText(self.t('lbl_knot_mode'))
        curr_knot = self.combo_knot_type.currentIndex()
        self.combo_knot_type.blockSignals(True)
        self.combo_knot_type.clear()
        self.combo_knot_type.addItems([self.t('knot_hybrid'), self.t('knot_corner'), self.t('knot_smooth')])
        self.combo_knot_type.setCurrentIndex(curr_knot if curr_knot >= 0 else 0)
        self.combo_knot_type.blockSignals(False)

        self.lbl_corner_angle.setText(self.t('lbl_corner_angle'))
        self.lbl_straight_prune.setText(self.t('lbl_straight_prune'))
        self.lbl_straight_prune.setToolTip(self.t('lbl_straight_prune_tip'))
        self.chk_center_origin.setText(self.t('chk_center'))
        self.chk_adaptive.setText(self.t('chk_adaptive'))
        self.chk_adaptive.setToolTip(self.t('chk_adaptive_tip'))
        self.chk_extrude.setText(self.t('chk_extrude'))

        # Actions
        self.btn_reset.setText(self.t('btn_reset'))
        self.btn_reset.setToolTip(self.t('btn_reset_tip'))
        self.btn_generate.setText(self.t('btn_generate'))

        if not self.cached_contours:
            self.lbl_stats.setText(self.t('status_ready'))

    def reset_to_defaults(self):
        self.slider_thresh.blockSignals(True)
        self.slider_simpl.blockSignals(True)
        self.slider_corner_angle.blockSignals(True)
        self.slider_straight_prune.blockSignals(True)
        self.spin_min_area.blockSignals(True)
        self.spin_target_size.blockSignals(True)
        self.spin_extrude_amount.blockSignals(True)
        self.chk_invert.blockSignals(True)
        self.chk_antialiasing.blockSignals(True)
        self.chk_use_alpha.blockSignals(True)
        self.chk_center_origin.blockSignals(True)
        self.chk_adaptive.blockSignals(True)
        self.chk_extrude.blockSignals(True)
        self.combo_plane.blockSignals(True)
        self.combo_knot_type.blockSignals(True)

        self.slider_thresh.setValue(128)
        self.slider_simpl.setValue(15)
        self.slider_corner_angle.setValue(45)
        self.slider_straight_prune.setValue(25)
        self.spin_min_area.setValue(6)
        self.spin_target_size.setValue(100.0)
        self.spin_extrude_amount.setValue(5.0)
        self.chk_invert.setChecked(False)
        self.chk_antialiasing.setChecked(True)
        self.chk_use_alpha.setChecked(self.has_alpha)
        self.chk_center_origin.setChecked(True)
        self.chk_adaptive.setChecked(True)
        self.chk_extrude.setChecked(True)
        self.combo_plane.setCurrentIndex(0)
        self.combo_knot_type.setCurrentIndex(0)

        self.slider_thresh.blockSignals(False)
        self.slider_simpl.blockSignals(False)
        self.slider_corner_angle.blockSignals(False)
        self.slider_straight_prune.blockSignals(False)
        self.spin_min_area.blockSignals(False)
        self.spin_target_size.blockSignals(False)
        self.spin_extrude_amount.blockSignals(False)
        self.chk_invert.blockSignals(False)
        self.chk_antialiasing.blockSignals(False)
        self.chk_use_alpha.blockSignals(False)
        self.chk_center_origin.blockSignals(False)
        self.chk_adaptive.blockSignals(False)
        self.chk_extrude.blockSignals(False)
        self.combo_plane.blockSignals(False)
        self.combo_knot_type.blockSignals(False)

        self.lbl_thresh_val.setText("128")
        self.lbl_simpl_val.setText("1.5 px")
        self.lbl_corner_val.setText("45°")
        self.lbl_straight_val.setText("2.5 px")
        self.spin_extrude_amount.setEnabled(True)

        self.update_vectorization()

    def resizeEvent(self, event):
        super(VectorFlowTool, self).resizeEvent(event)
        self._refresh_preview_pixmaps()

    def _refresh_preview_pixmaps(self):
        if self.last_qimg_orig is not None and self.orig_widget.isVisible():
            pix = QtGui.QPixmap.fromImage(self.last_qimg_orig).scaled(
                self.preview_orig.size(), QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation
            )
            self.preview_orig.setPixmap(pix)

        if self.last_qimg_mask is not None:
            pix = QtGui.QPixmap.fromImage(self.last_qimg_mask).scaled(
                self.preview_mask.size(), QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation
            )
            self.preview_mask.setPixmap(pix)

    def _toggle_extrude_spin(self, checked):
        self.spin_extrude_amount.setEnabled(checked)

    def on_browse_file(self):
        file_filter = (
            "All Supported Formats (*.png *.jpg *.jpeg *.svg *.ai *.pdf *.cdr *.bmp *.tif *.webp);;"
            "Vectors & Documents (*.svg *.ai *.pdf *.cdr);;"
            "Adobe Illustrator (*.ai);;"
            "PDF Documents (*.pdf);;"
            "CorelDRAW (*.cdr);;"
            "SVG Vectors (*.svg);;"
            "Raster Images (*.png *.jpg *.jpeg *.bmp);;"
            "All Files (*.*)"
        )
        path, _ = QtWidgets.QFileDialog.getOpenFileName(
            self, "Select Image or Vector (PNG, SVG, AI, PDF, CDR)", "", file_filter
        )
        if path:
            self.load_image(path)

    def load_image(self, file_path):
        if not os.path.exists(file_path):
            return

        self.current_image_path = file_path
        filename = os.path.basename(file_path)
        ext = os.path.splitext(file_path)[1].lower()

        # Adobe Illustrator (.AI) and PDF (.PDF)
        if ext in ['.ai', '.pdf'] and PDF_AVAILABLE:
            try:
                pdf = pdfium.PdfDocument(file_path)
                if len(pdf) > 0:
                    page = pdf[0]
                    bitmap = page.render(scale=3.5)
                    arr = bitmap.to_numpy()
                    pdf.close()

                    h, w = arr.shape[:2]
                    channels = 1 if len(arr.shape) == 2 else arr.shape[2]
                    self.raw_image = arr
                    self.has_alpha = (channels == 4)
                    self.chk_use_alpha.setEnabled(self.has_alpha)
                    self.chk_use_alpha.setChecked(self.has_alpha)

                    doc_name = "Illustrator (AI)" if ext == '.ai' else "PDF"
                    self.lbl_file_info.setText(f"{filename} ({doc_name} {w}x{h} px)")
                    self.drop_area.setText(f"✓ {doc_name}: {filename}")
                    self.drop_area.setStyleSheet("""
                        border: 2px solid #0284c7;
                        border-radius: 8px;
                        background-color: #0c2332;
                        color: #38bdf8;
                        font-weight: 600;
                        padding: 8px;
                    """)
                    self.update_preview_original()
                    self.update_vectorization()
                    self.btn_generate.setEnabled(True)
                    return
            except Exception as ex:
                print(f"[Warning] Failed to load {ext} via pypdfium2: {ex}")

        # CorelDRAW (.CDR)
        if ext == '.cdr':
            try:
                if zipfile.is_zipfile(file_path):
                    with zipfile.ZipFile(file_path, 'r') as z:
                        candidates = [
                            'previews/preview.png',
                            'metadata/preview.png',
                            'thumbnail.png',
                            'previews/thumbnail.png'
                        ]
                        preview_entry = None
                        for c in candidates:
                            if c in z.namelist():
                                preview_entry = c
                                break
                        if not preview_entry:
                            for name in z.namelist():
                                if name.lower().endswith('.png') and ('preview' in name.lower() or 'thumb' in name.lower()):
                                    preview_entry = name
                                    break
                        if preview_entry:
                            data = z.read(preview_entry)
                            arr = cv2.imdecode(np.frombuffer(data, dtype=np.uint8), cv2.IMREAD_UNCHANGED)
                            if arr is not None:
                                h, w = arr.shape[:2]
                                channels = 1 if len(arr.shape) == 2 else arr.shape[2]
                                self.raw_image = arr
                                self.has_alpha = (channels == 4)
                                self.chk_use_alpha.setEnabled(self.has_alpha)
                                self.chk_use_alpha.setChecked(self.has_alpha)

                                self.lbl_file_info.setText(f"{filename} (CorelDRAW {w}x{h} px)")
                                self.drop_area.setText(f"✓ CorelDRAW: {filename}")
                                self.drop_area.setStyleSheet("""
                                    border: 2px solid #0284c7;
                                    border-radius: 8px;
                                    background-color: #0c2332;
                                    color: #38bdf8;
                                    font-weight: 600;
                                    padding: 8px;
                                """)
                                self.update_preview_original()
                                self.update_vectorization()
                                self.btn_generate.setEnabled(True)
                                return
            except Exception as ex:
                print(f"[Warning] Failed to extract CDR preview: {ex}")

        # SVG
        if ext == '.svg' and SVG_AVAILABLE:
            renderer = QtSvg.QSvgRenderer(file_path)
            if renderer.isValid():
                default_size = renderer.defaultSize()
                dw = default_size.width() if default_size.width() > 0 else 1024
                dh = default_size.height() if default_size.height() > 0 else 1024
                target_max = 2048
                scale = target_max / float(max(dw, dh))
                rw = int(dw * scale)
                rh = int(dh * scale)

                qimg = QtGui.QImage(rw, rh, QtGui.QImage.Format_ARGB32_Premultiplied)
                qimg.fill(QtCore.Qt.transparent)
                painter = QtGui.QPainter(qimg)
                renderer.render(painter)
                painter.end()

                ptr = qimg.bits()
                arr = np.array(ptr, copy=True).reshape((rh, rw, 4))

                self.raw_image = arr
                self.has_alpha = True
                self.chk_use_alpha.setEnabled(True)
                self.chk_use_alpha.setChecked(True)

                self.lbl_file_info.setText(f"{filename} (SVG {rw}x{rh} px)")
                self.drop_area.setText(f"✓ SVG: {filename}")
                self.drop_area.setStyleSheet("""
                    border: 2px solid #0284c7;
                    border-radius: 8px;
                    background-color: #0c2332;
                    color: #38bdf8;
                    font-weight: 600;
                    padding: 8px;
                """)
                self.update_preview_original()
                self.update_vectorization()
                self.btn_generate.setEnabled(True)
                return

        # Raster Images
        if CV2_AVAILABLE:
            self.raw_image = cv2.imdecode(np.fromfile(file_path, dtype=np.uint8), cv2.IMREAD_UNCHANGED)
            if self.raw_image is None:
                self.raw_image = cv2.imread(file_path, cv2.IMREAD_UNCHANGED)

            if self.raw_image is not None:
                h, w = self.raw_image.shape[:2]
                channels = 1 if len(self.raw_image.shape) == 2 else self.raw_image.shape[2]
                self.has_alpha = (channels == 4)
                self.chk_use_alpha.setEnabled(self.has_alpha)
                self.chk_use_alpha.setChecked(self.has_alpha)

                self.lbl_file_info.setText(f"{filename} ({w}x{h} px)")
                self.drop_area.setText(f"✓ {filename}")
                self.drop_area.setStyleSheet("""
                    border: 2px solid #0284c7;
                    border-radius: 8px;
                    background-color: #0c2332;
                    color: #38bdf8;
                    font-weight: 600;
                    padding: 8px;
                """)
                self.update_preview_original()
                self.update_vectorization()
                self.btn_generate.setEnabled(True)
        else:
            qimg = QtGui.QImage(file_path)
            if not qimg.isNull():
                self.raw_image = qimg
                self.has_alpha = qimg.hasAlphaChannel()
                self.chk_use_alpha.setEnabled(self.has_alpha)
                self.chk_use_alpha.setChecked(self.has_alpha)
                self.lbl_file_info.setText(f"{filename} ({qimg.width()}x{qimg.height()} px)")
                self.update_preview_original()
                self.update_vectorization()
                self.btn_generate.setEnabled(True)

    def update_preview_original(self):
        if CV2_AVAILABLE and isinstance(self.raw_image, np.ndarray):
            h, w = self.raw_image.shape[:2]
            if len(self.raw_image.shape) == 2:
                qimg = QtGui.QImage(self.raw_image.data, w, h, w, QtGui.QImage.Format_Grayscale8)
            elif self.raw_image.shape[2] == 4:
                rgb = cv2.cvtColor(self.raw_image, cv2.COLOR_BGRA2RGBA)
                qimg = QtGui.QImage(rgb.data, w, h, w * 4, QtGui.QImage.Format_RGBA8888)
            else:
                rgb = cv2.cvtColor(self.raw_image, cv2.COLOR_BGR2RGB)
                qimg = QtGui.QImage(rgb.data, w, h, w * 3, QtGui.QImage.Format_RGB888)

            self.last_qimg_orig = qimg
            if self.orig_widget.isVisible():
                pixmap = QtGui.QPixmap.fromImage(qimg).scaled(
                    self.preview_orig.size(), QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation
                )
                self.preview_orig.setPixmap(pixmap)
        elif isinstance(self.raw_image, QtGui.QImage):
            self.last_qimg_orig = self.raw_image
            if self.orig_widget.isVisible():
                pixmap = QtGui.QPixmap.fromImage(self.raw_image).scaled(
                    self.preview_orig.size(), QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation
                )
                self.preview_orig.setPixmap(pixmap)

    def _on_knot_mode_changed(self, idx):
        is_hybrid = (idx == 0)
        self.lbl_corner_angle.setEnabled(is_hybrid)
        self.slider_corner_angle.setEnabled(is_hybrid)
        self.lbl_corner_val.setEnabled(is_hybrid)
        self.update_vectorization()

    def on_settings_changed(self):
        thresh_val = self.slider_thresh.value()
        self.lbl_thresh_val.setText(str(thresh_val))

        simpl_val = self.slider_simpl.value() / 10.0
        self.lbl_simpl_val.setText(f"{simpl_val:.1f} px")

        if hasattr(self, 'slider_corner_angle'):
            corner_ang = self.slider_corner_angle.value()
            self.lbl_corner_val.setText(f"{corner_ang}°")

        if hasattr(self, 'slider_straight_prune'):
            prune_val = self.slider_straight_prune.value() / 10.0
            self.lbl_straight_val.setText(f"{prune_val:.1f} px")

        self.update_vectorization()

    def update_vectorization(self):
        if self.raw_image is None:
            return

        thresh_val = self.slider_thresh.value()
        invert = self.chk_invert.isChecked()
        use_alpha = self.chk_use_alpha.isChecked() and self.has_alpha
        min_area = self.spin_min_area.value()
        epsilon = self.slider_simpl.value() / 10.0

        if CV2_AVAILABLE and isinstance(self.raw_image, np.ndarray):
            h, w = self.raw_image.shape[:2]

            if use_alpha and len(self.raw_image.shape) == 3 and self.raw_image.shape[2] == 4:
                src_channel = self.raw_image[:, :, 3]
            else:
                if len(self.raw_image.shape) == 3:
                    src_channel = cv2.cvtColor(self.raw_image[:, :, :3], cv2.COLOR_BGR2GRAY)
                else:
                    src_channel = self.raw_image

            if hasattr(self, 'chk_antialiasing') and self.chk_antialiasing.isChecked():
                src_channel = cv2.GaussianBlur(src_channel, (3, 3), 0.8)

            _, binary = cv2.threshold(src_channel, thresh_val, 255, cv2.THRESH_BINARY)
            if invert:
                binary = cv2.bitwise_not(binary)

            self.binary_mask = binary

            contours, hierarchy = cv2.findContours(binary, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)

            prune_val = (self.slider_straight_prune.value() / 10.0) if hasattr(self, 'slider_straight_prune') else 2.5
            corner_ang = self.slider_corner_angle.value() if hasattr(self, 'slider_corner_angle') else 45
            knot_mode = self.combo_knot_type.currentIndex() if hasattr(self, 'combo_knot_type') else 0

            simplified_contours = []
            total_knots = 0
            if contours is not None:
                for c in contours:
                    area = cv2.contourArea(c)
                    if area < min_area:
                        continue
                    approx = cv2.approxPolyDP(c, epsilon, closed=True)
                    if len(approx) >= 3:
                        cleaned = self.prune_straight_edges(approx, corner_ang, prune_val)
                        if len(cleaned) >= 3:
                            simplified_contours.append(cleaned)
                            total_knots += len(cleaned)

            self.cached_contours = simplified_contours
            self.cached_hierarchy = hierarchy

            mask_rgb = cv2.cvtColor(binary, cv2.COLOR_GRAY2RGB)
            cv2.drawContours(mask_rgb, simplified_contours, -1, (0, 220, 255), 1)

            total_corners = 0
            total_smooths = 0

            for c in simplified_contours:
                k_types, _, _ = self.classify_contour_knots(c, corner_ang, knot_mode)
                for i, pt in enumerate(c):
                    px, py = int(pt[0][0]), int(pt[0][1])
                    if k_types[i] == 'corner':
                        cv2.circle(mask_rgb, (px, py), 2, (0, 100, 255), -1)
                        total_corners += 1
                    else:
                        total_smooths += 1

            qimg_mask = QtGui.QImage(mask_rgb.data, w, h, w * 3, QtGui.QImage.Format_RGB888)
            self.last_qimg_mask = qimg_mask

            pixmap_mask = QtGui.QPixmap.fromImage(qimg_mask).scaled(
                self.preview_mask.size(), QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation
            )
            self.preview_mask.setPixmap(pixmap_mask)

            stats_text = self.t('status_stats').format(
                c=len(simplified_contours),
                cr=total_corners,
                sm=total_smooths,
                k=total_knots
            )
            self.lbl_stats.setText(stats_text)

    def generate_spline_in_max(self):
        if not self.cached_contours:
            QtWidgets.QMessageBox.warning(
                self, self.t('msg_error_title'), self.t('msg_no_contours')
            )
            return

        if not IN_MAX or rt is None:
            QtWidgets.QMessageBox.information(
                self, self.t('msg_demo_title'),
                self.t('msg_demo_body').format(
                    c=len(self.cached_contours),
                    v=sum(len(c) for c in self.cached_contours)
                )
            )
            return

        try:
            h, w = self.binary_mask.shape[:2]
            target_size = float(self.spin_target_size.value())
            max_dim = max(h, w)
            scale = (target_size / float(max_dim)) if max_dim > 0 else 1.0

            center_x = (float(w) * scale) / 2.0 if self.chk_center_origin.isChecked() else 0.0
            center_y = (float(h) * scale) / 2.0 if self.chk_center_origin.isChecked() else 0.0

            is_xy = (self.combo_plane.currentIndex() == 0)
            knot_mode = int(self.combo_knot_type.currentIndex())
            corner_ang = float(self.slider_corner_angle.value())

            ref_disabled = False
            try:
                try:
                    rt.disableRefMsgs()
                    ref_disabled = True
                except Exception:
                    ref_disabled = False

                sp = rt.SplineShape()
                base_name = os.path.splitext(os.path.basename(self.current_image_path))[0] if self.current_image_path else "Spline"
                sp.name = f"{base_name}_VectorFlow"

                if self.chk_adaptive.isChecked():
                    sp.adaptive = True

                for c_idx, cnt in enumerate(self.cached_contours):
                    poly_idx = rt.addNewSpline(sp)
                    n_pts = len(cnt)

                    knot_types, line_types, _ = self.classify_contour_knots(cnt, corner_ang, knot_mode)

                    for pt_idx in range(n_pts):
                        pt = cnt[pt_idx][0]
                        px = float(pt[0])
                        py = float(pt[1])

                        wx = (px * scale) - center_x
                        wy = ((float(h) - py) * scale) - center_y

                        pos = rt.Point3(wx, wy, 0.0) if is_xy else rt.Point3(wx, 0.0, wy)

                        kt_str = knot_types[pt_idx]
                        k_sym = rt.Name("corner") if kt_str == 'corner' else rt.Name("smooth")

                        lt_str = line_types[pt_idx]
                        l_sym = rt.Name("line") if lt_str == 'line' else rt.Name("curve")

                        rt.addKnot(sp, int(poly_idx), k_sym, l_sym, pos)

                    rt.close(sp, int(poly_idx))

                rt.updateShape(sp)

                if self.chk_extrude.isChecked():
                    extrude_mod = rt.Extrude()
                    extrude_mod.amount = float(self.spin_extrude_amount.value())
                    extrude_mod.capStart = True
                    extrude_mod.capEnd = True
                    extrude_mod.capType = int(0)
                    rt.addModifier(sp, extrude_mod)

                rt.select(sp)

            finally:
                if ref_disabled:
                    try:
                        rt.enableRefMsgs()
                    except Exception:
                        pass
                try:
                    rt.redrawViews()
                except Exception:
                    pass

            ext_label = self.t('yes') if self.chk_extrude.isChecked() else self.t('no')
            msg = self.t('msg_success_body').format(
                name=sp.name,
                c=len(self.cached_contours),
                v=sum(len(c) for c in self.cached_contours),
                ext=ext_label
            )
            QtWidgets.QMessageBox.information(self, self.t('msg_success_title'), msg)

        except Exception as e:
            QtWidgets.QMessageBox.critical(
                self, self.t('msg_error_title'), f"Error creating spline:\n{str(e)}"
            )


def show_ui():
    app = QtWidgets.QApplication.instance()
    created_app = False
    if not app:
        app = QtWidgets.QApplication(sys.argv)
        created_app = True

    global _vector_flow_dialog
    try:
        _vector_flow_dialog.close()
        _vector_flow_dialog.deleteLater()
    except Exception:
        pass

    _vector_flow_dialog = VectorFlowTool()
    _vector_flow_dialog.show()

    if created_app:
        sys.exit(app.exec_())

    return _vector_flow_dialog


if __name__ == "__main__":
    show_ui()
