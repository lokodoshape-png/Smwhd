extends Node
## --nascteste 1: põe o Riky em cima da nascente de cada mundo e mede o efeito de verdade, no mesmo passo de física do jogo
var j: Jogo; var ok := 0; var ruim := 0
func diz(c: bool, t: String) -> void:
	if c: ok += 1; print("NASC ok    ", t)
	else: ruim += 1; print("NASC FALHA ", t)
func abre(p, id: String) -> Dictionary:
	Dados.nova(-1, false)
	if p.jogo: p.jogo.queue_free()
	p._inicia(id); await get_tree().process_frame; j = p.jogo; j.titulo = 0; j.licoes = []; j.set_physics_process(false); j.inim.clear(); j.fila.clear(); j.estado = "joga"
	var jt: Dictionary = {}
	for z in j.f.jatos: if jt.is_empty() and Nascente.teto(j.f, z) > 300: jt = z
	return jt if not jt.is_empty() else j.f.jatos[0]
## deixa o relógio no começo do jorro e o Riky parado na boca
func poe(jt: Dictionary, pod := "", fase := 126) -> void:
	var r := j.r; j.q = posmod(fase - int(jt.f), 180) + 180; r.x = jt.x; r.y = jt.y; r.vx = 0; r.vy = 0; r.chao = true; r.inv = 0; r.estrela = 0; r.poder = pod; j.cor = 3; j.danos = 0; j.estado = "joga"; r.jat_p = 0; r.pesado = 0; r.grude = 0; r.leve = 0; r.congel = 0; r.lancado = 0; r.trava = 0; r.bunda = 0; r.plat = null; r.agachado = false; j.escudo = false; j.congela_t = 0
func anda(n: int, c := {}) -> Dictionary:
	var m := {"topo": j.r.y, "x0": j.r.x, "vmax": 0.0, "gelo": 0}
	for i in n:
		j.inim.clear(); j.fila.clear(); j.ctl = {"d": c.get("d", 0), "p": c.get("p", false) if not c.has("pp") else i % int(c.pp) < 2, "c": c.get("c", false), "b": false, "u": false}; j.passo()
		if j.estado == "morto": break
		m.topo = minf(m.topo, j.r.y); m.vmax = maxf(m.vmax, absf(j.r.vx)); m.gelo += 1 if j.r.congel > 0 else 0
	return m
func pulo(n := 70) -> float: # altura de um pulo cheio, longe do jato
	for i in 40: j.ctl = {"d": 0, "p": false, "c": false, "b": false, "u": false}; j.passo(); if j.r.chao: break
	var y0 := j.r.y; var t := y0
	for i in n: j.ctl = {"d": 0, "p": true, "c": false, "b": false, "u": false}; j.passo(); t = minf(t, j.r.y)
	return y0 - t
func florfilme(p) -> void:
	DirAccess.make_dir_recursive_absolute("/tmp/ff"); Dados.nova(-1, false)
	if p.jogo: p.jogo.queue_free()
	p._inicia("4-2"); await get_tree().process_frame; j = p.jogo; j.titulo = 0; j.licoes = []; j.set_physics_process(false); j.set_process(false); j.estado = "joga"; var fl: Dictionary = j.f.flores[0]; fl.t = 0; var r := j.r; r.x = fl.x - 105; r.y = fl.y; r.chao = true; Dados.jog.viu_flor2 = true; var t0 := 0
	for i in 190:
		for z in 2:
			var pr := not j.flor.is_empty(); t0 = t0 + 1 if pr else 0; var c := {"d": 1 if not pr and fl.t == 0 and i < 90 else 0, "p": pr and t0 > 50 and t0 % 34 < 4, "c": pr and t0 > 50 and (t0 + 17) % 34 < 4, "b": false, "u": false}
			if pr: c.d = [1, -1, 1, 0, -1][j.flor.n % 5]
			j.inim.clear(); j.fila.clear(); j.ctl = c; j.passo()
		j.cam = Vector2(clampf(fl.x - j.tela.x * .5, 0, maxf(0, j.f.larg * 48 - j.tela.x)), clampf(fl.y - j.tela.y * .68, 0, maxf(0, j.f.alt * 48 - j.tela.y))); j.cam_a = j.cam; j.treme = 0; j.titulo = 0; j.aviso_t = 0; j.dica_t = 0; j.queue_redraw(); await get_tree().process_frame; await RenderingServer.frame_post_draw
		var im := get_viewport().get_texture().get_image(); var e: float = im.get_width() / j.tela.x; var c_: Vector2 = (Vector2(fl.x, fl.y - 100) - j.cam) * e; var tm := Vector2i(Vector2(500, 300) * e); im.get_region(Rect2i(Vector2i(c_) - tm / 2, tm).intersection(Rect2i(Vector2i.ZERO, im.get_size()))).save_jpg("/tmp/ff/%03d.jpg" % i, .92)
	print("FFILME"); get_tree().quit()
