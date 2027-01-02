class_name Chefe extends RefCounted
## Chefes de castelo (9) e guardiões de forte. Cada um tem um roteiro de golpes por fase de combate e fala com o jogador.
## [nome, título, largura, altura, vida, roteiros por fase, projétil, cor da luz, falas (entrada, 2ª fase, 3ª fase, derrota)]
const TAB := {
	"trollzito": ["Trollzito", "Rei do Caps Lock", 96, 106, 5, [["murro", "anda", "berro"], ["berro", "murro", "teclado"], ["murro", "berro", "teclado", "salto"]], "grito", Color(.4, .8, 1), []],
	"moneycoach": ["Moneycoach", "Barão do Pix", 96, 108, 6, [["canhao", "anda", "mordida"], ["canhao", "chuva", "mordida"], ["mordida", "canhao", "chuva", "mordida"]], "moedao", Color(1, .85, .3), []],
	"climatico": ["Climático", "Profeta da Previsão", 86, 106, 6, [["guarda", "anda", "tempestade"], ["vento", "guarda", "tempestade"], ["tempestade", "guarda", "vento", "coluna"]], "cristal_gelo", Color(.5, .85, 1), []],
	"teorico": ["Teórico", "Mestre das Conspirações", 66, 108, 7, [["bote", "some", "anda"], ["some", "bote", "vazio"], ["vazio", "some", "bote", "some", "coluna"]], "olho_t", Color(.7, .4, 1), []],
	"ragegamer": ["Ragegamer", "Vulcão do Rage", 92, 108, 8, [["socao", "anda", "investida"], ["socao", "vulcao", "investida"], ["vulcao", "socao", "investida", "salto"]], "furia_p", Color(1, .4, .2), []],
	"guruzinha": ["Mimizinha", "A que Chora por Tudo", 64, 100, 7, [["leque", "lencos", "birra"], ["choro", "chuva", "lencos", "birra"], ["birra", "choro", "chuva", "teleg", "leque"]], "lagrima", Color(.35, .75, 1), []],
	"haterzinho": ["Haterzinho", "Senhor dos Comentários", 80, 104, 7, [["dislike", "anda", "some"], ["dislike", "enxame", "some"], ["enxame", "dislike", "some", "chuva"]], "hate", Color(.4, .6, 1), []],
	"botnet": ["BotNÉT", "Enxame de Bots", 110, 96, 8, [["pernada", "laser", "anda"], ["laser", "pernada", "invoca"], ["laser", "roda", "pernada", "laser", "invoca"]], "nucleo", Color(1, .35, .3), []],
	"rainha": ["Feiticeira Tiktoker", "A Dona do Algoritmo", 72, 92, 12, [["arco", "salto", "anda", "leque"], ["giro", "onda", "chuva", "salto"], ["laser", "invoca", "salto", "chuva", "giro"]], "morango", Color(1, .16, .22), []],
	"rainhaf": ["Feiticeira Viral", "Quarta forma: cem por cento patrocinada", 112, 136, 10, [["banana", "uvas", "anda", "abacaxi"], ["laranja", "cereja", "salto", "melancia", "abacaxi"], ["salada", "kiwi", "banana", "uvas", "laranja", "salto", "cereja"]], "fruta_laranja", Color(1, .2, .25), []],
	"tiktreta": ["Senhor TIKTRETA", "Dono de Neon TikCity", 84, 140, 25, [
		["corte", "presentes", "teclado", "enxame"], # 1: a fusão dos esquilos
		["bombas", "pernada", "salto", "clones", "bombas"], # 2: o tanque-aranha
		["rasante", "penas", "voo", "cruzado"], # 3: o anjo do algoritmo
		["esmaga", "grade", "espiral", "vazio", "clones"], # 4: o monstro do celular
		["corte", "cortina", "esmaga", "grade", "espiral", "bombas", "cruzado"]], "nucleo", Color(1, .3, .9), []]}
const MINI := {"cogumelo": ["Cogumelo Ancião", ["esporos", "cochilo", "anda"], "t_caroco"], "escaravelho": ["Escaravelho-Mor", ["bola", "investida", "anda"], "t_rocha"], "pinguim": ["Marechal Pinguim", ["pelotao", "cardume", "salto"], "t_peixe"], "lanterna": ["Lanterna Maldita", ["fogos", "apaga", "some"], "t_olhar"], "caranguejo": ["Carapaça de Lava", ["tambor", "investida", "pingo"], "t_magma"], "abelha": ["Abelha-Rainha", ["corte", "ferroes", "voo"], "t_espinho"], "quartzo": ["Titã de Quartzo", ["musculo", "cristais", "onda"], "t_caco"], "vigia": ["Vigia-Mestre", ["ponteiro", "holofote", "penas_v"], "t_pena"], "cavaleiro": ["Cavaleiro do Vazio", ["portal", "espadas", "investida"], "t_osso"]}
## chefes com animação própria por golpe: quadro em que a pancada acerta
const NOVO := {"trollzito": 7, "moneycoach": 6, "climatico": 5, "teorico": 6, "ragegamer": 5, "haterzinho": 6, "botnet": 7, "guruzinha": 5} # desenho em que o golpe acerta, na prancha de 12
const ESPECIAIS := ["berro", "teclado", "mordida", "chuva", "tempestade", "vento", "coluna", "vazio", "roda", "vulcao", "enxame", "laser", "invoca", "choro", "birra", "muda"]
const INVOCA := {"botnet": "drone", "rainha": "moranguinho", "abelha": "abelha"}
var id := ""; var nome := ""; var titulo := ""; var falas := []; var mini := false; var x := 0.0; var y := 0.0; var vx := 0.0; var vy := 0.0; var w := 80.0; var h := 80.0; var dir := -1; var hp := 6; var maxhp := 6
var pega := {}; var fendas := []; var pont := .35 # coisas dos subchefes: bola empurrada, fendas do vazio, ângulo dos ponteiros
var rel := 0.0; var at1 := 0; var invm := 0; var atp := 0 # relógio próprio do andar e do golpe: mudar a velocidade não pode pular quadro
var chao := false; var rampa := false; var t := 0; var et := 0; var golpe := "entra"; var ig := 0; var rot := []; var tk := ""; var inv := 0; var morre := 0; var ataca := 0; var alfa := 1.0; var fere := true; var esc := 1.0; var y0 := 0.0; var fogo := 0; var qm := ["", 0]; var giro_m := 0.0; var xf := 0.0; var cor_luz := Color(1, .6, .5); var fa := 0; var alvos := []; var ng := 0; var luta := []; var espera := 0; var batia := true
## o que cada chefe está fazendo quando o Ricky chega: [jeito, falas soltas]
const FAZ := {
	"trollzito": ["anda", ["kkkkk", "ENVIAR!!!", "mais um print..."]], "moneycoach": ["conta", ["1 pix... 2 pix...", "3 pix... perdi a conta!", "Tudo meu!"]],
	"climatico": ["ceu", ["Hoje chove...", "...ou faz sol?", "Errei de novo!"]], "teorico": ["anda", ["Tudo está ligado...", "Eles estão ouvindo!", "Eu sabia!"]],
	"ragegamer": ["bate", ["LAG!!!", "Esse controle tá ruim!", "DE NOVO?!"]], "guruzinha": ["chora", ["Buááá!", "Ninguém curtiu...", "Snif..."]],
	"haterzinho": ["bate", ["nota 0", "flopou", "dislike!"]], "botnet": ["conta", ["atualizando... 86%", "atualizando... 87%", "erro 404"]],
	"rainha": ["danca", ["Gravando!", "Mais uma dancinha!", "Marca as amigas!"]], "tiktreta": ["danca", ["999.998 views...", "999.999 views...", "Rola a tela..."]],
	"cogumelo": ["dorme", ["Zzz...", "Ronc... fiu...", "Só mais cinco minutinhos..."]], "escaravelho": ["malha", ["Noventa e oito...", "Noventa e nove...", "Que braço, hein?"]], "pinguim": ["ronda", ["Um, dois! Um, dois!", "Postura, tropa!", "Cadê a minha sardinha?"]],
	"lanterna": ["espera", ["Sete palmos... certinho.", "Quem será o próximo?", "Shhh..."]], "caranguejo": ["batuca", ["Tum tum tá!", "Afina esse surdo!", "Mais alto!"]], "abelha": ["espera", ["Mais mel!", "Cadê o meu tapete?", "Que demora..."]],
	"quartzo": ["malha", ["Quem é o campeão?", "Brilha, músculo!", "Cadê a plateia?"]], "vigia": ["espera", ["Tique... taque...", "Está quase na hora.", "Atrasado. De novo."]], "cavaleiro": ["espera", ["...", "O vazio me chama.", "Mais um campeão..."]]}
var tron := {} # o trono em que ele espera o Riky
func ocupado() -> bool: return golpe in ["ocupa", "nota", "pose", "quebra"]
func _ocupa(j) -> void:
	var f: Fase = j.f; inv = 2; fere = false; var c: Array = FAZ.get(id, ["dorme", ["Zzz..."]]); var u := et % 260; var olha := 1 if j.r.x > x else -1; var longe: bool = absf(j.r.x - x) > 900 # quem espera o Riky olha para o lado por onde ele vem
	if Trono.tem(self):
		if tron.is_empty(): f.anda(self, Ricky.DT); if chao or et > 20: y = f.chao(x, y - 60, 8) if f.chao(x, y - 60, 8) < INF else y; Trono.senta(self)
		if absf(j.r.x - x) < 130 and absf(j.r.y - y) < 120: espera = 999
		vx = 0; return
	match c[0]:
		"anda": # vai e volta, para e pensa
			if longe and u < 90: dir = 1; vx = 52.0 if x < xf + 80 else 0.0
			elif longe and u > 130 and u < 220: dir = -1; vx = -52.0 if x > xf - 60 else 0.0
			else: dir = olha; vx = 0
		"danca": vx = sin(et * .05) * 60.0; dir = olha; if chao and et % 60 == 0: vy = -230.0
		"bate": dir = olha; vx = 0; if u % 65 == 30: j.treme = maxi(j.treme, 2); j.poeira(x + dir * 20, y)
		_: dir = olha; vx = 0
	if id == "moneycoach" and et % 34 == 0 and Dados.meta.has("moeda"): j.fx.append({"k": "ef", "n": "moeda", "x": x + dir * 26, "y": y - h * .7, "vx": dir * 12.0, "vy": -190.0, "t": 0, "d": 30, "e": .8, "dr": 1, "r": 0, "c": Color.WHITE})
	if c[0] == "chora" and et % 9 == 0: j.faisca(x + dir * 8, y - h * .72, Color(.45, .8, 1), 1, 120)
	if absf(j.r.x - x) < 130 and absf(j.r.y - y) < 120: espera = 999 # encostou: percebe na hora
	f.anda(self, Ricky.DT)
