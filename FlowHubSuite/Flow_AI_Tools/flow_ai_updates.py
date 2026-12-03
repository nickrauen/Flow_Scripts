"""Check releases and download verified Flow AI Tools installers."""
import hashlib
import json
import os
from pathlib import Path
from queue import Empty, SimpleQueue
import re
import tempfile
from threading import Thread
from urllib.parse import urljoin, urlsplit
from urllib.request import urlopen
from zipfile import ZipFile

try:
    from PySide6 import QtCore, QtWidgets
except ImportError:
    from PySide2 import QtCore, QtWidgets


LOCAL_FEED = Path(os.environ["LOCALAPPDATA"]) / "Flow_AI_Tools" / "update.json"


def release_source():
    return os.environ.get("FLOW_AI_TOOLS_UPDATE_URL") or (
        LOCAL_FEED if LOCAL_FEED.is_file() else None
    )


def open_source(source):
    if isinstance(source, Path):
        return source.open("rb")
    if urlsplit(source).scheme != "https":
        raise ValueError("HTTPS required")
    response = urlopen(source, timeout=15)
    if urlsplit(response.geturl()).scheme != "https":
        response.close()
        raise ValueError("HTTPS required")
    return response


def version_key(version):
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version):
        raise ValueError("Invalid release version")
    return tuple(map(int, version.split(".")))


def check_release(source, installed):
    with open_source(source) as response:
        release = json.loads(response.read(65537))
    if version_key(release["version"]) <= version_key(installed):
        return None
    notes = release["notes"]
    if not isinstance(notes, list) or not all(isinstance(note, str) for note in notes):
        raise ValueError("Invalid release notes")
    if not re.fullmatch(r"[a-fA-F0-9]{64}", release["sha256"]):
        raise ValueError("Invalid release checksum")
    installer = release["installer"]
    if isinstance(source, Path) and (
        Path(installer).is_absolute() or not urlsplit(installer).scheme
    ):
        installer = source.parent / installer
    else:
        installer = urljoin(str(source), installer)
    return release["version"], notes, installer, release["sha256"].lower()


