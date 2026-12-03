"""Run inside 3ds Max to preview an update on the installed Flow AI Tools panel."""
import json
from pathlib import Path
import sys
import tempfile

from pymxs import runtime

hub_path = Path(runtime.getDir(runtime.Name("userScripts"))) / "Flow_AI_Tools"
sys.path.insert(0, str(hub_path))
try:
    import flow_ai_hub_window as hub
finally:
    sys.path.remove(str(hub_path))

QtCore, QtWidgets = hub.QtCore, hub.QtWidgets
MANIFEST = json.loads("""{
    "version": "1.37.0",
    "notes": [
        "Melhorias nos atalhos de captura.",
        "Ajustes na lista de câmeras da cena.",
        "Correções na abertura do painel."
    ]
}""")
SETTINGS_KEY = "ignoredVersion"


def version_key(value):
    return tuple(int(part) for part in value.split("."))


def show_preview(window, manifest, settings, download_dir):
    previous = window.findChild(QtWidgets.QFrame, "FlowUpdatePreview")
    if previous:
        previous.hide()
        previous.setObjectName("")
        previous.deleteLater()

    release = manifest["version"]
    if version_key(release) <= version_key(hub.SCRIPT_VERSION):
        return None
    if settings.value(SETTINGS_KEY) == release:
        return None

    footer = window.footer_frame
    banner = QtWidgets.QFrame(footer)
    banner.setObjectName("FlowUpdatePreview")
    banner.setStyleSheet(
        "QFrame#FlowUpdatePreview { background: #20302f; "
        "border: 1px solid #355553; border-radius: 5px; }"
        "QLabel { color: #cae4e1; background: transparent; }"
    )
    layout = QtWidgets.QVBoxLayout(banner)
    layout.setContentsMargins(8, 5, 8, 5)
    layout.setSpacing(4)
    layout.addWidget(QtWidgets.QLabel(f"Atualização de teste disponível · {release}"))

    actions = QtWidgets.QHBoxLayout()
    notes_button = QtWidgets.QPushButton("O que mudou")
    ignore_button = QtWidgets.QPushButton("Ignorar versão")
    download_button = QtWidgets.QPushButton("Baixar")
    for button in (notes_button, ignore_button, download_button):
        actions.addWidget(button)
    actions.addStretch()
    layout.addLayout(actions)

    notes = QtWidgets.QLabel("\n".join(f"• {item}" for item in manifest["notes"]))
    notes.setWordWrap(True)
    notes.hide()
    layout.addWidget(notes)

    status = QtWidgets.QLabel()
    status.setWordWrap(True)
    status.hide()
    layout.addWidget(status)

    def ignore():
        settings.setValue(SETTINGS_KEY, release)
        settings.sync()
        banner.hide()

    def download():
        destination = download_dir / f"Flow-AI-Tools-{release}-demonstracao.txt"
        try:
            destination.write_text(
                f"Flow AI Tools {release}\nSimulação de download.\n", encoding="utf-8"
            )
        except OSError:
            status.setText("Não foi possível salvar o arquivo de teste.")
        else:
            status.setText(f"Arquivo de teste salvo em {destination}")
        status.show()

    notes_button.clicked.connect(lambda: notes.setVisible(notes.isHidden()))
    ignore_button.clicked.connect(ignore)
    download_button.clicked.connect(download)
    footer.layout().insertWidget(0, banner)
    banner.show()
    return banner, notes_button, ignore_button, download_button, notes, status


def main():
    window = hub._GLOBAL_HUB_INSTANCE
    if window is None or not window.isVisible():
        window = hub.show_hub()
    directory = Path(tempfile.gettempdir()) / "FlowAIToolsUpdatePreview"
    directory.mkdir(exist_ok=True)
    settings = QtCore.QSettings(str(directory / "preview.ini"), QtCore.QSettings.IniFormat)
    show_preview(window, MANIFEST, settings, directory)


if __name__ == "__main__":
    main()
