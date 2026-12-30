class_name Abertura extends Control
## Logo da RAFIUX, filme de abertura (filmes/intro.ogv, só com cenas do próprio jogo) e a entrada do título, tudo no relógio da trilha original "pixel".
## A música é a dos menus e segue tocando depois; os efeitos vão à parte (som/intro_fx.ogg) para seguir o volume de efeitos. A voz do Riky (som/intro_voz.ogg) segue o volume da voz.
## Pula na hora com Start, Enter, Esc, espaço ou qualquer botão do controle; na tela, com dois toques.
signal pronto
const FILME := 5.9; const TIT := 49.56; const FIM := 54.6
## legendas: [entra, sai, texto, é o Riky?]
var LEG: Array = JSON.parse_string(FileAccess.get_file_as_string("res://fases/abertura.json"))
var T := 0.0; var saiu := false; var W := 960.0; var H := 540.0; var titulo: Control; var frente: Control; var filme: VideoStreamPlayer; var voz: AudioStreamPlayer; var fala: AudioStreamPlayer; var toque := 0.0; var rodou := false
func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT); mouse_filter = MOUSE_FILTER_STOP; texture_filter = TEXTURE_FILTER_NEAREST; clip_contents = true
	Som.musica("pixel", .05); Som.abaixa(1.0); if T > 0 and Som.mus.stream: Som.mus.play(T)
	filme = VideoStreamPlayer.new(); filme.stream = load("res://filmes/intro.ogv"); filme.expand = true; filme.visible = false; filme.mouse_filter = MOUSE_FILTER_IGNORE; filme.texture_filter = TEXTURE_FILTER_LINEAR; add_child(filme)
	if not Som.mudo and Dados.aj.efeitos > 0: voz = AudioStreamPlayer.new(); voz.bus = "Efeitos"; voz.stream = load("res://som/intro_fx.ogg"); voz.volume_db = linear_to_db(clampf(Dados.aj.efeitos * 1.25, .01, 1.2)); add_child(voz); voz.play(T); fala = AudioStreamPlayer.new(); fala.bus = "Voz"; fala.stream = load("res://som/intro_voz.ogg"); fala.volume_db = linear_to_db(clampf(Dados.aj.efeitos * 1.3, .01, 1.3)); add_child(fala); fala.play(T)
	frente = Control.new(); frente.set_anchors_and_offsets_preset(PRESET_FULL_RECT); frente.mouse_filter = MOUSE_FILTER_IGNORE; frente.z_index = 5; add_child(frente); frente.draw.connect(_frente); grab_focus.call_deferred(); focus_mode = FOCUS_ALL
func _exit_tree() -> void: Som.abaixa(1.0)
# ---- relógio e pulo
func _process(d: float) -> void:
	if saiu: return
	T += d; toque = maxf(0, toque - d); W = size.x; H = size.y
	if not Som.mudo and Som.mus.playing and Som.atual == "pixel": var p: float = Som.mus.get_playback_position() + AudioServer.get_time_since_last_mix() - AudioServer.get_output_latency(); if absf(p - T) > .05: T = p if absf(p - T) > .5 else lerpf(T, p, .25)
	if T >= FILME and T < TIT and not rodou: rodou = true; filme.visible = true; filme.play(); if T > FILME + .3: filme.stream_position = T - FILME
	var e := maxf(W / 16.0, H / 9.0); filme.size = Vector2(16, 9) * e; filme.position = (Vector2(W, H) - filme.size) * .5 # cobre a tela inteira em qualquer formato
	if T >= TIT and titulo == null: titulo = load("res://cenas/ui/tela_titulo.tscn").instantiate(); add_child(titulo); move_child(titulo, 1); titulo.set_process_input(false); titulo.get_node("Start").modulate.a = 0.0; titulo.abertura = true; filme.visible = false; filme.stop()
	Som.abaixa(.42 if LEG.any(func(l): return T >= l[0] - .15 and T < l[1] - .4) else 1.0) # a música abre espaço para a fala
	queue_redraw(); frente.queue_redraw()
	if T >= FIM: _sai(true)
func _sai(inteira := false) -> void:
	if saiu: return
	saiu = true; set_meta("inteira", inteira); pronto.emit()
