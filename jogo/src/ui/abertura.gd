class_name Abertura extends Control
## Logo da RAFIUX e desenho animado de abertura. Quadros próprios (fundos/ab_*.fundo), cenário em camadas e efeitos (som/ab_*.ogg),
## tudo no relógio da música "pixel" (150 por minuto: 1 batida = 0,4 s, 1 compasso = 1,6 s, entrada forte em 12,76 s).
## Pula na hora com Start, Enter, Esc, espaço ou qualquer botão do controle; na tela, com dois toques.
signal pronto
const B := .4; const D := 12.76; const FIM := 54.6
const ARTE := {"encosta": [0, 13.4], "marcha": [0, 19.6], "selfie": [0, 22.6], "ave": [0, 40.2], "celular": [0, 41], "susto": [0, 44.8], "corre": [0, 38], "escorrega": [12, 31.4], "pecas": [0, 44], "penhasco": [20, 44.8], "mao": [25, 44.8], "heroi": [30, 49.8]}
const MUNDO := [[1, 13.0, 24.5], [2, 24.5, 27.4], [3, 27.4, 30.6], [4, 30.6, 33.0], [7, 33.0, 36.0]] # mundo, entra, sai (a emenda passa no meio da tela)
const SOM := [[6.0, "ab_nuvem"], [6.6, "ab_vento"], [7.56, "ab_letra"], [8.36, "ab_letra"], [8.8, "pula"], [9.16, "pousa"], [10.0, "ab_tim"], [10.95, "ab_range"], [11.5, "ab_escapa"], [11.75, "ab_vup"], [12.2, "ab_queda"], [12.76, "ab_estrondo"],
	[14.36, "ab_estalo"], [15.16, "ab_estalo"], [15.96, "ab_estalo"], [16.76, "ab_estalo"], [17.56, "ab_estalo"], [18.36, "ab_estalo"], [18.0, "ab_vento"], [20.4, "ab_pio"], [21.16, "ab_foto"], [21.9, "ab_rouba"], [22.36, "ab_pio"],
	[22.76, "ab_corre"], [24.36, "ab_vup"], [24.36, "ab_corre"], [25.16, "mola"], [25.96, "ab_corre"], [26.36, "mola"], [27.3, "ab_vup"], [27.56, "ab_desliza"], [28.76, "ab_pio"], [29.56, "ab_uoou"], [30.5, "ab_vup"], [30.76, "ab_corre"], [31.16, "ab_trovao"], [32.36, "ab_corre"],
	[32.9, "ab_vup"], [33.2, "ab_cristal"], [33.56, "mola"], [33.96, "ab_corre"], [34.4, "ab_cristal"], [34.76, "ab_vup"], [35.96, "ab_queda"], [36.42, "ab_tum"], [36.5, "ab_corre"], [37.56, "ab_vibra"], [38.16, "ab_vibra"], [38.56, "ab_misterio"], [38.76, "ab_vibra"], [39.16, "ab_mao"], [39.3, "ab_fuga"], [39.62, "ab_susto"],
	[41.2, "ab_vup"], [42.36, "ab_vup"], [42.6, "ab_engole"], [43.76, "ab_trovao"], [43.8, "ab_mao"], [44.96, "ab_soco"], [45.76, "ab_soco"], [46.86, "ab_tim"], [48.1, "ab_carrega"], [48.42, "pula"], [49.56, "ab_titulo"], [51.16, "ab_cristal"]]
## falas do Ricky na abertura
const VOZ := [[10.95, "Opa, opa! Tô caindooooo!"], [19.45, "Selfie!"], [22.35, "Ei! Volta aquiiiii!"], [42.3, "O quêêêêê?!"], [46.1, "Agora é pessoal!"], [50.3, "Ricky World!"]]
var nv := 0; var leg := ""; var leg_t := 0.0
var T := 0.0; var saiu := false; var tx := {}; var ped := {}; var md := {}; var ns := 0; var W := 960.0; var H := 540.0; var base := Transform2D.IDENTITY; var titulo: Control; var frente: Control; var toque := 0.0; var veu := 0.0
func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT); mouse_filter = MOUSE_FILTER_STOP; texture_filter = TEXTURE_FILTER_NEAREST; md = JSON.parse_string(FileAccess.get_file_as_string("res://fases/abertura.json"))
	Som.musica("pixel", .05); Som.abaixa(1.0); if T > 0 and Som.mus.stream: Som.mus.seek(T)
	while ns < SOM.size() and SOM[ns][0] < T: ns += 1
	while nv < VOZ.size() and VOZ[nv][0] < T: nv += 1
	frente = Control.new(); frente.set_anchors_and_offsets_preset(PRESET_FULL_RECT); frente.mouse_filter = MOUSE_FILTER_IGNORE; frente.z_index = 5; add_child(frente); frente.draw.connect(_frente); grab_focus.call_deferred(); focus_mode = FOCUS_ALL
# ---- pinturas: entram em segundo plano pouco antes de usar e saem logo depois
func _pede(n: String, arq: String) -> void:
	if tx.has(n) or ped.has(n): return
	var d := {"im": Image.new()}; ped[n] = d; d.id = WorkerThreadPool.add_task(func(): d.im.load_webp_from_buffer(FileAccess.get_file_as_bytes("res://fundos/%s.fundo" % arq)))
