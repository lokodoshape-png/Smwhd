class_name Nascente
## cada nascente tem uma função no jogo, conforme a matéria:
## 1 água empurra para cima · 2 areia deixa lento · 3 gelo congela · 4 gosma enfraquece o pulo · 5 lava queima
## 6 vento arremessa · 7 cristal deixa leve · 8 vapor queima e joga para cima · 9 fogo sombrio queima · 10 raio dá choque
const DIZ := ["", "A água empurra você para cima. Pule lá do alto!", "A areia grudou! Você fica lento por um tempo.", "Congelou! Aperte pular várias vezes para quebrar o gelo.", "A gosma prende o pé: o pulo sai fraco por um tempo.", "Lava queima! Passe quando o jato baixar.", "O vento arremessa você bem para o alto!", "O cristal deixa você leve. Aproveite para pular bem alto!", "Vapor quente queima e joga para cima!", "Fogo sombrio queima! Espere apagar.", "Choque! Com o poder elétrico você passa sem dano."]
const FAZ := ["", "Empurra você para cima. Boie no alto e pule de lá.", "Gruda no corpo e deixa você lento por um tempo.", "Congela. Aperte pular várias vezes para quebrar o gelo.", "Prende o pé: o pulo sai fraco por um tempo.", "Queima. Só o Cabeludo passa sem dano.", "Arremessa você bem para o alto.", "Deixa você leve: o pulo vai muito mais alto.", "Queima e joga você para cima.", "Queima. Só o Cabeludo passa sem dano.", "Dá choque. Com o poder elétrico você passa sem dano."]
const SOM := ["", "agua", "tr_asas", "tr_gelo", "ch_incha", "fogo", "mt_vento", "ab_cristal", "ab_vup", "fogo", "raio"]
const ALTO := 174.0; const PEDRA := 12.0 # altura da borda de pedra
const COR := [Color.WHITE, Color(.72, .93, 1), Color(.95, .74, .30), Color(.80, .96, 1), Color(.45, .95, .35), Color(1, .6, .2), Color.WHITE, Color(1, .6, 1), Color(.95, .97, 1), Color(1, .3, .35), Color(.5, .95, 1)]
## distância até o teto em cima da boca: o jato bate nele e para
static func teto(f: Fase, jt: Dictionary) -> float:
	if not jt.has("teto"):
		jt.teto = 999.0
		for k in range(1, 5):
			var y := floori((jt.y - 2) / 48.0) - k + 1
			if Fase.duro(f.em(floori(jt.x / 48.0), y)): jt.teto = jt.y - (y + 1) * 48.0; break
	return jt.teto
## altura do jato agora, acima do chão (0 = apagado). Serve para a física e para o desenho
static func alto(f: Fase, jt: Dictionary, w: int, q: int) -> float:
	var t := posmod(q + int(jt.f), 180) - 125
	if t < 0: return 0.0
	var a := ALTO
	if t < 9: a *= 1.0 - pow(1.0 - (t + 1) / 9.0, 2.0)
	elif t >= 44: a = a * maxf(0.0, 1.0 - pow((t - 43) / 11.0, 1.7)) if w in Dados.CAI else (a if t < 48 else 0.0)
	return minf(a, teto(f, jt))
## quanto a borda de pedra levanta quem pisa nela: sobe pela lateral, reta em cima
static func borda(f: Fase, x: float, y: float) -> float:
	for jt in f.jatos:
		var dx := absf(jt.x - x); if dx < 34.0 and y <= jt.y + 2 and y > jt.y - PEDRA - 1: return minf(y, jt.y - PEDRA * smoothstep(34.0, 24.0, dx))
	return y
static func _conta(j, w: int) -> void: # explica na primeira vez que o jogador encontra cada uma
	if j.mudo: return
	var v: Array = Dados.jog.get("nasc", [])
	if not w in v: v = v.duplicate(); v.append(w); Dados.jog["nasc"] = v; j.diz(DIZ[w])
