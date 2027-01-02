class_name Palco extends RefCounted
## Cenário vivo da fase: paisagem com quedas d'água correndo, terreno em blocos com capim que balança, enfeites arranjados e folhas no vento.
## Arte: tools/mundos6.py -> arte/mundo_N.png (3x) e arte/mundos.json (posições em pixels de arte; 1 pixel = 1,5 unidade).
const K := 1.5
## peças de cada mundo: 0 árvore grande, 1 par alto, 2 pedras, 3 cerca, 4 arco, 5 moita, 6 poste, 7 objeto
const MOLE := {1: [0, 1, 5], 2: [0], 3: [0, 1], 4: [0, 1], 5: [0, 1], 6: [0, 1, 5], 7: [], 8: [], 9: [0, 1, 5], 10: [0]}
const LUZ := {10: {0: Color(.3, 1, .8), 1: Color(.6, .5, 1), 2: Color(.9, .4, 1), 3: Color(.3, .9, 1), 4: Color(1, .35, 1), 6: Color(1, .8, .4), 7: Color(1, .4, .9)}, 1: {6: Color(1, .75, .35)}, 2: {6: Color(1, .75, .35)}, 3: {5: Color(.4, .85, 1), 6: Color(1, .75, .35)}, 4: {0: Color(1, .7, .2), 5: Color(.75, .4, 1), 6: Color(1, .75, .35), 7: Color(1, .55, .15)}, 5: {2: Color(1, .4, .1), 5: Color(1, .3, .15), 6: Color(1, .55, .15), 7: Color(1, .5, .15)}, 6: {6: Color(1, .85, .5)}, 7: {0: Color(1, .45, .8), 1: Color(.35, .9, 1), 2: Color(.4, .9, .9), 5: Color(.3, .7, 1), 6: Color(.6, .7, 1), 7: Color(.8, .5, 1)}, 8: {0: Color(1, .55, .2), 5: Color(.45, .75, 1), 6: Color(1, .75, .4)}, 9: {6: Color(1, .75, .4)}}
const FOLHA := {10: ["ff50d0", "50f0ff", "b080ff"], 1: ["7ad03a", "b8e860", "f0d060"], 2: ["f0d090", "e8b860"], 3: ["ffffff", "d8f0ff"], 4: ["9a50d0", "6ad0b0"], 5: ["ff9030", "ffd050"], 6: ["ffb0d0", "ffe0ec"], 7: ["f0a0ff", "90f0ff"], 8: ["ffb050", "c8d0d8"], 9: ["ff2a3a", "c01020", "ff8088"]}
static var json := {}
var j: Jogo; var w := 1; var pk := "1"; var m := {}; var tx: Texture2D; var bg := ""; var dec := []; var pronto := false; var n := 8; var quedas := []; var cast := false # dentro de castelo, forte ou casa: piso, parede e moveis proprios (arte/mundo_cN.png)

static func novo(jg: Jogo) -> Palco:
	var p := Palco.new(); p.j = jg
	if json.is_empty(): json = JSON.parse_string(FileAccess.get_file_as_string("res://arte/mundos.json"))
	var s: String = jg.f.id.split("-")[0]; p.w = clampi(int(s), 1, 10) if s.is_valid_int() else maxi(1, ["", "colinas", "deserto", "gelo", "sombra", "lava", "ceu", "cristal", "metal", "final", "cyber"].find(jg.tema))
	var pk: String = jg.f.info.get("piso", str(p.w)); p.cast = pk != str(p.w); p.pk = pk; p.m = json[pk]; p.n = int(p.m.meio[2]) / 32; p.bg = "%d_%s" % [p.w, "b" if jg.f.info.get("tipo", "") in ["caverna", "forte", "casa", "castelo"] or jg.f.info.has("escuro") else "a"]
	if jg.f.info.has("interior"): p.bg = jg.f.info.interior # por dentro do lugar que o nome da fase conta
	if p.w == 10 and not jg.f.info.has("interior"): p.bg = "10_" + jg.f.info.get("vista", "a")
	if DisplayServer.get_name() != "headless": p.tx = Dados.textura("mundo_" + pk)
	return p
