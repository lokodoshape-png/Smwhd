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
	var k := 0
	for p in ["", "cabeludo", "eletrico", "gelo", "mineiro", "ninja", "blindado", "gigante"]:
		g.r.poder = p; Dados.jog.poder = p; g.r.inv = 0; g.r.esp_t = 0; g.transf = 0; g.r.esp_a = 12; g._especial(p); await get_tree().create_timer(.10).timeout; await pr.foto("/tmp/g_%d.png" % k); k += 1; await get_tree().create_timer(.8).timeout
	g.r.poder = ""; g.morre("inimigo")
	for z in 3: await get_tree().create_timer(.35 if z < 2 else 1.0).timeout; await pr.foto("/tmp/g_%d.png" % k); k += 1
	get_tree().quit()