## antes do passo do Riky: acerta a força que o jato faz nele
static func passo(j) -> void:
	var r: Ricky = j.r; var f: Fase = j.f; var q: int = j.q
	if r.jat_p > 0: r.jat_p -= 1
	if f.jatos.is_empty() and r.pesado + r.grude + r.leve + r.congel == 0: return
	if r.congel > 0: # dentro do bloco de gelo: cada aperto racha um pouco
		if j.ctl.p and not r.ap: r.congel -= 13; j.som("bica"); if not j.mudo: j.faisca(r.x, r.y - 40, COR[3], 5, 150)
		r.ap = j.ctl.p; r.congel -= 1; j.ctl = {"d": 0, "p": false, "c": false, "b": false, "u": false}
		if r.congel <= 0: solta_gelo(j)
	if j.estado != "joga" or r.treno or r.escada or r.borda > 0 or r.poder == "rickanjo" or r.molhado: return
	for jt in f.jatos:
		var dx := absf(jt.x - r.x)
		if dx > 60: continue
		var w: int = j.mundo_nasc(); var a := alto(f, jt, w, q)
		if a < 12: continue
		var topo: float = jt.y - a
		if dx > 20.0 + r.w * .25 or r.y < topo - (6.0 if not w in [1, 6] else 2.0) or r.y - r.h > jt.y: continue
		_toca(j, r, jt, w, topo, a)
static func _toca(j, r: Ricky, jt: Dictionary, w: int, topo: float, a: float) -> void:
	match w:
		1:
			if r.jat_p > 0: return
			var peso := .55 if r.poder in ["gigante", "blindado"] else (1.15 if r.poder in ["mini", "submarino"] else 1.0)
			var alvo := topo + 12.0 + sin(j.q * .16) * 5.0 + (1.0 - minf(peso, 1.0)) * a * .8
			if j.ctl.p and not r.ap: r.jat_p = 20; r.coiote = 6; r.bunda = 0; j.faisca(r.x, r.y, COR[1], 12, 240); _conta(j, 1); return # salto a partir da água
			r.jorro = clampf((alvo - r.y) * 9.0, -560.0 * peso, 220.0); r.bunda = 0; r.bx = true; r.pulos = 0; r.tri = 0; r.voo = 0
			if r.ctl_d == 0: r.vx = move_toward(r.vx, clampf((jt.x - r.x) * 4.0, -90.0, 90.0), 14.0)
			if r.molha == 0: j.som("agua")
			r.molha = 26; if j.q % 3 == 0: j.faisca(r.x + sin(j.q) * 12.0, minf(r.y, jt.y - 8), COR[1], 2, 170)
			_conta(j, 1)
		6:
			if r.jat_p > 0: return
			r.jat_p = 46; r.lancado = 15; r.bunda = 0; r.voo = 0; r.pulos = 0; r.tri = 0; r.chao = false; r.plat = null; r.agachado = false; j.som("voo"); j.faisca(r.x, r.y, COR[6], 14, 260); _conta(j, 6)
		2:
			if r.estrela > 0: return
			if r.pesado < 90: j.som("tr_raspa"); j.faisca(r.x, r.y - 30, COR[2], 10, 170)
			r.pesado = 150; r.vx *= .90; _conta(j, 2)
		3:
			if r.estrela > 0 or r.poder == "gelo" or r.congel > 0 or r.jat_p > 0: return
			r.congel = 96; r.jat_p = 220; r.bunda = 0; r.voo = 0; r.giro = 0; r.soco = 0; r.agachado = false; r.vx *= .5; j.som("gelo"); j.faisca(r.x, r.y - 40, COR[3], 20, 260); _conta(j, 3)
		4:
			if r.estrela > 0: return
			if r.grude < 90: j.som("ch_murcha"); j.faisca(r.x, r.y - 20, COR[4], 10, 170)
			r.grude = 150; _conta(j, 4)
		7:
			if r.leve < 150: j.som("ab_cristal"); j.faisca(r.x, r.y - 40, COR[7], 18, 260)
			r.leve = 210; _conta(j, 7)
		5, 9:
			if r.poder != "cabeludo": _conta(j, w); if r.inv == 0 and r.estrela == 0: r.chama = 70; r.chama_w = w; j.machuca("jato")
		8:
			if r.inv == 0 and r.estrela == 0: _conta(j, 8); r.chama = 46; r.chama_w = 8; j.machuca("jato"); if j.estado == "joga": r.lancado = 7; r.chao = false
		10:
			if r.poder == "eletrico":
				if j.q % 5 == 0: j.faisca(r.x, r.y - 40, Color(1, .95, .4), 4, 240)
			elif r.inv == 0 and r.estrela == 0: _conta(j, 10); j.clarao = maxf(j.clarao, .5); j.som("raio"); r.chama = 48; r.chama_w = 10; j.machuca("raio")
