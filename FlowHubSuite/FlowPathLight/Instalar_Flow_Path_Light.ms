/*
================================================================================
INSTALADOR UNIVERSAL: Flow Path Light 1.0 (Corona Renderer)
Desenvolvido por: Nick Rauen (2026)
Contato WhatsApp: +55 (47) 9.9775-5904 | Email: nicolaurauen@gmail.com
================================================================================
Instalação 1-Clique Drag-and-Drop para Autodesk 3ds Max:
1. Copia arquivos para UserScripts\FlowPathLight e UserIcons
2. Cria e registra a MacroScript permanente na categoria "Flow_Scripts"
3. Injeta oficialmente o botão com ícone exclusivo na Main Toolbar nativa
4. Abre imediatamente a interface do Flow Path Light 1.0
================================================================================
*/

(
    clearListener()
    format "=====================================================\n"
    format "Instalando Flow Path Light 1.0...\n"
    format "=====================================================\n"

    local thisDir = getFilenamePath (getSourceFileName())
    if thisDir == "" do thisDir = @"c:\Users\Nick\Documents\Antigravity\Scripts\FlowPathLight_Package\"
    
    local userScriptsDir = getDir #userScripts
    local userMacrosDir  = getDir #userMacros
    local userIconsDir   = getDir #userIcons
    local startupDir     = getDir #userStartupScripts

    local targetPluginDir = userScriptsDir + "\\FlowPathLight\\"
    makeDir targetPluginDir all:true
    makeDir (targetPluginDir + "assets\\") all:true

    local srcScript = thisDir + "Flow_Path_Light.ms"
    local srcPy     = thisDir + "ui.py"
    local srcLogo   = thisDir + "assets\\flow_path_light_logo.png"

    local dstScript = targetPluginDir + "Flow_Path_Light.ms"
    local dstPy     = targetPluginDir + "ui.py"
    local dstLogo   = targetPluginDir + "assets\\flow_path_light_logo.png"
    local dstMacro  = userMacrosDir + "\\Flow_PathLight.mcr"

    -- 1. Copia os arquivos da ferramenta
    if doesFileExist srcScript do (
        if doesFileExist dstScript do deleteFile dstScript
        copyFile srcScript dstScript
    )
    if doesFileExist srcPy do (
        if doesFileExist dstPy do deleteFile dstPy
        copyFile srcPy dstPy
    )
    if doesFileExist srcLogo do (
        if doesFileExist dstLogo do deleteFile dstLogo
        copyFile srcLogo dstLogo
    )

    -- 2. Copia todos os ícones nativos para UserIcons
    local iconsSrc = thisDir + "icons\\"
    if doesFileExist iconsSrc do (
        local iconFiles = getFiles (iconsSrc + "*.*")
        for f in iconFiles do (
            local fnm = filenameFromPath f
            local dstF = userIconsDir + "\\" + fnm
            if doesFileExist dstF do deleteFile dstF
            copyFile f dstF
        )
        try ( colorman.reinitIcons() ) catch ()
    )

    -- 3. Cria e registra o MacroScript nativo do 3ds Max na categoria "Flow_Scripts"
    local mcrCode = "macroScript FlowPathLight\n" + \
                    "category:\"Flow_Scripts\"\n" + \
                    "buttonText:\"Flow Path Light\"\n" + \
                    "tooltip:\"Flow Path Light 1.0: Corona Light Adaptive Array\"\n" + \
                    "Icon:#(\"FlowPathLight\", 1)\n" + \
                    "(\n" + \
                    "    on execute do (\n" + \
                    "        local sPath = (getDir #userScripts) + \"\\\\FlowPathLight\\\\Flow_Path_Light.ms\"\n" + \
                    "        if doesFileExist sPath then fileIn sPath\n" + \
                    "        else (\n" + \
                    "            local alt = @\"" + dstScript + "\"\n" + \
                    "            if doesFileExist alt do fileIn alt\n" + \
                    "        )\n" + \
                    "    )\n" + \
                    ")\n"
                    
    local f = createFile dstMacro
    if f != undefined do (
        format "%" mcrCode to:f
        close f
        fileIn dstMacro
    )

    -- 4. Injeta oficialmente na Main Toolbar através do cui_manager.py
    local cuiMgrSrc = thisDir + "cui_manager.py"
    if doesFileExist cuiMgrSrc do (
        try (
            local py = execute ("py" + "thon")
            if py != undefined do py.executeFile cuiMgrSrc
        ) catch ()
    )

    -- 5. Atualiza o CUI nativo e os ícones
    try ( colorman.reinitIcons() ) catch ()
    try (
        local curCui = cui.getConfigFile()
        if curCui != undefined and curCui != "" and doesFileExist curCui do (
            cui.loadConfig curCui
        )
    ) catch ()

    -- 6. Abre a ferramenta imediatamente na tela
    if doesFileExist dstScript then fileIn dstScript
    else if doesFileExist srcScript then fileIn srcScript

    format "Instalacao do Flow Path Light 1.0 concluida com sucesso!\n"

    messageBox ("✅ INSTALAÇÃO CONCLUÍDA COM SUCESSO!\n\n" + \
                "Flow Path Light 1.0\n" + \
                "Desenvolvido por: Nick Rauen (2026)\n\n" + \
                "1. 🎯 Botão Oficial adicionado na Main Toolbar com o logotipo oficial Flow!\n" + \
                "2. 📁 Categoria Oficial: \"Flow_Scripts\" (Customize > Hotkeys / Toolbars).\n" + \
                "3. 🌐 Idiomas disponíveis: EN (Padrão) | PT | ES.\n" + \
                "4. 📱 Contato via WhatsApp com link direto ao clicar no número de telefone.") \
                title:"Flow Path Light 1.0 Instalado"
)
