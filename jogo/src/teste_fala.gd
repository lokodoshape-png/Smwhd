extends Node
## --falateste 1: as conversas dos castelos e da história andam sozinhas, sem apertar nada
func _ready() -> void:
	var p := get_parent(); await get_tree().create_timer(.3).timeout; var H: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://fases/historia.json")); var ok := 0; var ruim := 0; Engine.time_scale = 6.0
	for k in H:
		if not H[k] is Array or H[k].filter(func(a): return a is Array and a.size() and a[0] == "fala").is_empty(): continue
		var c := Cena.new(); var alvo: Array = H[k]; c.passos = alvo; if "id" in c: c.id = k
		add_child(c); var t := 0.0; var u := -9; var parado := 0.0
		while is_instance_valid(c) and c.i < alvo.size() - 1 and t < 400 and parado < 25: await get_tree().process_frame; var d := get_process_delta_time(); t += d; if is_instance_valid(c): parado = parado + d if c.i == u else 0.0; u = c.i
		if parado < 25 and t < 400: ok += 1
		else: ruim += 1; print("FALA parou em ", k, " passo ", u, " ", alvo[u])
		if is_instance_valid(c): c.queue_free()
	print("FALA ok=%d falhas=%d" % [ok, ruim]); get_tree().quit()