const CORPO_SUB := {"cogumelo": [66, 112], "escaravelho": [84, 116], "pinguim": [72, 112], "lanterna": [52, 122], "caranguejo": [104, 88], "abelha": [70, 116], "quartzo": [84, 122], "vigia": [68, 112], "cavaleiro": [52, 128]}
const LUZ_SUB := {"cogumelo": Color(1, .85, .35), "escaravelho": Color(1, .8, .3), "pinguim": Color(.6, .85, 1), "lanterna": Color(.3, .95, 1), "caranguejo": Color(1, .5, .15), "abelha": Color(1, .75, .2), "quartzo": Color(.75, .5, 1), "vigia": Color(1, .85, .3), "cavaleiro": Color(.65, .35, 1)}
static func novo(k: String, px: float, py: float, m: bool) -> Chefe:
	var c := Chefe.new(); c.id = k; c.mini = m; c.x = px; c.y = py; c.y0 = py
	if m:
		var d: Array = MINI[k]; var b: Array = Inimigo.TAB[k]; c.nome = d[0]; c.titulo = "Guardião do forte"; c.rot = [d[1], d[1], d[1]]; c.tk = d[2]; c.hp = 4; c.esc = 1.0 if Dados.meta.has(k + "G_anda") else 2.0; c.w = b[0] * 1.6; c.h = b[1] * 1.6
		if Dados.meta.has(k + "G_anda"): c.w = CORPO_SUB[k][0]; c.h = CORPO_SUB[k][1]; c.cor_luz = LUZ_SUB[k]; c.falas = Dados.falas.get(k, {}).get("marcos", []); c.luta = Dados.falas.get(k, {}).get("luta", [])
	else: var d: Array = TAB[k]; c.nome = d[0]; c.titulo = d[1]; c.w = d[2]; c.h = d[3]; c.hp = d[4]; c.rot = d[5]; c.tk = d[6]; c.cor_luz = d[7]; c.falas = Dados.falas.get(k, {}).get("marcos", []); c.luta = Dados.falas.get(k, {}).get("luta", [])
	c.maxhp = c.hp; return c
func fase() -> int:
	if id == "tiktreta": return clampi((maxhp - hp) / 5, 0, 4)
	return 0 if hp > maxhp * .66 else (1 if hp > maxhp * .33 else 2)
func _prox() -> void:
	var l: Array = rot[fa]; ig = (ig + 1) % l.size(); golpe = l[ig]; et = 0; ataca = 0; vx = 0; ng += 1
func _muda_fase(j) -> void:
	fa = fase(); golpe = "muda"; et = 0; ig = -1; vx = 0; inv = 100; alfa = 1; fere = true; j.tiros.clear(); j.marcas.clear(); j.raios.clear()
	if falas.size() > fa: j.fala(falas[fa], nome, id)
	if id == "tiktreta": w = [84.0, 140.0, 92.0, 110.0, 130.0][fa]; h = [140.0, 120.0, 130.0, 170.0, 190.0][fa]; tk = ["presente_anel", "nucleo", "olho_t", "hate", "nucleo"][fa]; j.clarao = .8; j.treme = 16
	if id == "rainha": w = [72.0, 80.0, 104.0][fa]; h = [92.0, 100.0, 128.0][fa]
