macroScript IESFlowBrowser
category:"Flow_Scripts"
buttonText:"IES Flow Browser"
tooltip:"IES Flow Browser v1.0 • Navegador Fotométrico e Curvas Candela"
Icon:#("IES_Flow_Browser", 1)
(
    on execute do (
        local pyScript = (getDir #userScripts) + @"\IESFlowBrowser\ies_browser_launcher.py"
        if not doesFileExist pyScript do pyScript = (getDir #userScripts) + @"\IESFlowBrowser\launcher.py"
        if doesFileExist pyScript then (
            local py = execute ("py" + "thon")
            if py != undefined then py.executeFile pyScript else python.ExecuteFile pyScript
        ) else (
            messageBox ("IES Flow Browser nao encontrado em:
" + pyScript) title:"IES Flow Browser"
        )
    )
)
