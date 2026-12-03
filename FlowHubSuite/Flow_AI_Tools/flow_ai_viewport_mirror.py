# -*- coding: utf-8 -*-
"""Manual mirror generation and restoration in the Flow AI Tools.

Version: 1.37.2
Last Updated: 2026-11-27
"""
from pathlib import Path

try:
    from PySide6 import QtCore, QtWidgets
except ImportError:
    from PySide2 import QtCore, QtWidgets

from pymxs import runtime as rt

from flow_ai_max_bridge import apply_viewport_preset
from flow_ai_styles import get_stylesheet

__version__ = SCRIPT_VERSION = "1.37.2"
PACKAGE = Path(__file__).resolve().parent
VISIBLE_ROWS = 3
ROW_HEIGHT = 20

TEXT = {
    "ESPELHOS DA CENA": ("SCENE MIRRORS", "ESPEJOS DE LA ESCENA"),
    "Gerar": ("Generate", "Generar"),
    "Restaurar": ("Restore", "Restaurar"),
    "+ Seleção": ("+ Selection", "+ Selección"),
    "Layers": ("Layers", "Capas"),
    "Remover": ("Remove", "Quitar"),
    "Avançado": ("Advanced", "Avanzado"),
    "Camadas de corte": ("Trim Layers", "Capas de recorte"),
    "Limitar o corte às camadas marcadas": ("Trim checked layers only", "Recortar solo las capas marcadas"),
    "Aplicar": ("Apply", "Aplicar"),
    "Cancelar": ("Cancel", "Cancelar"),
    "Reflexos entre espelhos": ("Reflections between mirrors", "Reflejos entre espejos"),
    "Proteger malhas e proxies": ("Protect meshes and proxies", "Proteger mallas y proxies"),
    "Material autoiluminado": ("Self-illuminated material", "Material autoiluminado"),
    "Mostrar câmera virtual": ("Show virtual camera", "Mostrar cámara virtual"),
    "Manter Slices desativados": ("Keep disabled Slice modifiers", "Conservar Slice desactivados"),
    "Selecionar objetos cortados": ("Select Trimmed Objects", "Seleccionar objetos recortados"),
    "Adicione os espelhos pela seleção da cena.": ("Add mirrors from the scene selection.", "Añade espejos desde la selección de la escena."),
    "Marque os espelhos para gerar ou restaurar.": ("Check the mirrors to generate or restore.", "Marca los espejos para generar o restaurar."),
    "Gera reflexos para os espelhos marcados pela câmera ou perspectiva ativa.":
        ("Generates reflections for checked mirrors from the active camera or perspective view.",
         "Genera reflejos para los espejos marcados desde la cámara o perspectiva activa."),
    "Restaura os materiais dos espelhos marcados e remove seus auxiliares de projeção.":
        ("Restores materials and removes projection helpers for checked mirrors.",
         "Restaura los materiales y quita los auxiliares de proyección de los espejos marcados."),
    "Adiciona os objetos selecionados na cena.": ("Adds selected scene objects.", "Añade los objetos seleccionados en la escena."),
    "Define quais camadas podem receber o corte atrás do espelho.":
        ("Sets which layers can be trimmed behind the mirror.", "Define qué capas se pueden recortar detrás del espejo."),
    "Retira da lista os espelhos com a linha selecionada. Para desfazer o reflexo, use Restaurar primeiro.":
        ("Removes the selected rows. Use Restore first to undo a reflection.",
         "Quita las filas seleccionadas. Usa Restaurar primero para deshacer un reflejo."),
    "Mostra as opções de projeção e conferência.":
        ("Shows projection and review options.", "Muestra las opciones de proyección y revisión."),
    "Inclui reflexos secundários de outros espelhos da lista.":
        ("Includes secondary reflections from other listed mirrors.", "Incluye reflejos secundarios de otros espejos de la lista."),
    "Evita Slice em proxies e malhas pesadas.":
        ("Skips Slice on proxies and heavy meshes.", "Omite Slice en proxies y mallas densas."),
    "Gera material de prévia autoiluminado.": ("Creates a self-illuminated preview material.", "Crea un material de vista previa autoiluminado."),
    "Mantém a câmera na cena para conferência. Ao desmarcar, grava a projeção UV e remove as câmeras do espelho.":
        ("Keeps the camera in the scene for review. Turning this off bakes the UV projection and removes the mirror cameras.",
         "Conserva la cámara en la escena para revisión. Al desactivar, guarda la proyección UV y elimina las cámaras del espejo."),
    "Mantém os cortes desativados na pilha para conferência.":
        ("Keeps disabled cuts on the stack for review.", "Conserva los recortes desactivados en la pila para revisión."),
    "Seleciona os objetos cortados na última geração.":
        ("Selects objects trimmed in the last generation.", "Selecciona los objetos recortados en la última generación."),
    "Espelhos adicionados: {count}.": ("Mirrors added: {count}.", "Espejos añadidos: {count}."),
    "Espelhos removidos da lista: {count}.": ("Mirrors removed from the list: {count}.", "Espejos quitados de la lista: {count}."),
    "Camadas marcadas para corte: {count}.": ("Layers checked for trimming: {count}.", "Capas marcadas para recorte: {count}."),
    "Salve a cena .max antes de gerar os reflexos.":
        ("Save the .max scene before generating reflections.", "Guarda la escena .max antes de generar los reflejos."),
    "Gerando reflexos…": ("Generating reflections…", "Generando reflejos…"),
    "Nenhum dos espelhos marcados tem um reflexo para restaurar.":
        ("None of the checked mirrors has a reflection to restore.", "Ninguno de los espejos marcados tiene un reflejo para restaurar."),
}