func passo(j) -> void:
	var r: Ricky = j.r; var f: Fase = j.f; var dx := r.x - x; var fr: int = 1 if dx > 0 else -1; t += 1; et += 1; var p := 1.0 + fa * (.16 if id != "tiktreta" else .09)
	invm = maxi(invm, inv) if inv > 0 else 0
	if inv > 0: inv -= 1
	anima(); _gesto(); at1 = at1 + 1 if ataca > 0 else 0; atp = maxi(atp, ataca) if ataca > 0 else 0
	if ataca > 0: ataca -= 1
	for i in range(fendas.size() - 1, -1, -1): fendas[i].t += 1; if fendas[i].t > 72: fendas.remove_at(i)
	if morre > 0: vx = 0; Morte.passo_chefe(j, self)
	if morre > 0: return
	if not luta.is_empty() and et == 3 and ng % 2 == 1 and not golpe in ["ocupa", "nota", "pose", "entra", "muda", "tonto", "anda", "vencida"]: j.fala(luta[(ng / 2 + fa * 2) % luta.size()], nome, id)
	if not golpe in ["voo", "rasante", "penas"]: vy = minf(vy + 40, 780)
	match golpe:
		"ocupa": _ocupa(j)
		"nota": # percebe o Ricky: para, leva um susto e vira
			inv = 2; fere = false; vx = 0
			if Trono.sentado(self):
				dir = -1
				if et == 12: j.som("ab_susto")
			else:
				f.anda(self, Ricky.DT)
				if et == 12: dir = fr; vy = -330; j.som("ab_susto")
		"pose": # toma posição e mostra a força antes de lutar
			inv = 2; dir = fr; vx = 0
			if Trono.sentado(self): # fala sem levantar
				dir = -1
				if et == 6 and not falas.is_empty() and not j.conversou: j.fala(falas[0], nome, id)
				if et > (24 if j.conversou else 120): golpe = "quebra"; et = 0
				return
			f.anda(self, Ricky.DT)
			if et == 6 and not falas.is_empty() and not j.conversou: j.fala(falas[0], nome, id)
			if et == 24: j.treme = 12; j.som("chefe_dano"); j.faisca(x, y - h * .5, cor_luz, 22, 380); for k in 6: j.poeira(x - 50 + k * 20, y)
			if et > (66 if mini or j.conversou else 140): fere = true; golpe = rot[0][0]; et = 0; ig = 0
		"quebra": Trono.quebra(self, j)
		"entra":
			dir = fr; f.anda(self, Ricky.DT)
			if et == 6 and not falas.is_empty() and not j.conversou: j.fala(falas[0], nome, id)
			if et > (12 if j.filme else (150 if not mini and not j.conversou else 70)): golpe = rot[0][0]; et = 0; ig = 0
		"muda": # transição: treme, brilha e volta mais forte
			f.anda(self, Ricky.DT); dir = fr; ataca = 2; if et % 12 == 0: j.faisca(x, y - h * .5, cor_luz, 14, 340); j.treme = 6
			if et == 8: j.som("chefe_dano")
			if et > 95: _prox()
		"anda": dir = fr if et % 40 == 1 else dir; vx = dir * 85.0 * p; f.anda(self, Ricky.DT); if et > 130: _prox()
		"investida":
			if et < 42: dir = fr; vx = -dir * 26.0; f.anda(self, Ricky.DT); ataca = 2
			else:
				vx = dir * 360.0 * p; ataca = 2; if et % 5 == 0: j.poeira(x, y)
				if f.anda(self, Ricky.DT) or et > 130 or x <= j.arena.x + w * .5 + 1 or x >= j.arena.y - w * .5 - 1: j.treme = 12; j.som("impacto"); golpe = "tonto"; et = 0; vx = 0
		"giro":
			ataca = 2; vx = dir * 210.0 * p; if et % 45 == 1: dir = fr
			if x <= j.arena.x + w * .5 + 1: dir = 1
			elif x >= j.arena.y - w * .5 - 1: dir = -1
			f.anda(self, Ricky.DT); if et % 6 == 0: j.faisca(x, y - 20, cor_luz, 3, 160)
			if et > 140: golpe = "tonto"; et = 0; vx = 0
		"vencida": f.anda(self, Ricky.DT)
		"tonto":
			if mini: alfa = minf(1.0, alfa + .08) # tonto, ele está sempre inteiro e pode apanhar
			if OS.get_cmdline_user_args().has("--dbg") and et % 20 == 0: print("DBG ", id, et, " ", ig, rot[fa], " y", y, " y0 ", y0)
			f.anda(self, Ricky.DT); if et > 70: _prox()
		"salto":
			if et == 24: vy = -930; chao = false; vx = clampf(dx * 1.05, -330, 330); dir = fr; ataca = 60
			f.anda(self, Ricky.DT)
			if et > 30 and chao: j.efeito("fx_terra", x, y + 4, 1.8); j.treme = 12; j.som("impacto"); vx = 0; for s in [-1, 1]: j.tiro("onda", x + s * w * .5, y, s * 230 * p, 0, 0, 70)
			if et > 30 and chao: golpe = "tonto"; et = 20
		# ---- o golpe-assinatura de cada subchefe
		"cochilo": # o Ancião pega no sono em pé, ronca esporos e acorda furioso com um pisão. Acertar ele dormindo é o prêmio
			vx = 0; f.anda(self, Ricky.DT); fere = et < 24 or et > 176
			if et == 20: j.som("bn_ronca", .9)
			if et > 24 and et < 176 and et % (38 if fa == 0 else 26) == 0:
				j.som("bn_ronca", .8 + randf() * .15)
				for k in 2: var b: Dictionary = j.tiro("sb_esporo", x + dir * 22, y - 92, dir * (130.0 + k * 190.0) * (1 if k == 0 or (et / 2) % 2 == 0 else -1), -90.0 - k * 70.0, 190.0, 210); b.bal = k + et; b.lw = 18.0
			if et == 176: j.som("chefe_dano", .8); vy = -260; chao = false; j.treme = 6
			if et > 196: fere = true; golpe = "salto"; et = 20
		"bola": # o exibido empurra uma bola de areia que engorda no caminho; no fim ele dá um soco e ela volta quando bate na parede
			f.anda(self, Ricky.DT)
			if et < 30: dir = fr; vx = 0
			elif et == 30: pega = j.tiro("sb_bola", x + dir * (w * .5 + 20), y - 16, 0, 0, 0, 900); pega.esc = .4; pega.preso = 1; pega.gira_ = 0.0; j.som("impacto", .8)
			elif et < 112:
				vx = dir * (150.0 + et) * p; var e_: float = minf(1.25, .4 + (et - 30) * .0115); pega.esc = e_; pega.x = x + dir * (w * .5 + 24 * e_); pega.y = y - 33 * e_; pega.lw = 27.0 * e_; pega.hh = 52.0 * e_; pega.gira_ += absf(vx) * .0011 / e_
				if et % 5 == 0: j.poeira(pega.x - dir * 20, y)
				if pega.x <= j.arena.x + 40 or pega.x >= j.arena.y - 40: et = 112
			if et == 112 and not pega.is_empty(): vx = 0; pega.vx = dir * 400.0 * p; pega.erase("preso"); pega.volta_parede = 1 + fa; j.som("impacto"); j.treme = 9; j.efeito("fx_terra", pega.x - dir * 30, y + 3, 1.1)
			if et > 112: vx = 0
			if et > 190: golpe = "tonto"; et = 30
		"pelotao": # apita e os soldados passam deslizando de barriga, um depois do outro: pule cada um
			vx = 0; f.anda(self, Ricky.DT); dir = fr if et < 34 else dir
			if et in [22, 27]: j.som("bn_apito", 1.0 if et == 22 else 1.15)
			if et >= 44 and et < 44 + (3 + fa * 2) * 40 and (et - 44) % 40 == 0: var b: Dictionary = j.tiro("sb_soldado", (j.arena.x + 24) if dir > 0 else (j.arena.y - 24), y - 2, dir * 285.0 * p, 0, 0, 420); b.lw = 27.0; b.hh = 24.0; b.chao_ = 1; j.som("escorrega", 1.3)
			if et > 120 + fa * 80: golpe = "tonto"; et = 20
		"apaga": # apaga a luz da sala: na escuridão só aparecem as chamas; depois a corrente sai do breu
			vx = 0; y = y0 + sin(t * .06) * 6 - 10; dir = fr
			if et == 22: j.som("some", .7); j.apagao = 330
			if et > 34: alfa = maxf(0, 1 - (et - 34) / 16.0) if et < 196 else minf(1, (et - 196) / 14.0); fere = alfa > .8
			if et > 62 and et < 190 and et % (34 if fa == 0 else 25) == 0: var l_ := 1 if (et / 17) % 2 == 0 else -1; var b: Dictionary = j.tiro("t_olhar", j.arena.x + 20 if l_ > 0 else j.arena.y - 20, j.arena_y() - (22 if (et / 34) % 2 == 0 else 92), l_ * 190.0 * p, 0, 0, 420); b.esc = 1.35; b.lw = 20.0; j.som("cospe", 1.5)
			if et == 190: x = clampf(r.x - r.dir * 190.0, j.arena.x + w, j.arena.y - w); dir = 1 if r.x > x else -1
			if et == 232: j.som("corte"); var b: Dictionary = j.tiro("sb_gancho", x + dir * 40, y - 74, dir * 470.0, 0, 0, 150); b.volta = 8.4; b.lw = 30.0; b.hh = 30.0
			if et > 290: alfa = 1; fere = true; golpe = "tonto"; et = 20
		"tambor": # batuca no chão com uma garra de cada vez; cada batida sobe um gêiser mais perto
			vx = 0; f.anda(self, Ricky.DT); dir = fr; var nb := 6 + fa * 3
			if et >= 24 and et < 24 + nb * 18 and (et - 24) % 18 == 0:
				var k_ := (et - 24) / 18; j.treme = 5; j.som("bn_tambor", .9 + .12 * (k_ % 3)); j.poeira(x + (-1 if k_ % 2 == 0 else 1) * 40, y); var al: float = lerpf(x, r.x, minf(1.0, .35 + k_ * .17)) if k_ < 4 else r.x
				j.marcas.append({"x": clampf(al, j.arena.x + 24, j.arena.y - 24), "y": j.arena_y(), "t": 0, "fx": "px_fogo"})
			if et > 24 + nb * 18 + 50: golpe = "tonto"; et = 20
		"corte": # a Rainha não suja as mãos: aponta e a guarda real mergulha, uma abelha por vez
			vx = 0; f.anda(self, Ricky.DT); dir = fr
			if et == 26: j.som("bn_corneta"); for k in 3 + fa * 2: var b: Dictionary = j.tiro("sb_guarda", x + (k - 1 - fa) * 74, y - 190 - (k % 2) * 26, 0, 0, 0, 400); b.paira = 34 + k * 34; b.lw = 20.0; b.hh = 30.0; b.cx = b.x; b.cy = b.y
			if et > 26 + (3 + fa * 2) * 34 + 60: golpe = "tonto"; et = 20
		"musculo": # faz pose para a plateia e o teto de cristal não aguenta: a sombra avisa onde cai
			vx = 0; f.anda(self, Ricky.DT); dir = fr
			if et in [10, 30]: j.faisca(x, y - h * .7, Color(1, .9, 1), 16, 260); j.som("ab_cristal", 1.0 if et == 10 else 1.2)
			if et == 24 or (et == 96 and fa > 0):
				alvos = [r.x]; var l0: float = j.arena.x + 40 + randf() * 80
				while l0 < j.arena.y - 30:
					if absf(l0 - r.x) > 84 and randf() < .55: alvos.append(l0)
					l0 += 112
				for a in alvos: j.marcas.append({"x": a, "y": j.arena_y(), "t": 0})
			if et == 62 or (et == 134 and fa > 0): j.treme = 7; j.som("impacto"); for a in alvos: var b: Dictionary = j.tiro("sb_cristal", a, j.arena_y() - 430, 0, 330, 560, 200); b.lw = 17.0; b.hh = 44.0; b.racha = 1
			if et > (122 if fa == 0 else 194): golpe = "tonto"; et = 20
		"ponteiro": # abre as asas e os dois olhos viram ponteiros: linha fina avisa, feixe queima, tique-taque
			vx = 0; if et < 40: dir = fr
			y = lerpf(y, y0 - 128.0, .07) if et < 250 + fa * 60 else move_toward(y, y0, 6); var q_ := 46 if fa == 0 else 36; var u := (et - 40) % q_
			if et > 40 and et < 250 + fa * 60:
				if u == 0: pont = pont + .46; j.som("bn_tique", 1.0 if (et / q_) % 2 == 0 else .84)
				if u == 28: j.som("raio", 1.5); j.treme = 4
				if u >= 28 and u < 42 and j.estado == "joga":
					var c0 := Vector2(x, y - 92); var pr := Vector2(r.x, r.y - r.h * .5); for z in 2: var v_ := Vector2.from_angle(pont + z * PI); var s_ := (pr - c0).dot(v_); if s_ > 20 and s_ < 620 and absf((pr - c0).cross(v_)) < 17 + r.h * .22: j.machuca("laser")
			if et > 256 + fa * 60 and y >= y0 - 1: y = y0; golpe = "tonto"; et = 20
		"portal": # corta uma fenda, entra nela e sai pelas costas de quem está olhando para o lado errado
			f.anda(self, Ricky.DT); var c_ := et if et < 140 or fa == 0 else et - 110
			if c_ < 34: vx = 0; if c_ < 24: dir = fr
			if c_ == 24: j.som("corte"); j.treme = 5; fendas.append({"x": x + dir * 62, "y": y, "t": 0})
			if c_ >= 34 and c_ < 52: vx = dir * 150.0; alfa = maxf(0, 1 - (c_ - 34) / 14.0); fere = false
			if c_ == 52: vx = 0; alfa = 0; xf = clampf(r.x - r.dir * 150.0, j.arena.x + 50, j.arena.y - 50); fendas.append({"x": xf, "y": j.arena_y(), "t": 0}); j.som("some", 1.2)
			if c_ > 52 and c_ < 88: vx = 0; alfa = 0; fere = false
			if c_ == 88: x = xf; y = y0; dir = 1 if r.x > x else -1; alfa = 1; fere = true; vx = dir * 430.0 * p; j.som("corte", .85); j.efeito("fx_corte", x + dir * 70, y - 46, 1.3, dir)
			if c_ > 104: vx = 0
			if c_ > 128 and (fa == 0 or et > 200): golpe = "tonto"; et = 16
		# ---- golpes que só um subchefe tem
		"esporos": # o Cogumelo estufa o chapéu e solta um anel de nuvens que sobem e descem devagar
			vx = 0; f.anda(self, Ricky.DT); dir = fr; if et > 18: ataca = 2
			if et in ([46] if fa == 0 else [46, 92]): j.som("cospe", .7); j.treme = 5; for k in 6: j.tiro("t_esporo", x + (k - 2.5) * 16, y - h * .8, (k - 2.5) * 74.0, -250.0 - (k % 2) * 60, 190.0, 170).bal = k
			if et > 120: golpe = "tonto"; et = 30
		"rola": # empurra uma bola que quica pelo chão: pule por cima
			vx = 0; f.anda(self, Ricky.DT); dir = fr if et < 30 else dir; if et > 14: ataca = 2
			if et in ([40] if fa == 0 else [40, 78]): j.som("impacto"); j.treme = 4; var b: Dictionary = j.tiro(tk if id == "escaravelho" else "t_neve", x + dir * w * .5, y - 20, dir * 250.0 * p, -120, 620, 190); b.quica = 1; b.lw = 20.0
			if et > 130: golpe = "tonto"; et = 30
		"cardume": # o Marechal chama peixes que pulam do gelo em fila, um depois do outro
			vx = 0; f.anda(self, Ricky.DT); dir = fr; ataca = 2 if et > 16 else 0
			if et == 20: j.som("ab_cristal" if fa == 0 else "gelo"); xf = x + dir * 70.0
			if et >= 34 and et < 34 + 60 + fa * 24 and et % 12 == 0: var px := clampf(xf + dir * ((et - 34) / 12) * 74.0, j.arena.x + 20, j.arena.y - 20); j.tiro("t_peixe", px, y - 6, dir * 46.0, -560.0, 1050.0, 90); j.efeito("fx_gelo", px, y + 2, .6); j.som("agua", 1.3)
			if et > 150: golpe = "tonto"; et = 30
		"fogos": # chamas fantasmas saem em espiral
			vx = 0; y = y0 + sin(et * .1) * 8; dir = fr; ataca = 2
			if et > 24 and et < 104 and et % (9 if fa == 0 else 7) == 0: var an := et * .29; j.tiro("t_olhar", x, y - h * .5, cos(an) * 178.0 * p, sin(an) * 178.0 * p, 0, 150); j.som("cospe", 1.5)
			if et > 130: golpe = "tonto"; et = 30
		"geiser": # bate as pinças e a lava espirra do chão onde a marca apareceu
			vx = 0; f.anda(self, Ricky.DT); dir = fr; ataca = 2
			if et in ([24] if fa == 0 else [24, 84]):
				j.treme = 6; j.som("impacto"); for k in 3 + fa: j.marcas.append({"x": clampf(r.x + (k - 1) * 112.0, j.arena.x + 24, j.arena.y - 24), "y": j.arena_y(), "t": -k * 9, "fx": "px_fogo"})
			if et > 160: golpe = "tonto"; et = 30
		"pingo": vx = 0; f.anda(self, Ricky.DT); dir = fr; if et > 16: ataca = 2; if et in [36, 60]: j.som("fogo"); for s in [-1, 1]: j.tiro("t_magma", x + s * w * .4, y - h * .7, s * (110.0 + et), -470, 900)
		"ferroes": # paira e dispara três ferrões mirados, com pausa para desviar
			if et < 30: y = move_toward(y, y0 - 170, 7)
			dir = fr; ataca = 2; x = clampf(x + sin(et * .05) * 1.6, j.arena.x + w * .5, j.arena.y - w * .5)
			if et in ([48, 72, 96] if fa == 0 else [44, 60, 76, 92, 108]): var an := atan2(r.y - 36 - (y - h * .4), r.x - x); j.tiro("t_espinho", x + cos(an) * 30, y - h * .4 + sin(an) * 20, cos(an) * 330.0 * p, sin(an) * 330.0 * p, 0, 130); j.som("cospe", 1.6)
			if et > 120: y = move_toward(y, y0, 7); if y >= y0: golpe = "tonto"; et = 20
		"cristais": # soca o chão e uma fila de cristais corre até você
			vx = 0; f.anda(self, Ricky.DT); dir = fr if et < 26 else dir; ataca = 2
			if et == 30: j.treme = 10; j.som("impacto"); xf = x + dir * (w * .5 + 20)
			if et > 34 and et < 92 and et % (7 if fa == 0 else 5) == 0: var px := xf + dir * (et - 34) * 8.6; if px > j.arena.x + 10 and px < j.arena.y - 10: j.tiro("t_caco", px, y - 8, dir * 12.0, -400.0, 1150.0, 44).lw = 22.0; j.efeito("fx_terra", px, y + 3, .7); j.som("ab_cristal", 1.2)
			if et > 130: golpe = "tonto"; et = 20
		"holofote": # o olho acende e varre o chão com um feixe de tiros
			dir = fr if et < 30 else dir; ataca = 2; y = y0 - minf(et, 30) * 3.0 if et < 120 else move_toward(y, y0, 6)
			if et > 40 and et < 104 and et % 8 == 0: var an := lerpf(2.5, .64, (et - 40) / 64.0) if dir < 0 else lerpf(.64, 2.5, (et - 40) / 64.0); j.tiro("t_laser", x, y - h * .4, cos(an) * 340.0, sin(an) * 340.0, 0, 110); j.som("raio", 1.7)
			if et > 140 and y >= y0 - 1: golpe = "tonto"; et = 20
		"penas_v": dir = fr; ataca = 2; if et > 20 and et < 100 and et % 11 == 0: j.tiro("t_pena", clampf(r.x + randf_range(-170, 170), j.arena.x + 20, j.arena.y - 20), y0 - 400, 0, 210, 120); j.som("asa", 1.4)
		"espadas": # lâminas giram para os dois lados e voltam para a mão dele
			vx = 0; f.anda(self, Ricky.DT); dir = fr; if et > 14: ataca = 2
			if et in ([38] if fa == 0 else [38, 80]): j.som("corte"); for s in [-1, 1]: j.tiro("lamina", x + s * w * .5, y - (26 if et == 38 else 66), s * 430.0, 0, 0, 150).volta = 7.4
			if et > 150: golpe = "tonto"; et = 20
		"onda": vx = 0; f.anda(self, Ricky.DT); dir = fr; if et > 24: ataca = 2; if et in [40, 74]: j.treme = 8; j.som("impacto"); j.tiro("onda", x + dir * w * .5, y, dir * 270 * p, 0, 0, 110)
		"grito": # ondas de som baixas: pule uma a uma
			vx = 0; f.anda(self, Ricky.DT); dir = fr; if et > 14: ataca = 2
			if et == 16: j.som("some")
			if et in ([44, 84] if fa == 0 else [40, 76, 112]): j.som("cospe"); j.efeito("fx_grito", x + dir * w, y - h * .6, 1.2, dir); j.treme = 4; j.tiro("grito", x + dir * w * .6, y - 14, dir * 285 * p, 0, 0, 130)
		"bumer": # vai e volta
			vx = 0; f.anda(self, Ricky.DT); if et < 34: dir = fr
			if et > 16: ataca = 2
			if et == 36: j.som("cospe"); j.tiro("mic", x + dir * w * .5, y - 34, dir * 430, 0, 0, 150).volta = 7.2
		"quica": # projétil pesado que bate no chão e nas paredes
			vx = 0; f.anda(self, Ricky.DT); dir = fr; if et > 16: ataca = 2
			if et == 38 or (et == 78 and fa > 0): j.som("cospe"); j.tiro(tk, x + dir * w * .5, y - h * .7, dir * 230 * p, -240, 1250, 150).quica = 1
		"lencos": # caixa de lenço: vão e voltam, um baixo e um alto
			vx = 0; f.anda(self, Ricky.DT); if et < 34: dir = fr
			if et > 16: ataca = 2
			if et == 36: j.som("cospe"); j.tiro("lenco", x + dir * w * .5, y - 32, dir * 430, 0, 0, 150).volta = 7.2
			if et == 60 and fa > 0: j.som("cospe"); j.tiro("lenco", x + dir * w * .5, y - 104, dir * 420, 0, 0, 150).volta = 6.8
		"birra": # bate o pé no chão: cada pisada solta uma onda de lágrimas para cada lado
			dir = fr; ataca = 2; if et in [24, 62] or (et == 100 and fa > 1): vy = -430; chao = false; j.som("pula")
			f.anda(self, Ricky.DT); if et > 28 and chao and not batia:
				j.treme = 9; j.som("impacto"); j.som("agua"); j.efeito("fx_agua", x, y + 4, 1.4); for s in [-1, 1]: j.tiro("onda", x + s * w * .5, y, s * 240 * p, 0, 0, 80)
			batia = chao; if et > 150 / p: _prox()
		"choro": # abre o berreiro: a linha avisa e o jato de lágrima atravessa a arena
			vx = 0; f.anda(self, Ricky.DT); dir = fr if et < 20 else dir; ataca = 2
			if et == 20 or (et == 92 and fa > 0): j.raios.append({"y": y - 26, "x": x, "dir": dir, "t": 0, "agua": 1}); j.som("some")
			if et > (150 if fa > 0 else 96): _prox()
		"murro": # Trollzito: os dois punhos no chão, xingamento para os dois lados e teclas voando
			vx = 0; f.anda(self, Ricky.DT); if et < 30: dir = fr
			if et > 24: ataca = 2
			if et == 38 or (et == 78 and fa > 0):
				j.treme = 13; j.som("impacto"); j.som("quebra"); Morte.solta(j, "px_baque", x + dir * w * .7, y + 4, 34, .7); for s in [-1, 1]: j.xinga(x + s * w * .6, y - 14, s * 250 * p, 100, s == dir)
				for k in 2 + fa: j.tiro("mt_tecla", x + dir * w * .5, y - 24, dir * (110 + k * 125) * p, -560, 1150, 120)
		"berro": # megafone: xingamentos voando, um rasteiro (pule) e um alto (abaixe)
			vx = 0; f.anda(self, Ricky.DT); dir = fr if et < 34 else dir; ataca = 2
			var hs: Array = [[46, 0], [84, 1]] if fa == 0 else [[42, 0], [74, 1], [106, 0], [132, 1]]
			for z in hs: if et == z[0]: j.treme = 6; j.efeito("fx_luz", x + dir * w, y - 100, .7); j.xinga(x + dir * w * .7, y - (14 if z[1] == 0 else 60), dir * 290 * p, 130, true)
			if et > (124 if fa == 0 else 164): _prox()
		"teclado", "tempestade": # chove tecla gigante / cai raio: a sombra avisa, sempre sobra um vão
			vx = 0; f.anda(self, Ricky.DT); dir = fr; ataca = 2
			if et == 20 or (et == 92 and fa > 0):
				j.som("some"); alvos = [r.x]; var l0: float = j.arena.x + 40 + randf() * 90
				while l0 < j.arena.y - 30:
					if absf(l0 - r.x) > 70 and randf() < .45 + fa * .12: alvos.append(l0)
					l0 += 104
				for a in alvos: j.marcas.append({"x": a, "y": j.arena_y(), "t": 0, "fx": "px_raio"} if golpe == "tempestade" else {"x": a, "y": j.arena_y(), "t": 0})
			if golpe == "teclado" and (et == 64 or (et == 136 and fa > 0)): j.som("cospe"); for a in alvos: j.tiro("mt_tecla", a, j.arena_y() - 440, 0, 420, 700)
			if et > (118 if fa == 0 else 186): _prox()
		"canhao": # Moneycoach: o focinho do porco dispara moedas em arco
			vx = 0; f.anda(self, Ricky.DT); if et < 34: dir = fr
			if et > 10: ataca = 2
			if et == 38 or (et == 80 and fa > 0): j.som("ch_bomba"); j.treme = 7; j.efeito("fx_boom", x + dir * w * .8, y - 130, 1.0); for k in 3 + mini(fa, 1): j.tiro(tk, x + dir * w * .7, y - 118, dir * (90 + k * 120) * p, -430, 1000, 170)
		"mordida": # o porco abre a boca e atropela
			if et < 46: dir = fr; vx = -dir * 22.0; f.anda(self, Ricky.DT); ataca = 2
			else:
				vx = dir * 330.0 * p; ataca = 2; if et % 6 == 0: j.poeira(x - dir * 40, y); j.faisca(x - dir * 50, y - 40, cor_luz, 2, 160)
				if et % 16 == 0: j.som("quebra")
				if f.anda(self, Ricky.DT) or et > 140 or x <= j.arena.x + w * .5 + 1 or x >= j.arena.y - w * .5 - 1: j.treme = 13; j.som("impacto"); golpe = "tonto"; et = 0; vx = 0
		"guarda": # Climático: guarda-chuvada que lança cristais
			vx = 0; f.anda(self, Ricky.DT); if et < 32: dir = fr
			if et > 8: ataca = 2
			if et == 38 or (et == 80 and fa > 0): j.som("voo"); j.som("cospe"); var gz := 1 + mini(fa, 1); for k in range(-gz, gz + 1): var a: float = atan2(r.y - 36 - (y - h * .6), dx) + k * .30; j.tiro(tk, x + dir * w * .8, y - h * .6, cos(a) * 235 * p, sin(a) * 235 * p, 0)
		"bote": # Teórico: avança apontando e o tentáculo cospe um olho que persegue
			if et < 30: dir = fr; vx = -dir * 40.0
			elif et < 44: vx = dir * 380.0 * p
			else: vx = 0
			f.anda(self, Ricky.DT); if et > 14: ataca = 2
			if et == 40 or (et == 82 and fa > 0): j.som("cospe"); j.tiro(tk, x + dir * w, y - 96, dir * 250 * p, -30, 0, 170).guia = 4.0
		"vazio": # abre o casaco: o vazio puxa o Ricky e os olhos saem em roda
			vx = 0; f.anda(self, Ricky.DT); dir = fr if et < 20 else dir; ataca = 2; if et == 30: j.som("ch_feixe")
			if et > 40 and et < 150: j.vento = (1.0 if x > r.x else -1.0) * 7.5 * p * clampf(absf(dx) / 120.0, 0, 1)
			if et in [66, 108]: j.som("laser"); for k in 7: var a := k * TAU / 7 + et * .02; j.tiro(tk, x, y - h * .55, cos(a) * 165 * p, sin(a) * 165 * p, 0)
			if et >= 150: j.vento = 0; _prox()
		"socao": # Ragegamer: soco que solta fogo reto e avança
			if et < 28: dir = fr; vx = 0
			elif et < 42: vx = dir * 300.0 * p
			else: vx = 0
			f.anda(self, Ricky.DT); if et > 4: ataca = 2
			if et == 38 or (et == 80 and fa > 0): j.som("ch_bomba"); j.treme = 9; j.efeito("fx_boom", x + dir * (w * .5 + 60), y - 60, 1.5); j.tiro(tk, x + dir * (w * .5 + 40), y - 24, dir * 380 * p, 0, 0, 120); if fa > 1: j.tiro(tk, x + dir * (w * .5 + 40), y - 62, dir * 300 * p, 0, 0, 120)
		"vulcao": # bate no peito e o chão entra em erupção, coluna por coluna, para longe dele
			vx = 0; f.anda(self, Ricky.DT); dir = fr if et < 20 else dir; ataca = 2
			if et == 26:
				j.som("ch_ferve"); j.treme = 6; for s in ([dir] if fa < 2 else [-1, 1]): for k in 9: var a: float = x + s * (80 + k * 88); if a > j.arena.x + 20 and a < j.arena.y - 20: j.marcas.append({"x": a, "y": j.arena_y(), "t": -k * 9, "fx": "px_coluna"})
			if et > 176: _prox()
		"dislike": # Haterzinho: a mãozona bate no chão
			vx = 0; f.anda(self, Ricky.DT); if et < 30: dir = fr
			if et > 10: ataca = 2
			if et == 38 or (et == 80 and fa > 0): j.treme = 12; j.som("impacto"); Morte.solta(j, "px_baque", x + dir * w, y + 4, 34, .7); j.tiro("onda", x + dir * w, y, dir * 270 * p, 0, 0, 100); j.tiro(tk, x + dir * w, y - 40, dir * 200 * p, -330, 1250, 150).quica = 1
		"enxame": # comentários vêm dos dois lados, ora embaixo, ora em cima
			vx = 0; f.anda(self, Ricky.DT); dir = fr; ataca = 2
			if et >= 40 and et < 150 and (et - 40) % int(34 / p) == 0:
				var n_ := (et - 40) / int(34 / p); var s := 1 if n_ % 2 == 0 else -1; j.som("cospe"); j.tiro(tk, j.arena.x + 10 if s > 0 else j.arena.y - 10, j.arena_y() - (12 if n_ % 3 != 2 else 62), s * 250 * p, 0, 0, 190)
			if et > 172: _prox()
		"pernada": # BotNÉT: três estocadas, cada uma com choque onde o Ricky está
			vx = 0; f.anda(self, Ricky.DT); if et < 30: dir = fr
			if et > 6: ataca = 2
			if et in ([38, 78] if fa == 0 else [38, 78, 118]): j.som("mt_raio"); j.treme = 8; j.tiro("onda", x + dir * w * .7, y, dir * 260 * p, 0, 0, 100); j.marcas.append({"x": r.x, "y": j.arena_y(), "t": 0, "fx": "px_raio"})
			if et > (124 if fa == 0 else 172): _prox()
		"coluna": # sombra no chão avisa onde vai cair
			vx = 0; f.anda(self, Ricky.DT); dir = fr; ataca = 2
			if et == 18:
				alvos = [r.x]; for k in 2 + fa: alvos.append(randf_range(j.arena.x + 40, j.arena.y - 40))
				for a in alvos: j.marcas.append({"x": a, "y": j.arena_y(), "t": 0})
				j.som("some")
			if et == 62: j.som("gelo"); for a in alvos: j.tiro(tk, a, j.arena_y() - 440, 0, 420, 700)
		"vento": # rajada que empurra
			vx = 0; f.anda(self, Ricky.DT); dir = fr if et < 24 else dir; ataca = 2; if et == 24: j.som("voo"); j.vento = 0
			if et > 40 and et < 150: j.vento = dir * 9.5 * p
			if et in [70, 110]: j.tiro(tk, x + dir * w * .5, y - 30, dir * 300, 0, 0)
			if et >= 150: j.vento = 0; _prox()
		"teleg": # persegue por um tempo
			vx = 0; f.anda(self, Ricky.DT); dir = fr; ataca = 2; if et in [[50], [44, 88], [36, 72, 108]][mini(fa, 2)]: j.som("cospe"); j.tiro(tk, x + dir * w * .3, y - h, dir * 120, -200, 0, 200).guia = 4.2
		"laser": # linha fina avisa, depois o raio atravessa a arena
			vx = 0; f.anda(self, Ricky.DT); dir = fr if et < 20 else dir; ataca = 2
			if et == 20 or (et == 92 and fa > 0): j.raios.append({"y": y - 26, "x": x, "dir": dir, "t": 0}); j.som("laser")
			if et > (150 if fa > 0 else 96): _prox()
		"leque": vx = 0; f.anda(self, Ricky.DT); dir = fr; if et > 20: ataca = 2; if et == 40 or (et == 70 and fa > 0): j.som("cospe"); for k in range(-1 - (1 if fa > 1 else 0), 2 + (1 if fa > 1 else 0)): var a: float = atan2(r.y - 40 - (y - h * .6), dx) + k * .34; j.tiro(tk, x + dir * w * .4, y - h * .6, cos(a) * 210 * p, sin(a) * 210 * p, 0)
		"arco": vx = 0; f.anda(self, Ricky.DT); dir = fr; if et > 16: ataca = 2; if et in [30, 52, 74]: j.som("cospe"); j.tiro(tk, x + dir * w * .3, y - h * .8, clampf(dx * (.7 + (et - 30) * .012), -380, 380), -470, 900)
		"chuva": vx = 0; f.anda(self, Ricky.DT); ataca = 2; if et % int(19 / p) == 0 and et < 110: j.tiro(tk if id != "rainha" or fa < 2 else "semente", r.x + randf_range(-190, 190), y0 - 420, 0, 60, 330)
		# ---- quarta fase: cada golpe é uma fruta
		"banana": # vão e voltam
			vx = 0; f.anda(self, Ricky.DT); ataca = 2 if et > 16 else 0; dir = fr if et < 30 else dir
			if et == 34 or (et == 62 and fa > 0): j.som("cospe"); j.tiro("fruta_banana", x + dir * w * .4, y - 50, dir * 440, clampf((r.y - y) * .9, -230, 0), 0, 150).volta = 7.2
			if et == 48: j.som("cospe"); j.tiro("fruta_banana", x + dir * w * .4, y - 110, dir * 400, clampf((r.y - y + 90) * .7, -200, 60), 0, 150).volta = 6.6
		"uvas": # cacho aberto em leque
			vx = 0; f.anda(self, Ricky.DT); dir = fr; ataca = 2 if et > 16 else 0
			if et == 36 or (et == 72 and fa > 0):
				j.som("cospe"); var a: float = atan2(r.y - 40 - (y - h * .6), dx); for k in range(-1 - mini(fa, 1), 2 + mini(fa, 1)): j.tiro("fruta_uva", x + dir * w * .4, y - h * .6, cos(a + k * .30) * 225 * p, sin(a + k * .30) * 225 * p, 0)
		"abacaxi": # granada: cai, estoura e espalha sementes
			vx = 0; f.anda(self, Ricky.DT); dir = fr; ataca = 2 if et > 16 else 0
			if et == 34 or (et == 74 and fa > 0): j.som("cospe"); j.tiro("fruta_abacaxi", x + dir * w * .3, y - h * .9, clampf(dx * .95, -420, 420), -560, 1000, 66).boom = 1
		"laranja": # rodada completa de laranjas
			vx = 0; f.anda(self, Ricky.DT); ataca = 2; if et in [34, 78]: j.som("laser"); for k in 7: var a := k * TAU / 7 + et * .013; j.tiro("fruta_laranja", x, y - h * .5, cos(a) * 185 * p, sin(a) * 185 * p, 0)
		"cereja": # par que persegue
			vx = 0; f.anda(self, Ricky.DT); dir = fr; ataca = 2 if et > 16 else 0; if et == 38: j.som("cospe"); for k in [-1, 1]: j.tiro("fruta_cereja", x + k * 26, y - h, k * 170, -220, 0, 210).guia = 4.4
		"melancia": # rola quicando pela arena
			vx = 0; f.anda(self, Ricky.DT); dir = fr; ataca = 2 if et > 16 else 0; if et == 36 or (et == 80 and fa > 1): j.som("cospe"); j.tiro("fruta_melancia", x + dir * w * .5, y - h * .7, dir * 260 * p, -260, 1250, 190).quica = 1
		"kiwi": # a sombra no chão avisa onde cada um vai cair
			vx = 0; f.anda(self, Ricky.DT); dir = fr; ataca = 2
			if et == 18:
				alvos = [r.x]; for k in 4: alvos.append(randf_range(j.arena.x + 40, j.arena.y - 40))
				for a in alvos: j.marcas.append({"x": a, "y": j.arena_y(), "t": 0})
				j.som("some")
			if et == 62: j.som("cospe"); for a in alvos: j.tiro("fruta_kiwi", a, j.arena_y() - 440, 0, 420, 700)
		"salada": # chove a feira inteira
			vx = 0; f.anda(self, Ricky.DT); ataca = 2; if et % 13 == 0 and et < 125: j.tiro(["fruta_abacaxi", "presente_anel", "fruta_uva", "fruta_laranja", "presente_galaxia", "fruta_kiwi", "presente_perfume", "presente_rosca", "fruta_melancia"][(et / 13) % 9], r.x + randf_range(-230, 230), y0 - 440, 0, 60, 300)
		# ---- Senhor TIKTRETA: golpes só dele
		"corte": # investidas seguidas com rastro de neon; pule por cima
			var n_c := 2 + mini(fa, 2); var kc := (et - 34) / 46
			if et < 34: dir = fr; vx = -dir * 30.0; ataca = 2
			elif kc < n_c:
				var u := (et - 34) % 46; ataca = 2
				if u < 14: vx = 0; dir = fr
				elif u == 14: j.som("corte"); j.efeito("fx_corte", x + dir * w * .6, y - h * .4, 1.5, dir)
				if u >= 14: vx = dir * (560.0 * p if u < 34 else 60.0); j.faisca(x, y - 30, cor_luz, 2, 120)
			else: golpe = "tonto"; et = 10; vx = 0
			f.anda(self, Ricky.DT)
		"presentes": # chove presente; os do chão ainda estouram
			vx = 0; f.anda(self, Ricky.DT); dir = fr; ataca = 2; if et % 17 == 0 and et < 120: j.som("cospe") if et % 34 == 0 else null; j.tiro(["presente_anel", "presente_galaxia", "presente_perfume", "presente_rosca"][(et / 17) % 4], r.x + (((et / 17) * 137) % 420 - 210), j.arena_y() - 430, 0, 90, 340)
			if et > 150: _prox()
		"bombas": # leque de granadas que estouram e espalham faíscas
			vx = 0; f.anda(self, Ricky.DT); dir = fr; ataca = 2 if et > 14 else 0
			if et in ([36, 84] if fa < 4 else [30, 66, 102]): j.som("ch_bomba"); j.treme = 8; for k in 2: j.tiro("fruta_abacaxi" if fa < 1 else "nucleo", x + dir * w * .5, y - h * .8, clampf(dx * (.7 + k * .55), -460, 460), -560, 1000, 62 + k * 10).boom = 1
			if et > 140: _prox()
		"clones": # chama reforço da cidade
			vx = 0; f.anda(self, Ricky.DT); ataca = 2; dir = fr
			if et == 40 and j.inim.size() < 3: j.som("some"); for k in 2: j.novos.append(Inimigo.novo(["cbdrone", "cbrato", "cbcaveira"][(ng + k) % 3], j.arena.x + 70 if k == 0 else j.arena.y - 70, j.arena_y() - (170 if (ng + k) % 3 != 1 else 4)))
			if et > 84: _prox()
		"rasante": # sobe e cruza a arena rente ao chão, ida e volta
			ataca = 2 if et > 40 else 0
			if et < 46: y = move_toward(y, y0 - 200, 7); x = move_toward(x, j.arena.x + 90 if dx > 0 else j.arena.y - 90, 7); dir = fr
			else:
				var u := (et - 46) % 74; var volta: int = (et - 46) / 74
				if u == 0: dir = 1 if x < (j.arena.x + j.arena.y) * .5 else -1; j.som("voo")
				var l_: float = j.arena.y - j.arena.x - 160; x += dir * l_ / 58.0 if u < 58 else 0.0; y = y0 - 200 + sin(minf(1, u / 58.0) * PI) * 186.0
				if u % 5 == 0: j.faisca(x - dir * 40, y - 40, cor_luz, 2, 120)
				if volta >= (1 if fa < 3 else 2): golpe = "tonto"; et = 0; vx = 0; vy = 0
			vy = 0
		"penas": # do alto, rajadas na direção do Ricky
			dir = fr; ataca = 2; vy = 0; y = move_toward(y, y0 - 190, 6); x += sin(et * .05) * 3.2
			if et > 44 and et % 26 == 0 and et < 170: j.som("cospe"); var a: float = atan2(r.y - 34 - (y - 60), dx); for k in [-1, 0, 1]: j.tiro("olho_t", x + dir * 30, y - 60, cos(a + k * .24) * 260 * p, sin(a + k * .24) * 260 * p, 0)
			if et > 186: golpe = "tonto"; et = 0; vy = 0
		"cruzado": # comentário rasteiro de um lado, alto do outro, sem descanso
			if y < y0: vy = minf(vy + 40, 780)
			vx = 0; f.anda(self, Ricky.DT); dir = fr; ataca = 2
			if et >= 36 and et < 176 and (et - 36) % 28 == 0: var n_x := (et - 36) / 28; var s := 1 if n_x % 2 == 0 else -1; j.som("cospe"); j.tiro("hate", j.arena.x + 10 if s > 0 else j.arena.y - 10, j.arena_y() - (12 if n_x % 4 != 3 else 64), s * 300 * p, 0, 0, 190)
			if et > 196: _prox()
		"esmaga": # some para cima; a sombra segue o Ricky e o corpo despenca
			var u := et % 92; ataca = 2
			if u < 12: vx = 0; f.anda(self, Ricky.DT); dir = fr
			elif u == 12: vy = -1500; j.som("pula"); fere = false
			elif u < 58:
				y = maxf(y0 - 620, y - 26); vy = 0; x = move_toward(x, r.x, 11)
				if u == 30: j.marcas.append({"x": r.x, "y": j.arena_y(), "t": 8}); xf = r.x
			elif u == 58: x = xf; fere = true; vy = 700
			else:
				vy = 1500 if y < y0 - 4 else 0.0; y = minf(y0, y + vy / 60.0)
				if u > 60 and y >= y0 and not batia: batia = true; j.treme = 16; j.som("impacto"); Morte.solta(j, "px_baque", x, y + 4, 40, 1.2); for s in [-1, 1]: j.tiro("onda", x + s * w * .5, y, s * 290 * p, 0, 0, 100)
			if u < 58: batia = false
			if et >= 92 * (2 if fa < 4 else 3) - 1: golpe = "tonto"; et = 0; vy = 0; fere = true
		"grade": # lasers em alturas trocadas: um rasteiro, um alto
			vx = 0; f.anda(self, Ricky.DT); dir = fr if et < 16 else dir; ataca = 2
			if et >= 16 and (et - 16) % 62 == 0 and et < 200: var alto: bool = ((et - 16) / 62) % 2 == 1; j.raios.append({"y": j.arena_y() - (62 if alto else 14), "x": j.arena.x + 4 if ((et - 16) / 62) % 2 == 0 else j.arena.y - 4, "dir": 1 if ((et - 16) / 62) % 2 == 0 else -1, "t": 0}); j.som("laser")
			if et > 262: _prox()
		"espiral": # roda de projéteis girando; o vão anda
			vx = 0; f.anda(self, Ricky.DT); ataca = 2; if et >= 30 and et < 170 and et % 9 == 0: for k in 2: var a: float = et * .055 * dir + k * PI; j.tiro(tk, x, y - h * .5, cos(a) * 190 * p, sin(a) * 190 * p, 0)
			if et == 30: j.som("ch_feixe")
			if et > 190: _prox()
		"cortina": # colunas de luz varrem a arena com um vão que muda
			vx = 0; f.anda(self, Ricky.DT); dir = fr; ataca = 2
			if et in [20, 92, 164]:
				j.som("some"); var vao := (ng * 3 + et / 72 * 4) % 8; var pa: float = (j.arena.y - j.arena.x - 40) / 9.0
				for k in 9: if absi(k - vao) > 1 or k == 8 and vao == 0: j.marcas.append({"x": j.arena.x + 20 + (k + .5) * pa, "y": j.arena_y(), "t": 0, "fx": "px_raio" if fa % 2 == 0 else "px_coluna"})
			if et > 232: _prox()
		"roda": vx = 0; f.anda(self, Ricky.DT); ataca = 2; if et in [30, 74]: j.som("laser"); for k in 8: var a := k * TAU / 8 + et * .01; j.tiro(tk, x, y - h * .5, cos(a) * 180, sin(a) * 180, 0)
		"invoca": vx = 0; f.anda(self, Ricky.DT); ataca = 2; if et == 40 and j.inim.size() < (2 if id == "botnet" else 3): j.som("some"); for k in (2 if id == "rainha" else 1): j.novos.append(Inimigo.novo(INVOCA.get(id, "slime"), x - dir * (60 + k * 70), y - (150 if id != "rainha" else 20)))
		"some":
			if et == 2: j.efeito("fx_sombra", x, y - h * .5, 1.7)
			vx = 0; f.anda(self, Ricky.DT); alfa = maxf(0, 1 - et / 24.0) if et < 50 else minf(1, (et - 50) / 24.0); fere = alfa > .8
			if et == 48: x = clampf(r.x + (230 if randf() < .5 else -230), j.arena.x + w, j.arena.y - w); j.som("some"); j.efeito("fx_sombra", x, y - h * .5, 1.7); dir = 1 if r.x > x else -1
			if et > 90: alfa = 1; fere = true; _prox()
		"voo":
			if et < 40: vy = move_toward(vy, -300, 40); y = maxf(y + vy / 60, y0 - 230); dir = fr
			elif et < 80:
				x += dir * 40 / 60.0
				ataca = 2
				if et == 79:
					var a: float = atan2(r.y - y, dx)
					vx = cos(a) * 460 * p
					vy = maxf(150, sin(a) * 460 * p)
			else:
				ataca = 2; x += vx / 60; y += vy / 60; if y >= y0: y = y0; golpe = "tonto"; et = 0; vx = 0; vy = 0; j.som("impacto"); j.treme = 8
	x = clampf(x, j.arena.x + w * .5, j.arena.y - w * .5)
	if golpe in ["murro", "canhao", "guarda", "bote", "socao", "dislike", "leque", "arco", "onda", "roda", "invoca", "chuva", "grito", "bumer", "lencos", "quica", "coluna", "teleg", "banana", "uvas", "abacaxi", "laranja", "cereja", "melancia", "kiwi", "salada"] and et > 130 / p: _prox()
