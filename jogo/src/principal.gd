extends Node
## Cena principal: troca de telas, campanha em andamento e opções de teste por linha de comando.
var jogo: Jogo = null; var ctl: Toque; var cam: CanvasLayer; var telas: Control; var atual: Control = null; var nome := ""; var janela: Control = null; var pausa: Control = null; var veu: ColorRect; var fase := ""; var q := 0; var arg := {}; var robo: Robo = null; var trocando := false; var modo := "abrir"; var de_pausa := false; var do_mapa := false; var praca := false; var novas := []
func _ready() -> void:
	if OS.has_feature("windows"):
		var im: Image = load("res://arte/icone.png").get_image(); if im.is_compressed(): im.decompress()
		im.resize(256, 256, Image.INTERPOLATE_LANCZOS); DisplayServer.set_icon(im) # ícone da janela e da barra de tarefas
	for jp in Input.get_connected_joypads(): Toque.pads.append(jp); Controle.nome = Input.get_joy_name(jp)
	Input.joy_connection_changed.connect(_pad)
	get_tree().auto_accept_quit = false; var a := OS.get_cmdline_user_args()
	for i in a.size(): if a[i].begins_with("--"): arg[a[i].substr(2)] = a[i + 1] if i + 1 < a.size() and not a[i + 1].begins_with("--") else "1"
	for par in [["ui_accept", JOY_BUTTON_A], ["ui_cancel", JOY_BUTTON_B]]: var ev := InputEventJoypadButton.new(); ev.button_index = par[1]; ev.device = -1; if not InputMap.action_has_event(par[0], ev): InputMap.action_add_event(par[0], ev)
	cam = CanvasLayer.new(); cam.layer = 5; add_child(cam); ctl = Toque.new(); cam.add_child(ctl); telas = Control.new(); telas.set_anchors_preset(Control.PRESET_FULL_RECT); telas.mouse_filter = Control.MOUSE_FILTER_IGNORE; telas.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR; cam.add_child(telas)
	veu = ColorRect.new(); veu.color = Color(.05, .02, .12, 0); veu.set_anchors_preset(Control.PRESET_FULL_RECT); veu.mouse_filter = Control.MOUSE_FILTER_IGNORE; cam.add_child(veu)
	var cf := CanvasLayer.new(); cf.layer = 90; add_child(cf); filtro = ColorRect.new(); filtro.set_anchors_preset(Control.PRESET_FULL_RECT); filtro.mouse_filter = Control.MOUSE_FILTER_IGNORE; filtro.material = ShaderMaterial.new(); filtro.material.shader = load("res://efeitos/filtro.gdshader"); cf.add_child(filtro)
	if arg.has("filtro"): Dados.aj.filtro = int(arg.filtro)
	if arg.has("xbrz"): Dados.aj.xbrz = arg.xbrz == "1"
	if arg.has("uso"): Controle.uso = arg.uso; Dados.aj.pad = int(arg.get("pad", "0"))
	if arg.has("mundo"): Dados.vaga = 0; Dados.nova(0, true); Dados.jog.onde = "%s-3" % arg.mundo; Dados.salva()
	if arg.has("testar"): _testar(); return
	if arg.has("fisica"): _fisica(); return
	if arg.has("danos"): _danos(); return
	if arg.has("caos"): add_child(load("res://src/teste_caos.gd").new()); return
	if arg.has("desceteste"): add_child(load("res://src/teste_desce.gd").new()); return
	if arg.has("corpos"): add_child(load("res://src/teste_fisica.gd").new()); return
	if arg.has("alcance") or arg.has("rota"): add_child(load("res://src/teste_rota.gd").new()); return
	if arg.has("troco"): add_child(load("res://src/teste_troco.gd").new()); return
	if arg.has("fluidez"): _fluidez(); return
	if arg.has("fase"):
		if arg.has("poder"): Dados.jog.poder = arg.poder
		_inicia(arg.fase)
		if arg.has("chave"): jogo.com_chave = true
		if arg.has("bota"): jogo.r.rasteira = true
		if arg.has("filme"): jogo.filme = true; jogo.titulo = 0; ctl.visible = false; Dados.jog.vidas = 99
		if arg.has("pose"): jogo.pose_teste = arg.pose
		if arg.has("moedas"): Dados.jog.moedas = int(arg.moedas)
		if arg.has("anjo"): jogo.r.x = jogo.arena.x + 300; jogo.lutando = true; jogo.vira_anjo()
		if arg.has("robo"): robo = Robo.new(jogo, int(arg.get("sem", "1")))
		if arg.has("x"): jogo.r.x = float(arg.x) * 48; jogo.r.y = jogo.f.chao(jogo.r.x, 48 * 6, jogo.f.alt + 40); jogo.cam = jogo._alvo(); jogo.volta = Vector2(jogo.r.x, jogo.r.y)
	elif arg.has("continua"):
		fase = "1-3"
		_continua()
		if arg.continua == "fim": atual._nao()
	elif arg.has("viagem"): nome = "cena"; _viagem(int(arg.viagem))
	elif arg.has("cena"): nome = "cena"; _cena(arg.cena, func(): get_tree().quit())
	else:
		if arg.has("vaga"): Dados.continua(int(arg.vaga))
		if arg.is_empty() or arg.has("abertura"): _abertura()
		else: mostra(arg.get("tela", "tela_titulo"))
		if arg.has("anda"): (func(): atual.rota = atual._caminho(int(arg.anda))).call_deferred()
	if arg.has("fimteste"): add_child(load("res://src/teste_fim.gd").new())
	if arg.has("vista"): add_child(load("res://src/teste_vista.gd").new())
	if arg.has("tour"): add_child(load("res://src/teste_tour.gd").new())
	if arg.has("entrateste"): add_child(load("res://src/teste_entra.gd").new())
	if arg.has("f18teste"): add_child(load("res://src/teste_f18.gd").new())
	if arg.has("presoteste"): add_child(load("res://src/teste_preso.gd").new())
	if arg.has("fmapa"): add_child(load("res://src/teste_fmapa.gd").new())
	if arg.has("trenoteste"): add_child(load("res://src/teste_treno.gd").new())
	if arg.has("foto18"): add_child(load("res://src/teste_foto18.gd").new())
	if arg.has("m18teste"): add_child(load("res://src/teste_m18.gd").new())
	if arg.has("inimteste"): add_child(load("res://src/teste_inim.gd").new())
	if arg.has("aba"): (func(): atual.aba = int(arg.aba); atual.it[int(arg.aba)] = int(arg.get("item", "0")); atual.t = float(arg.get("tempo", "0"))).call_deferred()
	if arg.has("clipe"): add_child(load("res://src/teste_clipe.gd").new())
	if arg.has("movteste"): add_child(load("res://src/teste_mov.gd").new())
	if arg.has("conclui"): add_child(load("res://src/teste_conclui.gd").new())
	if arg.has("superteste"): add_child(load("res://src/teste_super.gd").new())
	if arg.has("poderteste"): add_child(load("res://src/teste_poder.gd").new())
	if arg.has("todos"): for z in ["ui/mapa", "teste_cena", "teste_solo", "teste_ataque", "teste_nado"]: if load("res://src/%s.gd" % z) == null: print("RUIM ", z)
	if arg.has("formateste"): add_child(load("res://src/teste_forma.gd").new())
	if arg.has("engenteste"): add_child(load("res://src/teste_engen.gd").new())
	if arg.has("apoioteste"): add_child(load("res://src/teste_apoio.gd").new())
	if arg.has("engenfase"): add_child(load("res://src/teste_enfase.gd").new())
	if arg.has("filmafam"): add_child(load("res://src/teste_filma.gd").new())
	if arg.has("ataqueteste"): add_child(load("res://src/teste_ataque.gd").new())
	if arg.has("efeitoteste"): add_child(load("res://src/teste_efeito.gd").new())
	if arg.has("soloteste"): add_child(load("res://src/teste_solo.gd").new())
	if arg.has("retcred"): add_child(load("res://src/teste_cred.gd").new())
	if arg.has("provateste"): add_child(load("res://src/teste_prova.gd").new())
	if arg.has("galteste"): add_child(load("res://src/teste_gal.gd").new())
	if arg.has("chefeteste"): add_child(load("res://src/teste_chefe.gd").new())
	if arg.has("rikyteste"): add_child(load("res://src/teste_riky.gd").new())
	if arg.has("saltoteste"): add_child(load("res://src/teste_salto.gd").new())
	if arg.has("beirateste"): add_child(load("res://src/teste_beira.gd").new())
	if arg.has("cenas"): add_child(load("res://src/teste_cena.gd").new())
	if arg.has("novoteste"): add_child(load("res://src/teste_novo.gd").new())
	if arg.has("sempreteste"): add_child(load("res://src/teste_sempre.gd").new())
	if arg.has("trevateste"): add_child(load("res://src/teste_treva.gd").new())
	if arg.has("ventoteste"): add_child(load("res://src/teste_vento.gd").new())
	if arg.has("nuvemteste"): add_child(load("res://src/teste_nuvem.gd").new())
	if arg.has("capateste"): add_child(load("res://src/teste_capa.gd").new())
	if arg.has("velhoteste"): add_child(load("res://src/teste_velho.gd").new())
	if arg.has("mapasteste"): add_child(load("res://src/teste_mapas.gd").new())
	if arg.has("corpoteste"): add_child(load("res://src/teste_corpo.gd").new())
	if arg.has("vozesteste"): add_child(load("res://src/teste_vozes.gd").new())
	if arg.has("juntos"): add_child(load("res://src/teste_juntos.gd").new())
	if arg.has("nascteste") or arg.has("nascfilme") or arg.has("florfilme"): add_child(load("res://src/teste_nasc.gd").new())
	if arg.has("derrotateste"): add_child(load("res://src/teste_derrota.gd").new())
	if arg.has("panoteste"): add_child(load("res://src/teste_pano.gd").new())
	if arg.has("bundateste"): add_child(load("res://src/teste_bunda.gd").new())
	if arg.has("canteste"): add_child(load("res://src/teste_can.gd").new())
	if arg.has("dbg"): add_child(load("res://src/teste_dbg.gd").new())
	if arg.has("movidoteste"): add_child(load("res://src/teste_movido.gd").new())
	if arg.has("ponteteste"): add_child(load("res://src/teste_ponte.gd").new())
	if arg.has("baixoteste"): add_child(load("res://src/teste_baixo.gd").new())
	if arg.has("nevteste"): add_child(load("res://src/teste_nev.gd").new())
	if arg.has("eloteste"): add_child(load("res://src/teste_elo.gd").new())
	if arg.has("corteste"): add_child(load("res://src/teste_cor.gd").new())
	if arg.has("falateste"): add_child(load("res://src/teste_fala.gd").new())
	if arg.has("nadoteste"): add_child(load("res://src/teste_nado.gd").new())
	if arg.has("cqteste"): add_child(load("res://src/teste_cq.gd").new())
	if arg.has("abreteste"): add_child(load("res://src/teste_abre.gd").new())
	if arg.has("golpeteste"): add_child(load("res://src/teste_golpe.gd").new())
	if arg.has("mapa98"): add_child(load("res://src/teste_mapa98.gd").new())
	if arg.has("maq"): add_child(load("res://src/teste_maq.gd").new())
	if arg.has("vale"): add_child(load("res://src/teste_vale.gd").new())
	if arg.has("chega"): add_child(load("res://src/teste_chega.gd").new())
	if arg.has("dedo"): add_child(load("res://src/teste_dedo.gd").new())
	if arg.has("todosport"): add_child(load("res://src/teste_portais.gd").new())
	if arg.has("andar"): add_child(load("res://src/teste_anda.gd").new())
	if arg.has("acende"): add_child(load("res://src/teste_acende.gd").new())
	if arg.has("reto"): add_child(load("res://src/teste_reto.gd").new())
	if arg.has("checa"): _checa()
	if arg.has("achacorpo"): add_child(load("res://src/teste_acha.gd").new())
	if arg.has("morre"): add_child(load("res://src/teste_morre.gd").new())
	if arg.has("sala"): add_child(load("res://src/teste_sala.gd").new())
	if arg.has("bicho"): add_child(load("res://src/teste_bicho.gd").new())
	if arg.has("perigo"): add_child(load("res://src/teste_perigo.gd").new())
	if arg.has("sub"): add_child(load("res://src/teste_sub.gd").new())
	if arg.has("lado"): add_child(load("res://src/teste_lado.gd").new())
	if arg.has("morador"): add_child(load("res://src/teste_morador.gd").new())
	if arg.has("olha"): add_child(load("res://src/teste_olha.gd").new())
	if arg.has("gente"): add_child(load("res://src/teste_gente.gd").new())
	if arg.has("retrato"): add_child(load("res://src/teste_foto.gd").new())
	if arg.has("papo"): add_child(load("res://src/teste_papo.gd").new())
	if arg.has("pracafilme"): add_child(load("res://src/teste_praca.gd").new())
	if arg.has("trailer"): add_child(load("res://src/teste_trailer.gd").new())
	if arg.has("fluxo"): add_child(load("res://src/teste_fluxo.gd").new())
	if arg.has("caso"): add_child(load("res://src/teste_98.gd").new())
	if arg.has("escadateste"): add_child(load("res://src/teste_escada.gd").new())
	if arg.has("uiteste"): add_child(load("res://src/teste_ui.gd").new())
