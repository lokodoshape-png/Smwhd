extends Control
## Mapa-múndi: cada mundo é um terreno contínuo com estrada, rios e castelo. Tudo vem do save ativo.
## Arte do kit do Ricky, limpa e recolorida: tools/mapas2.py -> fundos/mapa_N.fundo e fases/mapas.json
signal jogar(id: String); signal voltar; signal menu
const G := 2.0; var E := .72; var oy := 50.0; const TP := {"fase": "Fase", "caverna": "Caverna", "forte": "Forte", "casa": "Casa assombrada", "ar": "Fase aérea", "castelo": "Castelo do chefe", "secreta": "Fase secreta", "bonus": "Bônus de moedas"}
var mundo := 0; var no := 1; var pos := Vector2.ZERO; var rota := []; var linha := []; var t := 0.0; var novas := []; var nov_t := 0.0; var info := {}; var dados := {}; var m := {}; var dir := 1; var entrando := false; var cam := 0.0; var solta := 0.0; var arr := false; var arr_x := 0.0; var arr_d := 0.0; var troca_t := 0.0; var troca_s := 0; var av := ""; var av_t := 0.0; var texto: Control; var luz: ColorRect; var painel := ""; var zoom := 0.0; var preso := 0.0; var toque := false
func _ready() -> void:
	set_anchors_preset(PRESET_FULL_RECT); focus_mode = FOCUS_ALL; var o: String = Dados.jog.onde; toque = DisplayServer.is_touchscreen_available()
	if "-" in o: mundo = int(o.split("-")[0]) - 1; no = int(o.split("-")[1])
	for f in JSON.parse_string(FileAccess.get_file_as_string("res://fases/matriz.json")): info[f.id] = f
	_mede(); dados = JSON.parse_string(FileAccess.get_file_as_string("res://fases/mapas.json"))
	luz = ColorRect.new(); luz.set_anchors_preset(PRESET_FULL_RECT); luz.mouse_filter = MOUSE_FILTER_IGNORE; var s := ShaderMaterial.new(); s.shader = load("res://efeitos/tela.gdshader"); luz.material = s; s.set_shader_parameter("foco", .22); s.set_shader_parameter("vinheta", .30); s.set_shader_parameter("brilho", .42); add_child(luz); luz.visible = Dados.aj.visual
	texto = Control.new(); texto.set_anchors_preset(PRESET_FULL_RECT); texto.mouse_filter = MOUSE_FILTER_IGNORE; add_child(texto); texto.draw.connect(_texto); _monta(); pos = _p(no); cam = _alvo(); camy = _alvoy(); grab_focus.call_deferred(); nov_t = 1.8 if not novas.is_empty() else 0.0
func _mede() -> void: var W := size.x if size.x > 10 else get_viewport_rect().size.x; var H := size.y if size.y > 10 else get_viewport_rect().size.y; E = maxf(W / 1672.0, .92); oy = 50.0; camy = _alvoy()
func _monta() -> void:
	m = dados[str(mundo)]; Som.musica("mapa"); var cl: Array = Luz.T[Dados.MUNDOS[mundo][1]]; var s: ShaderMaterial = luz.material; s.set_shader_parameter("clara", Vector3(cl[1].r, cl[1].g, cl[1].b)); s.set_shader_parameter("escura", Vector3(cl[2].r, cl[2].g, cl[2].b)); var esc: float = [.95, .95, .92, .92, .88, .95, .92, .95, .92][mundo]; s.set_shader_parameter("amb", Vector3(esc, esc, esc))
func _p(n: int) -> Vector2: var a: Array = m.nos[str(n)]; return Vector2(a[0] * E, a[1] * E + oy)
func _id(n: int) -> String: return "%d-%d" % [mundo + 1, n]
func _aberta(n: int) -> bool: return Dados.jog.abertas.has(_id(n))
var camy := 0.0; var pulo := 0.0; var pul := false; var pt := 0.0; var pde := Vector2.ZERO
func _alvoy() -> float: return clampf(pos.y - 50 - (size.y - 142) * .55, 0, maxf(0, 940 * E - (size.y - 142)))
func _alvo() -> float: return clampf(pos.x - size.x * .5, 0, maxf(0, 1672 * E - size.x))
func _trilha(a: int, b: int) -> Array:
	for tr in m.trilhas:
		if int(tr.a) == a and int(tr.b) == b: return tr.p.map(func(q): return Vector2(q[0] * E, q[1] * E + oy))
		if int(tr.a) == b and int(tr.b) == a: var r: Array = tr.p.map(func(q): return Vector2(q[0] * E, q[1] * E + oy)); r.reverse(); return r
	return []
