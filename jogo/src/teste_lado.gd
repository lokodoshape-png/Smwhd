extends Node
## --lado 1 [--so 1-5,2-10]: o Riky entra andando pela esquerda; em toda a espera, o susto, a conversa e no começo de cada golpe o chefe tem de olhar para ele. Fotos em /tmp/la_<fase>.png
func _ready() -> void:
	var p := get_parent(); p.set_physics_process(false); await get_tree().create_timer(.3).timeout; var tot := 0; var ruins := 0
	var L := []; for w in range(1, 10): L.append("%d-5" % w); L.append("%d-10" % w)
	L.append("10-8"); if p.arg.has("so"): L = Array(str(p.arg.so).split(","))
	for id in L:
		Dados.nova(-1, false)
		if p.jogo: p.jogo.queue_free()
		p._inicia(id); await get_tree().process_frame; var j: Jogo = p.jogo; j.titulo = 0; j.licoes = []; j.conversou = true; j.set_physics_process(false); j.set_process(false); j.inim.clear(); j.fila.clear()
		j.r.x = j.arena.x - 700; j.r.y = j.arena_y(); var ruim := {}; var visto := {}; var foto := false
		for i in 2600:
			j.r.inv = 82; j.cor = 3; j.estado = "joga"
			if j.chefe == null or j.chefe.ocupado(): j.r.x = minf(j.r.x + 3.4, j.arena.x + 260); j.r.y = j.arena_y(); j.r.vy = 0; j.r.dir = 1
			else: j.r.x = clampf((j.arena.x + j.arena.y) * .5 + sin(i * .004) * 420, j.arena.x + 40, j.arena.y - 40); j.r.y = j.arena_y(); j.r.vy = 0
			j.ctl = {"d": 0, "p": false, "c": false, "b": false, "u": false}; j._marca(); j.passo(); if j.transf > 0: j.transf = 0
			if p.filmezinho != null: p.filmezinho.queue_free(); p.filmezinho = null
			var b: Chefe = j.chefe; if b == null: continue
			if b.morre > 0: break
			var dx: float = j.r.x - b.x; visto[b.golpe] = 1
			var vale: bool = b.ocupado() and b.golpe != "quebra" and absf(dx) < 900 or not b.ocupado() and b.et in [14, 15, 16] and not b.golpe in ["tonto", "muda", "anda", "entra", "vencida", "danca"]
			if vale and absf(dx) > 90 and b.dir != (1 if dx > 0 else -1): ruim[b.golpe] = ruim.get(b.golpe, 0) + 1
			if not foto and b.golpe == "ocupa" and j.lutando and b.espera > 20:
				foto = true; j.cam = j._alvo(); j.cam_a = j.cam; j.fr = 1.0; j.queue_redraw(); await get_tree().process_frame; await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("/tmp/la_%s.png" % id)
		tot += 1; ruins += 0 if ruim.is_empty() else 1; print("LADO ", "ok    " if ruim.is_empty() else "RUIM  ", id, " ", j.f.info.chefe, " de costas em ", ruim, " golpes vistos ", visto.size())
	print("LADO ", tot - ruins, "/", tot); get_tree().quit()
