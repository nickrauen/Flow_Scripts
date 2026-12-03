# -*- coding: utf-8 -*-
"""Build and distribute the Flow AI Tools installer.

Version: 1.37.2
Last Updated: 2026-11-27
"""
import filecmp
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import zipfile

__version__ = SCRIPT_VERSION = "1.37.2"

WORKSPACE = Path(__file__).resolve().parent
SCRIPTS = Path(r"C:\Users\Nick\Documents\Antigravity\Scripts")
STAGING = SCRIPTS / "Flow_AI_Tools_Package"
DRIVE = Path(r"G:\Meu Drive\Flow_Script")
USER_SCRIPTS = Path(os.environ["LOCALAPPDATA"]) / "Autodesk" / "3dsMax" / "2024 - 64bit" / "ENU" / "scripts"

EXCLUDED_DIRS = (".git", ".agent", "__pycache__", "scratch", "novos_Previews_low poly",
                 "previews_meshy_veiculos", "presentation_assets")
EXCLUDED_FILES = ("*.pyc", "test_*.png", "crop_*.png", "max_screen_*.png", "slide_*.png",
                  "viewport_*.png", "thumb_*.png", "all_vehicle_*.png", "comparativo_*.png",
                  "comparison_*.png", "hub_*.png", "proposta_*.png")
REQUIRED = (
    "flow_ai_updates.py",
    "manuals/Flow-AI-Tools-Manual-PT.pdf", "manuals/Flow-AI-Tools-Manual-EN.pdf", "manuals/Flow-AI-Tools-Manual-ES.pdf",
    "mzp.run", "version.json", "CHANGELOG.md", "Flow_AI_Tools.ms", "Instalar_Flow_AI_Tools.ms",
    "flow_ai_hub_window.py", "flow_ai_hub_pin.py", "flow_ai_styles.py", "flow_ai_ui_scale.py", "flow_ai_floating_header.py", "flow_ai_spinbox.py",
    "flow_ai_max_bridge.py", "flow_ai_comp_guides.ms", "flow_ai_scale_manager.py",
    "flow_ai_scale_dialog.py", "ui/flow_ai_scale_dialog.py", "flow_ai_camera_settings.py", "flow_ai_camera_bridge.py", "flow_ai_camera_objects.py",
    "flow_ai_viewport_mirror.py", "flow_ai_viewport_mirror.ms", "icons/flow_ai_logo.png", "icons/camera_view.svg",
    "icons/camera_settings.svg", "icons/viewport_mirror.svg", "icons/pin.svg", "icons/close.svg",
    "icons/refresh.svg", "icons/pick_face.svg", "icons/ui_scale_chevron.svg",
)


def sync_tree(source, destination, allowed_root):
    resolved = destination.resolve()
    root = allowed_root.resolve()
    if root not in resolved.parents or resolved == source.resolve() or resolved in source.resolve().parents:
        raise ValueError(f"Destino de sincronização inválido: {destination}")
    result = subprocess.run(
        ["robocopy", str(source), str(destination), "/MIR", "/XJ", "/R:2", "/W:2",
         "/XD", *EXCLUDED_DIRS, "/XF", *EXCLUDED_FILES, "/NFL", "/NDL", "/NJH", "/NJS", "/NP"],
        capture_output=True, text=True, errors="replace",
    )
    if result.returncode >= 8:
        raise RuntimeError(f"Robocopy ({result.returncode}) em {destination}: {result.stdout} {result.stderr}")
    for name in REQUIRED:
        if not filecmp.cmp(source / name, destination / name, shallow=False):
            raise RuntimeError(f"Arquivo divergente em {destination}: {name}")
    print(f"[SYNC] {destination}", flush=True)


