class_name Morte extends RefCounted
## Como cada um se despede: os inimigos têm uma morte para cada jeito de serem vencidos; cada chefe tem a sua, no próprio estilo.
## Tudo parte do último quadro vivo do personagem, fatiado e tingido, com os efeitos mt_* (tools/mortes91.py) por cima.
const DUR := {"pisao": 56, "soco": 46, "fogo": 54, "gelo": 48, "raio": 46, "vento": 46, "corte": 46, "esmaga": 66, "pedra": 50, "bolha": 62, "luz": 56}
static func tipo(j, de: String) -> String:
	var p: String = j.r.poder
	if (Bundada.ativa or j.r.bunda > 0) and de in ["pisao", "capa"]: return "esmaga"
	match de:
		"raio": return "raio"
		"pisao": return "esmaga" if j.r.bunda > 0 or p == "gigante" else "pisao"
		"soco": return "pedra" if p in ["blindado", "mineiro"] else ("esmaga" if p == "gigante" else "soco")
		"fogo": return {"gelo": "gelo", "submarino": "bolha", "rickanjo": "luz", "eletrico": "raio"}.get(p, "fogo")
		"capa": return "luz" if j.r.estrela > 0 else {"capa": "vento", "ninja": "corte", "gigante": "esmaga"}.get(p, "soco")
		"especial": return {"": "soco", "mini": "soco", "nuvem": "luz", "cabeludo": "fogo", "gelo": "gelo", "eletrico": "raio", "submarino": "bolha", "ninja": "corte", "capa": "vento", "mineiro": "pedra", "blindado": "pedra", "gigante": "esmaga", "rickanjo": "luz"}.get(p, "vento")
	return "soco"
const CAI := ["abelha", "morcego", "toupeira", "corvo", "lobo", "pinguim", "brasa", "bode", "camaleao", "foca", "cegonha", "coruja", "elefante", "aranha", "maoleve", "mumia", "cbrato", "cbcao", "ourico"] # caem de costas, tontos
const ICE := 9 # quadro em que o bloco de gelo se parte
static func h(n: int) -> float: return fposmod(sin(n * 12.9898 + 4.1) * 43758.5453, 1.0)
## desenha um pedaço (em fração) do sprite; p é o centro do pedaço no mundo
static func fatia(j, n: String, i: int, s: Rect2, p: Vector2, dir: int, k: float, c: Color, rot := 0.0, e := Vector2.ONE) -> void:
	if not Dados.meta.has(n) or Dados.folha.is_empty(): return
	var m: Dictionary = Dados.meta[n]; var a: Array = m.q[i % m.q.size()]; var t := Vector2(s.size.x * a[2], s.size.y * a[3]) * float(m.k) * k
	j.draw_set_transform(p, rot, Vector2(e.x * dir, e.y)); j.draw_texture_rect_region(Dados.fo(m.folha), Rect2(-t * .5, t), Rect2(a[0] + s.position.x * a[2], a[1] + s.position.y * a[3], s.size.x * a[2], s.size.y * a[3]), c); j.draw_set_transform(Vector2.ZERO)
static func centro(n: String, i: int, s: Rect2, x: float, y: float, dir: int, k: float) -> Vector2:
	var m: Dictionary = Dados.meta[n]; var a: Array = m.q[i % m.q.size()]; var c := s.get_center(); return Vector2(x + dir * (c.x * a[2] - a[4]) * float(m.k) * k, y + (c.y * a[3] - a[5]) * float(m.k) * k)
static func alt(n: String, i: int, k: float) -> float: var m: Dictionary = Dados.meta[n]; return float(m.q[i % m.q.size()][3]) * float(m.k) * k
static func chao_(j, e) -> float: var g: float = j.f.chao(e.x, e.y - 14, 14); return g if g < INF else e.y
static func luz(j, x: float, y: float, c: Color, r := 120.0, f := .6) -> void: j.brilha.append([Vector2(x, y), c, r, f])
static func solta(j, n: String, x: float, y: float, d := 24, e := 1.0, vx := 0.0, vy := 0.0, atraso := 0) -> void:
	if not j.mudo: j.fx.append({"k": "ef", "n": n, "x": x, "y": y, "vx": vx, "vy": vy, "t": -atraso, "d": d, "e": e, "dr": 1 if vx >= 0 else -1, "r": 1, "c": Color.WHITE})

