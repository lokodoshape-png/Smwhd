extends Control
## Mapa aberto: cada mundo é um vale em que o Riky anda por onde quiser, e a praça central liga os mundos.
## Dentro do mundo dá para ver tudo, mas o Riky só anda onde a luz já chegou: cada fase vencida acende o pedaço dela. A neblina de tempestade só existe na praça, em cima dos mundos fechados.
## Arte, chão e regiões: tools/arte99.py e tools/mapas99.py -> fundos/vale_N.fundo, vale_N_g (chão), vale_N_n (região) e fases/vales.json
signal jogar(id: String); signal voltar; signal menu
const LG := 512; const AG := 288; const PRACA := 10; const G := 2.0
const TRISTE := [Vector3(.66, .70, .86), Vector3(.84, .70, .66), Vector3(.56, .64, .86), Vector3(.74, .66, .92), Vector3(.86, .66, .70), Vector3(.66, .66, .84), Vector3(.62, .60, .82), Vector3(.72, .66, .74), Vector3(.86, .60, .66), Vector3(.62, .58, .84), Vector3(1, 1, 1)]
const NEVOA := [[Color("59639a"), Color("c3cfee")], [Color("8a5a44"), Color("efc99a")], [Color("6d8fc4"), Color("eef6ff")], [Color("2c1f4d"), Color("7f63b0")], [Color("3a1a22"), Color("a5564a")], [Color("7f9fd6"), Color("ffffff")], [Color("35205f"), Color("a987dd")], [Color("4a3a3a"), Color("b79a80")], [Color("260a14"), Color("7d2433")], [Color("1b1440"), Color("5a3f9e")], [Color("8fa6dc"), Color("ffffff")]]
const LUZP := [[Color("38c86a"), Color("d8ffb0")], [Color("ff9a2e"), Color("fff0a0")], [Color("3a9cff"), Color("d8f6ff")], [Color("8a3cff"), Color("e8b8ff")], [Color("ff4a1e"), Color("ffd45a")], [Color("56b8ff"), Color("ffffff")], [Color("e04ad8"), Color("ffd0ff")], [Color("e8a02c"), Color("fff2b0")], [Color("e0123c"), Color("ff9aa8")], [Color("14d8e8"), Color("ff7ae8")]]
static var maquete_vista := false
const ABRE := 1.75 # quanto o vale é maior que os portais e o Riky: é o respiro entre uma fase e outra
var E := 1.47; var U := .84; var mundo := 0; var no := 1; var pos := Vector2.ZERO; var vel := Vector2.ZERO; var rota := []; var linha := []; var t := 0.0; var novas := []; var info := {}; var dados := {}; var m := {}; var dir := 1; var entrando := false; var cam := 0.0; var camy := 0.0; var solta := 0.0; var troca_t := 0.0; var av := ""; var av_t := 0.0; var texto: Control; var luz: ColorRect; var painel := ""; var zoom := 0.0; var preso := 0.0; var toque := false
var junto := true; var chao: TextureRect; var nevoa: ColorRect; var gr := PackedByteArray(); var nn := PackedByteArray(); var rot: AStarGrid2D = null; var rot_k := ""; var ver_t := -1.0; var foco: Array = []; var foco_t := 0.0; var corrida := 0.0; var avisou := 0.0; var po := []; var dedo := Vector2.INF; var dedo_t := 0.0; var dedo_d := 0.0; var anda_q := false; var maq: Maquete = null; var bau_t := 0.0; var brotou := {}; var olha := Vector2.DOWN; var vista := "frente"; var fase_p := 0.0; var vr := 0.0; var pegadas := []; var derrapa := 0.0; static var rk := {}; static var rk_tex := {}
var pela_praca := false
func _praca() -> bool: return mundo == PRACA
func _ready() -> void:
	set_anchors_preset(PRESET_FULL_RECT); focus_mode = FOCUS_ALL; texture_filter = TEXTURE_FILTER_NEAREST; var o: String = Dados.jog.onde; toque = DisplayServer.is_touchscreen_available(); dir_on = toque or OS.get_cmdline_user_args().has("--toque")
	if "-" in o: mundo = int(o.split("-")[0]) - 1; no = int(o.split("-")[1])
	var lug: Dictionary = Dados.jog.get("lugar", {}) if Dados.jog.get("lugar") is Dictionary else {}; var volta_: bool = not pela_praca and novas.is_empty() and lug.get("onde", "") == o and int(lug.get("m", -1)) in range(0, PRACA + 1)
	if volta_: mundo = int(lug.m); no = int(lug.no)
	if pela_praca: no = mundo + 1; mundo = PRACA # quem entra no jogo começa no meio da praça
	for f in JSON.parse_string(FileAccess.get_file_as_string("res://fases/matriz.json")): info[f.id] = f
	dados = JSON.parse_string(FileAccess.get_file_as_string("res://fases/vales.json")); _mede()
	chao = TextureRect.new(); chao.show_behind_parent = true; chao.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; chao.texture_filter = TEXTURE_FILTER_NEAREST; nevoa = ColorRect.new()
	for c in [chao, nevoa]: c.mouse_filter = MOUSE_FILTER_IGNORE; var sm := ShaderMaterial.new(); sm.shader = load("res://efeitos/%s.gdshader" % ("vale" if c == chao else "nevoa")); c.material = sm; add_child(c)
	luz = ColorRect.new(); luz.set_anchors_preset(PRESET_FULL_RECT); luz.mouse_filter = MOUSE_FILTER_IGNORE; var s := ShaderMaterial.new(); s.shader = load("res://efeitos/tela.gdshader"); luz.material = s; s.set_shader_parameter("foco", 0.0); s.set_shader_parameter("vinheta", .30); s.set_shader_parameter("brilho", .24); add_child(luz); luz.visible = Dados.aj.visual
	nuvens = Control.new(); nuvens.set_anchors_preset(PRESET_FULL_RECT); nuvens.mouse_filter = MOUSE_FILTER_IGNORE; nuvens.texture_filter = TEXTURE_FILTER_NEAREST; var sn := ShaderMaterial.new(); sn.shader = load("res://efeitos/nuvens.gdshader"); nuvens.material = sn; add_child(nuvens); move_child(nuvens, nevoa.get_index() + 1); nuvens.draw.connect(_nuvens)
	vulto = Control.new(); vulto.set_anchors_preset(PRESET_FULL_RECT); vulto.mouse_filter = MOUSE_FILTER_IGNORE; vulto.texture_filter = TEXTURE_FILTER_NEAREST; var sv := ShaderMaterial.new(); sv.shader = load("res://efeitos/vulto.gdshader"); vulto.material = sv; add_child(vulto); vulto.draw.connect(_des_vulto)
	texto = Control.new(); texto.set_anchors_preset(PRESET_FULL_RECT); texto.mouse_filter = MOUSE_FILTER_IGNORE; add_child(texto); texto.draw.connect(_texto); _monta(); pos = _frente(no); if pela_praca: pos = _acha(_p(99) + Vector2(0, 34 * U)); olha = Vector2.DOWN; vista = "frente"
	if volta_: pos = _acha(Vector2(float(lug.x), float(lug.y)) * E)
	elif no == 1 and mundo > 0 and not _praca() and not Dados.jog.feitas.has(_id(1)): pos = _frente(23); sai_t = .55 # chegou de viagem: sai andando do portal da praça
	cam = _alvo(); camy = _alvoy(); grab_focus.call_deferred(); _revela()
	if not maquete_vista and novas.is_empty() and OS.get_cmdline_user_args().is_empty(): maquete_vista = true; maq = Maquete.new(); add_child(maq); maq.fim.connect(func(): maq.queue_free(); maq = null; grab_focus()) # a mesa da live: o mapa é uma maquete dela
func _trilha() -> String: return "mapa_%d" % (mundo + 1) if ResourceLoader.exists("res://som/m_mapa_%d.ogg" % (mundo + 1)) else "mapa" # cada mundo tem a sua
func _mede() -> void: var W := size.x if size.x > 10 else get_viewport_rect().size.x; var H := size.y if size.y > 10 else get_viewport_rect().size.y; U = maxf(maxf(W / 2048.0, H / 1152.0), .84); E = U * ABRE
func _monta() -> void:
	Estilo.w = 1 if _praca() else mundo + 1; m = dados[str(mundo + 1)]; Som.musica(_trilha()); gr = _abre_z("vale_%d_g" % (mundo + 1), LG * AG); nn = _abre_z("vale_%d_n" % (mundo + 1), 128 * 72); _corredor(); rot = null; rot_k = ""; chao.texture = Dados.fundo("vale_%d" % (mundo + 1)); vel = Vector2.ZERO; vr = 0.0; pegadas.clear(); mexe.clear(); achou.clear(); perto_mon.clear(); _nasce(); po.clear(); foco = []; brotou.clear()
	var cl: Array = Luz.T["ceu" if _praca() else Dados.MUNDOS[mundo][1]]; var s: ShaderMaterial = luz.material; s.set_shader_parameter("clara", Vector3(cl[1].r, cl[1].g, cl[1].b)); s.set_shader_parameter("escura", Vector3(cl[2].r, cl[2].g, cl[2].b) * .7)
	chao.material.set_shader_parameter("tom", TRISTE[mundo]); var nv: Array = NEVOA[mundo]; for c in [nevoa, nuvens]: c.material.set_shader_parameter("escura", Vector3(nv[0].r, nv[0].g, nv[0].b)); c.material.set_shader_parameter("clara", Vector3(nv[1].r, nv[1].g, nv[1].b))
	_vida()
## o caminho da fase 1 até o portal da praça nunca fecha: o chão em volta dele pertence à fase 1, que está sempre acesa
var corredor := []
func _corredor() -> void:
	corredor = m.get("praca", []).map(func(c): return Vector2(c[0], c[1])); corpos_k = ""
	for i in corredor.size():
		var c: Vector2 = corredor[i] / 4.0; var r := 15 if i > corredor.size() - 3 else 9
		for y in range(maxi(0, int(c.y) - r), mini(AG, int(c.y) + r + 1)): for x in range(maxi(0, int(c.x) - r), mini(LG, int(c.x) + r + 1)):
			var di := Vector2(x, y).distance_to(c); if di <= r and gr[y * LG + x] & 127 > 0 or di <= 4.5: # nunca mais estreito que dois passos
				gr[y * LG + x] = gr[y * LG + x] & 128 | 1
		var q: Vector2 = (corredor[i] / 16.0).floor(); var rn := 3 if r > 9 else 2
		for y in range(maxi(0, int(q.y) - rn), mini(72, int(q.y) + rn + 1)): for x in range(maxi(0, int(q.x) - rn), mini(128, int(q.x) + rn + 1)): if nn[y * 128 + x] > 0: nn[y * 128 + x] = 1
func _abre_z(n: String, tam: int) -> PackedByteArray: return FileAccess.get_file_as_bytes("res://fundos/%s.fundo" % n).decompress(tam, FileAccess.COMPRESSION_DEFLATE)
# ---- fases, regiões e liberação
func _p(n: int) -> Vector2: var a: Array = m.nos.get(str(n), m.nos["1"]); return Vector2(a[0] * E, a[1] * E)
func _frente(n: int) -> Vector2: return _acha(_p(n) + Vector2(0, 12 * U))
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
## só se anda onde a luz já chegou
func _solto(r: int) -> bool: return r > 0 and _aberta(r)
func _pisa(p: Vector2) -> bool: return _solto(_reg(p) & 127)
## portais, casinhas e enfeites têm base sólida: uma elipse no chão que o Riky contorna
var corpos := []; var corpos_k := ""
## chefes vencidos viraram amigos: cada um mora na praça, ao lado da ponte do mundo dele, e puxa conversa
const AMIGO := {1: ["trollzito", ["ok... posso falar baixinho? minha garganta acabou."]], 2: ["moneycoach", ["Eu devolvo tudo! Em doze vezes. Sem juros. Com um jurinho só.", "Não. Por isso eu moro na pirâmide."]], 3: ["climatico", ["Que calor estranho... no rosto...", "Desta vez... eu queria errar."]], 4: ["teorico", ["Eu liguei todos os pontos, Riky. Todos os ataques saem do mesmo lugar.", "Foi sem querer. Vou apagar."]], 5: ["ragegamer", ["Boa partida... vai. Quebrei onze controles por sua causa.", "Ninguém nunca me chamou pra dupla."]], 6: ["guruzinha", ["Espera... tá saindo lágrima de verdade. Que nojo. Isso é SALGADO?"]], 7: ["haterzinho", ["Tá bom. Eu vi todas. Desde a primeira.", "Se contar pra alguém, eu nego em oito contas diferentes."]], 8: ["botnet", ["AFIRMATIVO. E OS OUTROS 3%... CONTINUAVAM ASSISTINDO.", "OS SESSENTA NUNCA SAÍRAM."]]}
var amigos_ := []; var amigos_k := -1
func _amigos() -> Array: # [id, lugar, mundo]
	if not _praca(): return []
	var ch := 0
	for k in AMIGO: if Dados.jog.feitas.has("%d-10" % k): ch |= 1 << int(k)
	if ch == amigos_k: return amigos_
	amigos_k = ch; amigos_ = []; var c := Vector2(986, 652) * E; var usados := [] # o lugar é sorteado para os oito, assim ninguém muda de canto quando outro chega
	for k in AMIGO:
		var base: float = (_p(k) - c).angle(); var lugar: Vector2 = c; var achou := false
		for da in [.3, -.3, .5, -.5, .75, -.75, 1.0, -1.0, 1.3, -1.3, 1.7, -1.7, 2.1, -2.1, 2.5, -2.5, 2.9]:
			for r in [1.0, .84]:
				var p: Vector2 = c + Vector2(cos(base + da) * 238, sin(base + da) * 118) * E * r; var ok: bool = _pisa(p) and _pisa(p + Vector2(26, 0) * U) and _pisa(p - Vector2(26, 0) * U)
				for o in usados: ok = ok and ((p - o) * Vector2(1, 1.5)).length() > 118 * U
				for o in m.get("mon", []): ok = ok and ((p - Vector2(o[1], o[2]) * E) * Vector2(1, 1.5)).length() > 135 * U
				for n in _nos(): ok = ok and p.distance_to(_p(n)) > 84 * U
				if ok: lugar = p; achou = true; break
			if achou: break
		if not achou: continue
		usados.append(lugar)
		if ch & (1 << int(k)): amigos_.append([AMIGO[k][0], lugar, k])
	return amigos_
var amigo_n := {}; var amigo_ja := ""
func _amigo(g: Array, B: Transform2D) -> void:
	var fala_: bool = not quem_fala.is_empty() and quem_fala.get("am", "") == g[0]; var n: String = g[0] + ("_fala" if fala_ else ("_parado" if Dados.meta.has(g[0] + "_parado") else "_anda")); var nq: int = Dados.meta[n].q.size(); var d_ := 1 if pos.x >= g[1].x else -1; var q: Array = Dados.meta[n].q[0]; var e := 78.0 * .92 / (float(q[3]) * float(Dados.meta[n].k))
	_spm(n, (int(t * 7.0) % nq if Som.boca() > .12 or Som.falando <= 0 else 0) if fala_ else (int(t * 6.0) % nq if n.ends_with("_parado") else [0, 0, 1, 1, 0, 0, nq - 1, nq - 1][int(t * 2.0 + g[2]) % 8]), g[1] + Vector2(0, sin(t * 1.8 + g[2]) * .6), d_, B, e)
	var perto: bool = (pos - g[1]).length() < 74 * U
	if perto and amigo_ja != g[0] and quem_fala.is_empty() and loja == null and painel == "" and not entrando:
		amigo_ja = g[0]; var l: Array = AMIGO[g[2]][1]; var k := int(amigo_n.get(g[0], 0)); amigo_n[g[0]] = k + 1; papo = l[k % l.size()]; quem_fala = {"a": g[1], "p": Vector2.ZERO, "topo": g[1] - Vector2(0, 80 * U), "h": 80.0 * U, "am": g[0], "ve": 1.0}; papo_t = 0.0; papo_d = maxf(Som.voz(g[0], papo) + .7, 1.6 + papo.length() * .055); Som.abaixa(.4)
	elif not perto and amigo_ja == g[0]: amigo_ja = ""
## construção própria deste ponto do mapa: o castelo do chefe ou o forte do subchefe (vazio se for um portal comum)
func _constr(k: int) -> String:
	if _praca() or k > 20: return ""
	var n: String = {"castelo": "cas_%d", "forte": "fot_%d"}.get(Dados.tipos(mundo + 1).get(k, ""), "")
	if n == "": return ""
	n = n % (mundo + 1); return n if Dados.meta.has(n) else ""
## largura da construção (0 se este ponto do mapa é um portal comum)
func _larg_cas(k: int) -> float:
	var n := _constr(k)
	if n == "": return 0.0
	var mc: Dictionary = Dados.meta[n]; return float(mc.q[0][2]) * float(mc.k) * CASTELO_E
func _corpos() -> Array:
	var ch := "%d_%d_%d" % [mundo, Dados.jog.abertas.size(), Dados.jog.feitas.size()]
	if ch == corpos_k: return corpos
	corpos_k = ch; corpos = []
	for k in _nos():
		if _some(k) or (k > 21): continue
		var lc_ := _larg_cas(k); if lc_ > 0: corpos.append([_p(k) + Vector2(0, -14) * U, Vector2(lc_ * .40, clampf(lc_ * .12, 13, 20)) * U]); continue
		corpos.append([_p(k) + Vector2(0, -26 if k == 21 else -9) * U, Vector2(66, 21) * U if k == 21 else Vector2(38, 13) * U])
	for a in m.enf:
		if not Dados.jog.feitas.has(_id(int(a[3]))): continue
		var n := "df%d_%d" % [mundo + 1, int(a[0])]; if not Dados.meta.has(n): continue
		var rx := clampf(float(Dados.meta[n].q[0][2]) * .17, 14, 32); corpos.append([Vector2(a[1], a[2]) * E + Vector2(0, -5 * U), Vector2(rx, rx * .42) * U])
	for o in m.get("mon", []): var mt: Dictionary = _mon(o[0]); var rx := minf(float(mt.l) * MK * .44, 74); corpos.append([Vector2(o[1], o[2]) * E + Vector2(0, -2 * U), Vector2(rx, clampf(rx * .34, 9, 22)) * U / .84])
	for q in m.get("mat", []): if int(q[3]) == 1: var rx := clampf(float(Dados.meta[q[0]].q[int(q[4])][2]) * .15, 9, 20); corpos.append([Vector2(q[1], q[2]) * E + Vector2(0, -3 * U), Vector2(rx, rx * .42) * U])
	for g in _amigos(): corpos.append([g[1] + Vector2(0, -3 * U), Vector2(24, 11) * U])
	corpos = corpos.filter(func(c): # em passagem estreita a base não fecha o caminho, e nada fica no meio do caminho da praça
		for z in corredor: if ((z * E - c[0]) / (c[1] + Vector2(20, 14) * U)).length() < 1.0 and c[0].distance_to(_p(1)) > 30 * U and c[0].distance_to(_p(23)) > 30 * U: return false
		for esc in [1.0, .8, .62, .46]: # encostado numa beirada o corpo continua inteiro; só encolhe quando taparia uma passagem dos dois lados
			var muda := 0; var ant := -1; var livre_ := 0
			for a in 25:
				var ok := 1 if _reg(c[0] + Vector2.RIGHT.rotated(a * TAU / 24) * (c[1] * esc + Vector2(18, 16) * U)) & 127 else 0
				if ant >= 0 and ok != ant: muda += 1
				ant = ok; livre_ += ok
			if muda <= 2: c[1] *= esc; return true
		c[1] *= .4
		return true)
	return corpos
