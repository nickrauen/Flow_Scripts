/*
================================================================================
SCRIPT: Corona Multi-Sub + MaterialByElement Importer (v1.2)
AUTOR: Antigravity
OBJETIVO:
  1. Selecionar múltiplas texturas diretamente (janela com multi-seleção Ctrl/Shift).
  2. Suporte alternativo para colar do clipboard ou carregar de pasta inteira.
  3. Filtragem inteligente de sufixos secundários (_rb, bump, displace, normal, etc.).
  4. Criar Multi/Sub-Object com materiais CoronaLegacyMtl e CoronaBitmap em Diffuse.
  5. Organizar os nós visualmente no Slate Material Editor (SME).
  6. Aplicar o material aos objetos selecionados na cena.
  7. Aplicar ou atualizar o modificador MaterialByElement com a quantidade exata
     de IDs do Multi/Sub em modo Random Distribution (method = 0).
================================================================================
*/

global CoronaMultiSub_Run
global CoronaMultiSub_OpenUI
global CoronaMultiSub_Rollout

(
	local lastSelectedDir = undefined

	-- Cache do Comparador Natural (.NET)
	local naturalComparer = undefined
	fn getNaturalComparer =
	(
		if naturalComparer == undefined do (
			try (
				local csharpCode = "
				using System;
				using System.Collections.Generic;
				using System.Runtime.InteropServices;

				public class CMultiSubNaturalSort : IComparer<string>
				{
					[DllImport(\"shlwapi.dll\", CharSet = CharSet.Unicode, ExactSpelling = true)]
					public static extern int StrCmpLogicalW(string x, string y);

					public int Compare(string x, string y)
					{
						return StrCmpLogicalW(x, y);
					}
				}
				"
				local csharpProvider = dotNetObject "Microsoft.CSharp.CSharpCodeProvider"
				local compilerParams = dotNetObject "System.CodeDom.Compiler.CompilerParameters"
				compilerParams.GenerateInMemory = true
				local compilerResults = csharpProvider.CompileAssemblyFromSource compilerParams #(csharpCode)
				if compilerResults.Errors.Count == 0 do (
					naturalComparer = compilerResults.CompiledAssembly.CreateInstance "CMultiSubNaturalSort"
				)
			) catch ()
		)
		naturalComparer
	)

	-- Ordenação natural de lista de strings (arquivos)
	fn naturalSortList fileList =
	(
		local comp = getNaturalComparer()
		if comp != undefined then (
			try (
				local dotNetList = dotNetObject "System.Collections.Generic.List`1[System.String]"
				for f in fileList do dotNetList.Add f
				dotNetList.Sort comp
				local sorted = #()
				for i = 0 to (dotNetList.Count - 1) do append sorted (dotNetList.Item i)
				return sorted
			) catch (
				sort fileList
				return fileList
			)
		) else (
			sort fileList
			return fileList
		)
	)

	-- Obter arquivos ou pasta da Área de Transferência
	fn getClipboardFilesAndFolders =
	(
		local res = #()
		try (
			local clip = dotNetClass "System.Windows.Forms.Clipboard"
			if clip.ContainsFileDropList() then (
				local dropList = clip.GetFileDropList()
				for i = 0 to (dropList.Count - 1) do (
					local item = dropList.Item i
					if doesFileExist item do (
						if (getDirectories (item + "\\*")).count >= 0 then (
							for f in (getFiles (item + "\\*.*")) do append res f
						) else (
							append res item
						)
					)
				)
			) else if clip.ContainsText() then (
				local txt = clip.GetText()
				txt = trimRight (trimLeft txt "\" \t\r\n") "\" \t\r\n"
				if doesFileExist txt do (
					if (getDirectories (txt + "\\*")).count >= 0 then (
						for f in (getFiles (txt + "\\*.*")) do append res f
					) else (
						append res txt
					)
				)
			)
		) catch ()
		res
	)

	-- Divide a string de sufixos em tokens
	fn parseTokens txt =
	(
		local raw = filterString txt ",;"
		local tokens = #()
		for t in raw do (
			local clean = trimLeft (trimRight t " \t\r\n") " \t\r\n"
			if clean != "" do append tokens clean
		)
		tokens
	)

	-- Adiciona um token à string se ainda não existir
	fn addSuffixToken currentText newToken =
	(
		local tokens = parseTokens currentText
		local found = false
		for t in tokens while not found do (
			if (toLower t == toLower newToken) do found = true
		)
		if not found do append tokens newToken
		local res = ""
		for i = 1 to tokens.count do (
			res += tokens[i]
			if i < tokens.count do res += ", "
		)
		res
	)

	-- Verifica se a base do arquivo corresponde a qualquer um dos tokens de sufixo
	fn matchesAnySuffix baseName tokens =
	(
		local matched = false
		for t in tokens while not matched do (
			local cleanToken = trimLeft (trimRight t " ") " "
			if cleanToken != "" do (
				local pat = if (findString cleanToken "*" != undefined) then cleanToken else ("*" + cleanToken + "*")
				if matchPattern baseName pattern:pat ignoreCase:true do matched = true
			)
		)
		matched
	)

	-- Filtra uma lista de arquivos de imagem segundo as regras de sufixo
	fn filterFilesList fileList filterMode:#exclude suffixText:"_rb, bump, displace, normal, rough, gloss, refl" =
	(
		if fileList == undefined or fileList.count == 0 do return #()
		
		local validExts = #(".jpg", ".jpeg", ".png", ".tif", ".tiff", ".tga", ".bmp", ".webp", ".exr")
		local tokens = parseTokens suffixText
		local filtered = #()
		
		for f in fileList do (
			local ext = toLower (getFilenameType f)
			local baseName = getFilenameFile f
			
			if (findItem validExts ext > 0) do (
				case filterMode of (
					#exclude: (
						if not (matchesAnySuffix baseName tokens) do append filtered f
					)
					#includeOnly: (
						if (matchesAnySuffix baseName tokens) do append filtered f
					)
					default: (
						append filtered f
					)
				)
			)
		)
		
		naturalSortList filtered
	)

	-- Cria o Multi/Sub a partir de uma lista de arquivos de imagem
	fn createMultiSubFromFiles filesList applyToSel:true applyMbe:true hideUnusedSlots:true =
	(
		if filesList == undefined or filesList.count == 0 do (
			messageBox "Nenhuma textura selecionada para criar o Multi/Sub." title:"Aviso"
			return false
		)
		
		-- 1. Determina nome base inteligente
		local firstFile = filesList[1]
		local folderPath = trimRight (getFilenamePath firstFile) "\\/"
		local leafName = filenameFromPath folderPath
		if (toLower leafName == "maps" or toLower leafName == "textures" or toLower leafName == "map" or toLower leafName == "texture") do (
			local parentDir = trimRight (getFilenamePath folderPath) "\\/"
			local parentName = filenameFromPath parentDir
			if parentName != "" then leafName = parentName
			else leafName = (getFilenameFile firstFile)
		)
		if leafName == "" do leafName = "MultiSub"
		local multiMatName = "MultiSub_" + leafName
		
		-- 2. Cria o Multi/Sub-Object
		local multiMat = MultiMaterial name:multiMatName numsubs:filesList.count
		
		for i = 1 to filesList.count do (
			local texPath = filesList[i]
			local subName = getFilenameFile texPath
			
			local subMtl = CoronaLegacyMtl name:subName
			local bmpMap = CoronaBitmap filename:texPath
			subMtl.texmapDiffuse = bmpMap
			
			try (showTextureMap subMtl bmpMap true) catch ()
			
			multiMat.materialList[i] = subMtl
			multiMat.names[i] = subName
		)
		
		-- 3. Exibe no Slate Material Editor (SME)
		try (
			if not (sme.isOpen()) do sme.Open()
			if sme.GetNumViews() == 0 do sme.CreateView "MultiSub"
			
			local view = sme.GetView (sme.activeView)
			if view != undefined do (
				local numNodes = view.GetNumNodes()
				local posX = 0
				local posY = 0
				if numNodes > 0 do (
					for nIdx = 1 to numNodes do (
						local nodeObj = view.GetNode nIdx
						if nodeObj != undefined do (
							local p = nodeObj.position
							if p != undefined and p.x > posX do posX = p.x
						)
					)
					posX += 450
				)
				
				local nodePos = [posX, posY]
				view.CreateNode multiMat &nodePos
				
				-- Ocultar slots não usados nos nós do Slate (Hide Unused Nodeslots)
				if hideUnusedSlots do (
					for m in multiMat.materialList where (m != undefined) do (
						local subNode = view.GetNodeByRef m
						if subNode != undefined do (
							try (subNode.hideUnusedNodeSlots = true) catch ()
						)
						if (classof m == CoronaLegacyMtl and m.texmapDiffuse != undefined) do (
							local bmpNode = view.GetNodeByRef m.texmapDiffuse
							if bmpNode != undefined do (
								try (bmpNode.hideUnusedNodeSlots = true) catch ()
							)
						)
					)
					local rootNode = view.GetNodeByRef multiMat
					if rootNode != undefined do (
						try (rootNode.hideUnusedNodeSlots = true) catch ()
					)
				)
				
				try (view.ZoomExtents()) catch()
			)
		) catch (
			format "-- [Aviso] SME view layout: %\n" (getCurrentException())
		)
		
		-- 4. Aplica nos objetos selecionados
		local selObjs = selection as array
		local appliedCount = 0
		
		if applyToSel and selObjs.count > 0 do (
			for obj in selObjs where (isValidNode obj) do (
				obj.material = multiMat
				appliedCount += 1
				
				if applyMbe do (
					local existingMbe = undefined
					for m in obj.modifiers where (classof m == MaterialByElement) do (
						existingMbe = m
						exit
					)
					
					if existingMbe != undefined then (
						existingMbe.method = 0 -- Random Distribution
						existingMbe.Material_ID_Count = filesList.count
					) else (
						local newMbe = MaterialByElement()
						newMbe.method = 0 -- Random Distribution
						newMbe.Material_ID_Count = filesList.count
						addModifier obj newMbe
					)
				)
			)
		)
		
		-- 5. Feedback
		local msg = "✅ Multi/Sub Criado com Sucesso!\n\n" + \
			"• Material: " + multiMat.name + "\n" + \
			"• Quantidade de IDs: " + (filesList.count as string) + " texturas\n" + \
			"• Objetos configurados: " + (if appliedCount > 0 then (appliedCount as string + " selecionado(s)") else "Nenhum (selecione o objeto e reaplique)") + "\n" + \
			(if applyMbe and appliedCount > 0 then ("• MaterialByElement: " + (filesList.count as string) + " IDs (Random Distribution)") else "")
		
		format ">> %\n" msg
		displayTempPrompt ("MultiSub Criado: " + (filesList.count as string) + " IDs | " + (appliedCount as string) + " objeto(s)") 4000
		
		return true
	)

	CoronaMultiSub_Run = createMultiSubFromFiles

	-- UI Interativa (Rollout)
	rollout CoronaMultiSub_Rollout "Corona Multi-Sub + MaterialByElement (v1.2)" width:460 height:635
	(
		local rawSelectedFiles = #()
		local effectiveFiles = #()

		group "1. Seleção de Texturas"
		(
			button btnSelectFiles "🖼️ Selecionar Texturas (Multi-Seleção Ctrl / Shift)..." width:430 height:34 \
				style_color:(color 45 95 70) tooltip:"Abre o navegador de arquivos para selecionar várias texturas de uma vez"
			
			button btnSelectFolder "📁 Da Pasta..." width:130 across:3 tooltip:"Carrega todas as imagens de uma pasta"
			button btnPasteClip "📋 Colar do Clipboard" width:190 tooltip:"Cola arquivos ou pasta copiados no Windows Explorer"
			button btnClearFiles "❌ Limpar" width:90 tooltip:"Limpa a lista de arquivos selecionados"
		)
		
		group "2. Filtros de Sufixos (Opcional)"
		(
			checkbox chkExclude "⛔ Ignorar / Excluir arquivos com estes sufixos" checked:true
			checkbox chkIncludeOnly "🎯 Filtrar APENAS arquivos com estes sufixos" checked:false
			
			edittext edtSuffixes "Sufixos (separados por vírgula):" text:"_rb, bump, displace, normal, rough, gloss, refl" labelOnTop:true width:430
			
			label lblAdd "Adicionar sufixo rápido:" align:#left
			button btnAddRB "+ _rb" width:56 across:7 align:#left tooltip:"Adiciona _rb à lista"
			button btnAddBump "+ bump" width:56 align:#left tooltip:"Adiciona bump à lista"
			button btnAddDisp "+ disp" width:56 align:#left tooltip:"Adiciona displace à lista"
			button btnAddNorm "+ norm" width:56 align:#left tooltip:"Adiciona normal à lista"
			button btnAddRough "+ rough" width:58 align:#left tooltip:"Adiciona rough à lista"
			button btnAddGloss "+ gloss" width:56 align:#left tooltip:"Adiciona gloss à lista"
			button btnAddRefl "+ refl" width:56 align:#left tooltip:"Adiciona refl à lista"
			
			button btnPresetSecondary "Excluir Secundários (_rb, bump, disp, norm, rough, gloss, refl)" width:255 align:#left across:3
			button btnPresetDiffuseOnly "Apenas Diffuse" width:95 align:#left
			button btnClearSuffix "Limpar" width:65 align:#right
		)
		
		group "3. Lista de Texturas (Ordem dos IDs no Multi/Sub)"
		(
			label lblStatus "Nenhuma textura selecionada no momento." style_color:(color 80 200 120)
			listbox lbxFiles "" height:8 items:#()
		)
		
		group "4. Destino na Cena e Opções do Slate"
		(
			checkbox chkApplySel "Aplicar material no(s) objeto(s) selecionado(s) na viewport" checked:true
			checkbox chkApplyMbe "Aplicar modificador MaterialByElement (Random Distribution)" checked:true
			checkbox chkHideSlots "Ocultar slots não usados nos materiais do Slate (Hide Unused Nodeslots)" checked:true
		)
		
		button btnCreate "🎲 Criar Multi/Sub e Aplicar" width:430 height:42 \
			style_color:(color 43 91 69) tooltip:"Cria o Multi/Sub no Slate Material Editor e aplica na seleção"
		
		fn getActiveFilterMode =
		(
			if chkExclude.checked then #exclude
			else if chkIncludeOnly.checked then #includeOnly
			else #none
		)
		
		fn updatePreview =
		(
			local mode = getActiveFilterMode()
			effectiveFiles = filterFilesList rawSelectedFiles filterMode:mode suffixText:edtSuffixes.text
			
			if rawSelectedFiles.count == 0 then (
				lblStatus.text = "Clique em 'Selecionar Texturas' para carregar as imagens."
				lbxFiles.items = #()
			) else (
				local ignoredCount = rawSelectedFiles.count - effectiveFiles.count
				if ignoredCount < 0 do ignoredCount = 0
				lblStatus.text = ("Selecionados: " + (rawSelectedFiles.count as string) + " | A carregar: " + (effectiveFiles.count as string) + " IDs | Filtrados: " + (ignoredCount as string))
				
				local previewItems = #()
				for i = 1 to effectiveFiles.count do (
					append previewItems ("ID " + (i as string) + ": " + (filenameFromPath effectiveFiles[i]))
				)
				lbxFiles.items = previewItems
			)
		)
		
		on CoronaMultiSub_Rollout open do
		(
			rawSelectedFiles = #()
			effectiveFiles = #()
			updatePreview()
		)
		
		-- Ação 1: Selecionar Vários Arquivos de Imagem (.NET OpenFileDialog com Multiselect)
		on btnSelectFiles pressed do
		(
			try (
				local dlg = dotNetObject "System.Windows.Forms.OpenFileDialog"
				dlg.Title = "Selecione as Texturas para o Multi/Sub (Segure Ctrl ou Shift para selecionar várias)"
				dlg.Filter = "Arquivos de Imagem (*.jpg;*.jpeg;*.png;*.tif;*.tiff;*.tga;*.bmp;*.webp;*.exr)|*.jpg;*.jpeg;*.png;*.tif;*.tiff;*.tga;*.bmp;*.webp;*.exr|Todos os Arquivos (*.*)|*.*"
				dlg.Multiselect = true
				dlg.RestoreDirectory = true
				
				if lastSelectedDir != undefined and doesFileExist lastSelectedDir do (
					dlg.InitialDirectory = lastSelectedDir
				)
				
				local res = dlg.ShowDialog()
				if res == (dotNetClass "System.Windows.Forms.DialogResult").OK do (
					rawSelectedFiles = #()
					for f in dlg.FileNames do append rawSelectedFiles f
					if rawSelectedFiles.count > 0 do (
						lastSelectedDir = getFilenamePath rawSelectedFiles[1]
					)
					updatePreview()
				)
			) catch (
				messageBox ("Erro ao abrir o seletor de arquivos:\n" + (getCurrentException())) title:"Erro"
			)
		)
		
		-- Ação 2: Carregar todas as imagens de uma pasta
		on btnSelectFolder pressed do
		(
			local init = if lastSelectedDir != undefined and doesFileExist lastSelectedDir then lastSelectedDir else (getDir #image)
			local picked = getSavePath caption:"Selecione a pasta de texturas:" initialDir:init
			if picked != undefined do (
				lastSelectedDir = picked
				rawSelectedFiles = getFiles (picked + "\\*.*")
				updatePreview()
			)
		)
		
		-- Ação 3: Colar da Área de Transferência (Arquivos ou Caminho de Pasta)
		on btnPasteClip pressed do
		(
			local clipItems = getClipboardFilesAndFolders()
			if clipItems.count > 0 then (
				rawSelectedFiles = clipItems
				lastSelectedDir = getFilenamePath rawSelectedFiles[1]
				updatePreview()
			) else (
				messageBox "Nenhum arquivo de imagem ou pasta válido encontrado na área de transferência." title:"Aviso"
			)
		)
		
		-- Ação 4: Limpar Lista
		on btnClearFiles pressed do
		(
			rawSelectedFiles = #()
			effectiveFiles = #()
			updatePreview()
		)
		
		-- Regra: ao marcar uma das opções, desmarcar a outra automaticamente!
		on chkExclude changed state do
		(
			if state do chkIncludeOnly.checked = false
			updatePreview()
		)
		
		on chkIncludeOnly changed state do
		(
			if state do chkExclude.checked = false
			updatePreview()
		)
		
		on edtSuffixes changed txt do updatePreview()
		
		-- Botões rápidos de adição de sufixo
		on btnAddRB pressed do
		(
			edtSuffixes.text = addSuffixToken edtSuffixes.text "_rb"
			updatePreview()
		)
		
		on btnAddBump pressed do
		(
			edtSuffixes.text = addSuffixToken edtSuffixes.text "bump"
			updatePreview()
		)
		
		on btnAddDisp pressed do
		(
			edtSuffixes.text = addSuffixToken edtSuffixes.text "displace"
			updatePreview()
		)
		
		on btnAddNorm pressed do
		(
			edtSuffixes.text = addSuffixToken edtSuffixes.text "normal"
			updatePreview()
		)
		
		on btnAddRough pressed do
		(
			edtSuffixes.text = addSuffixToken edtSuffixes.text "rough"
			updatePreview()
		)
		
		on btnAddGloss pressed do
		(
			edtSuffixes.text = addSuffixToken edtSuffixes.text "gloss"
			updatePreview()
		)
		
		on btnAddRefl pressed do
		(
			edtSuffixes.text = addSuffixToken edtSuffixes.text "refl"
			updatePreview()
		)
		
		on btnClearSuffix pressed do
		(
			edtSuffixes.text = ""
			updatePreview()
		)
		
		-- Presets prontos
		on btnPresetSecondary pressed do
		(
			edtSuffixes.text = "_rb, bump, displace, normal, rough, gloss, refl"
			chkExclude.checked = true
			chkIncludeOnly.checked = false
			updatePreview()
		)
		
		on btnPresetDiffuseOnly pressed do
		(
			edtSuffixes.text = "diff, diffuse, _d, col, albedo"
			chkIncludeOnly.checked = true
			chkExclude.checked = false
			updatePreview()
		)
		
		-- Ação principal de criação
		on btnCreate pressed do
		(
			if effectiveFiles.count == 0 then (
				messageBox "Por favor, selecione as texturas antes de criar o Multi/Sub." title:"Nenhuma Textura"
			) else (
				local ok = createMultiSubFromFiles effectiveFiles \
					applyToSel:chkApplySel.checked \
					applyMbe:chkApplyMbe.checked \
					hideUnusedSlots:chkHideSlots.checked
				if ok do destroyDialog CoronaMultiSub_Rollout
			)
		)
	)

	fn openUI =
	(
		try (destroyDialog CoronaMultiSub_Rollout) catch()
		createDialog CoronaMultiSub_Rollout modal:false
	)
	
	CoronaMultiSub_OpenUI = openUI
)
