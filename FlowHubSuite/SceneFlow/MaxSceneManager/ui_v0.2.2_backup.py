# -*- coding: utf-8 -*-
"""
Max Scene Manager - Modern UI (Pulze Style)
Interface modular com Quadrantes/Cards para 3ds Max 2024 e Corona Renderer.
"""

import sys
import os
import collections

try:
    from PySide6 import QtWidgets, QtCore, QtGui
    QT_VERSION = 6
except ImportError:
    from PySide2 import QtWidgets, QtCore, QtGui
    QT_VERSION = 5

from pymxs import runtime as rt

try:
    from .core import SceneManagerData, MaxSceneTools, apply_scene_setup, matrix_to_list, list_to_matrix, sync_tracked_objects
except ImportError:
    from core import SceneManagerData, MaxSceneTools, apply_scene_setup, matrix_to_list, list_to_matrix, sync_tracked_objects


class CollapsibleCard(QtWidgets.QFrame):
    """Card modular estilizado com cabeçalho recolhível, botões copiar/colar e fechar (Estilo Pulze)."""
    closed = QtCore.Signal()
    copy_requested = QtCore.Signal()
    paste_requested = QtCore.Signal()

    def __init__(self, title, icon="📁", parent=None):
        super().__init__(parent)
        self.setObjectName("CardFrame")
        self.title_str = title
        self.is_collapsed = False

        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 10)
        layout.setSpacing(8)

        # Header
        self.header = QtWidgets.QWidget()
        self.header.setObjectName("CardHeader")
        header_layout = QtWidgets.QHBoxLayout(self.header)
        header_layout.setContentsMargins(6, 4, 6, 4)
        header_layout.setSpacing(6)

        self.title_label = QtWidgets.QLabel(f"{icon}  <b>{title.upper()}</b>")
        self.title_label.setObjectName("CardTitle")
        header_layout.addWidget(self.title_label)
        header_layout.addStretch()

        # Botão Copiar Configurações (📋 Copiar)
        self.btn_copy = QtWidgets.QPushButton("📋 Copiar")
        self.btn_copy.setObjectName("CardCopyBtn")
        self.btn_copy.setFixedHeight(22)
        self.btn_copy.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_copy.setToolTip(f"Copiar configurações de {title} da cena atual")
        self.btn_copy.clicked.connect(self.copy_requested.emit)
        header_layout.addWidget(self.btn_copy)

        # Botão Colar Configurações (📥 Colar)
        self.btn_paste = QtWidgets.QPushButton("📥 Colar")
        self.btn_paste.setObjectName("CardPasteBtn")
        self.btn_paste.setFixedHeight(22)
        self.btn_paste.setEnabled(False)
        self.btn_paste.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_paste.setToolTip(f"Colar configurações copiadas de {title} nesta cena")
        self.btn_paste.clicked.connect(self.paste_requested.emit)
        header_layout.addWidget(self.btn_paste)

        # Botão Minimizar / Recolher (— / ▾)
        self.btn_minimize = QtWidgets.QPushButton("—")
        self.btn_minimize.setObjectName("CardMinBtn")
        self.btn_minimize.setFixedSize(24, 22)
        self.btn_minimize.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_minimize.setToolTip("Minimizar / Expandir conteúdo deste quadrante")
        self.btn_minimize.clicked.connect(self.toggle_collapse)
        header_layout.addWidget(self.btn_minimize)

        # Botão Fechar (✕)
        self.btn_close = QtWidgets.QPushButton("✕")
        self.btn_close.setObjectName("CardCloseBtn")
        self.btn_close.setFixedSize(24, 22)
        self.btn_close.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_close.setToolTip("Fechar este quadrante (pode reabrir na barra de módulos superior)")
        self.btn_close.clicked.connect(self.close_card)
        header_layout.addWidget(self.btn_close)

        layout.addWidget(self.header)

        # Content container
        self.content_widget = QtWidgets.QWidget()
        self.content_layout = QtWidgets.QVBoxLayout(self.content_widget)
        self.content_layout.setContentsMargins(4, 4, 4, 4)
        self.content_layout.setSpacing(6)

        layout.addWidget(self.content_widget)

    def notify_copied(self):
        self.btn_copy.setText("✓ Copiado!")
        self.btn_copy.setStyleSheet("background-color: #059669; color: #ffffff; border: 1px solid #10b981; font-weight: bold;")
        self.btn_paste.setEnabled(True)
        QtCore.QTimer.singleShot(1400, self.reset_copy_btn)

    def reset_copy_btn(self):
        self.btn_copy.setText("📋 Copiar")
        self.btn_copy.setStyleSheet("")

    def notify_pasted(self):
        self.btn_paste.setText("✓ Colado!")
        self.btn_paste.setStyleSheet("background-color: #0284c7; color: #ffffff; border: 1px solid #38bdf8; font-weight: bold;")
        QtCore.QTimer.singleShot(1400, self.reset_paste_btn)

    def reset_paste_btn(self):
        self.btn_paste.setText("📥 Colar")
        self.btn_paste.setStyleSheet("")

    def toggle_collapse(self):
        self.is_collapsed = not self.is_collapsed
        self.content_widget.setVisible(not self.is_collapsed)
        self.btn_minimize.setText("▾" if self.is_collapsed else "—")

    def close_card(self):
        self.setVisible(False)
        self.closed.emit()