func _chega(n: String) -> void: WorkerThreadPool.wait_for_task_completion(ped[n].id); tx[n] = ImageTexture.create_from_image(ped[n].im); ped.erase(n)
func _arte() -> void:
	for n in ped.keys(): if WorkerThreadPool.is_task_completed(ped[n].id): _chega(n); return
	if ped.size() < 2:
		for n in ARTE:
			if T >= ARTE[n][0] and T < ARTE[n][1] and not tx.has(n) and not ped.has(n): _pede(n, "ab_" + n); return
		for m in MUNDO: if T >= m[1] - 9 and T < m[2] + 1.5 and not tx.has("m%d" % m[0]) and not ped.has("m%d" % m[0]): _pede("m%d" % m[0], "%d_a" % m[0]); return
	for n in ARTE: if T > ARTE[n][1] and tx.has(n): tx.erase(n); return
	for m in MUNDO: if T > m[2] + 1.5 and tx.has("m%d" % m[0]): tx.erase("m%d" % m[0]); return
func _t(n: String) -> Texture2D:
	if not tx.has(n):
		if not ped.has(n): _pede(n, ("ab_" + n) if ARTE.has(n) else n.substr(1) + "_a")
		_chega(n)
	return tx[n]
func _exit_tree() -> void:
	for n in ped: WorkerThreadPool.wait_for_task_completion(ped[n].id)
	Som.na_agua = false; Som.abaixa(1.0); if not get_meta("inteira", false): Som.cala()
# ---- relógio, sons e pulo
func _process(d: float) -> void:
	if saiu: return
	T += d; toque = maxf(0, toque - d); W = size.x; H = size.y
	if not Som.mudo and Som.mus.playing and Som.atual == "pixel": var p: float = Som.mus.get_playback_position() + AudioServer.get_time_since_last_mix() - AudioServer.get_output_latency(); if absf(p - T) > .05: T = p if absf(p - T) > .5 else lerpf(T, p, .25)
	while ns < SOM.size() and T >= SOM[ns][0]:
		if T - SOM[ns][0] < .3: Som.toca(SOM[ns][1])
		ns += 1
	leg_t = maxf(0, leg_t - d)
	while nv < VOZ.size() and T >= VOZ[nv][0]:
		if T - VOZ[nv][0] < .3: leg = VOZ[nv][1]; leg_t = maxf(1.3, Som.voz("ricky", leg) + .25)
		nv += 1
	var quieto := T > 36.3 and T < 44.7; Som.na_agua = quieto; Som.abaixa(.34 if quieto else 1.0)
	if T >= 49.5 and titulo == null: titulo = load("res://cenas/ui/tela_titulo.tscn").instantiate(); add_child(titulo); move_child(titulo, 0); titulo.set_process_input(false); titulo.get_node("Start").modulate.a = 0.0; titulo.abertura = true
	_arte(); queue_redraw(); frente.queue_redraw()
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
# ---- utilidades de desenho
func _bat() -> float: return pow(1.0 - fposmod(T - .36, B) / B, 2.5)
func _s(a: float, b: float) -> float: return smoothstep(a, b, T)
func _m(p := Vector2.ZERO, rot := 0.0, esc := Vector2.ONE) -> void: draw_set_transform_matrix(base * Transform2D(rot, esc, 0, p))
## quadro q da tira n com o pé em p
func ab(n: String, q: int, p: Vector2, e := .75, rot := 0.0, sq := Vector2.ONE, c := Color.WHITE) -> void:
	var a: Array = md[n]; q = clampi(q, 0, int(a[1]) - 1); _m(p, rot, sq * e); draw_texture_rect_region(_t(n), Rect2(-a[4], -a[5], a[2], a[3]), Rect2(q % int(a[0]) * a[2], q / int(a[0]) * a[3], a[2], a[3]), c); _m()
func sombra(p: Vector2, r: float, al := .32) -> void: _m(p, 0, Vector2(1, .22)); draw_circle(Vector2.ZERO, r, Color(0, 0, 0, al)); _m()
func peca(i: int, p: Vector2, e: float, c := Color.WHITE, esp := false) -> void: var r: Array = md.pecas[i]; _m(p, 0, Vector2(-e if esp else e, e)); draw_texture_rect_region(_t("pecas"), Rect2(-r[2] * .5, -r[3], r[2], r[3]), Rect2(r[0], r[1], r[2], r[3]), c); _m()
func poeira(p: Vector2, u: float, n := 9, f := 1.0, c := Color("f6ead0")) -> void:
	if u <= 0 or u >= 1: return
	for k in n: var an := -PI * (k + .5) / n; var v := (70.0 + k * 37 % 60) * f; draw_circle(p + Vector2(cos(an) * v * 1.6, sin(an) * v * .7) * sqrt(u), (26 - k % 3 * 6) * f * (1 - u * .75), Color(c, .85 * (1 - u)))
func risca(al: float, vel := 1500.0) -> void:
	for k in 22: var x := W * 1.3 - fposmod(T * vel * (1 + k % 4 * .2) + k * 331.0, W * 1.6); var y := fposmod(k * 83.7, H); draw_rect(Rect2(x, y, 150 + k % 3 * 70, 2 + k % 2 * 2), Color(1, 1, 1, al * (.5 + k % 3 * .25)))
