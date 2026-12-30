extends Node
func _ready() -> void:
	var p := get_parent(); await get_tree().create_timer(.4).timeout; var m = p.atual; m.set_process(false); var ruim := 0; var n := 0; var pior := 0.0
	for modo in [2, 4, 6, 9, 12, 14]:
		for w in range(1, 11):
			Dados.jog.abertas = {"1-1": true}; Dados.jog.feitas = {}; for z in range(1, w + 1): for k in range(1, 15): if z < w or k <= modo: Dados.jog.abertas["%d-%d" % [z, k]] = true; if z < w or k < modo: Dados.jog.feitas["%d-%d" % [z, k]] = true
			m.mundo = -1; m._mundo(w - 1); m.troca_t = -1; m.foco.clear(); m.passa_t = -1
			for a in m._nos():
				if m._some(a) or not m._aberta(a): continue
				for b in m._nos():
					if a == b or m._some(b) or not m._aberta(b): continue
					m.pos = m._frente(a); m.no = a; m.vel = Vector2.ZERO; m.linha.clear(); m.solta = 0; m.rota = m._caminho(b); var t := 0.0; n += 1
					if m.rota.is_empty(): ruim += 1; print("VALE sem caminho m", w, "/", modo, " ", a, ">", b); continue
					while t < 25 and not (m.rota.is_empty() and m.pos.distance_to(m._frente(b)) < 40): m._process(1.0 / 30); t += 1.0 / 30; m.passa_t = -1; m.sai_t = 0
					pior = maxf(pior, t)
					if t >= 25: ruim += 1; print("VALE PAROU m", w, "/", modo, " ", a, ">", b, " em ", (m.pos / m.E).round(), " rota=", m.rota, " alvo=", (m.linha[0] - m.pos).round() if not m.linha.is_empty() else "-", " cabe_alvo=", m._cabe(m.linha[0]) if not m.linha.is_empty() else "-", " npc=", m.vivos.filter(func(z): return (z.a + z.p).distance_to(m.pos) < 40).map(func(z): return [z.n, (z.a + z.p - m.pos).round()]), " corpos=", m._corpos().filter(func(c): return ((m.pos - c[0]) / c[1]).length() < 1.15).size(), " vel=", m.vel.round())
	print("VALE portais caminhos=", n, " falhas=", ruim, " mais longo=", snappedf(pior, .1), "s"); get_tree().quit()
