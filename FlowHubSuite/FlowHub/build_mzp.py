import zipfile
import os

base_dir = r"C:\Users\Nick\Documents\Antigravity\Scripts\FlowHub"
mzp_path = os.path.join(base_dir, "Flow_Hub_1.0.mzp")

mzp_run_content = """name "Flow Hub"
version 1.0
copy "*.*" to "$userscripts\\FlowHub\\"
copy "Flow_Hub_Startup.ms" to "$userstartupScripts\\"
run "$userscripts\\FlowHub\\Flow_Hub.ms"
"""

mzp_run_file = os.path.join(base_dir, "mzp.run")
with open(mzp_run_file, "w", encoding="utf-8") as f:
    f.write(mzp_run_content)

files_to_pack = [
    "flow_hub_core.py",
    "flow_hub_hud.py",
    "flow_hub_ui.py",
    "launcher.py",
    "Flow_Hub.ms",
    "Flow_Hub_Startup.ms",
    "Instalar_Flow_Hub.ms",
    "mzp.run"
]

with zipfile.ZipFile(mzp_path, "w", zipfile.ZIP_DEFLATED) as z:
    for f in files_to_pack:
        file_path = os.path.join(base_dir, f)
        if os.path.exists(file_path):
            z.write(file_path, f)

print(f"MZP package created successfully at: {mzp_path} ({os.path.getsize(mzp_path)} bytes)")
