extends Node
## --movteste 1: mede os movimentos novos numa sala de prova feita na hora
const N := {"d": 0, "p": false, "c": false, "b": false, "u": false}
var ok := 0; var ruim := 0
func e(c: bool, n: String) -> void: print(("ok   " if c else "FALHA ") + n); ok += 1 if c else 0; ruim += 0 if c else 1
func c(d := 0, p := false, b := false, u := false) -> Dictionary: return {"d": d, "p": p, "c": false, "b": b, "u": u}
func sala(lin: Array) -> Fase:
	var f := Fase.new(); f.id = "prova"; f.larg = lin[0].length(); for l in lin: f._linha(l)
	return f
func _ready() -> void:
	var v := "......................"
	var f := sala([v, v, v, v, v, v, v, v, v, v, v, "######################", "######################"]); var ch := 11 * 48.0
	var r := Ricky.new(); r.x = 300; r.y = ch; for i in 10: r.passo(N, f)
	# altura do salto normal e do segundo seguido
	var alt := [0.0, 0.0]
	for k in 2:
		r.passo(c(0, true), f); while not r.chao: alt[k] = maxf(alt[k], ch - r.y); r.passo(c(0, r.vy < 0), f)
		r.passo(N, f)
	print("salto 1: %.0f  salto 2 seguido: %.0f (%.2f blocos)" % [alt[0], alt[1], alt[1] / 48]); e(alt[1] > alt[0] * 1.2, "segundo salto seguido sobe mais")
	for i in 30: r.passo(N, f)
	var a3 := 0.0; r.passo(c(0, true), f); while not r.chao: a3 = maxf(a3, ch - r.y); r.passo(c(0, r.vy < 0), f)
	e(absf(a3 - alt[0]) < 4, "depois de esperar volta ao salto normal")
	for i in 30: r.passo(N, f)
	# bundada
	r.passo(c(0, true), f); for i in 14: r.passo(c(0, true), f)
	r.passo(N, f); r.passo(c(0, false, true), f); e(r.bunda > 0, "baixo no ar começa a bundada"); var n := 0; r.eventos.clear(); while not r.chao and n < 200: r.passo(c(0, false, true), f); n += 1
	var bateu := false; for z in r.eventos: if z[0] == "bundada": bateu = true
	e(bateu, "bundada chega ao chão com impacto (%d quadros)" % n)
	# parede e beirada
	var g := sala(["....................", "....................", "....................", "....................", "....................", "............########", "............########", "............########", "............########", "............########", "............########", "####################"])
	r = Ricky.new(); r.x = 12 * 48 - 40; r.y = 11 * 48; for i in 5: r.passo(N, g)
	r.passo(c(1, true), g); n = 0; var esc := false; while n < 80 and not esc: r.passo(c(1, r.vy < -100), g); esc = r.parede == 1 and r.vy > 0; n += 1
	e(esc and r.vy <= Ricky.ESCORREGA + 1, "encostado na parede escorrega devagar"); var y0 := r.y; r.passo(c(1, false), g); r.passo(c(1, true), g); e(r.vx < -200 and r.vy < -500, "pulo na parede joga para o outro lado"); n = 0; while r.vy < 0 and n < 60: r.passo(c(0, true), g); n += 1
	e(r.y < y0 - 60, "pulo na parede ganha altura (%.0f)" % (y0 - r.y))
	r = Ricky.new(); r.x = 12 * 48 - 30; r.y = 5 * 48 + 20; r.vy = 40; n = 0; while r.borda == 0 and n < 60: r.passo(c(1), g); n += 1
	e(r.borda > 0, "caindo rente ao abismo ele segura na beirada"); for i in 40: r.passo(N, g)
	e(r.borda > 0, "fica pendurado sem cair"); r.passo(c(0, true), g); n = 0; while n < 70: r.passo(c(1, true), g); n += 1
	e(r.chao and absf(r.y - 5 * 48) < 2 and r.x > 12 * 48 - 14, "pular na beirada sobe para o topo (y=%.0f x=%.0f)" % [r.y, r.x])
	# toque: direcional na borda corre sem bater, e o botão de bater funciona correndo
	var tq := Toque.new(); add_child(tq); tq.ativo = true; tq.tela = Vector2(960, 540); var bt := tq._botoes(); var pd: Vector2 = bt.dir[0]
	var toca := func(i: int, p: Vector2, on: bool) -> void: var ev := InputEventScreenTouch.new(); ev.index = i; ev.position = p; ev.pressed = on; tq._input(ev)
	var larga := sala(["....................................................................................................", "....................................................................................................", "....................................................................................................", "####################################################################################################"]); r = Ricky.new(); r.x = 200; r.y = 144; for i in 5: r.passo(N, larga)
	toca.call(0, pd + Vector2(bt.dir[1] * .9, 0), true); r.eventos.clear(); for i in 120: r.passo(tq.le(), larga)
	var batidas := r.eventos.filter(func(z): return z[0] == "socos").size(); e(batidas == 0 and r.vx > Ricky.ANDA + 40, "toque: correr no direcional não bate (batidas=%d vel=%.0f)" % [batidas, r.vx])
	toca.call(1, bt.c[0], true); for i in 6: r.passo(tq.le(), larga)
	toca.call(1, bt.c[0], false); for i in 10: r.passo(tq.le(), larga)
	batidas = r.eventos.filter(func(z): return z[0] == "socos").size(); e(batidas == 1 and r.vx > Ricky.ANDA + 40, "toque: bater correndo dá um golpe só e não perde a corrida (batidas=%d vel=%.0f)" % [batidas, r.vx])
	var arr := InputEventScreenDrag.new(); arr.index = 0; arr.position = Vector2(600, 300); tq._input(arr); var lt := tq.le(); e(lt.d == 1 and not lt.c and not lt.p, "toque: dedo que escorrega do direcional não aperta outros botões"); toca.call(0, Vector2.ZERO, false); lt = tq.le(); e(lt.d == 0 and not lt.r, "toque: soltar para de correr")
	# botão da rasteira: só aparece com a Bota de gelo, um toque dá uma rasteira, parado ou no ar não faz nada, e não rouba pulo nem soco
	var z0 := sala(["....................................................................................................", "....................................................................................................", "....................................................................................................", "####################################################################################################"]); tq.solta(); r = Ricky.new(); r.x = 200; r.y = 144; for i in 10: r.passo(N, z0)
	toca.call(1, bt.s[0], true); var l1 := tq.le(); e(not l1.s, "rasteira: sem a bota o botão não existe"); tq.tem_s = true; tq.celular = true; l1 = tq.le(); e(l1.s and not l1.p and not l1.c and not l1.b, "rasteira: o botão só dá a rasteira"); toca.call(1, bt.s[0], false)
	r.rasteira = true; for i in 5: r.passo(tq.le(), z0)
	toca.call(1, bt.s[0], true); for i in 5: r.passo(tq.le(), z0)
	e(r.ras == 0, "rasteira: parado não escorrega"); toca.call(1, bt.s[0], false); toca.call(0, pd + Vector2(bt.dir[1] * .9, 0), true); for i in 40: r.passo(tq.le(), z0)
	var pode := r.pode_ras(); toca.call(1, bt.s[0], true); r.passo(tq.le(), z0); var foi := r.ras > 0 and r.h < 40; var voltas := 0; for i in 150: var a0 := r.ras; r.passo(tq.le(), z0); voltas += 1 if r.ras > a0 else 0
	e(pode and foi, "rasteira: correndo, o botão escorrega abaixado"); e(voltas == 0 and r.ras == 0, "rasteira: segurar o botão não repete sozinho"); toca.call(1, bt.s[0], false); r.passo(tq.le(), z0)
	r.x = 300; toca.call(2, bt.p[0], true); for i in 8: r.passo(tq.le(), z0)
	toca.call(1, bt.s[0], true); r.passo(tq.le(), z0); e(not r.chao and r.ras == 0 and r.bunda == 0, "rasteira: no ar não faz nada"); tq.solta()
	for k2 in [.7, 1.0, 1.4]: Dados.aj.toque = k2; var b2 := tq._botoes(); e(b2.s[0].distance_to(b2.p[0]) > b2.p[1] * 1.35 + b2.s[1] * 1.25 - 1 and b2.s[0].distance_to(b2.r[0]) > b2.r[1] * 1.3 + b2.s[1] * 1.25 - 1 and b2.s[0].y - b2.s[1] > 66, "rasteira: não encosta nos outros botões no tamanho %.1f" % k2)
	Dados.aj.toque = 1.0; print("MOV ok=%d falhas=%d" % [ok, ruim]); get_tree().quit()
