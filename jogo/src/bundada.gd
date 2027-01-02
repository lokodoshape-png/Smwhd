class_name Bundada
## a pancada no chão muda com a transformação: uma onda desenhada sai para cada lado do Riky, com raio de alcance, tremor e som próprios
const PAR := {
	"": {"r": 74, "tr": 6, "s": "impacto"}, "mini": {"r": 40, "tr": 2, "s": "pisa"}, "gigante": {"r": 150, "tr": 15, "s": "mt_esmaga"}, "blindado": {"r": 128, "tr": 13, "s": "mt_pedra"},
	"mineiro": {"r": 98, "tr": 10, "s": "mt_pedra"}, "gelo": {"r": 92, "tr": 7, "s": "mt_gelo"}, "eletrico": {"r": 96, "tr": 7, "s": "mt_raio"}, "cabeludo": {"r": 92, "tr": 8, "s": "mt_fogo"},
	"ninja": {"r": 88, "tr": 5, "s": "mt_corte"}, "submarino": {"r": 92, "tr": 6, "s": "agua"}, "nuvem": {"r": 78, "tr": 4, "s": "ab_nuvem"}, "capa": {"r": 88, "tr": 6, "s": "mt_vento"}}
static var ativa := false # vale enquanto a onda está acertando os inimigos
static func raio(p: String) -> float: return float(PAR.get(p, PAR[""]).r)
## onda de um lado: n desenho, e tamanho, d passos que dura
static func _onda(j, n: String, e: float, d: int, c := Color.WHITE, atraso := 0) -> void:
	for s in [-1, 1]: j.fx.append({"k": "bl", "n": n, "x": j.r.x + s * 9.0, "y": j.r.y + 3.0, "vx": 0.0, "vy": 0.0, "t": -atraso, "d": d, "e": e, "dr": s, "r": 1, "c": c})
## pontas que rompem o chão de cada lado, inclinadas para fora, uma depois da outra
static func _brota(j, n: String, xs: Array, es: Array, d := 46) -> void:
	for s in [-1, 1]:
		for z in xs.size():
			var x: float = j.r.x + s * float(xs[z]); var y: float = j.f.chao(x, j.r.y - 20, 2)
			if y == INF or absf(y - j.r.y) > 30 or j.f.duro_em(x, y - 14): continue # só onde há chão livre
			j.fx.append({"k": "bl", "n": n + str(z % 2), "x": x, "y": y + 4.0, "vx": 0.0, "vy": 0.0, "t": -1 - z * 4, "d": d, "e": es[z], "dr": s, "r": 1, "c": Color.WHITE, "so": true})