func _bate(p: Vector2, folga := 1.0) -> bool:
	for c in _corpos(): if ((p - c[0]) / c[1]).length_squared() < folga: return true
	return false
func _cabe(p: Vector2) -> bool: return _pisa(p) and not _bate(p)
## encostou numa base: o corpo escorrega em volta dela
func _empurra(a: Vector2) -> void:
	for c in _corpos() + vivos.filter(func(z): return z.z < 72 * U and tampa < 1.2).map(func(z): return [z.a + z.p + Vector2(0, -2 * U), Vector2(17, 9) * U]):
		var q: Vector2 = (pos - c[0]) / c[1]; var l := q.length()
		if l >= 1.0: continue
		var fora: Vector2 = c[0] + (q / l if l > .01 else Vector2.DOWN) * 1.01 * c[1]
		if _pisa(fora) and fora.distance_to(pos) < 4 * U: pos = fora
		elif ((a - c[0]) / c[1]).length() > l: pos = a # nunca entra mais fundo, mas sempre pode sair
## o ponto liberado mais perto de p
func _acha(p: Vector2) -> Vector2:
	if _cabe(p): return p
	for r in range(1, 40):
		for a in 16: var q := p + Vector2.RIGHT.rotated(a * TAU / 16) * r * 6 * U; if _cabe(q): return q
	return p
## duas imagens pequenas dizem ao desenho onde está fechado e onde a cor voltou: a de antes e a de agora
func _figura(fecha: Array, triste: Array) -> ImageTexture:
	var b := PackedByteArray(); b.resize(128 * 72 * 3); var ab := {}
	for i in 128 * 72:
		var k := nn[i]
		if not ab.has(k): ab[k] = [0 if _aberta(k) and not k in fecha else 255, 255 if (_aberta(k) or _feita(k)) and not k in fecha else 0] # liberou, acende com a cor inteira
		b[i * 3] = ab[k][0]; b[i * 3 + 1] = ab[k][1]
		if b[i * 3] > 0 and _praca() and _limpa(Vector2(i % 128 + .5, i / 128 + .5) * 16 * E) < .5: b[i * 3] = 0 # sem véu branco na casa, na praça e nas pontes abertas
	if not _praca(): for k in range(1, 15): # o chão em volta de um portal liberado acende inteiro, mesmo colado na beirada do pedaço
		if not m.nos.has(str(k)) or not _aberta(k) or k in fecha: continue
		var c0 := (_p(k) / E / 16.0).floor()
		for y in range(maxi(0, int(c0.y) - 6), mini(72, int(c0.y) + 5)): for x in range(maxi(0, int(c0.x) - 6), mini(128, int(c0.x) + 7)):
			if Vector2(x - c0.x, y - c0.y).length() < 6.0: b[(y * 128 + x) * 3] = 0; b[(y * 128 + x) * 3 + 1] = 255
	var im := Image.create_from_data(128, 72, false, Image.FORMAT_RGB8, b); im.resize(36, 20, Image.INTERPOLATE_TRILINEAR); im.resize(128, 72, Image.INTERPOLATE_CUBIC); campo = [campo[1], im] if campo.size() > 1 else [im, im]; return ImageTexture.create_from_image(im)
# ---- neblina: nuvens de verdade, em fileiras que andam cada uma no seu passo e só existem na praça, em cima dos mundos fechados
var nuvens: Control; var campo := []
const NUV_W := 200; const NUV_H := 104 # nuvens14: 6 nuvens com 8 quadros cada, e a última fileira é a nuvem se desfazendo
func _fechado(p: Vector2, i: int) -> float: # 0 livre, 1 trancado
	var q := p / E / 16.0 - Vector2(.5, .5); var im: Image = campo[i]; var x := clampi(int(floorf(q.x)), 0, 126); var y := clampi(int(floorf(q.y)), 0, 70); var f := Vector2(clampf(q.x - x, 0, 1), clampf(q.y - y, 0, 1))
	return lerpf(lerpf(im.get_pixel(x, y).r, im.get_pixel(x + 1, y).r, f.x), lerpf(im.get_pixel(x, y + 1).r, im.get_pixel(x + 1, y + 1).r, f.x), f.y)
## duas camadas: o fundo desliza sempre (só no miolo, coberto pela frente) e a frente balança devagar em volta do próprio lugar.
## Assim nenhuma nuvem nasce nem some à vista; só quando uma fase abre é que elas sobem e se desfazem.
## Tempestade: o clarão corre por dentro das nuvens perto do raio, e o raio fica atrás da fileira da frente.
var raios := []; var raio_t := 1.2
func _tempestade(d: float) -> void:
	for r in raios: r.t += d
	raios = raios.filter(func(r): return r.t < r.dura)
	raio_t -= d; if raio_t > 0 or campo.is_empty() or not _praca(): return
	raio_t = randf_range(.9, 3.2)
	for k in 8:
		var p := Vector2(cam + randf() * size.x, camy + size.y * randf_range(.12, .80)); if _fechado(p, 1) < .85: continue
		var cai := randf() < .6; raios.append({"p": p, "t": 0.0, "dura": .72 if cai else 1.1, "cai": cai, "s": randf() * 99, "alt": randf_range(95, 165) * U, "lado": randf_range(-40, 40) * U})
		if cai and Som.has_method("toca"): Som.toca("trovao_longe")
		return
func _clarao(r: Dictionary) -> float: # duas piscadas e um rastro que apaga
	var u: float = r.t
	if r.cai: return maxf(maxf(1.0 - absf(u - .10) / .07, .85 - absf(u - .24) / .06), .75 * (1.0 - (u - .24) / .48) if u > .24 else 0.0)
	return maxf(0, sin(u / 1.1 * PI)) * (.45 + .35 * float(int(u * 17 + r.s) % 3 != 0))
func _risca(r: Dictionary) -> void: # raio em pontos grandes, com galhos; muda de desenho a cada piscada
	var u: float = r.t; if not r.cai or u < .04 or u > .46: return
	var q := 2.0 * U; var fase := int(u / .055); var al := clampf((.46 - u) / .16, 0, 1) * (1.0 if fase % 3 != 1 or u < .12 else .35); var desce := clampf((u - .04) / .07, 0, 1); var alvo: Vector2 = Vector2(r.lado, r.alt) ; var tr := [[Vector2.ZERO, alvo, 1.0, r.s + fase / 3]]
	for g in 3: var c0 := .25 + g * .2; tr.append([alvo * c0, alvo * c0 + Vector2((1 if _acaso(r.s + g) > .5 else -1) * (22 + 26 * _acaso(r.s + g * 3.1)), 26 + 22 * _acaso(r.s + g * 7.7)) * U, .55, r.s + 20 + g + fase / 3])
	for z in tr:
		if z[2] < 1 and desce < .9: continue
		var ant: Vector2 = z[0]; var n := 9 if z[2] == 1 else 5; var ult := int(ceilf(n * desce))
		for i in range(1, ult + 1):
			var f := float(i) / n; var pt: Vector2 = (z[0] as Vector2).lerp(z[1], f) + Vector2((_acaso(z[3] * 3.3 + i * 1.7) - .5) * 26 * U * sin(f * PI) * z[2] + (_acaso(i + z[3]) - .5) * 9 * U, 0)
			var L := maxi(1, int(maxf(absf(pt.x - ant.x), absf(pt.y - ant.y)) / q))
			for j in L:
				var w: Vector2 = r.p + ((ant.lerp(pt, float(j) / L)) / q).round() * q; var m: float = 1.0 if z[2] == 1 else .6
				if z[2] == 1: nuvens.draw_rect(Rect2(w - Vector2(q, 0) * 2, Vector2(q * 6, q)), Color(0, 0, 1, .28 * al)); nuvens.draw_rect(Rect2(w - Vector2(q, 0), Vector2(q * 4, q)), Color(.35, 0, 1, .9 * al))
				nuvens.draw_rect(Rect2(w, Vector2(q * (2 if z[2] == 1 else 1.5), q)), Color(m, 0, 1, al))
			ant = pt
## torre, disco da praça, casa do Riky e a ponte dela ficam sempre à vista (as medidas contam o tamanho da nuvem)
func _limpa(p: Vector2) -> float:
	var q := p / E; var a := 1.0
	a = minf(a, smoothstep(1.0, 1.30, ((q - Vector2(978, 612)) / Vector2(410, 236)).length())) # disco
	a = minf(a, smoothstep(1.0, 1.30, ((q - Vector2(978, 420)) / Vector2(200, 130)).length())) # torre
	a = minf(a, smoothstep(1.0, 1.35, ((q - Vector2(210, 620)) / Vector2(235, 165)).length())) # casa
	for w in range(1, 11): # mundo aberto: a ilha e a ponte dele ficam sem nuvem nenhuma
		if not _mundo_aberto(w): continue
		var n := _p(w) / E; a = minf(a, smoothstep(1.0, 1.25, ((q - n - Vector2(0, 20)) / Vector2(300, 250)).length())); a = minf(a, smoothstep(170.0, 225.0, (q - Vector2(0, 45)).distance_to(Geometry2D.get_closest_point_to_segment(q - Vector2(0, 45), n, Vector2(978, 612)))))
	return minf(a, smoothstep(165.0, 220.0, (q - Vector2(0, 45)).distance_to(Geometry2D.get_closest_point_to_segment(q - Vector2(0, 45), Vector2(210, 612), Vector2(700, 612)))))
func _nuvens() -> void:
	if campo.is_empty(): return
	var tx := Dados.textura("mapa/nuvens14"); var o := Vector2(cam, camy); var K := smoothstep(.55, 2.3, ver_t) if ver_t >= 0 else 1.0; var e := 2.0 * U; var cl := raios.map(_clarao)
	nuvens.draw_set_transform_matrix(Bm); var livres := []
	for k in (range(1, 24) if not _praca() else []): if k != 21 and k != 22 and k < 15 and _aberta(k): var g := _p(k) + Vector2(0, -44 * U); if Rect2(o, size).grow(200 * U).has_point(g): livres.append(g) # nenhuma nuvem tampa portal aberto
	for cd in 2:
		var alt := (84.0 if cd == 0 else 60.0) * U; var passo := (270.0 if cd == 0 else 205.0) * U; var r0 := int(floorf((o.y - 70 * U) / alt)); var r1 := int(ceilf((o.y + size.y + 150 * U) / alt))
		for r in range(r0, r1 + 1):
			if cd == 1: for z in raios: if int(floorf((z.p.y + z.alt) / alt)) + 1 == r: _risca(z)
			var fr := _acaso(r * 3.7 + cd * 5.1); var anda := t * (3.0 + fr * 3.0) * U + fr * 900.0 if cd == 0 else fr * passo; var vento := sin(t * .16 + r * .55) * 30 * U; var i0 := int(floorf((o.x - 230 * U - anda) / passo)); var i1 := int(ceilf((o.x + size.x + 230 * U - anda) / passo))
			for i in range(i0, i1 + 1):
				var a := _acaso(i * 7.31 + r * 1.93 + cd * 3.3); var b := _acaso(i * 2.17 + r * 9.1 + cd * 1.7); var p := Vector2(i * passo + anda + (a - .5) * passo * .4, r * alt + (b - .5) * alt * .6)
				var f1 := _fechado(p, 1); var f0 := _fechado(p, 0) if K < 1.0 else f1; var f := lerpf(f0, f1, K); var al := smoothstep(.72, .98, f) * .50 if cd == 0 else smoothstep(.40, .62, f) * .80
				if al < .03: continue
				var abre := maxf(0, f0 - f1) * K; var perto := (p - pos).length(); al *= .05 + .95 * smoothstep(150 * U, 330 * U, perto) # abre espaço em volta do Riky
				for g in livres: al *= .06 + .94 * smoothstep(74 * U, 138 * U, ((p - g) * Vector2(.8, 1)).length())
				if K >= 1.0 or cd == 1: al *= _limpa(p)
				if al < .03: continue
				var qual := (int(a * 97) % 4) if f > .86 else 2 + int(a * 97) % 4; var tam := Vector2(NUV_W, NUV_H) * e * (1.22 + b * .3); var luzr := 0.0
				var qd := int(t * (4.2 + a * 1.6) + b * 8) % 8 # cada nuvem borbulha no seu passo
				if abre > .06: qual = 6; qd = mini(7, int((abre - .06) * 9)) # abrindo: vira fiapos e some
				if cd == 1: p += Vector2(vento + sin(t * .11 + b * TAU) * 12 * U, sin(t * .23 + a * TAU) * 3 * U)
				for z in raios.size(): luzr = maxf(luzr, cl[z] * (1.0 - smoothstep(40 * U, 300 * U, (p - raios[z].p).length())))
				nuvens.draw_texture_rect_region(tx, Rect2(p - Vector2(tam.x * .5, tam.y * .75 + abre * 46 * U), Vector2(tam.x * (1 if b > .5 else -1), tam.y)), Rect2(qd * NUV_W, qual * NUV_H, NUV_W, NUV_H), Color(1, luzr, 0, al))
	for k in 90: # chuva fina debaixo das nuvens
			var v := 1.0 + k % 3 * .3; var x := o.x + fposmod(k * 137.3 - t * 70 * v, size.x + 60) - 30; var y := o.y + fposmod(k * 71.9 + t * 430 * v, size.y + 40) - 20
			if _fechado(Vector2(x, y), 1) > .6: for j in 4: nuvens.draw_rect(Rect2((Vector2(x - j * 1.0 * U, y + j * 4 * U) / (2 * U)).round() * 2 * U, Vector2(2, 4) * U), Color(.45, 0, 1, .30 * (1.0 - j * .15)))
var muda := {} # pedaços que estão acendendo agora: 0 estava fechado, 1 estava sem cor
func _vida(fecha := [], triste := []) -> void:
	muda = {}; for k in triste: muda[int(k)] = 1
	for k in fecha: muda[int(k)] = 0
	nevoa.visible = _praca(); nuvens.visible = _praca(); var or_ := (_p(no) + Vector2(0, -20 * U)) / Vector2(2048, 1152) / E; chao.material.set_shader_parameter("origem", or_); chao.material.set_shader_parameter("escuro", 0.0 if _praca() else 1.0)
	campo = []; var a := _figura(fecha, triste) if fecha or triste else null; var d := _figura([], []); if a == null: a = d; campo = [campo[1], campo[1]]
	for c in [chao, nevoa]: c.material.set_shader_parameter("v0", a); c.material.set_shader_parameter("v1", d); c.material.set_shader_parameter("k", 0.0 if fecha or triste else 1.0)
	ver_t = 0.0 if fecha or triste else -1.0
## voltou de uma fase vencida: a câmera passeia até o pedaço que abriu, uma onda de luz sai do portal vencido e a cor volta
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
	elif not fe.is_empty(): _diz("As luzes voltaram! O caminho está livre.")
func _alvoy() -> float: return clampf(_olha().y - size.y * .54, 0, maxf(0, 1152 * E - size.y))
func _alvo() -> float: return clampf(_olha().x - size.x * .5, 0, maxf(0, 2048 * E - size.x))
func _olha() -> Vector2: return foco[0] if not foco.is_empty() else pos
# ---- andar
func _process(d: float) -> void:
	if not entrando and pos != Vector2.ZERO: Dados.jog.lugar = {"m": mundo, "no": no, "x": pos.x / E, "y": pos.y / E, "onde": Dados.jog.onde} # o Continuar volta exatamente aqui
	t += d; av_t = maxf(0, av_t - d); troca_t = maxf(0, troca_t - d); abre_t = maxf(0, abre_t - d); cav_t = maxf(0, cav_t - d); solta = maxf(0, solta - d); avisou = maxf(0, avisou - d); bau_t = maxf(0, bau_t - d)
	if entrando:
		zoom = minf(1, zoom + d * 3); preso += d
		if preso > 2.5: entrando = false; zoom = 0.0; preso = 0.0 # nunca fica travado entrando
	if ver_t >= 0:
		ver_t += d; var k := smoothstep(.55, 2.3, ver_t)
		for c in [chao, nevoa]: c.material.set_shader_parameter("k", k)
		if ver_t > .55 and ver_t - d <= .55: Som.toca("segredo")
		if ver_t > 3.6: ver_t = -1.0
	if not foco.is_empty():
		foco_t += d
		if foco_t > (3.7 if foco.size() == 1 else 2.0): foco.pop_front(); foco_t = 0.0
	_tempestade(d); _passagem(d); _move(d)
	if solta <= 0: var v := 3.4 if not foco.is_empty() else 6.0; cam = lerpf(cam, _alvo(), 1 - exp(-v * d)); camy = lerpf(camy, _alvoy(), 1 - exp(-v * d))
	for c in [chao, nevoa]: c.material.set_shader_parameter("t", t)
	for z in po: z.t += d
	po = po.filter(func(z): return z.t < .5); queue_redraw(); texto.queue_redraw(); nuvens.queue_redraw()
