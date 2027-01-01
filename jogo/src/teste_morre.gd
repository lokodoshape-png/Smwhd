extends Node
## --morre capa:espinho,gigante:magma...: fotografa a derrota de cada forma em 4 momentos -> /tmp/mo_<n>_<k>.jpg
func _ready() -> void:
	var p := get_parent(); await get_tree().create_timer(.3).timeout; var n := 0
	for s in str(p.arg.morre).split(","):
		var z := s.split(":"); Dados.nova(-1, false); p._inicia("1-1"); await get_tree().create_timer(.5).timeout; var g = p.jogo; g.inim.clear(); g.titulo = 0; g.r.poder = z[0]; g.r.inv = 0; g.cor = 1; g.morre(z[1]); g.causa = z[1]; var k := 0
		while k < 4:
			if g.et >= [8, 15, 30, 130][k]: await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().get_region(Rect2i(0, 120, 560, 400)).save_jpg("/tmp/mo_%d_%d.jpg" % [n, k], .92); k += 1
			if p.jogo != g or not is_instance_valid(g): break
			await get_tree().process_frame
		n += 1
	print("MORRE fim ", n); get_tree().quit()
