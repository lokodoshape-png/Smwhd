extends Node
## --superteste 1: cada especial ativa, cumpre o papel, só vale 2 vezes, recarrega devagar e respeita o limite no chefe
var ok := 0; var ruim := 0; const CH := 20 * 48
func e(c: bool, n: String) -> void: print(("SUPER ok   " if c else "SUPER FALHA ") + n); ok += 1 if c else 0; ruim += 0 if c else 1
func novo(p: String, muro := false) -> Jogo:
	var g := Jogo.new(); g.mudo = true; g.monta("1-1"); g.licoes = []; g.f.t.clear(); g.f.alt = 0
	for z in [g.f.moedas, g.f.joias, g.f.bandeiras, g.f.molas, g.f.plats, g.f.jatos, g.f.peds, g.f.canhoes, g.f.rodas, g.inim, g.fila, g.f.oc]: z.clear()
	g.f.inimigos.clear(); g.f.segredo = Vector2(1e9, 0); g.f.chave = Vector2(1e9, 0); var v := ".".repeat(60); g.f.larg = 60
	for i in 20: g.f._linha("#" + v.substr(0, 28 if muro else 58) + ("#" + v.substr(0, 29) if muro else "") + "#")
	for i in 2: g.f._linha("#".repeat(60))
	g.f.saida = Vector2(1e9, 0); g.r.x = 1200; g.r.y = CH; g.r.inv = 0; g.r.estrela = 0; g.estado = "joga"; g.titulo = 0; g.tela = Vector2(960, 540); g.cam = Vector2(720, 460)
	if p != "": g.veste(p)
	g.transf = 0; g.r.inv = 0; if p == "gigante": g.r.forma_t = 99999
	solta(g, 10); return g
func solta(g: Jogo, n: int, d := 0, pu := false) -> void:
	for i in n: g.ctl = {"d": d, "p": pu, "c": false, "b": false, "u": false}; g.passo()
func usa(g: Jogo) -> bool:
	for i in 10: g.ctl = {"d": 0, "p": false, "c": false, "b": true, "u": false}; g.passo()
	g.ctl = {"d": 0, "p": false, "c": false, "b": false, "u": false, "e": true}; g.passo(); return g.sup != null
func bicho(g: Jogo, fam: String, dx: float, dy := 0.0) -> Inimigo: var i := Inimigo.novo(fam, g.r.x + dx, CH + dy); g.inim.append(i); return i
func _ready() -> void:
	await get_tree().process_frame
	if get_parent().arg.get("superteste", "1") in ["foto", "filme"]: await fotos(); return
	Dados.nova(-1, false)
	for p: String in Super.TAB:
		var n: String = p if p != "" else "ricky"; var g := novo(p); var bs := [bicho(g, "cogumelo", 180), bicho(g, "cogumelo", -230), bicho(g, "quartzo", 300)]; var hp: int = bs[2].hp
		g.cor = 2; Dados.jog.moedas = 0; e(usa(g), n + ": ativa"); var maxt := 0; var fora := 0; var dentro := 0; var gel := 0; var c0 := g.cor; var danos0: int = g.danos; var parou := 0.0; var x0 := g.r.x; var tocou := false
		while g.sup != null and maxt < 900:
			maxt += 1; var d := 1 if maxt > 60 and p in ["cabeludo", "capa", "blindado"] else 0; if p == "blindado" and maxt > 200: d = -1
			solta(g, 1, d, p == "capa" and (maxt > 200 and maxt < 330)); if g.f.duro_em(g.r.x, g.r.y - 20): dentro += 1
			if g.r.y < g.cam.y + 40 or g.r.x < g.cam.x or g.r.x > g.cam.x + 960: fora += 1
			for b in bs: if b.gelo > 0: gel += 1
			if g.sup != null and g.sup.parado(): parou = maxf(parou, absf(g.r.x - x0))
		var mortos: int = bs.filter(func(b): return b.morre > 0 or b.some).size()
		e(maxt < 700, "%s: termina sozinho (%d quadros)" % [n, maxt]); e(dentro == 0, n + ": nunca entra na parede"); e(fora == 0, "%s: não sai da tela (%d)" % [n, fora]); e(g.danos == danos0, n + ": não leva dano durante"); e(parou < 3 or p == "", "%s: parado quando deve (%.1f)" % [n, parou])
		if p == "gelo": e(gel > 600 and mortos == 0, "gelo: congela sem matar (%d)" % gel)
		elif p == "nuvem": e(g.cor == mini(4, Loja.coracoes()) and g.escudo, "nuvem: cura e dá escudo (%d)" % g.cor)
		elif p in ["capa", "blindado", "mini", "cabeludo", "mineiro", ""]: e(mortos >= 1, "%s: derruba quem encosta (%d de 3)" % [n, mortos])
		else: e(mortos >= 2, "%s: limpa a tela (%d de 3)" % [n, mortos])
		g.inim.clear(); solta(g, 60); e(g.r.trava <= 0 and g.estado == "joga", n + ": devolve o controle"); var xx := g.r.x; solta(g, 30, 1 if xx < 2400 else -1); e(absf(g.r.x - xx) > 30, n + ": anda depois")
		solta(g, 60); e(not usa(g), n + ": não repete sem recarga"); g.r.esp_t = 0; solta(g, 120)
		if p == "gigante": g.r.forma_t = 99999
		e(usa(g), n + ": segundo uso"); while g.sup != null: solta(g, 1)
		g.r.esp_t = 0; solta(g, 120); e(not usa(g), n + ": só 2 por fase"); g.free()
		# tiros, parede e chefe
		g = novo(p, true); usa(g); var t2 := 0; dentro = 0
		while g.sup != null and t2 < 900: t2 += 1; solta(g, 1, 1); if g.f.duro_em(g.r.x + g.r.w * .4, g.r.y - 20): dentro += 1
		e(dentro == 0, n + ": respeita o muro"); g.free()
	for p: String in Super.TAB:
		for id in ["trollzito", "botnet", "tiktreta"]:
			var g := Jogo.new(); g.mudo = true; var fs: String = {"trollzito": "1-10", "botnet": "8-10", "tiktreta": "10-8"}[id]; pass
			g.monta(fs); g.titulo = 0; g.estado = "joga"; g.tela = Vector2(960, 540); g.transf = 0; if p != "": g.veste(p)
			g.transf = 0; g.r.x = g.arena.x + 260; g.r.y = g.arena_y(); if p == "gigante": g.r.forma_t = 99999
			var lim := 0; while (g.chefe == null or g.chefe.ocupado() or not g.lutando or g.chefe.inv > 0) and lim < 1500: lim += 1; g.r.inv = 9; g.cor = 5; solta(g, 1)
			if g.chefe == null: print("SUPER aviso sem chefe ", fs); g.free(); continue
			g.r.inv = 200; solta(g, 40); var h0: int = g.chefe.hp; g.r.esp_t = 0; var foi := false
			for z in 60: if usa(g): foi = true; break
			var lq := 0; while g.sup != null and lq < 900: lq += 1; g.cor = 5; solta(g, 1)
			var tirou: int = h0 - g.chefe.hp; e(foi and tirou <= (1 if id == "trollzito" else 2), "%s no %s: tirou %d de %d" % [p if p != "" else "ricky", id, tirou, h0]); g.free()
	print("SUPER ok=%d falhas=%d" % [ok, ruim]); get_tree().quit()
