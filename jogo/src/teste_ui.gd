extends Node
## Teste de ponta a ponta das telas e dos saves, com teclado, controle e toque simulados.
## Uso: godot -- --uiteste 1 (cria e modifica) e depois --uiteste 2 (reabre e confere).
var pr; var ok := 0; var ruim := 0; var pasta := ""
func _ready() -> void:
	pr = get_parent(); process_mode = PROCESS_MODE_ALWAYS; pasta = pr.arg.get("fotos", "")
	if pr.arg.uiteste == "1": _um()
	else: _dois()
func e(c: bool, n: String) -> void: print(("ok   " if c else "FALHA ") + n); ok += 1 if c else 0; ruim += 0 if c else 1
func w(s := .75) -> void: await get_tree().create_timer(s).timeout
func tecla(k: int) -> void:
	for p in [true, false]: var v := InputEventKey.new(); v.keycode = k; v.physical_keycode = k; v.pressed = p; Input.parse_input_event(v); await get_tree().process_frame; await get_tree().process_frame
	await w(.12)
func pad(b: int) -> void:
	for p in [true, false]: var v := InputEventJoypadButton.new(); v.button_index = b; v.pressed = p; v.pressure = 1.0 if p else 0.0; Input.parse_input_event(v); await get_tree().process_frame; await get_tree().process_frame
	await w(.12)
func toca(c: Control, desl := Vector2(INF, 0)) -> void:
	var g := c.get_global_rect(); var p := g.get_center() if desl.x == INF else g.position + desl; p = get_viewport().get_final_transform() * p
	for a in [true, false]: var v := InputEventScreenTouch.new(); v.index = 0; v.position = p; v.pressed = a; Input.parse_input_event(v); await get_tree().process_frame; await get_tree().process_frame
	await w(.12)
func toca_em(q: Vector2) -> void:
	var p := get_viewport().get_final_transform() * q
	for a in [true, false]: var v := InputEventScreenTouch.new(); v.index = 0; v.position = p; v.pressed = a; Input.parse_input_event(v); await get_tree().process_frame; await get_tree().process_frame
	await w(.12)
func fot(n: String) -> void: if pasta != "": await pr.foto(pasta + "/" + n + ".png")
func foco() -> String: var f := get_viewport().gui_get_focus_owner(); return "" if f == null else String(f.name)
func hash_s(v: int) -> String: return FileAccess.get_file_as_string(Salvos.arq(v)).md5_text()
## a abertura toca antes do mapa: avança uma fala e pula
var viu := 0
func _pulac() -> void:
	await w(1.4); e(pr.nome == "cena", "novo jogo começa pela abertura"); viu += 1
	if viu == 1: await fot("abertura"); await tecla(KEY_ENTER); await w(.2); await tecla(KEY_ENTER); await w(.3); e(pr.filmezinho != null and pr.filmezinho.i > 0, "Enter avança a cena")
	if viu == 2: await pad(JOY_BUTTON_START)
	elif viu == 3: await toca_em(pr.filmezinho._bt().get_center())
	else: await tecla(KEY_ESCAPE)
	await w(1.4); e(pr.filmezinho == null, "a cena fecha")
	e(pr.fase == "tutorial" and pr.jogo != null, "todo jogo novo abre o tutorial")
	if viu == 1: await w(1.6); await fot("tutorial"); await tecla(KEY_T)
	elif viu == 2: await pad(JOY_BUTTON_BACK)
	elif viu == 3: await toca_em(pr.jogo._bt_tuto().get_center())
	else: pr._pausa(true); await w(.3); await toca(pr.pausa.get_node("Painel/Lista/mapa"))
	await w(1.0); e(pr.jogo == null and Dados.jog.poder == "" and Dados.jog.moedas == 0, "pular o tutorial começa a campanha limpa")
