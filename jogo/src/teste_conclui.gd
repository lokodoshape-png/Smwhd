extends Node
## --conclui ids: prova de término. Acha o caminho até o fim com a física de verdade e joga a fase inteira no jogo de verdade
## (inimigos, plataformas andando, chaves, chefe), replanejando cada trecho a partir de onde o Riky está mesmo.
var pr; var R; var g: Jogo; var rb: Robo; var cam := []; var i := 1; var plano := []; var f2: Fase; var chave_mapa := ""; var lento := 0
const N := {"d": 0, "p": false, "c": false, "b": false, "u": false}
func _ready() -> void:
	pr = get_parent(); pr.set_physics_process(false); R = load("res://src/teste_rota.gd").new(); R.arg = {}; var ok := 0; var ids: PackedStringArray = pr.arg.conclui.split(",")
	for id in ids:
		var t0 := Time.get_ticks_msec(); Dados.nova(-1, false); var e: Dictionary = R.explora(id)
		if e.fim.is_empty(): print("FIM %s SEM CAMINHO" % id); continue
		cam = []; var melhor := ""; var mt := 1 << 30
		for a in e.fim:
			var n := 0; var b: String = a; while b != "": n += 1; b = e.pai[b]
			if n < mt: mt = n; melhor = a
		var c: String = melhor; while c != "": cam.push_front(e.lugar[c]); c = e.pai[c]
		cam.append([cam[-1][0], e.fim[melhor], []]); var tx := ""; var bom := false
		for tent in (pr.arg.modo.split(",") if pr.arg.has("modo") else ["normal", "normal", "protegido"]):
			var r := joga(id, tent == "protegido", int(Time.get_ticks_msec()) % 9973); tx = "%s %s" % [tent, r[1]]
			if r[0]: bom = true; break
			print("   tentativa %s %s" % [id, tx])
		ok += 1 if bom else 0; print("FIM %s %s passos=%d ms=%d %s" % [id, "OK" if bom else "PRESA", cam.size(), Time.get_ticks_msec() - t0, tx])
	print("FIM total %d/%d" % [ok, ids.size()]); get_tree().quit()
func mapa() -> void: # o mesmo terreno, com o que esta forma quebra já aberto (na hora de verdade ela quebra)
	var k := g.r.poder + str(g.f.t.hash() if g.f.t is PackedByteArray else hash(g.f.t))
	if k != chave_mapa or f2 == null:
		chave_mapa = k; f2 = g.f.copia_leve(); f2.t = g.f.t.duplicate(); f2.requer = g.f.requer; var hb: Array = Fase.regras.habilidades.get(g.r.poder, [])
		for a in f2.t.size():
			var b: int = f2.t[a]
			if f2.requer.has(b) and f2.requer[b].any(func(h): return hb.has(h)) and not b in [Fase.AGUA, Fase.LAVA]: f2.t[a] = 0
			elif b in [Fase.CHAO_F, Fase.FALSA]: f2.t[a] = 0
	f2.plats = g.f.plats.duplicate(true); f2.sopro = g.f.sopro
func passo_sim(r: Ricky, c: Dictionary, k: int) -> void:
	f2.move_plats(g.q + k + 1); r.empurra = g.sopro() * 14.0 if not r.molhado else 0.0; r.passo(c, f2)
	for ml in g.f.molas: if r.vy >= 0 and absf(r.x - ml.x) < 34 and r.y > ml.y - 34 and r.y < ml.y + 12: r.y = ml.y - 36; r.vy = -1330; r.chao = false; r.plat = null
func alvo_de(r: Ricky) -> int:
	if not (r.chao or r.molhado or r.escada or i >= cam.size() - 1): return -1
	for k in range(mini(cam.size() - 1, i + 7), i - 1, -1):
		if (cam[k][0] == "" or cam[k][0] == r.poder) and Vector2(r.x - cam[k][1].x, r.y - cam[k][1].y).length() < (40 if k < cam.size() - 1 else 60): return k
	return -1