func _flor(p) -> void:
	if p.jogo: p.jogo.queue_free()
	p._inicia("4-2"); await get_tree().process_frame; j = p.jogo; j.titulo = 0; j.licoes = []; j.set_physics_process(false); j.estado = "joga"; var fl: Dictionary = j.f.flores[0]; var r := j.r
	var volta := func(dx: float, dy: float, vy: float) -> void: fl.t = 0; j.flor = {}; r.x = fl.x + dx; r.y = fl.y + dy; r.vx = 0; r.vy = vy; r.chao = dy == 0; r.dir = 1; r.inv = 0; r.trava = 0; r.poder = ""; r.estrela = 0; j.cor = 3; j.danos = 0; j.estado = "joga"; r.giro_t = 0; r.bunda = 0
	var um := func(c: Dictionary) -> void: j.inim.clear(); j.fila.clear(); j.tiros.clear(); j.ctl = {"d": c.get("d", 0), "p": c.get("p", false), "c": c.get("c", false), "b": false, "u": false}; j.passo()
	volta.call(-70.0, 0.0, 0.0); var n := 0
	while j.flor.is_empty() and n < 80: um.call({"d": 1}); n += 1
	diz(not j.flor.is_empty(), "flor pega quem anda até ela"); var tr := 0.0; var xa := r.x
	for i in 12: um.call({}); tr = maxf(tr, absf(r.x - xa)); xa = r.x
	diz(tr < 14 and absf(r.x - fl.x) < 1, "puxa para o meio sem pulo brusco (maior passo %d px)" % tr)
	for modo in ["p", "c"]:
		if modo == "c": volta.call(0.0, -90.0, 200.0); for i in 40: if j.flor.is_empty(): um.call({})
		if modo == "c": diz(not j.flor.is_empty(), "flor pega quem cai em cima"); for i in 12: um.call({})
		var t := 0
		while not j.flor.is_empty() and t < 100: um.call({modo: t % 6 < 2}); t += 1
		var vx := r.vx; var topo := r.y; for i in 30: um.call({}); topo = minf(topo, r.y)
		diz(t < 70 and j.danos == 0 and vx < -100 and topo < fl.y - 110, "%s solta em %d quadros, mortal para trás, sem dano" % ["pulo" if modo == "p" else "soco", t])
		for i in 130: um.call({})
	volta.call(0.0, 0.0, 0.0); for i in 190: um.call({})
	diz(j.flor.is_empty() and j.danos == 1, "quem não reage leva uma mordida só"); diz(not j.f.duro_em(r.x, r.y - 10), "cospe em lugar livre")
