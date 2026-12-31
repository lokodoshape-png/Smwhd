extends Node
## --corteste 1 --tela mapa: chão liberado e ainda não vencido tem a mesma cor do vencido, nos 10 mundos
func _ready() -> void:
	var p := get_parent(); await get_tree().create_timer(.4).timeout; var m = p.atual; var W := Image.create(1500, 1130, false, Image.FORMAT_RGB8)
	for w in 10:
		Dados.jog.abertas = {"1-1": true}; Dados.jog.feitas = {}
		for z in range(1, w + 1): for k in range(1, 15): Dados.jog.abertas["%d-%d" % [z, k]] = true; Dados.jog.feitas["%d-%d" % [z, k]] = true
		for k in [1, 2, 3]: Dados.jog.abertas["%d-%d" % [w + 1, k]] = true; if k < 3: Dados.jog.feitas["%d-%d" % [w + 1, k]] = true
		m.mundo = -1; m._mundo(w); m.troca_t = -1; m.passa_t = -1; m.foco.clear(); m.pos = m._frente(3); await get_tree().create_timer(1.6).timeout; var f: Vector2 = m._p(3) / m.E / 16.0; var c: Color = m.campo[1].get_pixel(int(f.x), int(f.y)); print("COR m%d 1-3 fechado=%.2f cor=%.2f" % [w + 1, c.r, c.g])
		await RenderingServer.frame_post_draw; var im := get_viewport().get_texture().get_image(); im.convert(Image.FORMAT_RGB8); im.resize(500, 281); W.blit_rect(im, Rect2i(0, 0, 500, 281), Vector2i(w % 3 * 500, w / 3 * 283))
	W.save_png("/tmp/cor.png"); get_tree().quit()
