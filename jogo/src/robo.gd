class_name Robo extends RefCounted
## Jogador automático: simula o próprio pulo adiante, escolhe o melhor e joga a fase inteira pelas mesmas regras do jogador.
var fino := false; var extra := []; var j; var plano := []; var pi := 0; var parado := 0; var melhor_x := 0.0; var alvo := Vector2(INF, 0); var rng := RandomNumberGenerator.new(); var espera := 0; var tent := 0; var recuo := 0; var busca = null
const N := {"d": 0, "p": false, "c": false, "b": false, "u": false}
func _init(jg, sem := 1) -> void: j = jg; rng.seed = sem
func _c(d: int, p := false, c := true, b := false, u := false) -> Dictionary: return {"d": d, "p": p, "c": c, "b": b, "u": u}
func perigo(x: float, y: float, h: float, k: int) -> float:
	var s := 0.0
	for e in j.inim:
		if e.morre > 0 or not e.fere or e.gelo > 0: continue
		var ex: float = e.x + e.vx * k / 60.0; var ey: float = e.y + (e.vy * k / 60.0 if e.voa else 0.0)
		if absf(ex - x) < e.w * .5 + 24 and y > ey - e.h - 6 and y - h < ey + 6: s += 1
	for t in j.tiros:
		if t.meu: continue
		var tx: float = t.x + t.vx * k / 60.0; var ty: float = t.y + t.vy * k / 60.0 + t.g * k * k / 7200.0
		if absf(tx - x) < 32 and ty > y - h - 14 and ty - 24 < y: s += 1
	for jt in j.f.jatos: if absf(jt.x - x) < 34 and y > jt.y - 172 and Fase.jato(jt, j.q + k) == 2: s += 1.5
	for l in j.raios: if l.t + k > 36 and l.t + k < 62 and (x - l.x) * l.dir > 0 and y > l.y - 18 and y - h < l.y + 18: s += 1
	for m in j.marcas: if m.t + k > 40 and absf(m.x - x) < 40: s += .7
	if j.chefe and j.chefe.morre == 0: var c = j.chefe; if absf(c.x + c.vx * k / 60.0 - x) < c.w * .5 + 20 and y > c.y - c.h - 4: s += 1
	return s
## experimenta um plano; devolve nota
func tenta(seg: Array, passos: int, rumo: int) -> float:
	var r: Ricky = j.r.copia(); var f: Fase = j.f.copia_leve(); f.requer = j.f.requer; var k := 0; var pen := 0.0; var x0 := r.x; var y0 := r.y; var no_ar := false; var pisou := false; var base: float = f.alt * 48 + 30
	for s in seg:
		for i in s[1]:
			f.move_plats(j.q + k + 1); r.empurra = j.sopro() * 14.0; r.passo(s[0], f); k += 1
			if r.esp_dano or r.esp_lado != 0: return -4000.0 + k
			if r.y > base: return -5000.0 + k
			if f.em(floori(r.x / 48), floori((r.y - 14) / 48)) == Fase.LAVA: return -5000.0 + k
			if j.lutando: r.x = clampf(r.x, j.arena.x + 18, j.arena.y - 18)
			if k % 3 == 0 and k < 70:
				var pe := perigo(r.x, r.y, r.h, k)
				if pe > 0:
					if r.vy > 60 and not pisou:
						for e in j.inim: if e.pisa and e.morre == 0 and absf(e.x + e.vx * k / 60.0 - r.x) < e.w * .5 + 14 and r.y < e.y - e.h * .4 and r.y > e.y - e.h - 22: pisou = true; r.vy = -560; pen -= 40; break
						if j.chefe and j.chefe.inv == 0 and j.chefe.alfa > .8 and absf(j.chefe.x - r.x) < j.chefe.w * .5 + 8 and r.y < j.chefe.y - j.chefe.h * .5: pisou = true; r.vy = -700; pen -= 900
					if not pisou: pen += 260.0 * pe * (1.0 if j.r.inv < k else .1)
			if not r.chao: no_ar = true
			if k >= passos: break
	# precisa terminar com chão embaixo
	if not r.chao and not r.molhado and f.em(floori(r.x / 48), floori((r.y - 20) / 48)) == Fase.SOBE: pen -= 30.0 # coluna de vento segura no ar
	elif not r.chao and not r.molhado:
		var c := f.chao(r.x, r.y - 6, 24)
		if c == INF:
			var salvo := false
			for p in f.plats: if absf(p.x - r.x) < 60 and p.y > r.y: salvo = true
			if not salvo:
				for q in (170 if r.voo > 0 else 60): f.move_plats(j.q + k + 1); r.passo(_c(rumo, true), f); k += 1; if r.chao: salvo = true; break
			if not salvo or r.y > base: return -3000.0
	var nota := (r.x - x0) * rumo - pen
	if alvo.x < INF: nota = -Vector2(r.x - alvo.x, (r.y - 24 - alvo.y) * 1.3).length() * 1.5 - pen + (30 if r.chao else 0)
	return nota + (y0 - r.y) * .12 - k * .4
