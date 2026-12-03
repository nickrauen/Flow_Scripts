"""Compact floating camera settings for the Flow AI Tools."""
try:
    from PySide6 import QtCore, QtGui, QtWidgets
except ImportError:
    from PySide2 import QtCore, QtGui, QtWidgets

import pymxs

from flow_ai_camera_bridge import CameraParameters, pick_face, rt
from flow_ai_floating_header import FloatingHeader, FloatingToolDialog, ICONS
from flow_ai_spinbox import ScrubDoubleSpinBox
from flow_ai_styles import get_stylesheet
from flow_ai_ui_scale import WidgetScale

__version__ = SCRIPT_VERSION = "1.37.0"


TIPS = {
    "focal": ("Distância focal em milímetros.", "Focal length in millimeters.", "Distancia focal en milímetros."),
    "aperture": ("Abertura da lente (número f).", "Lens aperture (f-number).", "Apertura del objetivo (número f)."),
    "motion": ("Controla o desfoque de movimento da geometria no render.",
               "Controls geometry motion blur in the render.",
               "Controla el desenfoque de movimiento de la geometría en el render."),
    "dof": ("Ativa a profundidade de campo.", "Enables depth of field.", "Activa la profundidad de campo."),
    "override": ("Define o foco independentemente do alvo da câmera.",
                 "Sets focus independently of the camera target.",
                 "Define el enfoque independientemente del objetivo de la cámara."),
    "value": ("Define o foco por distância.", "Sets focus by distance.", "Define el enfoque por distancia."),
    "object": ("Vincula o foco a um objeto.", "Links focus to an object.", "Vincula el enfoque a un objeto."),
    "distance": ("Distância de foco em centímetros.", "Focus distance in centimeters.", "Distancia de enfoque en centímetros."),
    "focus_name": ("Objeto de foco da câmera.", "Camera focus object.", "Objeto de enfoque de la cámara."),
    "pick": ("Escolha na viewport o objeto que deve ficar em foco.",
             "Pick the focus object in the viewport.", "Elige en el visor el objeto de enfoque."),
    "tilt_v": ("Corrige a convergência vertical.", "Corrects vertical convergence.", "Corrige la convergencia vertical."),
    "tilt_h": ("Corrige a convergência horizontal.", "Corrects horizontal convergence.", "Corrige la convergencia horizontal."),
    "shift_v": ("Desloca o enquadramento na vertical.", "Shifts the framing vertically.", "Desplaza el encuadre en vertical."),
    "shift_h": ("Desloca o enquadramento na horizontal.", "Shifts the framing horizontally.", "Desplaza el encuadre en horizontal."),
    "clip": ("Ativa os planos de recorte.", "Enables the clipping planes.", "Activa los planos de recorte."),
    "near": ("Distância do recorte próximo em centímetros.", "Near clipping distance in centimeters.",
             "Distancia del recorte cercano en centímetros."),
    "face": ("Clique numa face para ativar o recorte 1 cm atrás dela.",
             "Pick a face to enable clipping 1 cm behind it.",
             "Elige una cara para activar el recorte 1 cm detrás de ella."),
    "visibility": ("Ativa a lista de inclusão ou exclusão no render desta câmera Corona.",
                   "Enables the include or exclude list in this Corona camera's render.",
                   "Activa la lista de inclusión o exclusión en el render de esta cámara Corona."),
    "visibility_list": ("Edita os objetos e o modo de inclusão ou exclusão.",
                        "Edits the objects and the inclusion or exclusion mode.",
                        "Edita los objetos y el modo de inclusión o exclusión."),
    "visibility_add": ("Adiciona os objetos selecionados na cena.", "Adds selected scene objects.",
                       "Añade los objetos seleccionados en la escena."),
    "visibility_mode": ("Escolha se a lista inclui ou exclui objetos do render.",
                        "Choose whether the list includes or excludes objects from the render.",
                        "Elige si la lista incluye o excluye objetos del render."),
    "visibility_remove": ("Remove os itens selecionados da lista.", "Removes selected entries from the list.",
                          "Quita los elementos seleccionados de la lista."),
    "refresh": ("Relê os ajustes da câmera selecionada.", "Reloads the selected camera's settings.",
                "Vuelve a leer los ajustes de la cámara seleccionada."),
    "close": ("Fecha os ajustes de câmera.", "Closes Camera Settings.", "Cierra los ajustes de cámara."),
}


