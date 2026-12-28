# Ricky World

Jogo de plataforma 2D original em Godot 4.4 (GDScript), em português.

## Estado atual (versão 0.9.4)
9 mundos com 14 fases (126) mais um tutorial com os 11 poderes, 70 inimigos, 9 chefes com desenho, golpes, especiais e derrota próprios, 12 formas do Ricky, história com cenas animadas e cena pós-créditos com os esquilos Tik e Treta, vozes para o Ricky e todos os chefes, boca do menu sincronizada com o áudio, galeria que se abre conforme o progresso, 3 saves, teclado, controle e toque.

Testes automáticos da 0.9.4: telas e saves 96 de 96, inimigos 68 de 68, movimentos 14 de 14, luta final até os créditos sem falhas, tutorial e fases 1-1, 1-10 e 3-4 concluídos pelo robô. Não testado em aparelho: celular, controle físico e som de ouvido.

Vozes, músicas e parte da arte foram feitas com inteligência artificial. Trilhas e efeitos: Soundza (https://soundza.com), veja `jogo/som/SOUNDZA-LICENSE.txt`. Vozes: Soundza e Chatterbox (`ferramentas/gera_r.py`, `vilao.py`, `vozes93.py`, `vozes94.py`). Efeitos de golpe: pixelfx, de Patch (MIT). Fonte: Jersey 15 (SIL Open Font). Poses: Hugging Face. Tik e Treta: referência do autor em `ferramentas/guias/tik_treta.png`, animada por `ferramentas/tiktreta94.py`.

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
