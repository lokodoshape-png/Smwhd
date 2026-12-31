extends Node
## --capateste 1: filma o impulso no ar, a vela, a decolagem correndo, o mergulho e a puxada do Riky Capa (um retrato a cada 3 quadros)
func _ready() -> void:
	var p := get_parent(); var j: Jogo = p.jogo; await get_tree().create_timer(.3).timeout; p.set_physics_process(false); j.licoes = []; j.titulo = 0
	for z in [j.f.moedas, j.f.joias, j.f.bandeiras, j.f.molas, j.f.plats, j.f.jatos, j.f.peds, j.f.canhoes, j.f.rodas, j.inim, j.fila, j.f.oc]: z.clear()
	j.f.t = PackedByteArray(); j.f.larg = 120; j.f.alt = 0; j.f.piscas.clear(); for z in ["saida", "segredo", "chave"]: j.f.set(z, Vector2(1e9, 0))
	for y in 30: j.f._linha("#".repeat(120) if y > 25 else ".".repeat(120))
	var k := func(d: int, pu := false, c := false) -> Dictionary: return {"d": d, "p": pu, "c": c, "b": false, "u": false, "r": c}
	for cena in [["ar", [[k.call(1), 14], [k.call(1, true), 16], [k.call(1), 3], [k.call(1, true), 80]]], ["voo", [[k.call(1, false, true), 95], [k.call(1, true, true), 52], [k.call(0, true), 20], [k.call(1, true), 34], [k.call(-1, true), 30]]]]:
		j.r.x = 6 * 48; j.r.y = 26 * 48; j.r.vx = 0; j.r.vy = 0; j.r.poder = "capa"; j.r.voo = 0; var n := 0; for q in 10: j.ctl = k.call(0); j.passo()
		for ps in cena[1]:
			for q in ps[1]:
				j.ctl = ps[0]; j.passo()
				if q % 3 == 0 and not (cena[0] == "voo" and ps[1] == 95): j.queue_redraw(); await get_tree().process_frame; await RenderingServer.frame_post_draw; var im := get_viewport().get_texture().get_image(); var z: float = im.get_size().x / j.tela.x; var o: Vector2 = (Vector2(j.r.x, j.r.y - 44) - j.cam) * z; im.get_region(Rect2i(Vector2i(o) - Vector2i(80, 80), Vector2i(160, 160))).save_png("/tmp/cp_%s_%03d.png" % [cena[0], n]); n += 1
	get_tree().quit()
