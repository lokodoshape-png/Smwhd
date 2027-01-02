class_name Cena extends Control
## Cutscenes e conversas, tocadas a partir de fases/historia.json com os sprites do jogo.
## Toque, Enter ou A: avança. Botão Pular, Esc ou B: fecha a cena.
signal fim
const NOME := {"ricky": "Riky", "rickanjo": "Rikanjo", "rainha": "Feiticeira Tiktoker", "rainhaf": "Feiticeira Viral", "vitamina": "Feiticeira Offline", "trollzito": "Trollzito", "moneycoach": "Moneycoach", "climatico": "Climático", "teorico": "Teórico", "ragegamer": "Ragegamer", "guruzinha": "Mimizinha", "haterzinho": "Haterzinho", "botnet": "BotNÉT", "tiktreta": "Senhor TIKTRETA", "narra": ""}
const COR := {"ricky": "ffd23a", "rickanjo": "ffe890", "rainha": "ff4050", "rainhaf": "ff3040", "vitamina": "d8b8c0", "trollzito": "ff7060", "moneycoach": "ffc83c", "climatico": "7cc8ff", "teorico": "c08aff", "ragegamer": "ff6a3c", "guruzinha": "ff9ae0", "haterzinho": "9aa8ff", "botnet": "ff5a50", "tiktreta": "ff4ad8"}
static var roteiro := {}; static var atual_n := 0
var id := ""; var passos := []; var i := -1; var t := 0.0; var esp := 0.0; var at := {}; var ordem := []; var an := []; var fal := {}; var ft := 0.0; var bg := ""; var solo := "colinas"; var preto := 0.0; var esc := 0.0; var clarao := 0.0; var ccor := Color.WHITE; var treme := 0.0; var tit := {}; var chat := []; var viz := -1.0; var viz_a := -1.0; var pix := {}; var feixe := ""; var voa := []; var auto := false; var acabou := false; var so_fala := true; var cin := {}
static func tem(k: String) -> bool:
	if roteiro.is_empty(): roteiro = JSON.parse_string(FileAccess.get_file_as_string("res://fases/historia.json"))
	return roteiro.has(k)
static func nova(k: String) -> Cena:
	if not tem(k): return null
	var c := Cena.new(); c.id = k; c.passos = roteiro[k]; c.so_fala = k.begins_with("pre_"); return c
func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT); mouse_filter = MOUSE_FILTER_STOP; process_mode = PROCESS_MODE_ALWAYS; texture_filter = TEXTURE_FILTER_NEAREST; auto = OS.get_cmdline_user_args().has("--auto"); atual_n += 1; Som.abaixa(.62 if so_fala else .8); Som.na_agua = false; _prox()
func _exit_tree() -> void: atual_n = maxi(0, atual_n - 1); Som.abaixa(1.0)
func _prox() -> void:
	while not acabou:
		i += 1; fal = {}
		if i >= passos.size(): _fecha(); return
		if _roda(passos[i]): return
func _fecha() -> void:
	if acabou: return
	acabou = true; fim.emit()
## cena em vídeo (filmes/fin_X.ogv): passa uma vez e depois fica respirando em fin_X_l.ogv até a conversa acabar
var fita: VideoStreamPlayer; var fita2: VideoStreamPlayer
func _filme(n: String) -> void:
	for f in [fita, fita2]: if f != null: f.queue_free()
	falada = false
	fita = null; fita2 = null; if n == "" or DisplayServer.get_name() == "headless" or not ResourceLoader.exists("res://filmes/fin_%s.ogv" % n): return
	fita2 = _fita("res://filmes/fin_%s_l.ogv" % n, true); fita = _fita("res://filmes/fin_%s.ogv" % n, false); fita2.play(); fita2.paused = true; fita.play()
	fita.finished.connect(func(): if is_instance_valid(fita2): fita2.paused = false; fita2.stream_position = 0.0; if is_instance_valid(fita): fita.visible = false)
