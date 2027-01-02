class_name Inimigo extends RefCounted
## As 33 primeiras famílias de inimigos (as outras 23 estão em inimigo2.gd). TAB: [largura, altura, vida, pode pisar, fogo fere, nome]
const TAB := {
	"cogumelo": [40, 34, 1, true, true, "Cogumelo Saltador"], "besouro": [44, 32, 1, false, true, "Besouro Espinhudo"], "abelha": [32, 30, 1, true, true, "Abelha Elétrica"],
	"morcego": [42, 28, 1, true, true, "Morcego de Caverna"], "lanterna": [30, 40, 1, false, true, "Fantasma-Lanterna"], "lesma": [48, 34, 2, true, true, "Lesma de Pedra"],
	"toupeira": [44, 26, 1, true, true, "Toupeira Mineradora"], "caranguejo": [46, 30, 1, true, false, "Caranguejo Vulcânico"], "planta": [36, 42, 1, true, true, "Planta Cuspidora"],
	"corvo": [40, 30, 1, true, true, "Corvo Ladrão"], "peixe": [40, 36, 1, true, true, "Peixe-Bomba"], "polvo": [40, 44, 1, true, true, "Polvo de Gelo"],
	"aranha": [42, 30, 1, true, true, "Aranha de Teia"], "esqueleto": [32, 50, 1, true, true, "Esqueleto Corredor"], "olho": [38, 38, 1, true, true, "Olho Flutuante"],
	"slime": [42, 26, 1, true, true, "Slime Ácido"], "escorpiao": [48, 30, 1, true, true, "Escorpião do Deserto"], "escaravelho": [50, 28, 2, true, false, "Escaravelho Blindado"],
	"areia": [40, 46, 1, false, true, "Espírito de Areia"], "lobo": [54, 34, 1, true, true, "Lobo Congelado"], "pinguim": [36, 46, 1, true, true, "Pinguim Arremessador"],
	"brasa": [46, 36, 2, true, false, "Dragãozinho de Brasa"], "morcristal": [40, 30, 1, true, true, "Morcego Cristalino"], "quartzo": [58, 48, 3, true, true, "Golem de Quartzo"],
	"drone": [32, 30, 1, true, true, "Drone Sentinela"], "patrulha": [42, 42, 2, true, true, "Robô Patrulheiro"], "torre": [46, 36, 3, false, true, "Torre de Canhão"],
	"raio": [50, 34, 1, true, true, "Nuvem Relâmpago"], "cavaleiro": [40, 54, 2, true, true, "Cavaleiro Sombrio"], "mimico": [46, 34, 2, true, true, "Mímico"], "vigia": [44, 28, 1, true, true, "Vigia Alado"], "moranguinho": [40, 38, 1, true, true, "Rosa-Soldado"], "morangovoa": [44, 36, 1, true, true, "Coração Alado"],
	"cbdrone": [64, 34, 1, true, true, "Drone Propaganda"], "cbrato": [64, 34, 1, true, true, "Rato de Cabo"], "cbtv": [54, 54, 2, true, true, "Televisão Zumbi"], "cbcao": [66, 48, 2, true, true, "Cão de Guarda 2.0"],
	"cbninja": [46, 62, 2, true, true, "Ninja Holográfico"], "cbcaveira": [42, 44, 1, true, true, "Caveira Bugada"], "cbtanque": [62, 66, 3, true, true, "Tanque de Spam"], "cbbomba": [40, 44, 1, true, true, "Bomba Saltadora"]}
## robôs da cidade secreta: cada um pensa como um inimigo conhecido, com corpo próprio
const IA := {"cbdrone": "drone", "cbrato": "lobo", "cbtv": "patrulha", "cbcao": "escorpiao", "cbninja": "cavaleiro", "cbcaveira": "olho", "cbtanque": "quartzo", "cbbomba": "cogumelo"}
var ia := ""; var at0 := 0; var at1 := 0; var junta := 0
const FIXO := ["torre", "cacto", "rochedo", "aranha", "peixe", "pipa", "aguaviva", "mimico", "arbusto", "vulcao", "toupeira", "impressora"]
const VOA := ["abelha", "morcego", "lanterna", "corvo", "peixe", "aranha", "olho", "morcristal", "drone", "raio", "vigia", "areia", "morangovoa"]
var trilha := [] # toupeira: terra levantada por onde ela passou: [x, y, idade, peça]
var alvo_x := 0.0; var alvo_y := 0.0; var pod := ""
var fam := ""; var x := 0.0; var y := 0.0; var x0 := 0.0; var y0 := 0.0; var vx := 0.0; var vy := 0.0; var w := 40.0; var h := 32.0
var dir := -1; var hp := 1; var t := 0; var est := 0; var et := 0; var chao := false; var rampa := false; var g := false; var esc := 1.0
var pisa := true; var fogo := true; var fere := true; var inv := 0; var morre := 0; var ataca := 0; var some := false; var giro := 0.0; var voa := false; var alfa := 1.0; var gelo := 0; var recuo := 0.0; var tom := Color.WHITE; var roubo := 0; var como := ""; var qm := ["", 0]; var lado := 1; var fim := false