func estrelinhas(p: Vector2, u: float, n := 10, r := 170.0) -> void:
	if u <= 0 or u >= 1: return
	for k in n: var an := k * TAU / n + .4; Dados.ic(self, "estrela", p + Vector2(cos(an), sin(an)) * r * (1 - pow(1 - u, 3)) + Vector2(0, 90 * u * u), 30 * (1 - u) + 6)
func raios(c1: Color, c2: Color, p: Vector2, g := .35) -> void:
	draw_rect(Rect2(0, 0, W, H), c1)
	for z in 14: var an := z * TAU / 14 + T * g; draw_colored_polygon(PackedVector2Array([p, p + Vector2(cos(an - .11), sin(an - .11)) * W * 1.3, p + Vector2(cos(an + .11), sin(an + .11)) * W * 1.3]), c2)
# ---- câmera contínua: passeio e perseguição pelos mundos
func _cam(t: float) -> float:
	var a := maxf(0, minf(t, 19.0) - 13.6); var s := 172.0 * a; if t > 18.6: s -= 172.0 * .4 * smoothstep(18.6, 19.0, t) * .5
	var r := maxf(0, t - 22.6); return s + (650.0 * (r - .5 * (1 - exp(-r * 2)))) 
func _mundos(dy: float) -> void:
	var cam := _cam(T); var gy := H - 92 + dy
	for i in MUNDO.size():
		var m: Array = MUNDO[i]; var ini: float = -900.0 if i == 0 else _cam(m[1]) + W * .5; var fim: float = _cam(m[2]) + W * .5 if i < 4 else 1e7; var x0 := ini - cam; var x1 := fim - cam
		if x1 < -260 or x0 > W + 260: continue
		var tf := _t("m%d" % m[0]); var e := maxf(H * 1.10 / 288, W / 512); var dx := clampf(fposmod((cam - ini) * .055, 500), 0, 512 * 2 - W / e); var a0 := maxf(0, x0); var a1 := minf(W, x1 + 260 if i < 4 else W)
		if i > 0 and x0 > -260: # emenda suave atrás da peça da frente
			for k in 10:
				var fx := x0 + k * 26; if fx > -26 and fx < W: draw_texture_rect_region(tf, Rect2(fx, dy - H * .05, 26.5, 288 * e), Rect2((fx / e + dx) * 2, 0, 26.5 / e * 2, 576), Color(1, 1, 1, (k + .5) / 10))
			a0 = maxf(0, x0 + 260)
		if a1 > a0: draw_texture_rect_region(tf, Rect2(a0, dy - H * .05, a1 - a0, 288 * e), Rect2((a0 / e + dx) * 2, 0, (a1 - a0) / e * 2, 576))
	for i in MUNDO.size():
		var m: Array = MUNDO[i]; var ini: float = -900.0 if i == 0 else _cam(m[1]) + W * .5; var fim: float = _cam(m[2]) + W * .5 if i < 4 else 1e7; var x0 := ini - cam; var x1 := fim - cam
		if x1 < -260 or x0 > W + 260: continue
		Palco.piso(self, m[0], x0 if x0 > -1728 else x0 + floorf(-x0 / 1728) * 1728, minf(W, x1), gy, H, 1.5, T); var a: Dictionary = Palco.json[str(m[0])]; var tt := Dados.textura("mundo_%d" % m[0]); var ordem := [0, 5, 4, 2, 1, 6, 3, 7]
		for z in 16:
			var r: Array = a["p%d" % ordem[z % 8]]; var x := (x0 if i > 0 else 120.0 - cam * .72) + 150 + z * 330 + (maxf(0, W * .5 - x0) * .28 if i > 0 else 0.0); var w: float = r[2] * 1.75; var h: float = r[3] * 1.75
			if x > W or x + w < 0 or x + w > x1 - 40: continue
			draw_texture_rect_region(tt, Rect2(x, gy - h + 6, w, h), Rect2(r[0] * 3, r[1] * 3, r[2] * 3, r[3] * 3))
		if m[0] == 4:
			var c0 := Color(.05, .02, .16, 0); var c1 := Color(.05, .02, .16, .34); var xm := x0 + 260; var xf := minf(W, x1)
			draw_polygon(PackedVector2Array([Vector2(x0, 0), Vector2(xm, 0), Vector2(xm, H), Vector2(x0, H)]), PackedColorArray([c0, c1, c1, c0]))
			if xf > xm: draw_rect(Rect2(xm, 0, xf - xm, H), c1)
func _pecas() -> void: # colada à lente: esconde a emenda
	var cam := _cam(T)
	for i in range(1, 5): var x: float = _cam(MUNDO[i][1]) + W * .5 - cam + 60 + (_cam(MUNDO[i][1]) - cam) * .35; if x > -500 and x < W + 500: peca(i, Vector2(x, H + 46), H / 528 * 1.32)
	var xa := W * 1.25 - (T - 14.6) * 560; if T > 14 and xa > -400: peca(0, Vector2(xa, H + 40), H / 528 * 1.30)
# ---- cenas
func _draw() -> void:
	base = Transform2D.IDENTITY
	if T < 5.9: _rafiux(W, H, T, 5.9); return
	if T < 12.76: _ceu()
	elif T < 35.16: _passeio()
	elif T < 44.76: _penhasco()
	elif T < 49.56: _heroi()
