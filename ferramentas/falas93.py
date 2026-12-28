"""Todas as falas dos chefes: escreve fases/falas.json (luta), acerta a historia e lista o que cada um fala, para as vozes"""
import json
J='/home/claude/rw/jogo/fases/'
L={
"trollzito":(["CHEGUEI NA LIVE! TODO MUNDO EM CAPS LOCK!","EU NÃO TENHO TEXTÃO! EU TENHO ALTO-FALANTE!","AGORA EM NEGRITO, SUBLINHADO E SEM VÍRGULA!","ok... falei baixinho agora."],["DISLIKE EM VOCÊ! DISLIKE NA SUA MÃE! A sua mãe é legal, desculpa.","SUA LIVE TRAVA MAIS QUE O MEU PENSAMENTO!","PRIMEIRO! FUI O PRIMEIRO A TE ODIAR!","SOBE A TAG: RICKY ACABOU!","MEU DEDO TEM MAIS HORAS DE LIVE QUE VOCÊ!"]),
"moneycoach":(["Três presentes na live e eu te ensino a ganhar de mim!","O segredo da riqueza? Vender live sobre o segredo da riqueza!","ÚLTIMAS VAGAS PARA APANHAR DE MIM!","Devolvo... em doze vezes."],["Toca na tela! Cada toque seu é um boleto meu pago!","Manda uma rosa! O meu porco não come sozinho!","Acordei às quatro da manhã só pra te vender isso!","Quem não manda presente vibra baixo!","Batalha de live! Quem perder paga o meu aluguel!"]),
"climatico":(["Previsão da sua live: queda brusca de audiência!","Frente fria chegando! Igual ao seu chat!","ALERTA VERMELHO! O seu alcance despencou!","Tempo... instável."],["Cem por cento de chance de flop!","Nuvem de vergonha alheia sobre a sua webcam!","No seu último vídeo choveu... crítica!","Umidade alta no chat: é lágrima de inscrito!","Ventos fortes levaram os seus sete seguidores!"]),
"teorico":(["Coincidência você fazer live justo hoje? Eu acho que NÃO!","O aplicativo sabe o que você jantou! EU VI O PRATO!","O ALGORITMO É UM POMBO! ACORDA!","Eu sabia... era tudo verdade."],["Parte um de novecentas! Segue pra parte dois!","A sua webcam já te mordeu? Ainda NÃO!","Shadowban? Foi a sua sombra que te denunciou!","As curtidas são contadas por GANSOS!","Dancinha é código! Eu decifrei: diz SOCORRO!"]),
"ragegamer":(["SE EU PERDER, FOI LAG! SE EU GANHAR, FOI TALENTO!","BANIRAM A MINHA LIVE TRÊS VEZES! SÓ HOJE!","CALMO?! EU TÔ CALMÍSSIMO!","Boa partida... vai."],["CORTA ESSE CLIPE! CORTA, QUE EU TÔ BONITO!","MODERADOR! BANE ELE DA VIDA REAL!","QUEBREI O TECLADO E GANHEI DOZE SEGUIDORES!","TIRA O ATRASO DO MEU ÓDIO!","ISSO FOI HACK! EU VOU CHAMAR A MINHA MÃE!"]),
"guruzinha":(["Você respirou perto de mim. Isso é VIOLÊNCIA!","Chorei em 4K e monetizei cada gota!","EU NÃO TÔ GRITANDO! Você que ouve com MALDADE!","Perdi... mas a culpa é do seu signo."],["Ensaiei esse choro três vezes. VALORIZE!","Meu terapeuta tirou férias. De MIM!","Lágrima com publi vale o DOBRO!","Cancelei a minha avó. Ela errou o meu filtro!","Me pediram desculpa ERRADO! Exposed às oito!","Chora comigo! O link tá na bio!","Isso não é drama. É CONTEÚDO!","Pausa pro rímel... VOLTEI SOFRENDO!"]),
"haterzinho":(["Já vi lives melhores. A do ventilador parado, por exemplo.","Vim só pra dizer que não vim!","UNFOLLOW! UNFOLLOW! UNFOLLOW!","Tá... até que foi legal."],["Ninguém pediu essa live. Assisti nove horas e confirmo!","Denunciei por spam. De cara!","Flopou! Print salvo em quatro pastas!","Comentei \"quem?\" e tive mais curtida que você!","Fiz uma conta nova só pra te desseguir de novo!"]),
"botnet":(["CARREGANDO ENGAJAMENTO FALSO... UM POR CENTO.","ERRO 404: CARISMA NÃO ENCONTRADO.","PROVE QUE VOCÊ NÃO É UM ROBÔ. EU NÃO CONSEGUI.","DESLI... GANDO..."],["LINDA. MANDEI MENSAGEM NO PRIVADO. LINDA. LINDA.","GANHE DEZ MIL SEGUIDORES. NENHUM RESPIRA.","PARABÉNS PELA LIVE. EU NÃO TENHO OLHOS.","COMENTÁRIO POSITIVO NÚMERO OITO MIL: TOP.","O SEU PÚBLICO SOU EU, DE ÓCULOS."]),
"rainha":(["Um sujeito de óculos no MEU estúdio? Sem permuta?!","Eu não caio, meu amor. Eu faço CORTE!","Cansei de ser fofa. MODO SEM FILTRO!","Alguém... edita... essa parte..."],["Sorria! Você está perdendo AO VIVO!","Seu carisma tá em modo rascunho, docinho!","Isso aí foi um pulo ou uma dancinha que flopou?","Eu tenho filtro até pra sua cara de derrota!"]),
"rainhaf":(["Todo presente que mandaram agora é MEU PODER!","Vou te transformar em ANÚNCIO!","CHUVA DE PRESENTES! E o frete é POR SUA CONTA!","Espera... quem tá mexendo na TOMADA?!"],["Toca na tela, plebeu! Eu quero CORAÇÃO!","Duas horas de live e zero humildade!","Ninguém pula o MEU anúncio!"])}
H=json.load(open(J+'historia.json'))
T={("trollzito","SÃO SEISCENTAS! RESPEITA O MEU CORRE!"):"SÃO SEISCENTAS! EU SOU O ÚNICO ENGAJAMENTO QUE VOCÊ TEM!",
("moneycoach","De graça é mentalidade de derrotado! Eu já fiz sete dígitos. Contando a senha do Wi-Fi."):"De graça é mentalidade de quem assiste live sem mandar rosa! Eu já fiz sete dígitos. Contando a senha do Wi-Fi.",
("climatico","E um dia ela cai! É só repetir até acertar. Isso se chama CIÊNCIA!"):"E um dia ela cai! É só repetir até acertar. Isso se chama CIÊNCIA! E também se chama reprise.",
("teorico","E a caneca NUNCA NEGOU!"):"E a caneca NUNCA NEGOU! Ela só pediu pra tirar do ar.",
("ragegamer","ENTÃO FOI PRÉ-LAG! VOCÊ ME ELIMINOU EM 2019 E EU NUNCA ESQUECI!"):"ENTÃO FOI PRÉ-LAG! VOCÊ ME ELIMINOU EM 2019 E EU FIZ QUARENTA LIVES CHORANDO!",
("haterzinho","Primeiro a chegar, último a elogiar. Já dei deslike nesta conversa."):"Primeiro a chegar, último a elogiar. Já denunciei esta conversa por falta de talento.",
("botnet","OLÁ, HUMANO. EU SOU SEU FÃ NÚMERO 1. E O NÚMERO 2. E DO 3 AO 999.993."):"OLÁ, HUMANO. EU SOU SEU FÃ NÚMERO UM. E O NÚMERO DOIS. E OS OUTROS TODOS. MANDE UM CORAÇÃO PARA VOCÊ MESMO."}
u=set()
for v in H.values():
    for x in v:
        if x[0]=='fala' and (x[1],x[2]) in T: u.add((x[1],x[2])); x[2]=T[x[1],x[2]]
json.dump(H,open(J+'historia.json','w'),ensure_ascii=False,separators=(',',':')); json.dump({k:{"marcos":a,"luta":b} for k,(a,b) in L.items()},open(J+'falas.json','w'),ensure_ascii=False,indent=1)
D={k:list(a+b) for k,(a,b) in L.items()}
for v in H.values():
    for x in v:
        if x[0]=='fala' and x[1] not in('ricky','rickanjo','narra') and x[2].strip('. '): D.setdefault('rainha' if x[1]=='vitamina' else x[1],[]).append(x[2])
D['rainha']+=[]; json.dump(D,open('/home/claude/rw/voz/falas.json','w'),ensure_ascii=False,indent=1); print(len(u),{k:(len(v),sum(map(len,v))) for k,v in D.items()})
