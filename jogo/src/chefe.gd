class_name Chefe extends RefCounted
## Chefes de castelo (9) e guardiões de forte. Cada um tem um roteiro de golpes por fase de combate e fala com o jogador.
## [nome, título, largura, altura, vida, roteiros por fase, projétil, cor da luz, falas (entrada, 2ª fase, 3ª fase, derrota)]
const TAB := {
	"trollzito": ["Trollzito", "Rei do Caps Lock", 66, 100, 5, [["grito", "anda", "bumer"], ["grito", "coluna", "bumer", "anda"], ["bumer", "grito", "salto", "coluna"]], "grito", Color(.4, .8, 1), ["CHEGOU O REI! ISSO AQUI É TUDO MEU!", "CAPS LOCK NÃO É TECLA, É ESTILO DE VIDA!", "AGORA EM NEGRITO!!!", "ok... falei baixinho agora."]],
	"moneycoach": ["Moneycoach", "Barão do Pix", 74, 96, 6, [["leque", "quica", "anda"], ["quica", "chuva", "investida"], ["chuva", "quica", "leque", "investida"]], "nota", Color(1, .85, .3), ["Três moedas e eu te ensino a ganhar de mim!", "O Pix é agora! A aula é quando der!", "ÚLTIMAS VAGAS PARA APANHAR DE MIM!", "Devolvo... em doze vezes."]],
	"climatico": ["Climático", "Profeta da Previsão", 68, 92, 6, [["coluna", "anda", "vento"], ["vento", "leque", "coluna"], ["coluna", "vento", "salto", "leque"]], "cristal_gelo", Color(.5, .85, 1), ["A previsão é clara: você vai escorregar.", "Frente fria chegando! A minha!", "ERREI A CHUVA, MAS NÃO ERRO VOCÊ!", "Tempo... instável."]],
	"teorico": ["Teórico", "Mestre das Conspirações", 66, 94, 7, [["teleg", "some", "anda"], ["some", "teleg", "some", "roda"], ["some", "roda", "some", "teleg", "coluna"]], "olho_t", Color(.7, .4, 1), ["Coincidência você chegar justo agora? Eu acho que não!", "Conte os dedos do pé! VIU? CINCO! De novo cinco!", "QUEM LUCRA COM O SEU PULO?!", "Eu sabia... era tudo verdade."]],
	"ragegamer": ["Ragegamer", "Vulcão do Rage", 70, 96, 8, [["investida", "onda", "anda"], ["salto", "quica", "investida"], ["investida", "salto", "onda", "quica"]], "furia_p", Color(1, .4, .2), ["Foi LAG! Aquela última não valeu!", "Esse controle tava com DEFEITO DE FÁBRICA!", "CALMO?! EU TÔ CALMÍSSIMO!", "Boa partida... vai."]],
	"guruzinha": ["Guruzinha", "Mestra do Hype", 64, 88, 7, [["roda", "voo", "leque"], ["voo", "roda", "teleg"], ["roda", "voo", "coluna", "roda"]], "orbe_h", Color(1, .5, .9), ["Vibra comigo! Mais alto!", "Se não postou, não aconteceu!", "EU SOU LUZ! E luz também QUEIMA!", "Acabou o brilho..."]],
	"haterzinho": ["Haterzinho", "Senhor dos Comentários", 66, 100, 7, [["quica", "leque", "anda"], ["some", "quica", "chuva"], ["quica", "chuva", "some", "leque"]], "hate", Color(.4, .6, 1), ["Já vi melhores. Bem melhores.", "Vim só pra dizer que não vim!", "UNFOLLOW! UNFOLLOW! UNFOLLOW!", "Tá... até que foi legal."]],
	"botnet": ["BotNÉT", "Enxame de Bots", 72, 96, 8, [["laser", "invoca", "anda"], ["laser", "roda", "invoca"], ["laser", "coluna", "laser", "roda", "invoca"]], "nucleo", Color(1, .35, .3), ["CARREGANDO VITÓRIA... 1%", "ERRO 404: PIEDADE NÃO ENCONTRADA", "PROVE QUE VOCÊ NÃO É UM ROBÔ. EU NÃO CONSEGUI.", "DESLI... GANDO..."]],
	"rainha": ["Feiticeira Tiktoker", "A Dona do Algoritmo", 72, 92, 12, [["arco", "salto", "anda", "leque"], ["giro", "onda", "chuva", "salto"], ["laser", "invoca", "salto", "chuva", "giro"]], "morango", Color(1, .16, .22), ["Um sujeito de óculos no MEU estúdio? Sem permuta?!", "Eu não caio, meu amor. Eu faço CORTE!", "Cansei de ser fofa. MODO SEM FILTRO!", "Alguém... edita... essa parte..."]],
	"rainhaf": ["Feiticeira Viral", "Quarta forma: cem por cento patrocinada", 112, 136, 10, [["banana", "uvas", "anda", "abacaxi"], ["laranja", "cereja", "salto", "melancia", "abacaxi"], ["salada", "kiwi", "banana", "uvas", "laranja", "salto", "cereja"]], "fruta_laranja", Color(1, .2, .25), ["Todo presente que mandaram agora é MEU PODER!", "Vou te transformar em ANÚNCIO!", "CHUVA DE PRESENTES! E o frete é POR SUA CONTA!", "Espera... quem tá mexendo na TOMADA?!"]]}
