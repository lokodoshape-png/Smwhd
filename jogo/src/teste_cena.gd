extends Node
## --cenas fase:x:y,... : fotografa pedaços de fases, com tudo animado e o Riky fora do caminho
func _ready() -> void:
	var p := get_parent(); p.set_physics_process(false); var n := 0; await get_tree().create_timer(.2).timeout
	for s in str(p.arg.cenas).split(","):
		var q := s.split(":"); Dados.nova(-1, false); if p.jogo: p.jogo.queue_free()
		p._inicia(q[0]); await get_tree().process_frame; var j: Jogo = p.jogo; j.titulo = 0; j.licoes = []; j.aviso_t = 0
		var o := Vector2(float(q[1]) * 48 + 24, float(q[2]) * 48); j.r.x = o.x; j.r.y = o.y - 200; j.r.inv = 9
		for i in int(p.arg.get("quadros", "110")): j.r.x = o.x - 330; j.r.y = o.y - 190; j.r.vy = 0; j.r.vx = 0; j.r.inv = 9; j.r.voo = 0; j.estado = "joga"; j.ctl = {"d": 0, "p": false, "c": false, "b": false, "u": false}; j.passo(); j.cam = Vector2(clampf(o.x - j.tela.x * .5, 0, j.f.larg * 48 - j.tela.x), clampf(o.y - j.tela.y * .55, 0, maxf(0, j.f.alt * 48 - j.tela.y - 48))); j.cam_a = j.cam
		j.queue_redraw(); for z in 3: await get_tree().process_frame
		await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("/tmp/cn_%02d.png" % n); n += 1
	get_tree().quit()