func busca(lim: int) -> Array:
	mapa(); var r0: Ricky = g.r.copia(); r0.sim = true
	if g.r.plat != null: var ix := -1; for a in g.f.plats.size(): if is_same(g.f.plats[a], g.r.plat): ix = a
		r0.plat = f2.plats[ix] if ix >= 0 else null
	var visto := {}; var fila := [[r0, 0, -1, []]]; var a0 := 0; var forca := maxi(1, lim / 90)
	while a0 < fila.size() and fila.size() < lim:
		var no: Array = fila[a0]; a0 += 1; var base: Ricky = no[0]; var man := []
		for d in [-1, 1]:
			for s in [0, 5, 13, 40]: man.append([d, s, false, 0, 0]); man.append([d, s, true, 0, 0])
			for s in [13, 40]: man.append([d, s, true, 14, 0]); man.append([d, s, true, 0, 14]); man.append([d, s, false, 0, 14])
			man.append([d, 40, true, 30, 0]); man.append([d, 0, false, 0, -2]); man.append([d, 0, false, 0, -3])
		man.append([0, 40, false, 0, 0]); man.append([0, 0, false, 0, -1]); man.append([0, 0, false, 0, -2]); man.append([0, 0, false, 0, 0])
		for m in man:
			var r: Ricky = base.copia(); r.sim = true; r.plat = base.plat; var cs := []; var no_ar := false; var ux := r.x; var uy := r.y
			for k in 150:
				var mk: int = k - m[3]; var d: int = m[0] if m[4] <= 0 or k > m[4] else 0
				if mk < 0: d = -d if m[3] > 20 else d
				var c := {"d": d, "p": mk >= 0 and mk < m[1], "c": m[2], "b": m[4] == -2 and (d == 0 or k > 8), "u": m[4] in [-1, -3]}
				if r.molhado: c.p = k % 24 < 12 and m[1] > 0; c.b = m[4] == -2
				elif r.poder in ["nuvem", "ninja", "capa"] and m[1] >= 40: if no_ar and r.voo == 0 and r.vy > 60: c.p = k % 2 == 0
				if r.poder == "capa" and r.voo > 0 and m[1] >= 40: c.p = true
				if r.borda > 0: c = {"d": 0, "p": false, "c": false, "b": false, "u": true}
				cs.append(c); passo_sim(r, c, no[1] + k)
				if r.esp_dano or r.esp_lado != 0 or r.y > g.f.alt * 48 + 30 or g.f.em(floori(r.x / 48), floori((r.y - 14) / 48)) == Fase.LAVA: break
				if not r.chao and not r.escada: no_ar = true
				var al := alvo_de(r)
				if al >= 0 and k > 1:
					var o := cs.duplicate(); var p: int = a0 - 1
					while p >= 0 and fila[p][2] >= 0: o = fila[p][3] + o; p = fila[p][2]
					return o
				var firme := r.chao or r.escada or r.molhado and k % 16 == 0
				if firme and (no_ar or absf(r.x - ux) > 60 or absf(r.y - uy) > 44):
					var ch := "%d %d %d" % [floori(r.x / 40), floori(r.y / 30), signi(int(r.vx / 200))]; ux = r.x; uy = r.y
					if not visto.has(ch): visto[ch] = true; var z := r.copia(); z.plat = r.plat; fila.append([z, no[1] + k + 1, a0 - 1, cs.duplicate()])
					if no_ar and not r.escada and not r.molhado: break
				if k > 60 and m[0] == 0 and not r.escada and not no_ar: break
	return []
func joga(id: String, prot: bool, sem: int) -> Array:
	Dados.nova(-1, false); Dados.jog.vidas = 60; g = Jogo.new(); g.mudo = true; g.monta(id); g.licoes = []; var fim := [""]; g.acabou.connect(func(c, _s, _m): fim[0] = c); rb = Robo.new(g, sem); i = 1; plano = []; f2 = null; chave_mapa = ""
	var par := 0; var topo := 1; var n := 0; var hist := []; var livre := 0; var t0 := Time.get_ticks_msec(); var bus := 0; var golpe := 0
	while n < 36000 and Time.get_ticks_msec() - t0 < 150000:
		n += 1; par += 1; var r := g.r; var k := alvo_de(r)
		if k >= i: i = k + 1; par = 0
		topo = maxi(topo, i)
		if i < cam.size() and cam[i][0] != "" and r.poder != cam[i][0] and g.estado == "joga": # perdeu a forma: volta ao pedestal
			for q in range(i, -1, -1): if cam[q][0] != cam[i][0]: i = q + 1; plano = []; break
		if prot and g.estado == "joga": r.inv = maxi(r.inv, 3); g.cor = maxi(g.cor, 3)
		var c := N.duplicate()
		if g.estado != "joga" or g.transf > 0: plano = []
		elif g.lutando or i >= cam.size() and g.f.info.has("chefe"): rb.alvo = Vector2(INF, 0); rb.passo(); c = g.ctl.duplicate(); plano = []
		elif livre > 0: livre -= 1; rb.alvo = Vector2(cam[mini(i, cam.size() - 1)][1].x, cam[mini(i, cam.size() - 1)][1].y - 24); rb.parado = mini(rb.parado, 80); rb.passo(); c = g.ctl.duplicate(); plano = []
		elif golpe > 0: golpe -= 1; c = {"d": 0, "p": golpe > 40, "c": golpe % 12 < 6 and golpe < 20, "b": golpe < 34, "u": false}
		else:
			var ab = rb._abre()
			if ab != null and par < 200: c = ab; plano = []
			else:
				if plano.is_empty() and (r.chao or r.escada or r.molhado or r.borda > 0): i = mini(i, cam.size() - 1); plano = busca(90 if par < 400 else 500); bus += 1; if plano.is_empty(): livre = 50 if bus % 3 else 0; golpe = 60 if livre == 0 else 0
				if not plano.is_empty(): c = plano.pop_front()
		if par > 900: par = 0; i = maxi(1, i - 2 - rb.rng.randi() % 4); plano = []; livre = 90
		var v0 := g.cor; g.ctl = c; g.passo(); if g.cor < v0: plano = []
		if fim[0] == "morreu":
			hist.append("%s@%d" % [g.causa, r.x / 48]); fim[0] = ""; g.renasce(); plano = []; par = 0; livre = 0; golpe = 0; rb.plano = []; var md := INF
			for q in cam.size(): var dd: float = g.volta.distance_to(cam[q][1]); if dd < md: md = dd; i = q + 1
			if g.mortes > 40: break
		elif fim[0] != "": break
	var bom: bool = fim[0].begins_with("venceu"); var tx := "seg=%d mortes=%d caminho=%d/%d pos=%d,%d %s" % [n / 60, g.mortes, topo, cam.size(), g.r.x / 48, g.r.y / 48, " ".join(hist.slice(0, 8))]; g.free(); return [bom, tx]
