extends Control
## Mapa-múndi: cada mundo é um terreno contínuo com estrada, rios e castelo. Tudo vem do save ativo.
## Arte do kit do Ricky, limpa e recolorida: tools/mapas2.py -> fundos/mapa_N.fundo e fases/mapas.json
signal jogar(id: String); signal voltar; signal menu
const G := 2.0; var E := .72; var oy := 0.0; const TP := {"fase": "Fase", "caverna": "Caverna", "forte": "Forte", "casa": "Casa assombrada", "ar": "Fase aérea", "castelo": "Castelo do chefe", "secreta": "Fase secreta", "bonus": "Bônus de moedas"}
var mundo := 0; var no := 1; var pos := Vector2.ZERO; var rota := []; var linha := []; var t := 0.0; var novas := []; var nov_t := 0.0; var info := {}; var dados := {}; var m := {}; var dir := 1; var entrando := false; var cam := 0.0; var solta := 0.0; var arr := false; var arr_x := 0.0; var arr_d := 0.0; var troca_t := 0.0; var troca_s := 0; var av := ""; var av_t := 0.0; var texto: Control; var luz: ColorRect; var painel := ""; var zoom := 0.0; var preso := 0.0; var toque := false
func _ready() -> void:
	set_anchors_preset(PRESET_FULL_RECT); focus_mode = FOCUS_ALL; var o: String = Dados.jog.onde; toque = DisplayServer.is_touchscreen_available()
	if "-" in o: mundo = int(o.split("-")[0]) - 1; no = int(o.split("-")[1])
	for f in JSON.parse_string(FileAccess.get_file_as_string("res://fases/matriz.json")): info[f.id] = f
	_mede(); dados = JSON.parse_string(FileAccess.get_file_as_string("res://fases/mapas.json"))
	luz = ColorRect.new(); luz.set_anchors_preset(PRESET_FULL_RECT); luz.mouse_filter = MOUSE_FILTER_IGNORE; var s := ShaderMaterial.new(); s.shader = load("res://efeitos/tela.gdshader"); luz.material = s; s.set_shader_parameter("foco", 0.0); s.set_shader_parameter("vinheta", .30); s.set_shader_parameter("brilho", .24); add_child(luz); luz.visible = Dados.aj.visual
	texto = Control.new(); texto.set_anchors_preset(PRESET_FULL_RECT); texto.mouse_filter = MOUSE_FILTER_IGNORE; add_child(texto); texto.draw.connect(_texto); _monta(); pos = _p(no); cam = _alvo(); camy = _alvoy(); grab_focus.call_deferred(); nov_t = 1.8 if not novas.is_empty() else 0.0
func _mede() -> void: var W := size.x if size.x > 10 else get_viewport_rect().size.x; var H := size.y if size.y > 10 else get_viewport_rect().size.y; E = maxf(W / 1672.0, .92); oy = 0.0; camy = _alvoy()
func _monta() -> void:
	Estilo.w = mundo + 1; m = dados[str(mundo)]; Som.musica("mapa"); var cl: Array = Luz.T[Dados.MUNDOS[mundo][1]]; var s: ShaderMaterial = luz.material; s.set_shader_parameter("clara", Vector3(cl[1].r, cl[1].g, cl[1].b)); s.set_shader_parameter("escura", Vector3(cl[2].r, cl[2].g, cl[2].b)); var esc: float = [.95, .95, .92, .92, .88, .95, .92, .95, .92, .95][mundo]; s.set_shader_parameter("amb", Vector3(esc, esc, esc))
func _p(n: int) -> Vector2: var a: Array = m.nos[str(n)]; return Vector2(a[0] * E, a[1] * E + oy)
func _id(n: int) -> String: return "%d-%d" % [mundo + 1, n]
func _aberta(n: int) -> bool:
	if n >= 21: return m.has("extra") and m.extra.any(func(e): return int(e[1]) == n and Dados.jog.abertas.has(_id(int(e[0]))))
	return Dados.jog.abertas.has(_id(n))
## porta trancada no caminho da fase 14: precisa da chave vendida no mundo
func _trancada(n: int) -> bool: return mundo < 9 and n == 14 and not Loja.porta_aberta(mundo + 1)
var camy := 0.0; var pulo := 0.0; var pul := false; var pt := 0.0; var pde := Vector2.ZERO
func _nm() -> int: return 10 if Dados.jog.abertas.has("10-1") else 9
func _alvoy() -> float: return clampf(pos.y - size.y * .52, 0, maxf(0, 940 * E - size.y))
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
	var ab_ := Dados.viz_abre(mundo + 1); var sc := Dados.viz_sec(mundo + 1)
	for a in ab_:
		for b in ab_[a]:
			if a == n: r.append(b)
			elif b == n: r.append(a)
	for a in sc:
		if a == n: r.append(sc[a])
		elif sc[a] == n: r.append(a)
	for e in m.get("extra", []):
		if int(e[0]) == n: r.append(int(e[1]))
		elif int(e[1]) == n: r.append(int(e[0]))
	return r.filter(func(k): return _aberta(k))
