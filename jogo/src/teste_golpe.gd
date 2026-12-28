extends Node
## fotografa golpes especiais, mortes e as 4 formas da chefe final
func _ready() -> void:
	var pr = get_parent(); await get_tree().create_timer(1.2).timeout; var g = pr.jogo; var arg := OS.get_cmdline_user_args(); g.titulo = 0
	if "chefe" in arg:
		g.r.x = g.arena.x + 220; g.r.y = g.arena_y(); await get_tree().create_timer(1).timeout
		if pr.filmezinho: pr.filmezinho._fecha()
		await get_tree().create_timer(3).timeout
		for k in 8:
			g.r.inv = 90; Dados.jog.vidas = 50; await get_tree().create_timer(1.6).timeout; g.r.inv = 0; await pr.foto("/tmp/g_%d.png" % k); print("CHEFE ", k, " ", g.chefe.golpe, " hp ", g.chefe.hp); g.chefe.hp = maxi(1, g.chefe.hp - 1)
		get_tree().quit(); return
	if "nadosub" in arg: # nado do Submarino com os controles de verdade
		var m := []; for yy in range(3, g.f.alt - 3): for xx in range(6, g.f.larg - 14): if range(12).all(func(z): return g.f.em(xx + z, yy) == Fase.AGUA and g.f.em(xx + z, yy + 1) == Fase.AGUA and g.f.em(xx + z, yy - 1) == Fase.AGUA): m.append(Vector2(xx, yy))
		if m.is_empty(): print("SEM AGUA"); get_tree().quit(); return
		var o: Vector2 = m[m.size() / 2]; g.inim.clear(); g.fila.clear(); print("NADO em ", o)
		for z in 12:
			var ks: Array = [[KEY_RIGHT], [KEY_RIGHT], [KEY_RIGHT], [KEY_RIGHT], [KEY_RIGHT, KEY_SHIFT], [KEY_RIGHT, KEY_SHIFT], [KEY_RIGHT, KEY_SHIFT], [KEY_RIGHT, KEY_X], [KEY_RIGHT, KEY_UP], [KEY_RIGHT, KEY_DOWN], [], []][z]
			g.r.poder = "submarino"; Dados.jog.poder = "submarino"; g.r.inv = 0; g.transf = 0; g.r.x = (o.x + 2) * 48; g.r.y = (o.y + 1) * 48; g.r.vx = 0; g.r.vy = 0
			for c in ks: var e := InputEventKey.new(); e.keycode = c; e.physical_keycode = c; e.pressed = true; Input.parse_input_event(e)
			await get_tree().create_timer(.28 + (z % 4) * .07).timeout; print(z, " vx ", int(g.r.vx), " vy ", int(g.r.vy), " molhado ", g.r.molhado, " lanca ", g.r.lanca, " x ", int(g.r.x)); await pr.foto("/tmp/sb_%d.png" % z)
			for c in ks: var e := InputEventKey.new(); e.keycode = c; e.physical_keycode = c; e.pressed = false; Input.parse_input_event(e)
			await get_tree().create_timer(.4).timeout
		get_tree().quit(); return
	var k := 0
	for p in ["", "cabeludo", "eletrico", "gelo", "mineiro", "ninja", "blindado", "gigante"]:
		g.r.poder = p; Dados.jog.poder = p; g.r.inv = 0; g.r.esp_t = 0; g.transf = 0; g.r.esp_a = 12; g._especial(p); await get_tree().create_timer(.10).timeout; await pr.foto("/tmp/g_%d.png" % k); k += 1; await get_tree().create_timer(.8).timeout
	g.r.poder = ""; g.morre("inimigo")
	for z in 3: await get_tree().create_timer(.35 if z < 2 else 1.0).timeout; await pr.foto("/tmp/g_%d.png" % k); k += 1
	get_tree().quit()
