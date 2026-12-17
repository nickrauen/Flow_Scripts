# Changelog

## [1.37.3] - 2026-12-16

- [Corrigido] Captura de viewport usa Qt para gerar o JPEG sem depender do Pillow.

## [1.37.2] - 2026-11-27

- [Corrigido] Objetos agrupados entram como uma linha por grupo e a visibilidade se aplica aos membros.
- [Corrigido] Ocultar e mostrar objetos quando o 3ds Max já está registrando uma operação de desfazer.
- [Modificado] Objetos, Espelho e Configurações de Prévia nessa ordem, com o preset no final da Prévia e resolução automática em pixels.
- [Corrigido] Background usa a câmera do Hub fora da viewport de câmera e informa quando precisa de uma câmera.
- [Modificado] Espelho reaproveita os filtros de visibilidade da Prévia.

## [1.37.1] - 2026-11-27

- [Modificado] Ícone próprio para o painel Objetos, com olho, gizmo XYZ e cubo em contorno.

## [1.37.0] - 2026-11-27

- [Adicionado] Aviso de atualização no rodapé com notas, opção de ignorar a versão e download verificado do instalador MZP.

## [1.36.2] - 2026-11-27

- [Corrigido] Configurações, Configurações da câmera e Catálogo continuam abertos na ordem normal de janelas do 3ds Max.

## [1.36.1] - 2026-11-27

- [Corrigido] O seletor de câmeras permanece aberto atrás de outras janelas e deixa de herdar a opção de pin do painel principal.

## [1.36.0] - 2026-11-27

- [Adicionado] Painel Objetos integrado à lista de câmeras. As transformações e a visibilidade são salvas por câmera no arquivo .max.
- [Adicionado] Olho, pin e reset em cada linha, seleção pela cena ou pela lista e comandos em lote para restaurar ou remover.
- [Corrigido] Atualização imediata da viewport na troca de câmera e ajuste dos botões em painéis estreitos.

- [Corrigido] O seletor flutuante de câmeras acompanha o painel e fica oculto enquanto outro aplicativo está em primeiro plano.

## [1.35.1] - 2026-11-27

- [Corrigido] Atualizar reutiliza a imagem e o material da cena quando o usuário não escolhe um arquivo novo.
- [Modificado] Flow AI Tools e ES AI HUB passam a usar a mesma versão e publicação conjunta.

## [1.35.0] - 2026-11-27

- [Adicionado] Panorama de 180 graus e inversao horizontal nos fundos 2D, 180 e 360.
- [Modificado] O plano 2D tem tamanho e deslocamentos nos eixos da camera em tempo real. A distancia preserva suas dimensoes.
- [Corrigido] Altura do panorama atualiza a viewport durante o ajuste. A troca de camera continua exigindo realinhamento.
- [Corrigido] Campos numericos seguem o arraste das configuracoes de camera e permitem restaurar o padrao nas setas com clique direito.

## [1.34.4] - 2026-11-26
- [Corrigido] Restaura a nomenclatura aprovada Shaders em português, inglês e espanhol e inclui os manuais revisados.

## [1.34.3] - 2026-11-26
- [Corrigido] Restaura Shaders em inglês e localiza a mira de seleção e a prévia de LED em português e espanhol.

## [1.34.2] - 2026-11-26
- [Corrigido] Recorte por face e campo de câmera usam incrementos e indicação de 1 cm.
- [Corrigido] Janelas auxiliares se encaixam sem sobreposição e o Enter confirma a edição.
- [Modificado] Campos numéricos com arraste e ajuste fino via Shift. Piso com dimensões mínimas de 5 cm.

## [1.34.1] - 2026-11-26
- [Corrigido] Caminho Python do instalador e definição duplicada de alinhamento à câmera.
- [Modificado] Removidos módulos antigos e arquivos de desenvolvimento do pacote.

## [1.34.0] - 2026-11-26
- [Modificado] Nomes das seções 01, 04, 05, 07 e 08 atualizados em português, inglês e espanhol.
- [Modificado] Configurações fica ao lado da Ajuda e Câmeras fica à direita da Captura Rápida, com ícone e seta.
- [Adicionado] Botão para atualizar a lista de câmeras na janela acoplada.

## [1.33.0] - 2026-11-26
- [Adicionado] Janela de Câmeras acoplada ao Hub, com altura ajustada à lista da cena.
- [Adicionado] Janela de Configurações acoplada com idioma, escala, tema, atualizações e suporte. A engrenagem abre e fecha a janela.
- [Modificado] Luz Indireta fica na seção 05, Placeholders na 06, Espelho na Viewport na 07 e configurações de captura na 08.

## [1.32.1] - 2026-11-26
- [Modificado] Gerar e Restaurar ficam abaixo de + Seleção, Layers e Remover. Reflexos entre espelhos vem ativado por padrão.
- [Modificado] Viewport Mirror captura em aproximadamente 2K com o preset das Capture Settings.
- [Corrigido] A subdivisão mínima antes da gravação da projeção evita a perda do canal UV no espelho retangular.

## [1.32.0] - 2026-11-26
- [Adicionado] Background panorâmico 360° com controles de raio, altura e rotação, além do fundo 2D.
- [Adicionado] Opção de gerar uma cópia proporcional em 6K para imagens de fundo maiores, preservando o original.
- [Adicionado] Controles de resolução das texturas da viewport e do lado maior da Captura Limpa, com preservação da proporção.
- [Adicionado] Opção de fechar grupos durante a captura e restaurar os que estavam abertos.
- [Corrigido] O Viewport LED escolhe a face válida mais próxima e respeita a seleção quando há objetos selecionados.

## [1.31.0] - 2026-11-25
- [Adicionado] O botão de manual abre o PDF local no idioma ativo (PT, EN ou ES). Os três manuais acompanham o instalador.

## [1.30.1] - 2026-11-25
- [Modificado] O número da versão aparece apenas no rodapé da janela do Hub.

## [1.30.0] - 2026-11-25
- [Modificado] Viewport Mirror grava a projeção UV no espelho. A câmera de conferência fica na cena quando a opção em Avançado está ligada.
- [Modificado] Cam from View prioriza a câmera Corona quando o plugin está instalado.
- [Corrigido] As guias de composição evitam redesenhar todas as viewports durante a navegação.
- [Corrigido] Captura Limpa usa a resolução de Câmera & Formato e suspende a degradação adaptativa e o fade progressivo durante a captura.
- [Adicionado] O catálogo define a visibilidade nativa de 0 a 1 dos modelos inseridos, com padrão 1.

## [1.29.0] - 2026-11-25
- [Adicionado] Pin no topo do Hub com os modos **Somente no 3ds Max** (padrão) e **Sobre todas as janelas**. O modo escolhido é salvo nas preferências.

## [1.28.0] - 2026-11-25
- [Modificado] Viewport Mirror tem painel único, seleção manual, lista de três linhas com rolagem e Gerar/Restaurar em destaque.
- [Modificado] Auto-Sync desativado. Recorte automático na captura e opções de conferência em Avançado.
- [Corrigido] Texturas saem em `<nome da cena>_Mirror_Textures`, ao lado do arquivo .max salvo.
- [Corrigido] Restauração limitada aos espelhos marcados na lista.

## [1.27.2] - 2026-11-25
- [Adicionado] Visibilidade de objetos por câmera Corona, com ativação, inclusão/exclusão, lista e adição da seleção.
- [Adicionado] Clique direito nas setas numéricas restaura o valor padrão nativo da câmera.
- [Corrigido] Tooltips do Cam Settings revisados em PT, EN e ES.

## [1.27.1] - 2026-11-25
- [Corrigido] Seletor de escala permanente com opção ativa visível e escala automática que considera o DPI aplicado pelo Qt.
- [Corrigido] Cam Settings acompanha o Hub ao arrastar, assim como o catálogo.
- [Modificado] Tilt e Shift agora têm colunas Vertical e Horizontal, na ordem do 3ds Max.

## [1.27.0] - 2026-11-25
- [Adicionado] Viewport Mirror na aba 05, com o motor Mirror Flow 1.13.1.
- [Adicionado] Criação de câmera física da vista ativa e painel Cam Settings para Physical Camera, V-Ray e Corona.
- [Adicionado] Escala de interface automática e manual para Hub, catálogo e Cam Settings.
- [Corrigido] Cabeçalho do catálogo agora é arrastável, sem moldura nativa, com contagem e botão para fixar no topo.

