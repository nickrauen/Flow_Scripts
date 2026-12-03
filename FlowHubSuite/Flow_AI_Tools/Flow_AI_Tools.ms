/*
================================================================================
Script:       Flow_AI_Tools.ms
Version:      1.37.2
Last Updated: 2026-11-27
Description:  Loader oficial do Flow AI Tools
================================================================================
*/
global SCRIPT_VERSION = "1.37.2"

(
    local scriptDir = getFilenamePath (getSourceFileName())
    if scriptDir == "" do (
        scriptDir = (getDir #userScripts) + "\\Flow_AI_Tools\\"
        if not (doesFileExist scriptDir) do (
            scriptDir = @"C:\Users\Nick\Documents\Antigravity\Scripts\Flow_AI_Tools_Package\"
        )
    )

    -- Normaliza barras para evitar problemas de escape no Python
    local cleanDir = substituteString scriptDir "\\" "/"

    local pyCode = "import sys\n" + \
                   "import os\n" + \
                   "hub_path = '" + cleanDir + "'\n" + \
                   "if hub_path not in sys.path:\n" + \
                   "    sys.path.insert(0, hub_path)\n" + \
                   "import flow_ai_max_bridge\n" + \
                   "import flow_ai_styles\n" + \
                   "import flow_ai_scale_manager\n" + \
                   "import flow_ai_scale_dialog\n" + \
                   "import flow_ai_hub_window\n" + \
                   "import importlib\n" + \
                   "importlib.reload(flow_ai_max_bridge)\n" + \
                   "importlib.reload(flow_ai_styles)\n" + \
                   "importlib.reload(flow_ai_scale_manager)\n" + \
                   "importlib.reload(flow_ai_scale_dialog)\n" + \
                   "importlib.reload(flow_ai_hub_window)\n" + \
                   "flow_ai_hub_window.show_hub()\n"

    python.Execute pyCode
)