def max_array(values):
    return rt.Array(*values)


def row(*widgets):
    layout = QtWidgets.QHBoxLayout()
    layout.setSpacing(4)
    for widget in widgets:
        layout.addWidget(widget, 1)
    return layout


class MirrorCheckDelegate(QtWidgets.QStyledItemDelegate):
    def initStyleOption(self, option, index):
        super().initStyleOption(option, index)
        option.direction = QtCore.Qt.RightToLeft
        option.displayAlignment = QtCore.Qt.AlignAbsolute | QtCore.Qt.AlignLeft | QtCore.Qt.AlignVCenter


class ViewportMirrorPanel(QtWidgets.QWidget):
    def __init__(self, hub):
        super().__init__()
        self.hub = hub
        self.translated = []
        self.status_message = ("Adicione os espelhos pela seleção da cena.", {})
        if str(getattr(rt, "Flow_AI_Hub_Mirror_PanelVersion", "")) != SCRIPT_VERSION or rt.MirrorFlow_Rollout is None:
            rt.fileIn((PACKAGE / "flow_ai_viewport_mirror.ms").as_posix())
        self.engine.setupAutoSyncCallback(False)
        self.engine.stPreserveSub = False
        self.engine.stAutoSlice = True

        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(2, 2, 2, 2)
        layout.setSpacing(5)

        title = QtWidgets.QLabel()
        title.setProperty("class", "EyebrowLabel")
        self._translate(title, "ESPELHOS DA CENA")
        layout.addWidget(title)

        self.mirrors = QtWidgets.QListWidget(objectName="MirrorList")
        self.mirrors.setItemDelegate(MirrorCheckDelegate(self.mirrors))
        self.mirrors.setSelectionMode(QtWidgets.QAbstractItemView.ExtendedSelection)
        self.mirrors.setVerticalScrollMode(QtWidgets.QAbstractItemView.ScrollPerItem)
        self.mirrors.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAsNeeded)
        self.mirrors.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        self.mirrors.setUniformItemSizes(True)
        self._translate(self.mirrors, tooltip="Marque os espelhos para gerar ou restaurar.")
        layout.addWidget(self.mirrors)

        self.remove = self._button(
            "Remover", self._remove_mirrors, "Retira da lista os espelhos com a linha selecionada. Para desfazer o reflexo, use Restaurar primeiro.")
        layout.addLayout(row(
            self._button("+ Seleção", self._add_selection, "Adiciona os objetos selecionados na cena."),
            self._button("Layers", self._choose_layers, "Define quais camadas podem receber o corte atrás do espelho."),
            self.remove,
        ))

        self.generate_current = self._button(
            "Gerar", self._generate_current, "Gera reflexos para os espelhos marcados pela câmera ou perspectiva ativa.", "PrimaryBtn")
        self.restore = self._button(
            "Restaurar", self._restore_checked, "Restaura os materiais dos espelhos marcados e remove seus auxiliares de projeção.")
        layout.addLayout(row(self.generate_current, self.restore))

        self.advanced = self._button("Avançado", self._show_advanced, "Mostra as opções de projeção e conferência.", "SubTabPillBtn")
        self.advanced.setCheckable(True)
        layout.addWidget(self.advanced)
        self.advanced_content = QtWidgets.QWidget()
        advanced_layout = QtWidgets.QVBoxLayout(self.advanced_content)
        advanced_layout.setContentsMargins(0, 0, 0, 0)
        advanced_layout.setSpacing(4)
        for text, attr, tip in (
            ("Reflexos entre espelhos", "stMirrorBounces", "Inclui reflexos secundários de outros espelhos da lista."),
            ("Proteger malhas e proxies", "stIgnoreHeavy", "Evita Slice em proxies e malhas pesadas."),
            ("Material autoiluminado", "stSelfIllum", "Gera material de prévia autoiluminado."),
            ("Mostrar câmera virtual", "stShowCaptureCamera",
             "Mantém a câmera na cena para conferência. Ao desmarcar, grava a projeção UV e remove as câmeras do espelho."),
            ("Manter Slices desativados", "stKeepReviewSlices", "Mantém os cortes desativados na pilha para conferência."),
        ):
            check = QtWidgets.QCheckBox()
            self._translate(check, text, tip)
            check.setChecked(bool(getattr(self.engine, attr)))
            if attr == "stShowCaptureCamera":
                check.toggled.connect(self._set_review_cameras)
            else:
                check.toggled.connect(lambda checked, key=attr: setattr(self.engine, key, checked))
            advanced_layout.addWidget(check)
        self.select_cut_nodes = self._button(
            "Selecionar objetos cortados", lambda: self._run(self.engine.selectLastCutNodes),
            "Seleciona os objetos cortados na última geração.")
        advanced_layout.addWidget(self.select_cut_nodes)
        layout.addWidget(self.advanced_content)
        self.advanced_content.hide()

        self.status = QtWidgets.QLabel(wordWrap=True, objectName="StatusLabel")
        self.status.setTextFormat(QtCore.Qt.PlainText)
        layout.addWidget(self.status)

        self.mirrors.itemChanged.connect(self._update_actions)
        self.mirrors.itemSelectionChanged.connect(self._update_actions)
        self.mirrors.itemDoubleClicked.connect(self._select_mirror)
        self.retranslate()
        self.set_ui_scale(1)
        self.refresh_mirrors()
        if not self.engine.stShowCaptureCamera and not self.engine.setShowCaptureCamera(False):
            self._set_status(self.engine.lastStatus, True)

    @property
    def engine(self):
        return rt.MirrorFlow_Rollout

    def _text(self, key, **values):
        translation = TEXT.get(key)
        if translation and self.hub.current_lang != "pt":
            key = translation[self.hub.current_lang == "es"]
        return key.format(**values) if values else key

    def _translate(self, widget, text=None, tooltip=None):
        self.translated.append((widget, text, tooltip))

    def retranslate(self):
        for widget, text, tooltip in self.translated:
            if text:
                widget.setText(self._text(text))
            if tooltip:
                widget.setToolTip(self._text(tooltip))
        self.status.setText(self._text(self.status_message[0], **self.status_message[1]))

    def _button(self, text, action, tooltip, name=None):
        button = QtWidgets.QPushButton()
        if name:
            button.setObjectName(name)
        button.setCursor(QtCore.Qt.PointingHandCursor)
        button.clicked.connect(lambda _: action())
        self._translate(button, text, tooltip)
        return button

    def _show_advanced(self):
        self.advanced_content.setVisible(self.advanced.isChecked())

    def _set_review_cameras(self, enabled):
        if enabled:
            self.engine.setShowCaptureCamera(True)
        else:
            self._run(lambda: self.engine.setShowCaptureCamera(False))
        self.hub._refresh_camera_list()

    def set_ui_scale(self, scale):
        self.row_height = round(ROW_HEIGHT * scale)
        self.mirrors.setFixedHeight(VISIBLE_ROWS * self.row_height + 2 * max(1, round(scale)))
        for item in self._mirror_items():
            item.setSizeHint(QtCore.QSize(0, self.row_height))

    def _set_status(self, text, error=False, **values):
        key = str(text)
        self.status_message = key, values
        self.status.setText(self._text(key, **values))
        self.status.setStyleSheet("color: #F87171;" if error else "")

    def checked_mirror_handles(self):
        return [int(item.data(QtCore.Qt.UserRole)) for item in self._mirror_items()
                if item.checkState() == QtCore.Qt.Checked]

    def _mirror_items(self):
        return (self.mirrors.item(index) for index in range(self.mirrors.count()))

    def refresh_mirrors(self):
        self.engine.refreshMirrorList()
        selected = {item.data(QtCore.Qt.UserRole) for item in self.mirrors.selectedItems()}
        checked = {item.data(QtCore.Qt.UserRole): item.checkState() for item in self._mirror_items()}
        scrollbar = self.mirrors.verticalScrollBar()
        position = scrollbar.value()
        blocked = self.mirrors.blockSignals(True)
        try:
            self.mirrors.clear()
            for handle in rt.MirrorFlow_RegisteredMirrors:
                node = rt.maxOps.getNodeByHandle(handle)
                if rt.isValidNode(node):
                    item = QtWidgets.QListWidgetItem(str(node.name))
                    item.setData(QtCore.Qt.UserRole, int(handle))
                    item.setToolTip(f"{node.name} · #{handle}")
                    item.setFlags(item.flags() | QtCore.Qt.ItemIsUserCheckable)
                    item.setCheckState(checked.get(int(handle), QtCore.Qt.Checked))
                    item.setSizeHint(QtCore.QSize(0, self.row_height))
                    self.mirrors.addItem(item)
                    item.setSelected(int(handle) in selected)
        finally:
            self.mirrors.blockSignals(blocked)
        self.mirrors.doItemsLayout()
        scrollbar.setValue(position)
        self._update_actions()

    def _select_mirror(self, item):
        node = rt.maxOps.getNodeByHandle(item.data(QtCore.Qt.UserRole))
        if rt.isValidNode(node):
            rt.select(node)

    def _add_selection(self):
        total = self.engine.addMirrorNodes(rt.selection)
        self.refresh_mirrors()
        self._set_status("Espelhos adicionados: {count}.", error=total == 0, count=total)

    def _remove_mirrors(self):
        removed = {item.data(QtCore.Qt.UserRole) for item in self.mirrors.selectedItems()}
        rt.MirrorFlow_RegisteredMirrors = max_array(
            handle for handle in rt.MirrorFlow_RegisteredMirrors if int(handle) not in removed)
        self.refresh_mirrors()
        self._set_status("Espelhos removidos da lista: {count}.", count=len(removed))

    def _choose_layers(self):
        dialog = QtWidgets.QDialog(self)
        dialog.setWindowTitle(self._text("Camadas de corte") + " · Viewport Mirror")
        scale = self.hub.ui_scale
        dialog.setStyleSheet(get_stylesheet(self.hub.current_theme, scale))
        dialog.resize(round(310 * scale), round(360 * scale))
        layout = QtWidgets.QVBoxLayout(dialog)
        limit = QtWidgets.QCheckBox(self._text("Limitar o corte às camadas marcadas"))
        limit.setChecked(bool(self.engine.stFilterLayers))
        layout.addWidget(limit)
        layers = QtWidgets.QListWidget()
        allowed = {str(name).casefold() for name in self.engine.allowedSliceLayers}
        for index in range(rt.LayerManager.count):
            layer = rt.LayerManager.getLayer(index)
            name = str(layer.name)
            item = QtWidgets.QListWidgetItem(name)
            item.setFlags(item.flags() | QtCore.Qt.ItemIsUserCheckable)
            item.setCheckState(QtCore.Qt.Checked if name.casefold() in allowed else QtCore.Qt.Unchecked)
            layers.addItem(item)
        layers.setEnabled(limit.isChecked())
        limit.toggled.connect(layers.setEnabled)
        layout.addWidget(layers)
        buttons = QtWidgets.QDialogButtonBox()
        buttons.addButton(self._text("Aplicar"), QtWidgets.QDialogButtonBox.AcceptRole)
        buttons.addButton(self._text("Cancelar"), QtWidgets.QDialogButtonBox.RejectRole)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        try:
            result = dialog.exec() if hasattr(dialog, "exec") else dialog.exec_()
            if result == QtWidgets.QDialog.Accepted:
                chosen = [layers.item(index).text() for index in range(layers.count())
                          if layers.item(index).checkState() == QtCore.Qt.Checked]
                self.engine.allowedSliceLayers = max_array(chosen)
                self.engine.stFilterLayers = limit.isChecked()
                self._set_status("Camadas marcadas para corte: {count}.", count=len(chosen))
        finally:
            dialog.deleteLater()

    def _update_actions(self):
        has_checked = bool(self.checked_mirror_handles())
        self.generate_current.setEnabled(has_checked)
        self.restore.setEnabled(has_checked)
        self.remove.setEnabled(bool(self.mirrors.selectedItems()))
        self.select_cut_nodes.setEnabled(len(self.engine.getLastCutNodes()) > 0)

    def _generate_current(self):
        handles = self.checked_mirror_handles()
        if not handles:
            return
        if not rt.maxFilePath or not rt.maxFileName:
            self._set_status("Salve a cena .max antes de gerar os reflexos.", error=True)
            return
        def generate():
            preset = apply_viewport_preset()
            if not preset["success"]:
                raise RuntimeError(preset["error"])
            filters = self.hub._preview_visibility_filters()
            self.engine.setPreviewFilters(max_array([filters[key] for key in (
                "hide_shapes", "hide_lights", "hide_cameras", "hide_helpers", "hide_grid", "close_groups",
            )]))
            try:
                self.engine.runGeneration(False, mirrorHandles=max_array(handles), manualFaces=False)
            finally:
                self.engine.setPreviewFilters(rt.undefined)

        self._run(generate, "Gerando reflexos…")

    def _restore_checked(self):
        handles = self.checked_mirror_handles()
        if handles:
            self._run(lambda: self.engine.executeRestore(mirrorHandles=max_array(handles)))

    def _run(self, action, busy_text=None):
        if rt.MirrorFlow_Busy:
            return
        if busy_text:
            self._set_status(busy_text)
            self.setEnabled(False)
            QtWidgets.QApplication.processEvents(QtCore.QEventLoop.ExcludeUserInputEvents)
        try:
            action()
            self._set_status(self.engine.lastStatus, bool(self.engine.statusError))
        except Exception as exc:
            self._set_status(exc, True)
        finally:
            self.setEnabled(True)
            self.refresh_mirrors()

