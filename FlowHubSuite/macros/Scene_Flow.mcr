macroScript SceneFlow
category:"Flow_Scripts"
buttonText:"Scene Flow"
tooltip:"Scene Flow v2.0 • Gerenciador de Cenas, Câmeras, Sol e HDRI"
Icon:#("Scene_Flow", 1)
(
    on execute do (
        local pyScript = (getDir #userScripts) + @"\SceneFlow\MaxSceneManager\scene_flow_launcher.py"
        if not doesFileExist pyScript do pyScript = (getDir #userScripts) + @"\SceneFlow\MaxSceneManager\launcher.py"
        if doesFileExist pyScript then (
            local py = execute ("py" + "thon")
            if py != undefined then py.executeFile pyScript else python.ExecuteFile pyScript
        ) else (
            messageBox ("Scene Flow nao encontrado em:
" + pyScript) title:"Scene Flow"
        )
    )
)
