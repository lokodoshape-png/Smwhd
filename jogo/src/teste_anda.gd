extends Node
## --andar 1: o Riky anda no mapa em todas as direções e formas; confere desenho, velocidade e passo; tira fotos
func tec(ks: Array, on: bool) -> void:
	for c in ks: var e := InputEventKey.new(); e.keycode = c; e.physical_keycode = c; e.pressed = on; Input.parse_input_event(e)
func _ready() -> void:
	var p := get_parent(); await get_tree().create_timer(.8).timeout; var m = p.atual; var ok := func(c: bool, n: String) -> void: print("ANDA ", "ok    " if c else "FALHA ", n)
	for w in range(1, 11):
		for z in range(1, 16): Dados.jog.abertas["%d-%d" % [w, z]] = true; Dados.jog.feitas["%d-%d" % [w, z]] = true
	m.mundo = -1; m._mundo(int(p.arg.get("mundo", "2")) - 1); m.troca_t = 0; m.grab_focus()
	# ponto com mais chão livre em volta
	var c := Vector2.ZERO; var bom := -1
	for y in range(120, 1080, 24):
		for x in range(160, 1900, 24):
			var o: Vector2 = Vector2(x, y) * m.E; if not m._cabe(o): continue
			var n := 0
			for a in 16:
				for r in range(1, 9):
					if not m._cabe(o + Vector2.RIGHT.rotated(a * TAU / 16) * r * 26 * m.U): break
					n += 1
			if n > bom: bom = n; c = o
	if p.arg.andar == "mon":
		for w in String(p.arg.get("mundos", "1,2,3,4,5,6,7,8,9,10,11")).split(","):
			m._mundo(int(w) - 1); m.troca_t = 0; var k := 0
			for o in m.m.get("mon", []): m.pos = m._acha(Vector2(o[1], o[2] + 34) * m.E); m.vista = "frente"; m.cam = m._alvo(); m.camy = m._alvoy(); m.t = float(p.arg.get("hora", "62")); await get_tree().create_timer(.7).timeout; get_viewport().get_texture().get_image().save_png("/tmp/mn_%02d_%d.png" % [int(w), k]); k += 1
		get_tree().quit(); return
	if p.arg.andar == "filme": await _filme(m, c); get_tree().quit(); return
	var D := {"direita": [[KEY_RIGHT], "lado", 1], "esquerda": [[KEY_LEFT], "lado", -1], "cima": [[KEY_UP], "costas", 0], "baixo": [[KEY_DOWN], "frente", 0], "cima e direita": [[KEY_UP, KEY_RIGHT], "costasd", 1], "cima e esquerda": [[KEY_UP, KEY_LEFT], "costasd", -1], "baixo e direita": [[KEY_DOWN, KEY_RIGHT], "frented", 1], "baixo e esquerda": [[KEY_DOWN, KEY_LEFT], "frented", -1]}
	for n in D:
		m.pos = c; m.vel = Vector2.ZERO; m.vr = 0; m.corrida = 0; m.cam = m._alvo(); m.camy = m._alvoy(); tec(D[n][0], true); await get_tree().create_timer(.30).timeout; var a: Vector2 = m.pos; var v1: float = m.vr / m.U
		ok.call(m.vista == D[n][1] and (D[n][2] == 0 or m.dir == D[n][2]) and v1 > 90 and not m._correndo(), "%s: desenho %s, andando a %d" % [n, m.vista, v1]); get_viewport().get_texture().get_image().save_png("/tmp/an_%s.png" % n.replace(" ", "_")); tec(D[n][0], false); await get_tree().create_timer(.5).timeout
		ok.call(m.vr < 16 and a != m.pos and not m.anda_q and m.vista == D[n][1], "%s: freia em %d px e continua virado" % [n, a.distance_to(m.pos)])
	# corre com Shift, e a parede para o corpo
	m.pos = c; m.vr = 0; m.corrida = 0; tec([KEY_SHIFT, KEY_RIGHT], true); var top := 0.0; var f0: float = m.fase_p; var dist := 0.0; var cic := 0.0; var ant: Vector2 = m.pos
	for i in 90: 
		await get_tree().process_frame; top = maxf(top, m.vr / m.U); dist += ant.distance_to(m.pos); ant = m.pos; cic += fposmod(m.fase_p - f0, 1.0); f0 = m.fase_p
	ok.call(top > 240, "Shift corre: chega a %d" % top); ok.call(cic > 0 and absf(dist / m.U / cic - 90) < 34, "um ciclo de passos a cada %d px de chão" % (dist / m.U / maxf(cic, .01)))
	for i in 400:
		await get_tree().process_frame; if m.vr < 10 and i > 30: break
	ok.call(m.vr < 16 * m.U and not m.anda_q, "encostado na borda ele para em vez de correr no lugar (%d)" % m.vr); tec([KEY_SHIFT, KEY_RIGHT], false)
	# base do portal: não atravessa, contorna
	m._mundo(0); m.troca_t = 0; var pt: Vector2 = m._p(8); m.pos = pt + Vector2(12, 60) * m.U; m.vel = Vector2.ZERO; tec([KEY_UP], true); var dentro := false
	for i in 70: await get_tree().process_frame; dentro = dentro or m._bate(m.pos, .9)
	tec([KEY_UP], false); ok.call(not dentro and m.pos.y < pt.y - 20 * m.U, "contorna a base do portal sem atravessar (%d px acima)" % ((pt.y - m.pos.y) / m.U)); await get_tree().create_timer(.4).timeout; m._mundo(int(p.arg.get("mundo", "2")) - 1); m.troca_t = 0
	# derrapa ao virar correndo
	m.pos = c; m.vel = Vector2(330, 0) * m.U; m.vr = 330 * m.U; m.corrida = 1; tec([KEY_LEFT], true); await get_tree().process_frame; await get_tree().process_frame; ok.call(m.derrapa > 0, "virar correndo derrapa antes de voltar"); get_viewport().get_texture().get_image().save_png("/tmp/an_derrapa.png"); await get_tree().create_timer(.5).timeout; ok.call(m.vel.x < 0 and m.dir == -1, "e depois volta para o outro lado"); tec([KEY_LEFT], false); await get_tree().create_timer(.4).timeout
	# todas as formas existem em todas as direções
	var fal := []
	for f in ["", "cabeludo", "capa", "gelo", "eletrico", "blindado", "ninja", "submarino", "mineiro", "mini", "gigante"]:
		Dados.jog.poder = f; m.pos = c; m.cam = m._alvo(); m.camy = m._alvoy(); m.queue_redraw(); await get_tree().process_frame; await get_tree().process_frame; var fm: String = f if f != "" else "ricky"
		if not m.rk_tex.has(fm) or m.rk_tex[fm] == null or m.rk_tex.size() != 1: fal.append(fm)
		for v in ["frente", "frented", "costas", "costasd", "lado"]:
			for a in ["anda", "corre", "parado"]:
				if m.rk[fm]["%s_%s" % [v, a]].q.size() < (4 if a == "parado" else 8): fal.append(fm + v + a)
		for k in [[KEY_UP], [KEY_DOWN]]:
			m.pos = c; tec(k, true); await get_tree().create_timer(.45).timeout; get_viewport().get_texture().get_image().get_region(Rect2i(Vector2i(m.pos.x - m.cam - 80, m.pos.y - m.camy - 110), Vector2i(160, 140))).save_png("/tmp/af_%s_%s.png" % [fm, "c" if k[0] == KEY_UP else "b"]); tec(k, false); await get_tree().create_timer(.3).timeout
	ok.call(fal.is_empty(), "as 11 formas têm 5 direções, parado, andando e correndo %s" % [fal]); get_tree().quit()

func _filme(m, c: Vector2) -> void:
	var F := ["", "cabeludo", "capa", "gelo", "eletrico", "blindado", "ninja", "submarino", "mineiro", "mini", "gigante"]; var k := 0; m.pos = c; m.cam = m._alvo(); m.camy = m._alvoy()
	for f in F:
		Dados.jog.poder = f; var S := [[[KEY_UP], .55], [[KEY_RIGHT], .4], [[KEY_DOWN], .55], [[KEY_LEFT], .4], [[], .25]] if k % 2 == 0 else [[[KEY_SHIFT, KEY_UP, KEY_RIGHT], .4], [[KEY_SHIFT, KEY_DOWN], .55], [[KEY_SHIFT, KEY_LEFT], .5], [[KEY_SHIFT, KEY_UP], .3], [[], .25]]
		for z in S: tec(z[0], true); await get_tree().create_timer(z[1]).timeout; tec(z[0], false)
		k += 1
