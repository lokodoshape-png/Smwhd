extends Node
## --derrotateste 1: cada causa de derrota do começo ao fim: chega ao chão, não entra na parede, tem desenho em todo quadro. --filme 1 grava /tmp/dm/<causa>_%03d.jpg
func _ready() -> void:
	var p := get_parent(); p.set_physics_process(false); await get_tree().create_timer(.3).timeout; var ok := 0; var ruim := 0; var filme: bool = p.arg.has("filme"); DirAccess.make_dir_recursive_absolute("/tmp/dm")
	var C := [["fogo", "1-2"], ["raio", "1-2"], ["pinguim", "1-2"], ["bode", "1-2"], ["espinho", "1-2"], ["slime", "1-2"], ["areia", "1-2"], ["cogumelo", "1-2"], ["zumbi", "1-2"], ["falta de ar", "1-4"]]
	if p.arg.has("so"): C = C.filter(func(z): return z[0] in str(p.arg.so).split(","))
	for c in C:
		Dados.nova(-1, false)
		if p.jogo: p.jogo.queue_free()
		p._inicia(c[1]); await get_tree().process_frame; var j: Jogo = p.jogo; j.titulo = 0; j.licoes = []; j.set_physics_process(false); j.set_process(false); j.estado = "joga"; var r := j.r; var ag: bool = c[0] == "falta de ar"
		if ag: # dentro d'água, no meio
			var a := Vector2i(-1, -1)
			for y in range(8, j.f.alt - 4): for x in range(6, j.f.larg - 6): if a.x < 0 and j.f.em(x, y) == Fase.AGUA and j.f.em(x, y - 4) == Fase.AGUA and j.f.em(x - 2, y) == Fase.AGUA and j.f.em(x + 2, y) == Fase.AGUA: a = Vector2i(x, y)
			if a.x < 0: print("DERROTA sem água em ", c[1]); continue
			r.x = a.x * 48 + 24; r.y = a.y * 48; r.molhado = true; r.chao = false
		else: for i in 200: j.inim.clear(); j.ctl = {"d": 1 if r.x < 760 else 0, "p": false, "c": false, "b": false, "u": false}; j.passo()
		var x0 := r.x; var y0 := r.y; j.cor = 0; j.morre(c[0]); var mk := j._morte18(); var topo := r.y; var chegou := -1; var preso := 0; var nomes := {}; var salto := 0.0; var yy := r.y
		for i in 212:
			j.inim.clear(); j.ctl = {"d": 0, "p": false, "c": false, "b": false, "u": false}; if j.estado != "morto": break
			j.passo(); var q := Derrota.quadro(j, mk); nomes[q[0]] = 1; var m: Dictionary = Dados.meta.get(q[0], {}); if m.is_empty() or int(q[1]) < 0: ruim += 1; print("DERROTA sem desenho ", q)
			topo = minf(topo, r.y); salto = maxf(salto, absf(r.y - yy)); yy = r.y; if r.chao and chegou < 0: chegou = i
			if j.f.duro_em(r.x, r.y - 10): preso += 1
			if filme:
				j.cam = Vector2(clampf(x0 - j.tela.x * .5, 0, maxf(0, j.f.larg * 48 - j.tela.x)), clampf(y0 - j.tela.y * .68, 0, maxf(0, j.f.alt * 48 - j.tela.y))); j.cam_a = j.cam; j.treme = 0; j.aviso_t = 0; j.queue_redraw(); await get_tree().process_frame; await RenderingServer.frame_post_draw
				if i % 2 == 0: var im := get_viewport().get_texture().get_image(); var e: float = im.get_width() / j.tela.x; var cc: Vector2 = (Vector2(x0, y0 - 80) - j.cam) * e; var tm := Vector2i(Vector2(330, 250) * e); im.get_region(Rect2i(Vector2i(cc) - tm / 2, tm).intersection(Rect2i(Vector2i.ZERO, im.get_size()))).save_jpg("/tmp/dm/%s_%03d.jpg" % [c[0], i / 2], .92)
		var bom: bool = preso == 0 and (chegou > 0 or ag) and absf(r.x - x0) < 220 and salto < 17
		if bom: ok += 1
		else: ruim += 1
		print("DERROTA ", "ok    " if bom else "FALHA ", c[0], " ", mk, " subiu ", int(y0 - topo), " chegou ", chegou, " andou ", int(r.x - x0), " preso ", preso, " passo ", snappedf(salto, .1), " ", nomes.keys())
	print("DERROTAS ok=", ok, " falhas=", ruim); get_tree().quit()