func reg(k: String, sx := 0.0, sw := -1.0, sy := 0.0, sh := -1.0) -> Rect2: var a: Array = m[k]; return Rect2((a[0] + sx) * 3, (a[1] + sy) * 3, (sw if sw >= 0 else a[2] - sx) * 3, (sh if sh >= 0 else a[3] - sy) * 3)
func poe(k: String, p: Vector2, r: Rect2, c := Color.WHITE) -> void: j.draw_texture_rect_region(tx, Rect2(p, r.size * .5), r, c)
var _cc := Color(0, 0, 0, 0)
## cor clara da superfície do chão, tirada do próprio bloco
func cor_chao() -> Color:
	if _cc.a > 0 or tx == null: return _cc if _cc.a > 0 else Color.WHITE
	var im := tx.get_image(); if im.is_compressed(): im.decompress()
	var r := Rect2i(reg("meio", 0, 64, 7, 5)); var l := []; for y in range(r.position.y + 1, r.end.y, 3): for x in range(r.position.x + 1, r.end.x, 3): l.append(im.get_pixel(x, y))
	l.sort_custom(func(a, b): return a.get_luminance() < b.get_luminance()); _cc = l[int(l.size() * (.5 if w in [1, 4, 6] else .82))]; _cc.a = 1.0; return _cc
# ---- paisagem
func fundo(o: Vector2) -> void:
	var tf := Dados.fundo(bg); if tf == null: return
	var tl: Vector2 = j.tela; var ah := maxf(tl.y + 28, 576.0); var e := ah / 288.0; var aw := 1024.0 * e; var fy := o.y + (tl.y - ah) * .5 + clampf((j.f.alt * 48 - tl.y - 48 - o.y) * .05, -12, 12); var dx := fposmod(o.x * .14, aw)
	j.draw_texture_rect_region(tf, Rect2(o.x, fy, tl.x, ah), Rect2(dx / aw * tf.get_width(), 0, tl.x / aw * tf.get_width(), tf.get_height()))
	for k in range(-1, 3): corre(j, bg, Vector2(o.x - fposmod(dx, aw * .5) + (k + (0 if dx < aw * .5 else 0)) * aw * .5, fy), e, posmod(k + (1 if dx >= aw * .5 else 0), 2) == 1, 512.0, j.q / 60.0, o.x, o.x + tl.x)
	if AGUA.has(bg): _brilho(o, dx, fy, e, aw)
	if LUME.has(bg): _lume(tf, o, dx, fy, e, aw)
## quedas d'água da pintura: 8 quadros com o brilho descendo
static var qj := {}
static func corre(ci: CanvasItem, k: String, p: Vector2, e: float, esp: bool, larg: float, t: float, x0: float, x1: float) -> void:
	if qj.is_empty(): qj = JSON.parse_string(FileAccess.get_file_as_string("res://arte/quedas.json"))
	if not qj.has(k): return
	var tq := Dados.textura("quedas"); var i := int(t * 11) % 8
	for a in qj[k]:
		var x: float = p.x + (a[0] if not esp else larg - a[0] - a[2]) * e; var w: float = a[2] * e
		if x > x1 or x + w < x0: continue
		var r := Rect2((a[4] + i * (a[2] + 1)) * 2, a[5] * 2, a[2] * 2, a[3] * 2)
		if esp: r.size.x = -r.size.x
		ci.draw_texture_rect_region(tq, Rect2(x, p.y + a[1] * e, w, a[3] * e), r)
		for n in 4: var u := fposmod(t * (.7 + n * .13) + n * .31 + a[0], 1.0); ci.draw_circle(Vector2(x + w * (.1 + .27 * n) + sin(t * 2 + n) * 2, p.y + (a[1] + a[3]) * e - u * 9), (2.5 + u * 4) * clampf(w / 40, .5, 1.6), Color(1, 1, 1, .20 * (1 - u)) if not k in ["5_a", "5_b", "8_a", "t5", "t8"] else Color(1, .7, .3, .22 * (1 - u)))
