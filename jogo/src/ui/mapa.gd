extends Control
## Mapa aberto: cada mundo é um vale em que o Riky anda por onde quiser, e a praça central liga os mundos.
## A neblina fecha o que ainda não foi liberado; cada fase vencida devolve cor, luz e moradores ao pedaço dela.
## Arte, chão e regiões: tools/arte99.py e tools/mapas99.py -> fundos/vale_N.fundo, vale_N_g (chão), vale_N_n (região) e fases/vales.json
signal jogar(id: String); signal voltar; signal menu
const LG := 512; const AG := 288; const PRACA := 10; const G := 2.0
const TP := {"fase": "Fase", "caverna": "Caverna", "forte": "Forte", "casa": "Casa assombrada", "ar": "Fase aérea", "castelo": "Castelo do chefe", "secreta": "Fase secreta", "bonus": "Bônus de moedas"}
const TRISTE := [Vector3(.66, .70, .86), Vector3(.84, .70, .66), Vector3(.56, .64, .86), Vector3(.74, .66, .92), Vector3(.86, .66, .70), Vector3(.66, .66, .84), Vector3(.62, .60, .82), Vector3(.72, .66, .74), Vector3(.86, .60, .66), Vector3(.62, .58, .84), Vector3(1, 1, 1)]
const NEVOA := [[Color("59639a"), Color("c3cfee")], [Color("8a5a44"), Color("efc99a")], [Color("6d8fc4"), Color("eef6ff")], [Color("2c1f4d"), Color("7f63b0")], [Color("3a1a22"), Color("a5564a")], [Color("7f9fd6"), Color("ffffff")], [Color("35205f"), Color("a987dd")], [Color("4a3a3a"), Color("b79a80")], [Color("260a14"), Color("7d2433")], [Color("1b1440"), Color("5a3f9e")], [Color("8fa6dc"), Color("ffffff")]]
const LUZP := [[Color("38c86a"), Color("d8ffb0")], [Color("ff9a2e"), Color("fff0a0")], [Color("3a9cff"), Color("d8f6ff")], [Color("8a3cff"), Color("e8b8ff")], [Color("ff4a1e"), Color("ffd45a")], [Color("56b8ff"), Color("ffffff")], [Color("e04ad8"), Color("ffd0ff")], [Color("e8a02c"), Color("fff2b0")], [Color("e0123c"), Color("ff9aa8")], [Color("14d8e8"), Color("ff7ae8")]]
const FRIO := 1.0 / 60.0
static var maquete_vista := false
var E := .84; var mundo := 0; var no := 1; var pos := Vector2.ZERO; var vel := Vector2.ZERO; var rota := []; var linha := []; var t := 0.0; var novas := []; var info := {}; var dados := {}; var m := {}; var dir := 1; var entrando := false; var cam := 0.0; var camy := 0.0; var solta := 0.0; var troca_t := 0.0; var av := ""; var av_t := 0.0; var texto: Control; var luz: ColorRect; var painel := ""; var zoom := 0.0; var preso := 0.0; var toque := false
var junto := true; var chao: TextureRect; var nevoa: ColorRect; var gr := PackedByteArray(); var nn := PackedByteArray(); var rot: AStarGrid2D = null; var rot_k := ""; var ver_t := -1.0; var foco: Array = []; var foco_t := 0.0; var corrida := 0.0; var avisou := 0.0; var po := []; var dedo := Vector2.INF; var dedo_t := 0.0; var dedo_d := 0.0; var anda_q := false; var maq: Maquete = null; var bau_t := 0.0; var brotou := {}; var olha := Vector2.DOWN; var vista := "frente"; var fase_p := 0.0; var vr := 0.0; var pegadas := []; var derrapa := 0.0; var freia_t := 0.0; var gira_t := 0.0; static var rk := {}; static var rk_tex := {}
func _praca() -> bool: return mundo == PRACA
func _ready() -> void:
	set_anchors_preset(PRESET_FULL_RECT); focus_mode = FOCUS_ALL; texture_filter = TEXTURE_FILTER_NEAREST; var o: String = Dados.jog.onde; toque = DisplayServer.is_touchscreen_available()
	if "-" in o: mundo = int(o.split("-")[0]) - 1; no = int(o.split("-")[1])
	for f in JSON.parse_string(FileAccess.get_file_as_string("res://fases/matriz.json")): info[f.id] = f
	dados = JSON.parse_string(FileAccess.get_file_as_string("res://fases/vales.json")); _mede()
	chao = TextureRect.new(); chao.show_behind_parent = true; chao.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; chao.texture_filter = TEXTURE_FILTER_NEAREST; nevoa = ColorRect.new()
	for c in [chao, nevoa]: c.mouse_filter = MOUSE_FILTER_IGNORE; var sm := ShaderMaterial.new(); sm.shader = load("res://efeitos/%s.gdshader" % ("vale" if c == chao else "nevoa")); c.material = sm; add_child(c)
	luz = ColorRect.new(); luz.set_anchors_preset(PRESET_FULL_RECT); luz.mouse_filter = MOUSE_FILTER_IGNORE; var s := ShaderMaterial.new(); s.shader = load("res://efeitos/tela.gdshader"); luz.material = s; s.set_shader_parameter("foco", 0.0); s.set_shader_parameter("vinheta", .30); s.set_shader_parameter("brilho", .24); add_child(luz); luz.visible = Dados.aj.visual
	texto = Control.new(); texto.set_anchors_preset(PRESET_FULL_RECT); texto.mouse_filter = MOUSE_FILTER_IGNORE; add_child(texto); texto.draw.connect(_texto); _monta(); pos = _frente(no); cam = _alvo(); camy = _alvoy(); grab_focus.call_deferred(); _revela()
	if not maquete_vista and novas.is_empty() and OS.get_cmdline_user_args().is_empty(): maquete_vista = true; maq = Maquete.new(); add_child(maq); maq.fim.connect(func(): maq.queue_free(); maq = null; grab_focus()) # a mesa da live: o mapa é uma maquete dela
func _mede() -> void: var W := size.x if size.x > 10 else get_viewport_rect().size.x; var H := size.y if size.y > 10 else get_viewport_rect().size.y; E = maxf(maxf(W / 2048.0, H / 1152.0), .84)
func _monta() -> void:
	Estilo.w = 1 if _praca() else mundo + 1; m = dados[str(mundo + 1)]; Som.musica("mapa"); gr = _abre_z("vale_%d_g" % (mundo + 1), LG * AG); nn = _abre_z("vale_%d_n" % (mundo + 1), 128 * 72); rot = null; rot_k = ""; chao.texture = Dados.fundo("vale_%d" % (mundo + 1)); vel = Vector2.ZERO; vr = 0.0; pegadas.clear(); po.clear(); foco = []; brotou.clear()
	var cl: Array = Luz.T["ceu" if _praca() else Dados.MUNDOS[mundo][1]]; var s: ShaderMaterial = luz.material; s.set_shader_parameter("clara", Vector3(cl[1].r, cl[1].g, cl[1].b)); s.set_shader_parameter("escura", Vector3(cl[2].r, cl[2].g, cl[2].b) * .7)
	chao.material.set_shader_parameter("tom", TRISTE[mundo]); var nv: Array = NEVOA[mundo]; nevoa.material.set_shader_parameter("escura", Vector3(nv[0].r, nv[0].g, nv[0].b)); nevoa.material.set_shader_parameter("clara", Vector3(nv[1].r, nv[1].g, nv[1].b)); _vida()