const MINI := {"cogumelo": ["Cogumelo Ancião", ["salto", "anda", "leque"], "tiro_verde"], "escaravelho": ["Escaravelho-Mor", ["investida", "anda", "arco"], "tiro_verde"], "pinguim": ["Marechal Pinguim", ["arco", "salto", "arco"], "neve"], "lanterna": ["Lanterna Maldita", ["voo", "leque", "some"], "tiro_roxo"], "caranguejo": ["Carapaça de Lava", ["investida", "arco", "onda"], "tiro_verm"], "abelha": ["Abelha-Rainha", ["voo", "invoca", "leque"], "tiro_verde"], "quartzo": ["Titã de Quartzo", ["onda", "salto", "anda"], "tiro_roxo"], "vigia": ["Vigia-Mestre", ["voo", "roda", "chuva"], "lamina"], "cavaleiro": ["Cavaleiro do Vazio", ["investida", "salto", "leque"], "tiro_roxo"]}
const INVOCA := {"botnet": "drone", "rainha": "moranguinho", "abelha": "abelha"}
var id := ""; var nome := ""; var titulo := ""; var falas := []; var mini := false; var x := 0.0; var y := 0.0; var vx := 0.0; var vy := 0.0; var w := 80.0; var h := 80.0; var dir := -1; var hp := 6; var maxhp := 6
var chao := false; var rampa := false; var t := 0; var et := 0; var golpe := "entra"; var ig := 0; var rot := []; var tk := ""; var inv := 0; var morre := 0; var ataca := 0; var alfa := 1.0; var fere := true; var esc := 1.0; var y0 := 0.0; var fogo := 0; var som_fim := false; var cor_luz := Color(1, .6, .5); var fa := 0; var alvos := []
static func novo(k: String, px: float, py: float, m: bool) -> Chefe:
	var c := Chefe.new(); c.id = k; c.mini = m; c.x = px; c.y = py; c.y0 = py
	if m:
		var d: Array = MINI[k]; var b: Array = Inimigo.TAB[k]; c.nome = d[0]; c.titulo = "Guardião do forte"; c.rot = [d[1], d[1], d[1]]; c.tk = d[2]; c.hp = 4; c.esc = 2.0; c.w = b[0] * 1.6; c.h = b[1] * 1.6
	else: var d: Array = TAB[k]; c.nome = d[0]; c.titulo = d[1]; c.w = d[2]; c.h = d[3]; c.hp = d[4]; c.rot = d[5]; c.tk = d[6]; c.cor_luz = d[7]; c.falas = d[8]
	c.maxhp = c.hp; return c
func fase() -> int: return 0 if hp > maxhp * .66 else (1 if hp > maxhp * .33 else 2)
func _prox() -> void:
	var l: Array = rot[fa]; ig = (ig + 1) % l.size(); golpe = l[ig]; et = 0; ataca = 0; vx = 0
