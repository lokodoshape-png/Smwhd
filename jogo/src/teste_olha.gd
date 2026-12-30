extends Node
## --olha mundo:x:y,... : fotografa o mapa com o Riky em cada lugar (unidades do mapa)
func _ready() -> void:
	var p := get_parent(); await get_tree().create_timer(.4).timeout; var m = p.atual; var n := 0
	for s in str(p.arg.olha).split(","):
		var q := s.split(":"); var w := int(q[0]); Dados.jog.abertas = {"1-1": true}; Dados.jog.feitas = {}; m.dir_on = true
		var ate: int = int(q[3]) if q.size() > 3 else 3
		for z in range(1, ate): for k in range(1, 15): Dados.jog.abertas["%d-%d" % [z, k]] = true; Dados.jog.feitas["%d-%d" % [z, k]] = true
		Dados.jog.abertas["%d-1" % ate] = true
		m.mundo = -1; m._mundo(w - 1); m.troca_t = -1; m.foco.clear(); m.passa_t = -1; m.pos = Vector2(float(q[1]), float(q[2])) * m.E; m.rota.clear(); m.linha.clear(); m.cam = m._alvo(); m.camy = m._alvoy()
		await get_tree().create_timer(1.6).timeout; await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("/tmp/ol_%d.png" % n); print("VALE foto ", n, " pos=", (m.pos / m.E).round()); n += 1
	get_tree().quit()
