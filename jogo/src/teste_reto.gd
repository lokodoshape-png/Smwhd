extends Node
## --reto: em muitos pontos de cada mundo, segura uma direção só e mede quanto o Riky desvia para o lado
func _ready() -> void:
	var p := get_parent(); await get_tree().create_timer(.4).timeout; var m = p.atual; m.set_process(false); var rn := RandomNumberGenerator.new(); rn.seed = 5; var ruins := 0; var tot := 0; var pior := []
	for modo in [3, 14]:
		for w in range(1, 12):
			Dados.jog.abertas = {"1-1": true}; Dados.jog.feitas = {}
			for z in range(1, mini(w, 11)): for k in range(1, 15): Dados.jog.abertas["%d-%d" % [z, k]] = true; Dados.jog.feitas["%d-%d" % [z, k]] = true
			if w < 11: for k in range(1, modo + 1): Dados.jog.abertas["%d-%d" % [w, k]] = true; if k < modo: Dados.jog.feitas["%d-%d" % [w, k]] = true
			m.mundo = -1; m._mundo(w - 1); m.troca_t = -1; m.foco.clear(); m.passa_t = -1; var U: float = m.U; var ps: Array[Vector2] = []
			for i in 9000:
				var q: Vector2 = Vector2(rn.randf() * 2048, rn.randf() * 1152) * float(m.E); if m._cabe(q) and ps.size() < 22: ps.append(q)
			for q: Vector2 in ps:
				for v: Vector2 in [Vector2.RIGHT, Vector2.LEFT, Vector2.UP, Vector2.DOWN]:
					m.pos = q; m.vel = Vector2.ZERO; m.rota.clear(); m.linha.clear(); for i in 60: m._fisica(v, 1.0 / 60)
					var a: Vector2 = m.pos - q; var lado: float = absf(a.dot(v.orthogonal())) / U; tot += 1
					if lado > 44: ruins += 1; pior.append([lado, "%d (%d abertas) %s em %d,%d" % [w, modo, v, q.x / m.E, q.y / m.E]])
	pior.sort_custom(func(a, b): return a[0] > b[0]); print("RETO testes=", tot, " desvios=", ruins); for z in pior.slice(0, 6): print("RETO ", int(z[0]), " ", z[1])
	get_tree().quit()
