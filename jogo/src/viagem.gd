class_name Viagem extends Control
## Viagem entre os mundos: o Ricky corre, pula no veículo, cruza o mundo que terminou e chega no próximo.
signal fim
const ROTA := {1: ["balao", "ar"], 2: ["barco", "agua"], 3: ["treno", "chao"], 4: ["trem", "trilho"], 5: ["aviao", "ar"], 6: ["dirigivel", "ar"], 7: ["carrinho", "trilho"], 8: ["foguete", "ar"]}
const T_PULA := 1.15; const T_PARTE := 2.0; const T_TROCA := 5.6; const T_TITULO := 7.6; const T_FIM := 11.2
var mundo := 1; var t := 0.0; var pts := []; var acabou := false; var tocou := {}; var rng := RandomNumberGenerator.new()
func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT); mouse_filter = MOUSE_FILTER_STOP; process_mode = PROCESS_MODE_ALWAYS; texture_filter = TEXTURE_FILTER_NEAREST; rng.seed = 7; Som.musica("mapa")
func _uma(k: String, quando: float, s: String, v := 1.0) -> void: if t >= quando and not tocou.has(k): tocou[k] = 1; Som.toca(s, v)
func _fecha() -> void: if not acabou: acabou = true; fim.emit()
func _process(d: float) -> void:
	t += d; _uma("pulo", T_PULA, "pula"); _uma("sobe", T_PULA + .55, "bica"); _uma("parte", T_PARTE, "asa", .8); _uma("chega", T_TITULO, "vida")
	for p in pts: p.t += d; p.x += p.vx * d; p.y += p.vy * d
	pts = pts.filter(func(p): return p.t < p.d); if t > T_FIM: _fecha()
	queue_redraw()
func _gui_input(e: InputEvent) -> void: if e is InputEventMouseButton and e.pressed and e.button_index == 1 and t > .4: accept_event(); _pula(e.position)
func _pula(p: Vector2) -> void: if Rect2(size.x - 134, 12, 122, 38).grow(8).has_point(p): Som.toca("bloco"); _fecha()
func _unhandled_input(e: InputEvent) -> void: if t > .4 and (e.is_action_pressed("ui_cancel") or e.is_action_pressed("ui_accept")): get_viewport().set_input_as_handled(); Som.toca("bloco"); _fecha()
func _pt(x: float, y: float, vx: float, vy: float, d: float, n: String, e := 1.0, c := Color.WHITE) -> void: if pts.size() < 60: pts.append({"x": x, "y": y, "vx": vx, "vy": vy, "t": 0.0, "d": d, "n": n, "e": e, "c": c})
## fumaça, neve, espuma, fogo e faísca do rastro: os mesmos efeitos pintados das fases
func _bolo(p: Dictionary) -> void:
	var u: float = p.t / p.d; var n: String = p.n; var N: int = Dados.meta[n].q.size(); Dados.sp(self, n, mini(N - 1, int(u * N)), p.x, p.y, 1 if p.vx <= 0 else -1, p.e, p.c)
