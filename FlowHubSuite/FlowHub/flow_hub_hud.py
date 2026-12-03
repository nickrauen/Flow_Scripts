# -*- coding: utf-8 -*-
"""
================================================================================
Flow Hub - Viewport HUD Launcher (Circular Badge)
Author: Nick Rauen (2026)
Contact: nicolaurauen@gmail.com | WhatsApp: +55 (47) 9.9775-5904
Category: Flow_Scripts
================================================================================
"""

import sys
import os

try:
    from PySide6 import QtWidgets, QtCore, QtGui
except ImportError:
    from PySide2 import QtWidgets, QtCore, QtGui

import flow_hub_core

_hud_instance = None


class FlowHubHUD(QtWidgets.QWidget):
    """
    Badge Circular Flutuante para a Viewport do 3ds Max.
    Permite arrastar livremente pela tela e clicar para abrir/fechar o Flow Hub.
    """
    def __init__(self, parent=None):
        super(FlowHubHUD, self).__init__(parent)

        self.setObjectName("FlowHubHUDWidget")
        self.setWindowFlags(
            QtCore.Qt.FramelessWindowHint |
            QtCore.Qt.WindowStaysOnTopHint |
            QtCore.Qt.Tool
        )
        self.setAttribute(QtCore.Qt.WA_TranslucentBackground, True)
        self.setAttribute(QtCore.Qt.WA_ShowWithoutActivating, True)

        self.size_px = 52
        self.setFixedSize(self.size_px, self.size_px)

        self._drag_pos = None
        self._is_dragging = False
        self._hovered = False

        self.config = flow_hub_core.load_config()
        self.restore_position()

        self.setToolTip("⚡ Flow Hub (Clique para abrir • Arraste para mover)")

    def restore_position(self):
        """Restaura a última posição salva do HUD na tela."""
        x = self.config.get("hud_pos_x", 120)
        y = self.config.get("hud_pos_y", 120)

        # Checa limites da tela
        screen = QtGui.QGuiApplication.primaryScreen()
        if screen:
            geom = screen.availableGeometry()
            x = max(geom.left() + 10, min(x, geom.right() - self.size_px - 10))
            y = max(geom.top() + 10, min(y, geom.bottom() - self.size_px - 10))

        self.move(x, y)

    def save_position(self):
        """Salva a posição atual do HUD no disco."""
        self.config["hud_pos_x"] = self.x()
        self.config["hud_pos_y"] = self.y()
        flow_hub_core.save_config(self.config)

    def reset_default_position(self):
        """Move o HUD para o canto superior direito da tela."""
        screen = QtGui.QGuiApplication.primaryScreen()
        if screen:
            geom = screen.availableGeometry()
            self.move(geom.right() - self.size_px - 40, geom.top() + 60)
            self.save_position()

    # =========================================================================
    # EVENTOS DE PINTURA & ESTILIZAÇÃO DO BADGE CIRCULAR
    # =========================================================================
    def paintEvent(self, event):
        painter = QtGui.QPainter(self)
        painter.setRenderHint(QtGui.QPainter.Antialiasing, True)
        painter.setRenderHint(QtGui.QPainter.SmoothPixmapTransform, True)

        rect = self.rect()
        center = rect.center()
        radius = (self.size_px / 2.0) - 2.5

        # 1. Sombra / Glow Externo
        if self._hovered:
            glow_color = QtGui.QColor(0, 210, 255, 90)
            painter.setBrush(QtCore.Qt.NoBrush)
            painter.setPen(QtGui.QPen(glow_color, 4.0))
            painter.drawEllipse(center, radius + 1, radius + 1)

        # 2. Fundo Gradiente Dark Glassmorphism
        gradient = QtGui.QLinearGradient(0, 0, self.size_px, self.size_px)
        if self._hovered:
            gradient.setColorAt(0.0, QtGui.QColor(36, 42, 56, 245))
            gradient.setColorAt(1.0, QtGui.QColor(20, 24, 32, 245))
        else:
            gradient.setColorAt(0.0, QtGui.QColor(28, 32, 42, 235))
            gradient.setColorAt(1.0, QtGui.QColor(16, 18, 24, 235))

        painter.setBrush(QtGui.QBrush(gradient))

        # 3. Borda Ciano
        border_color = QtGui.QColor(0, 210, 255, 220 if self._hovered else 150)
        border_width = 2.0 if self._hovered else 1.6
        painter.setPen(QtGui.QPen(border_color, border_width))
        painter.drawEllipse(center, radius, radius)

        # 4. Ícone estilizado 'F' (Flow Monogram)
        painter.setPen(QtCore.Qt.NoPen)

        # Haste vertical do F
        stem_color = QtGui.QColor(255, 255, 255, 240) if self._hovered else QtGui.QColor(230, 235, 245, 220)
        painter.setBrush(QtGui.QBrush(stem_color))
        painter.drawRoundedRect(QtCore.QRectF(17, 14, 4.5, 24), 2, 2)

        # Barra superior do F
        accent_color = QtGui.QColor(0, 210, 255, 255)
        painter.setBrush(QtGui.QBrush(accent_color))
        painter.drawRoundedRect(QtCore.QRectF(17, 14, 18, 4.5), 2, 2)

        # Barra central do F
        painter.drawRoundedRect(QtCore.QRectF(17, 24, 12, 4), 2, 2)

        # Ponto de energia neon (Glow node)
        pulse_color = QtGui.QColor(0, 210, 255, 255) if self._hovered else QtGui.QColor(0, 210, 255, 200)
        painter.setBrush(QtGui.QBrush(pulse_color))
        painter.drawEllipse(QtCore.QPointF(35, 16.2), 2.6, 2.6)

    def enterEvent(self, event):
        self._hovered = True
        self.setCursor(QtCore.Qt.PointingHandCursor)
        self.update()
        super(FlowHubHUD, self).enterEvent(event)

    def leaveEvent(self, event):
        self._hovered = False
        self.setCursor(QtCore.Qt.ArrowCursor)
        self.update()
        super(FlowHubHUD, self).leaveEvent(event)

    # =========================================================================
    # EVENTOS DE MOUSE: ARRASTAR & CLICAR
    # =========================================================================
    def mousePressEvent(self, event):
        if event.button() == QtCore.Qt.LeftButton:
            self._drag_pos = event.globalPos() - self.frameGeometry().topLeft()
            self._is_dragging = False
            event.accept()
        elif event.button() == QtCore.Qt.RightButton:
            self.show_context_menu(event.globalPos())
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() & QtCore.Qt.LeftButton and self._drag_pos is not None:
            self._is_dragging = True
            new_pos = event.globalPos() - self._drag_pos
            self.move(new_pos)
            event.accept()

    def mouseReleaseEvent(self, event):
        if event.button() == QtCore.Qt.LeftButton:
            if self._is_dragging:
                self.save_position()
                self._is_dragging = False
            else:
                self.toggle_hub()
            event.accept()

    def toggle_hub(self):
        """Abre ou fecha a janela principal do Flow Hub."""
        import flow_hub_ui
        flow_hub_ui.toggle_hub()

    def show_context_menu(self, global_pos):
        """Menu de contexto com botão direito no badge."""
        menu = QtWidgets.QMenu(self)
        menu.setStyleSheet("""
            QMenu {
                background-color: #1a1d24;
                color: #f0f3f8;
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 8px;
                padding: 6px;
                font-size: 12px;
            }
            QMenu::item {
                padding: 6px 20px;
                border-radius: 4px;
            }
            QMenu::item:selected {
                background-color: rgba(0, 210, 255, 0.2);
                color: #00d2ff;
            }
            QMenu::separator {
                height: 1px;
                background: rgba(255, 255, 255, 0.08);
                margin: 4px 6px;
            }
        """)

        act_open = menu.addAction("⚡ Abrir / Alternar Flow Hub")
        act_open.triggered.connect(self.toggle_hub)

        menu.addSeparator()

        act_reset = menu.addAction("📍 Posição Padrão (Canto Superior)")
        act_reset.triggered.connect(self.reset_default_position)

        act_hide = menu.addAction("👁️ Ocultar HUD")
        act_hide.triggered.connect(self.hide)

        menu.addSeparator()

        act_close = menu.addAction("❌ Fechar Flow Hub Completo")
        act_close.triggered.connect(self.close_all)

        menu.exec_(global_pos)

    def close_all(self):
        """Fecha o HUD e a janela principal."""
        import flow_hub_ui
        flow_hub_ui.close_hub()
        self.close()


def show_hud(parent=None):
    """Exibe o HUD da viewport (Singleton)."""
    global _hud_instance
    app = QtWidgets.QApplication.instance()
    if not app:
        app = QtWidgets.QApplication(sys.argv)

    if _hud_instance is None:
        if not parent:
            parent = flow_hub_core.get_max_main_window()
        _hud_instance = FlowHubHUD(parent=parent)

    _hud_instance.show()
    _hud_instance.raise_()
    return _hud_instance


def hide_hud():
    global _hud_instance
    if _hud_instance:
        _hud_instance.hide()


def get_hud():
    global _hud_instance
    return _hud_instance
