# -*- coding: utf-8 -*-
"""
Flow Scripts - Unified Feedback, Bug Report & Suggestion Dialog
Supports PySide2 / PySide6, Dark / Light Flow Theme v2.0, PT / EN / ES,
and direct E-mail (mailto:) / WhatsApp (wa.me) dispatch with environment details.
"""

import platform
import urllib.parse
import webbrowser

try:
    from PySide6 import QtWidgets, QtCore, QtGui
    try:
        from PySide6.QtSvg import QSvgRenderer
    except ImportError:
        QSvgRenderer = None
except ImportError:
    from PySide2 import QtWidgets, QtCore, QtGui
    try:
        from PySide2.QtSvg import QSvgRenderer
    except ImportError:
        QSvgRenderer = None


SUPPORT_EMAIL = "nicolaurauen@gmail.com"
SUPPORT_WHATSAPP = "5547997755904"
SUPPORT_WHATSAPP_DISPLAY = "+55 (47) 9.9775-5904"


_STRINGS = {
    "pt": {
        "win_title": "Feedback, Erro ou Sugestão",
        "btn_footer": "Feedback / Erro",
        "tip_footer": "Informar erro, falha, sugestão ou feedback (E-mail ou WhatsApp)",
        "lbl_type": "Tipo de contato:",
        "cat_bug": "Erro / Falha",
        "cat_idea": "Sugestão",
        "cat_general": "Feedback Geral",
        "lbl_msg": "Descreva o ocorrido, falha ou sugestão:",
        "placeholder": "Ex.: O que aconteceu, passo a passo para reproduzir ou sua ideia de melhoria...",
        "media_hint": "Dica: ao abrir o WhatsApp ou E-mail, você pode anexar prints da tela, imagens ou mais detalhes diretamente na mensagem antes de enviar.",
        "lbl_send": "Escolha como enviar:",
        "btn_email": "Enviar por E-mail",
        "btn_whatsapp": "Enviar por WhatsApp",
        "sent_email": "✓ Rascunho de e-mail aberto! Se precisar, anexe prints e mais detalhes antes de enviar.",
        "sent_wa": "✓ WhatsApp aberto! Se precisar, envie prints, imagens e mais detalhes direto na conversa.",
        "default_msg_bug": "(Descreva aqui o erro ou falha encontrada)",
        "default_msg_idea": "(Descreva aqui sua sugestão ou feedback)",
        "body_attach_hint": "Anexe abaixo prints, imagens ou mais detalhes, se necessário:",
    },
    "en": {
        "win_title": "Feedback, Bug Report or Suggestion",
        "btn_footer": "Feedback / Bug",
        "tip_footer": "Report an error, bug, suggestion or feedback (Email or WhatsApp)",
        "lbl_type": "Contact type:",
        "cat_bug": "Bug / Issue",
        "cat_idea": "Suggestion",
        "cat_general": "General Feedback",
        "lbl_msg": "Describe what happened or share your idea:",
        "placeholder": "E.g. What happened, steps to reproduce, or your feature suggestion...",
        "media_hint": "Tip: once Email or WhatsApp opens, you can attach screenshots, images, or extra details directly to the message before sending.",
        "lbl_send": "Choose how to send:",
        "btn_email": "Send via Email",
        "btn_whatsapp": "Send via WhatsApp",
        "sent_email": "✓ Email draft opened! Feel free to attach screenshots and extra details before sending.",
        "sent_wa": "✓ WhatsApp opened! Feel free to send screenshots, images, and extra details directly in the chat.",
        "default_msg_bug": "(Describe the bug or issue here)",
        "default_msg_idea": "(Describe your suggestion or feedback here)",
        "body_attach_hint": "Attach screenshots, images or additional details below if needed:",
    },
    "es": {
        "win_title": "Feedback, Error o Sugerencia",
        "btn_footer": "Feedback / Error",
        "tip_footer": "Informar error, fallo, sugerencia o feedback (Correo o WhatsApp)",
        "lbl_type": "Tipo de contacto:",
        "cat_bug": "Error / Fallo",
        "cat_idea": "Sugerencia",
        "cat_general": "Comentarios",
        "lbl_msg": "Describa lo ocurrido o su sugerencia:",
        "placeholder": "Ej.: Qué ocurrió, pasos para reproducir o su idea de mejora...",
        "media_hint": "Consejo: al abrir Correo o WhatsApp, puede adjuntar capturas de pantalla, imágenes o más detalles directamente en el mensaje antes de enviar.",
        "lbl_send": "Elija cómo enviar:",
        "btn_email": "Enviar por Correo",
        "btn_whatsapp": "Enviar por WhatsApp",
        "sent_email": "✓ Borrador de correo abierto. Si lo necesita, adjunte capturas y más detalles antes de enviar.",
        "sent_wa": "✓ WhatsApp abierto. Si lo necesita, envíe capturas, imágenes y más detalles directo en el chat.",
        "default_msg_bug": "(Describa el error o fallo aquí)",
        "default_msg_idea": "(Describa su sugerencia o comentario aquí)",
        "body_attach_hint": "Adjunte a continuación capturas de pantalla, imágenes o más detalles si es necesario:",
    },
}


