extends Control
## Artbook vivo: chefes, história, formas do Ricky, inimigos e pranchas, todos animados. Abre pelo menu principal.
signal voltar; signal ver(id: String)
const ABA := ["HERÓI", "CHEFES", "SUBCHEFES", "INIMIGOS", "MORADORES", "PERIGOS", "TRUQUES", "CASTELOS", "HISTÓRIA", "ARTE"]; const CH := ["heroi", "chefes", "subs", "inimigos", "moradores", "perigos", "truques", "casas", "historia", "arte"]
static var aba := 0; static var it := [0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
var d := {}; var t := 0.0; var troca := 0.0; var lado := 1; var feitas := {}; var zoom := false; var pz := Vector2(.5, .5); var arr := false; var andou := 0.0; var tex := {}
func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT); focus_mode = FOCUS_ALL; texture_filter = TEXTURE_FILTER_NEAREST; d = JSON.parse_string(FileAccess.get_file_as_string("res://fases/galeria.json"))
	for i in Salvos.N: var s = Salvos.le(i); if s != null: for k in s.feitas: feitas[k] = true
	for i in Salvos.N: var s = Salvos.le(i); if s != null: for k in s.desbloq: pegou[k] = true
	for k in Dados.jog.get("desbloq", {}): pegou[k] = true
	_monta_listas(); GaleriaMais.listas(d); _so_o_que_tem()
	var f := Fundo.new(); f.moldura = false; f.primeiro_plano = false; f.tom = "tarde"; add_child(f); move_child(f, 0); f.show_behind_parent = true; grab_focus.call_deferred()
func _process(x: float) -> void: t += x; dito_t = maxf(0, dito_t - x); troca = maxf(0, troca - x * 5); queue_redraw()
func _s() -> String: return CH[aba]
func _l() -> Array: return d[CH[aba]]
func _i() -> Dictionary: return _l()[it[aba]]
func _aberto(x: Dictionary) -> bool: return not x.has("vazio") and not (x.has("segredo") and not feitas.has("9-10")) and not (x.has("fase") and not feitas.has(x.fase))
func _tx(n: String) -> Texture2D:
	if not tex.has(n): # imagem guardada como veio (webp), fora do importador: a galeria inteira pesa 4 MB, e não 20
		tex[n] = null; var c := "res://arte/galeria/%s.fundo" % n; var im := Image.new()
		if FileAccess.file_exists(c) and im.load_webp_from_buffer(FileAccess.get_file_as_bytes(c)) == OK: tex[n] = ImageTexture.create_from_image(im)
	return tex[n]
func _muda(s: int) -> void: zoom = false; fala_n = 0; dito_t = 0; Som.cala(); it[aba] = posmod(it[aba] + s, _l().size()); lado = s; troca = 1; Som.toca("clique")
func _vai_aba(n: int) -> void: zoom = false; fala_n = 0; dito_t = 0; Som.cala(); aba = posmod(n, ABA.size()); troca = 1; lado = 1; Som.toca("item")
func _ok() -> void:
	if not _aberto(_i()): Som.toca("bloco"); return
	if _s() == "historia": Som.toca("poder"); ver.emit(_i().id)
	elif _s() in ["subs", "chefes"]: _voz()
	elif _s() == "arte": zoom = not zoom; pz = Vector2(.5, .5); Som.toca("clique")
## ouvir o chefe: cada toque, a próxima frase dele
var fala_n := 0
func _voz() -> void:
	var f: Dictionary = Dados.falas.get(_i().get("id", ""), {}); var l: Array = []
	for z in f.get("marcos", []) + f.get("luta", []): if not l.has(z): l.append(z)
	if l.is_empty(): Som.toca("clique"); return
	Som.voz(_i().id, l[fala_n % l.size()]); dito = l[fala_n % l.size()]; dito_t = 4.5; fala_n += 1
var dito := ""; var dito_t := 0.0
func _sai() -> void:
	Som.toca("bloco")
	if zoom: zoom = false
	else: voltar.emit()
func _r(n: String) -> Rect2:
	var W := size.x; var H := size.y
	match n:
		"voltar": return Rect2(14, 10, 112, 38)
		"esq": return Rect2(8, H * .5 - 34, 48, 72)
		"dir": return Rect2(W - 56, H * .5 - 34, 48, 72)
		"card": return Rect2(66, 62, W - 132, H - 128)
		"ver": return Rect2(W * .5 + 40, H - 146, 230, 54)
	var k := int(n.substr(1)); var w := minf(124.0, (W - 142) / float(ABA.size()) - 5); return Rect2(132 + k * (w + 5) + maxf(0, (W - 142 - ABA.size() * (w + 5)) * .5), 10, w, 38)
func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.button_index == 1:
		if e.pressed: arr = true; andou = 0.0
		elif arr:
			arr = false
			if andou < 14: _clica(e.position)
	elif e is InputEventMouseMotion and arr:
		andou += e.relative.length()
		if zoom: pz -= e.relative / size * .8; pz = pz.clamp(Vector2.ZERO, Vector2.ONE)
	if e.is_action_pressed("ui_cancel"): accept_event(); _sai()
	elif e.is_action_pressed("ui_accept"): accept_event(); _ok()
	elif e.is_action_pressed("ui_right"): accept_event(); _dir(Vector2.RIGHT)
	elif e.is_action_pressed("ui_left"): accept_event(); _dir(Vector2.LEFT)
	elif e.is_action_pressed("ui_down"): accept_event(); _dir(Vector2.DOWN)
	elif e.is_action_pressed("ui_up"): accept_event(); _dir(Vector2.UP)
	elif (e is InputEventJoypadButton and e.pressed and e.button_index in [JOY_BUTTON_LEFT_SHOULDER, JOY_BUTTON_RIGHT_SHOULDER]): accept_event(); _vai_aba(aba + (1 if e.button_index == JOY_BUTTON_RIGHT_SHOULDER else -1))
	elif e is InputEventKey and e.pressed and not e.echo and e.keycode in [KEY_Q, KEY_E]: accept_event(); _vai_aba(aba + (1 if e.keycode == KEY_E else -1))
func _dir(v: Vector2) -> void:
	if zoom: pz = (pz + v * .12).clamp(Vector2.ZERO, Vector2.ONE); return
	if v.x != 0: _muda(int(v.x))
	else: _vai_aba(aba + int(v.y))
