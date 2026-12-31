class_name Loja extends RefCounted
## Quem vende o quê em cada mundo, as falas de cada um e as melhorias que valem para o save inteiro.
## Cada item: [id, nome, descrição, moeda ("m" moedas de live, "j" joias), preço, ícone]
const GENTE := {
	"kyra": {"nome": "Kyra", "sub": "A Abelhinha de Minas", "cor": "4aa8ff", "trevo": true, "oi": ["Uai, Riky! Cê sumiu, sô! Entra, que o café tá passando e a colmeia tá mansa!", "Oi, trem bom! Pode chegar. As abelhas só picam quem não deixa o like.", "Nó, é o Riky mesmo! Senta aí, menino, cê tá magrim demais da conta!"],
		"papo": ["Me chamam de Abelhinha. Eu finjo que não ligo, mas já mandei bordar no avental.", "Trevo de quatro folhas dá sorte, viu? Eu ponho um no fim de toda mensagem. Até na lista do mercado.", "Cabelo azul é pra combinar com o céu de Minas. E pra mãe me achar na feira!"], "vendeu": ["Ê, trem bão! Leva com carinho, que esse foi feito agorinha!", "Brigada, viu? Vai com Deus e com o trevo!"], "ja": "Esse cê já levou, uai! Deixa um tiquim pros outros!"},
	"henrique": {"nome": "Henriquelson", "sub": "Vende de tudo, até coração", "cor": "ff5a5a", "oi": ["Fala, Riky! Eu assisto a sua live até no banho. O celular não gostou.", "Opa, chegou o homem! Quer um coração? Esse aqui é novo, o antigo dono nem usou.", "Eu curti os seus vídeos de 2023 às três da manhã. Todos. Desculpa a notificação."],
		"papo": ["Eu mandei \"primeiro\" em quarenta e duas lives. Fui o segundo em todas.", "A minha mãe acha que eu namoro. Eu falei que o nome é Riky e que ele joga videogame.", "Se você cair num buraco, o coração não ajuda. Eu testei. Com uma torradeira."], "vendeu": ["Coração instalado! Se bater duas vezes por segundo, é normal. Eu acho.", "Boa! Agora você apanha mais bonito!"]},
	"najita": {"nome": "Najita", "sub": "A dona das chaves do deserto", "cor": "ffc83c", "oi": ["Bem-vindo à minha tenda. Entre com o pé direito e com a carteira aberta.", "Eu vi nas areias que você viria. Mentira, eu vi a notificação da live.", "Sou Najita! Tenho chave de tudo. Menos da minha casa. Dormi aqui três noites."],
		"papo": ["Já tentei ler a sua mão pela live. A internet caiu na linha da vida.", "O segredo do deserto é beber água. O outro segredo eu cobro.", "Eu dei moderador para um camelo. Ele é justo."], "vendeu": ["Negócio fechado! Sem devolução, sem recibo e sem perguntas.", "Leve com carinho. Se morder, é garantia."]},
	"rafaela": {"nome": "Rafaela", "sub": "Guia da montanha e das quedas", "cor": "5cb8ff", "oi": ["Oi, Riky! Eu subi a montanha para pegar sinal e assistir você cair num buraco.", "Bota no pé, sorriso no rosto e nenhum medo. O medo congelou lá atrás.", "Cuidado com o gelo! Eu falo isso toda live e você nunca lê."],
		"papo": ["Um dia eu dei rasteira num boneco de neve. Ele era policial.", "Eu trouxe corda, picareta e mapa. Esqueci o lanche. Prioridades.", "Se a avalanche vier, corra. Se não vier, corra também. É cardio."], "vendeu": ["Isso! Agora escorrega com estilo!", "Ficou ótimo em você. Em mim ficava melhor, mas tudo bem."]},
	"osni": {"nome": "Doutor Osni", "sub": "Médico formado em comentário de live", "cor": "6ae08a", "oi": ["Hmm... respire fundo. Diga trinta e três. Diga \"segue o canal\".", "Sou o Doutor Osni. O meu diploma está na parede. A parede ficou na outra casa.", "Você está pálido! Ah, é o brilho da tela. Continue, continue."],
		"papo": ["Receitei duas lives por dia para um paciente. Ele voltou pedindo três.", "Esta poção é verde porque a vermelha venceu. Em 1987.", "O riso é o melhor remédio. Depois dele, o remédio."], "vendeu": ["Tomar antes de cair. Se cair, tomar depois.", "Pronto! Efeitos colaterais: coragem e um leve cheiro de menta."]},
	"gabriel": {"nome": "Gabriel Biel", "sub": "Nunca tocou o chão por querer", "cor": "ff9a3c", "oi": ["E aí, Rikão! Dei um kickflip em cima de um vulcão. A meia não voltou.", "Mano, dois pulos é pouco. Eu dou três e ainda tiro foto.", "Salve! Eu vim de skate. A lava não ajudou, mas a gente chega."],
		"papo": ["O meu nome é Gabriel Biel. O sobrenome é o nome de novo, só que com preguiça.", "Já caí de todos os jeitos. Tem um que é até confortável.", "Você narra a live gritando. Eu ando de skate gritando. Somos iguais."], "vendeu": ["AÍ SIM! Pula, pula de novo e pula de novo de novo!", "Tá na mão! Joelheira não inclusa. Boa sorte aos joelhos."]},
	"evelin": {"nome": "Evelin Cavalcante", "sub": "Diva, cantora e fã número um", "cor": "ff7ad0", "oi": ["AAAAH, É O RIKY! Calma, Evelin. Postura. ...AAAAH!", "Querido, eu faço show até para cristal. Eles vibram. Literalmente.", "Bem-vindo ao meu camarim. É uma caverna, mas a iluminação é ótima."],
		"papo": ["Eu cantei tão alto que abri uma mina. O dono mandou flores e um processo.", "Dedico esta música a quem deixou o like. A quem não deixou, dedico o refrão.", "Óculos escuros em caverna? Meu bem, a estrela aqui sou eu."], "vendeu": ["Arrasou! Agora solta a voz e derruba o quarteirão!", "Comprou com classe. Autógrafo é grátis, tá?"]},
	"rafiux": {"nome": "Rafiux", "sub": "Criador do jogo (não conta para ninguém)", "cor": "b07aff", "oi": ["Oi, Riky. Eu fiz este mundo. A parte difícil foi sem querer. A outra também.", "Se achar um bug, é recurso. Se achar dois, é festa.", "Eu coloquei um buraco ali só para ver a sua cara. Valeu a pena."],
		"papo": ["Compilei o jogo trinta vezes hoje. Na trigésima eu tinha esquecido de salvar.", "O Trollzito pediu aumento. Eu dei mais uma linha de código. Ele chorou em CAPS.", "Tem um segredo na tela de título. Mentira. Mas agora você vai procurar."], "vendeu": ["Instalado. Não precisa reiniciar. Provavelmente.", "Atualização concluída com zero erros visíveis."]}}