func _abre_z(n: String, tam: int) -> PackedByteArray: return FileAccess.get_file_as_bytes("res://fundos/%s.fundo" % n).decompress(tam, FileAccess.COMPRESSION_DEFLATE)
# ---- fases, regiões e liberação
func _p(n: int) -> Vector2: var a: Array = m.nos.get(str(n), m.nos["1"]); return Vector2(a[0] * E, a[1] * E)
func _frente(n: int) -> Vector2: return _acha(_p(n) + Vector2(0, 12 * E))
func _id(n: int) -> String: return "%d-%d" % [mundo + 1, n]
func _mundo_aberto(w: int) -> bool: return Dados.jog.abertas.has("%d-1" % w)
func _aberta(n: int) -> bool:
	if n in [23, 99]: return true
	if _praca(): return _mundo_aberto(n)
	if n >= 21: var ex: Array = Loja.PERTO[mundo] if mundo < 9 else [99, 99]; return n < 23 and mundo < 9 and Dados.jog.abertas.has(_id(ex[n - 21]))
	return Dados.jog.abertas.has(_id(n))
func _feita(n: int) -> bool:
	if _praca(): return n in [23, 99] or _mundo_aberto(n)
	return _aberta(n) if n >= 21 else Dados.jog.feitas.has(_id(n))
## porta trancada no caminho da fase 14: precisa da chave vendida no mundo
func _trancada(n: int) -> bool: return mundo < 9 and n == 14 and not Loja.porta_aberta(mundo + 1)
func _nm() -> int: return 10 if _mundo_aberto(10) else 9
func _nos() -> Array: # tudo em que dá para entrar
	if _praca(): return range(1, 11) + [23]
	return Dados.tipos(mundo + 1).keys() + ([21, 22, 23] if mundo < 9 else [23])
func _some(k: int) -> bool: # o que o jogador ainda nem sabe que existe
	if _praca(): return k == 10 and not _mundo_aberto(10)
	if k >= 21 or _aberta(k): return false
	var tp: String = Dados.tipos(mundo + 1)[k]; return tp == "secreta" or k == 13
func _reg(p: Vector2) -> int:
	var x := int(p.x / E / 4); var y := int(p.y / E / 4)
	return 0 if x < 0 or y < 0 or x >= LG or y >= AG else gr[y * LG + x]
func _pisa(p: Vector2) -> bool: var r := _reg(p) & 127; return r > 0 and _aberta(r)
## portais, casinhas e enfeites têm base sólida: uma elipse no chão que o Riky contorna
var corpos := []; var corpos_k := ""
func _corpos() -> Array:
	var ch := "%d_%d_%d" % [mundo, Dados.jog.abertas.size(), Dados.jog.feitas.size()]
	if ch == corpos_k: return corpos
	corpos_k = ch; corpos = []
	for k in _nos():
		if _some(k) or (k > 21): continue
		corpos.append([_p(k) + Vector2(0, -26 if k == 21 else -9) * E, Vector2(66, 21) * E if k == 21 else Vector2(38, 13) * E])
	for a in m.enf:
		if not Dados.jog.feitas.has(_id(int(a[3]))): continue
		var n := "df%d_%d" % [mundo + 1, int(a[0])]; if not Dados.meta.has(n): continue
		var rx := clampf(float(Dados.meta[n].q[0][2]) * .17, 14, 32); corpos.append([Vector2(a[1], a[2] - 5) * E, Vector2(rx, rx * .42) * E])
	corpos = corpos.filter(func(c): # em passagem estreita a base não fecha o caminho
		for a in 16: if _reg(c[0] + Vector2.RIGHT.rotated(a * TAU / 16) * (c[1] + Vector2(18, 16) * E)) & 127 == 0: return false
		return true)
	return corpos
func _bate(p: Vector2, folga := 1.0) -> bool:
	for c in _corpos(): if ((p - c[0]) / c[1]).length_squared() < folga: return true
	return false
func _cabe(p: Vector2) -> bool: return _pisa(p) and not _bate(p)
## encostou numa base: o corpo escorrega em volta dela
func _empurra(a: Vector2) -> void:
	for c in _corpos():
		var q: Vector2 = (pos - c[0]) / c[1]; var l := q.length()
		if l >= 1.0: continue
		var fora: Vector2 = c[0] + (q / l if l > .01 else Vector2.DOWN) * 1.01 * c[1]
		if _pisa(fora) and fora.distance_to(pos) < 4 * E: pos = fora
		elif ((a - c[0]) / c[1]).length() > l: pos = a # nunca entra mais fundo, mas sempre pode sair
## o ponto liberado mais perto de p
func _acha(p: Vector2) -> Vector2:
	if _cabe(p): return p
	for r in range(1, 40):
		for a in 16: var q := p + Vector2.RIGHT.rotated(a * TAU / 16) * r * 6 * E; if _cabe(q): return q
	return p
## duas imagens pequenas dizem ao desenho onde há neblina e onde a cor voltou: a de antes e a de agora
func _figura(fecha: Array, triste: Array) -> ImageTexture:
	var b := PackedByteArray(); b.resize(128 * 72 * 3); var ab := {}
	for i in 128 * 72:
		var k := nn[i]
		if not ab.has(k): ab[k] = [0 if _aberta(k) and not k in fecha else 255, 255 if _feita(k) and not k in triste else 0]
		b[i * 3] = ab[k][0]; b[i * 3 + 1] = ab[k][1]
	var im := Image.create_from_data(128, 72, false, Image.FORMAT_RGB8, b); im.resize(36, 20, Image.INTERPOLATE_TRILINEAR); im.resize(128, 72, Image.INTERPOLATE_CUBIC); return ImageTexture.create_from_image(im)
func _vida(fecha := [], triste := []) -> void:
	var a := _figura(fecha, triste) if fecha or triste else null; var d := _figura([], []); if a == null: a = d
	for c in [chao, nevoa]: c.material.set_shader_parameter("v0", a); c.material.set_shader_parameter("v1", d); c.material.set_shader_parameter("k", 0.0 if fecha or triste else 1.0)
	ver_t = 0.0 if fecha or triste else -1.0
## voltou de uma fase vencida: a câmera passeia até o pedaço que abriu, a neblina sai e a cor volta
func _revela() -> void:
	if novas.is_empty(): return
	var fe := []; var ponte := 0
	for i in novas:
		var a: PackedStringArray = String(i).split("-")
		if int(a[0]) - 1 == mundo: fe.append(int(a[1]))
		else: ponte = int(a[0])
	if mundo < 9: for z in 2: if int(Loja.PERTO[mundo][z]) in fe: fe.append(21 + z)
	_vida(fe, fe + ([no] if _feita(no) else [])); foco = fe.filter(func(k): return k < 21).map(func(k): return _p(k)); foco_t = 0.0; brotou[no] = t + .9
	if ponte > 0: _diz("A ponte do mundo %d abriu na praça!" % ponte)
	elif fe.any(func(k): return k < 21 and Dados.tipos(mundo + 1)[k] == "secreta"): _diz("Uma fase secreta apareceu!")
	elif not fe.is_empty(): _diz("A neblina saiu! O caminho está livre.")
func _alvoy() -> float: return clampf(_olha().y - size.y * .54, 0, maxf(0, 1152 * E - size.y))
func _alvo() -> float: return clampf(_olha().x - size.x * .5, 0, maxf(0, 2048 * E - size.x))
func _olha() -> Vector2: return foco[0] if not foco.is_empty() else pos
# ---- andar
func _process(d: float) -> void:
	t += d; av_t = maxf(0, av_t - d); troca_t = maxf(0, troca_t - d); abre_t = maxf(0, abre_t - d); cav_t = maxf(0, cav_t - d); solta = maxf(0, solta - d); avisou = maxf(0, avisou - d); bau_t = maxf(0, bau_t - d)
	if entrando:
		zoom = minf(1, zoom + d * 3); preso += d
		if preso > 2.5: entrando = false; zoom = 0.0; preso = 0.0 # nunca fica travado entrando
	if ver_t >= 0:
		ver_t += d; var k := smoothstep(.55, 2.3, ver_t)
		for c in [chao, nevoa]: c.material.set_shader_parameter("k", k)
		if ver_t > .55 and ver_t - d <= .55: Som.toca("segredo")
		if ver_t > 2.4: ver_t = -1.0
	if not foco.is_empty():
		foco_t += d
		if foco_t > (2.4 if foco.size() == 1 else 1.7): foco.pop_front(); foco_t = 0.0
	_move(d)
	if solta <= 0: var v := 3.4 if not foco.is_empty() else 6.0; cam = lerpf(cam, _alvo(), 1 - exp(-v * d)); camy = lerpf(camy, _alvoy(), 1 - exp(-v * d))
	for c in [chao, nevoa]: c.material.set_shader_parameter("t", t)
	for z in po: z.t += d
	po = po.filter(func(z): return z.t < .5); queue_redraw(); texto.queue_redraw()
