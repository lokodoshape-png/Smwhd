class_name Derrota
## derrotas do Riky: cada causa tem voo, chegada e final próprios, com peso, quique e efeito no corpo
## ar: no voo · chao: o que faz ao chegar, por quantos quadros · cai: desaba · fim: laço até recomeçar
const SEQ := {
	"m18_queima": {"ar": "mr_fogo_ar", "chao": "mr_fogo_chao", "t": 62, "cai": "mr_fogo_cai", "fim": "mr_fogo_fim"},
	"m18_choca": {"ar": "mr_choque_ar", "chao": "", "t": 0, "cai": "mr_choque_cai", "fim": "mr_choque_fim"},
	"m18_amassa": {"ar": "mr_amassa_ar", "chao": "", "t": 0, "cai": "mr_amassa_cai", "fim": "mr_amassa_fim"},
	"m18_fura": {"ar": "mr_dor_ar", "chao": "mr_dor_pula", "t": 60, "cai": "mr_dor_cai", "fim": "mr_dor_fim"},
	"m18_afoga": {"ar": "mr_agua_ar", "chao": "", "t": 0, "cai": "", "fim": "mr_agua_ar"},
	"m18_veneno": {"ar": "mr_veneno_ar", "chao": "mr_veneno_chao", "t": 78, "cai": "mr_veneno_cai", "fim": "mr_veneno_fim"},
	"m18_areia": {"ar": "mr_tonto_ar", "chao": "mr_areia_chao", "t": 56, "cai": "mr_areia_cai", "fim": "mr_areia_fim"},
	"m18_tonto": {"ar": "mr_tonto_ar", "chao": "", "t": 0, "cai": "mr_tonto_cai", "fim": "mr_tonto_fim"},
	"m18_gela": {"ar": "mr_gelo_ar", "chao": "", "t": 0, "cai": "", "fim": "mr_gelo_fim"}}
const PARA := 20 # congela no golpe antes de voar
static func _livre(j, nx: float) -> bool: return not j.f.duro_em(nx + signf(nx - j.r.x) * 22.0, j.r.y - 30) and j.f.chao(nx, j.r.y - 10, 1) < INF
## um passo do corpo derrotado. Devolve verdadeiro quando cuida de tudo sozinho
static func passo(j, mk: String) -> void:
	var r: Ricky = j.r; var et: int = j.et; var ts: int = et - j.pousou if r.chao else 0
	if et == 1:
		j.quique = 0; j.solo_m = not j.f.molhado(r.x, r.y - 30) and j.f.chao(r.x, r.y - 20, 1) < INF and absf(j.f.chao(r.x, r.y - 20, 1) - r.y) < 6
		r.vy = {"m18_queima": -500.0, "m18_veneno": -270.0, "m18_areia": 0.0 if j.solo_m else -200.0, "m18_gela": -230.0, "m18_choca": -120.0, "m18_amassa": -400.0}.get(mk, -450.0)
	if et <= PARA: return
	if mk == "m18_afoga" or j.f.molhado(r.x, r.y - 30) != 0: # na água o corpo boia de costas, sem peso
		r.vy = lerpf(r.vy, -42.0 if j.f.molhado(r.x, r.y - 58) != 0 else sin(et * .08) * 10.0, .06); r.y += r.vy / 60.0; r.x += sin(et * .05) * .5 if not j.f.duro_em(r.x + signf(sin(et * .05)) * 20, r.y - 30) else 0.0; return
	if r.chao:
		match mk:
			"m18_queima": if ts < 62: _corre(j, 2.1, ts, 18)
			"m18_fura": if ts < 60: _corre(j, -.9, 0, 999)
			"m18_veneno": if ts < 78: _corre(j, .45, ts, 32)
			"m18_gela": var v := maxf(0.0, 3.0 - ts * .07); var nx := r.x - r.dir * v; if v > 0 and _livre(j, nx): r.x = nx; if ts % 5 == 0: j.poeira(r.x, r.y, 1) # o bloco desliza até parar
		return
	if mk == "m18_choca" and et < 52: r.y -= .35; return # preso no choque, tremendo no ar
	var g := 26.0
	if mk == "m18_gela": g = 40.0
	if mk == "m18_amassa" and r.vy > 0: r.vy = minf(r.vy, 130.0); g = 12.0; var s := sin(et * .11) * 2.0; r.x += s if not j.f.duro_em(r.x + signf(s) * 30, r.y - 20) else 0.0 # plana como folha
	elif mk != "m18_choca": r.x -= r.dir * 1.7 * (.5 if j.quique else 1.0) if not j.f.duro_em(r.x - r.dir * 26, r.y - 30) else 0.0
	r.vy = minf(r.vy + g, 900.0); var ny: float = r.y + r.vy / 60.0; var ch: float = j.f.chao(r.x, r.y - 20, 3) if r.vy > 0 else INF
	if ch < INF and ny >= ch:
		ny = ch; j.som("impacto", 1.0 if j.quique == 0 else 1.25); j.treme = (9 if mk == "m18_gela" else 5) if j.quique == 0 else 2; j.poeira(r.x, r.y, 5 if j.quique == 0 else 2)
		if j.quique == 0 and r.vy > 220 and not mk in ["m18_amassa", "m18_areia"]: j.quique = 1; r.vy = -r.vy * (.30 if mk != "m18_gela" else .16)
		else: r.chao = true; j.pousou = et; r.vy = 0.0; if mk == "m18_gela": j.som("quebra", 1.2)
	r.y = ny