def get_feedback_button_label(lang="pt"):
    code = str(lang or "pt").lower()[:2]
    return _STRINGS.get(code, _STRINGS["pt"])["btn_footer"]


def get_feedback_button_tooltip(lang="pt"):
    code = str(lang or "pt").lower()[:2]
    return _STRINGS.get(code, _STRINGS["pt"])["tip_footer"]


def _render_svg_icon(svg_body, color="#3FB8AF", size=14):
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
        f'stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{svg_body}</svg>'
    )
    pix = QtGui.QPixmap(size, size)
    pix.fill(QtCore.Qt.transparent)
    if QSvgRenderer is not None:
        renderer = QSvgRenderer(QtCore.QByteArray(svg.encode("utf-8")))
        painter = QtGui.QPainter(pix)
        renderer.render(painter)
        painter.end()
    return QtGui.QIcon(pix)


_SVG_MAIL = '<rect x="3" y="5" width="18" height="14" rx="2"/><polyline points="3 7 12 13 21 7"/>'
_SVG_WA = '<path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"/>'
_SVG_FEEDBACK = '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/><line x1="12" y1="8" x2="12" y2="11"/><line x1="12" y1="14" x2="12.01" y2="14"/>'


def get_feedback_icon(color="#3FB8AF", size=13):
    return _render_svg_icon(_SVG_FEEDBACK, color=color, size=size)


def style_footer_feedback_button(btn, is_dark=True, accent="#3FB8AF", compact=False, ui_scale=1.0):
    """Applies Flow Theme v2.0 pill styling to any footer Feedback button."""
    if btn is None:
        return
    btn.setCursor(QtCore.Qt.PointingHandCursor)
    acc = accent or ("#3FB8AF" if is_dark else "#2FA098")
    if is_dark:
        bg = "rgba(63, 184, 175, 0.10)"
        bg_hover = "rgba(63, 184, 175, 0.22)"
        brd = "rgba(63, 184, 175, 0.42)"
        fg = acc
    else:
        bg = "rgba(47, 160, 152, 0.08)"
        bg_hover = "rgba(47, 160, 152, 0.18)"
        brd = "rgba(47, 160, 152, 0.45)"
        fg = acc
    scale = max(0.75, float(ui_scale or 1.0))
    pad_v = 0
    pad_h = max(5, round((7 if compact else 9) * scale))
    fsize = round((8.5 if compact else 10.0) * scale, 1)
    h = max(16, round((18 if compact else 20) * scale))
    icon_px = max(10, round((11 if compact else 12) * scale))
    btn.setFixedHeight(h)
    btn.setIcon(get_feedback_icon(color=fg, size=icon_px))
    btn.setIconSize(QtCore.QSize(icon_px, icon_px))
    btn.setStyleSheet(f"""
        QPushButton {{
            background-color: {bg};
            border: 1px solid {brd};
            border-radius: {h // 2}px;
            color: {fg};
            font-family: 'Segoe UI', Arial, sans-serif;
            font-size: {fsize}px;
            font-weight: 600;
            padding: {pad_v}px {pad_h}px;
        }}
        QPushButton:hover {{
            background-color: {bg_hover};
            border-color: {fg};
        }}
    """)