func _livre() -> bool: return not entrando and passa_t < 0 and loja == null and painel == "" and maq == null and foco.is_empty()
## direcional na tela: oito direções e força pela distância; o dedo que nasce nele continua sendo dele
var dir_i := -1; var dir_v := Vector2.ZERO; var dir_on := false
func _dir_c() -> Vector2: var k: float = Dados.aj.toque; return Vector2(112 * k + 18, size.y - 96 * k - 12)
func _dir_r() -> float: return 92.0 * Dados.aj.toque
func _no_dir(q: Vector2) -> bool: return dir_on and painel == "" and q.distance_to(_dir_c()) < _dir_r() * 1.25
## perto de uma das oito direções, vai reto nela: o dedo nunca fica exatamente na linha
func _firma(v: Vector2) -> Vector2:
	var l := v.length(); if l < .01: return v
	var a := v.angle(); var q := snappedf(a, PI / 4); return Vector2.from_angle(q if absf(angle_difference(a, q)) < .30 else a) * l
func _input(e: InputEvent) -> void:
	if loja or maq: dir_i = -1; return
	if e is InputEventScreenTouch:
		dir_on = true; var q: Vector2 = get_global_transform_with_canvas().affine_inverse() * e.position
		if e.pressed and dir_i < 0 and _no_dir(q): dir_i = e.index; _dir_vai(q); dedo = Vector2.INF
		elif not e.pressed and e.index == dir_i: dir_i = -1; dir_v = Vector2.ZERO
	elif e is InputEventScreenDrag and e.index == dir_i: _dir_vai(get_global_transform_with_canvas().affine_inverse() * e.position)
func _dir_vai(q: Vector2) -> void: var o := (q - _dir_c()) / _dir_r(); dir_v = Vector2.ZERO if o.length() < .16 else o.limit_length(.62) / .62
func _notification(w: int) -> void: if w == NOTIFICATION_APPLICATION_FOCUS_OUT or w == NOTIFICATION_APPLICATION_PAUSED: dir_i = -1; dir_v = Vector2.ZERO; dedo = Vector2.INF
func _des_dir(h: Control) -> void:
	if not dir_on or not _livre(): return
	var a: float = clampf(Dados.aj.opaco + .25, .2, 1); var c := _dir_c(); var rr := _dir_r(); h.draw_circle(c, rr * .96, Color(.08, .05, .18, a * .45)); h.draw_texture_rect(Dados.textura("ui/b_base"), Rect2(c - Vector2(rr, rr), Vector2(rr, rr) * 2), false, Color(1, 1, 1, a))
	var b := rr * .46; var v := c + dir_v * rr * .42; h.draw_texture_rect(Dados.textura("ui/b_bola"), Rect2(v - Vector2(b, b), Vector2(b, b) * 2), false, Color(1.25, 1.2, 1) if dir_i >= 0 else Color(1, 1, 1, a))
func _move(d: float) -> void:
	if not _pisa(pos) and passa_t < 0 and rota.is_empty(): pos = _acha(pos) # rede de segurança: nunca fica fora do chão
	var v := Vector2.ZERO
	if _livre() and has_focus(): v = Input.get_vector("ui_left", "ui_right", "ui_up", "ui_down")
	if dedo != Vector2.INF: dedo_t += minf(d, .034) # um engasgo não transforma toque em segurar
	if _livre() and not dir_on and dedo != Vector2.INF and (dedo_t > .22 or dedo_d > 16): var q := dedo + Vector2(cam, camy) - pos; if q.length() > 26: v = _firma(q.normalized())
	if _livre() and dir_i >= 0: v = _firma(dir_v)
	if sai_t > .12: v = Vector2.DOWN * .8
	if v.length() > .25: rota.clear(); linha.clear(); solta = 0
	elif not rota.is_empty() and _livre():
		if linha.is_empty() and rota[0] > 0: linha = _traca(pos, _frente(rota[0]))
		if linha.is_empty(): rota.clear(); return
		var falta := (linha[0] as Vector2) - pos
		while falta.length() < 7 * U and not linha.is_empty(): linha.pop_front(); falta = ((linha[0] as Vector2) - pos) if not linha.is_empty() else Vector2.ZERO
		if linha.is_empty(): _chegou()
		else: v = falta.normalized()
	_fisica(v, d); _perto(); _bau(); _mexe_mato(d); _percebe(d)
## corpo do Riky no mapa: força acelera, atrito freia, parede tira velocidade, e o passo segue o chão percorrido
const PASSO_ANDA := 58.0; const PASSO_CORRE := 116.0
func _fisica(v: Vector2, d: float) -> void:
	d = minf(d, .1); var livre := _livre() or sai_t > .12; var quer := v.length() > .25 and livre; var gelo := _reg(pos) >= 128 and rota.is_empty(); derrapa = maxf(0, derrapa - d)
	corrida = minf(1.0, corrida + d * (4.0 if Input.is_physical_key_pressed(KEY_SHIFT) or Input.is_joy_button_pressed(0, JOY_BUTTON_RIGHT_SHOULDER) else 1.0)) if quer and v.length() > .7 and vr > 60 * U else maxf(0, corrida - d * 4)
	var forca := v.limit_length(1); var teto := lerpf(205.0, 400.0, smoothstep(.35, .95, corrida)) * U
	if quer and not rota.is_empty() and rota.size() == 1: # freia antes de chegar, em vez de parar de uma vez
		var falta: float = pos.distance_to(linha[-1]) if not linha.is_empty() else 0.0; teto = minf(teto, maxf(70 * U, sqrt(2 * 900 * U * falta)))
	var alvo := forca * teto * Vector2(1, .84) if quer else Vector2.ZERO # subir e descer a tela é andar para longe: anda um pouco menos
	var contra := quer and vel.length() > 210 * U and vel.normalized().dot(forca.normalized()) < -.3
	if contra and derrapa <= 0: derrapa = .22; Som.toca("ab_desliza" if gelo else "pousa", 1.3, .35); for i in 5: _poeira(vel.normalized() * 10, 1.2)
	var ac := 1250.0 if quer else 1500.0
	if contra: ac = 2100.0
	if not rota.is_empty(): ac = 2600.0 # no caminho do toque ele contorna as curvas sem abrir demais
	if gelo: ac *= .20 if quer else .11
	vel = vel.move_toward(alvo, ac * U * d)
	if not livre: vel = Vector2.ZERO
	var a := pos
	if vel != Vector2.ZERO:
		var n := maxi(1, ceili(vel.length() * d / (3 * U))); for i in n: var a1 := pos; _passo(vel * d / n); _empurra(a1)
	var real := (pos - a) / maxf(d, .001); if real.length() < vel.length() * .97: vel = vel.lerp(vel.normalized() * maxf(0, real.dot(vel.normalized())), 1 - exp(-22 * d)) # encostou: a parede segura, nada de correr no lugar
	vr = lerpf(vr, real.length(), 1 - exp(-24 * d))
	if rota.is_empty() or linha.is_empty(): preso_r = 0.0; rumo_d = INF
	else: # só conta como andar se chegar mais perto do próximo ponto: tremer na quina não vale
		var fa: float = pos.distance_to(linha[0]); if linha[0] != rumo_p: rumo_p = linha[0]; rumo_d = INF; if preso_r < .4: preso_r = 0.0
		if fa < rumo_d - 2 * U: rumo_d = fa; preso_r = maxf(0, preso_r - d * 4)
		else: preso_r += d
	if preso_r > .4 and int(preso_r / .4) != int((preso_r - d) / .4): var l2 := _traca(pos, linha[-1], true); if not l2.is_empty(): linha = l2
	if preso_r > 1.0 and not linha.is_empty() and pos.distance_to(linha[0]) < 26 * U and _pisa(linha[0]): pos = pos.move_toward(linha[0], 130 * U * d) # enroscou numa quina: refaz o resto passo a passo, pelo meio do chão
	anda_q = vr > 16 * U
	# para onde o corpo aponta
	var r := vel if contra or not quer else forca * Vector2(1, .84)
	if r.length() > (.2 if quer and not contra else 25 * U): olha = olha.slerp(r.normalized(), 1 - exp(-18 * d)) if olha.dot(r.normalized()) > -.95 else r.normalized()
	if anda_q or quer: _vista()
	# o pé só avança o que o chão andou
	if anda_q:
		var f0 := fase_p; fase_p = fposmod(fase_p + real.length() * d / (U * (PASSO_CORRE if _correndo() else PASSO_ANDA)), 1.0)
		if int(f0 * 2) != int(fase_p * 2): _pisada(int(fase_p * 2))
	else: fase_p = 0.0
	for z in pegadas: z.t += d
	while pegadas.size() > 26 or (not pegadas.is_empty() and pegadas[0].t > 4.0): pegadas.pop_front()
func _correndo() -> bool: return vr > 262 * U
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
var desvio := 0.0 # quanto já escorregou de lado numa quina; andar para a frente zera
func _passo(d: Vector2) -> void:
	if _pisa(pos + d): pos += d; desvio = maxf(0, desvio - d.length()); return
	if not rota.is_empty(): desvio = 0
	var r := _reg(pos + d * 3) & 127; if r == 0: r = _reg(pos + d.normalized() * 14 * U) & 127
	if r > 0 and not _solto(r) and avisou <= 0 and rota.is_empty(): avisou = 2.2; _diz(_motivo(r)); Som.toca("bloco")
	if absf(d.x) > .25 * d.length() and _pisa(pos + Vector2(d.x, 0)): pos.x += d.x; return
	if absf(d.y) > .25 * d.length() and _pisa(pos + Vector2(0, d.y)): pos.y += d.y; return
	# quina: só desvia se logo ali ao lado o caminho em frente estiver livre; parede ou borda do escuro seguram de verdade
	var fr := d.normalized(); var la := fr.orthogonal(); for k in [4.0, 8.0, 12.0, 16.0]:
		for z in [1.0, -1.0]: if desvio < 20 * U and _pisa(pos + la * z * k * U + fr * 7 * U) and _pisa(pos + la * z * d.length()): pos += la * z * d.length() * .8; desvio += d.length() * .8; return
## por que isto ainda está fechado
func _motivo(r: int) -> String:
	if _praca(): return "Ainda não dá para ver nada daqui." if r == 10 else "Mundo fechado. Vença o castelo do mundo %d." % (r - 1)
	if _some(r): return "Este pedaço apagado é diferente... tem segredo aqui."
	var ab := Dados.viz_abre(mundo + 1); var q := -1
	if r >= 21: q = int(Loja.PERTO[mundo][r - 21])
	elif mundo == 9: return "Só o portal secreto da %s acende esta fase." % _id(r - 1)
	else: for a in ab: if r in ab[a] and _aberta(a): return "Ainda apagado. Vença a fase %s para acender aqui." % _id(a)
	if q > 0 and _aberta(q): return "Ainda apagado. Vença a fase %s para acender aqui." % _id(q)
	return "Ainda apagado. Vença as fases anteriores para acender aqui."
## portal apagado bem na frente do Riky, mais perto que qualquer aberto
func _apagado() -> int:
	var mel := 58.0 * U; var a := -1
	for k in _nos():
		if _some(k): continue
		var q := ((_p(k) - pos) * Vector2(1, 1.25)).length(); if q < mel: mel = q; a = -1 if _aberta(k) else k
	return a
## qual portal está ao alcance
func _perto() -> void:
	var mel := 64.0 * U; var a := -1
	for k in _nos():
		if _some(k) or not _aberta(k): continue
		var q := (_p(k) - pos) * Vector2(1, 1.25); if q.length() < mel: mel = q.length(); a = k
	junto = a > 0
	if a > 0 and a != no:
		no = a; if not _praca() and no < 21: Dados.jog.onde = _id(no)
## baú escondido de cada mundo: moedas de live, uma vez só
func _bau() -> void:
	if _praca() or not m.nos.has("24") or Dados.jog.baus.has(str(mundo + 1)) or pos.distance_to(_p(24)) > 40 * U: return
	var n := 100 + mundo * 50; Dados.jog.baus[str(mundo + 1)] = true; Dados.jog.moedas = mini(9999, int(Dados.jog.moedas) + n); Dados.salva(); bau_t = 1.6; Som.toca("segredo"); _diz("Baú escondido! Você ganhou %d moedas de live." % n)
## caminho a pé até um ponto, só pela parte liberada
var rumo_p := Vector2.INF; var rumo_d := INF
var rot_f := false # grade folgada: só quando a justa não acha passagem
func _traca(a: Vector2, b: Vector2, miudo := false) -> Array:
	var l0 := _traca1(a, b, miudo)
	if l0.is_empty(): rot_f = true; rot_k = ""; l0 = _traca1(a, b, miudo); rot_f = false; rot_k = ""
	return l0
func _traca1(a: Vector2, b: Vector2, miudo: bool) -> Array:
	var ch := "%d_%d_%d" % [mundo, Dados.jog.abertas.size(), Dados.jog.feitas.size()]
	if rot == null or rot_k != ch:
		rot_k = ch; rot = AStarGrid2D.new(); rot.region = Rect2i(0, 0, LG / 2, AG / 2); rot.cell_size = Vector2.ONE; rot.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES; rot.update(); var ab := PackedByteArray(); ab.resize(256); for k in 128: var on := int(_solto(k)); ab[k] = on; ab[k + 128] = on
		for y in AG / 2:
			var i0 := 0; var y0 := y * 2 * LG
			for x in LG / 2 + 1:
				var ok := false; if x < LG / 2: var i := y0 + x * 2; ok = ab[gr[i]] + ab[gr[i + 1]] + ab[gr[i + LG]] + ab[gr[i + LG + 1]] >= (4 if not rot_f else 2)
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
		while j > i and (miudo or not _reto(p, l[j])): j -= 1
		p = l[j]; r.append(p); i = j + 1
	return r
func _celula(p: Vector2) -> Vector2i:
	var prim := Vector2i(-1, -1)
	var c := Vector2i(int(p.x / E / 8), int(p.y / E / 8))
	for r in 7: for y in range(-r, r + 1): for x in range(-r, r + 1):
		var q := c + Vector2i(x, y); if maxi(absi(x), absi(y)) == r and rot.is_in_boundsv(q) and not rot.is_point_solid(q):
			if _reto(p, Vector2(q.x * 8 + 4, q.y * 8 + 4) * E): return q
			if prim.x < 0: prim = q
	return prim
func _reto(a: Vector2, b: Vector2) -> bool:
	var n := ceili(a.distance_to(b) / (4 * U)); for i in range(1, n): if not _cabe(a.lerp(b, float(i) / n)): return false
	return true
func _caminho(b: int) -> Array: return [b] if _aberta(b) and not _traca(pos, _frente(b)).is_empty() else []
# ---- trocar de lugar
## passagem entre um mundo e a praça: ele entra andando no portal, a tela fecha num círculo em volta dele e abre do outro lado
var preso_r := 0.0; var passa_t := -1.0; var passa_w := 0; var passa_s := 0; var sai_t := 0.0; const P_FECHA := .62; const P_TUDO := 1.25
func _passa(w: int, s := 0) -> void:
	if passa_t >= 0 or entrando or loja: return
	if w < PRACA and not _mundo_aberto(w + 1): _mundo(w, s); return
	passa_t = 0.0; passa_w = w; passa_s = s; rota.clear(); linha.clear(); vel = Vector2.ZERO; Som.toca("porta")
func _passagem(d: float) -> void:
	sai_t = maxf(0, sai_t - d)
	if passa_t < 0: return
	var a := passa_t; passa_t += d
	if a < P_FECHA and passa_t >= P_FECHA: _mundo(passa_w, passa_s); troca_t = 0.0; sai_t = .55
	if passa_t >= P_TUDO: passa_t = -1.0
func _iris(h: Control) -> void:
	if passa_t < 0: return
	var k := smoothstep(.16, P_FECHA, passa_t) if passa_t < P_FECHA else 1.0 - smoothstep(P_FECHA + .05, P_TUDO, passa_t); var c := pos - Vector2(cam, camy) + Vector2(0, -30 * U); var mx := maxf(c.length(), maxf((c - Vector2(size.x, 0)).length(), maxf((c - Vector2(0, size.y)).length(), (c - size).length()))) + 8; var r := mx * (1 - k)
	if k <= .001: return
	h.draw_arc(c, r + mx * .5, 0, TAU, 72, Color("0c0716"), mx); if r > 6: h.draw_arc(c, r, 0, TAU, 72, Color("ffd75a", .9 * k), 5)
func _mundo(w: int, s := 0) -> void:
	if w < 0 or w > PRACA or entrando or w == mundo or loja: return
	if w == 9 and not _mundo_aberto(10): Som.toca("bloco"); _diz("Existe uma cidade secreta. O caminho passa pelas cavernas de joias."); return
	if w < 9 and not _mundo_aberto(w + 1): Som.toca("bloco"); _diz("Vença o castelo do mundo %d para abrir este." % w); return
	var de := mundo; mundo = w; no = 1; if s == -1 and Dados.jog.abertas.has("%d-10" % (w + 1)) and w < 9: no = 10
	rota.clear(); linha.clear(); painel = ""; dedo = Vector2.INF
	if w != PRACA: Dados.jog.onde = _id(no)
	Som.toca("poder"); _monta()
	if w == PRACA: no = de + 1
	if de == PRACA and w < PRACA: no = 23 # quem vem da praça chega pelo portal da praça
	pos = _frente(no); if no == 23 or w == PRACA: olha = Vector2.DOWN; vista = "frente"
	cam = _alvo(); camy = _alvoy(); troca_t = .5; _perto()
func _entra() -> void:
	if not _praca() and _livre() and avisou <= 0: var fx := _apagado(); if fx > 0: avisou = 1.2; Som.toca("bloco"); _diz(_motivo(fx)); return
	if entrando or loja or maq or not _aberta(no) or pos.distance_to(_p(no)) > 90 * U: return
	rota.clear(); linha.clear()
	if _praca():
		if no == 23: Som.toca("clique"); voltar.emit()
		elif no <= 10: _passa(no - 1)
		return
	if no == 23: _passa(PRACA); return
	if no == 21: _abre_loja(); return
	if no == 22: _entra_caverna(); return
	if _trancada(no):
		if Dados.jog.chaves.has(str(mundo + 1)): Dados.jog.portas[str(mundo + 1)] = true; Dados.salva(); Som.toca("segredo"); abre_t = 1.0; _diz("A chave girou! A porta está aberta."); return
		Som.toca("bloco"); _diz("Trancada! %s vende a chave deste mundo." % Loja.GENTE[Loja.ONDE[mundo]].nome); return
	entrando = true; Som.toca("moeda"); Dados.jog.onde = _id(no); jogar.emit(_id(no))
