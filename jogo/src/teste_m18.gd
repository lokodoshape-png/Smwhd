extends Node
## --m18teste 1 --fase 4-2: flor, lâmpada, continuar de onde parou, tapete, morte na água gelada, pedras do Pedrão
var ok := 0; var ruim := 0; const N := {"d": 0, "p": false, "c": false, "b": false, "u": false, "r": false, "e": false}
func e(c: bool, s: String) -> void:
	if c: ok += 1
	else: ruim += 1
	print("M18 ", "ok    " if c else "FALHA ", s)
func abre(p, id: String) -> Jogo:
	if p.jogo: p.jogo.queue_free(); p.jogo = null
	p._inicia(id); await get_tree().process_frame; var j: Jogo = p.jogo; j.set_physics_process(false); j.titulo = 0; j.licoes = []; j.fila.clear(); j.inim.clear(); return j
func roda(j: Jogo, d: Dictionary, n: int) -> void:
	for i in n: var c := N.duplicate(); c.merge(d, true); j.ctl = c; j.passo()
func _ready() -> void:
	var p := get_parent(); await get_tree().create_timer(.3).timeout; p.set_physics_process(false); var j: Jogo = await abre(p, "4-2")
	var fl: Dictionary = j.f.flores[0]; j.r.x = fl.x - 60; j.r.y = fl.y; j.cor = 3; roda(j, {}, 20); for i in 40: if j.flor.is_empty(): roda(j, {"d": 1}, 1)
	e(not j.flor.is_empty(), "a flor prende quem pisa"); var c0 := j.cor; roda(j, {}, 14); for i in 6: roda(j, {"p": true}, 2); roda(j, {}, 2)
	roda(j, {}, 20)
	e(j.flor.is_empty() and j.cor == c0, "apertar pular solta sem machucar"); roda(j, {}, 200); j.r.x = fl.x - 60; j.r.y = fl.y; j.r.vx = 0; fl.t = 0; j.r.inv = 0; for i in 40: if j.flor.is_empty(): roda(j, {"d": 1}, 1)
	roda(j, {}, 170); e(j.flor.is_empty() and (j.cor < c0 or j.r.inv > 0), "sem apertar, ela morde e solta")
	j = await abre(p, "8-1"); var l: Dictionary = j.f.luzes[0]; j.veste("eletrico"); j.r.x = l.x * 48 - 110; j.r.y = (l.y + 1) * 48.0; j.r.dir = 1; roda(j, {}, 50); var c: Array = l.c[0]; e(j.f.em(c[0], c[1]) == Fase.VAZIO, "antes do raio não há degrau"); roda(j, {"c": true}, 1); roda(j, {}, 60); e(j.f.em(c[0], c[1]) == Fase.PLAT, "o raio acende a lâmpada e cria os degraus"); e(j.f.moedas.has((c[1] - 1) * j.f.larg + c[0]), "com moedas em cima")
	# sobe os degraus de verdade
	j.r.poder = ""; j.r.x = (c[0] - .8) * 48; j.r.y = (l.y + 1) * 48.0; j.r.vx = 0; roda(j, {}, 10); roda(j, {"p": true, "d": 1}, 34); roda(j, {"d": 0}, 40); e(j.r.y <= c[1] * 48 + 2, "dá para subir no primeiro degrau (y %.0f, degrau %d)" % [j.r.y, c[1] * 48])
	j = await abre(p, "3-4"); var lv := Vector2i(-1, -1)
	for x in range(20, j.f.larg - 10): for y in range(4, j.f.alt - 1): if lv.x < 0 and j.f.em(x, y) == Fase.LAVA and j.f.em(x, y - 1) == 0 and j.f.em(x, y - 4) == 0: lv = Vector2i(x, y)
	j.r.x = lv.x * 48 + 24; j.r.y = lv.y * 48 - 90; j.r.chao = false; var mx := 0.0; for i in 150: roda(j, {}, 1); if j.estado == "morto" and j.et > 60: mx = maxf(mx, j.r.y)
	e(j._morte18() == "m18_gela" and mx < lv.y * 48 + 60, "na água gelada vira bloco e boia (%.0f)" % (mx - lv.y * 48))
	j = await abre(p, "1-1"); j.veste("blindado"); roda(j, {}, 60); j.r.vy = 0; for k in 3: roda(j, {"c": true}, 1); roda(j, {}, 22)
	e(j.tiros.any(func(t): return t.k == "t_rocha" and t.get("esc", 0) > 2), "terceiro soco do Pedrão solta a bola de rocha")
	# continuar
	p.set_physics_process(true); Dados.nova(1); Dados.teste = false; j = await abre(p, "2-3"); j.guarda(); p._fecha_jogo(); p.nome = "menu"; p.trocando = false; p._jogar(1); await get_tree().create_timer(1.2).timeout; print("M18 dbg ", Dados.jog.get("dentro"), " ", Dados.jog.onde, " ", p.nome, " ", p.jogo, " ", p.trocando); e(p.fase == "2-3" and p.jogo != null, "Continuar volta para a fase em que parou (sem bandeira)")
	p._fecha_jogo(); p.mostra("mapa"); await get_tree().create_timer(.8).timeout; var m = p.atual; m._mundo(0); await get_tree().create_timer(.6).timeout; var alvo: Vector2 = m._acha(m._p(1) + Vector2(70, 40)); m.pos = alvo; await get_tree().create_timer(.3).timeout; var on: String = Dados.jog.onde; print("M18 dbg lugar ", Dados.jog.lugar, " pos ", m.pos / m.E, " alvo ", alvo / m.E); Dados.salva(); p.mostra("menu_principal"); await get_tree().create_timer(.3).timeout; p._jogar(1); await get_tree().create_timer(1.2).timeout; m = p.atual; e(p.nome == "mapa" and m.mundo == 0 and m.pos.distance_to(alvo) < 30, "Continuar volta ao mesmo ponto do mapa (%s %s)" % [on, str(m.pos - alvo) if p.nome == "mapa" else p.nome]); Salvos.apaga(1)
	print("M18 ok=%d falhas=%d" % [ok, ruim]); get_tree().quit()
