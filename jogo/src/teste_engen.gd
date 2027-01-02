extends Node
## --engenteste 1 [--so dente] [--filma 1]: cada mecânica nova numa sala de prova, com a física de verdade. Com --filma grava /tmp/eg/<nome>_%03d.jpg
var p; var j: Jogo; var ok := 0; var tot := 0; var fil := false; var nf := 0; var nome := ""; var Y := 0.0; var foco := Vector2.ZERO; var est := "joga"
func diz(a: bool, t: String) -> void: tot += 1; ok += 1 if a else 0; print("ENG ", "ok   " if a else "FALHA ", nome, ": ", t)
func sala(k: String, esp: String, fase: String, fundo := 0) -> void:
	nome = k; nf = 0; Dados.nova(-1, false); if p.jogo: p.jogo.queue_free()
	p._inicia(fase); await get_tree().process_frame; j = p.jogo; j.titulo = 0; j.licoes = []; j.inim = []; j.novos = []; j.fila = []; j.f.canhoes = []; j.f.jatos = []; j.f.plats = []; j.f.moedas = {}; j.f.flores = []; j.f.joias = []; j.f.bandeiras = []; j.f.peds = []; j.f.molas = []; j.set_physics_process(false); j.set_process(false)
	var yy: int = j.f.alt - 8; Y = yy * 48.0
	for x in range(4, 60): for y in range(yy - 20, j.f.alt): j.f.t[y * j.f.larg + x] = Fase.SOLIDO if y >= yy + (fundo if x > 24 and x < 40 and fundo > 0 else 0) or x in [4, 59] else Fase.VAZIO
	j.f.engenhos = Engenho.le(esp.replace("Y", str(yy - 1)).replace("T", str(yy - 9)).replace("M", str(yy - 4)).replace("N", str(yy - 6))); Engenho.monta(j.f); j.palco = load("res://src/palco.gd").novo(j); j.r.x = 12 * 48.0; j.r.y = Y; j.r.dir = 1; j.r.poder = ""; j.cor = 3; j.estado = "joga"; j.r.inv = 0; foco = Vector2(20 * 48.0, Y - 190); for i in 8: await um({})
func um(c: Dictionary) -> void:
	j.ctl = {"d": c.get("d", 0), "p": c.get("p", false), "c": c.get("c", false), "b": c.get("b", false), "u": c.get("u", false)}; j.novos = []; j.surp_ok = true; j._marca(); j.passo()
	if fil and j.q % 2 == 0:
		foco.x = lerpf(foco.x, j.r.x + 60, .08); j.cam = Vector2(clampf(foco.x - j.tela.x * .5, 0, j.f.larg * 48 - j.tela.x), clampf(foco.y - j.tela.y * .5, 0, j.f.alt * 48 - j.tela.y)); j.cam_a = j.cam; j.fr = 1.0; j.queue_redraw(); await get_tree().process_frame; await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_jpg("/tmp/eg/%s_%03d.jpg" % [nome, nf], .9); nf += 1
func anda(c: Dictionary, n: int) -> void: for i in n: await um(c)
func ate(cd: Callable, c: Dictionary, n: int) -> bool:
	for i in n:
		if cd.call(): return true
		await um(c)
	return cd.call()
func _ready() -> void:
	p = get_parent(); p.set_physics_process(false); await get_tree().create_timer(.2).timeout; fil = p.arg.has("filma"); DirAccess.make_dir_recursive_absolute("/tmp/eg")
	for k in Engenho.NOME:
		if p.arg.has("so") and not k in String(p.arg.so).split(","): continue
		await call("t_" + k)
	if not p.arg.has("so") or "fisica" in String(p.arg.so).split(","): await t_fisica()
	if "formas" in String(p.arg.get("so", "")).split(","): await t_formas()
	print("ENG ", ok, "/", tot); get_tree().quit()
