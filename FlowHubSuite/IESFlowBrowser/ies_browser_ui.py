# -*- coding: utf-8 -*-

"""
================================================================================
Script:       ies_browser_ui.py
Version:      1.0.0
Last Updated: 2026-11-14
Description:  Interface gráfica do IES Flow Browser
================================================================================
"""
__version__ = "1.0.0"
SCRIPT_VERSION = "1.0.0"

import os
import sys
import glob
import webbrowser

try:
    from PySide2 import QtWidgets, QtCore, QtGui
except ImportError:
    from PySide6 import QtWidgets, QtCore, QtGui

import ies_core
import max_bridge

try:
    from . import flow_theme_v2 as ft2
except Exception:
    import flow_theme_v2 as ft2


DEFAULT_LIBRARY_PATHS = [
    r"N:\0_TEXTURAS\IES",
    r"C:\Program Files\Corona\ies"
]

GUIDE_JPG_PATH = r"N:\0_TEXTURAS\IES\iesguide.jpg"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CACHE_DIR = os.path.join(BASE_DIR, ".cache_previews")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")

LOCALIZATION = {
    # Window and Header
    "win_title": {
        "en": "IES Flow Browser v1.0 - Photometric Lights Studio",
        "pt": "IES Flow Browser v1.0 - Estúdio de Luzes Fotométricas",
        "es": "IES Flow Browser v1.0 - Estudio de Luces Fotométricas"
    },
    "app_title": {
        "en": "IES FLOW BROWSER",
        "pt": "IES FLOW BROWSER",
        "es": "IES FLOW BROWSER"
    },
    "app_ver": {
        "en": "v1.0",
        "pt": "v1.0",
        "es": "v1.0"
    },
    "header_whatsapp": {
        "en": "💬 WhatsApp Support",
        "pt": "💬 Suporte WhatsApp",
        "es": "💬 Soporte WhatsApp"
    },
    "header_whatsapp_tip": {
        "en": "Click to open WhatsApp conversation: +55 (47) 9.9775-5904",
        "pt": "Clique para abrir conversa no WhatsApp: +55 (47) 9.9775-5904",
        "es": "Haga clic para abrir chat en WhatsApp: +55 (47) 9.9775-5904"
    },
    "combo_all": {
        "en": "All Libraries (N:\\ + Corona)",
        "pt": "Todas as Coleções (N:\\ + Corona)",
        "es": "Todas las Colecciones (N:\\ + Corona)"
    },
    "search_placeholder": {
        "en": "🔍 Filter by name (e.g. 1, 10, bold, spot, narrow)...",
        "pt": "🔍 Filtrar por nome (ex: 1, 10, bold, spot, narrow)...",
        "es": "🔍 Filtrar por nombre (ej: 1, 10, bold, spot, narrow)..."
    },
    "rb_render": {
        "en": "🖼 3D Render (Wall Wash)",
        "pt": "🖼 Render 3D (Wall Wash)",
        "es": "🖼 Render 3D (Wall Wash)"
    },
    "rb_curve": {
        "en": "📐 Photometric Curve",
        "pt": "📐 Curva Fotométrica",
        "es": "📐 Curva Fotométrica"
    },
    "btn_refresh": {
        "en": "🔄 Refresh",
        "pt": "🔄 Atualizar",
        "es": "🔄 Actualizar"
    },
    "btn_add_folder": {
        "en": "📁 + Folder...",
        "pt": "📁 + Pasta...",
        "es": "📁 + Carpeta..."
    },
    "chk_auto_apply": {
        "en": "Instant Apply on Click",
        "pt": "Aplicação Instantânea ao Clicar",
        "es": "Aplicación Instantánea al Clic"
    },
    "btn_apply": {
        "en": "⚡ Apply to Selected Light",
        "pt": "⚡ Aplicar na Luz Selecionada",
        "es": "⚡ Aplicar a la Luz Seleccionada"
    },
    "status_ready": {
        "en": "Ready. {count} IES profile(s) loaded.",
        "pt": "Pronto. {count} perfil(is) IES carregados.",
        "es": "Listo. {count} perfil(es) IES cargados."
    },
    "status_displaying": {
        "en": "Displaying {shown} of {total} IES profiles.",
        "pt": "Exibindo {shown} de {total} perfis IES.",
        "es": "Mostrando {shown} de {total} perfiles IES."
    },
    "status_applied": {
        "en": "✔ Applied '{name}' to {count} selected light(s)!",
        "pt": "✔ Aplicado '{name}' em {count} luz(es) selecionada(s)!",
        "es": "✔ ¡Aplicado '{name}' a {count} luz(ces) seleccionada(s)!"
    },
    "status_none_selected": {
        "en": "⚠ No IES profile selected in browser.",
        "pt": "⚠ Nenhum perfil IES selecionado no navegador.",
        "es": "⚠ Ningún perfil IES seleccionado en el navegador."
    },
    "folder_dialog_title": {
        "en": "Select Folder with IES Files",
        "pt": "Selecionar Pasta com Arquivos IES",
        "es": "Seleccionar Carpeta con Archivos IES"
    }
}


