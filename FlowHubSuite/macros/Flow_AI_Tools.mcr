macroScript Flow_AI_Tools
category:"Flow_Scripts"
buttonText:"Flow AI Tools"
tooltip:"Flow AI Tools v1.34.4 • Fluxo AI Viewport, Guias, Mirror e Escala"
Icon:#("Flow_AI_Tools", 1)
(
    on execute do (
        local hubDir = (getDir #userScripts) + "\\Flow_AI_Tools\\"
        local cleanDir = substituteString hubDir "\\" "/"
        python.Execute ("import sys\np = '" + cleanDir + "'\nif p not in sys.path: sys.path.insert(0, p)\nimport flow_ai_max_bridge, flow_ai_styles, flow_ai_scale_manager, flow_ai_scale_dialog, flow_ai_hub_window, importlib\nimportlib.reload(flow_ai_max_bridge)\nimportlib.reload(flow_ai_styles)\nimportlib.reload(flow_ai_scale_manager)\nimportlib.reload(flow_ai_scale_dialog)\nimportlib.reload(flow_ai_hub_window)\nflow_ai_hub_window.show_hub()")
    )
)
