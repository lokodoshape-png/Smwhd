class_name Trono extends RefCounted
## o trono de cada chefe: ele espera sentado, conversa ali mesmo, levanta e quebra o trono com o próprio poder. Aí a luta começa
## sai: para onde salta; alto: altura do salto; bate: quadro do impacto; modo: como os pedaços voam
const Q := {
	"trollzito": {"sai": 0.0, "alto": 190.0, "voa": 46, "bate": 46, "modo": "esmaga", "cor": "9aa4b0"}, "moneycoach": {"sai": 0.0, "alto": 460.0, "voa": 50, "bate": 50, "modo": "esmaga", "cor": "ffce4a"},
	"climatico": {"sai": -150.0, "alto": 70.0, "voa": 26, "bate": 66, "modo": "gelo", "cor": "bff0ff"}, "teorico": {"sai": -150.0, "alto": 60.0, "voa": 24, "bate": 70, "modo": "aperta", "cor": "b06030"},
	"ragegamer": {"sai": 0.0, "alto": 0.0, "voa": 10, "bate": 62, "modo": "explode", "cor": "ff8a20"}, "guruzinha": {"sai": -150.0, "alto": 56.0, "voa": 24, "bate": 68, "modo": "sopro", "cor": "ff8ad0"},
	"haterzinho": {"sai": -150.0, "alto": 10.0, "voa": 24, "bate": 58, "modo": "esmaga", "cor": "8a4ae0"}, "botnet": {"sai": -160.0, "alto": 80.0, "voa": 26, "bate": 70, "modo": "explode", "cor": "ff5040"},
	"rainha": {"sai": -150.0, "alto": 50.0, "voa": 24, "bate": 66, "modo": "corta", "cor": "e02848"}, "tiktreta": {"sai": -160.0, "alto": 90.0, "voa": 26, "bate": 72, "modo": "suga", "cor": "50e0ff"}}
static func tem(c) -> bool: return not c.mini and Q.has(c.id) and Dados.meta.has("trono_" + c.id) and Dados.meta.has(c.id + "_senta")
static func sentado(c) -> bool: return not c.tron.is_empty() and c.golpe in ["ocupa", "nota", "pose"]
static func inteiro(c) -> bool: return not c.tron.is_empty() and not c.tron.get("foi", false)
static func senta(c) -> void: c.tron = {"x": c.x, "y": c.y, "foi": false}; c.dir = -1; c.vx = 0
static func quebra(c, j) -> void:
	var d: Dictionary = Q[c.id]; var u: int = c.et; var tx: float = c.tron.x; var ty: float = c.tron.y; var voa := float(d.voa); var bate: int = d.bate
	var alt_ := float(Dados.meta["trono_" + c.id].get("assento", 72.0)) - 6.0 # altura do assento: ele fica de pé ali antes de pular
	c.inv = 2; c.fere = false; c.vx = 0; c.vy = 0; c.ataca = 0
	if u == 1: j.som("pula", .7); j.treme = maxi(j.treme, 4)
	# sai do assento num salto de verdade: agacha, sobe, cai
	if u <= 8: c.y = ty - (alt_ if u > 2 else 0.0)
	elif u < 8 + int(voa) and c.id != "ragegamer":
		var k := (u - 8) / voa; c.x = tx + float(d.sai) * k; c.y = ty - alt_ * (1.0 - k) - sin(k * PI) * float(d.alto)
		if c.id == "moneycoach": c.y = ty - (sin(k * PI) * float(d.alto) + alt_ * (1.0 - k))
	elif c.id != "ragegamer":
		if c.y != ty: c.y = ty; j.som("ch_queda" if d.modo == "esmaga" else "pousa"); j.treme = maxi(j.treme, 8); for k in 6: j.poeira(c.x - 50 + k * 20, ty)
		c.x = tx + float(d.sai)
	if d.modo == "esmaga" and c.id != "haterzinho": bate = 8 + int(voa)
	c.dir = 1 if float(d.sai) < 0 and u > 20 and u < bate + 8 else -1
	_antes(c, j, d, u, tx, ty, bate)
	if u == bate: _estoura(c, j, d, tx, ty)
	if c.id == "ragegamer": c.y = (ty - (alt_ if u > 2 else 0.0)) if u < bate else minf(ty, ty - alt_ + pow(u - bate, 2) * .9)
	if u > bate + 46: c.y = ty; c.alfa = 1.0; c.fere = true; c.tron.foi = true; c.golpe = c.rot[0][0]; c.et = 0; c.ig = 0; c.vx = 0
