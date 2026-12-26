class_name Toque extends Node2D
## Controles: teclado, controle (gamepad) e botões de toque no mesmo lugar.
var dedos := {}; var visivel := false; var tela := Vector2(960, 540); var trocou := false; var pausou := false; var ativo := false
func _ready() -> void: visivel = DisplayServer.is_touchscreen_available() or OS.get_cmdline_user_args().has("--toque")
func _botoes() -> Dictionary:
	var k: float = Dados.aj.toque; var W := tela.x; var H := tela.y
	return {"dir": [Vector2(112 * k + 18, H - 96 * k - 12), 92 * k], "p": [Vector2(W - 82 * k - 10, H - 86 * k), 56 * k], "c": [Vector2(W - 202 * k - 10, H - 64 * k), 50 * k], "r": [Vector2(W - 176 * k - 10, H - 182 * k), 32 * k], "pausa": [Vector2(W - 44, 36), 28.0]}
func _input(e: InputEvent) -> void:
	if e is InputEventScreenTouch:
		if e.pressed:
			visivel = true; dedos[e.index] = e.position
			if ativo:
				var b := _botoes()
				if e.position.distance_to(b.r[0]) < b.r[1] * 1.3: trocou = true
				if e.position.distance_to(b.pausa[0]) < 40: pausou = true
		else: dedos.erase(e.index)
	elif e is InputEventScreenDrag: dedos[e.index] = e.position
	elif e is InputEventKey and e.pressed and not e.echo and ativo:
		if e.keycode in [KEY_C, KEY_TAB]: trocou = true
		if e.keycode in [KEY_ESCAPE, KEY_P]: pausou = true
	elif e is InputEventJoypadButton and e.pressed and ativo:
		if e.button_index in [JOY_BUTTON_LEFT_SHOULDER, JOY_BUTTON_Y]: trocou = true
		if e.button_index == JOY_BUTTON_START: pausou = true
func _t(l: Array) -> bool: return l.any(func(k): return Input.is_physical_key_pressed(k))
func _g(l: Array) -> bool: return Input.get_connected_joypads().any(func(j): return l.any(func(b): return Input.is_joy_button_pressed(j, b)))
func le() -> Dictionary:
	var x := 0.0; var y := 0.0
	for j in Input.get_connected_joypads(): x += Input.get_joy_axis(j, JOY_AXIS_LEFT_X); y += Input.get_joy_axis(j, JOY_AXIS_LEFT_Y)
	var e := _t([KEY_LEFT, KEY_A]) or _g([JOY_BUTTON_DPAD_LEFT]) or x < -.4; var d := _t([KEY_RIGHT, KEY_D]) or _g([JOY_BUTTON_DPAD_RIGHT]) or x > .4
	var u := _t([KEY_UP, KEY_W]) or _g([JOY_BUTTON_DPAD_UP]) or y < -.5; var b := _t([KEY_DOWN, KEY_S]) or _g([JOY_BUTTON_DPAD_DOWN]) or y > .5
	var p := _t([KEY_SPACE, KEY_Z, KEY_K]) or _g([JOY_BUTTON_A]); var c := _t([KEY_X, KEY_SHIFT, KEY_J]) or _g([JOY_BUTTON_X, JOY_BUTTON_B, JOY_BUTTON_RIGHT_SHOULDER])
	var bt := _botoes()
	for i in dedos:
		var v: Vector2 = dedos[i]; var o: Vector2 = v - bt.dir[0]
		if v.x < tela.x * .45 and v.y > tela.y * .35:
			if absf(o.x) > bt.dir[1] * .62: c = true # empurrar até a borda já corre
			if o.x < -14: e = true
			if o.x > 14: d = true
			if o.y < -absf(o.x) * .9 - 26: u = true
			if o.y > absf(o.x) * .9 + 26: b = true
		else:
			if v.distance_to(bt.p[0]) < bt.p[1] * 1.35: p = true
			if v.distance_to(bt.c[0]) < bt.c[1] * 1.35: c = true
	return {"d": (1 if d else 0) - (1 if e else 0), "p": p, "c": c, "b": b, "u": u}
var ult := {"d": 0, "p": false, "c": false, "b": false, "u": false}
func _draw() -> void:
	if not visivel or not ativo: return
	var a: float = Dados.aj.opaco; var b := _botoes(); var f := Color(.08, .06, .16, a * .75); var br := Color(1, 1, 1, a + .15)
	var c: Vector2 = b.dir[0]; var r: float = b.dir[1]; draw_circle(c, r, f); draw_arc(c, r, 0, TAU, 48, Color(1, 1, 1, a * .6), 3, true)
	for i in 4:
		var v := Vector2.RIGHT.rotated(i * PI / 2); var on: bool = [ult.d > 0, ult.b, ult.d < 0, ult.u][i]; var q := c + v * r * .62; var n := v.orthogonal() * r * .2
		draw_colored_polygon(PackedVector2Array([q + v * r * .24, q - v * r * .08 + n, q - v * r * .08 - n]), Color(1, .85, .3, 1) if on else br)
	for k in ["p", "c"]:
		var cc: Vector2 = b[k][0]; var on: bool = ult[k]; draw_circle(cc, b[k][1], Color(.18, .62, .95, a) if k == "p" else Color(.92, .3, .3, a)); draw_arc(cc, b[k][1], 0, TAU, 40, Color(1, 1, 1, a * .9) if not on else Color(1, .9, .4), 4, true)
		Dados.txt(self, cc + Vector2(0, 6), "PULAR" if k == "p" else "AÇÃO", 16 if k == "p" else 13, br, 1, 4)
	draw_circle(b.r[0], b.r[1], Color(.55, .3, .85, a)); draw_arc(b.r[0], b.r[1], 0, TAU, 30, Color(1, 1, 1, a), 3, true); Dados.txt(self, b.r[0] + Vector2(0, 5), "TROCA", 11, br, 1, 3)
	Dados.ic(self, "ui_pausa", b.pausa[0], 40, Color(1, 1, 1, .85))