var filtro: ColorRect
func _process(_d: float) -> void:
	var k := int(Dados.aj.filtro); if filtro: filtro.visible = k > 0; if k > 0: filtro.material.set_shader_parameter("modo", k)
# ---- história
var filmezinho: Control = null; var vistas := {}
func _cena(id: String, depois: Callable) -> void:
	var c := Cena.nova(id)
	if c == null: depois.call(); return
	get_viewport().gui_release_focus(); filmezinho = c; ctl.ativo = false; telas.add_child(c); await c.fim
	while trocando: await get_tree().process_frame # quem pula rápido não pode atropelar a transição
	depois.call()
## depois do chefe: o Ricky embarca no veículo daquele mundo e viaja até o próximo
func _viagem(m: int) -> void:
	var v := Viagem.new(); v.mundo = m; filmezinho = v; nome = "cena"; ctl.ativo = false; telas.add_child(v); await v.fim
	while trocando: await get_tree().process_frame
	if Dados.jog.abertas.has("%d-1" % (m + 1)): Dados.jog.onde = "%d-1" % (m + 1); Dados.salva() # já aparece no mundo novo
	_troca(func(): _tira_cena(); mostra("mapa"))
func _tira_cena() -> void: if filmezinho: filmezinho.queue_free(); filmezinho = null
func _cena_jogo(id: String) -> void:
	var g := jogo
	if id.begins_with("pre_"):
		if vistas.has(id) or robo: return
		vistas[id] = true; g.pausado = true; g.conversou = true; _cena(id, func(): _tira_cena(); ctl.ativo = true; if is_instance_valid(g): g.pausado = false)
	else:
		while trocando: await get_tree().process_frame
		_troca(func(): g.pausado = true; _cena(id, func(): _troca(func(): _tira_cena(); _segue(g, id))))
