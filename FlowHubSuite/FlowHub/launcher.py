# -*- coding: utf-8 -*-
"""
================================================================================
Flow Hub - Master Launcher
Author: Nick Rauen (2026)
Contact: nicolaurauen@gmail.com | WhatsApp: +55 (47) 9.9775-5904
Category: Flow_Scripts
================================================================================
"""

import sys
import os
import importlib

current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

try:
    from PySide6 import QtWidgets, QtCore
except ImportError:
    try:
        from PySide2 import QtWidgets, QtCore
    except ImportError:
        pass

import flow_hub_core
import flow_hub_hud
import flow_hub_ui

importlib.reload(flow_hub_core)
importlib.reload(flow_hub_hud)
importlib.reload(flow_hub_ui)


def launch(show_dashboard=True, show_hud_badge=False):
    """
    Inicializa o Flow Hub.
    - Abre o Dashboard principal da suíte.
    - HUD flutuante desativado por padrão (substituído pelo botão oficial da toolbar do 3ds Max).
    """
    app = QtWidgets.QApplication.instance()
    created_app = False
    if not app:
        app = QtWidgets.QApplication(sys.argv)
        created_app = True

    # 1. Inicia o HUD circular flutuante (somente se explicitamente solicitado)
    hud = None
    if show_hud_badge:
        hud = flow_hub_hud.show_hud()

    # 2. Abre o Dashboard principal
    hub_window = None
    if show_dashboard:
        hub_window = flow_hub_ui.show_hub()

    print("[FlowHub] Suíte Flow Hub carregada com sucesso!")

    if created_app:
        sys.exit(app.exec_())

    return hub_window, hud


if __name__ == "__main__":
    launch(show_dashboard=True, show_hud_badge=False)
