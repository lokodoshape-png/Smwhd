class_name GaleriaTruques
## galeria, aba Truques: as dez mecânicas dos mundos funcionando em laço, com a arte do jogo
static func lista() -> Array:
	var l := []
	for k in Engenho.NOME: l.append({"id": "truque_" + k, "k": k, "w": Engenho.MUNDO[k], "nome": Engenho.NOME[k]})
	return l
static func _r(g, a: String, i: int, x: float, y: float, d := 1, gi := 0.0) -> void: Dados.sp(g, "r13_ricky_" + a, i, x, y, d, 1.0, Color.WHITE, gi)
static func _anda(g, x: float, y: float, d := 1, v := 1.0) -> void: _r(g, "anda", int(absf(x) * v / 11.0), x, y, d)
static func carta(g, c: Rect2, x: Dictionary) -> void:
	var r := Rect2(c.position + Vector2(18, 18), Vector2(c.size.x * .60, c.size.y - 36)); var w: int = x.w; var cor := Color(Palco.FOLHA[w][0]).lightened(.15); var y: float = g._vitrine(r, w, cor) + 3; var q := int(g.t * 60); var t: float = g.t; var x0 := r.position.x; var L := r.size.x; var leg := ""
	match x.k:
		"dente":
			var u := fposmod(t, 6.0); var px := x0 + L * .24
			if u < 1.0 or u > 5.4: Dados.sp(g, "en_dente", q / 9, px, y, 1)
			else: Dados.sp(g, "en_dente_b", 0 if u < 4.2 else (2 if u < 4.9 else 3), px, y, 1)
			if u < .8: _anda(g, x0 + L * .06 + u / .8 * L * .13, y); leg = "AGARRE A SEMENTE"
			elif u < 1.0: _r(g, "pula", 1, x0 + L * .19 + (u - .8) / .2 * L * .05, y - (u - .8) * 260)
			elif u < 4.2: var k := (u - 1.0) / 3.2; var rx := px + k * L * .56; var ry := y - 52 - 70 * sin(minf(k * 3.2, PI * .5)) + 120 * maxf(0, k - .30) / .70; Dados.sp(g, "en_semente", q / 6, rx + 2, ry - 68, 1, 1.0, Color.WHITE, .12); _r(g, "corda", 3 + int(1.5 + 1.5 * sin(t * 3)), rx, ry - 72, 1, -.14); leg = "FLUTUANDO"
			else: _r(g, "parado", q / 11, px + L * .56, y); leg = "ELA CRESCE DE NOVO"
		"ampulheta":
			var u := fposmod(t, 7.0); var px := x0 + L * .34; var para := u > 1.3 and u < 5.3; var te := u if u < 1.3 else (1.3 if para else u - 4.0); var ex := x0 + L * .74 + sin(te * 2.1) * L * .12
			if para: Dados.sp(g, "en_ampu_v", clampi(int((u - 1.3) / 4.0 * 24), 0, 23), px, y, 1)
			elif u >= 5.3 and u < 6.5: var z := (u - 5.3) / 1.2; z = z * z * (3 - 2 * z); Dados.sp(g, "en_ampu_v", 23, px, y - 43 + 43 * cos(z * PI), 1, 1.0, Color.WHITE, z * PI)
			else: Dados.sp(g, "en_ampu", 0, px, y, 1)
			Dados.sp(g, "escorpiao_anda", int(te * 9), ex, y, 1 if cos(te * 2.1) > 0 else -1, 1.0, Color(.72, .74, .86) if para else Color.WHITE)
			if u < 1.0: _anda(g, x0 + L * .08 + u * L * .15, y); leg = "BATA NELA"
			elif u < 1.5: _r(g, "combo", mini(3, int((u - 1.0) * 10)), x0 + L * .23, y)
			elif u < 5.3: _anda(g, minf(x0 + L * .23 + (u - 1.5) * L * .2, x0 + L * .93), y); leg = "TEMPO PARADO"
			else: _r(g, "parado", q / 11, x0 + L * .93, y, -1); leg = "VIRANDO DE NOVO"
		"bolona":
			var u := fposmod(t, 5.0); var bx := x0 + L * .24 + maxf(0, u - .8) * L * .22; var i := clampi(int(maxf(0, u - .8) * 1.6), 0, 4); var fim := u > 3.9; var px := x0 + L * .68
			if not fim: Dados.sp(g, "en_bola%d" % i, int(fposmod(maxf(0, u - .8) * 9.0 / (1 + i * .3), 10)), bx, y, 1)
			elif u < 4.5: for z in 8: var a := z * TAU / 8; var d := (u - 3.9) * 170; Dados.ic(g, "moeda", Vector2(bx + cos(a) * d, y - 44 + sin(a) * d * .7), 26, Color.WHITE, (q / 5) % 8)
			if bx < px - 46: Dados.sp(g, "pinguim_anda", q / 8, px, y, -1)
			elif u < 3.9: var k := (bx - px + 46) / 90.0; Dados.sp(g, "pinguim_anda", 0, px + k * 110, y - sin(minf(k, 1) * PI) * 90, -1, 1.0, Color.WHITE, k * 5)
			if u > .7 and u < 1.0: _r(g, "combo", 2 if u < .8 else 3, x0 + L * .24 - 34, y)
			else: _anda(g, minf(bx - 44 - i * 5 - maxf(0, u - 1.0) * 26, x0 + L * .8), y)
			leg = "EMPURRANDO" if u < 2.4 else ("DERRUBA QUEM ESTIVER NA FRENTE" if u < 3.9 else "VIRA MOEDAS")
		"cipo":
			var m := 1 + int(t / 5.0) % 10; r = Rect2(r.position, r.size); var cw := Color(Palco.FOLHA[m][0]).lightened(.15); y = g._vitrine(r, m, cw) + 3; var ct := minf(1.0, (r.size.y - 10) / 520.0); w = m
			var me: Dictionary = Dados.meta["en_apoio%d" % m]; var n: int = me.nos + 1; var ry: float = -432.0 + me.py
			var ba := Vector2(x0 + L * .34, y); var om := sqrt(Engenho.G0 / 220.0); var a := .8 * sin(t * om); var v := .8 * om * cos(t * om); var fio := PackedVector2Array(); var px := Vector2.ZERO
			for z in n: fio.append(ba + (px + Vector2(me.pe - 40, ry)) * ct); var ai := a + v * .030 * (z - 5); px += Vector2(sin(ai), cos(ai)) * Engenho.NO
			Engenho.desenha_corda(g, m, fio, fio, 1.0, ct); _apoio(g, me, Vector2(ba.x + (me.pe - 40) * ct, ba.y - 432 * ct), ct, r); var h := fio[n - 3]; var dd := 1 if v > 0 else -1; var fo: String = ["ricky", "ninja", "gelo", "nuvem", "blindado", "capa", "eletrico", "mineiro", "cabeludo", "submarino"][m - 1]
			Dados.sp(g, "r13_%s_corda" % fo, clampi(roundi((clampf(v * dd / 2.4, -1, 1) + 1) * 4), 0, 8), h.x, h.y, dd, ct, Color.WHITE, -a); leg = "MUNDO %d: %s" % [m, Engenho.CORDA[m].to_upper()]
		"balanca":
			var d := sin(t * 1.3) * 42.0; var xa := x0 + L * .28; var xb := x0 + L * .72; var yt := r.position.y + 74; var ym := y - 104; var lado := cos(t * 1.3) > 0
			Dados.sp(g, "en_gru", 0, xa - 62, y + 2, 1, (y - yt + 26) / 456.0)
			Engenho.desenha_balanca(g, {"x": xa, "y": ym + d}, {"x": xb, "y": ym - d}, yt, d, q); _r(g, "parado", q / 11, xa if lado else xb, ym + (d if lado else -d), 1 if lado else -1); leg = "O PESO DESCE UMA E SOBE A OUTRA"
		"concha":
			var u := fposmod(t, 4.6); var px := x0 + L * .5; var a := sin(u * 2.7) * 1.0 if u < 2.9 else sin(2.9 * 2.7) * maxf(0, 1 - (u - 2.9) * 2); Dados.sp(g, "en_coxim", 0, px, y + 3, 1); Dados.sp(g, "en_concha", clampi(roundi(rad_to_deg(a) / 10.0) + 6, 0, 12), px, y - 27, 1); Dados.sp(g, "en_coxim", 1, px, y + 3, 1)
			if u < 2.9: var v := Vector2(sin(a), -cos(a)); var b := Vector2(px, y - 27) + v * (96 + 5 * sin(t * 15)); Dados.sp(g, "en_seta", 0, b.x, b.y, 1, 1.0, Color.WHITE, a); leg = "ESPERE A MIRA"
			else: var a0 := sin(2.9 * 2.7); var d := (u - 2.9) * 420; var p := Vector2(px + sin(a0) * d, y - 27 - cos(a0) * d); leg = "LANÇADO!"; if r.grow(-40).has_point(p): _r(g, "salto2", int(d / 30) % 2, p.x, p.y + 30, 1, d * .02)
		"espelho":
			var u := fposmod(t, 4.0) / 4.0; var xa := x0 + L * .36; var xb := x0 + L * .66; var passa := u > .46 and u < .56; for px in [xa, xb]: Dados.sp(g, "en_espelho", q / (3 if passa else 7), px, y + 2, 1)
			var px2 := x0 + L * .06 + u / .5 * L * .30 if u < .5 else xb + 20 + (u - .5) / .5 * L * .24; if not passa: _anda(g, px2, y)
			leg = "ENTROU EM UM" if u < .5 else "SAIU NO OUTRO"
		"roda":
			var u := fposmod(t, 6.0); var px := x0 + L * .25; var c0 := clampf(u / 2.2, 0, 1) if u < 2.2 else 1.0 - (u - 2.2) / 3.8; var corre := u < 2.2; Dados.sp(g, "en_roda_p", 0, px, y - 62, 1); Dados.sp(g, "en_roda", int(fposmod((u if corre else 2.2) * 22.0, 8)), px, y - 62, 1)
			g.draw_arc(Vector2(px, y - 62), 26, -PI / 2, -PI / 2 + TAU * c0, 24, Color(0, 0, 0, .55), 9.0); g.draw_arc(Vector2(px, y - 62), 26, -PI / 2, -PI / 2 + TAU * c0, 24, Color(.45, .95, 1), 5.0); var on := not corre and (u < 5.2 or (q / 5) % 2 == 0)
			Engenho.motores(g, x0 + L * .52, x0 + L * .94, y - 92, on, u > 5.0, q); Engenho.desenha_ponte(g, x0 + L * .52, x0 + L * .94, y - 92, on, clampf((u - 2.2) * 4, 0, 1), q)
			if corre: _r(g, "corre", int(u * 16) % 5, px, y); leg = "CARREGANDO"
			else: _r(g, "parado", q / 11, px + 86, y); leg = "PONTE LIGADA"
			Dados.sp(g, "en_roda_b", 0, px, y + 7, 1)
		"notas":
			var u := fposmod(t, 5.0); var P := [Vector2(.20, 66), Vector2(.50, 122), Vector2(.80, 178)]; var k := clampi(int(u / 1.4), 0, 2); var f := clampf((u - k * 1.4) / .55, 0, 1) if k > 0 and u < 4.6 else 1.0
			for z in 3: var p := Vector2(x0 + L * P[z].x, y - P[z].y); Engenho.coluna(g, p.x, p.y + 26, y); Dados.sp(g, "en_nota" if z <= k + (1 if f >= 1 and u - k * 1.4 > .6 else 0) else "en_nota_x", q / 6, p.x, p.y, 1, 1.0, Color.WHITE if z <= k + 1 else Color(1, 1, 1, .6))
			var a := Vector2(x0 + L * P[maxi(0, k - 1)].x, y - P[maxi(0, k - 1)].y); var b := Vector2(x0 + L * P[k].x, y - P[k].y); var p2 := a.lerp(b, f); if f < 1: p2.y -= sin(f * PI) * 46
			_r(g, "festa" if k == 2 and f >= 1 else ("parado" if f >= 1 else "pula"), q / 11 if f >= 1 else 1, p2.x, p2.y); leg = "CADA UM ACENDE O PRÓXIMO" if k < 2 else "PRÊMIO!"
		"troca":
			var u := fposmod(t, 4.8); var k := int(u / 1.2); var f := clampf((u - k * 1.2) / .65, 0, 1); var s := k % 2; var X := [.17, .39, .61, .83]; for z in 4:
				var on: bool = z % 2 == s; if on: Engenho.jatos(g, x0 + L * X[z], y - 84, q)
				Dados.sp(g, "en_troca_" + ("a" if z % 2 == 0 else "b") + ("" if on else "x"), q / 8 if on else 0, x0 + L * X[z], y - 84, 1)
			var a: float = X[posmod(k - 1, 4)]; var b: float = X[k]; if k == 0: a = .02
			_r(g, "parado" if f >= 1 else "pula", q / 11 if f >= 1 else 1, x0 + L * lerpf(a, b, f), y - 84 - sin(f * PI) * 62); leg = "PULOU, TROCOU"
	g._legenda(r, leg); var S := GaleriaMais._lado(g, c, r, x, cor, "Todos os mundos" if x.k == "cipo" else "Mundo %d" % w, ""); var yy: float = g._par(Engenho.FAZ[x.k], Vector2(S[0], S[2]), S[1], 17, Color(.94, .95, 1)) + 14
	var F: Array = ONDE[x.k]; Dados.txt(g, Vector2(S[0], yy), "Onde aparece", 17, cor.lightened(.3), 0, 5); g._par("Fases " + ", ".join(F), Vector2(S[0], yy + 24), S[1], 16, Color("ffe08a")); GaleriaMais._conta(g, c)