func _draw() -> void:
	var W := size.x; var H := size.y; var r: Array = ROTA[mundo]; var v: String = r[0]; var modo: String = r[1]; var chega := t >= T_TROCA; var mu := mundo + (1 if chega else 0)
	var gy := H * .80; var and_ := maxf(0, t - T_PARTE); var vel := clampf(and_ / 1.4, 0, 1) if not chega else 1.0 - clampf((t - T_TITULO + .6) / 1.6, 0, 1) * .75
	# cenário
	var dx := -190.0 + (and_ * 62.0 if not chega else (t - T_TROCA) * 40.0); Palco.paisagem(self, "%d_1" % mu, Rect2(-24, -14, W + 48, H + 28), t, Color.WHITE, dx)
	var rola := fposmod(_dist(t) , 48.0)
	if modo == "agua": _agua(W, H, gy, rola)
	elif modo != "ar" or not chega or t > T_TITULO - .4:
		var baixo := gy if modo != "ar" else gy + (minf(1, and_ / 1.6) * 230.0 if not chega else maxf(0, 1.0 - (t - T_TITULO + .4) / 1.2) * 230.0)
		if baixo < H + 20: Palco.piso(self, mu, -rola - 48, W + 48, baixo, H + 60, 1.0, t)
	if modo == "trilho": _trilho(W, gy, rola)
	var ceu := clampf(and_ / 1.8, 0, 1) if not chega else 1.0 - .55 * clampf((t - T_TITULO + .4) / 1.4, 0, 1); var tom: Color = {3: Color(.92, .97, 1), 4: Color(.62, .58, .78), 5: Color(1, .72, .6), 7: Color(.72, .7, .95), 8: Color(.62, .58, .85), 9: Color(.78, .5, .6)}.get(mu, Color.WHITE)
	if modo == "ar": _passam(W, H, false, ceu, tom)
	# veículo
	var bx := W * .44; var bal := 0.0; var py := gy; var rot := 0.0
	match modo:
		"ar":
			var alt := (1 - pow(1 - clampf(and_ / 2.2, 0, 1), 2)) * H * .34 if not chega else H * (.34 - .22 * clampf((t - T_TITULO) / 1.6, 0, 1)); py = gy - alt; bal = sin(t * 1.7) * 6 * minf(1, and_); rot = sin(t * 1.3) * .02 - vel * (.06 if v in ["aviao", "foguete"] else 0.0) * (1.0 if not chega else .2)
			if v == "foguete": py -= 40 * minf(1, and_ * 2)
		"agua": bal = sin(t * 2.1) * 4; rot = sin(t * 1.5) * .035; py = gy + 14
		"trilho": bal = -3.0 if int(_dist(t) / 96) % 3 == 0 and vel > .3 else 0.0; py = gy - 6
		"chao": bal = -absf(sin(_dist(t) * .02)) * 9 * vel; rot = sin(_dist(t) * .02 + 1) * .03 * vel
	var entra := 0.0 if not chega else pow(1 - clampf((t - T_TROCA) / 1.3, 0, 1), 2) * -W * .62; var sai := pow(clampf((t - T_TROCA + 1.5) / 1.5, 0, 1), 2) * W * .75 if not chega else 0.0
	var x := bx + entra + sai; var y := py + bal; var nq: int = Dados.meta["v_" + v].q.size(); var q := int(t * (16 if vel > .05 or nq == 1 else 0)) % nq
	var pe := y - _alt(v); _rastro(v, x, pe, vel)
	for p in pts: _bolo(p)
	Dados.sp(self, "v_" + v, q, x, pe, 1, 1.0, Color.WHITE, rot)
	# Riky: corre, dá impulso, salta, encaixa no veículo e curte a viagem
	if t < T_PULA:
		var rx := lerpf(-60, x - 170, t / T_PULA); Dados.sp(self, "r13_ricky_corre", int(t * 15) % 5, rx, gy + 2, 1)
	elif t < T_PULA + .6:
		var u := (t - T_PULA) / .6; var nq2 := "r13_ricky_pula" if u < .6 else "r13_ricky_cai"; Dados.sp(self, nq2, mini(2, int(u / .2) if u < .6 else int((u - .6) / .14)), lerpf(x - 170, x, u), lerpf(gy, pe, u) - sin(u * PI) * 150, 1)
	elif v != "foguete":
		var n2 := "r13_ricky_parado"; var i2 := int(t * 7) % 8
		if t < T_PULA + .85: n2 = "r13_ricky_pousa"; i2 = 0 if t < T_PULA + .72 else 1
		elif v == "treno": n2 = "m18_senta"; i2 = 1 if t < T_PARTE + .9 or t > T_TITULO or fposmod(t, 2.6) > 1.7 else 0 # sentado no banco, rédea na mão
		elif t < T_PARTE + .7 or t > T_TITULO: n2 = "r13_ricky_ceu"; i2 = int(t * 8) % 4
		elif fposmod(t, 2.6) > 1.7: n2 = "r13_ricky_fala"; i2 = int(t * 8) % 8
		Dados.sp(self, n2, i2, x, pe + (3.0 if n2.ends_with("pousa") else 0.0), 1, 1.0, Color.WHITE, rot)
	if Dados.meta.has("v_" + v + "_f") and (v != "foguete" or t > T_PULA + .6): Dados.sp(self, "v_" + v + "_f", 0, x, pe, 1, 1.0, Color.WHITE, rot)
	if modo == "agua": _espuma(W, gy, rola)
	if modo == "ar": _passam(W, H, true, ceu * (1.0 if not chega else clampf((T_TITULO + .6 - t) / 1.2, 0, 1)), tom)
	# passagem: nuvens fecham e abrem trocando de mundo
	var u2 := 1.0 - absf(t - T_TROCA) / .75; if u2 > 0: _nuvens(W, H, u2)
	if t < .5: draw_rect(Rect2(0, 0, W, H), Color(.02, .01, .05, 1 - t / .5))
	if t > T_FIM - .5: draw_rect(Rect2(0, 0, W, H), Color(.02, .01, .05, 1 - (T_FIM - t) / .5))
	draw_rect(Rect2(0, 0, W, 26), Color.BLACK); draw_rect(Rect2(0, H - 26, W, 26), Color.BLACK)
	if t > T_TITULO:
		var a := clampf((t - T_TITULO) / .35, 0, 1); var yy := H * .24 - (1 - a) * 30; var tx := W * (.76 if v in ["balao", "dirigivel", "aviao"] else .5); Dados.txt(self, Vector2(tx, yy), "MUNDO %d" % (mundo + 1), 26, Color(1, .86, .4, a), 1, 6); Dados.txt(self, Vector2(tx, yy + 46), Dados.MUNDOS[mundo][0], 40, Color(1, 1, 1, a), 1, 8)
	Cena.botao_pular(self, Rect2(W - 134, 12, 122, 38))