func _ceu() -> void:
	var u := T - 5.9; var v := _s(12.25, 12.78); var sob := v * H * 1.5; var tr := Vector2(sin(T * 95), cos(T * 83)) * 9 * maxf(pow(maxf(0, 1 - absf(T - 7.62) * 5), 2) if T > 7.56 else 0.0, pow(maxf(0, 1 - (T - 8.36) * 5), 2) if T > 8.36 else 0.0)
	draw_polygon(PackedVector2Array([Vector2(0, 0), Vector2(W, 0), Vector2(W, H), Vector2(0, H)]), PackedColorArray([Color("1b6fd8").lerp(Color("5eaeee"), minf(1, v * 5)), Color("1b6fd8").lerp(Color("5eaeee"), minf(1, v * 5)), Color("7fd0ff").lerp(Color("5eaeee"), minf(1, v * 5)), Color("7fd0ff").lerp(Color("5eaeee"), minf(1, v * 5))]))
	for z in 10: var an := .25 + z * .32 + sin(T * .3) * .05; draw_colored_polygon(PackedVector2Array([Vector2(W * .85, -90), Vector2(W * .85, -90) + Vector2(cos(an + .8), sin(an + .8)) * W * 1.5, Vector2(W * .85, -90) + Vector2(cos(an + .93), sin(an + .93)) * W * 1.5]), Color(1, .97, .75, .10 * (1 - minf(1, v * 4))))
	draw_circle(Vector2(W * .85, -20 - sob), 120, Color(1, .95, .62, .5)); draw_circle(Vector2(W * .85, -20 - sob), 84, Color(1, .98, .85))
	if v > 0: _mundos((1 - v) * H * 1.5)
	for k in 9: var pf := .35 + (k % 3) * .25; peca(5, Vector2(fposmod(k * 217.0 - T * 16 * pf, W + 420) - 210, H * (.25 + fposmod(k * .37, .75)) + sin(T * .8 + k) * 5 - sob * (1 + pf)), .28 + pf * .42, Color(1, 1, 1, .55 + pf * .4), k % 2 == 1)
	var cx := W * .5 - 105; var cy := H * .5; var lw := 520.0; var chao := cy + 155
	# letreiro: cada palavra cai na sua batida; no escorregão ele tomba e despenca
	var cai := maxf(0, T - 11.66); var rot := sin(T * 26) * .012 * _s(10.95, 11.3) - minf(1.1, cai * cai * 2.2) - .05 * _s(11.1, 11.6); var off := Vector2(-60 * cai, 1500 * cai * cai) + tr
	var lg := Dados.textura("ui/logo"); var ts := lg.get_size(); var q := lw / ts.x; var P1 := [[0, 0], [936, 0], [936, 60], [800, 105], [735, 160], [715, 180], [300, 183], [215, 200], [125, 212], [80, 160], [0, 150]]; var P2 := [[0, 150], [80, 160], [125, 212], [215, 200], [300, 183], [715, 180], [735, 160], [800, 105], [936, 60], [936, 384], [0, 384]]
	for z in 2:
		var t0: float = 7.56 + z * .8; if T < t0 - .4: continue
		var k := clampf((T - t0 + .4) / .4, 0, 1); var dp := T - t0; var am := exp(-dp * 7) * cos(dp * 24) if dp > 0 else 0.0; var sq := Vector2(1 + am * .13, 1 - am * .16) if dp > 0 else Vector2(.93, 1.12); var pt := PackedVector2Array(); var uv := PackedVector2Array(); var pv := Vector2(468, 212 if z == 0 else 384)
		for a in (P1 if z == 0 else P2): pt.append((Vector2(a[0], a[1]) - pv) * 1.5 * q); uv.append(Vector2(a[0] * 1.5 / ts.x, a[1] * 1.5 / ts.y))
		var pp := (pv - Vector2(468, 192)) * 1.5 * q; pp.y -= (1 - k * k) * H * 1.1; var bm := Transform2D(rot, Vector2(cx - lw * .5, cy + 90) + off) * Transform2D(0, Vector2(lw * .5, -90)); draw_set_transform_matrix(bm * Transform2D(0, sq, 0, pp)); draw_colored_polygon(pt, Color.WHITE, uv, lg)
	_m()
	# Ricky encostado, pisca e perde o apoio
	if T > 8.76:
		var px: float = cx + lw * .475 + (md.encosta[4] - 36) * .75; var u2 := clampf((T - 8.76) / .4, 0, 1); var y := chao + (1 - u2) * 330 - sin(u2 * PI) * 190; var fq := int(remap(T, 9.16, 11.56, 0, 15)) if T < 11.56 else int(remap(T, 11.56, 12.1, 16, 23)); var qd := maxf(0, T - 12.2); var p := Vector2(px, y + 2600 * qd * qd + sob * .0); var lan := T - 9.16; var am := exp(-lan * 8) * cos(lan * 22) if lan > 0 else 0.0
		ab("encosta", fq, p, .75, -.16 * _s(11.7, 12.15), Vector2(1 + am * .10, 1 - am * .12) * Vector2(1 - minf(.2, qd * .6), 1 + minf(.35, qd)))
		if T > 9.96 and T < 10.5: var z := (T - 9.96) / .54; var g := p + Vector2(34, -232); for a in 4: var w := Vector2.from_angle(a * PI / 2 + z) * 26 * sin(z * PI); draw_line(g - w * .1, g + w, Color(1, 1, .8), 5)
		if T > 11.8 and T < 12.3: Dados.txt(self, p + Vector2(10, -330), "?!", 54, Color("ffd23a"), 1, 14)
	# nuvem que serve de palco
	for k in 5: peca(5, Vector2(W * .5 - 330 + k * 165, chao + 122 + (k % 2) * 16 + 10 * exp(-maxf(0, T - 9.16) * 6) * (1 if T > 9.16 else 0) - sob * 1.6), .62, Color.WHITE, k % 2 == 0)
	# cortina de nuvens que se abre
	if u < 2.2: var ab_ := pow(clampf(u / 1.9, 0, 1), 1.7); for k in 14: var l := -1 if k % 2 == 0 else 1; peca(5, Vector2(W * .5 + l * (40 + (k % 3) * 150 + ab_ * (W * .95 + k * 30)), H * (.18 + k * .075) + 120), 1.75, Color.WHITE, k % 3 == 0)
	if u < .5: draw_rect(Rect2(0, 0, W, H), Color(.05, .03, .12, 1 - u * 2))