static func _pedra(j, x: float, y: float, vx: float, vy: float, n: int, e: float, d := 62) -> void: j.fx.append({"k": "bdp", "n": "bd_pedra%d" % n, "x": x, "y": y, "vx": vx, "vy": vy, "t": 0, "d": d, "e": e, "a": j.rng.randf() * 8.0, "g": 24.0, "r": 1, "c": Color.WHITE, "pu": 0})
static func _anel(j, r_: float, c: Color) -> void: j.fx.append({"k": "anel", "x": j.r.x, "y": j.r.y, "vx": 0.0, "vy": 0.0, "t": 0, "d": 18, "r": r_, "c": c})
static func cai(j) -> void:
	var r: Ricky = j.r; var p: String = r.poder; var P: Dictionary = PAR.get(p, PAR[""]); var R: RandomNumberGenerator = j.rng; var x := r.x; var y := r.y
	j.treme = maxi(j.treme, int(P.tr)); j.amassa = 6; j.som(P.s); if p != "" and p != "mini": j.som("impacto", .9)
	if j.mudo: return
	match p:
		"mini": _onda(j, "bl_po", .40, 24)
		"gigante":
			_onda(j, "bl_fumo", 1.5, 44); _onda(j, "bl_po", 1.25, 34, Color.WHITE, 3); _anel(j, 150, Color(1, .85, .55)); _brota(j, "bl_rocha", [62, 104, 140], [1.0, .78, .55], 50)
			for s in [-1, 1]: for z in 5: _pedra(j, x + s * (20 + z * 14), y - 8, s * R.randf_range(70, 260), -R.randf_range(300, 560), z % 3, R.randf_range(.9, 1.35), 74)
		"blindado":
			_onda(j, "bl_fumo", 1.45, 40); _anel(j, 120, Color(.85, .78, .70)); _brota(j, "bl_rocha", [46, 82, 114], [.84, .64, .46], 48)
			for s in [-1, 1]: for z in 4: _pedra(j, x + s * (16 + z * 12), y - 8, s * R.randf_range(70, 230), -R.randf_range(260, 480), z % 3, R.randf_range(.8, 1.2), 68)
		"mineiro":
			_onda(j, "bl_po", 1.15, 32); _brota(j, "bl_rocha", [44, 76], [.50, .36], 40); j.faisca(x, y - 6, Color(1, .85, .4), 12, 260)
			for s in [-1, 1]: for z in 4: _pedra(j, x + s * (12 + z * 9), y - 8, s * R.randf_range(60, 210), -R.randf_range(240, 420), 1 + z % 2, R.randf_range(.6, .95), 54)
		"gelo":
			_onda(j, "bl_neve", .85, 30); _brota(j, "bl_gelo", [32, 60, 84], [.62, .48, .34], 46)
			for z in 8: j.fx.append({"k": "lgelo", "x": x + R.randf_range(-30, 30), "y": y - 10, "vx": R.randf_range(-210, 210), "vy": -R.randf_range(140, 330), "t": 0, "d": 36, "r": z, "c": Color.WHITE})
		"eletrico": _onda(j, "bl_raio", 1.0, 34); _onda(j, "bl_po", .55, 24); _anel(j, 92, Color(.6, .93, 1)); j.clarao = maxf(j.clarao, .10)
		"cabeludo": _onda(j, "bl_fogo", .95, 36); _anel(j, 88, Color(1, .6, .2)); j.faisca(x, y - 8, Color(1, .62, .2), 12, 280)
		"submarino": _onda(j, "bl_agua", 1.0, 36)
		"ninja": _onda(j, "bl_corte", .95, 28); _onda(j, "bl_po", .55, 24); j.faisca(x, y - 8, Color(1, .6, .85), 10, 260)
		"nuvem": _onda(j, "bl_nuvem", 1.0, 36); _onda(j, "bl_nuvem", .6, 30, Color.WHITE, 5)
		"capa": _onda(j, "bl_vento", 1.0, 34); _anel(j, 84, Color(1, .5, .45))
		_: _onda(j, "bl_po", .85, 30)
## pedra voando: cai, quica duas vezes e para
static func anda(p: Dictionary, f: Fase) -> void:
	p.vy += p.g; p.a += p.vx * .0026
	if p.vy > 0 and f.duro_em(p.x, p.y + 9 * p.e): p.y = floorf((p.y + 9 * p.e) / 48.0) * 48.0 - 9 * p.e; p.pu += 1; p.vy = -p.vy * .38 if p.pu < 3 and p.vy > 90 else 0.0; p.vx *= .55 if p.pu < 3 else .8
	if f.duro_em(p.x + signf(p.vx) * 10, p.y - 4): p.vx *= -.4