func _alt(v: String) -> float: return {"balao": 48.0, "barco": 6.0, "treno": 27.0, "trem": 147.0, "aviao": 45.0, "dirigivel": 0.0, "carrinho": 75.0, "foguete": 57.0}[v]
func _dist(tt: float) -> float: var a := maxf(0, tt - T_PARTE); return (a * a * 170 if a < 1.4 else 333.0 + (a - 1.4) * 476.0)
func _rastro(v: String, x: float, y: float, vel: float) -> void:
	if Engine.get_process_frames() % 4 != 0 or (vel < .05 and v != "trem"): return
	var k := Engine.get_process_frames() / 4; var a := rng.randf()
	match v:
		"trem": _pt(x + 118, y - 22, -130 * vel - 24, -52, 1.5, "puf", 1.7 + a * .5, Color(.86, .82, .95)); if k % 9 == 0 and vel > .4: _pt(x - 60 + a * 120, y + 152, -200, -30, .4, "px_zap", .5)
		"foguete": _pt(x - 150, y + a * 12 - 6, -300, a * 20 - 10, .45, "fogo_r", 1.9); _pt(x - 215, y + a * 16 - 8, -260, a * 24 - 12, 1.0, "puf", 1.6, Color(.95, .9, .92))
		"treno": _pt(x - 110 + a * 150, y + 30, -200 * vel, -30 * a, .8, "px_flocos", .42); if k % 2 == 0: _pt(x - 120, y + 26, -220 * vel, -40, .6, "puf", .9, Color(.9, .97, 1))
		"aviao": _pt(x - 90, y + 8, -290 * vel, 4, .9, "puf", .9, Color(1, 1, 1, .85))
		"dirigivel": if k % 3 == 0: _pt(x - 120, y + 26, -200 * vel, -10, 1.1, "puf", 1.0, Color(1, 1, 1, .8))
		"balao": if k % 14 < 6: _pt(x + a * 8 - 4, y - 74, 0, -70, .34, "fogo_r", 1.1)
		"barco": _pt(x - 96, y + 10, -190 * vel, -8, .7, "px_respingo", .34); if k % 5 == 0: _pt(x + 92, y + 10, -90 * vel, -14, .6, "px_respingo", .42)
		"carrinho": if k % 2 == 0: _pt(x - 44 + 92 * int(a < .5), y + 74, -170, -30 * a, .32, "px_bate", .34)