func _passeio() -> void:
	var im := maxf(0, 1 - (T - D) * 2.2) if T >= D else 0.0; var tr := Vector2(sin(T * 97), cos(T * 81)) * 16 * im * im; base = Transform2D(0, tr); _m(); var fuga := _s(34.5, 35.16)
	_mundos(0); var gy := H - 88; var cam := _cam(T); var rx := W * .36
	# letreiro enterrado no chão, que fica para trás
	var lx := W * .30 - cam; if lx > -420: var lg := Dados.textura("ui/logo"); var am := exp(-(T - D) * 5) * sin((T - D) * 30) * .05; _m(Vector2(lx, gy + 34), -.30 + am); draw_texture_rect(lg, Rect2(-210, -176, 430, 176), false); _m(); for k in 7: draw_circle(Vector2(lx - 190 + k * 64, gy + 26), 24 + k % 3 * 7, Color("5a3a22")); draw_circle(Vector2(lx - 190 + k * 64, gy + 18), 15 + k % 2 * 6, Color("7a5230"))
	poeira(Vector2(W * .36, gy), (T - D) / 1.5, 15, 2.5); if T < 14.0: poeira(Vector2(W * .36, gy - 10), (T - 13.0) / 1.0, 11, 1.9); poeira(Vector2(W * .36, gy - 60), (T - 13.02) / .8, 9, 1.5)
	if T > 12.9 and T < 13.9: for k in 5: var an := T * 5 + k * TAU / 5; Dados.ic(self, "estrela", Vector2(rx + cos(an) * 74, gy - 150 + sin(an) * 18), 26)
	if T < 19.16:
		if T > 13.1:
			var so := clampf((T - 13.1) / .5, 0, 1); sombra(Vector2(rx, gy + 4), 74 * so); var fq := int(fposmod((T - 14.36) / .8, 1.0) * 16) if T > 13.6 else 0; ab("marcha", fq, Vector2(rx, gy), .78, 0, Vector2(1.35 - .35 * so, .12 + .88 * so + sin(so * PI) * .25))
			for k in 6: var t0 := 14.36 + k * .8; var z := (T - t0) / 1.1; if z > 0 and z < 1: _nota(Vector2(rx + 96 + z * 70 + sin(z * 9) * 12, gy - 250 - z * 130), 1 - z, k)
	elif T < 22.0: _selfie(rx, gy)
	else:
		var p := Vector2(rx + fuga * fuga * W * .9, gy); var gelo := T > 27.62 and T < 30.62
		var pulo := 0.0; for a in [25.16, 26.36, 33.56]: var z: float = (T - a) / .72; if z > 0 and z < 1: pulo = sin(z * PI) * 120
		if T < 22.66: sombra(p, 70); ab("susto", int((T - 22.0) * 14), p + Vector2(sin(T * 90) * 4, 0), .78, 0, Vector2(1 - .1 * sin(clampf((T - 22) * 4, 0, 1) * PI), 1 + .14 * sin(clampf((T - 22) * 4, 0, 1) * PI)))
		elif gelo: sombra(p, 100, .22); ab("escorrega", int(T * 18), p + Vector2(sin(T * 5) * 60, -absf(sin(T * 11)) * 10 + 8), .92, sin(T * 7) * .09); for k in 12: var z := fposmod(T * 2.4 + k * .083, 1.0); draw_rect(Rect2(p + Vector2(-90 - z * 260, -8 - sin(z * PI) * (30 + k % 4 * 22)), Vector2(7, 7) * (1.3 - z)), Color(.85, .97, 1, 1 - z))
		else:
			sombra(p, 78 - pulo * .3); ab("corre", int(T * 30) % 24, p - Vector2(0, pulo), .80, -.10 if pulo > 0 else .03)
			for k in 5: var z := fposmod(T * 2.5 + k * .2, 1.0); if pulo <= 0: draw_circle(p + Vector2(-70 - z * 150, -6 - z * 34), 18 * (1 - z), Color(1, .97, .9, .6 * (1 - z)))
		var bp := Vector2(lerpf(rx + 130, W * .74, _s(22.0, 22.7)) + sin(T * 2.6) * 34 + fuga * W * .6, gy - 235 + sin(T * 6.2) * 26 - 60 * sin(clampf((T - 22) * 2, 0, 1) * PI)); ab("ave", int(T * 26) % 16, bp + Vector2(0, 110), .50, .10 + sin(T * 3) * .06)
		if T > 22.36 and fposmod(T - 22.36, 3.2) < .9: Dados.txt(self, bp + Vector2(70, -120), "HI HI!", 26, Color.WHITE, 1, 9)
		risca(.22 * _s(22.7, 23.4) + .5 * fuga)
	if T > 31.16 and T < 31.6: draw_rect(Rect2(0, 0, W, H), Color(.8, .85, 1, .34 * (1 - (T - 31.16) / .44)))
	if T > 33.0: for k in 16: var z := fposmod(T * .8 + k * .21, 1.0); draw_circle(Vector2(fposmod(k * 173.0 - T * 160, W), H * fposmod(k * .31, .8)), 3.5 * sin(z * PI), Color(1, .85, 1, .8))
	_pecas(); base = Transform2D.IDENTITY; _m()
	if fuga > .5: draw_rect(Rect2(0, 0, W, H), Color(1, 1, 1, (fuga - .5) * 1.4))
