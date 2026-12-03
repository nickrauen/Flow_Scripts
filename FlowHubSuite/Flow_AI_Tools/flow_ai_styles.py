import os
import re
# -*- coding: utf-8 -*-
"""
================================================================================
Script:       flow_ai_styles.py
Version:      1.29.0
Last Updated: 2026-11-25
Description:  Official Brand Design System & Stylesheet (Dark & Light)
================================================================================
"""
__version__ = "1.29.0"
SCRIPT_VERSION = "1.29.0"

def scale_stylesheet(stylesheet, ui_scale):
    return re.sub(r"(\d+(?:\.\d+)?)px", lambda match: f"{max(1, round(float(match[1]) * ui_scale))}px"
                  if float(match[1]) else "0px", stylesheet)


def get_stylesheet(theme="dark", ui_scale=1.0):
    """
    Retorna o QSS oficial Flow Theme v2.0 com fontes perfeitamente anti-aliased e dimensões compactas:
    - Botões em formato pílula autêntico (border-radius = height / 2) com suporte nativo ao Qt/PySide.
    - Badges de versão no topo e rodapé.
    - Suporte completo a temas Dark (#0c0c0e Ink) e Light (#f3f1ea Paper).
    - One Accent: Teal #3FB8AF oficial.
    """
    is_dark = (theme == "dark")
    if is_dark:
        accent = "#3FB8AF"          # Flow Theme v2.0 Teal Minimal (Dark)
        accent_hover = "{accent_hover}"
        accent_pressed = "{accent_pressed}"
        accent_text = "#0F1113"
        accent_faint = "rgba(63, 184, 175, 0.14)"
        accent_faint_soft = "rgba(63, 184, 175, 0.08)"
        accent_border = "rgba(63, 184, 175, 0.40)"
        bg = "#0F1113"              # Flow Dark Main
        bg_surface = "#1C2024"      # Flow Dark Surface
        bg_card = "#16191D"         # Flow Dark Surface Alt
        bg_hover = "#23282E"
        text = "#E6E8EA"            # Flow Text Primary
        text_soft = "#CBD5E1"       # Flow Text Soft
        text_muted = "#8B9399"      # Flow Text Muted
        line = "rgba(255, 255, 255, 0.09)"
        line_hover = "rgba(255, 255, 255, 0.22)"
        input_bg = "#16191D"
        input_border = "#262A30"
    else:
        accent = "#2FA098"          # Flow Theme v2.0 Teal Minimal (Light)
        accent_hover = "#278A83"
        accent_pressed = "#1F6E68"
        accent_text = "#ffffff"
        accent_faint = "rgba(47, 160, 152, 0.10)"
        accent_faint_soft = "rgba(47, 160, 152, 0.06)"
        accent_border = "rgba(47, 160, 152, 0.35)"
        bg = "#F4F6F8"              # Flow Light Main
        bg_surface = "#EAECEF"      # Flow Light Surface Alt
        bg_card = "#FFFFFF"         # Flow Light Surface
        bg_hover = "#E2E6EB"
        text = "#111827"            # Flow Light Text Primary
        text_soft = "#374151"       # Flow Light Text Soft
        text_muted = "#6B7280"      # Flow Light Text Muted
        line = "rgba(0, 0, 0, 0.11)"
        line_hover = "rgba(0, 0, 0, 0.26)"
        input_bg = "#FFFFFF"
        input_border = "#CBD5E1"

    icons_dir = os.path.join(os.path.dirname(__file__), "icons").replace("\\", "/")
    check_icon = f"{icons_dir}/check_white.png"

    qss = f"""
    /* =========================================================================
       FLOW THEME v2.0 VISUAL SYSTEM - {theme.upper()} THEME (ROUNDED PILL SYSTEM)
       ========================================================================= */

    QWidget {{
        background-color: {bg};
        color: {text};
        font-family: "Segoe UI", Arial, sans-serif;
        font-size: 10px;
    }}

    #MainHubWindow {{
        background-color: {bg};
        border: 1px solid {line};
    }}

    /* Top Bar Header */
    #HeaderFrame {{
        background-color: {bg};
        border-bottom: 1px solid {line};
        padding: 5px 8px;
    }}

    #TitleLabel {{
        font-family: "Segoe UI Semibold", "Segoe UI", Arial, sans-serif;
        font-size: 11.5px;
        font-weight: 700;
        color: {text};
        letter-spacing: 0.05em;
    }}

    #SubtitleLabel {{
        font-family: "Segoe UI", Arial, sans-serif;
        font-size: 8.5px;
        color: {accent};
        font-weight: 700;
        letter-spacing: 0.12em;
        text-transform: uppercase;
    }}

    /* Badge de Versão no Topo */
    #TopVersionBadge, .TopVersionBadge {{
        background-color: {accent_faint};
        border: 1px solid {accent_border};
        border-radius: 7px;
        color: {accent};
        font-family: "Segoe UI Semibold", "Segoe UI", Arial, sans-serif;
        font-size: 8px;
        font-weight: 700;
        padding: 0px 5px;
        min-height: 14px;
        max-height: 14px;
    }}

    /* Theme & Language Pills (Pílulas 18px / Raio 9px) */
    .TopPillBtn {{
        background-color: transparent;
        border: 1px solid {line};
        border-radius: 9px;
        color: {text_muted};
        padding: 0px 6px;
        font-size: 9px;
        font-weight: 600;
        min-height: 18px;
        max-height: 18px;
    }}

    .TopPillBtn:hover {{
        border-color: {accent};
        color: {accent};
    }}

    .TopPillBtn:checked {{
        background-color: {accent};
        border-color: {accent};
        color: {accent_text};
    }}

    /* Accordion Section - Cartões Arredondados Modernos */
    #AccordionHeader {{
        background-color: {bg_surface};
        border: 1px solid {line};
        border-radius: 6px;
        padding: 0px 6px;
        min-height: 28px;
        max-height: 28px;
    }}

    #AccordionHeader:hover {{
        border-color: rgba(63, 184, 175, 0.45);
        background-color: {bg_hover};
    }}

    #AccordionHeader:checked {{
        background-color: {bg_hover};
        border: 1px solid rgba(63, 184, 175, 0.35);
        border-bottom: 1px solid rgba(63, 184, 175, 0.15);
        border-radius: 6px 6px 0px 0px;
    }}

    #AccordionChevron {{
        color: {accent};
        font-size: 8px;
        font-weight: 800;
        background: transparent;
        border: none;
        min-width: 8px;
        max-width: 8px;
    }}

    #AccordionIcon {{
        background: transparent;
        border: none;
    }}

    #AccordionTitle {{
        color: {text};
        font-family: "Segoe UI", Arial, sans-serif;
        font-size: 9.5px;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        background: transparent;
        border: none;
    }}

    #AccordionBody, #AccordionContent {{
        background-color: {bg_card};
        border: 1px solid rgba(63, 184, 175, 0.35);
        border-top: none;
        border-radius: 0px 0px 6px 6px;
        padding: 6px 7px;
    }}

    /* Eyebrow Label */
    .EyebrowLabel {{
        font-family: "Segoe UI", Arial, sans-serif;
        font-size: 8.5px;
        color: {text_muted};
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
    }}

    /* QCheckBox (Padrão Oficial Flow Scripts) */
    QCheckBox {{
        spacing: 6px;
        color: {text};
        font-family: "Segoe UI", Arial, sans-serif;
        font-size: 9.5px;
        font-weight: 500;
        background: transparent;
    }}

    QCheckBox:hover {{
        color: {text};
    }}

    QCheckBox:checked {{
        color: {text};
        font-weight: 600;
    }}

    QCheckBox::indicator {{
        width: 13px;
        height: 13px;
        border-radius: 3px;
        border: 1px solid {line};
        background-color: {input_bg};
    }}

    QCheckBox::indicator:hover {{
        border-color: {accent};
    }}

    QCheckBox::indicator:checked {{
        background-color: {accent};
        border: 1px solid {accent};
        image: url("{check_icon}");
    }}

    /* Botões Padrão Pill Secundários (22px / Raio 11px) */
    QPushButton {{
        background-color: {bg_surface};
        border: 1px solid {line};
        border-radius: 11px;
        color: {text};
        padding: 2px 8px;
        font-family: "Segoe UI", Arial, sans-serif;
        font-weight: 600;
        font-size: 9.5px;
        letter-spacing: 0.01em;
        min-height: 22px;
        max-height: 24px;
    }}

    QPushButton:hover {{
        border-color: {accent};
        color: {accent};
    }}

    QPushButton:pressed {{
        background-color: {accent};
        border-color: {accent};
        color: {accent_text};
    }}

    /* Botão Primário CTA (Teal sólido oficial - 28px / Raio 14px) */
    #PrimaryBtn, .PrimaryBtn, QPushButton#PrimaryBtn {{
        background-color: {accent};
        border: 1px solid {accent};
        border-radius: 14px;
        color: {accent_text};
        padding: 4px 10px;
        font-family: "Segoe UI Semibold", "Segoe UI", Arial, sans-serif;
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 0.04em;
        text-transform: uppercase;
        min-height: 28px;
        max-height: 28px;
    }}

    #PrimaryBtn:hover, .PrimaryBtn:hover, QPushButton#PrimaryBtn:hover {{
        background-color: {accent_hover};
        border-color: {accent_hover};
        color: {accent_text};
    }}

    #PrimaryBtn:pressed, .PrimaryBtn:pressed, QPushButton#PrimaryBtn:pressed {{
        background-color: {accent_pressed};
        border-color: {accent_pressed};
    }}

    /* Botão Secundário Teal Ghost (24px / Raio 12px) */
    #AccentGhostBtn, .AccentGhostBtn, QPushButton#AccentGhostBtn {{
        background-color: transparent;
        border: 1px solid {accent};
        border-radius: 12px;
        color: {accent};
        padding: 2px 8px;
        font-weight: 600;
        font-size: 9.5px;
        min-height: 24px;
        max-height: 24px;
    }}

    #AccentGhostBtn:hover, .AccentGhostBtn:hover, QPushButton#AccentGhostBtn:hover {{
        background-color: {accent};
        color: {accent_text};
    }}

    #AccentGhostBtn:pressed, .AccentGhostBtn:pressed, QPushButton#AccentGhostBtn:pressed {{
        background-color: {accent_pressed};
        border-color: {accent_pressed};
        color: {accent_text};
    }}

    /* Botão de Perigo / Limpar (24px / Raio 12px) */
    #DangerBtn, .DangerBtn, QPushButton#DangerBtn {{
        background-color: transparent;
        border: 1px solid {"#7f1d1d" if is_dark else "#fca5a5"};
        border-radius: 12px;
        color: {"#f87171" if is_dark else "#dc2626"};
        padding: 2px 8px;
        font-size: 9.5px;
        font-weight: 600;
        min-height: 24px;
        max-height: 24px;
    }}

    #DangerBtn:hover, .DangerBtn:hover, QPushButton#DangerBtn:hover {{
        background-color: {"#7f1d1d" if is_dark else "#fee2e2"};
        color: #ffffff;
    }}

    /* Botões Chips / Presets de Aspecto e Ângulo (Pill 20px / Raio 10px) */
    #AspectPresetBtn, .AspectPresetBtn, QPushButton#AspectPresetBtn {{
        background-color: {bg_surface};
        border: 1px solid {line};
        border-radius: 10px;
        color: {text_soft};
        padding: 1px 6px;
        font-family: "Segoe UI Semibold", "Segoe UI", Arial, sans-serif;
        font-size: 8.5px;
        font-weight: 600;
        min-height: 20px;
        max-height: 20px;
    }}

    #AspectPresetBtn:hover, .AspectPresetBtn:hover, QPushButton#AspectPresetBtn:hover {{
        border-color: {accent};
        color: {accent};
    }}

    #AspectPresetBtn:checked, .AspectPresetBtn:checked, QPushButton#AspectPresetBtn:checked {{
        background-color: {accent};
        border: 1px solid {accent};
        color: {accent_text};
        font-weight: 700;
    }}

    /* Botões Pill de Modo (Viewport Shader / Segmented Controls - 22px / Raio 11px) */
    #ModePillBtn, .ModePillBtn, QPushButton#ModePillBtn {{
        background-color: {input_bg};
        border: 1px solid {line};
        border-radius: 11px;
        color: {text_muted};
        font-family: "Segoe UI", Arial, sans-serif;
        font-size: 9px;
        font-weight: 600;
        letter-spacing: 0.04em;
        min-height: 22px;
        max-height: 22px;
        padding: 2px 8px;
    }}

    #ModePillBtn:hover, .ModePillBtn:hover, QPushButton#ModePillBtn:hover {{
        border-color: {accent};
        color: {accent};
    }}

    #ModePillBtn:checked, .ModePillBtn:checked, QPushButton#ModePillBtn:checked {{
        background-color: {accent};
        border: 1px solid {accent};
        color: {accent_text};
        font-weight: 700;
    }}

    /* Container da Barra de Sub-Abas Segmentada (26px / Raio 13px) */
    #SubTabContainer {{
        background-color: {input_bg};
        border: 1px solid {input_border};
        border-radius: 13px;
        padding: 1px;
        min-height: 26px;
        max-height: 26px;
    }}

    /* Sub-abas de Navegação Interna (Piso 3D / Multi-Sub / Shader VP - 20px / Raio 10px) */
    #SubTabPillBtn, .SubTabPillBtn, QPushButton#SubTabPillBtn {{
        background-color: transparent;
        border: 1px solid transparent;
        border-radius: 10px;
        color: {text_muted};
        font-family: "Segoe UI", Arial, sans-serif;
        font-size: 8.5px;
        font-weight: 600;
        letter-spacing: 0px;
        min-height: 20px;
        max-height: 20px;
        padding: 1px 4px;
    }}

    #SubTabPillBtn:hover, .SubTabPillBtn:hover, QPushButton#SubTabPillBtn:hover {{
        border-color: rgba(63, 184, 175, 0.4);
        color: {accent};
    }}

    #SubTabPillBtn:checked, .SubTabPillBtn:checked, QPushButton#SubTabPillBtn:checked {{
        background-color: {accent};
        border: 1px solid {accent};
        color: {accent_text};
        font-weight: 700;
    }}

    /* Cards / Botões Visuais de Padrões de Piso (Floor Generator - Raio 6px) */
    #PatternCardBtn, .PatternCardBtn, QToolButton#PatternCardBtn, QPushButton#PatternCardBtn {{
        background-color: {bg_surface};
        border: 1px solid {line};
        border-radius: 6px;
        color: {text_soft};
        font-family: "Segoe UI", Arial, sans-serif;
        font-size: 7.5px;
        font-weight: 600;
        padding: 3px 0px;
        min-height: 38px;
        max-height: 42px;
    }}

    #PatternCardBtn:hover, .PatternCardBtn:hover, QToolButton#PatternCardBtn:hover, QPushButton#PatternCardBtn:hover {{
        border-color: {accent};
        color: #ffffff;
    }}

    #PatternCardBtn:checked, .PatternCardBtn:checked, QToolButton#PatternCardBtn:checked, QPushButton#PatternCardBtn:checked {{
        background-color: {accent_faint};
        border: 1px solid {accent};
        color: {accent};
        font-weight: 700;
    }}

    /* Botões Toggle de Guias de Composição (28px / Raio 14px) */
    #GuideToggleBtn, .GuideToggleBtn, QPushButton#GuideToggleBtn {{
        background-color: {bg_surface};
        border: 1px solid {line};
        border-radius: 14px;
        color: {text_soft};
        padding: 2px 8px 2px 6px;
        font-family: "Segoe UI", Arial, sans-serif;
        font-size: 8px;
        font-weight: 600;
        min-height: 28px;
        max-height: 28px;
        text-align: left;
    }}

    #GuideToggleBtn:hover, .GuideToggleBtn:hover, QPushButton#GuideToggleBtn:hover {{
        border-color: {accent};
        color: {accent};
    }}

    #GuideToggleBtn:checked, .GuideToggleBtn:checked, QPushButton#GuideToggleBtn:checked {{
        background-color: {accent_faint};
        border: 1px solid {accent};
        color: {accent};
        font-weight: 700;
    }}

    /* Botão Swatch de Cor Interativo para Comp Guides (12x12 / Raio 6px Circular) */
    QPushButton#ColorSwatchBtn, .ColorSwatchBtn {{
        border: 1.5px solid rgba(255, 255, 255, 0.4);
        border-radius: 6px;
        min-width: 12px;
        max-width: 12px;
        min-height: 12px;
        max-height: 12px;
        padding: 0px;
    }}

    QPushButton#ColorSwatchBtn:hover, .ColorSwatchBtn:hover {{
        border: 2px solid #ffffff;
    }}

    /* Botão Cadeado (20px / Raio 10px) */
    #LockBtn {{
        background-color: transparent;
        border: 1px solid {line};
        border-radius: 10px;
        color: {text_muted};
        font-size: 9px;
        padding: 1px 4px;
        min-width: 22px;
        max-width: 24px;
        min-height: 20px;
        max-height: 20px;
    }}

    #LockBtn:checked {{
        border-color: {accent};
        color: {accent};
    }}

    /* SpinBoxes e Entradas de Texto Compactas Arredondadas (Raio 5px) */
    QSpinBox, QDoubleSpinBox {{
        background-color: {input_bg};
        border: 1px solid {input_border};
        border-radius: 5px;
        color: {text};
        padding: 1px 3px;
        font-size: 9.5px;
        font-weight: 600;
        min-height: 20px;
    }}

    QSpinBox:focus, QDoubleSpinBox:focus {{
        border-color: {accent};
    }}

    QLineEdit {{
        background-color: {input_bg};
        border: 1px solid {input_border};
        border-radius: 5px;
        color: {text};
        padding: 2px 4px;
        font-size: 9.5px;
        min-height: 20px;
    }}

    QLineEdit:focus {{
        border-color: {accent};
    }}

    QComboBox {{
        background-color: {input_bg};
        border: 1px solid {input_border};
        border-radius: 5px;
        color: {text};
        padding: 2px 4px;
        font-size: 9.5px;
        font-weight: 600;
        min-height: 20px;
    }}

    QComboBox:focus {{
        border-color: {accent};
    }}

    QComboBox::drop-down {{
        border: none;
        width: 14px;
    }}

    #UiScaleSelect::down-arrow {{
        image: url("{icons_dir}/ui_scale_chevron.svg");
        width: 8px;
        height: 5px;
    }}

    #CameraSettingsTitle {{
        font-family: "Segoe UI Semibold", "Segoe UI", Arial, sans-serif;
        color: {text};
        font-size: 10px;
        font-weight: 700;
    }}

    QComboBox QAbstractItemView {{
        background-color: {bg_surface};
        color: {text};
        selection-background-color: {accent};
        selection-color: {accent_text};
        border: 1px solid {input_border};
        font-size: 9.5px;
    }}

    /* Listas (Câmeras) */
    QListWidget {{
        background-color: {input_bg};
        border: 1px solid {input_border};
        border-radius: 5px;
        color: {text};
        padding: 2px;
        font-size: 9.5px;
    }}

    QListWidget#MirrorList {{
        padding: 0;
    }}

    QListWidget::item {{
        padding: 2px 4px;
        border-radius: 4px;
    }}

    QListWidget::item:hover {{
        background-color: {"rgba(255, 255, 255, 0.06)" if is_dark else "rgba(0, 0, 0, 0.05)"};
    }}

    QListWidget::item:selected {{
        background-color: {accent};
        color: {accent_text};
        font-weight: 700;
    }}

    /* Área de Texto Multi-Linhas */
    QPlainTextEdit {{
        background-color: {input_bg};
        border: 1px solid {input_border};
        border-radius: 5px;
        color: {text};
        padding: 4px;
        font-size: 9.5px;
    }}

    /* Quadro Drag-and-Drop Backdrop */
    #ImageDropZone {{
        background-color: {input_bg};
        border: 1px dashed {line};
        border-radius: 6px;
        min-height: 46px;
    }}

    #ImageDropZone:hover {{
        border-color: {accent};
        background-color: {accent_faint_soft};
    }}

    /* Footer Frame */
    #FooterFrame {{
        background-color: {bg};
        border-top: 1px solid {line};
        padding: 4px 6px;
    }}

    #StatusLabel {{
        color: {text_muted};
        font-size: 9px;
        font-weight: 600;
    }}

    /* Badge de Versão no Rodapé */
    #FooterVersionBadge, .FooterVersionBadge {{
        background-color: {"rgba(255, 255, 255, 0.04)" if is_dark else "rgba(0, 0, 0, 0.04)"};
        border: 1px solid {line};
        border-radius: 8px;
        color: {text_muted};
        font-family: "Segoe UI", Arial, sans-serif;
        font-size: 8px;
        font-weight: 600;
        padding: 1px 6px;
        min-height: 16px;
        max-height: 16px;
    }}

    #FooterVersionBadge:hover {{
        border-color: {accent};
        color: {accent};
    }}

    #TipLabel {{
        color: {text_muted};
        font-size: 8.5px;
        font-style: italic;
    }}

    /* Tooltip Flutuante Estilizado Oficial Flow Scripts */
    QToolTip {{
        background-color: {bg_card};
        color: {text};
        border: 1px solid {accent_border};
        border-radius: 5px;
        padding: 5px 8px;
        font-family: "Segoe UI", Arial, sans-serif;
        font-size: 9.5px;
        font-weight: 500;
    }}

    /* Top Bar Header Action Buttons (18x18 / Raio 9px Circular) */
    .TopIconBtn, QPushButton#TopHelpBtn, QPushButton#TopCollapseBtn, QPushButton#TopCloseBtn, QPushButton#TopThemeBtn, QPushButton#TopUpdateBtn {{
        background-color: transparent;
        border: 1px solid {line};
        border-radius: 9px;
        color: {text_muted};
        font-size: 9.5px;
        font-weight: 700;
        min-width: 18px;
        max-width: 18px;
        min-height: 18px;
        max-height: 18px;
        padding: 0px;
    }}

    .TopIconBtn:hover, QPushButton#TopHelpBtn:hover, QPushButton#TopCollapseBtn:hover, QPushButton#TopThemeBtn:hover, QPushButton#TopUpdateBtn:hover {{
        border-color: {accent};
        color: {accent};
        background-color: {accent_faint};
    }}

    QPushButton#TopCloseBtn:hover {{
        border-color: #ef4444;
        color: #ffffff;
        background-color: #ef4444;
    }}

    /* Botão Estratégico de Captura Rápida no Top Bar (Pílula 18px / Raio 9px) */
    QPushButton#QuickCaptureBtn {{
        background-color: {accent_faint};
        border: 1px solid {accent};
        border-radius: 9px;
        color: {accent};
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        font-size: 8.5px;
        font-weight: 700;
        letter-spacing: 0.3px;
        padding: 0px 8px;
        min-height: 18px;
        max-height: 18px;
    }}

    QPushButton#QuickCaptureBtn:hover {{
        background-color: {accent};
        border-color: {accent};
        color: {accent_text};
    }}

    QPushButton#QuickCaptureBtn:pressed {{
        background-color: {accent_pressed};
        border-color: {accent_pressed};
        color: {accent_text};
    }}

    /* Drag Hint Pill (Badge discreta na seção 07 - 20px / Raio 10px) */
    #DragHintPill {{
        background-color: {"rgba(255, 255, 255, 0.04)" if is_dark else "rgba(0, 0, 0, 0.04)"};
        border: 1px solid {line};
        border-radius: 10px;
        color: {text_muted};
        font-size: 8.5px;
        font-weight: 600;
        padding: 2px 8px;
        min-height: 20px;
        max-height: 20px;
        margin-top: 3px;
        margin-bottom: 2px;
    }}

    #DragHintPill:hover {{
        border-color: rgba(63, 184, 175, 0.45);
        color: {accent};
    }}

    /* Scrollbars invisíveis para limpeza total */
    QScrollBar:vertical {{
        width: 4px;
        background: transparent;
    }}

    QScrollBar::handle:vertical {{
        background: rgba(255, 255, 255, 0.2);
        border-radius: 2px;
    }}

    QScrollBar:horizontal {{
        height: 0px;
    }}
    """
    qss += f"""
    #CameraSettingsGroup {{
        background-color: {bg_surface};
        border: 1px solid {line};
        border-radius: 5px;
    }}
    #CameraSettingsGroup QLabel {{ background: transparent; }}
    #RefreshCameraCompact, #CameraFromView, #CameraSettingsButton {{
        padding: 2px 5px;
    }}
    #TopHelpBtn:checked {{ border: 1px solid {accent}; }}
    QPushButton#TopPinBtn {{ border-color: {accent}; }}
    QPushButton#TopPinBtn::menu-indicator {{ image: none; }}
    QMenu#TopPinMenu {{
        background-color: {bg_card};
        border: 1px solid {line};
        padding: 4px;
    }}
    QMenu#TopPinMenu::item {{ padding: 5px 12px 5px 23px; }}
    QMenu#TopPinMenu::item:checked {{ color: {accent}; }}
    QMenu#TopPinMenu::item:selected {{ background-color: {bg_surface}; }}
    QMenu#TopPinMenu::indicator {{ width: 12px; height: 12px; left: 5px; }}
    """
    return scale_stylesheet(qss, ui_scale)
