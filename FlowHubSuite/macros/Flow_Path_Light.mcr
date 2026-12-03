macroScript FlowPathLight
category:"Flow_Scripts"
buttonText:"Flow Path Light"
tooltip:"Flow Path Light v1.0 • Distribuição Adaptativa de Luzes em Splines"
Icon:#("Flow_Path_Light", 1)
(
    on execute do (
        local pyScript = (getDir #userScripts) + @"\FlowPathLight\flow_path_light_launcher.py"
        if not doesFileExist pyScript do pyScript = (getDir #userScripts) + @"\FlowPathLight\ui.py"
        if doesFileExist pyScript then (
            local py = execute ("py" + "thon")
            if py != undefined then py.executeFile pyScript else python.ExecuteFile pyScript
        ) else (
            messageBox ("Flow Path Light nao encontrado em:
" + pyScript) title:"Flow Path Light"
        )
    )
)
