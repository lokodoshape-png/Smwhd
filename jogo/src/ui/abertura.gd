class_name Abertura extends Control
## Logo da RAFIUX e abertura do jogo, cortada nas batidas da música (150 por minuto: 1 batida = 0,4 s, 1 compasso = 1,6 s).
## Pula segurando qualquer botão ou o dedo na tela; Start, Enter ou Esc pulam na hora.
signal pronto
const B := .4; const D := 12.76 # entrada da batida forte
const FORMA := [["ricky", "fx_grito", "ffc526"], ["cabeludo", "fx_boom", "ff7a2a"], ["gelo", "fx_gelo", "58c8ff"], ["eletrico", "fx_raio", "ffe23a"], ["ninja", "fx_corte", "9a50ff"], ["capa", "fx_luz", "ff3a4a"], ["blindado", "fx_terra", "8a90a0"], ["submarino", "fx_agua", "20c8c0"], ["mineiro", "fx_terra", "ffa028"], ["mini", "fx_luz", "58d858"], ["gigante", "fx_terra", "a058ff"], ["rickanjo", "fx_luz", "ffe890"]]
const CHEFE := [["trollzito", "TROLLZITO", "ff5a4a"], ["moneycoach", "MONEYCOACH", "ffc83c"], ["climatico", "CLIMÁTICO", "6cc0ff"], ["teorico", "TEÓRICO", "b07aff"], ["ragegamer", "RAGEGAMER", "ff6a3c"], ["guruzinha", "GURUZINHA", "ff9a3c"], ["haterzinho", "HATERZINHO", "8a90ff"], ["botnet", "BOTNÉT", "ff4a50"], ["rainha3", "FEITICEIRA TIKTOKER", "ff2a3a"], ["rainhaf", "FEITICEIRA VIRAL", "d01828"]]
var fila := []; var i := -1; var T := 0.0; var ini := 0.0; var q := 0; var jogos := {}; var j: Jogo = null; var clip := {}; var clipes := []; var pn := 0; var pc := 0
var segura := 0.0; var saiu := false; var cam_layer: CanvasLayer; var pedidos := {}; var usados := []; var fams := []
func _c(b: float) -> float: return D + b * B * 4
func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT); mouse_filter = MOUSE_FILTER_STOP; texture_filter = TEXTURE_FILTER_LINEAR; process_physics_priority = -10
	clipes = JSON.parse_string(FileAccess.get_file_as_string("res://fases/clipes.json")) if FileAccess.file_exists("res://fases/clipes.json") else []
	fila = [[0.0, "rafiux"], [5.9, "cine", "quarto", "Ele só queria fazer uma live."], [9.16, "cine", "rainha", ""], [11.16, "cine", "portal", ""], [D, "cine", "queda", ""], [_c(1), "jogo", 0]]
	for k in 9: fila.append([_c(3 + k * .5), "mundo", k])
	fila.append([_c(7.5), "jogo", 3]); for k in 12: fila.append([_c(9.5 + k * .25), "forma", k])
	fila.append([_c(12.5), "jogo", 5]); for k in 10: fila.append([_c(14.5 + k * .5), "chefe", k])
	fila += [[_c(19.5), "inimigos"], [_c(21.5), "cine", "viral", ""], [_c(22.25), "cine", "anjo", ""], [_c(23.0), "cine", "tomada", ""], [_c(24), "logo"], [_c(26.5), "fim"]]
	for e in Inimigo.TAB.keys() + Inimigo2.TAB.keys(): if not e in Inimigo.VOA and not e in Inimigo2.VOA: fams.append(e)
	seed(7); fams.shuffle(); randomize(); Som.musica("pixel", .05); if T > 0 and Som.mus.stream: Som.mus.seek(T)
	grab_focus.call_deferred(); focus_mode = FOCUS_ALL
func _fundos(a: Array) -> Array: return ["cine_" + a[2]] if a[1] == "cine" else (["%d_a" % (a[2] + 1)] if a[1] == "mundo" else (["tela_1"] if a[1] == "logo" else (["1_a"] if a[1] == "inimigos" else [])))
## abre as pinturas das próximas cenas em segundo plano, para o corte cair na batida
func _adianta() -> void:
	for a in fila.slice(maxi(0, i), i + 5):
		for n in _fundos(a):
			if pedidos.has(n) or usados.has(n): continue
			var d := {"im": Image.new()}; pedidos[n] = d; var arq := "res://fundos/%s.fundo" % n; d.id = WorkerThreadPool.add_task(func(): d.im.load_webp_from_buffer(FileAccess.get_file_as_bytes(arq)))
			return
	for a in fila.slice(maxi(0, i), i + 7):
		if a[1] == "jogo" and not jogos.has(a[2]) and a[2] < clipes.size():
			var c: Dictionary = clipes[a[2]]; var g := Jogo.new(); g.mudo = true; var an: Dictionary = Dados.jog.duplicate(true); Dados.nova(-1, false); g.monta(c.fase); Dados.jog = an; g.filme = true; g.titulo = 0; g.r.poder = c.poder; g.r.x = float(c.x) * 48; g.r.y = g.f.chao(g.r.x, 48 * 6, 20); g.tela = size; g.cam = g._alvo(); g.pausado = true; jogos[a[2]] = g; return