func _segue(g: Jogo, id: String) -> void:
	g.pausado = false; ctl.ativo = true
	if id == "virada": g.vira_anjo()
	else:
		Dados.jog.poder = g.antes_anjo; Dados.jog.coracoes = 3; g.pausado = true; ctl.ativo = false
		while trocando: await get_tree().process_frame
		_acabou("venceu", g.seg, g.pego)
# ---- telas
## a abertura termina já com a tela de título montada: troca sem piscar
func _titulo_direto(t: float) -> void: mostra("tela_titulo"); atual.t = t
## logo da RAFIUX e abertura: uma vez por sessão, ao abrir o jogo
func _abertura() -> void:
	if atual: atual.queue_free()
	var a := Abertura.new(); atual = a; nome = "abertura"; ctl.ativo = false
	if arg.has("em"): a.T = float(arg.em)
	telas.add_child(a)
	a.pronto.connect(func(): _fim_abertura(a))
func _fim_abertura(a: Abertura) -> void:
	if a.get_meta("inteira"): Conquistas.maior("abertura", 1)
	if a.has_meta("menu"): vai("menu_principal")
	elif a.get_meta("inteira"): _titulo_direto(a.titulo.t)
	else: _troca_espera(mostra.bind("tela_titulo"))
func mostra(n: String) -> void:
	if atual: atual.queue_free()
	atual = load("res://cenas/ui/%s.tscn" % n).instantiate(); nome = n
	match n:
		"tela_titulo": atual.pronto.connect(vai.bind("menu_principal"))
		"menu_principal": atual.escolheu.connect(_menu)
		"selecionar_save": atual.modo = modo; atual.sel = maxi(0, Salvos.recente()) if modo == "abrir" else _vazio(); atual.voltar.connect(vai.bind("menu_principal")); atual.criar.connect(_criar); atual.jogar.connect(_jogar); atual.confirmar.connect(_confirma)
		"mapa": Dados.jog.dentro = ""; atual.novas = novas; novas = []; atual.pela_praca = praca; praca = false; atual.jogar.connect(func(id): _troca_espera(_inicia.bind(id))); atual.voltar.connect(func(): Dados.salva(); vai("menu_principal")); atual.menu.connect(func(): do_mapa = true; praca = atual._praca(); vai("opcoes"))
		"galeria": atual.voltar.connect(vai.bind("menu_principal")); atual.ver.connect(func(id): _troca(func(): atual.queue_free(); atual = null; nome = "cena"; _cena(id, func(): _troca(func(): _tira_cena(); mostra("galeria")))))
		"conquistas": atual.voltar.connect(vai.bind("menu_principal"))
		"opcoes", "creditos": atual.voltar.connect(_volta_opcoes)
	if n == "creditos": atual.uma = pos_final
	telas.add_child(atual); ctl.ativo = false
	Som.sala(false); Som.abaixa(1.0); if n != "opcoes" and n != "mapa": if not (n == "creditos" and Som.atual == "pixel"): Som.musica("creditos" if n == "creditos" else "pixel") # a música da abertura segue em laço pelos menus