# ---------------------------------------------------------------- inimigos comuns
static func comeca(j, e, de: String) -> void:
	e.como = tipo(j, de); e.morre = 1; e.pod = j.r.poder if e.como == "esmaga" else ""; e.vx = 0; e.vy = 0; j.som("mt_" + e.como); var cy: float = e.y - e.h * .5; var lado := 1 if e.x >= j.r.x else -1; e.lado = lado
	match e.como:
		"pisao": solta(j, "px_bate", e.x, e.y - e.h * .4, 16, .5)
		"soco": e.vx = lado * 330.0; e.vy = -430.0; solta(j, "px_crit", e.x, cy, 34, 1.0, lado * .01); j.congela_t = maxi(j.congela_t, 4)
		"esmaga": solta(j, "px_bate", e.x, e.y - e.h * .3, 14, .45); j.treme = maxi(j.treme, 8 if e.pod != "mini" else 2); j.congela_t = maxi(j.congela_t, 3); Bundada.bate(j, e)
		"pedra": solta(j, "px_bate", e.x, cy, 30, 1.0); j.treme = maxi(j.treme, 6)
		"corte": solta(j, "px_corte", e.x, cy, 34, 1.15 * maxf(1, e.esc), lado * .01); j.congela_t = maxi(j.congela_t, 5)
		"raio": j.congela_t = maxi(j.congela_t, 3); solta(j, "px_zap", e.x, cy, 34, 1.0, lado * .01)
		"luz": solta(j, "px_pilar", e.x, e.y + 4, 78, .9)
		"gelo": solta(j, "px_flocos", e.x, cy, 60, .7)
static func passo(j, e) -> void:
	var u: int = e.morre; e.morre += 1; var g: float = j.f.chao(e.x, e.y - 14, 14)
	match e.como:
		"soco":
			e.vy += 26; e.x += e.vx / 60; e.y += e.vy / 60; e.giro += e.lado * .30
			if e.y > g and e.vy > 0 and u < 40: e.y = g; e.vy *= -.45; e.vx *= .6; j.poeira(e.x, e.y, 2); j.som("pousa")
			if u == 40: solta(j, "px_poof", e.x, e.y + 4, 50, .85)
		"pisao", "esmaga", "pedra", "fogo", "raio", "corte":
			if g < INF and e.y < g - 1: e.vy += 40; e.y = minf(g, e.y + e.vy / 60)
			elif g < INF: e.y = minf(e.y, g)
			if e.como in ["pisao", "esmaga"] and u == int(DUR[e.como]) - 8: solta(j, "px_poof", e.x, e.y + 4, 50, .85)
			if e.como == "fogo" and u == 28: solta(j, "px_brasa", e.x, e.y + 4, 60, 1.0)
			if e.como == "fogo" and u > 12 and u % 6 == 0: solta(j, "puf", e.x + (h(u) - .5) * e.w, e.y - e.h * .8, 26, .8, 0, -40)
			if e.como == "raio" and u == 20: j.som("quebra")
			if e.como == "pedra" and u == 16: j.som("quebra"); j.treme = maxi(j.treme, 5); solta(j, "px_terra", e.x, e.y + 4, 70, .55)
		"vento": e.y -= 2.0 + u * .10; e.x += sin(u * .35) * 3
		"bolha": e.y -= .5 + u * .03; e.x += sin(u * .13) * .9
		"luz": e.y -= .4 + u * .02
		"gelo": 
			if u == 22: j.som("mt_caco"); j.treme = maxi(j.treme, 5)
	if e.morre > DUR.get(e.como, 40): e.some = true