var loja: LojaTela = null; var abre_t := 0.0; var cav_t := 0.0
func _abre_loja() -> void:
	loja = LojaTela.new(); loja.mundo = mundo + 1; add_child(loja)
	loja.fechou.connect(func(): loja.queue_free(); loja = null; Som.musica(_trilha()); grab_focus())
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
		"esq": return Rect2(6, H * (.34 if dir_on else .5) - 32, 44, 64)
		"dir": return Rect2(W - 50, H * .5 - 32, 44, 64)
		"seg": return Rect2(10, 70, 150, 32) if dir_on else Rect2(10, H - 40, 150, 32)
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
	if e is InputEventMouseButton and e.button_index == 1 and (dir_i >= 0 or (e.pressed and _no_dir(e.position))): tocou = Vector2.INF; dedo = Vector2.INF; accept_event(); return
	if e is InputEventMouseButton and e.button_index == 1:
		if e.pressed: dedo = e.position if e.position.y < size.y - 60 and e.position.y > 46 and painel == "" and not _na_ui(e.position) else Vector2.INF; dedo_t = 0; dedo_d = 0; tocou = e.position
		else:
			if dedo == Vector2.INF or (dedo_t <= .22 and dedo_d <= 16): if tocou != Vector2.INF: _clica(tocou)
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
	if _praca(): _passa(int(String(Dados.jog.onde).split("-")[0]) - 1); return
	if mundo + s >= 0 and mundo + s <= 9: _passa(mundo + s, s)
func _painel(s: String) -> void:
	if _praca(): return
	av_t = 0; painel = "" if painel == s else s; Som.toca("clique")
func _sai() -> void:
	if painel != "": painel = ""; Som.toca("bloco"); return
	if not _praca(): _passa(PRACA); return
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
	for i in _nm(): if _r("c%d" % i).has_point(q): _passa(i); return
	if q.y > size.y - 56 or q.y < 46 or not _livre(): foco.clear(); return
	var w := q + Vector2(cam, camy); var mel := 60.0 * U; var a := -1
	for k in _nos():
		if _some(k): continue
		var c := _p(k) - Vector2(0, 40 * U); var z := ((w - c) * Vector2(1, .75)).length(); if z < mel: mel = z; a = k
	solta = 0
	if a > 0:
		if not _aberta(a): Som.toca("bloco"); _diz(_motivo(a))
		elif a == no and junto and rota.is_empty(): _entra()
		else: rota = [a]; linha = _traca(pos, _frente(a)); Som.toca("clique"); if linha.is_empty(): rota.clear()
	elif _pisa(w):
		rota.clear(); linha = _traca(pos, w)
		if not linha.is_empty(): solto = w; rota = [-1]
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
	if _praca(): var an := Vector2(980, 368.7) * E; for i in 3: var u := fposmod(t * .45 + i / 3.0, 1.0); draw_arc(an, 26 + u * 150, 0, TAU, 40, Color(.65, .95, 1, .5 * (1 - u)), 4 - u * 2) # a antena transmite para todos os mundos
	_marcas(B)
	if ver_t > .5 and not muda.is_empty(): _faiscas(ve)
	_trevas(ve, B, false)
	var li := [] # tudo na ordem de quem está mais perto da tela
	for k in _nos(): if not _some(k): var p := _p(k); if ve.has_point(p): li.append([p.y - 6 * U, "no", k])
	for a in m.enf: if Dados.jog.feitas.has(_id(int(a[3]))) and not (int(a[3]) == no and ver_t >= 0 and ver_t < .9): var p := Vector2(a[1], a[2]) * E; if ve.has_point(p): li.append([p.y, "enf", a])
	for i in m.get("mat", []).size(): var q: Array = m.mat[i]; var p := Vector2(q[1], q[2]) * E; if ve.has_point(p): li.append([p.y, "mato", i])
	for zz in vivos: var p := _pe_vivo(zz); if ve.has_point(p) and (not _praca() or _aberta(_reg(p) & 127) or _reg(p) == 0): li.append([p.y, "vivo", zz])
	for o in m.get("mon", []): var p := Vector2(o[1], o[2]) * E; if ve.grow(150).has_point(p): li.append([p.y, "mon", o])
	if not _praca() and m.nos.has("24") and (not Dados.jog.baus.has(str(mundo + 1)) or bau_t > 0) and _pisa(_p(24)): li.append([_p(24).y, "bau", 0])
	if _praca(): li.append([632 * E, "torre", 0]); li.append([624 * E, "estatua", 0])
	for g in _amigos(): li.append([g[1].y, "amigo", g])
	for o in _objs(): # só entra quando alguém está atrás: a pintura já traz o objeto no lugar
		var ro := Rect2(o.x * E, o.y * E, o.w * E, o.h * E); if not ve.intersects(ro) or _parado(Vector2(o.x + o.w * .5, o.b) * E): continue
		var alg: bool = pos.y < o.b * E and ro.intersects(_corpo(pos))
		if not alg: for zz in vivos: var pv := _pe_vivo(zz); if pv.y < o.b * E and ro.intersects(_corpo(pv).grow(14 * U)): alg = true; break
		if alg: li.append([o.b * E, "obj", o])
	li.append([pos.y, "riky", 0]); li.sort_custom(func(a, b): return a[0] < b[0])
	for x in li: _no_chao(x, B)
	var agora := t
	for x in li:
		var onde := pos
		match x[1]:
			"no": onde = _p(x[2])
			"mato": onde = Vector2(m.mat[x[2]][1], m.mat[x[2]][2]) * E
			"mon": onde = Vector2(x[2][1], x[2][2]) * E
			"vivo": onde = _pe_vivo(x[2])
			"amigo": onde = x[2][1]
		gelado = _parado(onde); t = 1.0 if gelado else agora # o tempo não passa na parte apagada
		match x[1]:
			"no": _portal(x[2], B)
			"enf": _enfeite(x[2], B)
			"bau": var q := _p(24); var pu := .5 + .5 * sin(t * 4); draw_circle(q + Vector2(0, -20), 30 + pu * 6, Color(1, .9, .4, .16)); _spm("df7_5", 0, q + Vector2(0, -sin(bau_t * 8) * 10 * minf(1, bau_t)), 1, B, .62 + .1 * minf(1, bau_t)); if bau_t > 0: for i in 6: Dados.ic(self, "ui_moeda", q + Vector2(cos(i * 1.05) * 60, -50 - sin(i * 1.05) * 30) * (1.6 - bau_t) + Vector2(0, -20), 20, Color(1, 1, 1, minf(1, bau_t * 2)))
			"riky": _riky(B)
			"amigo": _amigo(x[2], B)
			"torre": draw_set_transform_matrix(B); draw_texture_rect(Dados.textura("mapa/torre"), Rect2(TORRE.position * E, TORRE.size * E), false)
			"estatua": draw_set_transform_matrix(B); draw_texture_rect(Dados.textura("mapa/estatua"), Rect2(ESTATUA.position * E, ESTATUA.size * E), false); for i in 3: var ba := pow(maxf(0, sin(t * 1.3 + i * 2.1)), 14); if ba > .02: Dados.ic(self, "estrela", Vector2([812, 846, 828][i], [512, 548, 590][i]) * E, 9 * ba, Color(1, 1, .8, ba))
			"obj": var ob: Dictionary = x[2]; draw_set_transform_matrix(B); draw_texture_rect_region(Dados.textura("mapa/obj_%d" % (mundo + 1)), Rect2(ob.x * E, ob.y * E, ob.w * E, ob.h * E), Rect2(ob.q[0], ob.q[1], ob.q[2], ob.q[3]), cor_obj)
			"mato": _mato(x[2], B)
			"mon": _monumento(x[2], B)
			"vivo": _vivo(x[2], B)
	t = agora; gelado = false
	draw_set_transform_matrix(B); _trevas(ve, B, true); draw_set_transform_matrix(B); _brasas(ve); _achados(B); _vida_mapa(B); _rumo(B); draw_set_transform(Vector2.ZERO); _balao(B)
var gelado := false
var _rkq := {}
func _riky_sombra(B: Transform2D) -> void:
	_riky_quadro(); var q: Array = _rkq.q; _deita(rk_tex[_rkq.fm], Rect2(q[0], q[1], q[2], q[3]), pos + Vector2(0, 3), Vector2(q[4], q[5]), _rkq.k, dir, B, .30); draw_set_transform_matrix(B * Transform2D(0, Vector2(1, .34), 0, pos + Vector2(0, 2))); draw_circle(Vector2.ZERO, 17 * _rkq.sb, Color(.03, .02, .08, .40)); draw_set_transform_matrix(B)
func _riky_quadro() -> void:
	var pd: String = Dados.jog.poder; _carrega_rk(pd); var fm: String = pd if rk.has(pd) else "ricky"; var cor := _correndo(); var an := "parado"; var i := int(t * 2.6); var u := fase_p; var sb := 1.0; var alt := 0.0; var vs := vista
	if passa_t >= 0 and passa_t < P_FECHA: vs = "costas"; an = "anda"; u = fposmod(t * 2.2, 1.0); alt = minf(1, passa_t / .45) * 17 * U
	elif entrando: vs = "costas"; an = "anda"; u = fposmod(t * 2.2, 1.0); alt = zoom * 16 * U # entra no portal andando, de costas
	elif anda_q and derrapa <= 0: an = "corre" if cor else "anda"
	elif derrapa > 0: an = "corre"; u = .25
	if an != "parado": i = int(u * 8) % 8; sb = 1.0 - (.16 if an == "corre" else .06) * absf(sin(u * TAU))
	var mt: Dictionary = rk[fm]["%s_%s" % [vs, an]]; var q: Array = mt.q[i % mt.q.size()]; var k: float = mt.k * U / .92; _rkq = {"q": q, "k": k, "fm": fm, "sb": sb, "alt": alt}
const TORRE := Rect2(896, 377.33, 168.67, 272.67); const ESTATUA := Rect2(783.33, 473.33, 92, 166.67)
## objetos altos da pintura (árvore, coqueiro, casa, lápide...): caixa, linha do pé e desenho recortado, por mundo
static var OBJ := {}; var cor_obj := Color.WHITE
func _objs() -> Array:
	if OBJ.is_empty(): OBJ = JSON.parse_string(FileAccess.get_file_as_string("res://arte/mapa/objetos.json"))
	return [] if _praca() else OBJ.get(str(mundo + 1), [])
func _corpo(p: Vector2) -> Rect2: return Rect2(p.x - 13 * U, p.y - 62 * U, 26 * U, 56 * U)
## o corpo do Riky está atrás de torre, portal, monumento ou enfeite?
func _coberto() -> bool:
	for o in _objs():
		if pos.y >= o.b * E or not Rect2(o.x * E, o.y * E, o.w * E, o.h * E).intersects(_corpo(pos)): continue
		var n := 0; var g: Array = o.g
		for ix in 3:
			for iy in 4:
				var pt := (pos + Vector2((ix - 1) * 9 * U, -(10 + iy * 14) * U)) / E; var cx := int((pt.x - o.x) / o.w * g[0].length()); var cy := int((pt.y - o.y) / o.h * g.size())
				if pt.x >= o.x and pt.y >= o.y and cy < g.size() and cx < g[0].length() and g[cy][cx] == "1": n += 1
		if n >= 5: return true
	var c := Rect2(pos.x - 13 * U, pos.y - 62 * U, 26 * U, 56 * U)
	if _praca() and pos.y < 632 * E: for q in [Rect2(935, 366, 92, 68), Rect2(957, 420, 46, 130), Rect2(925, 540, 110, 92)]: if Rect2(q.position * E, q.size * E).intersects(c): return true
	for k in _nos(): if not _some(k) and _larg_cas(k) > 0: var pc_ := _p(k); var lg := _larg_cas(k) * U * .42; if pos.y < pc_.y - 10 * U and Rect2(pc_.x - lg, pc_.y - 150 * U, lg * 2, 140 * U).intersects(c): return true
	for k in _nos(): if not _some(k): var p := _p(k); if pos.y < p.y - 6 * U and Rect2(p.x - 34 * U, p.y - 84 * U, 68 * U, 80 * U).intersects(c): return true
	for o in m.get("mon", []): var mt: Dictionary = _mon(o[0]); var k: float = MK * U / .84; var p := Vector2(o[1], o[2]) * E; if pos.y < p.y and Rect2(p.x - float(mt.l) * k * .42, p.y - mt.q[3] * k * .92, float(mt.l) * k * .84, mt.q[3] * k * .9).intersects(c): return true
	return false
var vulto: Control = null; var vulto_a := 0.0
func _des_vulto() -> void:
	if vulto_a <= 0 or _rkq.is_empty(): return
	var q: Array = _rkq.q; var k: float = _rkq.k; var z := Bm.get_scale().x; vulto.draw_set_transform_matrix(Transform2D(0, Vector2(k * z * dir, k * z), 0, Bm * (pos + Vector2(0, 5 - _rkq.alt)))); vulto.draw_texture_rect_region(rk_tex[_rkq.fm], Rect2(-q[4], -q[5], q[2], q[3]), Rect2(q[0], q[1], q[2], q[3]))
func _riky(B: Transform2D) -> void:
	for z in po: draw_circle(z.p + Vector2(0, -z.t * 16), (2.5 + z.t * 11) * z.e, Color(z.c, .5 * (1 - z.t * 2)))
	var q: Array = _rkq.q; var k: float = _rkq.k; var fm: String = _rkq.fm; var alt: float = _rkq.alt; var s := (get_viewport().get_final_transform() * get_global_transform_with_canvas()).get_scale().x; var p := B * (pos + Vector2(0, 5 - alt)); if s > 0: p = (p * s).round() / s # para sempre num ponto inteiro da tela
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
## o que prende cada coisa ao chão: a sombra é a própria silhueta deitada para a direita, com um escuro bem junto do pé,
## e uma franja do terreno (capim, areia, neve, cinza) passa na frente da base
func _deita(tx: Texture2D, src: Rect2, pe: Vector2, piv: Vector2, k: float, d: int, B: Transform2D, a := .27) -> void:
	draw_set_transform_matrix(B * Transform2D(Vector2(k * d, 0), Vector2(-.46 * k, -.17 * k), pe)); draw_texture_rect_region(tx, Rect2(-piv, src.size), src, Color(.03, .02, .10, a)); draw_set_transform_matrix(B)
func _deita_n(n: String, i: int, pe: Vector2, d: int, B: Transform2D, e := 1.0) -> void:
	if not Dados.meta.has(n): return
	var mt: Dictionary = Dados.meta[n]; var q: Array = mt.q[i % mt.q.size()]; _deita(Dados.fo(mt.get("folha", "novos")), Rect2(q[0], q[1], q[2], q[3]), pe, Vector2(q[4], q[5]), float(mt.k) * e * U / .92, d, B)
func _pe(c: Vector2, rx: float, B: Transform2D, a := .34) -> void: draw_set_transform_matrix(B * Transform2D(0, Vector2(1, .24), 0, c)); draw_circle(Vector2(2, 0), rx, Color(.03, .02, .08, a * .55)); draw_circle(Vector2.ZERO, rx * .84, Color(.03, .02, .08, a)); draw_set_transform_matrix(B)
func _franja(c: Vector2, larg: float) -> void:
	if gelado: return
	var r := _reg(c); if r == 0: r = _reg(c + Vector2(0, 10 * U))
	var n := "pe%d%s" % [mundo + 1, "v" if _feita(r & 127) else "t"]; if r == 0 or r >= 128 or _praca(): return
	_mon("mon1_0"); if not mons.has(n): return
	var q: Array = mons[n].q; var k := larg / float(q[2]); draw_texture_rect_region(mon_tex, Rect2(c - Vector2(larg * .5, (float(q[3]) - 5) * U), Vector2(larg, float(q[3]) * U)), Rect2(q[0], q[1], q[2], q[3]))
## enquanto a luz passa, brotam faíscas do chão que está acendendo
func _faiscas(ve: Rect2) -> void:
	var og := _p(no); for i in 90:
		var p := og + Vector2.from_angle(_acaso(i * 3.1) * TAU) * (30 + 420 * _acaso(i * 1.7)) * U * Vector2(1, .8); if not ve.has_point(p) or not muda.has(_reg(p) & 127): continue
		var u := (ver_t - .5 - p.distance_to(og) / (520 * U)) / .9; if u <= 0 or u >= 1: continue
		var q := (p + Vector2(sin(u * 7 + i) * 5, -u * 46) * U).round(); var l := 3.0 if i % 3 else 4.5; draw_rect(Rect2(q - Vector2(l, l) * .5, Vector2(l, l)), Color(1, .93, .55, sin(u * PI))); draw_rect(Rect2(q - Vector2(l * 1.5, .75), Vector2(l * 3, 1.5)), Color(1, 1, .85, sin(u * PI) * .6)); draw_rect(Rect2(q - Vector2(.75, l * 1.5), Vector2(1.5, l * 3)), Color(1, 1, .85, sin(u * PI) * .6))
## de qual fase é este pedaço do mapa (vale também para morro, água e telhado)
func _dono(p: Vector2) -> int:
	var x := clampi(int(p.x / E / 16), 0, 127); var y := clampi(int(p.y / E / 16), 0, 71); return nn[y * 128 + x] if nn.size() > 0 else 0
## parte trancada: tudo parado no tempo, como estátua no escuro
func _parado(p: Vector2) -> bool: var r := 0 if _praca() else _dono(p); return r > 0 and not _aberta(r)
## a maldição da Feiticeira: fumaça viva na divisa, espinhos e olhos lá dentro. Quando a luz chega, a fumaça racha e se desfaz e o espinho vira flor
var trevas := []; var trevas_k := ""
const PT := 46.0 # distância entre os pontos, na medida da pintura
func _monta_trevas() -> void:
	var ch := "%d_%d_%s" % [mundo, Dados.jog.abertas.size(), ver_t >= 0]; if ch == trevas_k: return
	trevas_k = ch; trevas = []; if _praca(): return
	var esc := func(q: Vector2) -> bool: var r := _dono(q * E); return r > 0 and (not _aberta(r) or ver_t >= 0 and int(muda.get(r, 1)) == 0)
	for gy in int(1152 / PT) + 1: for gx in int(2048 / PT) + 1:
		var a := _acaso(gx * 7.3 + gy * 31.7); var b := _acaso(gx * 19.1 + gy * 5.9); var q := Vector2((gx + .5 + (a - .5) * .5) * PT, (gy + .5 + (b - .5) * .5) * PT)
		if not esc.call(q): continue
		var beira := false; for z in 8: if not esc.call(q + Vector2.RIGHT.rotated(z * TAU / 8) * 44) and _dono((q + Vector2.RIGHT.rotated(z * TAU / 8) * 44) * E) > 0: beira = true; break
		var k := "tv_fumo" if beira else ("tv_espinho" if a < .30 else ("tv_olhos" if a > .925 else "")); if k != "": trevas.append([k, q, a, b, _dono(q * E), beira])
