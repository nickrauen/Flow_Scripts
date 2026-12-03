/*
================================================================================
Script:       Batch_FBX_Importer.mcr
Version:      1.0.0
Last Updated: 2026-11-14
Description:  MacroScript para acionamento do Batch FBX Importer
================================================================================
*/
global SCRIPT_VERSION = "1.0.0"

macroScript BatchFBXImporter
category:"Flow Tools"
buttonText:"Batch FBX"
tooltip:"Batch FBX Importer - Importar múltiplos FBX sem substituição"
icon:#("Flow_FBX", 1)
(
	local scriptPath = @"C:\Users\Nick\Documents\Antigravity\Scripts\Batch_FBX_Importer.ms"
	if doesFileExist scriptPath then (
		fileIn scriptPath
	) else (
		messageBox "Arquivo Batch_FBX_Importer.ms não encontrado na pasta de scripts!" title:"Flow Tools"
	)
)
