# -*- coding: utf-8 -*-
"""
Merge Flow v1.0 - Modern Scene Flow Styled UI
Features:
- Header with MERGE FLOW logo, version v1.0, Language Selector (EN, ES, PT - default EN) and Theme switcher (Dark / Light)
- File browsing, search filter and case-sensitive toggle
- Splitter: Layers quadro (Left) | Objects Quadro (Center) | Sort & List Types (Right)
- Full multi-selection (ExtendedSelection with Shift/Ctrl + Spacebar toggle)
- Bottom option matrix (Influences, Subtrees, Materials auto-rename, Layers matching)
- Modern Scene Flow styled Action Bar & Status Bar
- Footer with credits: Nick Rauen (2026) • nicolaurauen@gmail.com • WhatsApp +55 (47) 9.9775-5904 with direct click link
"""

import os
import sys
import json
import webbrowser

try:
    from PySide2 import QtWidgets, QtCore, QtGui
except ImportError:
    from PySide6 import QtWidgets, QtCore, QtGui

import smart_merge_core
from smart_merge_loc import tr

try:
    from . import flow_theme_v2 as ft2
except Exception:
    import flow_theme_v2 as ft2

CONFIG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "merge_flow_config.json")


def load_config():
    default_cfg = {"language": "en", "theme": "dark"}
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                cfg = json.load(f)
                default_cfg.update(cfg)
        except Exception:
            pass
    return default_cfg


def save_config(cfg):
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2)
    except Exception:
        pass


