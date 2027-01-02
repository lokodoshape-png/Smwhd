class_name LojaTela extends Control
## Loja do mapa: o personagem fala, o jogador navega entre as compras, a conversa e as dicas. Teclado, controle e toque.
signal fechou
var mundo := 1; var quem := "henrique"; var t := 0.0; var fala := ""; var ft := 0.0; var sel := 0; var it := []; var g := {}; var saindo := 0.0; var kd := 0; var kp := 0; var pula := 0.0; var custo := []; var com_voz := false
const BT := [["papo", "CONVERSAR"], ["dica", "DICA"], ["sair", "SAIR"]]
func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT); focus_mode = FOCUS_ALL; mouse_filter = MOUSE_FILTER_STOP; texture_filter = TEXTURE_FILTER_NEAREST; quem = Loja.ONDE[mundo - 1]; g = Loja.GENTE[quem]; it = Loja.itens(mundo); kd = int(Time.get_ticks_msec() / 1000.0) % 7
	var vi: Dictionary = Dados.jog.visitas; var n := int(vi.get(str(mundo), 0)); vi[str(mundo)] = n + 1; _fala(g.oi[n % g.oi.size()]); Som.musica("loja"); Som.toca("item"); grab_focus.call_deferred()
func _fala(s: String) -> void: fala = s; ft = 0.0; com_voz = Som.voz(quem, s) > 0.0; Som.abaixa(.4 if com_voz else 1.0)
func _exit_tree() -> void: Som.cala(); Som.abaixa(1.0)
func _total() -> int: return it.size() + BT.size()
func _process(d: float) -> void:
	var a := int(ft * 40); t += d; ft += d; pula = maxf(0, pula - d); if saindo > 0: saindo += d; if saindo > .22: set_process(false); fechou.emit()
	if com_voz and ft > Som.falando + .2: com_voz = false; Som.abaixa(1.0)
	if not com_voz and int(ft * 40) != a and ft * 40 < fala.length() and int(ft * 40) % 3 == 0: Som.toca("clique", {"najita": 1.25, "rafaela": 1.35, "osni": .7, "gabriel": .95, "evelin": 1.45, "rafiux": .85}.get(quem, 1.0))
	for c in custo.duplicate(): c.t += d; if c.t > 1.1: custo.erase(c)
	queue_redraw()
## a Kyra tem boca, piscada e sorriso próprios: fala com os quadros de boca aberta e descansa nos outros
func _quadro(n: int, fala_on: bool) -> int:
	if pula > 0: return 48 + int(t * 9.0) % 6 # vendeu: comemora
	if ft < 1.3 and not fala_on: return 26 + mini(9, int(ft * 7.7)) # chega acenando
	if fala_on: return 36 + int((fposmod(t, 6.0) - 4.4) * 7.5) if fposmod(t, 6.0) > 4.4 and fposmod(t, 6.0) < 6.0 else 12 + int(t * 8.0) % 12
	var u := fposmod(t, 9.0); if u > 7.3: return 36 + mini(11, int((u - 7.3) * 7.0)) # o gesto de cada um
	return 24 if fposmod(t, 3.4) < .15 else int(t * 7.0) % 12
func _abre() -> float: return clampf(t / .22, 0, 1) if saindo <= 0 else 1.0 - clampf(saindo / .2, 0, 1)
# ---- áreas
func _cx() -> Rect2: var L := minf(size.x - 40, 900.0); var H := minf(size.y - 24, 500.0); return Rect2(size.x * .5 - L * .5, size.y * .5 - H * .5, L, H)
func _r(i: int) -> Rect2:
	var c := _cx(); var x0 := c.position.x + 262; var w := c.end.x - x0 - 22
	if i < it.size(): return Rect2(x0, c.position.y + 150 + i * 80, w, 72)
	var k := i - it.size(); var bw := (w - 20) / 3; return Rect2(x0 + k * (bw + 10), c.end.y - 66, bw, 46)
func _gui_input(e: InputEvent) -> void:
	if saindo > 0: accept_event(); return
	if e is InputEventMouseButton and e.button_index == 1 and e.pressed:
		for i in _total():
			if not _r(i).grow(3).has_point(e.position): continue
			var ja: bool = sel == i or i >= it.size(); sel = i
			if ja: _ok()
			else: Som.toca("clique")
		accept_event(); return
	if e is InputEventMouseMotion: for i in _total(): if _r(i).has_point(e.position): sel = i
	var n := it.size(); var s0 := sel
	if e.is_action_pressed("ui_down"): sel = mini(sel + 1, n) if sel < n else sel
	elif e.is_action_pressed("ui_up"): sel = n - 1 if sel >= n else maxi(0, sel - 1)
	elif e.is_action_pressed("ui_right"): sel = n if sel < n else mini(sel + 1, n + 2)
	elif e.is_action_pressed("ui_left"): sel = maxi(n, sel - 1) if sel > n else (n - 1 if sel == n else sel)
	elif e.is_action_pressed("ui_accept"): _ok()
	elif e.is_action_pressed("ui_cancel"): _sai()
	if s0 != sel: Som.toca("clique")
	if not e is InputEventMouseMotion: accept_event()