static func des(j, e) -> void:
	var n: String = e.qm[0]; var i: int = e.qm[1]; if n == "" or not Dados.meta.has(n): return
	var u: int = e.morre; var k: float = e.esc; var d: int = e.dir if e.dir != 0 else 1; var y: float = e.y + 2; var H := alt(n, i, k); var W := Color.WHITE; var tom: Color = e.tom; var tudo := Rect2(0, 0, 1, 1); var ef := clampf(H / 58.0, .7, 2.6)
	match e.como:
		"pisao", "esmaga": # cada corpo apanha do jeito dele (tools/esmaga.py): mole espalha, bicho quica, casca racha, máquina sanfona, osso desmonta
			var ne := "es_" + str(e.fam); var dura: int = DUR[e.como]; var pd := str(e.pod); var c: Color = tom * Bundada.TINTA.get(pd, Color.WHITE) if u > 3 else Color(3, 3, 3)
			if pd == "eletrico" and u < 34 and (u / 2) % 3 == 0: c = Color(2.6, 2.8, 3)
			if Dados.meta.has(ne):
				var m: int = Dados.meta[ne].q.size(); var i2 := mini(m - 1, u / 3 if e.como == "pisao" or pd != "gigante" else maxi(0, u - 9) / 3); var some := u > dura - 12
				if not some or u % 4 < 2: Dados.sp(j, ne, i2, e.x, y + 2, d, k * (1.25 if e.g else 1.0), c)
				if CAI.has(e.fam) and u > 33 and not some: Dados.sp(j, "px_tonto", u / 4, e.x, y - H * .75 - 8, 1, 1.0)
			elif u < 26: Dados.sp(j, n, i, e.x, y, d, k * 1.2, c, 0, .6)
			if pd != "": Bundada.volta(j, e, u, dura, H)
		"soco": # voa girando com o clarão da pancada
			var c := centro(n, i, tudo, e.x, y, d, k); if u < 42: fatia(j, n, i, tudo, c, d, k, Color(3, 3, 3) if u < 5 else tom, e.giro)
			if u > 4 and u < 24 and u % 2 == 0: solta(j, "puf", c.x, c.y, 16, .55)
		"fogo": # pega fogo, vira carvão e desmancha em cinzas de cima para baixo
			var q := clampf((u - 26) / 24.0, 0, 1); var es := clampf(u / 16.0, 0, 1); var c := tom.lerp(Color(.10, .07, .08), es); var nx := 6; var ny := 7
			if q <= 0: Dados.sp(j, n, i, e.x + sin(u * 1.9) * 1.6, y, d, k, c)
			else:
				for b in ny: for a in nx:
					var r := h(a * 7 + b * 31); var ini := (b + r * 1.6) / (ny + 1.6) * .75; var v := clampf((q - ini) / .25, 0, 1); if v >= 1: continue
					var s := Rect2(a / float(nx), b / float(ny), 1.0 / nx, 1.0 / ny); var p := centro(n, i, s, e.x, y, d, k); fatia(j, n, i, s, p + Vector2((r - .3) * 26 * v, -20 * v * v + 6 * v), d, k * (1 - v * .75), Color(.10 + v * .2, .07 + v * .18, .08 + v * .18))
				for z in 5: var r := h(z * 3 + u / 5); Dados.sp(j, "mt_cinza", z, e.x + (r - .5) * e.w * 1.3 + (u - 26) * .7, y - H * (.2 + .8 * h(z + u / 5 * 7)) - (u - 26) * .6, 1, 1.0)
			if u < 34: Dados.sp(j, "px_fogo", u / 3, e.x, y + 6, 1, ef * .62 * (1.0 if u < 26 else (34 - u) / 8.0), Color(1, 1, 1, .94)); luz(j, e.x, y - H * .5, Color(1, .55, .15), 130, .8)
		"gelo": # congela inteiro, trinca e estilhaça
			if u < 22:
				Dados.sp(j, n, i, e.x + (sin(u * 2.7) * 1.5 if u > 12 else 0.0), y, d, k, tom.lerp(Color(.55, .85, 1.5), clampf(u / 5.0, 0, 1))); Dados.sp(j, "px_caco", u * ICE / 22, e.x, y + 4, 1, ef * .95, Color(1, 1, 1, .80)); luz(j, e.x, y - H * .5, Color(.5, .85, 1), 110, .5)
			else:
				var t := (u - 22) / 60.0
				for b in 3: for a in 3:
					var s := Rect2(a / 3.0, b / 3.0, 1 / 3.0, 1 / 3.0); var p := centro(n, i, s, e.x, y, d, k); var r := h(a + b * 5); var v := Vector2((p.x - e.x) * 7 + (r - .5) * 160, -230 - r * 190 - (2 - b) * 60); fatia(j, n, i, s, p + v * t + Vector2(0, 1500 * t * t * .5), d, k * (1 - t * 1.2), Color(.6, .88, 1.5, 1), (r - .5) * 26 * t)
				Dados.sp(j, "px_caco", mini(25, ICE + (u - 22) * (25 - ICE) / 26), e.x, y + 4, 1, ef * .95)
				for z in 5: var r := h(z * 11); var an := r * TAU; Dados.sp(j, "mt_cristal", z, e.x + cos(an) * (120 + 170 * h(z)) * t, y - H * .5 + sin(an) * 130 * t - 170 * t + 1500 * t * t * .5, 1, maxf(.05, ef * (1.1 - t * 1.6)), W, u * .3 * (r - .5) * 3)
		"raio": # choque: pisca em negativo, treme e vira pó
			var on := (u / 2) % 2 == 0
			if u < 26: Dados.sp(j, n, i, e.x + (h(u) - .5) * 7, y, d, k, Color(3, 3, 2.2) if on else Color(.06, .05, .16)); Dados.sp(j, "px_choque", u / 2, e.x, y - H * .5, 1, ef * .9); luz(j, e.x, y - H * .5, Color(1, .95, .4), 170 if on else 90, .9)
			else:
				var v := (u - 26) / 20.0
				for b in 6: for a in 5: var s := Rect2(a / 5.0, b / 6.0, .2, 1 / 6.0); var p := centro(n, i, s, e.x, y, d, k); var r := h(a * 3 + b * 17); if r > v * .9: fatia(j, n, i, s, p + Vector2((r - .5) * 40 * v, (y - p.y) * v * v), d, k * (1 - v * .6), Color(.12, .10, .16))
		"vento": # sugado pelo redemoinho
			var v := u / 46.0; Dados.sp(j, "px_tufao", u / 3, e.x - sin(u * .35) * 6, y + 10 + u * 2.0 + u * u * .05, 1, ef * .72 * (1.0 if v < .7 else (1 - v) / .3), Color(1, 1, 1, .95)); var c := centro(n, i, tudo, e.x, y, d, k)
			fatia(j, n, i, tudo, c + Vector2(sin(u * .55) * 16, 0), d, k * (1 - v * .75), tom, sin(u * .55) * .5, Vector2(cos(u * .55), 1))
		"corte": # duas metades escorregam no talho
			var t := maxf(0, u - 9); var c := Color(3, 3, 3) if u < 4 else tom; var a_ := 1.0 if u < 34 or u % 4 < 2 else 0.0
			for b in 8:
				var y0 := b / 8.0
				for l in 2:
					var cx := .22 + .56 * (y0 + .06); var s := Rect2(0, y0, cx, .125) if l == 0 else Rect2(cx, y0, 1 - cx, .125); var p := centro(n, i, s, e.x, y, d, k); var o := Vector2(-d * t * .7, minf(t * .35, 7)) if l == 0 else Vector2(d * t * .95, -sin(clampf(t / 26.0, 0, 1) * PI) * 16 + maxf(0, t - 14) * .5)
					fatia(j, n, i, s, p + o, d, k, Color(c, a_))
		"pedra": # vira estátua, racha e desmorona
			if u < 16: Dados.sp(j, n, i, e.x + (sin(u * 2.9) * 2 if u > 8 else 0.0), y, d, k, tom.lerp(Color(.55, .52, .50), clampf(u / 6.0, 0, 1)))
			else:
				var t := (u - 16) / 60.0
				for b in 4: for a in 3: var s := Rect2(a / 3.0, b / 4.0, 1 / 3.0, .25); var p := centro(n, i, s, e.x, y, d, k); var r := h(a * 5 + b * 3); var yy := p.y - (90 + r * 90) * t + 1500 * t * t * .5; fatia(j, n, i, s, Vector2(p.x + ((p.x - e.x) * 2.4 + (r - .5) * 90) * t, minf(yy, y - 4)), d, k, Color(.55, .52, .50, 1.0 if u < 38 or u % 4 < 2 else 0.0), (r - .5) * 7 * minf(t, .3))
				for z in 9: var r := h(z * 5 + 2); Dados.sp(j, "mt_pedra", z, e.x + (r - .5) * 260 * t, minf(y, y - H * .5 - (150 + 160 * h(z)) * t + 1500 * t * t * .5), 1, ef, Color(1, 1, 1, 1.0 if u < 40 or u % 4 < 2 else 0.0), (r - .5) * 20 * t)
		"bolha": # preso na bolha, sobe balançando e estoura
			var c := Vector2(e.x, y - H * .5)
			if u < 48: fatia(j, n, i, tudo, c + Vector2(0, 3), d, k * clampf(1.0 - u * .012, .62, 1), tom.lerp(Color(.7, .9, 1.2), .5), sin(u * .12) * .5); Dados.sp(j, "px_agua", u / 4, c.x, c.y, 1, ef * (minf(1, u / 7.0)) * 1.12, Color(1, 1, 1, .72))
			elif u == 49 and not j.pausado and not e.fim: e.fim = true; j.som("mt_estala"); solta(j, "px_respingo", c.x, c.y + 24, 40, .8); j.faisca(c.x, c.y, Color(.7, .95, 1), 9, 190)
		"luz": # vira luz dourada e sobe com auréola
			var v := u / 56.0; var c := Color(1.0 + v, 1.0 + v * .9, .8 + v * .4, 1); luz(j, e.x, y - H * .5, Color(1, .88, .45), 150, .8)
			if u == 34 and not e.fim: e.fim = true; solta(j, "px_penas", e.x, y - H * .5, 60, .7)
			for b in 7: for a in 6: var r := h(a * 13 + b * 5); var w := clampf((v * 1.5 - .35 - r * .7) / .45, 0, 1); if w < 1: var s := Rect2(a / 6.0, b / 7.0, 1 / 6.0, 1 / 7.0); fatia(j, n, i, s, centro(n, i, s, e.x, y, d, k) + Vector2(sin(r * 9 + u * .1) * 12 * w, -70 * w * w), d, k * (1 - w), c)
			if v < .75: Cena.aureola(j, Vector2(e.x, y - H - 8), ef, u / 60.0)