static func solta_gelo(j) -> void:
	var r: Ricky = j.r; r.congel = 0; r.jat_p = maxi(r.jat_p, 70); r.trava = 0; j.som("quebra"); if j.mudo: return
	for i in 9: j.fx.append({"k": "lgelo", "x": r.x + j.rng.randf_range(-20, 20), "y": r.y - j.rng.randf_range(8, 70), "vx": j.rng.randf_range(-220, 220), "vy": j.rng.randf_range(-360, -80), "t": 0, "d": 40, "r": i, "c": Color.WHITE})
## inimigos, tiros e itens também sentem: água e vento jogam para o alto, água apaga fogo, vento desvia o tiro
static func mundo(j) -> void:
	var f: Fase = j.f; if f.jatos.is_empty(): return
	var w: int = j.mundo_nasc(); if not w in [1, 6]: return
	for jt in f.jatos:
		if absf(jt.x - j.r.x) > 1000: continue
		var a := alto(f, jt, w, j.q); if a < 40: continue
		for e in j.inim: if e.morre == 0 and e.gelo == 0 and not e.voa and e.chao and e.est == 0 and absf(e.x - jt.x) < 24 and absf(e.y - jt.y) < 20 and e.h < a - 20: e.vy = -420.0 if w == 1 else -640.0; e.chao = false; j.faisca(e.x, e.y, COR[w], 8, 200)
		for t in j.tiros:
			if absf(t.x - jt.x) > 24 or t.y < jt.y - a or t.y > jt.y: continue
			if w == 1 and t.k in ["fogo", "furia_p", "t_magma"]: j.efeito("fx_agua", t.x, t.y + 14, .7); j._fim_tiro(t); t.t = 99999
			elif w == 6: t.vy -= 46.0
		for t in j.itens: if t.has("vy") and absf(t.x - jt.x) < 26 and t.y > jt.y - a and t.y <= jt.y + 4: t.vy = -260.0
## o que fica no corpo depois do contato: cada efeito tem desenho próprio
static func _pinga(j, n: String, x: float, y: float, vx: float, vy: float, g: float, d: int, e := 1.0) -> void: j.fx.append({"k": "ef", "n": n, "x": x, "y": y, "vx": vx, "vy": vy, "g": g, "t": 0, "d": d, "e": e, "dr": 1 if j.rng.randf() < .5 else -1, "r": 1, "c": Color.WHITE})
static func marca(j) -> void:
	var r: Ricky = j.r; if j.pausado or j.mudo or j.estado != "joga" or not j.flor.is_empty(): return
	var R: RandomNumberGenerator = j.rng; var q: int = j.q
	if r.pesado > 0 and q % 8 == 0: _pinga(j, "ng_areia" if q % 16 == 0 else "ng_areia2", r.x + R.randf_range(-15, 15), r.y - R.randf_range(18, r.h), R.randf_range(-14, 14), 12.0, 9.0, 30)
	if r.grude > 0 and q % 13 == 0: _pinga(j, "ng_gosma", r.x + R.randf_range(-15, 15), r.y - R.randf_range(16, 46), 0.0, 6.0, 5.0, 34)
	if r.molha > 0 and q % 7 == 0: _pinga(j, "ng_agua", r.x + R.randf_range(-16, 16), r.y - R.randf_range(10, r.h), R.randf_range(-10, 10), 8.0, 14.0, 26)
	if r.leve > 0 and q % 9 == 0: _pinga(j, "ng_cristal", r.x + R.randf_range(-26, 26), r.y - R.randf_range(4, r.h), 0.0, -34.0, 0.0, 30, R.randf_range(.7, 1.15))
	if r.leve > 0: j.brilha.append([Vector2(r.x, r.y - 38), COR[7], 90.0, .30 * minf(1, r.leve / 40.0)])
	if r.chama > 0: j.brilha.append([Vector2(r.x, r.y - 36), COR[r.chama_w], 120.0, .5 * minf(1, r.chama / 20.0)])
	if r.chama > 0 and r.chama_w == 8 and q % 5 == 0: _pinga(j, "puf", r.x + R.randf_range(-16, 16), r.y - R.randf_range(10, r.h), 0.0, -40.0, 0.0, 26, .8)