## [1.26.3] - 2026-11-24
- [Modificado]: Renomeada a aba de categoria `Balcony` / `Varanda` / `Terraza` para **Furniture** (EN), **Mobiliário** (PT) e **Mobiliario** (ES) em `flow_ai_scale_dialog.py`.

## [1.26.2] - 2026-11-24
- [Corrigido]: Atualizada a leitura da versão exibida no cabeçalho e rodapé de `flow_ai_hub_window.py` (que estava fixa em `v1.21.8`), passando a ler automaticamente o `version.json` do pacote (`v1.26.2`).

## [1.26.1] - 2026-11-24
- [Corrigido]: **Coordenadas físicas de cursor (DPI scaling) e superfícies sobrepostas (`flow_ai_scale_dialog.py`, `flow_ai_scale_manager.py`)**: uso de `GetCursorPos` nativo para alinhamento 1:1 com `windows.getWindowPos`, objetos em modo X-Ray (`Alt+X`) passam a ser ignorados pelo raycast, adicionada opção **Apenas Piso Z** (`chk_floor_only`) para posicionar direto no plano `Z` abaixo de coberturas opacas, e otimizada a detecção da viewport ativa.
- [Corrigido]: Reposicionadas corretamente as 5 almofadas internas da `Varanda_Namoradeira_Sunbed` ao longo da curva do encosto (`midAngle`) e atualizado o thumbnail.

## [1.26.0] - 2026-11-24
- [Corrigido]: **Posicionamento em superfícies sobrepostas (`flow_ai_scale_manager.py`)**: removido o raycast vertical global (`Z = 100000`) que forçava o objeto a subir para a laje/cobertura superior ao dropar ou substituir modelos abaixo de outra geometria; agora o drop respeita exatamente a superfície atingida pelo cursor (`hitPt` / `hitObj`).
- [Adicionado]: **Preview 3D em tempo real durante o drag (`flow_ai_scale_dialog.py`, `flow_ai_scale_manager.py`)**: ao arrastar qualquer card do catálogo sobre a viewport do 3ds Max, um fantasma 3D (`__ES_Drag_Preview__`, X-Ray magenta, fora da pilha de Undo) acompanha o cursor sobre as superfícies antes de soltar.
- [Modificado]: Reconstruído o modelo e thumbnail de `Varanda_Namoradeira_Sunbed` (`0.78m`) com encosto curvo vazado (`Tube`), colchão circular e almofadas.

## [1.25.0] - 2026-11-24
- [Adicionado]: **9 novos modelos de Pets / Cães (`pets`)** no Asset Catalog (totalizando **85 assets** ativos):
  - **Porte Pequeno:** `Cao_Pequeno_Em_Pe` (`0.36m`), `Cao_Pequeno_Sentado` (`0.38m`), `Cao_Pequeno_Deitado` (`0.26m`).
  - **Porte Médio:** `Cao_Medio_Em_Pe` (`0.56m`), `Cao_Medio_Sentado` (`0.60m`), `Cao_Medio_Deitado` (`0.38m`).
  - **Porte Grande:** `Cao_Grande_Em_Pe` (`0.78m`), `Cao_Grande_Sentado` (`0.82m`), `Cao_Grande_Deitado` (`0.52m`).
- [Modificado]: Normalizadas as escalas, pivôs (base-centro) e materiais clay (`Flow_Clay_Official_HumanProxy`) dos 9 cães a partir da cena `caes.max`, gerados thumbnails transparentes `256x256` em `assets/scales/Renders_Transparente/` e restaurada a aba **Pets** na grade 2×4 do catálogo (`flow_ai_scale_dialog.py`).

## [1.24.1] - 2026-11-24
- [Removido]: Removidos os 5 placeholders selecionados pelo usuário (`Vaso_Conico_Alto`, `Vaso_Palmeira_Leque`, `Arvore_Esparsa_Galhos`, `Palmeira_Media`, `Palmeira_Imperial`), mantendo **76 assets** ativos no Asset Catalog.

## [1.24.0] - 2026-11-24
- [Adicionado]: **7 novos placeholders low-poly** baseados em referências botânicas reais (totalizando **81 modelos** no Asset Catalog):
  - **Vasos (`vasos`):** `Vaso_Ficus_Lyrata` (`1.96m`), `Vaso_Oliveira` (`1.66m`), `Vaso_Palmeira_Phoenix` (`1.86m`) e `Vaso_Rabo_de_Cavalo` (`1.13m`).
  - **Árvores & Palmeiras (`arvores`):** `Arvore_Tilia_Copa_Cheia` (`7.84m`), `Palmeira_Syagrus_Jeriva` (`6.54m`) e `Palmeira_Phoenix_Solo` (`3.09m`).
- [Modificado]: Atualizados `Vaso_Bananeira` (hastes eretas e folhas grandes apontando para cima/lados) e `Vaso_Palmeira_Areca` (touceira multi-hastes preenchida em vários níveis).

## [1.23.2] - 2026-11-24
- [Modificado]: Aprimorada a geometria low-poly das copas de todas as árvores (facetadas com galhos visíveis, opções mais cheias e mais abertas) e das palmeiras (folhas arqueadas em 3 segmentos com pontas afiladas).
- [Adicionado]: Novo placeholder `Arvore_Esparsa_Galhos` (`3.96m`) com copa aberta, totalizando **74 assets** no catálogo.

## [1.23.1] - 2026-11-24
- [Removido]: Removidos temporariamente os 9 placeholders low-poly de cães (`Cao_*`) e a aba `Pets` do catálogo (totalizando 73 assets ativos) enquanto os modelos definitivos são gerados via Meshy a partir das referências clay 3D.

## [1.23.0] - 2026-11-24
- [Adicionado]: **32 novos placeholders low-poly** no **Asset Catalog** (totalizando **82 modelos**):
  - **Árvores & Palmeiras (`arvores` — 9 modelos):** `Arvore_Pequena` (`2.98m`), `Arvore_Media` (`5.05m`), `Arvore_Grande` (`7.65m`), `Arvore_Cipreste` (`6.00m`), `Arvore_Frondosa_Copa_Larga` (`6.07m`), `Palmeira_Pequena` (`2.56m`), `Palmeira_Media` (`5.40m`), `Palmeira_Imperial` (`9.12m`) e `Palmeira_Areca_Touceira` (`3.01m`).
  - **Mobiliário Urbano (`urbano` — 6 modelos):** `Urbano_Poste_Pedestre` (`3.56m`), `Urbano_Poste_Rua` (`7.26m`), `Urbano_Banco_Praca` (`0.84m`), `Urbano_Banco_Sem_Encosto` (`0.45m`), `Urbano_Lixeira_Simples` (`0.92m`) e `Urbano_Lixeira_Seletiva` (`0.94m`).
  - **Pets / Cães (`pets` — 9 modelos):** `Cao_Pequeno_*`, `Cao_Medio_*` e `Cao_Grande_*` nas poses **Sentado**, **Deitado** e **Correndo**.
  - **Varanda & Jantar (`varanda` — 8 novos modelos):** `Varanda_Mesa_Redonda_4L`, `Varanda_Mesa_Quadrada_3L`, `Varanda_Mesa_Quadrada_4L`, `Varanda_Mesa_Retangular_6L`, `Varanda_Mesa_Jantar_5L`, `Varanda_Mesa_Jantar_8L`, `Varanda_Namoradeira_Sunbed` e `Varanda_Ombrelone_Quadrado`.
- [Adicionado]: Grade 2×4 de abas principais no `flow_ai_scale_dialog.py` com as novas categorias **Árvores**, **Urbano** e **Pets** (PT / EN / ES).

## [1.22.2] - 2026-11-24
- [Modificado]: Renomeado o botão e textos do catálogo de `Scales Catalog` / `Catálogo de Escalas` para **Asset Catalog** / **Catálogo de Assets** (`flow_ai_hub_window.py` e `flow_ai_scale_dialog.py`), com contador atualizado para `50` placeholders.

## [1.22.1] - 2026-11-24
- [Corrigido]: Alinhamento dos encostos da espreguiçadeira (`Varanda_Espreguicadeira`) e das almofadas de encosto dos sofás/poltrona (`Varanda_Poltrona`, `Varanda_Sofa_2L`, `Varanda_Sofa_L`).
- [Modificado]: Vasos atualizados com material Multi/Sub-Object (vaso cinza ID 1 + planta verde ID 2) e thumbnails renderizadas com diferenciação cinza/verde.
- [Adicionado]: 3 novos vasos com formatos de palmeiras e bananeira (`Vaso_Palmeira_Leque`, `Vaso_Palmeira_Areca`, `Vaso_Bananeira`), totalizando 50 placeholders no catálogo.