func _trevas(ve: Rect2, B: Transform2D, cima: bool) -> void:
	_monta_trevas(); var og := _p(no)
	for z in trevas:
		var fumo: bool = z[0] == "tv_fumo"; if fumo != cima and z[0] != "tv_olhos" or z[0] == "tv_olhos" and not cima: continue
		var p: Vector2 = z[1] * E; if not ve.has_point(p): continue
		var a: float = z[2]; var b: float = z[3]; var u := -1.0; if ver_t >= 0 and muda.has(z[4]): u = (ver_t - .45 - p.distance_to(og) / (900 * U)) / (.75 if fumo else 1.6)
		var es: float = (.80 + .35 * b) * (1.75 if fumo else 1.0); var n: String = z[0]; var i := 0; var cor := Color(.72, .66, .80, .94) if fumo else Color.WHITE; if u >= 1.0 and fumo: continue
		if n == "tv_olhos": # abre, espia para os lados, pisca e some
			if u > 0: continue
			var w := fposmod(t * .16 + b * 9.0, 1.0); if w > .42: continue
			i = [0, 1, 2, 3, 3, 4, 4, 3, 5, 5, 3, 7, 3, 6, 1, 0][mini(15, int(w / .42 * 16))]; es *= .8
		elif u > 0:
			n = "tv_fumo_x" if fumo else "tv_flor"; i = mini(7, int(u * 8)); cor = Color.WHITE; cor.a = 1.0 if ver_t < 3.1 else clampf((3.6 - ver_t) * 2, 0, 1); draw_set_transform_matrix(B)
			if u < .7: _brilha(p, 34 * U, Color(1, .85, .4), .10 * sin(u / .7 * PI))
		else: i = int(t * (4.0 if fumo else 3.2) + a * 40) % 8; if fumo: p += Vector2(sin(t * .5 + a * TAU) * 7, sin(t * .37 + b * TAU) * 4) * U
		var mt: Dictionary = Dados.meta[n]; var q: Array = mt.q[i]; var k: float = float(mt.k) * es * U * .62; draw_set_transform_matrix(B * Transform2D(0, Vector2(1 if b > .5 else -1, 1), 0, p)); draw_texture_rect_region(Dados.fo(mt.folha), Rect2(-Vector2(q[4], q[5]) * k, Vector2(q[2], q[3]) * k), Rect2(q[0], q[1], q[2], q[3]), cor)
	draw_set_transform_matrix(B)
## brasas vermelhas que sobem devagar da escuridão
func _brasas(ve: Rect2) -> void:
	if _praca(): return
	var cx := 46.0 * U; var x0 := int(floorf(ve.position.x / cx)); var y0 := int(floorf(ve.position.y / cx)); var x1 := int(ceilf(ve.end.x / cx)); var y1 := int(ceilf(ve.end.y / cx)) + 1
	for gy in range(y0, y1): for gx in range(x0, x1):
		var a := _acaso(gx * 12.9 + gy * 78.2); if a > .62: continue
		var b := _acaso(gx * 3.7 + gy * 9.1); var dur := 2.6 + b * 2.8; var u := fposmod(t / dur + a * 7.0, 1.0); var p := Vector2((gx + b) * cx, (gy + a) * cx); if not _parado(p): continue
		var q := (p + Vector2(sin(u * 5 + b * 9) * 9, -u * (52 + 40 * b)) * U); q = (q / (1.5 * U)).round() * 1.5 * U; var al := sin(u * PI) * (.75 + .25 * sin(t * 9 + b * 40)); var l := (2.0 if b < .5 else (3.0 if b < .85 else 5.0)) * U
		if b >= .55: draw_rect(Rect2(q - Vector2(l, l) * 1.5, Vector2(l, l) * 3), Color(1, .08, .05, .13 * al))
		draw_rect(Rect2(q - Vector2(l, l) * .5, Vector2(l, l)), Color(1, .20 + .45 * (1 - u) * b, .10, al)); if b > .3: draw_rect(Rect2(q + Vector2(-.75 * U, l * .5), Vector2(1.5, 3) * U), Color(.75, .05, .08, .5 * al))
const TOM_FECHADO := Color(.25, .21, .29); const TOM_TRISTE := Color(.80, .82, .93)
func _tom(c: Vector2) -> Color: # apagado onde a fase está fechada, sem cor onde falta vencer, cheio onde já venceu
	if _praca(): return Color.WHITE
	var r := _dono(c); if r == 0: return Color.WHITE
	var d := Color.WHITE if _feita(r) else (TOM_TRISTE if _aberta(r) else TOM_FECHADO)
	if ver_t >= 0 and muda.has(r): d = (TOM_FECHADO if muda[r] == 0 else TOM_TRISTE).lerp(d, smoothstep(.55, 2.0, ver_t))
	return d
func _no_chao(x: Array, B: Transform2D) -> void:
	match x[1]:
		"no":
			var k: int = x[2]; var c := _p(k); if _praca() and (k == 23 or not _aberta(k)): return
			if not _praca() and k == 21: var ch := c + Vector2(0, -14 * U); _deita_n("casa_%d" % (mundo + 1), 0, ch, 1, B, .98); _pe(ch, 62 * U, B); var pv := c + Vector2(66 * U, 2 * U); _deita_n("np_" + str(Loja.ONDE[mundo]), _lento(t), pv, 1 if pos.x >= pv.x else -1, B); _pe(pv, 13 * U, B); return
			if not _praca() and k == 22: _deita_n("mp_cav", 0, c, 1, B, 1.05); _pe(c, 40 * U, B); return
			var tp: String = "" if _praca() or k == 23 else Dados.tipos(mundo + 1)[k]; var e := {"castelo": 1.28, "secreta": .86, "bonus": .82}.get(tp, .92) as float; if _praca(): e = .52
			if _constr(k) != "": _pe(c + Vector2(0, -6 * U), (96 if tp == "castelo" else 66) * U, B); return # o castelo tem corpo próprio: no chão fica só a sombra
			var b := c + Vector2(0, -8 * U); _deita_n("pt_praca" if k == 23 else "pt_%d" % (k if _praca() else mundo + 1), 0, b, 1, B, e); _pe(b, 48 * U * e / .92, B)
		"enf": var a: Array = x[2]; var p := Vector2(a[1], a[2]) * E; var bt: float = brotou.get(int(a[3]), -9.0); if t - bt > .5: var n := "df%d_%d" % [mundo + 1, int(a[0])]; _deita_n(n, 0, p, 1, B, .92); if Dados.meta.has(n): _pe(p, clampf(float(Dados.meta[n].q[0][2]) * .19, 12, 34) * U / .84, B, .28)
		"mato": var q: Array = m.mat[x[2]]; if q[0] != "": var p := Vector2(q[1], q[2]) * E; var mt: Dictionary = Dados.meta[q[0]]; var a: Array = mt.q[int(q[4]) % mt.q.size()]; _deita(Dados.fo(mt.folha), Rect2(a[0], a[1], a[2], a[3]), p, Vector2(a[4], a[5]), mt.k * U * .95, 1, B, .22); _pe(p, a[2] * mt.k * U * .34, B, .26)
		"mon" when x[2][0] == "mon11_0": pass # a estátua da praça é peça da própria pintura
		"mon": var mt: Dictionary = _mon(x[2][0]); var p := Vector2(x[2][1], x[2][2]) * E; var q: Array = mt.q; var k: float = MK * U / .84; _deita(mon_tex, Rect2(q[0], q[1], q[2], q[3]), p, Vector2(mt.px, mt.py), k, 1, B); _pe(p, float(mt.l) * k * .50, B, .30)
		"bau": _pe(_p(24), 26 * U, B)
		"vivo":
			var z: Dictionary = x[2]; var pz := _pe_vivo(z); var f: float = 1.0 / (1.0 + z.z * .012)
			if z.get("sub", 0.0) < .5:
				_pe(pz, z.h * .30 * f, B, .34 * f)
				if z.z < 2: var gs := _gesto(z, z.ve > .02, z.ac == "anda" and z.ve <= .02, false); _deita_n(z.n if gs.is_empty() else gs[0], 0 if gs.is_empty() else gs[1], pz, int(z.d), B, z.e)
		"riky": _riky_sombra(B)
## monumentos: poucos e grandes, com base sólida; cada um tem uma parte viva
const MK := 1.0 / 1.7; static var mons := {}; static var mon_tex: Texture2D = null; var perto_mon := {}
static func _mon(n: String) -> Dictionary:
	if mons.is_empty(): mons = JSON.parse_string(FileAccess.get_file_as_string("res://arte/mapa/monumentos.json")); mon_tex = load("res://arte/mapa/monumentos.png")
	return mons[n]
func _brilha(c: Vector2, r: float, cor: Color, a: float) -> void: for z in 3: draw_circle(c, r * (1.0 - z * .28), Color(cor, a * (.5 + z * .35)))
func _monumento(o: Array, B: Transform2D) -> void:
	var mt: Dictionary = _mon(o[0]); var p := Vector2(o[1], o[2]) * E; var k: float = MK * U / .84; var q: Array = mt.q; var o0 := p - Vector2(mt.px, mt.py) * k; var h: float = q[3] * k; var s := float(o[1])
	var c := _tom(p)
	var ani: float = perto_mon.get(o[0], 0.0); var bal: bool = not mt.fx.is_empty() and mt.fx[0][0] == "balao"
	if bal: # o balão puxa a corda e balança com o vento; a plataforma fica parada
		var yc: float = mt.fx[0][2]; var v := sin(t * .8) * .035 + sin(t * 1.9) * .012; draw_texture_rect_region(mon_tex, Rect2(o0 + Vector2(0, yc * k), Vector2(q[2], q[3] - yc) * k), Rect2(q[0], q[1] + yc, q[2], q[3] - yc), c)
		draw_set_transform_matrix(B * Transform2D(Vector2(1, 0), Vector2(-v, 1), o0 + Vector2(0, yc * k))); draw_texture_rect_region(mon_tex, Rect2(Vector2(0, -yc * k), Vector2(q[2], yc + .5) * k), Rect2(q[0], q[1], q[2], yc + .5), c); draw_set_transform_matrix(B)
	else: draw_texture_rect_region(mon_tex, Rect2(o0, Vector2(q[2], q[3]) * k), Rect2(q[0], q[1], q[2], q[3]), c)
	if mt.has("gira"): var g: Array = mt.gira; var a: Array = g[0]; draw_set_transform_matrix(B * Transform2D(t * (1.1 + ani * 3.2) * (1 if mundo == 5 else -.7), Vector2(k, k), 0, o0 + Vector2(g[1], g[2]) * k)); draw_texture_rect_region(mon_tex, Rect2(-g[3], -g[3], a[2], a[3]), Rect2(a[0], a[1], a[2], a[3]), c); draw_set_transform_matrix(B)
	if mt.has("pend"): var g: Array = mt.pend; var a: Array = g[0]; draw_set_transform_matrix(B * Transform2D(sin(t * 2.1) * (.05 + ani * .26), Vector2(k, k), 0, o0 + Vector2(g[1], g[2]) * k)); draw_texture_rect_region(mon_tex, Rect2(-g[3], -g[4], a[2], a[3]), Rect2(a[0], a[1], a[2], a[3]), c); draw_set_transform_matrix(B)
	if int(o[0].substr(3, 1)) != 1 or o[0] != "mon1_1": _franja(p + Vector2(0, 3 * U), float(mt.l) * k * .92)
	for f in mt.fx: _efeito(f[0], o0 + Vector2(f[1], f[2]) * k, f[3], s + f[1], ani)
	draw_set_transform_matrix(B)
func _efeito(tp: String, c: Vector2, f: float, s: float, ani: float) -> void:
	var pu := .5 + .5 * sin(t * 2.6 + s)
	match tp:
		"luz": _brilha(c, (15 + pu * 3) * f, Color(1, .86, .5) if not mundo in [6, 9] else Color(.55, .8, 1), .07 + .05 * pu + ani * .05)
		"tela": _brilha(c, 20 * f, Color(.3, .95, 1), .06 + .04 * pu); for i in 3: var y := fposmod(t * 16 + i * 14, 42) - 21; draw_line(c + Vector2(-14, y * .7), c + Vector2(12, y * .7 - 5), Color(1, 1, 1, .20), 1.5)
		"fogo":
			_brilha(c, (26 + pu * 4 + sin(t * 17 + s) * 2) * f, Color(1, .6, .2), .07 + .03 * pu)
			for i in 4: var u := fposmod(t * .7 + i * .25 + s, 1.0); draw_circle(c + Vector2(sin(u * 7 + i * 2) * 7, -u * 46) * f, 2.6 * (1 - u) * f + .4, Color(1, .75 - u * .4, .25, 1 - u))
		"lava": _brilha(c, 30 * f, Color(1, .45, .1), .07 + .04 * pu); for i in 3: var u := fposmod(t * .55 + i * .33, 1.0); draw_circle(c + Vector2((i - 1) * 24, -sin(u * PI) * 11), 3.2 * sin(u * PI), Color(1, .78, .25, .9))
		"fumaca", "vapor":
			for i in 4: var u := fposmod(t * (.30 if tp == "fumaca" else .5) + i * .25 + s, 1.0); draw_circle(c + Vector2(sin(t * .7 + u * 3) * 5 + u * 12, -u * 44 * f), (3 + u * 10) * f, Color(.86, .86, .92, (.30 if tp == "vapor" else .2) * (1 - u)))
		"agua": for i in 4: var u := fposmod(t * 1.5 + i * .25 + s, 1.0); draw_line(c + Vector2(sin(i * 2.4) * 3, u * 30 - 15) * f, c + Vector2(sin(i * 2.4) * 3, u * 30 - 9) * f, Color(1, 1, 1, .75 * sin(u * PI)), 1.6)
		"gota": var u := fposmod(t * .6 + s, 1.0); draw_circle(c + Vector2(0, u * u * 20), 1.8, Color(.6, .9, 1, 1 - u)); draw_arc(c + Vector2(0, 22), 3 + u * 9, 0, TAU, 14, Color(.7, .95, 1, .5 * (1 - u)), 1.2)
		"som", "sinal": # ondas curtas; ficam fortes quando o Riky chega perto
			for i in 2: var u := fposmod(t * .55 + i * .5, 1.0); draw_arc(c, 10 + u * 26 * f, -PI * .42, PI * .42, 12, Color(1, .95, .7, (.16 + ani * .5) * (1 - u)), 2.0)
		"sino": if ani > .05: for i in 2: var u := fposmod(t * .9 + i * .5, 1.0); draw_arc(c + Vector2(0, 44), 22 + u * 40, 0, TAU, 28, Color(1, .92, .55, .45 * ani * (1 - u)), 2.0)
		"raio":
			_brilha(c, 22 + pu * 5, Color(.7, .85, 1), .08 + .05 * pu)
			var bt := int(t * 7); if bt % 9 < 2 + int(ani * 3): var ag := fposmod(bt * 2.4, TAU); var l := PackedVector2Array([c]); for i in 4: l.append(c + Vector2(cos(ag), sin(ag) * .8) * (i + 1) * 10 + Vector2(sin(bt * 3.1 + i * 5), cos(bt * 1.7 + i * 4)) * 5); draw_polyline(l, Color(.8, .92, 1, .9), 2.0)
		"farol": _brilha(c, 24, Color(1, .92, .55), .10 + .04 * pu); var a := sin(t * .5) * 1.1; for d in [-1, 1]: var v := Vector2(cos(a) * d, sin(a) * .28 + .10); draw_colored_polygon(PackedVector2Array([c, c + v.rotated(-.13) * 170, c + v.rotated(.13) * 170]), Color(1, .95, .65, .10))
		"feixe": draw_colored_polygon(PackedVector2Array([c + Vector2(0, -5), c + Vector2(62, -24 + pu * 2), c + Vector2(62, 24 - pu * 2), c + Vector2(0, 5)]), Color(1, .25, .25, .20 + .05 * pu))
		"holofote": var a := .75 + sin(t * .6) * .28; var v := Vector2(cos(a), sin(a)); draw_colored_polygon(PackedVector2Array([c, c + v.rotated(-.17) * 176, c + v.rotated(.17) * 176]), Color(1, .97, .82, .14)); _brilha(c, 13, Color(1, 1, .85), .16)
		"holo": for i in 5: var u := fposmod(t * .35 + i * .2, 1.0); draw_line(c + Vector2(-20 - u * 10, -u * 62), c + Vector2(20 + u * 10, -u * 62), Color(.4, 1, 1, .22 * sin(u * PI)), 1.5)
		"neve", "brilho": var u := fposmod(t * .33 + s * .17, 1.0); if u < .3: var g := sin(u / .3 * PI) * 7; for z in 2: draw_line(c - Vector2(g, 0).rotated(z * PI / 2), c + Vector2(g, 0).rotated(z * PI / 2), Color(1, 1, .9, .9), 2.0)
## o monumento percebe quando o Riky chega
const SOM_MON := {"mon1_0": "ab_tim", "mon2_0": "ab_misterio", "mon6_1": "ab_tim", "mon6_0": "anjo", "mon7_0": "ab_cristal", "mon8_1": "raio", "mon4_2": "ab_tim"}
func _percebe(d: float) -> void:
	_vive(d)
	for a in m.enf: var n := "df%d_%d" % [mundo + 1, int(a[0])]; if VOZES.has(n): var pt: bool = ((Vector2(a[1], a[2]) * E - pos) * Vector2(1, 1.5)).length() < 62 * U; perto_mon[n] = move_toward(perto_mon.get(n, 0.0), 1.0 if pt and Dados.jog.feitas.has(_id(int(a[3]))) else 0.0, d * 3)
	for o in m.get("mon", []):
		var pt: bool = ((Vector2(o[1], o[2]) * E - pos) * Vector2(1, 1.5)).length() < 118 * U; var v: float = perto_mon.get(o[0], 0.0)
		if pt and v <= 0 and SOM_MON.has(o[0]) and _livre(): Som.toca(SOM_MON[o[0]], 1.0, .35)
		perto_mon[o[0]] = move_toward(v, 1.0 if pt else 0.0, d * (2.2 if pt else .6))