func _entra() -> void:
	var a: Array = fila[i]
	for n in _fundos(a):
		if pedidos.has(n): WorkerThreadPool.wait_for_task_completion(pedidos[n].id); Dados.fundos[n] = ImageTexture.create_from_image(pedidos[n].im); pedidos.erase(n); usados.append(n)
	for n in Dados.fundos.keys(): if usados.has(n) and not n in _fundos(a): Dados.fundos.erase(n)
	if j: j.queue_free(); j = null
	if a[1] == "jogo" and jogos.has(a[2]): j = jogos[a[2]]; jogos.erase(a[2]); clip = clipes[a[2]]; pn = 0; pc = 0; get_tree().current_scene.add_child(j); j.pausado = false; j.hud.visible = false
	if a[1] == "fim": _sai()
func _sai() -> void:
	if saiu: return
	saiu = true; pronto.emit()
func _exit_tree() -> void:
	if j: j.queue_free()
	for k in jogos: jogos[k].free()
	for n in pedidos: WorkerThreadPool.wait_for_task_completion(pedidos[n].id)
	for n in usados: Dados.fundos.erase(n)
func _physics_process(_d: float) -> void:
	if j == null: return
	var c := {"d": 1, "p": false, "c": false, "b": false, "u": false}
	if pn < clip.ctl.size(): var z: Array = clip.ctl[pn]; c = {"d": int(z[0]), "p": z[1] > 0, "c": z[2] > 0, "b": z[3] > 0, "u": z[4] > 0}; pc += 1; if pc >= z[5]: pn += 1; pc = 0
	j.ctl = c; j.cor = 3
func _process(d: float) -> void:
	if saiu: return
	T += d
	if not Som.mudo and Som.mus.playing and Som.atual == "pixel": var p: float = Som.mus.get_playback_position() + AudioServer.get_time_since_last_mix() - AudioServer.get_output_latency(); if absf(p - T) > .06: T = p if absf(p - T) > .5 else lerpf(T, p, .25)
	if Input.is_anything_pressed() or Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT) or _pad(): segura += d
	else: segura = maxf(0, segura - d * 3)
	if segura > .7: Som.toca("confirma"); _sai(); return
	while i + 1 < fila.size() and T >= fila[i + 1][0]: i += 1; ini = fila[i][0]; _entra(); if saiu: return
	_adianta(); queue_redraw()
func _pad() -> bool:
	for p in Input.get_connected_joypads(): for b in 15: if Input.is_joy_button_pressed(p, b): return true
	return false
func _input(e: InputEvent) -> void:
	if saiu or T < .2: return
	if e is InputEventKey and e.pressed and not e.echo and e.keycode in [KEY_ENTER, KEY_KP_ENTER, KEY_ESCAPE] or e is InputEventJoypadButton and e.pressed and e.button_index == JOY_BUTTON_START: get_viewport().set_input_as_handled(); Som.toca("confirma"); _sai()
	elif e is InputEventKey or e is InputEventJoypadButton: get_viewport().set_input_as_handled()
# ---- desenho
func _bat() -> float: return pow(1.0 - fposmod(T - .36, B) / B, 2.5)
func _tx(s: String, p: Vector2, tam: int, c: Color, u: float, bor := 12) -> void:
	var k := 1 + pow(maxf(0, 1 - u * 6), 2) * .9 + _bat() * .03; draw_set_transform(p, -.03, Vector2(k, k)); Dados.txt(self, Vector2(4, 6), s, tam, Color(0, 0, 0, .55), 1, bor); Dados.txt(self, Vector2.ZERO, s, tam, c, 1, bor); draw_set_transform(Vector2.ZERO)