const ONDE := {"dente": ["1-1", "1-4", "1-9"], "ampulheta": ["2-4", "2-6", "2-9", "2-14"], "bolona": ["3-1", "3-2", "3-4", "3-6", "3-8"], "cipo": ["1-2", "1-12", "2-8", "3-9", "4-2", "4-4", "4-6", "5-8", "6-9", "7-3", "8-6", "9-8", "10-5"], "balanca": ["5-1", "5-2", "5-9"], "concha": ["6-1", "6-8", "6-11"], "espelho": ["7-6", "7-9", "7-14"], "roda": ["8-1", "8-2", "8-9"], "notas": ["9-1", "9-6", "9-14"], "troca": ["10-1", "10-2", "10-3"]}
## o apoio do balanço dentro da moldura: a copa que passaria por cima da borda é cortada
static func _apoio(g, m: Dictionary, p: Vector2, e: float, r: Rect2) -> void:
	var a: Array = m.q[0]; var k: float = m.k * e; var o := p - Vector2(a[4], a[5]) * k; var c := ceilf(maxf(0.0, r.position.y - o.y) / k)
	g.draw_texture_rect_region(Dados.fo(m.folha), Rect2(o.x, o.y + c * k, a[2] * k, (a[3] - c) * k), Rect2(a[0], a[1] + c, a[2], a[3] - c))