class NativeSmartMergeUI(QtWidgets.QMainWindow):
    def __init__(self, target_file=None, parent=None):
        super(NativeSmartMergeUI, self).__init__(parent)
        self.setObjectName("MergeFlowMainWindow")
        self.setWindowFlags(QtCore.Qt.Window | QtCore.Qt.FramelessWindowHint)
        self.setAttribute(QtCore.Qt.WA_DeleteOnClose, False)

        self.cfg = load_config()
        gprefs = ft2.load_global_prefs()
        self.current_lang = gprefs.get("language") or self.cfg.get("language", "en")
        self.current_theme = gprefs.get("theme") or self.cfg.get("theme", "dark")
        self.current_accent = gprefs.get("theme_accent", "#3FB8AF")
        self.target_file = target_file or ""

        self.resize(840, 640)
        self.setMinimumSize(720, 520)

        # Assets folder & window icon
        self.assets_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
        icon_path = os.path.join(self.assets_dir, "Merge_Flow.png")
        if not os.path.exists(icon_path):
            icon_path = os.path.join(self.assets_dir, "Smart_Merge.png")
        if os.path.exists(icon_path):
            self.setWindowIcon(QtGui.QIcon(icon_path))

        self.scanned_data = {"layers": {}, "all_objects": []}
        self.updating_checks = False

        self.init_ui()
        self.apply_theme(self.current_theme)
        self.apply_language(self.current_lang)

        if self.target_file and os.path.exists(self.target_file):
            QtCore.QTimer.singleShot(50, lambda: self.load_and_scan_file(self.target_file))

    def _tr(self, key, **kwargs):
        return tr(key, lang=self.current_lang, **kwargs)

    def init_ui(self):
        # Central Widget
        central_widget = QtWidgets.QWidget(self)
        central_widget.setObjectName("CentralWidget")
        self.setCentralWidget(central_widget)
        root_layout = QtWidgets.QVBoxLayout(central_widget)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # =============================================================
        # 1. TOP HEADER FRAME (Scene Flow v2.0 52px Frameless Header)
        # =============================================================
        logo_path = os.path.join(self.assets_dir, "Merge_Flow.png")
        if not os.path.exists(logo_path):
            logo_path = os.path.join(self.assets_dir, "Merge_Flow_64i.png")
        self.hdr_widgets = ft2.build_flow_header(
            self,
            title="Merge Flow",
            version="1.0",
            logo_path=logo_path,
            has_lang=True,
            has_maximize=True,
            on_theme=self.apply_theme,
            on_accent=self.open_color_customizer,
            on_lang=self.on_language_changed,
        )
        self.header_logo_lbl = self.hdr_widgets["logo_lbl"]
        self.lbl_app_name = self.hdr_widgets["title_lbl"]
        self.lbl_ver = self.hdr_widgets["ver_lbl"]
        self.lang_combo = self.hdr_widgets["lang_combo"]
        self.btn_dark_theme = self.hdr_widgets["btn_dark"]
        self.btn_light_theme = self.hdr_widgets["btn_light"]
        curr_idx = self.lang_combo.findData(self.current_lang)
        if curr_idx >= 0:
            self.lang_combo.blockSignals(True)
            self.lang_combo.setCurrentIndex(curr_idx)
            self.lang_combo.blockSignals(False)
        root_layout.addWidget(self.hdr_widgets["header"])

        content_widget = QtWidgets.QWidget()
        content_widget.setObjectName("ContentContainer")
        main_layout = QtWidgets.QVBoxLayout(content_widget)
        main_layout.setContentsMargins(14, 10, 14, 8)
        main_layout.setSpacing(8)
        root_layout.addWidget(content_widget, 1)

        # =============================================================
        # 2. SOURCE FILE BAR & SEARCH
        # =============================================================
        file_box = QtWidgets.QFrame()
        file_box.setObjectName("FileBoxFrame")
        lay_file_box = QtWidgets.QVBoxLayout(file_box)
        lay_file_box.setContentsMargins(8, 6, 8, 6)
        lay_file_box.setSpacing(6)

        # Row A: File Path
        row_file = QtWidgets.QHBoxLayout()
        row_file.setSpacing(6)
        self.lbl_src = QtWidgets.QLabel(self._tr("source_file_lbl"))
        self.lbl_src.setObjectName("SubHeaderLabel")
        self.edit_filepath = QtWidgets.QLineEdit()
        self.edit_filepath.setPlaceholderText("Select a 3ds Max file to merge...")
        if self.target_file:
            self.edit_filepath.setText(self.target_file)

        self.btn_browse = QtWidgets.QPushButton(self._tr("browse_btn"))
        self.btn_browse.setObjectName("PrimaryBtn")
        self.btn_browse.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_browse.clicked.connect(self.browse_file)

        row_file.addWidget(self.lbl_src)
        row_file.addWidget(self.edit_filepath, 1)
        row_file.addWidget(self.btn_browse)
        lay_file_box.addLayout(row_file)

        # Row B: Filter / Search
        row_search = QtWidgets.QHBoxLayout()
        row_search.setSpacing(8)
        self.edit_search = QtWidgets.QLineEdit()
        self.edit_search.setPlaceholderText(self._tr("search_placeholder"))
        self.edit_search.textChanged.connect(self.apply_search_filter)

        self.chk_case_sensitive = QtWidgets.QCheckBox(self._tr("case_sensitive_chk"))
        self.chk_case_sensitive.toggled.connect(self.apply_search_filter)

        row_search.addWidget(self.edit_search, 1)
        row_search.addWidget(self.chk_case_sensitive)
        lay_file_box.addLayout(row_search)

        main_layout.addWidget(file_box)

        # =============================================================
        # 3. MAIN SPLITTER: [LAYERS] | [OBJECTS] | [TYPES & SORT]
        # =============================================================
        content_layout = QtWidgets.QHBoxLayout()
        content_layout.setSpacing(8)

        splitter = QtWidgets.QSplitter(QtCore.Qt.Horizontal)

        # --- A. LAYERS QUADRO (Left) ---
        box_layers = QtWidgets.QFrame()
        box_layers.setObjectName("CardFrame")
        lay_layers = QtWidgets.QVBoxLayout(box_layers)
        lay_layers.setContentsMargins(8, 8, 8, 8)
        lay_layers.setSpacing(6)

        self.lbl_layers_title = QtWidgets.QLabel(self._tr("layers_title", count=0))
        self.lbl_layers_title.setObjectName("CardTitle")

        self.tree_layers = QtWidgets.QTreeWidget()
        self.tree_layers.setHeaderLabels([self._tr("col_layer_name"), self._tr("col_layer_count")])
        self.tree_layers.header().resizeSection(0, 140)
        self.tree_layers.setAlternatingRowColors(True)
        self.tree_layers.setSelectionMode(QtWidgets.QAbstractItemView.ExtendedSelection)
        self.tree_layers.itemChanged.connect(self.on_layer_item_changed)
        self.tree_layers.itemSelectionChanged.connect(self.on_layer_selected_filter)

        # Layer quick buttons
        layer_btns = QtWidgets.QHBoxLayout()
        layer_btns.setSpacing(4)
        self.btn_l_all = QtWidgets.QPushButton(self._tr("btn_all"))
        self.btn_l_all.clicked.connect(lambda: self.set_all_layers_checked(True))
        self.btn_l_none = QtWidgets.QPushButton(self._tr("btn_none"))
        self.btn_l_none.clicked.connect(lambda: self.set_all_layers_checked(False))
        self.btn_l_inv = QtWidgets.QPushButton(self._tr("btn_invert"))
        self.btn_l_inv.clicked.connect(self.invert_layers_checked)

        for b in [self.btn_l_all, self.btn_l_none, self.btn_l_inv]:
            b.setCursor(QtCore.Qt.PointingHandCursor)
            layer_btns.addWidget(b)

        lay_layers.addWidget(self.lbl_layers_title)
        lay_layers.addWidget(self.tree_layers, 1)
        lay_layers.addLayout(layer_btns)
        splitter.addWidget(box_layers)

        # --- B. OBJECTS LIST QUADRO (Center) ---
        box_objs = QtWidgets.QFrame()
        box_objs.setObjectName("CardFrame")
        lay_objs = QtWidgets.QVBoxLayout(box_objs)
        lay_objs.setContentsMargins(8, 8, 8, 8)
        lay_objs.setSpacing(6)

        self.lbl_objs_title = QtWidgets.QLabel(self._tr("objects_title", count=0))
        self.lbl_objs_title.setObjectName("CardTitleTeal")

        self.tree_objects = QtWidgets.QTreeWidget()
        self.tree_objects.setHeaderLabels([self._tr("col_obj_name"), self._tr("col_obj_layer"), self._tr("col_obj_class")])
        self.tree_objects.setAlternatingRowColors(True)
        self.tree_objects.setSelectionMode(QtWidgets.QAbstractItemView.ExtendedSelection)
        self.tree_objects.header().resizeSection(0, 200)
        self.tree_objects.header().resizeSection(1, 100)
        self.tree_objects.header().resizeSection(2, 100)
        self.tree_objects.itemChanged.connect(self.on_object_item_changed)
        self.tree_objects.installEventFilter(self)

        lay_objs.addWidget(self.lbl_objs_title)
        lay_objs.addWidget(self.tree_objects, 1)
        splitter.addWidget(box_objs)

        splitter.setStretchFactor(0, 4)
        splitter.setStretchFactor(1, 7)
        content_layout.addWidget(splitter, 1)

        # --- C. RIGHT CONTROLS: SORT & LIST TYPES ---
        right_panel = QtWidgets.QFrame()
        right_panel.setObjectName("CardFrame")
        right_panel.setFixedWidth(160)
        lay_right = QtWidgets.QVBoxLayout(right_panel)
        lay_right.setContentsMargins(8, 8, 8, 8)
        lay_right.setSpacing(8)

        # Sort Group
        self.grp_sort = QtWidgets.QGroupBox(self._tr("grp_sort"))
        sort_lay = QtWidgets.QVBoxLayout(self.grp_sort)
        sort_lay.setContentsMargins(6, 6, 6, 6)
        sort_lay.setSpacing(4)

        self.rb_sort_alpha = QtWidgets.QRadioButton(self._tr("rb_sort_alpha"))
        self.rb_sort_alpha.setChecked(True)
        self.rb_sort_alpha.toggled.connect(self.apply_sorting)
        self.rb_sort_type = QtWidgets.QRadioButton(self._tr("rb_sort_type"))
        self.rb_sort_type.toggled.connect(self.apply_sorting)

        sort_lay.addWidget(self.rb_sort_alpha)
        sort_lay.addWidget(self.rb_sort_type)
        lay_right.addWidget(self.grp_sort)

        # List Types Group
        self.grp_types = QtWidgets.QGroupBox(self._tr("grp_list_types"))
        types_lay = QtWidgets.QVBoxLayout(self.grp_types)
        types_lay.setContentsMargins(6, 6, 6, 6)
        types_lay.setSpacing(4)

        self.chk_type_geom = QtWidgets.QCheckBox(self._tr("chk_geom"))
        self.chk_type_geom.setChecked(True)
        self.chk_type_shapes = QtWidgets.QCheckBox(self._tr("chk_shapes"))
        self.chk_type_shapes.setChecked(True)
        self.chk_type_lights = QtWidgets.QCheckBox(self._tr("chk_lights"))
        self.chk_type_lights.setChecked(True)
        self.chk_type_cams = QtWidgets.QCheckBox(self._tr("chk_cams"))
        self.chk_type_cams.setChecked(True)
        self.chk_type_helpers = QtWidgets.QCheckBox(self._tr("chk_helpers"))
        self.chk_type_helpers.setChecked(True)
        self.chk_type_groups = QtWidgets.QCheckBox(self._tr("chk_groups"))
        self.chk_type_groups.setChecked(True)

        for chk in [self.chk_type_geom, self.chk_type_shapes, self.chk_type_lights, self.chk_type_cams, self.chk_type_helpers, self.chk_type_groups]:
            chk.toggled.connect(self.apply_type_filter)
            types_lay.addWidget(chk)

        # Quick buttons for types
        types_btns = QtWidgets.QHBoxLayout()
        types_btns.setSpacing(2)
        self.btn_t_all = QtWidgets.QPushButton(self._tr("btn_all"))
        self.btn_t_all.clicked.connect(lambda: self.set_all_types(True))
        self.btn_t_none = QtWidgets.QPushButton(self._tr("btn_none"))
        self.btn_t_none.clicked.connect(lambda: self.set_all_types(False))
        self.btn_t_inv = QtWidgets.QPushButton(self._tr("btn_invert"))
        self.btn_t_inv.clicked.connect(self.invert_types)

        for b in [self.btn_t_all, self.btn_t_none, self.btn_t_inv]:
            b.setCursor(QtCore.Qt.PointingHandCursor)
            types_btns.addWidget(b)
        types_lay.addLayout(types_btns)

        lay_right.addWidget(self.grp_types)
        lay_right.addStretch(1)

        content_layout.addWidget(right_panel)
        main_layout.addLayout(content_layout, 1)

        # =============================================================
        # 4. BOTTOM SELECTION & MERGE OPTIONS
        # =============================================================
        bot_box = QtWidgets.QFrame()
        bot_box.setObjectName("CardFrame")
        bot_layout = QtWidgets.QVBoxLayout(bot_box)
        bot_layout.setContentsMargins(8, 8, 8, 8)
        bot_layout.setSpacing(6)

        # Selection Buttons Row (All, None, Invert, Influences)
        sel_row = QtWidgets.QHBoxLayout()
        sel_row.setSpacing(6)
        self.btn_all_objs = QtWidgets.QPushButton(self._tr("btn_all"))
        self.btn_all_objs.clicked.connect(lambda: self.set_all_objects_checked(True))
        self.btn_none_objs = QtWidgets.QPushButton(self._tr("btn_none"))
        self.btn_none_objs.clicked.connect(lambda: self.set_all_objects_checked(False))
        self.btn_inv_objs = QtWidgets.QPushButton(self._tr("btn_invert"))
        self.btn_inv_objs.clicked.connect(self.invert_objects_checked)
        self.btn_infl_objs = QtWidgets.QPushButton(self._tr("btn_influences"))
        self.btn_infl_objs.clicked.connect(self.select_influences_action)

        for b in [self.btn_all_objs, self.btn_none_objs, self.btn_inv_objs, self.btn_infl_objs]:
            b.setCursor(QtCore.Qt.PointingHandCursor)
            sel_row.addWidget(b)
        sel_row.addStretch(1)
        bot_layout.addLayout(sel_row)

        # Checkbox Options Matrix
        opts_grid = QtWidgets.QGridLayout()
        opts_grid.setContentsMargins(0, 0, 0, 0)
        opts_grid.setSpacing(6)

        self.chk_display_subtree = QtWidgets.QCheckBox(self._tr("chk_display_subtree"))
        self.chk_display_subtree.setChecked(True)
        self.chk_display_influences = QtWidgets.QCheckBox(self._tr("chk_display_influences"))
        self.chk_display_influences.setChecked(True)

        self.chk_select_subtree = QtWidgets.QCheckBox(self._tr("chk_select_subtree"))
        self.chk_select_subtree.setChecked(True)
        self.chk_select_influences = QtWidgets.QCheckBox(self._tr("chk_select_influences"))
        self.chk_select_influences.setChecked(False)
        self.chk_select_influences.toggled.connect(self.on_influences_toggled)

        self.chk_match_layers = QtWidgets.QCheckBox(self._tr("chk_match_layers"))
        self.chk_match_layers.setChecked(True)

        self.chk_auto_rename_mtl = QtWidgets.QCheckBox(self._tr("chk_auto_rename_mtl"))
        self.chk_auto_rename_mtl.setChecked(True)

        self.chk_auto_rename_dups = QtWidgets.QCheckBox(self._tr("chk_auto_rename_dups"))
        self.chk_auto_rename_dups.setChecked(True)

        self.chk_select_in_vp = QtWidgets.QCheckBox(self._tr("chk_select_in_vp"))
        self.chk_select_in_vp.setChecked(True)

        opts_grid.addWidget(self.chk_display_subtree, 0, 0)
        opts_grid.addWidget(self.chk_display_influences, 0, 1)
        opts_grid.addWidget(self.chk_select_subtree, 1, 0)
        opts_grid.addWidget(self.chk_select_influences, 1, 1)
        opts_grid.addWidget(self.chk_match_layers, 2, 0)
        opts_grid.addWidget(self.chk_auto_rename_mtl, 2, 1)
        opts_grid.addWidget(self.chk_auto_rename_dups, 3, 0)
        opts_grid.addWidget(self.chk_select_in_vp, 3, 1)

        bot_layout.addLayout(opts_grid)
        main_layout.addWidget(bot_box)

        # =============================================================
        # 5. ACTION BAR (Summary + OK / Cancel)
        # =============================================================
        action_row = QtWidgets.QHBoxLayout()
        action_row.setSpacing(10)
        self.lbl_summary = QtWidgets.QLabel(self._tr("status_ready"))
        self.lbl_summary.setObjectName("SummaryLabel")

        self.btn_ok = QtWidgets.QPushButton(self._tr("btn_ok"))
        self.btn_ok.setObjectName("PrimaryBtn")
        self.btn_ok.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_ok.setFixedWidth(90)
        self.btn_ok.clicked.connect(self.execute_merge)

        self.btn_cancel = QtWidgets.QPushButton(self._tr("btn_cancel"))
        self.btn_cancel.setObjectName("CancelBtn")
        self.btn_cancel.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_cancel.setFixedWidth(80)
        self.btn_cancel.clicked.connect(self.close)

        action_row.addWidget(self.lbl_summary, 1)
        action_row.addWidget(self.btn_ok)
        action_row.addWidget(self.btn_cancel)
        main_layout.addLayout(action_row)

        # =============================================================
        # 6. FOOTER: CREDITS & WHATSAPP (Identical Scene Flow Footer)
        # =============================================================
        self.setup_footer_info()

    def setup_footer_info(self):
        """Sets up Scene Flow v2.0 footer with status dot and social icon buttons."""
        self.footer_widgets = ft2.setup_flow_footer(
            self, tool_name="Merge Flow", version="1.0", status_text=self._tr("status_ready")
        )
        self.lbl_footer_author = self.footer_widgets.get("lbl_left")
        self.lbl_footer_email = self.footer_widgets.get("btn_email")
        self.lbl_footer_phone = self.footer_widgets.get("btn_wa")

    def eventFilter(self, source, event):
        if source == self.tree_objects and event.type() == QtCore.QEvent.KeyPress:
            if event.key() == QtCore.Qt.Key_Space:
                selected = self.tree_objects.selectedItems()
                if selected:
                    first_state = selected[0].checkState(0)
                    new_state = QtCore.Qt.Unchecked if first_state == QtCore.Qt.Checked else QtCore.Qt.Checked
                    self.updating_checks = True
                    for it in selected:
                        it.setCheckState(0, new_state)
                    self.updating_checks = False
                    self.update_selection_summary()
                    return True
        return super().eventFilter(source, event)

    # -------------------------------------------------------------
    # THEME & LANGUAGE MANAGEMENT
    # -------------------------------------------------------------
    def apply_theme(self, theme_name, accent_color=None):
        if theme_name not in ("dark", "light"):
            theme_name = "dark"
        self.current_theme = theme_name
        if accent_color:
            self.current_accent = accent_color
        self.cfg["theme"] = theme_name
        save_config(self.cfg)
        ft2.save_global_prefs({"theme": theme_name, "theme_accent": self.current_accent})

        is_dark = (theme_name == "dark")
        bg_card = "#16191D" if is_dark else "#FFFFFF"
        brd_card = "rgba(255,255,255,0.06)" if is_dark else "rgba(0,0,0,0.08)"
        txt_muted = "#8B9399" if is_dark else "#6B7280"
        extra_qss = f"""
            #FileBoxFrame, #CardFrame, #OptionsFrame {{
                background-color: {bg_card};
                border: 1px solid {brd_card};
                border-radius: 10px;
            }}
            #CardTitle, #SubHeaderLabel {{
                color: {txt_muted};
                font-size: 10.5px;
                font-weight: 700;
                text-transform: uppercase;
                letter-spacing: 0.6px;
            }}
        """
        self.setStyleSheet(ft2.get_flow_v2_stylesheet(is_dark=is_dark, accent_color=self.current_accent, extra_qss=extra_qss))
        all_widgets = dict(self.hdr_widgets)
        all_widgets.update(getattr(self, "footer_widgets", {}))
        ft2.update_header_footer_icons(all_widgets, is_dark=is_dark, accent_color=self.current_accent)
        if hasattr(self, "footer_widgets") and self.footer_widgets.get("set_status"):
            self.footer_widgets["set_status"](self._tr("status_ready"))

    def open_color_customizer(self):
        dlg = ft2.AccentCustomizerDialog(
            current_accent=self.current_accent,
            is_dark=(self.current_theme == "dark"),
            on_select=lambda hx: self.apply_theme(self.current_theme, hx),
            parent=self,
        )
        dlg.exec_() if hasattr(dlg, "exec_") else dlg.exec()

    def on_language_changed(self, idx):
        lang = self.lang_combo.itemData(idx)
        if lang:
            self.apply_language(lang)

    def apply_language(self, lang_code):
        if lang_code not in ("en", "es", "pt"):
            lang_code = "en"
        self.current_lang = lang_code
        self.cfg["language"] = lang_code
        save_config(self.cfg)

        self.lang_combo.blockSignals(True)
        idx = self.lang_combo.findData(lang_code)
        if idx >= 0:
            self.lang_combo.setCurrentIndex(idx)
        self.lang_combo.blockSignals(False)

        self.retranslate_ui()

    def retranslate_ui(self):
        # Window & header
        fname = os.path.basename(self.target_file) if self.target_file else ""
        self.setWindowTitle(f"{self._tr('window_title')} - {fname}" if fname else self._tr('window_title'))
        self.lbl_ver.setText(self._tr("app_ver"))
        self.lang_combo.setToolTip(self._tr("lang_tip"))
        self.btn_dark_theme.setToolTip(self._tr("theme_dark_tip"))
        self.btn_light_theme.setToolTip(self._tr("theme_light_tip"))

        # File & search
        self.lbl_src.setText(self._tr("source_file_lbl"))
        self.btn_browse.setText(self._tr("browse_btn"))
        self.edit_search.setPlaceholderText(self._tr("search_placeholder"))
        self.chk_case_sensitive.setText(self._tr("case_sensitive_chk"))

        # Layers Quadro
        layers_count = len(self.scanned_data.get("layers", {}))
        self.lbl_layers_title.setText(self._tr("layers_title", count=layers_count))
        self.tree_layers.setHeaderLabels([self._tr("col_layer_name"), self._tr("col_layer_count")])
        self.btn_l_all.setText(self._tr("btn_all"))
        self.btn_l_none.setText(self._tr("btn_none"))
        self.btn_l_inv.setText(self._tr("btn_invert"))

        # Objects Quadro
        objs_count = self.scanned_data.get("total_count", 0)
        self.lbl_objs_title.setText(self._tr("objects_title", count=objs_count))
        self.tree_objects.setHeaderLabels([self._tr("col_obj_name"), self._tr("col_obj_layer"), self._tr("col_obj_class")])

        # Right Panel
        self.grp_sort.setTitle(self._tr("grp_sort"))
        self.rb_sort_alpha.setText(self._tr("rb_sort_alpha"))
        self.rb_sort_type.setText(self._tr("rb_sort_type"))
        self.grp_types.setTitle(self._tr("grp_list_types"))
        self.chk_type_geom.setText(self._tr("chk_geom"))
        self.chk_type_shapes.setText(self._tr("chk_shapes"))
        self.chk_type_lights.setText(self._tr("chk_lights"))
        self.chk_type_cams.setText(self._tr("chk_cams"))
        self.chk_type_helpers.setText(self._tr("chk_helpers"))
        self.chk_type_groups.setText(self._tr("chk_groups"))
        self.btn_t_all.setText(self._tr("btn_all"))
        self.btn_t_none.setText(self._tr("btn_none"))
        self.btn_t_inv.setText(self._tr("btn_invert"))

        # Bottom Options
        self.btn_all_objs.setText(self._tr("btn_all"))
        self.btn_none_objs.setText(self._tr("btn_none"))
        self.btn_inv_objs.setText(self._tr("btn_invert"))
        self.btn_infl_objs.setText(self._tr("btn_influences"))

        self.chk_display_subtree.setText(self._tr("chk_display_subtree"))
        self.chk_display_influences.setText(self._tr("chk_display_influences"))
        self.chk_select_subtree.setText(self._tr("chk_select_subtree"))
        self.chk_select_influences.setText(self._tr("chk_select_influences"))
        self.chk_match_layers.setText(self._tr("chk_match_layers"))
        self.chk_auto_rename_mtl.setText(self._tr("chk_auto_rename_mtl"))
        self.chk_auto_rename_dups.setText(self._tr("chk_auto_rename_dups"))
        self.chk_select_in_vp.setText(self._tr("chk_select_in_vp"))

        self.btn_ok.setText(self._tr("btn_ok"))
        self.btn_cancel.setText(self._tr("btn_cancel"))

        # Footer
        if hasattr(self, "footer_widgets") and self.footer_widgets.get("set_status"):
            self.footer_widgets["set_status"](self._tr("status_ready"))

        self.update_selection_summary()

    # -------------------------------------------------------------
    # DATA & FILE HANDLING
    # -------------------------------------------------------------
    def browse_file(self):
        start_dir = os.path.dirname(self.target_file) if self.target_file else ""
        path, _ = QtWidgets.QFileDialog.getOpenFileName(
            self, "Select 3ds Max Scene File to Merge", start_dir, "3ds Max Files (*.max)"
        )
        if path:
            self.load_and_scan_file(path)

    def load_and_scan_file(self, filepath):
        if not os.path.exists(filepath):
            QtWidgets.QMessageBox.warning(self, self._tr("msg_file_not_found_title"), self._tr("msg_file_not_found_text"))
            return

        self.target_file = filepath
        self.edit_filepath.setText(filepath)
        self.setWindowTitle(f"{self._tr('window_title')} - {os.path.basename(filepath)}")

        self.lbl_summary.setText(self._tr("status_scanning", filename=os.path.basename(filepath)))
        QtWidgets.QApplication.setOverrideCursor(QtCore.Qt.WaitCursor)
        QtWidgets.QApplication.processEvents()

        try:
            data = smart_merge_core.scan_file_structure_deep(filepath)
            self.scanned_data = data
            self.populate_data(data)
            count = data.get("total_count", 0)
            layers_count = len(data.get("layers", {}))
            self.lbl_summary.setText(self._tr("status_loaded", count=count, layers=layers_count))
            self.statusBar().showMessage(self._tr("status_loaded", count=count, layers=layers_count), 4000)
        except Exception as e:
            self.lbl_summary.setText(f"Error scanning file: {e}")
        finally:
            QtWidgets.QApplication.restoreOverrideCursor()

    def populate_data(self, data):
        self.updating_checks = True
        self.tree_layers.clear()
        self.tree_objects.clear()

        layers = data.get("layers", {})
        total_objs = data.get("total_count", 0)

        self.lbl_layers_title.setText(self._tr("layers_title", count=len(layers)))
        self.lbl_objs_title.setText(self._tr("objects_title", count=total_objs))

        # 1. Populate Layers (Default unchecked)
        for l_name, obj_list in sorted(layers.items(), key=lambda x: x[0].lower()):
            item = QtWidgets.QTreeWidgetItem(self.tree_layers)
            item.setText(0, l_name)
            item.setText(1, str(len(obj_list)))
            item.setCheckState(0, QtCore.Qt.Unchecked)
            item.setData(0, QtCore.Qt.UserRole, l_name)

        # 2. Populate Objects (Default unchecked)
        all_objs = data.get("all_objects", [])
        for obj in all_objs:
            item = QtWidgets.QTreeWidgetItem(self.tree_objects)
            item.setText(0, obj.get("name", ""))
            item.setText(1, obj.get("layer", "0"))

            cls_name = obj.get("class", "")
            if obj.get("is_group_head"):
                cls_name = f"[Group] {cls_name}"
            item.setText(2, cls_name)

            item.setCheckState(0, QtCore.Qt.Unchecked)
            item.setData(0, QtCore.Qt.UserRole, obj)

        self.updating_checks = False
        self.update_selection_summary()

    def on_layer_item_changed(self, item, column):
        if self.updating_checks or column != 0:
            return

        self.updating_checks = True
        layer_name = item.data(0, QtCore.Qt.UserRole)
        is_checked = (item.checkState(0) == QtCore.Qt.Checked)

        root = self.tree_objects.invisibleRootItem()
        for i in range(root.childCount()):
            obj_item = root.child(i)
            if obj_item.text(1) == layer_name:
                obj_item.setCheckState(0, QtCore.Qt.Checked if is_checked else QtCore.Qt.Unchecked)

        self.updating_checks = False
        self.update_selection_summary()

    def on_layer_selected_filter(self):
        self.apply_all_filters()

    def on_object_item_changed(self, item, column):
        if self.updating_checks or column != 0:
            return

        # Synchronize checkState across multi-selected items if user checked one
        selected_items = self.tree_objects.selectedItems()
        if len(selected_items) > 1 and item in selected_items:
            self.updating_checks = True
            target_state = item.checkState(0)
            for sel_item in selected_items:
                sel_item.setCheckState(0, target_state)
            self.updating_checks = False

        self.update_selection_summary()

    def set_all_layers_checked(self, checked):
        self.updating_checks = True
        state = QtCore.Qt.Checked if checked else QtCore.Qt.Unchecked
        root = self.tree_layers.invisibleRootItem()
        for i in range(root.childCount()):
            root.child(i).setCheckState(0, state)

        root_objs = self.tree_objects.invisibleRootItem()
        for i in range(root_objs.childCount()):
            root_objs.child(i).setCheckState(0, state)

        self.updating_checks = False
        self.update_selection_summary()

    def invert_layers_checked(self):
        self.updating_checks = True
        root = self.tree_layers.invisibleRootItem()
        for i in range(root.childCount()):
            item = root.child(i)
            new_st = QtCore.Qt.Unchecked if item.checkState(0) == QtCore.Qt.Checked else QtCore.Qt.Checked
            item.setCheckState(0, new_st)

        for i in range(root.childCount()):
            l_item = root.child(i)
            l_name = l_item.data(0, QtCore.Qt.UserRole)
            is_ch = (l_item.checkState(0) == QtCore.Qt.Checked)
            root_o = self.tree_objects.invisibleRootItem()
            for j in range(root_o.childCount()):
                obj_item = root_o.child(j)
                if obj_item.text(1) == l_name:
                    obj_item.setCheckState(0, QtCore.Qt.Checked if is_ch else QtCore.Qt.Unchecked)

        self.updating_checks = False
        self.update_selection_summary()

    def set_all_objects_checked(self, checked):
        self.updating_checks = True
        state = QtCore.Qt.Checked if checked else QtCore.Qt.Unchecked
        root = self.tree_objects.invisibleRootItem()
        for i in range(root.childCount()):
            root.child(i).setCheckState(0, state)
        self.updating_checks = False
        self.update_selection_summary()

    def invert_objects_checked(self):
        self.updating_checks = True
        root = self.tree_objects.invisibleRootItem()
        for i in range(root.childCount()):
            item = root.child(i)
            new_st = QtCore.Qt.Unchecked if item.checkState(0) == QtCore.Qt.Checked else QtCore.Qt.Checked
            item.setCheckState(0, new_st)
        self.updating_checks = False
        self.update_selection_summary()

    def select_influences_action(self):
        direct = self.get_checked_names()
        expanded = self.get_all_influences(direct)
        expanded_set = set(expanded)

        self.updating_checks = True
        root = self.tree_objects.invisibleRootItem()
        for i in range(root.childCount()):
            item = root.child(i)
            if item.text(0) in expanded_set:
                item.setCheckState(0, QtCore.Qt.Checked)
        self.updating_checks = False
        self.update_selection_summary()

    def on_influences_toggled(self, checked):
        self.update_selection_summary()

    def set_all_types(self, checked):
        for chk in [self.chk_type_geom, self.chk_type_shapes, self.chk_type_lights, self.chk_type_cams, self.chk_type_helpers, self.chk_type_groups]:
            chk.setChecked(checked)

    def invert_types(self):
        for chk in [self.chk_type_geom, self.chk_type_shapes, self.chk_type_lights, self.chk_type_cams, self.chk_type_helpers, self.chk_type_groups]:
            chk.setChecked(not chk.isChecked())

    def apply_type_filter(self):
        self.apply_all_filters()

    def apply_search_filter(self):
        self.apply_all_filters()

    def apply_all_filters(self):
        geom_on = self.chk_type_geom.isChecked()
        shapes_on = self.chk_type_shapes.isChecked()
        lights_on = self.chk_type_lights.isChecked()
        cams_on = self.chk_type_cams.isChecked()
        helpers_on = self.chk_type_helpers.isChecked()
        groups_on = self.chk_type_groups.isChecked()

        query = self.edit_search.text().strip()
        case_sens = self.chk_case_sensitive.isChecked()
        if not case_sens:
            query = query.lower()

        selected_layer_items = self.tree_layers.selectedItems()
        selected_layer_names = {item.data(0, QtCore.Qt.UserRole) for item in selected_layer_items} if selected_layer_items else None

        root = self.tree_objects.invisibleRootItem()
        for i in range(root.childCount()):
            item = root.child(i)
            obj = item.data(0, QtCore.Qt.UserRole) or {}
            super_cls = obj.get("super_class", "")
            is_group = obj.get("is_group_head", False)
            lay_name = item.text(1)

            # 1. Type filter
            type_visible = True
            if is_group:
                type_visible = groups_on
            elif super_cls == "GeometryClass":
                type_visible = geom_on
            elif super_cls == "shape":
                type_visible = shapes_on
            elif super_cls == "light":
                type_visible = lights_on
            elif super_cls == "camera":
                type_visible = cams_on
            elif super_cls == "helper":
                type_visible = helpers_on

            # 2. Layer selection filter
            layer_visible = True
            if selected_layer_names:
                layer_visible = (lay_name in selected_layer_names)

            # 3. Search query filter
            search_visible = True
            if query:
                name = item.text(0)
                cls_t = item.text(2)
                if not case_sens:
                    name = name.lower()
                    lay_str = lay_name.lower()
                    cls_t = cls_t.lower()
                else:
                    lay_str = lay_name
                search_visible = (query in name) or (query in lay_str) or (query in cls_t)

            item.setHidden(not (type_visible and layer_visible and search_visible))

    def apply_sorting(self):
        if self.rb_sort_alpha.isChecked():
            self.tree_objects.sortItems(0, QtCore.Qt.AscendingOrder)
        elif self.rb_sort_type.isChecked():
            self.tree_objects.sortItems(2, QtCore.Qt.AscendingOrder)

    def get_checked_names(self):
        names = []
        root = self.tree_objects.invisibleRootItem()
        for i in range(root.childCount()):
            child = root.child(i)
            if child.checkState(0) == QtCore.Qt.Checked:
                names.append(child.text(0))
        return names

    def get_all_influences(self, seed_names):
        all_objs = self.scanned_data.get("all_objects", [])
        if not all_objs or not seed_names:
            return list(seed_names)

        by_name = {obj["name"]: obj for obj in all_objs}
        children_map = {}
        for obj in all_objs:
            p = obj.get("parent", "")
            if p:
                if p not in children_map:
                    children_map[p] = []
                children_map[p].append(obj["name"])

        resolved = set(seed_names)
        queue = list(seed_names)

        while queue:
            curr = queue.pop(0)
            data = by_name.get(curr)
            if not data:
                continue

            # Parent
            p = data.get("parent", "")
            if p and p in by_name and p not in resolved:
                resolved.add(p)
                queue.append(p)

            # Children
            for child in children_map.get(curr, []):
                if child not in resolved:
                    resolved.add(child)
                    queue.append(child)

        return list(resolved)

    def get_final_selected_names(self):
        direct = self.get_checked_names()
        if not direct:
            return []

        all_objs = self.scanned_data.get("all_objects", [])
        by_name = {obj["name"]: obj for obj in all_objs}
        children_map = {}
        for obj in all_objs:
            p = obj.get("parent", "")
            if p:
                if p not in children_map:
                    children_map[p] = []
                children_map[p].append(obj["name"])

        if self.chk_select_influences.isChecked():
            return self.get_all_influences(direct)

        # Subtree or group heads: always include children / group members
        include_subtree = self.chk_select_subtree.isChecked()
        resolved = set(direct)
        queue = list(direct)

        while queue:
            curr = queue.pop(0)
            data = by_name.get(curr)
            if not data:
                continue

            if include_subtree or data.get("is_group_head"):
                for child in children_map.get(curr, []):
                    if child not in resolved:
                        resolved.add(child)
                        queue.append(child)

        return list(resolved)

    def update_selection_summary(self):
        direct = self.get_checked_names()
        final_names = self.get_final_selected_names()
        count = len(final_names)
        diff = count - len(direct)

        if diff > 0 and self.chk_select_influences.isChecked():
            txt = self._tr("summary_count", count=count, direct=len(direct), diff=diff)
        else:
            txt = self._tr("summary_direct_only", count=count)

        self.lbl_summary.setText(txt)
        if self.statusBar():
            self.statusBar().showMessage(f"● {txt}")

    def execute_merge(self):
        selected_names = self.get_final_selected_names()
        if not selected_names:
            QtWidgets.QMessageBox.warning(self, self._tr("msg_no_sel_title"), self._tr("msg_no_sel_text"))
            return

        if not os.path.exists(self.target_file):
            QtWidgets.QMessageBox.warning(self, self._tr("msg_file_not_found_title"), self._tr("msg_file_not_found_text"))
            return

        options = {
            "select_merged": self.chk_select_in_vp.isChecked(),
            "target_layer": "keep_source" if self.chk_match_layers.isChecked() else "active_scene_layer",
            "duplicate_mode": "rename" if self.chk_auto_rename_dups.isChecked() else "skip",
            "material_mode": "auto_rename" if self.chk_auto_rename_mtl.isChecked() else "use_merged"
        }

        self.lbl_summary.setText(self._tr("status_merging", count=len(selected_names)))
        QtWidgets.QApplication.setOverrideCursor(QtCore.Qt.WaitCursor)
        QtWidgets.QApplication.processEvents()

        try:
            res = smart_merge_core.execute_merge_filtered(self.target_file, selected_names, options)
            if res.get("success"):
                count = res.get("count", len(selected_names))
                msg = self._tr("status_success", count=count)
                self.lbl_summary.setText(msg)
                QtWidgets.QMessageBox.information(self, "Merge Flow", msg)
                self.close()
            else:
                self.lbl_summary.setText("Merge failed.")
                QtWidgets.QMessageBox.critical(self, self._tr("msg_merge_error"), res.get("message", "An error occurred."))
        finally:
            QtWidgets.QApplication.restoreOverrideCursor()

    # -------------------------------------------------------------
    # STYLESHEETS (Scene Flow Clean Charcoal & Teal Design)
    # -------------------------------------------------------------
    def get_dark_stylesheet(self):
        return """
            QMainWindow {
                background-color: #252528;
                color: #e4e4e7;
                font-family: 'Segoe UI', 'Inter', Roboto, Arial, sans-serif;
                font-size: 11.5px;
            }
            QWidget {
                color: #e4e4e7;
                font-family: 'Segoe UI', 'Inter', Roboto, Arial, sans-serif;
            }

            /* HEADER */
            #HeaderFrame {
                background-color: #202023;
                border: 1px solid #333338;
                border-radius: 6px;
            }
            #AppTitleLabel {
                color: #f5f5f7;
                font-size: 13.5px;
                font-weight: 700;
                letter-spacing: 0.5px;
            }
            #AppVerLabel {
                color: #6ca5b0;
                font-size: 11.5px;
                font-weight: 600;
            }
            #ThemeFrame {
                background-color: #28282c;
                border: 1px solid #35353a;
                border-radius: 4px;
            }
            #ThemeBtnDark, #ThemeBtnLight {
                background-color: transparent;
                border: none;
                border-radius: 3px;
                font-size: 11px;
                padding: 1px;
            }
            #ThemeBtnDark:checked, #ThemeBtnLight:checked {
                background-color: #3b5b63;
                border: 1px solid #549aa6;
            }
            #LangSelectorCombo {
                background-color: #28282c;
                border: 1px solid #35353a;
                border-radius: 4px;
                color: #e4e4e7;
                font-size: 11px;
                font-weight: 600;
                padding: 2px 6px;
            }
            #LangSelectorCombo:hover {
                border-color: #549aa6;
            }

            /* CARDS & CONTAINERS */
            #CardFrame, #FileBoxFrame {
                background-color: #2e2e32;
                border: 1px solid #3a3a40;
                border-radius: 6px;
            }
            #CardTitle {
                color: #f0f0f0;
                font-size: 12px;
                font-weight: 700;
            }
            #CardTitleTeal {
                color: #6ca5b0;
                font-size: 12px;
                font-weight: 700;
            }
            #SubHeaderLabel {
                color: #9ca3af;
                font-weight: 600;
            }
            #SummaryLabel {
                color: #6ca5b0;
                font-weight: 700;
                font-size: 12px;
            }

            /* INPUTS & COMBOS */
            QLineEdit {
                background-color: #202023;
                border: 1px solid #3a3a40;
                border-radius: 4px;
                padding: 4px 8px;
                color: #ffffff;
                font-size: 11.5px;
            }
            QLineEdit:focus {
                border: 1px solid #549aa6;
            }

            /* TREES & LISTS */
            QTreeWidget {
                background-color: #222225;
                border: 1px solid #35353b;
                border-radius: 4px;
                color: #e0e0e0;
                alternate-background-color: #26262a;
                font-size: 11.5px;
            }
            QTreeWidget::item {
                padding: 4px 6px;
            }
            QTreeWidget::item:hover {
                background-color: #2c2c31;
            }
            QTreeWidget::item:selected {
                background-color: #273438;
                color: #6ca5b0;
            }
            QHeaderView::section {
                background-color: #28282c;
                border: 1px solid #35353b;
                padding: 4px 6px;
                font-weight: 600;
                color: #9ca3af;
                font-size: 11px;
            }

            /* BUTTONS */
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
                border-color: #549aa6;
                color: #ffffff;
            }
            QPushButton:pressed {
                background-color: #1f1f23;
            }
            #PrimaryBtn {
                background-color: #3b5b63;
                border: 1px solid #549aa6;
                color: #ffffff;
                font-weight: 700;
            }
            #PrimaryBtn:hover {
                background-color: #476d77;
                border-color: #6598a0;
            }
            #CancelBtn {
                background-color: #2c2c31;
                border: 1px solid #3c3c44;
                color: #d1d5db;
            }

            /* CHECKBOXES & RADIOS */
            QCheckBox, QRadioButton {
                color: #d4d4d8;
                spacing: 6px;
                font-size: 11px;
            }
            QCheckBox::indicator, QRadioButton::indicator {
                width: 14px;
                height: 14px;
                border: 1px solid #4a4a54;
                border-radius: 3px;
                background-color: #202023;
            }
            QCheckBox::indicator:hover, QRadioButton::indicator:hover {
                border-color: #549aa6;
            }
            QCheckBox::indicator:checked {
                background-color: #3b5b63;
                border: 1px solid #549aa6;
            }
            QTreeWidget::indicator {
                width: 14px;
                height: 14px;
                border: 1px solid #4a4a54;
                border-radius: 3px;
                background-color: #202023;
            }
            QTreeWidget::indicator:hover {
                border-color: #549aa6;
            }
            QTreeWidget::indicator:checked {
                background-color: #3b5b63;
                border: 1px solid #549aa6;
            }

            QGroupBox {
                border: 1px solid #3a3a40;
                border-radius: 4px;
                margin-top: 10px;
                padding-top: 8px;
                font-weight: 600;
                color: #a1a1aa;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top left;
                padding: 0 4px;
                left: 8px;
                background-color: #2e2e32;
            }
            QSplitter::handle {
                background-color: #35353a;
                width: 4px;
            }

            /* FOOTER */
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
            #FooterEmail:hover {
                color: #6ca5b0;
            }
            #FooterPhone:hover {
                color: #22c55e;
                text-decoration: underline;
            }
        """

    def get_light_stylesheet(self):
        return """
            QMainWindow {
                background-color: #f1f3f5;
                color: #1e293b;
                font-family: 'Segoe UI', 'Inter', Roboto, Arial, sans-serif;
                font-size: 11.5px;
            }
            QWidget {
                color: #1e293b;
                font-family: 'Segoe UI', 'Inter', Roboto, Arial, sans-serif;
            }

            /* HEADER */
            #HeaderFrame {
                background-color: #ffffff;
                border: 1px solid #e2e8f0;
                border-radius: 6px;
            }
            #AppTitleLabel {
                color: #0f172a;
                font-size: 13.5px;
                font-weight: 700;
                letter-spacing: 0.5px;
            }
            #AppVerLabel {
                color: #0e7490;
                font-size: 11.5px;
                font-weight: 600;
            }
            #ThemeFrame {
                background-color: #f1f5f9;
                border: 1px solid #cbd5e1;
                border-radius: 4px;
            }
            #ThemeBtnDark, #ThemeBtnLight {
                background-color: transparent;
                border: none;
                border-radius: 3px;
                font-size: 11px;
                padding: 1px;
            }
            #ThemeBtnDark:checked, #ThemeBtnLight:checked {
                background-color: #e0f2fe;
                border: 1px solid #0284c7;
            }
            #LangSelectorCombo {
                background-color: #f8fafc;
                border: 1px solid #cbd5e1;
                border-radius: 4px;
                color: #1e293b;
                font-size: 11px;
                font-weight: 600;
                padding: 2px 6px;
            }
            #LangSelectorCombo:hover {
                border-color: #0284c7;
            }

            /* CARDS & CONTAINERS */
            #CardFrame, #FileBoxFrame {
                background-color: #ffffff;
                border: 1px solid #e2e8f0;
                border-radius: 6px;
            }
            #CardTitle {
                color: #0f172a;
                font-size: 12px;
                font-weight: 700;
            }
            #CardTitleTeal {
                color: #0e7490;
                font-size: 12px;
                font-weight: 700;
            }
            #SubHeaderLabel {
                color: #475569;
                font-weight: 600;
            }
            #SummaryLabel {
                color: #0e7490;
                font-weight: 700;
                font-size: 12px;
            }

            /* INPUTS & COMBOS */
            QLineEdit {
                background-color: #ffffff;
                border: 1px solid #cbd5e1;
                border-radius: 4px;
                padding: 4px 8px;
                color: #0f172a;
                font-size: 11.5px;
            }
            QLineEdit:focus {
                border: 1px solid #0284c7;
            }

            /* TREES & LISTS */
            QTreeWidget {
                background-color: #f8fafc;
                border: 1px solid #cbd5e1;
                border-radius: 4px;
                color: #1e293b;
                alternate-background-color: #f1f5f9;
                font-size: 11.5px;
            }
            QTreeWidget::item {
                padding: 4px 6px;
            }
            QTreeWidget::item:hover {
                background-color: #e2e8f0;
            }
            QTreeWidget::item:selected {
                background-color: #e0f2fe;
                color: #0369a1;
            }
            QHeaderView::section {
                background-color: #e2e8f0;
                border: 1px solid #cbd5e1;
                padding: 4px 6px;
                font-weight: 600;
                color: #475569;
                font-size: 11px;
            }

            /* BUTTONS */
            QPushButton {
                background-color: #f1f5f9;
                border: 1px solid #cbd5e1;
                border-radius: 4px;
                padding: 4px 10px;
                color: #1e293b;
                font-weight: 500;
                font-size: 11px;
            }
            QPushButton:hover {
                background-color: #e2e8f0;
                border-color: #0284c7;
                color: #0284c7;
            }
            #PrimaryBtn {
                background-color: #0284c7;
                border: 1px solid #0369a1;
                color: #ffffff;
                font-weight: 700;
            }
            #PrimaryBtn:hover {
                background-color: #0369a1;
                border-color: #075985;
                color: #ffffff;
            }

            /* CHECKBOXES & RADIOS */
            QCheckBox, QRadioButton {
                color: #334155;
                spacing: 6px;
                font-size: 11px;
            }
            QCheckBox::indicator, QRadioButton::indicator {
                width: 14px;
                height: 14px;
                border: 1px solid #94a3b8;
                border-radius: 3px;
                background-color: #ffffff;
            }
            QCheckBox::indicator:hover, QRadioButton::indicator:hover {
                border-color: #0284c7;
            }
            QCheckBox::indicator:checked {
                background-color: #0284c7;
                border: 1px solid #0369a1;
            }
            QTreeWidget::indicator {
                width: 14px;
                height: 14px;
                border: 1px solid #94a3b8;
                border-radius: 3px;
                background-color: #ffffff;
            }
            QTreeWidget::indicator:hover {
                border-color: #0284c7;
            }
            QTreeWidget::indicator:checked {
                background-color: #0284c7;
                border: 1px solid #0369a1;
            }

            QGroupBox {
                border: 1px solid #cbd5e1;
                border-radius: 4px;
                margin-top: 10px;
                padding-top: 8px;
                font-weight: 600;
                color: #475569;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top left;
                padding: 0 4px;
                left: 8px;
                background-color: #ffffff;
            }
            QSplitter::handle {
                background-color: #cbd5e1;
                width: 4px;
            }

            /* FOOTER */
            #FooterAuthor {
                color: #334155;
                font-weight: 600;
                font-size: 11px;
            }
            #FooterSep {
                color: #94a3b8;
                font-size: 10px;
            }
            #FooterEmail, #FooterPhone {
                color: #475569;
                font-size: 11px;
            }
            #FooterEmail:hover {
                color: #0284c7;
            }
            #FooterPhone:hover {
                color: #16a34a;
                text-decoration: underline;
            }
        """


def show_smart_merge(target_file=None):
    try:
        import qtmax
        parent = qtmax.GetQMaxMainWindow()
    except Exception:
        parent = None

    app = QtWidgets.QApplication.instance()
    if not app:
        app = QtWidgets.QApplication(sys.argv)

    for widget in app.topLevelWidgets():
        if widget.objectName() in ("MergeFlowMainWindow", "SmartMergeWindow"):
            try:
                widget.close()
            except Exception:
                pass

    win = NativeSmartMergeUI(target_file=target_file, parent=parent)
    win.show()
    win.raise_()
    win.activateWindow()
    return win


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    w = NativeSmartMergeUI()
    w.show()
    sys.exit(app.exec_())