func _process(d: float) -> void:
	t += d; nov_t = maxf(0, nov_t - d); av_t = maxf(0, av_t - d); troca_t = maxf(0, troca_t - d); abre_t = maxf(0, abre_t - d); cav_t = maxf(0, cav_t - d); solta = maxf(0, solta - d); if entrando:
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
		if linha.is_empty(): no = rota.pop_front(); pos = _p(no); if no < 21: Dados.jog.onde = _id(no)
		if linha.is_empty() and rota.is_empty(): Som.toca("pousa")
	if solta <= 0 and not arr: cam = lerpf(cam, _alvo(), 1 - exp(-6 * d)); camy = lerpf(camy, _alvoy(), 1 - exp(-6 * d))
	queue_redraw(); texto.queue_redraw()
func _anda(v: Vector2) -> void:
	if not rota.is_empty() or entrando: return
	solta = 0; var ds := _direcoes(no); var alvo: int = ds.get(v, -1)
	if alvo > 0: rota = [alvo]; Som.toca("clique"); painel = ""; return
	if v.x > .5 and no == 10: _mundo(mundo + 1, 1)
	elif v.x < -.5 and no == 1 and mundo < 9: _mundo(mundo - 1, -1)
	elif v.x > .5 and no == 1 and mundo == 9: _mundo(clampi(int(Dados.jog.get("veio", 1)) - 1, 0, 8), 0)
	else: # direção sem caminho próprio: vai para o vizinho que estiver mais para aquele lado
		var mel := .45
		for z in _viz(no): var s: float = (_p(z) - _p(no)).normalized().dot(v); if s > mel: mel = s; alvo = z
		if alvo > 0: rota = [alvo]; Som.toca("clique"); painel = ""
## cada caminho ganha uma direção só dele; a próxima fase escolhe primeiro, para nunca ficar presa atrás da anterior
func _direcoes(n: int) -> Dictionary:
	var vs := _viz(n); vs.sort_custom(func(a, b): return _ordem(n, a) < _ordem(n, b)); var mel := [-99.0, {}]; _casa(n, vs, 0, {}, 0.0, mel); return mel[1]
## experimenta todas as combinações e fica com a que mais parece com o desenho do caminho
func _casa(n: int, vs: Array, i: int, r: Dictionary, s: float, mel: Array) -> void:
	if i >= mini(4, vs.size()):
		if s > mel[0]: mel[0] = s; mel[1] = r.duplicate()
		return
	var c := (_p(vs[i]) - _p(n)).normalized(); var pe := 1.6 if vs[i] == n + 1 else 1.0
	for v in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]:
		if not r.has(v): r[v] = vs[i]; var d := c.dot(v); _casa(n, vs, i + 1, r, s + (d if d > .3 else d - 1.2) * pe, mel); r.erase(v)
func _ordem(n: int, k: int) -> int: return 0 if k == n + 1 else (2 if k == n - 1 else 1)
func _mundo(w: int, s := 0) -> void:
	if w < 0 or w > 9 or entrando or w == mundo or loja: return
	if w == 9 and not Dados.jog.abertas.has("10-1"): Som.toca("bloco"); _diz("Existe uma cidade secreta. O caminho passa pelas cavernas de joias."); return
	if not Dados.jog.abertas.has("%d-1" % (w + 1)): Som.toca("bloco"); _diz("Vença o castelo do mundo %d para abrir este." % w); return
	troca_s = 1 if w > mundo else -1; mundo = w; no = 1
	if s == -1 and Dados.jog.abertas.has("%d-10" % (w + 1)): no = 10
	rota.clear(); linha.clear(); painel = ""; Dados.jog.onde = _id(no); Som.toca("poder"); _monta(); pos = _p(no); cam = _alvo(); camy = _alvoy(); troca_t = .45
func _entra() -> void:
	if entrando or not rota.is_empty() or not _aberta(no) or loja: return
	if no == 21: _abre_loja(); return
	if no == 22: _entra_caverna(); return
	if _trancada(no):
		if Dados.jog.chaves.has(str(mundo + 1)): Dados.jog.portas[str(mundo + 1)] = true; Dados.salva(); Som.toca("segredo"); abre_t = 1.0; _diz("A chave girou! A porta está aberta."); return
		Som.toca("bloco"); _diz("Trancada! %s vende a chave deste mundo." % Loja.GENTE[Loja.ONDE[mundo]].nome); return
	entrando = true; Som.toca("moeda"); Dados.jog.onde = _id(no); jogar.emit(_id(no))
