extends Node
## Prova de alcance e jogo guiado.
## --alcance ids: com a física de verdade, tudo o que o Riky alcança na fase, e os lugares de onde não dá mais para sair
## --rota ids: acha o caminho até o fim e manda o jogador automático percorrer esse caminho no jogo de verdade, com inimigos
var arg := {}
var gros := false # no levantamento, dentro da água basta uma grade mais aberta
func _ch(pd: String, p: Vector2) -> String: return "%s ~%d %d" % [pd, floori(p.x / 144), floori(p.y / 96)] if gros else "%s %d %d" % [pd, floori(p.x / 48), floori(p.y / 24)]
func _nova(pd: String, p: Vector2, de: String, visto: Dictionary, pai: Dictionary, lugar: Dictionary, fila2: Array, m := []) -> void:
	var ch := _ch(pd, p)
	if visto.has(ch): return
	visto[ch] = true; pai[ch] = de; lugar[ch] = [pd, p, m]; fila2.append([pd, p, ch])
func _ready() -> void:
	arg = get_parent().arg; get_parent().set_physics_process(false)
	if arg.has("rota"): _rota()
	elif arg.has("altos"): _altos()
	else: _alcance()
func _alcance() -> void:
	var ruins := 0
	for id in arg.alcance.split(","):
		var t0 := Time.get_ticks_msec(); var e := explora(id); var falta: Dictionary = e.falta
		var moe := falta.keys().filter(func(k): return k.begins_with("moeda")); var gra := falta.keys().filter(func(k): return not k.begins_with("moeda")); ruins += 1 if not gra.is_empty() or moe.size() > 0 else 0
		# de trás para frente: quem consegue chegar ao fim, e quem ao menos consegue perder e voltar ao ponto de retorno
		var volta := {}; for a in e.lig: for b in e.lig[a]: volta.get_or_add(b, []).append(a)
		var ok := {}; var fl: Array = e.fim.keys()
		while not fl.is_empty():
			var a: String = fl.pop_back()
			if ok.has(a): continue
			ok[a] = true; fl.append_array(volta.get(a, []))
		var sai := ok.duplicate(); fl = e.mata.keys()
		while not fl.is_empty():
			var a: String = fl.pop_back()
			if sai.has(a): continue
			sai[a] = true; fl.append_array(volta.get(a, []))
		if arg.has("zona"): print("ZONA ", " ".join(e.lugar.values().filter(func(l): return absf(l[1].x / 48 - float(arg.zona)) < 14).map(func(l): return "%s%d,%d" % [l[0], l[1].x / 48, l[1].y / 48])))
		var pre: Array = e.visto.keys().filter(func(a): return not sai.has(a))
		print("ALCANCE %s %s moedas_fora=%d nos=%d ms=%d presos=%d so_perdendo=%d %s | %s | %s" % [id, "OK" if gra.is_empty() else "FALTA", moe.size(), e.visto.size(), Time.get_ticks_msec() - t0, pre.size(), sai.size() - ok.size(), " ".join(gra), " ".join(moe.slice(0, 12)), "; ".join(pre.slice(0, 8)) + ("  SO_PERDENDO " + "; ".join(sai.keys().filter(func(a): return not ok.has(a)).slice(0, 40)) if arg.has("ver") else "")])
	print("ALCANCE ruins=%d" % ruins); get_tree().quit()