## cada poder avisa o que vem antes do estouro
static func _antes(c, j, _d: Dictionary, u: int, tx: float, ty: float, bate: int) -> void:
	var cy := ty - 90.0; var rest := bate - u
	match c.id:
		"climatico":
			if u in [38, 48, 58]: j.som("raio"); j.treme = maxi(j.treme, 6); Morte.solta(j, "px_raio", tx + [-30, 34, 0][[38, 48, 58].find(u)], cy - 60, 30, 1.5); Morte.solta(j, "px_geada", tx, cy + 30, 34, 1.3)
			if u > 34 and u < bate and u % 3 == 0: j.faisca(tx + randf_range(-70, 70), cy + randf_range(-80, 80), Color("d8f8ff"), 1, 60)
		"teorico":
			if u == 34: j.som("ab_misterio")
			if u > 40 and u < bate and u % 8 == 0: j.som("mt_estala", .7); j.treme = maxi(j.treme, 4); j.faisca(tx + randf_range(-60, 60), cy, Color("c88348"), 4, 120)
		"ragegamer":
			if u == 10: j.som("ch_ferve")
			if u > 12 and u < bate and u % 7 == 0: Morte.solta(j, "px_fogo", tx + randf_range(-80, 80), ty - randf_range(10, 120), 30, 1.1); j.treme = maxi(j.treme, 3 + u / 12)
			if u > 20 and u < bate: j.brilha.append([Vector2(tx, cy), Color(1, .5, .15), 200.0 + u * 4, .2 + u * .008])
		"guruzinha":
			if u in [36, 46, 56]: j.som("ab_vup", 1.3); j.treme = maxi(j.treme, 5); for k in 3: Morte.solta(j, "px_amor", c.x + 50, c.y - 80 + (k - 1) * 46, 26, 1.1, 5.4)
		"haterzinho":
			if u == 10: Morte.solta(j, "px_implode", tx, cy, 30, 1.2); j.som("some")
			c.alfa = clampf(absf(u - 24) / 12.0, .0, 1.0) if u > 8 and u < 40 else 1.0
			if u == 34: j.som("tz_ruim")
		"botnet":
			if u == 36: j.som("laser")
			if u > 36 and u < bate and u % 4 == 0: j.faisca(tx + randf_range(-60, 50), ty - 30 - (u - 36) * 4.0, Color("ff7a50"), 5, 200)
		"rainha":
			if u == 32: Morte.solta(j, "px_mana", tx, ty - 30, 40, 1.6); j.som("ab_carrega")
			if u in [46, 54, 62]: j.som("corte"); Morte.solta(j, "px_corte", tx + [-20, 20, 0][[46, 54, 62].find(u)], cy + [-30, 20, -10][[46, 54, 62].find(u)], 22, 1.8, [.01, -.01, .01][[46, 54, 62].find(u)])
		"tiktreta":
			if u == 34: j.som("sup_furacao", 1.2)
			if u > 32 and u < bate and u % 9 == 0: Morte.solta(j, "px_tufao", tx, ty - 60, 28, 1.7); j.treme = maxi(j.treme, 4)
		"moneycoach":
			if u > 20 and u < bate and u % 4 == 0: Morte.solta(j, "px_moedas", tx + randf_range(-90, 90), cy - 120, 34, .8, 0.0, 120.0)
	if rest == 3: j.congela_t = maxi(j.congela_t, 4)
