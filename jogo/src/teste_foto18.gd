extends Node
## --foto18 1 --fase 1-1: fotos da arte nova dentro das fases
func acha(f: Fase, c: int, n := 0) -> Vector2i:
	var k := 0
	for x in range(14, f.larg - 14): for y in range(8, f.alt - 2): if f.em(x, y) == c and f.em(x, y - 1) == 0:
		if k == n: return Vector2i(x, y)
		k += 1
	return Vector2i(-1, -1)
func tira(n: String) -> void: await get_tree().process_frame; await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_jpg("/tmp/f18_%s.jpg" % n, .9)
func _ready() -> void:
	var p := get_parent(); await get_tree().create_timer(.3).timeout; p.set_physics_process(false)
	if p.arg.foto18 == "8": # tronos: cada chefe sentado, saltando, no golpe e no estouro. --so nome --filme 1 grava tudo
		var so := String(p.arg.get("so", "")); var L := {"trollzito": "1-10", "moneycoach": "2-10", "climatico": "3-10", "teorico": "4-10", "ragegamer": "5-10", "guruzinha": "6-10", "haterzinho": "7-10", "botnet": "8-10", "rainha": "9-10", "tiktreta": "10-8"}
		for b in L:
			if so != "" and not b in so.split(","): continue
			if p.jogo: p.jogo.queue_free()
			p._inicia(L[b]); await get_tree().process_frame; var j: Jogo = p.jogo; j.set_physics_process(false); j.titulo = 0; j.licoes = []; j.dica_t = 0; j.conversou = true; var ay := j.arena_y(); j.r.x = j.arena.x + 200; j.r.y = ay; j.r.chao = true; j.volta = Vector2(j.r.x, ay); j.inim.clear(); j.fila.clear()
			for cn in j.cena.get_connections(): j.cena.disconnect(cn.callable)
			for k in 40: j._physics_process(1.0 / 60)
			var c: Chefe = j.chefe; if c == null: print("FOTO18 SEM CHEFE ", b); continue
			var bate: int = 8 + int(Trono.Q[b].voa) if Trono.Q[b].modo == "esmaga" and b != "haterzinho" else int(Trono.Q[b].bate); var nf := 0; var fim := 0; var alvo := [-1, 22, bate - 6, bate + 6, bate + 24]
			print("FOTO18 ", b, " golpe ", c.golpe, " trono ", c.tron, " arena ", j.arena)
			for k in 60 * (9 if not p.arg.has("luta") else 9 + int(p.arg.luta)):
				Dados.relogio = k / 60.0; j.r.inv = 30; j.cor = 3; j._physics_process(1.0 / 60); var foto := ""
				if c.golpe in ["ocupa", "pose"] and alvo[0] == -1 and k > 20: foto = "0"; alvo[0] = -9
				if c.golpe == "quebra": for z in range(1, 5): if c.et == alvo[z]: foto = str(z)
				if p.arg.has("filme") and k % 2 == 0: j.queue_redraw(); await get_tree().process_frame; await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_jpg("/tmp/filme/%s_%04d.jpg" % [b, nf], .93); nf += 1
				elif foto != "" and not p.arg.has("filme"): j.queue_redraw(); await tira("k_%s_%s" % [b, foto])
				if c.tron.get("foi", false) and not c.ocupado(): fim += 1; if fim == 1: print("FOTO18 luta ", b, " golpe ", c.golpe, " x ", int(c.x), " y ", int(c.y), " chao ", int(ay))
				if fim > (50 if not p.arg.has("luta") else 60 * int(p.arg.luta)): break
		print("FOTO18 fim"); get_tree().quit(); return
	if p.arg.foto18 in ["6", "7"]: # filme do chefe andando, correndo e parado dentro da fase; 7 = desenho de antes
		if p.arg.foto18 == "7": var v: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("/home/claude/rw/sprites_antes_bonecos.json")); v = v.get("meta", v); Dados.meta["ragegamer_anda"] = v["ragegamer_anda"]; Dados.meta.erase("ragegamer_corre"); Dados.meta.erase("ragegamer_parado")
		p._inicia("5-10"); await get_tree().process_frame; var j: Jogo = p.jogo; j.set_physics_process(false); j.titulo = 0; j.licoes = []; j.dica_t = 0; j.mudo = true; j.hud = null if false else j.get("hud")
		var ax := 0.0; var ay := 0.0
		for x in range(20, j.f.larg - 30):
			var g := j.f.chao(x * 48.0, 100, 60); var plano := g < INF
			for z in 26: if absf(j.f.chao((x + z) * 48.0, 100, 60) - g) > 1: plano = false; break
			if plano: ax = x * 48.0; ay = g; break
		if ax == 0.0: ax = j.arena.x; ay = j.arena_y()
		var c := Chefe.novo("ragegamer", ax + 200, ay, false); j.chefe = c; c.golpe = "anda"; c.dir = 1; c.y = ay; j.lutando = true; j.r.x = ax - 3000; j.inim.clear(); j.fila.clear(); var cx := ax - 120.0; var nf := 0
		for k in 60 * 11:
			var seg: float = k / 60.0; c.vx = 85.0 if seg < 4 else (330.0 if seg < 5.6 else (0.0 if seg < 8 else -85.0)); c.golpe = "anda" if seg < 4 or seg >= 5.6 else "investida"; c.ataca = 0; c.dir = 1 if c.vx >= 0 else -1; c.x += c.vx / 60.0; c.t += 1; c.et = 20; c.anima(); j.q += 1; Dados.relogio = seg
			cx = lerpf(cx, clampf(c.x - 480, ax - 100, ax + 26 * 48 - 860), .06); j.cam = Vector2(cx, ay - 400); j.cam_a = j.cam; j.fr = 1.0; j.queue_redraw()
			if k % 2 == 0: await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_jpg("/tmp/filme/%s_%04d.jpg" % [p.arg.foto18, nf], .93); nf += 1
			await get_tree().process_frame
		print("FOTO18 fim"); get_tree().quit(); return
	if p.arg.foto18 == "5": # descida de trenó
		p._inicia("3-14"); await get_tree().process_frame; var j: Jogo = p.jogo; j.set_physics_process(false); j.titulo = 0; j.licoes = []; j.dica_t = 0; j.mudo = false; var c := {"d": 1, "p": false, "c": false, "b": false, "u": false}; j.ctl = c; j.r.x = 69 * 48 - 300; j.r.y = j.f.chao(j.r.x, 200, 60)
		for z in 12: j._physics_process(1.0 / 60)
		await tira("t_0")
		for k in range(1, 9):
			j.r.x = [0, 72, 76, 98, 110, 178, 205, 300, 330][k] * 48.0; j.r.y = j.f.chao(j.r.x, 200 if k != 5 else 1300, 60); j.r.vy = 0; if k in [2, 6]: j.r.y -= 110; j.r.vy = -200.0
			if k > 1: j.am.p = j.r.x - 380.0; j.am.t = 200
			j.cam = Vector2(j.r.x - 480, j.r.y - 330); j.cam_a = j.cam
			for z in 10: j._physics_process(1.0 / 60); j.queue_redraw(); await get_tree().process_frame
			await tira("t_%d" % k)
		print("FOTO18 fim"); get_tree().quit(); return
	if p.arg.foto18 == "4": # blocos que piscam, seta da plataforma fina e o nado do Submarino
		for w in range(1, 11):
			var feito := {}
			for n in range(1, 15):
				var q := "%d-%d" % [w, n]; if not FileAccess.file_exists("res://fases/%s.txt" % q): continue
				var f := Fase.abre(q); var L := []
				if not f.piscas.is_empty() and not feito.has("p"): var k: int = f.piscas.keys()[0]; L.append(["p", Vector2i(k % f.larg, k / f.larg)])
				var a := acha(f, Fase.PLAT, 2); if a.x > 0 and not feito.has("f") and f.chao(a.x * 48 + 24, a.y * 48 + 60, 6) < f.alt * 48 - 60: L.append(["f", a])
				if w == 4 and not feito.has("s"):
					for x in range(20, f.larg - 20): 
						if not feito.has("s"): for y in range(6, f.alt - 6): if f.em(x, y) == Fase.AGUA and f.em(x + 5, y) == Fase.AGUA and f.em(x - 5, y + 3) == Fase.AGUA and f.em(x + 5, y + 3) == Fase.AGUA: L.append(["s", Vector2i(x, y + 2)]); feito["s"] = 1; break
				for z in L:
					feito[z[0]] = 1; if p.jogo: p.jogo.queue_free()
					p._inicia(q); await get_tree().process_frame; var j: Jogo = p.jogo; j.set_physics_process(false); j.titulo = 0; j.licoes = []; j.dica_t = 0; j.mudo = true; var v := Vector2(z[1]) * 48; j.r.x = v.x + 24; j.r.y = v.y + 20; j.q = 140
					if z[0] == "f": j.r.y = f.chao(j.r.x, v.y + 60, 8); j.r.chao = true
					if z[0] == "s": j.r.poder = "submarino"; j.r.molhado = true; j.r.vx = 180; j.r.vy = 0
					for qd in (8 if z[0] == "s" else 1):
						if z[0] == "s": j.nado_f = qd + .1; j.q += 9; j.r.vx = 180.0 if qd < 4 else 0.0; j.r.vy = 0.0 if qd < 4 else (-180.0 if qd < 6 else 200.0); for h in 10: j.q += 1; j.queue_redraw(); await get_tree().process_frame
						for i in 3: j._marca(); j.cam = v - Vector2(480, 290); j.cam_a = j.cam; j.fr = 1.0; j.queue_redraw()
						await tira("%s_%d" % [z[0], w if z[0] != "s" else 20 + qd])
		print("FOTO18 fim"); get_tree().quit(); return
	for w in (range(1, 11) if p.arg.foto18 == "1" else []):
		for c in [[Fase.ESPINHO, "esp"], [Fase.CANHAO_E, "can"], [Fase.LAVA, "liq"]]:
			if c[1] == "liq" and w != 3 and w != 5: continue
			for n in range(1, 15):
				var q := "%d-%d" % [w, n]; if not FileAccess.file_exists("res://fases/%s.txt" % q): continue
				var f := Fase.abre(q); var a := acha(f, c[0], 1); if a.x < 0: continue
				if p.jogo: p.jogo.queue_free()
				p._inicia(q); await get_tree().process_frame; var j: Jogo = p.jogo; j.set_physics_process(false); j.titulo = 0; j.mudo = true; j.r.x = a.x * 48 - 90; j.r.y = a.y * 48.0; j.r.inv = 0; j.q = 140
				for i in 3: j._marca(); j.cam = Vector2(a.x * 48 - 480, a.y * 48 - 330); j.cam_a = j.cam; j.fr = 1.0; j.queue_redraw()
				await tira("%s_%d" % [c[1], w]); break
	for c in ([["1-7", "int1"], ["2-7", "int2"], ["3-7", "int3"], ["4-7", "int4"], ["7-5", "int7"], ["8-7", "int8"]] if p.arg.foto18 == "3" else []) + [["2-9", "tap"], ["1-4", "xic"], ["4-2", "flor"], ["8-1", "lamp"], ["8-2", "lamp2"], ["8-3", "lamp3"], ["1-1", "band"]]:
		if p.jogo: p.jogo.queue_free()
		p._inicia(c[0]); await get_tree().process_frame; var j: Jogo = p.jogo; j.set_physics_process(false); j.titulo = 0; j.mudo = true; var a := Vector2(-1, 0)
		match c[1]:
			"tap", "xic": for z in j.f.plats: if z.k == "M" and (c[1] == "tap" or j._tem_liq(z)): a = Vector2(z.x, z.y); break
			"flor": a = Vector2(j.f.flores[0].x, j.f.flores[0].y); j.flor = {"f": j.f.flores[0], "t": 30, "n": 2, "ap": false}
			"band": a = j.f.bandeiras[0]
			"int1", "int2", "int3", "int4", "int7", "int8": a = Vector2(j.r.x + 700, j.f.chao(j.r.x + 700, j.r.y - 150, 12))
			_: var b := acha(j.f, Fase.TERMINAL); a = Vector2(b.x * 48, b.y * 48); if b.x > 0: j.lampadas[b.y * j.f.larg + b.x] = 0
		print("FOTO18 ", c, a); if a.x < 0: continue
		j.r.x = a.x; j.r.y = a.y; j.q = 140; for i in 3: j._marca(); j.cam = Vector2(a.x - 480, a.y - 330); j.cam_a = j.cam; j.fr = 1.0; j.queue_redraw()
		await tira(c[1])
	p.jogo.queue_free(); p._inicia("1-1"); await get_tree().process_frame; var j: Jogo = p.jogo; j.set_physics_process(false); j.titulo = 0; j.licoes = []; j.dica_t = 0; var L := []
	for k in ["fogo", "pinguim", "raio", "bode", "espinho", "falta de ar", "slime", "areia", "corvo"]: for e in [24, 110, 190]: L.append(["", "morto", k, e])
	for e in range(0, 22, 2): L.append(["ninja", "giro", "", e])
	for fm in ["", "cabeludo", "capa", "gigante", "mini"]: L.append([fm, "olha", "", 0])
	for e in [3, 12]: L.append(["ninja", "parede", "", e]); L.append(["ninja", "baixo", "", e])
	var W := Image.create(200 * 10, 170 * 6, false, Image.FORMAT_RGB8); var i := 0
	for z in L:
		var r := Ricky.new(); r.poder = z[0]; r.x = 600; r.y = j.f.chao(600, 200, 40); r.chao = true; r.dir = 1; j.r = r; j.estado = "joga"; j.causa = ""; j.fx.clear()
		match z[1]:
			"morto": j.estado = "morto"; j.causa = z[2]; j.et = z[3]; j.pousou = 44 if z[3] > 44 else 0; r.chao = z[3] > 44; r.y -= 0 if r.chao else 60; j.caiu = false
			"giro": r.giro = Ricky.NINJA_T - z[3]
			"olha": r.olha = -40
			"parede": r.chao = false; r.parede = 1; r.y -= 60
			"baixo": r.agachado = true; r.baixo = Ricky.BAIXO_T - z[3]
		for v in 3: j._marca(); j.cam = Vector2(r.x - 480, r.y - 380); j.cam_a = j.cam; j.fr = 1.0; j.queue_redraw()
		await get_tree().process_frame; await RenderingServer.frame_post_draw; var im := get_viewport().get_texture().get_image(); im.convert(Image.FORMAT_RGB8); W.blit_rect(im, Rect2i(380, 250, 200, 170), Vector2i(i % 10 * 200, i / 10 * 170)); i += 1
	W.save_png("/tmp/f18_poses.png"); print("FOTO18 ok"); get_tree().quit()
