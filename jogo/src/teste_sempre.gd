extends Node
## --sempreteste 1: em save zerado e com qualquer mundo recém-aberto, dá para andar da fase 1 até o portal da praça e, na praça, até a casa do Riky e todos os mundos abertos
func _ready() -> void:
	var p := get_parent(); await get_tree().create_timer(.4).timeout; var m = p.atual; var ok := 0; var mal := 0
	for w in range(1, 11):
		Dados.jog.feitas = {}; Dados.jog.abertas = {}; for z in range(1, w + 1): Dados.jog.abertas["%d-1" % z] = true
		m.mundo = -1; m.passa_t = -1.0; m._mundo(w - 1); m.troca_t = 0
		for par in [[1, 23]]: var a: bool = liga(m, par[0], par[1]); ok += 1 if a else 0; mal += 0 if a else 1; if not a: print("SEMPRE FALHA mundo %d: fase 1 -> praca" % w)
		var c: bool = dedo(m); ok += 1 if c else 0; mal += 0 if c else 1; if not c: print("SEMPRE FALHA mundo %d: no direcional" % w)
		m._mundo(10); for z in range(1, w + 1): var a: bool = liga(m, 23, z); ok += 1 if a else 0; mal += 0 if a else 1; if not a: print("SEMPRE FALHA praca: casa -> mundo %d (com %d abertos)" % [z, w])
	print("SEMPRE ok=%d falhas=%d" % [ok, mal]); get_tree().quit()
func liga(m, a: int, b: int) -> bool: # andando de verdade, com as bases sólidas dos monumentos e portais
	m.set_process(false); m.pos = m._frente(a); m.no = a; m.vel = Vector2.ZERO; m.linha.clear(); m.solta = 0; m.passa_t = -1.0; m.foco.clear(); m.rota = m._caminho(b); var t := 0.0
	if m.rota.is_empty(): print("   sem caminho ", a, ">", b, " regioes no portal: ", m._reg(m._p(b)) & 127, " ", m._reg(m._frente(b)) & 127); return false
	while t < 40 and not (m.rota.is_empty() and m.pos.distance_to(m._frente(b)) < 60): m._process(1.0 / 30); t += 1.0 / 30; m.passa_t = -1.0; m.sai_t = 0
	if t >= 40: print("   parou em ", (m.pos / m.E).round())
	return t < 40
## só empurrando o direcional na direção do próximo ponto do caminho, ida e volta
func dedo(m) -> bool:
	m.set_process(false); m.pos = m._frente(1); m.vel = Vector2.ZERO; m.rota.clear(); m.linha.clear(); m.foco.clear(); m.passa_t = -1.0; var l: Array = m.corredor.duplicate(); var volta := l.duplicate(); volta.reverse(); l += volta; var t := 0.0
	for z in l:
		var a: Vector2 = z * m.E; var t0 := t
		while m.pos.distance_to(a) > 26 * m.U and t - t0 < 6: m.dir_i = 5; m.dir_v = (a - m.pos).normalized(); m._process(1.0 / 60); t += 1.0 / 60; m.passa_t = -1.0; m.sai_t = 0
		if t - t0 >= 6: print("   direcional parou em ", (m.pos / m.E).round(), " indo para ", z); m.dir_i = -1; m.dir_v = Vector2.ZERO; return false
	m.dir_i = -1; m.dir_v = Vector2.ZERO; return true
