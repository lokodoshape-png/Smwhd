# Ricky World

Jogo de plataforma 2D original em Godot 4.4 (GDScript), em português.

## Estado atual (versão 0.7.2)
Pronto: 9 mundos com 14 fases cada (126), 9 chefes de três etapas com falas, guardiões dos fortes, mapa-múndi com saídas secretas, 10 transformações, 3 saves, teclado, controle e toque, trilha por mundo e por chefe.
Testes: o robô concluiu cada uma das 126 fases em pelo menos uma das sementes usadas; os testes de telas, mapa e saves passaram sem falhas. Ainda não testado: aparelho Android real, Windows real e controle físico.
Em andamento: parte das fases usa a paisagem de outra fase do mesmo mundo; o equilíbrio de dificuldade depende de jogadores de verdade.

## Rodar
Abra `jogo/project.godot` no Godot 4.4.1.
Teste automático: `godot --headless --path jogo -- --robo --testar teste`

## Pastas
- `jogo/` projeto Godot (`src/` código, `fases/` mapas em texto, `arte/`, `som/`)
- `jogo/fases/obstaculos.json` obstáculos e a habilidade que cada um exige
- `sprites/` PNGs individuais com transparência
- `ferramentas/` scripts Python que geram arte, fases e áudio

## Compilar
Instale os modelos de exportação do 4.4.1. Para Android, configure SDK, Java 17+ e uma chave própria nas variáveis `GODOT_ANDROID_KEYSTORE_RELEASE_PATH`, `_USER` e `_PASSWORD`. Depois use os perfis "Windows" e "Android".

## Áudio
Composições originais em `ferramentas/trilha.py` e `ferramentas/trilha2.py`, tocadas com FluidSynth e o banco FluidR3 GM (licença MIT, Frank Wen). Efeitos: síntese em `ferramentas/som.py`. Fonte: Poppins (OFL).

## Arte
Personagens, objetos e mapa-múndi partem dos pacotes de arte do autor do projeto (`ferramentas/mapas2.py` limpa e recolore o mapa). Paisagens de fundo geradas localmente com All-In-One-Pixel-Model (CreativeML OpenRAIL-M), LCM-LoRA (OpenRAIL++) e TAESD (MIT), sempre a partir dessa mesma arte.

Objetos de cenário e portais: pacotes CC0 do itch.io reunidos em `hellohelldar/itch-cc0-pixel-art` (Hugging Face), convertidos para a escala e a paleta do jogo por `ferramentas/hfitens.py`. Portais: "Rift Garden", de HandPress, feitos sem IA. Os objetos são de PtDesigns, que declara uso de IA. Autor e página de cada peça em `ferramentas/hfpng/creditos.json`.