func _rota() -> void:
	var ok := 0; var ids: PackedStringArray = arg.rota.split(",")
	for id in ids:
		var t0 := Time.get_ticks_msec(); Dados.nova(-1, false); var e := explora(id)
		if e.fim.is_empty(): print("ROTA %s SEM CAMINHO" % id); continue
		var cam := []; var melhor := ""; var mt := 1 << 30
		for a in e.fim:
			var n := 0; var b: String = a; while b != "": n += 1; b = e.pai[b]
			if n < mt: mt = n; melhor = a
		var c: String = melhor; while c != "": cam.push_front(e.lugar[c]); c = e.pai[c]
		cam.append([cam[-1][0], e.fim[melhor], []]); var res := ""; var ff: Fase = e.f; var pulou := []
		for b in ff.bandeiras.size():
			var perto := false; for z in cam.size() - 1: perto = perto or Geometry2D.get_closest_point_to_segment(ff.bandeiras[b], cam[z][1], cam[z + 1][1]).distance_to(ff.bandeiras[b]) < 330
			if not perto: pulou.append(b + 1)
		if not pulou.is_empty(): print("ATALHO %s passa longe dos retornos %s de %d passos=%d" % [id, pulou, ff.bandeiras.size(), cam.size()])
		if arg.has("so"): print("CAMINHO ", id, " ", " ".join(cam.map(func(z): return "%d,%d" % [z[1].x / 48, z[1].y / 48]))); continue
		for sem in range(1 + int(arg.get("sem0", "0")), int(arg.get("tent", "3")) + 1):
			var livre: bool = sem % 2 == 0 # alterna: seguindo o caminho provado e jogando por conta própria
			var r := _percorre(id, [] if livre else cam, sem); res = r[1]
			if r[0]: ok += 1; res = "OK tentativa=%d%s %s" % [sem, " livre" if livre else "", r[1]]; break
			else: res = "PRESA " + r[1]
		print("ROTA %s passos=%d ms=%d %s" % [id, cam.size(), Time.get_ticks_msec() - t0, res])
	print("ROTA total %d/%d" % [ok, ids.size()]); get_tree().quit()
func _percorre(id: String, cam: Array, sem: int) -> Array:
	Dados.nova(-1, false); var g := Jogo.new(); g.mudo = true; g.monta(id); var fim := [""]; g.acabou.connect(func(c, _s, _m): fim[0] = c)
	var rb := Robo.new(g, sem); rb.fino = arg.has("fino"); var i := 1; var par := 0; var hist := []; var n := 0; var topo := 1; var avx := 0.0; var avn := 0; var lim := int(arg.get("lim", "30000"))
	while n < lim:
		n += 1; par += 1; var p := Vector2(g.r.x, g.r.y)
		for k in range(mini(cam.size() - 1, i + 5), i - 1, -1):
			if p.distance_to(cam[k][1]) < 42 and (g.r.chao or g.r.molhado or g.r.escada) and (cam[k][0] == "" or cam[k][0] == g.r.poder): i = k + 1; par = 0; break
		if i < cam.size() and cam[i][0] != "" and g.r.poder != cam[i][0] and g.estado == "joga": # perdeu a forma: volta ao pedestal que dá essa forma
			for k in range(i, -1, -1): if cam[k][0] != cam[i][0]: i = k + 1; break
		if i > topo or g.r.x > avx + 60 or g.lutando and n % 600 == 0 and n - avn < 9000: avn = n; avx = maxf(avx, g.r.x)
		topo = maxi(topo, i)
		if n - avn > (5400 if not g.lutando else 14000): break
		if par > 700: i = maxi(1, i - 3 - rb.rng.randi() % 4); par = 0
		rb.busca = null; rb.parado = mini(rb.parado, 80 if i < cam.size() else 9999)
		rb.alvo = Vector2(cam[i][1].x, cam[i][1].y - 24) if i < cam.size() and not g.lutando else Vector2(INF, 0)
		rb.extra = []
		if i < cam.size() and not cam[i][2].is_empty(): # a manobra que a física provou, com e sem corrida antes
			var mv: Array = cam[i][2]; var d: int = mv[0]; var hs := maxi(0, mini(int(mv[2]), 40)); var fp := func(dd: int, pp: bool, cc: bool) -> Dictionary: return {"d": dd, "p": pp, "c": cc, "b": mv[2] == -2, "u": mv[2] == -1}
			for cr in ([0] if mv[1] < 300 else [0, 12, 24]):
				var sg := []; if cr > 0: sg.append([fp.call(-d, false, false), cr]); sg.append([fp.call(d, false, true), cr + 10])
				if hs > 0: sg.append([fp.call(d if mv[1] > 0 else 0, true, mv[3]), hs])
				sg.append([fp.call(d, false, mv[3]), 44]); rb.extra.append(sg)
		rb.passo(); g.passo()
		if fim[0] == "morreu":
			avn = maxi(avn, n - 2400); hist.append("%s@%d" % [g.causa, g.r.x / 48]); fim[0] = ""; g.renasce(); rb.plano = []; par = 0; var md := INF
			for k in cam.size(): var dd: float = g.volta.distance_to(cam[k][1]); if dd < md: md = dd; i = k + 1
			if g.mortes > 25: break
		elif fim[0] != "": break
	var bom: bool = fim[0] == "venceu"; var tx := "seg=%d mortes=%d danos=%d caminho=%d/%d x=%d %s" % [n / 60, g.mortes, g.danos, topo, cam.size(), g.r.x / 48, " ".join(hist)]; g.free(); return [bom, tx]