func _vazio() -> int:
	for i in Salvos.N: if Salvos.estado(i) == "vazio": return i
	return 0
func vai(n: String) -> void: _troca(mostra.bind(n))
func _troca(f: Callable) -> void:
	if trocando: return
	_faz_troca(f)
## pedido que não pode se perder: espera a transição atual acabar
func _troca_espera(f: Callable) -> void:
	while trocando: await get_tree().process_frame
	_faz_troca(f)
func _faz_troca(f: Callable) -> void:
	trocando = true; get_viewport().gui_release_focus(); veu.mouse_filter = Control.MOUSE_FILTER_STOP; var t := create_tween(); t.tween_property(veu, "color:a", 1.0, .18); t.tween_callback(f); t.tween_property(veu, "color:a", 0.0, .24); t.tween_callback(func(): trocando = false; veu.mouse_filter = Control.MOUSE_FILTER_IGNORE)
func _menu(o: String) -> void:
	if trocando: return
	match o:
		"novo": modo = "novo"; vai("selecionar_save")
		"continuar": var v = Salvos.recente(); if v >= 0: _jogar(v)
		"selecionar": modo = "abrir"; vai("selecionar_save")
		"opcoes": vai("opcoes")
		"creditos": vai("creditos")
		"galeria": vai("galeria")
		"conquistas": vai("conquistas")
		"titulo": vai("tela_titulo")
