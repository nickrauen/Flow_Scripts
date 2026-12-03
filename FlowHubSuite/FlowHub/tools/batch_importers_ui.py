# -*- coding: utf-8 -*-
"""
Batch FBX & DWG Importers — Scene Flow v2.0 UI
Modern frameless PySide6/PySide2 UIs for Batch_FBX_Importer.ms & Batch_DWG_Importer.ms.
"""

import os
import sys

try:
    from PySide6 import QtWidgets, QtCore, QtGui
except ImportError:
    from PySide2 import QtWidgets, QtCore, QtGui

IN_MAX = False
rt = None
try:
    import pymxs
    rt = pymxs.runtime
    IN_MAX = True
except Exception:
    IN_MAX = False

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
FLOWHUB_DIR = os.path.dirname(TOOLS_DIR)
if FLOWHUB_DIR not in sys.path:
    sys.path.insert(0, FLOWHUB_DIR)

import flow_theme_v2 as ft2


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


def _get_tool_logo(filename):
    candidates = [
        os.path.join(FLOWHUB_DIR, "icons", filename),
        os.path.join(r"C:\Users\Nick\Documents\Antigravity\Scripts\FlowHub\icons", filename),
    ]
    for p in candidates:
        if os.path.exists(p):
            return p
    return None


def _scan_files_recursive(folder, ext, recursive=True):
    found = []
    ext_low = ext.lower()
    if recursive:
        for root, _, files in os.walk(folder):
            for f in sorted(files):
                if f.lower().endswith(ext_low):
                    found.append(os.path.join(root, f))
    else:
        for f in sorted(os.listdir(folder)):
            full = os.path.join(folder, f)
            if os.path.isfile(full) and f.lower().endswith(ext_low):
                found.append(full)
    return found