func _sai() -> void: if saindo <= 0: saindo = .001; Som.toca("bloco"); Dados.salva()
func _ok() -> void:
	if ft * 40 < fala.length() and sel >= it.size() and sel != it.size() + 2: ft = 999.0; return
	if sel >= it.size():
		match BT[sel - it.size()][0]:
			"sair": _sai()
			"papo": Som.toca("moeda"); _fala(g.papo[kp % g.papo.size()]); kp += 1; pula = .3
			"dica": Som.toca("segredo"); var s := Loja.dica(mundo, kd); kd += 1; _fala(s if s != "" else "Você já achou tudo por aqui! Nem eu sabia de metade."); pula = .3
		return
	var i: Array = it[sel]; var m := Loja.compra(i)
	match m:
		"": Som.toca("poder"); Som.toca("vida"); _fala(g.vendeu[kp % g.vendeu.size()]); kp += 1; pula = .55; custo.append({"t": 0.0, "s": "-%d" % int(i[4]), "k": i[3]})
		"ja": Som.toca("bloco"); _fala(g.get("ja", "Esse você já levou! Eu vendo uma vez só por mundo, é regra da casa."))
		"moedas": Som.toca("bloco"); _fala("Faltam %d moedas de live. Volta lá e pega, eu espero sentado." % (int(i[4]) - int(Dados.jog.moedas)))
		"joias": Som.toca("bloco"); _fala("Faltam %d joias. Fiado só amanhã. E amanhã eu falo a mesma coisa." % (int(i[4]) - Loja.joias()))
