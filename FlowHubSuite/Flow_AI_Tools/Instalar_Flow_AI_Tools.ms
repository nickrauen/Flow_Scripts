/*
================================================================================
INSTALADOR UNIVERSAL: Flow AI Tools v1.37.2
Version:      1.37.2
Last Updated: 2026-11-27
Desenvolvido para: Flow Scripts
================================================================================
Instalação 1-Clique Drag-and-Drop para Autodesk 3ds Max:
1. Copia arquivos para UserScripts\Flow_AI_Tools e UserIcons
2. Registra pastas de ícones nativos e re-inicializa ColorMan
3. Cria e registra o MacroScript nas categorias "Flow Scripts" e "Flow Tools"
4. Injeta oficialmente o botão com ícone exclusivo na Main Toolbar e recarrega o CUI
5. Abre imediatamente a interface do Flow AI Tools
================================================================================
*/
global SCRIPT_VERSION = "1.37.2"

(
    clearListener()
    format "=====================================================\n"
    format "Instalando Flow AI Tools v1.37.2...\n"
    format "=====================================================\n"

    local thisDir = getFilenamePath (getSourceFileName())
    if thisDir == "" do thisDir = @"C:\Users\Nick\Documents\Antigravity\Scripts\Flow_AI_Tools_Package\"
    
    local userScriptsDir = getDir #userScripts
    local userMacrosDir  = getDir #userMacros
    local userIconsDir   = getDir #userIcons

    local targetHubDir = userScriptsDir + "\\Flow_AI_Tools\\"
    makeDir targetHubDir all:true
    makeDir (targetHubDir + "ui\\") all:true
    makeDir (targetHubDir + "icons\\") all:true
    makeDir (targetHubDir + "assets\\") all:true

    local ignoredDirs = #(
        ".git", ".agent", "__pycache__", "scratch",
        "novos_previews_low poly", "previews_meshy_veiculos", "presentation_assets"
    )

    fn shouldIgnoreDir dirName = (
        local lowerName = toLower dirName
        for ig in ignoredDirs where lowerName == ig do return true
        false
    )

    fn copyDirectoryRecursively srcDir dstDir = (
        if (toLower (trimRight srcDir "\\/")) == (toLower (trimRight dstDir "\\/")) do return OK
        makeDir dstDir all:true
        local files = getFiles (srcDir + "*.*")
        for f in files do (
            local fnm = filenameFromPath f
            local dstF = dstDir + fnm
            if doesFileExist dstF do deleteFile dstF
            copyFile f dstF
        )
        local subDirs = getDirectories (srcDir + "*")
        for sd in subDirs do (
            local parts = filterString sd "\\/"
            local sName = parts[parts.count]
            if not (shouldIgnoreDir sName) do (
                copyDirectoryRecursively sd (dstDir + sName + "\\")
            )
        )
    )

    -- 1. Copia estrutura de arquivos do Hub
    copyDirectoryRecursively thisDir targetHubDir
    format "[OK] Arquivos copiados para: %\n" targetHubDir

    -- 2. Copia ícones para UserIcons do 3ds Max e registra pastas
    local iconsSrc = thisDir + "icons\\"
    if doesFileExist iconsSrc do (
        local iconFiles = getFiles (iconsSrc + "*.*")
        for f in iconFiles do (
            local fnm = filenameFromPath f
            local dstF = userIconsDir + "\\" + fnm
            if doesFileExist dstF do deleteFile dstF
            copyFile f dstF
        )
    )
    try ( colorman.registerIconFolder userIconsDir ) catch ()
    try ( colorman.registerIconFolder (targetHubDir + "icons\\") ) catch ()
    try ( colorman.reinitIcons() ) catch ()
    format "[OK] Ícones instalados e registrados em: %\n" userIconsDir

    -- 2b. Instala Preset de Viewport (Flow_AI_Preset.json) na pasta de Usuário do 3ds Max
    try (
        local maxVerYear = ((maxVersion())[1]/1000 + 1998) as string
        local vpPresetsDir = sysInfo.userProfileDir + @"\Autodesk\3ds Max " + maxVerYear + @"\User Settings\Viewport Settings Presets\"
        makeDir vpPresetsDir all:true
        local srcPreset = thisDir + "presets\\Flow_AI_Preset.json"
        if not (doesFileExist srcPreset) do srcPreset = targetHubDir + "presets\\Flow_AI_Preset.json"
        if doesFileExist srcPreset do (
            local dstPreset = vpPresetsDir + "Flow_AI_Preset.json"
            if doesFileExist dstPreset do deleteFile dstPreset
            copyFile srcPreset dstPreset
            format "[OK] Preset Flow_AI_Preset.json instalado com sucesso em: %\n" dstPreset
        )
    ) catch (
        format "[AVISO] Falha ao copiar preset de viewport: %\n" (getCurrentException())
    )

    -- 3. Cria e registra o MacroScript nativo do 3ds Max (Categorias "Flow Scripts" e "Flow Tools")
    local dstMacro = userMacrosDir + "\\Flow_Scripts-Flow_AI_Tools.mcr"
    local cleanTargetDir = substituteString targetHubDir "\\" "/"
    local mcrCode = "macroScript Flow_AI_Tools\n" + \
                    "category:\"Flow Scripts\"\n" + \
                    "buttonText:\"Flow AI Tools\"\n" + \
                    "tooltip:\"Flow AI Tools v1.37.2\"\n" + \
                    "Icon:#(\"Flow_AI_Tools\", 1)\n" + \
                    "(\n" + \
                    "    on execute do (\n" + \
                    "        python.Execute \"import sys\\n" + \
                    "p = '" + cleanTargetDir + "'\\n" + \
                    "if p not in sys.path: sys.path.insert(0, p)\\n" + \
                    "import flow_ai_max_bridge\\n" + \
                    "import flow_ai_styles\\n" + \
                    "import flow_ai_scale_manager\\n" + \
                    "import flow_ai_scale_dialog\\n" + \
                    "import flow_ai_hub_window\\n" + \
                    "import importlib\\n" + \
                    "importlib.reload(flow_ai_max_bridge)\\n" + \
                    "importlib.reload(flow_ai_styles)\\n" + \
                    "importlib.reload(flow_ai_scale_manager)\\n" + \
                    "importlib.reload(flow_ai_scale_dialog)\\n" + \
                    "importlib.reload(flow_ai_hub_window)\\n" + \
                    "flow_ai_hub_window.show_hub()\"\n" + \
                    "    )\n" + \
                    ")\n\n" + \
                    "macroScript Flow_AI_Tools\n" + \
                    "category:\"Flow Tools\"\n" + \
                    "buttonText:\"Flow AI Tools\"\n" + \
                    "tooltip:\"Flow AI Tools v1.37.2\"\n" + \
                    "Icon:#(\"Flow_AI_Tools\", 1)\n" + \
                    "(\n" + \
                    "    on execute do (\n" + \
                    "        python.Execute \"import sys\\n" + \
                    "p = '" + cleanTargetDir + "'\\n" + \
                    "if p not in sys.path: sys.path.insert(0, p)\\n" + \
                    "import flow_ai_max_bridge\\n" + \
                    "import flow_ai_styles\\n" + \
                    "import flow_ai_scale_manager\\n" + \
                    "import flow_ai_scale_dialog\\n" + \
                    "import flow_ai_hub_window\\n" + \
                    "import importlib\\n" + \
                    "importlib.reload(flow_ai_max_bridge)\\n" + \
                    "importlib.reload(flow_ai_styles)\\n" + \
                    "importlib.reload(flow_ai_scale_manager)\\n" + \
                    "importlib.reload(flow_ai_scale_dialog)\\n" + \
                    "importlib.reload(flow_ai_hub_window)\\n" + \
                    "flow_ai_hub_window.show_hub()\"\n" + \
                    "    )\n" + \
                    ")\n"
                    
    local f = createFile dstMacro
    if f != undefined do (
        format "%" mcrCode to:f
        close f
        fileIn dstMacro
        format "[OK] MacroScript registrado em 'Flow Scripts' e 'Flow Tools': %\n" dstMacro
    )

    -- 4. Injeta oficialmente na Toolbar ativa e em todos os Workspaces
    try (
        local activeCui = cui.getConfigFile()
        if activeCui == undefined do activeCui = ""
        local cleanActiveCui = substituteString activeCui "\\" "/"
        cleanActiveCui = substituteString cleanActiveCui "'" "\\'"

        local cuiScript = targetHubDir + "flow_ai_cui_manager.py"
        if doesFileExist cuiScript do (
            local pyCmd = "import sys\nimport os\n" + \
                          "p = '" + (substituteString cleanTargetDir "'" "\\'") + "'\n" + \
                          "if p not in sys.path: sys.path.insert(0, p)\n" + \
                          "try:\n" + \
                          "    import flow_ai_cui_manager\n" + \
                          "    import importlib\n" + \
                          "    importlib.reload(flow_ai_cui_manager)\n" + \
                          "    flow_ai_cui_manager.register_flow_ai_tools('" + cleanActiveCui + "')\n" + \
                          "except Exception as e:\n" + \
                          "    print('CUI Manager Error:', e)\n"
            python.Execute pyCmd
            
            -- Recarrega o CUI ativo do 3ds Max para exibir o botão imediatamente
            if activeCui != "" and doesFileExist activeCui do (
                try ( cui.loadConfig activeCui ) catch ()
            )
            
            -- Re-inicializa ícones no ColorMan
            try ( colorman.reinitIcons() ) catch ()
            
            -- Força comutação sutil de Workspace para forçar redesenho completo se necessário
            try (
                local curWs = WorkspaceManager.GetCurrentWorkspaceIdentifier()
                if curWs != undefined and curWs != "" do (
                    local count = WorkspaceManager.GetWorkspaceCount()
                    local altWs = undefined
                    for i = 1 to count while altWs == undefined do (
                        local wid = WorkspaceManager.GetWorkspaceIdentifier i
                        if wid != curWs do altWs = wid
                    )
                    if altWs != undefined do (
                        WorkspaceManager.SetCurrentWorkspaceByIdentifier altWs
                        WorkspaceManager.SetCurrentWorkspaceByIdentifier curWs
                    )
                )
            ) catch ()
            
            -- Salva a configuração atualizada
            try ( cui.saveConfig() ) catch ()
            try ( colorman.reinitIcons() ) catch ()

            format "[OK] Botão injetado e barra de ferramentas recarregada com sucesso.\n"
        )
    ) catch (
        format "[AVISO] Não foi possível injetar automaticamente na toolbar: %\n" (getCurrentException())
    )

    -- 5. Abre imediatamente a interface do Hub
    try (
        format "Abrindo Flow AI Tools...\n"
        local loaderPath = targetHubDir + "Flow_AI_Tools.ms"
        if doesFileExist loaderPath do fileIn loaderPath
    ) catch (
        format "[ERRO] Ao abrir o Hub: %\n" (getCurrentException())
    )

    format "=====================================================\n"
    format "INSTALAÇÃO CONCLUÍDA COM SUCESSO!\n"
    format "O botão 'Flow AI Tools' foi posicionado na barra do 3ds Max.\n"
    format "=====================================================\n"
)
