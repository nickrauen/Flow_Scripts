macroScript Scene_Flow
category:"Flow_Scripts"
buttonText:"Scene Flow"
tooltip:"Scene Flow v2.0: Câmeras, Sol, Aspecto, Layers, Modo Simples, Cores e Multisseleção"
Icon:#("SceneFlow", 1)
(
	on execute do (
		local pyLauncher = @"C:\ProgramData\Autodesk\ApplicationPlugins\SceneFlow\Contents\scripts\MaxSceneManager\launcher.py"
		if doesFileExist pyLauncher then (
			local py = execute ("py" + "thon")
			if py != undefined then (
				py.executeFile pyLauncher
			) else (
				python.ExecuteFile pyLauncher
			)
		) else (
			messageBox ("Arquivo não encontrado: " + pyLauncher) title:"Scene Flow - Erro"
		)
	)
)

macroScript Corona_SceneFlow
category:"Flow_Scripts"
buttonText:"Scene Flow"
tooltip:"Scene Flow v2.0: Câmeras, Sol, Aspecto, Layers, Modo Simples, Cores e Multisseleção"
Icon:#("SceneFlow", 1)
(
	on execute do (
		local pyLauncher = @"C:\ProgramData\Autodesk\ApplicationPlugins\SceneFlow\Contents\scripts\MaxSceneManager\launcher.py"
		if doesFileExist pyLauncher then (
			local py = execute ("py" + "thon")
			if py != undefined then (
				py.executeFile pyLauncher
			) else (
				python.ExecuteFile pyLauncher
			)
		) else (
			messageBox ("Arquivo não encontrado: " + pyLauncher) title:"Scene Flow - Erro"
		)
	)
)

macroScript Corona_SceneManager
category:"Flow_Scripts"
buttonText:"Scene Flow"
tooltip:"Scene Flow v2.0: Câmeras, Sol, Aspecto, Layers, Modo Simples, Cores e Multisseleção"
Icon:#("SceneFlow", 1)
(
	on execute do (
		local pyLauncher = @"C:\ProgramData\Autodesk\ApplicationPlugins\SceneFlow\Contents\scripts\MaxSceneManager\launcher.py"
		if doesFileExist pyLauncher then (
			local py = execute ("py" + "thon")
			if py != undefined then (
				py.executeFile pyLauncher
			) else (
				python.ExecuteFile pyLauncher
			)
		) else (
			messageBox ("Arquivo não encontrado: " + pyLauncher) title:"Scene Flow - Erro"
		)
	)
)