static func novo(fa: String, px: float, py: float, gr := false) -> Inimigo:
	var e := Inimigo.new(); var d: Array = TAB[fa] if TAB.has(fa) else Inimigo2.TAB[fa]; e.fam = fa; e.ia = IA.get(fa, fa); e.x = px; e.y = py; e.x0 = px; e.y0 = py; e.g = gr; e.esc = 1.0
	var k := 1.25 if gr else 1.0
	e.w = d[0] * k; e.h = d[1] * k; e.hp = d[2] + (1 if gr else 0); e.pisa = d[3]; e.fogo = d[4]; e.voa = e.ia in VOA or fa in Inimigo2.VOA; e.t = int(px) % 60; e.lg = e.w * .5
	var mt: Dictionary = Dados.meta.get(fa + "_anda", {})
	if not e.voa and mt.has("q"): e.lg = clampf(mt.q[0][2] * mt.k * k * .46, e.w * .5, e.w * .5 + 14)
	return e

func fogo_ok() -> bool: return not (fam == "toupeira" and est == 0) and not (fam in ["polvo", "lobo", "pinguim"])
func _est(n: int) -> void: est = n; et = 0
func _beira(f: Fase) -> bool: return chao and f.chao(x + dir * (w * .5 + 6), y - 4, 2) == INF
## para que lado o salto cai em chão firme; sem nenhum, pula no lugar (cabe = 0)
var cabe := 1.0; var lg := 20.0 # lg: meia largura do desenho, para o braço não entrar na parede
func seguro(f: Fase, d: int, a: float) -> int:
	cabe = 1.0
	for s in [d, -d]:
		var v := true
		for k in [a * .5, a, a + w * .5]: if f.chao(x + s * k, y - 60, 5) == INF: v = false
		if v: return s
	cabe = 0.0; return d
func _patrulha(j, v: float) -> void:
	if _beira(j.f) and not rampa: dir = -dir
	vx = dir * v
	if j.f.anda(self, Ricky.DT): dir = -dir