## fala filmada: filmes/fl_<número da voz>.ogv tem o personagem falando aquela frase, com a boca no tempo da voz. No fim o quadro fica parado de boca fechada
var falada := false; var solta := false; var velhas := []
func _filme_fala(q: String, s: String) -> void:
	var c := "res://filmes/fl_%s_%d.ogv" % [q, s.hash()]; if DisplayServer.get_name() == "headless" or not ResourceLoader.exists(c): return
	for f in [fita, fita2]: if f != null: velhas.append(f) # a anterior fica no fundo até a nova mostrar o primeiro quadro
	if not falada: solta = cin.is_empty()
	fita2 = null; fita = _fita(c, false); fita.play(); falada = true; cin = {"n": cin.get("n", "quarto"), "t": 0.0, "uma": false}
func _fita(c: String, volta: bool) -> VideoStreamPlayer:
	var v := VideoStreamPlayer.new(); v.stream = load(c); v.expand = true; v.loop = volta; v.volume_db = -80; v.mouse_filter = MOUSE_FILTER_IGNORE; v.show_behind_parent = true; v.texture_filter = TEXTURE_FILTER_LINEAR; add_child(v); return v
func _ajeita_fita() -> void:
	var e := maxf(size.x / 1024.0, size.y / 576.0); var s := Vector2(1024, 576) * e * (1.0 + minf(.05, cin.get("t", 0.0) * .004)); var tr := Vector2(sin(t * 91) * 7, cos(t * 77) * 6) * minf(1, treme * 2) if treme > 0 and Dados.aj.tremor else Vector2.ZERO
	for f in [fita, fita2]: if f != null: f.size = s; f.position = (size - s) * .5 + tr
func _anima(o: Dictionary, k: String, v: float, d: float, curva := 0) -> void:
	for z in an.duplicate(): if is_same(z.o, o) and z.k == k: an.erase(z)
	if d <= 0: o[k] = v
	else: an.append({"o": o, "k": k, "a": float(o[k]), "b": v, "t": 0.0, "d": d, "c": curva})
## devolve true quando a cena precisa esperar
func _roda(p: Array) -> bool:
	if falada and solta and p[0] != "fala": _filme(""); cin = {} # a cena não era filme: depois da fala volta para os atores
	match p[0]:
		"fundo": bg = p[1]; solo = p[2]
		"cine": cin = {"n": p[1], "t": 0.0, "uma": p.size() > 2}; _filme(p[1])
		"fimcine": cin = {}; _filme("")
		"gancho": gan = Gancho.new(); gan.set_anchors_and_offsets_preset(PRESET_FULL_RECT); gan.show_behind_parent = true; add_child(gan); esp = float(p[1]); return true
		"musica":
			if p[1] == "": Som.para(1.2)
			else: Som.musica(p[1])
		"som": Som.toca(p[1])
		"ator": at[p[1]] = {"s": p[2], "x": float(p[3]), "dir": int(p[4]), "e": float(p[5]) if p.size() > 5 else 1.0, "y": float(p[6]) if p.size() > 6 else 0.0, "rot": 0.0, "fundo": p.size() > 7, "sy": 1.0}; ordem.erase(p[1]); ordem.append(p[1])
		"sai": at.erase(p[1]); ordem.erase(p[1])
		"limpa": at.clear(); ordem.clear(); chat.clear(); feixe = ""; voa.clear()
		"anim": at[p[1]].s = p[2]
		"troca":
			var a: Dictionary = at[p[1]]; at.erase(p[1]); at[p[2]] = a; ordem[ordem.find(p[1])] = p[2]; a.s = p[3]; a.e = float(p[4]); a.rot = 0.0; feixe = ""
		"vai": _anima(at[p[1]], "x", float(p[2]), float(p[3]), 1)
		"cai": _anima(at[p[1]], "y", float(p[2]), float(p[3]), 2)
		"sobe": _anima(at[p[1]], "y", float(p[2]), float(p[3]), 1)
		"escala": _anima(at[p[1]], "e", float(p[2]), float(p[3]))
		"gira": _anima(at[p[1]], "rot", TAU * 4, float(p[2]))
		"pula": var a: Dictionary = at[p[1]]; an.append({"o": a, "k": "y", "a": float(a.y), "b": float(p[2]), "t": 0.0, "d": float(p[3]), "c": 3})
		"frutas": for k in 14: voa.append({"s": ["fruta_abacaxi", "fruta_banana", "fruta_uva", "fruta_laranja", "fruta_melancia", "fruta_kiwi", "fruta_cereja"][k % 7], "de": Vector2(cos(k * 1.9) * 620, 260 + sin(k * 2.7) * 260), "para": p[1], "t": -k * .06, "d": float(p[2]) - .7})
		"joga": voa.append({"s": p[1], "de": Vector2(at[p[2]].x + at[p[2]].dir * 60, 110), "para": p[3], "t": 0.0, "d": float(p[4])})
		"flash": clarao = 1.0; ccor = Color(p[1])
		"treme": treme = maxf(treme, float(p[1]))
		"live": viz_a = float(p[1]); if viz < 0 or viz_a < 0: viz = viz_a
		"chat":
			chat.append([p[1], t]); if chat.size() > 7: chat.pop_front()
		"feixe": feixe = p[1]
		"apaga": _anima(self_d, "preto", float(p[1]), float(p[2]))
		"escuro": _anima(self_d, "esc", float(p[1]), float(p[2]))
		"espera": esp = float(p[1]); return true
		"titulo": tit = {"a": p[1], "b": str(p[2]).replace("{joias}", str(Dados.total_joias())).replace("{total}", str(Salvos.lista().size() * 3)).replace("{faltam}", str(maxi(0, Salvos.lista().size() * 3 - Dados.total_joias()))), "t": 0.0, "d": float(p[3])}; esp = float(p[3]); return true
		"pix": pix = {"v": p[1], "n": p[2], "m": p[3], "t": 0.0, "d": float(p[4])}; chat.append(["PIX de " + str(p[2]), t]); Som.toca("pix"); esp = float(p[4]); return true
		"fala": _filme_fala(p[1], p[2]); fal = {"q": p[1], "s": p[2], "v": Som.voz(p[1], p[2])}; ft = 0.0; esp = INF; return true
	return false