# ---- moradores: cada um tem a própria rotina em volta do monumento; se o Riky chega perto, para e olha para ele
var vivos := []
func _nasce() -> void:
	vivos.clear()
	for o in m.get("mor", []):
		if not Dados.meta.has(o[0]): continue
		var z := {"n": o[0], "a": Vector2(o[1], o[2]) * E, "e": float(o[3]), "ps": o[4], "i": 0, "u": 0.0, "p": Vector2.ZERO, "z": 0.0, "d": 1, "ac": "olha", "leva": "", "topo": Vector2.ZERO, "gem": 0, "falou": false, "fala": "", "mon": o[6], "ve": 0.0, "s": _acaso(o[1] + o[5] * 7.0 + o[3]) * 9.0, "andou": 0.0, "h": 0.0}
		var q: Array = Dados.meta[o[0]].q[0]; z.h = float(q[3]) * float(Dados.meta[o[0]].k) * z.e * U / .92
		if z.n == "toupeira_anda": z.sub = 0.0; z.tr = []
		_ajeita(z)
		for w0 in z.ps:
			if w0[0] == "v": z.p = Vector2(w0[1], w0[2]) * U / .84; z.z = float(w0[4]) * U; break
		z.gem = vivos.filter(func(y): return y.n == z.n).size(); vivos.append(z); var f: float = float(o[5]); while f > 0: _rotina(z, .1); f -= .1 # começa em outro ponto da rotina
	for k in 12: _desencosta(1.0 / 30) # ninguém já nasce encostado
## o pé do morador inteiro em chão de verdade e já liberado
func _chao_vivo(p: Vector2) -> bool:
	for o in [Vector2.ZERO, Vector2(-13, 0), Vector2(13, 0), Vector2(0, 8), Vector2(0, -6)]: if not _pisa(p + o * U): return false
	return true
## destino da rotina que caiu em pedra, água ou beirada vai para o chão mais perto
func _ajeita(z: Dictionary) -> void:
	z.ps = z.ps.duplicate(true)
	for w0 in z.ps:
		if w0[0] != "v" or float(w0[4]) > 2: continue
		var p: Vector2 = z.a + Vector2(w0[1], w0[2]) * U / .84; if _chao_solto(p): continue
		for rr in range(1, 30):
			var ok := false; for g in 20: var q := p + Vector2.from_angle(g * TAU / 20) * rr * 6 * U; if _chao_solto(q): var n: Vector2 = (q - z.a) * .84 / U; w0[1] = n.x; w0[2] = n.y; ok = true; break
			if ok: break
func _chao_solto(p: Vector2) -> bool:
	for c in _corpos(): if ((p - c[0]) / (c[1] + Vector2(12, 7) * U)).length() < 1.0: return false
	for o in [Vector2.ZERO, Vector2(-15, 0), Vector2(15, 0), Vector2(0, 10), Vector2(0, -8)]: if _reg(p + o * U) & 127 == 0: return false
	return true
func _rotina(z: Dictionary, d: float) -> void:
	var p: Array = z.ps[z.i]
	if z.has("sub"):
		for o in z.tr: o[1] += d
		while not z.tr.is_empty() and z.tr[0][1] > 5: z.tr.pop_front()
		var q := 1.0 if p[0] == "v" and z.leva == "" else 0.0
		if z.sub != q and p[0] != "L": z.sub = move_toward(z.sub, q, d * 1.15); z.ac = "entra" if q > 0 else "sai"; z.fala = ""; return
		if z.sub >= 1 and (z.tr.is_empty() or z.tr[-1][0].distance_to(z.a + z.p) > 9 * U): z.tr.append([z.a + z.p, 0.0, z.tr.size() * 5 % 6])
	z.u += d
	match p[0]:
		"v":
			var alvo := Vector2(p[1], p[2]) * U / .84; var falta: Vector2 = alvo - z.p; var v: float = float(p[3]) * U; var l := falta.length(); z.ac = "anda"; z.fala = ""
			var dz: float = float(p[4]) * U - z.z; z.z += dz * minf(1, d * v / maxf(l, 8))
			if l < v * d + .5: z.p = alvo; z.z = float(p[4]) * U; _prox_passo(z)
			elif z.z < 2 and p[4] == 0 and not _chao_vivo(z.a + z.p + falta / l * v * d) and _chao_vivo(z.a + z.p): _prox_passo(z) # não sai do chão nem entra no escuro
			else: z.p += falta / l * v * d; z.andou += v * d; if absf(falta.x) > 3: z.d = 1 if falta.x > 0 else -1
		"f":
			z.ac = p[1]; z.fala = p[4]
			if int(p[3]) != 0: z.d = int(p[3])
			if z.u >= float(p[2]): _prox_passo(z)
		"L": z.leva = p[1]; _prox_passo(z)
func _prox_passo(z: Dictionary) -> void: z.i = (int(z.i) + 1) % z.ps.size(); z.u = 0.0; z.fala = ""
var tampa := 0.0 # passagem estreita com morador no meio: depois de um instante ele deixa passar
func _vive(d: float) -> void:
	tampa = maxf(0, tampa - d); _conversa(d)
	vulto_a = move_toward(vulto_a, 1.0 if _coberto() and passa_t < 0 and not entrando else 0.0, d * 5); vulto.material.set_shader_parameter("a", vulto_a); vulto.queue_redraw()
	for z in vivos:
		if _parado(z.a + z.p): z.ve = 0.0; continue # congelado até a luz voltar
		var o: Vector2 = pos - z.a - z.p; var pt: bool = (o * Vector2(1, 1.5)).length() < 44 * U and passa_t < 0 or is_same(z, quem_fala)
		z.ve = move_toward(z.ve, 1.0 if pt else 0.0, d * 3)
		if pt and z.get("sub", 0.0) > 0: z.sub = move_toward(z.sub, 0.0, d * 1.15); z.ac = "sai"; continue # o Riky chegou: ela sai do buraco para conversar
		if not pt: _rotina(z, d)
		elif absf(o.x) > 5: z.d = 1 if o.x > 0 else -1
		if pt and z.z < 12 * U and vel.length() > 20 * U and o.length() < 34 * U: # o Riky quer passar: ele abre caminho
			for g in [0.0, .9, -.9, 1.6, -1.6]: var n: Vector2 = z.p + (-o.normalized() if o.length() > .1 else Vector2.RIGHT).rotated(g) * 95 * U * d; if _chao_vivo(z.a + n): z.p = n; break
			if vr < 16 * U: tampa = minf(1.6, tampa + d * 2)
		if z.ac == "sino" and not pt and sin(z.u * 4.2) > .6: perto_mon[z.mon] = 1.0
		elif z.ac in ["sopra", "solda", "carrega"] and not pt: perto_mon[z.mon] = maxf(perto_mon.get(z.mon, 0.0), .7)
		if z.z < 12 * U and not pt: # cada um no seu espaço: dois moradores não ficam no mesmo lugar
			for c in _corpos(): # contorna monumento, portal e enfeite
				var q: Vector2 = (z.a + z.p - c[0]) / (c[1] + Vector2(8, 5) * U); var l := q.length(); if l < 1.0: var n: Vector2 = c[0] + (q / l if l > .01 else Vector2.DOWN) * (c[1] + Vector2(8, 5) * U) * 1.01 - z.a; if _chao_vivo(z.a + n): z.p = z.p.move_toward(n, 60 * U * d)
			for y in vivos: if y != z and y.z < 12 * U: var q: Vector2 = (z.a + z.p - y.a - y.p) * Vector2(1, 1.5); if q.length() < 54 * U: var n: Vector2 = z.p + (q.normalized() if q.length() > .1 else Vector2.RIGHT) * 74 * U * d; if _chao_vivo(z.a + n): z.p = n
	_desencosta(d)
## último passo do quadro: ninguém termina encostado em outro morador nem dentro de monumento. Tenta para longe e, se for beirada, escorrega de lado
func _desencosta(d: float) -> void:
	for z in vivos:
		if z.z > 26 * U or _parado(z.a + z.p): continue
		for c in _corpos():
			var q: Vector2 = (z.a + z.p - c[0]) / c[1]; if q.length() >= .96: continue
			_afasta(z, q.normalized() * c[1] if q.length() > .01 else Vector2.DOWN * c[1], 210 * U * d, func(f: Vector2) -> float: return ((f - c[0]) / c[1]).length())
		for y in vivos:
			if is_same(y, z) or y.z > 26 * U: continue
			var q: Vector2 = (z.a + z.p - y.a - y.p) * Vector2(1, 1.5); if q.length() >= 40 * U: continue
			_afasta(z, q if q.length() > .1 else Vector2.RIGHT, 170 * U * d, func(f: Vector2) -> float: return ((f - y.a - y.p) * Vector2(1, 1.5)).length())
func _afasta(z: Dictionary, para: Vector2, passo: float, longe: Callable) -> void:
	var antes: float = longe.call(z.a + z.p)
	for g in [0.0, .6, -.6, 1.2, -1.2]:
		var n: Vector2 = z.p + para.normalized().rotated(g) * passo
		if _chao_vivo(z.a + n) and longe.call(z.a + n) > antes: z.p = n; return
# ---- conversa: chegou perto, o morador para e conta uma história do lugar, com voz. A cada visita, a próxima frase; dica de segredo sem entregar tudo
static var papos := {}; static var papo_n := {}; var quem_fala := {}; var papo := ""; var papo_t := 0.0; var papo_d := 0.0
func _conversa(d: float) -> void:
	if papos.is_empty(): papos = JSON.parse_string(FileAccess.get_file_as_string("res://fases/moradores.json"))
	var livre: bool = loja == null and painel == "" and not entrando and not gelado
	if not quem_fala.is_empty():
		papo_t += d; var longe: bool = (pos - quem_fala.a - quem_fala.p).length() > 150 * U
		if papo_t > papo_d or longe or not livre: _cala_papo()
	for z in vivos:
		if z.ve <= 0: z.falou = false
		if not livre or z.falou or z.ve < .55 or not quem_fala.is_empty(): continue
		var b: String = str(z.n).trim_suffix("_anda"); var l: Array = papos.get(str(mundo + 1), {}).get(b, []); z.falou = true; if l.is_empty(): continue
		var ch := "%d%s" % [mundo, b]; var n := int(papo_n.get(ch, randi() % l.size())); papo_n[ch] = n + 1; papo = l[n % l.size()]; quem_fala = z; papo_t = 0.0
		papo_d = maxf(Som.voz("np_" + b, papo, [1.0, 1.1, .92][int(z.gem) % 3]) + .7, 1.6 + papo.length() * .055); Som.abaixa(.4)
func _exit_tree() -> void: if not quem_fala.is_empty(): _cala_papo()
func _cala_papo() -> void: quem_fala = {}; papo_t = 0.0; Som.cala(); Som.abaixa(1.0)
func _balao(B: Transform2D) -> void:
	if quem_fala.is_empty(): return
	var a := minf(1, minf(papo_t * 6, (papo_d - papo_t) * 5)); if a <= 0: return
	var tm := 19; var lg := minf(size.x - 40, 330.0); var ls: Array = Dados.quebra(papo, tm, lg - 28); var w := 0.0; for l in ls: w = maxf(w, Dados.fonte.get_string_size(l, HORIZONTAL_ALIGNMENT_LEFT, -1, tm).x)
	w += 30; var h := ls.size() * (tm + 6) + 18.0; var p: Vector2 = B * Vector2(quem_fala.topo); var e := 1.0 + pow(maxf(0, 1 - papo_t * 5), 2) * .18
	var r := Rect2(clampf(p.x - w * .5, 14, size.x - w - 14), p.y - h - 20, w, h); var cima := r.position.y >= 78; if not cima: r.position.y = minf(p.y + quem_fala.h * B.get_scale().y + 26, size.y - h - 70)
	r = r.grow_individual(w * (e - 1) * .5, h * (e - 1), w * (e - 1) * .5, 0); var es := Color(.10, .06, .19, a); var cl := Color(1, .975, .92, a); var bx := clampf(p.x, r.position.x + 20, r.end.x - 20)
	draw_rect(Rect2(r.position + Vector2(4, 5), r.size), Color(0, 0, 0, .28 * a)); draw_rect(r.grow_individual(3, 0, 3, 0), es); draw_rect(r.grow_individual(0, 3, 0, 3), es); draw_rect(r, cl)
	for i in 4: var y := (r.end.y + 3 + i * 3) if cima else (r.position.y - 6 - i * 3); draw_rect(Rect2(bx - 12 + i * 3, y - (3 if cima else -3), 24 - i * 6, 3), cl); draw_rect(Rect2(bx - 15 + i * 3, y - (3 if cima else -3), 3, 3), es); draw_rect(Rect2(bx + 12 - i * 3, y - (3 if cima else -3), 3, 3), es)
	var res := int(papo_t * 34); var y0 := r.position.y + 9 + tm
	for l in ls: draw_string(Dados.fonte, Vector2(r.position.x + 15, y0), String(l).substr(0, maxi(0, res)), HORIZONTAL_ALIGNMENT_LEFT, -1, tm, Color(.16, .09, .28, a)); res -= String(l).length() + 1; y0 += tm + 6
func _pe_vivo(z: Dictionary) -> Vector2: return z.a + z.p
func _pulo_vivo(z: Dictionary) -> float:
	if z.ve > 0 and z.ve < 1 and z.ac != "dorme": return sin(z.ve * PI) * 7 * U
	match z.ac:
		"pula": return absf(sin(z.u * 6.0)) * 13 * U
		"danca": return absf(sin(t * 5.2)) * 6 * U
		"palmas", "fala": return absf(sin(z.u * 9)) * 3 * U
	return 0.0
## vendedores: cada pose dura o bastante para ser vista; respiram em vez de trocar de pose sem parar
func _lento(x: float) -> int:
	var u := fposmod(x, 26.0) # parado (com piscada) por um bom tempo, depois um gesto inteiro, outro descanso e o aceno
	if u >= 9.0 and u < 10.9: return 36 + mini(11, int((u - 9.0) * 6.3))
	if u >= 20.0 and u < 21.9: return 26 + mini(9, int((u - 20.0) * 5.2))
	return 24 if fposmod(u, 4.3) > 4.14 else int(u * 5.5) % 12
## morador parado em três partes: os pés ficam no chão, o peito respira e a cabeça olha em volta; sentado, as pernas dobram
func _respira(z: Dictionary, i: int, pe: Vector2, B: Transform2D, c: Color, sy: float) -> void:
	var mt: Dictionary = Dados.meta[z.n]; var q: Array = mt.q[i % mt.q.size()]; var k: float = float(mt.k) * float(z.e) * U / .92; var s: float = z.s; var tx: Texture2D = Dados.fo(mt.get("folha", "novos")); var H: float = q[3]
	var b := sin(t * 1.9 + s); var v := fposmod(t * .13 + s * .37, 1.0); var ol := smoothstep(.0, .06, v) - smoothstep(.30, .36, v) - smoothstep(.5, .56, v) + smoothstep(.8, .86, v); var cab := H * .46; var per := H * .26; var dob := .42 if z.ac == "senta" else (1.0 - maxf(0, b) * .05)
	var di := int(z.d); var hx := ol * 1.3; var hy := b * .55 - absf(ol) * .5; var tr := maxf(0, b) * .9
	draw_set_transform_matrix(B * Transform2D(0, Vector2(k * di, k * sy), 0, pe))
	var x0: float = -float(q[4]); var y0: float = -float(q[5]); var baixa := per * (1.0 - dob)
	draw_texture_rect_region(tx, Rect2(x0, y0 + H - per * dob, q[2], per * dob), Rect2(q[0], q[1] + H - per, q[2], per), c)
	draw_texture_rect_region(tx, Rect2(x0, y0 + cab + baixa - tr, q[2], H - cab - per + tr + .5), Rect2(q[0], q[1] + cab, q[2], H - cab - per), c)
	draw_texture_rect_region(tx, Rect2(x0 + hx, y0 + baixa - tr - hy, q[2], cab + .8 + maxf(0, hy)), Rect2(q[0], q[1], q[2], cab), c)
	draw_set_transform_matrix(B)
## o desenho certo para o que o morador está fazendo: [folha, quadro]. Andando, a pata acompanha o chão
func _gesto(z: Dictionary, ve: bool, an: bool, voa: bool) -> Array:
	var b := str(z.n).trim_suffix("_anda"); var ma: Dictionary = Dados.meta[z.n]; var na: int = ma.q.size()
	if not str(ma.folha).begins_with("bichos/") and not Dados.meta.has(b + "_parado"): return []
	if voa and not z.ac in ["bebe", "solda", "danca"]: return [z.n, int(t * (12.0 if na > 8 else 14.0) + z.s * 3) % na]
	if an:
		if ma.has("ciclo"): return [z.n, int(fposmod(z.andou / (float(ma.ciclo) * float(ma.k) * float(z.e) * U / .92), 1.0) * na) % na]
		return [z.n, int(z.andou / (5.5 * U) * na / 8.0) % na]
	var ac: String = ("fala" if is_same(z, quem_fala) else "parado") if ve else str(z.ac)
	if z.fala != "" and not ve and not Dados.meta.has(b + "_" + ac): ac = "fala"
	if not Dados.meta.has(b + "_" + ac): ac = "parado"
	var n := b + "_" + ac; if not Dados.meta.has(n): return [z.n, int(t * 8 + z.s * 3) % na]
	var q: int = Dados.meta[n].q.size()
	match ac:
		"pega", "solta", "come": return [n, mini(int(z.u * (7.0 if ac == "come" else 9.0)), q - 1)]
		"pula": return [n, int(fposmod(z.u * 6.0 / PI, 1.0) * q) % q]
		"danca": return [n, int(fposmod(t * 5.2 / TAU + .25, 1.0) * q) % q]
		"dorme", "senta": return [n, int(t * 6 + z.s * 5) % q]
		"fala", "palmas", "cava", "sopra", "solda", "joga": return [n, int((t if ve else z.u) * 10) % q]
		"carrega", "foto": return [n, int(z.u * 6) % q]
	return [n, int(t * 9 + z.s * 7) % q]
