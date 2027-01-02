class_name Engenho
## dez mecânicas, uma de cada mundo. No arquivo da fase: engenhos=tipo:coluna:linha[:extra];...  A linha é a da casa de cima do chão.
## dente (1) dente-de-leão que vira paraquedas · ampulheta (2) para o tempo · bolona (3) bola de neve que cresce · cipo (4) balanço
## balanca (5) duas lajes na mesma corrente · concha (6) canhão de vento · espelho (7) par de portais · roda (8) correr liga a ponte
## notas (9) palcos que acendem em sequência · troca (10) placas que trocam a cada pulo
const T := 48.0; const DT := 1.0 / 60.0
const MUNDO := {"dente": 1, "ampulheta": 2, "bolona": 3, "cipo": 4, "balanca": 5, "concha": 6, "espelho": 7, "roda": 8, "notas": 9, "troca": 10}
const NOME := {"dente": "Dente-de-leão", "ampulheta": "Ampulheta do deserto", "bolona": "Bola de neve", "cipo": "Balanço", "balanca": "Balança de pedra", "concha": "Concha do vento", "espelho": "Espelhos gêmeos", "roda": "Roda de correr", "notas": "Palco musical", "troca": "Placas do pulo"}
const DIZ := {"dente": "Agarre a semente e flutue! PULAR solta.", "ampulheta": "Bata na ampulheta: o tempo para por uns segundos!", "bolona": "Empurre a bola de neve: ela cresce e leva os inimigos!", "cipo": "Balance para os lados e aperte PULAR para se lançar!", "balanca": "Uma laje desce, a outra sobe. Use o seu peso!", "concha": "Espere a seta mirar e aperte PULAR!", "espelho": "Entre em um espelho e saia pelo outro!", "roda": "Corra dentro da roda para ligar a ponte!", "notas": "Pise em cada palco para acender o próximo!", "troca": "Cada pulo troca as placas!"}
const FAZ := {"dente": "Agarre a semente no ar: ela sobe um pouco e desce devagar. Pular solta.", "ampulheta": "Dê um soco ou pise nela: inimigos, tiros e plataformas ficam parados por seis segundos.", "bolona": "Empurre e ela sai rolando. Cresce, derruba inimigos e estoura em moedas.", "cipo": "Segure no ar, pegue embalo para os lados e pule: a velocidade vai com você. Cima e baixo mudam a pegada, e no topo dá para subir no apoio. Cada mundo tem a sua corda.", "balanca": "As duas lajes dividem a corrente: o seu peso desce uma e sobe a outra.", "concha": "Caia dentro dela, espere a mira e aperte pular para voar.", "espelho": "Entrou em um, saiu no outro, na mesma velocidade.", "roda": "Corra sem sair do lugar até carregar. A ponte fica ligada por alguns segundos.", "notas": "Cada palco acende o próximo. O último dá um prêmio.", "troca": "Pulou, trocou: a placa que estava apagada vira chão."}
const TEMPO := 360; const PONTE := 600
## a corda de cada mundo, na ordem: 1 cipó · 2 trança de pano · 3 corda gelada · 4 raiz · 5 corrente · 6 corda de sino · 7 cordão de cristal · 8 cabo de guincho · 9 cordão de veludo · 10 cabo de neon
const CORDA := ["", "Cipó", "Trança de pano", "Corda congelada", "Raiz assombrada", "Corrente de ferro", "Corda de sino", "Cordão de cristal", "Cabo de guincho", "Cordão de veludo", "Cabo de neon"]
const NO := 24.0; const G0 := 1780.0; const AMAX := 1.15
const RAIO_RODA := 64.0
const SOM_CORDA := ["", "tr_escada", "tr_escada", "tr_gelo", "tr_escada", "tr_raspa", "ab_tim", "ab_cristal", "tr_raspa", "tr_escada", "tr_raio"]
static func casa(u: String) -> Vector2: var v := u.split(","); return Vector2((float(v[0]) + .5) * T, (float(v[1]) + 1) * T)
static func _pl(x: float, y: float, w: float) -> Dictionary: return {"x0": x, "y0": y, "x": x, "y": y, "vx": 0.0, "vy": 0.0, "w": w, "k": "E", "cai": 0, "fase": 0.0, "nx": x, "ny": y}
static func le(s: String) -> Array:
	var l := []
	for z in s.split(";", false):
		var u := z.split(":"); var g := {"k": u[0], "x": (float(u[1]) + .5) * T, "y": (float(u[2]) + 1) * T, "t": 0, "e": 0, "n": 0, "ps": [], "deu": false}
		match g.k:
			"cipo": g.y = float(u[2]) * T; g.L = 264.0; g.a = 0.0; g.w = 0.0; g.l = 1.0; g.sup = 0; g.ox = 0.0; g.oy = 0.0; g.per = 0.0; g.pv = 0.0; g.sob = 0.0
			"balanca": g.y = float(u[2]) * T; g.x2 = (float(u[3]) + .5) * T; g.yt = float(u[4]) * T + 24.0; g.D = float(u[5]) * T; g.d = 0.0; g.v = 0.0; g.ps = [_pl(g.x, g.y, 120.0), _pl(g.x2, g.y, 120.0)]
			"espelho": g.x2 = (float(u[3]) + .5) * T; g.y2 = (float(u[4]) + 1) * T
			"bolona": g.x0 = g.x; g.y0 = g.y; g.vx = 0.0; g.vy = 0.0; g.w = 40.0; g.h = 40.0; g.rampa = false; g.chao = true; g.rad = 20.0; g.an = 0.0; g.dist = 0.0
			"roda":
				g.c = 0.0; g.an = 0.0; var cs := []
				for c in u[3].split(" "): var v := c.split(","); cs.append([int(v[0]), int(v[1])])
				cs.sort_custom(func(a, b): return a[1] < b[1] or a[1] == b[1] and a[0] < b[0]); var i := 0
				while i < cs.size(): # casas vizinhas viram uma ponte só
					var k := i
					while k + 1 < cs.size() and cs[k + 1][1] == cs[i][1] and cs[k + 1][0] == cs[k][0] + 1: k += 1
					g.ps.append(_pl((cs[i][0] + cs[k][0] + 1) * .5 * T, cs[i][1] * T, (cs[k][0] - cs[i][0] + 1) * T)); i = k + 1
			"notas":
				for c in u[3].split(" "): var p := casa(c); g.ps.append(_pl(p.x, p.y - T, 92.0))
				g.i = 0; g.seg = []; g.desc = []; for c in g.ps: g.seg.append(0); g.desc.append(0.0)
				g.x = g.ps[0].x; g.y = g.ps[0].y
			"troca":
				g.lado = []; g.s = 0
				for c in u[3].split(" "): var v := c.split(","); var p := casa(c); g.ps.append(_pl(p.x, p.y - T, 92.0)); g.lado.append(0 if v[2] == "a" else 1)
				g.x = g.ps[0].x; g.y = g.ps[0].y
		l.append(g)
	return l