func leva(j, de: String, n := 1) -> bool:
	if inv > 0 or morre > 0 or alfa < .7 or golpe in ["entra", "vencida"]: return false
	if de == "fogo":
		fogo += 1; j.som("acerta"); if fogo < 3: return true
		fogo = 0
	hp -= n; inv = 80; j.efeito("fx_luz", x, y - h * .6, 1.1); j.som("chefe_dano"); j.treme = 8; j.vento = 0; j.congela_t = 5
	if hp <= 0 and id == "rainhaf": # a última cartada é do liquidificador
		hp = 0; golpe = "vencida"; et = 0; vx = 0; ataca = 0; j.tiros.clear(); j.marcas.clear(); j.congela_t = 16; j.fala(falas[3], nome, id); j.fim_rainha(); return true
	if hp <= 0:
		qm = quadro(); morre = 1; ataca = 0; alfa = 1; inv = 0; giro_m = 0.0; j.tiros.clear(); j.marcas.clear(); j.raios.clear(); j.congela_t = 16
		if falas.size() > 3: j.fala(falas.back() if id == "tiktreta" else falas[3], nome, id)
	elif mini and hp * 2 <= maxhp and fa == 0: fa = 1; golpe = "tonto"; et = 36 # na metade da vida ele perde a paciência: os golpes vêm em dobro
	elif not mini and fase() > fa: _muda_fase(j)
	elif golpe != "voo": golpe = "tonto"; et = 36
	return true
