extends Node
## --soloteste 1 : chão natural de cada mundo — parado, correndo, soltando o direcional e pulando
var p; var ok := 0; var tot := 0
func diz(a: bool, t: String) -> void: tot += 1; ok += 1 if a else 0; print("SOLO ", "ok   " if a else "FALHA ", t)
func _ready() -> void:
	p = get_parent(); p.set_physics_process(false); await get_tree().create_timer(.2).timeout; var n := 0
	for z in [["1-14", 60, 17], ["2-2", 255, 15], ["3-2", 97, 25], ["4-10", 19, 41], ["5-14", 220, 17], ["6-1", 168, 20], ["7-3", 114, 23], ["8-10", 69, 40], ["9-7", 19, 27], ["10-1", 0, 0]]:
		Dados.nova(-1, false); if p.jogo: p.jogo.queue_free()
		p._inicia(z[0]); await get_tree().process_frame; var j: Jogo = p.jogo; j.titulo = 0; j.licoes = []; j.inim = []; j.f.canhoes = []; j.set_physics_process(false); j.set_process(false); var m := int(z[0].split("-")[0])
		if z[1] == 0:
			for i in j.f.t.size(): if j.f.t[i] in [Fase.ESTEIRA_D, Fase.ESTEIRA_E] and j.f.t[i + 5] == j.f.t[i]: z[1] = i % j.f.larg; z[2] = i / j.f.larg; break
		var par := func(q: int, d: int, corre: bool, pulo: bool) -> void:
			for i in q: j.estado = "joga"; j.lutando = false; j.inim = []; j.ctl = {"d": d, "p": pulo, "c": corre, "b": false, "u": false}; j.passo()
		var poe := func(col: float) -> void: j.r.x = (z[1] + col) * 48; j.r.y = z[2] * 48.0; j.r.vx = 0; j.r.vy = 0; j.r.chao = true; j.r.afunda = 0; j.r.calor = 0; j.r.inv = 0; j.cor = 3
		poe.call(2.0); par.call(40, 0, false, false); diz(j.r.chao and j.r.solo == m, "%d pisa no chão certo (solo %d)" % [m, j.r.solo]); var x0: float = j.r.x
		j.queue_redraw(); j.cam = Vector2(clampf(j.r.x - j.tela.x * .5, 0, j.f.larg * 48 - j.tela.x), clampf(j.r.y - j.tela.y * .6, 0, maxf(0, j.f.alt * 48 - j.tela.y - 48))); j.cam_a = j.cam
		for k in 3: await get_tree().process_frame
		await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("/tmp/cn_%02d.png" % n); n += 1
		if m >= 8: diz(absf(x0 - (z[1] + 2.0) * 48) > 30, "%d corre sozinho: %.0f" % [m, x0 - (z[1] + 2.0) * 48])
		else: diz(absf(x0 - (z[1] + 2.0) * 48) < 4, "%d não empurra parado" % m)
		if m in [2, 5]:
			var af: float = j.r.afunda; par.call(26, 0, false, false); diz(j.cor == 3, "%d avisa antes de machucar (afunda %.2f calor %.2f)" % [m, j.r.afunda, j.r.calor]); par.call(50, 0, false, false); diz(j.cor == 2, "%d parado demais machuca (corações %d)" % [m, j.cor])
		poe.call(.6); par.call(60, 1, true, false); diz((j.cor == 3 or not j.causa in ["areia", "calor"]) and j.estado == "joga", "%d correndo passa sem se machucar (%s, %s, cel %d, andou %.1f blocos)" % [m, j.causa, str(j.estado), j.f.em(floori((j.r.x + 20) / 48), floori((j.r.y - 6) / 48)), (j.r.x - (z[1] + .6) * 48) / 48])
		poe.call(1.0); par.call(22, 1, true, false); var v: float = j.r.vx; par.call(12, 0, false, false); print("      v correndo %.0f, 12 quadros depois de soltar %.0f" % [v, j.r.vx])
		if m in [3, 7]: diz(j.r.vx > v * .8, "%d escorrega" % m)
		poe.call(4.0); j.r.quer_pulo = 0; j.r.ap = false; par.call(2, 0, false, false); var y0: float = j.r.y; var top := y0
		for i in 40: par.call(1, 0, false, true); top = minf(top, j.r.y)
		print("      pulo %.1f blocos" % ((y0 - top) / 48)); diz(y0 - top > 96, "%d dá para pular" % m)
	print("SOLO ", ok, "/", tot); get_tree().quit()