func _livre() -> bool: return not entrando and loja == null and painel == "" and maq == null and foco.is_empty()
func _move(d: float) -> void:
	var v := Vector2.ZERO
	if _livre() and has_focus(): v = Input.get_vector("ui_left", "ui_right", "ui_up", "ui_down")
	if dedo != Vector2.INF: dedo_t += minf(d, .034) # um engasgo não transforma toque em segurar
	if _livre() and dedo != Vector2.INF and (dedo_t > .22 or dedo_d > 16): var q := dedo + Vector2(cam, camy) - pos; if q.length() > 26: v = q.normalized()
	if v.length() > .25: rota.clear(); linha.clear(); solta = 0
	elif not rota.is_empty() and _livre():
		if linha.is_empty() and rota[0] > 0: linha = _traca(pos, _frente(rota[0]))
		if linha.is_empty(): rota.clear(); return
		var falta := (linha[0] as Vector2) - pos
		while falta.length() < 7 * E and not linha.is_empty(): linha.pop_front(); falta = ((linha[0] as Vector2) - pos) if not linha.is_empty() else Vector2.ZERO
		if linha.is_empty(): _chegou()
		else: v = falta.normalized()
	_fisica(v, d); _perto(); _bau()
## corpo do Riky no mapa: força acelera, atrito freia, parede tira velocidade, e o passo segue o chão percorrido
const PASSO_ANDA := 58.0; const PASSO_CORRE := 104.0
func _fisica(v: Vector2, d: float) -> void:
	d = minf(d, .1); var livre := _livre(); var quer := v.length() > .25 and livre; var gelo := _reg(pos) >= 128 and rota.is_empty(); derrapa = maxf(0, derrapa - d)
	corrida = minf(1.0, corrida + d * (4.0 if Input.is_physical_key_pressed(KEY_SHIFT) or Input.is_joy_button_pressed(0, JOY_BUTTON_RIGHT_SHOULDER) else 1.0)) if quer and v.length() > .7 and vr > 60 * E else maxf(0, corrida - d * 4)
	var forca := v.limit_length(1); var teto := lerpf(190.0, 350.0, smoothstep(.35, .95, corrida)) * E
	if quer and not rota.is_empty() and rota.size() == 1: # freia antes de chegar, em vez de parar de uma vez
		var falta: float = pos.distance_to(linha[-1]) if not linha.is_empty() else 0.0; teto = minf(teto, maxf(70 * E, sqrt(2 * 900 * E * falta)))
	var alvo := forca * teto * Vector2(1, .84) if quer else Vector2.ZERO # subir e descer a tela é andar para longe: anda um pouco menos
	var contra := quer and vel.length() > 210 * E and vel.normalized().dot(forca.normalized()) < -.3
	if contra and derrapa <= 0: derrapa = .22; Som.toca("ab_desliza" if gelo else "pousa", 1.3, .35); for i in 5: _poeira(vel.normalized() * 10, 1.2)
	var ac := 1250.0 if quer else 1500.0
	if contra: ac = 2100.0
	if not rota.is_empty(): ac = 2600.0 # no caminho do toque ele contorna as curvas sem abrir demais
	if gelo: ac *= .20 if quer else .11
	vel = vel.move_toward(alvo, ac * E * d)
	if not livre: vel = Vector2.ZERO
	var a := pos
	if vel != Vector2.ZERO:
		var n := maxi(1, ceili(vel.length() * d / (3 * E))); for i in n: var a1 := pos; _passo(vel * d / n); _empurra(a1)
	var real := (pos - a) / maxf(d, .001); if real.length() < vel.length() * .97: vel = vel.lerp(real, 1 - exp(-22 * d)) # encostou: a parede segura, nada de correr no lugar
	vr = lerpf(vr, real.length(), 1 - exp(-24 * d)); anda_q = vr > 16 * E
	# para onde o corpo aponta
	var r := vel if contra or not quer else forca * Vector2(1, .84)
	if r.length() > (.2 if quer and not contra else 25 * E): olha = olha.slerp(r.normalized(), 1 - exp(-18 * d)) if olha.dot(r.normalized()) > -.95 else r.normalized()
	if anda_q or quer: _vista()
	# o pé só avança o que o chão andou
	if anda_q:
		var f0 := fase_p; fase_p = fposmod(fase_p + real.length() * d / (E * (PASSO_CORRE if _correndo() else PASSO_ANDA)), 1.0)
		if int(f0 * 2) != int(fase_p * 2): _pisada(int(fase_p * 2))
	else: fase_p = 0.0
	for z in pegadas: z.t += d
	while pegadas.size() > 26 or (not pegadas.is_empty() and pegadas[0].t > 4.0): pegadas.pop_front()
func _correndo() -> bool: return vr > 232 * E
## escolhe o desenho pela direção, com folga nas divisas para não piscar entre dois
func _vista() -> void:
	var ax := absf(olha.x); var g := rad_to_deg(atan2(absf(olha.y) / .84, ax)); var f := 7.0; var sobe := olha.y < 0; var atual := vista
	var tipo := 0 if g < (24.0 + (f if atual == "lado" else -f)) else (1 if g < (66.0 + (f if atual.ends_with("d") else -f)) else 2)
	vista = "lado" if tipo == 0 else (("costas" if sobe else "frente") + ("d" if tipo == 1 else ""))
	if ax > .12: dir = 1 if olha.x > 0 else -1
const PISO := {1: Color(.86, .68, .36), 2: Color(.93, .97, 1), 4: Color(.42, .34, .34)} # areia, neve e cinza guardam a pegada
func _pisada(pe: int) -> void:
	var cor := _correndo(); Som.toca("pousa", 1.75 if pe == 0 else 1.6, .16 if cor else .09)
	if cor: _poeira(-olha * 5, .75)
	if PISO.has(mundo) and _reg(pos) < 128: pegadas.append({"p": pos + Vector2(-olha.y, olha.x) * (4.0 if pe else -4.0), "o": olha, "t": 0.0})
func _poeira(o: Vector2, e: float) -> void: po.append({"p": pos + o + Vector2(randf_range(-5, 5), randf_range(-3, 2)), "t": 0.0, "e": e, "c": PISO.get(mundo, Color.WHITE)})
func _chegou() -> void:
	var k: int = rota.pop_front(); linha.clear(); _perto()
func _passo(d: Vector2) -> void:
	if _pisa(pos + d): pos += d; return
	if absf(d.x) > .01 and _pisa(pos + Vector2(d.x, 0)): pos.x += d.x; return
	if absf(d.y) > .01 and _pisa(pos + Vector2(0, d.y)): pos.y += d.y; return
	for s in [.8, -.8]: var q := d.rotated(s) * .8; if _pisa(pos + q): pos += q; return # contorna quina
	var r := _reg(pos + d * 3) & 127; if r == 0: r = _reg(pos + d.normalized() * 14 * E) & 127
	if r > 0 and not _aberta(r) and avisou <= 0 and rota.is_empty(): avisou = 2.2; _diz(_motivo(r)); Som.toca("bloco")