func _salta(a: int, b: int) -> bool:
	for tr in m.trilhas: if (int(tr.a) == a and int(tr.b) == b) or (int(tr.a) == b and int(tr.b) == a): return int(tr.j) == 1
	return false
func _viz(n: int) -> Array:
	var r := []
	for a in Dados.ABRE:
		for b in Dados.ABRE[a]:
			if a == n: r.append(b)
			elif b == n: r.append(a)
	for a in Dados.SECRETO:
		if a == n: r.append(Dados.SECRETO[a])
		elif Dados.SECRETO[a] == n: r.append(a)
	return r.filter(func(k): return _aberta(k))
func _process(d: float) -> void:
	t += d; nov_t = maxf(0, nov_t - d); av_t = maxf(0, av_t - d); troca_t = maxf(0, troca_t - d); solta = maxf(0, solta - d); if entrando:
		zoom = minf(1, zoom + d * 3); preso += d
		if preso > 2.5: entrando = false; zoom = 0.0; preso = 0.0 # nunca fica travado entrando
	if not rota.is_empty():
		if linha.is_empty(): linha = _trilha(no, rota[0]); pul = _salta(no, rota[0]); pt = 0.0; pde = pos; if pul: Som.toca("pulo")
		if pul:
			var ate := _p(rota[0]); pt = minf(1, pt + d / clampf(pde.distance_to(ate) / 420.0, .45, 1.1)); pos = pde.lerp(ate, pt); pulo = sin(pt * PI) * (70 + pde.distance_to(ate) * .18); if absf(ate.x - pde.x) > 1: dir = 1 if ate.x > pde.x else -1
			linha = [] if pt >= 1 else linha
			if pt >= 1: pul = false; pulo = 0.0
		var falta := (300.0 if rota.size() > 1 else 250.0) * d
		while falta > 0 and not linha.is_empty() and not pul:
			var a: Vector2 = linha[0]; var g := pos.distance_to(a)
			if absf(a.x - pos.x) > .6: dir = 1 if a.x > pos.x else -1
			if g <= falta: pos = a; falta -= g; linha.pop_front()
			else: pos = pos.move_toward(a, falta); falta = 0
		if linha.is_empty(): no = rota.pop_front(); pos = _p(no); Dados.jog.onde = _id(no); Som.toca("pousa" if rota.is_empty() else "clique")
	if solta <= 0 and not arr: cam = lerpf(cam, _alvo(), 1 - exp(-6 * d)); camy = lerpf(camy, _alvoy(), 1 - exp(-6 * d))
	queue_redraw(); texto.queue_redraw()
func _anda(v: Vector2) -> void:
	if not rota.is_empty() or entrando: return
	solta = 0; var mel := .2; var alvo := -1
	for k in _viz(no):
		var l := _trilha(no, k); var s: float = ((l[mini(5, l.size() - 1)] as Vector2) - _p(no)).normalized().dot(v) * .6 + (_p(k) - _p(no)).normalized().dot(v) * .6
		if s > mel: mel = s; alvo = k
	if alvo > 0: rota = [alvo]; Som.toca("clique"); painel = ""; return
	if v.x > .5 and no == 10: _mundo(mundo + 1, 1)
	elif v.x < -.5 and no == 1: _mundo(mundo - 1, -1)
func _mundo(w: int, s := 0) -> void:
	if w < 0 or w > 8 or entrando or w == mundo: return
	if not Dados.jog.abertas.has("%d-1" % (w + 1)): Som.toca("bloco"); _diz("Vença o castelo do mundo %d para abrir este." % w); return
	troca_s = 1 if w > mundo else -1; mundo = w; no = 1
	if s == -1 and Dados.jog.abertas.has("%d-10" % (w + 1)): no = 10
	rota.clear(); linha.clear(); painel = ""; Dados.jog.onde = _id(no); Som.toca("poder"); _monta(); pos = _p(no); cam = _alvo(); camy = _alvoy(); troca_t = .45
func _entra() -> void:
	if entrando or not rota.is_empty() or not _aberta(no): return
	entrando = true; Som.toca("moeda"); Dados.jog.onde = _id(no); jogar.emit(_id(no))