## [1.22.0] - 2026-11-24
- [Adicionado]: **14 novos placeholders low-poly** para **Placeholders de Composição** (`assets/scales/*.max` + thumbnails transparentes `assets/scales/Renders_Transparente/*.png`):
  - **Vasos (6 tamanhos/formatos):** `Vaso_Mesa_Pequeno` (`0.25m`), `Vaso_Cilindrico_Medio` (`0.66m`), `Vaso_Jardineira_Retangular` (`0.90m`), `Vaso_Conico_Alto` (`1.10m`), `Vaso_Bojudo_Grande` (`1.38m`) e `Vaso_Arvore_Pequena` (`2.06m`).
  - **Mobiliário de Varanda (8 peças):** `Varanda_Mesa_Centro` (`0.38m`), `Varanda_Espreguicadeira` (`0.66m`), `Varanda_Sofa_2L` (`0.79m`), `Varanda_Sofa_L` (`0.81m`), `Varanda_Poltrona` (`0.82m`), `Varanda_Mesa_Bistro_Conj` (`0.82m`), `Varanda_Poltrona_Suspensa` (`1.88m`) e `Varanda_Ombrelone` (`2.46m`).
- [Adicionado]: Novas abas principais **Vasos** (`Planters` / `Macetas`) e **Varanda** (`Balcony` / `Terraza`) no catálogo `flow_ai_scale_dialog.py` e registro completo em `flow_ai_scale_manager.py` (PT / EN / ES).

## [1.21.8] - 2026-11-24
- [Modificado]: Redesign completo da Seção `06` para **Composition Placeholders** (`Placeholders de Composição` em PT / `Placeholders de Composición` em ES):
  - Botão `Catálogo de Escalas (33)` promovido para CTA principal sólido em Pink `#3FB8AF` (`PrimaryBtn`), eliminando a competição visual com os botões de piso.
  - Botões `Escolher Piso` e `Usar Selecionado` compactados lado a lado em uma única linha neutra.
  - Dica de Drag & Drop convertida em micro-texto discreto (`TipLabel`) abaixo de `ATALHOS MAIS USADOS`, sem aparência de botão.
  - Grade 2×2 de atalhos atualizada para cobrir todas as categorias principais: **Homem em Pé** (`1.79m`), **Sedan Executivo** (`4.85m`), **Homem c/ Laptop** (`1.30m`) e **Ciclista** (`1.65m`), com ajuste de espaçamento interno nos `QuickScaleCard`.
- [Adicionado]: Catálogo (`flow_ai_scale_dialog.py`) dividido em abas principais (**Todos / Pessoas / Veículos**), com sub-filtros de Pessoas (`Homens`, `Mulheres`, `Sentados`, `Atividades`) exibidos dinamicamente e estrutura preparada para futuras categorias de sacada (plantas/mobiliário).

## [1.21.7] - 2026-11-24
- [Adicionado]: Persistência do estado do `Auto-Close Tabs` (`auto_close_tabs`) no arquivo de configuração do usuário (`load_user_config` / `save_user_config`), preservando a preferência entre sessões do 3ds Max.
- [Limpeza]: Remoção de 14 chaves legadas sem uso em `TRANSLATIONS` (42 linhas nos 3 idiomas) e remoção dos blocos mortos `btn_pre_*` em `retranslate_ui()`.

## [1.21.6] - 2026-11-24
- [Corrigido]: Corte de texto no controle `Auto-Close Tabs` no rodapé (`PillToggle`): ajustados `sizeHint()` (calculando exatamente com `Segoe UI` 9pt Bold), `minimumSizeHint()`, `QSizePolicy.Minimum` e `updateGeometry()` no `setText()`, impedindo que o rótulo seja truncado em `Auto-Close Ta`.
- [Corrigido]: Chave de tooltip ausente (`tip_auto_close_tabs` -> `tip_auto_close`) na inicialização do `PillToggle` e chave `st_autogrid_armed` adicionada em PT/EN/ES.
- [Adicionado]: Cobertura completa de tooltips multilíngues (PT / EN / ES) para todos os 19 campos de entrada/spinboxes/combos sem tooltip no Hub (`txt_cam_name`, `spn_cg_x`, `spn_cg_y`, `txt_bg_path`, spinboxes de FloorGenerator, `txt_ms_suffixes`, controles de LED, `spn_floor_z`, `txt_capture_dir`, `txt_active_preset`), cabeçalhos de seção (`AccordionSection` usando `tip_accordion_toggle`), e controles do Catálogo de Escalas (`flow_ai_scale_dialog.py`).

## [1.21.5] - 2026-11-24
- [Corrigido]: Criação Automática e Exibição Imediata do Botão/Ícone na Toolbar do 3ds Max: resolução da falha onde o botão do Flow AI Tools não surgia na barra de ferramentas após a instalação. O instalador (`Instalar_Flow_AI_Tools.ms`) gravava a entrada no XML do `.cuix`, mas o 3ds Max em execução mantinha a barra em cache de memória e sobrepunha o arquivo ao fechar sem recarregar. Foi implementado o ciclo completo de recarregamento e salvamento via `cui.loadConfig (cui.getConfigFile())`, `cui.saveConfig()`, comutação dinâmica de workspace e re-inicialização do ColorMan com `colorman.registerIconFolder`.
- [Modificado]: Injeção Abrangente de CUIX Dinâmica (`flow_ai_cui_manager.py`): o gerenciador de CUI agora recebe o caminho exato do CUI ativo (`activeCui`) diretamente do 3ds Max e varre todos os arquivos de workspace do perfil (`Workspace1.cuix`, `Workspace1__usersave__.cuix`, `MaxStartUI.cuix`, etc.), garantindo que o botão seja inserido na Main Toolbar e que uma Window de toolbar dedicada `Flow AI Tools` seja criada para acesso via Customize > Toolbars.
- [Adicionado]: MacroScript Registrado em Dupla Categoria ("Flow Scripts" e "Flow Tools"): o macroscript oficial agora é registrado simultaneamente nas categorias `Flow Scripts` e `Flow Tools`, garantindo compatibilidade universal tanto com instalações avulsas quanto com a suíte `ES MaxTools`.


## [1.21.4] - 2026-11-23
- [Corrigido]: Resolução Definitiva da Instalação Drag-and-Drop do Pacote .mzp no 3ds Max: correção da diretiva `version` no arquivo `mzp.run`. A gramática nativa do parser C++ do 3ds Max exige estritamente um valor numérico puro (`version <number>`, ex: `1.0`). O uso inadvertido de strings SemVer com múltiplos pontos (ex: `1.21.2` ou `1.21.3`) e/ou presença de UTF-8 BOM causava erro interno silencioso de sintaxe durante o desempacotamento, fazendo com que `msZip.unloadPackage()` retornasse `false` e abortasse todo o processo de extração e execução do instalador.
- [Modificado]: Blindagem e Padronização Automática no Pipeline de Build (`build_flow_ai_tools_mzp.py`): o script de empacotamento agora gera programaticamente o arquivo `mzp.run` em ASCII puro garantindo `version 1.0` fixo para conformidade total com o 3ds Max, enquanto a versão SemVer de release é preservada no campo `description`, em `version.json`, nos scripts `.ms`/`.py` e no título da aplicação.
- [Otimizado]: Exclusão de Arquivos Temporários e Redução de Tamanho do MZP: exclusão de pastas de scratch, modelos raw (`novos_Previews_low poly`, `previews_meshy_veiculos`) e printscreens temporários de teste, otimizando o tamanho do instalador de ~73MB/29MB para uma distribuição limpa e ultrarrápida.


## [1.21.2] - 2026-11-23
- [Corrigido]: Sobrescrita Atômica das Miniaturas `Veiculo_*.png` no Catálogo: correção do fluxo de cópia onde a existência prévia dos arquivos de miniatura impedia a sobreposição pelos novos renders volumétricos de alta faixa dinâmica. Todas as 14 miniaturas `Veiculo_*.png` foram sincronizadas em todos os diretórios do workspace, pacote de release, instalação ENU do 3ds Max e pastas do Google Drive.

## [1.21.1] - 2026-11-23
- [Corrigido]: Calibração de Volume 3D e Eliminação de Seam de Luz em Veículos: correção definitiva da transição de iluminação no ônibus (eliminação do corte/divisão no meio através de softboxes retangulares contínuos de estúdio `shape: 1` com 2.2x o comprimento) e ampliação da faixa de contraste dinâmico em todos os 14 veículos com Key light direcional a 55°, Rim light de silhueta e Ambient Occlusion focado em 10cm (`CoronaAO`), revelando com profundidade e relevo as aletas de grade, vãos internos das caixas de roda e vincos de lataria.
- [Modificado]: Re-renderização e Re-exportação Total do Catálogo: todas as 14 miniaturas transparentes e arquivos .max individuais foram atualizados com o novo material volumétrico acetinado (`roughness: 0.30`) e setup automotivo de estúdio.