func anima() -> void:
	if (mini and _prancha() != "") or (Dados.meta.get(id + "_anda", {}).has("ciclo") and not mini and id != "rainha") or (id in ["tiktreta", "rainha", "rainhaf"] and _prancha() != ""): # boneco articulado: o passo acompanha o chão, então o pé não desliza
		var mb: Dictionary = Dados.meta[_passo_b()]; rel += minf(.45, absf(vx) / 60.0 / float(mb.ciclo) * mb.q.size()) if mb.has("ciclo") else mb.q.size() / (44.0 if pb.ends_with("_corre") else 84.0); return
	rel += 1.0 / 9.0 if id == "tiktreta" else (clampf(absf(vx) / 640.0, .13, .33) * Dados.meta[id + "_anda"].q.size() / 16.0 if NOVO.has(id) and not mini else clampf(absf(vx) / 900.0, .07, .17))
## peso no corpo: recua para pegar impulso, projeta no impacto, volta amortecido. É uma mola, então nunca dá tranco entre um golpe e outro
var g_rot := 0.0; var g_sy := 1.0; var gv_r := 0.0; var gv_s := 0.0
const LEVES := ["climatico", "haterzinho"]
func _gesto() -> void:
	var ar := 0.0; var as_ := 1.0; var ativo: bool = _batendo() or golpe in ["murro", "canhao", "guarda", "bote", "socao", "dislike", "pernada", "leque", "lencos", "teleg"] and et < 60
	if golpe in ["ocupa", "nota", "pose", "quebra", "vencida", "entra", "cochilo", "tambor", "ponteiro", "musculo"] or morre > 0: pass
	elif golpe == "tonto": ar = sin(t * .09) * .07; as_ = .98
	elif golpe in ESPECIAIS: # carrega encolhido, solta esticado, sustenta vibrando
		if et < 24: ar = -.05; as_ = 1.0 - .07 * et / 24.0
		elif et < 44: ar = .05; as_ = 1.06
		else: ar = sin(t * .22) * .018; as_ = 1.0 + sin(t * .31) * .014
	elif golpe == "investida": ar = -.09 if et < 42 else .13; as_ = .95 if et < 42 else .98
	elif golpe == "salto": as_ = .92 if chao else clampf(1.0 + absf(vy) * .00016, 1.0, 1.10)
	elif ativo:
		var u := et if et <= 60 else 10 + (et - 60) * 3 / 2
		if u < 26: ar = -.10 * smoothstep(0, 20, u); as_ = 1.0 - .05 * smoothstep(0, 20, u)
		elif u < 44: ar = .15; as_ = 1.04
		else: ar = .03
	else: ar = clampf(absf(vx) * .0003, 0, .06)
	if inv > 0 and invm - inv < 7: ar = -.16; as_ = .93 # apanhou
	if id in LEVES: ar *= .7
	if _prancha() != "": ar *= .35; as_ = 1.0 + (as_ - 1.0) * .4 # a prancha já tem o movimento; a mola só dá o peso
	gv_r = (gv_r + (ar - g_rot) * .16) * .68; g_rot = clampf(g_rot + gv_r, -.24, .24); gv_s = (gv_s + (as_ - g_sy) * .18) * .66; g_sy = clampf(g_sy + gv_s, .86, 1.14)