func _nota(p: Vector2, al: float, k: int) -> void:
	var c := [Color("ffd23a"), Color("6cf0ff"), Color("ff8ac0")][k % 3] as Color; for z in 2: var o := Vector2(3, 3) * (1 - z); var cc := Color(0, 0, 0, al * .6) if z == 0 else Color(c, al); draw_circle(p + o, 9, cc); draw_line(p + o + Vector2(8, 0), p + o + Vector2(8, -34), cc, 5); draw_line(p + o + Vector2(8, -34), p + o + Vector2(24, -26), cc, 6)
func _selfie(rx: float, gy: float) -> void:
	var p := Vector2(rx, gy); var bic := _s(20.36, 20.9)
	# o passarinho espia por trás e faz pose junto
	if T < 21.86: ab("ave", 16 + int(T * 22) % 16, p + Vector2(-150 + bic * 28, -30 - bic * 80 + sin(T * 8) * 6 + (1 - bic) * 420), .46, .06)
	else: var z := (T - 21.86) / .14; ab("ave", 16 + int(T * 30) % 16, p + Vector2(lerpf(-120, 130, z), -110 - 60 * sin(z * PI)), .48, .15)
	sombra(p, 74); var am := exp(-(T - 19.16) * 7) * cos((T - 19.16) * 22); ab("selfie", int(remap(T, 19.3, 21.5, 0, 23)), p, .78, 0, Vector2(1 - am * .06, 1 + am * .08))
	if T > 21.24: # a foto pronta
		var z := T - 21.24; var e := minf(1, z * 7); var c := Vector2(W * .72, H * .40); _m(c, .10 + sin(z * 9) * .03 * exp(-z * 3), Vector2(e, e) * (1 + .25 * exp(-z * 9))); draw_rect(Rect2(-116, -128, 240, 274), Color(0, 0, 0, .35)); draw_rect(Rect2(-124, -136, 240, 274), Color("fffdf4")); draw_texture_rect_region(_t("m1"), Rect2(-110, -122, 212, 200), Rect2(300, 200, 330, 311))
		var a: Array = md.ave; draw_texture_rect_region(_t("ave"), Rect2(-112, -118, 112, 128), Rect2(130, 802 + 10, 290, 270)); a = md.selfie; draw_texture_rect_region(_t("selfie"), Rect2(-58, -96, 160, 174), Rect2(1 * a[2] + 40, 3 * a[3], 215, 234)); Dados.txt(self, Vector2(-4, 116), "eu, lindo", 24, Color("4a3a6a"), 1, 0); _m()
	if T > 21.16: draw_rect(Rect2(0, 0, W, H), Color(1, 1, 1, .55 * maxf(0, 1 - (T - 21.16) / .34)))
## tudo aqui é posicionado na pintura (960 × 540) e a câmera passeia por ela
func _lente(z: float, f: Vector2, tr := Vector2.ZERO) -> void:
	var e := maxf(W / 960, H / 540) * z; var m := Vector2(W, H) * .5 / e; f = Vector2(clampf(f.x, m.x, 960 - m.x), clampf(f.y, m.y, 540 - m.y)); base = Transform2D(0, Vector2(e, e), 0, Vector2(W, H) * .5 - f * e + tr); _m()
