extends Node
## --sala 1-10:0.1,1-10:0.5 : fotografa a fase com o Riky no chão em cada fração da largura -> /tmp/sa_<n>.jpg
func _ready() -> void:
	var p := get_parent(); await get_tree().create_timer(.3).timeout; var n := 0; var id_ := ""; var g = null
	for s in str(p.arg.sala).split(","):
		var q := s.split(":")
		if q[0] != id_:
			id_ = q[0]; Dados.nova(-1, false); p._inicia(id_); await get_tree().create_timer(.5).timeout; g = p.jogo
			if p.arg.has("velho"): _velho(g, q[0])
			g.inim.clear(); g.titulo = 0; g.aviso_t = 0; g.dica_t = 0
		var x := clampi(int(float(q[1]) * g.f.larg), 3, g.f.larg - 4); var y := 2
		for dx in 30: # procura chão livre
			var ok := false
			for yy in range(g.f.alt - 2, 3, -1):
				if (Fase.duro(g.f.em(x + dx, yy)) or g.f.em(x + dx, yy) == Fase.PLAT) and g.f.em(x + dx, yy - 1) == 0 and g.f.em(x + dx, yy - 2) == 0 and g.f.em(x + dx, yy - 3) == 0: y = yy; ok = true; break
			if ok: x += dx; break
		g.r.x = x * 48.0 + 24; g.r.y = y * 48.0; g.r.vx = 0; g.r.vy = 0; g.titulo = 0; g.aviso_t = 0; g.dica_t = 0; g.estado = "joga"; g.cam = g._alvo(); g.r.inv = 999
		await get_tree().create_timer(float(p.arg.get("espera", ".5"))).timeout; g.titulo = 0; await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_jpg("/tmp/sa_%02d.jpg" % n, .93); print("SALA ", s, " x ", x, " y ", y, " bg ", g.palco.bg, " cast ", g.palco.cast); n += 1
	get_tree().quit()

func _velho(g, id_: String) -> void:
	g.f.info.erase("piso")
	if not id_ in ["1-7", "2-7", "3-7", "4-7", "7-5", "8-7"]: g.f.info.erase("interior")
	g.palco = load("res://src/palco.gd").novo(g)