func _faixas(W: float, H: float, c: Color) -> void:
	draw_rect(Rect2(0, 0, W, H), c.darkened(.62))
	for k in range(-2, 12): var x := fposmod(k * 170.0 + T * 260, W + 520) - 340; draw_colored_polygon(PackedVector2Array([Vector2(x, H), Vector2(x + 90, H), Vector2(x + 330, 0), Vector2(x + 240, 0)]), Color(c, .20))
	for k in 26: var u := fposmod(T * (1.1 + k % 5 * .3) + k * .37, 1.0); var y := fposmod(k * 97.3, H); draw_line(Vector2(W * (1.2 - u * 1.5), y), Vector2(W * (1.2 - u * 1.5) + 130, y), Color(1, 1, 1, .16), 2)
func _cinema(W: float, H: float) -> void: draw_rect(Rect2(0, 0, W, 34), Color.BLACK); draw_rect(Rect2(0, H - 34, W, 34), Color.BLACK)
func _draw() -> void:
	if i < 0: draw_rect(Rect2(Vector2.ZERO, size), Color.BLACK); return
	var W := size.x; var H := size.y; var a: Array = fila[i]; var u := T - ini; var dur: float = (fila[i + 1][0] if i + 1 < fila.size() else ini + 1.0) - ini
	match a[1]:
		"rafiux": _rafiux(W, H, u, dur)
		"cine":
			draw_rect(Rect2(0, 0, W, H), Color.BLACK); var tr := Vector2(sin(T * 90), cos(T * 77)) * 5 * _bat() if T > 9 else Vector2.ZERO; Cena.cine(self, a[2], u, Rect2(Vector2(-10, -10) + tr, Vector2(W + 20, H + 20)), a[2] == "portal", 0.0, 1.0 + u * .035 + _bat() * (.012 if T > D else 0.0)); _cinema(W, H)
			if a[3] != "": var al := minf(1, minf(u * 2, (dur - u) * 2.5)); Dados.txt(self, Vector2(W * .5, H - 52), a[3], 26, Color(1, 1, 1, al), 1, 8)
			if a[2] == "queda": _tx("126 FASES", Vector2(W * .5, H * .86), 54, Color("ffd23a"), u - .4) if u > .4 else null
			if u < .5 and T < 7: draw_rect(Rect2(0, 0, W, H), Color(0, 0, 0, 1 - u * 2))
		"jogo": _cinema(W, H); if j == null: _faixas(W, H, Color("7a40ff"))
		"mundo":
			var tr := Vector2(sin(T * 88), cos(T * 71)) * 6 * _bat(); Palco.paisagem(self, "%d_a" % (a[2] + 1), Rect2(Vector2(-14, -14) + tr, Vector2(W + 28, H + 28)), T, Color.WHITE, -40 + u * 70); Palco.piso(self, a[2] + 1, -fposmod(T * 330, 48), W, H - 84, H, 1.0, T)
			var x := W * .30 + u * 60; draw_set_transform(Vector2(x, H - 80), 0, Vector2(1, .25)); draw_circle(Vector2.ZERO, 46, Color(0, 0, 0, .4)); draw_set_transform(Vector2.ZERO); Dados.sp(self, "ricky_corre", int(T * 16), x, H - 80, 1, 1.7)
			var ic: Array = [["cogumelo", "sapo"], ["cacto", "mumia"], ["boneco", "iglu"], ["abobora", "coruja"], ["vulcao", "chama"], ["bode", "cegonha"], ["tatu", "geodo"], ["ima", "bateria"], ["garcom", "sorvete"]][a[2]]
			for k in 2: Dados.sp(self, ic[k] + "_anda", int(T * 11), W * (.66 + k * .18) - u * 80, H - 80 - (110 if ic[k] in ["coruja", "cegonha"] else 0), -1, 1.6)
			_tx("MUNDO %d" % (a[2] + 1), Vector2(W * .5, 88), 30, Color.WHITE, u, 9); _tx(Dados.MUNDOS[a[2]][0].to_upper(), Vector2(W * .5, 142), 50, Color("ffd23a"), u)
		"forma":
			var f: Array = FORMA[a[2]]; var c := Color(f[2]); _faixas(W, H, c); var p := Vector2(W * .5, H * .82); draw_circle(p - Vector2(0, 110), 150 + _bat() * 40, Color(c, .30))
			var e := 3.0 if f[0] != "gigante" else 2.4; var s: String = f[0] + "_especial"; if f[0] == "rickanjo": Cena.asas(self, p, 1, e, T, true)
			for z in 3: var w: float = u - z * .05; if w > .05: Dados.sp(self, f[1], clampi(int((w - .05) * 17), 0, 5), p.x + 190 + z * 120, p.y - (0 if f[1] in ["fx_gelo", "fx_terra", "fx_boom", "fx_agua"] else 120), 1, 2.1)
			Dados.sp(self, s, 0, p.x - 70 + minf(u * 260, 50), p.y, 1, e)
			if a[2] % 4 != 3: _tx("12 FORMAS", Vector2(W * .5, 100), 58, Color.WHITE, u + (a[2] % 4) * B, 13)
			else: _tx("GOLPES ESPECIAIS", Vector2(W * .5, 100), 54, Color("ffd23a"), u, 13)
		"chefe":
			var f: Array = CHEFE[a[2]]; var c := Color(f[2]); _faixas(W, H, c); var esq: bool = a[2] % 2 == 0; var x := W * (.33 if esq else .67) + (1 - minf(1, u * 6)) * (-420 if esq else 420); var p := Vector2(x, H * .90); draw_circle(p - Vector2(0, 170), 170 + _bat() * 30, Color(0, 0, 0, .25)); var nq: int = Dados.meta[f[0] + "_ataca"].q.size()
			Dados.sp(self, f[0] + "_ataca", mini(nq - 1, int(u * 10)), p.x, p.y, 1 if esq else -1, 2.4 if f[0] != "rainhaf" else 1.95)
			var tk: String = {"trollzito": "grito", "moneycoach": "nota", "climatico": "cristal_gelo", "teorico": "olho_t", "ragegamer": "furia_p", "guruzinha": "orbe_h", "haterzinho": "hate", "botnet": "nucleo", "rainha3": "morango", "rainhaf": "fruta_abacaxi"}[f[0]]; var s := 1 if esq else -1
			if u > .3: for z in 3: Dados.sp(self, tk, int(T * 10), p.x + s * (130 + (u - .3) * 900 + z * 74), p.y - 150 - z * 34, s, 1.7)
			_tx(f[1], Vector2(W * (.68 if esq else .32), H * .42), 46 if f[1].length() < 13 else 34, Color.WHITE, u)
		"inimigos":
			Palco.paisagem(self, "1_a", Rect2(0, 0, W, H), T, Color.WHITE, u * 30); Palco.piso(self, 1, -fposmod(T * 200, 48), W, H - 70, H, 1.0, T); var n := fams.size()
			for z in n: var x := W + 60 + z * 58 - u * 960; if x > -90 and x < W + 90: Dados.sp(self, fams[z] + "_anda", int(T * 12) + z, x, H - 66 - (z % 3) * 4 - absf(sin(T * 7.85 + z)) * 12, -1, 1.25)
			var k2 := 0
			for z in Inimigo.VOA + Inimigo2.VOA: k2 += 1; var x := -80 - k2 * 84 + u * 1000; if x > -90 and x < W + 90: Dados.sp(self, z + "_anda", int(T * 12) + k2, x, H * .50 + sin(T * 4 + k2) * 34, 1, 1.15)
			_tx("70 INIMIGOS", Vector2(W * .5, 110), 64, Color("ffd23a"), u, 14)
		"logo", "fim":
			var tf := Dados.fundo("tela_1"); if tf: var k := maxf(W / tf.get_width(), H / tf.get_height()) * (1.12 - minf(.1, u * .03)); var s := tf.get_size() * k; draw_texture_rect(tf, Rect2((Vector2(W, H) - s) * .5, s), false)
			for z in 12: var an := z * TAU / 12 + T * .3; var c := Vector2(W * .5, H * .42); draw_colored_polygon(PackedVector2Array([c, c + Vector2(cos(an - .1), sin(an - .1)) * W, c + Vector2(cos(an + .1), sin(an + .1)) * W]), Color(1, .95, .6, .13))
			var lg := Dados.textura("ui/logo"); var k := minf(W * .52 / lg.get_width(), H * .62 / lg.get_height()) * (1 + pow(maxf(0, 1 - u * 3.5), 2) * 2.2); var s := lg.get_size() * k; draw_texture_rect(lg, Rect2(Vector2(W * .5, H * .42) - s * .5, s), false); if u > .9: Dados.txt(self, Vector2(W * .5, H * .86), "um jogo de RAFIUX", 26, Color(1, 1, 1, minf(1, (u - .9) * 2)), 1, 8)
			if dur - u < .6: draw_rect(Rect2(0, 0, W, H), Color(1, 1, 1, clampf(1 - (dur - u) / .6, 0, 1)))
	if a[1] != "rafiux" and u < .16 and T > 9: draw_rect(Rect2(0, 0, W, H), Color(1, 1, 1, (.16 if a[1] in ["forma", "chefe", "mundo"] else .42) * (1 - u / .16)))
	if segura > .02: var c := Vector2(W - 44, H - 66); draw_arc(c, 20, 0, TAU, 40, Color(0, 0, 0, .6), 9, true); draw_arc(c, 20, -PI / 2, -PI / 2 + TAU * clampf(segura / .7, .001, 1), 40, Color("ffd23a"), 6, true); Dados.txt(self, c + Vector2(-32, 6), "Pular", 16, Color.WHITE, 2, 6)
	elif T > 1 and T < 6: Dados.txt(self, Vector2(W - 24, H - 20), "Segure para pular", 14, Color(1, 1, 1, .55 * minf(1, minf(T - 1, 6 - T))), 2, 4)