func _um() -> void:
	for i in 3: Salvos.apaga(i)
	await w(1.2); e(pr.nome == "tela_titulo", "abre na tela de título"); await fot("1_titulo")
	await tecla(KEY_ENTER); await w(1.2); e(pr.nome == "menu_principal", "START pelo teclado leva ao menu"); e(foco() == "novo", "foco inicial em NOVO JOGO"); e(pr.atual.get_node("Painel/Lista/continuar").disabled, "CONTINUAR desligado sem saves"); await fot("2_menu")
	await tecla(KEY_DOWN); e(foco() == "selecionar", "teclado pula a opção desligada"); await tecla(KEY_DOWN); await tecla(KEY_ENTER); await w(); e(pr.nome == "opcoes", "abre OPÇÕES")
	e(int(Dados.aj.filtro) == 1, "CRT já vem ligado"); await tecla(KEY_LEFT); e(int(Dados.aj.filtro) == 0, "filtro de imagem desliga"); await tecla(KEY_RIGHT); e(int(Dados.aj.filtro) == 1, "filtro de imagem troca"); await w(.2); e(pr.filtro.visible, "filtro aparece na tela"); await tecla(KEY_LEFT); await tecla(KEY_DOWN); await tecla(KEY_DOWN); var m0: float = Dados.aj.musica; await tecla(KEY_LEFT); e(is_equal_approx(Dados.aj.musica, m0 - .1), "seta muda o volume da música"); await tecla(KEY_RIGHT); await fot("3_opcoes"); await tecla(KEY_ESCAPE); await w(); e(pr.nome == "menu_principal", "ESC volta ao menu")
	for i in 5: await tecla(KEY_DOWN)
	e(foco() == "novo" or foco() == "creditos", "navegação chega ao fim da lista"); while foco() != "creditos": await tecla(KEY_DOWN)
	await tecla(KEY_ENTER); await w(1.6); e(pr.nome == "creditos", "abre CRÉDITOS"); await fot("4_creditos"); await pad(JOY_BUTTON_B); await w(); e(pr.nome == "menu_principal", "botão B do controle volta")
	while foco() != "galeria": await tecla(KEY_DOWN)
	await tecla(KEY_ENTER); await w(1.0); e(pr.nome == "galeria", "abre a GALERIA"); await tecla(KEY_RIGHT)
	for z in 9: if pr.atual._s() != "historia": await tecla(KEY_DOWN)
	await w(.2); e(pr.atual._s() == "historia", "troca de seção na galeria"); await tecla(KEY_ENTER); await w(1.0); e(pr.nome == "cena" and pr.filmezinho != null, "capítulo da história toca"); await tecla(KEY_ESCAPE); await w(1.0); e(pr.nome == "galeria", "pular volta para a galeria"); await pad(JOY_BUTTON_B); await w(1.0); e(pr.nome == "menu_principal", "controle sai da galeria")
	while foco() != "novo": await pad(JOY_BUTTON_DPAD_DOWN if foco() != "creditos" else JOY_BUTTON_DPAD_UP)
	# três campanhas, uma por tipo de controle
	await tecla(KEY_ENTER); await w(); e(pr.nome == "selecionar_save" and pr.atual.modo == "novo", "NOVO JOGO pede o arquivo"); await tecla(KEY_ENTER); await _pulac(); e(pr.nome == "mapa" and Dados.vaga == 0, "teclado cria o SAVE 01 e abre o mapa"); await _mapa(); await _vai(4); await _avanca(0, "cabeludo", 7, 1347, 31000.0); await fot("5_jogo")
	await pad(JOY_BUTTON_START); await w(.3); e(pr.pausa != null and pr.jogo.pausado, "START do controle pausa"); await fot("6_pausa"); var q0: int = pr.jogo.q; await w(.4); e(pr.jogo.q == q0, "jogo parado na pausa"); while foco() != "sair": await pad(JOY_BUTTON_DPAD_DOWN)
	await pad(JOY_BUTTON_A); await w(); e(pr.nome == "menu_principal", "SALVAR E SAIR volta ao menu"); e(not pr.atual.get_node("Painel/Lista/continuar").disabled, "CONTINUAR ligado depois de salvar")
	while foco() != "novo": await pad(JOY_BUTTON_DPAD_UP)
	await pad(JOY_BUTTON_A); await w(); e(pr.atual.sel == 1, "NOVO JOGO já aponta o arquivo vazio"); await pad(JOY_BUTTON_A); await _pulac(); e(pr.nome == "mapa" and Dados.vaga == 1, "controle cria o SAVE 02"); await _vai(6); await _avanca(1, "eletrico", 11, 2981, 50609.0); pr._op_pausa("sair"); await w()
	await toca(pr.atual.get_node("Painel/Lista/novo")); await w(); e(pr.nome == "selecionar_save", "toque abre NOVO JOGO"); await toca(pr.atual.get_node("Lista/save3")); await _pulac(); e(pr.nome == "mapa" and Dados.vaga == 2, "toque cria o SAVE 03"); await _vai(8); await _avanca(1, "ninja", 5, 873, 16672.0); pr._op_pausa("sair"); await w()
	var h := [hash_s(0), hash_s(1), hash_s(2)]; e(h[0] != h[1] and h[1] != h[2], "três arquivos com estados diferentes")
	# sobrescrever e cancelar
	await toca(pr.atual.get_node("Painel/Lista/novo")); await w(); await fot("7_saves"); await toca(pr.atual.get_node("Lista/save2")); e(pr.janela == null, "primeiro toque só seleciona"); await toca(pr.atual.get_node("Lista/save2")); await w(.4); e(pr.janela != null, "arquivo ocupado pede confirmação"); e(foco() == "nao", "foco começa em CANCELAR"); await fot("8_confirma")
	await tecla(KEY_ENTER); await w(.3); e(pr.janela == null and hash_s(1) == h[1], "CANCELAR mantém o progresso"); await tecla(KEY_ENTER); await w(.3); await tecla(KEY_ESCAPE); await w(.3); e(pr.janela == null and hash_s(1) == h[1] and pr.nome == "selecionar_save", "ESC na janela também cancela")
	await tecla(KEY_C); e(pr.atual.get_node("Aviso").text.begins_with("Não há") and [hash_s(0), hash_s(1), hash_s(2)] == h, "copiar sem espaço não altera nada")
	print("PARTE1 ok=%d falhas=%d" % [ok, ruim]); FileAccess.open("user://hash.txt", FileAccess.WRITE).store_string(JSON.stringify(h)); get_tree().quit()