## põe no mapa as plataformas que já existem no começo
static func monta(f: Fase) -> void:
	for g in f.engenhos:
		match g.k:
			"cipo":
				if g.ps.is_empty(): # o apoio nasce do chão de um dos lados; a corda sai de baixo do braço
					var m: Dictionary = Dados.meta["en_apoio%d" % clampi(f.mundo, 1, 10)]
					for s in [-1, 1]: if g.sup == 0 and apoio(f, g, s, float(m.pe)): g.sup = s
					g.ps = [_pl(g.x - g.sup * 22.0, g.y, 124.0)]; g.py = float(m.py); g.y += g.py; g.L = float(m.nos) * NO
				f.plats.append_array(g.ps); _estica(g)
			"balanca":
				if not g.has("sup"): # o pórtico fica no chão firme, do lado de uma das lajes
					g.sup = 0; g.chao = g.yt - 24 + 9 * T
					for s in [-1, 1]: var x: float = (g.x if s < 0 else g.x2) + s * 96.0; if g.sup == 0 and firme(f, x - 20, g.chao + 8) and firme(f, x + 20, g.chao + 8) and not f.duro_em(x, g.chao - 8): g.sup = s
				f.plats.append_array(g.ps)
			"notas":
				if not g.has("pe"): g.pe = []; for p in g.ps: g.pe.append(_chao_de(f, p))
				f.plats.append(g.ps[0])
			"troca": for i in g.ps.size(): if g.lado[i] == 0: f.plats.append(g.ps[i])
static func zera(j) -> void:
	var f: Fase = j.f; j.eng = {}; j.tempo_p = 0; j.larga = {}; j.empurra = 0; j.espelha = 0; j.festeja = 0
	for g in f.engenhos:
		for p in g.ps: _tira(j, p)
		g.t = 0; g.e = 0; g.n = 0
		match g.k:
			"cipo": g.a = 0.0; g.w = 0.0; g.l = 1.0
			"balanca": g.d = 0.0; g.v = 0.0; for p in g.ps: p.y = p.y0; p.ny = p.y0
			"bolona": _bola_volta(g)
			"roda": g.c = 0.0
			"notas": g.i = 0
			"troca": g.s = 0
	monta(f)
static func _tira(j, p: Dictionary) -> void:
	for i in range(j.f.plats.size() - 1, -1, -1): if is_same(j.f.plats[i], p): j.f.plats.remove_at(i)
	if j.r.plat != null and is_same(j.r.plat, p): j.r.plat = null; j.r.chao = false
static func _tem(f: Fase, p: Dictionary) -> bool: return f.plats.any(func(z): return is_same(z, p))
static func _bola_volta(g: Dictionary) -> void: g.x = g.x0; g.y = g.y0; g.vx = 0.0; g.vy = 0.0; g.rad = 20.0; g.dist = 0.0; g.e = 0; g.chao = true; g.rampa = false
static func conta(j, k: String) -> void: # explica na primeira vez
	if j.mudo: return
	var v: Array = Dados.jog.get("engen", [])
	if not k in v: v = v.duplicate(); v.append(k); Dados.jog["engen"] = v; j.diz(DIZ[k])
static func _livre(j) -> bool: var r: Ricky = j.r; return j.estado == "joga" and j.eng.is_empty() and j.flor.is_empty() and not r.treno and not r.escada and not r.molhado and r.borda == 0 and r.congel == 0 and j.sup == null and not j.anjo and r.poder != "rickanjo"
static func _em(r, p: Dictionary) -> bool: return r.plat != null and is_same(r.plat, p)
static func esconde(j) -> bool: return not j.eng.is_empty() and j.eng.k == "concha" and j.eng.n >= 9
## antes do passo do Riky: lê o comando e segura quem está preso em alguma coisa
static func passo(j) -> void:
	if j.f.engenhos.is_empty(): return
	var r: Ricky = j.r; j.eng_p = j.ctl.p and not r.ap; j.eng_c = j.ctl.duplicate()
	if j.tempo_p > 0:
		j.tempo_p -= 1; if j.tempo_p in [180, 120, 90, 60, 45, 30, 15]: j.som("bn_tique", 1.0 if j.tempo_p > 60 else 1.3)
		if j.tempo_p == 0: j.som("ab_vup", 1.2)
	if j.eng.is_empty(): return
	var nada := {"d": 0, "p": false, "c": false, "b": false, "u": false}
	match j.eng.k:
		"dente": j.ctl = {"d": j.ctl.d, "p": j.ctl.p and r.ap, "c": false, "b": false, "u": false}
		"cipo", "concha": r.ap = j.ctl.p; r.aa = j.ctl.c; j.ctl = nada; r.vx = 0; r.vy = 0
## depois do passo: o movimento de cada mecânica
static func depois(j) -> void:
	var f: Fase = j.f
	if f.engenhos.is_empty(): return
	var r: Ricky = j.r; var q: int = j.q; j.empurra = maxi(0, j.empurra - 1); j.espelha = maxi(0, j.espelha - 1); j.festeja = maxi(0, j.festeja - 1); if not j.larga.is_empty(): j.larga.t += 1; if j.larga.t > 15: j.larga = {}
	for g in f.engenhos:
		if g.t > 0: g.t -= 1
		var dx: float = r.x - g.x; var preso: bool = is_same(j.eng, g)
		match g.k:
			"dente": _dente(j, g, r, dx, preso)
			"ampulheta":
				if g.t == 0 and j.estado == "joga" and absf(dx) < 62:
					var pisa: bool = r.vy > 60 and absf(dx) < 36 and r.y > g.y - 96 and r.y < g.y - 54 and not r.chao
					if pisa or absf(r.y - g.y) < 60 and (r.soco > 6 or r.giro > 0 or r.desliza or r.bunda_ok > 10) and (dx * r.dir < 12 or r.giro > 0 or r.bunda_ok > 10):
						j.tempo_p = TEMPO; g.t = TEMPO + 90; if pisa: r.vy = -560.0; r.bunda = 0; r.pulos = 0
						j.som("sino" if ResourceLoader.exists("res://som/sino.ogg") else "ab_tim", .7); j.clarao = maxf(j.clarao, .35); j.treme = 4; j.faisca(g.x, g.y - 46, Color(1, .8, .3), 26, 300); conta(j, "ampulheta")
				if g.t == 89: j.som("ab_carrega", 1.2)
			"bolona": _bola(j, g, r, dx)
			"cipo": _cipo(j, g, r, preso)
			"balanca":
				var ia := _em(r, g.ps[0]); var ib := _em(r, g.ps[1]); var peso: float = (1.0 if ia else 0.0) - (1.0 if ib else 0.0); var mr := 1.9 if r.poder in ["gigante", "blindado"] else 1.0; var parte: float = mr / (mr + 4.4) # cada laje pesa 2,2 Rikys
				if peso != 0:
					conta(j, "balanca"); if g.n == 0: g.v += peso * clampf(g.get("vya", 0.0), 0.0, 700.0) * parte * .8 # quem cai de alto empurra mais
					g.v += (peso * G0 * f.grav * parte * .62 - g.v * 1.1) * DT
					if r.bunda_ok == 13: g.v = peso * 460.0; j.som("impacto"); j.treme = 4
				else: g.v += (clampf(-g.d * 3.2, -110.0, 110.0) - g.v * 2.2) * DT # o contrapeso do eixo devolve devagar
				g.n = 1 if peso != 0 else 0; g.vya = r.vy
				for i in 2: var no: bool = ia if i == 0 else ib; g.ps[i].inc = lerpf(g.ps[i].get("inc", 0.0), clampf((r.x - g.ps[i].x) / 60.0, -1, 1) * .045 * mr if no else 0.0, .12)
				var da: float = g.d; g.d = clampf(g.d + g.v * DT, -g.D, g.D)
				if absf(g.d) >= g.D and g.v * g.d > 0: # fim da corrente: tranco e um repique curto
					if absf(g.v) > 90.0: j.som("pousa", .7); j.poeira(g.ps[0].x, g.ps[0].y + 34, 2); j.poeira(g.ps[1].x, g.ps[1].y + 34, 2)
					g.v *= -.18
				if absf(g.d - da) > .5 and q % 16 == 0: j.som("tr_raspa", .8)
				g.ps[0].ny = g.ps[0].y0 + g.d; g.ps[1].ny = g.ps[1].y0 - g.d
			"concha": _concha(j, g, r, dx, preso)
			"espelho": _espelho(j, g, r)
			"roda": _roda(j, g, r, dx, preso)
			"notas": _molas(g, r); _notas(j, g, r)
			"troca":
				_molas(g, r); var no_ar: bool = not r.chao and r.plat == null; var perto: bool = g.ps.any(func(p): return absf(p.x - r.x) < 820 and absf(p.y - r.y) < 640)
				if no_ar and g.n > 0 and r.vy < -280 and perto and j.estado == "joga":
					g.s = 1 - g.s; g.t = 14; j.som("clique", 1.0 if g.s == 0 else 1.25); conta(j, "troca")
					for i in g.ps.size():
						if g.lado[i] == g.s: f.plats.append(g.ps[i])
						else: _tira(j, g.ps[i])
				g.n = 1 if r.chao else 0