## superfície de lagos: riscos de luz que piscam [x, y, largura, altura] na pintura
const AGUA := {"1_a": [246, 238, 130, 16], "3_a": [190, 205, 130, 40], "4_a": [150, 218, 210, 26], "7_a": [100, 198, 320, 32], "9_a": [250, 240, 150, 26], "1_b": [240, 228, 90, 40], "3_b": [240, 236, 110, 30], "2_a": [288, 214, 60, 10]}
## fogo do fundo: cada coluna da própria pintura sobe e desce no seu tempo, presa pela base [x, y, largura, altura] na pintura de 540x270
const LUME := {"f_5": [[40, 180, 462, 50]], "c_5": [[55, 184, 68, 28], [176, 180, 88, 32], [318, 182, 70, 30], [438, 182, 70, 30], [198, 52, 46, 38]], "f_1": [[31, 108, 16, 22], [115, 132, 11, 16], [185, 141, 9, 14], [339, 140, 8, 14], [413, 122, 11, 20], [488, 97, 14, 22]], "f_3": [[65, 125, 17, 30], [216, 140, 13, 20], [340, 130, 16, 26], [503, 124, 19, 29]], "c_7": [[37, 57, 11, 26], [91, 94, 9, 18], [130, 118, 7, 12], [345, 118, 7, 12], [390, 94, 8, 17], [470, 60, 12, 20]], "i_5": [[309, 184, 35, 28], [435, 88, 14, 24], [194, 150, 12, 24]], "i_3": [[117, 222, 64, 24]]}
func _lume(tf: Texture2D, o: Vector2, dx: float, fy: float, e: float, aw: float) -> void:
	var k := aw / 1080.0; var ky := e * 288.0 / 270.0; var kt := tf.get_width() / 1080.0; var t := j.q / 60.0 # a pintura é um pouco mais estreita na tela do que no arquivo
	for lado_ in 2:
		for a in LUME[bg]:
			var n_ := maxi(2, int(a[2]) / 4)
			for i in n_:
				var ax: float = a[0] + i * 4.0; if lado_ == 1: ax = 1080 - ax - 4.0
				var x := fposmod(ax * k - dx + 60.0, aw) - 60.0; if x > j.tela.x: continue
				var u := absf(sin(t * (6.2 + (i * 7) % 5 * .7) + i * 2.1 + a[0])); var alt_: float = a[3] * ky * (1.0 + .20 * u)
				j.draw_texture_rect_region(tf, Rect2(o.x + x, fy + (a[1] + a[3]) * ky - alt_, 4.0 * k + .6, alt_), Rect2(ax * kt, a[1] * kt, 4.0 * kt, a[3] * kt), Color(1 + .22 * u, 1 + .16 * u, 1 + .06 * u))
func _brilho(o: Vector2, dx: float, fy: float, e: float, aw: float) -> void:
	var a: Array = AGUA[bg]; var t := j.q / 60.0
	for i in 26:
		var u := absf(sin(t * (.8 + i % 5 * .22) + i * 2.4)); if u < .35: continue
		var ax: float = a[0] + fposmod(i * 61.7, a[2]); if i % 2: ax = 1024 - ax
		var x := fposmod(ax * e - dx, aw); if x > j.tela.x: continue
		var w := (3 + i % 4 * 2) * u * e; j.draw_rect(Rect2(o.x + x - w * .5, fy + roundf(a[1] + fposmod(i * 17.3, a[3])) * e, w, e), Color(1, 1, 1, .55 * u))