func _gesto_des(z: Dictionary, g: Array, p: Vector2, B: Transform2D, c: Color) -> void:
	var u: float = z.get("sub", 0.0); var pp := p - Vector2(0, z.z + _pulo_vivo(z))
	if u <= 0: _spm(g[0], g[1], pp, int(z.d), B, z.e, c); return
	# entrando ou saindo da terra: o corpo aparece do chão para cima, com as garras cavando
	var mt: Dictionary = Dados.meta.toupeira_ataca; var q: Array = mt.q[[4, 5, 6][int(t * 11) % 3] if z.ac == "entra" else 2]; var k: float = float(mt.k) * float(z.e) * U / .92; var v: float = q[3] * (1.0 - smoothstep(.15, .95, u))
	if v > 1: draw_set_transform_matrix(B * Transform2D(0, Vector2(k * z.d, k), 0, p + Vector2(sin(t * 38) * .6, 2) * U)); draw_texture_rect_region(Dados.fo(mt.folha), Rect2(-q[4], -v, q[2], v), Rect2(q[0], q[1], q[2], v), c); draw_set_transform_matrix(B)
## toupeira no mapa: a trilha de terra levantada, o buraco e o monte que anda
func _toca_vivo(z: Dictionary, B: Transform2D, c: Color) -> void:
	var w := mundo + 1; var e: float = z.e * .74; var p := _pe_vivo(z); c = Color(c.r * 1.85, c.g * 1.65, c.b * 1.9, c.a) # o chão do mapa é mais claro que o das fases
	for o in z.tr: var f: float = minf(1, o[1] * 8) * smoothstep(0, 1.6, 5.0 - o[1]); if f > .06: _spm(Toca.nome("t", w), o[2], o[0], 1 if int(o[2]) % 2 else -1, B, e, c, f)
	if z.sub <= 0: return
	if z.sub < 1: _spm(Toca.nome("b", w), 0, p - Vector2(0, 2 * U), 1, B, e, c, smoothstep(0, .2, z.sub) * smoothstep(1, .86, z.sub))
	else: _spm(Toca.nome("m", w), int(t * 9), p + Vector2(sin(t * 50) * .7 * U, 0), int(z.d), B, e, c, .82 + .08 * sin(t * 24))
func _toca_frente(z: Dictionary, B: Transform2D, c: Color) -> void:
	if z.get("sub", 0.0) > 0 and z.sub < 1: _spm(Toca.nome("f", mundo + 1), 0, _pe_vivo(z) + Vector2(0, 2.5 * U), 1, B, z.e * .74, c, smoothstep(0, .2, z.sub) * smoothstep(1, .86, z.sub))
func _vivo(z: Dictionary, B: Transform2D) -> void:
	var p := _pe_vivo(z); var mt: Dictionary = Dados.meta[z.n]; var ve: bool = z.ve > .02; var an: bool = z.ac == "anda" and not ve; var voa: bool = z.z > 2
	var i := int(z.andou / (5.5 * U)) if an and not voa else (int(t * 14 + z.s) if voa else (0 if not z.ac in ["cava", "solda", "sino", "sopra", "joga"] else int(t * 7)))
	var sy := 1.0; var c := _tom(p)
	match z.ac:
		"dorme": sy = .86 + sin(t * 1.7 + z.s) * .035
		"senta", "olha", "guarda", "compra", "enche", "aquece", "cansa": sy = 1.0 + sin(t * 2.3 + z.s) * .018
		"bebe": sy = 1.0 - maxf(0, sin(z.u * 4.0)) * .13
		"danca": sy = 1.0 - absf(cos(t * 5.2)) * .07
		"uiva": sy = 1.06 + sin(z.u * 9) * .01
		"pega", "solta", "cava": sy = 1.0 - absf(sin(z.u * 5.0)) * .12
	if ve: sy = 1.0
	var gt := _gesto(z, ve, an, voa)
	if not gt.is_empty():
		sy = 1.0; if z.get("sub", 0.0) > 0 or z.has("sub") and not z.tr.is_empty(): _toca_vivo(z, B, c)
		if z.get("sub", 0.0) < 1: _gesto_des(z, gt, p, B, c)
		_toca_frente(z, B, c)
		if z.get("sub", 0.0) > 0: return
	elif an or voa or z.ac in ["dorme", "cava", "solda", "danca", "pula"]: _spm(z.n, i, p - Vector2(0, z.z + _pulo_vivo(z)), int(z.d), B, z.e, c, sy)
	else: _respira(z, i, p - Vector2(0, _pulo_vivo(z)), B, c, sy)
	var topo := p - Vector2(0, z.z + z.h * sy)
	if z.leva != "" and Dados.meta.has(z.leva): var ml: Dictionary = Dados.meta[z.leva]; var ql: Array = ml.q[0]; var kl := 22.0 * U / float(ql[3]); draw_texture_rect_region(Dados.fo(ml.folha), Rect2(topo + Vector2(-ql[2] * kl * .5, -ql[3] * kl + z.h * (.17 if z.n == "bode_anda" else .05) + sin(t * 10) * (1.2 if an else 0.0)), Vector2(ql[2], ql[3]) * kl), Rect2(ql[0], ql[1], ql[2], ql[3]), c)
	if not voa: _franja(p + Vector2(0, U), z.h * .62)
	if gelado: return
	z.topo = topo; if ve: return
	match z.ac:
		"fala": if z.fala != "": var a := minf(1, z.u * 5); Dados.txt(self, topo + Vector2(0, -8), z.fala, 13, Color(1, 1, 1, a), 1, 4)
		"dorme": for k in 3: var u := fposmod(t * .45 + k * .33, 1.0); Dados.txt(self, topo + Vector2(8 + u * 14, -u * 24), "z", int(9 + u * 7), Color(1, 1, 1, sin(u * PI)), 1, 3)
		"uiva": for k in 3: var u := fposmod(t * .8 + k * .33, 1.0); draw_arc(topo + Vector2(z.d * 11, 6), 5 + u * 26, -PI * .75 if z.d > 0 else -PI * .55, -PI * .10 if z.d > 0 else PI * .10 - PI, 12, Color(1, 1, 1, .55 * (1 - u)), 2.0)
		"foto": var u := fposmod(z.u, 1.3); if u < .16: draw_circle(topo + Vector2(z.d * 10, 12), 24 * (1 - u * 3), Color(1, 1, .92, .65)); draw_circle(topo + Vector2(z.d * 10, 12), 9, Color(1, 1, 1, .95))
		"cava", "solda":
			var c0 := topo + Vector2(z.d * z.h * .5, z.h * (.75 if z.ac == "cava" else .5)); for k in 5: var u := fposmod(t * 2.1 + k * .2, 1.0); var g := _acaso(floorf(t * 2.1 + k * .2) * 3 + k) * PI; draw_circle(c0 + Vector2(cos(g) * 22 * u, -sin(g) * 20 * u + 16 * u * u), 2.3 * (1 - u) + .5, Color(1, .9, .5, 1 - u) if z.ac == "solda" else Color(.86, .7, 1, 1 - u))
			if z.ac == "solda": draw_circle(c0, 9 + sin(t * 40) * 3, Color(.7, .9, 1, .35))
		"sopra": for k in 5: var u := fposmod(t * 1.3 + k * .2, 1.0); var y0 := topo + Vector2(z.d * (16 + u * 58), 13 + (k - 2) * 7 + sin(u * 6 + k) * 2); draw_line(y0, y0 + Vector2(z.d * 13, 0), Color(1, 1, 1, .6 * sin(u * PI)), 1.8)
		"cospe": for k in 5: var u := fposmod(t * 1.8 + k * .2, 1.0); draw_circle(topo + Vector2(z.d * (z.h * .45 + u * 30), z.h * .35 - u * 5), 2 + u * 5, Color(1, .85 - u * .5, .25, 1 - u))
		"carrega": for k in 2: var b := int(t * 12) + k * 5; draw_polyline(PackedVector2Array([topo + Vector2(z.d * 28, -26), topo + Vector2(z.d * 17 + sin(b * 3.0) * 6, -12 + cos(b * 2.0) * 5), topo + Vector2(z.d * 4, 4)]), Color(.8, .95, 1, .85), 2.0)
		"palmas": if sin(z.u * 9) > .7: for k in 3: var a := -PI * (.25 + k * .25); draw_line(topo + Vector2(cos(a), sin(a)) * 6, topo + Vector2(cos(a), sin(a)) * 12, Color(1, .95, .6, .9), 2.0)
		"danca", "joga": for k in 2: var u := fposmod(t * .7 + k * .5 + z.s, 1.0); Dados.txt(self, topo + Vector2(sin(u * 5 + k * 3) * 9, -u * 26), "♪" if z.ac == "danca" and Dados.fonte.has_char(0x266A) else "+", 13, Color(1, .9, .5, sin(u * PI)), 1, 3)
		"cansa": var u := fposmod(t * .9, 1.0); draw_circle(topo + Vector2(-z.d * 10, u * 14), 2.2, Color(.6, .9, 1, 1 - u))
		"guarda": if z.u < .5: draw_line(topo + Vector2(z.d * 14, 4), topo + Vector2(z.d * 14, -10), Color(1, 1, .8, 1 - z.u * 2), 2.4)
## bichos e gente que já faziam parte do lugar: respiram com os pés parados e respondem quando o Riky chega
const VOZES := {"df1_2": "Muuu!", "df2_0": "Hmmpf!", "df3_5": "Au au!", "df4_1": "Miau!", "df4_5": "Uuuh, oi!", "df5_3": "Zzz", "df6_1": "Béé!", "df7_2": "Tem cristal aí?", "df8_1": "Bip-au!", "df10_4": "Olá, humano!"}
# ---- clima: leve, no ritmo de cada lugar, e preso ao chão do mapa (não anda junto com a câmera)
func _acaso(i: float) -> float: return fposmod(sin(i * 127.1) * 43758.55, 1.0)
func _cai(i: int, vx: float, vy: float, fa := 1.0) -> Vector2: # ponto que atravessa a tela e volta, ancorado no mundo
	var W := size.x + 90; var H := size.y + 90; return Vector2(fposmod(_acaso(i) * W + t * vx - cam * fa, W) - 45 + cam, fposmod(_acaso(i + 50.0) * H + t * vy - camy * fa, H) - 45 + camy)
func _chuva() -> float: # chuva passageira: só em alguns mundos, com começo e fim suaves
	if not mundo in [0, 3, 5, 9]: return 0.0
	var ci: float = [96, 0, 0, 58, 0, 110, 0, 0, 0, 64][mundo]; var u := fposmod(t + 40, ci); var du: float = [22, 0, 0, 30, 0, 14, 0, 0, 0, 30][mundo]; return smoothstep(0, 4, u) * (1 - smoothstep(du - 4, du, u)) if u < du else 0.0
func _clima(B: Transform2D) -> void:
	var w := mundo + 1; var ch := _chuva(); var v := sin(t * .21) + .5 * sin(t * .53); var cs: Array = Palco.FOLHA[6 if _praca() else w]; draw_set_transform_matrix(B)
	match w:
		1, 6, 11: for i in (11 if w == 1 else 9): var p := _cai(i, 26 + i % 4 * 7 + v * 14, 30 + i % 3 * 8); p.x += sin(t * 1.4 + i) * 18; _spm("folha", int(t * 2.2 + i * 1.7), p, 1, B, .8, Color(cs[i % cs.size()]))
		2:
			var g := maxf(0, v - .35); for i in 16: var p := _cai(i, 250 + i % 5 * 40, 9); draw_line(p, p + Vector2(20 + g * 22, 1.5), Color(1, .93, .72, .10 + g * .26), 1.8)
			var bx := fposmod(t * 62, 2048 * E + 900) - 200; var by := (.35 + .3 * _acaso(floorf(t * 62 / (2048 * E + 900)))) * 1152 * E; var pu := absf(sin(t * 3.1)) * 15; var bc := Vector2(bx, by) # um rolo de mato atravessa o deserto
			draw_set_transform_matrix(B * Transform2D(0, Vector2(1, .35), 0, bc)); draw_circle(Vector2.ZERO, 13, Color(.2, .1, .05, .28)); draw_set_transform_matrix(B * Transform2D(t * 4.2, bc + Vector2(0, -11 - pu)))
			for i in 7: draw_arc(Vector2(cos(i * 2.1), sin(i * 2.1)) * 3, 6 + i % 3 * 2.4, i, i + 4.1, 12, Color(.52, .34, .14) if i % 2 else Color(.72, .50, .22), 1.8)
			draw_set_transform_matrix(B)
		3: for i in 36: var fr := .75 + i % 3 * .3; var p := _cai(i, 14 * v + 10 * fr, 34 * fr); p.x += sin(t * .9 + i) * 10; draw_circle(p + Vector2(.8, .9), 1.5 + fr * 1.2, Color(.42, .62, .86, .5)); draw_circle(p, 1.3 + fr * 1.1, Color(1, 1, 1, .95))
		4:
			for i in 9: var p := _cai(i, 6, -5); p += Vector2(sin(t * .7 + i * 2), cos(t * .5 + i)) * 22; var b := maxf(0, sin(t * 1.7 + i * 1.9)); draw_circle(p, 7, Color(.75, 1, .4, .13 * b)); draw_circle(p, 2, Color(.9, 1, .6, b))
			for i in 3: var p := _cai(i + 20, 12, 0); draw_set_transform_matrix(B * Transform2D(0, Vector2(1, .26), 0, p)); for z in 3: draw_circle(Vector2(z * 70 - 70, 0), 92 - z * 12, Color(.65, .8, .78, .045))
			draw_set_transform_matrix(B)
		5, 9: for i in 15: var p := _cai(i, 8 + v * 12, -(22 + i % 4 * 9)); p.x += sin(t * 1.3 + i) * 12; var b := .5 + .5 * sin(t * 3 + i * 1.3); draw_circle(p, 4.5, Color(1, .4, .1, .14 * b)); draw_circle(p, 1.7, Color(1, .74, .3, .45 + .5 * b))
		7: for i in 13: var p := _cai(i, 5, -9); var b := maxf(0, sin(t * 1.5 + i * 2.3)); draw_line(p - Vector2(5 * b, 0), p + Vector2(5 * b, 0), Color(.9, .85, 1, b), 1.6); draw_line(p - Vector2(0, 5 * b), p + Vector2(0, 5 * b), Color(.9, .85, 1, b), 1.6)
		8: for i in 5: var p := _cai(i, 20 + v * 6, -12); var u := fposmod(t * .16 + i * .2, 1.0); draw_circle(p, 12 + u * 22, Color(1, .95, .88, .085 * sin(u * PI)))
	if ch > .01:
		var cc := Color(.75, .88, 1) if w != 10 else Color(.55, .95, 1); draw_rect(Rect2(cam, camy, size.x, size.y), Color(.08, .13, .28, .13 * ch))
		for i in int(46 * ch): var p := _cai(i + 100, -110, 620 + i % 4 * 60); draw_line(p, p + Vector2(-3.4, 19), Color(cc if w != 10 or i % 3 else Color(1, .5, .95), .42), 1.5)
		for i in int(16 * ch): # respingos no chão
			var u := fposmod(t * 1.5 + i * .37, 1.0); var n := floorf(t * 1.5 + i * .37) * 7.3 + i * 31.7; var p := Vector2(fposmod(_acaso(n) * size.x - cam, size.x) + cam, fposmod(_acaso(n + 9) * size.y - camy, size.y) + camy); draw_set_transform_matrix(B * Transform2D(0, Vector2(1, .42), 0, p)); draw_arc(Vector2.ZERO, 2 + u * 9, 0, TAU, 14, Color(cc, .5 * (1 - u)), 1.5)
		draw_set_transform_matrix(B)
## plantas e pedras do caminho: as moles balançam no vento e abrem quando o Riky passa; cinco escondem moedas
var mexe := {}; var achou := []
func _tem_achado(q: Array) -> bool: return int(q[5]) > 0 and not Dados.jog.baus.has("a%d_%d" % [mundo + 1, int(q[5])])
func _mato(i: int, B: Transform2D) -> void:
	var q: Array = m.mat[i]; var p := Vector2(q[1], q[2]) * E; var x: float = 0.0; var ab: float = mexe.get(i, 0.0)
	if q[0] != "":
		var mt: Dictionary = Dados.meta[q[0]]; var a: Array = mt.q[int(q[4]) % mt.q.size()]; var k: float = mt.k * U * .95
		if int(q[3]) == 0: x = (sin(t * 1.9 + q[1] * .02) + .6 * sin(t * .53)) * .05 + ab * (1.0 if pos.x <= p.x else -1.0) * .42 * (1 + .25 * sin(t * 26))
		draw_set_transform_matrix(B * Transform2D(Vector2(k, 0), Vector2(-x * k, k * (1 - ab * .16)), p.snapped(Vector2(.5, .5)))); draw_texture_rect_region(Dados.fo(mt.folha), Rect2(-a[4], -a[5], a[2], a[3]), Rect2(a[0], a[1], a[2], a[3]), _tom(p)); draw_set_transform_matrix(B); if int(q[3]) == 1: _franja(p + Vector2(0, U), a[2] * k * .72)
	draw_set_transform_matrix(B)
	if _tem_achado(q): # um brilho de vez em quando entrega o esconderijo
		var u := fposmod(t * .42 + i * .37, 1.0); if u < .22: var g := sin(u / .22 * PI); var c := p + Vector2(4, -20 * U); for z in 2: draw_line(c - Vector2(7, 0).rotated(z * PI / 2) * g, c + Vector2(7, 0).rotated(z * PI / 2) * g, Color(1, .97, .7, g), 2.4)
func _mexe_mato(d: float) -> void:
	for i in mexe.keys(): mexe[i] = maxf(0, mexe[i] - d * 2.6); if mexe[i] <= 0: mexe.erase(i)
	for z in achou: z.t += d
	achou = achou.filter(func(z): return z.t < 1.1)
	var l: Array = m.get("mat", [])
	for i in l.size():
		var q: Array = l[i]; if int(q[3]) == 1: continue
		var o := (Vector2(q[1], q[2]) * E - pos) * Vector2(1, 1.7); if o.length() > 24 * U: continue
		if anda_q: if not mexe.has(i): Som.toca("pousa", 2.3, .10)
		if anda_q: mexe[i] = 1.0
		if _tem_achado(q):
			var n := 10 + mundo * 5; Dados.jog.baus["a%d_%d" % [mundo + 1, int(q[5])]] = true; Dados.jog.moedas = mini(9999, int(Dados.jog.moedas) + n); Dados.salva(); achou.append({"p": Vector2(q[1], q[2]) * E, "t": 0.0, "n": n}); Som.toca("pix")
			var f := 0; for z in l: if _tem_achado(z): f += 1
			_diz("Você achou moedas escondidas! " + ("Faltam %d neste mundo." % f if f > 1 else "Falta 1 neste mundo." if f == 1 else "Achou todas deste mundo!"))
