"""Shared title bar for frameless Flow AI tool windows."""
from pathlib import Path

try:
    from PySide6 import QtCore, QtGui, QtWidgets
except ImportError:
    from PySide2 import QtCore, QtGui, QtWidgets

__version__ = SCRIPT_VERSION = "1.27.0"
ICONS = Path(__file__).resolve().parent / "icons"


class FloatingToolDialog(QtWidgets.QDialog):
    """Keep Return available to editors and lists in a modeless tool."""
    def showEvent(self, event):
        for button in self.findChildren(QtWidgets.QPushButton):
            if button.window() is self:
                button.setAutoDefault(False)
        super().showEvent(event)

    def keyPressEvent(self, event):
        if event.key() in (QtCore.Qt.Key_Return, QtCore.Qt.Key_Enter):
            event.accept()
            return
        super().keyPressEvent(event)


class FloatingHeader(QtWidgets.QFrame):
    def __init__(self, window, icon="flow_ai_logo.png", pin=True):
        super().__init__(window)
        self.setObjectName("HeaderFrame")
        self.window_icon = QtGui.QIcon(str(ICONS / icon))
        self.drag_offset = None
        self.dock_host = None

        row = QtWidgets.QHBoxLayout(self)
        row.setContentsMargins(8, 5, 8, 5)
        row.setSpacing(6)
        self.logo = QtWidgets.QLabel()
        self.logo.setFixedSize(22, 22)
        row.addWidget(self.logo)
        stack = QtWidgets.QVBoxLayout()
        stack.setSpacing(0)
        top = QtWidgets.QHBoxLayout()
        self.title = QtWidgets.QLabel(objectName="TitleLabel")
        self.badge = QtWidgets.QLabel(objectName="TopVersionBadge")
        self.badge.hide()
        top.addWidget(self.title)
        top.addWidget(self.badge)
        top.addStretch()
        stack.addLayout(top)
        self.subtitle = QtWidgets.QLabel(objectName="SubtitleLabel")
        stack.addWidget(self.subtitle)
        row.addLayout(stack, 1)

        self.pin = None
        if pin:
            self.pin = self._button(row, "pin.svg", "TopHelpBtn")
            self.pin.setCheckable(True)
            self.pin.toggled.connect(self._pin)
        self.close_button = self._button(row, "close.svg", "TopCloseBtn")
        self.close_button.clicked.connect(window.close)

    def _button(self, layout, filename, name):
        button = QtWidgets.QPushButton(objectName=name)
        button.setIcon(QtGui.QIcon(str(ICONS / filename)))
        button.setIconSize(QtCore.QSize(10, 10))
        button.setFixedSize(18, 18)
        button.setCursor(QtCore.Qt.PointingHandCursor)
        layout.addWidget(button)
        return button

    def refresh_icon(self):
        self.logo.setPixmap(self.window_icon.pixmap(self.logo.size()))

    def _pin(self, checked):
        window = self.window()
        position = window.pos()
        window.setWindowFlag(QtCore.Qt.WindowStaysOnTopHint, checked)
        window.move(position)
        window.show()

    def mousePressEvent(self, event):
        if event.button() == QtCore.Qt.LeftButton:
            point = event.globalPosition().toPoint() if hasattr(event, "globalPosition") else event.globalPos()
            window = self.window() if self.dock_host is None else self.dock_host
            self.drag_offset = point - window.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if self.drag_offset is not None and event.buttons() & QtCore.Qt.LeftButton:
            point = event.globalPosition().toPoint() if hasattr(event, "globalPosition") else event.globalPos()
            window = self.window() if self.dock_host is None else self.dock_host
            window.move(point - self.drag_offset)
            event.accept()

    def mouseReleaseEvent(self, event):
        self.drag_offset = None
        super().mouseReleaseEvent(event)


def docked_tool_rects(hub, tools, bounds, gap=4):
    """Find adjacent slots for (size, prefer_left) pairs in priority order."""
    def candidates(size, prefer_left, placed, fully_visible=True):
        width, height = size.width(), size.height()
        occupied = [hub, *placed]
        for horizontal in (True, False):
            edges = ((hub.right() + gap + 1, hub.left() - width - gap)
                     if horizontal else (hub.bottom() + gap + 1, hub.top() - height - gap))
            if horizontal and prefer_left:
                edges = edges[::-1]
            start = hub.top() if horizontal else hub.left()
            low = bounds.top() if horizontal else bounds.left()
            high = bounds.bottom() - height + 1 if horizontal else bounds.right() - width + 1
            start = max(low, min(start, high))
            offsets = {start, low, high}
            for rect in occupied:
                if horizontal:
                    offsets.update((rect.bottom() + gap + 1, rect.top() - height - gap))
                else:
                    offsets.update((rect.right() + gap + 1, rect.left() - width - gap))
            for edge in edges:
                for offset in sorted(offsets, key=lambda value: (abs(value - start), value)):
                    x, y = (edge, offset) if horizontal else (offset, edge)
                    candidate = QtCore.QRect(x, y, width, height)
                    if fully_visible and not bounds.contains(candidate):
                        continue
                    if not any(candidate.intersects(rect) for rect in occupied):
                        yield candidate

    def place(index, placed):
        if index == len(tools):
            return placed
        for candidate in candidates(*tools[index], placed):
            result = place(index + 1, [*placed, candidate])
            if result is not None:
                return result
        return None

    result = place(0, [])
    if result is not None:
        return result

    # With insufficient desktop space, keep every tool separate. Reserve
    # the visible slots for tools that fit before extending the dock.
    placed = []
    for size, prefer_left in tools:
        occupied = [rect for rect in placed if rect is not None]
        placed.append(next(candidates(size, prefer_left, occupied), None))
    occupied = [hub, *(rect for rect in placed if rect is not None)]
    for index, (size, prefer_left) in enumerate(tools):
        if placed[index] is not None:
            continue

        # Prefer a partially visible slot that still exposes the title bar.
        options = candidates(size, prefer_left, [rect for rect in occupied if rect != hub], fully_visible=False)

        def visible_area(rect):
            title = QtCore.QRect(rect.x(), rect.y(), rect.width(), min(rect.height(), 28))
            visible = rect.intersected(bounds)
            return (title.intersected(bounds).width() if bounds.contains(title.topLeft()) else 0,
                    visible.width() * visible.height())

        best = max(options, key=visible_area, default=None)
        if best is not None and visible_area(best)[0] > 0:
            placed[index] = best
            occupied.append(best)
        else:
            x = (min(rect.left() for rect in occupied) - size.width() - gap if prefer_left
                 else max(rect.right() for rect in occupied) + gap + 1)
            y = max(bounds.top(), min(hub.top(), bounds.bottom() - size.height() + 1))
            placed[index] = QtCore.QRect(QtCore.QPoint(x, y), size)
            occupied.append(placed[index])
    return placed