static func _estoura(c, j, d: Dictionary, tx: float, ty: float) -> void:
	c.tron.foi = true; var cor := Color(String(d.cor)); j.treme = 18; j.som("mt_esmaga"); j.som("quebra", .8); j.faisca(tx, ty - 90, cor, 30, 420)
	match c.id:
		"ragegamer": Morte.solta(j, "px_nuke", tx, ty - 90, 52, 1.9); j.som("ch_erup"); for k in 5: Morte.solta(j, "px_pilar", tx - 130 + k * 65, ty - 40, 44, 1.2, 0, 0, k * 2)
		"climatico": Morte.solta(j, "px_flocos", tx, ty - 90, 44, 2.0); j.som("mt_gelo"); j.som("trovao_longe")
		"botnet": Morte.solta(j, "px_choque", tx, ty - 90, 44, 1.7); Morte.solta(j, "px_bum", tx, ty - 80, 44, 1.5); j.som("ch_bomba")
		"guruzinha": Morte.solta(j, "px_amor", tx, ty - 90, 34, 2.4); j.som("mt_caco")
		"teorico": Morte.solta(j, "px_penas", tx, ty - 100, 60, 1.8); j.som("mt_estala")
		"rainha": Morte.solta(j, "px_crit", tx, ty - 90, 36, 2.0); j.som("mt_corte")
		"tiktreta": Morte.solta(j, "px_implode", tx, ty - 90, 44, 2.0); j.som("ch_incha")
		"moneycoach": Morte.solta(j, "px_moedas", tx, ty - 90, 60, 2.0); Morte.solta(j, "px_baque", tx, ty + 4, 60, 1.5); j.som("ch_moedas")
		_: Morte.solta(j, "px_baque", tx, ty + 4, 66, 1.6); Morte.solta(j, "px_terra", tx, ty - 40, 50, 1.6)
	if j.mudo: return
	# racha a própria imagem do trono em pedaços tortos, cada um com peso e giro
	for nome in ["trono_" + c.id, "trono_" + c.id + "_f"]:
		var m: Dictionary = Dados.meta[nome]; var q: Array = m.q[0]; var nx := 5 if not nome.ends_with("_f") else 3; var ny := 7 if nx == 5 else 3; var P := []
		for y in ny + 1: for x in nx + 1: P.append(Vector2(float(q[2]) * x / nx + (0.0 if x in [0, nx] else randf_range(-.28, .28) * q[2] / nx), float(q[3]) * y / ny + (0.0 if y in [0, ny] else randf_range(-.28, .28) * q[3] / ny)))
		for y in ny: for x in nx:
			var a: int = y * (nx + 1) + x; var qd := [P[a], P[a + 1], P[a + nx + 2], P[a + nx + 1]]
			for tri in ([[0, 1, 2], [0, 2, 3]] if (x + y) % 2 else [[0, 1, 3], [1, 2, 3]]):
				var pt := PackedVector2Array([qd[tri[0]], qd[tri[1]], qd[tri[2]]]); var ce: Vector2 = (pt[0] + pt[1] + pt[2]) / 3.0; var k: float = m.k; var w := Vector2(tx, ty) + (ce - Vector2(q[4], q[5])) * k; var r := w - Vector2(tx, ty - 80); var v := Vector2.ZERO
				match d.modo:
					"esmaga": v = Vector2(signf(r.x) * randf_range(120, 420) + r.x * 2, -randf_range(60, 330))
					"explode": v = r.normalized() * randf_range(260, 620) + Vector2(0, -260)
					"gelo": v = Vector2(r.x * randf_range(.6, 2.4), -randf_range(0, 190))
					"aperta": v = Vector2(randf_range(-170, 170), -randf_range(160, 420))
					"sopro": v = Vector2(randf_range(160, 480), -randf_range(80, 330))
					"corta": v = Vector2((1 if r.x + r.y * .6 > 0 else -1) * randf_range(90, 300), -randf_range(40, 240))
					"suga": v = Vector2(-r.y, r.x) * 3.4 + Vector2(0, -randf_range(200, 420))
				j.fx.append({"k": "pedaco", "x": w.x, "y": w.y, "vx": v.x, "vy": v.y, "t": 0, "d": randi_range(64, 100), "r": 1, "c": Color(.72, .94, 1.12) if d.modo == "gelo" else Color.WHITE, "a": 0.0, "g": randf_range(-.16, .16), "p": PackedVector2Array([(pt[0] - ce) * k, (pt[1] - ce) * k, (pt[2] - ce) * k]), "u": pt, "q": q, "f": m.folha})
