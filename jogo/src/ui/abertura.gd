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
	if T >= TIT and titulo == null: titulo = load("res://cenas/ui/tela_titulo.tscn").instantiate(); add_child(titulo); move_child(titulo, 1); titulo.set_process_input(false); titulo.get_node("Start").modulate.a = 0.0; titulo.abertura = true; titulo.pronto.connect(func(): set_meta("menu", true); _sai(true)); filme.visible = false; filme.stop()
	Som.abaixa(.42 if LEG.any(func(l): return T >= l[0] - .15 and T < l[1] - .4) else 1.0) # a música abre espaço para a fala
	queue_redraw(); frente.queue_redraw()
	if T >= FIM and not (titulo and titulo.foi): _sai(true)
func _sai(inteira := false) -> void:
	if saiu: return
	saiu = true; set_meta("inteira", inteira); pronto.emit()
func _input(e: InputEvent) -> void:
	if saiu or T < .3: return
	var ja: bool = e is InputEventJoypadButton and e.pressed or e is InputEventKey and e.pressed and not e.echo and e.keycode in [KEY_ENTER, KEY_KP_ENTER, KEY_ESCAPE, KEY_SPACE]
	var toc: bool = (e is InputEventScreenTouch or e is InputEventMouseButton) and e.pressed and not e.is_echo() or e is InputEventKey and e.pressed and not e.echo
	if titulo: # o título já está na tela: qualquer aperto vale como START e vai direto ao menu
		if e is InputEventJoypadButton and e.pressed or toc: get_viewport().set_input_as_handled(); titulo.aperta()
		return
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
		for l in LEG: if T >= l[0] and T < l[1] and T < TIT: Dados.txt(ci, Vector2(W * .5, H - 30), l[2], Dados.cabe(l[2], 25, W - 60), Color(Color("ffeb73") if l[3] else Color.WHITE, minf(1, minf(T - l[0], l[1] - T) * 6)), 1, 9)
		if T > 1 and T < 5: Dados.txt(ci, Vector2(W - 24, H - 20), "Toque duas vezes para pular" if DisplayServer.is_touchscreen_available() else "START ou ENTER para pular", 14, Color(1, 1, 1, .55 * minf(1, minf(T - 1, 5 - T))), 2, 4)