static func _corre(j, v: float, ts: int, vira: int) -> void:
	var r: Ricky = j.r
	if vira < 900 and ts > 0 and ts % vira == 0: r.dir = -r.dir
	var nx := r.x + r.dir * v
	if _livre(j, nx): r.x = nx
	elif vira < 900: r.dir = -r.dir
## qual desenho, com giro e deslocamento: [nome, quadro, giro, dx, dy]
static func quadro(j, mk: String) -> Array:
	var r: Ricky = j.r; var et: int = j.et; var s: Dictionary = SEQ[mk]; var d: int = r.dir; var ts: int = et - j.pousou
	if j.causa == "lava": return ["mr_fogo_ar", et / 3, 0.0, 0.0, 0.0] if mk != "m18_gela" else ["mr_gelo_ar" if et < 110 else "mr_gelo_fim", et / 4, sin(et * .05) * .09, 0.0, 26.0 if j.pousou > 0 else 0.0]
	var tr := sin(et * 2.7) * 2.6 * (1.0 - et / float(PARA)) if et < PARA else 0.0
	if not r.chao:
		if mk == "m18_gela" and et <= 21: return ["mr_gelo_sobe", mini(6, et / 3), 0.0, tr, 0.0]
		if et < PARA: return [s.ar, et / 3 if mk == "m18_choca" else 0, -d * .10, tr, 0.0]
		var giro := 0.0; var u := clampf((et - PARA) / 36.0, 0, 1)
		match mk:
			"m18_tonto", "m18_fura": giro = -d * TAU * smoothstep(0.0, 1.0, u) # um mortal inteiro: chega de pé
			"m18_amassa": giro = sin(et * .11 + .9) * .30
			"m18_gela": giro = -d * .22 * sin(u * PI)
			"m18_veneno": giro = -d * .25 * sin(u * PI)
			"m18_afoga": giro = -d * .95 * smoothstep(40.0, 150.0, et)
		return [s.ar, et / (3 if mk != "m18_afoga" else 5), giro, sin(et * 2.9) * 2.5 if mk == "m18_choca" and et < 52 else 0.0, 0.0]
	if ts < s.t: return [s.chao, ts / (3 if mk == "m18_queima" else 4), 0.0, 0.0, 0.0]
	ts -= s.t; var pc := 3 if mk == "m18_amassa" else 4; var nc: int = Dados.meta[s.cai].q.size() if s.cai != "" else 0
	if ts < nc * pc: return [s.cai, ts / pc, 0.0, 0.0, 0.0]
	return [s.fim, (ts - nc * pc) / (3 if mk == "m18_gela" else 5), 0.0, 0.0, 0.0]