## mascote desce, acende o visor e as letras batem uma por batida
func _rafiux(W: float, H: float, u: float, dur: float) -> void:
	var c := Vector2(W * .5, H * .36); draw_rect(Rect2(0, 0, W, H), Color("0d0820")); var ac := clampf(u - .7, 0, 1)
	for k in 14: var y := H * .62 + pow(k / 13.0, 2.2) * H * .4; draw_line(Vector2(0, y), Vector2(W, y), Color(.62, .25, 1, .34 * ac), 2)
	for k in range(-14, 15): draw_line(Vector2(W * .5 + k * 34, H * .62), Vector2(W * .5 + (k + fposmod(u * .25, 1.0) * 0) * 190, H), Color(.62, .25, 1, .26 * ac), 2)
	for k in 40: var v := fposmod(u * .10 * (1 + k % 3) + k * .137, 1.0); draw_rect(Rect2(fposmod(k * 131.7, W), H * (1 - v), 3, 3), Color([Color("ff7a1a"), Color("30e0ff"), Color("b050ff")][k % 3], .6 * sin(v * PI) * ac))
	var m := Dados.textura("ui/raf_mascote"); var e := minf(1, u / .76); var s := H * .40 * (1 + pow(1 - e, 3) * 2.4) * (1 + _bat() * .03 * ac); var r := Rect2(c - Vector2(s, s) * .5, Vector2(s, s))
	if u > .72: for z in 5: draw_circle(c, s * (.42 + z * .10) + _bat() * 14, Color(.55, .25, 1, .07))
	if u < 1.0 or u > dur - .7: # falha de sinal: fatias deslocadas
		var fo := (1 - u) if u < 1 else (u - dur + .7) * 1.4
		for z in 12: var dx := sin(z * 7.7 + int(u * 30) * 3.1) * 90 * fo; draw_texture_rect_region(m, Rect2(r.position + Vector2(dx, s * z / 12), Vector2(s, s / 12 + .5)), Rect2(0, m.get_height() * z / 12.0, m.get_width(), m.get_height() / 12.0), Color(1, 1, 1, e))
	else: draw_texture_rect(m, r, false)
	if u > .7 and u < 1.0: draw_circle(c, (u - .7) * 1500, Color(1, 1, 1, .5 * (1 - (u - .7) / .3)))
	var L := Dados.textura("ui/raf_letras"); var lh := L.get_height(); var lw := L.get_width() / 6.0; var ek := H * .27 / lh; var lar: Array = [.58, .62, .55, .30, .60, .62]; var tot := 0.0; for z in lar: tot += z * lw * ek * .86
	var x := W * .5 - tot * .5
	for z in 6:
		var w: float = lar[z] * lw * ek * .86; var t0 := 1.16 + z * .4; var v := u - t0
		if v > 0: var g := 1 + pow(maxf(0, 1 - v * 7), 2) * 1.8; var al := minf(1, v * 9) * clampf((dur - u) * 2.2, 0, 1); var sz := Vector2(lw, lh) * ek * g; draw_texture_rect_region(L, Rect2(Vector2(x + w * .5, H * .74) - sz * .5, sz), Rect2(z * lw, 0, lw, lh), Color(1, 1, 1, al)); if v < .2: draw_circle(Vector2(x + w * .5, H * .74), v * 420, Color(1, .8, .4, .35 * (1 - v / .2)))
		x += w
	if u > 3.7: var v := (u - 3.7) * 1.3; if v < 1: var bx := W * (.2 + v * .6); draw_colored_polygon(PackedVector2Array([Vector2(bx, H * .86), Vector2(bx + 26, H * .86), Vector2(bx + 70, H * .62), Vector2(bx + 44, H * .62)]), Color(1, 1, 1, .30 * sin(v * PI)))
	if u > 3.6: Dados.txt(self, Vector2(W * .5, H * .95), "A P R E S E N T A", 22, Color(.75, .9, 1, minf(1, (u - 3.6) * 2) * clampf((dur - u) * 2.2, 0, 1)), 1, 6)