class ResetSpinBox(ScrubDoubleSpinBox):
    reset_requested = QtCore.Signal()

    def mousePressEvent(self, event):
        if event.button() == QtCore.Qt.RightButton and self._arrow_at(event.pos()):
            event.accept()
            self.reset_requested.emit()
            return
        super().mousePressEvent(event)

    def contextMenuEvent(self, event):
        if self._arrow_at(event.pos()):
            event.accept()
            return
        super().contextMenuEvent(event)


class CameraSettings(FloatingToolDialog):
    def __init__(self, hub, toggle_class):
        super().__init__(hub.parentWidget(), QtCore.Qt.Tool | QtCore.Qt.FramelessWindowHint)
        self.hub = hub
        self.setObjectName("MainHubWindow")
        self.setFixedWidth(225)
        self.camera = None
        self.params = None
        self.scale = WidgetScale()
        self.fields = {}
        self.labels = []
        self.tooltips = {}
        self.toggles = []
        self.toggle_class = toggle_class
        self.loading = False
        self.object_mode = False

        self.layout_root = QtWidgets.QVBoxLayout(self)
        self.layout_root.setContentsMargins(0, 0, 0, 0)
        self.layout_root.setSpacing(0)
        self.header = FloatingHeader(self, "camera_view.svg", pin=False)
        self.header.title.setObjectName("CameraSettingsTitle")
        self.refresh_button = self.header._button(self.header.layout(), "refresh.svg", "TopHelpBtn")
        self.header.layout().insertWidget(self.header.layout().count() - 2, self.refresh_button)
        self.refresh_button.clicked.connect(self.refresh)
        self.tooltips[self.refresh_button] = "refresh"
        self.tooltips[self.header.close_button] = "close"
        self.layout_root.addWidget(self.header)

        self.body = QtWidgets.QWidget()
        self.body_layout = QtWidgets.QVBoxLayout(self.body)
        self.body_layout.setContentsMargins(7, 7, 7, 7)
        self.body_layout.setSpacing(5)
        self.layout_root.addWidget(self.body)

        lens = self._group()
        self._numbers(lens, (("focal", ("Focal mm",) * 3), ("aperture", ("F-Stop",) * 3)), 0.1, 10000, 0.1)
        self._toggle(self._group(), "motion", ("Desfoque de movimento", "Motion Blur (Geom.)", "Desenfoque de movimiento"))

        dof = self._group()
        self._toggle(dof, "dof", ("Ativar DOF", "DOF Enable", "Activar DOF"))
        self._toggle(dof, "override", ("Sobrescrever foco", "Override Focus", "Anular enfoque"))
        mode = self._row(dof)
        self.mode_buttons = QtWidgets.QButtonGroup(self)
        for object_mode, labels in enumerate((("Valor", "Value", "Valor"), ("Objeto", "Object", "Objeto"))):
            button = self._button(mode, labels, lambda selected=bool(object_mode): self._set_mode(selected))
            button.setObjectName("SubTabPillBtn")
            button.setCheckable(True)
            self.mode_buttons.addButton(button, object_mode)
            self.tooltips[button] = "object" if object_mode else "value"

        self.value_row = QtWidgets.QWidget()
        value_layout = QtWidgets.QVBoxLayout(self.value_row)
        value_layout.setContentsMargins(0, 0, 0, 0)
        dof.addWidget(self.value_row)
        self._numbers(value_layout, (("distance", ("Dist. (cm)",) * 3),), 0, 1e9, 1)
        self.object_row = QtWidgets.QWidget()
        object_layout = QtWidgets.QHBoxLayout(self.object_row)
        object_layout.setContentsMargins(0, 0, 0, 0)
        object_layout.setSpacing(4)
        self.focus_display = QtWidgets.QLineEdit()
        self.focus_display.setReadOnly(True)
        self.tooltips[self.focus_display] = "focus_name"
        object_layout.addWidget(self.focus_display, 1)
        self.pick_object = self._button(object_layout, ("Escolher", "Pick", "Elegir"), self._pick_object)
        self.tooltips[self.pick_object] = "pick"
        dof.addWidget(self.object_row)

        correction = QtWidgets.QGridLayout()
        correction.setSpacing(4)
        self._group().addLayout(correction)
        for column, axis in enumerate(("Vertical", "Horizontal"), start=1):
            label = self._label((axis,) * 3)
            correction.addWidget(label, 0, column, QtCore.Qt.AlignHCenter)
            correction.setColumnStretch(column, 1)
        for row, control in enumerate(("Tilt", "Shift"), start=1):
            correction.addWidget(self._label((control,) * 3), row, 0)
            for column, axis in enumerate(("v", "h"), start=1):
                field = self._number(f"{control.lower()}_{axis}", -100, 100, 0.01)
                correction.addWidget(field, row, column)

        clipping = self._group()
        self._toggle(clipping, "clip", ("Recorte", "Clipping", "Recorte"))
        near_row = self._numbers(clipping, (("near", ("Rec. (cm)", "Near (cm)", "Rec. (cm)")),), 0, 1e9, 1)
        self.face = self._button(near_row, ("Face", "Face", "Cara"), self._pick_face)
        self.face.setIcon(QtGui.QIcon(str(ICONS / "pick_face.svg")))
        self.face.setIconSize(QtCore.QSize(12, 12))
        self.tooltips[self.face] = "face"
        self._create_visibility_group()
        self.status = QtWidgets.QLabel(wordWrap=True)
        self.status.setStyleSheet("color: #F87171;")
        self.body_layout.addWidget(self.status)
        self.status.hide()

    def _create_visibility_group(self):
        visibility = self._group()
        self.visibility_group = visibility.parentWidget()
        row = self._row(visibility)
        row.addWidget(self._label(("Visibilidade de objetos", "Object Visibility", "Visibilidad de objetos")), 1)
        self.visibility_toggle = self.toggle_class()
        self.toggles.append(self.visibility_toggle)
        row.addWidget(self.visibility_toggle)
        self.visibility_toggle.toggled.connect(self._set_visibility_enabled)
        self.tooltips[self.visibility_toggle] = "visibility"
        list_row = self._row(visibility)
        self.visibility_list = QtWidgets.QPushButton()
        self.visibility_list.clicked.connect(self._edit_visibility_list)
        list_row.addWidget(self.visibility_list, 1)
        self.visibility_add = self._button(list_row, ("+",) * 3, self._add_visibility_selection)
        self.visibility_add.setFixedWidth(24)
        self.tooltips[self.visibility_list] = "visibility_list"
        self.tooltips[self.visibility_add] = "visibility_add"
        self.visibility_group.hide()

    def _group(self):
        frame = QtWidgets.QFrame(objectName="CameraSettingsGroup")
        layout = QtWidgets.QVBoxLayout(frame)
        layout.setContentsMargins(5, 4, 5, 4)
        layout.setSpacing(4)
        self.body_layout.addWidget(frame)
        return layout

    def _row(self, layout):
        row = QtWidgets.QHBoxLayout()
        row.setSpacing(4)
        layout.addLayout(row)
        return row

    def _numbers(self, layout, specs, minimum, maximum, step):
        row = self._row(layout)
        for key, texts in specs:
            row.addWidget(self._label(texts))
            row.addWidget(self._number(key, minimum, maximum, step), 1)
        return row

    def _label(self, texts):
        label = QtWidgets.QLabel()
        self.labels.append((label, texts))
        return label

    def _number(self, key, minimum, maximum, step):
        field = ResetSpinBox(step)
        field.setDecimals(2)
        field.setRange(minimum, maximum)
        field.setSingleStep(step)
        field.setKeyboardTracking(False)
        field.setMinimumWidth(46)
        field.setSizePolicy(QtWidgets.QSizePolicy.Ignored, QtWidgets.QSizePolicy.Fixed)
        field.valueChanged.connect(lambda value: self._edit(key, value))
        field.reset_requested.connect(lambda: self._apply(lambda: self.params.reset_number(key)))
        self.tooltips[field] = key
        self.fields[key] = field
        return field

    def _toggle(self, layout, key, texts):
        row = self._row(layout)
        label = QtWidgets.QLabel()
        self.labels.append((label, texts))
        row.addWidget(label, 1)
        toggle = self.toggle_class()
        self.toggles.append(toggle)
        self.tooltips[toggle] = key
        self.fields[key] = toggle
        toggle.toggled.connect(lambda checked: self._edit(key, checked))
        row.addWidget(toggle)

    def _button(self, row, texts, action):
        button = QtWidgets.QPushButton()
        self.labels.append((button, texts))
        button.clicked.connect(lambda _: action())
        row.addWidget(button)
        return button

    def _text(self, pt, en, es):
        return {"pt": pt, "en": en, "es": es}[self.hub.current_lang]

    def update_appearance(self):
        theme = self.hub.current_theme
        scale = self.hub.ui_scale
        self.setStyleSheet(get_stylesheet(theme, scale))
        self.scale.apply(self, scale)
        for toggle in self.toggles:
            toggle.ui_scale = scale
            toggle.theme = theme
            toggle.updateGeometry()
        self.header.refresh_icon()
        self.header.title.setText(self._text("AJUSTES CÂM.", "CAM SETTINGS", "AJUSTES CÁM."))
        reset_tip = self._text("Clique direito nas setas para restaurar o valor padrão.",
                               "Right-click either arrow to restore the default.",
                               "Haz clic derecho en una flecha para restaurar el valor predeterminado.")
        for widget, key in self.tooltips.items():
            tip = self._text(*TIPS[key])
            widget.setAccessibleName(tip)
            widget.setToolTip(f"{tip} {reset_tip}" if isinstance(widget, ResetSpinBox) else tip)
        for widget, labels in self.labels:
            widget.setText(self._text(*labels))
        self._update_visibility()
        self.adjustSize()

    def set_camera(self, camera):
        self.camera = camera
        self.params = CameraParameters(camera)
        self.object_mode = bool(self.params.fields and self.params.object_mode())
        self.refresh()

    def refresh(self):
        self.loading = True
        try:
            self.status.hide()
            valid = rt.isValidNode(self.camera)
            name = str(self.camera.name) if valid else ""
            subtitle = self.header.subtitle
            subtitle.setText(subtitle.fontMetrics().elidedText(name, QtCore.Qt.ElideRight,
                                                               round(145 * self.hub.ui_scale)))
            subtitle.setToolTip(name)
            available = valid and bool(self.params and self.params.fields)
            self.body.setEnabled(available)
            if available:
                for key, widget in self.fields.items():
                    value = self.params.get(key)
                    if isinstance(widget, QtWidgets.QDoubleSpinBox):
                        widget.setValue(float(value))
                    else:
                        widget.setChecked(bool(value))
                self._update_focus()
            self._update_visibility()
            self.adjustSize()
            if not available:
                self._message(self._text("Selecione uma câmera compatível.", "Select a supported camera.",
                                         "Selecciona una cámara compatible."))
        finally:
            self.loading = False

    def _update_focus(self):
        if self.params.kind == "coronacam" or self.params.focus_object() is not None:
            self.object_mode = self.params.object_mode()
        self.mode_buttons.button(int(self.object_mode)).setChecked(True)
        self.value_row.setVisible(not self.object_mode)
        self.object_row.setVisible(self.object_mode)
        node = self.params.focus_object()
        self.focus_display.setText(str(node.name) if rt.isValidNode(node) else "")
        enabled = bool(self.params.get("override")) and bool(self.params.get("dof"))
        for button in self.mode_buttons.buttons():
            button.setEnabled(enabled)
        self.value_row.setEnabled(enabled)
        self.object_row.setEnabled(enabled)
        self.fields["override"].setEnabled(bool(self.params.get("dof")))
        self.adjustSize()

    def _update_visibility(self):
        available = bool(self.params and rt.isValidNode(self.camera) and self.params.supports_visibility)
        self.visibility_group.setVisible(available)
        if not available:
            return
        enabled = bool(self.camera.overrideVisibility)
        old_state = self.visibility_toggle.blockSignals(True)
        self.visibility_toggle.setChecked(enabled)
        self.visibility_toggle.blockSignals(old_state)
        self.visibility_list.setEnabled(enabled)
        self.visibility_add.setEnabled(enabled)
        count = len(self.params.visibility_nodes())
        if self.camera.excludeListIncludeMod:
            text = self._text("{n} objeto(s) incluído(s)…", "{n} object(s) included…", "{n} objeto(s) incluido(s)…")
        else:
            text = self._text("{n} objeto(s) excluído(s)…", "{n} object(s) excluded…", "{n} objeto(s) excluido(s)…")
        self.visibility_list.setText(text.format(n=count))

    def _set_visibility_enabled(self, enabled):
        self._apply(lambda: setattr(self.camera, "overrideVisibility", enabled))

    def _add_visibility_selection(self):
        current = self.params.visibility_nodes()
        nodes = self.params.add_visibility_selection(current)
        if len(nodes) != len(current):
            self._apply(lambda: self.params.set_visibility_nodes(nodes))

    def _edit_visibility_list(self):
        params = self.params
        dialog = QtWidgets.QDialog(self)
        dialog.setWindowTitle(self._text("Visibilidade de objetos", "Object Visibility", "Visibilidad de objetos"))
        dialog.resize(round(290 * self.hub.ui_scale), round(310 * self.hub.ui_scale))
        layout = QtWidgets.QVBoxLayout(dialog)
        mode = QtWidgets.QComboBox()
        mode.addItem(self._text("Excluir", "Exclude", "Excluir"))
        mode.addItem(self._text("Incluir", "Include", "Incluir"))
        mode.setCurrentIndex(int(params.camera.excludeListIncludeMod))
        mode.setToolTip(self._text(*TIPS["visibility_mode"]))
        layout.addWidget(mode)
        objects = QtWidgets.QListWidget()
        objects.setSelectionMode(QtWidgets.QAbstractItemView.ExtendedSelection)
        layout.addWidget(objects, 1)
        nodes = params.visibility_nodes()

        def populate():
            objects.clear()
            for node in nodes:
                objects.addItem(str(node.name) if rt.isValidNode(node) else "")

        def add_selected():
            nodes[:] = params.add_visibility_selection(nodes)
            populate()

        def remove_selected():
            for index in sorted((objects.row(item) for item in objects.selectedItems()), reverse=True):
                del nodes[index]
                objects.takeItem(index)

        actions = self._row(layout)
        for labels, action, key in (
            (("Adicionar seleção", "Add Selection", "Añadir selección"), add_selected, "visibility_add"),
            (("Remover", "Remove", "Quitar"), remove_selected, "visibility_remove"),
        ):
            button = QtWidgets.QPushButton(self._text(*labels))
            button.clicked.connect(action)
            button.setToolTip(self._text(*TIPS[key]))
            actions.addWidget(button)
        populate()

        confirm = QtWidgets.QDialogButtonBox()
        confirm.addButton(self._text("Aplicar", "Apply", "Aplicar"), QtWidgets.QDialogButtonBox.AcceptRole)
        confirm.addButton(self._text("Cancelar", "Cancel", "Cancelar"), QtWidgets.QDialogButtonBox.RejectRole)
        confirm.accepted.connect(dialog.accept)
        confirm.rejected.connect(dialog.reject)
        layout.addWidget(confirm)

        def commit():
            params.set_visibility_nodes(nodes)
            params.camera.excludeListIncludeMod = bool(mode.currentIndex())

        try:
            result = dialog.exec() if hasattr(dialog, "exec") else dialog.exec_()
            if result == QtWidgets.QDialog.Accepted and self.camera == params.camera:
                self._apply(commit)
        finally:
            dialog.deleteLater()

    def _message(self, text):
        self.status.setText(str(text))
        self.status.show()
        self.adjustSize()

    def _apply(self, action):
        if not rt.isValidNode(self.camera):
            self.refresh()
            return
        error = None
        # pymxs rolls back and suppresses exceptions inside undo blocks by design.
        with pymxs.undo(True, "Flow AI Tools: Camera Settings"):
            try:
                action()
            except Exception as exc:
                error = str(exc)
                raise
        rt.redrawViews()
        self.refresh()
        if error:
            self._message(error)

    def _edit(self, key, value):
        if not self.loading and self.params:
            self._apply(lambda: self.params.set(key, value))

    def _set_mode(self, object_mode):
        self.object_mode = object_mode
        self._apply(lambda: self.params.set_focus_mode(object_mode))

    def _pick_object(self):
        node = rt.pickObject(message=self._text("Clique no objeto de foco.", "Pick a focus object.",
                                              "Elige un objeto de enfoque."))
        if rt.isValidNode(node):
            self._apply(lambda: self.params.set_focus_object(node))

    def _pick_face(self):
        try:
            point = pick_face(self._text("Clique em uma face na viewport.", "Pick a face in the viewport.",
                                         "Elige una cara en el visor."))
            if str(point) == "miss":
                self._message(self._text("Nenhuma face encontrada.", "No face found.", "No se encontró una cara."))
            elif point is not None and str(point) != "cancel":
                self._apply(lambda: self.params.set_near_from_face(point))
        except Exception as exc:
            self._message(exc)

