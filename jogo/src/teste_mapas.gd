extends Node
## --mapasteste 1 --saidaf pasta: fotografa os 11 mapas inteiros com moradores e efeitos
func _ready() -> void:
	var p := get_parent(); await get_tree().create_timer(.4).timeout; var m = p.atual; var d: String = p.arg.get("pasta", "/tmp")
	for z in range(1, 11): for k in range(1, 15): Dados.jog.abertas["%d-%d" % [z, k]] = true; Dados.jog.feitas["%d-%d" % [z, k]] = true
	for w in range(1, 12):
		m.mundo = -1; m._mundo(w - 1); m.troca_t = -1; m.passa_t = -1; var im: Image; var S: Vector2 = m.size
		for k in 4:
			m.foco = [Vector2([.05, .95][k % 2] * 2048, [.05, .95][k / 2] * 1152) * m.E]; m.foco_t = -9.0; m.solta = 0
			for q in 40: m._vive(1.0 / 30)
			for q in 50: await get_tree().process_frame
			await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_jpg("%s/m%d_%d.jpg" % [d, w, k], .9)
	print("MAPAS ok"); get_tree().quit()