def download_installer(release, destination, progress):
    version, _, source, checksum = release
    digest = hashlib.sha256()
    pending = None
    try:
        with open_source(source) as response, tempfile.NamedTemporaryFile(
            dir=destination.parent, prefix="flow-update-", suffix=".part", delete=False
        ) as output:
            pending = Path(output.name)
            total = int(response.headers.get("Content-Length", 0)) if hasattr(response, "headers") else source.stat().st_size
            count = 0
            last_progress = -1
            while chunk := response.read(256 * 1024):
                output.write(chunk)
                digest.update(chunk)
                count += len(chunk)
                percent = min(99, count * 100 // total) if total else 0
                if percent != last_progress:
                    progress(percent)
                    last_progress = percent
        if digest.hexdigest() != checksum:
            raise ValueError("Installer checksum mismatch")
        with ZipFile(pending) as archive:
            if "mzp.run" not in archive.namelist():
                raise ValueError("Missing MZP entry point")
            if json.loads(archive.read("version.json"))["version"] != version:
                raise ValueError("Installer version mismatch")
        pending.replace(destination)
        progress(100)
        return destination
    finally:
        if pending is not None:
            pending.unlink(missing_ok=True)


COPY = {
    "pt": ("Atualização disponível · {}", "O que mudou", "Ignorar versão", "Baixar",
           "Verificando atualizações…", "Você já tem a versão mais recente.",
           "A verificação falhou. Tente novamente.", "Salvar instalador",
           "Instalador salvo em {}. Abra o .mzp no 3ds Max quando quiser instalar.",
           "O download falhou. Tente novamente."),
    "en": ("Update available · {}", "What's new", "Skip version", "Download",
           "Checking for updates…", "You have the latest version.",
           "Could not check for updates. Try again.", "Save installer",
           "Installer saved to {}. Open the .mzp in 3ds Max when you are ready.",
           "Download failed. Try again."),
    "es": ("Actualización disponible · {}", "Qué cambió", "Omitir versión", "Descargar",
           "Buscando actualizaciones…", "Ya tienes la última versión.",
           "No se pudo buscar actualizaciones. Inténtalo de nuevo.", "Guardar instalador",
           "Instalador guardado en {}. Abre el .mzp en 3ds Max cuando quieras instalarlo.",
           "La descarga falló. Inténtalo de nuevo."),
}


class UpdateBanner(QtWidgets.QFrame):
    def __init__(self, window, installed):
        super().__init__(window.footer_frame)
        self.hub = window
        self.installed = installed
        self.release = None
        self.events = SimpleQueue()
        self.settings = QtCore.QSettings("Flow Scripts", "Flow AI Tools Updates")
        self.timer = QtCore.QTimer(self)
        self.timer.setInterval(100)
        self.timer.timeout.connect(self.poll)
        self.setObjectName("FlowUpdateBanner")
        self.setStyleSheet(
            "QFrame#FlowUpdateBanner { background: #20302f; "
            "border: 1px solid #355553; border-radius: 5px; }"
        )
        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(6, 4, 6, 4)
        layout.setSpacing(3)
        self.title = QtWidgets.QLabel()
        layout.addWidget(self.title)
        row = QtWidgets.QHBoxLayout()
        self.notes_button = QtWidgets.QPushButton()
        self.ignore_button = QtWidgets.QPushButton()
        self.download_button = QtWidgets.QPushButton()
        for button in (self.notes_button, self.ignore_button, self.download_button):
            row.addWidget(button)
        row.addStretch()
        layout.addLayout(row)
        self.notes = QtWidgets.QLabel()
        self.notes.setWordWrap(True)
        self.notes.setTextFormat(QtCore.Qt.PlainText)
        self.notes.hide()
        layout.addWidget(self.notes)
        self.progress = QtWidgets.QProgressBar()
        self.progress.hide()
        layout.addWidget(self.progress)
        self.notes_button.clicked.connect(lambda: self.notes.setVisible(self.notes.isHidden()))
        self.ignore_button.clicked.connect(self.ignore)
        self.download_button.clicked.connect(self.download)
        self.hide()

    @property
    def copy(self):
        return COPY.get(self.hub.current_lang, COPY["pt"])

    def start(self, operation, task):
        events = self.events

        def run():
            try:
                result = task(lambda value: events.put(("progress", value)))
            except Exception as error:
                print(f"[Flow AI Tools] {operation}: {error}")
                events.put((operation, None))
            else:
                events.put((operation, (result,)))

        self.timer.start()
        Thread(target=run, daemon=True).start()

    def check(self, manual=False):
        source = release_source()
        if not source:
            return False
        if self.timer.isActive():
            return True
        if manual:
            self.hub._set_status(self.copy[4])
        self.start("manual" if manual else "check", lambda _: check_release(source, self.installed))
        return True

    def ignore(self):
        self.settings.setValue("ignoredVersion", self.release[0])
        self.hide()

    def download(self):
        release = self.release
        filename = f"Flow_AI_Tools_v{release[0]}.mzp"
        directory = QtCore.QStandardPaths.writableLocation(QtCore.QStandardPaths.DownloadLocation)
        target, _ = QtWidgets.QFileDialog.getSaveFileName(
            self, self.copy[7], str(Path(directory) / filename), "3ds Max installer (*.mzp)"
        )
        if target:
            destination = Path(target)
            if destination.suffix.lower() != ".mzp":
                destination = destination.with_name(destination.name + ".mzp")
                if destination.exists():
                    self.hub._set_status(self.copy[9], is_error=True)
                    return
            self.download_button.setEnabled(False)
            self.ignore_button.setEnabled(False)
            self.progress.setValue(0)
            self.progress.show()
            self.start("download", lambda report: download_installer(release, destination, report))

    def poll(self):
        while True:
            try:
                operation, result = self.events.get_nowait()
            except Empty:
                return
            if operation == "progress":
                self.progress.setValue(result)
                continue
            self.timer.stop()
            if operation == "download":
                self.ignore_button.setEnabled(True)
                self.download_button.setEnabled(True)
                self.progress.hide()
                self.hub._set_status(self.copy[8].format(result[0]) if result else self.copy[9],
                                        is_error=result is None)
            elif result and result[0] and (
                operation == "manual" or self.settings.value("ignoredVersion") != result[0][0]
            ):
                self.release = result[0]
                title, notes, ignore, download = self.copy[:4]
                self.title.setText(title.format(self.release[0]))
                self.notes_button.setText(notes)
                self.ignore_button.setText(ignore)
                self.download_button.setText(download)
                self.notes.setText("\n".join(f"• {note}" for note in self.release[1]))
                self.notes.hide()
                if operation == "manual":
                    self.hub._set_status(title.format(self.release[0]))
                self.show()
            elif operation == "manual":
                self.hub._set_status(self.copy[5] if result else self.copy[6], is_error=result is None)