func passo(j) -> void:
	var r: Ricky = j.r; var f: Fase = j.f; var dx := r.x - x; var dy := r.y - y; var ad := absf(dx); t += 1; et += 1; rel += _ritmo()
	if inv > 0: inv -= 1
	if ataca > at0: at0 = ataca
	at1 = at1 + 1 if ataca > 0 else 0
	if ataca > 0: ataca -= 1
	if ataca == 0: at0 = 0
	if morre > 0:
		if como != "": Morte.passo(j, self); return
		morre += 1; vy += 40; y += vy / 60.0; x += vx / 60.0; giro += .12 if voa else 0.0
		if morre > (40 if voa else 26): some = true
		return
	if recuo != 0: # levou e não caiu: é empurrado, para na parede e na beirada
		var nr := recuo * Ricky.DT; var pr := x + nr + signf(nr) * w * .5
		if f.duro_em(pr, y - 8 - (12 if rampa else 0)) or f.duro_em(pr, y - h + 4) or not voa and f.chao(x + nr, y - 4, 2) == INF: recuo = 0.0
		else: x += nr; recuo = move_toward(recuo, 0, 26)
	var vv := 1.2 if g else 1.0; var frente: int = 1 if dx > 0 else -1
	if not voa and fam != "aranha": vy = minf(vy + 2400 / 60.0, 780)
	match ia:
		"cogumelo", "moranguinho":
			if fam == "cogumelo" and ataca > 0: # agacha, estufa o chapéu e solta a nuvem de esporos
				vx = 0; f.anda(self, Ricky.DT)
				if ataca == 14:
					j.som("ch_murcha", 1.35); j.faisca(x, y - 40, Color("8ee06a"), 12, 120); for s in 3: var a := -PI * (.16 + s * .34); j.tiro("t_esporo", x + cos(a) * 16, y - 44, cos(a) * 158.0, sin(a) * 120.0, 0, 134).bal = s * 2.1
			elif fam == "cogumelo" and chao and t % (130 if g else 170) == 110 and ad < 300 and ad > 40 and absf(dy) < 130: ataca = 38; et = 0; dir = frente; vx = 0
			else:
				if chao and et > 80 and ad < 260: vy = -620; et = 0; dir = frente; j.som("bloco")
				if chao: _patrulha(j, 62 * vv)
				else: vx = dir * 120.0; if f.anda(self, Ricky.DT): dir = -dir
		"besouro":
			if est == 0:
				_patrulha(j, 48 * vv)
				if et > 90 and ad < 280 and absf(dy) < 60: _est(1); dir = frente
			elif est == 1:
				vx = 0
				f.anda(self, Ricky.DT)
				ataca = 2
				giro += .1
				if et > 32:
					_est(2)
			else: _patrulha(j, 270 * vv); giro += dir * .22; if et > 75: _est(0); giro = 0
		"abelha", "morangovoa":
			if est == 0:
				x = x0 + sin(t * .022) * 96; y = y0 + sin(t * .05) * 26; dir = 1 if cos(t * .022) > 0 else -1
				if et > 110 and ad < 260 and dy > -40: _est(1)
			elif est == 1:
				dir = frente
				ataca = 2
				if et > 26:
					var a: float = atan2(dy - 30, dx)
					vx = cos(a) * 330
					vy = sin(a) * 330
					_est(2)
			elif est == 2:
				x += vx / 60
				y += vy / 60
				if et > 46:
					_est(3)
			else: x = lerpf(x, x0 + sin(t * .022) * 96, .04); y = lerpf(y, y0 + sin(t * .05) * 26, .04); if et > 80: _est(0)
		"morcego":
			if est == 0:
				ataca = 0
				if ad < 250 and dy > 0:
					_est(1)
					dir = frente
					vx = dir * 210.0 * vv
					vy = 330
			elif est == 1:
				x += vx / 60
				y += vy / 60
				vy -= 7.5
				if et > 86:
					_est(2)
			else: vy = sin(t * .1) * 60; x += dir * 140 / 60.0; y += vy / 60; if et > 70 and ad < 300: dir = frente; vx = dir * 210; vy = 330; _est(1)
		"lanterna":
			var c := t % 260; fere = c < 170; alfa = 1.0 if c < 150 else (.25 if c < 240 else .6); dir = frente
			if ad < 420: x += frente * (46.0 * vv) / 60; y += clampf(dy - 16, -40, 40) / 60
			y += sin(t * .06) * .5
		"lesma": # recolhe na casca e sai numa cabeçada curta
			pisa = true
			if ataca == 0:
				_patrulha(j, (26 if hp > 1 else 14) * vv)
				if et > 110 and ad < 130 and absf(dy) < 60 and chao: ataca = 40; et = 0; dir = frente
			else: vx = dir * (190.0 if ataca < 16 and ataca > 5 else 0.0); if _beira(f): vx = 0
			if ataca > 0: f.anda(self, Ricky.DT)
		"toupeira":
			Toca.envelhece(self)
			if est == 0: # debaixo da terra: só o monte e a trilha aparecem
				fere = false; pisa = false; alfa = 0; vx = clampf(dx * 1.4, -110, 110) if ad < 340 else 0.0
				if _beira_em(f, signf(vx)): vx = 0
				var x_ := x; f.anda(self, Ricky.DT)
				if chao and absf(x - x_) > .3:
					Toca.cava(j, self)
					if t % 9 == 0: Toca.torroes(j, x - signf(vx) * 10, y, 1, -int(signf(vx)), .6)
				if et > 90 and ad < 120 and chao: _est(1); alfa = 1; dir = frente
			elif est == 1: # a terra estufa e racha, saem as garras, o capacete e o corpo
				vx = 0
				if et in [3, 7]: Toca.torroes(j, x, y, 2, 0, .6)
				if et == 10: Toca.torroes(j, x, y, 6); j.som("quebra")
				if et > Toca.SOBE:
					vy = -640
					fere = true
					pisa = true
					chao = false
					Toca.torroes(j, x, y, 6, 0, 1.2)
					_est(2)
			elif est == 2:
				vx = dir * 60.0; f.anda(self, Ricky.DT)
				if chao and et > 90: _est(3); j.som("tr_broca")
			else: # cava de volta: as garras jogam terra para trás e ela afunda
				vx = 0; fere = et < 12; pisa = et < 12; f.anda(self, Ricky.DT); if et < 30 and et % 5 == 0: Toca.torroes(j, x - dir * 12, y, 2, -dir, .9)
				if et > Toca.DESCE: _est(0)
		"caranguejo":
			var c := t % 210
			if c < 140: ataca = 0; pisa = true; _patrulha(j, 125 * vv)
			else: ataca = 2; pisa = false; vx = 0; f.anda(self, Ricky.DT); if c == 165 and ad < 420: j.som("fogo"); for s in [-1, 1]: j.tiro("t_magma", x + s * 20, y - 30, s * 150, -420, 900)
		"planta":
			dir = frente; vx = 0; f.anda(self, Ricky.DT)
			if t % (120 if g else 150) > (120 if g else 150) - 26 and ad < 460: ataca = 2
			if t % (120 if g else 150) == 0 and ad < 460: ataca = 22; j.tiro("t_caroco", x + dir * 18, y - 48, clampf(dx * .9, -260, 260), -430, 900, 170).quica = 1; j.som("cospe")
		"corvo":
			if est == 0:
				y = y0 + sin(t * .05) * 10
				x = x0 + sin(t * .02) * 60
				dir = frente
				if ad < 330 and et > 40:
					_est(1)
			elif est == 1:
				vx = lerpf(vx, signf(dx) * 260, .05)
				vy = lerpf(vy, clampf((dy - 36) * 3, -220, 220), .08)
				dir = 1 if vx > 0 else -1
				x += vx / 60
				y += vy / 60
				if et > 170:
					_est(2)
			else: vx = dir * 240.0; vy = -120; x += vx / 60; y += vy / 60; if et > 90: x0 = x; y0 = y; _est(0)
		"peixe":
			dir = frente
			if est == 0:
				y = y0 + sin(t * .04) * 14
				if ad < 340:
					_est(1)
			else:
				var a: float = atan2(dy - 30, dx); x += cos(a) * 78 * vv / 60; y += sin(a) * 78 * vv / 60; ataca = 2 if (et / 6) % 2 == 0 else 0
				if et > 200 or (ad < 46 and absf(dy - 30) < 40 and et > 30): j.explode(x, y - 18, 78); some = true
		"polvo":
			dir = frente; vx = 0.0 if chao or f.chao(x + dir * (w * .5 + 12), y - 8, 9) == INF else dir * 70.0; f.anda(self, Ricky.DT) # não pula para fora do chão
			if chao and t % 130 == 0: vy = -760; chao = false
			if not chao and vy > -30 and vy < 12 and ad < 460: ataca = 26; for k in ([-1, 0, 1] if not g else [-2, -1, 0, 1, 2]): j.tiro("tiro_azul", x, y - 20, dir * 190, k * 95.0, 0)
		"aranha":
			var alvo := y0 + (sin(t * .03) * .5 + .5) * (130 if not g else 180); y = lerpf(y, alvo, .1); dir = frente; ataca = 2 if absf(dx) < 60 else 0
		"esqueleto":
			if est == 0:
				if ataca > 0:
					vx = 0; f.anda(self, Ricky.DT)
					if ataca == 10: j.tiro("t_osso", x + dir * 14, y - 34, dir * 360.0, 0, 0, 130).volta = 6.4; j.som("corte")
				else: _patrulha(j, 150 * vv)
				if t % 200 == 199 and ad > 110 and ad < 420 and absf(dy) < 70 and chao: dir = frente; ataca = 30 # arranca um osso e joga; ele volta
				if ad < 300 and absf(dy) < 80 and et > 50:
					dir = frente
					et = 0
			else: fere = false; pisa = false; vx = 0; f.anda(self, Ricky.DT); if et > 230: _est(0); fere = true; pisa = true
		"olho":
			x = x0 + sin(t * .014) * 70; y = y0 + cos(t * .021) * 40; dir = frente
			if t % 160 > 130: ataca = 2
			if t % 160 == 0 and ad < 480: var a: float = atan2(dy - 30, dx); j.tiro("t_olhar", x, y - 20, cos(a) * 170 * vv, sin(a) * 170 * vv, 0); j.som("cospe")
		"slime":
			if chao:
				vx = 0
				if t % 70 == 0:
					vy = -520 if esc >= 1 else -640
					dir = seguro(f, frente, 52.0); vx = dir * 110.0 * cabe
					chao = false
			else: vx = dir * 110.0 * cabe
			if f.anda(self, Ricky.DT): dir = -dir
			if chao: vx = 0
		"escorpiao":
			if ataca == 0: _patrulha(j, 88 * vv)
			else: vx = 0; f.anda(self, Ricky.DT)
			if ataca == 0 and et > 95 and ad < 380 and absf(dy) < 150: dir = frente; ataca = 40; et = 0; est = 1 if ad < 125 else 2; j.som("corte" if est == 1 else "cospe", .8)
			if ataca == 14: # de perto a cauda desce na ferroada; de longe o ferrão solta uma gota que vira poça
				if est == 1:
					vx = dir * 210.0; j.som("acerta"); j.efeito("fx_corte", x + dir * 52, y - 8, .8, dir)
					if dx * dir > -6 and ad < 92 and absf(dy) < 58: j.machuca("ferrao")
				else: j.tiro("t_veneno", x + dir * 4, y - 46, clampf(dx * 1.15, -310, 310), -360, 900).poca = 1
			if ataca > 6 and ataca < 14 and est == 1: vx = dir * 210.0; if _beira(f): vx = 0
			if ataca > 6 and ataca < 14 and est == 1: f.anda(self, Ricky.DT)
		"escaravelho":
			if est == 0:
				_patrulha(j, 42 * vv)
				if ad < 330 and absf(dy) < 50 and et > 60:
					_est(1)
					dir = frente
			elif est == 1:
				vx = 0
				f.anda(self, Ricky.DT)
				ataca = 2
				if et > 28:
					_est(2)
			else: vx = dir * 330.0; if f.anda(self, Ricky.DT) or _beira(f): _est(3); vx = 0
			if est == 2 and et > 70 or est == 3 and et > 60: _est(0)
		"areia":
			var c := t % 240; fere = c < 160; alfa = 1.0 if c < 160 else maxf(0, 1 - (c - 160) / 20.0) if c < 200 else (c - 200) / 40.0
			x = x0 + sin(t * .025) * 130 * vv; y = y0 + sin(t * .11) * 8; dir = 1 if cos(t * .025) > 0 else -1
			if ataca == 0 and c > 30 and c < 110 and ad < 130 and absf(dy) < 90 and frente == dir: ataca = 46; j.som("ab_vup", .8) # puxa os punhos para trás e dá um soco
			if c >= 160: ataca = 0
			if at1 >= 24 and at1 < 36 and dx * dir > 0 and ad < 62 and dy > -34 and dy < 50: j.machuca("soco de areia")
			if at1 == 24: j.som("ab_soco", .9); j.poeira(x + dir * 40, y - 20, 3)
		"lobo":
			if chao:
				if ad < 380 and absf(dy) < 120:
					dir = frente if et > 40 else dir
					_patrulha(j, 200 * vv)
					if ad < 170 and et > 70:
						vy = -560
						vx = dir * 330.0
						et = 0
						ataca = 30
						chao = false
				else: _patrulha(j, 70)
			else: vx = dir * 300.0; f.anda(self, Ricky.DT)
		"pinguim":
			if est == 0:
				dir = frente; vx = 0; f.anda(self, Ricky.DT); if et % 95 > 70: ataca = 2
				if et % 95 == 94 and ad < 440: j.tiro("t_peixe", x, y - 50, clampf(dx * 1.0, -320, 320), -380, 900); j.som("cospe"); ataca = 20
				if et > 280 and ad < 300: _est(1)
			else: # mergulha de barriga, escorrega freando e levanta
				_patrulha(j, 300.0 * (minf(et / 10.0, 1.0) if et < 60 else maxf(0.0, 1.0 - (et - 60) / 34.0))); giro = dir * 1.38 * (smoothstep(0.0, 12.0, et) if et < 84 else 1.0 - smoothstep(84.0, 100.0, et))
				if chao and absf(vx) > 90 and t % 5 == 0: j.poeira(x - dir * 22, y, 1)
				if et > 100: _est(0); giro = 0
		"brasa":
			if ataca > 0:
				vx = 0
				f.anda(self, Ricky.DT)
				if ataca % 9 == 0:
					j.tiro("t_sopro", x + dir * 30, y - 30, dir * 210, 10 - ataca * 1.2, 0, 26)
			else: _patrulha(j, 74 * vv); if chao and t % 100 == 0: vy = -430; chao = false
			if t % 170 == 0 and ad < 260: dir = frente; ataca = 40; j.som("fogo")
		"morcristal":
			if est == 0: vx = -150 * vv; vy = 130 * vv; _est(1)
			if f.duro_em(x + signf(vx) * w * .5, y - h * .5) or absf(x + vx / 60 - x0) > 200: vx = -vx
			if f.duro_em(x, y - (h if vy < 0 else 0.0)) or absf(y + vy / 60 - y0) > 100: vy = -vy
			x += vx / 60; y += vy / 60; dir = 1 if vx > 0 else -1
		"quartzo":
			if ataca > 0:
				vx = 0
				f.anda(self, Ricky.DT)
				if ataca == 8:
					j.treme = 10
					j.som("impacto")
					for s in [-1, 1]:
						j.tiro("onda", x + s * 30, y, s * 210, 0, 0, 60)
			else: _patrulha(j, 34 * vv); if t % 170 == 0 and ad < 340: ataca = 46; dir = frente
		"drone":
			dir = frente; vx = lerpf(vx, clampf(dx, -130, 130) if ad < 420 else 0.0, .03); x += vx / 60; y = y0 + sin(t * .06) * 10
			if t % 140 == 116 and ad < 130 and dy > 0 and ataca == 0: ataca = 40; j.som("bn_tique", 1.4) # abre a escotilha, mostra a bomba e pisca antes de soltar
			if at1 == 24: j.tiro("bomba", x, y + 14, 0, 0, 900)
		"patrulha":
			if ataca > 0:
				vx = 0
				f.anda(self, Ricky.DT)
				if ataca == 12:
					j.tiro("t_laser", x + dir * 26, y - 30, dir * 340, 0, 0)
					j.som("laser")
			else: _patrulha(j, 66 * vv); if t % 120 == 0 and dx * dir > 0 and ad < 420: ataca = 34
		"torre":
			dir = frente; vx = 0; f.anda(self, Ricky.DT)
			if t % (110 if g else 140) > (110 if g else 140) - 24 and ad < 520: ataca = 2
			if t % (110 if g else 140) == 0 and ad < 520: ataca = 18; j.tiro("t_bala", x + dir * 26, y - 40, clampf(dx * .95, -330, 330), -430, 900); j.som("impacto")
		"raio":
			dir = frente; if ad < 460: vx = lerpf(vx, clampf(dx * 1.5, -150, 150), .04)
			x += vx / 60; y = y0 + sin(t * .04) * 8; if t % 150 > 116: ataca = 2; vx *= .8
			if t % 150 == 0 and ad < 420: j.tiro("t_raio", x, y + 6, 0, 470, 0); j.som("raio")
		"cavaleiro":
			if ataca > 0: vx = dir * (230.0 if ataca > 10 and ataca < 26 else 0.0); if _beira(f): vx = 0
			if ataca > 0: f.anda(self, Ricky.DT)
			else: if ad < 340: dir = frente
			if ataca == 0: _patrulha(j, 52 * vv)
			if ataca == 0 and et > 80 and ad < 170 and absf(dy) < 80: ataca = 40; et = 0; dir = frente
		"mimico":
			if est == 0:
				vx = 0
				f.anda(self, Ricky.DT)
				fere = false
				if ad < 120:
					_est(1)
					fere = true
					j.som("quebra")
			else:
				ataca = 2 if chao and (t / 8) % 2 == 0 else 0; dir = frente if chao else dir
				if chao and et % 46 == 45: vy = -560; vx = dir * 190.0; chao = false
				f.anda(self, Ricky.DT); if chao: vx = 0
		"vigia":
			if est == 0:
				x = x0 + sin(t * .017) * 130
				y = y0 + sin(t * .05) * 6
				dir = 1 if cos(t * .017) > 0 else -1
				if dx * dir > 0 and ad < 270 and dy > 0 and dy < 210 and et > 60:
					_est(1)
					j.som("laser")
			elif est == 1:
				ataca = 2
				if et > 24:
					var a: float = atan2(dy - 30, dx)
					vx = cos(a) * 380 * vv
					vy = sin(a) * 380 * vv
					_est(2)
			elif est == 2:
				x += vx / 60
				y += vy / 60
				if et > 40:
					_est(3)
			else: x = lerpf(x, x0, .03); y = lerpf(y, y0, .03); if et > 90: t = 0; _est(0)
	if Inimigo2.TAB.has(fam): Inimigo2.passo(self, j, r, f, dx, dy, ad, vv)
	if y > f.alt * 48 + 200: some = true