func _caminho(b: int) -> Array:
	var de := {no: 0}; var f := [no]
	while not f.is_empty():
		var a: int = f.pop_front()
		if a == b: break
		for k in _viz(a): if not de.has(k): de[k] = a; f.append(k)
	if not de.has(b): return []
	var r := []
	while b != no: r.push_front(b); b = de[b]
	return r
func _diz(s: String) -> void: av = s; av_t = 3.0
func diz(s: String) -> void: _diz(s)
# ---- áreas da tela
func _r(n: String) -> Rect2:
	var W := size.x; var H := size.y; var cw := minf(92, (W - 214) / 9.0)
	match n:
		"voltar": return Rect2(8, 6, 92, 38)
		"menu": return Rect2(W - 112, 6, 104, 38)
		"jogar": return Rect2(W - 180, H - 76, 170, 62)
		"esq": return Rect2(6, H * .5 - 60, 44, 64)
		"dir": return Rect2(W - 50, H * .5 - 60, 44, 64)
		"seg": return Rect2(W - 372, H - 118, 180, 28)
	if n.begins_with("c"): return Rect2(12 + int(n.substr(1)) * cw, H - 84, cw - 6, 74)
	return Rect2()
func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.button_index == 1:
		if e.pressed:
			arr = true; arr_x = e.position.x; arr_d = 0.0
		elif arr:
			arr = false
			if arr_d < 14: _clica(e.position)
			else: solta = 2.5
	elif e is InputEventMouseMotion and arr:
		arr_d += e.relative.length(); if arr_d >= 14 and e.position.y < size.y - 90: cam = clampf(cam - e.relative.x, 0, maxf(0, 1672 * E - size.x)); camy = clampf(camy - e.relative.y, 0, maxf(0, 940 * E - (size.y - 142)))
	for a in [["ui_right", Vector2.RIGHT], ["ui_left", Vector2.LEFT], ["ui_up", Vector2.UP], ["ui_down", Vector2.DOWN]]: if e.is_action_pressed(a[0]): _anda(a[1]); accept_event()
	if e.is_action_pressed("ui_accept"): accept_event(); _entra()
	elif e.is_action_pressed("ui_cancel"): accept_event(); _sai()
	elif e is InputEventKey and e.pressed and not e.echo:
		if e.keycode == KEY_X: _painel("seg")
		elif e.keycode == KEY_C: _painel("col")
		elif e.keycode == KEY_O: menu.emit()
		elif e.keycode in [KEY_PAGEDOWN, KEY_E]: _mundo(mundo + 1, 1)
		elif e.keycode in [KEY_PAGEUP, KEY_Q]: _mundo(mundo - 1, -1)
	elif e is InputEventJoypadButton and e.pressed:
		if e.button_index == JOY_BUTTON_X: _painel("seg")
		elif e.button_index == JOY_BUTTON_Y: _painel("col")
		elif e.button_index == JOY_BUTTON_START: menu.emit()
		elif e.button_index == JOY_BUTTON_RIGHT_SHOULDER: _mundo(mundo + 1, 1)
		elif e.button_index == JOY_BUTTON_LEFT_SHOULDER: _mundo(mundo - 1, -1)
func _painel(s: String) -> void: av_t = 0; painel = "" if painel == s else s; Som.toca("clique")
func _sai() -> void:
	if painel != "": painel = ""; Som.toca("bloco"); return
	Som.toca("bloco"); voltar.emit()
func _clica(q: Vector2) -> void:
	if painel != "": painel = ""; return
	if _r("jogar").has_point(q): _entra(); return
	if _r("voltar").has_point(q): _sai(); return
	if _r("menu").has_point(q): menu.emit(); return
	if _r("esq").has_point(q): _mundo(mundo - 1, -1); return
	if _r("dir").has_point(q): _mundo(mundo + 1, 1); return
	if _r("seg").has_point(q): _painel("seg"); return
	for i in 9: if _r("c%d" % i).has_point(q): _mundo(i); return
	if q.y > size.y - 92 or q.y < 50: return
	for k in Dados.TIPO:
		if _p(k).distance_to(q + Vector2(cam, camy) + Vector2(0, 8)) < 44:
			if not _aberta(k):
				if Dados.TIPO[k] != "secreta": Som.toca("bloco"); _diz("Esta fase ainda está bloqueada.")
			elif k == no and rota.is_empty(): _entra()
			elif rota.is_empty(): rota = _caminho(k); solta = 0; Som.toca("clique")
			return
