(
    local pyFile = @"c:\Users\Nick\Documents\Antigravity\Scripts\MaxSceneManager\clean_qt_button.py"
    if doesFileExist pyFile then (
        local py = execute ("py" + "thon")
        if py != undefined then (
            py.executeFile pyFile
        )
    )
    -- Also stop .NET timer if running
    try ( global sf_startup_timer; sf_startup_timer.Stop(); sf_startup_timer.Dispose() ) catch ()
    -- Remove callbacks
    try ( callbacks.removeScripts id:#SceneFlowStartupCallbacks ) catch ()
    try ( callbacks.removeScripts id:#SceneManagerStartupCallbacks ) catch ()
    format "Cleanup MS completed.\n"
)
