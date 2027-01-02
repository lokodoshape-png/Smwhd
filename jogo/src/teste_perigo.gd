extends Node
## --perigo jato,espinho,canhao,flor --fase 5-3 [--antigo 1] [--n 90] [--passo 2]: filma o primeiro perigo de cada tipo -> /tmp/pg/<fase>_<tipo>_<novo|antigo>_%03d.jpg
func _ready() -> void:
	var p := get_parent(); await get_tree().create_timer(1.5).timeout; var g = p.jogo; var n := int(p.arg.get("n", "90")); var ps := int(p.arg.get("passo", "2")); Jogo.antigo = p.arg.has("antigo"); DirAccess.make_dir_recursive_absolute("/tmp/pg")
	p.set_physics_process(false); g.set_physics_process(false); var f: Fase = g.f
	for tipo in str(p.arg.perigo).split(","):
		var o := Vector2(-1, -1); var qual := int(p.arg.get("qual", "0")); var L := []
		match tipo:
			"jato": for z in f.jatos: L.append(Vector2(z.x, z.y - 90))
			"flor": for z in f.flores: L.append(Vector2(z.x, z.y - 60))
			"bandeira": for z in f.bandeiras: L.append(Vector2(z.x, z.y - 70))
			_: for y in f.alt: for x in f.larg: if f.em(x, y) in ([Fase.ESPINHO] if tipo == "espinho" else [Fase.CANHAO_E, Fase.CANHAO_D]) and (tipo != "espinho" or f.em(x + 1, y) == Fase.ESPINHO and f.em(x + 2, y) == Fase.ESPINHO and f.em(x - 1, y) != Fase.ESPINHO): L.append(Vector2(x * 48 + (72 if tipo == "espinho" else 24), y * 48 - 16))
		if L.is_empty(): print("PERIGO sem ", tipo, " em ", p.arg.fase); continue
		o = L[mini(qual, L.size() - 1)]; g.q = 0
		if tipo == "jato": for z in f.jatos: if absf(z.x - o.x) < 1: g.q = posmod(70 - z.f, 180)
		if tipo == "canhao": var cx := int(o.x / 48); var cy := int((o.y + 16) / 48 + .01); g.q = posmod(70 - (cx * 31 + cy * 17) % 150, 150)
		for k in n:
			if tipo == "bandeira" and k == int(n / 3.0): g.marco = qual
			for z in ps: g.inim.clear(); g.fila.clear(); g.r.inv = 999; g.estado = "joga"; g.titulo = 0; g.aviso_t = 0; g.dica_t = 0; g.r.x = o.x - (420 if o.x > 700 else -420); g.r.vy = 0; if tipo == "flor" and k > 25 and p.arg.has("pisa"): g.r.x = o.x; g.r.y = minf(g.r.y, o.y + 60)
			for z in ps: p._physics_process(1.0 / 60); g._physics_process(1.0 / 60)
			g.cam = Vector2(clampf(o.x - g.tela.x * .5, 0, maxf(0, f.larg * 48 - g.tela.x)), clampf(o.y - g.tela.y * .5, 0, maxf(0, f.alt * 48 - g.tela.y))); g.cam_a = g.cam; g.fr = 1.0; g.treme = 0; g.queue_redraw(); await get_tree().process_frame; await RenderingServer.frame_post_draw
			var im := get_viewport().get_texture().get_image(); var e: float = im.get_width() / g.tela.x; var c: Vector2 = (o - g.cam) * e; var tm := Vector2i(Vector2(250, 234) * e); var q := Image.create(tm.x, tm.y, false, im.get_format()); var r := Rect2i(Vector2i(c) - tm / 2, tm); var r2 := r.intersection(Rect2i(Vector2i.ZERO, im.get_size())); q.blit_rect(im, r2, r2.position - r.position); q.save_jpg("/tmp/pg/%s_%s_%s_%03d.jpg" % [p.arg.fase, tipo, "antigo" if Jogo.antigo else "novo", k], .94)
		print("BICHO perigo ", tipo, " ", p.arg.fase, " em ", o, " ok")
	get_tree().quit()