## por que a neblina está fechada aqui
func _motivo(r: int) -> String:
	if _praca(): return "Ainda não dá para ver nada daqui." if r == 10 else "Ponte fechada. Vença o castelo do mundo %d." % (r - 1)
	if r >= 21: return "A neblina fecha o caminho. Vença a fase %s." % _id(int(Loja.PERTO[mundo][r - 21])) if _aberta(int(Loja.PERTO[mundo][r - 21])) else "A neblina fecha o caminho por enquanto."
	if _some(r): return "Esta neblina é diferente... tem segredo aqui."
	if mundo == 9: return "Só o portal secreto da %s limpa esta neblina." % _id(r - 1)
	var ab := Dados.viz_abre(mundo + 1)
	for a in ab: if r in ab[a] and _aberta(a): return "A neblina fecha o caminho. Vença a fase %s." % _id(a)
	return "A neblina fecha o caminho por enquanto."
## qual portal está ao alcance
func _perto() -> void:
	var mel := 64.0 * E; var a := -1
	for k in _nos():
		if _some(k) or not _aberta(k): continue
		var q := (_p(k) - pos) * Vector2(1, 1.25); if q.length() < mel: mel = q.length(); a = k
	junto = a > 0
	if a > 0 and a != no:
		no = a; if not _praca() and no < 21: Dados.jog.onde = _id(no)
## baú escondido de cada mundo: moedas de live, uma vez só
func _bau() -> void:
	if _praca() or not m.nos.has("24") or Dados.jog.baus.has(str(mundo + 1)) or pos.distance_to(_p(24)) > 40 * E: return
	var n := 100 + mundo * 50; Dados.jog.baus[str(mundo + 1)] = true; Dados.jog.moedas = mini(9999, int(Dados.jog.moedas) + n); Dados.salva(); bau_t = 1.6; Som.toca("segredo"); _diz("Baú escondido! Você ganhou %d moedas de live." % n)
## caminho a pé até um ponto, só pela parte liberada
func _traca(a: Vector2, b: Vector2) -> Array:
	var ch := "%d_%d_%d" % [mundo, Dados.jog.abertas.size(), Dados.jog.feitas.size()]
	if rot == null or rot_k != ch:
		rot_k = ch; rot = AStarGrid2D.new(); rot.region = Rect2i(0, 0, LG / 2, AG / 2); rot.cell_size = Vector2.ONE; rot.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES; rot.update(); var ab := PackedByteArray(); ab.resize(256); for k in 128: var on := 1 if k > 0 and _aberta(k) else 0; ab[k] = on; ab[k + 128] = on
		for y in AG / 2:
			var i0 := 0; var y0 := y * 2 * LG
			for x in LG / 2 + 1:
				var ok := false; if x < LG / 2: var i := y0 + x * 2; ok = ab[gr[i]] + ab[gr[i + 1]] + ab[gr[i + LG]] + ab[gr[i + LG + 1]] >= 2
				if ok or x == LG / 2:
					if x > i0: rot.fill_solid_region(Rect2i(i0, y, x - i0, 1), true)
					i0 = x + 1
		for c in _corpos():
			var u: float = 8 * E; var r0 := Vector2i(((c[0] - c[1]) / u).floor()); var r1 := Vector2i(((c[0] + c[1]) / u).ceil())
			for y in range(r0.y, r1.y + 1):
				for x in range(r0.x, r1.x + 1):
					var z := Vector2i(x, y); if rot.is_in_boundsv(z) and (((Vector2(z) + Vector2(.5, .5)) * u - c[0]) / c[1]).length() < 1.08: rot.set_point_solid(z, true)
	var ia := _celula(a); var ib := _celula(b); if ia.x < 0 or ib.x < 0: return []
	var l: Array = Array(rot.get_id_path(ia, ib)).map(func(c): return Vector2(c.x * 8 + 4, c.y * 8 + 4) * E); if l.is_empty(): return []
	l.append(b); var r := []; var i := 0; var p := a
	while i < l.size(): # corta as voltas que dá para fazer em linha reta
		var j := mini(l.size() - 1, i + 26)
		while j > i and not _reto(p, l[j]): j -= 1
		p = l[j]; r.append(p); i = j + 1
	return r
func _celula(p: Vector2) -> Vector2i:
	var c := Vector2i(int(p.x / E / 8), int(p.y / E / 8))
	for r in 7: for y in range(-r, r + 1): for x in range(-r, r + 1):
		var q := c + Vector2i(x, y); if maxi(absi(x), absi(y)) == r and rot.is_in_boundsv(q) and not rot.is_point_solid(q): return q
	return Vector2i(-1, -1)
func _reto(a: Vector2, b: Vector2) -> bool:
	var n := ceili(a.distance_to(b) / (4 * E)); for i in range(1, n): if not _cabe(a.lerp(b, float(i) / n)): return false
	return true
func _caminho(b: int) -> Array: return [b] if _aberta(b) and not _traca(pos, _frente(b)).is_empty() else []
# ---- trocar de lugar
func _mundo(w: int, s := 0) -> void:
	if w < 0 or w > PRACA or entrando or w == mundo or loja: return
	if w == 9 and not _mundo_aberto(10): Som.toca("bloco"); _diz("Existe uma cidade secreta. O caminho passa pelas cavernas de joias."); return
	if w < 9 and not _mundo_aberto(w + 1): Som.toca("bloco"); _diz("Vença o castelo do mundo %d para abrir este." % w); return
	var de := mundo; mundo = w; no = 1; if s == -1 and Dados.jog.abertas.has("%d-10" % (w + 1)) and w < 9: no = 10
	rota.clear(); linha.clear(); painel = ""; dedo = Vector2.INF
	if w != PRACA: Dados.jog.onde = _id(no)
	Som.toca("poder"); _monta()
	if w == PRACA: no = de + 1
	pos = _frente(no); cam = _alvo(); camy = _alvoy(); troca_t = .5; _perto()
func _entra() -> void:
	if entrando or loja or maq or not _aberta(no) or pos.distance_to(_p(no)) > 90 * E: return
	rota.clear(); linha.clear()
	if _praca():
		if no == 23: Som.toca("clique"); voltar.emit()
		elif no <= 10: _mundo(no - 1)
		return
	if no == 23: _mundo(PRACA); return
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
func _nome21() -> String:
	if _praca(): return "Casa do Riky  (salvar e sair)" if no == 23 else "Mundo %d  %s" % [no, Dados.MUNDOS[no - 1][0]]
	return {21: "Casa de " + (str(Loja.GENTE[Loja.ONDE[mundo]].nome) if mundo < 9 else ""), 22: "Caverna das Joias  %d/42" % Loja.joias_mundo(mundo + 1), 23: "Praça das Lives"}.get(no, "")
func _larg_fase() -> float:
	if no >= 21 or _praca(): return Dados.fonte.get_string_size(_nome21(), HORIZONTAL_ALIGNMENT_LEFT, -1, 21).x + 40
	var i: Dictionary = info.get(_id(no), {}); return 0.0 if i.is_empty() else Dados.fonte.get_string_size("%s  %s" % [_id(no), i.nome], HORIZONTAL_ALIGNMENT_LEFT, -1, 21).x + 124
