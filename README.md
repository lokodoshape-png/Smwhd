# Ricky World

Jogo de plataforma 2D original em Godot 4.4 (GDScript), em português.

## Estado atual (versão 0.8.0)
9 mundos com 14 fases (126), 70 inimigos com mecânicas próprias, 9 chefes, 12 formas do Ricky com golpe especial, história com cenas animadas, abertura RAFIUX, telas de Continue e Game Over, artbook animado, 3 saves, teclado, controle e toque.

Testes automáticos desta versão: o robô concluiu cada uma das 126 fases em pelo menos uma das sementes usadas; telas e saves 88 de 88; inimigos 68 de 68; movimentos 10 de 10; luta final até os créditos sem falhas. Ainda não testado: aparelho Android real, Windows real, controle físico e áudio por ouvido humano.

A música da abertura e do final ("Pixel Drift", de Pecan Pie) não está neste repositório: `jogo/som/m_pixel.ogg` precisa ser colocada por quem tem a licença. Sem ela, a abertura toca sem essa faixa.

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
Composições originais em `ferramentas/trilha.py`, `ferramentas/trilha2.py` e `ferramentas/quedas_musica.py` (derrota, uma por tema), tocadas com FluidSynth e o banco FluidR3 GM (licença MIT, Frank Wen). Efeitos: síntese em `ferramentas/som.py`. Fonte: Poppins (OFL).

## Arte
Herói, inimigos, chefes, cenários, mapas, interface e cenas desta versão: gerados com o SpriteCook e montados pelos scripts `ferramentas/*6.py`. Objetos soltos: "Pixel Art Atlas", de Angais (CC0). O texto abaixo descreve a origem das partes que vieram de versões anteriores.

Personagens, objetos e mapa-múndi partem dos pacotes de arte do autor do projeto (`ferramentas/mapas2.py` limpa e recolore o mapa). Paisagens de fundo geradas localmente com All-In-One-Pixel-Model (CreativeML OpenRAIL-M), LCM-LoRA (OpenRAIL++) e TAESD (MIT), sempre a partir dessa mesma arte.

Objetos de cenário e portais: pacotes CC0 do itch.io reunidos em `hellohelldar/itch-cc0-pixel-art` (Hugging Face), convertidos para a escala e a paleta do jogo por `ferramentas/hfitens.py`. Portais: "Rift Garden", de HandPress, feitos sem IA. Os objetos são de PtDesigns, que declara uso de IA. Autor e página de cada peça em `ferramentas/hfpng/creditos.json`.