func _beira_em(f: Fase, s: float) -> bool: return s != 0 and f.chao(x + s * (w * .5 + 6), y - 4, 2) == INF

## de: "pisao", "fogo", "capa", "soco", "queda"
func leva(j, de: String, n := 1) -> bool:
	if morre > 0 or inv > 0: return false
	if de == "fogo" and not fogo and fam != "tatu": j.som("bloco"); return false
	if de == "fogo" and fam == "cavaleiro" and (j.r.x - x) * dir > 0 and ataca == 0: j.som("bloco"); return false
	if Inimigo2.TAB.has(fam):
		var z := Inimigo2.leva(self, j, de, n); if z >= 0: inv = 10 if z > 0 else 3
		if z == 2: n = 2
		elif z >= 0: return z == 1
	if roubo > 0 and hp <= n: Dados.jog.moedas = mini(9999, int(Dados.jog.moedas) + roubo * 2); j.diz("Você recuperou %d moedas!" % (roubo * 2)); roubo = 0; j.som("vida")
	if fam == "toupeira" and est == 0: return false
	if fam == "esqueleto" and de == "pisao": _est(1); j.som("quebra"); return true
	if fam == "peixe" and de == "pisao" and est == 1: vy = 0
	hp -= n; inv = 14
	if fam == "mimico" and est == 0: _est(1); fere = true
	if hp > 0: j.som("acerta"); if not fam in FIXO: recuo = (1.0 if x >= j.r.x else -1.0) * (330.0 if n > 1 else 220.0) * (.55 if w > 60 else 1.0)
	if hp > 0: return true
	if fam == "slime" and esc >= 1.0 and de != "queda":
		for s in [-1, 1]: var b := Inimigo.novo("slime", x + s * 14, y - 6); b.esc = .62; b.w *= .62; b.h *= .62; b.vy = -380; b.dir = s; b.inv = 24; j.novos.append(b)
	if j is Jogo: j._cq("inimigos")
	qm = quadro(); if fam == "ourico" and est in [1, 2]: qm = ["ourico_bola", 0]
	Morte.comeca(j, self, de); return true