var loja: LojaTela = null; var abre_t := 0.0; var cav_t := 0.0
func _abre_loja() -> void:
	loja = LojaTela.new(); loja.mundo = mundo + 1; add_child(loja)
	loja.fechou.connect(func(): loja.queue_free(); loja = null; Som.musica("mapa"); grab_focus())
## caverna das joias: só com as 42 joias do mundo; lá dentro fica o atalho para a cidade secreta
func _entra_caverna() -> void:
	var n := Loja.joias_mundo(mundo + 1)
	if n < 42: Som.toca("bloco"); _diz("A caverna pede as 42 joias deste mundo. Você tem %d." % n); return
	Som.toca("segredo"); Dados.jog.cavernas[str(mundo + 1)] = true; Dados.jog.abertas["10-1"] = true; Dados.jog.veio = mundo + 1; Dados.salva(); cav_t = .9; entrando = true; preso = 0
	await get_tree().create_timer(.8).timeout
	if is_inside_tree(): entrando = false; zoom = 0.0; cav_t = 0; _mundo(9, 1); _diz("Bem-vindo a Neon TikCity, a cidade do Senhor TIKTRETA!")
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
	var W := size.x; var H := size.y
	match n:
		"voltar": return Rect2(10, 10, 40, 38)
		"menu": return Rect2(W - 50, 10, 40, 38)
		"jogar": return Rect2(W * .5 + _larg_fase() * .5 - 50, H - 54, 112, 42)
		"esq": return Rect2(6, H * .5 - 32, 44, 64)
		"dir": return Rect2(W - 50, H * .5 - 32, 44, 64)
		"seg": return Rect2(10, H - 40, 150, 32)
	if n.begins_with("c"): return Rect2(60 + int(n.substr(1)) * 17, 46, 17, 20)
	return Rect2()
func _nome21() -> String: return "Loja de " + str(Loja.GENTE[Loja.ONDE[mundo]].nome) if no == 21 else ("Caverna das Joias  %d/42" % Loja.joias_mundo(mundo + 1) if no == 22 else "")
func _larg_fase() -> float:
	if no >= 21: return Dados.fonte.get_string_size(_nome21(), HORIZONTAL_ALIGNMENT_LEFT, -1, 21).x + 40
	var i: Dictionary = info.get(_id(no), {}); return 0.0 if i.is_empty() else Dados.fonte.get_string_size("%s  %s" % [_id(no), i.nome], HORIZONTAL_ALIGNMENT_LEFT, -1, 21).x + 124
func _gui_input(e: InputEvent) -> void:
	if loja: return
	if e is InputEventMouseButton and e.button_index == 1:
		if e.pressed:
			arr = true; arr_x = e.position.x; arr_d = 0.0
		elif arr:
			arr = false
			if arr_d < 14: _clica(e.position)
			else: solta = 2.5
	elif e is InputEventMouseMotion and arr:
		arr_d += e.relative.length(); if arr_d >= 14 and e.position.y < size.y - 60: cam = clampf(cam - e.relative.x, 0, maxf(0, 1672 * E - size.x)); camy = clampf(camy - e.relative.y, 0, maxf(0, 940 * E - size.y))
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
	for i in _nm(): if _r("c%d" % i).has_point(q): _mundo(i); return
	if q.y > size.y - 56 or q.y < 46: return
	for k in Dados.tipos(mundo + 1).keys() + ([21, 22] if mundo < 9 else []):
		if _p(k).distance_to(q + Vector2(cam, camy) + Vector2(0, 8)) < 44:
			if not _aberta(k):
				if k >= 21: Som.toca("bloco"); _diz("Vença a fase %s para chegar até aqui." % _id(int(m.extra[k - 21][0])))
				elif Dados.tipos(mundo + 1)[k] != "secreta": Som.toca("bloco"); _diz("Esta fase ainda está bloqueada.")
			elif k == no and rota.is_empty(): _entra()
			elif rota.is_empty(): rota = _caminho(k); solta = 0; Som.toca("clique")
			return
