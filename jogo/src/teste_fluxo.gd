extends Node
## --fluxo 1: entra e sai de telas, mapas e fases muitas vezes e mede memória, objetos e tempo de cada quadro.
## Também confere os casos de borda de salvar, pausar e fechar o jogo na hora errada.
var pr; var ok := 0; var ruim := 0
func e(c: bool, n: String) -> void: print("FLUXO ", "ok    " if c else "FALHA ", n); ok += 1 if c else 0; ruim += 0 if c else 1
func q(n: int) -> void: for i in n: await get_tree().process_frame
func livre() -> void:
	await q(2); while pr.trocando: await q(1)
	await q(2)
func mem() -> Array: return [int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT)), int(Performance.get_monitor(Performance.OBJECT_COUNT)), int(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT)), OS.get_static_memory_usage() / 1048576.0]
func mede(nome: String, n := 40) -> void:
	await q(12); var dc := 0.0; var s := 0; var pior := 0
	for i in n: # do começo do quadro até entregar o desenho à placa: é o trabalho do jogo, sem contar a placa de vídeo
		await get_tree().process_frame; var a := Time.get_ticks_usec(); await RenderingServer.frame_pre_draw; var u := Time.get_ticks_usec() - a; s += u; pior = maxi(pior, u); dc += Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
	print("TEMPO %s media=%.2f ms pior=%.2f ms desenhos=%d video=%.0f MB" % [nome, s / 1000.0 / n, pior / 1000.0, dc / n, Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0])
func abre(id: String) -> Jogo: Dados.jog.marco = {}; pr._troca(pr._inicia.bind(id)); await livre(); return pr.jogo
func _ready() -> void:
	pr = get_parent(); await q(20); Dados.nova(2); for w in range(1, 10): for n in range(1, 15): Dados.jog.abertas["%d-%d" % [w, n]] = true
	for n in range(1, 9): Dados.jog.abertas["10-%d" % n] = true
	if pr.arg.fluxo == "tempo": await tempo()
	elif pr.arg.fluxo == "mem": await memoria()
	else: await borda()
	print("FLUXO ok=%d falhas=%d" % [ok, ruim]); get_tree().quit()
func tempo() -> void:
	pr.vai("mapa"); await livre()
	for w in 11: pr.atual._mundo(w); await mede("mapa %d" % (w + 1))
	for id in ["1-1", "2-4", "3-7", "4-8", "5-9", "6-3", "7-11", "8-6", "9-9", "10-4"]:
		var g: Jogo = await abre(id); var rb := Robo.new(g, 1); pr.robo = null; g.r.inv = 99999; g.r.x = 60 * 48; g.r.y = g.f.chao(g.r.x, 0, g.f.alt); await mede("fase " + id)
func memoria() -> void:
	var m0 := []
	for v in 12:
		for w in [0, 4, 8, 10]: pr.vai("mapa"); await livre(); pr.atual._mundo(w); await q(6)
		for id in ["1-1", "4-10", "7-3"]: await abre(id); await q(25)
		pr._fecha_jogo(); pr.vai("menu_principal"); await livre(); await q(5); var a := mem(); print("MEMORIA volta %d nós=%d objetos=%d órfãos=%d mem=%.1f MB" % [v + 1, a[0], a[1], a[2], a[3]])
		if v == 4: m0 = a
		if v == 11: e(a[0] == m0[0], "nenhum nó sobrando depois de 84 trocas de tela (%d → %d)" % [m0[0], a[0]]); e(a[2] == 0, "nenhum nó órfão"); e(a[3] - m0[3] < 8, "memória estável (%.1f → %.1f MB)" % [m0[3], a[3]]); e(a[1] - m0[1] < 60, "objetos estáveis (%d → %d)" % [m0[1], a[1]])