var gan: Gancho = null
var self_d := {"preto": 0.0, "esc": 0.0}
func _process(d: float) -> void:
	t += d; ft += d; if cin.has("t"): cin.t += d; if fita != null: _ajeita_fita()
	if not velhas.is_empty() and (fita == null or fita.stream_position > .08):
		for f in velhas: if is_instance_valid(f): f.queue_free()
		velhas.clear()
	if falada and is_instance_valid(fita) and not fita.paused and ft > float(fal.get("v", 0.0)) + .2: fita.paused = true
	clarao = maxf(0, clarao - d * 1.7); treme = maxf(0, treme - d)
	if tit.has("t"):
		tit.t += d
		if tit.t > tit.d: tit = {}
	if pix.has("t"):
		pix.t += d
		if pix.t > pix.d: pix = {}
	if viz >= 0: viz = lerpf(viz, viz_a, 1 - exp(-3.2 * d)); if absf(viz - viz_a) < 1: viz = viz_a
	for z in an.duplicate():
		z.t += d; var u := clampf(z.t / z.d, 0, 1); var v := u
		match z.c:
			1: v = 1 - pow(1 - u, 2.2)
			2: v = u * u
			3: v = 0.0
		z.o[z.k] = lerpf(z.a, z.b, v) if z.c != 3 else z.a + sin(u * PI) * z.b
		if u >= 1: an.erase(z)
	for z in voa.duplicate():
		z.t += d
		if z.t > z.d: voa.erase(z)
	if esp != INF:
		esp -= d
		if esp <= 0: _prox()
	elif fal.has("s") and ft > (float(fal.v) + .55 if float(fal.get("v", 0.0)) > 0 else fal.s.length() * .05 + 1.5): _prox() # a conversa anda sozinha: acabou a voz, meio segundo e vem a próxima (tocar ainda adianta)
	elif fal.has("s") and float(fal.get("v", 0.0)) <= 0 and int(ft * 40) % 3 == 0 and ft * 42 < fal.s.length() and not Som.mudo: Som.toca("clique", {"trollzito": 1.3, "botnet": .6, "rainha": 1.5, "rainhaf": 1.1, "climatico": .7, "ricky": 1.0, "vitamina": 1.2}.get(fal.q, .9))
	queue_redraw()
