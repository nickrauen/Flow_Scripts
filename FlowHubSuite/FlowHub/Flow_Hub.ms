macroScript FlowHub
category:"Flow_Scripts"
buttonText:"Flow Hub"
tooltip:"Flow Hub v1.0.12"
Icon:#("FlowHub", 1)
(
    on execute do (
        local path = (getDir #userScripts) + @"\FlowHub\launcher.py"
        if not (doesFileExist path) do throw ("Launcher ausente: " + path)
        local clean = substituteString path "\\" "/"
        clean = substituteString clean "'" "\\'"
        python.Execute ("import runpy\nrunpy.run_path('" + clean + "', run_name='__main__')") throwOnError:true
    )
)