func borda() -> void:
	# caído e pausando
	Dados.jog.vidas = 4; var g: Jogo = await abre("1-1"); g.morre("teste"); await q(20); pr._pausa(true); await q(3); pr._op_pausa("sair"); await livre(); e(int(Dados.jog.vidas) == 3 and pr.nome == "menu_principal", "sair pela pausa depois de cair custa a vida")
	Dados.jog.vidas = 1; g = await abre("1-1"); g.morre("teste"); await q(20); pr._pausa(true); await q(3); pr._op_pausa("recomecar"); await livre(); e(int(Dados.jog.vidas) == 5 and pr.jogo != null and pr.jogo.cor == 3, "recomeçar caído na última vida volta com 5 vidas e corações cheios")
	pr._pausa(true); await q(2); pr._op_pausa("sair"); await livre()
	# comemorando
	Dados.jog.feitas.erase("1-2"); Dados.jog.abertas.erase("1-3"); Dados.salva(); g = await abre("1-2"); g.pego = 3; g.vence(false); await q(15); pr._pausa(true); e(pr.pausa == null and not g.pausado, "a comemoração não pausa"); pr._notification(NOTIFICATION_APPLICATION_PAUSED); e(Salvos.le(2).feitas.has("1-2") and int(Salvos.le(2).joias["1-2"]) == 3, "fechar o jogo durante a comemoração guarda a vitória")
	var n := 0; while pr.nome != "mapa" and n < 900: n += 1; await q(1)
	e(pr.nome == "mapa" and Dados.jog.abertas.has("1-3"), "e a fase segue até o mapa normalmente")
	# recomeçar e abrir a pausa várias vezes em sequência
	for k in 12: await abre("1-4"); pr._pausa(true); pr._pausa(false); pr._pausa(true); pr._op_pausa("recomecar"); pr._pausa(true); pr._op_pausa("continuar")
	await livre(); await livre(); e(pr.jogo != null and pr.pausa == null and not pr.jogo.pausado and pr.get_children().filter(func(c): return c is Jogo and not c.is_queued_for_deletion()).size() == 1, "pausar e recomeçar em sequência não trava nem duplica a fase")
	# toque preso
	var t := InputEventScreenTouch.new(); t.index = 0; t.pressed = true; t.position = pr.ctl._botoes().dir[0] + Vector2(60, 0); pr.ctl._input(t); var antes: int = pr.ctl.le().d; pr._notification(NOTIFICATION_APPLICATION_FOCUS_OUT); e(antes == 1 and pr.ctl.le().d == 0, "sair do app com o dedo no direcional não deixa o Riky andando sozinho")
	# voltar do Android em cada tela
	for nm in ["opcoes", "creditos", "galeria", "conquistas", "selecionar_save"]: pr._fecha_jogo(); pr.vai(nm); await livre(); pr._notification(NOTIFICATION_WM_GO_BACK_REQUEST); await q(4); await livre(); e(pr.nome == "menu_principal", "botão voltar do celular sai de " + nm)
	# morrer no meio do golpe, com cada forma, e renascer inteiro
	g = await abre("1-2"); var bem := true
	for p in ["", "cabeludo", "capa", "eletrico", "gelo", "blindado", "ninja", "submarino", "mineiro", "mini", "gigante", "nuvem"]:
		if p != "": g.veste(p)
		await q(3); g.r.giro = 16; g.r.soco = 12; g.r.bunda = 5; g.morre("teste"); g.renasce(); await q(2); bem = bem and g.estado == "joga" and g.r.giro == 0 and g.r.soco == 0 and g.r.bunda == 0 and g.r.poder == "" and g.cor == Loja.coracoes()
	e(bem, "morrer no meio do golpe em cada forma renasce limpo")
	# ajustes estragados
	var a := FileAccess.open("user://ajustes.json", FileAccess.WRITE); a.store_string("{\"musica\": \"alto\", \"filtro\": null, \"efeitos\": 0.5, \"lixo\": 3}"); a.close(); Dados._le_aj(); e(Dados.aj.musica is float and Dados.aj.filtro != null and is_equal_approx(Dados.aj.efeitos, .5) and not Dados.aj.has("lixo"), "ajustes estragados não derrubam o jogo")