static func _molas(g: Dictionary, r: Ricky) -> void: # apoio com mola: afunda uns cinco pixels e volta
	for p in g.ps:
		var em_: bool = _em(r, p); if em_ and not p.get("em", false): p.av = p.get("av", 0.0) + 70.0
		p.em = em_; p.av = p.get("av", 0.0) + ((900.0 if em_ else 0.0) - p.get("af", 0.0) * 180.0 - p.get("av", 0.0) * 15.0) * DT; p.af = p.get("af", 0.0) + p.av * DT; p.ny = p.y0 + p.af
static func _dente(j, g: Dictionary, r: Ricky, dx: float, preso: bool) -> void:
	if not preso:
		if g.t == 0 and _livre(j) and not r.chao and r.bunda == 0 and r.poder != "gigante" and absf(dx) < 36 and absf((r.y - 40) - (g.y - 115)) < 56:
			j.eng = g; g.n = 0; g.e = 1; g.v = -120.0; g.s = 0.0; g.sv = 0.0; r.voo = 0; r.giro = 0; r.soco = 0; r.agachado = false; j.som("ab_vup", 1.1); j.faisca(r.x, r.y - 90, Color.WHITE, 16, 190); conta(j, "dente")
		return
	g.n += 1; var fim: bool = r.chao and g.n > 10 or r.molhado or r.escada or r.borda > 0 or r.congel > 0 or j.estado != "joga" or r.inv > 20 or g.n > 560; var pula: bool = j.eng_p and g.n > 6
	if fim or pula or j.eng_c.b and g.n > 12:
		j.eng = {}; g.e = 0; g.t = 240; g.sx = r.x; g.sy = r.y - r.h; g.st = 0; j.faisca(r.x, r.y - r.h - 30, Color.WHITE, 8, 130)
		if pula and not fim: r.vy = -600.0; r.ap = true; r.chao = false; j.som("pula")
		return
	g.sv += ((clampf(-r.vx * .0013, -.36, .36) - g.s) * 42.0 - g.sv * 4.6) * DT; g.s += g.sv * DT # pende atrasado e passa um pouco do ponto, como peso em paraquedas
	g.v = lerpf(g.v, -215.0 if g.n < 30 else 64.0, .2); r.vy = g.v - Ricky.G_SOLTA * DT * j.f.grav; r.vx = clampf(r.vx, -250.0, 250.0); r.coiote = 0; r.voo = 0; r.bunda = 0; r.pulos = 0
	if g.n % 22 == 0 and not j.mudo: j.faisca(r.x + sin(g.n) * 14, r.y - r.h - 34, Color(1, 1, 1, .9), 1, 40)
static func _bola(j, g: Dictionary, r: Ricky, dx: float) -> void:
	var f: Fase = j.f; g.xa = g.x; g.ya = g.y
	if g.e == 2:
		if g.t == 0: _bola_volta(g); j.faisca(g.x, g.y - 20, Color.WHITE, 8, 120)
		return
	var perto: bool = absf(dx) < g.rad + 16 and r.y > g.y - g.rad * 1.2 and r.y < g.y + 14 and j.estado == "joga"
	if perto and dx * j.eng_c.d < 0 and (r.chao or r.soco > 6): # empurra: ela sai na frente, mais rápida que o passo dele
		var v: float = -signf(dx) * maxf(270.0, absf(r.vx) + 60.0) * sqrt(20.0 / g.rad); if absf(g.vx) < absf(v) * .9 and j.empurra == 0: j.empurra = 16
		if g.e == 0: j.som("escorrega", .9); conta(j, "bolona")
		g.e = 1; if absf(g.vx) < absf(v) or g.vx * v < 0: g.vx = v
	if g.e == 0: return
	if r.vy > 60 and not r.chao and absf(dx) < g.rad + 8 and r.y > g.y - g.rad * 2 - 12 and r.y < g.y - g.rad: r.vy = -720.0; r.pulos = 0; r.bunda = 0; j.som("mola", 1.2); j.poeira(g.x, g.y - g.rad * 2, 2)
	var vya: float = g.vy; var no_chao: bool = g.chao; var m: float = g.get("m", 0.0) if g.chao else 0.0
	g.vy = minf(g.vy + 40.0, 780.0); g.vx = clampf(move_toward(g.vx, 0.0, .22) + 1714.0 * m / (1.0 + m * m) * DT, -520.0, 520.0) # esfera rolando: 5/7 do peso na ladeira, quase sem atrito no plano
	g.w = g.rad * 1.2; g.h = g.rad * 1.9; var xa: float = g.x; var ya: float = g.y; var bateu := f.anda(g, DT); var an: float = g.x - xa; g.an += an / g.rad; g.dist += absf(an); g.rad = minf(44.0, 20.0 + g.dist * .022)
	if not g.chao: g.m = 0.0
	elif no_chao and absf(an) > .05: g.m = lerpf(m, clampf((g.y - ya) / an, -1.0, 1.0), .5)
	if g.chao and not no_chao and vya > 300.0: g.vy = -vya * .24; g.chao = false; j.som("pousa", .9); j.poeira(g.x, g.y, 3)
	if g.chao and j.q % 5 == 0: j.poeira(g.x - signf(g.vx) * g.rad * .6, g.y, 1)
	for e in j.inim:
		if e.morre == 0 and e.fam != "flor" and absf(e.x - g.x) < g.rad + e.w * .5 and e.y > g.y - g.rad * 2 - 6 and e.y - e.h < g.y: if e.leva(j, "capa", 3): g.vx *= .92; j.som("impacto", 1.2); j.treme = 3; j.faisca(e.x, e.y - 20, Color.WHITE, 8, 220)
	var lava: bool = f.em(floori(g.x / T), floori((g.y + 4) / T)) == Fase.LAVA
	if g.y > f.alt * T + 120: g.e = 2; g.t = 200; return
	if bateu or lava or g.dist > 1750.0 or absf(g.vx) < 20 and absf(float(g.get("m", 0.0))) < .05:
		g.e = 2; g.t = 300; j.som("gelo"); j.treme = 4; j.faisca(g.x, g.y - g.rad, Color.WHITE, 26, 300); j.faisca(g.x, g.y - g.rad, Color(.7, .88, 1), 14, 220); j.efeito("fx_gelo", g.x, g.y, clampf(g.rad / 34.0, .7, 1.3)); if lava: for z in 3: j.fumaca(g.x + (z - 1) * 24, g.y - 6)
		if not g.deu and g.dist > 240: g.deu = true; for z in int(2 + g.dist / 190.0): j.ima.append([g.x + (z % 5 - 2) * 16.0, g.y - g.rad - (z / 5) * 18.0])