# =============================================================================
# 1. BATCH FBX IMPORTER (SCENE FLOW v2.0 UI)
# =============================================================================
class BatchFBXImporterWindow(QtWidgets.QMainWindow):
    def __init__(self, parent=None):
        super(BatchFBXImporterWindow, self).__init__(parent)
        self.setObjectName("BatchFBXImporterWindow")
        self.setWindowFlags(QtCore.Qt.Window | QtCore.Qt.FramelessWindowHint)

        prefs = ft2.load_global_prefs()
        self.current_theme = prefs.get("theme", "dark")
        self.current_accent = prefs.get("theme_accent", "#3FB8AF")
        self.fbx_files = []
        self.last_folder = ""
        self.has_corona = bool(IN_MAX and rt and getattr(rt, "CoronaLegacyMtl", None) is not None)

        self.setWindowTitle("Batch FBX Importer v1.0")
        self.resize(470, 680)
        self.setMinimumWidth(430)

        logo_path = _get_tool_logo("batch_fbx_header.png") or _get_tool_logo("tool_batch_fbx.png")
        if logo_path:
            self.setWindowIcon(QtGui.QIcon(logo_path))

        self._setup_ui(logo_path)
        self.footer_widgets = ft2.setup_flow_footer(
            self, tool_name="Batch FBX Importer", version="1.0", status_text="Pronto"
        )
        self.apply_theme(self.current_theme, self.current_accent)

    def _setup_ui(self, logo_path):
        root = QtWidgets.QWidget()
        root.setObjectName("CentralWidget")
        self.setCentralWidget(root)
        root_lay = QtWidgets.QVBoxLayout(root)
        root_lay.setContentsMargins(0, 0, 0, 0)
        root_lay.setSpacing(0)

        self.hdr_widgets = ft2.build_flow_header(
            self,
            title="Batch FBX Importer",
            version="1.0",
            logo_path=logo_path,
            has_lang=False,
            has_maximize=False,
            on_theme=self.apply_theme,
            on_accent=self.open_color_customizer,
        )
        root_lay.addWidget(self.hdr_widgets["header"])

        content = QtWidgets.QWidget()
        content.setObjectName("ContentContainer")
        lay = QtWidgets.QVBoxLayout(content)
        lay.setContentsMargins(14, 12, 14, 10)
        lay.setSpacing(10)
        root_lay.addWidget(content, 1)

        # --- Group 1: Origem dos Arquivos ---
        grp_src = QtWidgets.QGroupBox("Origem dos Arquivos")
        src_lay = QtWidgets.QVBoxLayout(grp_src)
        src_lay.setSpacing(8)

        btn_row = QtWidgets.QHBoxLayout()
        btn_row.setSpacing(8)
        self.btn_sel_folder = QtWidgets.QPushButton("Selecionar Pasta...")
        self.btn_sel_folder.setObjectName("SecondaryAccentBtn")
        self.btn_sel_folder.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_sel_folder.clicked.connect(self.on_select_folder)

        self.btn_sel_files = QtWidgets.QPushButton("Selecionar Arquivos...")
        self.btn_sel_files.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_sel_files.clicked.connect(self.on_select_files)
        btn_row.addWidget(self.btn_sel_folder, 1)
        btn_row.addWidget(self.btn_sel_files, 1)
        src_lay.addLayout(btn_row)

        self.chk_subfolders = QtWidgets.QCheckBox("Buscar em subpastas recursivamente")
        self.chk_subfolders.setChecked(True)
        src_lay.addWidget(self.chk_subfolders)

        self.edt_folder = QtWidgets.QLineEdit()
        self.edt_folder.setReadOnly(True)
        self.edt_folder.setPlaceholderText("Pasta selecionada...")
        src_lay.addWidget(self.edt_folder)

        self.list_files = QtWidgets.QListWidget()
        self.list_files.setMinimumHeight(115)
        src_lay.addWidget(self.list_files)

        bot_src = QtWidgets.QHBoxLayout()
        self.btn_clear = QtWidgets.QPushButton("Limpar Lista")
        self.btn_clear.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_clear.clicked.connect(self.on_clear_list)
        self.lbl_count = QtWidgets.QLabel("Total de arquivos: 0")
        self.lbl_count.setStyleSheet("color: #8B9399; font-size: 11px;")
        bot_src.addWidget(self.btn_clear)
        bot_src.addStretch()
        bot_src.addWidget(self.lbl_count)
        src_lay.addLayout(bot_src)
        lay.addWidget(grp_src)

        # --- Group 2: Opções de Importação ---
        grp_opt = QtWidgets.QGroupBox("Opções de Importação")
        opt_lay = QtWidgets.QVBoxLayout(grp_opt)
        opt_lay.setSpacing(6)

        self.chk_rename_mesh = QtWidgets.QCheckBox("Renomear objetos com o nome do arquivo FBX")
        self.chk_rename_mesh.setChecked(True)
        self.chk_rename_mat = QtWidgets.QCheckBox("Renomear materiais com o nome do arquivo")
        self.chk_rename_mat.setChecked(True)
        self.chk_convert_poly = QtWidgets.QCheckBox("Converter malhas para Editable Poly")
        self.chk_convert_poly.setChecked(True)
        self.chk_corona_legacy = QtWidgets.QCheckBox("Converter para Corona Legacy (CoronaLegacyMtl)")
        self.chk_corona_legacy.setChecked(self.has_corona)
        self.chk_corona_legacy.setEnabled(self.has_corona)
        self.chk_align_floor = QtWidgets.QCheckBox("Alinhar base ao piso (Z = 0)")
        self.chk_align_floor.setChecked(True)
        self.chk_distribute = QtWidgets.QCheckBox("Distribuir objetos lado a lado (evitar sobreposição)")
        self.chk_distribute.setChecked(True)

        for chk in [
            self.chk_rename_mesh, self.chk_rename_mat, self.chk_convert_poly,
            self.chk_corona_legacy, self.chk_align_floor, self.chk_distribute
        ]:
            opt_lay.addWidget(chk)

        sp_row = QtWidgets.QHBoxLayout()
        sp_row.addWidget(QtWidgets.QLabel("Espaçamento (distância):"))
        self.spn_spacing = QtWidgets.QDoubleSpinBox()
        self.spn_spacing.setRange(0.0, 10000.0)
        self.spn_spacing.setValue(30.0)
        sp_row.addWidget(self.spn_spacing)
        sp_row.addStretch()
        opt_lay.addLayout(sp_row)

        lyr_row = QtWidgets.QHBoxLayout()
        self.chk_new_layer = QtWidgets.QCheckBox("Criar nova Layer:")
        self.edt_layer_name = QtWidgets.QLineEdit("FBX_Imports")
        lyr_row.addWidget(self.chk_new_layer)
        lyr_row.addWidget(self.edt_layer_name, 1)
        opt_lay.addLayout(lyr_row)
        lay.addWidget(grp_opt)

        # --- Group 3: Execução ---
        grp_run = QtWidgets.QGroupBox("Importação")
        run_lay = QtWidgets.QVBoxLayout(grp_run)
        run_lay.setSpacing(8)

        self.btn_run = QtWidgets.QPushButton("IMPORTAR FBX EM LOTE")
        self.btn_run.setObjectName("PrimaryBtn")
        self.btn_run.setFixedHeight(38)
        self.btn_run.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_run.clicked.connect(self.on_run_import)
        run_lay.addWidget(self.btn_run)

        self.progress = QtWidgets.QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.progress.setTextVisible(False)
        run_lay.addWidget(self.progress)

        self.lbl_status = QtWidgets.QLabel("Pronto para iniciar.")
        self.lbl_status.setAlignment(QtCore.Qt.AlignCenter)
        self.lbl_status.setStyleSheet("color: #8B9399; font-size: 11px;")
        run_lay.addWidget(self.lbl_status)
        lay.addWidget(grp_run)

    def apply_theme(self, theme_name, accent_color=None):
        if theme_name not in ("dark", "light"):
            theme_name = "dark"
        self.current_theme = theme_name
        if accent_color:
            self.current_accent = accent_color
        is_dark = (theme_name == "dark")
        ft2.save_global_prefs({"theme": theme_name, "theme_accent": self.current_accent})
        self.setStyleSheet(ft2.get_flow_v2_stylesheet(is_dark=is_dark, accent_color=self.current_accent))
        all_w = dict(self.hdr_widgets)
        all_w.update(getattr(self, "footer_widgets", {}))
        ft2.update_header_footer_icons(all_w, is_dark=is_dark, accent_color=self.current_accent)
        if hasattr(self, "footer_widgets") and self.footer_widgets.get("set_status"):
            self.footer_widgets["set_status"]("Pronto")

    def open_color_customizer(self):
        dlg = ft2.AccentCustomizerDialog(
            current_accent=self.current_accent,
            is_dark=(self.current_theme == "dark"),
            on_select=lambda hx: self.apply_theme(self.current_theme, hx),
            parent=self,
        )
        dlg.exec_() if hasattr(dlg, "exec_") else dlg.exec()

    def _refresh_list(self):
        self.list_files.clear()
        for p in self.fbx_files:
            self.list_files.addItem(os.path.basename(p))
        self.lbl_count.setText(f"Total de arquivos: {len(self.fbx_files)}")
        self.progress.setValue(0)
        self.lbl_status.setText(f"{len(self.fbx_files)} arquivo(s) pronto(s) para importar.")

    def on_select_folder(self):
        folder = QtWidgets.QFileDialog.getExistingDirectory(self, "Selecione a pasta com arquivos FBX", self.last_folder)
        if folder:
            self.last_folder = folder
            self.edt_folder.setText(folder)
            self.fbx_files = _scan_files_recursive(folder, ".fbx", self.chk_subfolders.isChecked())
            self._refresh_list()

    def on_select_files(self):
        files, _ = QtWidgets.QFileDialog.getOpenFileNames(self, "Selecione os arquivos FBX", self.last_folder, "FBX (*.fbx)")
        if files:
            self.last_folder = os.path.dirname(files[0])
            self.edt_folder.setText("(Múltiplos arquivos selecionados)")
            self.fbx_files = list(files)
            self._refresh_list()

    def on_clear_list(self):
        self.fbx_files = []
        self.edt_folder.setText("")
        self.list_files.clear()
        self.lbl_count.setText("Total de arquivos: 0")
        self.progress.setValue(0)
        self.lbl_status.setText("Lista limpa.")

    def on_run_import(self):
        if not self.fbx_files:
            QtWidgets.QMessageBox.warning(self, "Batch FBX Importer", "Nenhum arquivo FBX na lista! Selecione uma pasta ou arquivos primeiro.")
            return
        if not IN_MAX or not rt:
            QtWidgets.QMessageBox.information(self, "Batch FBX Importer", "Execute dentro do 3ds Max.")
            return

        self.lbl_status.setText("Importando arquivos FBX...")
        self.progress.setValue(10)
        QtWidgets.QApplication.processEvents()

        arr = rt.Array()
        for f in self.fbx_files:
            rt.append(arr, f)

        rt.FlowBatchFBX_RunBatch(
            arr,
            renameMesh=self.chk_rename_mesh.isChecked(),
            renameMat=self.chk_rename_mat.isChecked(),
            convertPoly=self.chk_convert_poly.isChecked(),
            coronaLegacy=self.chk_corona_legacy.isChecked(),
            alignFloor=self.chk_align_floor.isChecked(),
            distribute=self.chk_distribute.isChecked(),
            spacingVal=float(self.spn_spacing.value()),
            newLayer=self.chk_new_layer.isChecked(),
            layerName=self.edt_layer_name.text(),
            showPopup=True,
        )
        self.progress.setValue(100)
        self.lbl_status.setText(f"Concluído! {len(self.fbx_files)} arquivo(s) processado(s).")
        if self.footer_widgets.get("set_status"):
            self.footer_widgets["set_status"]("Importação concluída")


