extends Node
## --dbg id:x,... : acompanha o que acontece com o inimigo daquela coluna
func _ready() -> void:
	var p := get_parent(); p.set_physics_process(false)
	for z in p.arg.dbg.split(","):
		var u: PackedStringArray = z.split(":"); var g := Jogo.new(); g.mudo = true; g.monta(u[0]); var a: Dictionary = {}
		for o in g.f.inimigos: if int(o.x / 48) == int(u[1]): a = o
		g.renasce(); var cx: float = clampf(a.x - 230, 60, g.f.larg * 48 - 60); var ch: float = g.f.chao(cx, a.y - 60, 12); print("DBG ", z, " ", a, " riky ", cx / 48, " chao ", ch / 48, " estado ", g.estado)
		for i in 400:
			g.r.inv = 9; g.ctl = {"d": 0, "p": false, "c": false, "b": false, "u": false}; g.r.vx = 0; g.r.x = cx; g.r.y = ch if ch < INF else a.y; g.r.vy = 0
			g.passo()
			if i % 60 == 0 or i < 3: print("  ", i, " ", g.estado, " ", g.inim.map(func(e): return [e.fam, snappedf(e.x / 48, .1), snappedf(e.y / 48, .1), e.est, e.morre]))
			if g.estado != "joga": print("   parou ", g.estado, " ", g.get("como")); break
		g.free()
	get_tree().quit()