func _gui_input(e: InputEvent) -> void:
	if loja: return
	if maq: if (e is InputEventMouseButton or e is InputEventKey or e is InputEventJoypadButton) and e.pressed: maq.pula(); accept_event()
	if maq: return
	if e is InputEventMouseButton and e.button_index == 1:
		if e.pressed: dedo = e.position if e.position.y < size.y - 60 and e.position.y > 46 and painel == "" and not _na_ui(e.position) else Vector2.INF; dedo_t = 0; dedo_d = 0; tocou = e.position
		else:
			if dedo == Vector2.INF or (dedo_t <= .22 and dedo_d <= 16): _clica(tocou)
			dedo = Vector2.INF
	elif e is InputEventMouseMotion and dedo != Vector2.INF: dedo = e.position; dedo_d += e.relative.length()
	for a in ["ui_right", "ui_left", "ui_up", "ui_down"]: if e.is_action_pressed(a): accept_event()
	if e.is_action_pressed("ui_accept"): accept_event(); _confirma()
	elif e.is_action_pressed("ui_cancel"): accept_event(); _sai()
	elif e is InputEventKey and e.pressed and not e.echo:
		if e.keycode == KEY_X: _painel("seg")
		elif e.keycode == KEY_C: _painel("col")
		elif e.keycode == KEY_O: menu.emit()
		elif e.keycode in [KEY_PAGEDOWN, KEY_E]: _ao_lado(1)
		elif e.keycode in [KEY_PAGEUP, KEY_Q]: _ao_lado(-1)
	elif e is InputEventJoypadButton and e.pressed:
		if e.button_index == JOY_BUTTON_X: _painel("seg")
		elif e.button_index == JOY_BUTTON_Y: _painel("col")
		elif e.button_index == JOY_BUTTON_START: menu.emit()
		elif e.button_index == JOY_BUTTON_RIGHT_SHOULDER: _ao_lado(1)
		elif e.button_index == JOY_BUTTON_LEFT_SHOULDER: _ao_lado(-1)
var tocou := Vector2.ZERO
func _na_ui(q: Vector2) -> bool:
	for n in ["voltar", "menu", "esq", "dir", "seg"] + range(_nm()).map(func(i): return "c%d" % i): if _r(n).grow(4).has_point(q): return true
	return false
func _confirma() -> void:
	if painel != "": painel = ""
	elif not foco.is_empty(): foco.clear()
	elif junto: _entra()
func _ao_lado(s: int) -> void:
	if _praca(): _mundo(int(String(Dados.jog.onde).split("-")[0]) - 1); return
	if mundo + s >= 0 and mundo + s <= 9: _mundo(mundo + s, s)
func _painel(s: String) -> void:
	if _praca(): return
	av_t = 0; painel = "" if painel == s else s; Som.toca("clique")
func _sai() -> void:
	if painel != "": painel = ""; Som.toca("bloco"); return
	if not _praca(): _mundo(PRACA); return
	Som.toca("bloco"); voltar.emit()
func _clica(q: Vector2) -> void:
	if painel != "": painel = ""; return
	if _r("jogar").has_point(q) and junto: _entra(); return
	if _r("voltar").has_point(q): _sai(); return
	if _r("menu").has_point(q): menu.emit(); return
	if not _praca():
		if _r("esq").has_point(q) and mundo > 0: _ao_lado(-1); return
		if _r("dir").has_point(q) and mundo < 9 and _mundo_aberto(mundo + 2): _ao_lado(1); return
		if _r("seg").has_point(q): _painel("seg"); return
	for i in _nm(): if _r("c%d" % i).has_point(q): _mundo(i); return
	if q.y > size.y - 56 or q.y < 46 or not _livre(): foco.clear(); return
	var w := q + Vector2(cam, camy); var mel := 60.0 * E; var a := -1
	for k in _nos():
		if _some(k): continue
		var c := _p(k) - Vector2(0, 40 * E); var z := ((w - c) * Vector2(1, .75)).length(); if z < mel: mel = z; a = k
	solta = 0
	if a > 0:
		if not _aberta(a): Som.toca("bloco"); _diz(_motivo(a))
		elif a == no and junto and rota.is_empty(): _entra()
		else: rota = [a]; linha = _traca(pos, _frente(a)); Som.toca("clique"); if linha.is_empty(): rota.clear()
	elif _pisa(w): rota.clear(); linha = _traca(pos, w); if not linha.is_empty(): solto = w; rota = [-1]
	elif _reg(w) & 127 > 0: Som.toca("bloco"); _diz(_motivo(_reg(w) & 127))
var solto := Vector2.ZERO
# ---- desenho
func _im(ci: CanvasItem, n: String, c: Vector2, e := .75, cor := Color.WHITE) -> void: var tx := Dados.textura("ui/" + n); var s := tx.get_size() * e; ci.draw_texture_rect(tx, Rect2(c - s * .5, s), false, cor)
func _draw() -> void:
	var W := size.x; var H := size.y; var z := 1.0 + zoom * zoom * .8; var c0 := Vector2(pos.x - cam, pos.y - camy); var B := Transform2D(0, Vector2(z, z), 0, c0 * (1 - z) - Vector2(cam, camy) * z); Bm = B
	for c in [chao, nevoa]: c.position = B.origin; c.size = Vector2(2048, 1152) * E; c.scale = Vector2(z, z)
	var ve := Rect2(cam - 130, camy - 40, W + 260, H + 230); draw_set_transform_matrix(B)
	for i in 4: # sombras de nuvem passeando pelo terreno
		var nx := fposmod(t * (14 + i * 3) + i * 620, 2048 * E + 500) - 250; draw_set_transform_matrix(B * Transform2D(0, Vector2(1, .42), 0, Vector2(nx, (260 + i * 230) * E))); for z2 in 3: draw_circle(Vector2(z2 * 70 - 70, z2 % 2 * 26), 78 - z2 * 8, Color(.02, .02, .12, .08))
	draw_set_transform_matrix(B)
	if _praca(): var an := Vector2(978, 388) * E; for i in 3: var u := fposmod(t * .45 + i / 3.0, 1.0); draw_arc(an, 26 + u * 150, 0, TAU, 40, Color(.65, .95, 1, .5 * (1 - u)), 4 - u * 2) # a antena transmite para todos os mundos
	_marcas(B)
	var li := [] # tudo na ordem de quem está mais perto da tela
	for k in _nos(): if not _some(k): var p := _p(k); if ve.has_point(p): li.append([p.y - 6 * E, "no", k])
	for a in m.enf: if Dados.jog.feitas.has(_id(int(a[3]))) and not (int(a[3]) == no and ver_t >= 0 and ver_t < .9): var p := Vector2(a[1], a[2]) * E; if ve.has_point(p): li.append([p.y, "enf", a])
	if not _praca() and m.nos.has("24") and (not Dados.jog.baus.has(str(mundo + 1)) or bau_t > 0) and _pisa(_p(24)): li.append([_p(24).y, "bau", 0])
	li.append([pos.y, "riky", 0]); li.sort_custom(func(a, b): return a[0] < b[0])
	for x in li:
		match x[1]:
			"no": _portal(x[2], B)
			"enf": _enfeite(x[2], B)
			"bau": var q := _p(24); var pu := .5 + .5 * sin(t * 4); draw_circle(q + Vector2(0, -20), 30 + pu * 6, Color(1, .9, .4, .16)); _spm("df7_5", 0, q + Vector2(0, -sin(bau_t * 8) * 10 * minf(1, bau_t)), 1, B, .62 + .1 * minf(1, bau_t)); if bau_t > 0: for i in 6: Dados.ic(self, "ui_moeda", q + Vector2(cos(i * 1.05) * 60, -50 - sin(i * 1.05) * 30) * (1.6 - bau_t) + Vector2(0, -20), 20, Color(1, 1, 1, minf(1, bau_t * 2)))
			"riky": _riky(B)
	_vida_mapa(B); _rumo(B); draw_set_transform(Vector2.ZERO)