## quem tem folha de andar desenhada passo a passo: o quadro segue a distância andada, então o pé não patina
const PERNAS := ["esqueleto", "mumia", "sorvete", "pinguim", "cavaleiro", "lobo", "brasa", "escorpiao", "caranguejo", "aranha", "escaravelho", "tatu", "geodo", "bateria"]
var rel := 0.0
func _ritmo() -> float:
	if voa: return .2 if not fam in ["drone", "areia"] else .15
	if fam == "tornado": return .17 + .2 * minf(junta / 20.0, 1.0) # junta força: gira mais depressa
	if fam in PERNAS: return clampf(absf(vx) / 60.0 * 8.0 / (w * 1.7), 0.0, .55)
	return .13 if fam != "lesma" else .10
## quadro do golpe para quem ataca por estado: -1 deixa a regra comum decidir. 0 guarda, 1 a 4 arma, 5 acerta, 6 segue, 7 volta
func _golpe() -> int:
	var arma := mini(et / 4, 4); var segura := mini(at1 / 5, 4)
	match fam:
		"escaravelho": return arma if est == 1 else -1
		"slime", "lobo":
			if not chao and (ataca > 0 or fam == "slime"): return 4 if vy < -200 else (5 if vy < 160 else 6)
			if fam == "slime": return 1 + (t % 70 - 50) / 7 if chao and t % 70 > 49 else -1
			return -1
		"corvo": return -1 if est != 1 else (arma if et < 16 else (5 if vy < 40 else 4))
		"pingente": return arma if est == 1 else (5 if est == 2 else -1)
		"ventilador": return 5 if ataca > 0 else (mini((t % 220 - 196) / 5, 4) if t % 220 > 195 else -1)
		"aranha": return -1 if ataca == 0 else (mini(at1 / 2, 5) if at1 < 20 else 6)
		"caranguejo": return -1 if ataca == 0 else (segura if at1 < 25 else (5 if at1 < 38 else (6 if at1 < 50 else 7)))
		"cavaleiro": return -1 if ataca == 0 or at0 < 5 else (mini((40 - ataca) / 3, 4) if ataca > 25 else (5 if ataca > 14 else (6 if ataca > 7 else 7)))
		"brasa": return -1 if ataca == 0 or at0 < 5 else (mini((40 - ataca) / 2, 4) if ataca > 33 else (5 if ataca > 6 else 6))
		"boneco", "pinguim", "sorvete", "planta", "torre", "polvo", "tatu": return -1 if ataca == 0 or est == 1 and fam in ["tatu", "boneco"] else (segura if at0 < 5 else (5 if ataca > at0 * .55 else (6 if ataca > 5 else 7)))
	return -1
