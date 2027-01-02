class_name Toca
## Toupeira: o monte anda por baixo do chão e deixa a terra levantada por onde passou; para sair e para entrar ela cava de verdade.
## Arte: tools/toca.py -> arte/toca.png (toca_t trilha, toca_m monte, toca_b fundo do buraco, toca_f beirada da frente, toca_c torrões), com as cores do chão de cada mundo.
const SOBE := 30; const DESCE := 38; const DURA := 210
static func nome(p: String, w: int) -> String: return "toca_%s%d" % [p, w if Dados.meta.has("toca_t%d" % w) else 9]
static func ss(x: float) -> float: x = clampf(x, 0, 1); return x * x * (3 - 2 * x)
## um passo por baixo da terra: marca a trilha e joga torrão para trás
static func cava(j: Jogo, e: Inimigo) -> void:
	if e.chao and (e.trilha.is_empty() or absf(e.trilha[-1][0] - e.x) > 15 or absf(e.trilha[-1][1] - e.y) > 6): e.trilha.append([e.x, e.y, 0, e.trilha.size() * 5 + int(absf(e.x)) % 3])
static func envelhece(e: Inimigo) -> void:
	for p in e.trilha: p[2] += 1
	while not e.trilha.is_empty() and e.trilha[0][2] > DURA: e.trilha.pop_front()
static func torroes(j: Jogo, x: float, y: float, n: int, lado := 0, forca := 1.0) -> void:
	if j.mudo: return
	for i in n:
		var s := lado if lado != 0 else (1 if i % 2 else -1)
		j.fx.append({"k": "torrao", "x": x + s * j.rng.randf_range(2, 20), "y": y - 6, "vx": s * j.rng.randf_range(30, 150) * forca, "vy": j.rng.randf_range(-330, -170) * forca, "t": 0, "d": j.rng.randi_range(26, 40), "r": j.rng.randi() % 4, "s": 0, "c": Color.WHITE})
static func _corta(ci: CanvasItem, n: String, i: int, p: Vector2, dir: float, k: float, u: float, c: Color) -> void:
	var m: Dictionary = Dados.meta[n]; var q: Array = m.q[i % m.q.size()]; var v: float = q[3] * clampf(u, 0, 1); if v < 1: return
	ci.draw_set_transform(p, 0, Vector2(float(m.k) * k * dir, float(m.k) * k)); ci.draw_texture_rect_region(Dados.fo(m.folha), Rect2(-q[4], -v, q[2], v), Rect2(q[0], q[1], q[2], v), c); ci.draw_set_transform(Vector2.ZERO)
## devolve true quando já desenhou tudo (debaixo da terra, saindo ou entrando)
static func des(j: Jogo, e: Inimigo, k: float, olha: float, c: Color) -> bool:
	var w := int(j.palco.w); var y := e.y + 3
	for p in e.trilha:
		var f := minf(1, p[2] / 6.0) * ss((DURA - p[2]) / 70.0); if f > .06: Dados.sp(j, nome("t", w), p[3], p[0], p[1] + 3, 1 if int(p[3]) % 2 else -1, 1.0, Color.WHITE, 0, f)
	if e.est == 2: return false
	if e.g: k *= 1.25
	var g := "toupeira"; var ata: bool = Dados.meta.has(g + "_ataca"); var cor := Color(c, 1.0)
	match int(e.est):
		0:
			var corre := clampf(absf(e.vx) / 50.0, 0, 1); var tique := maxf(0, sin(e.t * .11)) * maxf(0, sin(e.t * .9)) * .10 # parada, a terra só estremece de vez em quando
			var h := (.52 + tique + corre * (.34 + .07 * sin(e.t * .5))) * ss(e.et / 14.0 + .35)
			Dados.sp(j, nome("m", w), int(e.t / 5.0) if corre > .2 else 0, e.x + sin(e.t * 1.1) * 1.3 * corre, y, olha, k, cor, 0, h)
		1:
			var a: float = e.et; var tr := sin(a * 2.3) * 2.2
			if a < 10: Dados.sp(j, nome("m", w), int(a / 2), e.x + tr, y, olha, k * (1 + a * .012), cor, 0, .86 + a * .05); return true
			var u := ss((a - 10) / float(SOBE - 11)); Dados.sp(j, nome("b", w), 0, e.x, y - 3, 1, k, cor)
			_corta(j, g + ("_ataca" if ata else "_anda"), 2 if ata else 0, Vector2(e.x + tr * .5, y + 2), olha, k, u, cor); Dados.sp(j, nome("f", w), 0, e.x + tr * .3, y + 3, 1, k, cor, 0, 1.15 - .15 * u)
		3:
			var a: float = e.et; var u := 1.0 - ss((a - 8) / 22.0); var fr: int = ([4, 5, 6] as Array)[int(a / 3) % 3] if ata else int(a / 3)
			var ab := ss(a / 8.0); var fe := 1.0 - ss((a - 30) / 7.0) # o buraco abre, engole e fecha
			if fe > 0: Dados.sp(j, nome("b", w), 0, e.x, y - 3, 1, k * (.5 + .5 * ab), cor, 0, ab * fe)
			if u > 0: _corta(j, g + ("_ataca" if ata else "_anda"), fr, Vector2(e.x + sin(a * 1.9) * 1.8, y + 1 + 2 * ab), olha, k, u, cor)
			if fe > 0: Dados.sp(j, nome("f", w), 0, e.x, y + 3, 1, k * (.5 + .5 * ab), cor, 0, ab * (1.0 + .18 * sin(a * .9)) * fe)
			if a > 28: Dados.sp(j, nome("m", w), int(a / 4), e.x, y, olha, k, cor, 0, .52 * ss((a - 28) / 9.0))
	return true