# ---- desenho
func _im(ci: CanvasItem, n: String, c: Vector2, e := .75, cor := Color.WHITE) -> void: var tx := Dados.textura("ui/" + n); var s := tx.get_size() * e; ci.draw_texture_rect(tx, Rect2(c - s * .5, s), false, cor)
func _draw() -> void:
	var H := size.y; var W := size.x; var sx := troca_s * W * pow(troca_t / .45, 2); var z := 1.0 + zoom * zoom * .8; var c0 := Vector2(pos.x - cam, pos.y - camy); draw_rect(Rect2(Vector2.ZERO, size), Color(.05, .04, .14)); draw_set_transform(c0 * (1 - z) + Vector2(sx - cam * z, -camy * z), 0, Vector2(z, z)); var B := Transform2D(0, Vector2(z, z), 0, c0 * (1 - z) + Vector2(sx - cam * z, -camy * z))
	Bm = B; var f := Dados.fundo("mapa_%d" % (mundo + 1)); if f: draw_texture_rect(f, Rect2(0, oy, 1672 * E, 940.5 * E), false)
	Palco.corre(self, "m%d" % (mundo + 1), Vector2(0, oy), E * 1672 / 1024.0, false, 1024, t, cam - 60, cam + W + 60)
	# água viva: brilhos que correm e fios de cachoeira
	var ca: Color = [Color(.85, .97, 1), Color(.85, 1, .97), Color(.92, .98, 1), Color(.7, 1, .7), Color(1, .95, .6), Color(1, 1, 1), Color(.85, 1, 1), Color(.7, .9, 1), Color(.9, .75, 1), Color(1, .6, 1)][mundo]
	for i in m.agua.size():
		var q: Array = m.agua[i]; var k := sin(t * 1.7 + i * 2.3)
		if k > .1 and q[0] * E > cam - 20 and q[0] * E < cam + W + 20: draw_rect(Rect2(q[0] * E + floorf(sin(t * .6 + i) * 4) * G, q[1] * E + oy, (4 + i % 3 * 3) * G * k, G), Color(ca, .75 * k))
	# sombras de nuvem passeando pelo terreno
	for i in 4: var nx := fposmod(t * (14 + i * 3) + i * 520, 1672 * E + 500) - 250; draw_set_transform_matrix(B * Transform2D(0, Vector2(1, .42), 0, Vector2(nx, oy + (260 + i * 170) * E))); for z2 in 3: draw_circle(Vector2(z2 * 70 - 70, z2 % 2 * 26), 78 - z2 * 8, Color(.02, .02, .12, .09))
	draw_set_transform_matrix(B)
	# fases
	for k in Dados.tipos(mundo + 1):
		var ab := _aberta(k); var tp: String = Dados.tipos(mundo + 1)[k]
		if (tp == "secreta" or tp == "bonus" and k == 13) and not ab: continue
		var c := _p(k); var fe: bool = Dados.jog.feitas.has(_id(k)); var n := "no_cinza" if not ab else ("no_roxo" if tp == "secreta" else ("no_verde" if tp == "bonus" else ("no_verm" if fe else "no_azul"))); if tp == "castelo": n = "no_chefe" if ab else "no_chefe_c"
		var nasce := 1.0
		if novas.has(_id(k)) and nov_t > 0: nasce = clampf((1.0 - nov_t) * 2.2, 0, 1); n = "no_cinza" if nasce <= 0 else n; nasce = maxf(.0, nasce); nasce = 1.0 + sin(nasce * PI) * .5
		if ab and not fe: var pu := .5 + .5 * sin(t * 3.4 + k); draw_set_transform_matrix(B * Transform2D(0, Vector2(1, .55), 0, c)); draw_circle(Vector2.ZERO, 34 + pu * 7, Color(1, .92, .45, .22)); draw_circle(Vector2.ZERO, 28 + pu * 4, Color(1, .92, .45, .30)); draw_set_transform_matrix(B)
		_spm("nm" + n.substr(2), 0, c, 1, B, nasce)
		if ab: _num(c, _id(k), ab)
		if tp == "castelo" and ab and not fe: _im(self, "coroa", c + Vector2(0, -36 + sin(t * 2.5) * 3), .6)
		var ic: String = {"caverna": "mapa_caverna", "forte": "mapa_forte", "casa": "mapa_casa", "ar": "mapa_ar", "bonus": "moeda", "secreta": "orbe"}.get(tp, "")
		if ic.begins_with("mapa_"): _spm("mi%d_%s" % [mundo, tp], 0, c + Vector2(0, 5), 1, B, 1.0, Color.WHITE if ab else Color(.50, .50, .58))
		elif ic == "orbe": _spm("orbe", int(t * 8), c + Vector2(0, -16 + sin(t * 2) * 2), 1, B, .9, Color("c08aff"))
		elif ic != "": Dados.ic(self, ic, c + Vector2(0, -15), 20, Color.WHITE if ab else Color(.45, .45, .55))
		if ab and fe and not (k == no and rota.is_empty()): var v := int(Dados.jog.joias.get(_id(k), 0)); if v > 0: for g in 3: _spm("estrela_m", 0 if (v >> g) & 1 else 1, c + Vector2((g - 1) * 17, -24 - (4 if g == 1 else 0) - (20 if ic != "" else 0)), 1, B)
	# vendedor, caverna das joias e porta trancada
	if mundo < 9:
		var ps := _p(21); var po := _aberta(21); var qn: String = Loja.ONDE[mundo]; var vira := 1 if pos.x >= ps.x else -1; draw_set_transform_matrix(B * Transform2D(0, Vector2(1, .36), 0, ps + Vector2(0, 2))); draw_circle(Vector2.ZERO, 22, Color(.05, .03, .08, .42)); draw_set_transform_matrix(B)
		_spm("np_" + qn, int(t * 5), ps + Vector2(-30 if no == 21 else 0, 4), 1 if no == 21 else vira, B, 1.0, Color.WHITE if po else Color(.42, .42, .55))
		if po: var bx := ps.x - (30 if no == 21 else 0); var by := ps.y - 66 + sin(t * 3) * 3; draw_rect(Rect2(bx - 15, by - 12, 30, 22), Color("1a1030")); draw_rect(Rect2(bx - 13, by - 10, 26, 18), Color("fff8ea")); draw_rect(Rect2(bx - 3, by + 10, 6, 4), Color("1a1030")); Dados.ic(self, "ui_moeda", Vector2(bx, by - 1), 15)
		var pc := _p(22); var cheia := Loja.joias_mundo(mundo + 1) >= 42; if cheia: var pu := .5 + .5 * sin(t * 3); draw_circle(pc + Vector2(0, -16), 40 + pu * 8, Color(.5, .9, 1, .13)); draw_circle(pc + Vector2(0, -16), 26 + pu * 5, Color(.8, .5, 1, .16))
		_spm("mp_cav_a" if cheia else "mp_cav", int(t * 6), pc + Vector2(0, 12), 1, B, .82, Color.WHITE if _aberta(22) else Color(.55, .55, .66)); draw_rect(Rect2(pc.x - 25, pc.y + 14, 50, 17), Color("1a1030")); Dados.txt(self, pc + Vector2(7, 27), "%d/42" % Loja.joias_mundo(mundo + 1), 12, Color(.7, 1, .8) if cheia else Color.WHITE, 1, 0); Dados.ic(self, "gema_a", pc + Vector2(-17, 22), 11)
		if _aberta(14): _spm("mp_porta" if _trancada(14) else "mp_porta_a", 0, _p(14) + Vector2(0, -2), 1, B, .74 + (sin(abre_t * PI) * .2 if abre_t > 0 else 0.0))
	# Ricky
	var pd: String = Dados.jog.poder; var pr := pd if pd != "" and Dados.meta.has(pd + "_anda") else "ricky"; var parou := rota.is_empty(); draw_set_transform_matrix(B * Transform2D(0, Vector2(1, .36), 0, pos + Vector2(0, 2))); draw_circle(Vector2.ZERO, 21, Color(.05, .03, .08, .45)); draw_set_transform_matrix(B); var q := pos + Vector2(0, 5 - pulo); var qa: Array = Dados.meta[pr + ("_parado" if parou else "_anda")].q[int(t * (3 if parou else 15)) % Dados.meta[pr + ("_parado" if parou else "_anda")].q.size()]; var ka := .40 if not Dados.meta.has("ricky_corre") else .44
	var rn := "rm_%s_%s" % [pr, "parado" if parou else "anda"]; if not Dados.meta.has(rn): rn = "rm_ricky_" + ("parado" if parou else "anda")
	_spm(rn, int(t * (3 if parou else 15)), q, dir, B)
	# setas: para onde a trilha sai daqui
	if parou and not entrando:
		for k in _viz(no):
			var l := _trilha(no, k); if l.size() < 2: continue
			var nova: bool = not Dados.jog.feitas.has(_id(k)); if _salta(no, k): l = [_p(no), _p(k)]
			for zz in 4: # pegadas de luz que correm pela própria trilha até a próxima fase
				var falta := 40.0 + zz * 17.0; var pz: Vector2 = l[0]; 
				for wi in range(1, l.size()):
					var dd: float = pz.distance_to(l[wi])
					if falta <= dd: pz = pz.move_toward(l[wi], falta); break
					falta -= dd; pz = l[wi]
				var on := fposmod(t * 5.0 - zz, 6.0) < 1.6; _spm("passo", (0 if nova else 2) + (0 if on else 1), pz + Vector2(0, -2 if on else 0), 1, B, 1.0, Color(1, 1, 1, 1.0 if on else .72))
	_vida_mapa(B)
	draw_set_transform(Vector2.ZERO)