func _avanca() -> void:
	if t < .25 or acabou: return
	if fal.has("s") and ft * 42 < fal.s.length(): ft = 99.0; return
	if fal.has("s"): Som.cala(); Som.toca("clique"); _prox()
func _bt() -> Rect2: return Rect2(size.x - 134, 12, 122, 38)
func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index == 1:
		accept_event()
		if _bt().grow(8).has_point(e.position): _pula()
		else: _avanca()
func _pula() -> void: Som.toca("bloco"); _fecha()
func _input(e: InputEvent) -> void:
	if e is InputEventMouse or e is InputEventScreenTouch or e is InputEventScreenDrag: return
	if e.is_action_pressed("ui_cancel") or (e is InputEventJoypadButton and e.pressed and e.button_index == JOY_BUTTON_START): get_viewport().set_input_as_handled(); _pula()
	elif e.is_action_pressed("ui_accept") or (e is InputEventKey and e.pressed and not e.echo and e.keycode in [KEY_SPACE, KEY_Z, KEY_X]): get_viewport().set_input_as_handled(); _avanca()
	elif e is InputEventKey or e is InputEventJoypadButton: get_viewport().set_input_as_handled()
# ---- desenho
func _draw() -> void:
	var W := size.x; var H := size.y; var tr := Vector2(sin(t * 91) * 7, cos(t * 77) * 6) * minf(1, treme * 2) if treme > 0 and Dados.aj.tremor else Vector2.ZERO
	if so_fala: draw_rect(Rect2(0, 0, W, H), Color(.03, .02, .10, .28))
	elif gan == null: _palco(W, H, tr)
	if self_d.esc > 0: draw_rect(Rect2(0, 0, W, H), Color(.02, .01, .07, self_d.esc))
	if not so_fala and cin.is_empty() and self_d.esc > .3: _atores(W, H, tr, true)
	if viz >= 0: _live(W, H)
	if clarao > 0: draw_rect(Rect2(0, 0, W, H), Color(ccor, clarao * clarao))
	if self_d.preto > 0: draw_rect(Rect2(0, 0, W, H), Color(.02, .01, .05, self_d.preto))
	if not so_fala: draw_rect(Rect2(0, 0, W, 26), Color.BLACK); draw_rect(Rect2(0, H - 26, W, 26), Color.BLACK)
	if pix.has("v"): _pix(W)
	if tit.has("a"): _titulo(W, H)
	if fal.has("s"): _fala(W, H)
	if not fal.is_empty() or not so_fala:
		botao_pular(self, _bt())
## moldura com o ícone e a palavra centrados juntos
static func botao_pular(ci: CanvasItem, b: Rect2) -> void:
	ci.draw_style_box(Estilo.arte("botao", 14), b); var tq := Controle.atual() == "toque"; var lt := Dados.fonte.get_string_size("Pular", HORIZONTAL_ALIGNMENT_LEFT, -1, 18).x; var li := 0.0 if tq else Controle._larg("voltar", 9.0) + 7; var x := b.get_center().x - (li + lt) * .5; var y := b.get_center().y
	if not tq: Controle.icone(ci, "voltar", Vector2(x + (li - 7) * .5, y), 9.0)
	Dados.txt(ci, Vector2(x + li, y + 6.5), "Pular", 18, Color.WHITE, 0, 4)
func _chao(H: float) -> float: return H * .655
## cena pintada em 12 quadros (fundos/cine_X), cobrindo o retângulo r. foco: -1 esquerda, 0 centro, 1 direita
static func cine(ci: CanvasItem, n: String, tp: float, r: Rect2, uma := false, foco := 0.0, zoom := 1.0) -> void:
	var tx := Dados.fundo("cine_" + n); if tx == null: return
	var qd := Vector2(tx.get_width() / 4, tx.get_height() / 3); var q := mini(int(tp * 7), 11) if uma else int(tp * 8) % 12; var k := minf(qd.x / r.size.x, qd.y / r.size.y) / zoom; var s := r.size * k; var o := ((qd - s) * Vector2(.5 + foco * .5, .5)).round() if zoom == 1.0 else (qd - s) * Vector2(.5 + foco * .5, .5)
	ci.draw_texture_rect_region(tx, r, Rect2(Vector2(q % 4 * qd.x, q / 4 * qd.y) + o, s).grow(-.02))