# ---------------------------------------------------------------- chefes: cada um com o seu fim (150 quadros)
const LETRAS := ["C", "A", "P", "S", "L", "O", "C", "K", "!", "R", "E", "I"]
static func passo_chefe(j, e) -> void:
	var u: int = e.morre; e.morre += 1; var g: float = j.f.chao(e.x, e.y - 20, 20); if g == INF: g = e.y
	var cai := func() -> void: e.vy = minf(e.vy + 40, 900); e.y = minf(g, e.y + e.vy / 60) if e.y < g else g
	var bum := func(n: int, r: float) -> void: j.explode(e.x + (h(u * 3) - .5) * e.w * 1.3, e.y - h(u * 7) * e.h, 0); if n > 0: j.treme = maxi(j.treme, n)
	var cx: float = e.x; var cy: float = e.y - e.h * .55
	if Chefe.NOVO.has(e.id) and not e.mini: _passo_novo(j, e, u, cx, cy); e.vy = minf(e.vy + 40, 900); e.y = minf(g, e.y + e.vy / 60) if e.y < g else g; return
	match e.id if not e.mini else "sub_" + e.id:
		"rainha", "rainha2", "rainha3": # as curtidas abandonam a Feiticeira
			cai.call(); if u % 24 == 0 and u < 100: j.som("pix"); solta(j, "px_mana", cx + (h(u) - .5) * 60, cy, 50, .9); j.treme = 5
		"rainhaf":
			cai.call(); if u % 14 == 0 and u < 90: j.som("quebra"); j.treme = 6; solta(j, "px_bate", cx + (h(u) - .5) * e.w, e.y - h(u * 3) * e.h, 34, 1.3)
			if u == 90: j.som("ch_bomba"); j.clarao = 1.0; j.treme = 18; solta(j, "px_bum", cx, e.y + 6, 110, 1.3)
		"sub_cogumelo":
			cai.call(); if u in [8, 20, 32]: j.som("ch_incha", 1.1 + u * .01)
			if u == 42: j.som("ch_bomba", 1.2); j.treme = 12; solta(j, "px_bate", cx, e.y - 100, 40, 1.4)
			if u in [90, 102, 114]: j.som("ch_murcha", 1.6 + (u - 90) * .01)
		"sub_escaravelho":
			cai.call(); if u == 36: j.som("ch_queda"); j.treme = 13
			if u in [64, 84, 104]: j.som("ch_murcha", .7); j.poeira(cx - 20, e.y)
		"sub_pinguim":
			cai.call(); if u in [4, 20, 36]: j.som("gelo", .9 + u * .008)
			if u in [56, 66, 74]: j.som("ab_cristal", .9 + u * .004)
			if u == 80: j.som("quebra"); j.som("gelo", .8); j.treme = 14; j.clarao = .5
		"sub_lanterna":
			cai.call(); if u == 48: j.som("quebra"); j.som("ab_cristal", .8); j.treme = 9
			if u == 56: j.som("some", 1.3)
			if u == 92: j.som("some", 1.6)
		"sub_caranguejo":
			cai.call(); if u in [4, 24, 44]: j.som("ch_murcha", 1.3)
			if u in [84, 100]: j.som("ch_queda"); j.treme = 8
			if u == 104: j.som("ch_bomba", .8); j.treme = 14
		"sub_abelha":
			cai.call(); if u in [8, 24, 40]: j.som("asa", 1.5)
			if u == 56: j.som("agua", .7); j.som("ch_queda"); j.treme = 11
			if u in [88, 104]: j.som("ch_moedas", 1.3)
		"sub_quartzo":
			cai.call(); if u in [12, 28, 40, 52, 62, 70]: j.som("ab_cristal", .8 + u * .006); j.treme = 4
			if u == 80: j.som("ch_bomba"); j.som("quebra"); j.clarao = 1.0; j.treme = 20
			if u == 128: j.som("ch_moedas", .9)
		"sub_vigia":
			cai.call(); if u % 9 == 0 and u < 66: j.som("bn_tique", 1.0 + u * .01)
			if u in [20, 44, 62]: j.som("ch_moedas", 1.2); j.faisca(cx, e.y - 70, Color(1, .8, .4), 12, 260)
			if u == 96: j.som("ch_queda"); j.treme = 13
		"sub_cavaleiro":
			cai.call(); if u == 16: j.som("some")
			if u in [40, 52, 64, 76]: j.som("ch_queda", 1.2); j.treme = 6
			if u == 88: j.som("corte", .7); j.som("impacto"); j.treme = 11; j.faisca(cx + 34, e.y - 4, Color(.85, .8, 1), 14, 260)
		_: # guardiões de forte: três baques e a queda
			cai.call(); if u in [10, 26, 42]: j.som("ch_erup"); j.treme = 8; solta(j, "px_crit", cx + (h(u) - .5) * 40, cy, 34, 1.3)
			if u == 70: j.som("ch_queda"); j.treme = 14; solta(j, "px_baque", cx, e.y + 4, 70, 1.3); solta(j, "px_bum", cx, e.y + 6, 80, .8)
