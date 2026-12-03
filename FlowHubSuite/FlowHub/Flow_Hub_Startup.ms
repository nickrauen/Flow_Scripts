/*
================================================================================
Flow Hub - Startup Loader
Garante o registro oficial do Flow Hub e da Toolbar ao abrir o 3ds Max.
================================================================================
*/

(
    global initFlowHubStartup

    fn initFlowHubStartup = (
        try (
            local scriptsDir = getDir #userScripts
            local pyScript = scriptsDir + @"\FlowHub\Flow_Hub.ms"
            if not (doesFileExist pyScript) do (
                pyScript = @"c:\Users\Nick\Documents\Antigravity\Scripts\FlowHub\Flow_Hub.ms"
            )

            if doesFileExist pyScript do (
                fileIn pyScript
            )
        ) catch (
            format "Flow Hub Startup Error: %\n" (getCurrentException())
        )
    )

    initFlowHubStartup()
)