func _penhasco() -> void:
	var z := 1.75; var f := Vector2(430, 420); var tr := Vector2.ZERO
	if T < 39.56:
		z = 1.62 + (T - 35.16) * .06 + .55 * _s(37.6, 39.2)
		f = f.lerp(Vector2(470, 370), _s(37, 39))
		if T > 39.16: tr = Vector2(sin(T * 90), cos(T * 77)) * 10
	elif T < 41.16: z = 3.3 + (T - 39.56) * .12; f = Vector2(322, 400); tr = Vector2(sin(T * 101), cos(T * 87)) * 7 * maxf(0, 1 - (T - 39.56) * .9)
	else: var k := _s(41.16, 42.8); z = lerpf(3.4, 1.03, k); f = Vector2(322, 400).lerp(Vector2(520, 270), k); if T > 43.76: tr = Vector2(sin(T * 90), cos(T * 77)) * 9 * maxf(0, 1 - (T - 43.76) * 1.6)
	_lente(z, f, tr); draw_texture_rect(_t("penhasco"), Rect2(0, 0, 960, 540), false); var pu := .5 + .5 * sin(T * 7.85); var tc := Vector2(518, 424)
	for k in 5: draw_circle(Vector2(741, 150), 60 + k * 26 + pu * 10, Color(1, .08, .15, .045 + .05 * _s(43.7, 43.9)))
	for k in 7: var x := fposmod(k * 190.0 + T * (9 + k % 3 * 5), 1200) - 120; peca(5, Vector2(x, 90 + k % 3 * 34), .22, Color(1, .55, .5, .30))
	var esc := .50 * _s(37.5, 39.2) if T < 41.16 else lerpf(.42, .18, _s(41.16, 42.6)); draw_rect(Rect2(0, 0, 960, 540), Color(.10, 0, .05, esc)); if T > 37.5 and T < 42.4: for k in 5: draw_circle(tc - Vector2(0, 40), 40 + k * 34 + pu * 12, Color(1, .1, .2, .07 * _s(37.5, 39)))
	# passarinho: chega cansado, solta o celular, foge
	if T < 40.2:
		var s := _s(35.16, 35.95); var b := Vector2(lerpf(120, 505, s), 380 - 20 * s + sin(T * 7) * 7); if T > 36.3: b += Vector2(70, -26) * _s(36.3, 37.2)
		if T > 39.3: var g := T - 39.3; b += Vector2(900 * g * g + 100 * g, -500 * g * g)
		ab("ave", int(T * (24 if T < 39.2 else 48)) % 16 + (0 if T < 35.96 else 16), b, .30, .05)
	# celular
	if T > 35.96 and T < 39.24:
		var k := clampf((T - 35.96) / .46, 0, 1); var pc := Vector2(500, 352).lerp(tc, k * k); var g := 0.0; if T > 36.42: pc.y -= absf(sin((T - 36.42) * 16)) * 14 * exp(-(T - 36.42) * 7)
		for a in [37.56, 38.16, 38.76]: if T > a and T < a + .42: g = 1.0
		_m(pc + Vector2(sin(T * 120) * 3 * g, -8), k * 6.28 * (1 - k) , Vector2(.24, .24) * (1 + g * .08)); var cl := _t("celular"); draw_texture(cl, Vector2(-186, -80), Color.WHITE.lerp(Color(3.2, .35, .5), g)); _m(); if g > 0: for zz in 4: draw_circle(pc, 16 + zz * 11, Color(1, .1, .2, .13))
	# Ricky
	if T > 36.4:
		var x := lerpf(-40, 322, clampf((T - 36.4) / .95, 0, 1)); var p := Vector2(x, 474); sombra(p, 40)
		if T < 37.35: ab("corre", int(T * 30) % 24, p, .46, .04)
		elif T < 39.3: poeira(p + Vector2(30, 0), (T - 37.35) / .5, 7, .6); ab("susto", 23 - (1 if fposmod(T, 1.3) < .12 else 0), p, .46, 0, Vector2(1, 1 + sin(T * 5) * .008))
		else: var q := int((T - 39.3) * 9) % 7 if T < 41.0 else int(remap(T, 41.0, 43.6, 7, 23)); var pp := clampf((T - 39.3) * 5, 0, 1); ab("susto", q, p + Vector2(sin(T * 80) * 2 * maxf(0, 1 - (T - 39.3) * .6), -34 * sin(pp * PI)), .46, 0, Vector2(1 - .16 * sin(pp * PI), 1 + .24 * sin(pp * PI)))
	# a mão sai da tela e depois leva o celular para o castelo
	if T > 39.16:
		var k := clampf((T - 39.16) / .35, 0, 1); var o := 1 + 1.9 * pow(k - 1, 3) + .9 * pow(k - 1, 2); var p := tc + Vector2(10, -20 + sin(T * 3) * 6); var e := .46 * o; var v := clampf((T - 42.36) / 1.4, 0, 1); v = v * v; p = p.lerp(Vector2(741, 190), v) - Vector2(0, sin(v * PI) * 120); e *= 1 - v * .9; if v < 1: for j in 6: draw_circle(p - Vector2(0, 60 * e), 150 * e * (.4 + j * .16), Color(1, .08, .2, .05)); ab("mao", int(T * 13) % 16, p, e, sin(T * 2) * .05 + v * 5)
	if T > 39.16 and T < 39.6: var q := (T - 39.16) / .44; draw_arc(tc - Vector2(0, 40), 420 * q, 0, TAU, 60, Color(1, .3, .4, 1 - q), 14 * (1 - q) + 1)
	if T > 43.76: var q := (T - 43.76) / 1.0; draw_arc(Vector2(741, 150), 500 * q, 0, TAU, 70, Color(1, .15, .25, maxf(0, 1 - q)), 10); for a in 3: _raio(Vector2(700 + a * 45, 0), Vector2(690 + a * 52, 130), T * 20 + a) if fposmod(T * 9 + a * .4, 1.0) < .55 else null
	for k in 18: var u := fposmod(T * .35 + k * .173, 1.0); draw_circle(Vector2(fposmod(k * 97.0 + T * 30, 960), 540 * (1 - u)), 2.2, Color(1, .4, .3, .7 * sin(u * PI)))
	base = Transform2D.IDENTITY; _m(); if T < 35.5: draw_rect(Rect2(0, 0, W, H), Color(1, 1, 1, .7 * (1 - (T - 35.16) / .34)))
	if T > 39.16: var c := .35 * maxf(0, 1 - (T - 39.16) / .4) + .25 * maxf(0, 1 - absf(T - 43.86) * 4); draw_rect(Rect2(0, 0, W, H), Color(1, .1, .15, c))
