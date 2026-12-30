extends Node
## --dedo 1: toques de verdade (eventos de tela) no mapa: direcional nas oito direções, dois dedos, arrastar, soltar, tocar em portal e em botão
var ok := 0; var ruim := 0; var m
func e(c: bool, n: String) -> void: print(("DEDO ok   " if c else "DEDO FALHA ") + n); ok += 1 if c else 0; ruim += 0 if c else 1
func _tela(p: Vector2) -> Vector2: return get_viewport().get_screen_transform() * (m.get_global_transform_with_canvas() * p)
func toca(i: int, p: Vector2, on: bool) -> void: var ev := InputEventScreenTouch.new(); ev.index = i; ev.position = _tela(p); ev.pressed = on; Input.parse_input_event(ev)
func arrasta(i: int, p: Vector2) -> void: var ev := InputEventScreenDrag.new(); ev.index = i; ev.position = _tela(p); Input.parse_input_event(ev)
func espera(s: float) -> void: await get_tree().create_timer(s).timeout
func _poe(w: int, x: float, y: float) -> void: m.mundo = -1; m._mundo(w - 1); m.troca_t = -1; m.foco.clear(); m.passa_t = -1; m.pos = Vector2(x, y) * m.E; m.rota.clear(); m.linha.clear(); m.cam = m._alvo(); m.camy = m._alvoy(); m.vel = Vector2.ZERO
func _ready() -> void:
	var p := get_parent(); await espera(.5); m = p.atual
	Dados.jog.abertas = {"1-1": true}; Dados.jog.feitas = {}
	for z in range(1, 4): for k in range(1, 15): Dados.jog.abertas["%d-%d" % [z, k]] = true; Dados.jog.feitas["%d-%d" % [z, k]] = true
	var c: Vector2 = m._dir_c(); var rr: float = m._dir_r()
	for i in 8:
		_poe(2, 1000, 700); await espera(.15); var v := Vector2.from_angle(i * PI / 4 + .12); var a: Vector2 = m.pos; toca(0, c + v * rr * .8, true); await espera(.55); var d: Vector2 = m.pos - a; toca(0, c + v * rr * .8, false); await espera(.35)
		var al := Vector2.from_angle(i * PI / 4); var ang := absf((d * Vector2(1, 1.19)).angle_to(al)); e(d.length() > 25 and ang < .15, "direção %d: anda para onde o dedo aponta (andou %d, desvio %.0f graus)" % [i * 45, d.length(), rad_to_deg(ang)])
		a = m.pos; await espera(.3); e(m.pos.distance_to(a) < 4, "direção %d: soltou, parou" % (i * 45))
	_poe(2, 1000, 700); toca(0, c, true); await espera(.4); e(m.pos.distance_to(Vector2(1000, 700) * m.E) < 3, "dedo parado no meio (zona morta) não anda"); arrasta(0, c + Vector2(rr * 2.5, 0)); await espera(.4); e(m.pos.x > 1010 * m.E, "arrastar para fora do círculo continua valendo")
	toca(1, Vector2(m.size.x * .6, m.size.y * .4), true); await espera(.05); toca(1, Vector2(m.size.x * .6, m.size.y * .4), false); await espera(.1); e(m.dir_i == 0, "segundo dedo não rouba o direcional"); toca(0, c, false); await espera(.4); m.rota.clear(); m.linha.clear()
	_poe(2, 1000, 700); await espera(.2); toca(0, c + Vector2(4, 3), true); await espera(.06); toca(0, c + Vector2(4, 3), false); await espera(.3); e(m.rota.is_empty() and m.pos.distance_to(Vector2(1000, 700) * m.E) < 3, "toque rápido no direcional não manda andar nem entra em fase")
	var alvo := -1; for k in m._nos(): if not m._some(k) and k < 20: var q: Vector2 = m._p(k) - Vector2(m.cam, m.camy); if q.x > 330 and q.x < m.size.x - 120 and q.y > 120 and q.y < m.size.y - 90: alvo = k
	if alvo > 0:
		var q: Vector2 = m._p(alvo) - Vector2(m.cam, m.camy) - Vector2(0, 30); toca(0, q, true); await espera(.06); toca(0, q, false); await espera(4.0); e(m.no == alvo and m.pos.distance_to(m._frente(alvo)) < 40, "tocar no portal %d leva o Riky até ele, sem entrar sozinho" % alvo)
	Input.action_press("ui_right"); Input.action_release("ui_right"); print("DEDO ok=%d falhas=%d" % [ok, ruim]); get_tree().quit()