## verifica, com a física de verdade, tudo o que o Ricky alcança na fase: saída, joias, moedas, chave, retornos e plataformas
func explora(id: String, junto := "", de_ped := {}, mais := []) -> Dictionary:
		var f := Fase.abre(id); if junto != "": f.peds.append({"x": f.inicio.x, "y": f.inicio.y, "t": 0, "k": junto})
		var visto := {}; var formas := {"": true}; var ini := _ch("", f.inicio)
		if arg.has("leve"): f.peds = f.peds.filter(func(z): return not z.k in ["capa", "submarino"])
		if not de_ped.is_empty(): formas = {de_ped.k: true}; f.peds.clear(); ini = _ch(de_ped.k, Vector2(de_ped.x, de_ped.y))
		var fila2 := [["", f.inicio, ini]] if de_ped.is_empty() else [[de_ped.k, Vector2(de_ped.x, de_ped.y), ini]]; var falta := {}
		var lig := {}; var pai := {ini: ""}; var lugar := {ini: ["", f.inicio, []]}; var fim := {}; var mata := {}; var i0 := 0; visto[ini] = true
		for p in mais: _nova("", p, "x", visto, pai, lugar, fila2)
		for p in f.plats.duplicate():
			if p.k == "Q": continue
			for s in [-1.0, -.5, .5, 1.0]: var n: Dictionary = p.duplicate(); n.x += s * 100 if p.k == "M" else 0.0; n.y += s * 90 if p.k == "V" else 0.0; f.plats.append(n)
		for p in f.plats: p.vx = 0.0; p.vy = 0.0; p.k = "I"
		for i in f.t.size(): if f.t[i] in [Fase.PISCA_A, Fase.PISCA_B, Fase.PISCA_X]: f.t[i] = Fase.PLAT # os dois tipos ficam de pé em algum momento
		for m in f.moedas: falta["moeda %d,%d" % [m % f.larg, m / f.larg]] = Rect2((m % f.larg) * 48 - 14, (m / f.larg) * 48 - 10, 76, 72)
		for jj in f.joias: falta["JOIA%d %d,%d" % [jj.n + 1, jj.x / 48, jj.y / 48]] = Rect2(jj.x - 32, jj.y - 46, 64, 92)
		if f.chave.x < 1e8: falta["CHAVE"] = Rect2(f.chave.x - 34, f.chave.y - 50, 68, 100)
		if f.segredo.x < 1e8: falta["PORTAL"] = Rect2(f.segredo.x - 30, f.segredo.y - 70, 60, 80)
		for i in f.bandeiras.size(): falta["RETORNO%d" % i] = Rect2(f.bandeiras[i].x - 40, f.bandeiras[i].y - 200, 80, 230)
		if f.saida.x < 1e8 and not f.info.has("chefe"): falta["SAIDA"] = Rect2(f.saida.x - 26, f.saida.y - 260, 52, 300)
		if f.info.has("arena"): var ax := float(str(f.info.arena).split(" ")[0]) * 48; falta["ARENA"] = Rect2(ax + 150, -999, 200, 1e6)
		var alvo_fim: Rect2 = falta.get("ARENA", falta.get("SAIDA", Rect2(1e8, 1e8, 1, 1)))
		var plat := {}
		for y in f.alt: for x in f.larg: if f.em(x, y) == Fase.PLAT and f.em(x - 1, y) != Fase.PLAT: var w := 1; while f.em(x + w, y) == Fase.PLAT: w += 1
		var mapas := {}
		while i0 < fila2.size():
			if arg.has("so_fim") and not falta.keys().any(func(k): return not k.begins_with("moeda")): break
			if arg.has("teto") and visto.size() > int(arg.teto): falta["TETO"] = Rect2(); break
			var no: Array = fila2.pop_back() if arg.has("fundo") else fila2[i0]; i0 += 0 if arg.has("fundo") else 1; var pd: String = no[0]; var de: String = no[2]; if not lig.has(de): lig[de] = {}
			if not mapas.has(pd):
				var c := f.copia_leve(); var hb: Array = Fase.regras.habilidades.get(pd, [])
				for i in c.t.size(): if f.requer.has(c.t[i]) and f.requer[c.t[i]].any(func(h): return hb.has(h)): c.t[i] = 0 if not c.t[i] in [Fase.AGUA, Fase.LAVA] else (Fase.PLAT if i >= c.larg and not c.t[i - c.larg] in [Fase.PLAT, Fase.AGUA, Fase.LAVA] else c.t[i])
				for i in c.t.size(): if c.t[i] == Fase.CHAO_F or c.t[i] == Fase.FALSA: c.t[i] = 0 # toda forma sabe dar a bundada
				if hb.has("eletrico"): for i in c.t.size(): if c.t[i] == Fase.PORTA: c.t[i] = 0
				mapas[pd] = c
			var mp: Fase = mapas[pd]; var cx := floori(no[1].x / 48); var cy := floori((no[1].y - 4) / 48)
			var man := []
			for d in [-1, 1]:
				var corre := 1; for k in range(1, 9): if mp.duro_em(no[1].x - d * k * 48, no[1].y + 6) and not mp.duro_em(no[1].x - d * k * 48, no[1].y - 40): corre = k + 1
				else: break
				man.append([d, 195.0, 0, false]); for s in [5, 13, 99]: man.append([d, 195.0, s, false])
				if corre >= 3: man.append([d, 350.0, 0, true]); for s in [6, 99]: man.append([d, 350.0, s, true])
				if corre >= 9: man.append([d, 455.0, 99, true])
				man.append([d, 0.0, 99, false])
			man.append([0, 0.0, 99, false]); man.append([0, 0.0, -1, false]); man.append([0, 0.0, -2, false])
			if arg.has("rapido"):
				var esc: bool = mp.em(cx, cy) == Fase.ESCADA or mp.em(cx, cy + 1) in [Fase.ESCADA, Fase.PLAT, Fase.CHAO_F] or mp.em(cx, cy - 1) == Fase.ESCADA or no[1].y < 0
				man = man.filter(func(m): return m[1] != 455.0 and not (m[1] == 195.0 and m[2] in [5, 13]) and not (m[1] == 0.0 and m[0] != 0 and not m[2] == 99) and (m[2] >= 0 or esc))
			for m in man:
				var r := Ricky.new(); r.x = no[1].x; r.y = no[1].y; r.poder = pd; r.dir = m[0] if m[0] != 0 else 1; r.vx = m[0] * m[1]; r.chao = true; r.sim = true; r.coiote = 6; if m[1] > 400: r.embalo = 80
				for p in mp.plats: if absf(p.x - r.x) < 50 and absf(p.y - r.y) < 2: r.plat = p; break
				var no_ar := false; var mola := 0
				for k in 170:
					var sobe: bool = m[2] == -1; var c := {"d": m[0] if m[1] > 0 or k > 12 else 0, "p": k < m[2] or mola > 0, "c": m[3], "b": m[2] == -2, "u": sobe}
					if r.molhado: c.p = k % 24 < 12 and not m[2] in [-2, 5, 6, 0] or m[2] == 0 and k % 60 < 12
					if pd in ["nuvem", "ninja", "capa"]: if no_ar and r.voo == 0 and r.vy > 60 and r.pulos == 0: c.p = k % 2 == 0
					if pd == "capa" and r.voo > 0: c.p = true
					if r.borda > 0: c.p = false; c.u = true; c.b = false; c.d = 0 # pendurado na beirada: sobe
					r.passo(c, mp)
					if r.esp_dano or r.esp_lado != 0 or r.y > f.alt * 48 + 60: mata[de] = true; break
					if r.y < -500: break
					if not de_ped.is_empty() and (absf(r.x - de_ped.x) > 48 * 62 or absf(r.y - de_ped.y) > 48 * 45): break
					if mp.em(floori(r.x / 48), floori((r.y - 14) / 48)) == Fase.LAVA: mata[de] = true; break
					if mola > 0: mola -= 1
					for ml in f.molas: if r.vy >= 0 and absf(r.x - ml.x) < 34 and r.y > ml.y - 34 and r.y < ml.y + 12: r.y = ml.y - 36; r.vy = -1330; r.chao = false; r.plat = null; mola = 45
					var co := Rect2(r.x - 4, r.y - r.h, 8, r.h)
					if k % 2 == 0: for q2 in falta.keys(): if falta[q2].intersects(co): falta.erase(q2); if q2 in ["SAIDA", "ARENA"]: fim[de] = Vector2(r.x, r.y)
					if k % 2 == 0 and alvo_fim.intersects(co) and not fim.has(de): fim[de] = Vector2(r.x, r.y)
					for pp in f.peds: if absf(r.x - pp.x) < 34 and absf(r.y - pp.y) < 70 and not formas.has(pp.k): formas[pp.k] = true; _nova(pp.k, Vector2(pp.x, pp.y), de, visto, pai, lugar, fila2)
					if not r.chao: no_ar = true
					gros = false
					if r.chao or r.escada or (r.molhado and k % 12 == 0):
						gros = r.molhado and arg.has("altos")
						var ch := _ch(pd, Vector2(r.x, r.y)); if ch != de: lig[de][ch] = true
						if not visto.has(ch): _nova(pd, Vector2(r.x, r.y), de, visto, pai, lugar, fila2, m)
						elif no_ar and k > 6 and not r.molhado and not r.escada and mola == 0: break
		return {"f": f, "falta": falta, "visto": visto, "lig": lig, "pai": pai, "lugar": lugar, "fim": fim, "mata": mata}