## o pé do apoio fica a umas três casas da corda e precisa de chão firme nove casas abaixo do braço
static func apoio(f: Fase, g: Dictionary, s: int, pe: float) -> bool:
	var x: float = g.x + s * pe; var y: float = g.y + 9 * T; return firme(f, x - 22, y + 8) and firme(f, x + 22, y + 8) and not f.duro_em(x, y - 8)
static func firme(f: Fase, x: float, y: float) -> bool: var c := f.em(floori(x / T), floori(y / T)); return f.duro(c) or c == Fase.PLAT
static func _estica(g: Dictionary) -> void: # corda reta, parada
	var c := PackedVector2Array(); for i in int(round(g.L / NO)) + 1: c.append(Vector2(g.x, g.y + i * NO))
	g.c = c; g.o = c.duplicate(); g.ci = c.duplicate()
## a corda é uma fila de nós com peso, presos um no outro. Com o Riky pendurado, o trecho de cima fica esticado e o de baixo balança solto.
static func _corda(g: Dictionary, ate_no: int, mao: Vector2, vento: float) -> void:
	var c: PackedVector2Array = g.c; var o: PackedVector2Array = g.o; var n := c.size(); g.ci = c.duplicate(); var base := Vector2(g.x, g.y); var reta := (mao - base).normalized() if ate_no > 0 else Vector2.DOWN
	for i in range(1, n):
		if i <= ate_no: o[i] = c[i]; c[i] = base + reta * (NO * i); continue
		var v := (c[i] - o[i]) * .994; o[i] = c[i]; c[i] += v.limit_length(18.0) + Vector2(vento * (float(i) / n), G0) * DT * DT
	var ini := maxi(1, ate_no + 1)
	for z in 12:
		for i in range(ini, n):
			var d := c[i] - c[i - 1]; var l := d.length(); if l < .001: continue
			var e := d * ((l - NO) / l)
			if i == ini: c[i] -= e
			else: c[i] -= e * .5; c[i - 1] += e * .5
	c[0] = base; g.c = c; g.o = o
static func _cipo(j, g: Dictionary, r: Ricky, preso: bool) -> void:
	if absf(g.x - r.x) > 1100.0 or absf(g.y - r.y) > 1100.0: return
	var f: Fase = j.f; var gr: float = G0 * f.grav; var vento: float = sin(j.q * .023 + g.x) * 46.0 + sin(j.q * .007) * 30.0; g.aa = g.a
	if not preso:
		var c: PackedVector2Array = g.c; var m := Vector2(r.x, r.y - r.h + 4.0); var n := c.size(); var k := -1
		if g.t == 0 and _livre(j) and not r.chao and r.bunda == 0:
			for i in range(maxi(2, int(n * .30)), n - 1): if absf(c[i].y - m.y) < 14.0 and absf(c[i].x - m.x) < 26.0: k = i; break
		if k > 0: # o embalo do salto vira giro em volta do apoio
			var h := c[k]; var b := Vector2(g.x, g.y); g.l = clampf(h.distance_to(b) / g.L, .30, .92); g.per = 0.0; g.pv = 0.0; g.sob = 0.0; var l: float = g.l * g.L; g.a = atan2(h.x - b.x, h.y - b.y); g.aa = g.a; g.w = clampf((r.vx * cos(g.a) - r.vy * sin(g.a)) / l * .95, -3.4, 3.4); g.ox = r.x - h.x; g.oy = r.y - (h.y + r.h - 4.0)
			j.eng = g; g.e = 1; g.n = 0; r.giro = 0; r.soco = 0; r.agachado = false; j.som(SOM_CORDA[clampi(f.mundo, 1, 10)]); conta(j, "cipo"); _solta_farelo(j, g, 5); preso = true
		else:
			var o: PackedVector2Array = g.o # passou encostando: a corda sente
			for i in range(2, n): if absf(c[i].x - r.x) < 18.0 and c[i].y > r.y - r.h and c[i].y < r.y: o[i] -= Vector2(clampf(r.vx, -400, 400) * DT * .22, 0)
			g.o = o; _corda(g, 0, Vector2.ZERO, vento); return
	var l: float = g.l * g.L; var d: int = j.eng_c.d; var am := acos(clampf(cos(g.a) - g.w * g.w * l / (2.0 * gr), -1.0, 1.0)); var ac := -gr / l * sin(g.a)
	if d != 0: ac += d * 2.7 * cos(g.a) * (clampf((AMAX - am) / .25, 0.0, 1.0) if d * g.w >= 0 else 1.0) # dar impulso só ajuda até a altura máxima
	g.w = (g.w + ac * DT) * .9988; var l0 := l; g.n += 1
	g.l = clampf(g.l + ((1 if j.eng_c.b else 0) - (1 if j.eng_c.u else 0)) * .0105, .30, .92); l = g.l * g.L; g.sob = lerpf(g.sob, signf(l0 - l), .25); g.passo = g.get("passo", 0.0) + absf(l0 - l) / 11.0
	g.pv += ((clampf(g.w * l / 520.0 + d * .30, -1.0, 1.0) - g.per) * 60.0 - g.pv * 7.0) * DT; g.per = clampf(g.per + g.pv * DT, -1.0, 1.0) # as pernas vão atrás do embalo, com atraso
	if l != l0: g.w *= (l0 / l) * (l0 / l) # encolheu o raio, gira mais depressa
	var teto := sqrt(maxf(0.0, 2.0 * gr / l * (cos(g.a) - cos(AMAX)))); if absf(g.w) > teto and absf(g.a) < AMAX: g.w = signf(g.w) * lerpf(absf(g.w), teto, .25)
	var na: float = g.a + g.w * DT; var hx: float = g.x + sin(na) * l; var hy: float = g.y + cos(na) * l; var ry: float = hy + r.h - 4.0; g.ox *= .74; g.oy *= .74
	for z in [[-14, -8], [14, -8], [-14, 6 - r.h], [14, 6 - r.h], [-14, -40], [14, -40]]:
		if f.duro_em(hx + z[0], ry + z[1]): # bateu na parede: volta com parte da velocidade
			if absf(g.w * l) > 160.0: j.som("pousa", .8); j.poeira(hx + z[0], ry + z[1], 2)
			g.w *= -.35; na = g.a; hx = g.x + sin(na) * l; hy = g.y + cos(na) * l; ry = hy + r.h - 4.0; break
	g.a = na; r.x = hx + g.ox; r.y = ry + g.oy; r.vx = 0; r.vy = 0; r.chao = false; r.plat = null; r.bunda = 0; r.voo = 0; r.pulos = 0; r.tri = 0; if absf(g.w) > .25: r.dir = 1 if g.w > 0 else -1
	_corda(g, maxi(1, int(l / NO)), Vector2(hx, hy), vento)
	if absf(g.w) * l > 300.0 and absf(g.a) < .05 and not j.mudo: j.som("asa", 1.2)
	var machucou: bool = r.inv > 20 or j.estado != "joga"
	if machucou or j.eng_p and g.n > 5: # sai com a velocidade que a corda tinha naquele instante, mais o pulo
		j.eng = {}; g.e = 0; g.t = 26; r.trava = 0
		if not machucou:
			var vx: float = g.w * l * cos(g.a); var vy: float = -g.w * l * sin(g.a); var topo: bool = g.l < .42 and absf(g.a) < .3
			r.vx = clampf(vx, -540.0, 540.0); r.vy = vy * (.85 if vy < 0 else .30) - (790.0 if topo else 590.0); r.ap = true; j.larga = {"t": 0, "a": g.a, "d": r.dir}; j.som("pula", 1.1); _solta_farelo(j, g, 4)
