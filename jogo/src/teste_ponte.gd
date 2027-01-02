extends Node
## --ponteteste 1: acende as lâmpadas das fases que têm ponte de raio e fotografa a ponte dentro da fase
func _ready() -> void:
	var p := get_parent(); p.set_physics_process(false); await get_tree().create_timer(.3).timeout; var n := 0
	for w in range(1, 11):
		for m in range(1, 15):
			var id := "%d-%d" % [w, m]
			if not FileAccess.file_exists("res://fases/%s.txt" % id) or n > 7: continue
			if false: continue
			Dados.nova(-1, false)
			if p.jogo: p.jogo.queue_free(); p.jogo = null
			p._inicia(id); await get_tree().process_frame; var j: Jogo = p.jogo; j.titulo = 0; j.licoes = []; j.set_physics_process(false); j.set_process(false); j.estado = "joga"
			if j.f.luzes.is_empty(): continue
			var l: Dictionary = j.f.luzes[0]; j.reage(l.x, l.y, "eletrico"); j.clarao = 0; var c := Vector2(l.c[l.c.size() / 2][0] * 48 + 24, l.c[l.c.size() / 2][1] * 48); j.q += 60; j.fx = []
			for z in 2:
				j.q += 7; j.cam = Vector2(clampf(c.x - j.tela.x * .5, 0, maxf(0, j.f.larg * 48 - j.tela.x)), clampf(c.y - j.tela.y * .5, 0, maxf(0, j.f.alt * 48 - j.tela.y))); j.cam_a = j.cam; j.aviso_t = 0; j.queue_redraw(); await get_tree().process_frame; await RenderingServer.frame_post_draw
				get_viewport().get_texture().get_image().save_jpg("/tmp/po_%s_%d.jpg" % [id, z], .9)
			n += 1; print("PONTE ", id)
	print("PONTES ", n); get_tree().quit()