# ---- desenho
func _im(ci: CanvasItem, n: String, c: Vector2, e := .75, cor := Color.WHITE) -> void: var tx := Dados.textura("ui/" + n); var s := tx.get_size() * e; ci.draw_texture_rect(tx, Rect2(c - s * .5, s), false, cor)
func _draw() -> void:
	var H := size.y; var W := size.x; var sx := troca_s * W * pow(troca_t / .45, 2); var z := 1.0 + zoom * zoom * .8; var c0 := Vector2(pos.x - cam, pos.y - camy); draw_rect(Rect2(Vector2.ZERO, size), Color(.05, .04, .14)); draw_set_transform(c0 * (1 - z) + Vector2(sx - cam * z, -camy * z), 0, Vector2(z, z)); var B := Transform2D(0, Vector2(z, z), 0, c0 * (1 - z) + Vector2(sx - cam * z, -camy * z))
	var f := Dados.fundo("mapa_%d" % (mundo + 1)); if f: draw_texture_rect(f, Rect2(0, oy, 1672 * E, 940.5 * E), false)
	Palco.corre(self, "m%d" % (mundo + 1), Vector2(0, oy), E * 1672 / 1024.0, false, 1024, t, cam - 60, cam + W + 60)
	# água viva: brilhos que correm e fios de cachoeira
	var ca: Color = [Color(.85, .97, 1), Color(.85, 1, .97), Color(.92, .98, 1), Color(.7, 1, .7), Color(1, .95, .6), Color(1, 1, 1), Color(.85, 1, 1), Color(.7, .9, 1), Color(.9, .75, 1)][mundo]
	for i in m.agua.size():
		var q: Array = m.agua[i]; var k := sin(t * 1.7 + i * 2.3)
		if k > .1 and q[0] * E > cam - 20 and q[0] * E < cam + W + 20: draw_rect(Rect2(q[0] * E + floorf(sin(t * .6 + i) * 4) * G, q[1] * E + oy, (4 + i % 3 * 3) * G * k, G), Color(ca, .75 * k))
	# passagem secreta aberta: estrelinhas indicam para onde dá para saltar
	for a in Dados.SECRETO:
		if Dados.jog.segredos.has(_id(a)): _pisca(_p(a), _p(Dados.SECRETO[a]))
		if _aberta(Dados.SECRETO[a]) and Dados.jog.feitas.has(_id(Dados.SECRETO[a])): for b in Dados.ABRE[Dados.SECRETO[a]]: if _salta(Dados.SECRETO[a], b): _pisca(_p(Dados.SECRETO[a]), _p(b))
	# sombras de nuvem passeando pelo terreno
	for i in 4: var nx := fposmod(t * (14 + i * 3) + i * 520, 1672 * E + 500) - 250; draw_set_transform_matrix(B * Transform2D(0, Vector2(1, .42), 0, Vector2(nx, oy + (260 + i * 170) * E))); for z2 in 3: draw_circle(Vector2(z2 * 70 - 70, z2 % 2 * 26), 78 - z2 * 8, Color(.02, .02, .12, .09))
	draw_set_transform_matrix(B)
	# fases
	for k in Dados.TIPO:
		var ab := _aberta(k); var tp: String = Dados.TIPO[k]
		if (tp == "secreta" or tp == "bonus" and k == 13) and not ab: continue
		var c := _p(k); var fe: bool = Dados.jog.feitas.has(_id(k)); var n := "no_cinza" if not ab else ("no_roxo" if tp == "secreta" else ("no_verde" if tp == "bonus" else ("no_verm" if fe else "no_azul"))); if tp == "castelo": n = "no_chefe" if ab else "no_chefe_c"
		var nasce := 1.0
		if novas.has(_id(k)) and nov_t > 0: nasce = clampf((1.0 - nov_t) * 2.2, 0, 1); n = "no_cinza" if nasce <= 0 else n; nasce = maxf(.0, nasce); nasce = 1.0 + sin(nasce * PI) * .5
		if ab and not fe: var pu := .5 + .5 * sin(t * 3.4 + k); draw_set_transform_matrix(B * Transform2D(0, Vector2(1, .55), 0, c)); draw_circle(Vector2.ZERO, 34 + pu * 7, Color(1, .92, .45, .22)); draw_circle(Vector2.ZERO, 28 + pu * 4, Color(1, .92, .45, .30)); draw_set_transform_matrix(B)
		_im(self, n, c, E * .72 * nasce); _num(c, _id(k), ab)
		if tp == "castelo" and ab and not fe: _im(self, "coroa", c + Vector2(0, -36 + sin(t * 2.5) * 3), .6)
		var ic: String = {"caverna": "mapa_caverna", "forte": "mapa_forte", "casa": "mapa_casa", "ar": "mapa_ar", "bonus": "moeda", "secreta": "chave"}.get(tp, "")
		if ic != "": Dados.ic(self, ic, c + Vector2(0, -19), 27 if ic != "moeda" else 20, Color.WHITE if ab else Color(.45, .45, .55))
		if ab and fe and not (k == no and rota.is_empty()): var v := int(Dados.jog.joias.get(_id(k), 0)); for g in 3: Dados.ic(self, "estrela", c + Vector2((g - 1) * 15, -30 - (4 if g == 1 else 0) - (14 if ic != "" else 0)), 15, Color.WHITE if (v >> g) & 1 else Color(.10, .08, .18, .55))
		if not ab: _im(self, "i_cadeado", c - Vector2(0, 9), .24)
	# Ricky
	var pd: String = Dados.jog.poder; var pr := pd if pd != "" and Dados.meta.has(pd + "_anda") else "ricky"; var parou := rota.is_empty(); draw_set_transform_matrix(B * Transform2D(0, Vector2(1, .36), 0, pos + Vector2(0, 2))); draw_circle(Vector2.ZERO, 21, Color(0, 0, .08, .42)); draw_set_transform_matrix(B); var q := pos + Vector2(0, 5 - pulo); var qa: Array = Dados.meta[pr + ("_parado" if parou else "_anda")].q[int(t * (3 if parou else 15)) % Dados.meta[pr + ("_parado" if parou else "_anda")].q.size()]; var ka := .40 if not Dados.meta.has("ricky_corre") else .44
	draw_set_transform_matrix(B * Transform2D(0, Vector2(ka * dir, ka), 0, q)); draw_texture_rect_region(Dados.folha.heroi, Rect2(-qa[4], -qa[5], qa[2], qa[3]), Rect2(qa[0], qa[1], qa[2], qa[3])); draw_set_transform_matrix(B)
	# setas: para onde a trilha sai daqui
	if parou and not entrando:
		for k in _viz(no):
			var l := _trilha(no, k); if l.size() < 2: continue
			var v2 := ((l[mini(6, l.size() - 1)] as Vector2) - _p(no)).normalized(); var ce := _p(no) + v2 * (46 + 4 * sin(t * 6)) + Vector2(0, -6); var nn := v2.orthogonal(); var nova: bool = not Dados.jog.feitas.has(_id(k))
			draw_colored_polygon(PackedVector2Array([ce + v2 * 14, ce - v2 * 8 + nn * 13, ce - v2 * 8 - nn * 13]), Color(.10, .05, .16)); draw_colored_polygon(PackedVector2Array([ce + v2 * 10, ce - v2 * 5 + nn * 9, ce - v2 * 5 - nn * 9]), Color(1, .86, .25) if nova else Color(.95, .97, 1))
	_vida_mapa(B)
	draw_set_transform(Vector2.ZERO)