func _achados(B: Transform2D) -> void:
	for z in achou:
		for i in 5: var a := -PI * (.18 + i * .16); var v: Vector2 = Vector2(cos(a), sin(a)) * 74 * z.t + Vector2(0, 95 * z.t * z.t); Dados.ic(self, "ui_moeda", z.p + v + Vector2(0, -18), 18, Color(1, 1, 1, clampf(2.2 - z.t * 2, 0, 1)))
		Dados.txt(self, z.p + Vector2(0, -44 - z.t * 26), "+%d" % z.n, 20, Color(1, .9, .35, clampf(2.2 - z.t * 2, 0, 1)), 1, 5)
	draw_set_transform_matrix(B)
## enfeite que brota quando a fase é vencida; bichos respiram e luzes piscam
func _enfeite(a: Array, B: Transform2D) -> void:
	var p := Vector2(a[1], a[2]) * E; var e := 1.0; var bt: float = brotou.get(int(a[3]), -9.0); var u := clampf((t - bt) / .5, 0, 1); if u < 1: e = sin(u * PI * .5) * (1 + sin(u * PI) * .35)
	if e <= .02: return
	var n := "df%d_%d" % [mundo + 1, int(a[0])]
	if VOZES.has(n):
		var o := pos - p; var pt := (o * Vector2(1, 1.5)).length() < 62 * U; var vv: float = perto_mon.get(n, 0.0); var come: float = maxf(0, sin(t * 2.2)) * .06 if n in ["df1_2", "df6_1"] and fposmod(t, 9.0) < 5.0 else 0.0
		_spm(n, 0, p - Vector2(0, sin(vv * PI) * 7 * U if pt else 0.0), (1 if o.x >= 0 else -1) * (-1 if n in ["df1_2", "df2_0", "df5_3"] else 1) if vv > .5 else 1, B, e * .92, _tom(p), 1 + sin(t * 2.4 + a[0]) * .016 - come)
		if vv > .1: Dados.txt(self, p - Vector2(0, float(Dados.meta[n].q[0][3]) * float(Dados.meta[n].k) * U + 8), VOZES[n], 14, Color(1, 1, 1, vv), 1, 4)
	else: _spm(n, 0, p, 1, B, e * .92, _tom(p))
	if Dados.meta.has(n): _franja(p + Vector2(0, U), clampf(float(Dados.meta[n].q[0][2]) * .40, 26, 66) * U)
	if n in LUZES: var pu := .5 + .5 * sin(t * 5 + a[0]); draw_circle(p + Vector2(0, LUZES[n] * U), 26 + pu * 5, Color(1, .8, .35, .13)); draw_circle(p + Vector2(0, LUZES[n] * U), 15 + pu * 3, Color(1, .9, .55, .17))
const LUZES := {"df2_2": -44, "df2_5": -70, "df3_2": -60, "df3_3": -22, "df3_4": -40, "df4_2": -70, "df4_3": -60, "df5_4": -90, "df7_1": -60, "df8_2": -88, "df9_4": -52, "df9_5": -84}
## portal, casa do vendedor, caverna ou saída
func _portal(k: int, B: Transform2D) -> void:
	var c := _p(k); var ab := _aberta(k); var u: float = U / .92
	if not _praca() and k == 21:
		var qn: String = Loja.ONDE[mundo]; var ca := _tom(c); if pos.y < c.y - 8 * U and pos.y > c.y - 130 * U and absf(pos.x - c.x) < 96 * U: ca.a = .45 # o Riky passa por trás
		if Loja.ONDE[mundo] == "kyra": _spm("kyra_colmeia", 0, c + Vector2(-84 * U, 6 * U + sin(t * 2.4) * .6), 1, B, .72, _tom(c)) # colmeia da Kyra
		_spm("casa_%d" % (mundo + 1), 0, c + Vector2(0, -14 * U), 1, B, .98, ca);; _franja(c + Vector2(-8 * U, -12 * U), 118 * U); var pv := c + Vector2(66 * U, 2 * U); _spm("np_" + qn, _lento(t), pv, 1 if pos.x >= pv.x else -1, B, 1.0, ca)
		if ab: # moeda de verdade girando em cima do vendedor, com brilho que passa e sombra no chão
			var by := pv.y - 80 * U + sin(t * 1.8) * 3; draw_circle(Vector2(pv.x, by), 17 + sin(t * 1.8) * 2, Color(1, .82, .3, .16)); Dados.ic(self, "moeda", Vector2(pv.x, by), 27 * U / .84, Color.WHITE, int(t * 7) % 8)
			var bu := fposmod(t * .5, 1.0); if bu < .3: var bb := sin(bu / .3 * PI) * 6; var bp := Vector2(pv.x + 8, by - 9); draw_line(bp - Vector2(bb, 0), bp + Vector2(bb, 0), Color(1, 1, .85), 2); draw_line(bp - Vector2(0, bb), bp + Vector2(0, bb), Color(1, 1, .85), 2)
		return
	if not _praca() and k == 22:
		var cheia := Loja.joias_mundo(mundo + 1) >= 42; if cheia: var pu := .5 + .5 * sin(t * 3); draw_circle(c + Vector2(0, -24), 46 + pu * 8, Color(.5, .9, 1, .13)); draw_circle(c + Vector2(0, -24), 30 + pu * 5, Color(.8, .5, 1, .16))
		_spm("mp_cav_a" if cheia else "mp_cav", int(t * 6), c, 1, B, 1.05, _tom(c)); draw_rect(Rect2(c.x - 25, c.y + 4, 50, 17), Color("1a1030")); Dados.txt(self, c + Vector2(7, 17), "%d/42" % Loja.joias_mundo(mundo + 1), 12, Color(.7, 1, .8) if cheia else Color.WHITE, 1, 0); Dados.ic(self, "gema_a", c + Vector2(-17, 12), 11); return
	if _praca() and k == 23: return # a casa já está na pintura
	var tp: String = "" if _praca() or k == 23 else Dados.tipos(mundo + 1)[k]; var fe := _feita(k) and k != 23 and not _praca(); var w := k if _praca() else mundo + 1; var n := "pt_praca" if k == 23 else "pt_%d" % w; var e := {"castelo": 1.28, "secreta": .86, "bonus": .82}.get(tp, .92) as float; if _praca(): e = .52
	if _constr(k) != "": n = _constr(k); e = CASTELO_E # cada chefe tem o castelo dele: a porta é o portal
	var b := c + Vector2(0, -8 * U); var mt: Dictionary = Dados.meta[n]; var q: Array = mt.q[0]; var kk: float = mt.k * e * u; var va: Array = mt.vao; var r := Rect2(b.x - q[4] * kk + va[0] * q[2] * kk, b.y - q[5] * kk + va[1] * q[3] * kk, va[2] * q[2] * kk, va[3] * q[3] * kk)
	if _praca() and not ab: return
	var tranca := not _praca() and k != 23 and _trancada(k)
	draw_rect(r.grow(2), Color(.05, .03, .10))
	if ab and not tranca: # luz girando dentro do portal
		var lc: Array = [Color("ffb62e"), Color("fff6c8")] if fe else ([Color("8a3cff"), Color("f0c8ff")] if tp == "secreta" else ([Color("58c8ff"), Color("ffffff")] if k == 23 else LUZP[w - 1])); draw_rect(r, (lc[0] as Color).darkened(.28)); draw_texture_rect_region(_giro(), r, Rect2(int(t * 11 + k * 3) % 16 * 22, 0, 22, 44), lc[1]) # redemoinho pronto em 16 quadros
		var pu := .5 + .5 * sin(t * 3.2 + k); if not fe: draw_circle(r.get_center(), r.size.y * .62 + pu * 6, Color(lc[1], .10)); draw_circle(r.get_center(), r.size.y * .44 + pu * 4, Color(lc[1], .11))
	if tranca: _spm("mp_porta", 0, Vector2(b.x, r.end.y + 4), 1, B, r.size.y / 58.0 / u * 1.02 + (sin(abre_t * PI) * .2 if abre_t > 0 else 0.0))
	_spm(n, 0, b, 1, B, e, _tom(c) if ab else TOM_FECHADO.lightened(.12)); _franja(b + Vector2(0, 1), 92 * U * e / .92); var topo: float = b.y - q[5] * kk
	var pc := Vector2(b.x + (float(mt.get("num", [.5, .15])[0]) - .5) * q[2] * kk + (q[2] * .5 - q[4]) * kk, topo + float(mt.get("num", [.5, .15])[1]) * q[3] * kk)
	if _praca(): _grava(pc, str(k), w, 12, Dados.jog.feitas.has("%d-%d" % [k, 10 if k < 10 else 8])); return
	if k == 23: # casinha gravada na pedra de cima: a volta para a praça
		for z in [[Color(1, 1, 1, .45), Vector2(1.5, 1.5)], [Color("2b3350"), Vector2.ZERO]]: for y in 7: for x in 9: if CASINHA[y][x] == "#": draw_rect(Rect2(pc + Vector2(x - 4.5, y - 3.5) * 1.5 + z[1], Vector2(1.5, 1.5)), z[0])
		return
	if n.begins_with("cas_") or n.begins_with("fot_"): # plaquinha de pedra por cima do portão
		if ab: pc = Vector2(r.get_center().x, r.position.y - 13); draw_rect(Rect2(pc - Vector2(25, 10), Vector2(50, 20)), Color("17131f")); draw_rect(Rect2(pc - Vector2(23, 8), Vector2(46, 16)), Color(LUZP[w - 1][0], 1).darkened(.45)); _grava(pc, _id(k), w, 14, false)
	elif ab: _grava(pc, _id(k), w, 13 if e < 1 else 17, false)
	if tp == "castelo" and ab and not fe: _im(self, "coroa", Vector2(c.x, topo - 14 + sin(t * 2.5) * 3), .8)
	elif tp == "bonus": Dados.ic(self, "moeda", Vector2(c.x, topo - 12 + sin(t * 2.5) * 3), 24)
	elif tp == "secreta": _spm("orbe", int(t * 8), Vector2(c.x, topo - 6 + sin(t * 2) * 2), 1, B, .9, Color("c08aff"))
	elif tp in ["caverna", "forte", "casa", "ar"] and ab and not fe and _constr(k) == "": _spm("mi%d_%s" % [mundo, tp], 0, Vector2(c.x, topo - (4 if w in [1, 9] else 0)), 1, B, .8)
	if ab and fe: var v := int(Dados.jog.joias.get(_id(k), 0)); for g in 3: _spm("estrela_m", 0 if (v >> g) & 1 else 1, Vector2(c.x + (g - 1) * 18, topo - 4 - (5 if g == 1 else 0)), 1, B)
## número gravado na peça que cada portal tem na própria pintura: um fio de luz embaixo e o talho por cima; nos mundos de luz, ele brilha
const TALHO := [["1c241f", "c4d0c0"], ["6b3410", "ffe9a8"], ["11508f", "f4feff"], ["2a120a", "d08a56"], ["ffb02e", "7a2408"], ["2b3f80", "ffffff"], ["4f1470", "ffd6ff"], ["4a2408", "fff2a8"], ["ff4a55", "4a0a14"], ["8ff6ff", "0a4a9c"]]
const CASTELO_E := 1.0
const CASINHA := ["....#....", "...###...", "..#####..", ".#######.", "..#####..", "..##.##..", "..##.##.."]
func _grava(c: Vector2, s: String, w: int, tam: int, ouro: bool, aceso := true) -> void:
	var cr: Array = TALHO[clampi(w - 1, 0, 9)]; var y := c + Vector2(0, tam * .36); var brilha: bool = w in [5, 9, 10] and aceso; var a := .86 + .14 * sin(t * 4 + c.x) if brilha else 1.0
	if brilha: for v in [Vector2(-1, 0), Vector2(1, 0), Vector2(0, -1), Vector2(0, 1)]: Dados.txt(self, y + v, s, tam, Color(Color(cr[1]), .9), 1, 0)
	else: Dados.txt(self, y + Vector2(.8, 1.2), s, tam, Color(cr[1]), 1, 0)
	Dados.txt(self, y, s, tam, Color("fff0a0") if ouro and brilha else Color(Color(cr[0]), a), 1, 0)
	if ouro: Dados.ic(self, "estrela", c + Vector2(0, -tam * .95), 11)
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
	var p := _p(k) + Vector2(0, (-150 if not _praca() else -92) * U + sin(t * 5) * 5); var v := Rect2(cam + 70, camy + 88, size.x - 140, size.y - 170); var c := p; var an := PI / 2
	if not v.has_point(p): c = Vector2(clampf(p.x, v.position.x, v.end.x), clampf(p.y, v.position.y, v.end.y)); an = (_p(k) - c).angle()
	var d := Vector2.RIGHT.rotated(an); var o := d.orthogonal(); for z in 2: var s := 17.0 if z == 0 else 12.0; draw_colored_polygon(PackedVector2Array([c + d * s, c - d * s * .6 + o * s, c - d * s * .6 - o * s]), Color("2a1238") if z == 0 else Color("ffd23a"))
## o mapa vive: bichos passeando, revoada, fumaça, brasas, neve e folhas de cada mundo
func _vida_mapa(B: Transform2D) -> void:
	var w := mundo + 1; var pr := _praca(); var cs: Array = Palco.FOLHA[6 if pr else w]; var Wm := 2048 * E; 
	# moradores: um inimigo do mundo passeia perto de tres fases ainda nao vencidas
	var fam: Array = [["cogumelo", "abelha"], ["escorpiao", "areia"], ["pinguim", "lobo"], ["aranha", "olho"], ["brasa", "caranguejo"], ["raio", "corvo"], ["slime", "morcristal"], ["patrulha", "drone"], ["cavaleiro", "corvo"], ["cbrato", "cbdrone"], ["abelha", "abelha"]][mundo]
	for i in (0 if pr else 3):
		var k: int = ([3, 6, 9] if mundo < 9 else [3, 5, 7])[i]; if Dados.jog.feitas.has(_id(k)) or not _aberta(k): continue
		var u := sin(t * .55 + i * 2); var voa: bool = fam[i % 2] in Inimigo.VOA; var ps := _p(k) + Vector2((82 + u * 20) * U, 10)
		if voa: draw_set_transform_matrix(B * Transform2D(0, Vector2(1, .34), 0, ps + Vector2(0, 3))); draw_circle(Vector2.ZERO, 11 - sin(t * 2.2 + i) * 1.5, Color(.05, .03, .08, .34)); draw_set_transform_matrix(B); ps.y -= 17 + sin(t * 2.2 + i) * 4
		_spm("mv%d_%d" % [mundo, i] if mundo < 9 else "npm_" + fam[i % 2], int(t * (11 if voa else 8) + i * 3), ps, 1 if cos(t * .55 + i * 2) > 0 else -1, B)
	draw_set_transform_matrix(B)
	# revoada ao longe
	for i in 7:
		var bx := fposmod(t * 58 + i * 34 - absf(i - 3) * 12, Wm + 700) - 350; var by := (90 + mundo * 13 % 60) * E + absf(i - 3) * 13 + sin(t * .7) * 16; var a := sin(t * 9 + i) * 6
		draw_polyline(PackedVector2Array([Vector2(bx - 9, by - a), Vector2(bx, by), Vector2(bx + 9, by - a)]), Color(.08, .06, .16, .85), 2.5)
	_clima(B)
	draw_set_transform_matrix(B)
var Bm := Transform2D()
## peça da folha nova, na grade de pixel do mapa; p é onde ela pisa
func _spm(n: String, i: int, p: Vector2, d: int, B: Transform2D, e := 1.0, cor := Color.WHITE, sy := 1.0) -> void:
	if not Dados.meta.has(n): return
	var mt: Dictionary = Dados.meta[n]; var q: Array = mt.q[i % mt.q.size()]; var k: float = mt.k * e * U / .92; var bm := B * Transform2D(0, Vector2(k * d, k * sy), 0, p.snapped(Vector2(.5, .5)))
	if mt.has("vivo"): Dados._vivas(self, mt, i, bm, cor, true)
	draw_set_transform_matrix(bm); draw_texture_rect_region(Dados.fo(mt.get("folha", "novos")), Rect2(-q[4], -q[5], q[2], q[3]), Rect2(q[0], q[1], q[2], q[3]), cor)
	if mt.has("vivo"): Dados._vivas(self, mt, i, bm, cor, false)
	draw_set_transform_matrix(B)
func _seta(h: Control, r: Rect2, s: int, _on: bool) -> void:
	var q := Rect2(r.get_center() - Vector2(18, 22) + Vector2(s * (1 + sin(t * 4)), 0), Vector2(36, 44)); h.draw_style_box(Estilo.arte("botao", 14), q); Estilo._icone(h, "i_dir" if s > 0 else "i_esq", q.get_center(), 18)
func _bicone(h: Control, r: Rect2, acao: String, ic: String) -> void:
	h.draw_style_box(Estilo.arte("botao", 14), r); if Controle.atual() == "pad": Controle.icone(h, acao, r.get_center(), 10)
	else: Estilo._icone(h, ic, r.get_center(), 18)
## interface do mapa: só o essencial, encostado nas bordas
func _texto() -> void:
	_des_dir(texto)
	var h := texto; var W := size.x; var H := size.y; var id := _id(no); var i: Dictionary = info.get(id, {}); var j: Dictionary = Dados.jog
	_iris(h)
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
	var s: String = ("Próximo mundo: %s" % Dados.MUNDOS[k - 1][0]) if _praca() else ((("Falta só a fase %s! A chave dela está na lojinha deste mundo." % _id(14)) if _trancada(14) else "Tudo vencido aqui! Volte pela praça.") if k == 23 else "Próxima fase: %s  %s" % [_id(k), info[_id(k)].nome]); Dados.txt(h, Vector2(W * .5, H - 24), s, 17, Color("ffe9a3"), 1, 6)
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
