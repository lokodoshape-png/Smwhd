extends Node
## --fmapa 1,3 --tela mapa: fotografa perto do vendedor de cada mundo
func _ready() -> void:
	var p := get_parent(); await get_tree().create_timer(.4).timeout; var m = p.atual
	for z in range(1, 11): for k in range(1, 15): Dados.jog.abertas["%d-%d" % [z, k]] = true; Dados.jog.feitas["%d-%d" % [z, k]] = true
	for w in String(p.arg.fmapa).split(","):
		m.mundo = -1; m._mundo(int(w) - 1); m.troca_t = -1; m.passa_t = -1; m.pos = m._acha(m._p(21) + Vector2(0, 60)) if int(w) < 11 else m._acha(m._p(99)); for g in m._amigos(): print("FMAPA amigo ", g[0], " pisa ", m._pisa(g[1])); m.cam = m._alvo(); m.camy = m._alvoy()
		if p.arg.has("castelo"): m.pos = m._acha(m._p(10 if int(w) < 10 else 8) + Vector2(0, 70)); m.cam = m._alvo(); if "camy" in m: m.camy = m._alvo_y() if m.has_method("_alvo_y") else m.camy
		if p.arg.has("forte"): m.pos = m._acha(m._p(5) + Vector2(50, 60)); m.cam = m._alvo(); m.camy = m._alvoy()
		for z in 2:
			for q in 70: await get_tree().process_frame
			await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_jpg("/tmp/fm%s_%d.jpg" % [w, z], .9)
	get_tree().quit()