## o mapa vive: bichos passeando, revoada, fumaça, brasas, neve e folhas de cada mundo
func _vida_mapa(B: Transform2D) -> void:
	var w := mundo + 1; var cs: Array = Palco.FOLHA[w]; var Wm := 1672 * E; var Hm := 940 * E
	# moradores: um inimigo do mundo passeia perto de tres fases ainda nao vencidas
	var fam: Array = [["cogumelo", "abelha"], ["escorpiao", "areia"], ["pinguim", "lobo"], ["aranha", "olho"], ["brasa", "caranguejo"], ["raio", "corvo"], ["slime", "morcristal"], ["patrulha", "drone"], ["cavaleiro", "corvo"], ["cbrato", "cbdrone"]][mundo]
	for i in 3:
		var k: int = ([3, 6, 9] if mundo < 9 else [3, 5, 7])[i]; if Dados.jog.feitas.has(_id(k)): continue
		var u := sin(t * .55 + i * 2); var voa: bool = fam[i % 2] in Inimigo.VOA; var ps := _p(k) + Vector2((56 if k != 9 else 76) + u * 18, 14)
		if voa: draw_set_transform_matrix(B * Transform2D(0, Vector2(1, .34), 0, ps + Vector2(0, 3))); draw_circle(Vector2.ZERO, 11 - sin(t * 2.2 + i) * 1.5, Color(.05, .03, .08, .34)); draw_set_transform_matrix(B); ps.y -= 17 + sin(t * 2.2 + i) * 4
		_spm("mv%d_%d" % [mundo, i] if mundo < 9 else "npm_" + fam[i % 2], int(t * (11 if voa else 8) + i * 3), ps, 1 if cos(t * .55 + i * 2) > 0 else -1, B)
	draw_set_transform_matrix(B)
	# revoada ao longe
	for i in 7:
		var bx := fposmod(t * 58 + i * 34 - absf(i - 3) * 12, Wm + 700) - 350; var by := oy + (90 + mundo * 13 % 60) * E + absf(i - 3) * 13 + sin(t * .7) * 16; var a := sin(t * 9 + i) * 6
		draw_polyline(PackedVector2Array([Vector2(bx - 9, by - a), Vector2(bx, by), Vector2(bx + 9, by - a)]), Color(.08, .06, .16, .85), 2.5)
	# fumaça subindo nos mundos quentes e de máquinas
	if w in [5, 8]: for i in 14: var u := fposmod(t * .16 + i * .37, 1.0); var c := Vector2([870, 1330, 300, 380, 1070][i % 5] if w == 8 else [855, 865, 845, 880, 850][i % 5], [70, 60, 50, 90, 40][i % 5] if w == 8 else 60) * E; draw_circle(Vector2(c.x + u * 70 + sin(t + i) * 8, oy + c.y - u * 90 + 20), 10 + u * 34, Color(.16, .12, .16, .30 * (1 - u)))
	for i in 34:
		var sobe := -1.0 if w in [5, 7] else 1.0; var x := fposmod(i * 197.3 - t * (22 + i % 5 * 8) + sin(t + i) * 26, Wm); var y := oy + fposmod(i * 131.7 + t * (26 + i % 4 * 9) * sobe, Hm); var an := t * (1.2 + i % 3 * .5) + i; var c := Color(cs[i % cs.size()])
		if w in [4, 5, 7, 10]: var b := .5 + .5 * sin(t * 2.2 + i * 1.7); draw_circle(Vector2(x, y), 6, Color(c, .18 * b)); draw_circle(Vector2(x, y), 2.4, Color(c.lightened(.3), b))
		elif i % 2 == 0: _spm("folha", int(an * 1.6), Vector2(x, y), 1, B, .85, c)
	draw_set_transform_matrix(B)