func t_dente() -> void:
	await sala("dente", "dente:16:Y", "1-1", 7); await ate(func(): return j.r.x > 15.0 * 48, {"d": 1}, 120); await anda({"d": 1, "p": true}, 14); await anda({"d": 1}, 3); diz(not j.eng.is_empty() and j.eng.k == "dente", "agarra a semente pulando nela"); var x0 := j.r.x; var topo := j.r.y
	for i in 30: await um({"d": 1}); topo = minf(topo, j.r.y)
	diz(topo < Y - 120, "sobe um pouco (%.1f blocos)" % ((Y - topo) / 48)); var y1 := j.r.y; await anda({"d": 1}, 60); var v := (j.r.y - y1); diz(v > 20 and v < 110, "desce devagar (%.0f por segundo)" % v); await ate(func(): return j.eng.is_empty(), {"d": 1}, 400); diz((j.r.x - x0) / 48 > 9, "voa longe (%.1f blocos)" % ((j.r.x - x0) / 48))
	await sala("dente", "dente:16:Y", "1-1"); await ate(func(): return j.r.x > 15.0 * 48, {"d": 1}, 120); await anda({"d": 1, "p": true}, 14); await anda({"d": 1}, 20); await um({"d": 1, "p": true}); diz(j.eng.is_empty() and j.r.vy < -300, "pular solta com um salto"); await anda({}, 250); diz(j.f.engenhos[0].t == 0, "a planta cresce de novo")
func t_ampulheta() -> void:
	await sala("ampulheta", "ampulheta:18:Y", "2-1"); var e := Inimigo.novo("escorpiao", 24 * 48.0, Y); j.inim = [e]; await anda({}, 20); await ate(func(): return j.r.x > 17.1 * 48, {"d": 1}, 160); await anda({"c": true}, 2); await anda({}, 20); diz(j.tempo_p > 300, "o soco para o tempo"); var ex := e.t; await anda({}, 120); diz(e.t == ex, "o inimigo fica parado"); await ate(func(): return j.r.x > 23.6 * 48, {"d": 1}, 200); diz(j.danos == 0, "encostar no inimigo parado não machuca"); await ate(func(): return j.tempo_p == 0, {}, 400); await anda({}, 60); diz(e.t > ex, "depois ele volta a andar")
	await sala("ampulheta", "ampulheta:18:Y", "2-1"); await ate(func(): return j.r.x > 15.2 * 48, {"d": 1}, 120); await anda({"d": 1, "p": true}, 30); await ate(func(): return j.tempo_p > 0, {}, 60); diz(j.tempo_p > 0 and j.r.vy < 0, "pisar nela também para o tempo e quica")
func t_bolona() -> void:
	await sala("bolona", "bolona:16:Y", "3-1"); var e := Inimigo.novo("pinguim", 30 * 48.0, Y); var e2 := Inimigo.novo("boneco", 38 * 48.0, Y); j.inim = [e, e2]; var g: Dictionary = j.f.engenhos[0]; await ate(func(): return g.e == 1, {"d": 1}, 140); diz(g.e == 1, "sai rolando quando empurra"); await ate(func(): return g.e == 2, {"d": 1}, 700); diz(e.morre > 0 or e.some, "derruba o inimigo"); diz(g.e == 2 and g.dist > 900, "estoura no fim (%.0f blocos)" % (g.dist / 48)); diz(j.ima.size() > 4, "solta %d moedas" % j.ima.size()); await anda({}, 320); diz(g.e == 0 and g.x == g.x0, "volta ao lugar")
func t_cipo() -> void:
	await sala("cipo", "cipo:22:T:5", "4-2"); var g: Dictionary = j.f.engenhos[0]; j.f.t[(int(Y / 48) - 10) * j.f.larg + 22] = Fase.SOLIDO; await ate(func(): return j.r.x > 19.4 * 48, {"d": 1, "c": true}, 120); await anda({"d": 1, "p": true, "c": true}, 24); await ate(func(): return not j.eng.is_empty(), {"d": 1, "p": true, "c": true}, 30); diz(not j.eng.is_empty(), "agarra no ar"); var mx := 0.0
	for i in 200: var d := 1 if g.w > 0 else -1; await um({"d": d}); mx = maxf(mx, absf(g.a))
	diz(mx > .7, "embala (%.0f graus)" % rad_to_deg(mx)); await ate(func(): return g.w > 0 and g.a > .25 and g.a < .6, {"d": 1}, 200); var x0 := j.r.x; await um({"d": 1, "p": true}); diz(j.eng.is_empty() and j.r.vx > 200, "solta com embalo (%.0f)" % j.r.vx); await ate(func(): return j.r.chao, {"d": 1, "p": true}, 160); diz((j.r.x - x0) / 48 > 5, "pula longe (%.1f blocos)" % ((j.r.x - x0) / 48))
