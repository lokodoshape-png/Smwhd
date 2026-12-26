extends Node
## Cena principal: troca de telas e opções de teste por linha de comando.
var jogo: Jogo = null; var ui: Node2D; var ctl: Toque; var cam: CanvasLayer; var tela := "titulo"; var fase := "teste"; var q := 0; var sel := 0; var fad := 0.0; var foto := ""; var foto_n := 0; var arg := {}; var robo: Robo = null
func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	for i in a.size(): if a[i].begins_with("--"): arg[a[i].substr(2)] = a[i + 1] if i + 1 < a.size() and not a[i + 1].begins_with("--") else "1"
	cam = CanvasLayer.new(); cam.layer = 5; add_child(cam); ctl = Toque.new(); cam.add_child(ctl); ui = Node2D.new(); cam.add_child(ui); ui.draw.connect(_des); ui.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	if arg.has("testar"): _testar(); return
	if arg.has("fase"):
		if arg.has("poder"): Dados.jog.poder = arg.poder
		comeca(arg.fase)
		if arg.has("robo"): robo = Robo.new(jogo, int(arg.get("sem", "1")))
		if arg.has("x"): jogo.r.x = float(arg.x) * 48; jogo.r.y = jogo.f.chao(jogo.r.x, 48 * 6, 20); jogo.cam = jogo._alvo(); jogo.volta = Vector2(jogo.r.x, jogo.r.y)
	else: Som.musica("menu")
func comeca(id: String) -> void:
	if jogo: jogo.queue_free()
	fase = id; jogo = Jogo.new(); jogo.monta(id); add_child(jogo); jogo.acabou.connect(_acabou); tela = "jogo"; ctl.ativo = true; fad = 1
func _acabou(como: String, _s: bool, _m: int) -> void:
	if como == "morreu": jogo.renasce(); fad = 1
	else: jogo.queue_free(); jogo = null; tela = "titulo"; ctl.ativo = false; Som.musica("menu"); fad = 1
func _physics_process(_d: float) -> void:
	q += 1; fad = maxf(0, fad - .035); ctl.tela = get_viewport().get_visible_rect().size
	if jogo:
		if robo: robo.passo()
		else: jogo.ctl = ctl.le(); jogo.trocar = jogo.trocar or ctl.trocou
		ctl.ult = jogo.ctl; ctl.trocou = false
		if ctl.pausou: ctl.pausou = false; jogo.pausado = not jogo.pausado; sel = 0; Som.toca("clique")
	ctl.queue_redraw(); ui.queue_redraw()
	if arg.has("foto") and q == int(arg.get("n", "60")): await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(arg.foto); get_tree().quit()
func _opcoes() -> Array: return ["Jogar a fase de testes", "Sair"] if tela == "titulo" else ["Continuar", "Recomeçar a fase", "Sair para o início"]
func _caixa(i: int) -> Rect2: var s := ctl.tela; return Rect2(s.x * .5 - 170, s.y * (.47 if tela == "titulo" else .42) + i * 62, 340, 52)
func _input(e: InputEvent) -> void:
	if tela == "jogo" and (jogo == null or not jogo.pausado): return
	var n := _opcoes().size(); var p = null
	if e is InputEventScreenTouch and e.pressed: p = e.position
	if e is InputEventMouseButton and e.pressed and e.button_index == 1: p = e.position
	if p != null:
		for i in n: if _caixa(i).has_point(p): sel = i; _vai(); return
	if e.is_action_pressed("ui_down"): sel = (sel + 1) % n; Som.toca("clique")
	if e.is_action_pressed("ui_up"): sel = (sel + n - 1) % n; Som.toca("clique")
	if e.is_action_pressed("ui_accept"): _vai()
func _vai() -> void:
	Som.toca("moeda")
	if tela == "titulo": if sel == 0: Dados.nova(0, false); comeca("teste") 
	if tela == "titulo": if sel == 1: get_tree().quit()
	elif jogo and jogo.pausado:
		if sel == 0: jogo.pausado = false
		elif sel == 1: comeca(fase)
		else: _acabou("sair", false, 0)
	sel = 0
