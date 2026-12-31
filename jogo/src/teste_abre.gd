extends Node
## a abertura pula com Start, Enter, botão do controle e dois toques; inteira, cai no título
func _ready() -> void:
	var pr = get_parent(); var ok := 0; var mal := 0
	for k in 5:
		await _livre(pr); if Som.mus.playing: Som.mus.seek(0)
		pr._abertura(); await get_tree().create_timer(1.0).timeout; var ev: InputEvent
		if k == 0: ev = InputEventJoypadButton.new(); ev.button_index = JOY_BUTTON_START; ev.pressed = true
		elif k == 1: ev = InputEventKey.new(); ev.keycode = KEY_ENTER; ev.pressed = true
		elif k == 2: ev = InputEventJoypadButton.new(); ev.button_index = JOY_BUTTON_X; ev.pressed = true
		elif k == 3: ev = InputEventScreenTouch.new(); ev.position = Vector2(300, 200); ev.pressed = true
		if k < 4: Input.parse_input_event(ev); await get_tree().create_timer(.7).timeout
		if k == 3:
			if pr.nome == "abertura": ok += 1
			else: mal += 1; print("FALHA um toque só não pode pular")
			Input.parse_input_event(ev.duplicate()); await get_tree().create_timer(.7).timeout
		if k == 4: pr.atual.T = 53.8; if Som.mus.stream: Som.mus.seek(53.8)
		if k == 4: await get_tree().create_timer(2.0).timeout
		await _livre(pr)
		print("caso ", k, " ", pr.nome); if pr.nome == "tela_titulo": ok += 1
		else: mal += 1; print("FALHA caso ", k, " ", pr.nome)
	for k in 3: # no fim da abertura, um aperto só leva ao menu
		await _livre(pr); if Som.mus.playing: Som.mus.seek(0)
		pr._abertura(); await get_tree().create_timer(.6).timeout; pr.atual.T = 51.0; if Som.mus.stream: Som.mus.seek(51.0)
		await get_tree().create_timer(.6).timeout; var ev: InputEvent
		if k == 0: ev = InputEventJoypadButton.new(); ev.button_index = JOY_BUTTON_START; ev.pressed = true
		elif k == 1: ev = InputEventKey.new(); ev.keycode = KEY_ENTER; ev.pressed = true
		else: ev = InputEventScreenTouch.new(); ev.position = Vector2(300, 200); ev.pressed = true
		Input.parse_input_event(ev); await get_tree().create_timer(1.6).timeout
		await _livre(pr)
		if pr.nome == "menu_principal": ok += 1
		else: mal += 1; print("FALHA um START só no fim da abertura ", k, " ", pr.nome)
	print("ABRE ok=%d falhas=%d" % [ok, mal]); get_tree().quit()

func _livre(pr) -> void:
	await get_tree().create_timer(.1).timeout
	while pr.trocando: await get_tree().process_frame
