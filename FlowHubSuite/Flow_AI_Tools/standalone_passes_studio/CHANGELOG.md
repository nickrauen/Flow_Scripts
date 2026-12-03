# Changelog

## [1.0.1] - 2026-11-19
- [Corrigido]: Reescrita completa dos motores de máscara (Selection Mask e Clown/ID Pass) para serem 100% não-destrutivos via OSL e hardware override (`NitrousGraphicsManager.OverrideShadingMtl`), eliminando qualquer alteração ou atribuição temporária em `node.material`.
- [Corrigido]: Proteção atômica via `try...finally` garantindo restauração instantânea do viewport mesmo em caso de cancelamento ou exceção.
- [Corrigido]: Restauração da viewport e materiais originais da cena `Teste_espelho2.max`.

## [1.0.0] - 2026-11-19
- [Adicionado]: Versão inicial do Flow AI Passes & Vision Studio (Standalone).
- [Adicionado]: Gerador de passes ControlNet em tempo real (Z-Depth calibrado e Surface Normals via shaders OSL nativos no Nitrous).
- [Adicionado]: Smart Masking e Inpainting Studio (Máscaras P&B instantâneas de seleção e Clown/Material ID Pass sem destruição de materiais).
- [Adicionado]: ArchViz Scene Vision & Smart Prompt Engine (Parser de cena offline lendo lentes, materiais, iluminação e suporte a Vision API).
- [Adicionado]: Multi-Pass Batch Export sincronizado para ComfyUI e Photoshop (RGB + Depth + Normals + Mask + Prompt).
- [Adicionado]: Launcher independente MaxScript com suporte a drag-and-drop na viewport do 3ds Max.