static func _ac(v: float) -> float: return fposmod(sin(v * 12.9898) * 43758.5453, 1.0)
## o Rafiux desce, pisca para a câmera e as letras batem uma por batida
func _rafiux(W: float, H: float, u: float, dur: float) -> void:
	var hz := H * .625; var c := Vector2(W * .5, H * .36); draw_rect(Rect2(0, 0, W, H), Color("0d0820")); var ac := clampf(u - .7, 0, 1); var px := H / 270.0
	for k in 12: draw_rect(Rect2(0, hz * k / 12, W, hz / 12 + 1), Color("0d0820").lerp(Color("4a1466"), pow(k / 11.0, 2.0) * ac)) # céu em faixas
	for k in 70: var ex := _ac(k * 3.1) * W; var ey := _ac(k * 7.7 + 2) * hz * .8; draw_rect(Rect2((Vector2(ex, ey) / px).floor() * px, Vector2(px, px) * (2 if k % 9 == 0 else 1)), Color(1, .92, 1, (.35 + .5 * absf(sin(u * 2 + k))) * ac))
	# sol listrado, em pixels grandes, que sobe do horizonte
	var sr := H * .31; var sy := hz - H * .20 + (1 - ac) * (1 - ac) * H * .5; var ps := px * 2; var y0 := sy - sr
	while y0 < minf(sy + sr, hz):
		var v := (y0 - sy + sr) / (2 * sr); var lx := sqrt(maxf(0, sr * sr - pow(y0 + ps * .5 - sy, 2))); lx = roundf(lx / ps) * ps
		var falha := v > .42 and fposmod((y0 - sy) / ps - u * 2.2, 5.0) < (v - .38) * 4.6
		if not falha: draw_rect(Rect2(W * .5 - lx, y0, lx * 2, minf(ps, hz - y0) + .5), Color("ffd45e").lerp(Color("ff3d8b"), clampf(v * 1.35, 0, 1)) * Color(1, 1, 1, ac * (.82 + .18 * _bat())))
		y0 += ps
	for k in 26: var bh := (.05 + .10 * _ac(k * 5.3)) * H; var bw := W / 26.0; if absf(k - 12.5) > 5.5: draw_rect(Rect2(k * bw, hz - bh * ac, bw + 1, bh * ac), Color("1a0b34")); for j in 5: if _ac(k * 13 + j) > .4: draw_rect(Rect2(k * bw + (.2 + .5 * _ac(k + j * 3.0)) * bw, hz - bh * ac + (j + 1) * 5 * px, 2 * px, 2 * px), Color([Color("ff7a1a"), Color("30e0ff"), Color("ffd45e")][(k + j) % 3], .8 * ac))
	draw_rect(Rect2(0, hz, W, H - hz), Color("120729"))
	for k in 14: var y := hz + pow((k + fposmod(u * .9, 1.0)) / 14.0, 2.2) * (H - hz); draw_line(Vector2(0, y), Vector2(W, y), Color(.72, .3, 1, .42 * ac), 2)
	for k in range(-14, 15): draw_line(Vector2(W * .5 + k * 34, hz), Vector2(W * .5 + k * 190, H), Color(.72, .3, 1, .30 * ac), 2)
	for k in 40: var v := fposmod(u * .10 * (1 + k % 3) + k * .137, 1.0); draw_rect(Rect2(fposmod(k * 131.7, W), H * (1 - v), 3, 3), Color([Color("ff7a1a"), Color("30e0ff"), Color("b050ff")][k % 3], .6 * sin(v * PI) * ac))
	# o Rafiux levanta por trás do horizonte: aba baixa, olha, tira a cartola, cumprimenta, põe de volta, aponta e cruza os braços
	var m := Dados.textura("ui/raf_novo"); var n := 0; var desde := 0.0
	for z in [[1.0, 1], [1.45, 2], [1.96, 3], [2.16, 4], [2.96, 3], [3.10, 5], [3.42, 2], [3.76, 6], [4.96, 7]]: if u >= z[0]: n = z[1]; desde = z[0]
	var sobe := 1 - pow(1 - clampf((u - .15) / .6, 0, 1), 3); var pop := exp(-(u - desde) * 11) * sin((u - desde) * 26) * .045 if desde > 0 else 0.0; var ek0 := H * .60 / 416.0
	var tam := Vector2(400 * (1 - pop), 416 * (1 + pop + sin(u * 2.6) * .006)) * ek0; var r := Rect2(W * .5 - tam.x * .5, hz - tam.y * sobe, tam.x, tam.y); var vis := sobe
	if u < 1.0 or u > dur - .7: # falha de sinal: fatias deslocadas
		var fo := (1 - u) if u < 1 else (u - dur + .7) * 1.4
		for z in 16: if (z + 1) / 16.0 <= vis + .001: var dx := sin(z * 7.7 + int(u * 30) * 3.1) * 90 * fo; draw_texture_rect_region(m, Rect2(r.position + Vector2(dx, tam.y * z / 16), Vector2(tam.x, tam.y / 16 + .5)), Rect2(n * 400, z * 26, 400, 26))
	else: draw_texture_rect_region(m, r, Rect2(n * 400, 0, 400, 416))
	draw_rect(Rect2(0, hz - 1, W, 3), Color(1, .55, .9, .9 * ac))
	if u > .7 and u < 1.0: draw_circle(c, (u - .7) * 1500, Color(1, 1, 1, .5 * (1 - (u - .7) / .3)))
	if u > 3.76 and u < 4.3: var v := (u - 3.76) / .54; for k in 4: var an := k * PI / 2 + .3; var o := Vector2(W * .5 - tam.x * .02, hz - tam.y * .66); draw_line(o + Vector2(cos(an), sin(an)) * 14 * px * v, o + Vector2(cos(an), sin(an)) * 24 * px * v, Color(1, 1, .8, 1 - v), 2 * px) # brilho da piscada
	var L := Dados.textura("ui/raf_letras"); var lh := L.get_height(); var lw := L.get_width() / 6.0; var ek := H * .27 / lh; var lar: Array = [.58, .62, .55, .30, .60, .62]; var tot := 0.0; for z in lar: tot += z * lw * ek * .86
	var x := W * .5 - tot * .5
	for z in 6:
		var w: float = lar[z] * lw * ek * .86; var t0 := 1.16 + z * .4; var v := u - t0
		if v > 0: var g := 1 + pow(maxf(0, 1 - v * 7), 2) * 1.8; var al := minf(1, v * 9) * clampf((dur - u) * 2.2, 0, 1); var sz := Vector2(lw, lh) * ek * g; draw_texture_rect_region(L, Rect2(Vector2(x + w * .5, H * .74) - sz * .5, sz), Rect2(z * lw, 0, lw, lh), Color(1, 1, 1, al)); if v < .2: draw_circle(Vector2(x + w * .5, H * .74), v * 420, Color(1, .8, .4, .35 * (1 - v / .2)))
		x += w
	if u > 3.7: var v := (u - 3.7) * 1.3; if v < 1: var bx := W * (.2 + v * .6); draw_colored_polygon(PackedVector2Array([Vector2(bx, H * .86), Vector2(bx + 26, H * .86), Vector2(bx + 70, H * .62), Vector2(bx + 44, H * .62)]), Color(1, 1, 1, .30 * sin(v * PI)))
	if u > 3.6: Dados.txt(self, Vector2(W * .5, H * .95), "A P R E S E N T A", 22, Color(.75, .9, 1, minf(1, (u - 3.6) * 2) * clampf((dur - u) * 2.2, 0, 1)), 1, 6)
