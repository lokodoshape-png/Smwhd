extends Node
## --vale fotos: os onze mapas em três momentos da campanha; --vale anda: anda, bate na neblina, libera e entra
func ate(n: int, w: int) -> void: for k in range(1, n + 1): Dados.jog.abertas["%d-%d" % [w, k]] = true; if k < n: Dados.jog.feitas["%d-%d" % [w, k]] = true
func _ready() -> void:
	var p := get_parent(); await get_tree().create_timer(.6).timeout; var m = p.atual; Dados.jog.moedas = 1234
	if p.arg.vale == "fotos":
		for w in String(p.arg.get("mundos", "1,2,3,4,5,6,7,8,9,10,11")).split(","):
			var i := int(w); for n in [1, 5, 14]:
				Dados.jog.abertas = {"1-1": true}; Dados.jog.feitas = {}
				for z in range(1, i if i < 11 else {1: 1, 5: 5, 14: 11}[n]): ate(15, z)
				if i < 11: if n < 14: ate(n, i)
				else: ate(15, i); Dados.jog.feitas["%d-14" % i] = true
				m.mundo = -1; m._mundo(i - 1); m.troca_t = 0; m.no = {1: 1, 5: 5, 14: 10}[n] if i < 11 else 99; if i == 10 and n == 14: m.no = 8
				m.pos = m._frente(m.no); m._perto(); var e0: float = m.E
				if p.arg.has("todo"): m.E = maxf(m.size.x / 2048, m.size.y / 1152); m.pos *= m.E / e0
				m.cam = m._alvo(); m.camy = m._alvoy(); await get_tree().create_timer(.3).timeout; get_viewport().get_texture().get_image().save_png("/tmp/vl_%02d_%02d.png" % [i, n]); m.E = e0
	if p.arg.vale == "anda": await _anda(m)
	get_tree().quit()
func seg(ks: Array, s: float) -> void:
	for on in [true, false]:
		for c in ks: var e := InputEventKey.new(); e.keycode = c; e.physical_keycode = c; e.pressed = on; Input.parse_input_event(e)
		if on: await get_tree().create_timer(s).timeout
	await get_tree().create_timer(.12).timeout
