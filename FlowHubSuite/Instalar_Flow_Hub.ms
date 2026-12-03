/*
Flow Hub Suite
Version: 1.0.12
Last Updated: 2026-11-27
*/
global SCRIPT_VERSION = "1.0.12"


(
    format "\n=======================================================\n"
    format ">>> Iniciando Instalação do Flow Hub Suite v1.0.12...\n"

    local srcDir = getFilenamePath (getSourceFileName())
    if srcDir == undefined or srcDir == "" do throw "Pasta do instalador não encontrada."

    local userScripts = getDir #userScripts
    local userMacros   = getDir #userMacros
    local userIcons    = getDir #userIcons
    local startupDir   = getDir #userStartupScripts

    local ioFile = dotNetClass "System.IO.File"
    local ioDir = dotNetClass "System.IO.Directory"

    -- Função recursiva de cópia segura de diretórios
    fn copyDirRecursive src dst =
    (
        makeDir dst all:true
        local files = getFiles (src + @"\*.*")
        for f in files do (
            local fnm = filenameFromPath f
            ioFile.Copy f (dst + @"\" + fnm) true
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
    local scriptFolders = #("FlowHub", "SceneFlow", "FlowPathLight", "SmartMerge", "VectorFlow", "IESFlowBrowser", "Flow_AI_Tools")
    for sFolder in scriptFolders do (
        local sPath = srcDir + sFolder
        local dPath = userScripts + @"\" + sFolder
        if not (ioDir.Exists sPath) do throw ("Componente ausente: " + sFolder)
        (
            format ">>> Instalando %...\n" sFolder
            copyDirRecursive sPath dPath
        )
    )

    -- 2. Copiar MacroScripts para userMacros e registrar
    local macrosSrc = srcDir + "macros"
    if not (ioDir.Exists macrosSrc) do throw "Pasta de macros ausente."
    (
        local mcrFiles = getFiles (macrosSrc + @"\*.mcr")
        for m in mcrFiles do (
            local fnm = filenameFromPath m
            local targetMcr = userMacros + @"\" + fnm
            ioFile.Copy m targetMcr true
            fileIn targetMcr
        )
        format ">>> MacroScripts registradas na categoria 'Flow_Scripts'!\n"
    )

    -- 3. Copiar ícones de toolbar para userIcons
    local iconsSrc = srcDir + "usericons"
    if not (ioDir.Exists iconsSrc) do throw "Pasta de ícones ausente."
    (
        local iconFiles = getFiles (iconsSrc + @"\*.*")
        for ic in iconFiles do (
            local fnm = filenameFromPath ic
            local targetIc = userIcons + @"\" + fnm
            ioFile.Copy ic targetIc true
        )
        try (colorman.reinitIcons()) catch ()
        format ">>> Ícones de barra registrados no 3ds Max!\n"
    )

    -- 4. Instalar inicializador automático no Startup
    local startupSrc = srcDir + "Flow_Hub_Startup.ms"
    local startupDst = startupDir + @"\Flow_Hub_Startup.ms"
    if not (doesFileExist startupSrc) do throw "Inicializador ausente."
    (
        ioFile.Copy startupSrc startupDst true
        format ">>> Inicializador automático registrado no Startup!\n"
    )

    -- 5. Atualizar Toolbars via CUI Manager
    local cuiMgr = userScripts + @"\FlowHub\cui_manager.py"
    if not (doesFileExist cuiMgr) do throw "Gerenciador de toolbar ausente."
    python.ExecuteFile cuiMgr throwOnError:true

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

    local launcherPy = userScripts + @"\FlowHub\launcher.py"
    if not (doesFileExist launcherPy) do throw "Launcher do Flow Hub ausente."
    local cleanLauncher = substituteString launcherPy "\\" "/"
    cleanLauncher = substituteString cleanLauncher "'" "\\'"
    python.Execute ("import runpy\nrunpy.run_path('" + cleanLauncher + "', run_name='__main__')") throwOnError:true
    format ">>> Instalação do Flow Hub Suite v1.0.12 concluída.\n"
    true
)