## --nascfilme 1-3[,2-3]: entra andando, sente o efeito e sai -> /tmp/nf/<fase>_%03d.jpg
func filme(p, ids: String) -> void:
	DirAccess.make_dir_recursive_absolute("/tmp/nf")
	for id in ids.split(","):
		var jt := await abre(p, id); poe(jt, "", 84); j.r.x = jt.x - 190; j.r.y = jt.y; j.r.dir = 1; j.set_process(false); var w := j.mundo_nasc(); Dados.jog["nasc"] = range(11); j.r.passos = 0
		for i in 118:
			for z in 2:
				var d := 1; var pu := false; var dx: float = j.r.x - jt.x
				if w in [1, 6, 7] and absf(dx) < 12 and i < 62: d = 0
				if w == 1 and i > 58 and i < 66 and j.r.y < jt.y - 90: pu = true
				if w in [7, 4, 2] and dx > 60 and dx < 130: pu = true
				if w == 3: pu = i % 9 < 2 and j.r.congel > 0 and i > 50
				j.inim.clear(); j.fila.clear(); j.ctl = {"d": d, "p": pu, "c": false, "b": false, "u": false}; p._physics_process(1.0 / 60); j.ctl = {"d": d, "p": pu, "c": false, "b": false, "u": false}; if not p.is_physics_processing(): j.passo()
			j.cam = Vector2(clampf(jt.x - j.tela.x * .5, 0, maxf(0, j.f.larg * 48 - j.tela.x)), clampf(jt.y - j.tela.y * .68, 0, maxf(0, j.f.alt * 48 - j.tela.y))); j.cam_a = j.cam; j.treme = 0; j.titulo = 0; j.aviso_t = 0; j.dica_t = 0; j.queue_redraw(); await get_tree().process_frame; await RenderingServer.frame_post_draw
			var im := get_viewport().get_texture().get_image(); var e: float = im.get_width() / j.tela.x; var c: Vector2 = (Vector2(jt.x, jt.y - 118) - j.cam) * e; var tm := Vector2i(Vector2(500, 300) * e); var q := im.get_region(Rect2i(Vector2i(c) - tm / 2, tm).intersection(Rect2i(Vector2i.ZERO, im.get_size()))); q.save_jpg("/tmp/nf/%s_%03d.jpg" % [id, i], .92)
		print("NFILME ", id)
	get_tree().quit()