## o mapa vive: bichos passeando, revoada, fumaça, brasas, neve e folhas de cada mundo
func _vida_mapa(B: Transform2D) -> void:
	var w := mundo + 1; var cs: Array = Palco.FOLHA[w]; var Wm := 1672 * E; var Hm := 940 * E
	# moradores: um inimigo do mundo passeia perto de tres fases ainda nao vencidas
	var fam: Array = [["cogumelo", "abelha"], ["escorpiao", "areia"], ["pinguim", "lobo"], ["aranha", "olho"], ["brasa", "caranguejo"], ["raio", "corvo"], ["slime", "morcristal"], ["patrulha", "drone"], ["cavaleiro", "corvo"]][mundo]
	for i in 3:
		var k: int = [3, 6, 9][i]; if Dados.jog.feitas.has(_id(k)): continue
		var fa: String = fam[i % 2] + "_anda"; if not Dados.meta.has(fa): continue
		var u := sin(t * .7 + i * 2); var p := _p(k) + Vector2(54 + u * 22, 16)
		var qa: Array = Dados.meta[fa].q[int(t * 9 + i) % (Dados.meta[fa].q.size() as int)]; var ka: float = Dados.meta[fa].k * .62; draw_set_transform_matrix(B * Transform2D(0, Vector2(ka * (1 if cos(t * .7 + i * 2) > 0 else -1), ka), 0, p)); draw_texture_rect_region(Dados.folha[Dados.meta[fa].folha], Rect2(-qa[4], -qa[5], qa[2], qa[3]), Rect2(qa[0], qa[1], qa[2], qa[3]))
	draw_set_transform_matrix(B)
	# revoada ao longe
	for i in 7:
		var bx := fposmod(t * 58 + i * 34 - absf(i - 3) * 12, Wm + 700) - 350; var by := oy + (90 + mundo * 13 % 60) * E + absf(i - 3) * 13 + sin(t * .7) * 16; var a := sin(t * 9 + i) * 6
		draw_polyline(PackedVector2Array([Vector2(bx - 9, by - a), Vector2(bx, by), Vector2(bx + 9, by - a)]), Color(.08, .06, .16, .85), 2.5)
	# fumaça subindo nos mundos quentes e de máquinas
	if w in [5, 8]: for i in 14: var u := fposmod(t * .16 + i * .37, 1.0); var c := Vector2([870, 1330, 300, 380, 1070][i % 5] if w == 8 else [855, 865, 845, 880, 850][i % 5], [70, 60, 50, 90, 40][i % 5] if w == 8 else 60) * E; draw_circle(Vector2(c.x + u * 70 + sin(t + i) * 8, oy + c.y - u * 90 + 20), 10 + u * 34, Color(.16, .12, .16, .30 * (1 - u)))
	for i in 34:
		var sobe := -1.0 if w in [5, 7] else 1.0; var x := fposmod(i * 197.3 - t * (22 + i % 5 * 8) + sin(t + i) * 26, Wm); var y := oy + fposmod(i * 131.7 + t * (26 + i % 4 * 9) * sobe, Hm); var an := t * (1.2 + i % 3 * .5) + i; var c := Color(cs[i % cs.size()])
		if w in [4, 5, 7]: var b := .5 + .5 * sin(t * 2.2 + i * 1.7); draw_circle(Vector2(x, y), 6, Color(c, .18 * b)); draw_circle(Vector2(x, y), 2.4, Color(c.lightened(.3), b))
		else: draw_set_transform_matrix(B * Transform2D(sin(an), Vector2(1, .35 + .65 * absf(cos(an))), 0, Vector2(x, y))); draw_rect(Rect2(-4, -2.5, 8, 5), c.darkened(.3)); draw_rect(Rect2(-4, -2.5, 6, 3), c)
	draw_set_transform_matrix(B)