# ---- terreno
func chao(x: int, y: int, p: Vector2, c: Color) -> void: poe("meio", p, reg("meio", posmod(x, n) * 32, 32, 6, 32), c)
func corpo(x: int, y: int, p: Vector2, c: Color) -> void: poe("corpo", p, reg("corpo", posmod(x, int(m.corpo[2]) / 32) * 32, 32, posmod(y, int(m.corpo[3]) / 32) * 32, 32), c)
func lado(esq: bool, topo: bool, y: int, p: Vector2, c: Color) -> void:
	if topo: poe("", p + Vector2(-12, -9), reg("esq", 0, 24), c) if esq else poe("", p + Vector2(24, -9), reg("dir", 16, 24), c)
	else: poe("", p + Vector2(0 if esq else 33, 0), reg("le" if esq else "ld", 0, 10, posmod(y, 2) * 32, 32), c)
## pontas do capim, por cima dos personagens, inclinadas pelo vento
func capim(x: int, p: Vector2) -> void:
	if cast: return # dentro do castelo não há capim nem vento
	var v := sin(j.q * .035 + x * .55) * .30 + sin(j.q * .09 + x * 1.7) * .10; j.draw_set_transform_matrix(Transform2D(Vector2(1, 0), Vector2(-v, 1), p)); j.draw_texture_rect_region(tx, Rect2(0, -9, 48, 13.5), reg("meio", posmod(x, n) * 32, 32, 0, 9)); j.draw_set_transform(Vector2.ZERO)
## marca de plataforma por onde se sobe: por baixo ela é vazada, com escoras curtas, um filete claro em cima e uma seta que acende com o Riky embaixo
func _fina(x: int, y: int, p: Vector2) -> void:
	var a := x; while j.f.em(a - 1, y) == Fase.PLAT: a -= 1
	var z := x; while j.f.em(z + 1, y) == Fase.PLAT: z += 1
	if x != (a + z) / 2: return
	var r = j.r; var cx := (a + z + 1) * 24.0; var dy: float = r.y - p.y; var alc := clampf(1.0 - absf(r.x - cx) / ((z - a + 1) * 24.0 + 60.0), 0, 1) if dy > 30 and dy < 260 else 0.0
	if alc <= 0 or r.molhado: return
	var bob := sin(j.q * .12) * 2.0; var c := Color(1, .97, .78, .75 * minf(1, alc * 2.0))
	for k in 2:
		var o := Vector2(cx, p.y + 42 + bob + k * 8); j.draw_colored_polygon(PackedVector2Array([o + Vector2(-9, 6), o + Vector2(0, -3), o + Vector2(9, 6), o + Vector2(6, 9), o + Vector2(0, 3), o + Vector2(-6, 9)]), Color(.1, .08, .14, c.a * .6) if k == 9 else c)
func plat(x: int, y: int, p: Vector2) -> void:
	_fina(x, y, p)
	var a := j.f.em(x - 1, y) != Fase.PLAT; var b := j.f.em(x + 1, y) != Fase.PLAT; var h := 34.0
	if a and b: poe("", p + Vector2(-9, -9), reg("pe", 0, 22, 0, h)); poe("", p + Vector2(24, -9), reg("pd", 34, 22, 0, h))
	elif a: poe("", p + Vector2(-9, -9), reg("pe", 0, 38, 0, h))
	elif b: poe("", p + Vector2(0, -9), reg("pd", 18, 38, 0, h))
	else: poe("", p + Vector2(0, -9), reg("pm", posmod(x, 3) * 32, 32, 0, h))
func rampa(p: Vector2, a: float, b: float, x: int, y: int) -> void:
	var t := tx.get_size(); var r := reg("corpo", posmod(x, int(m.corpo[2]) / 32) * 32, 32, posmod(y, int(m.corpo[3]) / 32) * 32, 32); var u := func(q: Vector2): return (r.position + q * 2) / t
	var ps := [Vector2(0, a), Vector2(48, b), Vector2(48 if a > 0 else 0, 48)]; j.draw_polygon(PackedVector2Array(ps.map(func(q): return p + q)), PackedColorArray([Color.WHITE]), PackedVector2Array(ps.map(u)), tx)
	var g := reg("meio", posmod(x, n) * 32, 32, 0, 22); var u0 := g.position / t; var u1 := g.end / t; j.draw_polygon(PackedVector2Array([p + Vector2(0, a - 9), p + Vector2(48, b - 9), p + Vector2(48, b + 24), p + Vector2(0, a + 24)]), PackedColorArray([Color.WHITE]), PackedVector2Array([u0, Vector2(u1.x, u0.y), u1, Vector2(u0.x, u1.y)]), tx)