static func des(j, p: Dictionary) -> void:
	if p.t < 0: return
	if p.k == "bdp":
		if p.t > p.d - 16 and int(p.t) % 4 < 2: return
		Dados.sp(j, p.n, posmod(int(p.a), 8), p.x, p.y, 1, p.e); return
	var m: Dictionary = Dados.meta[p.n]; var nq: int = m.q.size(); var i := mini(nq - 1, int(p.t) * nq / int(p.d)); var g: Array = m.q[i]; var k: float = float(m.k) * p.e
	if p.has("so"): # o que brotou apaga piscando depois de desmoronar
		if p.t > p.d - 8 and int(p.t) % 4 < 2: return
		Dados.sp(j, p.n, i, p.x, p.y, p.dr, p.e); return
	if not p.has("lim"): # até onde há chão: a onda não atravessa parede nem passa da beirada
		p.lim = 30.0; while p.lim < 190.0 and not j.f.duro_em(p.x + p.dr * (p.lim + 8.0), p.y - 16) and j.f.chao(p.x + p.dr * (p.lim + 8.0), p.y - 22, 2) != INF: p.lim += 8.0
	var l: float = minf(g[2], p.lim / k + float(g[4])) # a parte do desenho que cabe
	if l > 1: j.draw_set_transform(Vector2(p.x, p.y), 0, Vector2(k * p.dr, k)); j.draw_texture_rect_region(Dados.fo(m.folha), Rect2(-g[4], -g[5], l, g[3]), Rect2(g[0], g[1], l, g[3]), p.c); j.draw_set_transform(Vector2.ZERO)
	var lz = {"bl_fogo": Color(1, .6, .2), "bl_raio": Color(.55, .9, 1)}.get(p.n); if lz != null and p.t < p.d - 6: j.brilha.append([Vector2(p.x + p.dr * minf(p.lim, 10.0 + 90.0 * p.t / p.d), p.y - 20), lz, 110.0, .32])

# ---------------------------------------------------------------- o que fica em volta de quem levou
const EV := {"eletrico": "ev_raio", "gelo": "ev_gelo", "cabeludo": "ev_fogo", "submarino": "ev_agua", "capa": "ev_vento", "ninja": "ev_corte"}
const TINTA := {"gelo": Color(.62, .88, 1.45), "cabeludo": Color(1.25, .62, .42), "submarino": Color(.72, .92, 1.25), "blindado": Color(.80, .76, .72)}
static func bate(j, e) -> void: # partículas do golpe no inimigo
	if j.mudo: return
	var c := Vector2(e.x, e.y - e.h * .5); var R: RandomNumberGenerator = j.rng
	match str(e.pod):
		"blindado", "gigante", "mineiro": for z in 5: _pedra(j, c.x + R.randf_range(-14, 14), c.y, R.randf_range(-170, 170), -R.randf_range(220, 420), 1 + z % 2, R.randf_range(.5, .8), 46)
		"nuvem": for z in 6: j.fx.append({"k": "ef", "n": "ng_fumo", "x": c.x + (z - 2.5) * 10, "y": c.y, "vx": (z - 2.5) * 30, "vy": -R.randf_range(10, 60), "t": -z, "d": 34, "e": R.randf_range(.8, 1.2), "dr": 1, "r": 1, "c": Color.WHITE})
		"gelo": for z in 6: j.fx.append({"k": "lgelo", "x": c.x, "y": c.y, "vx": R.randf_range(-190, 190), "vy": -R.randf_range(160, 340), "t": 0, "d": 36, "r": z, "c": Color.WHITE})
		"cabeludo": j.faisca(c.x, c.y, Color(1, .62, .2), 8, 240)
		"submarino": for z in 7: j.fx.append({"k": "ef", "n": "ng_agua", "x": c.x, "y": c.y, "vx": R.randf_range(-170, 170), "vy": -R.randf_range(150, 330), "g": 15.0, "t": 0, "d": 32, "e": R.randf_range(.8, 1.2), "dr": 1, "r": 1, "c": Color.WHITE})
static func volta(j, e, u: int, dura: int, H: float) -> void: # efeito do poder girando em volta do corpo enquanto ele apanha
	var n: String = EV.get(str(e.pod), ""); if n == "": return
	var k := clampf(maxf(e.w, H) / 56.0, .7, 2.0); var some := clampf((dura - u) / 10.0, 0, 1); var m: int = Dados.meta[n].q.size(); var i := u / 3
	if n == "ev_gelo": i = mini(i, m - 1)
	if n == "ev_corte": i = (u / 2) % (m + 4); if i >= m: return
	if some < 1 and u % 4 < 2: return
	Dados.sp(j, n, i % m, e.x, e.y - maxf(18.0, H * .42), 1, k)
	var lz = {"ev_raio": Color(.55, .92, 1), "ev_fogo": Color(1, .55, .15), "ev_gelo": Color(.5, .85, 1)}.get(n); if lz != null: j.brilha.append([Vector2(e.x, e.y - H * .4), lz, 110.0, (.38 if n != "ev_raio" or u % 6 < 3 else .18)])