func t_balanca() -> void:
	await sala("balanca", "balanca:18:M:25:T:3", "5-1"); var g: Dictionary = j.f.engenhos[0]; j.r.x = g.x; j.r.y = g.y - 20; await anda({}, 20); diz(j.r.plat != null and is_same(j.r.plat, g.ps[0]), "fica em pé na laje"); await anda({}, 130); diz(g.d > 130 and g.ps[1].y < g.y - 130, "o peso desce uma e sobe a outra (%.1f blocos)" % (g.d / 48)); diz(absf(j.r.y - g.ps[0].y) < 2, "ele desce junto"); await ate(func(): return j.r.x < 15.0 * 48, {"d": -1}, 120); await anda({}, 260); diz(absf(g.d) < 30, "volta ao meio sem ninguém"); j.r.x = g.x2; j.r.y = g.y - 230; j.r.vy = 0; await anda({}, 9); await anda({"b": true}, 34); diz(g.d < -60, "a bundada desce bem mais rápido (%.1f)" % (g.d / 48))
func t_concha() -> void:
	await sala("concha", "concha:20:Y", "6-1"); var g: Dictionary = j.f.engenhos[0]; await ate(func(): return j.r.x > 17.4 * 48, {"d": 1}, 120); await anda({"d": 1, "p": true}, 26); await ate(func(): return not j.eng.is_empty(), {"d": signi(int(g.x - j.r.x))}, 60); await anda({}, 10); diz(not j.eng.is_empty() and Engenho.esconde(j), "entra pela boca"); await ate(func(): return g.n > 20 and absf(Engenho.mira(g)) < .12, {}, 200); var y0 := j.r.y; await um({"p": true}); var t := j.r.y
	for i in 90: await um({"p": true}); t = minf(t, j.r.y)
	diz((y0 - t) / 48 > 6, "lança para o alto (%.1f blocos)" % ((y0 - t) / 48)); await ate(func(): return j.r.chao or not j.eng.is_empty(), {"d": 1}, 200); await sala("concha", "concha:20:Y", "6-1"); g = j.f.engenhos[0]; j.r.x = g.x; await anda({"u": true}, 4); diz(not j.eng.is_empty(), "entra também apertando para cima"); await ate(func(): return Engenho.mira(g) > .85, {}, 200); var x0 := j.r.x; await um({"p": true}); await ate(func(): return j.r.chao, {"d": 1, "p": true}, 200); diz((j.r.x - x0) / 48 > 6, "de lado vai longe (%.1f blocos)" % ((j.r.x - x0) / 48)); diz(j.danos == 0, "sem dano")
func t_espelho() -> void:
	await sala("espelho", "espelho:16:Y:34:M", "7-1"); var g: Dictionary = j.f.engenhos[0]; for x in range(31, 38): j.f.t[(int(Y / 48) - 3) * j.f.larg + x] = Fase.SOLIDO
	await ate(func(): return j.r.x > 30 * 48, {"d": 1}, 160); diz(absf(j.r.x - g.x2) < 60 and j.r.vx > 100, "entra em um e sai no outro com a mesma velocidade"); await anda({"d": 1}, 16); await anda({}, 50); await ate(func(): return j.r.x < 20 * 48, {"d": -1}, 160); diz(absf(j.r.x - g.x) < 70, "e volta pelo mesmo caminho"); diz(not j.f.duro_em(j.r.x, j.r.y - 20), "nunca sai dentro da parede")
