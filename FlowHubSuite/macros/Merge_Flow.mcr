macroScript MergeFlow
category:"Flow_Scripts"
buttonText:"Merge Flow"
tooltip:"Merge Flow v1.0 • Importador Inteligente de Arquivos 3ds Max"
Icon:#("Merge_Flow", 1)
(
    on execute do (
        local pyScript = (getDir #userScripts) + @"\SmartMerge\smart_merge_launcher.py"
        if not doesFileExist pyScript do pyScript = (getDir #userScripts) + @"\SmartMerge\launcher.py"
        if doesFileExist pyScript then (
            local py = execute ("py" + "thon")
            if py != undefined then py.executeFile pyScript else python.ExecuteFile pyScript
        ) else (
            messageBox ("Merge Flow nao encontrado em:
" + pyScript) title:"Merge Flow"
        )
    )
)
