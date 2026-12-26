# SMWHD

Roda jogos de SNES no **Android** e no **Windows** e amplia a imagem em tempo real. O jogo não é modificado: física, fases e animações são as originais.

Nenhum jogo vem incluído, e este repositório não tem ROM nem gráficos de jogos. Use o arquivo do jogo que você possui.

## O que faz

- **HD 4x e 6x por camadas:** cenário e sprites são ampliados separadamente, então o contorno dos personagens não se mistura com o fundo.
- **Modo Limpo:** desfaz o pontilhado xadrez que o SNES usa para simular cores.
- **Comparar:** original de um lado, HD do outro.
- **Aplicar patch BPS:** cria uma cópia modificada e mantém o jogo original.
- **Criar patch BPS:** extrai os gráficos da sua ROM para PNG, remonta com as suas edições e gera o `.bps`.
- **Tuim:** demonstração homebrew própria, com código em 65c816 e gráficos originais.
- Três espaços para salvar, continuação automática, importação e exportação de `.srm`, controle na tela, teclado e controle físico.

## Compilar

Android (SDK 35, NDK 27.2, CMake 3.22.1):

    ./gradlew assembleRelease

Windows (SDL2 estático para MinGW-w64):

    cmake -S desktop -B build-win -DCMAKE_TOOLCHAIN_FILE=<mingw.cmake> -DSDL2_DIR=<SDL2/lib/cmake/SDL2>
    cmake --build build-win

Verificação no Linux: `cmake -S app/src/main/cpp -B build-check`, que gera `hostcheck` (roda uma ROM e grava quadros) e `bpscheck`.

## Organização

| Pasta | Conteúdo |
|---|---|
| `app/src/main/cpp/hd_renderer.*` | ampliação por camadas |
| `app/src/main/cpp/emu.*` | ponte com o Snes9x, saves e estados |
| `app/src/main/cpp/bps.*`, `kit.*` | aplicador e criador de patches |
| `app/src/main/cpp/snes9x` | Snes9x, com a separação de camadas em `gfx.cpp` e a conta inteira em `filter/xbrz.cpp` |
| `app/src/main/java` | app Android |
| `desktop` | programa para Windows e instalador |
| `tools/kit` | versão em Python do criador de patches, gerador dos gráficos e fonte da demo Tuim |
| `tools/gerar_icone.py` | gerador do ícone |

## Limites conhecidos

- É ampliação da imagem original, não arte redesenhada.
- Cenas em alta resolução nativa do SNES (512 pixels) são ampliadas sem separar as camadas.

## Licença

Uso **não comercial**, por causa do Snes9x. Veja `LICENCAS.txt`. Projeto sem ligação com a Nintendo.
