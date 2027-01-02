class_name Inimigo2 extends RefCounted
## As 37 famílias da segunda leva; 14 delas giram em torno dos poderes do Ricky. Cada uma pede uma jogada diferente. e: Inimigo, j: Jogo.
const TAB := {
	"sapo": [42, 46, 1, true, true, "Sapo-Mola", "Pise nele para voar lá no alto."],
	"ourico": [46, 38, 1, false, true, "Ouriço Rolador", "Vira bola e ricocheteia. Pise quando ele ficar tonto."],
	"balao": [44, 40, 1, true, true, "Baiacu-Balão", "Infla quando você chega perto. Cheio, vira trampolim."],
	"panela": [46, 42, 1, true, true, "Panela de Pressão", "Pise para tampar, chute e deixe explodir nos outros."],
	"bode": [58, 48, 2, false, true, "Bode Bravo", "Investe e só para na parede. Aproveite a tontura."],
	"maoleve": [40, 44, 1, true, true, "Mão-Leve", "Rouba suas moedas e foge. Pegue e receba em dobro."],
	"pingente": [34, 50, 1, false, true, "Pingente", "Fica no teto e despenca quando você passa."],
	"camaleao": [52, 36, 1, true, true, "Camaleão", "Quase invisível. Puxa você com a língua."],
	"clone": [32, 56, 1, true, true, "Clone de Espelho", "Faz tudo ao contrário de você."],
	"ima": [46, 50, 2, true, false, "Ímã Ambulante", "Liga e puxa você para perto."],
	"foguete": [52, 28, 1, true, true, "Foguetinho", "Persegue você, mas faz curva aberta."],
	"moderador": [48, 54, 2, false, true, "Moderador", "Escudo na frente. Ataque por trás ou dê a bundada."],
	"cacto": [42, 66, 3, false, true, "Cacto Empilhado", "Encolhe um pedaço a cada golpe."],
	"ventilador": [40, 52, 1, true, true, "Ventilador Zangado", "O vento dele empurra você para trás."],
	"boneco": [48, 56, 2, true, true, "Boneco de Neve", "Joga neve. Sem a cabeça, sai correndo."],
	"foca": [62, 34, 1, true, true, "Foca-Torpedo", "Pise e chute: ela sai deslizando e derruba todo mundo."],
	"abobora": [44, 44, 1, true, true, "Abóbora Pisca-Pisca", "Acesa queima. Apagada, pode pisar."],
	"vulcao": [52, 50, 2, false, false, "Vulcãozinho", "Entra em erupção de tempos em tempos."],
	"cegonha": [54, 46, 1, true, true, "Cegonha Entregadora", "Solta ovos que viram slime."],
	"tatu": [54, 36, 2, true, false, "Tatu de Cristal", "Devolve qualquer tiro. Vá de pisão."],
	"impressora": [50, 42, 2, true, true, "Impressora", "Imprime cópias dela mesma."],
	"garcom": [42, 54, 1, true, true, "Garçom Cereja", "Arremessa torta de cereja em arco. Abaixe ou pule para o lado."],
	"camera": [46, 48, 1, true, true, "Câmera Fofoqueira", "O flash paralisa. Vire de costas para ela."],
	"arbusto": [44, 42, 1, false, true, "Moita Espinhenta", "Fogo do Cabeludo queima esta e as vizinhas."],
	"mumia": [36, 56, 1, true, true, "Múmia Teimosa", "Sempre levanta de novo, a não ser que queime."],
	"iglu": [54, 38, 2, true, true, "Caracol-Iglu", "Casco de gelo: dois pisões ou um fogo só."],
	"chama": [42, 46, 1, false, false, "Chama Viva", "Só apaga com gelo, água ou o vento da capa."],
	"fantasma": [44, 54, 1, false, true, "Fantasma de Lençol", "Nada encosta nele, só raio. Passe quando ele sumir."],
	"coruja": [42, 48, 1, true, true, "Coruja Sentinela", "Atira em quem vê. Não enxerga o Ninja nem quem agacha."],
	"rochedo": [62, 60, 3, true, false, "Rochedo", "Serve de degrau. Só quebra no soco de pedra."],
	"tornado": [50, 58, 1, false, false, "Tornado de Areia", "Não machuca: joga você para cima. A capa desfaz."],
	"pipa": [42, 42, 1, true, true, "Pipa Cortante", "Mergulha em você. Corte a linha com Ninja ou Capa."],
	"geodo": [48, 46, 3, true, false, "Geodo", "A picareta abre de uma vez e solta moedas."],
	"bateria": [36, 50, 1, false, false, "Pilha Ambulante", "Dá choque. Com raio, sobrecarrega e explode."],
	"aguaviva": [42, 44, 1, false, true, "Água-Viva", "Mora na água. A bolha do Submarino estoura."],
	"elefante": [74, 56, 3, true, true, "Elefante Medroso", "Investe forte, mas morre de medo do Riky Mini."],
	"sorvete": [44, 62, 2, true, true, "Sorvetão", "Joga neve. Derrete no fogo."]}