func _muda_fase(j) -> void:
	fa = fase(); golpe = "muda"; et = 0; ig = -1; vx = 0; inv = 100; alfa = 1; fere = true; j.tiros.clear(); j.marcas.clear(); j.raios.clear()
	if falas.size() > fa: j.fala(falas[fa], nome)
	if id == "rainha": w = [72.0, 80.0, 104.0][fa]; h = [92.0, 100.0, 128.0][fa]
func passo(j) -> void:
	var r: Ricky = j.r; var f: Fase = j.f; var dx := r.x - x; var fr: int = 1 if dx > 0 else -1; t += 1; et += 1; var p := 1.0 + fa * .16
	if inv > 0: inv -= 1
	if ataca > 0: ataca -= 1
	if morre > 0: morre += 1; vy += 40; vx = 0; f.anda(self, Ricky.DT); if morre % 9 == 0 and morre < 100: j.explode(x + randf_range(-w, w) * .5, y - randf() * h, 0)
	if morre > 0: return
	if golpe != "voo": vy = minf(vy + 40, 780)
	match golpe:
		"entra":
			dir = fr; f.anda(self, Ricky.DT)
			if et == 6 and not falas.is_empty() and not j.conversou: j.fala(falas[0], nome)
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
		"tonto": f.anda(self, Ricky.DT); if et > 70: _prox()
		"salto":
			if et == 24: vy = -930; chao = false; vx = clampf(dx * 1.05, -330, 330); dir = fr; ataca = 60
			f.anda(self, Ricky.DT)
			if et > 30 and chao: j.efeito("fx_terra", x, y + 4, 1.8); j.treme = 12; j.som("impacto"); vx = 0; for s in [-1, 1]: j.tiro("onda", x + s * w * .5, y, s * 230 * p, 0, 0, 70)
			if et > 30 and chao: golpe = "tonto"; et = 20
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
			vx = 0; f.anda(self, Ricky.DT); dir = fr; ataca = 2; if et in [[50], [44, 88], [36, 72, 108]][fa]: j.som("cospe"); j.tiro(tk, x + dir * w * .3, y - h, dir * 120, -200, 0, 200).guia = 4.2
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
	if golpe in ["leque", "arco", "onda", "roda", "invoca", "chuva", "grito", "bumer", "quica", "coluna", "teleg", "banana", "uvas", "abacaxi", "laranja", "cereja", "melancia", "kiwi", "salada"] and et > 130 / p: _prox()
func leva(j, de: String, n := 1) -> bool:
	if inv > 0 or morre > 0 or alfa < .7 or golpe in ["entra", "vencida"]: return false
	if de == "fogo":
		fogo += 1; j.som("acerta"); if fogo < 3: return true
		fogo = 0
	hp -= n; inv = 80; j.efeito("fx_luz", x, y - h * .6, 1.1); j.som("chefe_dano"); j.treme = 8; j.vento = 0; j.congela_t = 5
	if hp <= 0 and id == "rainhaf": # a última cartada é do liquidificador
		hp = 0; golpe = "vencida"; et = 0; vx = 0; ataca = 0; j.tiros.clear(); j.marcas.clear(); j.congela_t = 16; j.fala(falas[3], nome); j.fim_rainha(); return true
	if hp <= 0:
		morre = 1; ataca = 0; alfa = 1; j.tiros.clear(); j.marcas.clear(); j.raios.clear(); j.congela_t = 16
		if falas.size() > 3: j.fala(falas[3], nome)
	elif not mini and fase() > fa: _muda_fase(j)
	elif golpe != "voo": golpe = "tonto"; et = 36
	return true
func quadro() -> Array:
	var p := id + ("G" if mini and Dados.meta.has(id + "G_anda") else ""); if id == "rainha": p = ["rainha", "rainha2", "rainha3"][fa]
	if morre > 0 or golpe == "vencida": return [p + "_morto", 0]
	if ataca > 0 and Dados.meta.has(p + "_ataca"): return [p + "_ataca", (t / (6 if golpe != "giro" else 3)) % Dados.meta[p + "_ataca"].q.size()]
	return [p + "_anda", (t / (6 if absf(vx) > 20 else 11)) % Dados.meta[p + "_anda"].q.size()]
