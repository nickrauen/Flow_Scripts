/*
================================================================================
Script:       Flow_Path_Light.ms
Version:      1.0.0
Last Updated: 2026-11-14
Description:  Script principal e loader do Flow Path Light
================================================================================
*/
global SCRIPT_VERSION = "1.0.0"

(
    local thisDir = getFilenamePath (getSourceFileName())
    if thisDir == undefined or thisDir == "" do (
        thisDir = (getDir #userScripts) + "\\FlowPathLight\\"
    )

    local pyLauncher = thisDir + "ui.py"
    if not (doesFileExist pyLauncher) do (
        pyLauncher = (getDir #userScripts) + "\\FlowPathLight\\ui.py"
    )
    if not (doesFileExist pyLauncher) do (
        pyLauncher = @"c:\Users\Nick\Documents\Antigravity\Scripts\FlowPathLight_Package\ui.py"
    )

    if doesFileExist pyLauncher then (
        local py = execute ("py" + "thon")
        if py != undefined then (
            py.executeFile pyLauncher
        ) else (
            python.ExecuteFile pyLauncher
        )
    ) else (
        messageBox ("Arquivo não encontrado: " + pyLauncher) title:"Flow Path Light - Erro"
    )
)
