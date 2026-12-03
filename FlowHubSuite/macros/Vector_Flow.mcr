macroScript VectorFlow
category:"Flow_Scripts"
buttonText:"Vector Flow"
tooltip:"Vector Flow v1.0 • Conversor de Vetores (AI, SVG, PDF) em Splines"
Icon:#("VectorFlow", 1)
(
    on execute do (
        local pyScript = (getDir #userScripts) + @"\VectorFlow\VectorFlow.py"
        if doesFileExist pyScript then (
            local py = execute ("py" + "thon")
            if py != undefined then py.executeFile pyScript else python.ExecuteFile pyScript
        ) else (
            messageBox ("Vector Flow nao encontrado em:
" + pyScript) title:"Vector Flow"
        )
    )
)
