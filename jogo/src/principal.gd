extends Node
## Cena principal: troca de telas, campanha em andamento e opções de teste por linha de comando.
var jogo: Jogo = null; var ctl: Toque; var cam: CanvasLayer; var telas: Control; var atual: Control = null; var nome := ""; var janela: Control = null; var pausa: Control = null; var veu: ColorRect; var fase := ""; var q := 0; var arg := {}; var robo: Robo = null; var trocando := false; var modo := "abrir"; var de_pausa := false; var do_mapa := false; var novas := []
func _ready() -> void:
	get_tree().auto_accept_quit = false; var a := OS.get_cmdline_user_args()
	for i in a.size(): if a[i].begins_with("--"): arg[a[i].substr(2)] = a[i + 1] if i + 1 < a.size() and not a[i + 1].begins_with("--") else "1"
	for par in [["ui_accept", JOY_BUTTON_A], ["ui_cancel", JOY_BUTTON_B]]: var ev := InputEventJoypadButton.new(); ev.button_index = par[1]; ev.device = -1; if not InputMap.action_has_event(par[0], ev): InputMap.action_add_event(par[0], ev)
	cam = CanvasLayer.new(); cam.layer = 5; add_child(cam); ctl = Toque.new(); cam.add_child(ctl); telas = Control.new(); telas.set_anchors_preset(Control.PRESET_FULL_RECT); telas.mouse_filter = Control.MOUSE_FILTER_IGNORE; telas.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR; cam.add_child(telas)
	veu = ColorRect.new(); veu.color = Color(.05, .02, .12, 0); veu.set_anchors_preset(Control.PRESET_FULL_RECT); veu.mouse_filter = Control.MOUSE_FILTER_IGNORE; cam.add_child(veu)
	if arg.has("testar"): _testar(); return
	if arg.has("fisica"): _fisica(); return
	if arg.has("danos"): _danos(); return
	if arg.has("fluidez"): _fluidez(); return
	if arg.has("fase"):
		if arg.has("poder"): Dados.jog.poder = arg.poder
		_inicia(arg.fase)
		if arg.has("chave"): jogo.com_chave = true
		if arg.has("filme"): jogo.filme = true; jogo.titulo = 0; ctl.visible = false; Dados.jog.vidas = 99
		if arg.has("robo"): robo = Robo.new(jogo, int(arg.get("sem", "1")))
		if arg.has("x"): jogo.r.x = float(arg.x) * 48; jogo.r.y = jogo.f.chao(jogo.r.x, 48 * 6, 20); jogo.cam = jogo._alvo(); jogo.volta = Vector2(jogo.r.x, jogo.r.y)
	else:
		if arg.has("vaga"): Dados.continua(int(arg.vaga))
		mostra(arg.get("tela", "tela_titulo"))
		if arg.has("anda"): (func(): atual.rota = atual._caminho(int(arg.anda))).call_deferred()
	if arg.has("uiteste"): add_child(load("res://src/teste_ui.gd").new())
# ---- telas
func mostra(n: String) -> void:
	if atual: atual.queue_free()
	atual = load("res://cenas/ui/%s.tscn" % n).instantiate(); nome = n
	match n:
		"tela_titulo": atual.pronto.connect(vai.bind("menu_principal"))
		"menu_principal": atual.escolheu.connect(_menu)
		"selecionar_save": atual.modo = modo; atual.sel = maxi(0, Salvos.recente()) if modo == "abrir" else _vazio(); atual.voltar.connect(vai.bind("menu_principal")); atual.criar.connect(_criar); atual.jogar.connect(_jogar); atual.confirmar.connect(_confirma)
		"mapa": atual.novas = novas; novas = []; atual.jogar.connect(func(id): _troca(_inicia.bind(id))); atual.voltar.connect(func(): Dados.salva(); vai("menu_principal")); atual.menu.connect(func(): do_mapa = true; vai("opcoes"))
		"opcoes", "creditos": atual.voltar.connect(_volta_opcoes)
	telas.add_child(atual); ctl.ativo = false
	if n != "opcoes" and n != "mapa": Som.musica("menu")
func _vazio() -> int:
	for i in Salvos.N: if Salvos.estado(i) == "vazio": return i
	return 0
func vai(n: String) -> void: _troca(mostra.bind(n))
func _troca(f: Callable) -> void:
	if trocando: return
	trocando = true; get_viewport().gui_release_focus(); veu.mouse_filter = Control.MOUSE_FILTER_STOP; var t := create_tween(); t.tween_property(veu, "color:a", 1.0, .18); t.tween_callback(f); t.tween_property(veu, "color:a", 0.0, .24); t.tween_callback(func(): trocando = false; veu.mouse_filter = Control.MOUSE_FILTER_IGNORE)