def tr(key, lang="en"):
    entry = LOCALIZATION.get(key, {})
    return entry.get(lang, entry.get("en", key))


class IESCardWidget(QtWidgets.QFrame):
    clicked = QtCore.Signal(str)
    double_clicked = QtCore.Signal(str)

    def __init__(self, ies_info, view_mode="render", parent=None):
        super(IESCardWidget, self).__init__(parent)
        self.ies_info = ies_info
        self.filepath = ies_info["filepath"]
        self.filename = ies_info["filename"]
        self.view_mode = view_mode
        self.is_selected = False

        self.setFixedSize(148, 226)
        self.setCursor(QtCore.Qt.PointingHandCursor)
        self.init_ui()

    def init_ui(self):
        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(4)

        self.lbl_thumb = QtWidgets.QLabel()
        self.lbl_thumb.setFixedSize(136, 170)
        self.lbl_thumb.setAlignment(QtCore.Qt.AlignCenter)
        self.lbl_thumb.setStyleSheet("background-color: #121316; border-radius: 4px; border: 1px solid #282a2e;")

        self.update_thumbnail()
        layout.addWidget(self.lbl_thumb)

        self.lbl_title = QtWidgets.QLabel(self.filename)
        self.lbl_title.setStyleSheet("font-weight: bold; font-size: 11px; color: #E0E0E0;")
        self.lbl_title.setAlignment(QtCore.Qt.AlignCenter)
        self.lbl_title.setToolTip(self.filepath)
        layout.addWidget(self.lbl_title)

        manuf = self.ies_info.get("category", "")
        self.lbl_sub = QtWidgets.QLabel(manuf)
        self.lbl_sub.setStyleSheet("font-size: 9px; color: #8E9297;")
        self.lbl_sub.setAlignment(QtCore.Qt.AlignCenter)
        layout.addWidget(self.lbl_sub)

        self.update_style()

    def set_view_mode(self, mode):
        if self.view_mode != mode:
            self.view_mode = mode
            self.update_thumbnail()

    def update_thumbnail(self):
        if self.view_mode == "render":
            thumb_path = self.ies_info.get("render_thumb_path")
        else:
            thumb_path = self.ies_info.get("curve_thumb_path")

        if thumb_path and os.path.exists(thumb_path):
            pix = QtGui.QPixmap(thumb_path)
            self.lbl_thumb.setPixmap(pix.scaled(136, 170, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation))
        else:
            self.lbl_thumb.setText("No preview")

    def update_style(self):
        if self.is_selected:
            self.setStyleSheet("""
                IESCardWidget {
                    background-color: #2D3748;
                    border: 2px solid #3AAFA9;
                    border-radius: 6px;
                }
            """)
            self.lbl_title.setStyleSheet("font-weight: bold; font-size: 11px; color: #64FFDA;")
        else:
            self.setStyleSheet("""
                IESCardWidget {
                    background-color: #202226;
                    border: 1px solid #32353B;
                    border-radius: 6px;
                }
                IESCardWidget:hover {
                    background-color: #282B30;
                    border: 1px solid #5C616C;
                }
            """)
            self.lbl_title.setStyleSheet("font-weight: bold; font-size: 11px; color: #E0E0E0;")

    def set_selected(self, val):
        self.is_selected = val
        self.update_style()

    def mousePressEvent(self, event):
        if event.button() == QtCore.Qt.LeftButton:
            self.clicked.emit(self.filepath)
        super(IESCardWidget, self).mousePressEvent(event)

    def mouseDoubleClickEvent(self, event):
        if event.button() == QtCore.Qt.LeftButton:
            self.double_clicked.emit(self.filepath)
        super(IESCardWidget, self).mouseDoubleClickEvent(event)


