extends Node
## --bundateste 1 [--filme 1] [--so gelo,ninja]: bundada de verdade em cada transformação com inimigos dos dois lados; confere golpe, desenho e fim. Depois passa as 78 famílias.
func _ready() -> void:
	var p := get_parent(); p.set_physics_process(false); await get_tree().create_timer(.3).timeout; var ok := 0; var ruim := 0; var filme: bool = p.arg.has("filme"); DirAccess.make_dir_recursive_absolute("/tmp/bu")
	var fams: Array = Inimigo.TAB.keys() + Inimigo2.TAB.keys(); var P: Array = Bundada.PAR.keys(); if p.arg.has("so"): P = P.filter(func(z): return z in str(p.arg.so).split(","))
	var pares := [["cogumelo", "slime"], ["lobo", "besouro"], ["cogumelo", "pinguim"], ["patrulha", "quartzo"], ["escaravelho", "slime"], ["lobo", "sorvete"], ["cbtv", "slime"], ["cogumelo", "cacto"], ["camaleao", "cbninja"], ["caranguejo", "pinguim"], ["elefante", "sorvete"], ["cogumelo", "bode"]]; var n := 0
	for pod in P:
		var j: Jogo = await _abre(p); var r := j.r; r.poder = pod; j.cor = 1; j.aviso_t = 0
		_planta(j); for i in 40: j.inim.clear(); j.ctl = {"d": 0, "p": false, "c": false, "b": false, "u": false}; r.inv = 0; j.passo()
		if pod in ["gigante", "mini"]: r.poder = pod; r.forma_t = 900
		var par: Array = pares[P.find(pod) % pares.size()]; var es := []
		for z in 2: var e := Inimigo.novo(par[z], r.x + [-1, 1][z] * minf(66.0, Bundada.raio(pod) * .62 + 14), r.y); e.hp = 1; e.dir = [1, -1][z]; j.inim.append(e); es.append(e)
		var x0 := r.x; var y0 := r.y; var bateu := -1; var sem := 0
		for i in 130:
			for e in es: if e.morre == 0: e.inv = 0; e.x = x0 + signf(e.x - x0) * minf(66.0, Bundada.raio(pod) * .62 + 14); e.vx = 0; e.ataca = 0; e.t = 5
			r.inv = 2; j.ctl = {"d": 0, "p": i < 14, "c": false, "b": i > 15 and i < 24, "u": false}; j.passo()
			if bateu < 0 and es[0].morre > 0: bateu = i
			for e in es: if e.morre > 0 and e.como == "esmaga" and not Dados.meta.has("es_" + e.fam): sem += 1
			if filme and i % 2 == 0: await _foto(j, Vector2(x0, y0 - 70), Vector2(430, 230), "/tmp/bu/%s_%03d.jpg" % [pod if pod != "" else "normal", i / 2])
		var fim: bool = not es[0] in j.inim and not es[1] in j.inim; var bom: bool = bateu > 0 and sem == 0 and fim and es[0].como == "esmaga" and es[1].como == "esmaga"
		if bom: ok += 1
		else: ruim += 1
		print("BUNDADA ", "ok    " if bom else "FALHA ", pod if pod != "" else "normal", " bateu ", bateu, " fim ", fim, " ", es[0].como, " ", es[1].como, " ", par)
	if not p.arg.has("so"):
		var j2: Jogo = await _abre(p); _planta(j2); for i in 40: j2.inim.clear(); j2.ctl = {"d": 0, "p": false, "c": false, "b": false, "u": false}; j2.passo()
		for fa in fams:
			var e := Inimigo.novo(fa, j2.r.x + 120, j2.r.y); e.hp = 1; e.x0 = e.x; j2.inim = [e]; j2.r.bunda = 1; e.qm = e.quadro() if e.quadro()[0] != "" else [fa + "_anda", 0]; Morte.comeca(j2, e, "pisao"); j2.r.bunda = 0; var q := 0
			while e in j2.inim and q < 90: j2.passo(); q += 1; j2.queue_redraw(); await get_tree().process_frame
			if Dados.meta.has("es_" + fa) and not e in j2.inim: ok += 1
			else: ruim += 1; print("BUNDADA FALHA família ", fa)
			n += 1
	print("BUNDADAS ok=", ok, " falhas=", ruim, " familias=", n); get_tree().quit()
func _planta(j: Jogo) -> void: # acha um trecho plano e livre
	for x in range(8, j.f.larg - 8):
		for y in range(6, j.f.alt - 2):
			var bom := true
			for z in range(-5, 6):
				if not j.f.duro_em((x + z) * 48 + 24, y * 48 + 8) or j.f.em(x + z, y) in [Fase.RAMPA_E, Fase.RAMPA_D]: bom = false; break
				for k in range(1, 6): if j.f.em(x + z, y - k) != 0: bom = false; break
				if not bom: break
			if bom: j.r.x = x * 48 + 24; j.r.y = y * 48; j.r.vx = 0; j.r.vy = 0; j.r.chao = true; return
func _abre(p) -> Jogo:
	Dados.nova(-1, false)
	if p.jogo: p.jogo.queue_free()
	p._inicia("1-2"); await get_tree().process_frame; var j: Jogo = p.jogo; j.titulo = 0; j.licoes = []; j.set_physics_process(false); j.set_process(false); j.estado = "joga"; return j
func _foto(j: Jogo, c: Vector2, t: Vector2, arq: String) -> void:
	j.cam = Vector2(clampf(c.x - j.tela.x * .5, 0, maxf(0, j.f.larg * 48 - j.tela.x)), clampf(c.y + 70 - j.tela.y * .68, 0, maxf(0, j.f.alt * 48 - j.tela.y))); j.cam_a = j.cam; j.aviso_t = 0; j.queue_redraw(); await get_tree().process_frame; await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image(); var e: float = im.get_width() / j.tela.x; var cc: Vector2 = (c - j.cam) * e; var tm := Vector2i(t * e); im.get_region(Rect2i(Vector2i(cc) - tm / 2, tm).intersection(Rect2i(Vector2i.ZERO, im.get_size()))).save_jpg(arq, .92)
