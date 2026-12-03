/*
================================================================================
Script:       Mirror_Flow.ms
Version:      1.37.2
Engine:       Mirror Flow 1.13.4
Last Updated: 2026-11-27
Description:  Motor de reflexos planares para Nitrous integrado ao Flow AI Tools.
================================================================================
*/
global Flow_AI_Hub_Mirror_SourceVersion = "1.13.4"
global Flow_AI_Hub_Mirror_PanelVersion = "1.37.2"

global MirrorFlow_Rollout
global MirrorFlow_OriginalMaterials
global MirrorFlow_RegisteredMirrors
global MirrorFlow_Cache
global MirrorFlow_AutoSyncEnabled
global MirrorFlow_LastSyncedCam
global MirrorFlow_SyncActiveCamera
global MirrorFlow_Busy
global MirrorFlow_Syncing
global MirrorFlow_ResetSceneState
if MirrorFlow_OriginalMaterials == undefined do MirrorFlow_OriginalMaterials = Dictionary #integer
if MirrorFlow_RegisteredMirrors == undefined do MirrorFlow_RegisteredMirrors = #()
if MirrorFlow_Cache == undefined do MirrorFlow_Cache = Dictionary #string
MirrorFlow_AutoSyncEnabled = false
MirrorFlow_LastSyncedCam = undefined
MirrorFlow_Busy = false
MirrorFlow_Syncing = false

fn MirrorFlow_SafeName rawName fallbackName =
(
	local out = ""
	for i = 1 to rawName.count do (
		local ch = rawName[i]
		if (findString "\\/:*?\"<>| @" ch) != undefined then out += "_" else out += ch
	)
	if out == "" do out = fallbackName
	out
)

fn MirrorFlow_PairKey mirror camera =
(
	(mirror.handle as string) + "|" + (if isValidNode camera then (camera.handle as string) else "persp")
)

fn MirrorFlow_GetModifier node modifierName =
(
	for modifier in node.modifiers where modifier.name == modifierName do return modifier
	undefined
)

fn MirrorFlow_GetPreview material =
(
	if isKindOf material Standardmaterial and material.name == "MirrorFlow_Preview_Mtl" do return material
	if isKindOf material Multimaterial do (
		for sub in material.materialList where isKindOf sub Standardmaterial and sub.name == "MirrorFlow_Preview_Mtl" do return sub
	)
	undefined
)

fn MirrorFlow_ResetSceneState =
(
	MirrorFlow_LastSyncedCam = undefined
	MirrorFlow_RegisteredMirrors = #()
	MirrorFlow_Cache = Dictionary #string
	MirrorFlow_OriginalMaterials = Dictionary #integer
)

fn MirrorFlow_SyncActiveCamera force:false =
(
	if MirrorFlow_Busy or MirrorFlow_Syncing do return false
	local activeCam = viewport.getCamera()
	if not isValidNode activeCam do (
		MirrorFlow_LastSyncedCam = undefined
		return false
	)
	if (matchPattern activeCam.name pattern:"MirrorFlow_VirtualCam*") or ((not force) and MirrorFlow_LastSyncedCam == activeCam) do return false
	MirrorFlow_Syncing = true
	local changed = false
	local hadError = false
	try (
		for h in MirrorFlow_RegisteredMirrors do (
			local obj = maxOps.getNodeByHandle h
			if not isValidNode obj do continue
			local scm = MirrorFlow_GetModifier obj "MirrorFlow_CameraMap"
			local preview = MirrorFlow_GetPreview obj.material
			if scm == undefined or preview == undefined do continue
			local projectionMod = MirrorFlow_GetModifier obj "MirrorFlow_ProjectionTessellate"

			try (
				local entry = MirrorFlow_Cache[MirrorFlow_PairKey obj activeCam]
				local vc = undefined
				local bt = undefined
				local faces = undefined
				if entry != undefined and entry[1] == obj and entry[2] == activeCam then (
					if isValidNode entry[3] and doesFileExist entry[4].filename do (
						vc = entry[3]
						bt = entry[4]
						faces = entry[5]
						obj.material = entry[6]
						preview = MirrorFlow_GetPreview obj.material
						local selectionMod = MirrorFlow_GetModifier obj "MirrorFlow_MeshSelect"
						local materialMod = MirrorFlow_GetModifier obj "MirrorFlow_MaterialID"
						if selectionMod != undefined do selectionMod.enabled = entry[7]
						if materialMod != undefined do materialMod.enabled = entry[7]
						if projectionMod != undefined do (
							local passes = if entry.count >= 8 then entry[8] else 0
							if passes > 0 do projectionMod.iterations = passes - 1
							projectionMod.enabled = passes > 0
						)
					)
				) else if (getUserProp obj "MirrorFlow_MapChannel") == undefined do (
					-- Cache de sessões que já estavam usando v1.8.0.
					local safe = MirrorFlow_SafeName activeCam.name "ActiveCam"
					local old = MirrorFlow_Cache[(h as string) + "|" + safe]
					if old != undefined do (
						local sameName = for c in cameras where (superClassOf c == camera and not (matchPattern c.name pattern:"MirrorFlow_VirtualCam*") and (MirrorFlow_SafeName c.name "ActiveCam") == safe) collect c
						if sameName.count == 1 and doesFileExist old[2] do (
							vc = getNodeByName old[1] exact:true
							if isValidNode vc do (
								bt = Bitmaptexture fileName:old[2]
								bt.coords.U_Offset = -old[4]
								bt.coords.V_Offset = old[3]
							)
						)
					)
				)
				if isValidNode vc and bt != undefined then (
					local faceMod = MirrorFlow_GetModifier obj "MirrorFlow_MeshSelect"
					if faceMod != undefined and faceMod.enabled and faces != undefined do setFaceSelection obj faceMod faces
					scm.camera = vc
					preview.diffuseMap = bt
					preview.diffuseMapEnable = true
					showTextureMap preview bt true
					changed = true
				) else (
					if projectionMod != undefined and projectionMod.enabled do (
						projectionMod.enabled = false
						changed = true
					)
					if preview.diffuseMapEnable do (
						if preview.diffuseMap != undefined do showTextureMap preview preview.diffuseMap false
						preview.diffuseMapEnable = false
						changed = true
					)
				)
			) catch (
				hadError = true
				format "Mirror Flow Auto-Sync [% / %] %\n" obj.name activeCam.name (getCurrentException())
			)
		)
		if changed do redrawViews()
	) catch (
		hadError = true
		format "Mirror Flow Auto-Sync %\n" (getCurrentException())
	)
	MirrorFlow_LastSyncedCam = if hadError then undefined else activeCam
	MirrorFlow_Syncing = false
	changed
)