static func des_chefe(j, e) -> void:
	var n: String = e.qm[0]; var i: int = e.qm[1]; if n == "" or not Dados.meta.has(n): return
	var u: int = e.morre; var k: float = e.esc; var d: int = e.dir if e.dir != 0 else 1; var x: float = e.x; var y: float = e.y + 3; var H := alt(n, i, k); var T := Rect2(0, 0, 1, 1); var B := Color(3, 3, 3); var W := Color.WHITE; var fim: String = e.id + "_morto"; if not Dados.meta.has(fim) or e.mini: fim = n
	if Chefe.NOVO.has(e.id) and not e.mini: _des_novo(j, e, u, x, y, d, k); return
	if e.mini and Dados.meta.has(e.id + "G_cai"): # cada subchefe tem a morte dele, desenhada inteira: 36 desenhos
		j.brilha.append([Vector2(x, e.y - 60), e.cor_luz.lerp(Color.WHITE, .5), 210.0, .55]); Dados.sp(j, e.id + "G_cai", clampi(u / 4, 0, 35), x, e.y + 3, d, 1.0, Color(3, 3, 3) if u < 4 else Color.WHITE); return
	match e.id if not e.mini else "":
		"rainha", "rainha2", "rainha3":
			for b in 8: var s := Rect2(0, b / 8.0, 1, .125); fatia(j, n, i, s, centro(n, i, s, x + (h(b + u / 3) - .5) * (26 if u % 18 < 6 else 3), y, d, k), d, k, Color(2, .7, 1) if u % 18 < 4 else W)
			for z in 5: Dados.sp(j, "px_amor", u / 4 + z * 3, x + (z - 2) * 44, y - H * .55 - fposmod(u * 1.2 + z * 37, 120), 1, 1.0, Color(1, 1, 1, clampf(u / 20.0, 0, 1) * (1 - fposmod(u * 1.2 + z * 37, 120) / 120.0)))
		_:
			if u < 70: Dados.sp(j, n, i, x + sin(u * 2.6) * 5, y, d, k, B if u % 16 < 4 else W.lerp(Color(1.4, .6, .5), u / 70.0), sin(u * .7) * .06)
			else: var t := (u - 70) / 80.0; Dados.sp(j, fim if e.id == "rainhaf" else n, 0 if e.id == "rainhaf" else i, x, y, d, k, Color(1, 1, 1, 1.0 if u < 120 or u % 4 < 2 else 0.0), 0.0, 1.0 if e.id == "rainhaf" else .30 + .1 * exp(-(u - 70) * .1) * cos((u - 70) * .5)); for z in 4: var an := u * .10 + z * TAU / 4; Dados.ic(j, "estrela", Vector2(x + cos(an) * 46, y - H * .45 + sin(an) * 10), 20)