func _ready() -> void:
	var p := get_parent(); p.set_physics_process(false); await get_tree().create_timer(.3).timeout
	if p.arg.has("nascfilme"): filme(p, str(p.arg.nascfilme)); return
	if p.arg.has("florfilme"): florfilme(p); return
	if str(p.arg.nascteste) == "flor": await _flor(p); print("NASCENTES ok=", ok, " falhas=", ruim); get_tree().quit(); return
	var F := {1: "1-3", 2: "2-3", 3: "3-2", 4: "4-5", 5: "5-7", 6: "6-12", 7: "7-3", 8: "8-2", 9: "9-3", 10: "10-3"}
	var base := 0.0
	for w in F:
		var jt := await abre(p, F[w]); diz(j.mundo_nasc() == w, "mundo %d usa a nascente certa" % w); poe(jt, "", 10); var livre := pulo(); if base == 0.0: base = livre
		poe(jt); var m := anda(40); var sobe: float = jt.y - m.topo; var fe := j.danos
		match w:
			1:
				diz(sobe > 130 and fe == 0, "água sobe o Riky %d px sem dano" % sobe); poe(jt); anda(30); var y1 := j.r.y; var t := y1
				for i in 40: j.ctl = {"d": 0, "p": i > 1, "c": false, "b": false, "u": false}; j.passo(); t = minf(t, j.r.y)
				diz(y1 - t > 90, "dá para pular de cima da água (+%d px)" % (y1 - t)); poe(jt); anda(90); diz(j.r.chao or j.r.y > jt.y - 30, "quando a água baixa, ele desce junto")
			2:
				diz(fe == 0 and j.r.pesado > 0, "areia gruda sem dano"); poe(jt, "", 10); j.r.pesado = 150; var a := anda(60, {"d": 1, "c": true}); poe(jt, "", 10); var b := anda(60, {"d": 1, "c": true}); diz(a.vmax < b.vmax * .65, "areia deixa lento: %d contra %d" % [a.vmax, b.vmax]); j.r.pesado = 3; anda(5); diz(j.r.pesado == 0, "o efeito da areia passa")
			3:
				diz(fe == 0 and m.gelo > 20, "gelo congela sem dano (%d quadros)" % m.gelo); poe(jt); var s := anda(140); poe(jt); var ap := anda(140, {"pp": 5}); diz(ap.gelo < s.gelo * .6, "apertar pular quebra antes: %d contra %d quadros" % [ap.gelo, s.gelo]); poe(jt, "gelo"); var g := anda(40); diz(g.gelo == 0, "quem tem o poder do gelo não congela"); poe(jt); anda(12); var c0 := j.cor; j.machuca("espinho"); diz(j.cor == c0 and j.r.congel == 0, "o bloco aguenta um golpe no lugar dele")
			4: diz(fe == 0 and j.r.grude > 0, "gosma prende sem dano"); poe(jt, "", 10); j.r.grude = 150; var h := pulo(); diz(h < livre * .6, "o pulo sai fraco: %d contra %d px" % [h, livre])
			5, 9: diz(fe == 1, "queima uma vez só"); poe(jt, "cabeludo"); anda(40); diz(j.danos == 0 and j.r.poder == "cabeludo", "o Cabeludo passa ileso")
			6: diz(sobe > 190 and fe == 0, "vento arremessa %d px sem dano" % sobe); poe(jt); var mm := anda(140); diz(j.r.y > jt.y - 60, "depois ele volta ao chão")
			7: diz(fe == 0 and j.r.leve > 0, "cristal deixa leve sem dano"); poe(jt, "", 10); j.r.leve = 210; var h := pulo(110); diz(h > livre * 1.5, "o pulo vai mais alto: %d contra %d px" % [h, livre])
			8: diz(fe == 1 and sobe > 60, "vapor queima e joga %d px para cima" % sobe)
			10: diz(fe == 1, "raio dá choque uma vez"); poe(jt, "eletrico"); anda(40); diz(j.danos == 0 and j.r.poder == "eletrico", "com o poder elétrico passa ileso")
		poe(jt, "", 10); anda(60); diz(j.danos == 0 and j.r.congel + j.r.pesado + j.r.grude + j.r.leve == 0, "apagada, a nascente não faz nada")
		poe(jt, "", 96); anda(24); diz(j.danos == 0, "no aviso ainda dá tempo de sair")
		diz(Nascente.borda(j.f, jt.x, jt.y) < jt.y - 11 and Nascente.borda(j.f, jt.x + 40, jt.y) == jt.y, "a borda de pedra vira degrau"); var an: float = jt.y; var salto := 0.0
		for k in range(-50, 51): var b := Nascente.borda(j.f, jt.x + k, jt.y); if k > -50: salto = maxf(salto, absf(b - an)); an = b
		diz(salto < 2.5, "o degrau é suave (maior passo %.1f px)" % salto)
	# todas as fases: teto, e ninguém entra na parede com o empurrão
	var tt := 0; var baixos := 0; var preso := 0; var nf := 0
	for arq in DirAccess.get_files_at("res://fases"):
		if not arq.ends_with(".txt"): continue
		var id := arq.get_basename(); var f := Fase.abre(id); if f == null or f.jatos.is_empty() or id.get_slice_count("-") != 2: continue
		nf += 1; await abre(p, id)
		for jt in j.f.jatos:
			tt += 1; var te := Nascente.teto(j.f, jt); if te < 174: baixos += 1
			for q_ in 180: if Nascente.alto(j.f, jt, j.mundo_nasc(), q_) > te + .1: diz(false, "%s jato passa do teto" % id); break
			poe(jt)
			for i in 100:
				j.inim.clear(); j.fila.clear(); j.ctl = {"d": 0, "p": i % 20 < 8, "c": false, "b": false, "u": false}; j.passo(); j.cor = 3; if j.estado != "joga": break
				if j.f.duro_em(j.r.x, j.r.y - 10) or j.f.duro_em(j.r.x, j.r.y - j.r.h + 8): preso += 1; print("   preso ", id, " ", jt.x / 48, ",", jt.y / 48, " q ", i); break
	diz(preso == 0, "%d nascentes em %d fases (%d com teto baixo): ninguém entra na parede" % [tt, nf, baixos])
	# a flor: engole andando e caindo, some com ele, solta com pulo e com soco, morde quem não reage, e o mortal é para trás
	Dados.nova(-1, false); await abre(p, "1-3") if Fase.abre("4-2").flores.is_empty() else await _flor(p)
	# inimigo na água e bola de fogo
	var a1 := await abre(p, "1-3"); poe(a1); j.r.x = a1.x - 200; var e := Inimigo.new(); print("NASCENTES ok=", ok, " falhas=", ruim); get_tree().quit()
