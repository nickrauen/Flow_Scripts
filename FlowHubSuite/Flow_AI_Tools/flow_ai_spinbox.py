"""Vertical scrubbing for the Flow AI numeric fields."""
try:
    from PySide6 import QtCore, QtWidgets
except ImportError:
    from PySide2 import QtCore, QtWidgets


class SpinScrub:
    def __init__(self, units_per_pixel, parent=None, *, default=None):
        super().__init__(parent)
        self._units_per_pixel = units_per_pixel
        self._default = default
        self._arrow_press = None
        self._scrubbing = False

    def keyPressEvent(self, event):
        super().keyPressEvent(event)
        if event.key() in (QtCore.Qt.Key_Return, QtCore.Qt.Key_Enter):
            event.accept()

    def _arrow_at(self, position):
        option = QtWidgets.QStyleOptionSpinBox()
        self.initStyleOption(option)
        style = QtWidgets.QStyle
        for part, direction in ((style.SC_SpinBoxUp, 1), (style.SC_SpinBoxDown, -1)):
            if self.style().subControlRect(style.CC_SpinBox, option, part, self).contains(position):
                return direction
        return 0

    def mousePressEvent(self, event):
        if not self.isReadOnly():
            direction = self._arrow_at(event.pos())
            if direction and event.button() == QtCore.Qt.RightButton and self._default is not None:
                self.setValue(self._default)
                event.accept()
                return
            if direction and event.button() == QtCore.Qt.LeftButton:
                self.interpretText()
                sensitivity = self._units_per_pixel
                if callable(sensitivity):
                    sensitivity = sensitivity()
                self._arrow_press = (event.globalPos().y(), self.value(), direction, sensitivity)
                self.grabMouse()
                self._scrubbing = False
                event.accept()
                return
        super().mousePressEvent(event)

    def hideEvent(self, event):
        if self._arrow_press is not None:
            self._arrow_press = None
            self._scrubbing = False
            self.releaseMouse()
        super().hideEvent(event)

    def contextMenuEvent(self, event):
        if self._default is not None and self._arrow_at(event.pos()):
            event.accept()
            return
        super().contextMenuEvent(event)

    def _update_scrub(self, event):
        start_y, start_value, _, sensitivity = self._arrow_press
        delta = start_y - event.globalPos().y()
        self._scrubbing = self._scrubbing or abs(delta) >= 3
        if self._scrubbing:
            travel = delta
            if event.modifiers() & QtCore.Qt.ShiftModifier:
                travel *= 0.1
            else:
                # Keep short movements precise and cover more ground on long drags.
                travel *= 1 + min(abs(delta) / 60, 3)
            value = start_value + travel * sensitivity
            value = max(self.minimum(), min(value, self.maximum()))
            self.setValue(round(value) if isinstance(self, QtWidgets.QSpinBox) else value)

    def mouseMoveEvent(self, event):
        if self._arrow_press is None:
            super().mouseMoveEvent(event)
            return
        self._update_scrub(event)
        event.accept()

    def mouseReleaseEvent(self, event):
        if self._arrow_press is None or event.button() != QtCore.Qt.LeftButton:
            super().mouseReleaseEvent(event)
            return
        self._update_scrub(event)
        _, _, direction, _ = self._arrow_press
        self._arrow_press = None
        self.releaseMouse()
        if not self._scrubbing and self._arrow_at(event.pos()) == direction:
            self.stepBy(direction)
        self._scrubbing = False
        event.accept()


class ScrubDoubleSpinBox(SpinScrub, QtWidgets.QDoubleSpinBox):
    pass


class ScrubSpinBox(SpinScrub, QtWidgets.QSpinBox):
    pass