## boneco articulado: parado respira, devagar anda, na investida corre
var pb := ""; var pb_t := 0
func _passo_b() -> String:
	var v := absf(vx); var b_ := _prancha() if (mini or id in ["tiktreta", "rainha"]) and _prancha() != "" else id; var n := b_ + ("_corre" if v > 190 and Dados.meta.has(b_ + "_corre") else ("_parado" if v < 10 and Dados.meta.has(b_ + "_parado") else "_anda"))
	if n != pb and (pb == "" or not pb.begins_with(b_ + "_") or t - pb_t > 12 or t < pb_t): pb = n; pb_t = t # segura a pose um instante: não pisca entre parado e andando
	return pb
## chefe com prancha completa (todas as ações desenhadas com as peças dele). Devolve o nome da folha, ou vazio
func _prancha() -> String:
	if mini: return id + "G" if Dados.meta.has(id + "G_salta") else ""
	if id == "tiktreta": var q_ := "tt%d" % (fa + 1); return q_ if Dados.meta.has(q_ + "_salta") else ""
	if id == "rainha": var q_: String = ["rainha", "rainha2", "rainha3"][fa]; return q_ if Dados.meta.has(q_ + "_salta") else ""
	return id if Dados.meta.has(id + "_salta") else ""
## reações que valem para todos: apanhou, tonto e no ar
func _reage(p: String) -> Array:
	if morre > 0 or golpe in ["vencida", "ocupa", "nota", "pose", "quebra", "entra"]: return []
	var lev := invm - inv
	if inv > 0 and lev >= 0 and lev < 15: return [p + "_dano", lev / 5]
	if golpe == "tonto": return [p + "_tonto", (t / 7) % 8]
	if golpe == "salto" and id not in LEVES:
		if chao: return [p + "_salta", 0 if et < 40 else 4]
		return [p + "_salta", 1 if vy < -260 else (2 if vy < 120 else 3)]
	return []