## --superteste foto --fase 3-2: retrato de cada especial na fase de verdade, com inimigos em volta
func fotos() -> void:
	var pr = get_parent(); await get_tree().create_timer(1.0).timeout; var g: Jogo = pr.jogo; g.titulo = 0; var x0 := g.r.x + 330; var so: String = pr.arg.get("so", "")
	for p: String in Super.TAB:
		var n: String = p if p != "" else "ricky"; if so != "" and not n in so.split(","): continue
		g.r.x = x0; g.r.y = g.f.chao(x0, 200.0, 20); g.r.vy = 0; g.r.esp_t = 0; g.r.esp_fim = false; g.esp_usos = 0; g.sup = null; g.cor = 3; g.r.poder = p; Dados.jog.poder = p; g.r.w = 56.0 if p == "gigante" else g.r.w; g.transf = 0; g.inim.clear(); g.fila.clear(); g.r.inv = 0
		for d in [-250, -130, 150, 260, 360]: var c: float = g.f.chao(x0 + d, 200.0, 20); if c < INF: g.inim.append(Inimigo.novo(["cogumelo", "quartzo", "slime"][absi(d) % 3], x0 + d, c - 2))
		await get_tree().create_timer(.5).timeout; g._especial(p); g.r.esp_a = 30; g.r.esp_t = Super.RECARGA; var k := 0
		if pr.arg.superteste == "filme":
			var tq := 0; var ks: Array = {"cabeludo": [KEY_LEFT], "blindado": [KEY_LEFT], "capa": [KEY_LEFT, KEY_SPACE]}.get(p, [])
			while g.sup != null:
				tq += 1
				for c in ks: _tecla(c if tq < 150 or c == KEY_SPACE else KEY_RIGHT, tq > 40 and tq % 190 < 170)
				await get_tree().process_frame
			for c in [KEY_LEFT, KEY_RIGHT, KEY_SPACE]: _tecla(c, false)
			for z in 50: await get_tree().process_frame
		while g.sup != null and k < 6: await get_tree().create_timer(float(g.sup.d.dur) / 60 / 6.5).timeout; await pr.foto("/tmp/sup_%s_%d.png" % [n, k]); k += 1
		while g.sup != null: await get_tree().process_frame
	get_tree().quit()

func _tecla(c: int, on: bool) -> void: var e := InputEventKey.new(); e.keycode = c; e.physical_keycode = c; e.pressed = on; Input.parse_input_event(e)