def build(version):
    manifest = (
        'name "Flow AI Tools"\n'
        'version 1.0\n'
        f'description "Flow AI Tools v{version} - AI Viewport Studio Workflow & Scene Prep"\n\n'
        'extract to "$temp\\FlowAIToolsInstaller"\n'
        'run "Instalar_Flow_AI_Tools.ms"\n'
        'drop "Instalar_Flow_AI_Tools.ms"\n'
        'clear temp on reset\n'
    )
    (WORKSPACE / "mzp.run").write_text(manifest, encoding="ascii")
    if WORKSPACE.resolve() != STAGING.resolve():
        sync_tree(WORKSPACE, STAGING, SCRIPTS)
    output = SCRIPTS / f"Flow_AI_Tools_v{version}.mzp"
    temporary = output.with_suffix(".mzp.tmp")
    excluded = {name.casefold() for name in EXCLUDED_DIRS}
    try:
        with zipfile.ZipFile(temporary, "w", zipfile.ZIP_DEFLATED) as archive:
            for directory, folders, files in os.walk(STAGING):
                folders[:] = [name for name in folders if name.casefold() not in excluded]
                for name in files:
                    path = Path(directory) / name
                    if not any(path.match(pattern) for pattern in EXCLUDED_FILES):
                        archive.write(path, path.relative_to(STAGING).as_posix())
        with zipfile.ZipFile(temporary) as archive:
            missing = set(REQUIRED).difference(archive.namelist())
            damaged = archive.testzip()
            if missing or damaged:
                raise RuntimeError(f"Pacote inválido: faltando={sorted(missing)}, corrompido={damaged}")
        temporary.replace(output)
    finally:
        temporary.unlink(missing_ok=True)
    print(f"[MZP] {output} ({output.stat().st_size / 1024 ** 2:.2f} MiB)", flush=True)
    return output


def distribute(output, push_drive=False):
    if USER_SCRIPTS.is_dir():
        sync_tree(STAGING, USER_SCRIPTS / "Flow_AI_Tools", USER_SCRIPTS)
    else:
        print(f"[AVISO] UserScripts indisponível: {USER_SCRIPTS}", flush=True)

    if not push_drive:
        return

    if not DRIVE.is_dir():
        print(f"[AVISO] Google Drive indisponível: {DRIVE}", flush=True)
        return
    distribution = DRIVE / "03_Flow_AI_Tools (Instalador Atual)"
    dev = DRIVE / "z_Desenvolvimento_Fonte"
    bundle_scripts = DRIVE / "02_Flow_Suite (Completo)" / "Flow_Suite_Package"
    sync_tree(STAGING, dev / STAGING.name, DRIVE)
    shutil.copy2(STAGING / "Instalar_Flow_AI_Tools.ms", dev / "Instalar_Flow_AI_Tools.ms")
    if bundle_scripts.is_dir():
        sync_tree(STAGING, bundle_scripts / "Flow_AI_Tools", DRIVE)
    else:
        print(f"[AVISO] Bundle indisponível: {bundle_scripts}", flush=True)

    distribution.mkdir(parents=True, exist_ok=True)
    current = distribution / output.name
    pending = current.with_suffix(".mzp.tmp")
    try:
        shutil.copy2(output, pending)
        if not filecmp.cmp(output, pending, shallow=False):
            raise RuntimeError(f"Instalador copiado com divergência: {pending}")
        pending.replace(current)
    finally:
        pending.unlink(missing_ok=True)
    for old in distribution.glob("*.mzp"):
        if old != current:
            match = re.search(r"v(\d+\.\d+\.\d+)", old.name)
            folder = DRIVE / "z_Historico_Versoes" / (f"v{match[1]}" if match else "outras_versoes")
            folder.mkdir(parents=True, exist_ok=True)
            old.replace(folder / old.name)
            print(f"[ARQUIVADO] {folder / old.name}", flush=True)
    print(f"[DRIVE] {current}", flush=True)


if __name__ == "__main__":
    import sys
    version = json.loads((WORKSPACE / "version.json").read_text(encoding="utf-8"))["version"]
    distribute(build(version), push_drive=("--drive" in sys.argv))