const FARELO := [Color(.5, .9, .4), Color(.5, .9, .4), Color(.95, .75, .35), Color(.9, .97, 1), Color(.35, .95, .85), Color(1, .6, .2), Color(1, 1, 1), Color(.7, .55, 1), Color(1, .85, .4), Color(.9, .25, .35), Color(.4, .95, 1)]
static func _solta_farelo(j, g: Dictionary, n: int) -> void: j.faisca(g.x, g.y + 8, FARELO[clampi(j.f.mundo, 1, 10)], n, 90)
static func mira(g: Dictionary) -> float: return sin(g.n * .045) * 1.02
static func _concha(j, g: Dictionary, r: Ricky, dx: float, preso: bool) -> void:
	if g.e == 2: # em voo: segue reto na direção da mira por um instante
		g.n += 1
		if g.n < 16 and j.estado == "joga" and r.borda == 0 and not r.chao:
			r.vx = g.vx; r.vy = g.vy; r.bunda = 0
			if g.n % 3 == 0: j.faisca(r.x, r.y - 30, Color(.8, .94, 1), 2, 60)
		else: g.e = 0; r.trava = 0
		return
	if preso:
		g.n += 1; r.x = g.x; r.y = g.y - 44.0; r.vx = 0; r.vy = 0; r.chao = false; r.plat = null; r.inv = maxi(r.inv, 2); r.agachado = false; r.pulos = 0; r.tri = 0; r.voo = 0; r.bunda = 0
		if j.estado != "joga": j.eng = {}; g.e = 0; return
		if j.eng_p and g.n > 14 or g.n > 330:
			var a := mira(g); j.eng = {}; g.e = 2; g.n = 0; g.t = 40; g.vx = sin(a) * 800.0; g.vy = -cos(a) * 900.0; r.x = g.x + sin(a) * 62; r.y = g.y - 27.0 - cos(a) * 62; r.vx = g.vx; r.vy = g.vy; r.dir = 1 if a >= 0 else -1; r.trava = 15; r.ap = true; r.giro_t = 24; r.mortal = false
			j.som("voo"); j.som("mt_vento", 1.3); j.treme = 6; j.faisca(r.x, r.y - 30, Color(.85, .95, 1), 24, 340); for z in 3: j.fumaca(g.x + sin(a) * (80 + z * 20), g.y - 27 - cos(a) * (80 + z * 20))
		return
	if g.t == 0 and _livre(j) and r.poder != "gigante" and (not r.chao and r.vy > 0 and absf(dx) < 32 and r.y > g.y - 118 and r.y < g.y - 60 or r.chao and absf(dx) < 26 and absf(r.y - g.y) < 8 and j.eng_c.u): j.eng = g; g.e = 1; g.n = 0; r.giro = 0; r.soco = 0; j.som("ch_incha", 1.2); j.faisca(g.x, g.y - 80, Color.WHITE, 12, 160); conta(j, "concha")
static func _espelho(j, g: Dictionary, r: Ricky) -> void:
	if g.n > 0: g.n -= 1
	if g.t > 0 or not _livre(j): return
	for z in [[g.x, g.y, g.x2, g.y2, 0], [g.x2, g.y2, g.x, g.y, 1]]:
		if absf(r.x - z[0]) < 15 and r.y < z[1] + 8 and r.y > z[1] - 92:
			var d: int = (1 if r.vx > 0 else -1) if absf(r.vx) > 20 else r.dir; j.faisca(r.x, r.y - 38, Color(.6, .9, 1), 20, 260); r.x = z[2] + d * 20.0; r.y = z[3] - maxf(0.0, z[1] - r.y); r.plat = null; r.chao = false; r.coiote = 6; g.t = 46; g.n = 16; g.e = z[4]; j.espelha = 9
			if j.f.duro_em(r.x, r.y - 20): r.x = z[2] - d * 20.0
			j.som("ab_cristal", 1.2); j.som("ab_misterio", 1.5); j.clarao = maxf(j.clarao, .4); j.faisca(r.x, r.y - 38, Color(.85, .6, 1), 24, 300); if absf(z[2] - z[0]) > 620 or absf(z[3] - z[1]) > 420: j.cam = j._alvo(); j.cam_a = j.cam
			conta(j, "espelho"); return
static func _roda(j, g: Dictionary, r: Ricky, dx: float, preso: bool) -> void:
	g.om = lerpf(g.get("om", 0.0), r.vx / RAIO_RODA, .25) if preso else g.get("om", 0.0) * .978; g.an += g.om * DT # a beirada anda na velocidade do pé; solta, gira até parar
	if g.e > 0:
		g.e -= 1; g.c = 100.0 * g.e / PONTE; if g.e in [170, 130, 100, 70, 45, 20]: j.som("bn_tique", 1.2)
		if g.e == 0: for p in g.ps: _tira(j, p); j.faisca(p.x, p.y, Color(.5, .9, 1), 10, 160)
	var dentro: bool = r.chao and absf(dx) < 20 and absf(r.y - g.y) < 8 and j.eng_c.d != 0 and g.e == 0 and j.estado == "joga"
	if not preso:
		if dentro and _livre(j) and absf(r.vx) > 40: j.eng = g; conta(j, "roda")
		else: g.c = maxf(0.0, g.c - .35) if g.e == 0 else g.c; return
	elif not dentro or r.soco > 0 and false: j.eng = {}; return
	r.x = lerpf(r.x - r.vx * DT, g.x, .35); g.c += .35 + absf(r.vx) / 350.0 * .9
	if j.q % 7 == 0: j.som("tr_passo_m", 1.0 + g.c * .006)
	if j.q % 9 == 0 and g.c > 40: j.faisca(g.x + r.dir * -30, g.y - 8, Color(1, .9, .4), 2, 150)
	if g.c >= 100.0:
		j.eng = {}; g.e = PONTE; j.som("raio"); j.som("segredo"); j.clarao = maxf(j.clarao, .4); j.treme = 5; j.faisca(g.x, g.y - 60, Color(.6, .95, 1), 26, 320)
		for p in g.ps: j.f.plats.append(p); j.faisca(p.x, p.y, Color(.6, .95, 1), 14, 260)