func _palco(W: float, H: float, tr: Vector2) -> void:
	if fita != null: return
	if cin.has("n"): cine(self, cin.n, cin.t, Rect2(Vector2(-14, -12) + tr, Vector2(W + 28, H + 24)), cin.uma, 0.0, 1.0 + minf(.08, cin.t * .006)); return
	var gy := _chao(H); draw_rect(Rect2(0, 0, W, H), Color(.05, .03, .12))
	if bg != "":
		Palco.paisagem(self, bg, Rect2(-24, -14, W + 48, H + 28), t, Color.WHITE, sin(t * .12) * 7 - tr.x * .2); Palco.piso(self, int(bg.split("_")[0]), fposmod(tr.x, 48) - 48, W, gy + 6 + tr.y, H, 1.0, t, Color(.94, .93, .97))
	if feixe != "" and at.has(feixe):
		var cx: float = W * .5 + at[feixe].x
		for z in 4: var l := 46.0 + z * 26 + sin(t * 5 + z) * 6; draw_polygon(PackedVector2Array([Vector2(cx - l * .55, 0), Vector2(cx + l * .55, 0), Vector2(cx + l, gy + 8), Vector2(cx - l, gy + 8)]), PackedColorArray([Color(1, .95, .6, .26), Color(1, .95, .6, .26), Color(1, .85, .4, .10), Color(1, .85, .4, .10)]))
	_atores(W, H, tr, false)
## parado respira, falando gesticula e só anda quem está mesmo saindo do lugar
func _gesto(k: String, a: Dictionary) -> Array:
	if a.s == "vitamina": return ["vitamina", (int(ft * 6) % 2 if fal.get("q", "") == k and ft * 42 < fal.s.length() + 14 else (2 if id == "liquidificador" else 0))]
	var b: String = a.s.get_slice("_", 0); var f := b + "_fala"
	if id.begins_with("pos_") and Dados.meta.has(b + "_caido"): return [b + "_caido", int(ft * 5.5) % 8 if fal.get("q", "") == k and _soa() else int(t * 2.6) % (Dados.meta[b + "_caido"].q.size() as int)] # derrotado: de joelhos, ofegante
	if not Dados.meta.has(f) or not (a.s.ends_with("_parado") or a.s.ends_with("_anda") or a.s == "rickanjo_cai"): return _quadro(a.s)
	if an.any(func(z): return is_same(z.o, a) and z.k == "x"): return _quadro(b + "_anda")
	if fal.get("q", "") == k and _soa(): var nf_: int = Dados.meta[f].q.size(); return [f, int(ft * 9 * maxi(1, nf_ / 8)) % nf_]
	return [f, 0] if b != "ricky" else _quadro("ricky_parado")
## a boca só mexe enquanto a voz soa; fala sem voz acompanha as letras
func _soa() -> bool: return Som.boca() > .07 if float(fal.get("v", 0.0)) > 0 else ft * 42 < fal.s.length() + 14
func _quadro(s: String) -> Array:
	if s == "liquid": return ["liquid", 0]
	if s == "liquid_gira": return ["liquid", 1 + int(t * 16) % 4]
	if s == "liquid_cheio": return ["liquid", 6]
	if not Dados.meta.has(s): s = "ricky_parado"
	var n: int = Dados.meta[s].q.size()
	return [s, int(t * (12 if s.ends_with("corre") or s.begins_with("portal") else 8 if s.ends_with("_anda") or s.ends_with("_ataca") or s.ends_with("_parado") else 4)) % n]