func _riky(B: Transform2D) -> void:
	for z in po: draw_circle(z.p + Vector2(0, -z.t * 16), (2.5 + z.t * 11) * z.e, Color(z.c, .5 * (1 - z.t * 2)))
	var pd: String = Dados.jog.poder; _carrega_rk(pd); var fm: String = pd if rk.has(pd) else "ricky"; var cor := _correndo(); var an := "parado"; var i := int(t * 2.6); var u := fase_p; var sb := 1.0; var alt := 0.0; var vs := vista
	if entrando: vs = "costas"; an = "anda"; u = fposmod(t * 2.2, 1.0); alt = zoom * 16 * E # entra no portal andando, de costas
	elif anda_q and derrapa <= 0: an = "corre" if cor else "anda"
	elif derrapa > 0: an = "corre"; u = .25
	if an != "parado": i = int(u * 8) % 8; sb = 1.0 - (.16 if an == "corre" else .06) * absf(sin(u * TAU))
	draw_set_transform_matrix(B * Transform2D(0, Vector2(1, .36), 0, pos + Vector2(0, 2))); draw_circle(Vector2.ZERO, 20 * sb, Color(.05, .03, .08, .42)); draw_circle(Vector2.ZERO, 13 * sb, Color(.05, .03, .08, .22)); draw_set_transform_matrix(B)
	var mt: Dictionary = rk[fm]["%s_%s" % [vs, an]]; var q: Array = mt.q[i % mt.q.size()]; var k: float = mt.k * E / .92; var s := (get_viewport().get_final_transform() * get_global_transform_with_canvas()).get_scale().x; var p := B * (pos + Vector2(0, 5 - alt)); if s > 0: p = (p * s).round() / s # para sempre num ponto inteiro da tela
	var z := B.get_scale().x; draw_set_transform_matrix(Transform2D(0, Vector2(k * z * dir, k * z), 0, p)); draw_texture_rect_region(rk_tex[fm], Rect2(-q[4], -q[5], q[2], q[3]), Rect2(q[0], q[1], q[2], q[3])); draw_set_transform_matrix(B)
## só a forma em uso fica carregada
static func _carrega_rk(f: String) -> void:
	if rk.is_empty(): rk = JSON.parse_string(FileAccess.get_file_as_string("res://arte/mapa/rk.json"))
	if not rk.has(f): f = "ricky"
	if not rk_tex.has(f): rk_tex.clear(); rk_tex[f] = load("res://arte/mapa/rk_%s.png" % f)
## marcas dos pés na areia, na neve e na cinza
func _marcas(B: Transform2D) -> void:
	for z in pegadas: var c: Color = PISO[mundo].darkened(.42) if PISO.has(mundo) else Color.BLACK; draw_set_transform_matrix(B * Transform2D(0, Vector2(1, .6), 0, z.p + Vector2(0, 3)) * Transform2D(z.o.angle(), Vector2(1.5, 1), 0, Vector2.ZERO)); draw_circle(Vector2.ZERO, 2.7, Color(c, .42 * clampf(4.0 - z.t, 0, 1)))
	draw_set_transform_matrix(B)
## enfeite que brota quando a fase é vencida; bichos respiram e luzes piscam
func _enfeite(a: Array, B: Transform2D) -> void:
	var p := Vector2(a[1], a[2]) * E; var e := 1.0; var bt: float = brotou.get(int(a[3]), -9.0); var u := clampf((t - bt) / .5, 0, 1); if u < 1: e = sin(u * PI * .5) * (1 + sin(u * PI) * .35)
	if e <= .02: return
	draw_set_transform_matrix(B * Transform2D(0, Vector2(1, .34), 0, p)); draw_circle(Vector2.ZERO, 30 * E * e, Color(.05, .03, .08, .26)); draw_set_transform_matrix(B); var n := "df%d_%d" % [mundo + 1, int(a[0])]
	_spm(n, 0, p, 1, B, e * .92, Color.WHITE, 1 + sin(t * 2.6 + a[0] * 1.7) * .018)
	if n in LUZES: var pu := .5 + .5 * sin(t * 5 + a[0]); draw_circle(p + Vector2(0, LUZES[n] * E), 26 + pu * 5, Color(1, .8, .35, .13)); draw_circle(p + Vector2(0, LUZES[n] * E), 15 + pu * 3, Color(1, .9, .55, .17))
const LUZES := {"df2_2": -44, "df2_5": -70, "df3_2": -60, "df3_3": -22, "df3_4": -40, "df4_2": -70, "df4_3": -60, "df5_4": -90, "df7_1": -60, "df8_2": -88, "df9_4": -52, "df9_5": -84}
## portal, casa do vendedor, caverna ou saída
func _portal(k: int, B: Transform2D) -> void:
	var c := _p(k); var ab := _aberta(k); var u: float = E / .92; draw_set_transform_matrix(B * Transform2D(0, Vector2(1, .36), 0, c + Vector2(0, -6 * E))); draw_circle(Vector2.ZERO, 62 * E, Color(.05, .03, .08, .30)); draw_set_transform_matrix(B)
	if not _praca() and k == 21:
		var qn: String = Loja.ONDE[mundo]; var ca := Color.WHITE if ab else Color(.36, .36, .5); if pos.y < c.y - 8 * E and pos.y > c.y - 130 * E and absf(pos.x - c.x) < 96 * E: ca.a = .45 # o Riky passa por trás
		_spm("casa_%d" % (mundo + 1), 0, c + Vector2(0, -14 * E), 1, B, .98, ca); var pv := c + Vector2(66 * E, 2 * E); _spm("np_" + qn, int(t * 5), pv, 1 if pos.x >= pv.x else -1, B, 1.0, ca)
		if ab: var by := pv.y - 74 * E + sin(t * 3) * 3; draw_rect(Rect2(pv.x - 15, by - 12, 30, 22), Color("1a1030")); draw_rect(Rect2(pv.x - 13, by - 10, 26, 18), Color("fff8ea")); draw_rect(Rect2(pv.x - 3, by + 10, 6, 4), Color("1a1030")); Dados.ic(self, "ui_moeda", Vector2(pv.x, by - 1), 15)
		return
	if not _praca() and k == 22:
		var cheia := Loja.joias_mundo(mundo + 1) >= 42; if cheia: var pu := .5 + .5 * sin(t * 3); draw_circle(c + Vector2(0, -24), 46 + pu * 8, Color(.5, .9, 1, .13)); draw_circle(c + Vector2(0, -24), 30 + pu * 5, Color(.8, .5, 1, .16))
		_spm("mp_cav_a" if cheia else "mp_cav", int(t * 6), c, 1, B, 1.05, Color.WHITE if ab else Color(.45, .45, .58)); draw_rect(Rect2(c.x - 25, c.y + 4, 50, 17), Color("1a1030")); Dados.txt(self, c + Vector2(7, 17), "%d/42" % Loja.joias_mundo(mundo + 1), 12, Color(.7, 1, .8) if cheia else Color.WHITE, 1, 0); Dados.ic(self, "gema_a", c + Vector2(-17, 12), 11); return
	if _praca() and k == 23: return # a casa já está na pintura
	var tp: String = "" if _praca() or k == 23 else Dados.tipos(mundo + 1)[k]; var fe := _feita(k) and k != 23 and not _praca(); var w := k if _praca() else mundo + 1; var n := "pt_praca" if k == 23 else "pt_%d" % w; var e := {"castelo": 1.28, "secreta": .86, "bonus": .82}.get(tp, .92) as float; if _praca(): e = .52
	var b := c + Vector2(0, -8 * E); var mt: Dictionary = Dados.meta[n]; var q: Array = mt.q[0]; var kk: float = mt.k * e * u; var va: Array = mt.vao; var r := Rect2(b.x - q[4] * kk + va[0] * q[2] * kk, b.y - q[5] * kk + va[1] * q[3] * kk, va[2] * q[2] * kk, va[3] * q[3] * kk)
	if _praca() and not ab: return
	var tranca := not _praca() and k != 23 and _trancada(k)
	draw_rect(r.grow(2), Color(.05, .03, .10))
	if ab and not tranca: # luz girando dentro do portal
		var lc: Array = [Color("ffb62e"), Color("fff6c8")] if fe else ([Color("8a3cff"), Color("f0c8ff")] if tp == "secreta" else ([Color("58c8ff"), Color("ffffff")] if k == 23 else LUZP[w - 1])); draw_rect(r, (lc[0] as Color).darkened(.28)); draw_texture_rect_region(_giro(), r, Rect2(int(t * 11 + k * 3) % 16 * 22, 0, 22, 44), lc[1]) # redemoinho pronto em 16 quadros
		var pu := .5 + .5 * sin(t * 3.2 + k); if not fe: draw_circle(r.get_center(), r.size.y * .62 + pu * 6, Color(lc[1], .10)); draw_circle(r.get_center(), r.size.y * .44 + pu * 4, Color(lc[1], .11))
	if tranca: _spm("mp_porta", 0, Vector2(b.x, r.end.y + 4), 1, B, r.size.y / 58.0 / u * 1.02 + (sin(abre_t * PI) * .2 if abre_t > 0 else 0.0))
	_spm(n, 0, b, 1, B, e, Color.WHITE if ab else Color(.34, .34, .48)); var topo: float = b.y - q[5] * kk
	if _praca(): _placa_mundo(c, k); return
	if k == 23: draw_rect(Rect2(c.x - 34, c.y + 3, 68, 19), Color("1a1030")); draw_rect(Rect2(c.x - 32, c.y + 5, 64, 15), Color("2f5fb8")); Dados.txt(self, c + Vector2(0, 17), "PRAÇA", 13, Color.WHITE, 1, 3); return
	if ab: _num(c + Vector2(0, -6), _id(k), ab)
	if tp == "castelo" and ab and not fe: _im(self, "coroa", Vector2(c.x, topo - 14 + sin(t * 2.5) * 3), .8)
	elif tp == "bonus": Dados.ic(self, "moeda", Vector2(c.x, topo - 12 + sin(t * 2.5) * 3), 24)
	elif tp == "secreta": _spm("orbe", int(t * 8), Vector2(c.x, topo - 6 + sin(t * 2) * 2), 1, B, .9, Color("c08aff"))
	elif tp in ["caverna", "forte", "casa", "ar"] and ab and not fe: _spm("mi%d_%s" % [mundo, tp], 0, Vector2(c.x, topo + 6), 1, B, .8)
	if ab and fe: var v := int(Dados.jog.joias.get(_id(k), 0)); for g in 3: _spm("estrela_m", 0 if (v >> g) & 1 else 1, Vector2(c.x + (g - 1) * 18, topo - 4 - (5 if g == 1 else 0)), 1, B)