def _detect_3dsmax_version():
    try:
        import pymxs
        rt = pymxs.runtime
        ver = rt.maxVersion()
        if ver and len(ver) > 0:
            major = int(ver[0])
            year = 1998 + (major // 1000)
            return f"3ds Max {year}"
    except Exception:
        pass
    return "Standalone"


class FlowFeedbackDialog(QtWidgets.QDialog):
    """Modal dialog for bug reports, suggestions, feedback & Email/WhatsApp dispatch."""

    def __init__(self, parent=None, tool_name="Flow Tool", version="1.0", lang="pt", theme="dark", accent="#3FB8AF", category="cat_bug"):
        super().__init__(parent)
        self.tool_name = tool_name
        self.version = str(version or "1.0").lstrip("v")
        self.lang = str(lang or "pt").lower()[:2]
        if self.lang not in _STRINGS:
            self.lang = "pt"
        self.s = _STRINGS[self.lang]
        self.theme = "light" if str(theme).lower() == "light" else "dark"
        self.is_dark = self.theme == "dark"
        self.accent = accent or ("#3FB8AF" if self.is_dark else "#2FA098")
        self.selected_cat_key = category if category in ("cat_bug", "cat_idea", "cat_general") else "cat_bug"

        self.setWindowTitle(f"{self.s['win_title']} · {self.tool_name}")
        self.setModal(True)
        self.setMinimumWidth(440)
        self.setMaximumWidth(520)
        self.setWindowFlags(self.windowFlags() & ~QtCore.Qt.WindowContextHelpButtonHint)

        self._build_ui()
        self._apply_styles()

    def _build_ui(self):
        root = QtWidgets.QVBoxLayout(self)
        root.setContentsMargins(16, 14, 16, 14)
        root.setSpacing(10)

        # Header
        hdr_row = QtWidgets.QHBoxLayout()
        hdr_row.setSpacing(8)
        icon_lbl = QtWidgets.QLabel()
        icon_lbl.setPixmap(get_feedback_icon(self.accent, 18).pixmap(18, 18))
        hdr_row.addWidget(icon_lbl)

        title_lbl = QtWidgets.QLabel(self.s["win_title"])
        title_lbl.setObjectName("FbTitle")
        hdr_row.addWidget(title_lbl)
        hdr_row.addStretch()

        badge_lbl = QtWidgets.QLabel(f"{self.tool_name} v{self.version}")
        badge_lbl.setObjectName("FbBadge")
        hdr_row.addWidget(badge_lbl)
        root.addLayout(hdr_row)

        # Category pills
        lbl_type = QtWidgets.QLabel(self.s["lbl_type"])
        lbl_type.setObjectName("FbLabel")
        root.addWidget(lbl_type)

        cat_row = QtWidgets.QHBoxLayout()
        cat_row.setSpacing(6)
        self.cat_group = QtWidgets.QButtonGroup(self)
        self.cat_group.setExclusive(True)
        self.cat_buttons = {}
        for key in ("cat_bug", "cat_idea", "cat_general"):
            btn = QtWidgets.QPushButton(self.s[key])
            btn.setObjectName("FbCatPill")
            btn.setCheckable(True)
            btn.setCursor(QtCore.Qt.PointingHandCursor)
            btn.setFixedHeight(26)
            if key == self.selected_cat_key:
                btn.setChecked(True)
            self.cat_group.addButton(btn)
            self.cat_buttons[key] = btn
            cat_row.addWidget(btn)
        cat_row.addStretch()
        self.cat_group.buttonClicked.connect(self._on_cat_changed)
        root.addLayout(cat_row)

        # Message box
        lbl_msg = QtWidgets.QLabel(self.s["lbl_msg"])
        lbl_msg.setObjectName("FbLabel")
        root.addWidget(lbl_msg)

        self.txt_msg = QtWidgets.QPlainTextEdit()
        self.txt_msg.setObjectName("FbText")
        self.txt_msg.setPlaceholderText(self.s["placeholder"])
        self.txt_msg.setFixedHeight(104)
        root.addWidget(self.txt_msg)

        # Notice reminding user to attach screenshots/details in WhatsApp or Email
        hint_card = QtWidgets.QFrame()
        hint_card.setObjectName("FbHintCard")
        hint_lay = QtWidgets.QHBoxLayout(hint_card)
        hint_lay.setContentsMargins(10, 8, 10, 8)
        hint_lay.setSpacing(8)
        self.lbl_media_hint = QtWidgets.QLabel(self.s["media_hint"])
        self.lbl_media_hint.setObjectName("FbHintText")
        self.lbl_media_hint.setWordWrap(True)
        hint_lay.addWidget(self.lbl_media_hint)
        root.addWidget(hint_card)

        # Metadata info line
        self.env_str = f"{self.tool_name} v{self.version} | {_detect_3dsmax_version()} | {self.lang.upper()} | {platform.system()}"
        lbl_env = QtWidgets.QLabel(self.env_str)
        lbl_env.setObjectName("FbEnv")
        root.addWidget(lbl_env)

        # Status confirmation label
        self.lbl_feedback_status = QtWidgets.QLabel("")
        self.lbl_feedback_status.setObjectName("FbStatus")
        self.lbl_feedback_status.setWordWrap(True)
        self.lbl_feedback_status.hide()
        root.addWidget(self.lbl_feedback_status)

        # Dispatch buttons
        lbl_send = QtWidgets.QLabel(self.s["lbl_send"])
        lbl_send.setObjectName("FbLabel")
        root.addWidget(lbl_send)

        send_row = QtWidgets.QHBoxLayout()
        send_row.setSpacing(10)

        self.btn_email = QtWidgets.QPushButton(self.s["btn_email"])
        self.btn_email.setObjectName("FbSendEmail")
        self.btn_email.setIcon(_render_svg_icon(_SVG_MAIL, self.accent, 14))
        self.btn_email.setIconSize(QtCore.QSize(14, 14))
        self.btn_email.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_email.setFixedHeight(34)
        self.btn_email.clicked.connect(self._on_send_email)

        self.btn_wa = QtWidgets.QPushButton(self.s["btn_whatsapp"])
        self.btn_wa.setObjectName("FbSendWA")
        self.btn_wa.setIcon(_render_svg_icon(_SVG_WA, "#25D366", 14))
        self.btn_wa.setIconSize(QtCore.QSize(14, 14))
        self.btn_wa.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_wa.setFixedHeight(34)
        self.btn_wa.clicked.connect(self._on_send_whatsapp)

        send_row.addWidget(self.btn_email, 1)
        send_row.addWidget(self.btn_wa, 1)
        root.addLayout(send_row)

    def _apply_styles(self):
        if self.is_dark:
            bg = "#0F1113"
            surf = "#1C2024"
            card = "#16191D"
            txt = "#E6E8EA"
            muted = "#8B9399"
            brd = "rgba(255, 255, 255, 0.10)"
            hint_bg = "rgba(63, 184, 175, 0.08)"
            hint_brd = "rgba(63, 184, 175, 0.28)"
            acc_txt = "#0F1113"
            wa_bg = "#12261C"
            wa_bg_h = "#173425"
        else:
            bg = "#F4F6F8"
            surf = "#EAECEF"
            card = "#FFFFFF"
            txt = "#111827"
            muted = "#6B7280"
            brd = "rgba(0, 0, 0, 0.14)"
            hint_bg = "rgba(47, 160, 152, 0.07)"
            hint_brd = "rgba(47, 160, 152, 0.28)"
            acc_txt = "#FFFFFF"
            wa_bg = "#ECFDF3"
            wa_bg_h = "#DCFCE7"

        self.setStyleSheet(f"""
            QDialog {{
                background-color: {bg};
                color: {txt};
                font-family: 'Segoe UI', Arial, sans-serif;
                font-size: 11.5px;
            }}
            #FbTitle {{
                color: {txt};
                font-size: 14px;
                font-weight: 700;
            }}
            #FbBadge {{
                background-color: {card};
                border: 1px solid {brd};
                border-radius: 6px;
                color: {self.accent};
                font-size: 10.5px;
                font-weight: 600;
                padding: 2px 8px;
            }}
            #FbLabel {{
                color: {txt};
                font-size: 11px;
                font-weight: 600;
            }}
            #FbEnv {{
                color: {muted};
                font-size: 10.5px;
            }}
            #FbHintCard {{
                background-color: {hint_bg};
                border: 1px solid {hint_brd};
                border-radius: 8px;
            }}
            #FbHintText {{
                color: {txt};
                font-size: 11px;
            }}
            #FbStatus {{
                color: {self.accent};
                font-size: 11px;
                font-weight: 600;
                padding: 2px 0px;
            }}
            #FbCatPill {{
                background-color: {surf};
                border: 1px solid {brd};
                border-radius: 13px;
                color: {txt};
                font-size: 11px;
                font-weight: 600;
                padding: 0px 12px;
            }}
            #FbCatPill:hover {{
                border-color: {self.accent};
            }}
            #FbCatPill:checked {{
                background-color: {self.accent};
                border-color: {self.accent};
                color: {acc_txt};
            }}
            #FbText {{
                background-color: {card};
                border: 1px solid {brd};
                border-radius: 8px;
                color: {txt};
                padding: 7px;
                font-size: 11.5px;
            }}
            #FbText:focus {{
                border-color: {self.accent};
            }}
            #FbSendEmail {{
                background-color: {surf};
                border: 1px solid {self.accent};
                border-radius: 17px;
                color: {txt};
                font-size: 11.5px;
                font-weight: 700;
                padding: 0px 14px;
            }}
            #FbSendEmail:hover {{
                background-color: {self.accent};
                color: {acc_txt};
            }}
            #FbSendWA {{
                background-color: {wa_bg};
                border: 1px solid #25D366;
                border-radius: 17px;
                color: #25D366;
                font-size: 11.5px;
                font-weight: 700;
                padding: 0px 14px;
            }}
            #FbSendWA:hover {{
                background-color: {wa_bg_h};
            }}
        """)

    def _on_cat_changed(self, btn):
        for key, b in self.cat_buttons.items():
            if b is btn:
                self.selected_cat_key = key
                break

    def _compose_payload(self):
        cat_label = self.s[self.selected_cat_key]
        raw_msg = self.txt_msg.toPlainText().strip()
        if not raw_msg:
            raw_msg = self.s["default_msg_bug"] if self.selected_cat_key == "cat_bug" else self.s["default_msg_idea"]

        lines = [
            f"[{cat_label}] {self.tool_name} v{self.version}",
            f"Ambiente: {self.env_str}",
            "",
            raw_msg,
            "",
            f"---",
            self.s["body_attach_hint"],
        ]
        subject = f"[{self.tool_name} v{self.version}] {cat_label}"
        body = "\n".join(lines)
        return subject, body

    def _open_url(self, url):
        ok = QtGui.QDesktopServices.openUrl(QtCore.QUrl(url))
        if not ok:
            webbrowser.open(url)

    def _on_send_email(self):
        subject, body = self._compose_payload()
        url = (
            f"mailto:{SUPPORT_EMAIL}"
            f"?subject={urllib.parse.quote(subject)}"
            f"&body={urllib.parse.quote(body)}"
        )
        self._open_url(url)
        self.lbl_feedback_status.setText(self.s["sent_email"])
        self.lbl_feedback_status.show()

    def _on_send_whatsapp(self):
        _, body = self._compose_payload()
        url = f"https://wa.me/{SUPPORT_WHATSAPP}?text={urllib.parse.quote(body)}"
        self._open_url(url)
        self.lbl_feedback_status.setText(self.s["sent_wa"])
        self.lbl_feedback_status.show()


def show_feedback_dialog(parent=None, tool_name="Flow Tool", version="1.0", lang=None, theme=None, accent=None, category="cat_bug"):
    """Opens the unified Flow Feedback dialog, auto-inheriting theme/lang/accent from parent when omitted."""
    if lang is None and parent is not None:
        lang = getattr(parent, "current_lang", None)
        if not lang and hasattr(parent, "cfg") and isinstance(parent.cfg, dict):
            lang = parent.cfg.get("language") or parent.cfg.get("lang")
    if theme is None and parent is not None:
        theme = getattr(parent, "current_theme", None)
        if not theme and hasattr(parent, "cfg") and isinstance(parent.cfg, dict):
            theme = parent.cfg.get("theme")
    if accent is None and parent is not None:
        accent = getattr(parent, "current_accent", None)

    dlg = FlowFeedbackDialog(
        parent=parent,
        tool_name=tool_name,
        version=version,
        lang=lang or "pt",
        theme=theme or "dark",
        accent=accent or "#3FB8AF",
        category=category,
    )
    return dlg.exec_()