# ---------------------------------------------------------------- os oito castelos: a queda é animada quadro a quadro (<chefe>_cai) e termina na pose de derrotado
static func _moeda(j, x: float, y: float, u: int) -> void:
	if not j.mudo: j.fx.append({"k": "moeda", "x": x + (h(u) - .5) * 90, "y": y, "vx": (h(u * 5) - .5) * 460, "vy": -420 - h(u * 9) * 280, "t": 0, "d": 66, "r": 1, "c": Color.WHITE, "g": 900.0})
static func _passo_novo(j, e, u: int, cx: float, cy: float) -> void:
	var y: float = e.y
	match e.id:
		"trollzito": # grita tanto que o próprio teclado explode
			if u == 1: j.som("ch_incha")
			if u in [20, 34, 48]: j.som("ch_erup"); j.treme = 11; solta(j, "px_bate", cx + (h(u) - .5) * 80, cy - 50, 24, .9)
			if u > 18 and u < 60 and u % 4 == 0: j.som("clique"); j.tiros.append({"k": "mt_tecla", "x": cx, "y": y - 110, "sx": cx + u * 7, "vx": (h(u) - .5) * 620.0, "vy": -420.0 - h(u + 3) * 260, "g": 1100.0, "t": 0, "v": 80, "meu": false, "festa": true})
			if u == 64: j.som("ch_murcha")
			if u == 88: j.som("ch_queda"); j.treme = 14; solta(j, "px_baque", cx, y + 4, 44, .8)
		"moneycoach": # o porquinho racha e cospe as economias
			if u == 1: j.som("ch_moedas")
			if u in [10, 18, 24]: j.som("quebra"); j.treme = 7; solta(j, "px_bate", cx + (h(u) - .5) * 70, cy, 30, 1.0)
			if u == 32: j.som("ch_bomba"); j.clarao = .7; j.treme = 15; solta(j, "px_moedas", cx, y - 40, 90, 1.8); solta(j, "px_crit", cx, cy, 30, 1.2)
			if u >= 32 and u < 92 and u % 3 == 0: _moeda(j, cx, y - 70, u); if u % 6 == 0: j.som("moeda")
			if u == 58: j.som("ch_queda"); j.treme = 9; solta(j, "px_baque", cx + e.dir * 50, y + 4, 60, .9)
		"climatico": # o próprio raio cai na cabeça dele
			if u in [6, 18, 30, 42]: j.som("mt_raio"); j.clarao = .5 if u != 42 else .9; j.treme = 10; solta(j, "px_raio", cx, y + 6, 40, 1.5)
			if u == 78: j.som("ch_murcha"); solta(j, "px_poof", cx, cy - 40, 60, 1.6)
			if u == 104: j.som("mt_raio"); j.treme = 5; solta(j, "px_zap", cx, cy, 34, 1.3)
			if u > 96 and u % 14 == 0: solta(j, "puf", cx + (h(u) - .5) * 30, y - 120, 40, .8, 0, -36)
		"teorico": # os tentáculos viram contra ele
			if u == 1: j.som("ch_feixe")
			if u in [28, 40, 52]: j.som("voo"); j.som("mt_corte"); solta(j, "px_corte", cx + (h(u) - .5) * 70, cy, 30, 1.2)
			if u == 34: solta(j, "px_implode", cx, cy, 46, 1.3); j.clarao = .5
			if u == 62: j.som("ch_queda"); j.treme = 12; solta(j, "px_baque", cx, y + 4, 44, .8)
			if u > 110 and u % 20 == 0: solta(j, "px_tonto", cx, y - 130, 40, 1.0)
		"ragegamer": # superaquece, entra em erupção e vira pedra
			if u == 1: j.som("ch_ferve")
			if u in [14, 28, 40]: j.som("ch_erup"); j.treme = 13; solta(j, "px_coluna", cx, y + 6, 44, 1.2); if not j.mudo: for z in 7: j.tiros.append({"k": "furia_p", "x": cx, "y": y - 110, "vx": (z - 3) * 78.0, "vy": -520.0 - h(z + u) * 200, "g": 1100.0, "t": 0, "v": 90, "meu": false, "festa": true})
			if u == 44: j.som("ch_bomba"); j.clarao = .8; solta(j, "px_bum", cx, y + 6, 90, 1.0)
			if u == 70: j.som("agua"); j.som("ch_murcha")
			if u > 66 and u < 120 and u % 7 == 0: solta(j, "puf", cx + (h(u) - .5) * 90, y - 60 - h(u + 1) * 80, 40, 1.2, 0, -60)
			if u == 84: j.som("ch_queda"); j.treme = 14; solta(j, "px_baque", cx, y + 4, 44, .8)
		"haterzinho": # ninguém respondeu: esvazia feito balão
			if u % 14 == 0 and u < 70: j.som("some")
			if u == 30: j.som("ch_murcha")
			if u > 28 and u < 64 and u % 5 == 0: solta(j, "puf", cx + (h(u) - .5) * 110, cy - 30, 26, 1.0, (h(u * 3) - .5) * 160, -80)
			if u == 66: j.som("mt_estala"); j.treme = 6; solta(j, "px_poof", cx, y + 4, 60, 1.3)
			if u == 118: j.som("vida"); solta(j, "px_amor", cx, y - 110, 60, .9)
		"botnet": # curto-circuito e tela azul
			if u < 60 and u % 9 == 0: j.som("mt_raio" if u % 18 == 0 else "raio"); j.treme = 6; solta(j, "px_choque", cx + (h(u) - .5) * 120, y - 30 - h(u * 7) * 90, 26, 1.1)
			if u == 48: j.som("ch_bomba"); j.clarao = .8; j.treme = 15; solta(j, "px_bum", cx, y - 20, 90, .9)
			if u == 66: j.som("ch_queda"); j.treme = 14; solta(j, "px_baque", cx, y + 4, 44, .8)
			if u in [84, 98]: j.som("laser")
			if u > 80 and u % 12 == 0: solta(j, "puf", cx + 50 * e.dir, y - 120, 44, .9, 0, -40)
		"guruzinha": # birra final: chora tanto que alaga a arena
			if u in [2, 30, 56]: j.som("agua")
			if u in [12, 24]: j.som("impacto"); j.treme = 8; solta(j, "px_baque", cx, y + 4, 40, .8)
			if u in [30, 52, 74, 96]: j.som("agua"); j.treme = 4; solta(j, "px_respingo", cx + (h(u) - .5) * 90, y + 4, 50, 1.2)
			if u % 6 == 0 and u < 110: j.faisca(cx + (-14 if u % 12 else 14), y - 110, Color(.55, .88, 1), 4, 230)
			if u == 60: j.som("ch_queda"); j.treme = 9
