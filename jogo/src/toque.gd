class_name Toque extends Node2D
## Controles: teclado, controle (gamepad) e botões de toque no mesmo lugar.
var dedos := {}; var lado := {}; var corre := false; var visivel := false; var tela := Vector2(960, 540); var trocou := false; var pausou := false; var ativo := false
## aperto guardado pelo aviso do sistema: um toque que começa e termina entre dois passos da física também vale
var pegou := {}
const TP := [KEY_SPACE, KEY_Z, KEY_K]; const TC := [KEY_X, KEY_SHIFT, KEY_J]; const TE := [KEY_V, KEY_L]
func _ready() -> void: visivel = DisplayServer.is_touchscreen_available() or OS.get_cmdline_user_args().has("--toque")
## rasteira: botão só no celular e só para quem já comprou a Bota de gelo. pode_s: agora mesmo dá para escorregar
var tem_e := false; var pode_e := false; var tem_s := false; var pode_s := false; var celular := OS.has_feature("mobile") or OS.get_cmdline_user_args().has("--toque")
func _botoes() -> Dictionary:
	var k: float = Dados.aj.toque; var W := tela.x; var H := tela.y
	return {"dir": [Vector2(112 * k + 18, H - 96 * k - 12), 92 * k], "p": [Vector2(W - 82 * k - 10, H - 86 * k), 56 * k], "c": [Vector2(W - 202 * k - 10, H - 64 * k), 50 * k], "r": [Vector2(W - 176 * k - 10, H - 182 * k), 32 * k], "s": [Vector2(W - 62 * k - 10, H - 214 * k), 38 * k], "e": [Vector2(W - 262 * k - 10, H - 172 * k), 36 * k], "pausa": [Vector2(W - 44, 36), 28.0]}
func _input(e: InputEvent) -> void:
	if e is InputEventScreenTouch:
		if e.pressed:
			visivel = true; dedos[e.index] = e.position; lado[e.index] = e.position.x < tela.x * .45 and e.position.y > tela.y * .35 # o dedo que nasce no direcional continua sendo do direcional
			if ativo:
				var b := _botoes()
				if e.position.distance_to(b.r[0]) < b.r[1] * 1.3: trocou = true
				if e.position.distance_to(b.pausa[0]) < 40: pausou = true
				if not lado[e.index]:
					if e.position.distance_to(b.p[0]) < b.p[1] * 1.35: pegou.p = true
					if e.position.distance_to(b.c[0]) < b.c[1] * 1.35: pegou.c = true
					if tem_e and e.position.distance_to(b.e[0]) < b.e[1] * 1.2: pegou.e = true
					if tem_s and celular and e.position.distance_to(b.s[0]) < b.s[1] * 1.25: pegou.s = true
		else: dedos.erase(e.index); lado.erase(e.index)
	elif e is InputEventScreenDrag: dedos[e.index] = e.position
	elif e is InputEventKey and e.pressed and not e.echo and ativo:
		if e.keycode in [KEY_C, KEY_TAB]: trocou = true
		if e.keycode in [KEY_ESCAPE, KEY_P]: pausou = true
		if e.physical_keycode in TP: pegou.p = true
		if e.physical_keycode in TC: pegou.c = true
		if e.physical_keycode in TE: pegou.e = true
	elif e is InputEventJoypadButton and e.pressed and ativo:
		if e.button_index in [JOY_BUTTON_LEFT_SHOULDER, JOY_BUTTON_Y]: trocou = true
		if e.button_index == JOY_BUTTON_START: pausou = true
		if e.button_index == JOY_BUTTON_A: pegou.p = true
		if e.button_index in [JOY_BUTTON_X, JOY_BUTTON_B]: pegou.c = true
		if e.button_index == JOY_BUTTON_RIGHT_SHOULDER: pegou.e = true
