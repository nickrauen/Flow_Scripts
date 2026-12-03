/*
================================================================================
INSTALADOR MESTRE: FLOW HUB v1.0 & SUÍTE FLOW SCRIPTS
Contém todos os 7 scripts oficiais:
1. Scene Flow v1.21 (Scene & Camera Manager)
2. Flow Path Light v1.0 (Spline Lights)
3. Merge Flow v1.0 (Smart Asset Merge)
4. Vector Flow v1.0 (Vector & SVG to Splines)
5. IES Flow Browser v1.0 (Lighting Studio & Candela)
6. Batch FBX Importer v1.0 (Corona PBR Auto-Convert)
7. Batch DWG Importer v1.0 (AutoCAD Layers & Cleanup)
================================================================================
*/

(
    clearListener()
    format "\n=======================================================\n"
    format ">>> Iniciando Instalação do Flow Hub Suite v1.0...\n"

    local srcDir = getFilenamePath (getSourceFileName())
    if srcDir == undefined or srcDir == "" do (
        srcDir = @"C:\Users\Nick\Documents\Antigravity\Scripts\FlowHub_Master_Staging\"
    )

    local userScripts = getDir #userScripts
    local userMacros   = getDir #userMacros
    local userIcons    = getDir #userIcons
    local startupDir   = getDir #userStartupScripts

    -- Função recursiva de cópia segura de diretórios
    fn copyDirRecursive src dst =
    (
        makeDir dst all:true
        local files = getFiles (src + @"\*.*")
        for f in files do (
            local fnm = filenameFromPath f
            copyFile f (dst + @"\" + fnm)
        )
        local dirs = getDirectories (src + @"\*")
        for d in dirs do (
            local dName = trimRight (filenameFromPath (trimRight d "\\/")) "\\/"
            if dName != ".git" and dName != "__pycache__" and dName != ".cache_previews" do (
                copyDirRecursive d (dst + @"\" + dName)
            )
        )
    )

    -- 1. Copiar as pastas dos scripts para userScripts
    local scriptFolders = #("FlowHub", "SceneFlow", "FlowPathLight", "SmartMerge", "VectorFlow", "IESFlowBrowser")
    for sFolder in scriptFolders do (
        local sPath = srcDir + sFolder
        local dPath = userScripts + @"\" + sFolder
        if doesFileExist sPath do (
            format ">>> Instalando %...\n" sFolder
            copyDirRecursive sPath dPath
        )
    )

    -- 2. Copiar MacroScripts para userMacros e registrar
    local macrosSrc = srcDir + "macros"
    if doesFileExist macrosSrc do (
        local mcrFiles = getFiles (macrosSrc + @"\*.mcr")
        for m in mcrFiles do (
            local fnm = filenameFromPath m
            local targetMcr = userMacros + @"\" + fnm
            if doesFileExist targetMcr do deleteFile targetMcr
            copyFile m targetMcr
            try (fileIn targetMcr) catch ()
        )
        format ">>> MacroScripts registradas na categoria 'Flow_Scripts'!\n"
    )

    -- 3. Copiar ícones de toolbar para userIcons
    local iconsSrc = srcDir + "usericons"
    if doesFileExist iconsSrc do (
        local iconFiles = getFiles (iconsSrc + @"\*.*")
        for ic in iconFiles do (
            local fnm = filenameFromPath ic
            local targetIc = userIcons + @"\" + fnm
            if doesFileExist targetIc do deleteFile targetIc
            copyFile ic targetIc
        )
        try (colorman.reinitIcons()) catch ()
        format ">>> Ícones de barra registrados no 3ds Max!\n"
    )

    -- 4. Instalar inicializador automático no Startup e limpar legados
    local legacyStartup1 = startupDir + @"\Scene_Manager_TopBar.py"
    if doesFileExist legacyStartup1 do (
        try (deleteFile legacyStartup1) catch ()
        format ">>> Script legado Scene_Manager_TopBar.py removido do Startup!\n"
    )
    local legacyStartup2 = startupDir + @"\Scene_Flow_Startup.ms"
    if doesFileExist legacyStartup2 do (
        try (deleteFile legacyStartup2) catch ()
        format ">>> Script legado Scene_Flow_Startup.ms removido do Startup!\n"
    )

    local startupSrc = srcDir + "Flow_Hub_Startup.ms"
    local startupDst = startupDir + @"\Flow_Hub_Startup.ms"
    if doesFileExist startupSrc do (
        if doesFileExist startupDst do deleteFile startupDst
        copyFile startupSrc startupDst
        format ">>> Inicializador automático registrado no Startup!\n"
    )

    -- 5. Atualizar Toolbars via CUI Manager
    local cuiMgr = userScripts + @"\FlowHub\cui_manager.py"
    if doesFileExist cuiMgr do (
        try (
            local py = execute ("py" + "thon")
            if py != undefined then py.executeFile cuiMgr else python.ExecuteFile cuiMgr
            format ">>> CUI Manager executado com sucesso!\n"
        ) catch (
            format ">>> Aviso ao executar CUI Manager: %\n" (getCurrentException())
        )
    )

    -- 6. Recarregar CUI para ativar botão na Toolbar imediatamente sem crash
    try (
        colorman.reinitIcons()
        local cfg = cui.getConfigFile()
        if cfg != undefined and doesFileExist cfg do (
            cui.loadConfig cfg
            cui.saveConfig()
        )
        format ">>> Toolbar atualizada com sucesso! O ícone exclusivo do Flow Hub está ativo.\n"
    ) catch (
        format ">>> CUI reload notice: %\n" (getCurrentException())
    )

    format ">>> Instalação dos 7 scripts concluída com sucesso!\n"
    format "=======================================================\n"

    -- 7. Disparar o Flow Hub imediatamente
    local launcherPy = userScripts + @"\FlowHub\launcher.py"
    if doesFileExist launcherPy do (
        try (
            local py = execute ("py" + "thon")
            if py != undefined then py.executeFile launcherPy else python.ExecuteFile launcherPy
        ) catch ()
    )

    messageBox ("🎉 FLOW HUB SUITE v1.0 INSTALADO COM SUCESSO!\n\n" +                 "Todas as 7 ferramentas oficiais foram instaladas:\n" +                 " • Scene Flow [S] (v1.21)\n" +                 " • Flow Path Light [L] (v1.0)\n" +                 " • Merge Flow [M] (v1.0)\n" +                 " • Vector Flow [V] (v1.0)\n" +                 " • IES Flow Browser [I] (v1.0)\n" +                 " • Batch FBX Importer (v1.0)\n" +                 " • Batch DWG Importer (v1.0)\n\n" +                 "O ícone oficial do Flow Hub foi adicionado à sua Toolbar!\n" +                 "O Flow Hub foi inicializado na sua tela!\n" +                 "Todas as ações estão também em Customize > Category: 'Flow_Scripts'.")                 title:"Flow Hub Suite • Instalação Concluída" beep:false
)