func _num(c: Vector2, s: String, ab: bool) -> void: draw_style_box(Estilo.caixa(Color(.09, .06, .10, .95) if ab else Color(.2, .2, .27, .95), Color(.09, .06, .10), 1, 5, 0), Rect2(c + Vector2(-19, 15), Vector2(38, 17))); Dados.txt(self, c + Vector2(0, 28), s, 13, Color.WHITE if ab else Color(.62, .62, .7), 1, 0)
func _pisca(a: Vector2, b: Vector2) -> void: for i in 7: var u := fposmod(t * .28 + i / 7.0, 1.0); var p := a.lerp(b, u) - Vector2(0, sin(u * PI) * (60 + a.distance_to(b) * .16)); Dados.ic(self, "estrela", p, 13 + 5 * sin(t * 5 + i), Color(1, 1, 1, sin(u * PI)))
func _btn(h: Control, r: Rect2, s: String, ouro := false, tam := 17) -> void: h.draw_style_box(Estilo.caixa(Estilo.OURO, Color("fff3b8"), 4, 10, 6) if ouro else Estilo.caixa(Color("23307c"), Color("8fb0ff"), 3, 9, 4), r); Dados.txt(h, r.get_center() + Vector2(0, tam * .36), s, tam, Estilo.ESCURO if ouro else Color.WHITE, 1, 0 if ouro else 5)
func _tri(c: Vector2, s: int, k: float) -> PackedVector2Array: return PackedVector2Array([c + Vector2(s * 15, 0) * k, c + Vector2(-s * 11, -21) * k, c + Vector2(-s * 11, 21) * k])
func _seta(h: Control, r: Rect2, s: int, on: bool) -> void:
	var c := r.get_center(); h.draw_colored_polygon(_tri(c, s, 1.32), Color(.06, .04, .12, .95)); h.draw_colored_polygon(_tri(c, s, 1.0), Color(1, .84, .2) if on else Color(.42, .42, .55)); h.draw_colored_polygon(_tri(c, s, .55), Color(1, .95, .6) if on else Color(.5, .5, .62))