# =============================================================================
# 2. BATCH DWG IMPORTER (SCENE FLOW v2.0 UI)
# =============================================================================
class BatchDWGImporterWindow(QtWidgets.QMainWindow):
    def __init__(self, parent=None):
        super(BatchDWGImporterWindow, self).__init__(parent)
        self.setObjectName("BatchDWGImporterWindow")
        self.setWindowFlags(QtCore.Qt.Window | QtCore.Qt.FramelessWindowHint)

        prefs = ft2.load_global_prefs()
        self.current_theme = prefs.get("theme", "dark")
        self.current_accent = prefs.get("theme_accent", "#3FB8AF")
        self.dwg_files = []
        self.last_folder = ""
        self.has_corona = bool(IN_MAX and rt and getattr(rt, "CoronaLegacyMtl", None) is not None)

        self.setWindowTitle("Batch DWG Importer v1.0")
        self.resize(480, 740)
        self.setMinimumWidth(440)

        logo_path = _get_tool_logo("batch_dwg_header.png") or _get_tool_logo("tool_batch_dwg.png")
        if logo_path:
            self.setWindowIcon(QtGui.QIcon(logo_path))

        self._setup_ui(logo_path)
        self.footer_widgets = ft2.setup_flow_footer(
            self, tool_name="Batch DWG Importer", version="1.0", status_text="Pronto"
        )
        self.apply_theme(self.current_theme, self.current_accent)

    def _setup_ui(self, logo_path):
        root = QtWidgets.QWidget()
        root.setObjectName("CentralWidget")
        self.setCentralWidget(root)
        root_lay = QtWidgets.QVBoxLayout(root)
        root_lay.setContentsMargins(0, 0, 0, 0)
        root_lay.setSpacing(0)

        self.hdr_widgets = ft2.build_flow_header(
            self,
            title="Batch DWG Importer",
            version="1.0",
            logo_path=logo_path,
            has_lang=False,
            has_maximize=False,
            on_theme=self.apply_theme,
            on_accent=self.open_color_customizer,
        )
        root_lay.addWidget(self.hdr_widgets["header"])

        content = QtWidgets.QWidget()
        content.setObjectName("ContentContainer")
        lay = QtWidgets.QVBoxLayout(content)
        lay.setContentsMargins(14, 10, 14, 10)
        lay.setSpacing(8)
        root_lay.addWidget(content, 1)

        # --- Group 1: Origem dos Arquivos ---
        grp_src = QtWidgets.QGroupBox("Origem dos Arquivos")
        src_lay = QtWidgets.QVBoxLayout(grp_src)
        src_lay.setSpacing(6)

        btn_row = QtWidgets.QHBoxLayout()
        btn_row.setSpacing(8)
        self.btn_sel_folder = QtWidgets.QPushButton("Selecionar Pasta...")
        self.btn_sel_folder.setObjectName("SecondaryAccentBtn")
        self.btn_sel_folder.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_sel_folder.clicked.connect(self.on_select_folder)

        self.btn_sel_files = QtWidgets.QPushButton("Selecionar Arquivos...")
        self.btn_sel_files.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_sel_files.clicked.connect(self.on_select_files)
        btn_row.addWidget(self.btn_sel_folder, 1)
        btn_row.addWidget(self.btn_sel_files, 1)
        src_lay.addLayout(btn_row)

        sub_row = QtWidgets.QHBoxLayout()
        self.chk_subfolders = QtWidgets.QCheckBox("Buscar em subpastas")
        self.chk_subfolders.setChecked(True)
        self.btn_clear = QtWidgets.QPushButton("Limpar Fila")
        self.btn_clear.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_clear.clicked.connect(self.on_clear_list)
        sub_row.addWidget(self.chk_subfolders)
        sub_row.addStretch()
        sub_row.addWidget(self.btn_clear)
        src_lay.addLayout(sub_row)

        self.edt_folder = QtWidgets.QLineEdit()
        self.edt_folder.setReadOnly(True)
        self.edt_folder.setPlaceholderText("Pasta selecionada...")
        src_lay.addWidget(self.edt_folder)

        self.list_files = QtWidgets.QListWidget()
        self.list_files.setFixedHeight(78)
        src_lay.addWidget(self.list_files)

        self.lbl_count = QtWidgets.QLabel("Total de arquivos: 0")
        self.lbl_count.setAlignment(QtCore.Qt.AlignRight)
        self.lbl_count.setStyleSheet("color: #8B9399; font-size: 11px;")
        src_lay.addWidget(self.lbl_count)
        lay.addWidget(grp_src)

        # --- Group 2: Organização, Nomes & Layers ---
        grp_org = QtWidgets.QGroupBox("Organização, Nomes & Layers")
        org_lay = QtWidgets.QGridLayout(grp_org)
        org_lay.setSpacing(6)

        self.chk_group_dwg = QtWidgets.QCheckBox("Agrupar cada DWG")
        self.chk_group_dwg.setChecked(True)
        self.chk_center_pivot = QtWidgets.QCheckBox("Centralizar pivô")
        self.chk_center_pivot.setChecked(True)
        org_lay.addWidget(self.chk_group_dwg, 0, 0)
        org_lay.addWidget(self.chk_center_pivot, 0, 1)

        pfx_row = QtWidgets.QHBoxLayout()
        pfx_row.addWidget(QtWidgets.QLabel("Prefixo:"))
        self.edt_prefix = QtWidgets.QLineEdit("DWG_")
        self.edt_prefix.setMaximumWidth(90)
        pfx_row.addWidget(self.edt_prefix)
        org_lay.addLayout(pfx_row, 1, 0)

        self.chk_include_filename = QtWidgets.QCheckBox("Incluir nome do DWG")
        self.chk_include_filename.setChecked(True)
        org_lay.addWidget(self.chk_include_filename, 1, 1)

        self.chk_prefix_group = QtWidgets.QCheckBox("Prefixo no Grupo")
        self.chk_prefix_group.setChecked(True)
        self.chk_prefix_objs = QtWidgets.QCheckBox("Prefixo nos Objetos")
        self.chk_prefix_objs.setChecked(True)
        org_lay.addWidget(self.chk_prefix_group, 2, 0)
        org_lay.addWidget(self.chk_prefix_objs, 2, 1)

        self.ddl_layer_mode = QtWidgets.QComboBox()
        self.ddl_layer_mode.addItems([
            "Layer individual por DWG (ex: DWG_Nome)",
            "Layer única para todos",
            "Manter layers nativas do CAD",
        ])
        self.ddl_layer_mode.currentIndexChanged.connect(self._on_layer_mode_changed)
        org_lay.addWidget(QtWidgets.QLabel("Organização de Layers:"), 3, 0)
        org_lay.addWidget(self.ddl_layer_mode, 3, 1)

        self.lbl_single_layer = QtWidgets.QLabel("Nome Layer única:")
        self.edt_layer_name = QtWidgets.QLineEdit("DWG_Imports")
        self.lbl_single_layer.setVisible(False)
        self.edt_layer_name.setVisible(False)
        org_lay.addWidget(self.lbl_single_layer, 4, 0)
        org_lay.addWidget(self.edt_layer_name, 4, 1)
        lay.addWidget(grp_org)

        # --- Group 3: Geometria, Posição & Materiais ---
        grp_geo = QtWidgets.QGroupBox("Geometria, Posição & Materiais")
        geo_lay = QtWidgets.QGridLayout(grp_geo)
        geo_lay.setSpacing(6)

        self.chk_align_floor = QtWidgets.QCheckBox("Alinhar ao piso (Z=0)")
        self.chk_align_floor.setChecked(True)
        self.chk_flatten_2d = QtWidgets.QCheckBox("Achatar 2D (Flatten Z=0)")
        self.chk_flatten_2d.setChecked(True)
        geo_lay.addWidget(self.chk_align_floor, 0, 0)
        geo_lay.addWidget(self.chk_flatten_2d, 0, 1)

        self.chk_distribute = QtWidgets.QCheckBox("Distribuir lado a lado")
        self.chk_distribute.setChecked(True)
        sp_row = QtWidgets.QHBoxLayout()
        sp_row.addWidget(QtWidgets.QLabel("Espaçamento:"))
        self.spn_spacing = QtWidgets.QDoubleSpinBox()
        self.spn_spacing.setRange(0.0, 100000.0)
        self.spn_spacing.setValue(500.0)
        sp_row.addWidget(self.spn_spacing)
        geo_lay.addWidget(self.chk_distribute, 1, 0)
        geo_lay.addLayout(sp_row, 1, 1)

        self.chk_remove_mat = QtWidgets.QCheckBox("Remover materiais (Cores CAD)")
        self.chk_remove_mat.setChecked(True)
        self.chk_clean_cad_layers = QtWidgets.QCheckBox("Limpar layers vazias CAD")
        self.chk_clean_cad_layers.setChecked(True)
        geo_lay.addWidget(self.chk_remove_mat, 2, 0)
        geo_lay.addWidget(self.chk_clean_cad_layers, 2, 1)

        self.chk_convert_poly = QtWidgets.QCheckBox("Converter para Poly")
        self.chk_corona_legacy = QtWidgets.QCheckBox("Converter para Corona")
        self.chk_corona_legacy.setEnabled(self.has_corona)
        geo_lay.addWidget(self.chk_convert_poly, 3, 0)
        geo_lay.addWidget(self.chk_corona_legacy, 3, 1)
        lay.addWidget(grp_geo)

        # --- Group 4: Importação ---
        grp_run = QtWidgets.QGroupBox("Importação")
        run_lay = QtWidgets.QVBoxLayout(grp_run)
        run_lay.setSpacing(8)

        self.btn_run = QtWidgets.QPushButton("IMPORTAR DWG EM LOTE")
        self.btn_run.setObjectName("PrimaryBtn")
        self.btn_run.setFixedHeight(38)
        self.btn_run.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_run.clicked.connect(self.on_run_import)
        run_lay.addWidget(self.btn_run)

        self.progress = QtWidgets.QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.progress.setTextVisible(False)
        run_lay.addWidget(self.progress)

        self.lbl_status = QtWidgets.QLabel("Pronto para iniciar.")
        self.lbl_status.setAlignment(QtCore.Qt.AlignCenter)
        self.lbl_status.setStyleSheet("color: #8B9399; font-size: 11px;")
        run_lay.addWidget(self.lbl_status)
        lay.addWidget(grp_run)

    def _on_layer_mode_changed(self, idx):
        vis = (idx == 1)
        self.lbl_single_layer.setVisible(vis)
        self.edt_layer_name.setVisible(vis)

    def apply_theme(self, theme_name, accent_color=None):
        if theme_name not in ("dark", "light"):
            theme_name = "dark"
        self.current_theme = theme_name
        if accent_color:
            self.current_accent = accent_color
        is_dark = (theme_name == "dark")
        ft2.save_global_prefs({"theme": theme_name, "theme_accent": self.current_accent})
        self.setStyleSheet(ft2.get_flow_v2_stylesheet(is_dark=is_dark, accent_color=self.current_accent))
        all_w = dict(self.hdr_widgets)
        all_w.update(getattr(self, "footer_widgets", {}))
        ft2.update_header_footer_icons(all_w, is_dark=is_dark, accent_color=self.current_accent)
        if hasattr(self, "footer_widgets") and self.footer_widgets.get("set_status"):
            self.footer_widgets["set_status"]("Pronto")

    def open_color_customizer(self):
        dlg = ft2.AccentCustomizerDialog(
            current_accent=self.current_accent,
            is_dark=(self.current_theme == "dark"),
            on_select=lambda hx: self.apply_theme(self.current_theme, hx),
            parent=self,
        )
        dlg.exec_() if hasattr(dlg, "exec_") else dlg.exec()

    def _refresh_list(self):
        self.list_files.clear()
        for p in self.dwg_files:
            self.list_files.addItem(os.path.basename(p))
        self.lbl_count.setText(f"Total de arquivos: {len(self.dwg_files)}")
        self.progress.setValue(0)
        self.lbl_status.setText(f"{len(self.dwg_files)} arquivo(s) DWG pronto(s) para importar.")

    def on_select_folder(self):
        folder = QtWidgets.QFileDialog.getExistingDirectory(self, "Selecione a pasta com arquivos DWG", self.last_folder)
        if folder:
            self.last_folder = folder
            self.edt_folder.setText(folder)
            self.dwg_files = _scan_files_recursive(folder, ".dwg", self.chk_subfolders.isChecked())
            self._refresh_list()

    def on_select_files(self):
        files, _ = QtWidgets.QFileDialog.getOpenFileNames(self, "Selecione os arquivos DWG", self.last_folder, "AutoCAD DWG (*.dwg)")
        if files:
            self.last_folder = os.path.dirname(files[0])
            self.edt_folder.setText("(Múltiplos arquivos selecionados)")
            self.dwg_files = list(files)
            self._refresh_list()

    def on_clear_list(self):
        self.dwg_files = []
        self.edt_folder.setText("")
        self.list_files.clear()
        self.lbl_count.setText("Total de arquivos: 0")
        self.progress.setValue(0)
        self.lbl_status.setText("Fila limpa.")

    def on_run_import(self):
        if not self.dwg_files:
            QtWidgets.QMessageBox.warning(self, "Batch DWG Importer", "Nenhum arquivo DWG na lista! Selecione uma pasta ou arquivos primeiro.")
            return
        if not IN_MAX or not rt:
            QtWidgets.QMessageBox.information(self, "Batch DWG Importer", "Execute dentro do 3ds Max.")
            return

        self.lbl_status.setText("Importando arquivos DWG...")
        self.progress.setValue(10)
        QtWidgets.QApplication.processEvents()

        arr = rt.Array()
        for f in self.dwg_files:
            rt.append(arr, f)

        rt.FlowBatchDWG_RunBatch(
            arr,
            doGroup=self.chk_group_dwg.isChecked(),
            doCenterPivot=self.chk_center_pivot.isChecked(),
            customPrefix=self.edt_prefix.text(),
            doIncludeFile=self.chk_include_filename.isChecked(),
            doPrefixGroup=self.chk_prefix_group.isChecked(),
            doPrefixObjs=self.chk_prefix_objs.isChecked(),
            layerMode=int(self.ddl_layer_mode.currentIndex() + 1),
            singleLayerName=self.edt_layer_name.text(),
            doCleanCadLayers=self.chk_clean_cad_layers.isChecked(),
            doAlignFloor=self.chk_align_floor.isChecked(),
            doFlatten2D=self.chk_flatten_2d.isChecked(),
            doDistribute=self.chk_distribute.isChecked(),
            spacingVal=float(self.spn_spacing.value()),
            doRemoveMat=self.chk_remove_mat.isChecked(),
            doCoronaLegacy=self.chk_corona_legacy.isChecked(),
            doConvertPoly=self.chk_convert_poly.isChecked(),
            showPopup=True,
        )
        self.progress.setValue(100)
        self.lbl_status.setText(f"Concluído! {len(self.dwg_files)} arquivo(s) DWG processado(s).")
        if self.footer_widgets.get("set_status"):
            self.footer_widgets["set_status"]("Importação DWG concluída")


_fbx_win = None
_dwg_win = None


def show_batch_fbx_ui():
    global _fbx_win
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication(sys.argv)
    for w in app.topLevelWidgets():
        if w.objectName() == "BatchFBXImporterWindow":
            try:
                w.close()
                w.deleteLater()
            except Exception:
                pass
    _fbx_win = BatchFBXImporterWindow(parent=get_max_main_window())
    _fbx_win.show()
    _fbx_win.raise_()
    _fbx_win.activateWindow()
    return _fbx_win


def show_batch_dwg_ui():
    global _dwg_win
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication(sys.argv)
    for w in app.topLevelWidgets():
        if w.objectName() == "BatchDWGImporterWindow":
            try:
                w.close()
                w.deleteLater()
            except Exception:
                pass
    _dwg_win = BatchDWGImporterWindow(parent=get_max_main_window())
    _dwg_win.show()
    _dwg_win.raise_()
    _dwg_win.activateWindow()
    return _dwg_win