func _atores(W: float, H: float, tr: Vector2, so_luz: bool) -> void:
	var gy := _chao(H) + 6
	for pas in 2:
		for k in ordem:
			var a: Dictionary = at[k]
			if a.fundo != (pas == 0) or so_luz and not k in ["ricky", "rickanjo"]: continue
			var p := Vector2(W * .5 + a.x, gy - a.y) + tr; var q := _gesto(k, a); var sy: float = 1.0 + sin(t * 2.6 + a.x) * .012 if a.y < 1 else 1.0
			if not so_luz and a.y < 300: draw_set_transform(Vector2(p.x, gy + tr.y + 2), 0, Vector2(1, .26)); draw_circle(Vector2.ZERO, 34 * a.e * clampf(1 - a.y / 320, .2, 1), Color(0, 0, .06, .35)); draw_set_transform(Vector2.ZERO)
			if k == "rickanjo": asas(self, p, a.dir, a.e, t, a.y > 4)
			if a.rot != 0:
				var m := Vector2(0, -52 * a.e); Dados.sp(self, q[0], q[1], p.x + (m - m.rotated(a.rot)).x, p.y + (m - m.rotated(a.rot)).y, a.dir, a.e, Color.WHITE, a.rot)
			else: Dados.sp(self, q[0], q[1], p.x, p.y, a.dir, a.e, Color.WHITE, 0.0, sy)
			if k == "rickanjo": aureola(self, p + Vector2(a.dir * 2, -88 * a.e), a.e, t)
	if so_luz: return
	for z in voa:
		if z.t < 0 or not at.has(z.para): continue
		var u: float = z.t / z.d; var d0 := Vector2(W * .5 + z.de.x, gy - z.de.y); var d1 := Vector2(W * .5 + at[z.para].x, gy - 50 - at[z.para].y); var p := d0.lerp(d1, u) - Vector2(0, sin(u * PI) * 46); Dados.sp(self, z.s, int(t * 14) % 4, p.x, p.y + 24, 1, 1.15)
## asas douradas atrás do corpo; também usadas durante a fase
static func asas(ci: CanvasItem, p: Vector2, dir: int, e: float, tp: float, voando: bool) -> void:
	var f: int = [0, 1, 2, 3][int(tp * (13 if voando else 3.4)) % 4]; var y := p.y - 38 * e
	ci.draw_circle(p + Vector2(0, -44 * e), 62 * e, Color(1, .86, .35, .13)); _asa(ci, f, Vector2(p.x + dir * 3, y), -dir, e * .88, Color(.80, .74, .70)); _asa(ci, f, Vector2(p.x - dir * 5, y), dir, e, Color.WHITE)
static func _asa(ci: CanvasItem, f: int, p: Vector2, dir: int, e: float, c: Color) -> void:
	var q: Array = Dados.meta.asa.q[f]; var k: float = Dados.meta.asa.k; ci.draw_set_transform(p, 0, Vector2(k * e * dir, k * e)); ci.draw_texture_rect_region(Dados.folha.itens, Rect2(-q[2] + 14, -q[3] * .72, q[2], q[3]), Rect2(q[0], q[1], q[2], q[3]), c); ci.draw_set_transform(Vector2.ZERO)
static func aureola(ci: CanvasItem, p: Vector2, e: float, tp: float) -> void:
	p.y += sin(tp * 3) * 2; for z in [[9.0, Color(1, .8, .2, .25)], [5.5, Color(.55, .30, .05)], [3.2, Color(1, .86, .30)], [1.2, Color(1, 1, .85)]]: ci.draw_set_transform(p, 0, Vector2(1, .34)); ci.draw_arc(Vector2.ZERO, 19 * e, 0, TAU, 28, z[1], z[0]); ci.draw_set_transform(Vector2.ZERO)
