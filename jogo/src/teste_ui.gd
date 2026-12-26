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
func fot(n: String) -> void: if pasta != "": await pr.foto(pasta + "/" + n + ".png")
func foco() -> String: var f := get_viewport().gui_get_focus_owner(); return "" if f == null else String(f.name)
func hash_s(v: int) -> String: return FileAccess.get_file_as_string(Salvos.arq(v)).md5_text()
func _um() -> void:
	for i in 3: Salvos.apaga(i)
	await w(1.2); e(pr.nome == "tela_titulo", "abre na tela de título"); await fot("1_titulo")
	await tecla(KEY_ENTER); await w(1.2); e(pr.nome == "menu_principal", "START pelo teclado leva ao menu"); e(foco() == "novo", "foco inicial em NOVO JOGO"); e(pr.atual.get_node("Painel/Lista/continuar").disabled, "CONTINUAR desligado sem saves"); await fot("2_menu")
	await tecla(KEY_DOWN); e(foco() == "selecionar", "teclado pula a opção desligada"); await tecla(KEY_DOWN); await tecla(KEY_ENTER); await w(); e(pr.nome == "opcoes", "abre OPÇÕES")
	var m0: float = Dados.aj.musica; await tecla(KEY_LEFT); e(is_equal_approx(Dados.aj.musica, m0 - .1), "seta muda o volume da música"); await tecla(KEY_RIGHT); await fot("3_opcoes"); await tecla(KEY_ESCAPE); await w(); e(pr.nome == "menu_principal", "ESC volta ao menu")
	for i in 4: await tecla(KEY_DOWN)
	e(foco() == "novo" or foco() == "creditos", "navegação chega ao fim da lista"); while foco() != "creditos": await tecla(KEY_DOWN)
	await tecla(KEY_ENTER); await w(1.6); e(pr.nome == "creditos", "abre CRÉDITOS"); await fot("4_creditos"); await pad(JOY_BUTTON_B); await w(); e(pr.nome == "menu_principal", "botão B do controle volta")
	# três campanhas, uma por tipo de controle
	await tecla(KEY_ENTER); await w(); e(pr.nome == "selecionar_save" and pr.atual.modo == "novo", "NOVO JOGO pede o arquivo"); await tecla(KEY_ENTER); await w(1); e(pr.nome == "jogo" and Dados.vaga == 0, "teclado cria o SAVE 01"); await _avanca(1, "cabeludo", 7, 1347, 31000.0); await fot("5_jogo")
	await pad(JOY_BUTTON_START); await w(.3); e(pr.pausa != null and pr.jogo.pausado, "START do controle pausa"); await fot("6_pausa"); var q0: int = pr.jogo.q; await w(.4); e(pr.jogo.q == q0, "jogo parado na pausa"); while foco() != "sair": await pad(JOY_BUTTON_DPAD_DOWN)
	await pad(JOY_BUTTON_A); await w(); e(pr.nome == "menu_principal", "SALVAR E SAIR volta ao menu"); e(not pr.atual.get_node("Painel/Lista/continuar").disabled, "CONTINUAR ligado depois de salvar")
	while foco() != "novo": await pad(JOY_BUTTON_DPAD_UP)
	await pad(JOY_BUTTON_A); await w(); e(pr.atual.sel == 1, "NOVO JOGO já aponta o arquivo vazio"); await pad(JOY_BUTTON_A); await w(1); e(pr.nome == "jogo" and Dados.vaga == 1, "controle cria o SAVE 02"); await _avanca(3, "eletrico", 11, 2981, 50609.0); pr._op_pausa("sair"); await w()
	await toca(pr.atual.get_node("Painel/Lista/novo")); await w(); e(pr.nome == "selecionar_save", "toque abre NOVO JOGO"); await toca(pr.atual.get_node("Lista/save3")); await w(1); e(pr.nome == "jogo" and Dados.vaga == 2, "toque cria o SAVE 03"); await _avanca(5, "ninja", 5, 873, 16672.0); pr._op_pausa("sair"); await w()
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
func _dois() -> void:
	var h: Array = JSON.parse_string(FileAccess.get_file_as_string("user://hash.txt")); await w(1); e([hash_s(0), hash_s(1), hash_s(2)] == h, "arquivos iguais depois de fechar e abrir")
	await toca(pr.atual); await w(1.2); e(pr.nome == "menu_principal", "toque na tela funciona como START"); await toca(pr.atual.get_node("Painel/Lista/selecionar")); await w()
	var esp := [[1, "cabeludo", 7, 1347], [3, "eletrico", 11, 2981], [5, "ninja", 5, 873]]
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
	Dados.nova(2); pr._troca(pr._inicia.bind("teste")); await w(1); var g2: Jogo = pr.jogo; g2.pego = 5; g2.r.x = g2.f.saida.x; g2.r.y = g2.f.saida.y; await w(5.0); e(pr.nome == "selecionar_save" and Salvos.le(2).feitas.has("teste") and int(Salvos.le(2).joias.teste) == 5 and Salvos.porcento(Salvos.le(2)) == 83, "concluir a fase salva o progresso (83%)")
	Dados.continua(2); Dados.jog.vidas = 1; Dados.jog.marco = {"fase": "teste", "i": 4, "pego": 0}; pr._troca(pr._inicia.bind("teste")); await w(1); pr.jogo.cor = 0; pr.jogo.morre("teste"); await w(3.4); e(pr.nome == "jogo" and Dados.jog.vidas == 5 and pr.jogo.marco == -1, "sem vidas, a fase recomeça")
	print("PARTE2 ok=%d falhas=%d" % [ok, ruim]); get_tree().quit()