const VOA := ["balao", "foguete", "cegonha", "fantasma", "coruja", "pipa", "aguaviva"]
static func _para(e, f: Fase) -> void: e.vx = 0; f.anda(e, Ricky.DT)
static func passo(e, j, r: Ricky, f: Fase, dx: float, dy: float, ad: float, vv: float) -> void:
	var fr: int = 1 if dx > 0 else -1; var perto := absf(dy) < 70
	match e.fam:
		"sapo":
			if e.chao:
				e.vx = 0
				if e.et > 62: e.dir = e.seguro(f, fr if ad < 340 else e.dir, 62.0); e.vy = -560; e.vx = e.dir * 120.0 * e.cabe; e.et = 0; e.chao = false
			if f.anda(e, Ricky.DT): e.dir = -e.dir; e.vx = -e.vx
			e.ataca = 0 if e.chao else 2
		"ourico":
			match e.est:
				0:
					e._patrulha(j, 46 * vv); e.pisa = false
					if e.et > 70 and ad < 300 and perto: e._est(1); e.dir = fr
				1: _para(e, f); e.giro += .02 + e.et * .011; if e.et > 26: e._est(2)
				2:
					e.vx = e.dir * 285.0 * vv; e.giro += absf(e.vx) / 60.0 / 29.0
					if e._beira(f): e.dir = -e.dir; e.vx = -e.vx
					if f.anda(e, Ricky.DT): e.dir = -e.dir; j.som("bloco")
					if e.et > 150: e._est(3); e.giro = 0; e.pisa = true
				3: _para(e, f); if e.et > 100: e._est(0)
		"balao":
			var cheio: bool = e.est == 1; e.esc = move_toward(e.esc, 1.55 if cheio else 1.0, .05); e.w = 44 * e.esc; e.h = 40 * e.esc; e.x = e.x0 + sin(e.t * .015) * 60; e.y = e.y0 + sin(e.t * .04) * 22; e.dir = fr
			if not cheio and ad < 170 and e.et > 40: e._est(1); j.som("some")
			elif cheio and e.et > 150: e._est(0)
		"panela":
			if e.est == 0: e._patrulha(j, 70 * vv)
			else:
				if absf(dx) < e.w * .5 + 20 and absf(dy) < 46 and e.et > 14 and absf(e.vx) < 60: e.dir = -fr; e.vx = e.dir * 390.0; e.vy = -140; j.som("bloco")
				e.vx = move_toward(e.vx, 0, 2.0)
				if f.anda(e, Ricky.DT): e.vx = -e.vx * .7
				e.ataca = 2 if (e.et / (6 if e.et < 90 else 3)) % 2 == 0 else 0
				if absf(e.vx) > 170: for o in j.inim: if o != e and o.morre == 0 and absf(o.x - e.x) < (o.w + e.w) * .5 and absf(o.y - e.y) < 46: e.et = 999
				if e.et > 135: _estoura(e, j, 92)
		"bode":
			match e.est:
				0:
					e.pisa = false; e._patrulha(j, 54 * vv)
					if e.et > 60 and ad < 330 and perto: e._est(1); e.dir = fr; j.som("cospe")
				1: e.vx = -e.dir * 24.0; f.anda(e, Ricky.DT); e.ataca = 2; if e.et > 34: e._est(2)
				2:
					e.ataca = 2; e.vx = e.dir * 350.0 * vv
					if e._beira(f): e.vx = 0; e._est(3)
					elif f.anda(e, Ricky.DT): e._est(3); e.vy = -260; j.treme = 6; j.som("impacto"); j.efeito("fx_terra", e.x + e.dir * 24, e.y, .8, e.dir)
					elif e.et > 110: e._est(0)
				3: e.pisa = true; _para(e, f); if e.et > 105: e._est(0)
		"maoleve":
			if e.est == 0: e._patrulha(j, 82 * vv)
			else:
				e.dir = -fr if ad < 420 else e.dir; e.vx = e.dir * 215.0
				if e._beira(f) and not e.rampa: e.vx = 0; if e.et % 50 == 1: e.vy = -420
				f.anda(e, Ricky.DT)
		"pingente":
			match e.est:
				0:
					if e.et == 1 or e.y == e.y0:
						var a := 0.0; while a < 230 and not f.duro_em(e.x, e.y0 - e.h - a - 12): a += 12
						e.y = e.y0 - a + .5
					e.vy = 0; e.dir = fr; e.fere = false; if ad < 74 and dy > 0: e._est(1); j.som("gelo")
				1: e.vy = 0; e.giro = sin(e.et * 1.3) * .08; if e.et > 20: e._est(2); e.fere = true; e.giro = 0
				2: e.vy = minf(e.vy + 6, 800); e.vx = 0; f.anda(e, Ricky.DT); if e.chao: e._est(3); j.som("quebra"); j.efeito("fx_gelo", e.x, e.y + 2, .8); j.treme = 4
				3: e.pisa = true; if e.et < 60: _para(e, f)
				_: pass
			if e.est == 3 and e.et >= 60: e._patrulha(j, 48 * vv)
		"camaleao":
			var v: bool = ad < 190 or e.ataca > 0; e.alfa = move_toward(e.alfa, 1.0 if v else .16, .05); e.fere = e.alfa > .5
			if e.ataca > 0:
				_para(e, f)
				if e.ataca == 22 and ad < 230 and perto and r.inv == 0: r.vx = -fr * 460.0; r.vy = minf(r.vy, -120); j.som("some")
			else:
				e._patrulha(j, 34 * vv); if e.et > 120 and ad < 230 and perto: e.dir = fr; e.ataca = 44; e.et = 0
		"clone":
			e.dir = -r.dir; e.vx = clampf(-r.vx * .85, -230, 230) if ad < 620 else 0.0
			if absf(e.x + e.vx * .1 - e.x0) > 250 or e.chao and f.chao(e.x + signf(e.vx) * 22, e.y - 4, 2) == INF: e.vx = 0
			if e.chao and not r.chao and r.vy < -380 and ad < 520: e.vy = -640; e.chao = false
			f.anda(e, Ricky.DT); if e.t % 7 == 0 and absf(e.vx) > 40: j.faisca(e.x, e.y - 26, Color(.6, .3, 1), 1, 40)
		"ima":
			var c: int = e.t % 250; e._patrulha(j, 38 * vv if c < 120 else 0.0)
			if c >= 120 and ad < 290 and absf(dy) < 130: e.ataca = 2; e.dir = fr; j.puxao -= fr * 8.0; if e.t % 6 == 0: j.faisca(r.x, r.y - 30, Color(.4, .8, 1), 1, 70)
		"foguete":
			if e.est == 0:
				e.y = e.y0 + sin(e.t * .06) * 8
				e.dir = fr
				if ad < 400 and e.et > 20: e._est(1); e.vx = fr * 120.0; e.vy = 0; j.som("voo")
			else:
				var a: float = atan2(e.vy, e.vx); var b: float = atan2(dy - 36, dx); a = rotate_toward(a, b, .024); var v := minf(250.0, 120.0 + e.et * 2.2) * vv; e.vx = cos(a) * v; e.vy = sin(a) * v; e.x += e.vx / 60; e.y += e.vy / 60; e.dir = 1 if e.vx > 0 else -1; e.giro = atan2(e.vy, absf(e.vx)) * e.dir
				if e.t % 5 == 0: j.faisca(e.x - e.dir * 24, e.y - 12, Color(1, .6, .2), 1, 40)
				if e.et > 12 and f.duro_em(e.x + e.dir * 22, e.y - 12) or e.et > 270: _estoura(e, j, 56)
		"moderador":
			if e.et > 75 and e.dir != fr and ad < 380: e.dir = fr; e.et = 0
			elif e.dir == fr: e.et = mini(e.et, 40)
			if ad < 90 and perto and e.dir == fr and e.t % 90 == 0: e.ataca = 24; e.vx = e.dir * 150.0
			if e.ataca > 0: if e._beira(f): e.vx = 0
			if e.ataca > 0: f.anda(e, Ricky.DT)
			elif e._beira(f): _para(e, f)
			else: e.vx = e.dir * 44.0 * vv; if f.anda(e, Ricky.DT): e.dir = -e.dir
		"cacto":
			e.dir = fr; _para(e, f); e.h = 22.0 * e.hp; e.esc = .55 + .15 * e.hp; if e.t % 150 > 120: e.ataca = 2
			if e.t % 150 == 149 and ad < 420: j.som("cospe"); for k in [-1, 0, 1]: j.tiro("t_espinho", e.x + fr * 16, e.y - e.h * .7, fr * 235, k * 78.0, 0, 100)
		"ventilador":
			_para(e, f); if e.t % 220 < 10: e.dir = fr
			if e.t % 220 < 140 and dx * e.dir > 0 and ad < 330 and absf(dy) < 90: j.puxao += e.dir * 9.0; e.ataca = 2; if e.t % 4 == 0 and not j.mudo: j.fx.append({"k": "po", "x": e.x + e.dir * 26, "y": e.y - 20 - randf() * 34, "vx": e.dir * 380.0, "vy": 0.0, "t": 0, "d": 34, "r": 3.0, "c": Color(1, 1, 1, .7)})
		"boneco":
			if e.est == 0:
				e.dir = fr; _para(e, f); if e.t % 115 > 90: e.ataca = 2
				if e.t % 115 == 114 and ad < 430: j.tiro("t_neve", e.x, e.y - 48, clampf(dx, -330, 330), -400, 900); j.som("cospe"); e.ataca = 20
			else: e._patrulha(j, 165 * vv)
		"foca":
			match e.est:
				0: e._patrulha(j, 62 * vv); e.fere = true
				1:
					_para(e, f); e.fere = false; e.pisa = true
					if e.et > 16 and absf(dx) < e.w * .5 + 16 and absf(dy) < 44: e._est(2); e.dir = -fr; j.som("bloco")
					elif e.et > 260: e._est(0)
				2:
					e.vx = e.dir * 430.0; e.fere = e.et > 16; if f.anda(e, Ricky.DT): e.dir = -e.dir; j.som("bloco")
					for o in j.inim: if o != e and o.morre == 0 and absf(o.x - e.x) < (o.w + e.w) * .5 and absf(o.y - e.y) < 46: o.leva(j, "capa", 3); j.efeito("fx_luz", o.x, o.y - 20, .7)
					if e.et > 220: e._est(0)
		"abobora":
			var ac: bool = e.t % 210 < 115; e.pisa = not ac; e.tom = Color.WHITE if ac else Color(.55, .5, .62); e.ataca = 2 if ac else 0
			if e.chao:
				e.vx = 0; if e.et > (44 if ac else 80): e.et = 0; e.vy = -470; e.dir = e.seguro(f, fr if ad < 360 else e.dir, 56.0 if ac else 32.0); e.vx = e.dir * (130.0 if ac else 70.0) * e.cabe; e.chao = false
			if f.anda(e, Ricky.DT): e.dir = -e.dir; e.vx = -e.vx
		"vulcao":
			_para(e, f); var c: int = e.t % 190; if c > 140: e.ataca = 2; if c % 6 == 0: j.faisca(e.x, e.y - 50, Color(1, .5, .1), 2, 90)
			if c == 189 and ad < 520: j.som("fogo"); j.treme = 4; j.efeito("fx_boom", e.x, e.y - 34, .8); for k in [-2, -1, 1, 2]: j.tiro("t_rocha", e.x, e.y - 54, k * 78.0, -500, 900)
		"cegonha":
			e.x = e.x0 + sin(e.t * .013) * 180; e.y = e.y0 + sin(e.t * .05) * 12; e.dir = 1 if cos(e.t * .013) > 0 else -1
			if e.et > 170 and ad < 330 and e.est < 2 and dy > 40: e.et = 0; e.est += 1; var b := Inimigo.novo("slime", e.x, e.y + 16); b.esc = .62; b.w *= .62; b.h *= .62; b.inv = 20; j.novos.append(b); j.som("cospe")
		"tatu":
			if e.est == 0:
				e.pisa = true
				e._patrulha(j, 50 * vv)
				if e.et > 110 and ad < 420: e._est(1); e.dir = fr
			else: # bolinha: percorre o chão, vira na beirada e bate na parede
				e.pisa = false; e.vx = move_toward(e.vx, e.dir * 205.0, 14); if e._beira(f) and not e.rampa: e.dir = -e.dir; e.vx = e.dir * 90.0
				e.giro += absf(e.vx) / 60.0 / 23.0
				if f.anda(e, Ricky.DT): e.dir = -e.dir; e.vx = e.dir * 90.0; j.som("bloco")
				if e.chao and e.t % 9 == 0: j.poeira(e.x - e.dir * 14, e.y, 1)
				if e.et > 210 and e.chao: e._est(0); e.giro = 0
		"impressora":
			if e.est == 9: e._patrulha(j, 92 * vv); return
			e.dir = fr; _para(e, f); if e.t % 180 > 146: e.ataca = 2
			if e.t % 180 == 179 and ad < 430 and e.est < 3 and not f.duro_em(e.x + fr * 40, e.y - 16): e.est += 1; var b := Inimigo.novo("impressora", e.x + fr * 34, e.y - 8); b.est = 9; b.esc = .6; b.w *= .6; b.h *= .6; b.hp = 1; b.dir = fr; b.vy = -260; b.inv = 16; j.novos.append(b); j.som("item")
		"arbusto", "iglu": e._patrulha(j, (42 if e.fam == "arbusto" else 28) * vv)
		"mumia":
			if e.est == 0:
				e.fere = true
				e.pisa = true
				e.giro = 0
				if e.ataca == 0: e._patrulha(j, 58 * vv)
				else: _para(e, f)
				if e.et % 80 == 70 and ad < 360 and perto: e.dir = fr
				if e.t % 190 == 160 and ad < 330 and perto: e.dir = fr; e.ataca = 30 # estica a faixa e recolhe
				if e.ataca > 0: e.vx = 0
				if e.ataca == 12: j.tiro("t_faixa", e.x + fr * 20, e.y - 34, e.dir * 300.0, 0, 0, 96).volta = 7.0; j.som("some")
			else: _para(e, f); e.fere = false; e.pisa = false; if e.et > 210: e._est(0); j.som("some")
		"chama":
			if e.chao: e.vx = 0; if e.et > 48: e.et = 0; e.vy = -430; e.dir = fr if ad < 360 else -e.dir; e.vx = e.dir * 105.0; e.chao = false
			if f.anda(e, Ricky.DT): e.dir = -e.dir; e.vx = -e.vx
			if e.t % 5 == 0: j.faisca(e.x, e.y - 40, Color(1, .6, .15), 1, 60)
		"fantasma":
			var c: int = e.t % 230; e.fere = c < 135; e.alfa = 1.0 if c < 120 else (.22 if c < 215 else .6); e.dir = fr
			if ad < 440: e.x += fr * 40.0 * vv / 60; e.y += clampf(dy - 12, -34, 34) / 60
			e.y += sin(e.t * .05) * .5
		"coruja":
			e.y = e.y0 + sin(e.t * .04) * 6; e.dir = fr; var ve: bool = ad < 420 and absf(dy) < 260 and r.poder != "ninja" and not r.agachado
			e.est = 1 if ve else 0; if not ve: e.et = mini(e.et, 40)
			if ve and e.et > 90: e.ataca = 2
			if e.et > 128: e.et = 0; if ve: var a: float = atan2(dy - 30, dx); j.tiro("t_pena", e.x + fr * 18, e.y - 22, cos(a) * 205, sin(a) * 205, 0); j.som("cospe")
		"rochedo": e._patrulha(j, 26 * vv)
		"tornado":
			e.fere = false; var al: float = e.x0 + sin(e.t * .016) * 110; e.vx = (al - e.x) * 6; if e._beira_em(f, signf(e.vx)): e.vx = 0
			f.anda(e, Ricky.DT); e.dir = 1 if cos(e.t * .016) >= 0 else -1; if e.t % 4 == 0: j.faisca(e.x, e.y - randf() * 50, Color(.9, .75, .45), 1, 120)
			if ad < 30 and dy <= 4 and dy > -66 and r.vy > -500 and r.voo == 0 and r.poder != "gigante" and r.borda == 0: r.vy = -860; r.chao = false; r.coiote = 0; r.bunda = 0; r.pulos = 0; j.som("voo"); e.ataca = 33
			e.junta = clampi(e.junta + (1 if e.ataca == 0 and ad < 96 and absf(dy) < 70 else -2), 0, 20) # encolhe juntando força quando alguém chega perto
		"pipa": # plana, avisa tremendo e faz o rasante: desce em arco até o Ricky e sobe do outro lado
			if e.est == 0:
				e.x = lerpf(e.x, e.x0 + sin(e.t * .018) * 90, .12); e.y = lerpf(e.y, e.y0 + sin(e.t * .043) * 18, .12)
				e.dir = 1 if cos(e.t * .018) > 0 else -1; e.giro = lerpf(e.giro, sin(e.t * .05) * .10, .1)
				if e.et > 70 and ad < 430 and dy > 10 and dy < 380: e._est(1); e.dir = fr; j.som("pena")
			elif e.est == 1: # aviso
				e.x += sin(e.et * 2.4) * 2.2; e.y -= .7; e.dir = fr; e.giro = lerpf(e.giro, -.35 * fr, .15)
				if e.et > 26: e._est(2); e.vx = e.x; e.vy = e.y; e.alvo_x = clampf(r.x + r.vx * .30, e.x - 380, e.x + 380); e.alvo_y = r.y - 14; e.dir = 1 if e.alvo_x > e.x else -1; j.som("voo")
			elif e.est == 2:
				var k: float = e.et / 34.0; e.ataca = 2; var ax: float = e.x; var ay: float = e.y
				e.x = lerpf(e.vx, e.alvo_x, k); e.y = e.alvo_y - (1.0 - k) * (1.0 - k) * (e.alvo_y - (e.vy if k < 1.0 else e.y0))
				e.giro = clampf(atan2(e.y - ay, absf(e.x - ax) + .1), -1.2, 1.2) * e.dir
				if e.et % 4 == 0: j.faisca(e.x - e.dir * 14, e.y - 12, Color(1, .8, .5), 1, 80)
				if k >= 2.0 or f.duro_em(e.x + e.dir * 20, e.y - 16): e._est(3)
			else: e.x = lerpf(e.x, e.x0 + sin(e.t * .018) * 90, .035); e.y = lerpf(e.y, e.y0 + sin(e.t * .043) * 18, .05); e.giro = lerpf(e.giro, 0.0, .08); if e.et > 80: e._est(0)
		"geodo": # soco de pedra: arma, avisa e bate só na frente
			if e.ataca == 0:
				e._patrulha(j, 32 * vv)
				if e.et > 120 and ad < 105 and perto and e.chao: e.ataca = 42; e.et = 0; e.dir = fr
			else: _para(e, f)
			if e.ataca == 15: j.som("impacto"); j.treme = maxi(j.treme, 3); if dx * e.dir > 0 and ad < 92 and perto: j.machuca("soco de pedra")
		"bateria":
			if e.est == 0:
				if e.ataca == 0: e._patrulha(j, 56 * vv)
				else: _para(e, f)
				if e.t % 9 == 0: j.faisca(e.x, e.y - 46, Color(1, .9, .3), 1, 90)
				if e.et > 150 and ad < 130 and perto: e.ataca = 44; e.et = 0; e.dir = fr; j.som("clique", 1.6)
				if e.ataca > 0: e.vx = 0
				if e.ataca == 16: j.som("raio"); j.efeito("fx_raio", e.x, e.y - 4, 1.1); if ad < 74 and perto: j.machuca("choque")
			else: _para(e, f); e.tom = Color(2, 2, 1.2) if (e.et / 4) % 2 == 0 else Color.WHITE; if e.et > 48: _estoura(e, j, 104); j.efeito("fx_raio", e.x, e.y - 24, 1.8)
		"aguaviva":
			var ny: float = e.y0 + sin(e.t * .03) * 44; if f.molhado(e.x, ny - 40) != 0 and f.molhado(e.x, ny - 6) != 0: e.y = ny
			if ad < 260 and f.molhado(e.x + fr * 26, e.y - 20) != 0: e.x += fr * 26.0 * vv / 60
			e.dir = fr
		"elefante":
			var medo: bool = r.poder == "mini" and ad < 340
			if medo: e.fere = false; e.dir = -fr; e.vx = e.dir * 250.0; if e._beira(f): e.vx = 0
			if medo:
				f.anda(e, Ricky.DT)
				if e.t % 40 == 0: j.som("some")
			elif e.est == 0:
				e.fere = true
				e._patrulha(j, 52 * vv)
				if e.et > 90 and ad < 300 and perto: e._est(1); e.dir = fr
			elif e.est == 1:
				_para(e, f)
				e.ataca = 2
				if e.et > 40: e._est(2)
			else: e.vx = e.dir * 240.0 * vv; if e._beira(f): e.vx = 0; e._est(0)
			if e.est == 2 and not medo: if f.anda(e, Ricky.DT) or e.et > 90: e._est(0)
		"sorvete":
			e._patrulha(j, 44 * vv); if e.t % 140 > 114: e.ataca = 2
			if e.t % 140 == 139 and ad < 420: j.tiro("t_sorvete", e.x, e.y - 58, clampf(dx, -320, 320), -400, 900); j.som("cospe"); e.ataca = 20
		"garcom":
			e._patrulha(j, 48 * vv); if e.t % 125 > 100: e.ataca = 2; e.vx = 0; e.dir = fr
			if e.t % 125 == 124 and ad < 420: j.tiro("t_torta", e.x + fr * 16, e.y - 50, clampf(dx * 1.05, -330, 330), -420, 900); j.som("cospe")
		"camera":
			var c: int = e.t % 200; e._patrulha(j, 48 * vv if c < 140 else 0.0)
			if c > 140: e.ataca = 2; e.dir = fr; if c % 8 == 0: j.som("clique", 1.5)
			if c == 190 and ad < 460:
				j.som("raio"); j.efeito("fx_luz", e.x + fr * 14, e.y - 44, 2.0)
				if ad < 290 and absf(dy) < 130 and r.dir == -fr and r.inv == 0 and r.chao: r.trava = 50; r.vx = 0; j.diz("FLASH! Vire de costas para a câmera!")