# ---- enfeites: escolhidos uma vez, em conjuntos, só onde a peça inteira tem chão e espaço
func _arranja() -> void:
	pronto = true; var g := RandomNumberGenerator.new(); g.seed = hash(j.f.id + "palco"); var f := j.f; 
	var limpa: bool = j.arena.x > 0 and str(f.info.get("interior", "")).begins_with("f_") # salão de subchefe: a luta fica limpa, sem móvel atrás de ninguém
	var evita := []; for l in [f.peds, f.molas, f.bandeiras, f.jatos]: for z in l: evita.append(Vector2(z.x, z.y))
	for en in f.engenhos: # as mecânicas ficam limpas, sem enfeite atrás
		if en.k in ["dente", "ampulheta", "concha", "roda", "espelho", "bolona"]: evita.append(Vector2(en.x, en.y)); if en.k == "espelho": evita.append(Vector2(en.x2, en.y2))
	for z in [f.saida, f.segredo, f.chave]: if z.x < 1e8: evita.append(z)
	var ordem := [0, 5, 3, 2, 1, 7, 5, 6, 0, 2, 4, 3, 5, 1, 6, 7]; var k := g.randi_range(0, 15)
	for y in range(2, f.alt):
		var x := 1
		while x < f.larg - 2:
			if f.em(x, y) != Fase.SOLIDO or f.em(x, y - 1) != 0: x += 1; continue
			var fim := x; while fim < f.larg and f.em(fim, y) == Fase.SOLIDO and f.em(fim, y - 1) == 0: fim += 1
			var c := x * 48.0 + g.randf_range(6, 60)
			while c < fim * 48 - 40:
				var pos := false
				for tenta in 4:
					var i: int = ordem[(k + tenta) % 16]; var a: Array = m["p%d" % i]; var lw: float = a[2] * K; var lh: float = a[3] * K
					if c + lw > fim * 48 - 4: continue
					var ok := true
					for xx in range(int(c / 48), int((c + lw) / 48) + 1): for yy in range(1, ceili((lh - 16) / 48.0) + 1): if f.em(xx, y - yy) != 0 and f.em(xx, y - yy) != Fase.PLAT: ok = false
					for z in evita: if absf(z.y - y * 48) < 150 and z.x > c - 46 and z.x < c + lw + 46: ok = false
					if limpa and c + lw > j.arena.x - 20 and c < j.arena.y + 20: ok = false
					if not ok: continue
					dec.append([i, c + lw * .5, y * 48.0 + 4, -1 if g.randf() < .5 and i != 6 else 1, g.randf() * 9.0]); k += tenta + 1; pos = true
					# árvore ganha uma moita ao pé, para não ficar solta
					if not cast and i in [0, 1] and g.randf() < .6: var b: Array = m.p5; if c + lw * .8 + b[2] * K < fim * 48 - 4 and evita.all(func(z): return absf(z.y - y * 48) > 150 or absf(z.x - c - lw * .8 - b[2] * .75) > b[2] * .75 + 40): dec.append([5, c + lw * .8 + b[2] * .75, y * 48.0 + 6, 1, g.randf() * 9.0]); lw += b[2] * 1.1
					c += lw + g.randf_range(40, 210); break
				if not pos: c += 48; k += 1
			x = fim
	dec.sort_custom(func(a, b): return (a[0] == 5) == false and b[0] == 5)