## golpe em andamento: de uma vez só (salto) ou sustentado quadro a quadro (a maioria). Na arrancada quem aparece é a corrida
func _batendo() -> bool: return ataca > 0 and (atp > 3 or at1 > 2 and absf(vx) < 90)
func _anda_q() -> Array: var n := _passo_b(); return [n, int(rel) % Dados.meta[n].q.size()]
func quadro() -> Array:
	if Trono.sentado(self): return [id + "_senta", (t / 8) % 8]
	if golpe == "quebra": return Trono.pose(self)
	var pr := _prancha()
	if pr != "": var re := _reage(pr); if not re.is_empty(): return re
	if golpe == "muda" and not mini and id in ["tiktreta", "rainha"] and pr != "": # a forma nova se encolhe, estoura e urra
		return [pr + "_especial", clampi(et / 6, 0, Dados.meta[pr + "_especial"].q.size() - 1)] if et < 36 else [pr + "_esp_l", (et - 36) / 5 % Dados.meta[pr + "_esp_l"].q.size()]
	var p := id + ("G" if mini and Dados.meta.has(id + "G_anda") else ""); if id == "rainha": p = ["rainha", "rainha2", "rainha3"][fa]
	if id == "tiktreta":
		p = "tt%d" % (fa + 1); var g2: bool = golpe in ["teclado", "presentes", "enxame", "clones", "penas", "voo", "vazio", "espiral", "grade", "cortina", "cruzado"] and Dados.meta.has(p + "_golpe2") # mãos à obra: cada tipo de golpe tem a sua coreografia
		if _batendo() and morre == 0:
			var ga := p + ("_golpe2" if g2 else "_ataca")
			if Dados.meta[ga].q.size() == 16: return [ga, at1 / 3 if at1 < 36 else 10 + _vv((at1 - 36) / 5, 4)] # dois desenhos por pose; no fim sustenta o golpe indo e voltando
			return [ga, mini(7, at1 / 6) if at1 < 48 else 5 + (at1 / 10) % 3]
		if pr != "": return _anda_q()
		return [p + "_anda", int(rel) % 8]
	if NOVO.has(id) and not mini: return _quadro_novo()
	if mini and pr != "": return _quadro_sub(pr)
	if morre > 0 or golpe == "vencida": return [p + "_morto", 0]
	if golpe == "pose" and et < 46 and Dados.meta.has(p + "_ataca"): return [p + "_ataca", (et / 6) % Dados.meta[p + "_ataca"].q.size()]
	if golpe == "ocupa" and mini: # esperando: o Cogumelo cochila, o Caranguejo batuca, quem malha faz pose e os outros respiram
		if id == "cogumelo" and Dados.meta.has(p + "_dorme"): return [p + "_dorme", (t / 7) % 16]
		if id == "caranguejo" and Dados.meta.has(p + "_tambor"): return [p + "_tambor", (t / 5) % 12]
		if FAZ.get(id, [""])[0] == "malha" and et % 150 > 80: return [p + "_ataca", mini((et % 150 - 80) / 3, 3) if et % 150 < 92 else (3 + _vv((et % 150 - 92) / 8, 5) if et % 150 < 138 else maxi(0, 3 - (et % 150 - 138) / 3))]
		return [p + "_parado", (t / 8) % Dados.meta[p + "_parado"].q.size()] if Dados.meta.has(p + "_parado") else [p + "_anda", 0]
	if _batendo() and not mini and Dados.meta.has(p + "_ataca") and Dados.meta[p + "_ataca"].q.size() == 16: return [p + "_ataca", (at1 / 4 if golpe != "giro" else at1 * 2 / 5) % 16]
	if _batendo() and Dados.meta.has(p + "_ataca"): return [p + "_ataca", (at1 / (8 if golpe != "giro" else 5)) % Dados.meta[p + "_ataca"].q.size()]
	if not mini and (p == id or pr == p) and Dados.meta.has(p + "_parado"): return _anda_q()
	return [p + "_anda", int(rel) % Dados.meta[p + "_anda"].q.size()]