const ESCALA := [1.0, 1.122, 1.26, 1.335, 1.498, 1.682, 1.888, 2.0]
static func _notas(j, g: Dictionary, r: Ricky) -> void:
	var n: int = g.ps.size(); var em_ := -1
	for i in n: if _em(r, g.ps[i]): em_ = i
	if em_ >= 0:
		g.n = 0
		if em_ == g.i and g.i < n: # acende o próximo
			j.som("ab_tim", ESCALA[mini(g.i, 7)]); j.faisca(g.ps[em_].x, g.ps[em_].y, Color(1, .5, .8), 10, 180); conta(j, "notas"); g.i += 1
			if g.i < n:
				if not _tem(j.f, g.ps[g.i]): j.f.plats.append(g.ps[g.i])
			elif not g.deu: g.deu = true; j.festeja = 60; j.som("vida"); j.confete(g.ps[em_].x, g.ps[em_].y - 60, 40); for z in 10: j.ima.append([g.ps[em_].x + (z % 5 - 2) * 26.0, g.ps[em_].y - 90.0 - (z / 5) * 26.0])
	for i in n: # quem ficou para trás apaga e desce com a coluna
		g.desc[i] = move_toward(g.desc[i], 1.0 if i > 0 and i < g.i - 1 and g.seg[i] == 0 else 0.0, .022)
		if i == em_: g.seg[i] = 54
		elif g.seg[i] > 0:
			g.seg[i] -= 1; if g.seg[i] == 0 and i < g.i - 1 and i > 0: _tira(j, g.ps[i])
	if em_ < 0 and g.i > 0:
		g.n += 1 if r.chao else 0
		if g.n > 110 and j.estado == "joga": # recomeça
			g.i = 0; g.n = 0; for i in n: g.seg[i] = 0; if i > 0: _tira(j, g.ps[i])
			j.som("ab_pio", .7)
## desenho: o que fica atrás e o que passa na frente do Riky
static func des(j, o: Vector2, frente: bool) -> void:
	var f: Fase = j.f; var q: int = j.q; var r: Ricky = j.r
	for g in f.engenhos:
		if g.k in ["dente", "ampulheta", "bolona", "cipo", "concha", "roda"] and (g.x < o.x - 300 or g.x > o.x + j.tela.x + 300): continue
		match g.k:
			"dente":
				if frente:
					if is_same(j.eng, g): Dados.sp(j, "en_semente", q / 6, r.x + r.dir * 2, r.y - r.h + 10, 1, 1.0, Color.WHITE, -g.get("s", 0.0) * .6)
				elif g.t > 0 or g.e == 1:
					var k: int = 1 if g.e == 1 or g.t > 120 else (2 if g.t > 40 else 3); Dados.sp(j, "en_dente_b", 0 if g.e == 1 or g.t > 120 else k, g.x, g.y, 1)
					if g.e == 0 and g.has("sy") and g.t > 170: var u: float = (240 - g.t); Dados.sp(j, "en_semente", q / 5, g.sx + sin(u * .09) * 18 + u * .8, g.sy - u * 2.4, 1, 1.0, Color(1, 1, 1, clampf((g.t - 170) / 30.0, 0, 1)), sin(u * .08) * .2)
				else: Dados.sp(j, "en_dente", q / 9 + int(g.x), g.x, g.y, 1); j.brilha.append([Vector2(g.x, g.y - 115), Color(.9, .95, 1), 56.0, .12])
			"ampulheta":
				if frente: continue
				if g.t > 90: Dados.sp(j, "en_ampu_v", 23 - clampi((g.t - 90) * 24 / TEMPO, 0, 23), g.x, g.y, 1); j.brilha.append([Vector2(g.x, g.y - 44), Color(1, .75, .3), 130.0, .55])
				elif g.t > 0: var u: float = 1.0 - g.t / 90.0; var s: float = u * u * (3 - 2 * u); Dados.sp(j, "en_ampu_v", 23, g.x, g.y - 39 + 39 * cos(s * PI), 1, 1.0, Color.WHITE, s * PI) # vira de cabeça para baixo e recomeça
				else: Dados.sp(j, "en_ampu", 0, g.x, g.y, 1, 1.0, Color.WHITE, 0.0, 1.0 + .012 * sin(q * .07)); j.brilha.append([Vector2(g.x, g.y - 44), Color(1, .75, .3), 56.0, .13])
			"bolona":
				if frente or g.e == 2: continue
				var i := clampi(roundi((g.rad - 20.0) / 6.2), 0, 4); var bx: float = lerpf(g.get("xa", g.x), g.x, j.fr); var by: float = lerpf(g.get("ya", g.y), g.y, j.fr); Dados.sp(j, "en_bola%d" % i, int(fposmod(g.an, TAU) / TAU * 10), bx, by, 1)
			"cipo":
				if frente: continue
				var w := clampi(f.mundo, 1, 10); desenha_corda(j, w, g.ci, g.c, j.fr); desenha_apoio(j, w, g.x, g.y - g.py, g.sup)
			"balanca": if not frente: _des_balanca(j, g, q)
			"concha":
				var a := mira(g) if g.e == 1 else (0.0 if g.e == 0 else lerpf(clampf(g.vx / 800.0, -1, 1), 0, g.n / 16.0))
				if frente:
					Dados.sp(j, "en_coxim", 1, g.x, g.y + 3, 1)
					if g.e == 1: var v := Vector2(sin(a), -cos(a)); var b := Vector2(g.x, g.y - 27) + v * (92 + 5 * sin(q * .25)); Dados.sp(j, "en_seta", q / 5, b.x, b.y, 1, 1.0, Color.WHITE, a); j.brilha.append([b, Color(1, .9, .4), 70.0, .4])
					continue
				var s := 1.0 + (.05 * sin(q * .3) if g.e == 1 else (.10 * maxf(0, 1 - g.n / 12.0) if g.e == 2 else .01 * sin(q * .05))); var co: float = 13.0 * exp(-g.n / 5.0) if g.e == 2 else 0.0; Dados.sp(j, "en_coxim", 0, g.x, g.y + 3, 1); Dados.sp(j, "en_concha", clampi(roundi(rad_to_deg(a) / 10.0) + 6, 0, 12), g.x - sin(a) * co, g.y - 27 + cos(a) * co * .5, 1, 1.0, Color.WHITE, 0.0, s)
			"espelho":
				if frente: continue
				for z in [[g.x, g.y], [g.x2, g.y2]]:
					if z[0] < o.x - 90 or z[0] > o.x + j.tela.x + 90: continue
					Dados.sp(j, "en_espelho", (q / 3 if g.n > 0 else q / 7), z[0], z[1] + 2, 1); j.brilha.append([Vector2(z[0], z[1] - 76), Color(.6, .7, 1), 110.0, .6 if g.n > 0 else .2])
			"roda":
				if frente: Dados.sp(j, "en_roda_b", 0, g.x, g.y + 7, 1); continue
				Dados.sp(j, "en_roda_p", 0, g.x, g.y - 62, 1); Dados.sp(j, "en_roda", int(fposmod(g.an, TAU / 8) / (TAU / 8) * 8), g.x, g.y - 62, 1); var c := clampf(g.c / 100.0, 0, 1)
				if c > .02: # o anel mostra a carga
					var al := 1.0 if g.e == 0 or g.e > 120 or (q / 6) % 2 == 0 else .35; j.draw_arc(Vector2(g.x, g.y - 62), 26, -PI / 2, -PI / 2 + TAU * c, 24, Color(0, 0, 0, .55), 9.0); j.draw_arc(Vector2(g.x, g.y - 62), 26, -PI / 2, -PI / 2 + TAU * c, 24, Color(.45, .95, 1, al), 5.0); j.brilha.append([Vector2(g.x, g.y - 62), Color(.5, .9, 1), 90.0, .3 + .4 * c])
				_des_ponte(j, g, q, o)
			"notas":
				if frente: continue
				for i in g.ps.size():
					var p: Dictionary = g.ps[i]; if p.x < o.x - 90 or p.x > o.x + j.tela.x + 90: continue
					var ds: float = ease(g.desc[i], 1.8); var py: float = lerpf(p.y, g.pe[i], ds); var ap := 1.0 - .45 * ds
					if g.pe[i] - py - 26 >= 20: coluna(j, p.x, py + 26, g.pe[i])
					elif ds > 0: Dados.sp(j, "en_col_b", 0, p.x, g.pe[i], 1, 1.0, Color(.82, .78, .84))
					if ds > 0 and ds < .9: Dados.sp(j, "en_nota", 0, p.x, py, 1, 1.0, Color(ap, ap, ap, minf(1, (.9 - ds) * 6))); continue
					elif ds > 0: continue
					var on: bool = i == 0 or i <= g.i and (i == g.i or g.seg[i] > 0 or i == g.i - 1)
					if on:
						var pis: bool = g.seg[i] > 0 and g.seg[i] < 54 and i > 0 and (g.seg[i] / 4) % 2 == 0 and i < g.i - 1
						Dados.sp(j, "en_nota", 0 if pis else q / 6, p.x, p.y + (1 if pis else 0), 1, 1.0, Color(.55, .5, .6) if pis else Color.WHITE)
						if not pis: j.brilha.append([Vector2(p.x, p.y + 8), Color(1, .4, .8), 84.0, .34 if i == g.i else .18])
					elif i == g.i + 1 or i > g.i: Dados.sp(j, "en_nota_x", 0, p.x, p.y, 1, 1.0, Color(1, 1, 1, .62 + .12 * sin(q * .08)))
					else: Dados.sp(j, "en_nota", 0, p.x, p.y, 1)
			"troca":
				if frente: continue
				for i in g.ps.size():
					var p: Dictionary = g.ps[i]; if p.x < o.x - 90 or p.x > o.x + j.tela.x + 90: continue
					var n := "en_troca_" + ("a" if g.lado[i] == 0 else "b"); if g.lado[i] == g.s: jatos(j, p.x, p.y, q); Dados.sp(j, n, q / 8, p.x, p.y, 1, 1.0 + .10 * maxf(0, (g.t - 4) / 10.0)); j.brilha.append([Vector2(p.x, p.y + 8), Color(.4, .8, 1) if g.lado[i] == 0 else Color(1, .4, .85), 74.0, .24])
					else: var cz := Color(.35, .8, 1) if g.lado[i] == 0 else Color(1, .4, .85); j.draw_rect(Rect2(p.x - 44, p.y + 1, 88, 15), Color(cz, .15 + .05 * sin(q * .1))); Dados.sp(j, n + "x", 0, p.x, p.y, 1)