## golpe de 16 quadros: 0 a 4 arma, 5 a 8 acerta, 9 a 15 volta
func _golpe16() -> int:
	match fam:
		"corvo":
			if est == 1: return mini(et / 4, 4) if et < 18 else (5 + mini((et - 18) / 4, 1) if et < 26 and vy >= 40 else (7 + t / 7 % 2 if vy >= 40 else 9 + t / 8 % 2))
			return 10 + et / 4 if est == 2 and et < 22 else -1
		"tornado": return mini(5 + at1 * 10 / 32, 15) if ataca > 0 else (mini(junta / 4, 4) if junta > 0 else -1)
		"drone", "areia": return -1 if ataca == 0 else (mini(at1 * 5 / 24, 4) if at1 < 24 else mini(5 + (at1 - 24) * 11 / maxi(1, at0 - 24), 15))
	return -1
func quadro() -> Array:
	var p := fam + ("G" if g and Dados.meta.has(fam + "G_anda") else "")
	if morre > 0 or (fam == "esqueleto" and est == 1): return [p + "_morto" if Dados.meta.has(p + "_morto") else p + "_anda", 0]
	if fam == "toupeira" and est == 0: return ["", 0]
	if fam == "toupeira" and est == 2 and not chao and Dados.meta.has(p + "_ataca"): return [p + "_ataca", 3] # salto para fora do buraco
	if fam == "pinguim" and est == 1: return [p + "_anda", 0]
	if fam == "mimico" and est == 0: return [p + "_anda", 5 % Dados.meta[p + "_anda"].q.size()]
	if fam == "bode" and est > 0 and Dados.meta.has("bode_corre"): # berra e risca o chão; galopa de chifre baixo; bateu na parede, fica tonto
		if est == 1: return ["bode_prepara", mini(et * 10 / 34, 9)]
		if est == 2: return ["bode_corre", _passo(Dados.meta.bode_corre)]
		return ["bode_tonto", et / 5 % 12]
	if Dados.meta.get(p + "_ataca", {"q": []}).q.size() == 16: var g16 := _golpe16(); return [p + "_ataca", g16] if g16 >= 0 else _vive(p)
	if ataca == 0 and _golpe() >= 0 and Dados.meta.get(p + "_ataca", {"q": []}).q.size() == 8: return [p + "_ataca", _golpe()]
	if ataca > 0 and Dados.meta.has(p + "_ataca"):
		var na: int = Dados.meta[p + "_ataca"].q.size()
		if na < 8: return [p + "_ataca", (at1 / 5) % na]
		var gl := _golpe(); if gl >= 0: return [p + "_ataca", gl]
		if at0 > 4: # golpe com começo, meio e fim: arma, acerta e volta
			var u := 1.0 - ataca / float(at0); return [p + "_ataca", (5 + int(u * 3.0)) if fam in ["planta", "torre", "polvo"] else (int(u / .62 * 5.0) if u < .62 else 5 + int((u - .62) / .38 * 3.0))]
		return [p + "_ataca", mini(at1 / 4, 4)]
	return _vive(p)
## parado respira, pisca e olha em volta; andando, a pata acompanha o chão (o desenho depende de onde o bicho está, então o pé não desliza)
func _vive(p: String) -> Array:
	var m: Dictionary = Dados.meta[p + "_anda"]; var n: int = m.q.size()
	if chao and absf(vx) < 8 and Dados.meta.has(p + "_parado"): return [p + "_parado", int(t * .15 + absf(x0) * .07) % Dados.meta[p + "_parado"].q.size()]
	if chao and absf(vx) < 8 and fam in PERNAS and Dados.meta.get(p + "_ataca", {"q": []}).q.size() == 8: return [p + "_ataca", 0]
	if chao and m.has("ciclo"): return [p + "_anda", _passo(m)]
	return [p + "_anda", int(rel * n / 8.0) % n]
func _passo(m: Dictionary) -> int:
	var c: float = float(m.ciclo) * float(m.k) * esc * (1.25 if g else 1.0); var n: int = m.q.size()
	if absf(vx) > c * 3.4: return int(t / 60.0 * 3.4 * n) % n # rápido demais para a perna: gira no limite
	return int(fposmod(x * dir / c, 1.0) * n) % n