## subchefe: arma o golpe, acerta no instante em que o tiro sai e volta a respirar. O ataque tem 16 desenhos: 8 armando, 4 no golpe e 4 voltando
const BATE_SUB := {"esporos": [46, 92], "rola": [40, 78], "geiser": [24, 84], "espadas": [38, 80], "invoca": [40]}
const SEGURA_SUB := {"fogos": [24, 99], "holofote": [40, 104], "penas_v": [20, 95], "cardume": [20, 96], "cristais": [30, 92]} # fica no golpe enquanto os tiros saem
## vai e volta: o laço de uma pose segurada nunca pula do último desenho para o primeiro
static func _vv(n: int, k: int) -> int: var c := maxi(0, n) % (k * 2 - 2); return c if c < k else k * 2 - 2 - c
func _quadro_sub(p: String) -> Array:
	var a := p + "_ataca"; var so: bool = fa == 0
	if morre > 0 or golpe == "vencida": return [p + "_cai", 7]
	if golpe == "pose" and et < 46: return [a, clampi(et / 3, 0, 15)]
	if golpe == "investida":
		if et < 42: return [a, clampi(et / 9, 0, 4)]
		return _anda_q()
	match golpe:
		"cochilo": return [p + "_dorme", (t / 7) % 16] if et > 12 and et < 176 else ([p + "_salta", 1] if et >= 176 else _anda_q())
		"bola": return [a, clampi(et / 4, 0, 7)] if et < 30 else (_anda_q() if et < 112 else ([a, 8 + (et - 112) / 6] if et < 142 else [a, clampi(13 + (et - 142) / 8, 13, 15)]))
		"pelotao": return [a, clampi(et / 4, 0, 3)] if et < 16 else ([a, 3 + _vv((et - 16) / 6, 5)] if et < 42 else [a, 8 + _vv((et - 42) / 7, 4)])
		"apaga": return [a, clampi(et / 5, 0, 3)] if et < 16 else ([a, 3 + _vv((et - 16) / 6, 5)] if et < 60 else ([a, 8 + _vv((et - 226) / 6, 4)] if et >= 226 and et < 270 else _anda_q()))
		"tambor": return [p + "_tambor", ((et - 12) / 3) % 12] if et >= 12 and et < 24 + (6 + fa * 3) * 18 else _anda_q()
		"corte": return [a, clampi(et / 4, 0, 3)] if et < 14 else ([a, 3 + _vv((et - 14) / 7, 5)] if et < 48 else [a, 8 + _vv((et - 48) / 7, 4)])
		"musculo":
			var m_ := et % 72
			if m_ >= 56: return [a, 8 + (m_ - 56) / 4]
			if et < 72: return [a, m_ / 4] if m_ < 12 else [a, 3 + (m_ - 12) / 9]
			return [a, 12 + m_ / 2] if m_ < 8 else ([a, (m_ - 8) / 2] if m_ < 16 else [a, 3 + (m_ - 16) / 9])
		"ponteiro": return [p + "_asas", (t / 6) % 8] if et > 10 and et < 262 + fa * 60 else _anda_q()
		"portal":
			var c_ := et if et < 140 or fa == 0 else et - 110
			if c_ < 24: return [a, clampi(c_ / 3, 0, 7)]
			if c_ < 52: return [a, 8 + (c_ - 24) / 5]
			if c_ < 86: return [a, maxi(8, 13 - (c_ - 52) / 5)] # dentro da fenda ninguém o vê: volta a armar o corte
			return [a, 8 + clampi((c_ - 86) / 5, 0, 5)] if c_ < 122 else _anda_q()
	if golpe == "voo":
		if et < 40: return _anda_q()
		if et < 79: return [a, clampi((et - 40) / 5, 0, 7)]
		return [a, 8 + _vv((et - 79) / 5, 4)] if ataca > 0 or absf(vx) + absf(vy) > 200 else _anda_q()
	if SEGURA_SUB.has(golpe):
		var l: Array = SEGURA_SUB[golpe]
		if et < l[0]: return [a, clampi(7 - (l[0] - et) / 3, 0, 7)]
		if et <= l[1]: return [a, 8 + _vv((et - l[0]) / 5, 4)]
		if et < l[1] + 24: return [a, mini(15, 8 + _vv((int(l[1]) - int(l[0])) / 5, 4) + (et - int(l[1])) / 3)]
		return _anda_q()
	var h_: Array = BATE_SUB.get(golpe, [])
	if golpe == "pingo": h_ = [36, 60]
	elif golpe == "onda": h_ = [40, 74]
	elif golpe == "ferroes": h_ = [48, 72, 96] if so else [44, 60, 76, 92, 108]
	elif so and h_.size() > 1: h_ = [h_[0]]
	for z in h_:
		var d: int = et - z
		var vem: int = h_[h_.find(z) + 1] - z if z != h_[-1] else 999
		if d >= 0 and d < vem and vem <= 26: return [a, [8, 9, 10, 11, 11, 10, 9, 8, 7, 6, 6, 7][clampi(d * 12 / vem, 0, 11)]] # golpes em rajada: recolhe de ré e bate de novo
		if d >= -24 and d < 0: return [a, clampi(7 - (-1 - d) / 3, 0, 7)]
		if d >= 0 and d < 34:
			if z != h_[-1] and h_[h_.find(z) + 1] - et <= 24 and d >= 12: continue # já arma o próximo
			return [a, 8 + d / 4] if d < 16 else [a, clampi(12 + (d - 16) / 5, 12, 15)]
	return _anda_q()
## prepara, acerta no quadro certo e volta; no especial entra na pose e fica em laço até acabar
## quadro da pancada: nas folhas novas, de 8 desenhos, é sempre o sexto
func _bate() -> int: return 5 if Dados.meta[id + "_ataca"].q.size() == 8 else NOVO[id]
func _quadro_novo() -> Array:
	var ne: int = Dados.meta[id + "_especial"].q.size(); var nl: int = Dados.meta[id + "_esp_l"].q.size(); var na: int = Dados.meta[id + "_anda"].q.size()
	if golpe == "pose": return [id + "_especial", clampi(et * ne / 30, 0, ne - 1)] if et < 46 else _anda_q()
	if golpe == "ocupa" and FAZ.get(id, [""])[0] in ["bate", "conta"]: var nq: int = Dados.meta[id + "_ataca"].q.size(); var uq := et % 65; return [id + "_ataca", clampi(uq * _bate() / 30, 0, nq - 1)] if uq < 44 and FAZ[id][0] == "bate" else _anda_q()
	if golpe in ESPECIAIS or (golpe == "salto" and ataca > 0):
		var e0 := et if golpe != "muda" else et * 2; return [id + "_especial", mini(ne - 1, e0 * ne / 38)] if e0 < 38 else [id + "_esp_l", (e0 - 38) / (5 if nl > 8 else (6 if nl == 6 else 10)) % nl]
	if _batendo() or (golpe in ["murro", "canhao", "guarda", "bote", "socao", "dislike", "pernada", "leque", "lencos", "teleg"] and et < 60):
		var n: int = Dados.meta[id + "_ataca"].q.size(); var im: int = _bate(); var u := et
		if golpe == "investida": return _anda_q()
		if u > 60: u = (u - 60) * 2 # segunda pancada: recomeça da guarda e acerta no mesmo instante de antes
		return [id + "_ataca", clampi(u * im / 38 if u < 38 else im + (u - 38) * (n - 1 - im) / 22, 0, n - 1)]
	return _anda_q()

## o que o subchefe desenha além do corpo: fendas do vazio e os ponteiros de luz do Vigia
func des_extra(j, frente: bool) -> void:
	if not frente:
		for z in fendas: Dados.sp(j, "sb_fenda", mini(4, z.t / 3) if z.t < 15 else (5 + (z.t / 5) % 7 if z.t < 58 else mini(15, 12 + (z.t - 58) / 4)), z.x, z.y + 3, 1, 1.0); j.brilha.append([Vector2(z.x, z.y - 66), Color(.65, .35, 1), 190.0, .7])
		return
	if golpe != "ponteiro" or et <= 40 or et >= 250 + fa * 60 or morre > 0: return
	var q_ := 46 if fa == 0 else 36; var u := (et - 40) % q_; var c0 := Vector2(x, y - 92)
	for z in 2:
		var v := Vector2.from_angle(pont + z * PI); var n := Vector2(-v.y, v.x)
		if u < 28: # mira: traços finos que correm para fora
			for k in 22: var s := 34.0 + fposmod(k * 28.0 + u * 5.0, 600.0); j.draw_line(c0 + v * s, c0 + v * (s + 12), Color(1, .85, .3, .25 + .5 * u / 28.0), 3.0)
		elif u < 42:
			var k := minf(1.0, (u - 27) / 3.0) * clampf((43 - u) / 5.0, 0, 1)
			for w_ in [[15.0, Color(.55, .28, .02, .85)], [11.0, Color(1, .72, .12)], [7.0, Color(1, .93, .5)], [3.0, Color.WHITE]]: j.draw_line(c0 + v * 26, c0 + v * 620, w_[1], w_[0] * 2 * k * (1 + .10 * sin(u * 2.1)))
			for g_ in 9: var s := 60.0 + g_ * 62.0 + fposmod(u * 17.0, 62.0); j.draw_rect(Rect2(c0 + v * s + n * (15.0 if g_ % 2 else -19.0), Vector2(4.5, 4.5)), Color(1, .95, .6))
			j.brilha.append([c0 + v * 220, Color(1, .8, .3), 320.0, .8])