## braço e pé numa peça só: a âncora do desenho é o ponto do braço onde a corda amarra
static func desenha_apoio(g, w: int, x: float, y: float, lado: int, cor := Color.WHITE, e := 1.0) -> void: Dados.sp(g, "en_apoio%d" % w, 0, x, y, -lado, e, cor)
static func jatos(g, x: float, y: float, q: int) -> void: for s in [-27, 27]: Dados.sp(g, "en_jato", (q + s) / 4, x + s, y + 17, 1)
static func _chao_de(f: Fase, p: Dictionary) -> float: # o primeiro chão embaixo do palco, ou o fundo do buraco
	var x := floori(p.x / T)
	for y in range(floori(p.y0 / T) + 1, f.alt): if firme(f, p.x, y * T + 8): return y * T
	return f.alt * T + 60.0
static func coluna(g, x: float, y0: float, y1: float) -> void:
	if y1 - y0 < 20: return
	var m: Dictionary = Dados.meta.en_col_m; var a: Array = m.q[0]; var k: float = m.k; var tx: Texture2D = Dados.fo(m.folha); var y := y0 + 8
	while y < y1 - 10: var h := minf(a[3] * k, y1 - 10 - y); g.draw_texture_rect_region(tx, Rect2(x - a[4] * k, y, a[2] * k, h), Rect2(a[0], a[1], a[2], h / k), Color(.82, .78, .84)); y += h
	Dados.sp(g, "en_col_b", 0, x, y1, 1, 1.0, Color(.82, .78, .84)); Dados.sp(g, "en_col_t", 0, x, y0, 1, 1.0, Color(.9, .87, .92))
static func desenha_corda(g, w: int, a: PackedVector2Array, b: PackedVector2Array, fr: float, e := 1.0) -> void:
	var n := b.size(); var no := "en_corda%d" % w; var p := a[0].lerp(b[0], fr); var ult := p; var d := Vector2.DOWN
	for i in range(1, n): var q := a[i].lerp(b[i], fr); d = q - p; Dados.sp(g, no, i - 1, p.x, p.y, 1, e, Color.WHITE, -atan2(d.x, d.y)); ult = q; p = q
	if w in [5, 7, 10] and "brilha" in g: g.brilha.append([ult - d * .5, [Color(1, .5, .15), Color(.7, .5, 1), Color(.3, .9, 1)][[5, 7, 10].find(w)], 62.0, .24])
static func _corrente(g, x: float, y0: float, y1: float) -> void: # elos pintados, de cima para baixo, cortados no comprimento certo
	var m: Dictionary = Dados.meta.en_corrente; var a: Array = m.q[0]; var k: float = m.k; var tx: Texture2D = Dados.fo(m.folha); var y := y1; var h: float = a[3]
	while y > y0: var c := minf(h * k, y - y0); g.draw_texture_rect_region(tx, Rect2(x - a[2] * k * .5, y - c, a[2] * k, c), Rect2(a[0], a[1] + h - c / k, a[2], c / k)); y -= c
static func _des_balanca(j, g: Dictionary, q: int) -> void:
	var a: Dictionary = g.ps[0]; var b: Dictionary = g.ps[1]; if g.sup != 0: Dados.sp(j, "en_gru", 0, (a.x if g.sup < 0 else b.x) + g.sup * 96.0, g.chao, -g.sup)
	desenha_balanca(j, a, b, g.yt, g.d, q); for p in [a, b]: j.brilha.append([Vector2(p.x, p.y + 16), Color(1, .5, .15), 70.0, .16])
## viga de ferro entre as polias; a corrente passa por cima e desce dos dois lados
static func desenha_balanca(g, a: Dictionary, b: Dictionary, yt: float, d: float, q: int) -> void:
	var s: float = signf(b.x - a.x); _corrente(g, a.x, yt, a.y - 12); _corrente(g, b.x, yt, b.y - 12); var m: Dictionary = Dados.meta.en_corrente; var z: Array = m.q[0]; var k: float = m.k; var tx: Texture2D = Dados.fo(m.folha); var c := Vector2((a.x + b.x) * .5, yt - 20); var l: float = absf(b.x - a.x) - 40.0
	g.draw_set_transform(c, -PI * .5, Vector2.ONE); var y := -l * .5
	while y < l * .5: var e := minf(z[3] * k, l * .5 - y); g.draw_texture_rect_region(tx, Rect2(-z[2] * k * .5, y, z[2] * k, e), Rect2(z[0], z[1], z[2], e / k)); y += e
	g.draw_set_transform(Vector2.ZERO)
	for p in [[a.x + s * 20.0, 1], [b.x - s * 20.0, -1]]: Dados.sp(g, "en_polia", posmod(int(d * .18), 6), p[0], yt, 1)
	for p in [a, b]: Dados.sp(g, "en_laje", q / 8, p.x, p.y, 1, 1.1, Color.WHITE, p.get("inc", 0.0))