var pos_final := false
func _volta_opcoes() -> void:
	if pos_final: pos_final = false; _so_cena("gancho", "menu_principal"); return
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
	Som.toca("poder"); Salvos.apaga(v); Dados.nova(v); vistas.clear(); _troca(func(): atual.queue_free(); atual = null; nome = "cena"; _cena("abertura", func(): _troca(func(): _tira_cena(); _inicia("tutorial")))) # todo jogo novo começa pelo tutorial, que dá para pular
func _jogar(v: int) -> void:
	if trocando: return
	if Dados.continua(v):
		Conquistas.confere(Dados.jog)
		if Dados.jog.marco.get("fase", "") == Dados.jog.onde or Dados.jog.get("dentro", "") == Dados.jog.onde and FileAccess.file_exists("res://fases/%s.txt" % Dados.jog.onde): _troca(_inicia.bind(Dados.jog.onde)) # estava no meio de uma fase
		else: vai("mapa") # volta ao lugar do mapa em que parou
	else: Som.toca("bloco"); if atual.has_method("diz"): atual.diz("Não consegui abrir este arquivo.")
# ---- partida
func _inicia(id: String) -> void:
	if atual: atual.queue_free(); atual = null
	if jogo: jogo.queue_free()
	fase = id; nome = "jogo"; jogo = Jogo.new(); jogo.monta(id); add_child(jogo); jogo.acabou.connect(_acabou); jogo.cena.connect(_cena_jogo); ctl.ativo = true; ctl.trocou = false; ctl.pausou = false