static func _estoura(e, j, raio: float) -> void:
	j.explode(e.x, e.y - 18, raio); e.some = true
	for o in j.inim: if o != e and o.morre == 0 and Vector2(o.x - e.x, o.y - e.y).length() < raio + 30: o.leva(j, "capa", 3)
## devolve 1: aceitou sem morrer, 0: bloqueou, -1: segue a regra comum
static func leva(e, j, de: String, n: int) -> int:
	var fr: int = 1 if j.r.x > e.x else -1; var tiro := de in ["fogo", "raio"]
	match e.fam:
		"sapo": if de == "pisao": e.et = 0; j.som("bloco"); return 1
		"panela": if de == "pisao" and e.est == 0: e._est(1); e.fere = false; e.pisa = false; e.vx = 0; j.som("quebra"); return 1
		"foca":
			if de == "pisao": e._est(1 if e.est != 1 else 2); e.fere = false; e.dir = -fr; j.som("bloco"); return 1
		"moderador": if e.dir == fr and (tiro or de == "soco"): j.som("bloco"); j.faisca(e.x + e.dir * 24, e.y - 30, Color(1, .9, .4), 6); return 0
		"tatu": if tiro: j.som("bloco"); j.tiro("t_caco", e.x + fr * 30, e.y - 24, fr * 300, -40, 0, 90); e.ataca = 20; e.dir = fr; return 0
		"arbusto":
			if de == "fogo" and e.hp <= n: j.efeito("fx_boom", e.x, e.y, .9); e.hp = 0; for o in j.inim: if o != e and o.fam == "arbusto" and o.morre == 0 and o.hp > 0 and absf(o.x - e.x) < 230: o.leva(j, "fogo")
		"mumia":
			if e.est == 1 and de != "fogo" and de != "especial": return 0
			if not de in ["fogo", "especial"] and n < 3: e._est(1); e.fere = false; e.pisa = false; j.som("quebra"); return 1
		"iglu", "sorvete": if de == "fogo": j.efeito("fx_agua", e.x, e.y, .8); return 2
		"chama": if not de in ["gelo", "especial", "capa"]: j.som("bloco"); return 0
		"fantasma": if not de in ["raio", "especial"] and n < 3: j.som("some"); return 0
		"rochedo":
			if de == "pisao": j.som("bloco"); return 1
			if n < 2 or de == "capa" and n < 3: j.som("bloco"); return 0
		"tornado": if not de in ["capa", "especial"]: return 0
		"geodo": if n >= 3: for k in 5: j.moeda(e.x - 40 + k * 20, e.y - 30)
		"bateria": if de == "raio" and e.est == 0: e._est(1); e.vx = 0; j.som("raio"); return 1
		"boneco":
			if tiro and de == "fogo": return -1 if e.hp <= n else 2
			if e.est == 0 and e.hp > n: e.est = 1; e.h = 38; e.esc = .8
	return -1