const ONDE := ["kyra", "najita", "rafaela", "osni", "gabriel", "henrique", "evelin", "rafiux", "henrique"]
## fases que abrem a casa do vendedor e a caverna em cada mundo
const PERTO := [[2, 9], [3, 8], [4, 1], [5, 9], [3, 3], [6, 1], [4, 1], [2, 1], [3, 5]]
const ITENS := [
	[["coracao1", "Pão de Queijo", "Quentinho, da receita da Kyra: mais um coração no seu medidor, para sempre.", "m", 300, "it_coracao1"], ["escudo", "Trevo de Quatro Folhas", "Você começa cada fase protegido: o primeiro golpe não machuca.", "j", 34, "it_escudo"]],
	[["ima", "Ferradura da areia", "É um ímã! As moedas de live voam até você quando estão por perto.", "m", 450, "it_ima"], ["folego", "Cantil do oásis", "O seu fôlego debaixo d'água dura três vezes mais.", "m", 400, "it_folego"]],
	[["rasteira", "Bota de gelo", "Correndo, aperte BAIXO ou o botão verde do celular: desliza e derruba inimigos.", "m", 900, "it_rasteira"], ["coracao3", "Chocolate quente", "Esquenta o peito: mais um coração no seu medidor, para sempre.", "j", 16, "it_coracao3"]],
	[["cura", "Poção do Doutor Osni", "Os pontos de retorno devolvem todos os seus corações.", "j", 22, "it_cura"], ["reserva", "Amuleto do fantasma", "O poder guardado não some quando você fica sem vidas.", "m", 350, "it_reserva"]],
	[["triplo", "Tênis de lava", "No ar, aperte PULAR de novo para dar mais um salto. Vale para quase todas as formas!", "j", 48, "it_triplo"], ["coracao5", "Coração de magma", "Não apaga nunca: mais um coração no seu medidor, para sempre.", "m", 800, "it_coracao5"]],
	[["mel", "Mel da sorte", "Cada moeda de live vale por duas.", "j", 40, "it_mel"], ["pouso", "Asinha de brinquedo", "Segure PULAR na queda e desça mais devagar.", "m", 1000, "it_pouso"]],
	[["grito", "Microfone de cristal", "O golpe especial recarrega na metade do tempo.", "m", 950, "it_grito"], ["coracao7", "Coração de ametista", "Brilha no escuro: mais um coração no seu medidor, para sempre.", "j", 28, "it_coracao7"]],
	[["radar", "Radar de engrenagem", "Um brilho aponta paredes falsas, orbes e portais por perto.", "m", 1100, "it_radar"], ["vidas", "Robô reserva", "Dez vidas de uma vez. Este dá para comprar uma vez só!", "m", 500, "it_vidas"]],
	[["coracao9", "Rosa sem espinho", "Flor de fã de verdade: mais um coração no seu medidor, para sempre.", "m", 1500, "it_coracao9"], ["estrela", "Holofote da fama", "Cada fase começa com 5 segundos de Riky Dourado.", "j", 60, "it_estrela"]]]