func escolhe() -> void:
	var r: Ricky = j.r; var rumo := 1
	if alvo.x < INF: rumo = 1 if alvo.x > r.x else -1
	elif recuo > 0: rumo = -1; recuo -= 1
	if j.chefe and j.chefe.morre == 0: rumo = 1 if j.chefe.x > r.x else -1
	var L := []; var corre := true
	L.append([[_c(rumo, false, true), 26]]); L.append([[_c(rumo, false, false), 26]])
	for t in ([4, 12, 24] if r.chao or r.coiote > 0 else [12]): L.append([[_c(rumo, true), t], [_c(rumo, false), 46 - t / 2]]); L.append([[_c(rumo, true, false), t], [_c(rumo, false, false), 40 - t / 2]])
	if fino and (r.chao or r.coiote > 0): # estuda mais saídas: corre um pouco antes de pular e varia a força
		for a in [5, 10, 16]: for t in [8, 16, 26]: L.append([[_c(rumo), a], [_c(rumo, true), t], [_c(rumo), 40]])
		for t in [8, 16]: L.append([[_c(rumo, true, false), t], [_c(0, false, false), 34]])
	elif fino and alvo.x < INF: # no ar: segura, solta ou freia para cair no lugar certo
		for t in [6, 12, 20]: L.append([[_c(rumo, true), t], [_c(0, false, false), 30]]); L.append([[_c(rumo, false), t], [_c(-rumo, false), 20]]); L.append([[_c(rumo, true, false), t], [_c(-rumo, true, false), 20]])
		L.append([[_c(0, true, false), 30]])
	if (r.poder == "ninja" and r.pulos == 0) or (r.poder == "nuvem" and r.nuv): L.append([[_c(rumo, true), 20], [_c(rumo, false), 3], [_c(rumo, true), 22], [_c(rumo), 20]])
	L.append([[_c(0, true, false), 22], [_c(rumo, false), 26]]); L.append([[_c(0, false, false), 14]]); L.append([[_c(-rumo, false), 18]]); L.append([[_c(-rumo, true), 14], [_c(rumo, false), 30]])
	if parado > 40: L.append([[_c(0, true, false), 24], [_c(rumo, false, true), 34]]); L.append([[_c(-rumo, false), 26], [_c(rumo, false), 26], [_c(rumo, true), 24], [_c(rumo, false), 20]]); L.append([[_c(rumo, false, false, true), 40]]); L.append([[_c(0, false, false, false, true), 30]])
	if r.molhado: L.append([[_c(rumo, true), 2], [_c(rumo, false), 14]]); L.append([[_c(rumo, false, true, true), 16]]); L.append([[_c(rumo, false, true, false, true), 16]]); L.append([[_c(0, true, true, false, true), 14]])
	for sg in extra: L.append(sg.map(func(z): return z.duplicate()))
	var m := -INF; plano = []
	for s in L:
		var n := 0; for a in s: n += a[1]
		var v := tenta(s, n, rumo) + rng.randf() * (4 + parado * .8)
		if v > m: m = v; plano = s.duplicate(true)
	pi = 0; espera = 9 if j.r.chao else 5
func _abre() -> Variant:
	# obstáculo à frente que a forma atual resolve
	var r: Ricky = j.r; var hb := r.habil()
	for k in [1, 2, 3, 4]:
		for m in 2:
			var c: int = j.f.em(floori((r.x + 26 * k) / 48), floori((r.y - 10) / 48) - m)
			if j.f.requer.has(c) and c not in [Fase.AGUA, Fase.LAVA, Fase.PRESSAO, Fase.CORRENTE, Fase.FRESTA] and j.f.requer[c].any(func(h): return hb.has(h)):
				if (r.poder in ["cabeludo", "eletrico", "gelo"]) or k <= 2: return _c(1 if r.dir < 0 or k > 1 else 0, false, (j.q / 6) % 2 == 0)
	return null
func passo() -> void:
	var r: Ricky = j.r
	if r.x > melhor_x + 8: melhor_x = r.x; parado = 0
	else: parado += 1
	if parado > 0 and parado % 260 == 0: recuo = 7
	if busca != null:
		if r.poder == busca.k or parado > 900: busca = null; alvo.x = INF; parado = 0; melhor_x = r.x
	elif parado > 90 and alvo.x == INF:
		for p in j.f.peds: if p.k != r.poder and p.x < r.x + 90 and p.x > r.x - 1500: busca = p
		if busca != null: alvo = Vector2(busca.x, busca.y - 30)
	if j.estado != "joga": j.ctl = N.duplicate(); plano = []; melhor_x = r.x; return
	var o = _abre() if recuo == 0 and busca == null else null
	if o != null and parado < 200: j.ctl = o; plano = []; return
	espera -= 1
	if plano.is_empty() or espera <= 0 and (r.chao or r.molhado or r.vy > 0): escolhe()
	if plano.is_empty(): j.ctl = N.duplicate(); return
	j.ctl = plano[0][0].duplicate(); plano[0][1] -= 1
	if r.poder in ["cabeludo", "eletrico", "gelo", "capa", "ninja", "blindado", "submarino"] and j.q % 40 < 2: # ataca quando há alguém perto
		for e in j.inim: if absf(e.x - r.x) < 260 and e.morre == 0: j.ctl.c = j.q % 40 == 1
	if j.anjo: j.ctl.c = j.liq == 0 or j.liq > 50
	if plano[0][1] <= 0: plano.pop_front()