func t_roda() -> void:
	await sala("roda", "roda:18:Y:24,N 25,N 26,N 27,N 30,M 31,M", "8-1"); var g: Dictionary = j.f.engenhos[0]; diz(g.ps.size() == 2, "junta as casas em pontes"); var n0 := j.f.plats.size(); await ate(func(): return not j.eng.is_empty(), {"d": 1}, 120); diz(not j.eng.is_empty(), "a roda segura quem corre"); var u := 0; while g.e == 0 and u < 400: await um({"d": 1, "c": true}); u += 1
	diz(g.e > 0 and j.f.plats.size() == n0 + 2, "carrega em %.1f s e liga a ponte" % (u / 60.0)); await ate(func(): return j.r.x > 20 * 48, {"d": 1}, 100); diz(j.r.x > 20 * 48, "ele sai andando da roda"); j.r.x = g.ps[0].x; j.r.y = g.ps[0].y - 30; j.r.vy = 0; await anda({}, 20); diz(j.r.plat != null, "a ponte segura o Riky"); await ate(func(): return g.e == 0, {}, 700); diz(j.f.plats.size() == n0, "apaga depois de dez segundos"); await anda({}, 30); diz(j.r.y > g.ps[0].y + 10, "quem ficou em cima cai")
	await sala("roda", "roda:18:Y:24,N 25,N", "8-1"); await ate(func(): return not j.eng.is_empty(), {"d": 1}, 120); await anda({"d": 1}, 10); await anda({"d": 1, "p": true}, 12); diz(j.eng.is_empty() and j.r.y < Y - 30, "pular sai da roda")
func t_notas() -> void:
	await sala("notas", "notas:0:0:18,M 22,N 26,M 30,N", "9-1"); var g: Dictionary = j.f.engenhos[0]; diz(j.f.plats.size() == 1, "só o primeiro palco existe"); var bom := true
	for i in g.ps.size(): j.r.x = g.ps[i].x; j.r.y = g.ps[i].y - 24; j.r.vy = 0; j.r.vx = 0; j.r.chao = false; j.r.plat = null; await anda({}, 24); bom = bom and j.r.plat != null and is_same(j.r.plat, g.ps[i])
	diz(bom, "cada um acende o próximo"); diz(g.deu and j.ima.size() + j.moedas_f > 5, "o último dá o prêmio"); j.r.x = 12 * 48.0; j.r.y = Y; j.r.plat = null; await anda({}, 150); diz(g.i == 0 and j.f.plats.size() == 1, "recomeça se voltar ao chão (%d)" % j.f.plats.size())
func t_troca() -> void:
	await sala("troca", "troca:0:0:16,M,a 19,M,b 22,M,a 25,M,b", "10-1"); var g: Dictionary = j.f.engenhos[0]; diz(j.f.plats.size() == 2, "metade começa acesa"); j.r.x = g.ps[0].x; j.r.y = g.ps[0].y - 20; await anda({}, 20); var caiu := 0
	for i in range(1, 4):
		await ate(func(): return j.r.chao, {}, 30); var k := 0
		while k < 90 and (k < 6 or not j.r.chao): await um({"d": 1 if j.r.x < g.ps[i].x - 8 else (-1 if j.r.x > g.ps[i].x + 22 else 0), "p": k < 22}); k += 1
		caiu += 0 if j.r.plat != null and is_same(j.r.plat, g.ps[i]) else 1; j.r.vx = 0
	diz(caiu == 0, "pulando de uma cor para a outra, sempre tem chão (erros %d)" % caiu); await anda({}, 10); var s: int = g.s; await anda({"d": 1}, 6); diz(g.s == s, "andar não troca")