## controle ligado ou desligado no meio do jogo: salva, pausa e avisa, sem fechar nada
func _pad(id: int, ligou: bool) -> void: _pad2.call_deferred(id, ligou)
func _pad2(id: int, ligou: bool) -> void:
	if ligou:
		if not id in Toque.pads: Toque.pads.append(id)
		Controle.nome = Input.get_joy_name(id); return
	Toque.pads.erase(id)
	if Toque.pads.is_empty() and Controle.uso == "pad": Controle.uso = ""
	if ctl: ctl.ult = {"d": 0, "p": false, "c": false, "b": false, "u": false}
	if jogo and is_instance_valid(jogo) and jogo.estado == "joga" and not trocando and filmezinho == null and pausa == null: jogo.guarda(); _pausa(true); jogo.diz("Controle desconectado. O jogo foi salvo e pausado.")
## fim do tutorial (vencido ou pulado): o arquivo volta limpo e a campanha começa no mapa
func _fim_tuto() -> void:
	if trocando or jogo == null or fase != "tutorial": return
	Som.cala(); jogo.pausado = true; ctl.ativo = false; _troca(func(): _fecha_jogo(); Dados.nova(Dados.vaga); praca = true; mostra("mapa"))
func _acabou(como: String, s: bool, m: int) -> void:
	if fase == "tutorial":
		if como == "morreu": jogo.renasce()
		else: _fim_tuto()
		return
	if como == "morreu":
		Dados.jog.vidas -= 1
		if Dados.jog.vidas <= 0:
			Dados.jog.vidas = 5; Dados.jog.moedas = int(Dados.jog.moedas) / 2; Dados.jog.poder = ""; Dados.jog.reserva = Dados.jog.reserva if Loja.tem("reserva") else ""; Dados.jog.reserva2 = Dados.jog.reserva2 if Loja.tem("reserva") else ""; Dados.jog.normal = false; Dados.jog.coracoes = Loja.coracoes(); Dados.jog.marco = {}; Dados.salva()
			_troca_espera(_inicia.bind(fase) if robo else _continua)
		else: jogo.renasce(); jogo.guarda()
	else:
		var nova: bool = jogo.get_meta("nova", not Dados.jog.feitas.has(fase)); var ch: String = "pos_" + str(jogo.f.info.get("chefe", ""))
		Dados.jog.onde = fase; novas = jogo.get_meta("novas", []) + Dados.conclui(fase, s, m); Conquistas.confere(Dados.jog)
		if fase.ends_with("-10") and jogo.danos == 0 and jogo.mortes == 0: Conquistas.maior("limpo", 1)
		if fase == "9-10": pos_final = false; _so_cena("final", "creditos")
		elif fase == "10-8": pos_final = true; _so_cena("final_v", "creditos")
		elif nova and fase.ends_with("-10") and Cena.tem(ch): _so_cena(ch, "viagem:" + fase.split("-")[0])
		else: _troca_espera(func(): _fecha_jogo(); mostra("mapa"))