func _placa_mundo(c: Vector2, k: int) -> void:
	var fe: bool = Dados.jog.feitas.has("%d-%d" % [k, 10 if k < 10 else 8]); draw_rect(Rect2(c.x - 19, c.y + 3, 38, 20), Color("1a1030")); draw_rect(Rect2(c.x - 17, c.y + 5, 34, 16), Color("c98a1e") if fe else Color("6a3fb8")); Dados.txt(self, c + Vector2(0, 18), str(k), 15, Color.WHITE, 1, 3)
static var giro: ImageTexture = null
static func _giro() -> ImageTexture:
	if giro: return giro
	var im := Image.create(22 * 16, 44, false, Image.FORMAT_RGBA8)
	for f in 16: for y in 44: for x in 22:
		var v := Vector2((x + .5) / 11.0 - 1, (y + .5) / 22.0 - 1); var l := v.length(); var s := .5 + .5 * sin(atan2(v.y, v.x) * 2 + l * 6.5 - f * TAU / 16); s = clampf(s * 1.25 - l * .35, 0, 1); im.set_pixel(f * 22 + x, y, Color(1, 1, 1, floorf(maxf(s, 1 - l * 2.6) * 6) / 6))
	giro = ImageTexture.create_from_image(im); return giro
## seta que aponta a próxima fase: em cima do portal ou na beira da tela
func _alvo_no() -> int:
	if _praca(): return prox_mundo()
	var ts := Dados.tipos(mundo + 1); for k in [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14]: if ts.has(k) and _aberta(k) and not Dados.jog.feitas.has(_id(k)) and not _trancada(k): return k
	return 23
func prox_mundo() -> int:
	for k in range(1, 11): if _mundo_aberto(k) and not Dados.jog.feitas.has("%d-%d" % [k, 10 if k < 10 else 8]): return k
	return 0
var sem_rumo := false
func _rumo(_B: Transform2D) -> void:
	var k := _alvo_no(); if sem_rumo or k <= 0 or entrando or (junto and k == no) or not foco.is_empty(): return
	var p := _p(k) + Vector2(0, (-150 if not _praca() else -92) * E + sin(t * 5) * 5); var v := Rect2(cam + 70, camy + 88, size.x - 140, size.y - 170); var c := p; var an := PI / 2
	if not v.has_point(p): c = Vector2(clampf(p.x, v.position.x, v.end.x), clampf(p.y, v.position.y, v.end.y)); an = (_p(k) - c).angle()
	var d := Vector2.RIGHT.rotated(an); var o := d.orthogonal(); for z in 2: var s := 17.0 if z == 0 else 12.0; draw_colored_polygon(PackedVector2Array([c + d * s, c - d * s * .6 + o * s, c - d * s * .6 - o * s]), Color("2a1238") if z == 0 else Color("ffd23a"))
## o mapa vive: bichos passeando, revoada, fumaça, brasas, neve e folhas de cada mundo
func _vida_mapa(B: Transform2D) -> void:
	var w := mundo + 1; var pr := _praca(); var cs: Array = Palco.FOLHA[6 if pr else w]; var Wm := 2048 * E; var Hm := 1152 * E
	# moradores: um inimigo do mundo passeia perto de tres fases ainda nao vencidas
	var fam: Array = [["cogumelo", "abelha"], ["escorpiao", "areia"], ["pinguim", "lobo"], ["aranha", "olho"], ["brasa", "caranguejo"], ["raio", "corvo"], ["slime", "morcristal"], ["patrulha", "drone"], ["cavaleiro", "corvo"], ["cbrato", "cbdrone"], ["abelha", "abelha"]][mundo]
	for i in (0 if pr else 3):
		var k: int = ([3, 6, 9] if mundo < 9 else [3, 5, 7])[i]; if Dados.jog.feitas.has(_id(k)) or not _aberta(k): continue
		var u := sin(t * .55 + i * 2); var voa: bool = fam[i % 2] in Inimigo.VOA; var ps := _p(k) + Vector2((82 + u * 20) * E, 10)
		if voa: draw_set_transform_matrix(B * Transform2D(0, Vector2(1, .34), 0, ps + Vector2(0, 3))); draw_circle(Vector2.ZERO, 11 - sin(t * 2.2 + i) * 1.5, Color(.05, .03, .08, .34)); draw_set_transform_matrix(B); ps.y -= 17 + sin(t * 2.2 + i) * 4
		_spm("mv%d_%d" % [mundo, i] if mundo < 9 else "npm_" + fam[i % 2], int(t * (11 if voa else 8) + i * 3), ps, 1 if cos(t * .55 + i * 2) > 0 else -1, B)
	draw_set_transform_matrix(B)
	# revoada ao longe
	for i in 7:
		var bx := fposmod(t * 58 + i * 34 - absf(i - 3) * 12, Wm + 700) - 350; var by := (90 + mundo * 13 % 60) * E + absf(i - 3) * 13 + sin(t * .7) * 16; var a := sin(t * 9 + i) * 6
		draw_polyline(PackedVector2Array([Vector2(bx - 9, by - a), Vector2(bx, by), Vector2(bx + 9, by - a)]), Color(.08, .06, .16, .85), 2.5)
	for i in 34:
		var sobe := -1.0 if w in [5, 7] else 1.0; var x := fposmod(i * 197.3 - t * (22 + i % 5 * 8) + sin(t + i) * 26, Wm); var y := fposmod(i * 131.7 + t * (26 + i % 4 * 9) * sobe, Hm); var an := t * (1.2 + i % 3 * .5) + i; var c := Color(cs[i % cs.size()])
		if w in [4, 5, 7, 10]: var b := .5 + .5 * sin(t * 2.2 + i * 1.7); draw_circle(Vector2(x, y), 6, Color(c, .18 * b)); draw_circle(Vector2(x, y), 2.4, Color(c.lightened(.3), b))
		elif i % 2 == 0: _spm("folha", int(an * 1.6), Vector2(x, y), 1, B, .85, c)
	draw_set_transform_matrix(B)