func _menu(o: String) -> void:
	if trocando: return
	match o:
		"novo": modo = "novo"; vai("selecionar_save")
		"continuar": var v = Salvos.recente(); if v >= 0: _jogar(v)
		"selecionar": modo = "abrir"; vai("selecionar_save")
		"opcoes": vai("opcoes")
		"creditos": vai("creditos")
		"titulo": vai("tela_titulo")
func _volta_opcoes() -> void:
	if de_pausa: de_pausa = false; atual.queue_free(); atual = null; _pausa(true)
	elif do_mapa: do_mapa = false; vai("mapa")
	else: vai("menu_principal")
func _confirma(d: Dictionary) -> void:
	if janela or trocando: return
	Som.toca("item"); var antes := get_viewport().gui_get_focus_owner(); janela = load("res://cenas/ui/confirmar.tscn").instantiate(); janela.d = d; telas.add_child(janela); _trava(atual, true)
	var sim: bool = await janela.resposta; janela.queue_free(); janela = null; _trava(atual, false)
	if sim and d.acao == "excluir": Salvos.apaga(d.save); Som.toca("quebra"); atual.atualiza(); atual.diz("SAVE 0%d excluído." % (d.save + 1))
	elif sim: _criar(d.save); return
	if antes: antes.grab_focus()
## enquanto a janela está aberta, a tela de trás não recebe foco nem toque
func _trava(c: Control, sim: bool) -> void: c.process_mode = Node.PROCESS_MODE_DISABLED if sim else Node.PROCESS_MODE_INHERIT; for b in c.find_children("*", "Button", true, false): b.focus_mode = Control.FOCUS_NONE if sim or b.get_parent().name == "Rodape" else Control.FOCUS_ALL
func _criar(v: int) -> void:
	if trocando: return
	Som.toca("poder"); Salvos.apaga(v); Dados.nova(v); vai("mapa")
func _jogar(v: int) -> void:
	if trocando: return
	if Dados.continua(v):
		if Dados.jog.marco.get("fase", "") == Dados.jog.onde: _troca(_inicia.bind(Dados.jog.onde)) # estava no meio de uma fase
		else: vai("mapa")
	else: Som.toca("bloco"); if atual.has_method("diz"): atual.diz("Não consegui abrir este arquivo.")
# ---- partida
func _inicia(id: String) -> void:
	if atual: atual.queue_free(); atual = null
	if jogo: jogo.queue_free()
	fase = id; nome = "jogo"; jogo = Jogo.new(); jogo.monta(id); add_child(jogo); jogo.acabou.connect(_acabou); ctl.ativo = true; ctl.trocou = false; ctl.pausou = false
func _acabou(como: String, s: bool, m: int) -> void:
	if como == "morreu":
		Dados.jog.vidas -= 1
		if Dados.jog.vidas <= 0: Dados.jog.vidas = 5; Dados.jog.moedas = 0; Dados.jog.poder = ""; Dados.jog.coracoes = 3; Dados.jog.marco = {}; Dados.salva(); _troca(func(): _inicia(fase); jogo.diz("As vidas acabaram. A fase começou de novo."))
		else: jogo.renasce(); jogo.guarda()
	else:
		Dados.jog.onde = fase; novas = Dados.conclui(fase, s, m)
		if fase == "9-10": _troca(func(): _fecha_jogo(); mostra("creditos"))
		else: _troca(func(): _fecha_jogo(); mostra("mapa"))
func _fecha_jogo() -> void: if jogo: jogo.queue_free(); jogo = null; ctl.ativo = false
func _pausa(sim: bool) -> void:
	if jogo == null or trocando: return
	jogo.pausado = sim; ctl.ativo = not sim; if pausa: pausa.queue_free(); pausa = null
	if sim: pausa = load("res://cenas/ui/pausa.tscn").instantiate(); pausa.escolheu.connect(_op_pausa); telas.add_child(pausa); Som.toca("clique")
func _op_pausa(o: String) -> void:
	match o:
		"continuar": _pausa(false)
		"recomecar": _pausa(false); Dados.jog.marco = {}; Dados.jog.poder = ""; _troca(_inicia.bind(fase))
		"opcoes": _pausa(false); jogo.pausado = true; ctl.ativo = false; de_pausa = true; mostra("opcoes")
		"mapa": Dados.jog.marco = {}; Dados.jog.onde = fase; Dados.jog.poder = jogo.r.poder if jogo.r.poder != "gigante" else ""; Dados.salva(); _pausa(false); jogo.pausado = true; ctl.ativo = false; _troca(func(): _fecha_jogo(); mostra("mapa"))
		"sair": jogo.guarda(); _pausa(false); jogo.pausado = true; ctl.ativo = false; _troca(func(): _fecha_jogo(); mostra("menu_principal"))
