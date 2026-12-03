/*
================================================================================
Flow Hub Suite - Automatic Startup Initializer
================================================================================
*/
(
    local cuiMgr = (getDir #userScripts) + @"\FlowHub\cui_manager.py"
    if doesFileExist cuiMgr do (
        try (
            local py = execute ("py" + "thon")
            if py != undefined then py.executeFile cuiMgr else python.ExecuteFile cuiMgr
        ) catch ()
    )
)
