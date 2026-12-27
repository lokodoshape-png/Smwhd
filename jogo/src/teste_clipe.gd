extends Node
## --clipe 1: joga trechos com o robô e guarda os comandos dos melhores em fases/clipes.json (usados na abertura)
const L := [["1-2", [30, 60, 90, 120, 150, 180], "cabeludo"], ["1-8", [40, 80, 120, 160, 200], "ninja"], ["3-4", [40, 80, 120, 160, 200, 240], "gelo"], ["5-2", [40, 80, 120, 160, 200], "blindado"], ["6-9", [40, 80, 120, 160, 200], "capa"], ["7-4", [40, 80, 120, 160, 200, 240], "eletrico"], ["8-6", [40, 80, 120, 160, 200], "eletrico"], ["9-4", [40, 80, 120, 160, 200], "cabeludo"]]
func _ready() -> void:
	var tudo := []
	for l in L:
		var m := -INF; var bom := {}
		for x in l[1]: for sem in [1, 2, 3]:
			Dados.nova(-1, false); var g := Jogo.new(); g.mudo = true; g.monta(l[0]); if x > g.f.larg - 30: g.free(); continue
			g.r.poder = l[2]; g.r.x = x * 48; g.r.y = g.f.chao(g.r.x, 48 * 6, 20); if g.r.y == INF: g.free(); continue
			var y0 := g.r.y; var rb := Robo.new(g, sem); var c := []; var mortos := 0; var x0 := g.r.x; var usou := 0; var vistos := {}
			for k in 210:
				rb.passo()
				if usou == 0 and k > 40 and g.r.chao: for e in g.inim: if e.morre == 0 and absf(e.x - g.r.x) < 130 and absf(e.y - g.r.y) < 60: usou = k; break
				if usou > 0 and k - usou < 8: g.ctl = {"d": 0, "p": false, "c": k - usou == 5, "b": true, "u": false}; rb.plano = []
				var z := [g.ctl.d, int(g.ctl.p), int(g.ctl.c), int(g.ctl.b), int(g.ctl.u)]
				if not c.is_empty() and c[-1].slice(0, 5) == z: c[-1][5] += 1
				else: c.append(z + [1])
				g.passo(); for e in g.inim: if e.morre > 0: vistos[e] = 1
				if g.estado != "joga": break
			mortos = vistos.size(); var nota := mortos * 260.0 + (g.r.x - x0) * .6 + (200 if usou > 0 else 0) - g.danos * 900 - (9999 if g.estado != "joga" else 0)
			if nota > m: m = nota; bom = {"fase": l[0], "x": x, "poder": l[2], "ctl": c, "mortos": mortos, "nota": int(nota), "dano": g.danos}
			g.free()
		print(bom.fase, " x=", bom.x, " mortos=", bom.mortos, " dano=", bom.dano, " nota=", bom.nota); tudo.append(bom)
	var a := FileAccess.open("res://fases/clipes.json", FileAccess.WRITE); a.store_string(JSON.stringify(tudo)); a.close(); get_tree().quit()