class IESFlowBrowserUI(QtWidgets.QDialog):
    """Main window for browsing and applying IES profiles."""

    def __init__(self, parent=None):
        super(IESFlowBrowserUI, self).__init__(parent)
        self.setObjectName("IESFlowBrowserWindow")
        prefs = ft2.load_global_prefs()
        self.current_theme = prefs.get("theme", "dark")
        self.current_accent = prefs.get("theme_accent", "#3FB8AF")
        self.current_lang = prefs.get("language", "en")

        self.resize(980, 760)
        self.setMinimumSize(720, 560)
        self.setWindowFlags(QtCore.Qt.Window | QtCore.Qt.FramelessWindowHint)

        # Set window icon
        logo_icon_path = os.path.join(ASSETS_DIR, "ies_flow_logo.png")
        if os.path.exists(logo_icon_path):
            self.setWindowIcon(QtGui.QIcon(logo_icon_path))

        self.all_ies_items = []
        self.cards = {}
        self.current_selected_path = None
        self.auto_apply = True
        self.view_mode = "render"
        self._status_bar = QtWidgets.QStatusBar(self)

        self.init_ui()
        self.footer_widgets = ft2.setup_flow_footer(
            self, tool_name="IES Flow Browser", version="1.0", status_text="Ready"
        )
        self.apply_theme(self.current_theme, self.current_accent)
        self.apply_language(self.current_lang)
        self.load_libraries()

    def statusBar(self):
        return self._status_bar

    def init_ui(self):
        main_layout = QtWidgets.QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # =========================================================================
        # 1. SCENE FLOW v2.0 HEADER (52px FRAMELESS)
        # =========================================================================
        logo_path = os.path.join(ASSETS_DIR, "ies_flow_logo.png")
        self.hdr_widgets = ft2.build_flow_header(
            self,
            title="IES Flow Browser",
            version="1.0",
            logo_path=logo_path,
            has_lang=True,
            has_maximize=True,
            on_theme=self.apply_theme,
            on_accent=self.open_color_customizer,
            on_lang=self.on_language_changed,
        )
        self.header_frame = self.hdr_widgets["header"]
        self.lbl_logo = self.hdr_widgets["logo_lbl"]
        self.lbl_title = self.hdr_widgets["title_lbl"]
        self.lbl_ver = self.hdr_widgets["ver_lbl"]
        self.lang_combo = self.hdr_widgets["lang_combo"]
        idx = self.lang_combo.findData(self.current_lang)
        if idx >= 0:
            self.lang_combo.blockSignals(True)
            self.lang_combo.setCurrentIndex(idx)
            self.lang_combo.blockSignals(False)

        main_layout.addWidget(self.header_frame)

        # =========================================================================
        # 2. CONTROLS BAR (Library Combo, Search, View Mode, Refresh, Add Folder)
        # =========================================================================
        body_container = QtWidgets.QWidget()
        body_layout = QtWidgets.QVBoxLayout(body_container)
        body_layout.setContentsMargins(12, 10, 12, 10)
        body_layout.setSpacing(10)

        top_box = QtWidgets.QHBoxLayout()
        top_box.setSpacing(8)

        self.combo_folders = QtWidgets.QComboBox()
        self.combo_folders.addItem(tr("combo_all", self.current_lang))
        self.combo_folders.addItem("N:\\0_TEXTURAS\\IES")
        self.combo_folders.addItem("Corona Built-in (C:\\Program Files\\Corona\\ies)")
        self.combo_folders.currentIndexChanged.connect(self.filter_items)
        top_box.addWidget(self.combo_folders, 2)

        self.txt_search = QtWidgets.QLineEdit()
        self.txt_search.setPlaceholderText(tr("search_placeholder", self.current_lang))
        self.txt_search.textChanged.connect(self.filter_items)
        top_box.addWidget(self.txt_search, 3)

        view_mode_box = QtWidgets.QHBoxLayout()
        view_mode_box.setSpacing(10)
        self.rb_render_view = QtWidgets.QRadioButton(tr("rb_render", self.current_lang))
        self.rb_curve_view = QtWidgets.QRadioButton(tr("rb_curve", self.current_lang))
        self.rb_render_view.setChecked(True)
        self.rb_render_view.toggled.connect(self.on_view_mode_toggle)

        view_mode_box.addWidget(self.rb_render_view)
        view_mode_box.addWidget(self.rb_curve_view)
        top_box.addLayout(view_mode_box)

        self.btn_refresh = QtWidgets.QPushButton(tr("btn_refresh", self.current_lang))
        self.btn_refresh.clicked.connect(self.load_libraries)
        top_box.addWidget(self.btn_refresh)

        self.btn_add_folder = QtWidgets.QPushButton(tr("btn_add_folder", self.current_lang))
        self.btn_add_folder.clicked.connect(self.add_custom_folder)
        top_box.addWidget(self.btn_add_folder)

        body_layout.addLayout(top_box)

        # =========================================================================
        # 3. MIDDLE GRID SCROLL AREA
        # =========================================================================
        self.scroll_area = QtWidgets.QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)

        self.grid_widget = QtWidgets.QWidget()
        self.grid_widget.setObjectName("IESGridContainer")
        self.grid_layout = QtWidgets.QGridLayout(self.grid_widget)
        self.grid_layout.setContentsMargins(10, 10, 10, 10)
        self.grid_layout.setSpacing(10)
        self.grid_layout.setAlignment(QtCore.Qt.AlignTop | QtCore.Qt.AlignLeft)

        self.scroll_area.setWidget(self.grid_widget)
        body_layout.addWidget(self.scroll_area, 1)

        # =========================================================================
        # 4. ACTION BAR (Instant Apply, Status Label, Apply Button)
        # =========================================================================
        bottom_box = QtWidgets.QHBoxLayout()
        bottom_box.setSpacing(12)

        self.chk_auto_apply = QtWidgets.QCheckBox(tr("chk_auto_apply", self.current_lang))
        self.chk_auto_apply.setChecked(True)
        self.chk_auto_apply.stateChanged.connect(self.on_auto_apply_changed)
        bottom_box.addWidget(self.chk_auto_apply)

        self.lbl_status = QtWidgets.QLabel("")
        self.lbl_status.setStyleSheet("color: #9DA3AF; font-size: 11px;")
        bottom_box.addWidget(self.lbl_status, 1)

        self.btn_apply = QtWidgets.QPushButton(tr("btn_apply", self.current_lang))
        self.btn_apply.setObjectName("PrimaryBtn")
        self.btn_apply.setFixedHeight(34)
        self.btn_apply.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_apply.clicked.connect(self.apply_current_selection)
        bottom_box.addWidget(self.btn_apply)

        body_layout.addLayout(bottom_box)
        main_layout.addWidget(body_container, 1)

        # =========================================================================
        # 5. SCENE FLOW v2.0 FOOTER
        # =========================================================================
        main_layout.addWidget(self._status_bar)

    def apply_theme(self, theme_name, accent_color=None):
        if theme_name not in ("dark", "light"):
            theme_name = "dark"
        self.current_theme = theme_name
        if accent_color:
            self.current_accent = accent_color
        is_dark = (theme_name == "dark")
        ft2.save_global_prefs({"theme": theme_name, "theme_accent": self.current_accent})
        bg_grid = "#0F1113" if is_dark else "#F4F6F8"
        extra_qss = f"""
            #IESGridContainer {{
                background-color: {bg_grid};
            }}
        """
        self.setStyleSheet(ft2.get_flow_v2_stylesheet(is_dark=is_dark, accent_color=self.current_accent, extra_qss=extra_qss))
        all_widgets = dict(self.hdr_widgets)
        all_widgets.update(getattr(self, "footer_widgets", {}))
        ft2.update_header_footer_icons(all_widgets, is_dark=is_dark, accent_color=self.current_accent)
        if hasattr(self, "footer_widgets") and self.footer_widgets.get("set_status"):
            self.footer_widgets["set_status"](f"{len(self.all_ies_items)} IES")

    def open_color_customizer(self):
        dlg = ft2.AccentCustomizerDialog(
            current_accent=self.current_accent,
            is_dark=(self.current_theme == "dark"),
            on_select=lambda hx: self.apply_theme(self.current_theme, hx),
            parent=self,
        )
        dlg.exec_() if hasattr(dlg, "exec_") else dlg.exec()

    def open_whatsapp(self):
        try:
            webbrowser.open("https://wa.me/5547997755904")
        except Exception as e:
            print(f"[IESFlowBrowser] Erro WhatsApp: {e}")

    def on_language_changed(self, idx):
        lang = self.lang_combo.itemData(idx)
        if lang:
            self.apply_language(lang)

    def apply_language(self, lang_code):
        self.current_lang = lang_code
        self.setWindowTitle(tr("win_title", lang_code))
        self.lbl_title.setText(tr("app_title", lang_code))
        self.lbl_ver.setText(tr("app_ver", lang_code))
        self.combo_folders.setItemText(0, tr("combo_all", lang_code))
        self.txt_search.setPlaceholderText(tr("search_placeholder", lang_code))
        self.rb_render_view.setText(tr("rb_render", lang_code))
        self.rb_curve_view.setText(tr("rb_curve", lang_code))
        self.btn_refresh.setText(tr("btn_refresh", lang_code))
        self.btn_add_folder.setText(tr("btn_add_folder", lang_code))
        self.chk_auto_apply.setText(tr("chk_auto_apply", lang_code))
        self.btn_apply.setText(tr("btn_apply", lang_code))
        if hasattr(self, "lbl_phone") and self.lbl_phone:
            self.lbl_phone.setToolTip(tr("header_whatsapp_tip", lang_code))

        if self.cards:
            self.lbl_status.setText(tr("status_displaying", lang_code).format(
                shown=len(self.cards), total=len(self.all_ies_items)
            ))

    def on_auto_apply_changed(self, state):
        self.auto_apply = (state == QtCore.Qt.Checked)

    def on_view_mode_toggle(self):
        new_mode = "render" if self.rb_render_view.isChecked() else "curve"
        if new_mode != self.view_mode:
            self.view_mode = new_mode
            for card in self.cards.values():
                card.set_view_mode(new_mode)

    def load_libraries(self):
        QtWidgets.QApplication.processEvents()

        os.makedirs(CACHE_DIR, exist_ok=True)
        self.all_ies_items = []

        folders_to_scan = list(DEFAULT_LIBRARY_PATHS)
        found_files = []
        for folder in folders_to_scan:
            if not os.path.exists(folder):
                continue
            for root, _, files in os.walk(folder):
                for f in files:
                    if f.lower().endswith('.ies'):
                        found_files.append((os.path.join(root, f), folder))

        guide_path = GUIDE_JPG_PATH if os.path.exists(GUIDE_JPG_PATH) else None

        for filepath, parent_folder in found_files:
            fname = os.path.basename(filepath)
            safe_base = "".join(c if c.isalnum() else "_" for c in filepath)

            render_thumb = os.path.join(CACHE_DIR, f"{safe_base}_render.png")
            curve_thumb = os.path.join(CACHE_DIR, f"{safe_base}_curve.png")

            if not os.path.exists(render_thumb):
                ies_core.generate_ies_render_preview(filepath, render_thumb, guide_jpg_path=guide_path)

            if not os.path.exists(curve_thumb):
                ies_core.generate_ies_curve_preview(filepath, curve_thumb)

            category = "Corona Built-in" if "Corona" in parent_folder else "Texturas N:"

            self.all_ies_items.append({
                "filepath": filepath,
                "filename": fname,
                "category": category,
                "parent_folder": parent_folder,
                "render_thumb_path": render_thumb,
                "curve_thumb_path": curve_thumb
            })

        self.filter_items()

    def add_custom_folder(self):
        folder = QtWidgets.QFileDialog.getExistingDirectory(self, tr("folder_dialog_title", self.current_lang))
        if folder and folder not in DEFAULT_LIBRARY_PATHS:
            DEFAULT_LIBRARY_PATHS.append(folder)
            self.combo_folders.addItem(folder)
            self.load_libraries()

    def filter_items(self):
        search_query = self.txt_search.text().strip().lower()
        selected_folder_idx = self.combo_folders.currentIndex()

        while self.grid_layout.count():
            item = self.grid_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.setParent(None)

        self.cards.clear()

        filtered = []
        for item in self.all_ies_items:
            if selected_folder_idx == 1 and not ("0_TEXTURAS" in item["filepath"]):
                continue
            if selected_folder_idx == 2 and not ("Corona" in item["filepath"]):
                continue

            if search_query:
                match = (search_query in item["filename"].lower() or 
                         search_query in item["category"].lower())
                if not match:
                    continue

            filtered.append(item)

        def sort_key(x):
            name = os.path.splitext(x["filename"])[0].strip()
            import re
            m = re.search(r'(\d+)', name)
            if m:
                return (0, int(m.group(1)), name.lower())
            return (1, 0, name.lower())

        filtered.sort(key=sort_key)

        columns = max(1, (self.width() - 40) // 160)
        for i, item in enumerate(filtered):
            card = IESCardWidget(item, view_mode=self.view_mode)
            card.clicked.connect(self.on_card_clicked)
            card.double_clicked.connect(self.on_card_double_clicked)

            row = i // columns
            col = i % columns
            self.grid_layout.addWidget(card, row, col)
            self.cards[item["filepath"]] = card

            if item["filepath"] == self.current_selected_path:
                card.set_selected(True)

        self.lbl_status.setText(tr("status_displaying", self.current_lang).format(
            shown=len(filtered), total=len(self.all_ies_items)
        ))

    def resizeEvent(self, event):
        super(IESFlowBrowserUI, self).resizeEvent(event)
        if self.cards:
            self.filter_items()

    def on_card_clicked(self, filepath):
        if self.current_selected_path in self.cards:
            self.cards[self.current_selected_path].set_selected(False)

        self.current_selected_path = filepath
        if filepath in self.cards:
            self.cards[filepath].set_selected(True)

        if self.auto_apply:
            self.apply_current_selection()

    def on_card_double_clicked(self, filepath):
        self.current_selected_path = filepath
        self.apply_current_selection()

    def apply_current_selection(self):
        if not self.current_selected_path:
            self.lbl_status.setText(tr("status_none_selected", self.current_lang))
            return

        res = max_bridge.apply_ies_to_selection(self.current_selected_path)
        fname = os.path.basename(self.current_selected_path)

        if res["success"]:
            msg = tr("status_applied", self.current_lang).format(name=fname, count=res["count"])
            self.lbl_status.setText(msg)
            self.lbl_status.setStyleSheet("color: #4CAF50; font-weight: bold; font-size: 11px;")
        else:
            self.lbl_status.setText(f"⚠ {res['message']}")
            self.lbl_status.setStyleSheet("color: #FFB74D; font-weight: bold; font-size: 11px;")


_ies_browser_window = None

def show_ies_browser(parent=None):
    global _ies_browser_window
    if parent is None:
        try:
            import qtmax
            parent = qtmax.GetQMaxMainWindow()
        except Exception:
            try:
                app = QtWidgets.QApplication.instance()
                if app:
                    for widget in app.topLevelWidgets():
                        if "3ds Max" in widget.windowTitle() or widget.inherits("QMainWindow"):
                            parent = widget
                            break
            except Exception:
                parent = None

    app = QtWidgets.QApplication.instance()
    if not app:
        app = QtWidgets.QApplication(sys.argv)

    for widget in app.topLevelWidgets():
        if widget.objectName() in ("IESFlowBrowserWindow", "IESQuickBrowserWindow") or "IES Flow Browser" in widget.windowTitle():
            try:
                widget.close()
                widget.deleteLater()
            except Exception:
                pass

    _ies_browser_window = IESFlowBrowserUI(parent=parent)
    _ies_browser_window.show()
    _ies_browser_window.raise_()
    _ies_browser_window.activateWindow()
    return _ies_browser_window

