/*
================================================================================
Script:       flow_ai_comp_guides.ms
Version:      1.30.0
Last Updated: 2026-11-25
Description:  Viewport Composition Guides Overlay for Autodesk 3ds Max
================================================================================
*/

global Flow_AI_CompGuides_SourceVersion = "1.30.0"
global Flow_AI_CompGuides

(
    struct Flow_AI_CompGuides_Def (
        -- Estados das guias
        thirds = false,
        diagonals = false,
        golden = false,
        triangle = false,
        spiral = false,
        cross = false,
        diagthirds = false,
        custom = false,
        
        -- Controle de Visibilidade e Bloqueio de Viewport (v1.18.3)
        locked_viewport = 1,        -- 0 = Auto (câmera/render), 1..N = Viewport específica
        lock_to_render_view = true,
        saved_guides = #(),
        is_hidden = false,
        current_rig_sig = "",       -- Assinatura de estado do Rig (câmera + aspect + guias)
        capture_suspended = false,

        -- Parâmetros extras
        custom_x = 4,
        custom_y = 4,
        spiral_zoom = 0,
        spiral_shift_x = 0,
        spiral_shift_y = 0,
        spiral_mode = 0,
        triangle_mode = 0,
        
        -- Cores oficiais (iguais ao TheFactionCGI)
        clr_custom = (color 0 255 0),       -- Verde
        clr_thirds = (color 255 255 0),     -- Amarelo
        clr_diagonals = (color 255 0 0),   -- Vermelho
        clr_golden = (color 255 165 0),    -- Laranja
        clr_triangle = (color 0 255 255),  -- Ciano
        clr_spiral = (color 255 255 255),  -- Branco
        clr_cross = (color 0 80 255),      -- Azul
        clr_diagthirds = (color 255 0 255),-- Magenta
        
        goldenRatio = 1.6180339887,
        inverseGoldenRatio = 0.6180339887,
        rectangles = #(),
        
        -- Identificação da Viewport Principal / Render Locked
        fn getTargetViewport = (
            -- 0. Se houver uma viewport explicitamente travada pelo usuário (1..N)
            if Flow_AI_CompGuides.locked_viewport > 0 and Flow_AI_CompGuides.locked_viewport <= viewport.numViews do (
                return Flow_AI_CompGuides.locked_viewport
            )
            -- 1. Se render settings estiver travado em uma viewport (rendUseActiveView == false)
            if not rendUseActiveView and rendViewIndex > 0 and rendViewIndex <= viewport.numViews do (
                return rendViewIndex
            )
            -- 2. Se houver alguma viewport com câmera na cena
            for v = 1 to viewport.numViews do (
                if (viewport.getCamera index:v) != undefined do return v
            )
            -- 3. Caso contrário, viewport ativa
            return viewport.activeViewport
        ),

        -- Câmera Alvo para o Rig 3D de Guias (Garante persistência contínua independente de qual viewport está ativa)
        fn getTargetCamera = (
            local targetVp = Flow_AI_CompGuides.getTargetViewport()
            try (viewport.getCamera index:targetVp) catch undefined
        ),
        
        fn hasActiveGuides = (
            (Flow_AI_CompGuides.thirds or Flow_AI_CompGuides.diagonals or \
             Flow_AI_CompGuides.golden or Flow_AI_CompGuides.triangle or \
             Flow_AI_CompGuides.spiral or Flow_AI_CompGuides.cross or \
             Flow_AI_CompGuides.diagthirds or Flow_AI_CompGuides.custom) and \
            not Flow_AI_CompGuides.is_hidden
        ),
        
        fn removeCameraRig = (
            Flow_AI_CompGuides.current_rig_sig = ""
            local toDelete = #()
            for n in (getNodeByName "_Flow_CompGuides_Rig_*" all:true) do appendIfUnique toDelete n
            for n in (getNodeByName "_Flow_Rig_*" all:true) do appendIfUnique toDelete n
            
            local lyr = LayerManager.getLayerFromName "_Flow_COMP_GUIDES_"
            if lyr != undefined do (
                local layerNodes = #()
                lyr.nodes &layerNodes
                for n in layerNodes do appendIfUnique toDelete n
            )
            
            for n in toDelete where (isValidNode n and not (isDeleted n)) do (
                try (
                    setTransformLockFlags n #none
                    unfreeze n
                    delete n
                ) catch ()
            )
            OK
        ),
        
        fn hasCameraRig = (
            local lyr = LayerManager.getLayerFromName "_Flow_COMP_GUIDES_"
            if lyr != undefined do (
                local layerNodes = #()
                lyr.nodes &layerNodes
                for n in layerNodes where (isValidNode n and not (isDeleted n) and not n.isHidden) do return true
            )
            for n in (getNodeByName "_Flow_Rig_*" all:true) where (isValidNode n and not (isDeleted n) and not n.isHidden) do return true
            local r = getNodeByName "_Flow_CompGuides_Rig_"
            (r != undefined and not (isDeleted r) and not r.isHidden)
        ),
        
        fn hideCameraRig = (
            local lyr = LayerManager.getLayerFromName "_Flow_COMP_GUIDES_"
            if lyr != undefined do (
                local layerNodes = #()
                lyr.nodes &layerNodes
                for n in layerNodes where (isValidNode n and not (isDeleted n)) do n.isHidden = true
            )
            for n in (getNodeByName "_Flow_Rig_*" all:true) where (isValidNode n and not (isDeleted n)) do n.isHidden = true
            local r = getNodeByName "_Flow_CompGuides_Rig_"
            if r != undefined and not (isDeleted r) do r.isHidden = true
        ),
        
        fn unhideCameraRig = (
            local lyr = LayerManager.getLayerFromName "_Flow_COMP_GUIDES_"
            if lyr != undefined do (
                local layerNodes = #()
                lyr.nodes &layerNodes
                for n in layerNodes where (isValidNode n and not (isDeleted n)) do n.isHidden = false
            )
            for n in (getNodeByName "_Flow_Rig_*" all:true) where (isValidNode n and not (isDeleted n)) do n.isHidden = false
            local r = getNodeByName "_Flow_CompGuides_Rig_"
            if r != undefined and not (isDeleted r) do r.isHidden = false
        ),
        
        fn buildCameraRig = (
            local cam = Flow_AI_CompGuides.getTargetCamera()
            if cam == undefined do (
                Flow_AI_CompGuides.removeCameraRig()
                return undefined
            )
            
            if not (Flow_AI_CompGuides.hasActiveGuides()) do (
                Flow_AI_CompGuides.removeCameraRig()
                return undefined
            )
            
            Flow_AI_CompGuides.removeCameraRig()
            
            local renW = renderWidth as float
            local renH = renderHeight as float
            local renAspect = renW * renderPixelAspect / renH
            if renAspect <= 0 do renAspect = 1.778
            
            local filmW = 36.0
            if hasProperty cam #sensorWidth then filmW = cam.sensorWidth
            else if hasProperty cam #filmWidth then filmW = cam.filmWidth
            
            local focalL = 24.0
            if hasProperty cam #focallength then focalL = cam.focallength
            else if hasProperty cam #focalLength then focalL = cam.focalLength
            else if hasProperty cam #fov then focalL = (filmW / 2.0) / (tan (cam.fov / 2.0))
            if focalL <= 0 do focalL = 24.0
            
            local nearVal = 0.0
            if hasProperty cam #clippingNear and cam.clippingNear != undefined do nearVal = cam.clippingNear
            if hasProperty cam #nearclip and cam.nearclip != undefined and cam.nearclip > nearVal do nearVal = cam.nearclip
            if hasProperty cam #nearClip and cam.nearClip != undefined and cam.nearClip > nearVal do nearVal = cam.nearClip
            
            -- Posiciona com folga segura além de qualquer plano de corte próximo da câmera (evita Near Plane Clipping)
            local D = amax 150.0 (nearVal + 50.0)
            if hasProperty cam #targeted and cam.targeted and hasProperty cam #targetDistance and cam.targetDistance != undefined do (
                if cam.targetDistance > (nearVal + 20.0) do (
                    D = amax D (cam.targetDistance * 0.25)
                )
            )
            local scale = D / focalL
            local halfW = (filmW / 2.0) * scale
            local halfH = halfW / renAspect
            
            -- Compensação precisa de Tilt/Shift da câmera:
            -- Em câmeras arquiteturais com verticalShift ou horizontalShift, o Safe Frame permanece centralizado na viewport.
            -- Para manter os rulers rigorosamente adaptados e centralizados no Safe Frame (sem sofrerem desvio pelo shift da lente):
            local vShift = if hasProperty cam #verticalShift then cam.verticalShift else 0.0
            local hShift = if hasProperty cam #horizontalShift then cam.horizontalShift else 0.0
            local centerX = hShift * filmW * scale
            local centerY = -vShift * filmW * scale
            
            fn getPt u v hw hh cx cy = (
                local xMin = cx - hw
                local xMax = cx + hw
                local yMin = cy - hh
                local yMax = cy + hh
                [xMin + u * (xMax - xMin), yMin + v * (yMax - yMin), 0]
            )
            
            local createdNodes = #()
            
            fn createRigSubShape nameStr clr = (
                local sp = splineShape name:nameStr wirecolor:clr
                sp.renderable = false
                sp.showFrozenInGray = false
                sp.boxmode = false
                sp.primaryVisibility = false
                sp.secondaryVisibility = false
                sp
            )
            
            -- Safe Frame Externo (moldura neutra precisa)
            local spFrame = createRigSubShape "_Flow_Rig_SafeFrame_" (color 180 180 180)
            local sIdx = addNewSpline spFrame
            addKnot spFrame sIdx #corner #line (getPt 0.0 0.0 halfW halfH centerX centerY)
            addKnot spFrame sIdx #corner #line (getPt 1.0 0.0 halfW halfH centerX centerY)
            addKnot spFrame sIdx #corner #line (getPt 1.0 1.0 halfW halfH centerX centerY)
            addKnot spFrame sIdx #corner #line (getPt 0.0 1.0 halfW halfH centerX centerY)
            close spFrame sIdx
            append createdNodes spFrame
            
            -- 1. Regra dos Terços (cor dedicada: clr_thirds)
            if Flow_AI_CompGuides.thirds do (
                local spThirds = createRigSubShape "_Flow_Rig_thirds_" Flow_AI_CompGuides.clr_thirds
                sIdx = addNewSpline spThirds
                addKnot spThirds sIdx #corner #line (getPt (1.0/3.0) 0.0 halfW halfH centerX centerY)
                addKnot spThirds sIdx #corner #line (getPt (1.0/3.0) 1.0 halfW halfH centerX centerY)
                sIdx = addNewSpline spThirds
                addKnot spThirds sIdx #corner #line (getPt (2.0/3.0) 0.0 halfW halfH centerX centerY)
                addKnot spThirds sIdx #corner #line (getPt (2.0/3.0) 1.0 halfW halfH centerX centerY)
                sIdx = addNewSpline spThirds
                addKnot spThirds sIdx #corner #line (getPt 0.0 (1.0/3.0) halfW halfH centerX centerY)
                addKnot spThirds sIdx #corner #line (getPt 1.0 (1.0/3.0) halfW halfH centerX centerY)
                sIdx = addNewSpline spThirds
                addKnot spThirds sIdx #corner #line (getPt 0.0 (2.0/3.0) halfW halfH centerX centerY)
                addKnot spThirds sIdx #corner #line (getPt 1.0 (2.0/3.0) halfW halfH centerX centerY)
                append createdNodes spThirds
            )
            
            -- 2. Diagonais (cor dedicada: clr_diagonals)
            if Flow_AI_CompGuides.diagonals do (
                local spDiag = createRigSubShape "_Flow_Rig_diagonals_" Flow_AI_CompGuides.clr_diagonals
                sIdx = addNewSpline spDiag
                addKnot spDiag sIdx #corner #line (getPt 0.0 0.0 halfW halfH centerX centerY)
                addKnot spDiag sIdx #corner #line (getPt 1.0 1.0 halfW halfH centerX centerY)
                sIdx = addNewSpline spDiag
                addKnot spDiag sIdx #corner #line (getPt 0.0 1.0 halfW halfH centerX centerY)
                addKnot spDiag sIdx #corner #line (getPt 1.0 0.0 halfW halfH centerX centerY)
                append createdNodes spDiag
            )
            
            -- 3. Proporção Áurea (cor dedicada: clr_golden)
            if Flow_AI_CompGuides.golden do (
                local spGold = createRigSubShape "_Flow_Rig_golden_" Flow_AI_CompGuides.clr_golden
                local gld = 0.6180339887
                sIdx = addNewSpline spGold
                addKnot spGold sIdx #corner #line (getPt (1.0 - gld) 0.0 halfW halfH centerX centerY)
                addKnot spGold sIdx #corner #line (getPt (1.0 - gld) 1.0 halfW halfH centerX centerY)
                sIdx = addNewSpline spGold
                addKnot spGold sIdx #corner #line (getPt gld 0.0 halfW halfH centerX centerY)
                addKnot spGold sIdx #corner #line (getPt gld 1.0 halfW halfH centerX centerY)
                sIdx = addNewSpline spGold
                addKnot spGold sIdx #corner #line (getPt 0.0 (1.0 - gld) halfW halfH centerX centerY)
                addKnot spGold sIdx #corner #line (getPt 1.0 (1.0 - gld) halfW halfH centerX centerY)
                sIdx = addNewSpline spGold
                addKnot spGold sIdx #corner #line (getPt 0.0 gld halfW halfH centerX centerY)
                addKnot spGold sIdx #corner #line (getPt 1.0 gld halfW halfH centerX centerY)
                append createdNodes spGold
            )
            
            -- 4. Cruz / Centro (cor dedicada: clr_cross)
            if Flow_AI_CompGuides.cross do (
                local spCross = createRigSubShape "_Flow_Rig_cross_" Flow_AI_CompGuides.clr_cross
                sIdx = addNewSpline spCross
                addKnot spCross sIdx #corner #line (getPt 0.5 0.0 halfW halfH centerX centerY)
                addKnot spCross sIdx #corner #line (getPt 0.5 1.0 halfW halfH centerX centerY)
                sIdx = addNewSpline spCross
                addKnot spCross sIdx #corner #line (getPt 0.0 0.5 halfW halfH centerX centerY)
                addKnot spCross sIdx #corner #line (getPt 1.0 0.5 halfW halfH centerX centerY)
                append createdNodes spCross
            )
            
            -- 5. Triângulo Áureo (cor dedicada: clr_triangle)
            if Flow_AI_CompGuides.triangle do (
                local spTri = createRigSubShape "_Flow_Rig_triangle_" Flow_AI_CompGuides.clr_triangle
                local diaA, diaB, cor1, cor2
                if Flow_AI_CompGuides.triangle_mode == 0 then (
                    diaA = [0.0, 1.0]
                    diaB = [1.0, 0.0]
                    cor1 = [1.0, 1.0]
                    cor2 = [0.0, 0.0]
                ) else (
                    diaA = [0.0, 0.0]
                    diaB = [1.0, 1.0]
                    cor1 = [1.0, 0.0]
                    cor2 = [0.0, 1.0]
                )
                sIdx = addNewSpline spTri
                addKnot spTri sIdx #corner #line (getPt diaA.x diaA.y halfW halfH centerX centerY)
                addKnot spTri sIdx #corner #line (getPt diaB.x diaB.y halfW halfH centerX centerY)
                
                local aspA = [diaA.x * renAspect, diaA.y]
                local aspB = [diaB.x * renAspect, diaB.y]
                local vAB = aspB - aspA
                local lenSq = (vAB.x * vAB.x + vAB.y * vAB.y)
                if lenSq > 0.0001 do (
                    local aspC1 = [cor1.x * renAspect, cor1.y]
                    local dot1 = (aspC1.x - aspA.x) * vAB.x + (aspC1.y - aspA.y) * vAB.y
                    local u1 = dot1 / lenSq
                    local p1 = diaA + (diaB - diaA) * u1
                    sIdx = addNewSpline spTri
                    addKnot spTri sIdx #corner #line (getPt cor1.x cor1.y halfW halfH centerX centerY)
                    addKnot spTri sIdx #corner #line (getPt p1.x p1.y halfW halfH centerX centerY)
                    
                    local aspC2 = [cor2.x * renAspect, cor2.y]
                    local dot2 = (aspC2.x - aspA.x) * vAB.x + (aspC2.y - aspA.y) * vAB.y
                    local u2 = dot2 / lenSq
                    local p2 = diaA + (diaB - diaA) * u2
                    sIdx = addNewSpline spTri
                    addKnot spTri sIdx #corner #line (getPt cor2.x cor2.y halfW halfH centerX centerY)
                    addKnot spTri sIdx #corner #line (getPt p2.x p2.y halfW halfH centerX centerY)
                )
                append createdNodes spTri
            )
            
            -- 6. Terços Diagonais (cor dedicada: clr_diagthirds)
            if Flow_AI_CompGuides.diagthirds do (
                local spDT = createRigSubShape "_Flow_Rig_diagthirds_" Flow_AI_CompGuides.clr_diagthirds
                sIdx = addNewSpline spDT
                addKnot spDT sIdx #corner #line (getPt 0.0 0.0 halfW halfH centerX centerY)
                addKnot spDT sIdx #corner #line (getPt 1.0 1.0 halfW halfH centerX centerY)
                sIdx = addNewSpline spDT
                addKnot spDT sIdx #corner #line (getPt 0.0 1.0 halfW halfH centerX centerY)
                addKnot spDT sIdx #corner #line (getPt 1.0 0.0 halfW halfH centerX centerY)
                sIdx = addNewSpline spDT
                addKnot spDT sIdx #corner #line (getPt (1.0/3.0) 0.0 halfW halfH centerX centerY)
                addKnot spDT sIdx #corner #line (getPt (1.0/3.0) 1.0 halfW halfH centerX centerY)
                sIdx = addNewSpline spDT
                addKnot spDT sIdx #corner #line (getPt (2.0/3.0) 0.0 halfW halfH centerX centerY)
                addKnot spDT sIdx #corner #line (getPt (2.0/3.0) 1.0 halfW halfH centerX centerY)
                sIdx = addNewSpline spDT
                addKnot spDT sIdx #corner #line (getPt 0.0 (1.0/3.0) halfW halfH centerX centerY)
                addKnot spDT sIdx #corner #line (getPt 1.0 (1.0/3.0) halfW halfH centerX centerY)
                sIdx = addNewSpline spDT
                addKnot spDT sIdx #corner #line (getPt 0.0 (2.0/3.0) halfW halfH centerX centerY)
                addKnot spDT sIdx #corner #line (getPt 1.0 (2.0/3.0) halfW halfH centerX centerY)
                append createdNodes spDT
            )
            
            -- 7. Personalizado (cor dedicada: clr_custom)
            if Flow_AI_CompGuides.custom do (
                local spCust = createRigSubShape "_Flow_Rig_custom_" Flow_AI_CompGuides.clr_custom
                local divX = Flow_AI_CompGuides.custom_x
                local divY = Flow_AI_CompGuides.custom_y
                if divX > 0 do (
                    for i = 1 to divX do (
                        local u = i as float / (divX + 1.0)
                        sIdx = addNewSpline spCust
                        addKnot spCust sIdx #corner #line (getPt u 0.0 halfW halfH centerX centerY)
                        addKnot spCust sIdx #corner #line (getPt u 1.0 halfW halfH centerX centerY)
                    )
                )
                if divY > 0 do (
                    for j = 1 to divY do (
                        local v = j as float / (divY + 1.0)
                        sIdx = addNewSpline spCust
                        addKnot spCust sIdx #corner #line (getPt 0.0 v halfW halfH centerX centerY)
                        addKnot spCust sIdx #corner #line (getPt 1.0 v halfW halfH centerX centerY)
                    )
                )
                append createdNodes spCust
            )
            
            -- 8. Espiral Áurea (Fibonacci / Spira Mirabilis Contínua e Exata - cor dedicada: clr_spiral)
            if Flow_AI_CompGuides.spiral do (
                local spSpiral = createRigSubShape "_Flow_Rig_spiral_" Flow_AI_CompGuides.clr_spiral
                local isPortrait = (renAspect < 1.0)
                local phi = Flow_AI_CompGuides.goldenRatio
                local invPhi = Flow_AI_CompGuides.inverseGoldenRatio
                local sscale = (Flow_AI_CompGuides.spiral_zoom + 100.0) / 100.0
                local shX = (Flow_AI_CompGuides.spiral_shift_x as float / 100.0)
                local shY = (Flow_AI_CompGuides.spiral_shift_y as float / 100.0)
                
                local bw, bh
                if not isPortrait then (
                    if renAspect >= phi then (
                        bh = 1.0 * sscale
                        bw = (bh * phi) / renAspect
                    ) else (
                        bw = 1.0 * sscale
                        bh = (bw * renAspect) / phi
                    )
                ) else (
                    if (1.0 / renAspect) >= phi then (
                        bw = 1.0 * sscale
                        bh = bw * phi * renAspect
                    ) else (
                        bh = 1.0 * sscale
                        bw = bh / (phi * renAspect)
                    )
                )
                local ox = (1.0 - bw) / 2.0 + shX
                local oy = (1.0 - bh) / 2.0 + shY
                local mode = Flow_AI_CompGuides.spiral_mode
                
                fn map3D lx ly ox oy bw bh mode phi isPort = (
                    local normX, normY
                    if not isPort then (
                        normX = lx / phi
                        normY = ly
                    ) else (
                        normX = ly
                        normY = lx / phi
                    )
                    local uNorm, vNorm
                    case mode of (
                        0: (uNorm = normX; vNorm = normY)
                        1: (uNorm = 1.0 - normX; vNorm = normY)
                        2: (uNorm = 1.0 - normX; vNorm = 1.0 - normY)
                        3: (uNorm = normX; vNorm = 1.0 - normY)
                    )
                    local u = ox + uNorm * bw
                    local v = oy + vNorm * bh
                    [u, v]
                )
                
                -- 1. Caixa Dourada Externa
                local sBox = addNewSpline spSpiral
                local p00 = map3D 0.0 0.0 ox oy bw bh mode phi isPortrait
                local p10 = map3D phi 0.0 ox oy bw bh mode phi isPortrait
                local p11 = map3D phi 1.0 ox oy bw bh mode phi isPortrait
                local p01 = map3D 0.0 1.0 ox oy bw bh mode phi isPortrait
                addKnot spSpiral sBox #corner #line (getPt p00.x p00.y halfW halfH centerX centerY)
                addKnot spSpiral sBox #corner #line (getPt p10.x p10.y halfW halfH centerX centerY)
                addKnot spSpiral sBox #corner #line (getPt p11.x p11.y halfW halfH centerX centerY)
                addKnot spSpiral sBox #corner #line (getPt p01.x p01.y halfW halfH centerX centerY)
                close spSpiral sBox
                
                -- 2. Linhas de Partição de Fibonacci (Sub-quadrados)
                local xMin = 0.0; local xMax = phi; local yMin = 0.0; local yMax = 1.0
                for st = 0 to 6 do (
                    local side = pow invPhi st
                    local dirIdx = mod st 4
                    local pA, pB
                    case dirIdx of (
                        0: (
                            local xLine = xMin + side
                            pA = map3D xLine yMin ox oy bw bh mode phi isPortrait
                            pB = map3D xLine yMax ox oy bw bh mode phi isPortrait
                            xMin = xLine
                        )
                        1: (
                            local yLine = yMax - side
                            pA = map3D xMin yLine ox oy bw bh mode phi isPortrait
                            pB = map3D xMax yLine ox oy bw bh mode phi isPortrait
                            yMax = yLine
                        )
                        2: (
                            local xLine = xMax - side
                            pA = map3D xLine yMin ox oy bw bh mode phi isPortrait
                            pB = map3D xLine yMax ox oy bw bh mode phi isPortrait
                            xMax = xLine
                        )
                        3: (
                            local yLine = yMin + side
                            pA = map3D xMin yLine ox oy bw bh mode phi isPortrait
                            pB = map3D xMax yLine ox oy bw bh mode phi isPortrait
                            yMin = yLine
                        )
                    )
                    local sPart = addNewSpline spSpiral
                    addKnot spSpiral sPart #corner #line (getPt pA.x pA.y halfW halfH centerX centerY)
                    addKnot spSpiral sPart #corner #line (getPt pB.x pB.y halfW halfH centerX centerY)
                )
                
                -- 3. Espiral Contínua Exata (Fibonacci Smooth Spline)
                local sSpiral = addNewSpline spSpiral
                xMin = 0.0; xMax = phi; yMin = 0.0; yMax = 1.0
                local arcSteps = 16
                for st = 0 to 7 do (
                    local side = pow invPhi st
                    local dirIdx = mod st 4
                    local cx, cy, startA, endA
                    case dirIdx of (
                        0: (cx = xMin + side; cy = yMin; startA = 180.0; endA = 90.0; xMin = cx)
                        1: (cx = xMin; cy = yMax - side; startA = 90.0; endA = 0.0; yMax = cy)
                        2: (cx = xMax - side; cy = yMax; startA = 360.0; endA = 270.0; xMax = cx)
                        3: (cx = xMax; cy = yMin + side; startA = 270.0; endA = 180.0; yMin = cy)
                    )
                    local startStep = if st == 0 then 0 else 1
                    for a = startStep to arcSteps do (
                        local t = a as float / arcSteps
                        local angDeg = startA + t * (endA - startA)
                        local lx = cx + side * (cos angDeg)
                        local ly = cy + side * (sin angDeg)
                        local uv = map3D lx ly ox oy bw bh mode phi isPortrait
                        addKnot spSpiral sSpiral #smooth #curve (getPt uv.x uv.y halfW halfH centerX centerY)
                    )
                )
                append createdNodes spSpiral
            )
            
            local lyr = LayerManager.getLayerFromName "_Flow_COMP_GUIDES_"
            if lyr == undefined do lyr = LayerManager.newLayerFromName "_Flow_COMP_GUIDES_"
            
            for sp in createdNodes do (
                updateShape sp
                sp.transform = cam.transform
                in coordsys cam (
                    sp.pos = [0, 0, -D]
                )
                sp.parent = cam
                freeze sp
                setTransformLockFlags sp #all
                lyr.addNode sp
            )
            
            Flow_AI_CompGuides.current_rig_sig = Flow_AI_CompGuides.getRigSignature cam renAspect
            createdNodes
        ),
        
        -- Assinatura de estado do Rig para detecção instantânea de troca de câmera, alteração de focal/shift ou aspecto
        fn getRigSignature cam renAspect = (
            if cam == undefined do return ""
            local sig = (cam.handle as string) + "_" + (renAspect as string)
            if hasProperty cam #focallength do sig += "_fl" + (cam.focallength as string)
            if hasProperty cam #fov do sig += "_fov" + (cam.fov as string)
            if hasProperty cam #verticalShift do sig += "_vs" + (cam.verticalShift as string)
            if hasProperty cam #horizontalShift do sig += "_hs" + (cam.horizontalShift as string)
            sig += "_g" + (if Flow_AI_CompGuides.thirds then ("th_" + (Flow_AI_CompGuides.clr_thirds as string)) else "0") + \
                   (if Flow_AI_CompGuides.diagonals then ("dia_" + (Flow_AI_CompGuides.clr_diagonals as string)) else "0") + \
                   (if Flow_AI_CompGuides.golden then ("gld_" + (Flow_AI_CompGuides.clr_golden as string)) else "0") + \
                   (if Flow_AI_CompGuides.triangle then ("tri" + (Flow_AI_CompGuides.triangle_mode as string) + "_" + (Flow_AI_CompGuides.clr_triangle as string)) else "0") + \
                   (if Flow_AI_CompGuides.cross then ("cr_" + (Flow_AI_CompGuides.clr_cross as string)) else "0") + \
                   (if Flow_AI_CompGuides.diagthirds then ("dt_" + (Flow_AI_CompGuides.clr_diagthirds as string)) else "0") + \
                   (if Flow_AI_CompGuides.custom then ("c" + (Flow_AI_CompGuides.custom_x as string) + "x" + (Flow_AI_CompGuides.custom_y as string) + "_" + (Flow_AI_CompGuides.clr_custom as string)) else "0") + \
                   (if Flow_AI_CompGuides.spiral then ("s" + (Flow_AI_CompGuides.spiral_mode as string) + "z" + (Flow_AI_CompGuides.spiral_zoom as string) + "x" + (Flow_AI_CompGuides.spiral_shift_x as string) + "y" + (Flow_AI_CompGuides.spiral_shift_y as string) + "_" + (Flow_AI_CompGuides.clr_spiral as string)) else "0")
            sig
        ),
        
        -- Trava em uma viewport específica (1..N, 0 = Auto, -1 = Destravado)
        fn setLockedViewport idx = (
            Flow_AI_CompGuides.locked_viewport = idx
            Flow_AI_CompGuides.lock_to_render_view = (idx >= 0)
            Flow_AI_CompGuides.redrawTargetView force:true
            Flow_AI_CompGuides.locked_viewport
        ),
        
        -- Redraw seguro sincronizando o Rig na câmera ou o buffer 2D
        fn redrawTargetView force:false = (
            if Flow_AI_CompGuides.capture_suspended do return OK
            local cam = if Flow_AI_CompGuides.lock_to_render_view and Flow_AI_CompGuides.hasActiveGuides() then (
                Flow_AI_CompGuides.getTargetCamera()
            ) else undefined
            local changed = false
            if isValidNode cam then (
                local renAspect = (renderWidth as float) * renderPixelAspect / renderHeight
                local expectedSig = Flow_AI_CompGuides.getRigSignature cam renAspect
                if force or Flow_AI_CompGuides.current_rig_sig != expectedSig then (
                    Flow_AI_CompGuides.buildCameraRig()
                    changed = true
                )
            ) else if Flow_AI_CompGuides.current_rig_sig != "" do (
                Flow_AI_CompGuides.removeCameraRig()
                changed = true
            )
            if force then completeRedraw()
            else if changed do setNeedsRedraw complete:false
            OK
        ),
        
        -- Ocultar apenas as guias selecionadas
        fn hideSelected = (
            Flow_AI_CompGuides.saved_guides = #()
            if Flow_AI_CompGuides.thirds do append Flow_AI_CompGuides.saved_guides "thirds"
            if Flow_AI_CompGuides.diagonals do append Flow_AI_CompGuides.saved_guides "diagonals"
            if Flow_AI_CompGuides.golden do append Flow_AI_CompGuides.saved_guides "golden"
            if Flow_AI_CompGuides.triangle do append Flow_AI_CompGuides.saved_guides "triangle"
            if Flow_AI_CompGuides.spiral do append Flow_AI_CompGuides.saved_guides "spiral"
            if Flow_AI_CompGuides.cross do append Flow_AI_CompGuides.saved_guides "cross"
            if Flow_AI_CompGuides.diagthirds do append Flow_AI_CompGuides.saved_guides "diagthirds"
            if Flow_AI_CompGuides.custom do append Flow_AI_CompGuides.saved_guides "custom"
            
            if Flow_AI_CompGuides.saved_guides.count > 0 do (
                Flow_AI_CompGuides.is_hidden = true
                Flow_AI_CompGuides.thirds = false
                Flow_AI_CompGuides.diagonals = false
                Flow_AI_CompGuides.golden = false
                Flow_AI_CompGuides.triangle = false
                Flow_AI_CompGuides.spiral = false
                Flow_AI_CompGuides.cross = false
                Flow_AI_CompGuides.diagthirds = false
                Flow_AI_CompGuides.custom = false
                Flow_AI_CompGuides.removeCameraRig()
                Flow_AI_CompGuides.redrawTargetView force:true
            )
            return Flow_AI_CompGuides.saved_guides.count
        ),
        
        -- Desocultar restaurando somente as guias que estavam selecionadas
        fn unhideSelected = (
            if Flow_AI_CompGuides.saved_guides.count > 0 do (
                for g in Flow_AI_CompGuides.saved_guides do (
                    case g of (
                        "thirds": Flow_AI_CompGuides.thirds = true
                        "diagonals": Flow_AI_CompGuides.diagonals = true
                        "golden": Flow_AI_CompGuides.golden = true
                        "triangle": Flow_AI_CompGuides.triangle = true
                        "spiral": Flow_AI_CompGuides.spiral = true
                        "cross": Flow_AI_CompGuides.cross = true
                        "diagthirds": Flow_AI_CompGuides.diagthirds = true
                        "custom": Flow_AI_CompGuides.custom = true
                    )
                )
                Flow_AI_CompGuides.is_hidden = false
                Flow_AI_CompGuides.redrawTargetView force:true
            )
            return Flow_AI_CompGuides.saved_guides
        ),
        
        fn setLockToRenderView val = (
            Flow_AI_CompGuides.lock_to_render_view = val
            Flow_AI_CompGuides.redrawTargetView force:true
            val
        ),
        
        -- Funções de Desenho
        fn drawCircle origin radius startAngle endAngle step clr = (
            gw.setColor #line clr
            local points = #()
            for i in startAngle to endAngle by step do (
                local x = origin.x + radius * sin i
                local y = origin.y + radius * cos i
                append points [x, y, 0]
            )
            for j = 1 to (points.count - 1) do (
                gw.wPolyline #(points[j], points[j + 1]) false
            )
        ),
        
        fn drawRectangle rect clr = (
            gw.setColor #line clr
            gw.wPolyline #(rect[1], rect[2], rect[3], rect[4]) true
        ),
        
        fn calcSubRectangle rect blendFactor times mode = (),
        
        fn drawGoldenSpiral fieldX fieldY offsetX offsetY clr = (
            local renAspect = (fieldX as float) / (fieldY as float)
            local isPortrait = (renAspect < 1.0)
            local phi = Flow_AI_CompGuides.goldenRatio
            local invPhi = Flow_AI_CompGuides.inverseGoldenRatio
            local sscale = (Flow_AI_CompGuides.spiral_zoom + 100.0) / 100.0
            local shX = (Flow_AI_CompGuides.spiral_shift_x as float / 100.0)
            local shY = (Flow_AI_CompGuides.spiral_shift_y as float / 100.0)
            
            local bw, bh
            if not isPortrait then (
                if renAspect >= phi then (
                    bh = 1.0 * sscale
                    bw = (bh * phi) / renAspect
                ) else (
                    bw = 1.0 * sscale
                    bh = (bw * renAspect) / phi
                )
            ) else (
                if (1.0 / renAspect) >= phi then (
                    bw = 1.0 * sscale
                    bh = bw * phi * renAspect
                ) else (
                    bh = 1.0 * sscale
                    bw = bh / (phi * renAspect)
                )
            )
            local ox = (1.0 - bw) / 2.0 + shX
            local oy = (1.0 - bh) / 2.0 + shY
            local mode = Flow_AI_CompGuides.spiral_mode
            
            fn map2D lx ly ox oy bw bh mode phi isPort fieldX fieldY offsetX offsetY = (
                local normX, normY
                if not isPort then (
                    normX = lx / phi
                    normY = ly
                ) else (
                    normX = ly
                    normY = lx / phi
                )
                local uNorm, vNorm
                case mode of (
                    0: (uNorm = normX; vNorm = normY)
                    1: (uNorm = 1.0 - normX; vNorm = normY)
                    2: (uNorm = 1.0 - normX; vNorm = 1.0 - normY)
                    3: (uNorm = normX; vNorm = 1.0 - normY)
                )
                local u = ox + uNorm * bw
                local v = oy + vNorm * bh
                [offsetX + u * fieldX, offsetY + (1.0 - v) * fieldY, 0]
            )
            
            local rectclr = (clr / 2.5)
            gw.setColor #line rectclr
            
            -- 1. Outer Box
            local p00 = map2D 0.0 0.0 ox oy bw bh mode phi isPortrait fieldX fieldY offsetX offsetY
            local p10 = map2D phi 0.0 ox oy bw bh mode phi isPortrait fieldX fieldY offsetX offsetY
            local p11 = map2D phi 1.0 ox oy bw bh mode phi isPortrait fieldX fieldY offsetX offsetY
            local p01 = map2D 0.0 1.0 ox oy bw bh mode phi isPortrait fieldX fieldY offsetX offsetY
            gw.wPolyline #(p00, p10, p11, p01, p00) false
            
            -- 2. Partition Lines
            local xMin = 0.0; local xMax = phi; local yMin = 0.0; local yMax = 1.0
            for st = 0 to 6 do (
                local side = pow invPhi st
                local dirIdx = mod st 4
                local pA, pB
                case dirIdx of (
                    0: (
                        local xLine = xMin + side
                        pA = map2D xLine yMin ox oy bw bh mode phi isPortrait fieldX fieldY offsetX offsetY
                        pB = map2D xLine yMax ox oy bw bh mode phi isPortrait fieldX fieldY offsetX offsetY
                        xMin = xLine
                    )
                    1: (
                        local yLine = yMax - side
                        pA = map2D xMin yLine ox oy bw bh mode phi isPortrait fieldX fieldY offsetX offsetY
                        pB = map2D xMax yLine ox oy bw bh mode phi isPortrait fieldX fieldY offsetX offsetY
                        yMax = yLine
                    )
                    2: (
                        local xLine = xMax - side
                        pA = map2D xLine yMin ox oy bw bh mode phi isPortrait fieldX fieldY offsetX offsetY
                        pB = map2D xLine yMax ox oy bw bh mode phi isPortrait fieldX fieldY offsetX offsetY
                        xMax = xLine
                    )
                    3: (
                        local yLine = yMin + side
                        pA = map2D xMin yLine ox oy bw bh mode phi isPortrait fieldX fieldY offsetX offsetY
                        pB = map2D xMax yLine ox oy bw bh mode phi isPortrait fieldX fieldY offsetX offsetY
                        yMin = yLine
                    )
                )
                gw.wPolyline #(pA, pB) false
            )
            
            -- 3. Exact Golden Spiral
            gw.setColor #line clr
            xMin = 0.0; xMax = phi; yMin = 0.0; yMax = 1.0
            local arcSteps = 16
            local arcPts = #()
            for st = 0 to 7 do (
                local side = pow invPhi st
                local dirIdx = mod st 4
                local cx, cy, startA, endA
                case dirIdx of (
                    0: (cx = xMin + side; cy = yMin; startA = 180.0; endA = 90.0; xMin = cx)
                    1: (cx = xMin; cy = yMax - side; startA = 90.0; endA = 0.0; yMax = cy)
                    2: (cx = xMax - side; cy = yMax; startA = 360.0; endA = 270.0; xMax = cx)
                    3: (cx = xMax; cy = yMin + side; startA = 270.0; endA = 180.0; yMin = cy)
                )
                local startStep = if st == 0 then 0 else 1
                for a = startStep to arcSteps do (
                    local t = a as float / arcSteps
                    local angDeg = startA + t * (endA - startA)
                    local lx = cx + side * (cos angDeg)
                    local ly = cy + side * (sin angDeg)
                    local pScreen = map2D lx ly ox oy bw bh mode phi isPortrait fieldX fieldY offsetX offsetY
                    append arcPts pScreen
                )
            )
            if arcPts.count > 1 do (
                for j = 1 to (arcPts.count - 1) do (
                    gw.wPolyline #(arcPts[j], arcPts[j + 1]) false
                )
            )
        ),
        
        fn drawThirds fieldX fieldY offsetX offsetY clr = (
            gw.setColor #line clr
            local b = fieldX / 3.0
            local h = fieldY / 3.0
            gw.wPolyline #([b + offsetX, 0 + offsetY, 0], [b + offsetX, 3.0 * h + offsetY - 1, 0]) true
            gw.wPolyline #([2.0 * b + offsetX, 0 + offsetY, 0], [2.0 * b + offsetX, 3.0 * h + offsetY - 1, 0]) true
            gw.wPolyline #([0 + offsetX, h + offsetY, 0], [3.0 * b + offsetX - 1, h + offsetY, 0]) true
            gw.wPolyline #([0 + offsetX, 2.0 * h + offsetY, 0], [3.0 * b + offsetX - 1, 2.0 * h + offsetY, 0]) true
        ),
        
        fn drawDiagonals fieldX fieldY offsetX offsetY clr = (
            gw.setColor #line clr
            gw.wPolyline #([0 + offsetX, 0 + offsetY, 0], [fieldX + offsetX, fieldY + offsetY, 0]) true
            gw.wPolyline #([0 + offsetX, fieldY + offsetY, 0], [fieldX + offsetX, 0 + offsetY, 0]) true
        ),
        
        fn drawGoldenRatio fieldX fieldY offsetX offsetY clr = (
            gw.setColor #line clr
            local gldX = fieldX as float / Flow_AI_CompGuides.goldenRatio
            local gldY = fieldY as float / Flow_AI_CompGuides.goldenRatio
            gw.wPolyline #([gldX + offsetX, 0 + offsetY, 0], [gldX + offsetX, fieldY + offsetY - 1, 0]) true
            gw.wPolyline #([fieldX - gldX + offsetX, 0 + offsetY, 0], [fieldX - gldX + offsetX, fieldY + offsetY - 1, 0]) true
            gw.wPolyline #([0 + offsetX, gldY + offsetY, 0], [fieldX + offsetX - 1, gldY + offsetY, 0]) true
            gw.wPolyline #([0 + offsetX, fieldY - gldY + offsetY, 0], [fieldX + offsetX - 1, fieldY - gldY + offsetY, 0]) true
        ),
        
        fn drawGoldenTriangle fieldX fieldY offsetX offsetY clr = (
            gw.setColor #line clr
            local dia1, dia2, cor1, cor2
            case Flow_AI_CompGuides.triangle_mode of (
                0: (
                    dia1 = [0 + offsetX, fieldY + offsetY, 0]
                    dia2 = [fieldX + offsetX, 0 + offsetY, 0]
                    cor1 = [fieldX + offsetX, fieldY + offsetY, 0]
                    cor2 = [0 + offsetX, 0 + offsetY, 0]
                )
                1: (
                    dia1 = [0 + offsetX, 0 + offsetY, 0]
                    dia2 = [fieldX + offsetX, fieldY + offsetY, 0]
                    cor1 = [fieldX + offsetX, 0 + offsetY, 0]
                    cor2 = [0 + offsetX, fieldY + offsetY, 0]
                )
            )
            local c1 = sqrt ((renderWidth^2) + (renderHeight^2))
            local h1 = (renderHeight * renderWidth) / c1
            local c2 = sqrt ((renderWidth^2) - (h1^2))
            local ratio = c2 / c1
            
            gw.wPolyline #(dia1, dia2) true
            local pt1 = dia1 + (dia2 - dia1) * ratio
            local pt2 = dia1 + (dia2 - dia1) * (1.0 - ratio)
            gw.wPolyline #(cor1, pt1) false
            gw.wPolyline #(cor2, pt2) false
        ),
        
        fn drawCross fieldX fieldY offsetX offsetY clr = (
            gw.setColor #line clr
            local b = fieldX / 2.0
            local h = fieldY / 2.0
            gw.wPolyline #([b + offsetX, 0 + offsetY, 0], [b + offsetX, fieldY + offsetY - 1, 0]) true
            gw.wPolyline #([0 + offsetX, h + offsetY, 0], [fieldX + offsetX - 1, h + offsetY, 0]) true
        ),
        
        fn drawDiagThirds fieldX fieldY offsetX offsetY clr = (
            gw.setColor #line clr
            local b = fieldX / 3.0
            local h = fieldY / 3.0
            gw.wPolyline #([b + offsetX, 0 + offsetY, 0], [fieldX + offsetX, 3.0 * h + offsetY - 1, 0]) true
            gw.wPolyline #([2.0 * b + offsetX, 0 + offsetY, 0], [0 + offsetX, 3.0 * h + offsetY - 1, 0]) true
            gw.wPolyline #([0 + offsetX, 0 + offsetY, 0], [2.0 * b + offsetX, 3.0 * h + offsetY - 1, 0]) true
            gw.wPolyline #([fieldX + offsetX, 0 + offsetY, 0], [b + offsetX, 3.0 * h + offsetY - 1, 0]) true
        ),
        
        fn drawCustomLines divX divY fieldX fieldY offsetX offsetY clr = (
            gw.setColor #line clr
            if divX > 0 do (
                local b = fieldX / (divX + 1.0) as float
                for i = 1 to divX do (
                    gw.wPolyline #([i * b + offsetX, 0 + offsetY, 0], [i * b + offsetX, fieldY + offsetY - 1, 0]) true
                )
            )
            if divY > 0 do (
                local h = fieldY / (divY + 1.0) as float
                for i = 1 to divY do (
                    gw.wPolyline #([0 + offsetX, i * h + offsetY, 0], [fieldX + offsetX - 1, i * h + offsetY, 0]) true
                )
            )
        ),
        
        -- Callback Principal
        fn drawCallback = (
            if Flow_AI_CompGuides.capture_suspended do return OK
            -- Se o rig de câmera 3D já estiver ativo e desenhando, o 2D não precisa desenhar por cima
            if Flow_AI_CompGuides.current_rig_sig != "" do return OK
            
            if not Flow_AI_CompGuides.thirds and not Flow_AI_CompGuides.diagonals and \
               not Flow_AI_CompGuides.golden and not Flow_AI_CompGuides.triangle and \
               not Flow_AI_CompGuides.spiral and not Flow_AI_CompGuides.cross and \
               not Flow_AI_CompGuides.diagthirds and not Flow_AI_CompGuides.custom do return OK
               
            -- Se travamento de viewport estiver ativo e houver mais de uma viewport na interface
            if Flow_AI_CompGuides.lock_to_render_view and viewport.numViews > 1 do (
                local targetVp = Flow_AI_CompGuides.getTargetViewport()
                if viewport.activeViewport != targetVp do return OK
            )

            local winX = gw.getWinSizeX()
            local winY = gw.getWinSizeY()
            if winX < 2 or winY < 2 do return OK
            local winAspect = winX as float / winY as float
            local renAspect = (renderWidth as float) * renderPixelAspect / renderHeight
            if renAspect <= 0 do renAspect = 1.778
            
            local offsetX = 0
            local offsetY = 0
            local fieldX = 0
            local fieldY = 0
            
            if winAspect > renAspect then (
                fieldY = winY
                fieldX = fieldY * renAspect
                offsetX = (winX - fieldX) / 2.0 + 1
                offsetY = (winY - fieldY) / 2.0 + 1
            ) else (
                fieldX = winX
                fieldY = fieldX / renAspect
                offsetX = (winX - fieldX) / 2.0 + 1
                offsetY = (winY - fieldY) / 2.0 + 1
            )
            
            if Flow_AI_CompGuides.custom do (
                Flow_AI_CompGuides.drawCustomLines Flow_AI_CompGuides.custom_x Flow_AI_CompGuides.custom_y fieldX fieldY offsetX offsetY Flow_AI_CompGuides.clr_custom
            )
            if Flow_AI_CompGuides.spiral do (
                Flow_AI_CompGuides.drawGoldenSpiral fieldX fieldY offsetX offsetY Flow_AI_CompGuides.clr_spiral
            )
            if Flow_AI_CompGuides.golden do (
                Flow_AI_CompGuides.drawGoldenRatio fieldX fieldY offsetX offsetY Flow_AI_CompGuides.clr_golden
            )
            if Flow_AI_CompGuides.thirds do (
                Flow_AI_CompGuides.drawThirds fieldX fieldY offsetX offsetY Flow_AI_CompGuides.clr_thirds
            )
            if Flow_AI_CompGuides.diagonals do (
                Flow_AI_CompGuides.drawDiagonals fieldX fieldY offsetX offsetY Flow_AI_CompGuides.clr_diagonals
            )
            if Flow_AI_CompGuides.cross do (
                Flow_AI_CompGuides.drawCross fieldX fieldY offsetX offsetY Flow_AI_CompGuides.clr_cross
            )
            if Flow_AI_CompGuides.triangle do (
                Flow_AI_CompGuides.drawGoldenTriangle fieldX fieldY offsetX offsetY Flow_AI_CompGuides.clr_triangle
            )
            if Flow_AI_CompGuides.diagthirds do (
                Flow_AI_CompGuides.drawDiagThirds fieldX fieldY offsetX offsetY Flow_AI_CompGuides.clr_diagthirds
            )
            
            gw.enlargeUpdateRect #whole
            gw.updateScreen()
        ),
        
        fn register = (
            callbacks.removeScripts id:#Flow_AI_CompGuides_SceneEvents
            unregisterRedrawViewsCallback Flow_AI_CompGuides.drawCallback
            registerRedrawViewsCallback Flow_AI_CompGuides.drawCallback
            
            callbacks.addScript #filePostOpen "if Flow_AI_CompGuides != undefined and Flow_AI_CompGuides.hasActiveGuides() do Flow_AI_CompGuides.redrawTargetView force:true" id:#Flow_AI_CompGuides_SceneEvents
            callbacks.addScript #systemPostReset "if Flow_AI_CompGuides != undefined do Flow_AI_CompGuides.removeCameraRig()" id:#Flow_AI_CompGuides_SceneEvents
            callbacks.addScript #filePreSave "if Flow_AI_CompGuides != undefined do Flow_AI_CompGuides.removeCameraRig()" id:#Flow_AI_CompGuides_SceneEvents
            callbacks.addScript #filePostSave "if Flow_AI_CompGuides != undefined and Flow_AI_CompGuides.hasActiveGuides() and Flow_AI_CompGuides.lock_to_render_view do Flow_AI_CompGuides.redrawTargetView force:true" id:#Flow_AI_CompGuides_SceneEvents
            callbacks.addScript #viewportChange "if Flow_AI_CompGuides != undefined and Flow_AI_CompGuides.hasActiveGuides() do Flow_AI_CompGuides.redrawTargetView force:false" id:#Flow_AI_CompGuides_SceneEvents
            callbacks.addScript #renderParamsChanged "if Flow_AI_CompGuides != undefined and Flow_AI_CompGuides.hasActiveGuides() do Flow_AI_CompGuides.redrawTargetView force:false" id:#Flow_AI_CompGuides_SceneEvents
            
            Flow_AI_CompGuides.redrawTargetView force:true
        ),
        
        fn unregister = (
            callbacks.removeScripts id:#Flow_AI_CompGuides_SceneEvents
            unregisterRedrawViewsCallback Flow_AI_CompGuides.drawCallback
            Flow_AI_CompGuides.removeCameraRig()
            completeRedraw()
        ),
        
        fn clearAll = (
            Flow_AI_CompGuides.thirds = false
            Flow_AI_CompGuides.diagonals = false
            Flow_AI_CompGuides.golden = false
            Flow_AI_CompGuides.triangle = false
            Flow_AI_CompGuides.spiral = false
            Flow_AI_CompGuides.cross = false
            Flow_AI_CompGuides.diagthirds = false
            Flow_AI_CompGuides.custom = false
            Flow_AI_CompGuides.saved_guides = #()
            Flow_AI_CompGuides.is_hidden = false
            Flow_AI_CompGuides.removeCameraRig()
            Flow_AI_CompGuides.redrawTargetView force:true
        ),
        
        fn rotateSpiral = (
            Flow_AI_CompGuides.spiral_mode = mod (Flow_AI_CompGuides.spiral_mode + 1) 4
            Flow_AI_CompGuides.redrawTargetView force:true
            Flow_AI_CompGuides.spiral_mode
        ),
        
        fn rotateTriangle = (
            Flow_AI_CompGuides.triangle_mode = mod (Flow_AI_CompGuides.triangle_mode + 1) 2
            Flow_AI_CompGuides.redrawTargetView force:true
            Flow_AI_CompGuides.triangle_mode
        )
    )
    
    if Flow_AI_CompGuides != undefined do (
        try ( Flow_AI_CompGuides.unregister() ) catch ()
    )
    Flow_AI_CompGuides = Flow_AI_CompGuides_Def()
    Flow_AI_CompGuides.register()
    OK
)