## cor do corpo durante o efeito
static func tinta(r: Ricky) -> Color:
	var c := Color.WHITE
	if r.pesado > 0: c = c.lerp(Color(1.10, .96, .70), minf(1, r.pesado / 30.0))
	if r.grude > 0: c = c.lerp(Color(.72, 1.12, .66), .8 * minf(1, r.grude / 30.0))
	if r.leve > 0: c = c.lerp(Color(1.16, .96, 1.22), .7 * minf(1, r.leve / 30.0))
	if r.chama > 0 and r.chama_w in [5, 9]: c = c.lerp(Color(.62, .50, .48), minf(1, r.chama / 24.0))
	return c
## por cima do corpo: montinho de areia e poça de gosma no pé, labareda na roupa, choque em volta
static func corpo(j) -> void:
	var r: Ricky = j.r; if j.estado != "joga": return
	var q: int = j.q; var e := .5 if r.poder == "mini" else (1.4 if r.poder == "gigante" else 1.0)
	if r.chao and r.pesado > 0: Dados.sp(j, "ng_monte", q / 6, r.x, r.y + 6, r.dir, e * minf(1, .45 + r.pesado / 60.0))
	if r.chao and r.grude > 0: Dados.sp(j, "ng_poca", q / 6, r.x, r.y + 6, r.dir, e * minf(1, .45 + r.grude / 60.0))
	elif r.grude > 0 and r.no_chao == 0 and r.vy < 0 and r.vy > -460: Dados.sp(j, "ng_gosma", 3, r.x, r.y + 14, 1, 1.2)
	if r.chama > 0:
		var k := minf(1, r.chama / 22.0) * e
		if r.chama_w == 10: Dados.sp(j, "ng_arco", q / 3, r.x, r.y - r.h * .5, 1 if (q / 9) % 2 == 0 else -1, 1.9 * e)
		elif r.chama_w in [5, 9]:
			var n := "ng_chama" if r.chama_w == 5 else "ng_chama9"
			for z in [[-13.0, -30.0, 0, .9], [12.0, -44.0, 3, .75], [2.0, -12.0, 5, 1.0]]: Dados.sp(j, n, q / 4 + int(z[2]), r.x + z[0] * e, r.y + z[1] * e + 14.0, 1 if z[0] > 0 else -1, k * z[3])
## bloco de gelo em volta do Riky
static func casca(j) -> void:
	var r: Ricky = j.r; if r.congel <= 0: return
	var tr := sin(j.q * .9) * 1.6 if r.congel < 40 else 0.0; var m: Dictionary = Dados.meta["casca_2"]; var g: Array = m.q[0 if r.congel > 62 else (1 if r.congel > 30 else 2)]; var lw := r.w + 40.0; var lh := r.alt_pe() + 18.0
	j.draw_set_transform(Vector2(r.x + tr, r.y + 5), 0, Vector2(lw / g[2], lh / g[3])); j.draw_texture_rect_region(Dados.fo(m.folha), Rect2(-g[4], -g[5], g[2], g[3]), Rect2(g[0], g[1], g[2], g[3])); j.draw_set_transform(Vector2.ZERO)