func _notification(o: int) -> void:
	match o:
		NOTIFICATION_WM_CLOSE_REQUEST: _salva_sai(); get_tree().quit()
		NOTIFICATION_APPLICATION_PAUSED: _salva_sai(); if jogo and pausa == null and not de_pausa: _pausa(true)
		NOTIFICATION_WM_GO_BACK_REQUEST:
			if jogo and not de_pausa: _pausa(pausa == null)
			elif nome == "tela_titulo": get_tree().quit()
			else: var e := InputEventAction.new(); e.action = "ui_cancel"; e.pressed = true; Input.parse_input_event(e)
func _salva_sai() -> void: if jogo and jogo.estado == "joga" and Dados.vaga >= 0: jogo.guarda()
func _physics_process(_d: float) -> void:
	q += 1; ctl.tela = get_viewport().get_visible_rect().size
	if jogo:
		if robo: robo.passo()
		else: jogo.ctl = ctl.le() if ctl.ativo and not trocando else Robo.N.duplicate(); jogo.trocar = jogo.trocar or ctl.trocou
		ctl.ult = jogo.ctl; ctl.trocou = false
		if ctl.pausou: ctl.pausou = false; _pausa(true)
	ctl.queue_redraw()
	if arg.has("sequencia"): # n0,passo,qtd: recortes em volta do Ricky para conferir a animação
		var sq: PackedStringArray = arg.sequencia.split(","); var n0 := int(sq[0]); var ps := int(sq[1]); var k := (q - n0) / ps
		if q >= n0 and (q - n0) % ps == 0 and k < int(sq[2]):
			await RenderingServer.frame_post_draw; var im := get_viewport().get_texture().get_image(); var e := im.get_width() / ctl.tela.x; var c := (Vector2(jogo.r.x, jogo.r.y - 40) - jogo.cam) * e; im.get_region(Rect2i(int(c.x) - 130, int(c.y) - 130, 260, 260)).save_png("%s_%02d.png" % [arg.saida, k])
		if k >= int(sq[2]): get_tree().quit()
	if arg.has("foto") and q == int(arg.get("n", "60")): await foto(arg.foto); get_tree().quit()
func foto(n: String) -> void: await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(n)
## testes automáticos: --testar id1,id2 [--sem N]
var _dbg := 0
func _testar() -> void:
	set_physics_process(false); var ids: PackedStringArray = arg.testar.split(","); var ok := 0
	for id in ids:
		var t0 := Time.get_ticks_msec(); Dados.nova(-1, false); Dados.jog.poder = arg.get("poder", ""); var g = Jogo.new(); g.mudo = true; g.monta(id); var fim := [""]; g.acabou.connect(func(c, s, m): fim[0] = c + ("+segredo" if s else "") + " joias=%d" % m)
		var rb := Robo.new(g, int(arg.get("sem", "1"))); var n := 0; var lim := int(arg.get("lim", "14400")); var hist := []
		while n < lim:
			n += 1; rb.passo(); g.passo()
			if arg.has("log") and n % int(arg.log) == 0: print(n, " x=%.1f y=%.1f vx=%.0f vy=%.0f %s chao=%s ctl=%s par=%d" % [g.r.x / 48, g.r.y / 48, g.r.vx, g.r.vy, g.r.poder, g.r.chao, g.ctl, rb.parado])
			if fim[0].begins_with("morreu"): hist.append("%s@%d" % [g.causa, g.r.x / 48]); fim[0] = ""; g.renasce(); rb.plano = []; if g.mortes > int(arg.get("mortes", "25")): break
			if fim[0] != "": break
		var pas: bool = fim[0].begins_with("venceu"); ok += 1 if pas else 0
		print("%s %s seg=%d mortes=%d danos=%d x=%d/%d abertos=%d ms=%d %s" % [id, "OK" if pas else "PRESA", n / 60, g.mortes, g.danos, g.r.x / 48, g.f.larg, g.abertos, Time.get_ticks_msec() - t0, " ".join(hist)]); g.free()
	print("RESULTADO %d/%d" % [ok, ids.size()]); get_tree().quit()