## vidas zeradas: tela de continue e, se desistir, game over
func _continua() -> void:
	_fecha_jogo()
	if atual: atual.queue_free()
	var c := Continua.new(); c.fase = "fase " + fase; atual = c; nome = "continua"; telas.add_child(c); ctl.ativo = false; Som.sala(false); Som.abaixa(1.0); Som.musica("emocao")
	c.volta.connect(func(): _troca(_inicia.bind(fase))); c.mapa.connect(vai.bind("mapa")); c.menu.connect(vai.bind("menu_principal"))
func _depois(dep: String) -> void:
	_tira_cena()
	if dep.begins_with("viagem:"): _viagem(int(dep.substr(7)))
	else: mostra(dep)
func _so_cena(id: String, dep: String) -> void: _troca_espera(func(): _tira_cena(); _fecha_jogo(); nome = "cena"; _cena(id, func(): _troca(_depois.bind(dep))))
func _fecha_jogo() -> void: if jogo: jogo.queue_free(); jogo = null; ctl.ativo = false
func _pausa(sim: bool) -> void:
	if jogo == null or trocando or filmezinho or sim and jogo.estado == "venceu": return # a comemoração não pausa: sair no meio perderia a vitória
	Som.abaixa(.35 if sim else 1.0); jogo.pausado = sim; ctl.ativo = not sim; if pausa: pausa.queue_free(); pausa = null
	if sim: pausa = load("res://cenas/ui/pausa.tscn").instantiate(); pausa.fase = fase; pausa.escolheu.connect(_op_pausa); telas.add_child(pausa); Som.toca("clique")
## sair da pausa caído não livra da vida perdida
func _vida_devida() -> void:
	if jogo == null or jogo.estado != "morto" or fase == "tutorial": return
	jogo.cor = Loja.coracoes(); Dados.jog.vidas -= 1
	if Dados.jog.vidas <= 0: Dados.jog.vidas = 5; Dados.jog.moedas = int(Dados.jog.moedas) / 2; jogo.marco = -1
func _op_pausa(o: String) -> void:
	if jogo == null: return
	if o in ["recomecar", "mapa", "sair"]: _vida_devida()
	match o:
		"continuar": _pausa(false)
		"recomecar" when fase == "tutorial": _pausa(false); Dados.nova(Dados.vaga); _troca(_inicia.bind(fase))
		"recomecar": _pausa(false); jogo.pausado = true; Dados.jog.marco = {}; Dados.jog.poder = ""; _troca(_inicia.bind(fase))
		"opcoes": _pausa(false); jogo.pausado = true; ctl.ativo = false; de_pausa = true; mostra("opcoes")
		"mapa" when fase == "tutorial": _pausa(false); _fim_tuto()
		"mapa": Dados.jog.marco = {}; Dados.jog.onde = fase; Dados.jog.poder = jogo.poder_salvo(); Dados.salva(); _pausa(false); jogo.pausado = true; ctl.ativo = false; _troca(func(): _fecha_jogo(); mostra("mapa"))
		"sair": jogo.guarda(); _pausa(false); jogo.pausado = true; ctl.ativo = false; _troca(func(): _fecha_jogo(); mostra("menu_principal"))