func _texto() -> void:
	var h := texto; var W := size.x; var H := size.y; var id := _id(no); var i: Dictionary = info.get(id, {}); var j: Dictionary = Dados.jog
	h.draw_rect(Rect2(0, 0, W, 50), Color(.10, .07, .22, .97)); h.draw_rect(Rect2(0, 47, W, 4), Color(.30, .17, .08)); h.draw_rect(Rect2(0, 47, W, 2), Color(.95, .72, .30))
	_btn(h, _r("voltar"), "Voltar", false, 16); _btn(h, _r("menu"), "Opções", false, 16); var lg := Dados.textura("ui/logo_m"); var lh := 56.0; h.draw_texture_rect(lg, Rect2(108, 0, lh * lg.get_width() / lg.get_height(), lh), false)
	var nj := 0; for k in j.joias: var v := int(j.joias[k]); nj += (v & 1) + ((v >> 1) & 1) + ((v >> 2) & 1)
	var fe := 0; for k in Dados.TIPO: fe += 1 if j.feitas.has(_id(k)) else 0
	var x := 300.0; var vao := (W - 112 - x) / 4.0
	for z in [["ui_ricky", "× %02d" % j.vidas], ["ui_moeda", "× " + Salvos.milhar(int(j.moedas))], ["gema_l", "× %d" % nj], ["estrela", "%d/14" % fe]]: Dados.ic(h, z[0], Vector2(x + 14, 25), 31 if z[0] == "ui_ricky" else 26); Dados.txt(h, Vector2(x + 34, 33), z[1], 20, Color.WHITE, 0, 6); x += vao
	# placa do mundo e nome da fase
	var pl := Dados.textura("ui/placa"); var ps := pl.get_size() * .56; var px: float = W - ps.x - 10 if m.esp else 8.0; h.draw_texture_rect(pl, Rect2(Vector2(px, 54), ps), false); Dados.txt(h, Vector2(px + ps.x * .5, 54 + ps.y * .275), "MUNDO %d" % (mundo + 1), 15, Color(1, .9, .45), 1, 5); Dados.txt(h, Vector2(px + ps.x * .5, 54 + ps.y * .68), Dados.MUNDOS[mundo][0].to_upper(), 19 if Dados.MUNDOS[mundo][0].length() < 17 else 16, Color.WHITE, 1, 6)
	if not i.is_empty():
		var s := "%s  %s" % [id, i.nome]; var lw := maxf(Dados.fonte.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 19).x, 220) + 136; var bx := (W - lw) * .5; var by := H - 162; h.draw_style_box(Estilo.caixa(Color(.07, .05, .18, .90), Color(1, .84, .4), 3, 10, 6), Rect2(bx, by, lw, 66)); Dados.txt(h, Vector2(bx + 20, by + 30), s, 19, Color.WHITE, 0, 5); Dados.txt(h, Vector2(bx + 20, by + 49), TP[Dados.TIPO[no]] + ("  ·  concluída" if j.feitas.has(id) else "  ·  nova!"), 14, Color(1, .88, .5) if j.feitas.has(id) else Color(.6, 1, .7), 0, 4)
		var v := int(j.joias.get(id, 0)); for g in 3: Dados.ic(h, ["gema_v", "gema_a", "gema_l"][g], Vector2(bx + lw - 92 + g * 33, by + 33), 25, Color.WHITE if (v >> g) & 1 else Color(.22, .20, .34, .9))
	_seta(h, _r("esq"), -1, mundo > 0); _seta(h, _r("dir"), 1, mundo < 8 and j.abertas.has("%d-1" % (mundo + 2)))
	Controle.linha(h, Vector2(14, H - 132), [["ok", "Jogar"], ["voltar", "Sair"], ["mundos", "Mundos"]], 13, 0, 11); Controle.linha(h, Vector2(14, H - 106), [["segredos", "Segredos"], ["colecao", "Coleção"], ["opcoes", "Opções"]], 13, 0, 11)
	# cartões dos mundos
	h.draw_rect(Rect2(0, H - 92, W, 92), Color(.10, .07, .22, .97)); h.draw_rect(Rect2(0, H - 93, W, 4), Color(.30, .17, .08)); h.draw_rect(Rect2(0, H - 93, W, 2), Color(.95, .72, .30))
	for k in 9:
		var r := _r("c%d" % k); var ab: bool = j.abertas.has("%d-1" % (k + 1)); var on: bool = k == mundo; if on: r = r.grow(3)
		h.draw_style_box(Estilo.caixa(Color("101746"), Estilo.OURO if on else (Color("7f9cf0") if ab else Color("4a4c70")), 4 if on else 2, 8, 8 if on else 2), r); var im := Rect2(r.position + Vector2(5, 5), Vector2(r.size.x - 10, r.size.y - 30)); h.draw_texture_rect(Dados.textura("ui/cartao_%d" % (k + 1)), im, false, Color.WHITE if ab else Color(.26, .26, .36))
		if not ab: _im(h, "i_cadeado", im.get_center(), .30)
		Dados.txt(h, Vector2(r.get_center().x, r.end.y - 13), "Mundo %d" % (k + 1), 12, Color(1, .92, .55) if on else (Color.WHITE if ab else Color(.6, .6, .72)), 1, 4)
	_btn(h, _r("jogar"), "JOGAR", true, 25)
	if painel != "": _mostra(h, W, H)
	if av_t > 0: Dados.txt(h, Vector2(W * .5, 128), av, 19, Color(1, 1, .85, minf(1, av_t * 3)), 1, 7)
	if zoom > 0: h.draw_rect(Rect2(0, 0, W, H), Color(.05, .02, .12, zoom * .5))