func _num(c: Vector2, s: String, ab: bool) -> void: draw_set_transform_matrix(Bm); var q: Array = Dados.meta["plm_%d" % mini(9, mundo + 1) if ab else "placa_c"].q[0]; draw_texture_rect_region(Dados.folha.novos, Rect2((c + Vector2(-21, 13)).snapped(Vector2(1.5, 1.5)), Vector2(42, 19.5)), Rect2(q[0], q[1], q[2], q[3])); Dados.txt(self, c + Vector2(0, 27.5), s, 14, Color("fff1cf"), 1, 0)
var Bm := Transform2D()
## peça da folha nova, na grade de pixel do mapa; p é onde ela pisa
func _spm(n: String, i: int, p: Vector2, d: int, B: Transform2D, e := 1.0, cor := Color.WHITE) -> void:
	if not Dados.meta.has(n): return
	var mt: Dictionary = Dados.meta[n]; var q: Array = mt.q[i % mt.q.size()]; var k: float = mt.k * e * E / .92; draw_set_transform_matrix(B * Transform2D(0, Vector2(k * d, k), 0, p.snapped(Vector2(.5, .5)))); draw_texture_rect_region(Dados.fo(mt.get("folha", "novos")), Rect2(-q[4], -q[5], q[2], q[3]), Rect2(q[0], q[1], q[2], q[3]), cor); draw_set_transform_matrix(B)