## [1.21.0] - 2026-11-23
- [Adicionado]: Nova Categoria Oficial de Veículos Low-Poly no Catálogo de Escalas (Scale & People/Vehicle Manager): integração de 14 novos modelos de veículos low-poly de alta fidelidade visual (~10k polígonos), cobrindo uma progressão contínua de escala por porte físico em ordem crescente (Scooter Elétrica com condutor 1.85m, Mini Cooper 3.86m, Compacto Hatch 4.05m, Porsche 911 Coupé 4.52m, Carro Elétrico EV Crossover 4.63m, Tesla Model 3 4.72m, Porsche Macan SUV 4.73m, BMW Z4 Conversível 4.75m, SUV Urbano Médio 4.75m, Sedan Executivo 4.85m, Pickup Cabine Dupla 5.35m, Van de Carga/Furgão 5.90m, Caminhão Urbano VUC 7.20m, Ônibus Urbano 12.50m).
- [Modificado]: Calibração Métrica Rigorosa e Equalização de Luminância/Clay: re-renderização completa do lote de 14 thumbnails transparentes em 256x256 com material oficial CoronaPhysicalMtl (baseColor: 205 205 205, roughness: 0.52) e rig de estúdio automotivo multi-softbox. A luminância média dos veículos foi equalizada de 94 RGB (escuro) para 175-180 RGB, alcançando paridade ótica perfeita com as figuras humanas existentes na interface do Hub.
- [Adicionado]: Filtro de Categoria "Veículos" ("Vehicles" / "Vehículos") e Suporte Trilíngue Completo: expansão do catálogo de 19 para 33 assets com chip seletor dedicado de categoria, busca instantânea e prefixos de nós inteligentes (`AI_Scale_...`) em Português, Inglês e Espanhol.
- [Adicionado]: Exportação dos Modelos Individuais .max: todos os 14 veículos salvos como arquivos .max autocontidos em `assets/scales/` com Pivots ancorados perfeitamente no piso (`Z = 0.0`) e coordenadas centralizadas em `[0, 0, 0]`.

## [1.20.1] - 2026-11-23
- [Adicionado]: Cobertura Universal de Tooltips Explicativos (Balões Informativos): auditoria abrangente em todos os botões de ação, botões de sub-abas, cabeçalhos de acordeom, botões de padrões de geometria (FloorGenerator), botões de rotação rápida (0°, 45°, 90°), botões de manipulação de materiais Multi-Sub, botões de alternância e geração de Viewport Shader, controles de spline e fitas de LEDs indiretos, botões de captura limpa e todos os checkboxes nativos.
- [Adicionado]: Suporte Trilingue Completo nos Tooltips (PT / EN / ES): inclusão de mais de 55 novas chaves de tradução no dicionário TRANSLATIONS garantindo que cada balão informativo seja apresentado com clareza técnica e atualizado dinamicamente em tempo real ao alternar entre Português, Inglês e Espanhol.
- [Corrigido]: Sincronização Dinâmica em 
etranslate_ui(): garantia de que nenhuma ação da interface perca seu tooltip ao recarregar a linguagem ou ao instanciar os componentes.

## [1.20.0] - 2026-11-23
- [Modificado]: Reordenação do Fluxo de Abas do Hub conforme o Manual Oficial de Produção: reorganização da ordem sequencial dos 7 módulos do accordion para espelhar perfeitamente o fluxo operacional de trabalho e preparo de imagem para Inteligência Artificial (1. Câmera & Formato -> 2. Guias de Composição -> 3. Backdrop 2D -> 4. Viewport Shader -> 5. Luz Indireta (LEDs) -> 6. Escala Humana -> 7. Captura Limpa).
- [Modificado]: Atualização dos Rótulos e Numeração dos Módulos: padronização visual com prefixos de numeração de dois dígitos (01 a 07) e títulos consistentes nos idiomas Português, Inglês e Espanhol ("Câmera & Formato", "Guias de Composição", "Backdrop 2D", "Viewport Shader", "Luz Indireta (LEDs)", "Escala Humana", "Captura Limpa").
- [Modificado]: Reestruturação Atômica da Função `retranslate_ui()`: sincronização da ordem de tradução e recarga de títulos e tooltips rigorosamente na nova sequência de 01 a 07.

## [1.19.0] - 2026-11-19
- [Corrigido]: Seleção e Geração de Padrões do FloorGenerator (Piso 3D): correção definitiva do mapeamento da propriedade `FloorPattern` do plugin FloorGenerator 2.x (CG-Source). Substituição dos índices inteiros sequenciais (0..4) pela enumeração oficial em bitmask (`2: Standard / Régua / Quadrado`, `4: Herringbone / Espinha`, `8: Chevron`, `16: Basket Weave / Trançado`, `32: Hexagon / Hexagonal`). Elimina a falha em que clicar nos presets de Espinha, Chevron, Trançado e Hexagonal deixava o modificador em branco ou em padrão incorreto. Adicionados também ajustes paramétricos automáticos de ângulo e subdivisões (`ChevronAngle = 45.0`, `HerringboneParallels = 1`, `BasketWeaveSubBoards = 3`).
- [Adicionado]: Botão Estratégico de Captura Rápida (`QuickCaptureBtn`): novo botão de ação imediata `[📸 Capturar]` integrado no topo da interface (Linha 2 do Cabeçalho / *Header Frame*), posicionado ao lado dos seletores de idioma e botão de tema. Permite disparar a captura limpa da viewport ativa com 1 clique diretamente pelo cabeçalho permanente, sem necessidade de navegar até a Seção 02 ou abrir abas, inclusive quando o Hub está recolhido (`▲`).
- [Modificado]: Pasta de Destino Padrão da Captura de Viewport (`get_default_capture_output_dir`): agora direciona as capturas por padrão estritamente para a mesma pasta onde o arquivo `.max` ativo está salvo (`rt.maxFilePath`), sem criação de subpastas redundantes, sincronizando dinamicamente com o arquivo de cena em tempo real e mantendo fallback seguro para Desktop se o arquivo ainda não tiver sido salvo.
- [Modificado]: Renomeação de Backdrop 3D para 2D: atualização global de toda a interface, abas do accordion, rótulos e dicionários de tradução (PT/EN/ES) de "Backdrop 3D" para "Backdrop 2D" / "2D Backdrop".

## [1.18.10] - 2026-11-18
- [Adicionado]: Arquitetura Modular de Rig Multicor por Guia Ativa: cada guia de composição ativada no Hub agora possui seu próprio sub-rig independente (`_Flow_Rig_SafeFrame_`, `_Flow_Rig_thirds_`, `_Flow_Rig_diagonals_`, `_Flow_Rig_golden_`, `_Flow_Rig_cross_`, `_Flow_Rig_triangle_`, `_Flow_Rig_diagthirds_`, `_Flow_Rig_custom_`, `_Flow_Rig_spiral_`), cada um renderizando com sua respectiva cor exclusiva de swatch (`wirecolor`).
- [Corrigido]: Coexistência Simultânea de Múltiplas Guias na Viewport: elimina a falha onde a ativação de uma segunda guia (ex: Regra dos Terços + Espiral Áurea, ou Terços + Center Cross) forçava todas as splines a compartilharem a mesma cor ou parecia desativar a guia anterior na viewport enquanto continuava marcada na ferramenta. Agora múltiplos overlays coexistem e permanecem perfeitamente visíveis ao mesmo tempo, cada um com sua cor distinta e nítida.
- [Corrigido]: Sincronização Dinâmica e Adaptação Automática ao Safe Frame em Mudanças de Aspecto e Resolução (Aba 01): ao alternar câmeras na lista da cena (`cam_list`), selecionar presets de aspecto (16:9, 1:1, 9:16, etc.) ou ajustar resolução (W/H), o 3ds Max agora atualiza imediatamente a resolução de renderização (`_apply_render_resolution_live()`), sincroniza o Safe Frame e reconstrói as guias de composição adaptando-as rigorosamente às dimensões e proporções da nova câmera selecionada.
- [Adicionado]: Callback de Alteração de Parâmetros de Render (`#renderParamsChanged`): monitoramento contínuo em tempo real de alterações na resolução de renderização do 3ds Max, garantindo que as guias ativas se adaptem instantaneamente a qualquer modificação de aspecto na cena.
- [Corrigido]: Alinhamento Centralizado e Adaptativo ao Safe Frame em Câmeras com Tilt/Shift (`verticalShift` / `horizontalShift`): correção da fórmula vetorial de compensação óptica de lente (`centerX = hShift * filmW * scale`, `centerY = -vShift * filmW * scale`). Elimina o deslocamento vertical errôneo em que os rulers saíam do enquadramento e deixavam gaps ao utilizar câmeras arquiteturais com correção de verticais (ex: Corona Camera com `verticalShift = 0.06`). Os rulers permanecem agora 100% centralizados e rigorosamente delimitados pelas bordas do Safe Frame em qualquer câmera da cena.
- [Adicionado]: Detecção e Reconstrução Instantânea por Assinatura de Estado (`getRigSignature`): monitoramento atômico de nome de câmera, aspect ratio, distância focal (`focalLength`), campo de visão (`fov`), `verticalShift` e modos de guias ativos. Ao alternar entre câmeras com parâmetros diferentes ou alterar resoluções, o Rig se adapta e se reconstrói instantaneamente de forma transparente e perfeita.