## mede pulo e corrida no motor real
func _fisica() -> void:
	set_physics_process(false); var N := {"d": 0, "p": false, "c": false, "b": false, "u": false}
	for v in [["parado", 0, false], ["andando", 1, false], ["correndo", 1, true]]:
		for seg in [99, 5]:
			var g := Jogo.new(); g.mudo = true; g.monta("teste"); g.fila.clear(); var c := N.duplicate(); c.d = v[1]; c.c = v[2]; g.f.larg = g.f.larg
			for y in g.f.alt: for x in g.f.larg: g.f.poe(x, y, 1 if y >= 19 else 0)
			g.f.plats.clear(); g.f.moedas.clear(); g.r.y = 19 * 48; g.r.x = 200; var t := 0; while t < 100: g.r.passo(c, g.f); t += 1
			var x0 := g.r.x; var topo := g.r.y; var n := 0; while true: c.p = n < seg; g.r.passo(c, g.f); n += 1; topo = minf(topo, g.r.y); if g.r.chao and n > 3: break
			print("%s segurando %d: altura %.2f blocos, tempo no ar %.2f s, distancia %.1f blocos, velocidade %.0f" % [v[0], seg, (912 - topo) / 48, n / 60.0, (g.r.x - x0) / 48, g.r.vx])
			g.free()
	get_tree().quit()

func _campo() -> Jogo:
	var g := Jogo.new(); g.mudo = true; g.monta("teste"); g.fila.clear(); g.f.plats.clear(); g.f.moedas.clear(); g.f.bandeiras.clear(); g.f.peds.clear(); g.f.joias.clear()
	for y in g.f.alt: for x in g.f.larg: g.f.poe(x, y, 1 if y >= 19 else 0)
	g.r.x = 1400; g.r.y = 19 * 48; return g
## cada inimigo precisa ferir ao encostar e reagir certo ao pisão, ao fogo e à capa
func _danos() -> void:
	set_physics_process(false); var N := {"d": 0, "p": false, "c": false, "b": false, "u": false}; var ruins := 0
	for fam in Inimigo.TAB:
		var res := []
		for caso in ["parado", "andando", "pisao", "fogo"]:
			var g := _campo(); var voa: bool = fam in Inimigo.VOA; var e := Inimigo.novo(fam, 1400 + (150 if caso != "pisao" else 0), 19 * 48 - (24 if voa else 0) - (150 if fam == "aranha" else 0)); g.inim.append(e); var c := N.duplicate(); var ok := false; var n := 0
			if caso == "fogo": g.r.poder = "cabeludo"
			if caso == "pisao": g.r.y = 19 * 48 - (330 if fam == "aranha" else 190); g.r.chao = false
			while n < (900 if caso != "pisao" else 40):
				n += 1
				if caso == "andando": c.d = 1 if e.x > g.r.x else -1
				if caso == "fogo": g.r.inv = 9; g.r.dir = 1 if e.x > g.r.x else -1; c.c = n % 20 < 3
				g.ctl = c; g.passo()
				if caso == "pisao": g.r.x = e.x; ok = ok or e.morre > 0 or e.hp < Inimigo.TAB[fam][2] or (fam == "esqueleto" and e.est == 1)
				elif caso == "fogo": ok = ok or e.morre > 0 or e.hp < Inimigo.TAB[fam][2]
				else: ok = g.danos > 0 or (fam == "corvo" and e.est == 2)
				if ok: break
			res.append("%s=%s" % [caso, "sim(%.1fs)" % (n / 60.0) if ok else "NAO"]); g.free()
			var devia: bool = true if caso in ["andando"] else (Inimigo.TAB[fam][3] if caso == "pisao" else Inimigo.TAB[fam][4]); if caso != "parado" and ok != devia and not (caso == "pisao" and fam in ["toupeira"]): ruins += 1; res.append("<<<")
		print("DANO %s: %s" % [fam, " ".join(res)])
	print("DANO ruins=%d" % ruins); get_tree().quit()

## simula uma tela de N Hz e mede quanto o desenho foge de um movimento contínuo
func _fluidez() -> void:
	set_physics_process(false)
	for hz in [60, 90, 120, 144]:
		for modo in ["antes", "agora"]:
			var g := _campo(); g.r.x = 300; g.cam = g._alvo(); var c := {"d": 1, "p": false, "c": true, "b": false, "u": false}
			for i in 200: g.ctl = c; g._marca(); g.passo()
			var tq := 0.0; var pos := []; var t := 0.0; var ult := Vector2.ZERO
			for f in hz:
				t += 1.0 / hz
				while tq + 1.0 / 60 <= t + 1e-9: tq += 1.0 / 60; g._marca(); g.passo()
				var fra := (t - tq) * 60.0; var x: float
				if modo == "agora": x = lerpf(g.ant[g.r].x, g.r.x, fra) - lerpf(g.cam_a.x, g.cam.x, fra) * 0.0
				else: x = g.r.x
				pos.append(x)
			var dif := []; for i in range(1, pos.size()): dif.append(pos[i] - pos[i - 1])
			var med: float = dif.reduce(func(a, b): return a + b) / dif.size(); var pior := 0.0; for d in dif: pior = maxf(pior, absf(d - med) / med)
			print("FLUIDEZ %d Hz %s: passo medio %.2f, pior desvio %d%%" % [hz, modo, med, int(pior * 100)]); g.free()
	get_tree().quit()