static func _des_novo(j, e, u: int, x: float, y: float, d: int, k: float) -> void:
	var W := Color.WHITE; var n: String = e.id; var q: int = Dados.meta[n + "_cai"].q.size(); var i := u * q / 126; var trem := sin(u * 2.3) * 2.5 if u < 40 else 0.0; var cor := W; var by: float = j.arena_y() + 3
	match n:
		"climatico": if u < 46: cor = W.lerp(Color(2.0, 2.2, 2.7), maxf(0, sin(u * .28)) * .8)
		"ragegamer": luz(j, x, y - 90, Color(1, .5, .12), 300, clampf((80 - u) / 40.0, 0, 1)); if u < 44: cor = W.lerp(Color(2.0, 1.2, .8), absf(sin(u * .3)) * u / 44.0)
		"moneycoach": luz(j, x, y - 60, Color(1, .85, .3), 260, .7 * clampf((120 - u) / 60.0, 0, 1))
		"botnet": if u < 60: cor = W.lerp(Color(2.2, 2.2, 2.2), maxf(0, sin(u * .24)) * .7)
	luz(j, x, y - 80, e.cor_luz, 250, .6)
	var ni := 0.0
	if n == "guruzinha": ni = 50.0 * smoothstep(24.0, 100.0, u) * (1.0 - smoothstep(134.0, 152.0, u)); luz(j, x, y - 70, Color(.5, .8, 1), 240, .5)
	var bo := maxf(0, ni - 24)
	if i < q: Dados.sp(j, n + "_cai", i, x + trem, y - bo, d, k, cor)
	else: Dados.sp(j, n + "_caido", (u - 126) / 6, x, y - bo, d, k)
	if n == "guruzinha" and ni > 1: # a poça vira piscina, com os lenços boiando
		var la := 330.0 * smoothstep(20.0, 90.0, u); var x1: float = maxf(j.arena.x, x - la); var x2: float = minf(j.arena.y, x + la); var z0 := x1
		while z0 < x2:
			var ho := roundf((ni + sin(z0 * .035 + u * .11) * 3.5 + sin(z0 * .09 - u * .07) * 2) * clampf(minf(z0 - x1, x2 - z0) / 60.0, .15, 1) / 1.5) * 1.5; j.draw_rect(Rect2(z0, by - ho, 6, ho), Color(.15, .55, .92, .55)); j.draw_rect(Rect2(z0, by - ho, 6, 3), Color(.80, .97, 1, .95)); j.draw_rect(Rect2(z0, by - ho + 3, 6, 4.5), Color(.35, .80, 1, .75)); z0 += 6
		for z in 5: Dados.sp(j, "lenco", 0, x + (z - 2) * 88 + sin(u * .03 + z) * 14, by - ni + 6 + sin(u * .11 + z * 2) * 3, 1, .9)
	if n == "trollzito" and u < 50 and u % 12 < 8: Dados.txt(j, Vector2(x, y - 190), "AAAAAAAAA".substr(0, 2 + u / 7), 22 + u / 4, Color(1, .9, .3), 1)
	if n == "haterzinho" and u > 60 and u < 118: Dados.txt(j, Vector2(x, y - 140), "ei... alguém?", 15, Color(.8, .85, 1), 1)
	if n == "botnet" and u > 70 and u % 30 < 20: Dados.txt(j, Vector2(x, y - 176), "TELA AZUL", 18, Color(.5, .8, 1), 1)
