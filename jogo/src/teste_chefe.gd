extends Node
## --chefeteste 1: luta de 40 s contra cada chefe. Confere se a animação pula quadro, volta e vai (pisca) e tira fotos → /tmp/bs_NN.png
func _ready() -> void:
	var p := get_parent(); p.set_physics_process(false); await get_tree().create_timer(.2).timeout; var tot := 0; var ruins := 0; var n := 0
	for a in DirAccess.get_files_at("res://fases"):
		if not a.ends_with(".txt"): continue
		var tx := FileAccess.get_file_as_string("res://fases/" + a); if tx.find("\nchefe=") < 0 and not tx.begins_with("chefe="): continue
		var id := a.trim_suffix(".txt"); if p.arg.chefeteste != "1" and p.arg.chefeteste != id: continue
		Dados.nova(-1, false)
		if p.jogo: p.jogo.queue_free()
		p._inicia(id); await get_tree().process_frame; var j: Jogo = p.jogo; j.titulo = 0; j.licoes = []; j.mudo = false; j.conversou = true; j.set_physics_process(false); j.set_process(false)
		var ax: float = (j.arena.x + j.arena.y) * .5 - 150; var ch: float = j.f.chao(ax, j.f.alt * 48 * .3, 40); j.r.x = ax; j.r.y = ch if ch < INF else j.r.y; j.cam = j._alvo(); var ant := ["", 0]; var ant2 := ["", 0]; var pisca := 0; var pula := 0; var golpes := {}; var fotos := 0; var ultf := -99; var strobo := 0
		var nomes := [["", -99], ["", -99]]
		for i in 2000:
			if not is_instance_valid(j) or p.jogo != j: break
			j.r.inv = 40; j.cor = 3; j.ctl = {"d": [1, 0, -1, 0][(i / 50) % 4], "p": i % 70 < 12 or j.estado != "joga" and i % 20 < 3, "c": false, "b": false, "u": false}; j._marca(); j.passo()
			if j.transf > 0: j.transf = 0
			if j.chefe == null: continue
			var b: Chefe = j.chefe; if i == 1200 or i == 1800: b.hp = maxi(1, int(b.maxhp * (.6 if i == 1200 else .3)))
			var qd: Array = b.quadro(); golpes[b.golpe] = 1; var tam: int = Dados.meta[qd[0]].q.size()
			if qd[0] == ant[0] and qd[1] != ant[1]:
				var dq := posmod(qd[1] - ant[1], tam); if dq > 2 and dq < tam - 1 and qd[1] != 0: pula += 1; print("   CHEFE pulo ", b.golpe, " et ", b.et, " ", qd[0], " ", ant[1], ">", qd[1])
				if ant2[0] == qd[0] and ant2[1] == qd[1] and i - ultf < 4: pisca += 1; print("   CHEFE pisca ", b.golpe, " et ", b.et, " ", qd, " ", ant)
				ant2 = ant; ultf = i
			elif qd[0] != ant[0]:
				if nomes[0][0] == qd[0] and i - nomes[1][1] < 7 and qd[0] != "": strobo += 1; print("   troca ", i, " ", nomes[1][0], " ", qd, " ", b.golpe, " ", b.ataca)
				nomes = [nomes[1], [qd[0], i]]; ant2 = ["", 0]; ultf = i
			ant = qd.duplicate()
			if b.golpe != "" and i % 97 == 40 and fotos < 12 and i > 260:
				j.cam = j._alvo(); j.cam_a = j.cam; j.fr = 1.0; j.queue_redraw(); await get_tree().process_frame; await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("/tmp/bs_%s_%02d.png" % [id, fotos]); fotos += 1
		tot += 1; var ok := pisca < 3 and pula < 3 and strobo < 2; ruins += 0 if ok else 1
		print("CHEFE %s %s %s pula=%d pisca=%d troca=%d golpes=%s" % ["ok   " if ok else "RUIM ", id, tx.get_slice("chefe=", 1).get_slice("\n", 0), pula, pisca, strobo, golpes.keys()])
	print("CHEFE ", tot - ruins, "/", tot); get_tree().quit()
