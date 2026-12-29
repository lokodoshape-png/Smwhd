# Riky World

Jogo de plataforma 2D original em Godot 4.4 (GDScript), em português.

## Estado atual (versão 0.10.0)
Mapa aberto: praça central que liga os mundos e dez vales em que o Riky anda livre, com neblina que só sai quando a fase é vencida (`ferramentas/mapas99.py` prova que nunca há beco sem saída; `ferramentas/arte99.py` monta a arte, gerada no Z-Image). 10 mundos e 134 fases (9 de 14 e a cidade secreta com 8), 19 estruturas de fase, lojinhas com 8 personagens, chaves, cavernas de joias, 9 chefes mais o Senhor TIKTRETA com cinco formas, 12 formas do Riky, dois finais.

As fases são criadas por `ferramentas/fases98.py`, provadas com a física real por `ferramentas/valida98.py` e comparadas entre si por `ferramentas/notas98.py`. Não testado em aparelho físico nem em Windows real.

Vozes, músicas e parte da arte foram feitas com inteligência artificial. Trilhas e efeitos: Soundza (https://soundza.com), veja `jogo/som/SOUNDZA-LICENSE.txt`. Vozes: Soundza e Chatterbox (`ferramentas/vozes98.py`). Arte nova da 0.9.8: Z-Image, no Hugging Face, montada por `ferramentas/arte98.py`.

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