## ponte de latão com energia por dentro: as pontas são inteiras e o meio se repete. Desligada, fica apagada e transparente
static func desenha_ponte(g, a: float, b: float, y: float, on: bool, u: float, q: int) -> void:
	var m: Dictionary = Dados.meta["en_ponte" if on else "en_ponte_x"]; var z: Array = m.q[(q / 5) % m.q.size()]; var k: float = m.k; var tx: Texture2D = Dados.fo(m.folha); var cor := Color.WHITE if on else Color(1, 1, 1, .5); var bw := 24.0 / k; var x := a; var fim := lerpf(a + 24.0, b, u) if on else b; var ty: float = y - z[5] * k; var mi: float = z[2] - bw * 2
	while x < fim - .5:
		var c := minf(24.0, fim - x); var sx: float = z[0] + (0.0 if x < a + 1 else (z[2] - bw if x > b - 25 else bw + fposmod((x - a - 24.0) / k, mi - bw))); g.draw_texture_rect_region(tx, Rect2(x, ty, c, z[3] * k), Rect2(sx, z[1], c / k, z[3]), cor); x += c
static func _des_ponte(j, g: Dictionary, q: int, o: Vector2) -> void:
	for p in g.ps:
		var a: float = p.x - p.w * .5; var b: float = p.x + p.w * .5; if b < o.x - 60 or a > o.x + j.tela.x + 60: continue
		var on: bool = g.e > 0; var fim: bool = g.e > 0 and g.e <= 110; motores(j, a, b, p.y, on, fim, q)
		if on and (not fim or (q / 5) % 2 == 0):
			desenha_ponte(j, a, b, p.y, true, clampf((PONTE - g.e) / 16.0, 0, 1), q); for i in int((b - a) / 48.0): j.brilha.append([Vector2(a + 24 + i * 48.0, p.y + 10), Color(.4, .85, 1), 90.0, .34])
		else: desenha_ponte(j, a, b, p.y, false, 1.0, q)
## dois motores a jato embaixo das pontas seguram a ponte no ar; desligada, ficam em marcha lenta; no fim, falham
static func motores(g, a: float, b: float, y: float, on: bool, fim: bool, q: int) -> void:
	for i in 2:
		var x: float = a + 20 if i == 0 else b - 20; var dy: float = sin(q * (.21 if on else .06) + i * 2.0) * (1.2 if on else 3.0) + (randf_range(-2, 2) if fim else 0.0); var f: float = (1.0 if on else .42) * (.55 if fim and (q / 4 + i) % 3 == 0 else 1.0) * (1.0 + .14 * sin(q * .9 + i)); var yy := y + 17 + dy
		for z in 3: var h: float = (62 - z * 16) * f; var l: float = 13 - z * 3.5; g.draw_colored_polygon(PackedVector2Array([Vector2(x - l, yy + 34), Vector2(x + l, yy + 34), Vector2(x + l * 1.5, yy + 34 + h), Vector2(x - l * 1.5, yy + 34 + h)]), Color(.35 + z * .25, 1, .95, .16 + z * .07))
		Dados.sp(g, "en_fole", 0, x, yy, 1)
## poses do Riky em cada mecânica, com os desenhos da forma em que ele está. Devolve true quando já desenhou.
const EMPURRA := {"": ["combo", 2, 3], "mini": ["combo", 2, 3], "nuvem": ["combo", 2, 3], "submarino": ["combo", 2, 3], "blindado": ["combo", 2, 3], "cabeludo": ["combo", 2, 3], "rickanjo": ["combo", 2, 3], "capa": ["golpe", 1, 2], "ninja": ["golpe", 4, 5], "gelo": ["golpe", 4, 5], "eletrico": ["golpe", 4, 5], "gigante": ["golpe", 1, 4], "mineiro": ["golpe", 2, 4]}
static func _forma(r: Ricky) -> String: return "r13_" + ("ricky" if r.poder == "" else r.poder) + "_"
static func pose(j) -> bool:
	var r: Ricky = j.r; var q: int = j.q; var b := _forma(r); var mao := Vector2(r.x, r.y - r.h + 4)
	if not j.larga.is_empty() and j.eng.is_empty(): # saltando para fora da corda: três quadros, soltando o giro
		var z: Dictionary = j.larga; if r.chao or j.estado != "joga" or not Dados.meta.has(b + "larga"): j.larga = {}
		else: Dados.sp(j, b + "larga", mini(2, int(z.t / 4.0)), mao.x, mao.y, z.d, 1.0, Color.WHITE, -z.a * maxf(0.0, 1.0 - z.t / 16.0) + z.d * z.t * .012); return true
	if j.empurra > 0 and r.chao and j.eng.is_empty(): # o tranco na bola de neve
		var e: Array = EMPURRA.get(r.poder, EMPURRA[""]); var n: String = b + e[0]; if Dados.meta.has(n): Dados.sp(j, n, e[1] if j.empurra > 11 else e[2], r.x + r.dir * (2 if j.empurra > 11 else 5), r.y, r.dir); return true
	if j.espelha > 0 and Dados.meta.has(b + "anda"): var sx: float = clampf(1.0 - (j.espelha - 1) / 8.0, .14, 1.0); Dados.sp(j, b + "anda", q / 4, r.x, r.y, r.dir, sx, Color(1, 1, 1).lerp(Color(.7, .85, 1), 1 - sx), 0.0, 1.0 / sx); return true # sai do vidro fino e enche
	if j.festeja > 0 and r.chao and absf(r.vx) < 30 and j.eng.is_empty() and Dados.meta.has(b + "festa"): Dados.sp(j, b + "festa", q / 9, r.x, r.y, r.dir); return true
	if j.eng.is_empty(): return false
	var g: Dictionary = j.eng
	match g.k:
		"cipo":
			var gi: float = -lerpf(g.get("aa", g.a), g.a, j.fr)
			if absf(g.sob) > .3 and Dados.meta.has(b + "cipo"): Dados.sp(j, b + "cipo", posmod(int(g.passo if g.sob > 0 else -g.passo), 6), mao.x, mao.y, 1, 1.0, Color.WHITE, gi); return true
			if Dados.meta.has(b + "corda"): Dados.sp(j, b + "corda", clampi(roundi((g.per * r.dir + 1.0) * 4.0), 0, 8), mao.x, mao.y, r.dir, 1.0, Color.WHITE, gi); return true
		"dente": if Dados.meta.has(b + "corda"): Dados.sp(j, b + "corda", clampi(roundi((clampf(r.vx * r.dir / 250.0 * .5 + g.get("sv", 0.0) * .25 * r.dir, -1, 1) + 1.0) * 4.0), 0, 8), mao.x, mao.y, r.dir, 1.0, Color.WHITE, float(g.get("s", 0.0))); return true
		"concha": if g.n < 9 and Dados.meta.has(b + "salto2"): var u: float = g.n / 9.0; Dados.sp(j, b + "salto2", 0, r.x, r.y - 34 * (1 - u), r.dir, 1.0 - u * .9, Color.WHITE, u * 5.0 * r.dir); return true
	return false