## [1.18.8] - 2026-11-18
- [Corrigido]: Reformulação Matemática Completa da Espiral Áurea (Fibonacci Spiral / Spira Mirabilis): substituição definitiva do algoritmo legado de arcos desconectados por uma curva contínua e suave de alta precisão (spline contínua de 128 nós) com $C^1$ continuidade (continuidade posicional e tangencial perfeita). Elimina as curvas quebradas, desconexas e invertidas que cortavam a viewport.
- [Corrigido]: Grid de Proporção Áurea e Sub-quadrados Canônicos: renderização perfeita da caixa dourada limitante e das subdivisões de Fibonacci proporcionais ao Safe Frame em ambos os modos (3D Camera Rig e 2D Nitrous Viewport Overlay), com suporte completo a rotação de 4 modos (`spiral_mode` 0 a 3: botões de rotação de orientação), zoom (`spiral_zoom`) e deslocamentos (`spiral_shift_x`, `spiral_shift_y`).
- [Modificado]: Limpeza de Rigs e Objetos Temporários de Teste: remoção completa de nós residuais e garantia de que apenas a geometria ativa do rig oficial pertença à camada `_Flow_COMP_GUIDES_`.

## [1.18.7] - 2026-11-18
- [Corrigido]: Compatibilidade com Câmeras com Near Clipping (`clippingNear` / `nearclip`): cálculo dinâmico da profundidade do Rig Vetorial de Câmera (`D = amax 150.0 (nearVal + 50.0)`). Elimina a falha onde câmeras com corte próximo configurado (ex: Corona Camera com `clippingNear = 70.5 cm`) cortavam a geometria do Rig posicionado a 50 cm, garantindo que as guias permaneçam sempre visíveis e alinhadas ao Safe Frame em qualquer câmera da cena ao clicar em Travar / Locked.

## [1.18.6] - 2026-11-18
- [Corrigido]: Persistência Absoluta na Viewport Travada ao Clicar/Trabalhar em Outras Viewports: superação definitiva da limitação do Direct3D/Nitrous (que limpa overlays temporários 2D ao mudar a viewport ativa). Ao travar a viewport de câmera (ex: `VP 1`), as guias de composição agora utilizam um Rig Vetorial de Câmera proporcional calibrado (`D = 50.0 cm`), com `showFrozenInGray = false` para preservação das cores vivas e alinhamento sub-pixel ao Safe Frame com compensação total de Tilt/Shift (`verticalShift`, `horizontalShift`, `sensorWidth`).
- [Corrigido]: Guias 100% Permanentes na Câmera: ao clicar na Viewport 2 (Top View) ou em qualquer outra viewport para modelar, mover iluminação ou selecionar objetos, os helpers de composição permanecem permanentemente visíveis e nítidos na Viewport 1, sem nunca apagarem ou piscarem.
- [Modificado]: Limpeza Automática em Salvamentos de Arquivo: ouvintes de eventos de cena (`#filePreSave`, `#filePostSave`, `#systemPostReset`) garantem que o rig seja removido temporariamente durante o salvamento para que o arquivo `.max` permaneça 100% limpo e sem nós extras, sendo restaurado instantaneamente após salvar.
- [Modificado]: Top View Limpa: projeção perpendicular e compacta da spline de câmera impede que linhas de guias cruzem ou interfiram nas vistas ortogonais de trabalho.

## [1.18.5] - 2026-11-18
- [Corrigido]: Persistência de Guias ao Travar Viewport: eliminação definitiva do rig 3D experimental e restauração do pipeline nativo do Nitrous Graphics Window (`gw.wPolyline`), garantindo que ao clicar em "Travar" (ou selecionar `VP 1`..`VP 4` / `Auto`) as guias de composição continuem 100% visíveis, nítidas e travadas exclusivamente na viewport selecionada sem sumirem.
- [Corrigido]: Redraw Atômico e Não-Invasivo (`redrawTargetView`): sincronização direcionada da viewport alvo com restauração instantânea do foco original (`switchView:true`), garantindo a renderização imediata das guias de composição sem roubar o foco ativo do usuário.
- [Modificado]: Limpeza de Rigs e Camadas Residuais: exclusão e desativação de qualquer rig procedural residual `_Flow_CompGuides_Rig_` e da layer `_Flow_COMP_GUIDES_`, mantendo a cena 100% limpa e compatível com todos os modos de sombreamento (Shaded, Realistic, Wireframe).
- [Corrigido]: Sincronização de Estado e Rótulo do Botão de Travar: alinhamento dos textos dinâmicos do botão de trava (`Travado` / `Travar`, `Locked` / `Lock`, `Bloqueado` / `Bloquear`) de acordo com o estado do botão e o seletor de viewport.

## [1.18.4] - 2026-11-18
- [Corrigido]: Alinhamento Sub-pixel ao Safe Frame com Tilt/Shift (Corona Camera & Standard): reformulação matemática dos eixos locais e frustum do Rig 3D na câmera. A compensação de `verticalShift` e `horizontalShift` agora utiliza o referencial da largura do sensor (`sensorWidth`), ajustando as coordenadas de forma exata e eliminando desvios verticais em câmeras com correção de perspectiva vertical.
- [Modificado]: Dimensão Ultra-compacta do Rig (`D = 0.5 cm`): o rig 3D agora é construído a 5 milímetros da lente da câmera (apenas 7.5mm de largura total). Na visão de Topo e demais viewports de trabalho, o rig fica praticamente imperceptível sobre o ícone da lente da câmera, eliminando linhas estendidas indesejadas na Top View.
- [Adicionado]: Gerenciamento Automático por Eventos de Cena (`SceneCallbacks`): adição de ouvintes automáticos para `#filePostOpen`, `#systemPostReset`, `#filePostSave`, `#filePreSave` e `#viewportChange`. O rig 3D agora é restaurado e sincronizado de forma transparente ao abrir cenas ou alternar câmeras, e removido antes de salvar arquivos para manter os arquivos `.max` 100% limpos e livres de nós indesejados.

## [1.18.3] - 2026-11-18
- [Adicionado]: Motor Híbrido de Rig Procedural 3D para Comp Guides (`_Flow_CompGuides_Rig_`): arquitetura que supera a limitação inerente da API de viewport do 3ds Max/Nitrous (`gw.wPolyline`), onde buffers de viewport inativa são limpos pelo DirectX ao perder o foco. Ao travar em uma câmera, o Hub agora gera um helper spline vetorial procedimental no espaço da câmera, perfeitamente alinhado ao Safe Frame até o nível do pixel.
- [Corrigido]: Persistência 100% Contínua nas Câmeras: as guias de composição agora permanecem **permanentemente visíveis e fixas** na viewport de câmera selecionada (ex: VP 1), mesmo ao clicar, navegar, selecionar objetos, mover iluminação ou modelar livremente nas viewports de trabalho secundárias (Top, Front, Perspective).
- [Modificado]: Gerenciamento seguro do Rig: o objeto do Rig é automaticamente congelado (`freeze`), travado contra transformações (`setTransformLockFlags #all`) e marcado como não-renderizável (`renderable = false`), garantindo que nunca seja acidentalmente selecionado ou renderizado em nenhum motor (Corona, V-Ray, Arnold, Scanline, FStorm).
- [Modificado]: Limpeza e sincronização atômica: as ações de Ocultar/Desocultar, Limpar Tudo e troca de câmera no Hub atualizam ou removem o rig instantaneamente sem deixar rastros na cena.