func enfeites(o: Vector2) -> void:
	if not pronto: _arranja()
	var tl: Vector2 = j.tela; var t := j.q / 60.0
	for d in dec:
		if d[1] < o.x - 200 or d[1] > o.x + tl.x + 200 or d[2] < o.y - 20 or d[2] > o.y + tl.y + 260: continue
		var r := reg("p%d" % d[0]); var s := r.size * .5; var v := 0.0
		if not cast and d[0] in MOLE[w]: v = (sin(t * 1.1 + d[4]) * .022 + sin(t * 2.7 + d[4] * 2) * .009) * (1.0 if d[0] != 5 else 1.7)
		j.draw_set_transform_matrix(Transform2D(Vector2(d[3], 0), Vector2(v, 1), Vector2(d[1], d[2]))); j.draw_texture_rect_region(tx, Rect2(-s.x * .5, -s.y, s.x, s.y), r, Color(.90, .90, .95))
		if cast: _movel(d, s, t); continue
		if w == 1 and d[0] == 6: j.draw_set_transform(Vector2.ZERO); Dados.sp(j, "placa_ic", int(d[4] * 5.3), d[1] - s.x * .5 + 36, d[2] - s.y + 18.5) # desenho entalhado na plaquinha
		if LUZ[w].has(d[0]): j.brilha.append([Vector2(d[1], d[2] - s.y * (.72 if d[0] == 6 else .45)), LUZ[w][d[0]], 150.0, .5])
	j.draw_set_transform(Vector2.ZERO)
## a chama do móvel é uma peça solta: estica, encolhe e pende para os lados, sempre presa no pavio
func _movel(d: Array, s: Vector2, t: float) -> void:
	var k := str(d[0]); var cl := Color(m.luz[0], m.luz[1], m.luz[2])
	if m.fogo.has(k):
		var r := reg("f" + k); var a: Array = m.fogo[k]; var f_ := r.size * .5; var tt := floorf(t * 11.0 + d[4] * 3.0); var sy := 1.0 + .13 * sin(tt * 1.9); var sx := 1.0 - .07 * sin(tt * 1.9); var v := .10 * sin(tt * 1.27 + d[4])
		var px: float = (a[0] * 1.5 + f_.x * .5 - s.x * .5) * d[3]; j.draw_set_transform_matrix(Transform2D(Vector2(sx * d[3], 0), Vector2(v, sy), Vector2(d[1] + px, d[2] - s.y + a[1] * 1.5 + f_.y)))
		j.draw_texture_rect_region(tx, Rect2(-f_.x * .5, -f_.y, f_.x, f_.y), r); j.brilha.append([Vector2(d[1] + px, d[2] - s.y + a[1] * 1.5 + f_.y * .5), cl, 150.0 + 10.0 * sin(tt * 1.9), .5])
	elif d[0] == 6: j.brilha.append([Vector2(d[1], d[2] - s.y * .78), cl, 150.0, .5])
## barrado de pedra embaixo dos tetos
func barra(x: int, p: Vector2, c: Color) -> void: poe("base", p, reg("base", posmod(x, 4) * 32, 32), c)
## folhas, pétalas ou flocos que caem girando
func folhas(ci: CanvasItem, o: Vector2) -> void:
	if cast: # dentro: só poeira fina na luz, devagar
		var tl_: Vector2 = j.tela; var q_ := j.q / 60.0
		for i in 14: var b_ := Vector2(i * 173.7 + sin(q_ * .5 + i) * 40 - o.x * .9, i * 91.3 - q_ * (9 + i % 4 * 4) * (1.0 if w != 5 else 3.0) - o.y * .9); var al_ := .22 + .20 * sin(q_ * 1.3 + i * 1.9); ci.draw_rect(Rect2(o + Vector2(fposmod(b_.x, tl_.x + 40) - 20, fposmod(b_.y, tl_.y + 40) - 20), Vector2(3, 3)), Color(m.luz[0], m.luz[1], m.luz[2], al_))
		return
	if j.f.info.get("tipo", "") == "caverna" and w in [2, 8]: return
	var tl: Vector2 = j.tela; var t := j.q / 60.0; var cs: Array = FOLHA[w]; var A := tl + Vector2(80, 80); var sobe := w == 5
	for i in 16:
		var pr := .7 + (i % 4) * .18; var b := Vector2(i * 211.3 - t * (38 + i % 5 * 9) * pr - o.x * pr + sin(t * 1.3 + i) * 34, i * 97.7 + t * (46 + i % 3 * 14) * pr * (-1 if sobe else 1) - o.y * pr); var p := o + Vector2(fposmod(b.x, A.x) - 40, fposmod(b.y, A.y) - 40); var a := t * (1.4 + i % 3 * .6) + i
		var c := Color(cs[i % cs.size()]); var l := absf(cos(a)); Dados.sp(ci, "folha", int(a * 1.6 + l) % 6, p.x, p.y, 1 if i % 2 else -1, 1.0, c)
	ci.draw_set_transform(Vector2.ZERO)

