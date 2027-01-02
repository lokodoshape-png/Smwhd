extends Node
## --provateste N: provas da auditoria de física. Salas sorteadas com blocos, plataformas e comandos ao acaso, em todas as formas; conta quadros com o corpo dentro de parede
const N := {"d": 0, "p": false, "c": false, "b": false, "u": false}
var ok := 0; var ruim := 0
func e(c: bool, n: String) -> void: print(("PROVA ok    " if c else "PROVA FALHA ") + n); ok += 1 if c else 0; ruim += 0 if c else 1
func sala(l: Array) -> Fase:
	var f := Fase.new(); f.id = "prova"; f.larg = l[0].length()
	for x in l: f._linha(x)
	return f
func sorteia(rn: RandomNumberGenerator) -> Fase:
	var lin := []
	for y in 14:
		var t := ""
		for x in 24: t += "#" if y in [0, 13] or x in [0, 23] or (y > 3 and rn.randf() < .13) else "."
		lin.append(t)
	return sala(lin)
## o corpo (com folga de 5) está dentro de parede?
func dentro(r: Ricky, f: Fase) -> bool:
	var a := r.y - r.h + 6; var b := r.y - (22.0 if r.na_rampa else 6.0); var l := r.w * .5 - 5
	for cy in range(floori(a / 48), floori(b / 48) + 1):
		for cx in range(floori((r.x - l) / 48), floori((r.x + l) / 48) + 1):
			if r._du(f, cx, cy): return true
	return false