const CHAVES := ["Chave de folha", "Chave do sol", "Chave de neve", "Chave da caveira", "Chave de fogo", "Chave de asas", "Chave de cristal", "Chave de engrenagem", "Chave do coração"]
const CHAVE_P := [120, 160, 200, 240, 280, 320, 360, 420, 500]
static func tem(k: String) -> bool: return Dados.jog.get("melhorias", {}).has(k)
static func coracoes() -> int:
	var n := 3; for k in Dados.jog.get("melhorias", {}): if String(k).begins_with("coracao"): n += 1
	return mini(8, n)
static func joias() -> int: return maxi(0, Dados.total_joias() - int(Dados.jog.get("gastas", 0)))
## prateleira do mundo m (1 a 9): as melhorias dele e a chave da porta
static func itens(m: int) -> Array:
	var l := []
	for i in ITENS[m - 1]:
		l.append(i.duplicate())
	l.append(["chave%d" % m, CHAVES[m - 1], "Abre a porta trancada da fase %d-14 no mapa." % m, "m", CHAVE_P[m - 1], "it_chave%d" % m]); return l
static func comprado(id: String) -> bool:
	if id.begins_with("chave"): return Dados.jog.chaves.has(id.substr(5)) or porta_aberta(int(id.substr(5)))
	return tem(id)
## "" se comprou; senão, o motivo
static func compra(i: Array) -> String:
	if comprado(i[0]): return "ja"
	if i[3] == "m":
		if int(Dados.jog.moedas) < int(i[4]): return "moedas"
		Dados.jog.moedas -= int(i[4])
	else:
		if joias() < int(i[4]): return "joias"
		Dados.jog.gastas = int(Dados.jog.get("gastas", 0)) + int(i[4])
	if String(i[0]).begins_with("chave"): Dados.jog.chaves[String(i[0]).substr(5)] = true
	else:
		Dados.jog.melhorias[i[0]] = true
		if i[0] == "vidas": Dados.jog.vidas = mini(99, int(Dados.jog.vidas) + 10)
		if String(i[0]).begins_with("coracao"): Dados.jog.coracoes = coracoes()
	Dados.salva(); return ""
static func porta_aberta(m: int) -> bool: return Dados.jog.portas.has(str(m)) or Dados.jog.feitas.has("%d-14" % m)
## a caverna só abre com as 42 joias do mundo (o que já foi gasto na loja continua contando)
static func joias_mundo(m: int) -> int:
	var s := 0
	for n in range(1, 15): var v := int(Dados.jog.joias.get("%d-%d" % [m, n], 0)); s += (v & 1) + ((v >> 1) & 1) + ((v >> 2) & 1)
	return s
static var dicas := {}
static func dica(m: int, k: int) -> String:
	if dicas.is_empty(): dicas = JSON.parse_string(FileAccess.get_file_as_string("res://fases/dicas.json"))
	var l: Array = dicas.get(str(m), []).filter(func(d): return not Dados.jog.segredos.has(d[0])) # primeiro as saídas que faltam
	if l.is_empty(): l = dicas.get(str(m), [])
	return "" if l.is_empty() else l[k % l.size()][1]