static func anda_pedaco(p: Dictionary, f: Fase) -> void:
	p.vy += 24; p.a += p.g
	if p.vy > 0 and p.t < p.d - 10 and f.duro_em(p.x, p.y + 5): p.vy *= -.36; p.vx *= .6; p.g *= .5
static func des_pedaco(j, p: Dictionary) -> void:
	var fim := float(p.d - p.t); if fim < 20 and int(p.t) % 4 < 2: return
	var tx: Texture2D = Dados.fo(p.f); var s := tx.get_size(); var uv := PackedVector2Array(); for u in p.u: uv.append((u + Vector2(p.q[0], p.q[1])) / s)
	j.draw_set_transform(Vector2(p.x, p.y), p.a); j.draw_colored_polygon(p.p, p.c, uv, tx); j.draw_set_transform(Vector2.ZERO)
## quadro do corpo durante a quebra: agacha no assento, levanta, salta, cai e usa o próprio golpe, com o impacto no instante em que o trono estoura
const ACERTA := {"trollzito": 7, "climatico": 5, "teorico": 6, "guruzinha": 5, "haterzinho": 6, "botnet": 7, "rainha": 5, "tiktreta": 6, "ragegamer": 5, "moneycoach": 4}
static func pose(c) -> Array:
	var d: Dictionary = Q[c.id]; var u: int = c.et; var voa: int = d.voa; var bate: int = d.bate if d.modo != "esmaga" or c.id == "haterzinho" else 8 + voa; var p: String = "tt1" if c.id == "tiktreta" else c.id; var im: int = ACERTA[c.id]
	if u <= 2: return [c.id + "_senta", (c.t / 8) % 8]
	if c.id == "ragegamer": # não pula: levanta em cima do trono, carrega e explode tudo
		if u < 16: return [p + "_levanta", mini(5, (u - 2) * 6 / 14)]
		if u < bate: return [p + "_especial", clampi((u - 16) * 6 / (bate - 16), 0, 5)]
		return [p + "_esp_l", (u - bate) / 5 % 6] if u < bate + 26 else [p + "_parado", (c.t / 8) % 10]
	if u <= 8: return [p + "_levanta", mini(3, (u - 2) * 4 / 6)]
	if u < 8 + voa:
		var k := (u - 8) / float(voa)
		if c.id == "moneycoach": return [p + "_levanta", 5] if k < .5 else [p + "_salta", 2 if k < .75 else 3] # some no alto e volta montado no porco
		if d.modo == "esmaga" and c.id != "haterzinho": return [p + "_salta", 1 if k < .2 else 2] if k < .45 else [p + "_ataca", clampi(3 + int((k - .45) / .55 * (im - 3)), 3, im - 1)]
		return [p + "_salta", 1 if k < .3 else (2 if k < .65 else 3)]
	if c.id == "moneycoach": return [p + "_salta", 4] if u < bate + 9 else ([p + "_especial", mini(5, (u - bate - 9) / 3)] if u < bate + 27 else [p + "_esp_l", (u / 6) % 6])
	if u < bate and u < 14 + voa: return [p + "_salta", 4]
	var n: int = Dados.meta[p + "_ataca"].q.size()
	if u < bate: return [p + "_ataca", clampi((u - 14 - voa) * im / maxi(1, bate - 14 - voa), 0, im - 1)]
	if u < bate + 26: return [p + "_ataca", clampi(im + (u - bate) * (n - 1 - im) / 26, im, n - 1)]
	return [p + "_parado", (c.t / 8) % 10]