class BatchRenderDialog(QtWidgets.QDialog):
    """Janela de Render em Lote para as cenas selecionadas."""
    def __init__(self, scenes_to_render, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Batch Render - Scene Manager")
        self.resize(500, 320)
        self.scenes = scenes_to_render
        self.is_rendering = False

        layout = QtWidgets.QVBoxLayout(self)
        layout.setSpacing(10)

        # Info
        lbl = QtWidgets.QLabel(f"<b>Cenas Selecionadas para Render: {len(self.scenes)}</b>")
        layout.addWidget(lbl)

        # Output Folder
        folder_layout = QtWidgets.QHBoxLayout()
        self.path_edit = QtWidgets.QLineEdit()
        self.path_edit.setPlaceholderText("Pasta de saída dos renders...")
        # Pega a pasta atual do render do max se existir
        current_out = str(rt.rendOutputFilename) if rt.rendOutputFilename else ""
        if current_out:
            self.path_edit.setText(os.path.dirname(current_out))
        else:
            self.path_edit.setText(os.path.expanduser("~/Pictures"))

        btn_browse = QtWidgets.QPushButton("Procurar...")
        btn_browse.clicked.connect(self.browse_folder)
        folder_layout.addWidget(self.path_edit)
        folder_layout.addWidget(btn_browse)
        layout.addLayout(folder_layout)

        # Format selector
        fmt_layout = QtWidgets.QHBoxLayout()
        fmt_layout.addWidget(QtWidgets.QLabel("Formato:"))
        self.fmt_combo = QtWidgets.QComboBox()
        self.fmt_combo.addItems([".jpg", ".png", ".exr", ".tif"])
        fmt_layout.addWidget(self.fmt_combo)
        fmt_layout.addStretch()
        layout.addLayout(fmt_layout)

        # Progress
        self.progress_bar = QtWidgets.QProgressBar()
        self.progress_bar.setValue(0)
        layout.addWidget(self.progress_bar)

        self.status_lbl = QtWidgets.QLabel("Pronto para iniciar.")
        layout.addWidget(self.status_lbl)

        # Actions
        btn_layout = QtWidgets.QHBoxLayout()
        self.btn_start = QtWidgets.QPushButton("🚀 INICIAR BATCH RENDER")
        self.btn_start.setObjectName("PrimaryBtn")
        self.btn_start.setFixedHeight(36)
        self.btn_start.clicked.connect(self.start_batch_render)

        self.btn_cancel = QtWidgets.QPushButton("Fechar")
        self.btn_cancel.clicked.connect(self.close)
        btn_layout.addWidget(self.btn_start)
        btn_layout.addWidget(self.btn_cancel)
        layout.addLayout(btn_layout)

    def browse_folder(self):
        folder = QtWidgets.QFileDialog.getExistingDirectory(self, "Selecionar Pasta de Saída", self.path_edit.text())
        if folder:
            self.path_edit.setText(folder)

    def start_batch_render(self):
        out_dir = self.path_edit.text().strip()
        if not out_dir or not os.path.exists(out_dir):
            QtWidgets.QMessageBox.warning(self, "Aviso", "Por favor, selecione uma pasta de saída válida.")
            return

        fmt = self.fmt_combo.currentText()
        self.btn_start.setEnabled(False)
        total = len(self.scenes)
        self.progress_bar.setMaximum(total)

        max_file_name = rt.maxFileName
        if not max_file_name:
            max_file_name = "Scene"
        else:
            max_file_name = os.path.splitext(max_file_name)[0]

        for idx, scene in enumerate(self.scenes):
            sname = scene.get("name", f"Cena_{idx+1}")
            cam_name = scene.get("camera", "NoCam")
            self.status_lbl.setText(f"Renderizando ({idx+1}/{total}): {sname} [{cam_name}]...")
            QtWidgets.QApplication.processEvents()

            # Aplica os parâmetros completos da cena
            apply_scene_setup(scene, data=getattr(self, "data", None))
            QtWidgets.QApplication.processEvents()

            # Configura arquivo de saída
            file_name = f"{max_file_name}_{sname}_{cam_name}{fmt}"
            # limpa caracteres inválidos
            for c in '<>:"/\\|?*':
                file_name = file_name.replace(c, "_")
            out_file = os.path.join(out_dir, file_name)

            rt.rendSaveFile = True
            rt.rendOutputFilename = out_file

            # Executa o render
            try:
                rt.maxQuickRender()
            except Exception as e:
                print(f"[BatchRender] Erro ao renderizar {sname}: {e}")

            self.progress_bar.setValue(idx + 1)
            QtWidgets.QApplication.processEvents()

        self.status_lbl.setText("✅ Batch Render Concluído com Sucesso!")
        self.btn_start.setEnabled(True)
        QtWidgets.QMessageBox.information(self, "Concluído", "Todos os renders foram finalizados!")


class PulzeSceneManagerUI(QtWidgets.QMainWindow):
    """Janela Principal do Scene Manager estilo Pulze."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("PulzeSceneManagerWindow")
        self.setWindowTitle("Scene Manager v2.2 - Corona Edition")
        self.resize(1200, 820)
        self.setMinimumSize(880, 620)

        # Ícone da Janela
        icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "scene_manager_logo.png")
        if os.path.exists(icon_path):
            self.setWindowIcon(QtGui.QIcon(icon_path))

        # Variáveis de Estado
        self.data = SceneManagerData.load()
        self.current_scene = None
        self.is_updating_ui = False
        self.aspect_locked = True
        self.current_aspect_ratio = 16.0 / 9.0
        self.quadrant_clipboard = {}

        self.setup_style()
        self.setup_ui()
        self.populate_scenes()

        # Status Bar
        if self.statusBar():
            self.statusBar().setStyleSheet("""
                QStatusBar {
                    background-color: #141416;
                    border-top: 1px solid #27272a;
                    color: #71717a;
                    font-size: 11px;
                    padding: 2px 8px;
                }
            """)
            self.statusBar().showMessage("Pronto • Selecione uma cena para gerenciar ou copie/cole configurações entre cenas.")

    def setup_style(self):
        """Aplica estilo escuro elegante inspirado no Pulze Scene Manager."""
        self.setStyleSheet("""
            QMainWindow {
                background-color: #18181b;
                color: #e4e4e7;
                font-family: 'Segoe UI', sans-serif;
                font-size: 12px;
            }
            QWidget {
                color: #e4e4e7;
            }
            #CardFrame {
                background-color: #202024;
                border: 1px solid #2d2d34;
                border-radius: 6px;
            }
            #CardHeader {
                background-color: #27272d;
                border-radius: 4px;
            }
            #CardTitle {
                color: #38bdf8;
                font-size: 11px;
                font-weight: bold;
                letter-spacing: 0.5px;
            }
            #CardCopyBtn, #CardPasteBtn {
                background-color: #27272a;
                border: 1px solid #3f3f46;
                border-radius: 3px;
                color: #d4d4d8;
                font-size: 11px;
                font-weight: 500;
                padding: 2px 7px;
                margin: 0px 1px;
            }
            #CardCopyBtn:hover {
                background-color: #3f3f46;
                border-color: #10b981;
                color: #ffffff;
            }
            #CardPasteBtn:hover {
                background-color: #3f3f46;
                border-color: #38bdf8;
                color: #ffffff;
            }
            #CardPasteBtn:disabled {
                background-color: #1c1c20;
                border-color: #27272a;
                color: #52525b;
            }
            #CardMinBtn {
                background-color: transparent;
                border: 1px solid transparent;
                border-radius: 3px;
                color: #a1a1aa;
                font-weight: bold;
                font-size: 14px;
                padding: 0px;
                margin: 0px;
                text-align: center;
            }
            #CardMinBtn:hover {
                background-color: #3f3f46;
                border-color: #52525b;
                color: #ffffff;
            }
            #CardCloseBtn {
                background-color: transparent;
                border: 1px solid transparent;
                border-radius: 3px;
                color: #a1a1aa;
                font-weight: bold;
                font-size: 13px;
                padding: 0px;
                margin: 0px;
                text-align: center;
            }
            #CardCloseBtn:hover {
                background-color: #dc2626;
                border-color: #ef4444;
                color: #ffffff;
            }
            QListWidget, QTableWidget, QTreeWidget {
                background-color: #141416;
                border: 1px solid #27272a;
                border-radius: 4px;
                color: #f4f4f5;
                selection-background-color: #0284c7;
                selection-color: #ffffff;
                outline: none;
            }
            QListWidget::item {
                padding: 6px 8px;
                border-bottom: 1px solid #1e1e24;
            }
            QListWidget::item:selected {
                background-color: #0369a1;
                font-weight: bold;
            }
            QTableWidget::item {
                padding: 4px 6px;
            }
            QHeaderView::section {
                background-color: #222226;
                color: #a1a1aa;
                padding: 4px;
                border: 1px solid #2d2d34;
                font-weight: bold;
            }
            QPushButton {
                background-color: #27272a;
                border: 1px solid #3f3f46;
                border-radius: 4px;
                padding: 4px 10px;
                color: #e4e4e7;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: #3f3f46;
                border-color: #52525b;
            }
            QPushButton:pressed {
                background-color: #18181b;
            }
            #PrimaryBtn {
                background-color: #0284c7;
                border: 1px solid #0369a1;
                color: #ffffff;
                font-weight: bold;
            }
            #PrimaryBtn:hover {
                background-color: #0369a1;
            }
            #LockBtn {
                font-size: 14px;
                border-radius: 4px;
                padding: 0px;
                margin: 0px;
                text-align: center;
            }
            #LockBtn[locked="true"] {
                background-color: #0369a1;
                border: 1px solid #38bdf8;
                color: #ffffff;
            }
            #LockBtn[locked="false"] {
                background-color: #27272a;
                border: 1px solid #52525b;
                color: #71717a;
            }
            QLineEdit, QSpinBox, QComboBox {
                background-color: #141416;
                border: 1px solid #27272a;
                border-radius: 4px;
                padding: 4px 6px;
                color: #ffffff;
            }
            QLineEdit:focus, QSpinBox:focus, QComboBox:focus {
                border-color: #0284c7;
            }
            QCheckBox {
                spacing: 6px;
            }
            QCheckBox::indicator {
                width: 16px;
                height: 16px;
                border-radius: 3px;
                border: 1px solid #3f3f46;
                background-color: #18181b;
            }
            QCheckBox::indicator:checked {
                background-color: #0284c7;
                border-color: #38bdf8;
            }
            QScrollBar:vertical {
                background: #18181b;
                width: 8px;
                margin: 0px;
            }
            QScrollBar::handle:vertical {
                background: #3f3f46;
                min-height: 20px;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical:hover {
                background: #52525b;
            }
        """)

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
        lbl_scenes = QtWidgets.QLabel("🎬 <b>CENAS / SETUPS</b>")
        lbl_scenes.setStyleSheet("color: #38bdf8; font-size: 13px;")
        scenes_header.addWidget(lbl_scenes)
        scenes_header.addStretch()

        btn_add_scene = QtWidgets.QPushButton("➕ Nova")
        btn_add_scene.setToolTip("Adicionar nova cena capturando o estado atual do 3ds Max")
        btn_add_scene.clicked.connect(self.add_new_scene)

        btn_dup_scene = QtWidgets.QPushButton("📋")
        btn_dup_scene.setToolTip("Duplicar a cena selecionada")
        btn_dup_scene.clicked.connect(self.duplicate_scene)

        btn_del_scene = QtWidgets.QPushButton("🗑️")
        btn_del_scene.setToolTip("Excluir cena selecionada")
        btn_del_scene.clicked.connect(self.delete_scene)

        scenes_header.addWidget(btn_add_scene)
        scenes_header.addWidget(btn_dup_scene)
        scenes_header.addWidget(btn_del_scene)
        left_layout.addLayout(scenes_header)

        # BOTÃO EM DESTAQUE: CRIAR CENAS DE TODAS AS CÂMERAS DA CENA
        btn_auto_cams = QtWidgets.QPushButton("📷 CRIAR CENAS DE TODAS AS CÂMERAS")
        btn_auto_cams.setObjectName("AutoCamsBtn")
        btn_auto_cams.setFixedHeight(34)
        btn_auto_cams.setToolTip("Escaneia todas as câmeras da cena (CoronaCamera, PhysicalCamera, etc.) e cria uma cena pronta para cada uma!")
        btn_auto_cams.setStyleSheet("""
            QPushButton#AutoCamsBtn {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #0284c7, stop:1 #0369a1);
                border: 1px solid #38bdf8;
                border-radius: 4px;
                color: #ffffff;
                font-weight: bold;
                font-size: 11px;
                letter-spacing: 0.5px;
            }
            QPushButton#AutoCamsBtn:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #38bdf8, stop:1 #0284c7);
                border-color: #ffffff;
            }
            QPushButton#AutoCamsBtn:pressed {
                background-color: #0c4a6e;
            }
        """)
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
        auto_box.setStyleSheet("""
            QFrame#AutoSyncBox {
                background-color: #202024;
                border: 1px solid #0284c7;
                border-radius: 5px;
            }
        """)
        auto_box_layout = QtWidgets.QVBoxLayout(auto_box)
        auto_box_layout.setContentsMargins(10, 8, 10, 8)
        auto_box_layout.setSpacing(2)

        self.chk_auto_apply = QtWidgets.QCheckBox("⚡ Sincronização Automática ao Clicar")
        self.chk_auto_apply.setChecked(True)
        self.chk_auto_apply.setStyleSheet("""
            QCheckBox {
                color: #38bdf8;
                font-weight: bold;
                font-size: 12px;
            }
        """)
        self.chk_auto_apply.toggled.connect(self.on_auto_apply_toggled)

        lbl_auto_hint = QtWidgets.QLabel("Clicou na cena na lista, atualiza tudo no 3ds Max na hora.")
        lbl_auto_hint.setStyleSheet("color: #a1a1aa; font-size: 10px; margin-left: 22px;")

        auto_box_layout.addWidget(self.chk_auto_apply)
        auto_box_layout.addWidget(lbl_auto_hint)
        left_layout.addWidget(auto_box)

        # Botão Manual (visível somente se desabilitar o automático)
        self.btn_activate_scene = QtWidgets.QPushButton("▶️ ATIVAR CENA NO MAX (MANUAL)")
        self.btn_activate_scene.setObjectName("PrimaryBtn")
        self.btn_activate_scene.setFixedHeight(34)
        self.btn_activate_scene.clicked.connect(self.apply_current_scene)
        self.btn_activate_scene.setVisible(False)
        left_layout.addWidget(self.btn_activate_scene)

        # Botão Batch Render
        btn_batch = QtWidgets.QPushButton("🎬 BATCH RENDER SELECIONADAS")
        btn_batch.setFixedHeight(34)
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

        # QUADRANTE 1: CÂMERA
        self.card_camera = CollapsibleCard("Câmera", "📷")
        self.build_camera_quadrant(self.card_camera.content_layout)
        right_layout.addWidget(self.card_camera)

        # QUADRANTE 2: ASPECTO & RESOLUÇÃO
        self.card_aspect = CollapsibleCard("Aspecto & Resolução", "📐")
        self.build_aspect_quadrant(self.card_aspect.content_layout)
        right_layout.addWidget(self.card_aspect)

        # QUADRANTE 3: SOL (CORONA SUN)
        self.card_sun = CollapsibleCard("Sol (Corona Sun)", "☀️")
        self.build_sun_quadrant(self.card_sun.content_layout)
        right_layout.addWidget(self.card_sun)

        # QUADRANTE 4: ENVIRONMENT (HDRI & SKY)
        self.card_env = CollapsibleCard("Environment (HDRI & Sky)", "🌌")
        self.build_env_quadrant(self.card_env.content_layout)
        right_layout.addWidget(self.card_env)

        # QUADRANTE 5: LAYERS (CAMADAS)
        self.card_layers = CollapsibleCard("Layers (Visibilidade)", "📑")
        self.build_layers_quadrant(self.card_layers.content_layout)
        right_layout.addWidget(self.card_layers)

        # QUADRANTE 6: OBJETOS (OVERRIDES)
        self.card_objects = CollapsibleCard("Objetos (Overrides por Cena)", "📦")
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
        # CABEÇALHO SUPERIOR: LOGO, VERSÃO E CRÉDITOS DO AUTOR
        # -------------------------------------------------------------
        header_frame = QtWidgets.QFrame()
        header_frame.setObjectName("HeaderFrame")
        header_frame.setStyleSheet("""
            QFrame#HeaderFrame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #1a1a1f, stop:0.45 #202026, stop:1 #18181c);
                border: 1px solid #2d2d34;
                border-radius: 6px;
            }
        """)
        header_layout = QtWidgets.QHBoxLayout(header_frame)
        header_layout.setContentsMargins(10, 5, 12, 5)
        header_layout.setSpacing(10)

        # Lado Esquerdo: Identidade do Software
        app_icon_lbl = QtWidgets.QLabel("🎬")
        app_icon_lbl.setStyleSheet("font-size: 20px;")
        header_layout.addWidget(app_icon_lbl)

        title_box = QtWidgets.QVBoxLayout()
        title_box.setSpacing(1)

        title_row = QtWidgets.QHBoxLayout()
        title_row.setSpacing(6)
        lbl_app_name = QtWidgets.QLabel("SCENE MANAGER")
        lbl_app_name.setStyleSheet("color: #ffffff; font-size: 13px; font-weight: bold; letter-spacing: 0.8px;")
        title_row.addWidget(lbl_app_name)

        lbl_ver = QtWidgets.QLabel("v2.2 PRO")
        lbl_ver.setStyleSheet("""
            background-color: #0369a1;
            color: #ffffff;
            font-size: 10px;
            font-weight: bold;
            padding: 1px 6px;
            border-radius: 3px;
        """)
        title_row.addWidget(lbl_ver)
        title_row.addStretch()
        title_box.addLayout(title_row)

        lbl_sub = QtWidgets.QLabel("Corona Renderer Edition • Câmeras, Aspecto, Sol, Environment & Overrides")
        lbl_sub.setStyleSheet("color: #71717a; font-size: 10px;")
        title_box.addWidget(lbl_sub)
        header_layout.addLayout(title_box)

        header_layout.addStretch()

        # Lado Direito: Créditos e Logo do Autor (Nicolau Rauen)
        author_box = QtWidgets.QFrame()
        author_box.setObjectName("AuthorBox")
        author_box.setCursor(QtCore.Qt.PointingHandCursor)
        author_box.setToolTip("Desenvolvido por Nicolau Rauen\nTelefone: +55 (47) 9.9775-5904\nEmail: nicolaurauen@gmail.com")
        author_box.setStyleSheet("""
            QFrame#AuthorBox {
                background-color: rgba(39, 39, 42, 0.7);
                border: 1px solid #3f3f46;
                border-radius: 6px;
                padding: 2px 10px;
            }
            QFrame#AuthorBox:hover {
                border-color: #38bdf8;
                background-color: rgba(39, 39, 42, 0.95);
            }
        """)
        author_layout = QtWidgets.QHBoxLayout(author_box)
        author_layout.setContentsMargins(6, 3, 6, 3)
        author_layout.setSpacing(10)

        # Logo Nicolau Rauen (Ícone Circular estilizado)
        author_logo_lbl = QtWidgets.QLabel()
        logo_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "nicolau_rauen_icon_40.png")
        if os.path.exists(logo_path):
            pix = QtGui.QPixmap(logo_path)
            author_logo_lbl.setPixmap(pix.scaled(32, 32, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation))
        author_layout.addWidget(author_logo_lbl)

        author_info = QtWidgets.QVBoxLayout()
        author_info.setSpacing(1)

        lbl_author_name = QtWidgets.QLabel("NICOLAU RAUEN")
        lbl_author_name.setStyleSheet("color: #38bdf8; font-size: 11px; font-weight: bold; letter-spacing: 0.6px;")
        author_info.addWidget(lbl_author_name)

        lbl_author_contact = QtWidgets.QLabel("📱 +55 (47) 9.9775-5904   ✉️ nicolaurauen@gmail.com")
        lbl_author_contact.setStyleSheet("color: #a1a1aa; font-size: 9.5px;")
        author_info.addWidget(lbl_author_contact)

        author_layout.addLayout(author_info)
        header_layout.addWidget(author_box)

        # -------------------------------------------------------------
        # BARRA SUPERIOR DE MÓDULOS (ESTILO PULZE)
        # -------------------------------------------------------------
        top_modules_bar = QtWidgets.QFrame()
        top_modules_bar.setObjectName("TopModulesBar")
        top_modules_bar.setStyleSheet("""
            QFrame#TopModulesBar {
                background-color: #202024;
                border: 1px solid #2d2d34;
                border-radius: 6px;
            }
        """)
        top_bar_layout = QtWidgets.QHBoxLayout(top_modules_bar)
        top_bar_layout.setContentsMargins(10, 5, 10, 5)
        top_bar_layout.setSpacing(6)

        lbl_mod_txt = QtWidgets.QLabel("Módulos Ativos:")
        lbl_mod_txt.setStyleSheet("color: #38bdf8; font-size: 11px; font-weight: bold; margin-right: 4px;")
        top_bar_layout.addWidget(lbl_mod_txt)

        self.module_toggle_buttons = {}
        modules_info = [
            ("camera", "📷 Câmera", self.card_camera),
            ("aspect", "📐 Aspecto", self.card_aspect),
            ("sun", "☀️ Sol", self.card_sun),
            ("env", "🌌 Environment", self.card_env),
            ("layers", "📑 Layers", self.card_layers),
            ("objects", "📦 Objetos", self.card_objects),
        ]
        for mod_id, mod_label, card_widget in modules_info:
            btn = QtWidgets.QPushButton(mod_label)
            btn.setCheckable(True)
            btn.setChecked(True)
            btn.setObjectName(f"ModBtn_{mod_id}")
            btn.setCursor(QtCore.Qt.PointingHandCursor)
            btn.setToolTip(f"Habilitar / Desabilitar quadrante {mod_label}")
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #27272a;
                    border: 1px solid #3f3f46;
                    border-radius: 4px;
                    color: #a1a1aa;
                    font-size: 11px;
                    font-weight: bold;
                    padding: 4px 10px;
                }
                QPushButton:checked {
                    background-color: #0284c7;
                    border: 1px solid #38bdf8;
                    color: #ffffff;
                }
                QPushButton:hover {
                    border-color: #38bdf8;
                    color: #ffffff;
                }
            """)
            btn.toggled.connect(lambda chk, c=card_widget: c.setVisible(chk))
            card_widget.closed.connect(lambda b=btn: b.setChecked(False))
            self.module_toggle_buttons[mod_id] = btn
            top_bar_layout.addWidget(btn)

        top_bar_layout.addStretch()

        btn_show_all = QtWidgets.QPushButton("Mostrar Todos")
        btn_show_all.setStyleSheet("color: #38bdf8; font-size: 11px; padding: 4px 8px; font-weight: bold;")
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

        btn_refresh_cams = QtWidgets.QPushButton("🔄")
        btn_refresh_cams.setToolTip("Atualizar lista de câmeras da cena")
        btn_refresh_cams.clicked.connect(self.refresh_cameras)

        btn_grab_viewport = QtWidgets.QPushButton("📥 Da Viewport")
        btn_grab_viewport.setToolTip("Capturar câmera da viewport ativa para esta cena")
        btn_grab_viewport.clicked.connect(self.grab_viewport_camera)

        btn_view_cam = QtWidgets.QPushButton("🎯 Ver na Viewport")
        btn_view_cam.setToolTip("Mudar viewport ativa para esta câmera")
        btn_view_cam.clicked.connect(self.set_viewport_to_cam)

        cam_layout.addWidget(QtWidgets.QLabel("Câmera:"))
        cam_layout.addWidget(self.cam_combo, stretch=2)
        cam_layout.addWidget(btn_refresh_cams)
        cam_layout.addWidget(btn_grab_viewport)
        cam_layout.addWidget(btn_view_cam)
        layout.addLayout(cam_layout)

        self.cam_info_lbl = QtWidgets.QLabel("Status: Selecione uma câmera")
        self.cam_info_lbl.setStyleSheet("color: #71717a; font-size: 11px;")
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
        self.spin_aspect.setToolTip("Aspect Ratio manual. Digite um valor (ex: 1.778, 2.333, 1.000). Quando travado pelo cadeado, a resolução respeita esta proporção.")
        self.spin_aspect.valueChanged.connect(self.on_aspect_changed)
        res_layout.addWidget(self.spin_aspect)

        # O CADEADINHO APÓS A ALTURA E PROPORÇÃO
        self.btn_lock = QtWidgets.QPushButton("🔒")
        self.btn_lock.setObjectName("LockBtn")
        self.btn_lock.setProperty("locked", "true")
        self.btn_lock.setFixedSize(30, 26)
        self.btn_lock.setToolTip("Travar/Destravar Proporção (Aspect Ratio). Quando travado, a resolução respeita a proporção.")
        self.btn_lock.clicked.connect(self.toggle_aspect_lock)
        res_layout.addWidget(self.btn_lock)

        res_layout.addStretch()
        layout.addLayout(res_layout)

        # Presets de Proporção Unificados (16:9, 21:9, 3:2, 4:3, 1:1, 4:5, 9:16, 2:3)
        presets_layout = QtWidgets.QHBoxLayout()
        presets_layout.setSpacing(5)

        lbl_p = QtWidgets.QLabel("Presets:")
        lbl_p.setStyleSheet("color: #71717a; font-size: 11px; font-weight: bold;")
        presets_layout.addWidget(lbl_p)

        presets = [
            ("16:9 (1.778)", 1920, 1080, 1.778),
            ("21:9 (2.333)", 2520, 1080, 2.333),
            ("3:2 (1.500)", 3000, 2000, 1.500),
            ("4:3 (1.333)", 2400, 1800, 1.333),
            ("1:1 (1.000)", 2000, 2000, 1.000),
            ("4:5 (0.800)", 2000, 2500, 0.800),
            ("9:16 (0.562)", 1080, 1920, 0.562),
            ("2:3 (0.667)", 2000, 3000, 0.667),
        ]
        for name, w, h, asp in presets:
            btn = QtWidgets.QPushButton(name)
            btn.setCursor(QtCore.Qt.PointingHandCursor)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #27272a;
                    border: 1px solid #3f3f46;
                    border-radius: 3px;
                    color: #d4d4d8;
                    font-size: 11px;
                    font-weight: 500;
                    padding: 3px 8px;
                }
                QPushButton:hover {
                    background-color: #3f3f46;
                    border-color: #38bdf8;
                    color: #ffffff;
                }
            """)
            btn.clicked.connect(lambda _, w=w, h=h, asp=asp: self.apply_resolution_preset(w, h, asp))
            presets_layout.addWidget(btn)

        presets_layout.addStretch()
        layout.addLayout(presets_layout)

    def build_sun_quadrant(self, layout):
        sun_layout = QtWidgets.QHBoxLayout()
        self.chk_sun_enabled = QtWidgets.QCheckBox("Sol Habilitado")
        self.chk_sun_enabled.setChecked(True)
        self.chk_sun_enabled.stateChanged.connect(self.on_sun_changed)

        self.sun_combo = QtWidgets.QComboBox()
        self.sun_combo.currentIndexChanged.connect(self.on_sun_changed)

        btn_refresh_suns = QtWidgets.QPushButton("🔄")
        btn_refresh_suns.setToolTip("Atualizar lista de sóis da cena")
        btn_refresh_suns.clicked.connect(self.refresh_suns)

        self.chk_isolate_sun = QtWidgets.QCheckBox("Isolar (Desligar outros sóis)")
        self.chk_isolate_sun.setChecked(True)
        self.chk_isolate_sun.setToolTip("Desativa automaticamente qualquer outro sol da cena ao ativar esta cena")
        self.chk_isolate_sun.stateChanged.connect(self.on_sun_changed)

        sun_layout.addWidget(self.chk_sun_enabled)
        sun_layout.addWidget(self.sun_combo, stretch=2)
        sun_layout.addWidget(btn_refresh_suns)
        sun_layout.addWidget(self.chk_isolate_sun)
        layout.addLayout(sun_layout)

    def build_env_quadrant(self, layout):
        env_layout = QtWidgets.QHBoxLayout()
        self.chk_env_enabled = QtWidgets.QCheckBox("Usar Environment")
        self.chk_env_enabled.setChecked(True)
        self.chk_env_enabled.stateChanged.connect(self.on_env_changed)

        self.lbl_env_map = QtWidgets.QLabel("[Nenhum mapa capturado]")
        self.lbl_env_map.setStyleSheet("color: #a1a1aa;")

        btn_grab_env = QtWidgets.QPushButton("📥 Capturar da Cena")
        btn_grab_env.setToolTip("Captura o mapa de Environment atual do 3ds Max")
        btn_grab_env.clicked.connect(self.grab_current_environment)

        env_layout.addWidget(self.chk_env_enabled)
        env_layout.addWidget(self.lbl_env_map, stretch=2)
        env_layout.addWidget(btn_grab_env)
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

        btn_expand = QtWidgets.QPushButton("▾ Expandir")
        btn_expand.setToolTip("Expandir todas as pastas e sub-camadas")
        btn_expand.clicked.connect(self.expand_all_layers)

        btn_collapse = QtWidgets.QPushButton("▸ Recolher")
        btn_collapse.setToolTip("Recolher todas as sub-camadas (mostrar apenas principais)")
        btn_collapse.clicked.connect(self.collapse_all_layers)

        btn_all_on = QtWidgets.QPushButton("Marcar Todas")
        btn_all_on.clicked.connect(lambda: self.set_all_layers_state(True))

        btn_all_off = QtWidgets.QPushButton("Desmarcar Todas")
        btn_all_off.clicked.connect(lambda: self.set_all_layers_state(False))

        btn_grab_layers = QtWidgets.QPushButton("📥 Capturar da Cena")
        btn_grab_layers.setToolTip("Lê o estado atual das layers do 3ds Max e grava nesta cena")
        btn_grab_layers.clicked.connect(self.grab_scene_layers)

        top_bar.addWidget(btn_expand)
        top_bar.addWidget(btn_collapse)
        top_bar.addWidget(btn_all_on)
        top_bar.addWidget(btn_all_off)
        top_bar.addWidget(btn_grab_layers)
        top_bar.addStretch()
        layout.addLayout(top_bar)

        self.layers_tree = QtWidgets.QTreeWidget()
        self.layers_tree.setHeaderHidden(True)
        self.layers_tree.setMinimumHeight(180)
        self.layers_tree.setAnimated(True)
        self.layers_tree.setIndentation(20)
        self.layers_tree.setStyleSheet("""
            QTreeWidget {
                background-color: #141416;
                border: 1px solid #27272a;
                border-radius: 4px;
                padding: 4px;
            }
            QTreeWidget::item {
                padding: 3px 2px;
                border-radius: 3px;
            }
            QTreeWidget::item:hover {
                background-color: #27272a;
            }
            QTreeWidget::item:selected {
                background-color: #0369a1;
                color: #ffffff;
            }
        """)
        self.layers_tree.itemChanged.connect(self.on_layer_tree_item_changed)
        layout.addWidget(self.layers_tree)

    def build_objects_quadrant(self, layout):
        top_bar = QtWidgets.QHBoxLayout()
        btn_add_sel = QtWidgets.QPushButton("➕ Adicionar Seleção")
        btn_add_sel.setToolTip("Adiciona os objetos selecionados na viewport para overrides desta cena")
        btn_add_sel.clicked.connect(self.add_selected_objects)

        btn_rem_obj = QtWidgets.QPushButton("➖ Remover")
        btn_rem_obj.setToolTip("Remove o objeto selecionado da lista de overrides desta cena")
        btn_rem_obj.clicked.connect(self.remove_selected_override_object)

        btn_save_transform = QtWidgets.QPushButton("📥 Gravar Transform")
        btn_save_transform.setToolTip("Grava a posição, rotação e escala atual do objeto selecionado para esta cena")
        btn_save_transform.clicked.connect(self.save_object_current_transform)

        btn_reset_transform = QtWidgets.QPushButton("🔄 Reset Transform")
        btn_reset_transform.setToolTip("Reseta a transformação do objeto selecionado de volta para a posição padrão")
        btn_reset_transform.clicked.connect(self.reset_object_transform)

        top_bar.addWidget(btn_add_sel)
        top_bar.addWidget(btn_rem_obj)
        top_bar.addWidget(btn_save_transform)
        top_bar.addWidget(btn_reset_transform)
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
    def populate_scenes(self):
        self.is_updating_ui = True
        self.scene_list.clear()

        scenes = self.data.get("scenes", [])
        for idx, scn in enumerate(scenes):
            sname = scn.get("name", f"Cena {idx+1}")
            cam = scn.get("camera", "Sem Câmera")
            item = QtWidgets.QListWidgetItem(f"🎬 {sname}  [{cam}]")
            item.setCheckState(QtCore.Qt.Checked if scn.get("batch_render", True) else QtCore.Qt.Unchecked)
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
            self.is_updating_ui = True
            idx = self.cam_combo.findText(cam)
            if idx >= 0:
                self.cam_combo.setCurrentIndex(idx)
            else:
                self.cam_combo.setCurrentIndex(0)
            self.is_updating_ui = False
            self.update_camera_info(cam)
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
            self.aspect_locked = asp_data.get("locked", True)
            self.btn_lock.setText("🔒" if self.aspect_locked else "🔓")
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

    def update_camera_info(self, cam_name):
        node = MaxSceneTools.get_node(name=cam_name)
        if node:
            cname = str(rt.classOf(node))
            fl = getattr(node, "focal_length", None)
            fl_str = f" | Focal: {fl:.1f}mm" if fl else ""
            self.cam_info_lbl.setText(f"Tipo: {cname}{fl_str}")
        else:
            self.cam_info_lbl.setText("Status: Nenhuma câmera selecionada")

    def update_scene_list_item_text(self):
        row = self.scene_list.currentRow()
        if row >= 0 and self.current_scene:
            sname = self.current_scene.get("name", "Cena")
            cam = self.current_scene.get("camera", "Sem Câmera")
            item = self.scene_list.item(row)
            if item:
                item.setText(f"🎬 {sname}  [{cam}]")

    # -----------------------------------------------------------------
    # RESOLUÇÃO & CADEADINHO
    # -----------------------------------------------------------------
    def toggle_aspect_lock(self):
        self.aspect_locked = not self.aspect_locked
        self.btn_lock.setText("🔒" if self.aspect_locked else "🔓")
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
