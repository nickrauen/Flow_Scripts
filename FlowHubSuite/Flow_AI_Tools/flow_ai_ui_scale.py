"""Apply the hub's scale to Qt logical dimensions and styles."""
from weakref import WeakKeyDictionary

from flow_ai_styles import scale_stylesheet

__version__ = SCRIPT_VERSION = "1.27.1"
SCALE_OPTIONS = ("auto", "100%", "125%", "150%", "175%", "200%")


def screen_scale(setting, screen):
    if setting in SCALE_OPTIONS[1:]:
        return int(setting[:-1]) / 100
    if screen is None:
        return 1
    # Qt already applies the monitor's device pixel ratio to widget sizes.
    device_scale = screen.devicePixelRatio()
    physical_width = screen.size().width() * device_scale
    if physical_width >= 2560:
        return max(1, 1.25 / device_scale)
    return 1.25 if device_scale == 1 and screen.logicalDotsPerInch() >= 120 else 1


class WidgetScale:
    def __init__(self):
        self.widgets = WeakKeyDictionary()
        self.layouts = WeakKeyDictionary()

    def apply(self, root, scale):
        try:
            from PySide6 import QtWidgets
        except ImportError:
            from PySide2 import QtWidgets
        widgets = [root, *root.findChildren(QtWidgets.QWidget)]
        for widget in widgets:
            if widget is not root and widget.window() is not root.window():
                continue
            if widget not in self.widgets:
                icon_size = widget.iconSize() if isinstance(widget, QtWidgets.QAbstractButton) else None
                self.widgets[widget] = (widget.minimumSize(), widget.maximumSize(), widget.styleSheet(), icon_size)
            minimum, maximum, style, icon = self.widgets[widget]
            widget.setMinimumSize(0, 0)
            widget.setMaximumSize(*(min(16777215, round(size * scale)) if size != 16777215 else size
                                    for size in (maximum.width(), maximum.height())))
            widget.setMinimumSize(round(minimum.width() * scale), round(minimum.height() * scale))
            if style and widget is not root:
                widget.setStyleSheet(scale_stylesheet(style, scale))
            if icon is not None and icon.isValid():
                widget.setIconSize(icon * scale)
            layout = QtWidgets.QWidget.layout(widget)
            if layout:
                self._layout(layout, scale)

    def _layout(self, layout, scale):
        if layout not in self.layouts:
            self.layouts[layout] = (layout.getContentsMargins(), layout.spacing())
        margins, spacing = self.layouts[layout]
        layout.setContentsMargins(*(round(value * scale) for value in margins))
        layout.setSpacing(round(spacing * scale) if spacing >= 0 else spacing)
        for index in range(layout.count()):
            child = layout.itemAt(index).layout()
            if child:
                self._layout(child, scale)