func _fala(W: float, H: float) -> void:
	var q: String = fal.q; var n: String = NOME.get(q, q); var c := Color(COR.get(q, "ffffff")); var lw := minf(W - 40, 900); var r := Rect2((W - lw) * .5, H - 166, lw, 134); var dirt := q in ["ricky", "rickanjo"]
	draw_style_box(Estilo.caixa(Color(.07, .05, .19, .96), c, 4, 14, 12), r); var tx := r.position.x + 26; var tw := r.size.x - 52
	if n != "":
		var pr := Rect2(r.position + Vector2(14, 14), Vector2(134, 106)); if not dirt: pr.position.x = r.end.x - 148
		draw_style_box(Estilo.caixa(Color(c, .30).blend(Color(.12, .08, .28, .55)), c, 3, 8), pr); _retrato(q, pr.grow(-4)); tw -= 142; if dirt: tx += 142
		var nl := Dados.fonte.get_string_size(n, HORIZONTAL_ALIGNMENT_LEFT, -1, 19).x + 30; var nr := Rect2(tx - 8, r.position.y - 19, nl, 34); draw_style_box(Estilo.lisa(c.lightened(.12), Color.WHITE, 2, 9, 4), nr); draw_string(Dados.fonte, nr.position + Vector2(15, 24), n, HORIZONTAL_ALIGNMENT_LEFT, -1, 19, Color(.10, .05, .16))
	var s: String = fal.s.substr(0, int(ft * 42)); var tam := 23; var y := r.position.y + 50
	for l in _linhas(fal.s, tw, tam):
		if s.length() <= 0: break
		var p: String = s.substr(0, l.length()); s = s.substr(l.length()); draw_string(Dados.fonte, Vector2(tx, y), p.strip_edges(false, true), HORIZONTAL_ALIGNMENT_LEFT, -1, tam, Color.WHITE); y += 31
	if ft * 42 >= fal.s.length():
		var py := r.end.y - 18 + sin(t * 6) * 3; var px := (r.end.x - 22) if dirt else tx + tw - 14; draw_colored_polygon(PackedVector2Array([Vector2(px - 9, py - 7), Vector2(px + 9, py - 7), Vector2(px, py + 5)]), c); if Controle.atual() != "toque": Controle.icone(self, "ok", Vector2(px - 34 - (12 if Controle.atual() == "teclado" else 0), r.end.y - 20), 11)