func _notification(o: int) -> void:
	match o:
		NOTIFICATION_WM_CLOSE_REQUEST: _salva_sai(); get_tree().quit()
		NOTIFICATION_APPLICATION_FOCUS_OUT: if ctl: ctl.solta()
		NOTIFICATION_APPLICATION_PAUSED:
			_salva_sai(); ctl.solta()
			if jogo and pausa == null and not de_pausa: _pausa(true)
		NOTIFICATION_WM_GO_BACK_REQUEST:
			if jogo and not de_pausa and filmezinho == null: _pausa(pausa == null)
			elif nome == "tela_titulo": get_tree().quit()
			else: var e := InputEventAction.new(); e.action = "ui_cancel"; e.pressed = true; Input.parse_input_event(e)
func _input(e: InputEvent) -> void:
	Controle.ouve(e)
	if jogo and fase == "tutorial" and pausa == null and not de_pausa and not trocando and jogo.estado == "joga":
		var sim: bool = e is InputEventKey and e.pressed and not e.echo and e.keycode == KEY_T or e is InputEventJoypadButton and e.pressed and e.button_index == JOY_BUTTON_BACK or (e is InputEventScreenTouch or e is InputEventMouseButton and e.button_index == 1) and e.pressed and jogo._bt_tuto().grow(6).has_point(e.position)
		if sim: get_viewport().set_input_as_handled(); Som.toca("confirma"); _fim_tuto()
func _salva_sai() -> void:
	if nome == "mapa" and Dados.vaga >= 0: Dados.salva()
	if jogo == null or Dados.vaga < 0: return
	if jogo.estado == "joga": jogo.guarda()
	elif jogo.estado == "venceu" and fase != "tutorial" and not jogo.has_meta("nova"): # fechou o jogo comemorando: a vitória já conta
		jogo.set_meta("nova", not Dados.jog.feitas.has(fase)); Dados.jog.onde = fase; jogo.set_meta("novas", Dados.conclui(fase, jogo.seg, jogo.pego))
func _physics_process(_d: float) -> void:
	q += 1; ctl.tela = get_viewport().get_visible_rect().size
	if jogo:
		if robo: robo.passo()
		else: jogo.ctl = ctl.le() if ctl.ativo and not trocando else Robo.N.duplicate(); jogo.trocar = jogo.trocar or ctl.trocou
		ctl.tem_s = jogo.r.rasteira; ctl.tem_e = jogo.r.poder != "rickanjo"; ctl.pode_e = jogo.r.esp_t == 0 and not jogo.r.esp_fim; ctl.pode_s = jogo.r.pode_ras(); ctl.ult = jogo.ctl; ctl.trocou = false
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

func _testar() -> void:
	set_physics_process(false); var ids: PackedStringArray = arg.testar.split(","); var ok := 0
	for id in ids:
		var t0 := Time.get_ticks_msec(); Dados.nova(-1, false); Dados.jog.poder = arg.get("poder", ""); var g = Jogo.new(); g.mudo = true; g.monta(id); var fim := [""]; g.acabou.connect(func(c, s, m): fim[0] = c + ("+segredo" if s else "") + " joias=%d" % m)
		var rb := Robo.new(g, int(arg.get("sem", "1"))); var n := 0; var lim := int(arg.get("lim", "14400")); var hist := []
		while n < lim:
			n += 1; rb.passo(); g.passo()
			if arg.has("log") and n % int(arg.log) == 0: print(n, " chefe=%s " % [[g.chefe.id, g.chefe.golpe, g.chefe.hp, g.chefe.inv, int(g.chefe.x / 48), g.chefe.morre] if g.chefe else ""], " x=%.1f y=%.1f vx=%.0f vy=%.0f %s chao=%s ctl=%s par=%d" % [g.r.x / 48, g.r.y / 48, g.r.vx, g.r.vy, g.r.poder, g.r.chao, g.ctl, rb.parado])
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

## --checa 1: compila todos os scripts e diz quais falham
func _checa() -> void:
	var n := 0; var ruim := 0
	for d in ["res://src/", "res://src/ui/"]:
		for a in DirAccess.get_files_at(d):
			if a.ends_with(".gd"): n += 1; var s = load(d + a); if s == null or not s.can_instantiate(): ruim += 1; print("RUIM ", d + a)
	print("SCRIPTS ", n, " ruins ", ruim); get_tree().quit()