## a conta do papel contra o que o jogo faz
func perto(a: float, b: float, tol: float, t: String) -> void: diz(absf(a - b) <= absf(b) * tol, "%s: medido %.2f, conta %.2f (%.1f%%)" % [t, a, b, 100.0 * absf(a - b) / maxf(.001, absf(b))])
func t_fisica() -> void:
	await sala("fisica", "cipo:22:T:6", "4-2"); var g: Dictionary = j.f.engenhos[0]; var r: Ricky = j.r; j.f.t[(int(Y / 48) - 10) * j.f.larg + 22] = Fase.SOLIDO
	var pega := func(a: float, l: float) -> void: g.a = a; g.aa = a; g.w = 0.0; g.l = l; g.ox = 0.0; g.oy = 0.0; g.e = 1; g.n = 0; g.t = 0; j.eng = g; j.eng_p = false; j.estado = "joga"; r.x = g.x + sin(a) * l * g.L; r.y = g.y + cos(a) * l * g.L + r.h - 4.0
	# 1. período de balanço pequeno = 2 pi raiz(L / g)
	pega.call(.20, .9); var l: float = .9 * g.L; var z := []; var ant: float = g.a; var mxe := 0.0
	for i in 420:
		await um({}); if ant > 0 and g.a <= 0: z.append(i + ant / (ant - g.a))
		ant = g.a; var c: PackedVector2Array = g.c; for k in range(1, c.size()): mxe = maxf(mxe, absf(c[k].distance_to(c[k - 1]) / Engenho.NO - 1.0))
	perto((z[-1] - z[0]) / (z.size() - 1) / 60.0, TAU * sqrt(l / Engenho.G0), .03, "corda: tempo de ida e volta em segundos"); diz(mxe < .06, "corda: não estica (no pior momento %.1f%%)" % (mxe * 100))
	# 2. energia: sem impulso, só perde um pouco
	pega.call(.9, .9); var e0: float = -cos(.9) * Engenho.G0 / l; await anda({}, 300); var e1: float = .5 * g.w * g.w - cos(g.a) * Engenho.G0 / l; var h0 := 1 + e0 * l / Engenho.G0; var h1 := 1 + e1 * l / Engenho.G0; diz(h1 < h0 and h1 > h0 * .35, "corda: em 5 segundos sem impulso guarda %.0f%% da altura e nunca ganha" % (100 * h1 / h0))
	# 3. velocidade embaixo = raiz(2 g h)
	pega.call(.9, .9); var vm := 0.0; for i in 60: await um({}); vm = maxf(vm, absf(g.w * l))
	perto(vm, sqrt(2 * Engenho.G0 * l * (1 - cos(.9))), .03, "corda: velocidade lá embaixo")
	# 4. o salto leva a velocidade da corda
	pega.call(-.9, .9); await ate(func(): return g.a > .05, {}, 90); var vt: float = g.w * g.l * g.L * cos(g.a); r.ap = false; await um({"p": true}); diz(j.eng.is_empty(), "corda: pular solta"); perto(r.vx, clampf(vt, -540, 540), .08, "corda: o salto sai com a velocidade dela")
	# 5. subir pela corda acelera o giro: w l² se mantém
	await anda({}, 50); pega.call(0.0, .95); g.w = 1.2; await anda({"u": true}, 6); perto(g.w * pow(g.l * g.L, 2) / (1.2 * pow(.95 * g.L, 2)), cos(g.a * .5), .10, "corda: encurtar faz girar mais depressa")
	# 6. corda solta assenta sozinha
	j.eng = {}; g.e = 0; g.t = 30; r.x = 8 * 48.0; r.y = Y; await anda({}, 420); var c2: PackedVector2Array = g.c; diz(absf(c2[-1].x - g.x) < 30 and absf(c2[-1].y - g.y - g.L) < 8, "corda: solta, para de balançar e volta ao prumo (%.0f px do meio)" % absf(c2[-1].x - g.x))
	# 7. balança: aceleração de duas massas
	await sala("fisica", "balanca:18:M:25:T:3", "5-1"); g = j.f.engenhos[0]; r = j.r; r.x = g.x; r.y = g.y; r.vy = 0; await anda({}, 3); var v0: float = g.v; await anda({}, 6); perto((g.v - v0) / .1, (Engenho.G0 * .62 / 5.4) - (g.v + v0) * .5 * 1.1, .12, "balança: aceleração com o peso do Riky"); await anda({}, 160); diz(g.d == g.D and absf(r.y - g.ps[0].y) < 2.0, "balança: para no fim da corrente com ele em cima")
	# 8. bola de neve: rola sem escorregar e acelera na ladeira
	await sala("fisica", "bolona:14:Y", "3-1"); g = j.f.engenhos[0]; g.e = 1; g.vx = 200.0; var a0: float = g.an; var x0: float = g.x; var s := 0.0; for i in 60: var xa: float = g.x; await um({}); s += (g.x - xa) / g.rad
	perto(g.an - a0, s, .02, "bola: giro igual ao chão percorrido"); diz(g.x > x0 and absf(g.vx) < 200.0 and absf(g.vx) > 170.0, "bola: no plano perde pouca velocidade (200 para %.0f)" % g.vx)
	for x in range(26, 34): for y in range(int(Y / 48) - 12, int(Y / 48) + (x - 26)): j.f.t[y * j.f.larg + x] = Fase.VAZIO
	for x in range(26, 33): j.f.t[(int(Y / 48) + x - 26) * j.f.larg + x] = Fase.RAMPA_E
	for x in range(33, 58): for y in range(int(Y / 48), int(Y / 48) + 7): j.f.t[y * j.f.larg + x] = Fase.VAZIO
	g.e = 1; g.x = 25.5 * 48; g.y = Y; g.vx = 120.0; g.vy = 0.0; g.dist = 0.0; g.rad = 20.0; await ate(func(): return g.get("m", 0.0) > .9, {}, 120); var vb: float = g.vx; await anda({}, 20); var ab: float = (g.vx - vb) / (20 / 60.0); perto(ab, 1714.0 * .5 * (1.0 if g.m > .9 else 0.0) - 13.0, .12, "bola: aceleração na ladeira de 45 graus")
	# 9. roda: a beirada anda na velocidade do pé e continua girando depois
	await sala("fisica", "roda:20:Y:30,12 31,12", "8-1"); g = j.f.engenhos[0]; r = j.r; await ate(func(): return not j.eng.is_empty(), {"d": 1}, 200); await anda({"d": 1}, 40); var w1: float = g.om; perto(g.om * Engenho.RAIO_RODA, r.vx, .05, "roda: velocidade da beirada igual à do pé"); await ate(func(): return j.eng.is_empty(), {"d": 1}, 200); await anda({}, 30); diz(g.om > 0.0 and g.om < w1, "roda: solta, continua girando e perde força")

