extends Node
## a abertura pula com Start, Enter, botão do controle e dois toques; inteira, cai no título
func _ready() -> void:
	var pr = get_parent(); var ok := 0; var mal := 0
	for k in 5:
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
		if pr.nome == "tela_titulo": ok += 1
		else: mal += 1; print("FALHA caso ", k, " ", pr.nome)
	print("ABRE ok=%d falhas=%d" % [ok, mal]); get_tree().quit()