func _anda(m) -> void:
	var ok := 0; var ruim := 0; var p = get_parent(); var e := func(c: bool, n: String) -> void: print("VALE ", "ok    " if c else "FALHA ", n)
	# 1) em todos os mundos e em todos os passos da campanha, dá para ir a pé da praça até tudo o que está aberto
	var falta := []; var tot := 0; var pior := 0
	for w in range(1, 11):
		for n in range(1, 11 if w < 10 else 9):
			Dados.jog.abertas = {"1-1": true}; Dados.jog.feitas = {}; for z in range(1, w): Dados.jog.abertas["%d-1" % z] = true
			for k in range(1, n + 1): Dados.jog.abertas["%d-%d" % [w, k]] = true; if k > 2 and w < 10: Dados.jog.abertas["%d-14" % w] = true
			for sec in ([[], [11], [11, 12], [11, 12, 13]] if n == 10 else [[]]):
				for k in sec: Dados.jog.abertas["%d-%d" % [w, k]] = true
				m.mundo = -1; m._mundo(w - 1); m.pos = m._frente(23); var t0 := Time.get_ticks_usec()
				for k in m._nos():
					if not m._aberta(k): continue
					tot += 1; if m._caminho(k).is_empty(): falta.append("%d-%d com %d abertas" % [w, k, n])
				pior = maxi(pior, Time.get_ticks_usec() - t0)
	e.call(falta.is_empty(), "%d caminhos a pé, nenhum bloqueado %s (pior mundo %d ms)" % [tot, falta.slice(0, 6), pior / 1000])
	# 2) neblina segura o Riky
	Dados.nova(-1, false); m.mundo = -1; m._mundo(0); m.pos = m._frente(1); m.av = ""; var bo := Vector2.INF; var tc := KEY_RIGHT
	for cy in range(4, 280, 2):
		for cx in range(4, 508, 2):
			var q: Vector2 = Vector2(cx, cy) * 4 * m.E; if bo != Vector2.INF or m._reg(q) & 127 != 1 or not m._cabe(q): continue
			for dr in [[Vector2.RIGHT, KEY_RIGHT], [Vector2.DOWN, KEY_DOWN], [Vector2.LEFT, KEY_LEFT]]: if m._reg(q + dr[0] * 24) & 127 == 2 and m._reg(q + dr[0] * 60) & 127 == 2: bo = q; tc = dr[1]
	m.pos = bo; await seg([tc], .8); e.call(m._reg(m.pos) & 127 == 1 and "1-1" in m.av, "andar para a neblina para na borda e explica: " + m.av)
	m.pos = m._frente(1); var x0: Vector2 = m.pos; var an := 0.0; for tl in [KEY_LEFT, KEY_RIGHT]: m.pos = x0; await seg([tl], .5); an = maxf(an, absf(m.pos.x - x0.x))
	e.call(an > 60, "seta segura anda livre"); await seg([KEY_E], .1); e.call(m.mundo == 0 and "castelo" in m.av, "mundo 2 trancado: " + m.av)
	m._mundo(10); await get_tree().create_timer(.7).timeout; e.call(m.mundo == 10 and m.no == 1 and m.junto, "praça abre com o Riky na ilha do mundo 1"); for k in range(2, 11): m.no = k; m.pos = m._p(k); m._entra(); if m.mundo != 10: e.call(false, "entrou no mundo trancado %d" % k); m.mundo = 10; m._monta()
	m.pos = m._acha(m._p(99)); m.av = ""; await seg([KEY_RIGHT], 3.0); e.call(m._reg(m.pos) & 127 in [99], "ponte fechada segura o Riky: " + m.av)
	# 3) vence a 1-1: abre só a 1-2, com cor de volta
	m._mundo(0); Dados.jog.onde = "1-1"; var nv := Dados.conclui("1-1", false, 1); m.no = 1; m.pos = m._frente(1); m.novas = nv; m._revela(); e.call(nv == ["1-2"] and m.ver_t >= 0 and not m.foco.is_empty(), "vencer a 1-1 abre só a 1-2 e a câmera mostra"); await get_tree().create_timer(1.6).timeout; get_viewport().get_texture().get_image().save_png("/tmp/va_1.png"); await get_tree().create_timer(2.6).timeout; e.call(m.foco.is_empty() and m._livre(), "o controle volta para o jogador")
	m.rota = m._caminho(2); var nf := Time.get_ticks_msec(); var px := 0.0
	var nq := 0
	while not m.rota.is_empty() and nq < 1500:
		nq += 1
		await get_tree().process_frame; px = maxf(px, m.preso_r)
	print("VALE ida 1-1 > 1-2: ", nq, " quadros, ", (Time.get_ticks_msec() - nf) / 1000.0, " s, preso no máximo ", snappedf(px, .1), " pos=", (m.pos / m.E).round(), " rota=", m.rota, " linha=", m.linha.size(), " livre=", m._livre(), " no=", m.no, " junto=", m.junto)
	e.call(m.no == 2 and m.junto and Dados.jog.onde == "1-2", "anda sozinho até a 1-2"); e.call(m._caminho(3).is_empty(), "sem caminho para a 1-3 ainda")
	# 4) baú, casa, porta e praça
	var md: int = Dados.jog.moedas; m.pos = m._acha(m._p(24)); await get_tree().create_timer(.3).timeout; e.call(int(Dados.jog.moedas) == md + 100, "baú escondido dá moedas uma vez"); m.pos = m._acha(m._p(24)); await get_tree().create_timer(.3).timeout; e.call(int(Dados.jog.moedas) == md + 100, "baú não repete")
	m.no = 21; m.pos = m._frente(21); m._perto(); await seg([KEY_ENTER], .05); await get_tree().create_timer(.5).timeout; e.call(m.loja != null, "Enter na casinha abre a loja do Henrique"); await get_tree().create_timer(.6).timeout; get_viewport().get_texture().get_image().save_png("/tmp/va_2.png"); m.loja._sai(); await get_tree().create_timer(.6).timeout; e.call(m.loja == null, "a loja fecha"); Dados.conclui("1-2", false, 0); m._monta()
	m.no = 14; m.pos = m._frente(14); m._perto(); m._entra(); e.call("Trancada" in m.av and not m.entrando, "a 1-14 pede a chave: " + m.av); Dados.jog.chaves["1"] = true; m._entra(); e.call(Loja.porta_aberta(1), "a chave abre a porta")
	m._sai(); await get_tree().create_timer(.4).timeout; get_viewport().get_texture().get_image().save_png("/tmp/ps_1.png"); await get_tree().create_timer(1.5).timeout; e.call(m.mundo == 10 and m.passa_t < 0 and m._livre(), "Esc leva à praça com a passagem em círculo"); m.no = 1; m.pos = m._frente(1); m._entra(); await get_tree().create_timer(.75).timeout; get_viewport().get_texture().get_image().save_png("/tmp/ps_2.png"); await get_tree().create_timer(1.2).timeout; e.call(m.mundo == 0 and m.junto and m.no == 23, "e a ponte volta ao mundo 1, saindo do portal da praça"); get_viewport().get_texture().get_image().save_png("/tmp/ps_3.png")
	var sem := []; for z in range(1, 11): Dados.jog.abertas["%d-1" % z] = true
	for w in range(1, 11):
		m.mundo = -1; m._mundo(w - 1); m.pos = m._frente(1); if m._caminho(23).is_empty() or not m._aberta(23): sem.append(w)
	e.call(sem.is_empty(), "os dez mundos têm saída a pé para a praça %s" % [sem])