## [1.18.2] - 2026-11-17
- [Adicionado]: Seletor Dedicado de Viewport Travada (`cmb_lock_viewport`): dropdown integrado ao lado do botão Travar com opções explícitas (`Auto`, `VP 1`, `VP 2`, `VP 3`, `VP 4`), permitindo ao usuário definir exatamente qual viewport manterá os Comp Helpers permanentemente ativos.
- [Corrigido]: Persistência Absoluta das Guias de Composição: eliminação do recálculo dinâmico que mudava a viewport alvo ao clicar nas viewports de trabalho. A viewport selecionada (ex: VP 1) mantém as guias 100% visíveis e ativas continuamente, enquanto todas as demais viewports permanecem estritamente limpas e sem guias.
- [Corrigido]: Desativação do callback concorrente de `#activeViewportChanged` que entrava em conflito com o pipeline Direct3D/Nitrous durante cliques e manipulações do mouse.
- [Modificado]: Sincronização atômica do redraw de viewport (`setLockedViewport` e `redrawTargetView`), garantindo ciclo de atualização fluido sem perdas de foco ou flickering.
- [Corrigido]: Persistência Contínua dos Comp Helpers na Viewport Travada: correção do ciclo de renderização e checagem de viewport (`shouldDrawInViewport`), eliminando o bug em que o clique em uma viewport secundária (Top, Front, Left) fazia as guias de composição desaparecerem da viewport principal de câmera.
- [Adicionado]: Listener automático de foco `#activeViewportChanged` (`onActiveViewportChanged`): restaura e redesenha atopicamente o buffer da viewport travada sem roubar o foco do usuário, mantendo as guias sempre desenhadas e ativas na câmera mesmo durante manipulação e navegação livre nas demais viewports.
- [Corrigido]: Redraw direcionado em `redrawTargetView()`: sincronização limpa do buffer Nitrous na viewport alvo sem disparar redraw global reverso que apagava os traçados gráficos.

## [1.18.0] - 2026-11-17
- [Adicionado]: Travamento Dinâmico na Viewport Principal de Render (`lock_to_render_view`): as guias de composição (Comp Helpers) agora ficam travadas na viewport configurada ou bloqueada no Render Setup (`rendViewIndex` / `not rendUseActiveView`), ou na viewport de câmera ativa, impedindo que as guias apareçam de forma indesejada em vistas ortogonais (Top/Front/Left) ou pulem entre viewports ao alternar o foco da cena.
- [Adicionado]: Opção Inteligente de Ocultar / Desocultar Guias Selecionadas (`[Ocultar] / [Desocultar]`): novo botão de visibilidade na Seção 04 que memoriza exatamente o conjunto de guias ativas no momento, ocultando-as na viewport com 1 clique e restaurando estritamente aquelas que estavam selecionadas sem perda de configuração.
- [Adicionado]: Novo botão comutável `[Travar Viewport]` na Seção 04 com ícone dedicado e sincronização atômica de redraw com a viewport alvo.
- [Modificado]: Reorganização da Seção 01: reposicionamento do botão `Atualizar Câmeras` para logo abaixo da lista de câmeras da cena (`cam_list`), proporcionando ergonomia e acesso imediato.
- [Modificado]: Altura adaptativa dinâmica no quadro de câmeras (`cam_list`): a caixa de listagem agora expande verticalmente de forma suave conforme novas câmeras são adicionadas à cena (de 55px até 220px), mantendo a rolagem fluida para cenas complexas.
- [Adicionado]: Novos ícones oficiais vetoriais e PNGs multirresolução (24, 32, 64px) nas variantes `white`, `pink` e `dualtone`: `btn_hide_guides` e `btn_lock_viewport`.


## [1.17.4] - 2026-11-15
- [Corrigido]: Alinhamento e projeção espacial de superfícies verticais (Paredes/Forros): correção do sistema de coordenadas do MaxScript (`in coordsys local polyop.setVert` com transformação atômica prévia `transform = wallTM`), eliminando a dupla translação que deslocava o FloorGenerator para longe da parede original e garantindo encaixe milimétrico (`0.00006` cm de desvio) na face selecionada.


## [1.17.3] - 2026-11-15
- [Corrigido]: Ordenação de profundidade no Raycast (`intersectRayScene`): o motor agora classifica todos os nós atingidos pela menor distância à câmera (`distance r.pos h[2].pos`), garantindo que a face visível em primeiro plano seja sempre a selecionada (eliminando a seleção indesejada de paredes ou objetos em segundo plano).
- [Corrigido]: Detecção exata de polígono via `intersectRayEx`: substituição da busca aproximada por centros de face por interseção baricêntrica direta no snapshot mesh (`getFace` -> `polyop.getFacesUsingVert`), identificando com 100% de precisão matemática o polígono exato atingido pelo cursor.
- [Adicionado]: Mira de Alvo Interativa em Tempo Real (`[PICK_RETICLE]`): inclusão de retículo tridimensional Teal oficial (`#3FB8AF`) que desliza sobre as superfícies da viewport no evento `#mouseMove`, alinhando-se instantaneamente à normal da face sob o cursor para fornecer confirmação visual clara antes do clique.


## [1.17.2] - 2026-11-15
- [Corrigido]: Resolução de erro de compilação em escopo de closure no MaxScript (`No outer local variable references permitted here: patIdx`): os parâmetros da ferramenta interativa foram desacoplados em um array de sessão global (`flowHub_CurrentPickFloorParams`), permitindo que a função `flowHub_interactivePickFloor` compile e execute o callback `mouseTrack` com 100% de confiabilidade.
- [Modificado]: Alinhamento visual da pílula de seleção `[ Piso (+Z) ] [ Parede ]`: adoção da classe `.SubTabPillBtn` sobre `#SubTabContainer`, tornando sua estética (altura, raio de 10px, fundo transparente e indicador rosa ativo) perfeitamente idêntica às sub-abas superiores (`[ Piso 3D ] [ Multi-Sub ] [ Shader VP ]`).


## [1.17.1] - 2026-11-15
- [Corrigido]: Resolução de exceção MaxScript no modo interativo Pick Face (`convertToPoly tempPoly` -> `convertTo tempPoly Editable_Poly` em `flow_ai_max_bridge.py`), permitindo selecionar com sucesso faces de Editable Poly, Edit Mesh ou modificadores em stack.
- [Modificado]: Compactação e simplificação de botões na Seção 05 (Piso 3D):
  - Botão principal de captura abreviado para `PICK FACE & GERAR`, eliminando quebra de layout e overflow no card.
  - Pílula de seleção simplificada para `[ Piso (+Z) ] [ Parede ]`, cabendo perfeitamente na largura do painel.
  - Botões de direção predefinida ajustados para valores numéricos puros (`0`, `45`, `90`) sem o símbolo `°`, posicionados colados à caixa de rotação personalizada.
- [Removido]: Botão redundante `Desenhar Plano na Parede (AutoGrid)`, mantendo a interface enxuta e focada na seleção interativa de alta precisão.


## [1.17.0] - 2026-11-15
- [Adicionado]: Captura Interativa 1-Clique na Viewport (`SELECIONAR FACE DO OBJETO (PICK & GERAR)`): idêntico ao fluxo da ferramenta de iluminação, permite ao usuário clicar diretamente em qualquer face de objeto (parede, forro, testeira, viga ou piso) na viewport do 3ds Max.
- [Adicionado]: Agrupamento Automático 'By Angle 45°' (Flood Fill): a partir da face clicada, o motor percorre instantaneamente todas as faces contíguas adjacentes com variação angular até 45°, selecionando com exatidão a fachada inteira ou testeira do forro.
- [Adicionado]: Detach Automático como Cópia: a superfície agrupada é duplicada e isolada como uma geometria independente, soldando vértices entre as subdivisões e mantendo o objeto original intacto (ou ocultando-o se a opção estiver ativa).
- [Adicionado]: Reorientação Automática e Aplicação Imediata do FloorGenerator: identifica se o alvo é vertical ou horizontal, ajusta a matriz planar e aplica os parâmetros calibrados (dimensões, padrão, extrusão, chanfro e Multi-Sub) em uma única operação instantânea.