## avança a campanha até um ponto de retorno usando as regras do jogo
func _avanca(b: int, pod: String, vid: int, moe: int, tmp: float) -> void:
	var g: Jogo = pr.jogo; g.veste(pod); Dados.jog.vidas = vid; Dados.jog.moedas = moe; Dados.jog.tempo = tmp; g.pego = b & 7
	var p: Vector2 = g.f.bandeiras[b]; g.r.x = p.x; g.r.y = p.y; g.r.vx = 0; g.inim.clear(); e(g.transf > 0 or not Dados.meta.has(pod + "_transf"), "transformação pausa a ação"); await w(1.1); e(g.marco == b and Salvos.le(Dados.vaga).marco.i == b, "ponto de retorno %d salva sozinho" % (b + 1))
## no mapa: bloqueios, painéis, opções e volta
func _mapa() -> void:
	var m = pr.atual; e(m._praca(), "jogo novo entra pela praça dos mundos"); m._mundo(0); await w(1.2); await fot("11_mapa"); e(m.mundo == 0 and m.no == 23, "da praça, chega ao mundo 1 pelo portal"); e(m._caminho(2).is_empty() and not m._aberta(2), "fase bloqueada não deixa passar")
	await tecla(KEY_E); e(m.mundo == 0 and m.av_t > 0, "mundo 2 bloqueado avisa e não abre"); await tecla(KEY_X); e(m.painel == "seg", "X mostra os segredos"); await fot("12_segredos"); await tecla(KEY_ESCAPE); e(m.painel == "" and pr.nome == "mapa", "ESC fecha só o painel"); await pad(JOY_BUTTON_Y); e(m.painel == "col", "Y mostra as joias"); await pad(JOY_BUTTON_B)
	await pad(JOY_BUTTON_START); await w(); e(pr.nome == "opcoes", "START no mapa abre as opções"); await tecla(KEY_ESCAPE); await w(); e(pr.nome == "mapa", "fechar as opções volta ao mapa")
	Dados.jog.abertas["2-1"] = true; m = pr.atual; await toca(m, m._r("c1").get_center()); await w(1.6); e(m.mundo == 1 and Dados.jog.onde == "2-1", "tocar no cartão abre o mundo 2 liberado"); await toca(m, m._r("esq").get_center()); await w(1.6); e(m.mundo == 0, "seta da tela volta ao mundo 1"); Dados.jog.abertas.erase("2-1")