func _clica(p: Vector2) -> void:
	if zoom: zoom = false; return
	if _r("voltar").has_point(p): _sai(); return
	for k in ABA.size(): if _r("a%d" % k).has_point(p): _vai_aba(k); return
	if _r("esq").grow(8).has_point(p): _muda(-1)
	elif _r("dir").grow(8).has_point(p): _muda(1)
	elif _s() == "historia" and _r("ver").has_point(p) or _s() in ["arte", "subs", "chefes"] and _r("card").has_point(p): _ok()
	elif p.y > size.y - 60: var n := _l().size(); var k := int((p.x - (size.x - n * _pt()) * .5) / _pt()); if k >= 0 and k < n: _muda(k - it[aba]) if k != it[aba] else null
func _bt(r: Rect2, s: String, on: bool, tam := 17) -> void: draw_style_box(Estilo.caixa(Estilo.OURO, Color("fff3b8"), 3, 9, 6) if on else Estilo.caixa(Color("23307c"), Color("8fb0ff"), 2, 9, 3), r); Dados.txt(self, r.get_center() + Vector2(0, tam * .36), s, tam, Estilo.ESCURO if on else Color.WHITE, 1, 0 if on else 5)
func _par(s: String, p: Vector2, w: float, tam: int, cor: Color, salto := 0.0) -> float:
	var y := p.y; var a := ""
	for q in (s + " §").split(" "):
		if q == "§" or Dados.fonte.get_string_size(a + q, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x > w: Dados.txt(self, Vector2(p.x, y), a.strip_edges(), tam, cor, 0, 4); y += tam * 1.36 + salto; a = ""
		a += q + " "
	return y
func _draw() -> void:
	var W := size.x; var H := size.y; draw_rect(Rect2(0, 0, W, H), Color(.05, .03, .14, .62)); var x: Dictionary = _i(); var ab := _aberto(x)
	if zoom: _arte_zoom(); return
	_bt(_r("voltar"), "Voltar", false, 16); for k in ABA.size(): _bt(_r("a%d" % k), ABA[k], k == aba, 13 if _r("a0").size.x > 104 else 12)
	var c := _r("card"); c.position.x += lado * troca * troca * 90; var am := 1 - troca * .7; draw_style_box(Estilo.caixa(Color(.09, .07, .24, .95), Color("8f8be6"), 4, 16, 16), c)
	if x.has("vazio"): _vazio(c)
	elif _s() == "heroi" and (x.id == "ricky" or not x.has("golpes")): _forma(c, x)
	elif _s() in ["heroi", "chefes"]: _card(c, x, ab)
	elif _s() == "historia": _cap(c, x, ab)
	elif _s() == "inimigos": _inim(c, x)
	elif _s() == "subs": GaleriaMais.sub(self, c, x)
	elif _s() == "moradores": GaleriaMais.morador(self, c, x)
	elif _s() == "perigos": GaleriaMais.perigo(self, c, x)
	elif _s() == "truques": GaleriaTruques.carta(self, c, x)
	elif _s() == "casas": GaleriaMais.casa(self, c, x)
	else: _arte(c, x)
	for s in [-1, 1]: var q := _r("esq" if s < 0 else "dir").get_center() + Vector2(s * sin(t * 5) * 3, 0); draw_colored_polygon(PackedVector2Array([q + Vector2(s * 20, 0), q + Vector2(-s * 14, -28), q + Vector2(-s * 14, 28)]), Color(.06, .04, .12)); draw_colored_polygon(PackedVector2Array([q + Vector2(s * 14, 0), q + Vector2(-s * 10, -20), q + Vector2(-s * 10, 20)]), Estilo.OURO)
	var n := _l().size(); for k in n: draw_circle(Vector2((W - n * _pt()) * .5 + _pt() * .5 + k * _pt(), H - 46), 8 if k == it[aba] else 5, Estilo.OURO if k == it[aba] else Color(.9, .82, .68, .6))
	if tot.has(_s()) or _s() == "heroi": var kk := "formas" if _s() == "heroi" else _s(); if tot.has(kk): Dados.txt(self, Vector2(W - 20, H - 40), "%s: %d de %d" % [{"formas": "Formas", "chefes": "Chefes", "inimigos": "Inimigos", "subs": "Subchefes", "moradores": "Moradores", "perigos": "Perigos", "truques": "Truques", "casas": "Castelos e fortes"}[kk], 0 if x.has("vazio") else n, tot[kk]], 15, Color("ffe08a"), 2, 5)
	var ds := [["dir", "Virar"], ["mundos", "Seções"], ["voltar", "Voltar"]]; if _s() == "historia": ds.insert(0, ["ok", "Assistir"]) 
	if _s() == "arte": ds.insert(0, ["ok", "Ampliar"])
	if _s() in ["subs", "chefes"] and not x.has("vazio"):
		ds.insert(0, ["ok", "Ouvir a voz"])
		if dito_t > 0: # legenda da fala por cima da vitrine
			var lw_ := c.size.x * .44; var ls: Array = Dados.quebra(dito, 17, lw_ - 40); var hh := ls.size() * 24.0 + 18; var rr := Rect2(c.position.x + 26, c.end.y - hh - 62, lw_ - 16, hh); draw_style_box(Estilo.lisa(Color(.06, .03, .16, .92), Estilo.OURO, 2, 10), rr)
			for i in ls.size(): Dados.txt(self, Vector2(rr.get_center().x, rr.position.y + 27 + i * 24), ls[i], 17, Color("fff3c8"), 1, 4)
	Controle.linha(self, Vector2(W * .5, H - 18), ds, 14, 1, 11)
func _pt() -> float: return minf(34.0, (size.x - 90) / _l().size())
## a galeria só mostra o que o jogador já conquistou: formas pegas, chefes vencidos, inimigos das fases vencidas
var pegou := {}; var tot := {}
func _so_o_que_tem() -> void:
	if OS.get_cmdline_user_args().has("--tudo"): return
	var pr: Node = get_tree().root.get_child(get_tree().root.get_child_count() - 1); if pr.get("arg") is Dictionary and pr.arg.has("tudo"): return
	var mais := {}; GaleriaMais.filtra(d, feitas, mais)
	tot = {"formas": d.formas.size(), "chefes": d.chefes.size(), "inimigos": d.inimigos.size()}; tot.merge(mais)
	d.formas = d.formas.filter(func(z): return z.id == "ricky" or pegou.has(z.id) or z.id == "rickanjo" and feitas.has("9-10"))
	d.heroi = d.heroi.filter(func(z): return z.id == "ricky") + d.formas.filter(func(z): return not z.id in ["ricky", "rickanjo"]) + d.heroi.filter(func(z): return z.id == "rickanjo" and feitas.has("9-10")) # o Rikanjo usa a ficha completa dele
	d.chefes = d.chefes.filter(func(z): return feitas.has("10-8") if z.id == "tiktreta" else feitas.has("%d-10" % {"trollzito": 1, "moneycoach": 2, "climatico": 3, "teorico": 4, "ragegamer": 5, "guruzinha": 6, "haterzinho": 7, "botnet": 8, "rainha": 9, "rainhaf": 9}.get(z.id, 9)))
	d.arte = d.arte.filter(func(z): return not z.has("fase") or feitas.has(z.fase))
	d.inimigos = d.inimigos.filter(func(z): return z.fases.any(func(q): return feitas.has(q)))
	for k in CH.size(): if d[CH[k]].is_empty(): d[CH[k]] = [{"id": "", "vazio": true}]
	for k in CH.size(): it[k] = clampi(it[k], 0, d[CH[k]].size() - 1)
func _vazio(c: Rect2) -> void:
	Dados.txt(self, c.get_center() + Vector2(0, 6), "?", 110, Color(.62, .6, .85), 1, 12); Dados.txt(self, c.get_center() + Vector2(0, 62), {"chefes": "Vença o primeiro castelo para o chefe aparecer aqui.", "subs": "Vença o primeiro forte para o guardião aparecer aqui.", "casas": "Vença um forte ou um castelo para visitar por dentro quando quiser."}.get(_s(), "Vença fases para encher esta parte."), 19, Color.WHITE, 1, 5)
## listas montadas na hora com os dados do jogo
func _monta_listas() -> void:
	d.formas = []; d.inimigos = []; d.heroi = d.chefes.filter(func(z): return z.id in ["ricky", "rickanjo"]); d.chefes = d.chefes.filter(func(z): return not z.id in ["ricky", "rickanjo"])
	for k in ["ricky", "cabeludo", "capa", "eletrico", "gelo", "blindado", "ninja", "submarino", "mineiro", "mini", "nuvem", "gigante", "rickanjo"]:
		var nn: Array = Jogo.NOMES.get(k, ["Riky", "Pula, corre, se pendura e dá bundada"] if k == "ricky" else ["Rikanjo", "Voa livre e atira penas de luz"]); d.formas.append({"id": k, "nome": nn[0], "texto": nn[1] + "."})
	var on := {}; var fs_ := {}
	for w in 10:
		for n in 14:
			var a := FileAccess.open("res://fases/%d-%d.txt" % [w + 1, n + 1], FileAccess.READ); if a == null: continue
			while not a.eof_reached():
				var l := a.get_line(); if l == "---": break
				if l.begins_with("inimigo="): var f := l.substr(8).get_slice(" ", 0); if not on.has(f): on[f] = {}
				if l.begins_with("inimigo="): on[l.substr(8).get_slice(" ", 0)][w] = 1; var g0 := l.substr(8).get_slice(" ", 0); if not fs_.has(g0): fs_[g0] = []
				if l.begins_with("inimigo="): fs_[l.substr(8).get_slice(" ", 0)].append("%d-%d" % [w + 1, n + 1])
	for f in Inimigo.TAB.keys() + Inimigo2.TAB.keys(): var t0: Array = Inimigo.TAB[f] if Inimigo.TAB.has(f) else Inimigo2.TAB[f]; var ws: Array = on.get(f, {}).keys(); ws.sort(); d.inimigos.append({"id": f, "nome": t0[5], "tab": t0, "fases": fs_.get(f, []), "mundos": ws, "voa": f in Inimigo.VOA or f in Inimigo2.VOA})
	d.inimigos = d.inimigos.filter(func(z): return not z.fases.is_empty()) # bicho que não está em fase nenhuma não entra na conta
	d.inimigos.sort_custom(func(a, b): return (a.mundos[0] if a.mundos.size() else 10) < (b.mundos[0] if b.mundos.size() else 10))
## vitrine: o mundo do personagem com cachoeiras, chão e capim ao vento
func _vitrine(r: Rect2, mu: int, cor: Color) -> float:
	draw_rect(r.grow(4), cor); var b := r.size.x / ceilf(r.size.x / 44.0); var y := r.end.y - b; Palco.paisagem(self, "%d_a" % mu, r, t, Color(1, 1, .999), sin(t * .15) * 60); Palco.piso(self, mu, r.position.x, r.end.x - 2, y, r.end.y - 1, b / 48.0, t)
	for k in 9: var v := fposmod(t * (.06 + k * .013) + k * .23, 1.0); draw_circle(Vector2(r.position.x + fposmod(k * 71.0 + sin(t + k) * 24, r.size.x), r.position.y + v * (r.size.y - b)), 2.2, Color(Palco.FOLHA[mu][k % Palco.FOLHA[mu].size()], .85 * sin(v * PI)))
	return y
func _sombra(p: Vector2, l: float) -> void: draw_set_transform(p, 0, Vector2(1, .22)); draw_circle(Vector2.ZERO, l, Color(0, 0, 0, .38)); draw_set_transform(Vector2.ZERO)
func _legenda(r: Rect2, s: String) -> void: var w := Dados.fonte.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x + 24; draw_style_box(Estilo.lisa(Color(.06, .03, .16, .85), Estilo.OURO, 2, 9), Rect2(r.position + Vector2(10, 10), Vector2(w, 28))); Dados.txt(self, r.position + Vector2(10 + w * .5, 29), s, 14, Color.WHITE, 1, 3)
## o Riky mostra os movimentos básicos; cada forma mostra só o que ela tem de diferente: [pose, legenda, tiro ou efeito, segundos]
const MOSTRA := {
	"ricky": [["parado", "PARADO", "", 2.0], ["anda", "ANDANDO", "", 2.0], ["corre", "CORRENDO", "", 2.0], ["pula", "PULO", "", 1.3], ["bunda", "BUNDADA: FUMAÇA DOS DOIS LADOS", "", 1.9], ["combo", "SOCO, SOCO E GANCHO", "", 1.6], ["olha", "OLHAR PARA CIMA", "", 1.2], ["nada", "NADANDO", "", 2.2], ["escada", "ESCADA", "", 1.6], ["transf", "ESPECIAL: CHUVA DE LIKE", "", 1.6], ["derrota:m18_queima", "DERROTA: PEGOU FOGO", "", 3.4], ["derrota:m18_choca", "DERROTA: LEVOU CHOQUE", "", 2.8], ["derrota:m18_gela", "DERROTA: VIROU PICOLÉ", "", 2.6], ["derrota:m18_amassa", "DERROTA: FOI AMASSADO", "", 2.8], ["derrota:m18_veneno", "DERROTA: VENENO", "", 3.4], ["derrota:m18_fura", "DERROTA: PISOU NO ESPINHO", "", 3.0]],
	"cabeludo": [["lanca", "BOLA DE FOGO", "fogo", 1.5], ["lanca", "BOLA DE FOGO", "fogo", 1.5], ["bunda", "BUNDADA: ONDA DE FOGO", "", 1.9], ["r13_tocha_corre", "ESPECIAL: TOCHA VIVA", "", 2.6]],
	"capa": [["giro", "GIRO DA CAPA: ABRE BLOCOS", "", 1.3], ["giro3", "SEGURE: TRÊS VOLTAS... E ELE FICA TONTO", "", 3.5], ["capa_voa", "VOO", "", 2.4], ["capa_vela", "PLANAR", "", 2.0], ["bunda", "BUNDADA: RAJADA DE VENTO", "", 1.9], ["transf", "ESPECIAL: FURACÃO", "", 1.6]],
	"eletrico": [["golpe", "RAIO QUE ATRAVESSA", "bola_raio", 1.5], ["corre", "CORRE MAIS", "", 1.8], ["bunda", "BUNDADA: RAIO PELO CHÃO", "", 1.9], ["transf", "ESPECIAL: TEMPESTADE", "", 1.7]],
	"gelo": [["golpe", "BOLA DE GELO", "bola_gelo", 1.5], ["golpe", "CONGELA ÁGUA E LAVA", "bola_gelo", 1.5], ["bunda", "BUNDADA: ESPINHOS DE GELO", "", 1.9], ["transf", "ESPECIAL: ERA DO GELO", "", 1.7]],
	"blindado": [["golpe", "SOCO QUE QUEBRA ROCHA", "px_bate", 1.5], ["bunda", "BUNDADA: ROCHEDOS DO CHÃO", "", 2.1], ["transf", "ESPECIAL: FORTALEZA", "", 1.7]],
	"ninja": [["k18_golpe", "CORTE DE KATANA", "px_corte", 1.2], ["salto2", "PULO DUPLO", "", 1.5], ["k18_gruda", "GRUDA NA PAREDE", "", 2.0], ["corre", "O MAIS RÁPIDO", "", 1.6], ["bunda", "BUNDADA: CORTE DUPLO", "", 1.9], ["transf", "ESPECIAL: MIL CORTES", "", 1.6]],
	"submarino": [["nada", "NADO LIVRE", "", 2.4], ["lanca", "JATO D'ÁGUA", "jato_ponta", 1.5], ["bunda", "BUNDADA: ONDA DO MAR", "", 1.9], ["transf", "ESPECIAL: TSUNAMI", "", 1.7]],
	"mineiro": [["golpe", "PICARETA", "px_bate", 1.5], ["agacha", "CAVA O CHÃO", "", 1.4], ["bunda", "BUNDADA: PEDRAS E TORRÕES", "", 1.9], ["transf", "ESPECIAL: DINAMITE", "", 1.7]],
	"mini": [["corre", "PASSA PELA FRESTA", "", 2.0], ["pula", "PULO LEVE", "", 1.4], ["bunda", "BUNDADA: FUMACINHA", "", 1.9], ["transf", "ESPECIAL: ATAQUE DOS MINIS", "", 1.7]],
	"nuvem": [["pula", "CRIA UMA NUVEM PARA PISAR", "", 1.7], ["lanca", "NUVEM DE TEMPESTADE", "nuvinha", 1.7], ["bunda", "BUNDADA: SOPRO DE NUVEM", "", 1.9], ["transf", "ESPECIAL: CÉU ABERTO", "", 1.7]],
	"gigante": [["golpe", "MURRO GIGANTE", "px_bate", 1.5], ["bunda", "BUNDADA: TERREMOTO", "", 2.2], ["transf", "ESPECIAL: TERREMOTO", "", 1.7]]}
func _forma(c: Rect2, x: Dictionary) -> void:
	var r := Rect2(c.position + Vector2(18, 18), Vector2(c.size.x * .52, c.size.y - 36)); var cor: Color = Jogo.COR_F.get(x.id, Color("ffc526")); var mu: int = {"ricky": 1, "cabeludo": 1, "capa": 6, "eletrico": 8, "gelo": 3, "blindado": 5, "ninja": 4, "submarino": 7, "mineiro": 7, "mini": 2, "nuvem": 6, "gigante": 9, "rickanjo": 9}[x.id]; var y := _vitrine(r, mu, cor)
	var F: Array = MOSTRA[x.id]; var som_: float = 0.0; for z in F: som_ += z[3]
	var tt := fposmod(t, som_); var k := 0; while tt > F[k][3]: tt -= F[k][3]; k += 1
	if str(F[k][0]).begins_with("derrota:"): _derrota(r, str(F[k][0]).substr(8), tt, y); _legenda(r, F[k][1]); _forma_txt(c, r, x, cor); return
	var a: String = F[k][0]; var u: float = tt / F[k][3]; var es := 1.9 if x.id != "gigante" else 1.55; var px := r.get_center().x - (r.size.x * .14 if F[k][2] != "" else 0.0); var py := y + 3; var pf: String = "r13_" + x.id + "_"; var n: String = a if Dados.meta.has(a) else pf + a.trim_suffix("3") if a == "giro3" else (a if Dados.meta.has(a) else pf + a); var nq: int = Dados.meta[n].q.size(); var fx_: String = F[k][2]
	var q: int = {"corre": int(t * 10 * maxf(1.0, nq / 5.0)), "anda": int(t * 8 * maxf(1.0, nq / 8.0)), "fala": int(t * 6), "nada": int(t * 7), "escada": int(t * 6)}.get(a, int(t * 7))
	match a:
		"parado": q = [0, 0, 0, 1, 1, 0, 0, 2][int(t * 2.4) % 8]
		"pula", "salto2": py -= sin(u * PI) * 105; n = pf + ("pula" if u < .5 else "cai"); q = int(fposmod(u, .5) * 2 * Dados.meta[n].q.size())
		"bunda": q = 1; py -= maxf(0, 1 - u / .42) * 130
		"combo": q = mini(nq - 1, int(u * nq))
		"golpe", "lanca", "k18_golpe": q = mini(nq - 1, int(u * 1.5 * nq)) if u < .66 else 0
		"capa_voa", "capa_vela", "r13_tocha_corre": py -= (54 + sin(t * 2.2) * 10) if a != "r13_tocha_corre" else 0.0
		"r13_capa_giro", "giro": q = clampi(int((tt - .2) * 42), 0, 23)
		"giro3":
			var tg := clampi(int((tt - .2) * 50), 0, 71)
			q = tg if tg < 12 else (12 + tg if tg < 24 else (36 + (tg - 24) % 12 if tg < 48 else (tg if tg < 60 else tg - 48)))
			if tt > 1.66: n = "r13_capa_tonto"; q = mini(31, int((tt - 1.66) * 19))
		"transf": q = [1, 2, 2, 3][mini(3, int(u * 4))]
	if a == "nada": py -= 46
	if a == "k18_gruda": draw_rect(Rect2(px + 2, r.position.y + 30, 26, y - r.position.y - 30), Color(.16, .13, .24)); draw_rect(Rect2(px + 2, r.position.y + 30, 4, y - r.position.y - 30), Color(.4, .36, .55)); py -= 70 - 14 * u
	if a == "salto2" and u > .3 and u < .62: n = pf + "salto2"; q = 0
	_sombra(Vector2(px, y + 4), 44 * es * .5)
	if a == "transf": var f: String = Jogo.ESP.get(x.id if x.id != "ricky" else "", "fx_luz"); if u < .7: Dados.sp(self, f, int(u / .7 * int(Dados.meta[f].q.size())), px + 92, y + 4 - (0 if f in ["fx_gelo", "fx_terra", "fx_boom", "fx_agua"] else 90), 1, 1.5)
	if a == "salto2" and x.id == "ninja" and u > .32 and u < .95: draw_arc(Vector2(px, py - 60), 40, u * 9, u * 9 + 4.2, 20, Color(1, .6, .8, .7), 4)
	var ro := u * TAU * 2 if n == pf + "salto2" else 0.0; if ro != 0.0: py -= 40
	if x.id == "nuvem" and a == "pula" and u > .45: Dados.sp(self, "nuvinha", int(t * 5) % 4, px, y - 30, 1, 1.5)
	Dados.sp(self, n, q % Dados.meta[n].q.size(), px, py, 1, es, Color.WHITE, ro)
	if fx_ != "" and Dados.meta.has(fx_) and u > .24: # o tiro de verdade daquela forma, saindo da mão e batendo num alvo
		var v := (u - .24) / .76; var x1 := px + 54 + v * r.size.x * .62; var fq: int = Dados.meta[fx_].q.size()
		if fx_.begins_with("px_") or fx_.begins_with("fx_"):
			if v < .6: Dados.sp(self, fx_, int(v / .6 * fq), px + 62 * es * .62, py - (44 * es if fx_.begins_with("px_") else -2.0), 1, 1.2)
		else: if x1 < r.end.x - 16: Dados.sp(self, fx_, int(t * 12) % fq, x1, py - 42 * es + (absf(sin(v * 9)) * -26 + 34 if fx_ in ["fogo", "bola_gelo"] else 0.0), 1, 1.5)
	if a == "bunda" and u > .42: _onda(x.id if x.id != "ricky" else "", px, y + 4, (u - .42) * F[k][3] * 60.0, es)
	_legenda(r, F[k][1]); _forma_txt(c, r, x, cor)
## as derrotas do Riky, com voo, queda e final de cada causa
func _derrota(r: Rect2, mk: String, tt: float, y: float) -> void:
	var s: Dictionary = Derrota.SEQ[mk]; var f := int(tt * 60); var px := r.get_center().x; var ar := 44; var n: String = s.ar; var i := f / 3; var py := y + 3
	if f < ar: py -= sin(f / float(ar) * PI) * 90; px += (f / float(ar) - .5) * -50
	else:
		px -= 25; f -= ar
		if f < int(s.t): n = s.chao; i = f / (3 if mk == "m18_queima" else 4); px += sin(f * .05) * 60 if mk == "m18_queima" else 0.0
		else:
			f -= int(s.t); var nc: int = Dados.meta[s.cai].q.size() if s.cai != "" else 0
			if f < nc * 4: n = s.cai; i = f / 4
			else: n = s.fim; i = (f - nc * 4) / 5
	_sombra(Vector2(px, y + 4), 40); Dados.sp(self, n, i, px, py, 1, 1.9)
func _forma_txt(c: Rect2, r: Rect2, x: Dictionary, cor: Color) -> void:
	var X := r.end.x + 26; var lw := c.end.x - X - 20; Dados.txt(self, Vector2(X, c.position.y + 60), x.nome, 32, cor.lightened(.3), 0, 8); var yy := _par(x.texto, Vector2(X, c.position.y + 98), lw, 19, Color.WHITE)
	if Jogo.ITEM.has(x.id): Dados.ic(self, Jogo.ITEM[x.id], Vector2(X + 34, yy + 34), 56); Dados.txt(self, Vector2(X + 76, yy + 42), "Item da transformação", 16, Color("ffe08a"), 0, 4); yy += 78
	yy += 14; var se: Dictionary = Super.TAB.get(x.id if x.id != "ricky" else "", {}); if se.is_empty(): return
	Dados.txt(self, Vector2(X, yy), "Especial: " + se.nome, 18, cor.lightened(.3), 0, 4); Dados.txt(self, Vector2(X, yy + 20), se.papel, 14, Color("ffe08a"), 0, 3); _par(se.txt + " Aperte o botão ESPECIAL. São 2 por fase.", Vector2(X, yy + 44), lw, 15, Color(.92, .94, 1))
const ONDA := {"": [["bl_po", 0, .85]], "mini": [["bl_po", 0, .5]], "gigante": [["bl_fumo", 0, 1.3], ["bl_rocha0", 74, 1.0], ["bl_rocha1", 120, .75]], "blindado": [["bl_fumo", 0, 1.2], ["bl_rocha0", 62, .84], ["bl_rocha1", 104, .6]], "mineiro": [["bl_po", 0, 1.1], ["bl_rocha1", 60, .5]],
	"gelo": [["bl_neve", 0, .85], ["bl_gelo0", 50, .66], ["bl_gelo1", 86, .48]], "eletrico": [["bl_raio", 0, 1.0]], "cabeludo": [["bl_fogo", 0, .95]], "submarino": [["bl_agua", 0, 1.0]], "ninja": [["bl_corte", 0, .95], ["bl_po", 0, .5]], "nuvem": [["bl_nuvem", 0, 1.0]], "capa": [["bl_vento", 0, 1.0]]}
func _onda(p: String, px: float, y: float, f: float, es: float) -> void:
	for z in ONDA.get(p, ONDA[""]):
		var nq: int = Dados.meta[z[0]].q.size(); var i := int((f - z[1] * .06) / 2.3)
		if i >= 0 and i < nq: for s in [-1, 1]: Dados.sp(self, z[0], i, px + s * (12 + z[1]) * es * .62, y, s, z[2] * es * .62)
func _inim(c: Rect2, x: Dictionary) -> void:
	var r := Rect2(c.position + Vector2(18, 18), Vector2(c.size.x * .52, c.size.y - 36)); var mu: int = (x.mundos[0] if x.mundos.size() else 0) + 1; var cor := Color(Palco.FOLHA[mu][0]).lightened(.15); var y := _vitrine(r, mu, cor)
	# tamanho e passo do jogo: anda até a beirada, para, ataca e volta
	var VEL := 62.0; var mei: float = r.size.x * .5 - x.tab[0] * .5 - 26; var ida: float = mei * 2 / VEL; var esp: float = 1.6 if Dados.meta.has(x.id + "_parado") and not x.voa else 0.0; var ap: float = 1.9 if Dados.meta.has("es_" + x.id) else 0.0; var cic: float = (ida + esp + 1.7 + ap) * 2; var volta := int(t / cic * 2.0); var tt := fposmod(t, cic); var vo: bool = tt > cic * .5; if vo: tt -= cic * .5
	var at: bool = tt > ida + esp; var par: bool = tt > ida and not at; var di := -1 if vo else 1; var px: float = r.get_center().x + di * (-mei + minf(tt, ida) * VEL); var py: float = y + 3 - ((74 + sin(t * 3) * 12) if x.voa else 0.0); var n: String = x.id + ("_ataca" if at and Dados.meta.has(x.id + "_ataca") else ("_parado" if par else "_anda")); _sombra(Vector2(px, y + 4), x.tab[0] * .5); var nq: int = Dados.meta[n].q.size()
	var qi := int((tt - ida - esp) / 1.7 * nq) if at else int(tt * 9) if par else int((t * (7 if nq < 16 else 16)) if x.voa else minf(tt, ida) * VEL / (x.tab[0] * 1.7) * nq)
	if tt > ida + esp + 1.7: # levou a bundada: cada volta mostra um poder diferente
		var fe := (tt - ida - esp - 1.7) * 60.0; var pw: String = ["", "eletrico", "gelo", "cabeludo", "submarino", "capa", "ninja"][volta % 7]; var ev: String = Bundada.EV.get(pw, ""); var ix := mini(17, int(fe / 4.0)); var ch := y + 3
		if fe < 98 or int(fe) % 8 < 4: Dados.sp(self, "es_" + x.id, ix, px, ch, di, 1.0, Bundada.TINTA.get(pw, Color.WHITE))
		if ev != "" and fe < 90: var ne: int = Dados.meta[ev].q.size(); Dados.sp(self, ev, mini(ne - 1, int(fe / 4)) if ev in ["ev_gelo", "ev_corte"] else int(fe / 4) % ne, px, ch - maxf(20, x.tab[1] * .5), 1, clampf(x.tab[0] / 46.0, .8, 1.5))
		if fe < 34: for s_ in [-1, 1]: Dados.sp(self, "bl_po", mini(15, int(fe / 2.2)), px + s_ * 16, ch + 2, s_, .6)
		_legenda(r, "LEVOU A BUNDADA" + {"": "", "eletrico": " ELÉTRICA", "gelo": " DE GELO", "cabeludo": " DE FOGO", "submarino": " D'ÁGUA", "capa": " DE VENTO", "ninja": " NINJA"}[pw])
	else: Dados.sp(self, n, qi % nq, px, py, di, 1.0); _legenda(r, "ATACANDO" if at else "PARADO" if par else ("VOANDO" if x.voa else "ANDANDO"))
	var X := r.end.x + 26; var lw := c.end.x - X - 20; var yy := _par(x.nome, Vector2(X, c.position.y + 58), lw, 29, cor.lightened(.3)); if x.tab.size() > 6: yy = _par(x.tab[6], Vector2(X, yy + 2), lw, 18, Color.WHITE)
	yy += 16; for i in int(x.tab[2]): Dados.ic(self, "ui_coracao", Vector2(X + 10 + i * 26, yy), 22)
	yy += 38; for z in [["Pisão", x.tab[3]], ["Fogo", x.tab[4]]]: Estilo._icone(self, "i_ok" if z[1] else "i_x", Vector2(X + 14, yy), 24); Dados.txt(self, Vector2(X + 38, yy + 6), z[0] + (" funciona" if z[1] else " não funciona"), 17, Color.WHITE, 0, 4); yy += 38
	if x.mundos.size(): Dados.txt(self, Vector2(X, yy + 8), "Aparece " + ("no mundo " if x.mundos.size() == 1 else "nos mundos ") + ", ".join(x.mundos.map(func(w): return str(w + 1))), 16, Color("ffe08a"), 0, 4)
	Dados.txt(self, Vector2(c.end.x - 24, c.end.y - 22), "%d / %d" % [it[aba] + 1, _l().size()], 15, Color("e8d2ad"), 2, 4)
func _card(c: Rect2, x: Dictionary, ab: bool) -> void:
	var lp := c.size.x * .44; var r := Rect2(c.position + Vector2(18, 18), Vector2(lp, c.size.y - 36)); var cor := Color(Cena.COR.get(x.id, "ffd23a")); var mu: int = {"trollzito": 1, "moneycoach": 2, "climatico": 3, "teorico": 4, "ragegamer": 5, "guruzinha": 6, "haterzinho": 7, "botnet": 8, "rainha": 9, "rainhaf": 9, "rickanjo": 9, "tiktreta": 10}.get(x.id, 1); var y := _vitrine(r, mu, cor)
	var nfo: int = {"tiktreta": 5, "rainha": 3}.get(x.id, 1); var tf_ := fposmod(t, LONGA + OUTRA * (nfo - 1)) if nfo > 1 else t; var fo_ := 0 if tf_ < LONGA or nfo == 1 else 1 + int((tf_ - LONGA) / OUTRA) # a primeira forma mostra todos os movimentos; as outras vêm depois
	var b: String = "tt%d" % (fo_ + 1) if x.id == "tiktreta" else (x.id if x.id != "rainha" else ["rainha", "rainha2", "rainha3"][fo_]); var es := 1.75 if x.id in ["ricky", "rickanjo"] else (1.45 if x.id != "rainhaf" else 1.25); var tt := fposmod(t if fo_ == 0 else tf_ - LONGA, 7.0); var pe := Vector2(r.get_center().x, y + 4); var fase_ := 0 if tt < 2.6 else (1 if tt < 5.0 else 2); var n: String = b + ["_anda", "_fala" if x.id != "tiktreta" else "_golpe2", "_ataca"][fase_]; var dr := 1; var nov: bool = Chefe.NOVO.has(x.id); var t9 := fposmod(t, 11.0 if feitas.has("%d-10" % mu) else 7.0) # a derrota só aparece para quem já venceu este chefe
	if nov: fase_ = 0 if t9 < 2.6 else (2 if t9 < 4.6 else (3 if t9 < 7.0 else 4)); n = b + ["_anda", "", "_ataca", "_especial" if t9 < 5.3 else "_esp_l", "_cai" if t9 < 9.2 else "_caido"][fase_]; tt = t9 if t9 < 2.6 else (5.0 + (t9 - 2.6) if t9 < 4.6 else 5.0); es = 1.25
	if ab and Chefe.TAB.has(x.id) and Dados.meta.has(b + "_parado") and (Dados.meta.has(x.id + "_senta") or Dados.meta.has(b + "_salta")): _chefe_mov(r, x, b, y, tf_ if fo_ == 0 else tf_ - LONGA - OUTRA * (fo_ - 1), feitas.has("%d-10" % mu) or x.id == "tiktreta"); _card_txt(c, r, x, ab, cor); return
	var gk := int((tt - 5.0) * 12) % 20; var soca: bool = x.id == "ricky" and fase_ == 2 # direita, esquerda e gancho, como na fase
	if x.id == "rickanjo" and fase_ == 2: n = b + "_especial"
	if x.id in ["ricky", "rickanjo"]: n = "r13_%s_%s" % [x.id, ["anda", "fala", "combo" if soca else "lanca"][fase_]]
	if fase_ == 0: pe.x += sin(tt / 2.6 * TAU) * r.size.x * .20; dr = 1 if cos(tt / 2.6 * TAU) > 0 else -1
	if fase_ == 2: pe.x -= 50
	_sombra(pe, 46 * es)
	if not ab: Dados.sp(self, ("r13_" + b if b in ["ricky", "rickanjo"] else b) + "_anda", 0, pe.x, pe.y, 1, es, Color(.04, .02, .10)); Dados.txt(self, r.get_center() - Vector2(0, 20), "?", 90, Color.WHITE, 1, 10)
	else:
		if x.id == "rickanjo": Cena.asas(self, pe, dr, es, t, true)
		var nq: int = Dados.meta[n].q.size(); var fi := int(t * (9 if x.id == "ricky" else 7)) % nq if fase_ < 2 else mini(nq - 1, int((tt - 5.0) * (8 if x.id == "ricky" else 6)))
		if nov: fi = int(t * 7) % nq if fase_ == 0 or n.ends_with("_esp_l") else (mini(nq - 1, int((t9 - 2.6) * 7)) if fase_ == 2 else (mini(nq - 1, int((t9 - 4.6) * 8)) if fase_ == 3 else (mini(nq - 1, int((t9 - 7.0) * 7)) if t9 < 9.2 else int(t * 6) % nq)))
		if soca: fi = gk * nq / 20
		Dados.sp(self, n, fi, pe.x, pe.y, dr, es)
		if soca and gk in [4, 10, 16]: Dados.sp(self, "px_bate" if gk < 16 else "px_crit", 4, pe.x + 62 * es * .8, pe.y - (52 if gk < 16 else 74) * es, 1, 1.1)
		if x.id == "rickanjo": Cena.aureola(self, pe + Vector2(2, -90 * es), es, t)
		if fase_ == 2 and tt > 5.4 and not soca:
			var tk: String = Chefe.TAB[x.id][6] if Chefe.TAB.has(x.id) else ("pena" if x.id == "rickanjo" else "grito"); var v := tt - 5.4
			for z in 3: var tx_ := pe.x + 80 + v * 420 - z * 62; if tx_ > pe.x + 40 and tx_ < r.end.x - 24: Dados.sp(self, tk, int(t * 9) % Dados.meta[tk].q.size(), tx_, pe.y - 60 * es, 1, 1.3)
		_legenda(r, ["ANDANDO", "FALANDO", "ATACANDO" if not soca else "SOCOS E GANCHO", "ESPECIAL", "DERROTA"][fase_])
	_card_txt(c, r, x, ab, cor)
## o chefe mostra tudo o que sabe fazer, um movimento de cada vez; a derrota só aparece para quem já venceu
const LONGA := 15.8; const OUTRA := 15.6 # a primeira forma e cada uma das outras
func _chefe_mov(r: Rect2, x: Dictionary, b: String, y: float, tempo: float, venceu: bool) -> void:
	var F := [["senta", "NO TRONO", 2.6], ["parado", "PARADO", 1.6], ["anda", "ANDANDO", 2.8], ["corre", "CORRENDO", 1.8], ["ataca", "ATACANDO", 1.8], ["salta", "SALTANDO", 1.0], ["especial", "ESPECIAL", .8], ["esp_l", "ESPECIAL", 1.9], ["tonto", "TONTO", 1.5]]
	if b != "tt1" and (b != x.id or x.id == "rainhaf"): F = F.filter(func(z): return z[0] != "senta"); F.insert(4, ["golpe2", "OUTRO GOLPE", 1.8]); F.insert(5, ["fala", "FALANDO", 1.8]); F.append(["dano", "APANHOU", .6]); venceu = false
	if venceu: F += [["cai", "DERROTA", 1.3], ["caido", "DERROTA", 1.6]]
	F = F.filter(func(z): return Dados.meta.has((x.id if z[0] == "senta" else b) + "_" + z[0])); var som_ := 0.0; for z in F: som_ += z[2]
	var tt := fposmod(tempo, som_); var k := 0
	while tt > F[k][2]: tt -= F[k][2]; k += 1
	var a: String = F[k][0]; var u: float = tt / F[k][2]; var n: String = (x.id if a == "senta" else b) + "_" + a; var nq: int = Dados.meta[n].q.size(); var px := r.get_center().x; var py := y + 4; var dr := 1; var q := int(tt * 8); var es := 1.25
	match a:
		"anda", "corre": px += sin(u * TAU) * r.size.x * .20; dr = 1 if cos(u * TAU) > 0 else -1; q = int(tt * (8 if a == "anda" else 12))
		"ataca", "golpe2", "fala", "especial", "cai": q = mini(nq - 1, int(u * 1.1 * nq))
		"salta": q = mini(nq - 1, int(u * nq)); py -= sin(u * PI) * 80
		"senta": es = 1.12; dr = -1; Dados.sp(self, "trono_" + x.id, 0, px, py + 3, 1, es)
	if a != "senta": _sombra(Vector2(px, y + 4), 46 * es)
	Dados.sp(self, n, q % nq, px, py, dr, es)
	if a == "senta" and Dados.meta.has("trono_" + x.id + "_f"): Dados.sp(self, "trono_" + x.id + "_f", 0, px, py + 3, 1, es)
	_legenda(r, F[k][1])
func _card_txt(c: Rect2, r: Rect2, x: Dictionary, ab: bool, cor: Color) -> void:
	var y := 0.0
	var X := r.end.x + 26; var lw := c.end.x - X - 22; y = c.position.y + 44; Dados.txt(self, Vector2(X, y), x.nome if ab else "???", 34, cor.lightened(.25), 0, 8); var tag: String = x.mundo; var tl := Dados.fonte.get_string_size(tag, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x + 22; draw_style_box(Estilo.caixa(cor.darkened(.45), cor, 2, 8), Rect2(c.end.x - tl - 18, y - 26, tl, 28)); Dados.txt(self, Vector2(c.end.x - tl * .5 - 18, y - 7), tag, 14, Color.WHITE, 1, 3)
	if not ab: Dados.txt(self, Vector2(X, y + 32), "Segredo do último castelo", 18, Color("e8d2ad")); _par("Vença a Feiticeira Tiktoker para descobrir quem é.", Vector2(X, y + 74), lw, 18, Color.WHITE); return
	Dados.txt(self, Vector2(X, y + 27), x.titulo, 18, Color("e8d2ad"), 0, 5); y = _par("“%s”" % x.bordao, Vector2(X, y + 62), lw, 19, Color("ffe08a")); y = _par(x.texto, Vector2(X, y + 8), lw, 17, Color.WHITE)
	y += 6; for i in int(x.vida): Dados.ic(self, "ui_coracao", Vector2(X + 10 + i * 24, y), 20)
	y += 30; Dados.txt(self, Vector2(X, y), "Golpes", 14, cor.lightened(.3), 0, 4); y = _par(x.golpes, Vector2(X + 92, y), lw - 92, 15, Color(.92, .94, 1)); Dados.txt(self, Vector2(X, y + 4), "Fraqueza", 14, cor.lightened(.3), 0, 4); _par(x.fraqueza, Vector2(X + 92, y + 4), lw - 92, 15, Color(.92, .94, 1))
func _cap(c: Rect2, x: Dictionary, ab: bool) -> void:
	var r := Rect2(c.position + Vector2(18, 18), Vector2(c.size.x * .5 - 10, c.size.y - 36)); var tf := Dados.fundo(Palco.nome(x.fundo)); draw_rect(r.grow(4), Estilo.OURO if ab else Color(.4, .4, .6)); var k := maxf(r.size.x / tf.get_width(), r.size.y / tf.get_height()); var s := r.size / k; draw_texture_rect_region(tf, r, Rect2((tf.get_size() - s) * Vector2(.5, .5), s), Color.WHITE if ab else Color(.12, .10, .22))
	if ab:
		var q: String = x.id.trim_prefix("pos_"); var ci: Array = {"abertura": ["quarto", "milhao", "rainha", "enxame", "portal", "queda", "caiu"], "virada": ["viral", "chao", "anjo"], "liquidificador": ["tomada"], "final": ["sacada", "festa", "jantar"], "final_v": ["cidade", "mesa", "jantar"], "gancho": ["festa"]}.get(q, [])
		if ci.size(): Cena.cine(self, ci[int(t / 3.2) % ci.size()], t, r, false, 0.0, 1.0)
		else:
			var mu := int(str(x.fundo)[0]); var y := _vitrine(r, mu, Estilo.OURO); var quem := int(t / 2.4) % 2; var bb: String = q if Dados.meta.has(q + "_fala") else "trollzito"
			for z in 2: var nn: String = ["r13_ricky", bb][z]; var px: float = r.position.x + r.size.x * [.27, .70][z]; _sombra(Vector2(px, y + 4), 50); Dados.sp(self, nn + "_fala", int(t * 9) % Dados.meta[nn + "_fala"].q.size() if quem == z else 0, px, y + 4, [1, -1][z], 1.35 if z == 0 else 1.2)
	else: Dados.txt(self, r.get_center() + Vector2(0, 26), "?", 90, Color(.6, .6, .85), 1, 10)
	var X := r.end.x + 28; var lw := c.end.x - X - 22; var y2 := _par(x.nome if ab else "???", Vector2(X, c.position.y + 56), lw, 30, Color("ffe08a")); _par(x.texto if ab else "Este capítulo abre quando você vencer o castelo " + str(x.get("fase", "")) + ".", Vector2(X, y2 + 8), lw, 19, Color.WHITE)
	if ab: var b := _r("ver"); _bt(b, "      ASSISTIR", true, 20); Estilo._icone(self, "i_play", b.position + Vector2(44, 27), 24)
func _arte(c: Rect2, x: Dictionary) -> void:
	var tx := _tx(x.id); var r := Rect2(c.position + Vector2(14, 14), c.size - Vector2(28, 84)); var k := minf(r.size.x / tx.get_width(), r.size.y / tx.get_height()); var s := tx.get_size() * k; var p := r.position + (r.size - s) * .5; draw_rect(Rect2(p, s).grow(3), Estilo.OURO); draw_texture_rect(tx, Rect2(p, s), false); Dados.txt(self, Vector2(c.get_center().x, c.end.y - 42), x.nome, 22, Color("ffe08a"), 1, 6); Dados.txt(self, Vector2(c.get_center().x, c.end.y - 17), x.texto, 15, Color.WHITE, 1, 4)
func _arte_zoom() -> void:
	var tx := _tx(_i().id); draw_rect(Rect2(Vector2.ZERO, size), Color(.04, .02, .10)); var k := maxf(size.x / tx.get_width(), size.y / tx.get_height()) * 1.5; var s := tx.get_size() * k; draw_texture_rect(tx, Rect2((size - s) * pz, s), false); Controle.linha(self, Vector2(size.x * .5, size.y - 24), [["dir", "Mover"], ["voltar", "Fechar"]], 15)
	if Controle.atual() == "toque": Dados.txt(self, Vector2(size.x * .5, size.y - 18), "Arraste para mover. Toque para fechar.", 16, Color.WHITE, 1, 6)
