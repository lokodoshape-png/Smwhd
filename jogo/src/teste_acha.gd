extends Node
## --achacorpo 1 --tela mapa: para cada enfeite sem corpo, procura o lugar vizinho mais perto em que ele não fecha passagem
func _ready() -> void:
	var p := get_parent(); await get_tree().create_timer(.4).timeout; var m = p.atual; m.set_process(false)
	for z in range(1, 11): for k in range(1, 15): Dados.jog.abertas["%d-%d" % [z, k]] = true; Dados.jog.feitas["%d-%d" % [z, k]] = true
	for w in range(1, 12):
		m.mundo = -1; m._mundo(w - 1); m.troca_t = -1; m.foco.clear(); m.passa_t = -1
		for tab in ["mat", "enf"]:
			for a in m.m.get(tab, []):
				if tab == "mat" and int(a[3]) != 1: continue
				if tab == "enf" and not Dados.meta.has("df%d_%d" % [w, int(a[0])]): continue
				var x0: float = a[1]; var y0: float = a[2]
				if tem(m, x0, y0): continue
				var bom := Vector2.ZERO; var dist := 1e9
				for r in range(8, 150, 8):
					for g in 24:
						var q := Vector2(x0, y0) + Vector2.from_angle(g * TAU / 24) * r; a[1] = roundf(q.x); a[2] = roundf(q.y); m.corpos_k = ""
						if not (m._reg(q * m.E) & 127) or not tem(m, a[1], a[2]): continue
						var longe := true
						for n in m._nos(): if m._p(n).distance_to(q * m.E) < 70 * m.U: longe = false
						for c in m._corpos(): if c[0].distance_to(q * m.E) > 12 * m.U and ((q * m.E - c[0]) / (c[1] + Vector2(26, 16) * m.U)).length() < 1: longe = false
						if longe and r < dist: dist = r; bom = Vector2(a[1], a[2])
					if dist < 1e9: break
				a[1] = x0; a[2] = y0; m.corpos_k = ""; print("ACHA ", w, " ", tab, " ", a[0], " de ", Vector2(x0, y0), " para ", bom, " dist ", dist)
	print("ACHA fim"); get_tree().quit()
func tem(m, x: float, y: float) -> bool:
	m.corpos_k = ""
	for c in m._corpos(): if ((Vector2(x, y) * m.E - c[0]) / c[1]).length() < 1: return true
	return false
