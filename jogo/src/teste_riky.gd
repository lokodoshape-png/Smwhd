extends Node
## --rikyteste forma: Riky fazendo tudo numa fase plana, um recorte a cada poucos quadros → /tmp/rk_<forma>_NNN.png
func _ready() -> void:
	var p := get_parent(); p.set_physics_process(false); await get_tree().create_timer(.3).timeout
	for fo in p.arg.rikyteste.split(","):
		var j: Jogo = p.jogo; j.titulo = 0; j.licoes = []; j.inim = []; j.novos = []; j.f.canhoes = []; j.f.jatos = []; j.f.plats = []; j.f.moedas = {}; j.set_physics_process(false); j.set_process(false); j.r.poder = "" if fo == "ricky" else fo; j.r.h = j.r.alt_pe(); j.r.rasteira = true; j.r.triplo = true
		var ch := 0; var x0 := 20
		for x in range(6, 60): j.f.t[(j.f.alt - 6) * j.f.larg + x] = 1
		var N := {"d": 0, "p": false, "c": false, "b": false, "u": false, "s": false}; var n := 0
		for y in range(j.f.alt - 22, j.f.alt - 6): for x in range(4, 90): j.f.t[y * j.f.larg + x] = 0
		for x in range(4, 90): j.f.t[(j.f.alt - 6) * j.f.larg + x] = Fase.SOLIDO
		j.r.x = 9 * 48; j.r.y = (j.f.alt - 6) * 48.0
		# [quadros, comandos, intervalo entre fotos]
		for z in [[40, {}, 20], [60, {"d": 1}, 5], [70, {"d": 1, "c": true}, 5], [40, {"p": true, "d": 1}, 4], [24, {"d": 1}, 4], [40, {}, 20], [4, {"c": true}, 2], [12, {}, 3], [4, {"c": true}, 2], [12, {}, 3], [4, {"c": true}, 2], [26, {}, 3], [20, {"b": true}, 8], [40, {"b": true, "d": 1}, 8], [30, {"d": -1, "c": true}, 30], [30, {"d": -1, "c": true, "b": true}, 5], [20, {}, 30], [14, {"p": true}, 30], [30, {"b": true}, 3], [30, {}, 8]]:
			var c := N.duplicate(); c.merge(z[1], true)
			for i in z[0]:
				j.estado = "joga"; j.inim = []; j.ctl = c; j._marca(); j.passo(); j.r.inv = 0; j.cor = 3
				if i % int(z[2]) == int(z[2]) - 1:
					j.cam = Vector2(j.r.x - 480, j.r.y - 330); j.cam_a = j.cam; j.fr = 1.0; j.queue_redraw(); await get_tree().process_frame; await RenderingServer.frame_post_draw
					var im := get_viewport().get_texture().get_image(); var e: float = im.get_height() / get_viewport().get_visible_rect().size.y; im.get_region(Rect2i(int((480 - 75) * e), int((330 - 118) * e), int(150 * e), int(140 * e))).save_png("/tmp/rk_%s_%03d.png" % [fo, n]); n += 1
		print("RIKY ", fo, " ", n)
	get_tree().quit()