func _btn(h: Control, r: Rect2, s: String, ouro := false, tam := 17) -> void: h.draw_style_box(Estilo.caixa(Estilo.OURO, Color("fff3b8"), 4, 10, 6) if ouro else Estilo.caixa(Color("23307c"), Color("8fb0ff"), 3, 9, 4), r); Dados.txt(h, r.get_center() + Vector2(0, tam * .36), s, tam, Estilo.ESCURO if ouro else Color.WHITE, 1, 0 if ouro else 5)
func _seta(h: Control, r: Rect2, s: int, _on: bool) -> void:
	var q := Rect2(r.get_center() - Vector2(18, 22) + Vector2(s * (1 + sin(t * 4)), 0), Vector2(36, 44)); h.draw_style_box(Estilo.arte("botao", 14), q); Estilo._icone(h, "i_dir" if s > 0 else "i_esq", q.get_center(), 18)
func _bicone(h: Control, r: Rect2, acao: String, ic: String) -> void:
	h.draw_style_box(Estilo.arte("botao", 14), r); if Controle.atual() == "pad": Controle.icone(h, acao, r.get_center(), 10)
	else: Estilo._icone(h, ic, r.get_center(), 18)
## interface do mapa: só o essencial, encostado nas bordas
func _texto() -> void:
	var h := texto; var W := size.x; var H := size.y; var id := _id(no); var i: Dictionary = info.get(id, {}); var j: Dictionary = Dados.jog
	for z in 2: var e0 := Color(.05, .03, .02, .58); var e1 := Color(.05, .03, .02, 0); var ya := 0.0 if z == 0 else H; var yb := 74.0 if z == 0 else H - 78; h.draw_polygon(PackedVector2Array([Vector2(0, ya), Vector2(W, ya), Vector2(W, yb), Vector2(0, yb)]), PackedColorArray([e0, e0, e1, e1]))
	_bicone(h, _r("voltar"), "voltar", "i_esq"); _bicone(h, _r("menu"), "opcoes", "st_engrenagem")
	# mundo atual e as nove luzinhas
	var nm: String = "%d  %s" % [mundo + 1, Dados.MUNDOS[mundo][0]]; Dados.txt(h, Vector2(62, 34), nm, 24, Color("ffe9a3"), 0, 7)
	for k in _nm():
		var c := _r("c%d" % k); var ab: bool = j.abertas.has("%d-1" % (k + 1)); var on := k == mundo; var q := Rect2(c.position + Vector2(3, 2), Vector2(10, 10)); h.draw_rect(q.grow(2), Color("1a100c")); h.draw_rect(q, Color("ffcb3a") if on else (Color("b57a42") if ab else Color("4a3a30"))); h.draw_rect(Rect2(q.position, Vector2(10, 2)), Color("fff2a0") if on else (Color("e8b878") if ab else Color("64503f")))
	if Controle.atual() != "toque" and j.abertas.has("2-1"): Controle.icone(h, "mundos", Vector2(_r("c%d" % (_nm() - 1)).end.x + 26, 53), 8)
	# vidas, moedas e fases concluídas
	var fe := 0; for k in Dados.tipos(mundo + 1): fe += 1 if j.feitas.has(_id(k)) else 0
	var x := W - 62.0
	for z in [["estrela", "%d/%d" % [fe, Dados.tipos(mundo + 1).size()]], ["gema_a", str(Loja.joias())], ["ui_moeda", str(int(j.moedas))], ["ui_ricky", str(int(j.vidas))]]: var lt := Dados.fonte.get_string_size(z[1], HORIZONTAL_ALIGNMENT_LEFT, -1, 21).x; Dados.txt(h, Vector2(x - lt, 36), z[1], 21, Color.WHITE, 0, 6); Dados.ic(h, z[0], Vector2(x - lt - 17, 29), 22); x -= lt + 48
	# fase escolhida
	if no >= 21:
		var lw := _larg_fase(); var r := Rect2(W * .5 - lw * .5 - 56, H - 54, lw, 42); h.draw_style_box(Estilo.arte("caixa", 14), r); Dados.txt(h, Vector2(r.position.x + 20, r.position.y + 28), _nome21(), 21, Color("ffe9a3"), 0, 4); var rj := _r("jogar"); h.draw_style_box(Estilo.arte("ouro", 14), rj); Dados.txt(h, rj.get_center() + Vector2(0, 7.5), "FALAR" if no == 21 else "ENTRAR", 21, Estilo.ESCURO, 1, 0)
	if not i.is_empty():
		var lw := _larg_fase(); var r := Rect2(W * .5 - lw * .5 - 56, H - 54, lw, 42); h.draw_style_box(Estilo.arte("caixa", 14), r); Dados.txt(h, Vector2(r.position.x + 20, r.position.y + 28), "%s  %s" % [id, i.nome], 21, Color.WHITE if j.feitas.has(id) else Color("ffe9a3"), 0, 4)
		var v := int(j.joias.get(id, 0)); for g in 3: Dados.ic(h, ["gema_v", "gema_a", "gema_l"][g], Vector2(r.end.x - 74 + g * 26, r.get_center().y), 18, Color.WHITE if (v >> g) & 1 else Color(.22, .17, .14, .9))
		var rj := _r("jogar"); h.draw_style_box(Estilo.arte("ouro", 14), rj); Dados.txt(h, rj.get_center() + Vector2(0, 7.5), "ABRIR" if _trancada(no) else "JOGAR", 21, Estilo.ESCURO, 1, 0)
	if mundo > 0: _seta(h, _r("esq"), -1, true)
	if mundo < 9 and j.abertas.has("%d-1" % (mundo + 2)): _seta(h, _r("dir"), 1, true)
	if Controle.atual() != "toque": Controle.linha(h, Vector2(12, H - 24), [["segredos", "Segredos"], ["colecao", "Joias"]], 14, 0, 9)
	else: Dados.ic(h, "ui_chave", Vector2(28, H - 26), 26)
	if painel != "": _mostra(h, W, H)
	if cav_t > 0: h.draw_rect(Rect2(0, 0, W, H), Color(.8, .95, 1, clampf(1.0 - cav_t / .9, 0, 1)))
	if av_t > 0: Dados.txt(h, Vector2(W * .5, 100), av, 21, Color(1, 1, .85, minf(1, av_t * 3)), 1, 7)
	if zoom > 0: h.draw_rect(Rect2(0, 0, W, H), Color(.05, .02, .12, zoom * .5))