func _linhas(s: String, w: float, tam: int) -> Array:
	var o := []; var a := ""
	for p in s.split(" "):
		if Dados.fonte.get_string_size(a + p, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x > w and a != "": o.append(a); a = ""
		a += p + " "
	o.append(a); return o
const CORTE := {"ricky": ["ricky_parado", .0, .54], "rickanjo": ["rickanjo_parado", .0, .62], "vitamina": ["vitamina", .0, 1.0]}
func _retrato(q: String, r: Rect2) -> void:
	if q == "tiktreta": # as duas cabeças do esquilo, tiradas do próprio desenho dele
		var mt: Dictionary = Dados.meta.tt1_anda; var a: Array = mt.q[int(t * 7) % 8]; var lq: float = a[2] * .66; var hq := lq * r.size.y / r.size.x; draw_texture_rect_region(Dados.fo(mt.folha), r, Rect2(a[0] + a[2] - lq, a[1], lq, hq)); return
	_retrato_(q, r)
func _retrato_(q: String, r: Rect2) -> void:
	var n := "ret_" + q; var m: Dictionary; var a: Array; var src: Rect2
	if Dados.meta.has(n): m = Dados.meta[n]; a = m.q[0]; src = Rect2(a[0] + 3, a[1] + 3, a[2] - 6, a[3] - 6)
	else: var c: Array = CORTE.get(q, CORTE.ricky); m = Dados.meta[c[0]]; a = m.q[0]; src = Rect2(a[0], a[1] + a[3] * c[1], a[2], a[3] * c[2])
	var k := src.size.x / src.size.y; var rk := r.size.x / r.size.y
	if Dados.meta.has(n): # preenche o quadro
		if k > rk: var nw := src.size.y * rk; src.position.x += (src.size.x - nw) * .5; src.size.x = nw
		else: var nh := src.size.x / rk; src.position.y += (src.size.y - nh) * .3; src.size.y = nh
		draw_texture_rect_region(Dados.fo(m.folha), r, src)
	else:
		var s := Vector2(r.size.y * k, r.size.y); if s.x > r.size.x: s = Vector2(r.size.x, r.size.x / k)
		draw_texture_rect_region(Dados.fo(m.folha), Rect2(r.position + Vector2((r.size.x - s.x) * .5, r.size.y - s.y), s), src); if q == "rickanjo": aureola(self, r.position + Vector2(r.size.x * .5, 9), 1.2, t)
func _live(W: float, H: float) -> void:
	draw_style_box(Estilo.lisa(Color("e8203c") if viz > 0 or viz_a > 0 else Color(.3, .3, .36), Color.WHITE, 2, 8, 4), Rect2(18, 38, 104, 30)); Dados.txt(self, Vector2(70, 59), "AO VIVO" if viz > 0 or viz_a > 0 else "OFFLINE", 16, Color.WHITE, 1, 3); draw_style_box(Estilo.caixa(Color(.05, .03, .12, .75), Color(1, 1, 1, .4), 1, 8), Rect2(128, 38, 206, 30)); draw_circle(Vector2(146, 53), 5, Color(1, .3, .4)); Dados.txt(self, Vector2(158, 59), "%s assistindo" % _mil(int(round(viz))), 15, Color.WHITE, 0, 3)
	var y := 90.0
	for c in chat: var a := clampf((t - c[1]) * 6, 0, 1); var s: String = c[0]; var k := s.find(":"); draw_style_box(Estilo.caixa(Color(.05, .03, .12, .62 * a), Color(1, 1, 1, .0), 0, 7), Rect2(18 - (1 - a) * 60, y - 17, minf(460, Dados.fonte.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x + 20), 24)); Dados.txt(self, Vector2(28 - (1 - a) * 60, y), s, 14, Color(1, .95, .7, a) if k < 0 else Color(1, 1, 1, a), 0, 3); y += 27
func _mil(n: int) -> String:
	var s := str(n); var o := ""
	while s.length() > 3: o = "." + s.right(3) + o; s = s.left(-3)
	return s + o
func _pix(W: float) -> void:
	var u := minf(1, pix.t * 5) * minf(1, (pix.d - pix.t) * 6); var lw := maxf(420, Dados.fonte.get_string_size(pix.m, HORIZONTAL_ALIGNMENT_LEFT, -1, 20).x + 130); var r := Rect2((W - lw) * .5, -90 + 130 * (1 - pow(1 - u, 3)), lw, 84); draw_style_box(Estilo.caixa(Color(.04, .22, .20, .97), Color("3ce0b8"), 4, 14, 14), r)
	var c := r.position + Vector2(48, 42); var g := 1 + .1 * sin(t * 9); for z in [[25, Color.WHITE], [20, Color("20b090")]]: draw_colored_polygon(PackedVector2Array([c + Vector2(0, -z[0]) * g, c + Vector2(z[0], 0) * g, c + Vector2(0, z[0]) * g, c + Vector2(-z[0], 0) * g]), z[1])
	Dados.txt(self, c + Vector2(0, 7), "R$", 19, Color.WHITE, 1, 0); Dados.txt(self, r.position + Vector2(88, 33), "%s mandou um Pix de R$ %s" % [pix.n, pix.v], 17, Color("8ff5dc"), 0, 4); Dados.txt(self, r.position + Vector2(88, 63), pix.m, 20, Color.WHITE, 0, 4)
func _titulo(W: float, H: float) -> void:
	var u := minf(1, tit.t * 6) * minf(1, (tit.d - tit.t) * 6); var e := 1 + .5 * exp(-tit.t * 14); draw_rect(Rect2(0, H * .33, W, 150 if tit.b != "" else 116), Color(.03, .01, .09, .62 * u)); draw_set_transform(Vector2(W * .5, H * .33 + 78), 0, Vector2(e, e)); Dados.txt(self, Vector2.ZERO, tit.a, 64 if tit.a.length() < 18 else 52, Color(1, .86, .25, u), 1, 14); draw_set_transform(Vector2.ZERO)
	if tit.b != "": Dados.txt(self, Vector2(W * .5, H * .33 + 122), tit.b, 23, Color(1, 1, 1, u), 1, 7)