func _raio(a: Vector2, b: Vector2, s: float) -> void:
	var p := PackedVector2Array(); for k in 9: p.append(a.lerp(b, k / 8.0) + Vector2(sin(int(s) * 7.3 + k * 4.1) * 16 * (0 if k == 8 else 1), 0))
	draw_polyline(p, Color(1, .2, .3, .6), 7); draw_polyline(p, Color(1, .9, .9), 2.5)
func _heroi() -> void:
	var u := T - 44.76; var c := Vector2(W * .5, H * .52); var sk := 0.0; for a in [44.96, 45.76]: if T > a: sk = maxf(sk, exp(-(T - a) * 9))
	raios(Color("7a1030").lerp(Color("1750c8"), _s(44.9, 46.2)), Color(1, .55, .35, .22).lerp(Color(.5, .85, 1, .26), _s(44.9, 46.2)), c, .5); base = Transform2D(0, Vector2(sin(T * 95), cos(T * 83)) * 14 * sk); _m()
	for a in [44.96, 45.76]: var z: float = (T - a) / .5; if z > 0 and z < 1: draw_arc(c + Vector2(0, 40), 60 + z * 420, 0, TAU, 60, Color(1, .95, .6, 1 - z), 22 * (1 - z) + 1); estrelinhas(c + Vector2(0, 50), z, 9, 300)
	var ent := 1 - pow(1 - clampf(u / .22, 0, 1), 3); var q := int(remap(T, 44.96, 47.9, 0, 15)) if T < 47.9 else (int(remap(T, 47.9, 48.36, 16, 18)) if T < 48.36 else int(remap(T, 48.36, 48.7, 19, 23))); var e := 1.24 + u * .02; var p := Vector2(W * .5 - (1 - ent) * W * .8, H * 1.06)
	var v := clampf((T - 48.36) / 1.15, 0, 1); if v > 0: e = lerpf(1.3, 5.2, v * v * v); p = Vector2(W * .5, lerpf(H * 1.06, H * .5 + 215 * e, smoothstep(0, .35, v)) - sin(minf(1, v * 1.6) * PI) * 46)
	if v > 0: risca(.3, 900)
	ab("heroi", q, p, e, v * v * .10, Vector2(1 + sk * .06, 1 - sk * .07))
	if T > 46.8 and T < 47.4: var z := (T - 46.8) / .6; var g := Vector2(W * .5 + 52, H * 1.06 - 1.27 * 265); for a in 4: var w := Vector2.from_angle(a * PI / 2 + .4 + z * .8) * 80 * sin(z * PI); draw_colored_polygon(PackedVector2Array([g + w, g + w.orthogonal() * .10, g - w.orthogonal() * .10]), Color(1, 1, .92, .95)) if w.length() > 3 else null
	base = Transform2D.IDENTITY; _m(); if T > 49.2: draw_rect(Rect2(0, 0, W, H), Color(1, .97, .82, clampf((T - 49.2) / .34, 0, 1)))
func _frente() -> void: # por cima do título
	var ci := frente
	if T >= 49.5:
		var u := T - 49.56; if u < .6: ci.draw_rect(Rect2(0, 0, W, H), Color(1, .97, .82, clampf(1 - u / .6, 0, 1)))
		var c := Vector2(W * .5, 300); for a in 2: var z := (u - a * .16) / .9; if z > 0 and z < 1: ci.draw_arc(c, 80 + z * W * .6, 0, TAU, 80, Color(1, .92, .5, .8 * (1 - z)), 26 * (1 - z) + 1)
		if u > 0 and u < 3.4: for k in 34: var an := k * 2.399; var v := 260.0 + k * 53 % 330; var g := minf(1, u * 1.1); Dados.ic(ci, "estrela", c + Vector2(cos(an) * v * (1 - pow(1 - g, 3)) * 1.25, sin(an) * v * (1 - pow(1 - g, 3)) * .8 + 120 * u * u), (30 - k % 4 * 5) * clampf(1.25 - u * .38, 0, 1), Color(1, 1, 1, clampf(3.2 - u, 0, 1)))
	if leg_t > 0 and T < 49 and toque <= 0: Dados.txt(ci, Vector2(W * .5, H - 26), leg, 26, Color(1, .92, .45, minf(1, leg_t * 5)), 1, 9)
	if toque > 0: Dados.txt(ci, Vector2(W * .5, H - 26), "Toque de novo para pular", 20, Color(1, 1, 1, minf(1, toque)), 1, 8)
	elif T > 1 and T < 5: Dados.txt(ci, Vector2(W - 24, H - 20), "Toque duas vezes para pular" if DisplayServer.is_touchscreen_available() else "START ou ENTER para pular", 14, Color(1, 1, 1, .55 * minf(1, minf(T - 1, 5 - T))), 2, 4)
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