static func _ef(j, n: String, x: float, y: float, vx: float, vy: float, g: float, d: int, e := 1.0, dr := 1) -> void: j.fx.append({"k": "ef", "n": n, "x": x, "y": y, "vx": vx, "vy": vy, "g": g, "t": 0, "d": d, "e": e, "dr": dr, "r": 1, "c": Color.WHITE})
## efeitos no tempo certo de cada derrota
static func solta(j, mk: String) -> void:
	var r: Ricky = j.r; var et: int = j.et; var R: RandomNumberGenerator = j.rng; var d: int = r.dir; var s: Dictionary = SEQ[mk]; var ts: int = et - j.pousou if r.chao else -1; var nc: int = Dados.meta[s.cai].q.size() if s.cai != "" else 0; var tf: int = ts - s.t - nc * 4
	match mk:
		"m18_queima":
			if (not r.chao or ts < s.t) and et % 5 == 0: _ef(j, "ng_fumo", r.x + R.randf_range(-14, 14), r.y - 70, R.randf_range(-16, 16), -62.0, 0.0, 34, .8)
			if ts == s.t: j.som("tr_bolha"); for z in 4: _ef(j, "ng_fumo", r.x + (z - 1.5) * 13, r.y - 26, (z - 1.5) * 16, -40.0, 0.0, 40, 1.1)
			if tf >= 0 and tf % 80 == 41: _ef(j, "ng_bafo", r.x + d * 30, r.y - 40, d * 34.0, -8.0, 0.0, 34, 1.0, d); j.som("cospe", .8) # tosse
			if tf >= 0 and tf % 22 == 6: _ef(j, "ng_fumo", r.x - d * 6, r.y - 72, R.randf_range(-6, 6), -30.0, 0.0, 46, .7)
		"m18_choca":
			if not r.chao and et < 52 and et % 12 == 1: j.som("raio", 1.3); j.clarao = maxf(j.clarao, .22)
			if tf >= 0 and tf % 80 in [31, 66]: j.som("tz_bip", .7); j.faisca(r.x, r.y - 50, Color(.7, .95, 1), 6, 170)
			if tf >= 0 and tf % 26 == 4: _ef(j, "ng_fumo", r.x - d * 8, r.y - 76, 0.0, -32.0, 0.0, 44, .7)
		"m18_gela":
			if et in [2, 10, 18]: j.som("gelo", 1.0 + et * .02); j.faisca(r.x, r.y - et * 3.6, Color(.8, .97, 1), 8, 200)
			if ts == 0: for i in 8: j.fx.append({"k": "lgelo", "x": r.x + R.randf_range(-22, 22), "y": r.y - R.randf_range(8, 60), "vx": R.randf_range(-200, 200), "vy": R.randf_range(-330, -80), "t": 0, "d": 40, "r": i, "c": Color.WHITE})
			if ts > 20 and ts % 34 == 0: _ef(j, "ng_bafo", r.x + d * 30, r.y - 48, d * 20.0, -6.0, 0.0, 34, .7, d)
		"m18_veneno":
			if et % 17 == 0: _ef(j, "ng_gosma", r.x + d * 12, r.y - (52 if ts < s.t else 34), d * 12.0, 0.0, 6.0, 34, .8)
			if et % 23 == 0: _ef(j, "ng_fumo", r.x + R.randf_range(-12, 12), r.y - 74, 0.0, -36.0, 0.0, 40, .6)
		"m18_fura":
			if et == 1: j.faisca(r.x, r.y - 30, Color(.9, .95, .6), 10, 220)
			if ts >= 0 and ts < s.t and ts % 20 == 0: j.som("pisa", 1.3)
			if tf >= 0 and tf % 14 == 0: for l in [-1, 1]: _ef(j, "ng_agua", r.x + d * 22 + l * 9, r.y - 24, l * 46.0, -90.0, 7.0, 26, .7) # choro
		"m18_areia":
			if ts == 0: j.som("tr_raspa"); for z in 7: _ef(j, "ng_areia", r.x + (z - 3) * 9, r.y - 8, (z - 3) * 42.0, -150.0, 11.0, 32)
			if ts > 0 and et % 9 == 0: _ef(j, "ng_areia2", r.x + R.randf_range(-34, 34), r.y - 6, R.randf_range(-30, 30), -80.0, 10.0, 26, .9)
		"m18_amassa":
			if ts in [9, 21]: j.som("mola", 1.2 if ts == 9 else 1.5)
		"m18_afoga":
			if et % 9 == 0: j.fx.append({"k": "bolha", "x": r.x + d * 14, "y": r.y - 50, "vx": R.randf_range(-8, 14), "vy": -60.0, "t": 0, "d": 50, "r": et % 3, "c": Color.WHITE})
## por cima do corpo: labareda que vai apagando, choque em volta, estrelas rodando a cabeça
static func corpo(j, mk: String, e: float, atras: bool) -> void:
	var r: Ricky = j.r; var et: int = j.et; var ts: int = et - j.pousou if r.chao else -1; var s: Dictionary = SEQ[mk]
	if mk == "m18_queima" and (ts < s.t):
		var k := 1.0 if ts < 0 else clampf(1.0 - ts / 66.0, .25, 1.0); var n := "ng_chama" if j.palco == null or j.palco.w != 9 else "ng_chama9"; if not atras: j.brilha.append([Vector2(r.x, r.y - 40), Color(1, .6, .2), 150.0, .26 * k])
		for z in ([[-15.0, -40.0, 1, 1.05], [14.0, -46.0, 4, .95]] if atras else [[-10.0, -4.0, 0, .85], [11.0, -12.0, 3, .9], [1.0, -62.0, 6, .8]]): Dados.sp(j, n, et / 3 + int(z[2]), r.x + z[0] * e, r.y + (z[1] + 10.0) * e, 1 if z[0] > 0 else -1, e * k * z[3])
	if mk == "m18_choca" and not atras and not r.chao: Dados.sp(j, "ng_arco", et / 3, r.x, r.y - 42 * e, 1 if (et / 8) % 2 == 0 else -1, 2.1 * e); j.brilha.append([Vector2(r.x, r.y - 40), Color(.8, .95, 1), 170.0, .22 + .18 * sin(et * 1.7)])
	if mk == "m18_tonto" and ts >= 0:
		for z in 4: var a := et * .10 + z * TAU / 4; if (sin(a) < 0) == atras: Dados.ic(j, "estrela", Vector2(r.x - r.dir * 6 + cos(a) * 30 * e, r.y - 78 * e + sin(a) * 9), int(13 + 3 * sin(a)))