func _draw() -> void:
	var a := _abre(); draw_rect(Rect2(Vector2.ZERO, size), Color(.03, .02, .08, .66 * a)); var c := _cx(); var e := 1.0 - pow(2.0, -9.0 * a) * cos(a * 8.0) if saindo <= 0 else a
	draw_set_transform(size * .5 * (1 - e), 0, Vector2(e, e)); draw_style_box(Estilo.arte("painel", 22), c); var cor := Color(g.cor)
	# palco do personagem
	var p := Rect2(c.position + Vector2(20, 20), Vector2(228, c.size.y - 40)); draw_style_box(Estilo.arte("caixa", 14), p); var cp := Vector2(p.get_center().x, p.end.y - 122)
	for i in 12: var an := i * TAU / 12 + t * .25; draw_colored_polygon(PackedVector2Array([cp + Vector2(0, -110), cp + Vector2(0, -110) + Vector2(cos(an - .12), sin(an - .12)) * 112, cp + Vector2(0, -110) + Vector2(cos(an + .12), sin(an + .12)) * 112]), Color(cor, .13))
	draw_set_transform(size * .5 * (1 - e) + cp * e, 0, Vector2(e, e * .28)); draw_circle(Vector2.ZERO, 70, Color(0, 0, 0, .4)); draw_set_transform(size * .5 * (1 - e), 0, Vector2(e, e))
	var fala_on: bool = Som.boca() > .12 if com_voz else ft * 40 < fala.length(); var py := -absf(sin(pula * 14)) * 18 * (1 if pula > 0 else 0) - (absf(sin(t * 11)) * 3 if fala_on else 0.0); var alt := minf(1.0, (p.size.y - 110) / 200.0) * 1.34
	var mt: Dictionary = Dados.meta["npg_" + quem]; var q: Array = mt.q[_quadro(mt.q.size(), fala_on)]; var k: float = float(mt.k) * alt; draw_texture_rect_region(Dados.fo(mt.folha), Rect2(cp + Vector2(-q[4] * k, -q[5] * k + py), Vector2(q[2], q[3]) * k), Rect2(q[0], q[1], q[2], q[3]))
	var nt := Dados.cabe(g.nome, 21, p.size.x - 20); Dados.txt(self, Vector2(p.get_center().x, p.end.y - 46), g.nome, nt, cor.lightened(.35), 1, 5); Dados.txt(self, Vector2(p.get_center().x, p.end.y - 22), g.sub, Dados.cabe(g.sub, 14, p.size.x - 22), Color("ecd6b4"), 1, 3)
	# balão da fala
	var x0 := c.position.x + 262; var w := c.end.x - x0 - 22; var b := Rect2(x0, c.position.y + 22, w, 84); draw_rect(b.grow(3), Color("1a1030")); draw_rect(b, Color("fff8ea")); draw_rect(Rect2(b.position, Vector2(b.size.x, 4)), cor)
	for i in 4: draw_rect(Rect2(b.position.x - 4 - i * 4, b.position.y + 36 + i * 3, 5, 20 - i * 5), Color("1a1030")); draw_rect(Rect2(b.position.x - 1 - i * 4, b.position.y + 39 + i * 3, 5, 14 - i * 5), Color("fff8ea")) if i < 3 else null
	var tm := 19; var ls: Array = Dados.quebra(fala, tm, w - 36)
	while ls.size() > 3 and tm > 13: tm -= 1; ls = Dados.quebra(fala, tm, w - 36)
	var ult := Vector2.ZERO; var res := int(ft * 40); var y0 := b.get_center().y - (ls.size() - 1) * (tm + 5) * .5 + tm * .36
	for l in ls: draw_string(Dados.fonte, Vector2(b.position.x + 18, y0), String(l).substr(0, maxi(0, res)), HORIZONTAL_ALIGNMENT_LEFT, -1, tm, Color("2a1a48")); res -= String(l).length() + 1; y0 += tm + 5; ult = Vector2(b.position.x + 18 + Dados.fonte.get_string_size(l, HORIZONTAL_ALIGNMENT_LEFT, -1, tm).x + 16, y0 - tm - 5 - tm * .36)
	if g.get("trevo", false) and res >= -1: Dados.ic(self, "kyra_trevo", ult if ult.x < b.end.x - 12 else Vector2(b.end.x - 14, b.end.y - 13), 22 + 2 * sin(t * 5))
	# carteira
	var yy := c.position.y + 130.0; Dados.txt(self, Vector2(x0 + 2, yy + 6), "LOJINHA DO MUNDO %d" % mundo, 16, Color("ffe27a"), 0, 4); var x := c.end.x - 24
	for z in [["gema_a", str(Loja.joias())], ["ui_moeda", str(int(Dados.jog.moedas))]]: var lt := Dados.fonte.get_string_size(z[1], HORIZONTAL_ALIGNMENT_LEFT, -1, 19).x; Dados.txt(self, Vector2(x - lt, yy + 7), z[1], 19, Color.WHITE, 0, 5); Dados.ic(self, z[0], Vector2(x - lt - 15, yy), 20); x -= lt + 42
	for z in custo: Dados.txt(self, Vector2(c.end.x - (24 if z.k == "j" else 110), yy - 6 - z.t * 34), z.s, 20, Color(1, .5, .45, 1.0 - z.t / 1.1), 2, 5)
	# prateleira
	for i in it.size():
		var r := _r(i); var j: Array = it[i]; var tem := Loja.comprado(j[0]); var on := sel == i; var paga: bool = (int(Dados.jog.moedas) if j[3] == "m" else Loja.joias()) >= int(j[4])
		if on: draw_rect(r.grow(3 + sin(t * 6)), Color(1, .82, .25, .9))
		draw_style_box(Estilo.arte("caixa", 14, Color(1.5, 1.4, 1.3) if on else Color.WHITE), r); draw_rect(r.grow(-5), Color(cor, .16 if on else .07) if not tem else Color(0, 0, 0, .25)); draw_texture_rect(Estilo.tex("slot"), Rect2(r.position + Vector2(8, 9), Vector2(54, 54)), false)
		var ic: String = j[5]; if not Dados.meta.has(ic): ic = "ui_chave" if "chave" in j[0] else "estrela"
		Dados.ic(self, ic, r.position + Vector2(35, 36), 34 + (2 * sin(t * 5) if on else 0.0), Color.WHITE if not tem else Color(.6, .6, .65))
		Dados.txt(self, r.position + Vector2(74, 27), j[1], 19, Color("fff1cf") if not tem else Color(.75, .72, .7), 0, 4); var ld: Array = Dados.quebra(j[2], 14, r.size.x - 200); for z in mini(2, ld.size()): Dados.txt(self, r.position + Vector2(74, 45 + z * 16), ld[z], 14, Color("f6e8d0") if not tem else Color(.62, .6, .6), 0, 2)
		var pr := Rect2(r.end.x - 112, r.position.y + 16, 100, 40)
		if tem: Dados.txt(self, pr.get_center() + Vector2(0, 6), "SEU!", 18, Color(.6, 1, .65), 1, 4)
		else: draw_style_box(Estilo.arte("ouro" if paga else "off", 14), pr); Dados.ic(self, "ui_moeda" if j[3] == "m" else "gema_a", pr.position + Vector2(22, 20), 22); Dados.txt(self, pr.position + Vector2(62, 27), str(int(j[4])), 19, Estilo.ESCURO if paga else Color(1, .62, .55), 1, 0 if paga else 4)
	for i in BT.size():
		var r := _r(it.size() + i); var on := sel == it.size() + i; draw_style_box(Estilo.arte("ouro" if on else "botao", 14), r); Dados.txt(self, r.get_center() + Vector2(0, 6), BT[i][1], Dados.cabe(BT[i][1], 18, r.size.x - 20), Estilo.ESCURO if on else Color("fff6e4"), 1, 0)
	draw_set_transform(Vector2.ZERO)
	if a >= 1: Controle.linha(self, Vector2(size.x * .5, minf(size.y - 10, c.end.y + 4)), [["dir", "Escolher"], ["ok", "Confirmar"], ["voltar", "Sair"]], 13, 1, 9)