func _vai(n: int) -> void:
	for k in range(2, n + 1): Dados.jog.abertas["1-%d" % k] = true
	var m = pr.atual
	if m._praca(): m._mundo(0); await w(1.2)
	m._vida(); await w(.2)
	if n == 4: # o direcional da tela leva o Riky, e a câmera vai junto
		var p0: Vector2 = m.pos; var fx: Transform2D = get_viewport().get_final_transform(); var lon := 0.0
		var melhor := Vector2.RIGHT; var bom := 0 # o dedo vai para o lado que tem chão livre a partir da 1-1
		for a in 16:
			var o := Vector2.from_angle(a * TAU / 16); var n2 := 0
			while n2 < 12 and m._cabe(p0 + o * (n2 + 1) * 12): n2 += 1
			if n2 > bom: bom = n2; melhor = o
		var v := InputEventScreenTouch.new(); v.pressed = true; m.dir_on = true; v.position = fx * (m._dir_c() + melhor * m._dir_r() * .8); Input.parse_input_event(v); await w(2.0); v = v.duplicate(); v.pressed = false; Input.parse_input_event(v); await w(.2); lon = m.pos.distance_to(p0)
		e(lon > 60, "o direcional da tela leva o Riky (%d)" % lon)
	var gt := 0
	while gt < 14 and not (m.no == n and m.junto): # toca no portal; se ele está fora da tela, toca na beirada na direção dele
		gt += 1; var q: Vector2 = m._p(n) - Vector2(m.cam, m.camy) - Vector2(0, 30); var lim := Rect2(70, 90, m.size.x - 140, m.size.y - 190)
		if lim.has_point(q): await toca(m, q)
		else: m.rota = m._caminho(n)
		await w(.2); while not m.rota.is_empty(): await w(.1)
		await w(.5)
	e(m.no == n, "tocar na 1-%d faz o Riky andar até ela" % n); await toca(m, m._r("jogar").get_center()); await w(1); e(pr.nome == "jogo" and pr.fase == "1-%d" % n, "JOGAR abre a fase 1-%d" % n)
