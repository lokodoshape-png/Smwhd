extends Node
## --gente: os moradores dos 11 mapas ficam em chão liberado, separados uns dos outros, fora dos monumentos, e o Riky não os atravessa
func _ready() -> void:
	var p := get_parent(); await get_tree().create_timer(.4).timeout; var m = p.atual; m.set_process(false); var falhas := 0; var cont := 0
	for modo in [4, 14]:
		for w in range(1, 12):
			Dados.jog.abertas = {"1-1": true}; Dados.jog.feitas = {}
			for z in range(1, mini(w, 11)): for k in range(1, 15): Dados.jog.abertas["%d-%d" % [z, k]] = true; Dados.jog.feitas["%d-%d" % [z, k]] = true
			if w < 11: for k in range(1, modo + 1): Dados.jog.abertas["%d-%d" % [w, k]] = true; if k < modo: Dados.jog.feitas["%d-%d" % [w, k]] = true
			if w == 11 and modo == 4: Dados.jog.abertas = {"1-1": true}; Dados.jog.feitas = {}
			m.mundo = -1; m._mundo(w - 1); m.troca_t = -1; m.foco.clear(); m.passa_t = -1; var U: float = m.U; m.pos = Vector2(-9000, -9000); var n: int = m.vivos.size(); var fora := {}; var junto := {}; var pedra := {}
			for i in 2700:
				m._vive(1.0 / 30)
				for a in n:
					var z: Dictionary = m.vivos[a]; if z.z > 2 * U: continue
					var f: Vector2 = z.a + z.p; if m._parado(f): continue
					if not m._pisa(f): fora[a] = fora.get(a, 0) + 1
					for c in m._corpos(): if ((f - c[0]) / c[1]).length() < .8: pedra[a] = pedra.get(a, 0) + 1
					for b in range(a + 1, n): var y: Dictionary = m.vivos[b]; if y.z <= 2 * U: if ((f - y.a - y.p) * Vector2(1, 1.5)).length() < 28 * U: junto["%s+%s" % [z.n, y.n]] = junto.get("%s+%s" % [z.n, y.n], 0) + 1
			for a in fora: falhas += 1; print("GENTE m%d/%d FORA %s %d%%" % [w, modo, m.vivos[a].n, fora[a] / 27.0])
			for a in pedra: falhas += 1; print("GENTE m%d/%d NO MONUMENTO %s %d%% em %s" % [w, modo, m.vivos[a].n, pedra[a] / 27.0, (m.vivos[a].p * .84 / U).round()])
			for a in junto: falhas += 1; print("GENTE m%d/%d JUNTO %s %d%%" % [w, modo, a, junto[a] / 27.0])
			for z in m.vivos:
				if z.z > 12 * U or m._parado(z.a + z.p): continue
				for g in 8:
					var v := Vector2.from_angle(g * PI / 4); var q: Vector2 = z.a + z.p - v * 60 * U; if not m._cabe(q): continue
					m.pos = q; m.vel = Vector2.ZERO; m.rota.clear(); m.linha.clear(); cont += 1; var fundo := 9.0
					for i in 70: m._fisica(v, 1.0 / 60); fundo = minf(fundo, ((m.pos - z.a - z.p - Vector2(0, -2 * U)) / (Vector2(17, 9) * U)).length())
					if fundo < .75: falhas += 1; print("GENTE m%d/%d ATRAVESSA %s dir %d fundo %.2f" % [w, modo, z.n, g, fundo])
	print("GENTE encontros=", cont, " falhas=", falhas); get_tree().quit()
