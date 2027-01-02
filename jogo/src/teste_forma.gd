extends Node
## --formateste 10-8 [--so 2] [--n 700]: luta com cada forma do chefe da fase; confere a animação e filma -> /tmp/fo/<fase>_<forma>_%03d.jpg
func _ready() -> void:
	var p := get_parent(); p.set_physics_process(false); await get_tree().create_timer(.2).timeout; DirAccess.make_dir_recursive_absolute("/tmp/fo"); var id: String = p.arg.formateste; var N := int(p.arg.get("n", "700")); var ruins := 0
	var total := 5 if FileAccess.get_file_as_string("res://fases/" + id + ".txt").contains("chefe=tiktreta") else 3
	for k in total:
		if p.arg.has("so") and int(p.arg.so) != k: continue
		Dados.nova(-1, false); if p.jogo: p.jogo.queue_free()
		p._inicia(id); await get_tree().process_frame; var j: Jogo = p.jogo; j.titulo = 0; j.licoes = []; j.conversou = true; j.set_physics_process(false); j.set_process(false)
		var ax: float = (j.arena.x + j.arena.y) * .5 - 150; var ch: float = j.f.chao(ax, j.f.alt * 48 * .3, 40); j.r.x = ax; j.r.y = ch if ch < INF else j.r.y; j.cam = j._alvo(); var ant := ["", 0]; var pula := 0; var n := 0; var vistos := {}; var ini := -1; var gol := {}
		for i in 3000:
			if not is_instance_valid(j) or p.jogo != j: break
			j.r.inv = 40; j.cor = 3; j.ctl = {"d": [1, 0, -1, 0][(i / 50) % 4], "p": i % 70 < 12 or j.estado != "joga" and i % 20 < 3, "c": false, "b": false, "u": false}; j._marca(); j.passo()
			if j.transf > 0: j.transf = 0
			if j.chefe == null: continue
			var b: Chefe = j.chefe
			if b.golpe in ["ocupa", "nota", "pose", "quebra", "entra"]: continue
			if ini < 0:
				ini = i; b.hp = b.maxhp - 5 * k if total == 5 else int(b.maxhp * [1.0, .6, .3][k]); if k > 0: b._muda_fase(j)
			if i - ini > N: break
			if (i - ini) == N - 130: b.leva(j, "pisao", 0) if b.has_method("leva") else null
			var q: Array = b.quadro(); vistos[q[0]] = vistos.get(q[0], 0) + 1; gol[b.golpe] = 1; var tam: int = Dados.meta[q[0]].q.size()
			if q[0] == ant[0] and q[1] != ant[1]: var dq := posmod(q[1] - ant[1], tam); pula += 1 if dq > 2 and dq < tam - 2 else 0
			ant = q.duplicate()
			if (i - ini) % 4 == 0:
				j.cam = j._alvo(); j.cam_a = j.cam; j.fr = 1.0; j.queue_redraw(); await get_tree().process_frame; await RenderingServer.frame_post_draw; var im := get_viewport().get_texture().get_image(); var bx := Vector2(b.x, b.y) - j.cam; var es := im.get_width() / j.tela.x
				im.get_region(Rect2i(clampi(int(bx.x * es) - 150, 0, im.get_width() - 300), clampi(int(bx.y * es) - 190, 0, im.get_height() - 230), 300, 230)).save_jpg("/tmp/fo/%s_%d_%03d.jpg" % [id, k, n], .9); n += 1
		ruins += 1 if pula > 4 else 0; print("FORMA ", id, " ", k + 1, " pula=", pula, " quadros=", vistos, " golpes=", gol.keys())
	print("FORMA fim ruins=", ruins); get_tree().quit()