func _dois() -> void:
	var h: Array = JSON.parse_string(FileAccess.get_file_as_string("user://hash.txt")); await w(1); e([hash_s(0), hash_s(1), hash_s(2)] == h, "arquivos iguais depois de fechar e abrir")
	await toca(pr.atual); await w(1.2); e(pr.nome == "menu_principal", "toque na tela funciona como START"); await toca(pr.atual.get_node("Painel/Lista/selecionar")); await w()
	var esp := [[0, "cabeludo", 7, 1347], [1, "eletrico", 11, 2981], [1, "ninja", 5, 873]]
	for i in 3:
		while pr.atual.sel != i: await tecla(KEY_DOWN if pr.atual.sel < i else KEY_UP)
		await tecla(KEY_ENTER); await w(1); var g: Jogo = pr.jogo; var x: Array = esp[i]; e(pr.nome == "jogo" and Dados.vaga == i and g.marco == x[0] and g.r.poder == x[1] and Dados.jog.vidas == x[2] and Dados.jog.moedas >= x[3] and absf(g.r.x - g.f.bandeiras[x[0]].x) < 60 and Dados.jog.desbloq.has(x[1]), "SAVE 0%d recupera ponto, poder, vidas e moedas" % (i + 1))
		pr._op_pausa("sair"); await w(); if i < 2: await toca(pr.atual.get_node("Painel/Lista/selecionar")); await w()
	h = [hash_s(0), hash_s(1), hash_s(2)]
	await toca(pr.atual.get_node("Painel/Lista/continuar")); await w(1); e(Dados.vaga == 2, "CONTINUAR abre o mais recente"); pr._op_pausa("sair"); await w(); h[2] = hash_s(2)
	await toca(pr.atual.get_node("Painel/Lista/selecionar")); await w(); while pr.atual.sel != 1: await tecla(KEY_UP)
	await tecla(KEY_DELETE); await w(.4); e(pr.janela != null, "excluir pede confirmação"); await pad(JOY_BUTTON_B); await w(.3); e(hash_s(1) == h[1], "B cancela a exclusão"); await pad(JOY_BUTTON_Y); await w(.4); await toca(pr.janela.get_node("Painel/sim")); await w(.4); e(Salvos.estado(1) == "vazio" and hash_s(0) == h[0] and hash_s(2) == h[2], "excluir o SAVE 02 não mexe nos outros")
	while pr.atual.sel != 0: await tecla(KEY_UP)
	await pad(JOY_BUTTON_X); await w(.3); e(Salvos.estado(1) == "ok" and Salvos.le(1) == Salvos.le(0) and hash_s(0) == h[0], "copiar o SAVE 01 para o espaço vazio"); await fot("9_copia")
	# corrompidos
	var a := FileAccess.open(Salvos.arq(2), FileAccess.WRITE); a.store_string("{\"vidas\": 3, "); a.close(); e(Salvos.le(2) != null, "arquivo cortado é recuperado pela cópia de segurança"); a = FileAccess.open(Salvos.arq(2) + ".bak", FileAccess.WRITE); a.store_string("lixo"); a.close(); e(Salvos.estado(2) == "ruim", "sem cópia boa, aparece como danificado"); pr.atual.atualiza(); await w(.2); await fot("10_danificado")
	while pr.atual.sel != 2: await tecla(KEY_DOWN)
	await tecla(KEY_ENTER); await w(.3); e(pr.nome == "selecionar_save", "arquivo danificado não fecha o jogo")
	var v = Salvos.valida({"onde": "nao-existe", "vidas": 999, "moedas": "x", "poder": "zzz"}); e(v.vidas == 99 and v.moedas == 0 and v.poder == "" and v.onde == Salvos.lista()[0], "valores inválidos são corrigidos"); e(Salvos.valida({"onde": "teste", "vidas": 3, "versao": 99}) == null, "versão futura não é aberta por engano"); e(Salvos.valida([1]) == null, "formato errado é recusado")
	# fim de fase e fim de vidas
	Dados.nova(2); pr._troca(pr._inicia.bind("1-1")); await w(1); var g2: Jogo = pr.jogo; g2.pego = 5; g2.r.x = g2.f.saida.x; g2.r.y = g2.f.saida.y; await w(5.0); e(pr.nome == "mapa" and Salvos.le(2).feitas.has("1-1") and int(Salvos.le(2).joias["1-1"]) == 5 and Salvos.le(2).abertas.has("1-2") and Salvos.porcento(Salvos.le(2)) >= 1, "concluir a 1-1 salva, volta ao mapa e abre a 1-2"); await fot("13_mapa_depois")
	await w(3.2); var m9 = pr.atual; var q9: Vector2 = m9._p(2) - Vector2(m9.cam, m9.camy) - Vector2(0, 30); print("toque no portal em ", q9, " dentro do direcional: ", m9._no_dir(q9), " tela ", m9.size)
	if Rect2(70, 90, m9.size.x - 140, m9.size.y - 190).has_point(q9) and not m9._no_dir(q9): await toca(m9, q9)
	else: m9.rota = m9._caminho(2) # o portal seguinte ficou fora da tela: segue o caminho da seta
	var es := 0.0; while es < 30 and not (pr.atual.no == 2 and pr.atual.junto): es += .2; await w(.2)
	e(pr.atual.no == 2 and Dados.jog.onde == "1-2", "no mapa, tocar no portal leva o Riky até a 1-2")
	Dados.jog.vidas = 1; Dados.jog.marco = {"fase": "1-4", "i": 1, "pego": 0}; pr._troca(pr._inicia.bind("1-4")); await w(1); pr.jogo.cor = 0; pr.jogo.morre("teste"); await w(5.4); e(pr.nome == "continua" and Salvos.le(2).vidas == 5, "sem vidas, aparece o CONTINUE e o save guarda 5 vidas"); await fot("14_continue"); await tecla(KEY_ENTER); await w(1.2); e(pr.nome == "jogo" and Dados.jog.vidas == 5 and pr.jogo.marco == -1, "CONTINUAR recomeça a fase"); Dados.jog.vidas = 1; pr.jogo.cor = 0; pr.jogo.morre("teste"); await w(5.4); await tecla(KEY_DOWN); await tecla(KEY_ENTER); await w(1.0); e(pr.nome == "continua" and pr.atual.fim, "DESISTIR leva ao GAME OVER"); await fot("15_game_over"); await tecla(KEY_ENTER); await w(1.2); e(pr.nome == "jogo", "TENTAR DE NOVO volta para a fase")
	pr._op_pausa("mapa"); await w(); e(pr.nome == "mapa" and pr.atual.no == 4, "MAPA na pausa volta ao ponto da fase")
	print("PARTE2 ok=%d falhas=%d" % [ok, ruim]); get_tree().quit()