func _mostra(h: Control, W: float, H: float) -> void:
	h.draw_rect(Rect2(0, 0, W, H), Color(.03, .02, .10, .55)); var r := Rect2(W * .5 - 260, 84, 520, 340); h.draw_style_box(Estilo.caixa(Color(.13, .09, .33, .97), Estilo.LILAS, 5, 14, 14), r); var j: Dictionary = Dados.jog
	Dados.txt(h, Vector2(W * .5, r.position.y + 48), "SEGREDOS DO MUNDO %d" % (mundo + 1) if painel == "seg" else "JOIAS DO MUNDO %d" % (mundo + 1), 25, Color("ffd83a"), 1, 7)
	if painel == "seg":
		var y := r.position.y + 86
		for a in (Dados.secretas(mundo + 1) if mundo < 9 else []): var ok: bool = j.segredos.has(_id(a)); Dados.sp(h, "orbe", int(t * 8), r.position.x + 40, y + 12, 1, 1.1, Color("c08aff") if ok else Color(.3, .27, .42)); Dados.txt(h, Vector2(r.position.x + 68, y + 10), info[_id(a)].nome if _aberta(a) else "Fase ainda não descoberta", 18); Dados.txt(h, Vector2(r.position.x + 68, y + 30), "Saída secreta encontrada" if ok else "Esta fase esconde um orbe e um portal.", 14, Color(.7, 1, .75) if ok else Color("e8d2ad"), 0, 4); y += 62
		if mundo == 9:
			for a in 7: var ok: bool = j.segredos.has(_id(a + 1)); var qx := r.position.x + 40 + a % 2 * 240; var qy := r.position.y + 90 + a / 2 * 42; Dados.sp(h, "orbe", int(t * 8), qx, qy + 6, 1, 1.0, Color("c08aff") if ok else Color(.3, .27, .42)); Dados.txt(h, Vector2(qx + 26, qy + 6), "%s  %s" % [_id(a + 1), "achada" if ok else "escondida"], 17, Color(.7, 1, .75) if ok else Color.WHITE, 0, 4)
			Dados.txt(h, Vector2(W * .5, r.end.y - 84), "Aqui a bandeira engana: só a saída secreta", 15, Color(1, .92, .6), 1, 4)
		Dados.txt(h, Vector2(W * .5, r.end.y - 64), "Ache o orbe e leve até onde o ar brilha", 15, Color(1, .92, .6), 1, 4); Dados.txt(h, Vector2(W * .5, r.end.y - 44), "para revelar um portal e abrir um atalho.", 15, Color(1, .92, .6), 1, 4)
	else:
		var k := 0
		for n in ([1, 2, 3, 14, 4, 5, 6, 7, 8, 9, 11, 12, 13, 10] if mundo < 9 else [1, 2, 3, 4, 5, 6, 7, 8]): var c := Vector2(r.position.x + 26 + (k % 2) * 246, r.position.y + 80 + (k / 2) * 31); var v := int(j.joias.get(_id(n), 0)); Dados.txt(h, c, _id(n) if _aberta(n) else "???", 16, Color.WHITE if _aberta(n) else Color(.55, .55, .7), 0, 4); for g in 3: Dados.ic(h, ["gema_v", "gema_a", "gema_l"][g], c + Vector2(76 + g * 30, -6), 22, Color.WHITE if (v >> g) & 1 else Color(.24, .22, .36)); k += 1
	Dados.txt(h, Vector2(W * .5, r.end.y - 20), "Toque ou aperte voltar para fechar", 13, Color("e8d2ad"), 1, 4)