## [1.16.0] - 2026-11-15
- [Adicionado]: Controle Segmentado em Pílula de Alvo de Superfície na Seção 05 (Piso 3D): `[ Piso (Faces +Z) ] [ AutoGrid (Parede Coplanar) ]`, permitindo ao usuário alternar com 1 clique entre piso horizontal clássico e revestimento de parede coplanar.
- [Adicionado]: Algoritmo de Agrupamento Coplanar na Parede: no modo `AutoGrid (Parede Coplanar)`, o motor identifica todas as faces coplanares pertencentes ao mesmo plano e eixo da parede (tolerância angular < 1° e distância planar < 0.5 cm), unificando perfeitamente paredes com múltiplas divisões (linhas de arestas, cuts, conectores de esquadrias e painéis contíguos) em uma única superfície contínua.
- [Adicionado]: Ferramenta de Desenho AutoGrid integrada: inclusão do botão 'Desenhar Plano na Parede (AutoGrid)' (`btn_draw_autogrid`) que aciona interativamente a ferramenta de criação de Plano com AutoGrid ativo no 3ds Max, permitindo clicar e arrastar um retângulo livremente sobre qualquer parede na viewport.
- [Adicionado]: Compatibilidade nativa com primitivas `Plane` criadas com AutoGrid, aplicando o FloorGenerator diretamente sobre a geometria sem quebrar seus eixos e orientações locais originais.
- [Adicionado]: Novos ícones vetoriais técnicos oficiais nas três variantes (`dualtone`, `pink`, `white` e PNGs multirresolução 24, 32 e 64px): `btn_mode_floor_z` (plano horizontal com vetor normal +Z) e `btn_mode_wall_autogrid` (parede com subdivisões coplanares e cursor de AutoGrid).

## [1.15.0] - 2026-11-15
- [Adicionado]: Detecção Inteligente de Paredes no FloorGenerator (Pisos e Painéis de Parede / Ripados): o botão 'GERAR FLOOR' agora identifica automaticamente se a seleção se refere a um piso horizontal (+Z) ou a uma parede vertical.
- [Adicionado]: Suporte a seleção por Sub-Objeto (Faces/Polígonos em Editable Poly e Edit Mesh): quando faces de parede são selecionadas pelo usuário, o motor isola exclusivamente essas faces e calcula a matriz de orientação ortogonal no plano da parede.
- [Adicionado]: Detecção automática no nível de Objeto: caso o usuário selecione uma geometria inteira (ex: Box ou Plane posicionado como parede), o algoritmo compara as áreas superficiais e identifica a face vertical principal voltada para a câmera do viewport ativo, agrupando polígonos coplanares adjacentes.
- [Adicionado]: Reorientação geométrica planar em paredes: cálculo automático dos eixos ortogonais `wallRight` (largura horizontal da régua), `wallUp` (altura vertical da parede) e `wallNorm` (vetor normal externo para extrusão no ambiente), projetando os vértices no plano XY local (`Z=0`) para o FloorGenerator trabalhar em superfícies verticais com espessura para fora da parede.
- [Modificado]: Feedback de status e tooltips dinâmicos na interface, informando claramente a criação de 'Revestimento de Parede' ou 'Piso' e suprimindo o banner de desnível quando se tratar de paredes verticais.

## [1.14.1] - 2026-11-15
- [Modificado]: Seção 05 (Materiais / Piso 3D): Opção 'Ocultar piso original' (`chk_floor_hide_orig`) desabilitada por padrão (`setChecked(False)` e `hideOrig:false`), mantendo a laje/piso base visível sob o FloorGenerator para atuar como contrapiso/rejunte e eliminar vazamentos de luz (light leaks) através das frestas entre as peças.

## [1.14.0] - 2026-11-15
- [Adicionado]: Botão 'Verificar Atualizações' no topo do Hub (`.TopIconBtn`) com ícone oficial flat dual-tone (`btn_check_updates`), caixa de diálogo de confirmação prévia sobre navegação para link externo e redirecionamento seguro para a pasta oficial de instaladores e novas versões no Google Drive.
- [Modificado]: Tradução na aba de Materiais (Floor): parâmetro 'Bisel' traduzido para 'Chanfro' (`Chanfro (cm):` e checkbox `Chanfro:`) em português, tornando o termo intuitivo e padronizado com o vocabulário técnico de arquitetura.
- [Modificado]: Seção 06 (Iluminação & LEDs): O botão de captura por face foi desacoplado da geração imediata e renomeado para 'Selecionar Face do Objeto (Pick)', permitindo capturar o contorno da face, visualizar a prévia em tempo real (Live Preview), calibrar parâmetros (Ângulo, Alcance, Offset Z e Perfil) e finalizar no botão 'GERAR VIEWPORT LED'.
- [Corrigido]: Ícone do botão de seleção de face padronizado com o design system do Hub (`btn_pick_face`), substituindo o emoji e ícone genérico anterior por um ícone vetorial flat dualtone (cubo isométrico com face selecionada em Teal `#3FB8AF` e cursor de seleção).
- [Corrigido]: Resolução de colisão de nomes de splines extraídas no motor MaxScript (`flow_ai_max_bridge.py`), adotando `uniqueName` para todas as splines de faces, arestas e seções, corrigindo o bug onde trabalhar em outra face do mesmo objeto mantinha a spline antiga.
- [Adicionado]: Reset atômico do processo de LED após a finalização ('GERAR VIEWPORT LED') e inclusão do botão de ação 'Novo LED' (`btn_new_led`), permitindo iniciar imediatamente novos processos em outras splines ou faces sem travar na seleção anterior.
- [Corrigido]: Seção 07 (Pessoas & Escala): Ícone do botão 'Catálogo de Pessoas (19) ↗' padronizado com o design system do Hub, substituindo o emoji de texto pelo ícone vetorial oficial `btn_catalog_people` em dualtone, pink e white.

## [1.13.0] - 2026-11-15
- [Removido]: Seção 08 ('Prompt & Metadados') descontinuada e removida da interface principal do HUB, eliminando a geração offline de prompts que dependia de templates estáticos.
- [Modificado]: Limpeza do sistema de tradução (PT / EN / ES), eventos de UI e callbacks associados ao assistente de prompt.

