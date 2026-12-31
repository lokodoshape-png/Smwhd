extends Node
## --eloteste 1 --fase X: blocos ligados e giro da capa abrindo cada tipo
func _ready() -> void:
	var p := get_parent(); var j: Jogo = p.jogo; await get_tree().create_timer(.3).timeout; p.set_physics_process(false); j.set_physics_process(false); j.licoes = []; j.titulo = 0; var ruim := 0
	for z in [j.f.moedas, j.f.joias, j.f.bandeiras, j.f.molas, j.f.plats, j.f.jatos, j.f.peds, j.f.canhoes, j.f.rodas, j.inim, j.fila, j.f.oc]: z.clear()
	j.f.t = PackedByteArray(); j.f.larg = 60; j.f.alt = 0; j.f.piscas.clear(); for z in ["saida", "segredo", "chave"]: j.f.set(z, Vector2(1e9, 0))
	for y in 24: j.f._linha("#".repeat(60) if y > 18 else ".".repeat(60))
	var N := {"d": 0, "p": false, "c": false, "b": false, "u": false, "r": false, "e": false}; var C := N.duplicate(); C.c = true
	for t in [Fase.MATO, Fase.GELO, Fase.FRAGIL, Fase.TIJOLO, Fase.CAIXA]:
		var r := Ricky.new(); r.poder = "capa"; r.x = 600; r.y = 19 * 48.0; r.dir = 1; j.r = r; for x in 3: for y in 3: j.f.poe(13 + x, 16 + y, t)
		for i in 6: j.ctl = N; j.passo()
		for i in 40: j.ctl = C if i < 2 else N; j.passo()
		var ab: bool = j.f.em(13, 18) != t and j.f.em(13, 17) != t and (t >= Fase.TIJOLO and t <= Fase.CAIXA or j.f.em(15, 16) != t); if not ab: ruim += 1; print("ELO FALHA giro da capa em ", t)
		for x in 3: for y in 3: j.f.poe(13 + x, 16 + y, 0)
	for x in 4: for y in 3: if y > 0 or x < 2: j.f.poe(9 + x, 16 + y, Fase.MATO); j.f.poe(14 + x, 16 + y, Fase.GELO)
	j.r.x = 390; for i in 60: j.ctl = N; j.passo()
	j.queue_redraw(); await get_tree().process_frame; await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("/tmp/elo_%s.png" % j.tema); print("ELO ok ruim=", ruim); get_tree().quit()