## --altos 1 --alcance ids: grava onde o Riky pisa com o que a fase oferece hoje e onde pisaria tendo a capa, mais o caminho até o fim
func _altos() -> void:
	for id in arg.alcance.split(","):
		var t0 := Time.get_ticks_msec(); var e := explora(id); var c := []
		if not e.fim.is_empty():
			var mt := 1 << 30; var melhor := ""
			for a in e.fim:
				var n := 0; var b: String = a; while b != "": n += 1; b = e.pai[b]
				if n < mt: mt = n; melhor = a
			while melhor != "": c.push_front(e.lugar[melhor]); melhor = e.pai[melhor]
		var perto := []; if arg.has("leve"): for pp in Fase.abre(id).peds: if pp.k == "capa": gros = false; perto.append(explora(id, "", pp))
		var z := func(ex: Dictionary) -> Array: return ex.lugar.values().map(func(l): return [l[0], roundi(l[1].x), roundi(l[1].y)])
		var f: Fase = e.f; gros = false; var g := explora(id, "capa") if _sobra(f, e.lugar) and arg.has("dupla") else e
		var r := {"id": id, "larg": f.larg, "alt": f.alt, "hoje": z.call(e), "capa": z.call(g), "perto": perto.map(func(ex): return z.call(ex)), "caminho": c.map(func(l): return [l[0], roundi(l[1].x), roundi(l[1].y)]), "falta": e.falta.keys(), "falta_capa": g.falta.keys(), "fim": not e.fim.is_empty()}
		FileAccess.open("/tmp/%s/%s.json" % [arg.get("pasta", "altos"), id], FileAccess.WRITE).store_string(JSON.stringify(r)); print("ALTOS ", id, " ", Time.get_ticks_msec() - t0, "ms hoje=", e.visto.size(), " capa=", g.visto.size())
	get_tree().quit()

## sobrou algum piso à vista onde ninguém pisou?
func _sobra(f: Fase, lugar: Dictionary) -> bool:
	var pe := {}; for l in lugar.values(): var a := floori(l[1].x / 48); var b := floori((l[1].y + 2) / 48); for z in [-1, 0, 1]: pe[Vector2i(a, b + z)] = true
	for y in range(3, f.alt):
		var x := 0
		while x < f.larg:
			var a := x; var tem := false
			while x < f.larg and _piso(f, x, y): tem = tem or pe.has(Vector2i(x, y)); x += 1
			if x - a >= 2 and not tem: return true
			x += 1
	return false
func _piso(f: Fase, x: int, y: int) -> bool: var c := f.em(x, y); var d := f.em(x, y - 1); return (Fase.duro(c) or c == Fase.PLAT) and not Fase.duro(d) and d != Fase.PLAT and not d in [Fase.LAVA, Fase.ESPINHO, Fase.AGUA, Fase.CORRENTE] and not Fase.duro(f.em(x, y - 2))