(
	try (destroyDialog MirrorFlow_Rollout) catch ()
	callbacks.removeScripts id:#MirrorFlowSceneState
	callbacks.addScript #filePostOpen "MirrorFlow_ResetSceneState()" id:#MirrorFlowSceneState
	callbacks.addScript #systemPostReset "MirrorFlow_ResetSceneState()" id:#MirrorFlowSceneState

	-- Função universal de cálculo do vetor refletido
	fn reflectVector v n =
	(
		v - 2.0 * (dot v n) * n
	)

	-- Avalia triângulos em coordenadas mundiais, incluindo Shell e outros modificadores.
	fn getMirrorPlane meshValue eye epsilon requestedFaces:#{} =
	(
		local faces = #()
		local best = undefined
		local bestScore = -1.0
		local manual = requestedFaces.numberSet > 0
		for i = 1 to meshValue.numfaces where (not manual or requestedFaces[i]) do (
			local indices = getFace meshValue i
			local a = getVert meshValue (indices.x as integer)
			local b = getVert meshValue (indices.y as integer)
			local c = getVert meshValue (indices.z as integer)
			local areaNormal = cross (b - a) (c - a)
			local area = length areaNormal
			if area > 0.0 do (
				local center = (a + b + c) / 3.0
				local normal = areaNormal / area
				local facing = dot normal (normalize (eye - center))
				local info = #(i, a, b, c, normal, center, area, facing)
				append faces info
				-- A abertura do espelho tende a ocupar muito mais área que bordas do Shell.
				local score = area * (if manual then (abs facing) else (amax 0.0 facing))
				if score > bestScore and (manual or facing > 0.00001) do (
					best = info
					bestScore = score
				)
			)
		)
		-- Uma superfície aberta pode ter sido modelada com o winding invertido.
		if best == undefined and faces.count > 0 do (
			for face in faces do (
				local score = face[7] * abs face[8]
				if score > bestScore do (
					bestScore = score
					best = face
				)
			)
		)
		if best == undefined do return undefined
		local normal = best[5]
		local origin = best[6]
		local selected = #{}
		local minPoint = origin
		local maxPoint = origin
		for face in faces do (
			local aligned = (dot face[5] normal) > 0.9999
			local coplanar = (abs (dot (face[2] - origin) normal)) <= epsilon and (abs (dot (face[3] - origin) normal)) <= epsilon and (abs (dot (face[4] - origin) normal)) <= epsilon
			if aligned and coplanar then (
				append selected face[1]
				for p in #(face[2], face[3], face[4]) do (
					minPoint = [amin minPoint.x p.x, amin minPoint.y p.y, amin minPoint.z p.z]
					maxPoint = [amax maxPoint.x p.x, amax maxPoint.y p.y, amax maxPoint.z p.z]
				)
			) else if manual do return undefined
		)
		if (dot normal (eye - origin)) < 0.0 do normal = -normal
		#(origin, normal, selected, minPoint, maxPoint)
	)

	fn getSmartFrontFaces obj =
	(
		local ep = obj.baseObject
		local isPoly = isKindOf ep Editable_Poly
		local eye = (inverse (viewport.getTM())).row4
		local sourceFaces = if isPoly then (polyop.getNumFaces ep) else ep.numfaces
		local meshValue = snapshotAsMesh obj
		local epsilon = amax 0.0001 ((distance obj.min obj.max) * 0.00001)
		local planeData = getMirrorPlane meshValue eye epsilon
		delete meshValue
		if planeData == undefined do return #{}
		if not isPoly do return planeData[3]

		-- A seleção no painel de comando usa os IDs dos polígonos da base.
		local selected = #{}
		local tm = obj.objectTransform
		for i = 1 to sourceFaces do (
			local ids = polyop.getFaceVerts ep i
			if ids.count < 3 do continue
			local coplanar = true
			for v in ids while coplanar do (
				local p = (polyop.getVert ep v) * tm
				coplanar = (abs (dot (p - planeData[1]) planeData[2])) < 0.001
			)
			if coplanar do append selected i
		)
		selected
	)

	fn getCaptureRect width height aspect =
	(
		local w = width
		local h = height
		if (width as float) / height > aspect then w = amax 1 (floor (height * aspect)) else h = amax 1 (floor (width / aspect))
		w = w as integer
		h = h as integer
		box2 (floor ((width - w) / 2.0)) (floor ((height - h) / 2.0)) w h
	)

	fn getRaySlope pixel tm =
	(
		local direction = (mapScreenToWorldRay pixel applyUIScaling:false).dir
		local depth = dot direction (-tm.row3)
		if depth <= 0.0 do throw "Raio inválido na projeção da viewport."
		[(dot direction tm.row1) / depth, (dot direction tm.row2) / depth]
	)

	fn getOpticalTM =
	(
		local view = inverse (viewport.getTM())
		local right = normalize view.row1
		local back = normalize (cross right view.row2)
		-- O inverso da viewport pode conter cisalhamento de shift na linha 3.
		matrix3 right (normalize (cross back right)) back view.row4
	)

	fn getMirrorPortal minPoint maxPoint tm =
	(
		-- Os limites do nó em outro referencial podem divergir da malha com um WSM.
		local toCamera = inverse tm
		local lo = [1e20,1e20]
		local hi = [-1e20,-1e20]
		for x in #(minPoint.x,maxPoint.x) do for y in #(minPoint.y,maxPoint.y) do for z in #(minPoint.z,maxPoint.z) do (
			local p = [x,y,z] * toCamera
			local depth = -p.z
			if depth <= 0.001 do return #()
			local sx = p.x / depth
			local sy = p.y / depth
			lo = [amin lo.x sx, amin lo.y sy]
			hi = [amax hi.x sx, amax hi.y sy]
		)
		local forward = -tm.row3
		for n in #(tm.row1 - lo.x * forward, hi.x * forward - tm.row1, tm.row2 - lo.y * forward, hi.y * forward - tm.row2) collect (
			#(n, [abs n.x, abs n.y, abs n.z])
		)
	)

	fn getSignedBounds node center extents origin normal planeTM =
	(
		local d = dot (center - origin) normal
		local r = dot extents [abs normal.x, abs normal.y, abs normal.z]
		if (d - r) < 0.0 and (d + r) > 0.0 then (
			-- Reavalia o nó no referencial do espelho; para uma wall rotacionada
			-- isso evita usar os cantos vazios do AABB em coordenadas mundiais.
			local oriented = nodeGetBoundingBox node planeTM
			[oriented[1].z, oriented[2].z]
		) else [d - r, d + r]
	)

	struct MirrorFlow_SurfacePlan (plane, channel, previewID, sourceIDs, partial, original, projectionPasses = 0)
	struct MirrorFlow_Projection (node, surface, cameraNode, texture, filename)
	struct MirrorFlow_PreviewState (
		node, oldMaterial, faceMod, materialMod, mapper, faces, faceEnabled,
		materialEnabled, materialID, cameraNode, channel, added,
		projectionMod, projectionEnabled, projectionIterations
	)

	-- API usada pelo painel Qt e pelo futuro painel do Flow AI Tools.
	rollout MirrorFlow_Rollout "Mirror Flow"
	(
		local lastStatus = "Pronto."
		local statusError = false
		local stAutoSlice = true
		local stIgnoreHeavy = true
		local stFilterLayers = true
		local stSelfIllum = true
		local stPreserveSub = false
		local stMirrorBounces = true
		local stShowCaptureCamera = false
		local stPreviewFilters = undefined
		local stKeepReviewSlices = false
		local lastCutNodes = #()
		local allowedSliceLayers = #()
		local maxSliceFaces = 150000

		-- Verifica se um nó pertence a um dos layers permitidos (ou sub-layers filhos)
		fn isNodeInAllowedLayers node layerList =
		(
			if layerList.count == 0 do return false
			local lyr = node.layer
			while lyr != undefined do (
				local lyrName = toLower lyr.name
				for allowed in layerList do (
					if lyrName == (toLower allowed) do return true
				)
				try (lyr = lyr.getParent()) catch (lyr = undefined)
			)
			false
		)

		-- Verifica se um objeto é Proxy, Forest, RailClone ou malha muito pesada
		fn isHeavyOrProxyNode node =
		(
			local clsStr = ((classOf node.baseObject) as string) + " " + ((classOf node) as string)
			local nameStr = toLower node.name
			if (matchPattern clsStr pattern:"*proxy*") or (matchPattern clsStr pattern:"*forest*") or (matchPattern clsStr pattern:"*rail*") or (matchPattern clsStr pattern:"*scatter*") or (matchPattern clsStr pattern:"*chaos*") do return true
			if (matchPattern nameStr pattern:"*proxy*") or (matchPattern nameStr pattern:"*forest*") or (matchPattern nameStr pattern:"*railclone*") or (matchPattern nameStr pattern:"*scatter*") do return true
			local polyCnt = try ((getPolygonCount node)[1]) catch undefined
			polyCnt == undefined or polyCnt > maxSliceFaces
		)

		-- Auto-detecta layers padrão Building e Ambient na cena
		fn initDefaultSliceLayers =
		(
			allowedSliceLayers = #()
			for i = 0 to (LayerManager.count - 1) do (
				local lyr = LayerManager.getLayer i
				if lyr != undefined do (
					local lName = toLower lyr.name
					local isParentMatch = (matchPattern lName pattern:"*building*") or (matchPattern lName pattern:"*ambient*")
					-- Prioriza layers raiz ou os que contêm Building/Ambient diretamente (evita duplicar sublayers se o pai já estiver)
					if isParentMatch do (
						local parentLyr = try (lyr.getParent()) catch undefined
						local parentAlreadyMatched = false
						if parentLyr != undefined do (
							local pName = toLower parentLyr.name
							if (matchPattern pName pattern:"*building*") or (matchPattern pName pattern:"*ambient*") do parentAlreadyMatched = true
						)
						if not parentAlreadyMatched do appendIfUnique allowedSliceLayers lyr.name
					)
				)
			)
		)

		-- Atualiza texto do toggle de filtro de layers
		fn refreshMirrorList =
		(
			MirrorFlow_RegisteredMirrors = for h in MirrorFlow_RegisteredMirrors where isValidNode (maxOps.getNodeByHandle h) collect h
		)

		fn getSceneCameras =
		(
			for c in cameras where (superClassOf c == camera and not (matchPattern c.name pattern:"MirrorFlow_VirtualCam*")) collect c
		)

		fn isMirrorCandidate node =
		(
			if not isValidNode node do return false
			local baseClass = superClassOf node.baseObject
			(baseClass == GeometryClass or baseClass == Shape) and (canConvertTo node Editable_mesh)
		)

		fn addMirrorNodes nodes =
		(
			local added = 0
			for n in nodes where (isMirrorCandidate n) do (
				if (findItem MirrorFlow_RegisteredMirrors n.handle) == 0 do (
					append MirrorFlow_RegisteredMirrors n.handle
					added += 1
				)
			)
			refreshMirrorList()
			added
		)

		fn hasMirrorName name =
		(
			(matchPattern name pattern:"*espelho*") or (matchPattern name pattern:"*mirror*")
		)

		fn autoDetectSceneMirrors =
		(
			local found = #()
			for o in objects where not o.isHidden do (
				if matchPattern o.name pattern:"re_overlay_*" do continue
				local m = o.material
				local byMaterial = m != undefined and (hasMirrorName m.name)
				if not byMaterial and isKindOf m Multimaterial do (
					for sub in m.materialList where sub != undefined do (
						if hasMirrorName sub.name do (byMaterial = true; exit)
					)
				)
				if ((hasMirrorName o.name) or byMaterial) and (isMirrorCandidate o) do append found o
			)
			addMirrorNodes found
		)

		fn setupAutoSyncCallback enableSync =
		(
			callbacks.removeScripts id:#MirrorFlowViewportSync
			MirrorFlow_AutoSyncEnabled = enableSync
			if enableSync do (
				callbacks.addScript #viewportChange "if MirrorFlow_AutoSyncEnabled do MirrorFlow_SyncActiveCamera()" id:#MirrorFlowViewportSync
				MirrorFlow_SyncActiveCamera force:true
			)
		)

		fn restoreViewport camera viewType viewTM fov focalDistance =
		(
			if isValidNode camera then viewport.setCamera camera else (
				viewport.setType viewType
				if viewType == #view_persp do (
					viewport.setTM viewTM
					viewport.setFOV fov
					if focalDistance != undefined do viewport.setFocalDistance focalDistance
				)
			)
		)

		fn sliceGeometry obj planeData virtTM hiddenNodes slices =
		(
			local origin = planeData[1]
			local normal = planeData[2]
			local tangent = if (abs normal.z) < 0.99 then [0,0,1] else [0,1,0]
			local right = normalize (cross tangent normal)
			local up = cross normal right
			local planeTM = matrix3 right up normal origin
			local epsilon = 0.001
			local portal = getMirrorPortal planeData[4] planeData[5] virtTM
			for node in geometry where node != obj and not node.isHidden do (
				local worldBounds = try (nodeGetBoundingBox node (matrix3 1)) catch undefined
				if worldBounds == undefined do continue
				local extents = (worldBounds[2] - worldBounds[1]) * 0.5
				local center = worldBounds[1] + extents
				local outside = false
				for side in portal while not outside do (
					outside = ((dot side[1] (center - virtTM.row4)) + (dot side[2] extents)) < -epsilon
				)
				if outside do continue
				local bounds = try (getSignedBounds node center extents origin normal planeTM) catch undefined
				if bounds == undefined do continue
				if bounds.y < -epsilon then (
					append hiddenNodes node
					node.isHidden = true
				) else if bounds.x < -epsilon and bounds.y > epsilon do (
					if stFilterLayers and not (isNodeInAllowedLayers node allowedSliceLayers) do continue
					if stIgnoreHeavy and (isHeavyOrProxyNode node) do continue
					if not ((isKindOf node Editable_Poly) or (isKindOf node PolyMeshObject) or (isKindOf node Editable_mesh)) do continue
					local tm = try (inverse node.objectTransform) catch undefined
					if tm == undefined do continue
					local cutOrigin = origin * tm
					local cutRight = normalize (((origin + right) * tm) - cutOrigin)
					local cutUp = normalize (((origin + up) * tm) - cutOrigin)
					local cutNormal = normalize (cross cutRight cutUp)
					if (dot cutNormal (((origin - normal) * tm) - cutOrigin)) < 0.0 do cutNormal = -cutNormal
					cutUp = normalize (cross cutNormal cutRight)
					local sm = SliceModifier name:"MirrorFlow_SectionSlice" slice_type:2
					append slices #(node, sm)
					addModifier node sm
					sm.slice_plane.transform = matrix3 cutRight cutUp cutNormal cutOrigin
				)
			)
		)

		fn applySection obj planeData virtTM hiddenNodes slices =
		(
			local suspendedMappers = #()
			local failure = undefined
			try (
				-- SpaceCameraMap can report projected bounds instead of the geometry bounds.
				for mapper in (getClassInstances SpaceCameraMap) where mapper.name == "MirrorFlow_CameraMap" and mapper.enabled do (
					append suspendedMappers mapper
					mapper.enabled = false
				)
				sliceGeometry obj planeData virtTM hiddenNodes slices
			) catch (failure = getCurrentException())
			for mapper in suspendedMappers do (
				try (mapper.enabled = true) catch (if failure == undefined do failure = getCurrentException())
			)
			if failure != undefined do throw failure
		)

		fn getOriginalMaterial obj =
		(
			local saved = MirrorFlow_OriginalMaterials[obj.handle]
			if isKindOf saved Array and saved[1] == obj do return saved[2]
			if isKindOf saved Material do return saved
			if MirrorFlow_GetPreview obj.material != undefined do (
				local originalName = getUserProp obj "MirrorFlow_OrigMtlName"
				if originalName != undefined and originalName != "" do return sceneMaterials[originalName]
				if (getUserProp obj "MirrorFlow_HasBackup") == true do return undefined
			)
			obj.material
		)

		fn createPreviewMaterial obj original preview sourceIDs previewID =
		(
			local mm
			local previewSlot
			if isKindOf original Multimaterial then (
				previewSlot = original.materialList.count + 1
				mm = Multimaterial numsubs:previewSlot
				for i = 1 to (previewSlot - 1) do (
					mm.materialList[i] = original.materialList[i]
					mm.materialIDList[i] = original.materialIDList[i]
					mm.names[i] = original.names[i]
					mm.mapEnabled[i] = original.mapEnabled[i]
				)
			) else (
				local base = if original == undefined then (Standardmaterial diffuse:obj.wirecolor) else original
				previewSlot = sourceIDs.numberSet + 1
				mm = Multimaterial numsubs:previewSlot
				local i = 0
				for id in sourceIDs do (
					i += 1
					mm.materialList[i] = base
					mm.materialIDList[i] = id
				)
			)
			mm.materialList[previewSlot] = preview
			mm.materialIDList[previewSlot] = previewID
			mm.names[previewSlot] = "MirrorFlow_Preview"
			mm
		)

		fn restorePreviewState state =
		(
			local obj = state.node
			obj.material = state.oldMaterial
			for i = state.added.count to 1 by -1 do deleteModifier obj state.added[i]
			if state.faceMod != undefined do (
				state.faceMod.enabled = state.faceEnabled
				setFaceSelection obj state.faceMod state.faces
			)
			if state.materialMod != undefined do (
				state.materialMod.enabled = state.materialEnabled
				state.materialMod.materialID = state.materialID
			)
			if state.projectionMod != undefined do (
				state.projectionMod.iterations = state.projectionIterations
				state.projectionMod.enabled = state.projectionEnabled
			)
			if state.mapper != undefined do (
				state.mapper.camera = state.cameraNode
				state.mapper.channel = state.channel
			)
		)

		fn bakeMirrorMapping obj mapper =
		(
			local channel = mapper.channel
			local previous = for m in obj.modifiers collect m
			local baked
			try (
				ChannelInfo.CopyChannel obj 3 channel
				ChannelInfo.PasteChannel obj 3 channel
				for m in obj.modifiers where (isKindOf m UVW_Mapping_Paste) and (findItem previous m) == 0 do (
					baked = m
					exit
				)
				if baked == undefined do throw "Não foi possível gravar o canal UV do espelho."
				-- O canal copiado corresponde à malha avaliada no topo da pilha.
				if obj.modifiers[1] != baked do (
					deleteModifier obj baked
					addModifier obj baked before:1
				)
				baked.name = "MirrorFlow_UVWMap"
				local tessellation = MirrorFlow_GetModifier obj "MirrorFlow_ProjectionTessellate"
				baked.enabledInRenders = (tessellation == undefined or not tessellation.enabled or tessellation.enabledInRenders)
				deleteModifier obj mapper
			) catch (
				if baked != undefined and (findItem (for m in obj.modifiers collect m) baked) > 0 do deleteModifier obj baked
				throw()
			)
			baked
		)

		fn setPreviewFilters filters =
		(
			stPreviewFilters = filters
		)

		fn setShowCaptureCamera enabled =
		(
			if MirrorFlow_Busy do return false
			stShowCaptureCamera = enabled
			if enabled do return true
			local removed = 0
			local failure = undefined
			local cameraMaps = for m in (getClassInstances SpaceCameraMap) where m.name == "MirrorFlow_CameraMap" collect m
			local ownedCameras = for c in cameras where
				(matchPattern c.name pattern:"MirrorFlow_VirtualCam*") and
				((getUserProp c "MirrorFlow_MirrorHandle") != undefined or
				 (for m in cameraMaps where m.camera == c collect m).count > 0) collect c
			undo "Viewport Mirror: Remove Review Cameras" on (
				for c in ownedCameras do (
					try (
						for mapper in cameraMaps where isValidObj mapper and mapper.camera == c do (
							local users = refs.dependentNodes mapper
							if users.count > 1 do throw ("Mapeamento compartilhado em " + c.name)
							if users.count == 1 do bakeMirrorMapping users[1] mapper
						)
						delete c
						removed += 1
					) catch (if failure == undefined do failure = getCurrentException())
				)
			)
			statusError = failure != undefined
			if statusError then lastStatus = failure
			else if removed > 0 do lastStatus = (removed as string) + " câmera(s) de conferência removida(s)."
			not statusError
		)

		fn assignMirrorPreview obj surface vc bt temporaryStates:undefined bakeProjection:false =
		(
			local faces = surface.plane[3]
			local partial = surface.partial
			local previewID = surface.previewID
			local channel = surface.channel
			local faceMod = MirrorFlow_GetModifier obj "MirrorFlow_MeshSelect"
			local materialMod = MirrorFlow_GetModifier obj "MirrorFlow_MaterialID"
			local projectionMod = MirrorFlow_GetModifier obj "MirrorFlow_ProjectionTessellate"
			local scm = MirrorFlow_GetModifier obj "MirrorFlow_CameraMap"
			local oldBaked = MirrorFlow_GetModifier obj "MirrorFlow_UVWMap"
			local previous = MirrorFlow_PreviewState node:obj oldMaterial:obj.material faceMod:faceMod materialMod:materialMod mapper:scm added:#() projectionMod:projectionMod
			if faceMod != undefined do (
				previous.faces = getFaceSelection obj faceMod
				previous.faceEnabled = faceMod.enabled
			)
			if materialMod != undefined do (
				previous.materialID = materialMod.materialID
				previous.materialEnabled = materialMod.enabled
			)
			if projectionMod != undefined do (
				previous.projectionIterations = projectionMod.iterations
				previous.projectionEnabled = projectionMod.enabled
			)
			if scm != undefined do (
				previous.cameraNode = scm.camera
				previous.channel = scm.channel
			)
			local failure = undefined
			local preview = Standardmaterial name:"MirrorFlow_Preview_Mtl" diffuseMap:bt
			preview.selfIllumAmount = if stSelfIllum then 100 else 0
			preview.useSelfIllumColor = false
			local result = if partial then (createPreviewMaterial obj surface.original preview surface.sourceIDs previewID) else preview
			try (
				if partial and faceMod == undefined do (
					faceMod = Mesh_Select name:"MirrorFlow_MeshSelect"
					addModifier obj faceMod
					append previous.added faceMod
					select obj
					max modify mode
					modPanel.setCurrentObject faceMod
					subObjectLevel = 3
					setFaceSelection obj faceMod faces
					materialMod = Materialmodifier name:"MirrorFlow_MaterialID" materialID:previewID
					-- Preserva o nível Face que o Material modifier recebe do Mesh Select.
					modPanel.addModToSelection materialMod
					append previous.added materialMod
					subObjectLevel = 0
				)
				if faceMod != undefined do (
					faceMod.enabled = partial
					if partial do setFaceSelection obj faceMod faces
				)
				if materialMod != undefined do (
					materialMod.materialID = previewID
					materialMod.enabled = partial
				)
				if surface.projectionPasses > 0 do (
					if projectionMod == undefined do (
						projectionMod = Tessellate name:"MirrorFlow_ProjectionTessellate" type:0 faceType:0 tension:0.0
						projectionMod.enabledInRenders = false
						addModifier obj projectionMod
						append previous.added projectionMod
					)
					projectionMod.iterations = surface.projectionPasses - 1
				)
				if projectionMod != undefined do projectionMod.enabled = surface.projectionPasses > 0
				if scm == undefined do (
					scm = SpaceCameraMap name:"MirrorFlow_CameraMap"
					addModifier obj scm
					append previous.added scm
				)
				scm.channel = channel
				scm.camera = vc
				obj.material = result
				showTextureMap preview bt true
				if temporaryStates == undefined then (
					setUserProp obj "MirrorFlow_MapChannel" channel
					if partial do setUserProp obj "MirrorFlow_PreviewID" previewID
					MirrorFlow_OriginalMaterials[obj.handle] = #(obj, surface.original)
					setUserProp obj "MirrorFlow_HasBackup" true
					setUserProp obj "MirrorFlow_OrigMtlName" (if surface.original == undefined then "" else surface.original.name)
					if bakeProjection do bakeMirrorMapping obj scm
					if oldBaked != undefined do deleteModifier obj oldBaked
				) else append temporaryStates previous
			) catch (failure = getCurrentException())
			if failure != undefined do (
				restorePreviewState previous
				throw failure
			)
			result
		)

		fn captureDirectoryForScene scenePath =
		(
			local pathClass = dotNetClass "System.IO.Path"
			local parent = pathClass.GetDirectoryName scenePath
			local stem = pathClass.GetFileNameWithoutExtension scenePath
			pathClass.Combine parent (stem + "_Mirror_Textures")
		)

		fn getCaptureDirectory =
		(
			if maxFilePath == "" or maxFileName == "" do throw "Salve a cena .max antes de gerar os reflexos."
			local pathClass = dotNetClass "System.IO.Path"
			local dir = captureDirectoryForScene (pathClass.Combine maxFilePath maxFileName)
			(dotNetClass "System.IO.Directory").CreateDirectory dir
			dir
		)

		fn removeCaptureSlices slices =
		(
			for item in slices where isValidNode item[1] do (
				if (findItem (for m in item[1].modifiers collect m) item[2]) > 0 do deleteModifier item[1] item[2]
			)
		)

		fn reviewSliceName mirrorHandle cameraID =
		(
			"MirrorFlow_ReviewSlice_" + (mirrorHandle as string) + "_" + cameraID
		)

		fn removeReviewSlices mirrorHandle cameraID:"*" =
		(
			local pattern = reviewSliceName mirrorHandle cameraID
			for mod in (getClassInstances SliceModifier) where (matchPattern mod.name pattern:pattern) do (
				for node in (refs.dependentNodes mod) where isValidNode node do (
					if (findItem (for m in node.modifiers collect m) mod) > 0 do deleteModifier node mod
				)
			)
		)

		fn getLastCutNodes =
		(
			for node in lastCutNodes where isValidNode node collect node
		)

		fn selectLastCutNodes =
		(
			local nodes = getLastCutNodes()
			if nodes.count == 0 do (
				lastStatus = "Nenhum objeto recebeu Slice na última geração."
				statusError = true
				return false
			)
			select nodes
			lastStatus = (nodes.count as string) + " objeto(s) com corte na última geração."
			statusError = false
			true
		)

		fn collectOpenMirrorGroups parentNode groupHeads = (
			for child in parentNode.children do (
				collectOpenMirrorGroups child groupHeads
				if isOpenGroupHead child do append groupHeads child
			)
		)

		fn captureMirror obj planeData virtTM camFOV aspect capturePath secondary:#() keepSlices:false =
		(
			local activeCam = viewport.getCamera()
			local activeType = viewport.getType()
			if activeCam == undefined do completeRedraw()
			local activeTM = viewport.getTM()
			local activeFOV = viewport.getFOV()
			local focalDistance = viewport.getFocalDistance()
			local safeFrames = displaySafeFrames
			local edgeFaces = viewport.getShowEdgeFaces()
			local viewIndex = viewport.activeViewport
			local gridVisible = viewport.getGridVisibility viewIndex
			local oldCategories = #(hideByCategory.shapes, hideByCategory.lights, hideByCategory.cameras, hideByCategory.helpers, hideByCategory.spacewarps)
			local openGroups = #()
			local hiddenNodes = #()
			local hiddenCameras = #()
			local otherPreviews = #()
			local temporaryStates = #()
			local slices = #()
			local vc
			local maximized = false
			local pinRequested = false
			local fullDib
			local croppedDib
			local optics
			local failure = undefined
			try (
				clearSelection()
				-- Uma textura calculada para a câmera real é inválida em um segundo espelho.
				for h in MirrorFlow_RegisteredMirrors where h != obj.handle do (
					local otherMirror = maxOps.getNodeByHandle h
					if isValidNode otherMirror do (
						local preview = MirrorFlow_GetPreview otherMirror.material
						if preview != undefined and preview.diffuseMap != undefined and preview.diffuseMapEnable do (
							append otherPreviews #(preview, preview.diffuseMap)
							showTextureMap preview preview.diffuseMap false
							preview.diffuseMapEnable = false
							preview.diffuseMap = undefined
						)
					)
				)
				for projection in secondary do (
					assignMirrorPreview projection.node projection.surface projection.cameraNode projection.texture temporaryStates:temporaryStates
				)
				clearSelection()
				if stAutoSlice do applySection obj planeData virtTM hiddenNodes slices
				if not obj.isHidden do (
					append hiddenNodes obj
					obj.isHidden = true
				)
				if stPreviewFilters == undefined or stPreviewFilters[3] do for c in cameras where not c.isHidden do (
					append hiddenCameras c
					c.isHidden = true
				)
				if stPreviewFilters == undefined or stPreviewFilters[1] do hideByCategory.shapes = true
				if stPreviewFilters == undefined or stPreviewFilters[2] do hideByCategory.lights = true
				if stPreviewFilters == undefined or stPreviewFilters[3] do hideByCategory.cameras = true
				if stPreviewFilters == undefined or stPreviewFilters[4] do hideByCategory.helpers = true
				if stPreviewFilters == undefined then hideByCategory.spacewarps = true
				else if stPreviewFilters[6] do with undo off (
					collectOpenMirrorGroups rootNode openGroups
					for groupHead in openGroups where isValidNode groupHead do setGroupOpen groupHead false
				)
				displaySafeFrames = true
				local nameBase = "MirrorFlow_VirtualCam_" + (MirrorFlow_SafeName obj.name "Mirror") + "_" + (obj.handle as string) + "_"
				nameBase += if isValidNode activeCam then ((MirrorFlow_SafeName activeCam.name "Camera") + "_" + (activeCam.handle as string)) else "persp"
				vc = Freecamera name:(uniqueName nameBase) transform:virtTM fov:camFOV
				vc.clipManually = false
				setUserProp vc "MirrorFlow_MirrorHandle" obj.handle
				vc.isHidden = true
				if viewport.numViews > 1 do (
					max tool maximize
					maximized = true
					viewIndex = viewport.activeViewport
				)
				viewport.setCamera vc
				viewport.setShowEdgeFaces false
				if stPreviewFilters == undefined or stPreviewFilters[5] do viewport.setGridVisibility viewIndex false
				-- Reserve vertical space for viewport labels, as in the Hub capture.
				local captureWidth = if aspect >= 1.0 then 2048 else amax 1 (ceil (2048 * aspect))
				local captureHeight = if aspect >= 1.0 then amax 1 (ceil (2048 / aspect)) else 2048
				pinRequested = true
				if not (NitrousGraphicsManager.PinViewPanelSize (captureWidth + 8) (captureHeight + 128)) do
					throw "O Nitrous não conseguiu preparar a captura em 2K."
				completeRedraw()
				fullDib = gw.getViewportDib()
				if fullDib == undefined do throw "O Nitrous não retornou um bitmap."
				local rect = getCaptureRect fullDib.width fullDib.height aspect
				local lo = getRaySlope [rect.x, rect.y + rect.h] virtTM
				local hi = getRaySlope [rect.x + rect.w, rect.y] virtTM
				if hi.x <= lo.x or hi.y <= lo.y do throw "O enquadramento da câmera virtual é inválido."
				optics = #(lo, hi, rect.w, rect.h)
				croppedDib = bitmap rect.w rect.h
				pasteBitmap fullDib croppedDib rect [0,0]
				croppedDib.filename = capturePath
				if not (save croppedDib quiet:true) do throw ("Falha ao salvar: " + capturePath)
			) catch (failure = getCurrentException())

			if pinRequested do (
				try (NitrousGraphicsManager.UnpinViewPanelSize()) catch (
					if failure == undefined do failure = getCurrentException()
				)
			)
			if fullDib != undefined do try (close fullDib) catch ()
			if croppedDib != undefined do try (close croppedDib) catch ()
			if keepSlices and failure == undefined then (
				for item in slices where isValidNode item[1] do (
					try (
						item[2].enabled = false
						item[2].enabledInRenders = false
					) catch (failure = getCurrentException())
				)
			) else try (removeCaptureSlices slices) catch (failure = getCurrentException())
			for node in hiddenNodes where isValidNode node do try (node.isHidden = false) catch (failure = getCurrentException())
			for c in hiddenCameras where isValidNode c do try (c.isHidden = false) catch (failure = getCurrentException())
			for previous in temporaryStates do try (restorePreviewState previous) catch (failure = getCurrentException())
			for entry in otherPreviews do (
				try (
					entry[1].diffuseMap = entry[2]
					entry[1].diffuseMapEnable = true
					showTextureMap entry[1] entry[2] true
				) catch (failure = getCurrentException())
			)
			try (
				with undo off (
					for i = openGroups.count to 1 by -1 do (
						if isValidNode openGroups[i] do setGroupOpen openGroups[i] true
					)
				)
			) catch (if failure == undefined do failure = getCurrentException())
			hideByCategory.shapes = oldCategories[1]
			hideByCategory.lights = oldCategories[2]
			hideByCategory.cameras = oldCategories[3]
			hideByCategory.helpers = oldCategories[4]
			hideByCategory.spacewarps = oldCategories[5]
			displaySafeFrames = safeFrames
			try (restoreViewport activeCam activeType activeTM activeFOV focalDistance) catch (failure = getCurrentException())
			try (
				viewport.setShowEdgeFaces edgeFaces
				viewport.setGridVisibility viewIndex gridVisible
			) catch (failure = getCurrentException())
			if maximized do (
				try (max tool maximize) catch (
					if failure == undefined do failure = getCurrentException()
				)
			)
			if failure != undefined do (
				try (removeCaptureSlices slices) catch (format "Mirror Flow (limpeza de cortes) %\n" (getCurrentException()))
				if isValidNode vc do delete vc
				if doesFileExist capturePath do deleteFile capturePath
				throw failure
			)
			local cutNodes = for item in slices where isValidNode item[1] collect item[1]
			#(vc, optics, hiddenNodes.count - 1, slices.count, cutNodes, if keepSlices then slices else #())
		)

		fn getProjectionPasses meshValue faces cameraTM =
		(
			local toCamera = inverse cameraTM
			local tolerance = 0.0015
			local error = 0.0
			-- O Camera Map grava UV por vértice. Quanto maiores os intervalos de
			-- inclinação e profundidade, maior o erro da interpolação no triângulo.
			for f in faces do (
				local ids = getFace meshValue f
				local a = (getVert meshValue (ids.x as integer)) * toCamera
				local b = (getVert meshValue (ids.y as integer)) * toCamera
				local c = (getVert meshValue (ids.z as integer)) * toCamera
				local near = amin #(-a.z, -b.z, -c.z)
				local far = amax #(-a.z, -b.z, -c.z)
				if far <= 0.001 do continue
				if near <= 0.001 do (error = 1.0; exit)
				local xs = #(-a.x/a.z, -b.x/b.z, -c.x/c.z)
				local ys = #(-a.y/a.z, -b.y/b.z, -c.y/c.z)
				local span = amax ((amax xs) - (amin xs)) ((amax ys) - (amin ys))
				error = amax error (span * (far - near) / (4.0 * near))
			)
			local count = meshValue.numfaces
			local passes = 0
			-- O bake do Camera Map pode perder o canal UV sem a primeira subdivisão.
			while (passes == 0 or error > tolerance) and passes < 4 and count * 4 <= 65536 do (
				passes += 1
				count *= 4
				error /= 4.0
			)
			passes
		)

		fn prepareSurface targetObj eye manual:false projectionTM:undefined =
		(
			local meshValue
			local planeData
			local channel = getUserProp targetObj "MirrorFlow_MapChannel"
			local previewID = getUserProp targetObj "MirrorFlow_PreviewID"
			local sourceIDs = #{}
			local partial = false
			local projectionPasses = 0
			local original = getOriginalMaterial targetObj
			local owned = for m in targetObj.modifiers where (findItem #("MirrorFlow_MeshSelect", "MirrorFlow_MaterialID", "MirrorFlow_ProjectionTessellate", "MirrorFlow_CameraMap", "MirrorFlow_UVWMap") m.name) > 0 and m.enabled collect m
			local snapshotError = undefined
			try (
				for m in owned do m.enabled = false
				meshValue = snapshotAsMesh targetObj
				if meshValue == undefined or meshValue.numfaces == 0 do throw "A pilha avaliada não contém faces."
				local requested = if manual and subObjectLevel != undefined and subObjectLevel >= 3 then (getFaceSelection meshValue) else #{}
				local epsilon = amax 0.0001 ((distance targetObj.min targetObj.max) * 0.00001)
				planeData = getMirrorPlane meshValue eye epsilon requestedFaces:requested
				if planeData == undefined do throw "Não foi encontrada uma face de espelho coplanar. Confira a geometria ou a seleção."
				partial = stPreserveSub and planeData[3].numberSet < meshValue.numfaces
				if projectionTM != undefined do projectionPasses = getProjectionPasses meshValue planeData[3] projectionTM
				if channel == undefined do (
					for candidate = 99 to 1 by -1 where not (meshop.getMapSupport meshValue candidate) do (channel = candidate; exit)
				)
				if channel == undefined do throw "A malha usa todos os canais de mapa."
				if partial do (
					for f = 1 to meshValue.numfaces do append sourceIDs (getFaceMatID meshValue f)
					if previewID == undefined do (
						local reserved = copy sourceIDs
						if isKindOf original Multimaterial do for id in original.materialIDList do append reserved id
						previewID = 99
						while reserved[previewID] do previewID += 1
					)
				)
			) catch (snapshotError = getCurrentException())
			if meshValue != undefined do delete meshValue
			for m in owned do m.enabled = true
			if snapshotError != undefined do throw snapshotError

			MirrorFlow_SurfacePlan plane:planeData channel:channel previewID:previewID sourceIDs:sourceIDs partial:partial original:original projectionPasses:projectionPasses
		)

		fn reflectedCameraTM camTM planeData =
		(
			local origin = planeData[1]
			local normal = planeData[2]
			local dist = dot (camTM.row4 - origin) normal
			if dist < 0.0001 do throw "O ponto de vista está sobre o plano do espelho."
			local mirrorPos = camTM.row4 - 2.0 * dist * normal
			-- A reflexão tem determinante -1. Invertemos só o eixo X para a Freecamera.
			-- Captura e projeção usam essa mesma base e cancelam a inversão de X.
			matrix3 (-(reflectVector camTM.row1 normal)) (reflectVector camTM.row2 normal) (reflectVector camTM.row3 normal) mirrorPos

		)

		fn createProjection obj surface virtTM camFOV aspect path secondary:#() keepSlices:false =
		(
			local capture = captureMirror obj surface.plane virtTM camFOV aspect path secondary:secondary keepSlices:keepSlices
			local vc = capture[1]
			local viewportOptics = capture[2]
			try (
				local bt = Bitmaptexture fileName:path
				bt.coords.mapChannel = surface.channel
				bt.coords.U_Tile = false
				bt.coords.V_Tile = false
				local lo = viewportOptics[1]
				local hi = viewportOptics[2]
				local tanX = tan (vc.fov * 0.5)
				local tanY = tanX / aspect
				bt.coords.U_Tiling = 2.0 * tanX / (hi.x - lo.x)
				bt.coords.V_Tiling = 2.0 * tanY / (hi.y - lo.y)
				-- UVGen aplica 0.5 + tiling * (UV - 0.5 - offset).
				bt.coords.U_Offset = (hi.x + lo.x) / (4.0 * tanX)
				bt.coords.V_Offset = (hi.y + lo.y) / (4.0 * tanY)
				local projection = MirrorFlow_Projection node:obj surface:surface cameraNode:vc texture:bt filename:path
				#(projection, viewportOptics, capture[3], capture[4], capture[5], capture[6])
			) catch (
				try (removeCaptureSlices capture[6]) catch (format "Mirror Flow (limpeza de cortes) %\n" (getCurrentException()))
				if isValidNode vc do delete vc
				if doesFileExist path do deleteFile path
				throw()
			)
		)

		fn collectSecondaryProjections obj primary virtTM fov aspect projections =
		(
			local plane = primary.plane
			local portal = getMirrorPortal plane[4] plane[5] virtTM
			local normal = plane[2]
			local absoluteNormal = [abs normal.x, abs normal.y, abs normal.z]
			local pathClass = dotNetClass "System.IO.Path"
			for h in MirrorFlow_RegisteredMirrors where h != obj.handle do (
				local other = maxOps.getNodeByHandle h
				if not (isMirrorCandidate other) or other.isHidden do continue
				local surface = try (prepareSurface other virtTM.row4 projectionTM:virtTM) catch undefined
				if surface == undefined do continue
				local extents = (surface.plane[5] - surface.plane[4]) * 0.5
				local center = surface.plane[4] + extents
				if (dot (center - plane[1]) normal) + (dot extents absoluteNormal) <= 0.001 do continue
				local visible = true
				for side in portal while visible do (
					visible = ((dot side[1] (center - virtTM.row4)) + (dot side[2] extents)) >= -0.001
				)
				if not visible do continue
				local reflectedTM = try (reflectedCameraTM virtTM surface.plane) catch undefined
				if reflectedTM == undefined do continue
				local suffix = ((dotNetClass "System.Guid").NewGuid()).ToString() as string
				local path = pathClass.Combine (getDir #temp) ("MirrorFlow_Bounce_" + suffix + ".png")
				local capture = createProjection other surface reflectedTM fov aspect path
				append projections capture[1]
			)
		)

		fn generateForSpecificNode targetObj manual:false =
		(
			if not isMirrorCandidate targetObj do throw "O espelho não produz uma malha."
			if not (viewport.isPerspView()) do throw "Ative uma câmera perspectiva ou a viewport Perspective."
			local activeCam = viewport.getCamera()
			if isValidNode activeCam and (matchPattern activeCam.name pattern:"MirrorFlow_VirtualCam*") do (
				throw "Volte à câmera de origem antes de gerar. A câmera virtual serve para conferência."
			)
			-- O Nitrous ainda pode servir os raios da Freecamera anterior logo após setCamera.
			completeRedraw()
			local camTM = getOpticalTM()
			local aspect = (renderWidth as float) * renderPixelAspect / renderHeight
			local viewW = gw.getWinSizeX applyUIScaling:false
			local viewH = gw.getWinSizeY applyUIScaling:false
			if aspect <= 0 or viewW < 4 or viewH < 4 do throw "Viewport ou proporção de saída inválida."
			local rect = if displaySafeFrames then (getCaptureRect viewW viewH aspect) else (box2 0 0 viewW viewH)
			local sourceLow = getRaySlope [rect.x, rect.y + rect.h] camTM
			local sourceHigh = getRaySlope [rect.x + rect.w, rect.y] camTM
			local slopeX = amax (abs sourceLow.x) (abs sourceHigh.x)
			local slopeY = amax (abs sourceLow.y) (abs sourceHigh.y)
			-- Um quadro simétrico maior cobre o quadro deslocado sem alterar os raios do espelho.
			local halfWidth = (amax slopeX (slopeY * aspect)) * (1.0 + 2.0 / (amin rect.w rect.h))
			local camFOV = 2.0 * atan halfWidth

			local surface = prepareSurface targetObj camTM.row4 manual:manual projectionTM:camTM
			local virtTM = reflectedCameraTM camTM surface.plane
			local dir = getCaptureDirectory()
			local cameraLabel = if isValidNode activeCam then activeCam.name else "Perspective"
			local cameraID = if isValidNode activeCam then (activeCam.handle as string) else "persp"
			local mirrorName = MirrorFlow_SafeName targetObj.name "Mirror"
			local cameraName = MirrorFlow_SafeName cameraLabel "Camera"
			local filename = "mirror_" + mirrorName + "_" + (targetObj.handle as string) + "__cam_" + cameraName + "_" + cameraID
			local fileBase = (dotNetClass "System.IO.Path").Combine dir filename
			local path = fileBase + ".png"
			if doesFileExist path do (
				local guid = ((dotNetClass "System.Guid").NewGuid()).ToString() as string
				path = fileBase + "_" + (substring guid 1 8) + ".png"
			)

			local secondary = #()
			local capture
			local projection
			local failure = undefined
			try (
				if stMirrorBounces do collectSecondaryProjections targetObj surface virtTM camFOV aspect secondary
				capture = createProjection targetObj surface virtTM camFOV aspect path secondary:secondary keepSlices:stKeepReviewSlices
				projection = capture[1]
			) catch (failure = getCurrentException())
			for extra in secondary do (
				if isValidNode extra.cameraNode do try (delete extra.cameraNode) catch (if failure == undefined do failure = getCurrentException())
				if doesFileExist extra.filename and not (deleteFile extra.filename) and failure == undefined do (
					failure = "Não foi possível remover a captura intermediária: " + extra.filename
				)
			)
			if failure == undefined do (
				try (
					local result = assignMirrorPreview targetObj surface projection.cameraNode projection.texture bakeProjection:(not stShowCaptureCamera)
					local key = MirrorFlow_PairKey targetObj activeCam
					local old = MirrorFlow_Cache[key]
					local reviewCamera = if stShowCaptureCamera then projection.cameraNode else undefined
					MirrorFlow_Cache[key] = #(targetObj, activeCam, reviewCamera, projection.texture, surface.plane[3], result, surface.partial, surface.projectionPasses)
					if old != undefined and old[1] == targetObj and isValidNode old[3] do try (delete old[3]) catch ()
				) catch (failure = getCurrentException())
			)
			if failure != undefined do (
				if capture != undefined do try (removeCaptureSlices capture[6]) catch (format "Mirror Flow (limpeza de cortes) %\n" (getCurrentException()))
				if projection != undefined and isValidNode projection.cameraNode do delete projection.cameraNode
				if doesFileExist path do deleteFile path
				throw failure
			)
			-- Os dados de conferência são separados do material publicado.
			if stShowCaptureCamera then projection.cameraNode.isHidden = false
			else delete projection.cameraNode
			try (removeReviewSlices targetObj.handle cameraID:cameraID) catch (
				format "Mirror Flow (cortes anteriores) %\n" (getCurrentException())
			)
			local reviewName = reviewSliceName targetObj.handle cameraID
			for item in capture[6] where isValidNode item[1] do item[2].name = reviewName
			for node in capture[5] do appendIfUnique lastCutNodes node
			appendIfUnique MirrorFlow_RegisteredMirrors targetObj.handle
			#(capture[2][3], capture[2][4], capture[3], capture[4], dir)
		)

		fn runGeneration allCameras cameraHandles:undefined mirrorHandles:undefined manualFaces:true =
		(
			if MirrorFlow_Busy do return false
			if maxFilePath == "" or maxFileName == "" do (
				lastStatus = "Salve a cena .max antes de gerar os reflexos."
				statusError = true
				return false
			)
			local oldSelection = selection as array
			local oldCam = viewport.getCamera()
			local oldType = viewport.getType()
			local oldTM = viewport.getTM()
			local oldFOV = viewport.getFOV()
			local oldFocus = viewport.getFocalDistance()
			local oldLevel = subObjectLevel
			local oldPanel = getCommandPanelTaskMode()
			local oldObject = if oldPanel == #modify then modPanel.getCurrentObject() else undefined
			local targets = #()
			if mirrorHandles != undefined then (
				refreshMirrorList()
				targets = for h in MirrorFlow_RegisteredMirrors where (findItem mirrorHandles h) > 0 collect maxOps.getNodeByHandle h
			) else if not allCameras and oldSelection.count == 1 then (
				targets = oldSelection
			) else (
				refreshMirrorList()
				if MirrorFlow_RegisteredMirrors.count == 0 and allCameras do (
					if oldSelection.count > 0 then addMirrorNodes oldSelection else autoDetectSceneMirrors()
				)
				targets = for h in MirrorFlow_RegisteredMirrors collect maxOps.getNodeByHandle h
			)
			local cameraList = if allCameras then (
				local sourceCameras = getSceneCameras()
				if cameraHandles == undefined then sourceCameras else (
					for c in sourceCameras where (findItem cameraHandles c.handle) > 0 collect c
				)
			) else #(oldCam)
			if targets.count == 0 or cameraList.count == 0 do (
				lastStatus = if targets.count == 0 then (
					if mirrorHandles == undefined then "Adicione pelo menos um espelho." else "Marque pelo menos um espelho na lista."
				) else "Selecione pelo menos uma câmera para o lote."
				statusError = true
				return false
			)

			lastCutNodes = #()
			MirrorFlow_Busy = true
			local ok = 0
			local attempted = 0
			local total = targets.count * cameraList.count
			local firstError = undefined
			local lastResult
			try (
				undo "Viewport Mirror: Generate" on (
					for c in cameraList do (
						if allCameras do (
							viewport.setCamera c
							redrawViews()
						)
						for obj in targets do (
							attempted += 1
							local label = if isValidNode c then c.name else "Perspective"
							local objectLabel = if isValidNode obj then (obj.name + " (#" + (obj.handle as string) + ")") else "Nó removido"
							try (
								local useManualFaces = manualFaces and not allCameras and oldSelection.count == 1 and obj == oldSelection[1]
								lastResult = generateForSpecificNode obj manual:useManualFaces
								ok += 1
							) catch (
								local failure = getCurrentException()
								format "Mirror Flow [% / %] %\n" objectLabel label failure
								if firstError == undefined do firstError = objectLabel + " / " + label + ": " + failure
							)
						)
					)
				)
			) catch (if firstError == undefined do firstError = getCurrentException())
			try (restoreViewport oldCam oldType oldTM oldFOV oldFocus) catch (if firstError == undefined do firstError = getCurrentException())
			try (
				select (for obj in oldSelection where isValidNode obj collect obj)
				setCommandPanelTaskMode mode:oldPanel
				if oldObject != undefined and isValidObj oldObject do modPanel.setCurrentObject oldObject
				if oldLevel != undefined do subObjectLevel = oldLevel
			) catch (format "Mirror Flow (seleção) %\n" (getCurrentException()))
			MirrorFlow_Busy = false
			MirrorFlow_LastSyncedCam = undefined
			if allCameras and MirrorFlow_AutoSyncEnabled do MirrorFlow_SyncActiveCamera force:true
			redrawViews()
			refreshMirrorList()
			local summary = (ok as string) + "/" + (total as string) + " reflexo(s) gerado(s)."
			if firstError != undefined then summary += "\n" + firstError else if total == 1 do (
				summary += "\nSafe Frame " + (lastResult[1] as string) + " x " + (lastResult[2] as string)
				summary += " | " + (lastResult[3] as string) + " ocultos | " + (lastResult[4] as string) + " cortes"
			)
			if ok > 0 do summary += "\nPasta " + filenameFromPath lastResult[5]
			lastStatus = summary
			statusError = firstError != undefined
			ok == total and firstError == undefined
		)

		fn executeGenerateBatchAllCameras cameraHandles:undefined mirrorHandles:undefined =
		(
			runGeneration true cameraHandles:cameraHandles mirrorHandles:mirrorHandles
		)

		-- Função Core: Restaurar Original
		fn executeRestore mirrorHandles:undefined =
		(
			local handles = if mirrorHandles == undefined then MirrorFlow_RegisteredMirrors else mirrorHandles
			local targets = #()
			for h in handles do (
				local node = maxOps.getNodeByHandle h
				if isValidNode node and
					((MirrorFlow_GetModifier node "MirrorFlow_CameraMap") != undefined or
					 (MirrorFlow_GetModifier node "MirrorFlow_UVWMap") != undefined) do appendIfUnique targets node
			)
			if targets.count == 0 do (
				lastStatus = "Nenhum dos espelhos marcados tem um reflexo para restaurar."
				statusError = true
				return false
			)

			undo "Viewport Mirror: Restore" on (
				for targetObj in targets do (
					local original = getOriginalMaterial targetObj
					removeReviewSlices targetObj.handle
					local names = #("MirrorFlow_CameraMap", "MirrorFlow_UVWMap", "MirrorFlow_ProjectionTessellate", "MirrorFlow_MaterialID", "MirrorFlow_MeshSelect")
					local owned = for m in targetObj.modifiers where (findItem names m.name) > 0 collect m
					for m in owned do deleteModifier targetObj m
					targetObj.material = original
					for key in (MirrorFlow_Cache.keys as array) where matchPattern key pattern:((targetObj.handle as string) + "|*") do (
						local entry = MirrorFlow_Cache[key]
						local vc = if entry.count >= 7 then entry[3] else getNodeByName entry[1] exact:true
						if isValidNode vc do delete vc
						RemoveDictValue MirrorFlow_Cache key
					)
					RemoveDictValue MirrorFlow_OriginalMaterials targetObj.handle
				)
				local targetHandles = for target in targets collect target.handle
				local obsoleteCams = for c in cameras where (matchPattern c.name pattern:"MirrorFlow_VirtualCam*") and (findItem targetHandles (getUserProp c "MirrorFlow_MirrorHandle")) > 0 collect c
				for c in obsoleteCams do delete c
			)
			MirrorFlow_LastSyncedCam = undefined
			completeRedraw()
			lastStatus = ((targets.count as string) + " espelho(s) restaurado(s).")
			statusError = false
			true
		)

		fn enterPolygonMode =
		(
			lastStatus = "Selecione um espelho na viewport."
			statusError = true
			local sel = selection as array
			if sel.count == 1 do (
				local obj = sel[1]
				select obj
				max modify mode
				local ep = obj.baseObject
				if not (isKindOf ep Editable_Poly) and not (isKindOf ep Editable_mesh) do (
					if canConvertTo obj Editable_Poly do (
						if (queryBox ("O objeto '" + obj.name + "' possui modificadores ou é uma primitiva/spline.\nDeseja converter para Editable Poly para habilitar o Viewport Mirror?") title:"Viewport Mirror  |  FLOW AI TOOLS") do (
							convertToPoly obj
							ep = obj.baseObject
						)
					)
				)
				if isKindOf ep Editable_Poly or isKindOf ep Editable_mesh do (
					modPanel.setCurrentObject ep
					subObjectLevel = 4
						)
			)
		)

		fn selectFrontFaces =
		(
			lastStatus = "Selecione um espelho na viewport."
			statusError = true
			local sel = selection as array
			if sel.count == 1 do (
				local obj = sel[1]
				select obj
				max modify mode
				local ep = obj.baseObject
				if not (isKindOf ep Editable_Poly) and not (isKindOf ep Editable_mesh) do (
					if canConvertTo obj Editable_Poly do (
						if (queryBox ("O objeto '" + obj.name + "' precisa ser Editable Poly para selecionar faces.\nConverter agora?") title:"Viewport Mirror  |  FLOW AI TOOLS") do (
							convertToPoly obj
							ep = obj.baseObject
						)
					)
				)
				if isKindOf ep Editable_Poly or isKindOf ep Editable_mesh do (
					local frontF = getSmartFrontFaces obj
					if frontF.numberSet > 0 then (
						if isKindOf ep Editable_Poly then polyop.setFaceSelection ep frontF else setFaceSelection ep frontF
						modPanel.setCurrentObject ep
						subObjectLevel = 4
						lastStatus = ("Faces frontais selecionadas: " + (frontF.numberSet as string) + " face(s).")
						statusError = false
					) else (
						lastStatus = "Nenhuma face frontal coplanar encontrada."
						statusError = true
					)
						)
			)
		)

	)

	MirrorFlow_Rollout.initDefaultSliceLayers()
	MirrorFlow_Rollout.setupAutoSyncCallback false
	"Viewport Mirror inicializado."
)
