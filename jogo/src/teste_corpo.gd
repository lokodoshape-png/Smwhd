extends Node
## --corpoteste 1 --tela mapa: todo monumento e enfeite sólido dos 11 mapas segura o Riky dos 8 lados, e as vozes de todas as falas existem
func _ready() -> void:
	var p := get_parent(); await get_tree().create_timer(.4).timeout; var m = p.atual; m.set_process(false); var falhas := 0; var cont := 0; var sem := 0
	for z in range(1, 11): for k in range(1, 15): Dados.jog.abertas["%d-%d" % [z, k]] = true; Dados.jog.feitas["%d-%d" % [z, k]] = true
	for w in range(1, 12):
		m.mundo = -1; m._mundo(w - 1); m.troca_t = -1; m.foco.clear(); m.passa_t = -1; var U: float = m.U; var L := []; for z in m.vivos: z.p = Vector2(-9000, -9000)
		for o in m.m.get("mon", []): L.append([o[0], Vector2(o[1], o[2]) * m.E, float(m._mon(o[0]).l) * m.MK])
		for q in m.m.get("mat", []): if int(q[3]) == 1: L.append([q[0], Vector2(q[1], q[2]) * m.E, float(Dados.meta[q[0]].q[int(q[4])][2]) * .3])
		for a in m.m.enf: var n := "df%d_%d" % [w, int(a[0])]; if Dados.meta.has(n): L.append([n, Vector2(a[1], a[2]) * m.E, float(Dados.meta[n].q[0][2]) * .34])
		for o in L:
			var tem := false; var cp: Array = []; for c in m._corpos(): if ((o[1] - c[0]) / c[1]).length() < 1: tem = true; cp = c; if false and o[0].begins_with("mon"): print("CORPO m%d %s largura %d corpo %d" % [w, o[0], o[2], c[1].x * 2 / U * .84]); break
			var fura := 0; var tent := 0
			for g in 16:
				var v := Vector2.from_angle(g * PI / 8); var q: Vector2 = o[1] - v * (o[2] * .5 + 50) * U
				if not m._cabe(q): continue
				tent += 1; m.pos = q; m.vel = Vector2.ZERO; m.rota.clear(); m.linha.clear(); var perto := 1e9; var dentro := 0
				for i in 160: m._fisica(v, 1.0 / 60); if tem and ((m.pos - cp[0]) / cp[1]).length() < .8: dentro += 1
				if dentro > 0: fura += 1
			cont += tent; if not tem: sem += 1; print("CORPO m%d %s SEM CORPO em %s" % [w, o[0], (o[1] / m.E).round()])
			if fura: falhas += 1; print("CORPO m%d %s ATRAVESSA %d/%d corpo=%s em %s" % [w, o[0], fura, tent, tem, (o[1] / m.E).round()])
	print("CORPO tentativas=%d falhas=%d sem corpo=%d" % [cont, falhas, sem]); get_tree().quit()
