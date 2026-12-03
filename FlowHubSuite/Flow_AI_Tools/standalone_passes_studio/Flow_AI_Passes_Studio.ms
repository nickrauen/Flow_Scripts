/*
================================================================================
Script:       Flow_AI_Passes_Studio.ms
Version:      1.0.1
Last Updated: 2026-11-19
Description:  Launcher independente para o Flow AI Passes & Vision Studio
================================================================================
*/
global SCRIPT_VERSION = "1.0.1"

macroScript Flow_AI_Passes_Studio
category:"Flow Scripts"
tooltip:"Flow AI - Passes & Vision Studio"
buttonText:"Flow Passes Studio"
(
    on execute do
    (
        try
        (
            local scriptPath = getFilenamePath (getSourceFileName())
            if scriptPath == "" do (
                scriptPath = @"c:\Users\Nick\Documents\Antigravity\Flow_AI_Tools\standalone_passes_studio\"
            )
            local cleanPath = substituteString scriptPath @"\" @"\\"
            
            local pyCmd = "import sys\n"
            pyCmd += "p = r'" + cleanPath + "'\n"
            pyCmd += "if p not in sys.path: sys.path.insert(0, p)\n"
            pyCmd += "import flow_passes_studio_window as studio_win\n"
            pyCmd += "import importlib; importlib.reload(studio_win)\n"
            pyCmd += "win = studio_win.show_studio_window()\n"
            
            python.Execute pyCmd
        )
        catch
        (
            messageBox ("Erro ao iniciar o AI Passes Studio:\n" + getCurrentException()) title:"Flow AI Studio"
        )
    )
)

-- Executa automaticamente ao arrastar para a viewport ou rodar o script
(
    try
    (
        local scriptPath = getFilenamePath (getSourceFileName())
        if scriptPath == "" do (
            scriptPath = @"c:\Users\Nick\Documents\Antigravity\Flow_AI_Tools\standalone_passes_studio\"
        )
        local cleanPath = substituteString scriptPath @"\" @"\\"
        
        local pyCmd = "import sys\n"
        pyCmd += "p = r'" + cleanPath + "'\n"
        pyCmd += "if p not in sys.path: sys.path.insert(0, p)\n"
        pyCmd += "import flow_passes_studio_window as studio_win\n"
        pyCmd += "import importlib; importlib.reload(studio_win)\n"
        pyCmd += "win = studio_win.show_studio_window()\n"
        
        python.Execute pyCmd
    )
    catch
    (
        format "Erro ao executar launcher: %\n" (getCurrentException())
    )
)