func _agua(W: float, H: float, gy: float, rola: float) -> void:
	draw_rect(Rect2(0, gy, W, H - gy), Color(.10, .34, .60)); draw_rect(Rect2(0, gy + 36, W, H - gy), Color(.07, .25, .50)); draw_rect(Rect2(0, gy + 72, W, H), Color(.05, .18, .40)); _onda(W, gy, rola, .6, Color(.30, .62, .84), 5.0)
func _espuma(W: float, gy: float, rola: float) -> void: _onda(W, gy + 27, rola, 1.0, Color(.16, .46, .72), 6.0, 1.7); draw_rect(Rect2(0, gy + 45, W, 60), Color(.09, .30, .56))
func _onda(W: float, y: float, rola: float, k: float, c: Color, am: float, fase := 0.0) -> void:
	var x := -6.0
	while x < W: var h := snappedf(sin((x + _dist(t) * k) * .035 + t * 1.4 + fase) * am, 3); draw_rect(Rect2(x, y + h, 6, 22), c); draw_rect(Rect2(x, y + h, 6, 3), Color(.86, .97, 1)); x += 6
func _trilho(W: float, gy: float, rola: float) -> void:
	var x := -rola - 48; while x < W + 48: draw_rect(Rect2(x, gy + 3, 18, 9), Color(.25, .15, .10)); draw_rect(Rect2(x, gy + 3, 18, 3), Color(.45, .28, .17)); x += 48
	draw_rect(Rect2(0, gy - 6, W, 9), Color(.13, .13, .18)); draw_rect(Rect2(0, gy - 6, W, 3), Color(.78, .82, .90)); draw_rect(Rect2(0, gy - 3, W, 3), Color(.46, .50, .60))
const NW := 200; const NH := 104
func _nuvem(q: int, p: Vector2, e: float, k: int, c := Color.WHITE, vira := false) -> void:
	draw_texture_rect_region(Dados.textura("mapa/nuvens_claras"), Rect2(p - Vector2(NW * .5, NH * .7) * e, Vector2(NW * (-1 if vira else 1), NH) * e), Rect2(k % 8 * NW, q * NH, NW, NH), c)
## nuvens que passam pelo caminho: as de trás são pequenas e lentas, as da frente grandes e rápidas
func _passam(W: float, H: float, frente: bool, forca: float, tom: Color) -> void:
	if forca <= 0: return
	var n := 3 if frente else 6
	for k in n:
		var vv := 1.5 + k * .22 if frente else .34 + k * .06; var e := 2.3 + k % 2 * .5 if frente else .85 + k % 3 * .25; var L := W + 640.0; var x := fposmod(k * L / n + k * 91.0 - _dist(t) * vv - t * 14, L) - 320
		var y := H * (.94 - k % 2 * .06 if frente else .16 + fposmod(k * .37, .46)); _nuvem((k * 2 + (0 if frente else 1)) % 6, Vector2(x, y + sin(t * .7 + k * 2) * 6), e, int(t * 6 + k * 3), Color(tom, (.86 if frente else .72) * forca), k % 2 == 0)
## troca de mundo: as nuvens entram dos dois lados em ondas, cobrem tudo e se abrem do outro lado
func _nuvens(W: float, H: float, u: float) -> void:
	var a := smoothstep(0.0, .82, u); var br := Color(.93, .96, 1)
	if a > .9: draw_rect(Rect2(0, 0, W, H), Color(br, (a - .9) * 10))
	for l in 3:
		for k in 14:
			var s := -1 if k % 2 == 0 else 1; var fila := k / 2; var y := H * (fila + .5) / 6.4 + l * 26; var fora := W * .5 + 420.0 + l * 60; var dentro := 60.0 + l * 150 + fila % 2 * 60
			var x := W * .5 + s * lerpf(fora, dentro, clampf(a * 1.15 - l * .06 - fila % 3 * .03, 0, 1)); _nuvem((k + l * 2) % 4, Vector2(x, y + 40), 2.6 + (k * 7 + l) % 3 * .3, int(t * 7 + k * 3 + l), Color.WHITE if l % 2 == 0 else Color(.93, .96, 1), s > 0)