## desenho: fundo do trono atrás do chefe, braço da frente por cima enquanto ele está sentado
static func des(j, c, frente: bool) -> void:
	if not inteiro(c): return
	var u: int = c.et if c.golpe == "quebra" else 0; var d: Dictionary = Q[c.id]; var tr := Vector2.ZERO; var bate: int = d.bate
	if u > 30 and u < bate: tr = Vector2(sin(u * 2.7), cos(u * 3.3)) * (u - 30) * .09
	var cor := Color.WHITE
	if c.golpe == "quebra" and u > 30: cor = Color.WHITE.lerp({"climatico": Color(.6, .95, 1.5), "ragegamer": Color(2.2, 1.1, .6), "botnet": Color(1.8, .9, .8), "rainha": Color(1.6, .7, .9), "tiktreta": Color(.8, 1.3, 1.6), "guruzinha": Color(1.6, 1.0, 1.4)}.get(c.id, Color(1.1, 1.1, 1.1)), clampf((u - 30) / 34.0, 0, 1) * (.6 + .4 * sin(u * .9)))
	var so_atras: bool = c.golpe == "quebra" and u > 8
	if not frente: if Dados.meta.has("sombra_x"): pass
	if not frente or so_atras and frente == false: Dados.sp(j, "trono_" + c.id, 0, c.tron.x + tr.x, c.tron.y + 3 + tr.y, 1, 1.0, cor)
	if frente != so_atras: Dados.sp(j, "trono_" + c.id + "_f", 0, c.tron.x + tr.x, c.tron.y + 3 + tr.y, 1, 1.0, cor)
	if not frente or c.golpe != "quebra": return
	match c.id: # o poder em cima do trono
		"teorico":
			for z in 4: # tentáculos saem das costas e apertam
				var k := clampf((u - 30 - z * 3) / 18.0, 0, 1); if k <= 0: continue
				var o := Vector2(c.x - 20, c.y - 120 + z * 10); var al := Vector2(c.tron.x + [-50, 50, -40, 46][z], c.tron.y - [150, 120, 60, 40][z]); var pts := PackedVector2Array()
				for i in 19: var q := i / 18.0 * k; pts.append(o.lerp(al, q) + Vector2(0, -sin(q * PI) * (70 - z * 30)) + Vector2(sin(q * 9 + u * .3 + z) * 7, cos(q * 7 + u * .25) * 6))
				for i in 18: var w := 15.0 * (1 - i / 24.0); j.draw_line(pts[i], pts[i + 1], Color("1c0a30"), w + 5); j.draw_circle(pts[i], (w + 5) * .5, Color("1c0a30"))
				for i in 18: var w := 15.0 * (1 - i / 24.0); j.draw_line(pts[i], pts[i + 1], Color("7030a8"), w); j.draw_circle(pts[i], w * .5, Color("7030a8")); if i % 3 == 1: j.draw_circle(pts[i] + Vector2(0, w * .2), w * .2, Color("d494f8"))
		"botnet":
			if u > 36: for z in 2: var o := Vector2(c.x + 46, c.y - 92 + z * 12); var al := Vector2(c.tron.x + sin(u * .22 + z * 2) * 54, c.tron.y - 20 - (u - 36) * 4.4); j.draw_line(o, al, Color(1, .15, .1, .45), 13); j.draw_line(o, al, Color(1, .5, .35), 6); j.draw_line(o, al, Color.WHITE, 2.4); j.brilha.append([al, Color(1, .4, .25), 90.0, .7])
		"haterzinho":
			if u > 36: var k := clampf((u - 36) / float(bate - 36), 0, 1); Dados.sp(j, "polegar", 0, c.tron.x, c.tron.y - 150 - 420.0 * (1.0 - k * k), 1, 1.5)
