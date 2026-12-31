extends Node
## --trevateste 1: fotografa a divisa do escuro e a luz chegando, em alguns mundos
func _ready() -> void:
	var p := get_parent(); await get_tree().create_timer(.5).timeout; var m = p.atual; m.set_process(false)
	for w in str(p.arg.trevateste).split(","):
		Dados.jog.abertas = {}; Dados.jog.feitas = {}; for z in range(1, int(w) + 1): Dados.jog.abertas["%d-1" % z] = true
		m.mundo = -1; m._mundo(int(w) - 1); m.troca_t = 0; m.no = 1; m.pos = m._frente(1); m.cam = m._alvo(); m.camy = m._alvoy(); m._process(1.0 / 60); await foto(m, "tv_%s_0" % w)
		Dados.jog.feitas[w + "-1"] = true; Dados.jog.abertas[w + "-2"] = true; m.novas = [w + "-2"]; m._revela(); m.novas = []; m.foco_t = 0
		for i in 5:
			for q in 36: m._process(1.0 / 60)
			await foto(m, "tv_%s_%d" % [w, i + 1])
	get_tree().quit()
func foto(m, n: String) -> void: m.queue_redraw(); await get_tree().process_frame; await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("/tmp/%s.png" % n)