## as 13 formas na corda, uma em cada mundo: embalo, subir, descer e saltar. Fotos em /tmp/eg/forma_<nome>_<n>.jpg
func t_formas() -> void:
	var F := ["", "capa", "ninja", "gelo", "eletrico", "gigante", "mineiro", "nuvem", "submarino", "blindado", "cabeludo", "mini"]; var W := ["1-2", "2-1", "3-9", "4-4", "5-8", "6-9", "7-3", "8-6", "9-8", "10-1", "1-2", "3-9"]
	for z in F.size():
		await sala("forma", "cipo:22:T:6", W[z]); var g: Dictionary = j.f.engenhos[0]; var r: Ricky = j.r; r.poder = F[z]; r.h = {"mini": 40.0, "gigante": 96.0}.get(F[z], r.h); var nm: String = F[z] if F[z] != "" else "riky"; await anda({}, 4)
		r.x = g.x - 10; r.y = g.y + g.L * .8 + r.h; r.vx = 200; r.vy = 40; r.chao = false; var n := 0
		for i in 10: await um({"d": 1}); if not j.eng.is_empty(): break
		diz(not j.eng.is_empty(), "%s agarra" % nm); if j.eng.is_empty(): continue
		var tira := func(k: int) -> void:
			j.cam = Vector2(clampf(g.x - j.tela.x * .5, 0, j.f.larg * 48 - j.tela.x), clampf(g.y + 130 - j.tela.y * .5, 0, j.f.alt * 48 - j.tela.y)); j.cam_a = j.cam; j.fr = 1.0; j.queue_redraw(); await get_tree().process_frame; await RenderingServer.frame_post_draw; var im := get_viewport().get_texture().get_image(); var c := im.get_size() / 2; im.get_region(Rect2i(c.x - 210, c.y - 190, 420, 380)).save_jpg("/tmp/eg/forma_%02d_%s_%d.jpg" % [z, nm, k], .92)
		for i in 170: await um({"d": 1 if g.w > 0 else -1})
		await ate(func(): return g.w < 0 and g.a < -.5, {"d": -1}, 200); await tira.call(0); await ate(func(): return g.a > -.05 and g.w > 0, {"d": 1}, 200); await tira.call(1); await ate(func(): return g.w > 0 and g.a > .6, {"d": 1}, 200); await tira.call(2)
		await anda({}, 260); var l0: float = g.l; for i in 26: await um({"u": true})
		diz(g.l < l0 or g.l <= .31, "%s sobe" % nm); await tira.call(3); for i in 22: await um({"b": true})
		await tira.call(4); for i in 90: await um({"d": 1 if g.w > 0 else -1})
		await ate(func(): return g.w > 0 and g.a > .3, {"d": 1}, 200); await um({"d": 1, "p": true}); await anda({"d": 1, "p": true}, 6); diz(j.eng.is_empty() and r.vx > 100, "%s salta para fora (%.0f)" % [nm, r.vx]); await tira.call(5)
