# Riky World: pendências (atualizado em 02/01/2027, 0.15.4)
## Feito na 0.15.4
- Tiktreta (formas 2 a 5) e Feiticeira (fases 2 a 4) com folha completa nova; os chefes agora mostram mesmo a animação de ataque na luta (bug antigo em chefe.gd, _batendo)
- Drone, corvo, tornado e areia refeitos com 16 quadros de andar e 16 de ataque
- Dez mecânicas novas, uma por mundo (src/engenho.gd): dente-de-leão, ampulheta, bola de neve, balanço, balança, concha do vento, espelhos, roda de correr, palco musical e placas do pulo. Aba TRUQUES na galeria
- Balanço nos dez mundos, cada um com a sua corda e o seu apoio pintados no mesmo quadro (engenho/cordas.py); corda com nós de verdade, pêndulo com a gravidade do jogo, salto com a velocidade da corda
- Riky na corda em 12 formas: duas mãos, nove quadros de embalo, três de saída, subir e descer (engenho/riky_corda.py dobra o desenho original em camadas)
- Cor das peças novas na faixa do mundo (engenho/tom.py); nada solto no ar (--apoioteste 1)
- Lugares escolhidos por função (tools/fichas154.py) e ponto de retorno em 62 trechos longos (tools/respiro154.py)
- Ponte de ida e volta com o LDtk (tools/ldtk_fases.py), 136 fases idênticas
- Sete sons que passavam do volume máximo corrigidos
- Ferramentas: --engenteste 1 [--so fisica|formas|mecânica] [--filma 1], --engenfase ids, --apoioteste 1

## Feito na 0.15.3 (pente fino)
- 201 trechos do tamanho de uma tela eram iguais entre fases; 90 fases ganharam relevo, pontes, plataformas e espinhos próprios (tools/repete153.py, pontes153.py, mao153.py); sobrou só a ladeira de trenó 3-13/3-14
- Passagem por baixo do teto na 7-6 e na 9-2 estava tapada por dentro (fase.gd _base): aberta
- 35 rampas enterradas, espinhos em cima de aberturas, torreta atirando na parede (9-7), jato no começo da 9-4, polvo que pulava para fora (3-9), vão do trenó (3-14), fileira de 6 espinhos da 4-12 virou 4
- Mapa avisa quando falta só a fase 14 trancada; número da página fora do texto dos perigos; conquista de todas as fases conta as 134, com o mundo secreto
- Giro da capa: mistura do zip do Rafael com o nosso, três voltas
- Ferramentas: --alcance (fase inteira em segundos com --rapido 1), --troco, --tour pasta, --vista id:x:y, tools/audita153.py
## Feito na 0.15.2
- Nascentes: cada mundo tem a sua função (água empurra, areia deixa lento, gelo congela, gosma enfraquece o pulo, lava, vapor, fogo sombrio e raio machucam, vento arremessa, cristal deixa leve)
- Bundada muda com o poder: uma onda espelhada para cada lado; cada família de inimigo tem a própria animação de ser amassada, com o efeito do poder
- Plataformas das lâmpadas: suportes de metal com raio vivo; raízes da planta carnívora soltam a cada aperto
- Mortes do Riky refeitas; oito lojistas redesenhados
- Capa com balanço no desenho original (andar 16, correr 12 passos); giro novo (pião de capa), três voltas emendadas e Riky tonto
- Torretas do zip do Rafael animadas, com projétil próprio, e terreno adaptado (capitel no pilar, nicho na parede)
- Borda de pedra vira degrau; jato para no teto; inimigos, itens e tiros também sentem a água e o vento
## Feito na 0.15.1
- Nove subchefes com ataques, movimentos, frases e voz próprios (voz do nosso estúdio, feita conforme o corpo de cada um)
- Jatos e bocas com arte nova, encaixados no terreno; bandeira guardada no mastro; jato fora de cima de bandeira e pedestal (4 fases)
- Chefes olham para o Riky quando ele chega; câmera e altura da 2-5 e da 7-5; fortes e castelos com salão próprio; mel da 6-5 refeito
- 141 inimigos reposicionados; galeria com 9 abas, tudo liberado só depois de jogar

## Para a próxima versão
- Testar em celular e PC de verdade; alguém precisa ouvir o áudio (só foi medido)
- Nuvem de raio (inimigo) ainda anda com a folha antiga, de 8 quadros; o ataque já é novo
- Trechos longos que sobraram sem ponto de retorno: ver tools/ritmo154.py
