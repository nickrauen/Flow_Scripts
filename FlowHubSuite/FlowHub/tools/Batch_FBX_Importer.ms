/*
================================================================================
Script:       Batch_FBX_Importer.ms
Version:      1.0.0
Last Updated: 2026-11-14
Description:  Importação em lote de arquivos FBX com conversão de materiais Corona PBR
================================================================================
*/
global SCRIPT_VERSION = "1.0.0"

global BatchFBXImporter_Rollout

try (destroyDialog BatchFBXImporter_Rollout) catch()

rollout BatchFBXImporter_Rollout "Batch FBX Importer - Flow Tools" width:450 height:615
(
	-- Estado interno
	local fbxFileList = #()
	local lastFolder = @"N:\00_TRABALHOS\0_PORTFOLIO\Pachinko\Teste_script"
	local hasCorona = (CoronaLegacyMtl != undefined)
	
	-- Helper: Nome único para nós
	fn getUniqueNodeName baseName =
	(
		if getNodeByName baseName == undefined then baseName else (uniqueName (baseName + "_"))
	)
	
	-- Helper: Busca recursiva de FBX
	fn getFBXFilesRecursive dir =
	(
		local list = #()
		local dirQueue = #(dir)
		while dirQueue.count > 0 do (
			local cur = dirQueue[1]
			deleteItem dirQueue 1
			if not (matchPattern cur pattern:@"*\") do cur += @"\"
			local files = getFiles (cur + "*.fbx")
			for f in files do append list f
			local subs = getDirectories (cur + "*")
			for d in subs do append dirQueue d
		)
		list
	)
	
	-- Helper: Converte um material para CoronaLegacyMtl conforme setup PBR
	fn convertSingleMaterialToCoronaLegacy mtl fbxFolder baseName =
	(
		if mtl == undefined or CoronaLegacyMtl == undefined do return mtl
		if (isKindOf mtl CoronaLegacyMtl) do return mtl
		
		local baseColorTex = undefined
		local roughnessTex = undefined
		local normalTex = undefined
		
		-- 1. Tenta extrair mapas do material importado pelo FBX
		if (isKindOf mtl PhysicalMaterial) then (
			baseColorTex = mtl.base_color_map
			roughnessTex = mtl.roughness_map
			if mtl.bump_map != undefined do (
				if (isKindOf mtl.bump_map Normal_Bump) then (
					normalTex = mtl.bump_map.normal_map
				) else (
					normalTex = mtl.bump_map
				)
			)
		) else if (isKindOf mtl Standardmaterial) then (
			baseColorTex = mtl.diffuseMap
			if mtl.bumpMap != undefined do (
				if (isKindOf mtl.bumpMap Normal_Bump) then (
					normalTex = mtl.bumpMap.normal_map
				) else (
					normalTex = mtl.bumpMap
				)
			)
		)
		
		-- 2. Fallback: Se algum mapa não veio linkado no FBX, busca os arquivos na pasta do FBX
		if roughnessTex == undefined and fbxFolder != undefined and (doesFileExist fbxFolder) do (
			local roughFiles = getFiles (fbxFolder + "*rough*.png")
			if roughFiles.count == 0 do roughFiles = getFiles (fbxFolder + "*rough*.jpg")
			if roughFiles.count > 0 do (
				roughnessTex = Bitmaptexture fileName:roughFiles[1] name:"roughness_texture"
			)
		)
		
		if normalTex == undefined and fbxFolder != undefined and (doesFileExist fbxFolder) do (
			local normFiles = getFiles (fbxFolder + "*normal*.png")
			if normFiles.count == 0 do normFiles = getFiles (fbxFolder + "*normal*.jpg")
			if normFiles.count == 0 do normFiles = getFiles (fbxFolder + "*nrm*.png")
			if normFiles.count > 0 do (
				normalTex = Bitmaptexture fileName:normFiles[1] name:"normalmap_texture"
			)
		)
		
		if baseColorTex == undefined and fbxFolder != undefined and (doesFileExist fbxFolder) do (
			local allPngs = getFiles (fbxFolder + "*.png")
			for bf in allPngs where baseColorTex == undefined do (
				local lbf = toLower bf
				if not (matchPattern lbf pattern:"*rough*") and \
				   not (matchPattern lbf pattern:"*normal*") and \
				   not (matchPattern lbf pattern:"*metal*") and \
				   not (matchPattern lbf pattern:"*ao*") do (
					baseColorTex = Bitmaptexture fileName:bf name:"base_color_texture"
				)
			)
		)
		
		-- 3. Criação do CoronaLegacyMtl configurado
		local cMtl = CoronaLegacyMtl()
		cMtl.name = mtl.name
		cMtl.levelDiffuse = 1.0
		cMtl.levelReflect = 1.0
		cMtl.colorReflect = color 255 255 255
		
		-- Slot 1: Diffuse Color <- Base Color
		if baseColorTex != undefined do (
			cMtl.texmapDiffuse = baseColorTex
		)
		
		-- Slot 2: Refl. Glossiness <- CoronaColorCorrect (Invert Colors: ON) <- Roughness
		if roughnessTex != undefined do (
			local cc = CoronaColorCorrect()
			cc.name = "ColorCorrect_" + (getFilenameFile (try(roughnessTex.filename)catch("roughness")))
			cc.inputTexmap = roughnessTex
			cc.invert = true
			cMtl.texmapReflectGlossiness = cc
		)
		
		-- Slot 3: Bump <- CoronaNormal (Add Gamma to Input: ON, Multiplier: 1.0) <- Normal Map
		if normalTex != undefined do (
			local cn = CoronaNormal()
			cn.name = "CoronaNormal_" + (getFilenameFile (try(normalTex.filename)catch("normal")))
			cn.normalMap = normalTex
			cn.addGamma = true
			cn.multiplier = 1.0
			cMtl.texmapBump = cn
		)
		
		cMtl
	)
	
	-- Helper: Converte materiais de um nó (trata material simples e Multimaterial)
	fn convertNodeMaterialsToCoronaLegacy obj fbxFolder baseName =
	(
		if obj == undefined or obj.mat == undefined or CoronaLegacyMtl == undefined do return false
		if (isKindOf obj.mat Multimaterial) then (
			for idx = 1 to obj.mat.materialList.count do (
				if obj.mat.materialList[idx] != undefined do (
					obj.mat.materialList[idx] = convertSingleMaterialToCoronaLegacy obj.mat.materialList[idx] fbxFolder baseName
				)
			)
		) else (
			obj.mat = convertSingleMaterialToCoronaLegacy obj.mat fbxFolder baseName
		)
		true
	)
	
	-- Helper: Atualiza lista na UI
	fn refreshUIList =
	(
		local displayNames = for f in fbxFileList collect (getFilenameFile f + ".fbx")
		BatchFBXImporter_Rollout.lb_files.items = displayNames
		BatchFBXImporter_Rollout.lbl_count.text = ("Total de arquivos: " + (fbxFileList.count as string))
		BatchFBXImporter_Rollout.lbl_status.text = if fbxFileList.count > 0 then (
			(fbxFileList.count as string) + " arquivos prontos para importar."
		) else (
			"Selecione uma pasta ou arquivos para iniciar."
		)
	)
	
	-- =========================================================================
	-- GRUPO 1: SELEÇÃO DE ARQUIVOS
	-- =========================================================================
	group " 📁 Origem dos Arquivos "
	(
		button btn_sel_folder "📁 Selecionar Pasta..." width:195 height:28 across:2 align:#left tooltip:"Selecionar pasta contendo arquivos FBX"
		button btn_sel_files "📄 Selecionar Arquivos..." width:205 height:28 align:#right tooltip:"Selecionar múltiplos arquivos FBX individualmente"
		
		checkbox chk_subfolders "Buscar em subpastas recursivamente" checked:true offset:[0, 2]
		edittext edt_folder_path "Pasta:" readOnly:true text:"" offset:[0, 2]
		
		listbox lb_files "Arquivos FBX na Fila:" height:7 offset:[0, 2]
		
		button btn_clear_list "Limpar Lista" width:100 height:22 across:2 align:#left
		label lbl_count "Total de arquivos: 0" align:#right offset:[0, 3]
	)
	
	-- =========================================================================
	-- GRUPO 2: OPÇÕES DE IMPORTAÇÃO
	-- =========================================================================
	group " ⚙️ Opções de Importação "
	(
		checkbox chk_rename_mesh "Renomear objetos com o nome do arquivo FBX" checked:true tooltip:"Evita que o Max sobrescreva malhas com nomes repetidos (ex: Mesh_0)"
		checkbox chk_rename_mat "Renomear materiais com o nome do arquivo" checked:true tooltip:"Nomeia os materiais de forma única evitando colisões"
		checkbox chk_convert_poly "Converter malhas para Editable Poly" checked:true tooltip:"Converte automaticamente após a importação"
		
		checkbox chk_corona_legacy "Converter para Corona Legacy (CoronaLegacyMtl)" checked:hasCorona enabled:hasCorona tooltip:"Cria material CoronaLegacy com CoronaColorCorrect (Invert) no Glossiness, CoronaNormal (Add Gamma) no Bump e Reflection Level 1.0"
		
		checkbox chk_align_floor "Alinhar base ao piso (Z = 0)" checked:true tooltip:"Move a base do objeto para o nível zero"
		
		checkbox chk_distribute "Distribuir objetos lado a lado (evitar sobreposição)" checked:true offset:[0, 2]
		spinner spn_spacing "Espaçamento (distância):" range:[0.0, 10000.0, 30.0] type:#float fieldwidth:65 offset:[20, 0] tooltip:"Distância entre as caixas delimitadoras de cada modelo"
		
		checkbox chk_new_layer "Criar nova Layer na cena" checked:false across:2 offset:[0, 2]
		edittext edt_layer_name "" text:"FBX_Imports" fieldwidth:140 offset:[10, 0]
	)
	
	-- =========================================================================
	-- GRUPO 3: AÇÃO E PROGRESSO
	-- =========================================================================
	group " 🚀 Importação "
	(
		button btn_run_import "IMPORTAR FBX EM LOTE" height:42 width:410 tooltip:"Inicia a importação de todos os arquivos da lista"
		progressbar pb_progress value:0 height:14 color:(color 0 160 255) offset:[0, 6]
		label lbl_status "Pronto para iniciar." align:#center offset:[0, 2]
	)
	
	-- =========================================================================
	-- FUNÇÃO CENTRAL DE IMPORTAÇÃO
	-- =========================================================================
	fn doBatchImport showPopup:true optRenameMesh:unsupplied optRenameMat:unsupplied optConvertPoly:unsupplied optCoronaLegacy:unsupplied optAlignFloor:unsupplied optDistribute:unsupplied optSpacing:unsupplied optNewLayer:unsupplied optLayerName:unsupplied =
	(
		if fbxFileList.count == 0 then (
			if showPopup do messageBox "Nenhum arquivo FBX na lista! Selecione uma pasta ou arquivos primeiro." title:"Batch FBX Importer" beep:true
			return false
		)
		
		-- Configurações de importação do FBX para evitar qualquer popup modal
		FBXImporterSetParam "Mode" #merge
		FBXImporterSetParam "ShowWarnings" false
		FBXImporterSetParam "GenerateLog" false
		FBXImporterSetParam "Animation" false
		FBXImporterSetParam "Cameras" false
		FBXImporterSetParam "Lights" false
		FBXImporterSetParam "EmbedMedia" true
		
		local doNewLayer      = if optNewLayer != unsupplied then optNewLayer else chk_new_layer.checked
		local targetLayerName = if optLayerName != unsupplied then optLayerName else edt_layer_name.text
		local targetLayer = undefined
		if doNewLayer and targetLayerName != "" do
		(
			targetLayer = LayerManager.getLayerFromName targetLayerName
			if targetLayer == undefined do (
				targetLayer = LayerManager.newLayerFromName targetLayerName
			)
		)
		
		local doRenameMesh    = if optRenameMesh != unsupplied then optRenameMesh else chk_rename_mesh.checked
		local doRenameMat     = if optRenameMat != unsupplied then optRenameMat else chk_rename_mat.checked
		local doConvertPoly   = if optConvertPoly != unsupplied then optConvertPoly else chk_convert_poly.checked
		local doCoronaLegacy  = (if optCoronaLegacy != unsupplied then optCoronaLegacy else chk_corona_legacy.checked) and (CoronaLegacyMtl != undefined)
		local doAlignFloor    = if optAlignFloor != unsupplied then optAlignFloor else chk_align_floor.checked
		local doDistribute    = if optDistribute != unsupplied then optDistribute else chk_distribute.checked
		local spacingVal      = if optSpacing != unsupplied then optSpacing else spn_spacing.value
		
		local currentOffsetX = 0.0
		local totalSuccess = 0
		local allImportedNodes = #()
		
		disableSceneRedraw()
		
		try (
			for fIdx = 1 to fbxFileList.count do
			(
				local fbxPath = fbxFileList[fIdx]
				local baseName = getFilenameFile fbxPath
				local fbxFolder = getFilenamePath fbxPath
				
				if BatchFBXImporter_Rollout.open do (
					lbl_status.text = ("Importando (" + (fIdx as string) + "/" + (fbxFileList.count as string) + "): " + baseName)
					pb_progress.value = (((fIdx - 1) as float / fbxFileList.count) * 100.0)
				)
				windows.processPostedMessages()
				
				local beforeObjs = objects as array
				local importSuccess = false
				
				try (
					importSuccess = importFile fbxPath #noPrompt using:FBXIMP
				) catch (
					importSuccess = false
				)
				
				if not importSuccess do continue
				
				local afterObjs = objects as array
				local newObjs = for o in afterObjs where (findItem beforeObjs o == 0) collect o
				if newObjs.count == 0 do continue
				
				totalSuccess += 1
				
				-- 1. Renomeação, Material e Conversão
				for i = 1 to newObjs.count do
				(
					local o = newObjs[i]
					
					-- Renomear mesh
					if doRenameMesh do (
						if newObjs.count == 1 then (
							o.name = getUniqueNodeName baseName
						) else (
							o.name = getUniqueNodeName (baseName + "_" + o.name)
						)
					)
					
					-- Renomear material original
					if doRenameMat and o.mat != undefined do (
						o.mat.name = getUniqueNodeName (baseName + "_Mat")
					)
					
					-- Converter para CoronaLegacyMtl conforme as imagens de referência
					if doCoronaLegacy and o.mat != undefined do (
						convertNodeMaterialsToCoronaLegacy o fbxFolder baseName
					)
					
					-- Converter para Poly
					if doConvertPoly and (canConvertTo o Editable_Poly) do (
						convertToPoly o
					)
					
					-- Adicionar à Layer
					if targetLayer != undefined do (
						targetLayer.addNode o
					)
					
					append allImportedNodes o
				)
				
				-- 2. Transformações: Apenas nos nós raiz do FBX (para não acumular transformações em filhos)
				local rootObjs = for o in newObjs where (isValidNode o and (o.parent == undefined or findItem newObjs o.parent == 0)) collect o
				
				-- Alinhamento ao piso (Z = 0)
				if doAlignFloor do
				(
					local minZ = 1e9
					for o in newObjs where isValidNode o do (
						if o.min.z < minZ do minZ = o.min.z
					)
					if minZ < 1e8 do (
						for r in rootObjs where isValidNode r do (
							r.pos.z -= minZ
						)
					)
				)
				
				-- Distribuição lado a lado no eixo X
				if doDistribute do
				(
					local minX = 1e9
					local maxX = -1e9
					for o in newObjs where isValidNode o do (
						if o.min.x < minX do minX = o.min.x
						if o.max.x > maxX do maxX = o.max.x
					)
					if minX < 1e8 and maxX > -1e8 do (
						local fbxWidth = maxX - minX
						local xShift = currentOffsetX - minX
						for r in rootObjs where isValidNode r do (
							r.pos.x += xShift
						)
						currentOffsetX += fbxWidth + spacingVal
					)
				)
			)
		) catch (
			local err = getCurrentException()
			format "Exceção durante a importação: %\n" err
		)
		
		enableSceneRedraw()
		redrawViews()
		
		if BatchFBXImporter_Rollout.open do (
			pb_progress.value = 100
			lbl_status.text = ("Concluído! " + (totalSuccess as string) + " de " + (fbxFileList.count as string) + " arquivos importados com sucesso.")
		)
		
		if allImportedNodes.count > 0 do (
			select (for o in allImportedNodes where isValidNode o collect o)
			max zoomext sel
		)
		
		if showPopup do (
			messageBox ("Importação Concluída com Sucesso!\n\n" + \
				"Arquivos importados: " + (totalSuccess as string) + " de " + (fbxFileList.count as string) + "\n" + \
				"Objetos adicionados: " + (allImportedNodes.count as string) + "\n\n" + \
				(if doCoronaLegacy then "Materiais convertidos para CoronaLegacyMtl com shader network PBR!\n" else "") + \
				"Todos os objetos foram renomeados e organizados.") \
				title:"Batch FBX Importer" beep:false
		)
		
		totalSuccess
	)
	
	-- =========================================================================
	-- EVENTOS
	-- =========================================================================
	
	-- Seleção de pasta
	on btn_sel_folder pressed do
	(
		local initDir = if (doesFileExist lastFolder) then lastFolder else (getDir #scene)
		local picked = getSavePath caption:"Selecione a pasta contendo os FBX:" initialDir:initDir
		if picked != undefined and picked != "" do
		(
			lastFolder = picked
			edt_folder_path.text = picked
			
			local found = #()
			if chk_subfolders.checked then (
				found = getFBXFilesRecursive picked
			) else (
				local slash = if (matchPattern picked pattern:@"*\") then "" else @"\"
				found = getFiles (picked + slash + "*.fbx")
			)
			
			fbxFileList = found
			refreshUIList()
		)
	)
	
	-- Seleção de arquivos individuais
	on btn_sel_files pressed do
	(
		local dlg = dotNetObject "System.Windows.Forms.OpenFileDialog"
		dlg.Title = "Selecione um ou mais arquivos FBX"
		dlg.Filter = "Autodesk FBX (*.fbx)|*.fbx|Todos os Arquivos (*.*)|*.*"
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
					if findItem fbxFileList f == 0 do append fbxFileList f
				)
				refreshUIList()
			)
		)
	)
	
	-- Limpar lista
	on btn_clear_list pressed do
	(
		fbxFileList = #()
		edt_folder_path.text = ""
		pb_progress.value = 0
		refreshUIList()
	)
	
	-- Toggle de subpastas (se pasta já estiver definida, re-escaneia)
	on chk_subfolders changed state do
	(
		if edt_folder_path.text != "" and (doesFileExist edt_folder_path.text) do
		(
			local p = edt_folder_path.text
			if state then (
				fbxFileList = getFBXFilesRecursive p
			) else (
				local slash = if (matchPattern p pattern:@"*\") then "" else @"\"
				fbxFileList = getFiles (p + slash + "*.fbx")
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
	on BatchFBXImporter_Rollout open do
	(
		-- Se a pasta padrão do teste existir, preenche automaticamente para conveniência
		if (doesFileExist lastFolder) do (
			edt_folder_path.text = lastFolder
			fbxFileList = getFBXFilesRecursive lastFolder
			refreshUIList()
		)
	)
)

global FlowBatchFBX_RunBatch
fn FlowBatchFBX_RunBatch fbxList renameMesh:true renameMat:true convertPoly:true coronaLegacy:true alignFloor:true distribute:true spacingVal:30.0 newLayer:false layerName:"FBX_Imports" showPopup:true =
(
	local r = BatchFBXImporter_Rollout
	r.fbxFileList = for f in fbxList collect f
	r.doBatchImport showPopup:showPopup optRenameMesh:renameMesh optRenameMat:renameMat optConvertPoly:convertPoly optCoronaLegacy:coronaLegacy optAlignFloor:alignFloor optDistribute:distribute optSpacing:spacingVal optNewLayer:newLayer optLayerName:layerName
)

-- Abrir interface moderna Scene Flow v2.0 (fallback para rollout clássico)
(
	local pyScript = (getDir #userScripts) + @"\FlowHub\tools\launch_batch_fbx.py"
	if not doesFileExist pyScript do pyScript = @"C:\Users\Nick\Documents\Antigravity\Scripts\FlowHub\tools\launch_batch_fbx.py"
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
	if not launched do createDialog BatchFBXImporter_Rollout
)