func _mostra(h: Control, W: float, H: float) -> void:
	h.draw_rect(Rect2(0, 0, W, H), Color(.03, .02, .10, .55)); var r := Rect2(W * .5 - 260, 84, 520, 340); h.draw_style_box(Estilo.caixa(Color(.13, .09, .33, .97), Estilo.LILAS, 5, 14, 14), r); var j: Dictionary = Dados.jog
	Dados.txt(h, Vector2(W * .5, r.position.y + 48), "SEGREDOS DO MUNDO %d" % (mundo + 1) if painel == "seg" else "JOIAS DO MUNDO %d" % (mundo + 1), 25, Color("ffd83a"), 1, 7)
	if painel == "seg":
		var y := r.position.y + 86
		for a in Dados.SECRETO: var ok: bool = j.segredos.has(_id(a)); Dados.ic(h, "chave", Vector2(r.position.x + 40, y + 12), 30, Color.WHITE if ok else Color(.2, .18, .3)); Dados.txt(h, Vector2(r.position.x + 68, y + 10), info[_id(a)].nome if _aberta(a) else "Fase ainda não descoberta", 18); Dados.txt(h, Vector2(r.position.x + 68, y + 30), "Saída secreta encontrada" if ok else "Esta fase esconde uma chave e um portal.", 14, Color(.7, 1, .75) if ok else Color(.8, .8, 1), 0, 4); y += 62
		Dados.txt(h, Vector2(W * .5, r.end.y - 64), "Leve a chave até o portal roxo da mesma fase", 15, Color(1, .92, .6), 1, 4); Dados.txt(h, Vector2(W * .5, r.end.y - 44), "para abrir um caminho novo no mapa.", 15, Color(1, .92, .6), 1, 4)
	else:
		var k := 0
		for n in [1, 2, 3, 14, 4, 5, 6, 7, 8, 9, 11, 12, 13, 10]: var c := Vector2(r.position.x + 26 + (k % 2) * 246, r.position.y + 80 + (k / 2) * 31); var v := int(j.joias.get(_id(n), 0)); Dados.txt(h, c, _id(n) if _aberta(n) else "???", 16, Color.WHITE if _aberta(n) else Color(.55, .55, .7), 0, 4); for g in 3: Dados.ic(h, ["gema_v", "gema_a", "gema_l"][g], c + Vector2(76 + g * 30, -6), 22, Color.WHITE if (v >> g) & 1 else Color(.24, .22, .36)); k += 1
	Dados.txt(h, Vector2(W * .5, r.end.y - 20), "Toque ou aperte voltar para fechar", 13, Color(.8, .8, 1), 1, 4)
