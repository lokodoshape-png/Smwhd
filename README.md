# Ricky World

Jogo de plataforma 2D original em Godot 4.4 (GDScript), em português.

## Estado atual (versão 0.4)
Pronto e testado por robô no Godot: física do Ricky, 10 transformações, obstáculos por habilidade, reserva de poder, pontos de retorno, tela inicial completa, 3 saves independentes, controles de teclado, gamepad e toque, músicas e efeitos.
Escrito, mas ainda sem teste em fase: parte dos 31 inimigos.
Ainda não feito: 9 mundos com 120+ fases, mapa-múndi, chefes e arenas definitivos, TileSet/SpriteFrames nativos.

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
Tema de abertura, Colinas Verdes, vitória e fim de vida: composições originais em `ferramentas/trilha.py`, tocadas com FluidSynth e o banco FluidR3 GM (licença MIT, Frank Wen). Efeitos e as demais músicas provisórias: síntese em `ferramentas/som.py`. Fonte: Poppins (OFL).