func _num(c: Vector2, s: String, ab: bool) -> void: draw_set_transform_matrix(Bm); var q: Array = Dados.meta["plm_%d" % mini(9, mundo + 1) if ab else "placa_c"].q[0]; draw_texture_rect_region(Dados.folha.novos, Rect2((c + Vector2(-21, 13)).snapped(Vector2(1.5, 1.5)), Vector2(42, 19.5)), Rect2(q[0], q[1], q[2], q[3])); Dados.txt(self, c + Vector2(0, 27.5), s, 14, Color("fff1cf"), 1, 0)
var Bm := Transform2D()
## peça da folha nova, na grade de pixel do mapa; p é onde ela pisa
func _spm(n: String, i: int, p: Vector2, d: int, B: Transform2D, e := 1.0, cor := Color.WHITE, sy := 1.0) -> void:
	if not Dados.meta.has(n): return
	var mt: Dictionary = Dados.meta[n]; var q: Array = mt.q[i % mt.q.size()]; var k: float = mt.k * e * E / .92; draw_set_transform_matrix(B * Transform2D(0, Vector2(k * d, k * sy), 0, p.snapped(Vector2(.5, .5)))); draw_texture_rect_region(Dados.fo(mt.get("folha", "novos")), Rect2(-q[4], -q[5], q[2], q[3]), Rect2(q[0], q[1], q[2], q[3]), cor); draw_set_transform_matrix(B)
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
	var nm: String = "Praça das Lives" if _praca() else "%d  %s" % [mundo + 1, Dados.MUNDOS[mundo][0]]; Dados.txt(h, Vector2(62, 34), nm, 24, Color("ffe9a3"), 0, 7)
	for k in _nm():
		var c := _r("c%d" % k); var ab: bool = j.abertas.has("%d-1" % (k + 1)); var on := k == mundo; var q := Rect2(c.position + Vector2(3, 2), Vector2(10, 10)); h.draw_rect(q.grow(2), Color("1a100c")); h.draw_rect(q, Color("ffcb3a") if on else (Color("b57a42") if ab else Color("4a3a30"))); h.draw_rect(Rect2(q.position, Vector2(10, 2)), Color("fff2a0") if on else (Color("e8b878") if ab else Color("64503f")))
	if Controle.atual() != "toque" and j.abertas.has("2-1"): Controle.icone(h, "mundos", Vector2(_r("c%d" % (_nm() - 1)).end.x + 26, 53), 8)
	# vidas, moedas e fases concluídas
	var fe := 0; var tot := 0; if _praca(): tot = _nm(); for k in range(1, tot + 1): fe += 1 if j.feitas.has("%d-%d" % [k, 10 if k < 10 else 8]) else 0
	if not _praca(): tot = Dados.tipos(mundo + 1).size(); for k in Dados.tipos(mundo + 1): fe += 1 if j.feitas.has(_id(k)) else 0
	var x := W - 62.0
	for z in [["estrela", "%d/%d" % [fe, tot]], ["gema_a", str(Loja.joias())], ["ui_moeda", str(int(j.moedas))], ["ui_ricky", str(int(j.vidas))]]: var lt := Dados.fonte.get_string_size(z[1], HORIZONTAL_ALIGNMENT_LEFT, -1, 21).x; Dados.txt(h, Vector2(x - lt, 36), z[1], 21, Color.WHITE, 0, 6); Dados.ic(h, z[0], Vector2(x - lt - 17, 29), 22); x -= lt + 48
	# fase escolhida
	if not junto or entrando: _dica_rumo(h, W, H)
	elif no >= 21 or _praca():
		var lw := _larg_fase(); var r := Rect2(W * .5 - lw * .5 - 56, H - 54, lw, 42); h.draw_style_box(Estilo.arte("caixa", 14), r); Dados.txt(h, Vector2(r.position.x + 20, r.position.y + 28), _nome21(), 21, Color("ffe9a3"), 0, 4); var rj := _r("jogar"); h.draw_style_box(Estilo.arte("ouro", 14), rj); Dados.txt(h, rj.get_center() + Vector2(0, 7.5), "SAIR" if _praca() and no == 23 else ("VISITAR" if no == 21 else "ENTRAR"), 21, Estilo.ESCURO, 1, 0)
	elif not i.is_empty():
		var lw := _larg_fase(); var r := Rect2(W * .5 - lw * .5 - 56, H - 54, lw, 42); h.draw_style_box(Estilo.arte("caixa", 14), r); Dados.txt(h, Vector2(r.position.x + 20, r.position.y + 28), "%s  %s" % [id, i.nome], 21, Color.WHITE if j.feitas.has(id) else Color("ffe9a3"), 0, 4)
		var v := int(j.joias.get(id, 0)); for g in 3: Dados.ic(h, ["gema_v", "gema_a", "gema_l"][g], Vector2(r.end.x - 74 + g * 26, r.get_center().y), 18, Color.WHITE if (v >> g) & 1 else Color(.22, .17, .14, .9))
		var rj := _r("jogar"); h.draw_style_box(Estilo.arte("ouro", 14), rj); Dados.txt(h, rj.get_center() + Vector2(0, 7.5), "ABRIR" if _trancada(no) else "JOGAR", 21, Estilo.ESCURO, 1, 0)
	if mundo > 0 and not _praca(): _seta(h, _r("esq"), -1, true)
	if mundo < 9 and j.abertas.has("%d-1" % (mundo + 2)): _seta(h, _r("dir"), 1, true)
	if Controle.atual() != "toque": Controle.linha(h, Vector2(12, H - 24), [["segredos", "Segredos"], ["colecao", "Joias"]] if not _praca() else [["dir", "Andar"]], 14, 0, 9)
	elif not _praca(): Dados.ic(h, "it_chave%d" % clampi(mundo + 1, 1, 9), Vector2(28, H - 28), 34)
	if painel != "": _mostra(h, W, H)
	if cav_t > 0: h.draw_rect(Rect2(0, 0, W, H), Color(.8, .95, 1, clampf(1.0 - cav_t / .9, 0, 1)))
	if av_t > 0: Dados.txt(h, Vector2(W * .5, 100), av, 21, Color(1, 1, .85, minf(1, av_t * 3)), 1, 7)
	if troca_t > 0: h.draw_rect(Rect2(0, 0, W, H), Color(1, 1, 1, pow(troca_t / .5, 1.5)))
	if zoom > 0: h.draw_rect(Rect2(0, 0, W, H), Color(.05, .02, .12, zoom * .5))
func _dica_rumo(h: Control, W: float, H: float) -> void:
	var k := _alvo_no(); if k <= 0 or entrando: return
	var s: String = ("Próximo mundo: %s" % Dados.MUNDOS[k - 1][0]) if _praca() else ("Tudo vencido aqui! Volte pela praça." if k == 23 else "Próxima fase: %s  %s" % [_id(k), info[_id(k)].nome]); Dados.txt(h, Vector2(W * .5, H - 24), s, 17, Color("ffe9a3"), 1, 6)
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
