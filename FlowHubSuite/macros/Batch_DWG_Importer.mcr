/*
================================================================================
Script:       Batch_DWG_Importer.mcr
Version:      1.0.0
Last Updated: 2026-11-14
Description:  MacroScript para acionamento do Batch DWG Importer
================================================================================
*/
global SCRIPT_VERSION = "1.0.0"

macroScript BatchDWGImporter
category:"Flow Tools"
buttonText:"Batch DWG"
tooltip:"Batch DWG Importer - Importar múltiplos DWG organizados e sem substituição"
icon:#("Flow_DWG", 1)
(
	local scriptPath = @"C:\Users\Nick\Documents\Antigravity\Scripts\Batch_DWG_Importer.ms"
	if doesFileExist scriptPath then (
		fileIn scriptPath
	) else (
		messageBox "Arquivo Batch_DWG_Importer.ms não encontrado na pasta de scripts!" title:"Flow Tools"
	)
)