## o aparelho foi para outra tela com o dedo apertado: o aviso de soltar não chega, então solta aqui
func solta() -> void: pegou.clear(); dedos.clear(); lado.clear(); corre = false
func _t(l: Array) -> bool: return l.any(func(k): return Input.is_physical_key_pressed(k))
## lista própria de controles: só muda um quadro depois do aviso do sistema, para nunca ler um aparelho que acabou de ser desligado
static var pads: Array = []
func _g(l: Array) -> bool: return pads.any(func(j): return l.any(func(b): return Input.is_joy_button_pressed(j, b)))
func le() -> Dictionary:
	var x := 0.0; var y := 0.0
	for j in pads: x += Input.get_joy_axis(j, JOY_AXIS_LEFT_X); y += Input.get_joy_axis(j, JOY_AXIS_LEFT_Y)
	var e := _t([KEY_LEFT, KEY_A]) or _g([JOY_BUTTON_DPAD_LEFT]) or x < -.4; var d := _t([KEY_RIGHT, KEY_D]) or _g([JOY_BUTTON_DPAD_RIGHT]) or x > .4
	var u := _t([KEY_UP, KEY_W]) or _g([JOY_BUTTON_DPAD_UP]) or y < -.5; var b := _t([KEY_DOWN, KEY_S]) or _g([JOY_BUTTON_DPAD_DOWN]) or y > .5
	var p := _t(TP) or _g([JOY_BUTTON_A]); var c := _t(TC) or _g([JOY_BUTTON_X, JOY_BUTTON_B]); var z := _t(TE) or _g([JOY_BUTTON_RIGHT_SHOULDER])
	var bt := _botoes(); var borda := false
	for i in dedos:
		var v: Vector2 = dedos[i]; var o: Vector2 = v - bt.dir[0]
		if lado.get(i, false):
			if absf(o.x) > bt.dir[1] * (.48 if corre else .62): borda = true # empurrar até a borda só corre; bater é no botão
			if o.x < -14: e = true
			if o.x > 14: d = true
			if o.y < -absf(o.x) * .9 - 26: u = true
			if o.y > absf(o.x) * .9 + 26: b = true
		else:
			if v.distance_to(bt.p[0]) < bt.p[1] * 1.35: p = true
			if v.distance_to(bt.c[0]) < bt.c[1] * 1.35: c = true
			if tem_e and v.distance_to(bt.e[0]) < bt.e[1] * 1.2: z = true; c = c and v.distance_to(bt.c[0]) < bt.c[1]
	var s := false; if tem_s and celular: for i in dedos: if not lado.get(i, false) and dedos[i].distance_to(bt.s[0]) < bt.s[1] * 1.25: s = true
	corre = borda; p = p or pegou.has("p"); c = c or pegou.has("c"); s = s or pegou.has("s"); z = z or pegou.has("e"); pegou.clear()
	return {"e": z, "s": s, "d": (1 if d else 0) - (1 if e else 0), "p": p, "c": c, "b": b, "u": u, "r": corre}
var ult := {"d": 0, "p": false, "c": false, "b": false, "u": false}
func _draw() -> void:
	if not visivel or not ativo: return
	var a: float = clampf(Dados.aj.opaco + .25, .2, 1); var b := _botoes(); var c: Vector2 = b.dir[0]; var r: float = b.dir[1]
	draw_circle(c, r * .96, Color(.08, .05, .18, a * .45)); _bt("b_base", c, r, a, false)
	var v := Vector2(ult.d, (1 if ult.b else 0) - (1 if ult.u else 0)); v = v.normalized() * r * .42 if v != Vector2.ZERO else v; _bt("b_bola", c + v, r * .46, a, v != Vector2.ZERO)
	_bt("b_pula", b.p[0], b.p[1], a, ult.p); _bt("b_soco", b.c[0], b.c[1], a, ult.c); _bt("b_troca", b.r[0], b.r[1], a, false); if tem_s and celular: _bt("b_rasteira", b.s[0], b.s[1], a if pode_s else a * .65, ult.get("s", false))
	if tem_e: # golpe especial: brilha quando está pronto e fica apagado enquanto recarrega
		var ce: Vector2 = b.e[0]; var re: float = b.e[1]; var on: bool = ult.get("e", false); var br := .5 + .5 * sin(Time.get_ticks_msec() * .006)
		if pode_e: draw_circle(ce, re * (1.08 + .08 * br), Color(1, .72, .2, a * (.22 + .22 * br)))
		_bt("b_base", ce, re, a if pode_e else a * .55, on); Dados.sp(self, "esp_r", 1 if pode_e else 0, ce.x, ce.y, 1, re / 13.0 * (.92 if on else 1.0), Color(1, 1, 1, a if pode_e else a * .5))
	_bt("b_pausa", b.pausa[0], 21, a, false)
func _bt(n: String, c: Vector2, r: float, a: float, on: bool) -> void:
	var k := r * (.92 if on else 1.0); draw_texture_rect(Dados.textura("ui/" + n), Rect2(c - Vector2(k, k), Vector2(k, k) * 2), false, Color(1.25, 1.2, 1.0, 1) if on else Color(1, 1, 1, a))