func _input(e: InputEvent) -> void:
	if saiu or T < .3: return
	var ja: bool = e is InputEventJoypadButton and e.pressed or e is InputEventKey and e.pressed and not e.echo and e.keycode in [KEY_ENTER, KEY_KP_ENTER, KEY_ESCAPE, KEY_SPACE]
	var toc: bool = (e is InputEventScreenTouch or e is InputEventMouseButton) and e.pressed and not e.is_echo() or e is InputEventKey and e.pressed and not e.echo
	if ja or toc and toque > 0 and toque < 2.75: get_viewport().set_input_as_handled(); Som.toca("confirma"); _sai()
	elif toc: toque = 3.0; get_viewport().set_input_as_handled()
# ---- desenho
func _bat() -> float: return pow(1.0 - fposmod(T - .36, .4) / .4, 2.5)
func _draw() -> void:
	if T < FILME: _rafiux(W, H, T, FILME)
	elif titulo == null: draw_rect(Rect2(0, 0, W, H), Color.BLACK)
func _frente() -> void: # por cima do filme e do título
	var ci := frente
	if T > FILME and T < FILME + .35: ci.draw_rect(Rect2(0, 0, W, H), Color(.05, .03, .13, 1 - (T - FILME) / .35))
	if T >= TIT:
		var u := T - TIT; if u < .7: ci.draw_rect(Rect2(0, 0, W, H), Color(1, .98, .9, clampf(1 - u / .7, 0, 1)))
		var c := Vector2(W * .5, 300); for a in 3: var z := (u - a * .16) / .9; if z > 0 and z < 1: ci.draw_arc(c, 80 + z * W * .6, 0, TAU, 80, Color(1, .92, .5, .8 * (1 - z)), 26 * (1 - z) + 1)
		if u < 3.4: for k in 40: var an := k * 2.399; var v := 260.0 + k * 53 % 330; var g := minf(1, u * 1.1); Dados.ic(ci, "estrela", c + Vector2(cos(an) * v * (1 - pow(1 - g, 3)) * 1.25, sin(an) * v * (1 - pow(1 - g, 3)) * .8 + 120 * u * u), (30 - k % 4 * 5) * clampf(1.25 - u * .38, 0, 1), Color(1, 1, 1, clampf(3.2 - u, 0, 1)))
	if toque > 0: Dados.txt(ci, Vector2(W * .5, H - 26), "Toque de novo para pular", 20, Color(1, 1, 1, minf(1, toque)), 1, 8)
	else:
		for l in LEG: if T >= l[0] and T < l[1]: Dados.txt(ci, Vector2(W * .5, H - 30), l[2], Dados.cabe(l[2], 25, W - 60), Color(Color("ffeb73") if l[3] else Color.WHITE, minf(1, minf(T - l[0], l[1] - T) * 6)), 1, 9)
		if T > 1 and T < 5: Dados.txt(ci, Vector2(W - 24, H - 20), "Toque duas vezes para pular" if DisplayServer.is_touchscreen_available() else "START ou ENTER para pular", 14, Color(1, 1, 1, .55 * minf(1, minf(T - 1, 5 - T))), 2, 4)
## o Rafiux desce, pisca para a câmera e as letras batem uma por batida
func _rafiux(W: float, H: float, u: float, dur: float) -> void:
	var c := Vector2(W * .5, H * .36); draw_rect(Rect2(0, 0, W, H), Color("0d0820")); var ac := clampf(u - .7, 0, 1)
	for k in 14: var y := H * .62 + pow(k / 13.0, 2.2) * H * .4; draw_line(Vector2(0, y), Vector2(W, y), Color(.62, .25, 1, .34 * ac), 2)
	for k in range(-14, 15): draw_line(Vector2(W * .5 + k * 34, H * .62), Vector2(W * .5 + (k + fposmod(u * .25, 1.0) * 0) * 190, H), Color(.62, .25, 1, .26 * ac), 2)
	for k in 40: var v := fposmod(u * .10 * (1 + k % 3) + k * .137, 1.0); draw_rect(Rect2(fposmod(k * 131.7, W), H * (1 - v), 3, 3), Color([Color("ff7a1a"), Color("30e0ff"), Color("b050ff")][k % 3], .6 * sin(v * PI) * ac))
	var m := Dados.textura("ui/raf_pisca" if u > 3.7 and u < 4.75 else "ui/raf_rosto"); var e := minf(1, u / .76); var s := H * .56 * (1 + pow(1 - e, 3) * 2.4) * (1 + _bat() * .03 * ac); var r := Rect2(c - Vector2(s, s) * .5, Vector2(s, s))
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