func _ready() -> void:
	var p := get_parent(); p.set_physics_process(false)
	# 1. toque que começa e termina entre dois passos
	var tq := Toque.new(); add_child(tq); tq.ativo = true; tq.tela = Vector2(960, 540); var bt := tq._botoes()
	var toca := func(i: int, q: Vector2, on: bool) -> void: var ev := InputEventScreenTouch.new(); ev.index = i; ev.position = q; ev.pressed = on; tq._input(ev)
	toca.call(1, bt.p[0], true); toca.call(1, bt.p[0], false); var l1 := tq.le(); var l2 := tq.le(); e(l1.p and not l2.p, "toque rápido no pulo vale um pulo")
	toca.call(1, bt.c[0], true); toca.call(1, bt.c[0], false); l1 = tq.le(); l2 = tq.le(); e(l1.c and not l2.c, "toque rápido no soco vale um soco")
	toca.call(1, bt.dir[0] + Vector2(50, 0), true); toca.call(1, bt.dir[0] + Vector2(50, 0), false); l1 = tq.le(); l1 = tq.le(); e(l1.d == 0, "toque rápido no direcional não deixa andando sozinho")
	for ap in [true, false]: var k := InputEventKey.new(); k.physical_keycode = KEY_SPACE; k.keycode = KEY_SPACE; k.pressed = ap; tq._input(k)
	l1 = tq.le(); l2 = tq.le(); e(l1.p and not l2.p, "aperto rápido no teclado vale um pulo")
	for ap in [true, false]: var g := InputEventJoypadButton.new(); g.button_index = JOY_BUTTON_A; g.pressed = ap; tq._input(g)
	l1 = tq.le(); l2 = tq.le(); e(l1.p and not l2.p, "aperto rápido no controle vale um pulo"); tq.solta()
	# 2. plataforma que anda para dentro da parede com ele em cima
	var v := ".........."; var f := sala([v, v, v, v, "......####", "......####", v, v, v, "##########"]); var r := Ricky.new(); var pl := {"k": "M", "x": 240.0, "y": 6 * 48.0 - 6, "w": 96.0, "vx": 2.4, "vy": 0.0, "cai": 0}
	f.plats = [pl]; r.x = 250; r.y = pl.y; r.plat = pl; r.chao = true; var n := 0
	for i in 60: pl.x += pl.vx; r.passo(N, f); n += 1 if dentro(r, f) else 0
	e(n == 0, "plataforma de lado não enfia ele na parede (%d quadros)" % n)
	# 3. salas sorteadas, andando a esmo
	var rn := RandomNumberGenerator.new(); rn.seed = 13; var tot := 0; var quant := {}; var exemplo := {}; var qt := int(p.arg.provateste); var seg := 0; var ini := ""
	for s in qt:
		var h := sorteia(rn); var pod: String = ["", "", "mini", "capa", "ninja", "gigante", "blindado", "eletrico", "mineiro"][s % 9]
		h.plats = []
		if s % 2: for i in 3: var z := {"k": ["M", "V", "R"][i], "x0": rn.randf_range(200, 950), "y0": rn.randf_range(200, 520), "x": 0.0, "y": 0.0, "w": 96.0, "vx": 0.0, "vy": 0.0, "cai": 0, "fase": rn.randf(), "s": 1.0}; z.x = z.x0; z.y = z.y0; h.plats.append(z)
		var q := Ricky.new(); q.poder = pod; q.h = q.alt_pe(); q.x = 100; q.y = 130; var c := N.duplicate(); q.triplo = true; q.rasteira = true
		for i in 900:
			if i % 9 == 0: c = {"d": rn.randi_range(-1, 1), "p": rn.randf() < .5, "c": rn.randf() < .5, "b": rn.randf() < .15, "u": rn.randf() < .15}
			h.move_plats(i + 1); var a := Vector2(q.x, q.y); var era := dentro(q, h); var antes := [q.vx, q.vy, q.plat != null, q.borda, q.voo, q.ras, q.agachado, q.h]; q.passo(c, h); q.eventos.clear(); tot += 1
			if dentro(q, h) and seg == 0: ini = "%s -> %s,%s %s" % [a, q.x, q.y, antes]
			seg = seg + 1 if dentro(q, h) else 0
			if seg > 3: # até 3 passos é a quina arredondada no salto
				var tp: String = "plataforma" if q.plat != null or antes[2] else ("beirada" if q.borda or antes[3] else ("altura" if antes[7] != q.h else "outro")); quant[tp] = quant.get(tp, 0) + 1
				if not exemplo.has(tp) or exemplo[tp].size() < 3: if not exemplo.has(tp): exemplo[tp] = []
				if exemplo[tp].size() < 3: exemplo[tp].append(ini + " => " + "sala %d %s q%d de %s para %s,%s antes %s" % [s, pod, i, a, q.x, q.y, antes])
			if q.x < 24 or q.x > 24 * 48 - 24 or q.y > 13 * 48 + 4 or q.y < 0: quant["fora"] = quant.get("fora", 0) + 1; q.x = 100; q.y = 130; q.vx = 0; q.vy = 0
	var qn := 0; for k in quant: qn += quant[k]
	e(qn < tot * .0005, "%d passos em %d salas sorteadas: %s" % [tot, qt, quant])
	for k in exemplo: for z in exemplo[k]: print("PROVA ex ", k, " ", z)
	# 4. inimigos: mesma coisa para o corpo simples
	var de := 0; var te := 0
	for s in qt / 3:
		var h := sorteia(rn)
		for w in [30.0, 44.0, 60.0]:
			var z := {"x": 100.0, "y": 100.0, "vx": 60.0, "vy": 0.0, "w": w, "h": 40.0, "chao": false, "rampa": false}
			for i in 600:
				z.vy = minf(z.vy + 30, 900)
				if i % 50 == 0 and z.chao: z.vy = -520.0
				if i % 70 == 0: z.vx = [60.0, -60.0, 300.0, -300.0][rn.randi() % 4]
				if h.anda(z, 1 / 60.0): z.vx = -z.vx
				te += 1
				for sx in [-.5, 0, .5]:
					if h.duro_em(z.x + sx * (w - 8), z.y - 20): de += 1; break
	e(de < te * .005, "inimigos: %d de %d passos com o corpo na parede" % [de, te])
	# 5. troca de velocidade não pode pular quadro da animação do chefe nem do inimigo
	var pulos := 0
	for id in Chefe.NOVO:
		var b := Chefe.novo(id, 400, 400, false); b.golpe = "anda"; var ant: int = b.quadro()[1]; var tam: int = Dados.meta[id + "_anda"].q.size(); var nq: String = b.quadro()[0]
		for i in 400:
			b.vx = 90.0 if i / 37 % 2 else 0.0; b.t += 1; b.et = 200 + i; b.anima(); var k: int = b.quadro()[1]; var dq := posmod(k - ant, Dados.meta[b.quadro()[0]].q.size())
			if dq > 1 and b.quadro()[0] == nq: pulos += 1; print("   pulo ", id, " ", nq, " ", ant, " ", k, " i ", i)
			ant = k; nq = b.quadro()[0]
	e(pulos == 0, "chefes: %d quadros pulados ao mudar de velocidade" % pulos)
	print("PROVA %d/%d" % [ok, ok + ruim]); get_tree().quit()