func _des() -> void:
	var s := ctl.tela
	if tela == "titulo":
		var c: Array = Dados.ceus.colinas; ui.draw_polygon(PackedVector2Array([Vector2.ZERO, Vector2(s.x, 0), s, Vector2(0, s.y)]), PackedColorArray([Color(c[0]), Color(c[0]), Color(c[1]), Color(c[1])]))
		for l in [["longe_colinas", .3], ["perto_colinas", .9]]: var x := -fposmod(q * l[1], 1024 * 1.1); while x < s.x: ui.draw_texture_rect(Dados.textura(l[0]), Rect2(x, s.y - 563, 1127, 563), false); x += 1126.4
		var so := Dados.textura("solo_colinas"); var to := Dados.textura("topo_colinas"); var x := -fposmod(q * 2.2, 144)
		while x < s.x:
			ui.draw_texture_rect(so, Rect2(x, s.y - 64, 144.5, 144), false)
			for k in 3: ui.draw_texture_rect(to, Rect2(x + k * 48, s.y - 67, 48.5, 29), false)
			x += 144
		Dados.txt(ui, Vector2(s.x * .5, s.y * .19), "RICKY", 84, Color(1, .32, .28), 1, 18); Dados.txt(ui, Vector2(s.x * .5, s.y * .19 + 72), "WORLD", 84, Color(1, .82, .2), 1, 18)
		var fr := ["ricky", "cabeludo", "eletrico", "gelo", "ninja", "submarino", "mineiro", "blindado"]
		for i in 8: Dados.sp(ui, fr[i] + "_corre", q / 7 + i, s.x * .5 + (i - 3.5) * 104, s.y - 62, 1, 1.05)
	elif jogo and jogo.pausado: ui.draw_rect(Rect2(Vector2.ZERO, s), Color(.05, .03, .12, .72)); Dados.txt(ui, Vector2(s.x * .5, s.y * .32), "Pausa", 54, Color.WHITE, 1, 10)
	if tela == "titulo" or (jogo and jogo.pausado):
		var o := _opcoes()
		for i in o.size():
			var b := _caixa(i); var on := i == sel; ui.draw_rect(b.grow(4), Color(.09, .05, .14)); ui.draw_rect(b, Color(1, .74, .16) if on else Color(.16, .42, .82)); ui.draw_rect(Rect2(b.position, Vector2(b.size.x, 20)), Color(1, 1, 1, .22)); Dados.txt(ui, b.get_center() + Vector2(0, 8), o[i], 23, Color.WHITE, 1)
	if fad > 0: ui.draw_rect(Rect2(Vector2.ZERO, s), Color(.05, .02, .1, fad))
## testes automáticos: --testar id1,id2 [--sem N]
var _dbg := 0
func _testar() -> void:
	set_physics_process(false); var ids: PackedStringArray = arg.testar.split(","); var ok := 0
	for id in ids:
		var t0 := Time.get_ticks_msec(); Dados.nova(0, false); Dados.jog.poder = arg.get("poder", ""); var g := Jogo.new(); g.mudo = true; g.monta(id); var fim := [""]; g.acabou.connect(func(c, s, m): fim[0] = c + ("+segredo" if s else "") + " joias=%d" % m)
		var rb := Robo.new(g, int(arg.get("sem", "1"))); var n := 0; var lim := int(arg.get("lim", "14400")); var hist := []
		while n < lim:
			n += 1; rb.passo(); g.passo()
			if arg.has("log") and n % int(arg.log) == 0: print(n, " x=%.1f y=%.1f vx=%.0f vy=%.0f %s chao=%s ctl=%s par=%d" % [g.r.x / 48, g.r.y / 48, g.r.vx, g.r.vy, g.r.poder, g.r.chao, g.ctl, rb.parado])
			if fim[0].begins_with("morreu"): hist.append("%s@%d" % [g.causa, g.r.x / 48]); fim[0] = ""; g.renasce(); rb.plano = []; if g.mortes > int(arg.get("mortes", "25")): break
			if fim[0] != "": break
		var pas: bool = fim[0].begins_with("venceu"); ok += 1 if pas else 0
		print("%s %s seg=%d mortes=%d danos=%d x=%d/%d abertos=%d ms=%d %s" % [id, "OK" if pas else "PRESA", n / 60, g.mortes, g.danos, g.r.x / 48, g.f.larg, g.abertos, Time.get_ticks_msec() - t0, " ".join(hist)]); g.free()
	print("RESULTADO %d/%d" % [ok, ids.size()]); get_tree().quit()
