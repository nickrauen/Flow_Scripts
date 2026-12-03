/*
================================================================================
Script:       Batch_DWG_Importer.ms
Version:      1.0.0
Last Updated: 2026-11-14
Description:  Importação automatizada e organização em lote de arquivos DWG no 3ds Max
================================================================================
*/
global SCRIPT_VERSION = "1.0.0"

global BatchDWGImporter_Rollout

try (destroyDialog BatchDWGImporter_Rollout) catch()

rollout BatchDWGImporter_Rollout "Batch DWG Importer - Flow Tools" width:440 height:575
(
	-- Estado interno
	local dwgFileList = #()
	local lastFolder = @"N:\00_TRABALHOS\CONSTRUMALL\098_Rider_Ipanema_Tatuape\00_Input\Limpas"
	local hasCorona = (CoronaLegacyMtl != undefined)
	
	-- Helper: Nome único para nós
	fn getUniqueNodeName baseName =
	(
		if getNodeByName baseName == undefined then baseName else (uniqueName (baseName + "_"))
	)
	
	-- Helper: Busca recursiva de DWG
	fn getDWGFilesRecursive dir =
	(
		local list = #()
		local dirQueue = #(dir)
		while dirQueue.count > 0 do (
			local cur = dirQueue[1]
			deleteItem dirQueue 1
			if not (matchPattern cur pattern:@"*\") do cur += @"\"
			local files = getFiles (cur + "*.dwg")
			for f in files do append list f
			local subs = getDirectories (cur + "*")
			for d in subs do append dirQueue d
		)
		list
	)
	
	-- Helper: Achatar todos os vértices de uma spline 2D para Z = 0
	fn flattenSplineToZero sp =
	(
		if not (isKindOf sp SplineShape) and not (isKindOf sp line) do (
			if canConvertTo sp SplineShape do convertToSplineShape sp
		)
		if isKindOf sp SplineShape do (
			for s = 1 to (numSplines sp) do (
				for k = 1 to (numKnots sp s) do (
					local p = getKnotPoint sp s k
					p.z = 0.0
					setKnotPoint sp s k p
					local inV = getInVec sp s k
					inV.z = 0.0
					setInVec sp s k inV
					local outV = getOutVec sp s k
					outV.z = 0.0
					setOutVec sp s k outV
				)
			)
			updateShape sp
		)
	)
	
	-- Helper: Converte um material para CoronaLegacyMtl
	fn convertSingleMaterialToCoronaLegacy mtl dwgFolder baseName =
	(
		if mtl == undefined or CoronaLegacyMtl == undefined do return mtl
		if (isKindOf mtl CoronaLegacyMtl) do return mtl
		
		local baseColorTex = undefined
		local diffuseCol = undefined
		local bumpTex = undefined
		
		if (isKindOf mtl PhysicalMaterial) then (
			baseColorTex = mtl.base_color_map
			diffuseCol = mtl.base_color
			if mtl.bump_map != undefined do bumpTex = mtl.bump_map
		) else if (isKindOf mtl Standardmaterial) then (
			baseColorTex = mtl.diffuseMap
			diffuseCol = mtl.diffuse
			if mtl.bumpMap != undefined do bumpTex = mtl.bumpMap
		) else if (classOf mtl == Autodesk_Material) then (
			baseColorTex = try(mtl.Generic_Image)catch(undefined)
			diffuseCol = try(mtl.Generic_Color)catch(undefined)
			bumpTex = try(mtl.Bump_Image)catch(undefined)
		)
		
		local cMtl = CoronaLegacyMtl()
		cMtl.name = mtl.name
		cMtl.levelDiffuse = 1.0
		cMtl.levelReflect = 0.5
		cMtl.reflectGlossiness = 0.6
		
		if diffuseCol != undefined then cMtl.colorDiffuse = diffuseCol else cMtl.colorDiffuse = color 180 180 180
		if baseColorTex != undefined do cMtl.texmapDiffuse = baseColorTex
		if bumpTex != undefined do cMtl.texmapBump = bumpTex
		
		cMtl
	)
	
	-- Helper: Atualiza lista na UI
	fn refreshUIList =
	(
		local displayNames = for f in dwgFileList collect (getFilenameFile f + ".dwg")
		BatchDWGImporter_Rollout.lb_files.items = displayNames
		BatchDWGImporter_Rollout.lbl_count.text = ("Total de arquivos: " + (dwgFileList.count as string))
		BatchDWGImporter_Rollout.lbl_status.text = if dwgFileList.count > 0 then (
			(dwgFileList.count as string) + " arquivos prontos para importar."
		) else (
			"Selecione uma pasta ou arquivos para iniciar."
		)
	)
	
	-- =========================================================================
	-- GRUPO 1: SELEÇÃO DE ARQUIVOS
	-- =========================================================================
	group " 📁 Origem dos Arquivos "
	(
		button btn_sel_folder "📁 Selecionar Pasta..." width:190 height:25 across:2 align:#left tooltip:"Selecionar pasta contendo arquivos DWG"
		button btn_sel_files "📄 Selecionar Arquivos..." width:200 height:25 align:#right tooltip:"Selecionar múltiplos arquivos DWG individualmente"
		
		checkbox chk_subfolders "Buscar em subpastas" checked:true across:2 offset:[0, 2]
		button btn_clear_list "Limpar Fila" width:90 height:20 align:#right offset:[0, 2]
		
		edittext edt_folder_path "Pasta:" readOnly:true text:"" offset:[0, 1]
		listbox lb_files "Arquivos DWG na Fila:" height:3 offset:[0, 1]
		label lbl_count "Total de arquivos: 0" align:#right offset:[0, -2]
	)
	
	-- =========================================================================
	-- GRUPO 2: ORGANIZAÇÃO & NOMES
	-- =========================================================================
	group " ⚙️ Organização, Nomes & Layers "
	(
		checkbox chk_group_dwg "Agrupar cada DWG" checked:true across:2 tooltip:"Cria um grupo no 3ds Max para cada arquivo DWG"
		checkbox chk_center_pivot "Centralizar pivô" checked:true tooltip:"Move o pivô para o centro geométrico do grupo/objeto"
		
		edittext edt_prefix "Prefixo:" text:"DWG_" fieldwidth:75 across:2 offset:[0, 2] tooltip:"Texto inserido antes do nome do grupo/objetos"
		checkbox chk_include_filename "Incluir nome do DWG" checked:true offset:[0, 2] tooltip:"Inclui o nome do arquivo DWG após o prefixo"
		
		checkbox chk_prefix_group "Prefixo no Grupo" checked:true across:2 offset:[0, 1] tooltip:"Aplica o prefixo no nome do Grupo (ex: DWG_corte_rider)"
		checkbox chk_prefix_objs "Prefixo nos Objetos" checked:true offset:[0, 1] tooltip:"Aplica o prefixo nos objetos internos (ex: DWG_corte_rider_PISO)"
		
		dropdownlist ddl_layer_mode "Organização de Layers:" items:#("Layer individual por DWG (ex: DWG_Nome)", "Layer única para todos", "Manter layers nativas do CAD") selection:1 offset:[0, 2]
		edittext edt_layer_name "Nome Layer única:" text:"DWG_Imports" fieldwidth:180 visible:false offset:[0, 1]
	)
	
	-- =========================================================================
	-- GRUPO 3: GEOMETRIA, POSIÇÃO & MATERIAIS
	-- =========================================================================
	group " 📐 Geometria, Posição & Materiais "
	(
		checkbox chk_align_floor "Alinhar ao piso (Z=0)" checked:true across:2 tooltip:"Move a base do desenho/modelo para o nível Z = 0"
		checkbox chk_flatten_2d "Achatar 2D (Flatten Z=0)" checked:true tooltip:"Força todos os vértices de shapes 2D para Z=0, eliminando alturas acidentais do CAD"
		
		checkbox chk_distribute "Distribuir lado a lado" checked:true across:2 tooltip:"Posiciona os arquivos em linha no eixo X evitando sobreposição"
		spinner spn_spacing "Espaçamento:" range:[0.0, 100000.0, 500.0] type:#float fieldwidth:55 offset:[0, 0] tooltip:"Distância entre as caixas delimitadoras de cada desenho"
		
		checkbox chk_remove_mat "Remover materiais (Cores CAD)" checked:true across:2 tooltip:"Remove os materiais genéricos para que as linhas exibam as cores das camadas do CAD"
		checkbox chk_clean_cad_layers "Limpar layers vazias CAD" checked:true tooltip:"Remove layers criadas pelo AutoCAD que ficarem vazias após a organização"
		
		checkbox chk_convert_poly "Converter para Poly" checked:false across:2 tooltip:"Converte malhas 3D para Editable Poly"
		checkbox chk_corona_legacy "Converter para Corona" checked:false enabled:hasCorona tooltip:"Converte materiais para CoronaLegacyMtl"
	)
	
	-- =========================================================================
	-- GRUPO 4: IMPORTAÇÃO
	-- =========================================================================
	group " 🚀 Importação "
	(
		button btn_run_import "IMPORTAR DWG EM LOTE" height:36 width:400 tooltip:"Inicia a importação de todos os arquivos DWG da lista"
		progressbar pb_progress value:0 height:10 color:(color 0 160 255) offset:[0, 3]
		label lbl_status "Pronto para iniciar." align:#center offset:[0, 1]
	)
	
	-- =========================================================================
	-- FUNÇÃO CENTRAL DE IMPORTAÇÃO
	-- =========================================================================
	fn doBatchImport showPopup:true optDoGroup:unsupplied optDoCenterPivot:unsupplied optCustomPrefix:unsupplied optDoIncludeFile:unsupplied optDoPrefixGroup:unsupplied optDoPrefixObjs:unsupplied optLayerMode:unsupplied optSingleLayerName:unsupplied optDoCleanCadLayers:unsupplied optDoAlignFloor:unsupplied optDoFlatten2D:unsupplied optDoDistribute:unsupplied optSpacing:unsupplied optDoRemoveMat:unsupplied optDoCoronaLegacy:unsupplied optDoConvertPoly:unsupplied =
	(
		if dwgFileList.count == 0 then (
			if showPopup do messageBox "Nenhum arquivo DWG na lista! Selecione uma pasta ou arquivos primeiro." title:"Batch DWG Importer" beep:true
			return false
		)
		
		local doGroup         = if optDoGroup != unsupplied then optDoGroup else chk_group_dwg.checked
		local doCenterPivot   = if optDoCenterPivot != unsupplied then optDoCenterPivot else chk_center_pivot.checked
		local customPrefix    = if optCustomPrefix != unsupplied then optCustomPrefix else edt_prefix.text
		local doIncludeFile   = if optDoIncludeFile != unsupplied then optDoIncludeFile else chk_include_filename.checked
		local doPrefixGroup   = if optDoPrefixGroup != unsupplied then optDoPrefixGroup else chk_prefix_group.checked
		local doPrefixObjs    = if optDoPrefixObjs != unsupplied then optDoPrefixObjs else chk_prefix_objs.checked
		
		local layerMode       = if optLayerMode != unsupplied then optLayerMode else ddl_layer_mode.selection -- 1: por DWG, 2: única, 3: nativas
		local singleLayerName = if optSingleLayerName != unsupplied then optSingleLayerName else edt_layer_name.text
		local doCleanCadLayers= if optDoCleanCadLayers != unsupplied then optDoCleanCadLayers else chk_clean_cad_layers.checked
		
		local doAlignFloor    = if optDoAlignFloor != unsupplied then optDoAlignFloor else chk_align_floor.checked
		local doFlatten2D     = if optDoFlatten2D != unsupplied then optDoFlatten2D else chk_flatten_2d.checked
		local doDistribute    = if optDoDistribute != unsupplied then optDoDistribute else chk_distribute.checked
		local spacingVal      = if optSpacing != unsupplied then optSpacing else spn_spacing.value
		
		local doRemoveMat     = if optDoRemoveMat != unsupplied then optDoRemoveMat else chk_remove_mat.checked
		local doCoronaLegacy  = (if optDoCoronaLegacy != unsupplied then optDoCoronaLegacy else chk_corona_legacy.checked) and (CoronaLegacyMtl != undefined)
		local doConvertPoly   = if optDoConvertPoly != unsupplied then optDoConvertPoly else chk_convert_poly.checked
		
		local currentOffsetX = 0.0
		local totalSuccess = 0
		local allImportedNodes = #()
		local allCreatedGroups = #()
		
		-- Target para Layer única se selecionado
		local singleTargetLayer = undefined
		if layerMode == 2 and singleLayerName != "" do (
			singleTargetLayer = LayerManager.getLayerFromName singleLayerName
			if singleTargetLayer == undefined do (
				singleTargetLayer = LayerManager.newLayerFromName singleLayerName
			)
		)
		
		disableSceneRedraw()
		
		try (
			for fIdx = 1 to dwgFileList.count do
			(
				local dwgPath = dwgFileList[fIdx]
				local baseName = getFilenameFile dwgPath
				local dwgFolder = getFilenamePath dwgPath
				
				if BatchDWGImporter_Rollout.open do (
					lbl_status.text = ("Importando (" + (fIdx as string) + "/" + (dwgFileList.count as string) + "): " + baseName)
					pb_progress.value = (((fIdx - 1) as float / dwgFileList.count) * 100.0)
				)
				windows.processPostedMessages()
				
				local beforeObjs = objects as array
				local beforeLayers = for i = 0 to (LayerManager.count - 1) collect (LayerManager.getLayer i).name
				
				local importSuccess = false
				try (
					importSuccess = importFile dwgPath #noPrompt
				) catch (
					importSuccess = false
				)
				
				if not importSuccess do continue
				
				local afterObjs = objects as array
				local newObjs = for o in afterObjs where (findItem beforeObjs o == 0) collect o
				if newObjs.count == 0 do continue
				
				local afterLayers = for i = 0 to (LayerManager.count - 1) collect (LayerManager.getLayer i).name
				local createdCadLayers = for l in afterLayers where (findItem beforeLayers l == 0) collect l
				
				totalSuccess += 1
				
				-- 1. Achatar linhas 2D para Z = 0 se solicitado
				if doFlatten2D do (
					for o in newObjs where (isValidNode o and isKindOf o Shape) do (
						flattenSplineToZero o
					)
				)
				
				-- 2. Tratamento de Materiais
				if doRemoveMat then (
					for o in newObjs where (isValidNode o and o.mat != undefined) do (
						o.mat = undefined
					)
				) else (
					for o in newObjs where (isValidNode o and o.mat != undefined) do (
						if doCoronaLegacy then (
							o.mat = convertSingleMaterialToCoronaLegacy o.mat dwgFolder baseName
						) else (
							o.mat.name = getUniqueNodeName (customPrefix + baseName + "_Mat")
						)
					)
				)
				
				-- 3. Renomear / Prefixar objetos
				if doPrefixObjs do (
					for o in newObjs where isValidNode o do (
						local cleanName = substituteString o.name "Layer:" ""
						cleanName = substituteString cleanName ":" "_"
						
						local finalObjName = ""
						if doIncludeFile then (
							finalObjName = customPrefix + baseName + "_" + cleanName
						) else (
							if customPrefix != "" then (
								finalObjName = customPrefix + cleanName
							) else (
								finalObjName = cleanName
							)
						)
						o.name = getUniqueNodeName finalObjName
					)
				)
				
				-- 4. Conversão para Poly se solicitado
				if doConvertPoly do (
					for o in newObjs where (isValidNode o and canConvertTo o Editable_Poly and not (isKindOf o Shape)) do (
						convertToPoly o
					)
				)
				
				-- 5. Calcular Bounding Box dos nós importados
				local minX = 1e9, maxX = -1e9
				local minY = 1e9, maxY = -1e9
				local minZ = 1e9, maxZ = -1e9
				for o in newObjs where isValidNode o do (
					if o.min.x < minX do minX = o.min.x
					if o.max.x > maxX do maxX = o.max.x
					if o.min.y < minY do minY = o.min.y
					if o.max.y > maxY do maxY = o.max.y
					if o.min.z < minZ do minZ = o.min.z
					if o.max.z > maxZ do maxZ = o.max.z
				)
				
				-- 6. Agrupamento (com prefixo no grupo se solicitado)
				local dwgGroup = undefined
				if doGroup do (
					local finalGrpName = if doPrefixGroup then (
						customPrefix + baseName
					) else (
						baseName
					)
					if finalGrpName == "" do finalGrpName = baseName
					
					dwgGroup = group newObjs name:(getUniqueNodeName finalGrpName)
					setGroupOpen dwgGroup false
					if doCenterPivot do centerPivot dwgGroup
					append allCreatedGroups dwgGroup
				)
				
				-- Centralizar pivô em objetos individuais se não agrupado
				if not doGroup and doCenterPivot do (
					for o in newObjs where isValidNode o do centerPivot o
				)
				
				-- Nós raiz para transformação (se grupo existe, move apenas o grupo head)
				local rootObjs = if dwgGroup != undefined then #(dwgGroup) else (
					for o in newObjs where (isValidNode o and (o.parent == undefined or findItem newObjs o.parent == 0)) collect o
				)
				
				-- 7. Deslocamentos de Posição (Alinhar ao piso / Distribuir)
				local shiftX = 0.0
				local shiftY = 0.0
				local shiftZ = 0.0
				
				if doAlignFloor and minZ < 1e8 do (
					shiftZ = -minZ
				)
				
				if doDistribute and minX < 1e8 and maxX > -1e8 do (
					shiftX = currentOffsetX - minX
					if minY < 1e8 do shiftY = -minY
					local dwgWidth = maxX - minX
					currentOffsetX += dwgWidth + spacingVal
				)
				
				if (shiftX != 0.0 or shiftY != 0.0 or shiftZ != 0.0) do (
					for r in rootObjs where isValidNode r do (
						move r [shiftX, shiftY, shiftZ]
					)
				)
				
				-- 8. Gerenciamento de Layers
				local fileLayer = undefined
				if layerMode == 1 then (
					local lyrName = if doPrefixGroup then (customPrefix + baseName) else ("DWG_" + baseName)
					fileLayer = LayerManager.getLayerFromName lyrName
					if fileLayer == undefined do fileLayer = LayerManager.newLayerFromName lyrName
					for o in newObjs where isValidNode o do fileLayer.addNode o
					if dwgGroup != undefined and isValidNode dwgGroup do fileLayer.addNode dwgGroup
				) else if layerMode == 2 and singleTargetLayer != undefined then (
					for o in newObjs where isValidNode o do singleTargetLayer.addNode o
					if dwgGroup != undefined and isValidNode dwgGroup do singleTargetLayer.addNode dwgGroup
				)
				
				-- 9. Limpeza de layers CAD vazias
				if doCleanCadLayers and layerMode != 3 do (
					for lName in createdCadLayers do (
						local lyr = LayerManager.getLayerFromName lName
						if lyr != undefined do (
							local nList = #()
							lyr.nodes &nList
							if nList.count == 0 do LayerManager.deleteLayerByName lName
						)
					)
				)
				
				for o in newObjs where isValidNode o do append allImportedNodes o
				if dwgGroup != undefined and isValidNode dwgGroup do append allImportedNodes dwgGroup
			)
		) catch (
			local err = getCurrentException()
			format "Exceção durante a importação DWG: %\n" err
		)
		
		enableSceneRedraw()
		redrawViews()
		
		if BatchDWGImporter_Rollout.open do (
			pb_progress.value = 100
			lbl_status.text = ("Concluído! " + (totalSuccess as string) + " de " + (dwgFileList.count as string) + " arquivos importados.")
		)
		
		if allCreatedGroups.count > 0 then (
			select (for g in allCreatedGroups where isValidNode g collect g)
			max zoomext sel
		) else if allImportedNodes.count > 0 do (
			select (for o in allImportedNodes where isValidNode o collect o)
			max zoomext sel
		)
		
		if showPopup do (
			messageBox ("Importação Concluída com Sucesso!\n\n" + \
				"Arquivos DWG importados: " + (totalSuccess as string) + " de " + (dwgFileList.count as string) + "\n" + \
				"Objetos adicionados: " + (allImportedNodes.count as string) + "\n" + \
				(if allCreatedGroups.count > 0 then ("Grupos criados: " + (allCreatedGroups.count as string) + "\n") else "") + \
				"Todos os desenhos foram organizados e posicionados.") \
				title:"Batch DWG Importer" beep:false
		)
		
		totalSuccess
	)
	
	-- =========================================================================
	-- EVENTOS
	-- =========================================================================
	
	-- Modo de Layer
	on ddl_layer_mode selected idx do
	(
		edt_layer_name.visible = (idx == 2)
	)
	
	-- Seleção de pasta
	on btn_sel_folder pressed do
	(
		local initDir = if (doesFileExist lastFolder) then lastFolder else (getDir #scene)
		local picked = getSavePath caption:"Selecione a pasta contendo os DWG:" initialDir:initDir
		if picked != undefined and picked != "" do
		(
			lastFolder = picked
			edt_folder_path.text = picked
			
			local found = #()
			if chk_subfolders.checked then (
				found = getDWGFilesRecursive picked
			) else (
				local slash = if (matchPattern picked pattern:@"*\") then "" else @"\"
				found = getFiles (picked + slash + "*.dwg")
			)
			
			dwgFileList = found
			refreshUIList()
		)
	)
	
	-- Seleção de arquivos individuais
	on btn_sel_files pressed do
	(
		local dlg = dotNetObject "System.Windows.Forms.OpenFileDialog"
		dlg.Title = "Selecione um ou mais arquivos DWG"
		dlg.Filter = "AutoCAD Drawing (*.dwg)|*.dwg|Todos os Arquivos (*.*)|*.*"
		dlg.Multiselect = true
		if (doesFileExist lastFolder) do dlg.InitialDirectory = lastFolder
		
		local res = dlg.ShowDialog()
		local dlgResult = dotNetClass "System.Windows.Forms.DialogResult"
		if res == dlgResult.OK do
		(
			local picked = dlg.FileNames
			if picked.count > 0 do (
				lastFolder = getFilenamePath picked[1]
				edt_folder_path.text = lastFolder
				for f in picked do (
					if findItem dwgFileList f == 0 do append dwgFileList f
				)
				refreshUIList()
			)
		)
	)
	
	-- Limpar lista
	on btn_clear_list pressed do
	(
		dwgFileList = #()
		edt_folder_path.text = ""
		pb_progress.value = 0
		refreshUIList()
	)
	
	-- Toggle de subpastas
	on chk_subfolders changed state do
	(
		if edt_folder_path.text != "" and (doesFileExist edt_folder_path.text) do
		(
			local p = edt_folder_path.text
			if state then (
				dwgFileList = getDWGFilesRecursive p
			) else (
				local slash = if (matchPattern p pattern:@"*\") then "" else @"\"
				dwgFileList = getFiles (p + slash + "*.dwg")
			)
			refreshUIList()
		)
	)
	
	-- Executar Importação em Lote
	on btn_run_import pressed do
	(
		doBatchImport showPopup:true
	)
	
	-- Inicialização do diálogo
	on BatchDWGImporter_Rollout open do
	(
		if (doesFileExist lastFolder) do (
			edt_folder_path.text = lastFolder
			dwgFileList = getDWGFilesRecursive lastFolder
			refreshUIList()
		)
	)
)

global FlowBatchDWG_RunBatch
fn FlowBatchDWG_RunBatch dwgList doGroup:true doCenterPivot:true customPrefix:"DWG_" doIncludeFile:true doPrefixGroup:true doPrefixObjs:true layerMode:1 singleLayerName:"DWG_Imports" doCleanCadLayers:true doAlignFloor:true doFlatten2D:true doDistribute:true spacingVal:500.0 doRemoveMat:true doCoronaLegacy:false doConvertPoly:false showPopup:true =
(
	local r = BatchDWGImporter_Rollout
	r.dwgFileList = for f in dwgList collect f
	r.doBatchImport showPopup:showPopup optDoGroup:doGroup optDoCenterPivot:doCenterPivot optCustomPrefix:customPrefix optDoIncludeFile:doIncludeFile optDoPrefixGroup:doPrefixGroup optDoPrefixObjs:doPrefixObjs optLayerMode:layerMode optSingleLayerName:singleLayerName optDoCleanCadLayers:doCleanCadLayers optDoAlignFloor:doAlignFloor optDoFlatten2D:doFlatten2D optDoDistribute:doDistribute optSpacing:spacingVal optDoRemoveMat:doRemoveMat optDoCoronaLegacy:doCoronaLegacy optDoConvertPoly:doConvertPoly
)

-- Abrir interface moderna Scene Flow v2.0 (fallback para rollout clássico)
(
	local pyScript = (getDir #userScripts) + @"\FlowHub\tools\launch_batch_dwg.py"
	if not doesFileExist pyScript do pyScript = @"C:\Users\Nick\Documents\Antigravity\Scripts\FlowHub\tools\launch_batch_dwg.py"
	local launched = false
	if doesFileExist pyScript do (
		try (
			local py = execute ("py" + "thon")
			if py != undefined then py.executeFile pyScript else python.ExecuteFile pyScript
			launched = true
		) catch (
			launched = false
		)
	)
	if not launched do createDialog BatchDWGImporter_Rollout style:#(#style_titlebar, #style_border, #style_sysmenu, #style_resizing)
)