## [1.12.1] - 2026-11-15
- [Corrigido]: Ícone técnico de piso 'Espinha de peixe' (`fp_herringbone`) completamente redesenhado com a geometria autêntica de espinha a 45° (peças retangulares a 90° com encaixe lateral-topo em escadinha), eliminando a confusão visual com Chevron conforme referência técnica enviada.
- [Corrigido]: Ícone técnico de piso 'Hexagonal' (`fp_hexagon`) reformulado como colmeia regular fechada (pointy-topped) com linhas de rejunte contínuas e compartilhadas, eliminando o aspecto desconexo anterior.
- [Adicionado]: Renderização e exportação de SVGs nítidos e bitmaps multirresolução (24x24, 32x32 e 64x64 px) nas três variantes de estilo do hub: `dualtone` (Branco + Teal `#3FB8AF`), `white` (Branco puro `#FFFFFF` em repouso) e `pink` (Teal vibrante `#3FB8AF` selecionado).
- [Modificado]: Sincronização atômica dos assets gráficos para o diretório de instalação ativa no Autodesk 3ds Max 2024 (`ENU\scripts\Flow_AI_Tools\icons\buttons_flat\`).

## [1.12.0] - 2026-11-15
- [Modificado]: Reestruturação completa do sistema de bordas e botões no QSS (`flow_ai_styles.py`), substituindo `border-radius: 999px` por raios calculados proporcionalmente à altura de cada componente (`border-radius = height / 2`), corrigindo a renderização no Qt/PySide onde botões ficavam 100% quadrados.
- [Adicionado]: Badges oficiais de exibição de versão (`v1.12.0`) posicionadas estrategicamente no Topo (Header junto ao branding `FLOW AI TOOLS`) e no Rodapé (Footer ao lado do switch `Auto-Close Tabs`).
- [Modificado]: Botões de Ação Primária (`#PrimaryBtn`) calibrados em 28px de altura com raio de 14px em formato pílula perfeito (`GERAR FLOOR`, `CAPTURAR VIEWPORT`, `GERAR VIEWPORT LED`, etc.).
- [Modificado]: Botões Secundários (`#AccentGhostBtn` e `QPushButton` genéricos) calibrados com cantos arredondados e pílulas autênticas (raio de 11px a 12px).
- [Modificado]: Chips de preset de proporção (`#AspectPresetBtn`) e modos (`#ModePillBtn`) padronizados em formato cápsula/pílula.
- [Modificado]: Barra de navegação de sub-abas de materiais (`#SubTabContainer` e `#SubTabPillBtn`) convertida em controle segmentado em pílula integrado e responsivo aos temas Dark e Light.
- [Corrigido]: Botões de swatch de cor (`#ColorSwatchBtn`) e botões circulares do cabeçalho (`.TopIconBtn`) corrigidos de quadrados para círculos perfeitos (`border-radius: 6px` e `9px`).
- [Modificado]: Cabeçalhos do acordeão (`#AccordionHeader`) refinados com cantos arredondados de 6px para um visual de cartões modernos menos rígido.

## [1.11.0] - 2026-11-15
- [Adicionado]: Arquitetura de Sub-Abas Internas (Proposta A) na Seção `05 MATERIAIS` com navegação segmentada em pílulas (`[ Piso 3D ] [ Multi-Sub ] [ Shader VP ]`), compactando a altura da janela para ~260px e eliminando a rolagem vertical.
- [Adicionado]: Seletor visual de padrões de piso no FloorGenerator em Grid 3x2 com 6 botões técnicos (`QToolButton`) exibindo o desenho vetorial de cada corte/padronagem (`Régua`, `Quadrado`, `Espinha`, `Chevron`, `Trançado`, `Hexagonal`) na paleta oficial Branco e Teal (`#3FB8AF`).
- [Adicionado]: Caixas de seleção (checkboxes) individuais para `Extrusão` e `Bisel` integradas aos spinners, permitindo habilitar/desabilitar `DoExtrude` e `DoBevel` de forma idêntica ao modificador nativo FloorGenerator.
- [Modificado]: Calibração de novos valores padrão paramétricos do FloorGenerator: `Extrusão` padrão 0,10 cm, `Bisel` padrão 0,10 cm e `Rejunte` padrão 0,10 cm (anteriormente 0,80 cm e 0,15 cm).
- [Adicionado]: Ícones vetoriais técnicos dos padrões (`fp_regua`, `fp_quadrado`, `fp_herringbone`, `fp_chevron`, `fp_basket`, `fp_hexagon`) gerados em SVG e PNGs multirresolução (24, 32 e 64px) nas pastas `dualtone`, `pink` e `white`.
- [Modificado]: Atualizada a ponte MaxScript (`flow_ai_max_bridge.py`) com os argumentos `doExtrude` e `doBevel` em `flowHub_applyPropertiesToFG`, `flowHub_syncLiveFG` e `flowHub_generateFloor`.
- [Adicionado]: Localização trilíngue completa (PT / EN / ES) para as novas sub-abas, botões visuais de padrões e caixas de seleção.

## [1.10.1] - 2026-11-15
- [Corrigido]: Ícones dos botões 'GERAR FLOOR', 'APLICAR MULTI-SUB' e 'GERAR / ATUALIZAR VIEWPORT SHADER' rigorosamente padronizados com as cores oficiais Branco (`#FFFFFF`) e Teal (`#3FB8AF`).
- [Modificado]: Removidos os emojis de texto do sistema (`⚡`, `🎨`, `↺`, `🎲`) dos rótulos dos botões em todos os idiomas (PT, EN, ES), eliminando conflitos de renderização colorida em amarelo/arco-íris.
- [Adicionado]: Ícone oficial `btn_generate_floor` (pranchas de piso com raio de geração) configurado em branco puro sobre o botão primário `#PrimaryBtn` rosa.
- [Modificado]: Ícone `btn_create_multisub` redesenhado com 4 slots de amostras de materiais em grid dual-tone nítido (Branco + Teal `#3FB8AF`), substituindo o visual circular anterior.
- [Modificado]: Ícone `btn_viewport_shader` aprimorado com esfera de shader ball + raio de aceleração Nitrous em dual-tone de alto contraste.
- [Adicionado]: Ícone oficial `btn_floor_seed` (dado em relevo flat dual-tone) integrado ao botão de Seed.

## [1.10.0] - 2026-11-15
- [Modificado]: Seção 05 renomeada oficialmente para '05 MATERIAIS' (EN: '05 MATERIALS', ES: '05 MATERIALES'), com o ícone oficial Shader Ball dual-tone (White + Teal #3FB8AF) no cabeçalho do Accordion.
- [Adicionado]: Sub-bloco nativo '3. Viewport Shader (Nitrous)' na Seção 05, integrando o pipeline de otimização de viewport em tempo real para Corona Renderer.
- [Adicionado]: Seletor de Modo Global com pílulas segmentadas interativas ('VIEWPORT' vs 'RENDER') seguindo a identidade visual oficial da Flow Scripts (#3FB8AF ativo, fundo dark #141418 inativo).
- [Adicionado]: Ação principal '⚡ GERAR / ATUALIZAR VIEWPORT SHADER' com encapsulamento não-destrutivo em `CoronaSelectMtl`, suporte a grupos da viewport (`isGroupHead`), nós do Slate Material Editor (SME), extração de texturas diffuse e preservação de ajustes em `CoronaColorCorrect`.
- [Adicionado]: Suporte nativo completo a `CoronaRaySwitchMtl` (extração automática do slot `directMtl` override), `CoronaTileMap` e redes compostas (`CoronaMix`, `Composite`, `RGB_Multiply`).
- [Adicionado]: Ação secundária '↺ Restaurar Material Original' para reversão global limpa via `replaceInstances`.
- [Adicionado]: Ícones oficiais flat dualtone (`btn_viewport_shader`, `btn_restore_material`, `btn_mode_viewport`, `btn_mode_render`) gerados em SVG e PNG (24, 32, 64px) nas pastas `buttons_flat/dualtone`, `pink` e `white`.
- [Adicionado]: Localização trilíngue completa (PT / EN / ES) para todos os novos botões, modos, mensagens de feedback e alertas contextuais.

## [1.9.0] - 2026-11-14
- [Adicionado]: Módulo nativo Floor Flow integrado na Seção 05 (Floor Flow & Multi-Sub), substituindo os controles antigos de materiais.
- [Adicionado]: Etapa 1 com gerador paramétrico FloorGenerator: presets rápidos (Porc. 120x120, 90x90, Régua 20x120, Espinha 15x90, Tijolinho 7x23, Hexagonal 25), dropdown de padrões (Standard, Herringbone, Chevron, Basket Weave, Hexagon), spinners com live viewport sync, botões de rotação rápida (0°, 45°, 90°) e ação '⚡ GERAR FLOOR'.
- [Adicionado]: Algoritmo de nivelamento automático com detecção de desníveis em Z (> 0.05 cm) e banner de alerta contextual inteligente.
- [Adicionado]: Etapa 2 com Corona Multi-Sub reestruturado logo abaixo do FloorGenerator, permitindo tanto a aplicação automática no piso gerado quanto em malhas pré-existentes na cena.
- [Modificado]: Checkbox de filtragem de sufixos atualizado para 'Apenas Diffuse (Ignorar sufixos)' (EN: 'Diffuse Only (Ignore Suffixes)', ES: 'Solo Diffuse (Ignorar sufijos)').
- [Removido]: Botão 'Aplicar na Seleção' removido da interface, integrando a aplicação direta e contextual através do botão '🎨 APLICAR MULTI-SUB'.
- [Adicionado]: Botão '🎲 Seed' para randomizar simultaneamente a variação de padrões do FloorGenerator e a distribuição de IDs do MaterialByElement.
- [Adicionado]: Localização completa trilíngue (PT / EN / ES) para todos os novos presets, spinners, botões e avisos.

## [1.8.0] - 2026-11-14
- [Adicionado]: Botão interativo '🎯 Pick Face & Gerar LED' na Seção 06 (Iluminação & LEDs), permitindo clicar diretamente em qualquer face ou geometria na viewport para capturar o perímetro externo e aplicar o Sweep + material dual emissivo instantaneamente.
- [Adicionado]: Botão '⇄ Inverter (Flip)' para inverter a orientação dos nós da Spline e espelhar o plano do Sweep (MirrorXZ) em tempo real sem refazer a seleção.
- [Modificado]: 'Usar Selecionada' atualizado para suporte completo Context-Aware (detecção de subobjectLevel Edge, Face/Polygon, Malhas Abertas e Malhas Fechadas com corte slice na menor espessura).
- [Corrigido]: Ativado `sw.Banking = true` no modificador Sweep e integrado alinhamento automático radial (`flowLED_autoOrientSweep`) no `flow_ai_max_bridge.py`, eliminando a torção de 180° (propeller twist) em geometrias verticais.
- [Adicionado]: Localização completa trilíngue (PT / EN / ES) para as novas ações e mensagens de status do LED.

## [1.7.0] - 2026-11-14
- [Adicionado]: Inicialização do versionamento semântico padronizado (SemVer) e documentação do pacote.
- [Configurado]: Sincronização tripla de cabeçalho, version.json e changelog para Flow AI Tools.
