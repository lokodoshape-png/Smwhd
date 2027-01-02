extends Node
## --canteste 1 [--so 1,2]: fotografa cada canhão dentro da fase e mede se a base dele tem chão dos dois lados
func _ready() -> void:
	var p := get_parent(); p.set_physics_process(false); await get_tree().create_timer(.3).timeout; DirAccess.make_dir_recursive_absolute("/tmp/cn"); var n := 0; var ar := 0; Jogo.torre_modo = p.arg.get("modo", "z"); var pasta: String = "/tmp/cn_" + Jogo.torre_modo; DirAccess.make_dir_recursive_absolute(pasta)
	for w in range(1, 11):
		if p.arg.has("so") and not str(w) in str(p.arg.so).split(","): continue
		for m in range(1, 15):
			var id := "%d-%d" % [w, m]
			if not FileAccess.file_exists("res://fases/%s.txt" % id): continue
			if not ("L" in FileAccess.get_file_as_string("res://fases/%s.txt" % id).get_slice("---", 1) or "r" in FileAccess.get_file_as_string("res://fases/%s.txt" % id).get_slice("---", 1)): continue
			Dados.nova(-1, false)
			if p.jogo: p.jogo.queue_free(); p.jogo = null
			p._inicia(id); await get_tree().process_frame; var j: Jogo = p.jogo; j.titulo = 0; j.licoes = []; j.set_physics_process(false); j.set_process(false); j.estado = "joga"
			for c in j.f.canhoes:
				var x := int(c.x / 48); var y := int(c.y / 48); var t := ""
				for s in [-1, 0, 1]: t += ("#" if j.f.duro_em((x + s) * 48 + 24, y * 48 + 24) and s != 0 else ".") + ("=" if j.f.duro_em((x + s) * 48 + 24, (y + 1) * 48 + 8) else "_") + " "
				if "._" in t: ar += 1
				if Jogo.torre_modo == "n" and not "#" in t: j.f.poe(x, y + 1, Fase.VAZIO)
				if p.arg.has("filme"):
					if not "%s:%d" % [id, x] in str(p.arg.filme).split(","): continue
					j.q = 1500 + 75 - int(c.f) % 150; j.tiros = []; j.fx = []; var cv := Vector2(c.x + c.d * 95, c.y - 4); var nome := "%02d_%s" % [w, "p" if not "#" in t else "w"]
					for z in 168:
						j.q += 1; j.r.x = c.x + 500; j.r.y = c.y; j._canhoes()
						for b in j.tiros: b.x += b.vx / 60.0; b.t += 1
						for b in j.fx: b.t += 1; b.x += float(b.get("vx", 0.0)) / 60.0; b.y += float(b.get("vy", 0.0)) / 60.0
						j.fx = j.fx.filter(func(b): return b.t < int(b.get("d", 20)))
						if z % 2: continue
						j.cam = Vector2(clampf(cv.x - j.tela.x * .5, 0, maxf(0, j.f.larg * 48 - j.tela.x)), clampf(cv.y - j.tela.y * .5, 0, maxf(0, j.f.alt * 48 - j.tela.y))); j.cam_a = j.cam; j.aviso_t = 0; j.queue_redraw(); await get_tree().process_frame; await RenderingServer.frame_post_draw
						var iz := get_viewport().get_texture().get_image(); var ez: float = iz.get_width() / j.tela.x; var cz: Vector2 = (cv - j.cam) * ez; var tz := Vector2i(Vector2(360, 230) * ez); iz.get_region(Rect2i(Vector2i(cz) - tz / 2, tz).intersection(Rect2i(Vector2i.ZERO, iz.get_size()))).save_jpg(pasta + "/f_%s_%03d.jpg" % [nome, z / 2], .92)
					continue
				n += 1; print("CANHAO ", id, " ", x, ",", y, " ", t)
				j.cam = Vector2(clampf(c.x - j.tela.x * .5, 0, maxf(0, j.f.larg * 48 - j.tela.x)), clampf(c.y - j.tela.y * .5, 0, maxf(0, j.f.alt * 48 - j.tela.y))); j.cam_a = j.cam; j.aviso_t = 0; j.r.x = c.x - 2000; j.q = [110, 0, 140, 126][0] - (x * 31 + y * 17) % 150 + 1500; j.queue_redraw(); await get_tree().process_frame; await RenderingServer.frame_post_draw
				var im := get_viewport().get_texture().get_image(); var e: float = im.get_width() / j.tela.x; var cc: Vector2 = (Vector2(c.x, c.y) - j.cam) * e; var tm := Vector2i(Vector2(250, 190) * e); im.get_region(Rect2i(Vector2i(cc) - tm / 2, tm).intersection(Rect2i(Vector2i.ZERO, im.get_size()))).save_jpg(pasta + "/%02d_%02d_%03d_%03d.jpg" % [w, m, x, y], .9)
	print("CANHOES ", n, " com lado no ar ", ar); get_tree().quit()