# ---- o mesmo cenário para cenas, saves e galeria
static func nome(b: String) -> String: return b if not "_" in b or not b.split("_")[1].is_valid_int() else b[0] + ("_a" if b.ends_with("_1") else "_b")
## paisagem viva: ocupa o retângulo r, centrada na metade esquerda da pintura
static func paisagem(ci: CanvasItem, b: String, r: Rect2, t: float, c := Color.WHITE, dx := 0.0) -> void:
	b = nome(b); var tf := Dados.fundo(b); if tf == null: return
	var e := maxf(r.size.y / 288.0, r.size.x / 512.0); var u := tf.get_width() / 1024.0; var x0 := clampf(256.0 - r.size.x / e * .5 + dx, 0, 1024.0 - r.size.x / e); var y0 := (288.0 - r.size.y / e) * .5
	ci.draw_texture_rect_region(tf, r, Rect2(x0 * u, y0 * u, r.size.x / e * u, r.size.y / e * u), c)
	if c == Color.WHITE and r.size.x > 400: corre(ci, b, r.position - Vector2(x0, y0) * e, e, false, 512.0, t, r.position.x, r.end.x)
## chão do mundo; k: escala do bloco (1 = 48 unidades)
static func piso(ci: CanvasItem, mu: int, x0: float, x1: float, y: float, y1: float, k: float, t: float, c := Color.WHITE) -> void:
	if json.is_empty(): json = JSON.parse_string(FileAccess.get_file_as_string("res://arte/mundos.json"))
	var a := json[str(mu)] as Dictionary; var tt := Dados.textura("mundo_%d" % mu); var nn := int(a.meio[2]) / 32; var x := x0; var i := 0; var b := 48.0 * k
	while x < x1:
		var yy := y + b; var l := 0
		while yy < y1: ci.draw_texture_rect_region(tt, Rect2(x, yy, b, b), Rect2((a.corpo[0] + i % (int(a.corpo[2]) / 32) * 32) * 3, (a.corpo[1] + l % (int(a.corpo[3]) / 32) * 32) * 3, 96, 96), c.darkened(minf(.7, .06 + l * .14))); yy += b; l += 1
		ci.draw_texture_rect_region(tt, Rect2(x, y, b, b), Rect2((a.meio[0] + i % nn * 32) * 3, (a.meio[1] + 6) * 3, 96, 96), c)
		var v := sin(t * 2.1 + i * .55) * .30 + sin(t * 5.4 + i * 1.7) * .10; ci.draw_set_transform_matrix(Transform2D(Vector2(1, 0), Vector2(-v, 1), Vector2(x, y))); ci.draw_texture_rect_region(tt, Rect2(0, -9 * k, b, 13.5 * k), Rect2((a.meio[0] + i % nn * 32) * 3, a.meio[1] * 3, 96, 27), c); ci.draw_set_transform(Vector2.ZERO); x += b; i += 1
