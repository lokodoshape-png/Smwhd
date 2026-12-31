extends Node
## --nadoteste formas : filma o nado em todas as direções, com virada brusca e encostado na parede
func _ready() -> void:
	var p := get_parent(); var j: Jogo = p.jogo; await get_tree().create_timer(.3).timeout; p.set_physics_process(false); j.licoes = []; j.titulo = 0; var n := 0
	var L := 40; j.f.t = PackedByteArray(); j.f.larg = L; j.f.alt = 0
	for z in [j.f.moedas, j.f.joias, j.f.bandeiras, j.f.molas, j.f.plats, j.f.jatos, j.f.peds, j.f.canhoes, j.f.rodas, j.inim, j.fila, j.f.oc]: z.clear()
	j.f.piscas.clear(); j.f.saida = Vector2(1e9, 0); j.f.segredo = Vector2(1e9, 0); j.f.chave = Vector2(1e9, 0); j.f.info.agua = "1"
	for y in 20: j.f._linha("#" + ("." if y < 2 else "w").repeat(L - 2) + "#" if y < 18 else "#".repeat(L))
	var k := func(d := 0, u := false, b := false, pu := false, c := false) -> Dictionary: return {"d": d, "p": pu, "c": c, "b": b, "u": u, "r": c}
	for fm in str(p.arg.nadoteste).split(","):
		var sub: bool = fm == "submarino"; j.r.x = 20 * 48; j.r.y = 11 * 48; j.r.vx = 0; j.r.vy = 0; j.r.poder = fm if fm != "normal" else ""; j.r.molhado = false
		for passo in [[k.call(), 20, 1], [k.call(1), 45, 3], [k.call(1, true, false, true), 40, 2], [k.call(0, true, false, true), 40, 3], [k.call(0, false, true), 45, 3], [k.call(1, false, false), 25, 0], [k.call(-1), 14, 5], [k.call(-1), 200, 2]]:
			for q in passo[1]:
				var c: Dictionary = passo[0].duplicate(); if c.p and not sub: c.p = q % 22 < 6
				j.ctl = c; j.passo(); j.r.inv = 0; j.r.ar = 900
				var ult: bool = passo[2] > 0 and q % maxi(1, passo[1] / passo[2]) == passo[1] / passo[2] - 1
				if ult: j.queue_redraw(); await get_tree().process_frame; await RenderingServer.frame_post_draw; var im := get_viewport().get_texture().get_image(); var o: Vector2 = (Vector2(j.r.x, j.r.y - 24) - j.cam) * (im.get_size().x / j.tela.x); im.get_region(Rect2i(Vector2i(o) - Vector2i(105, 95), Vector2i(210, 190))).save_png("/tmp/nd_%s_%02d.png" % [fm, n]); n += 1
				elif q % 2 == 0: j.queue_redraw(); await get_tree().process_frame
		n = 0
	get_tree().quit()
