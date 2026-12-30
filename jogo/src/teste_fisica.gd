extends Node
## --corpos ids: visita cada inimigo e cada plataforma da fase com o Riky por perto e procura quem entra na parede, cai do mundo, some ou empurra o Riky para dentro de bloco
func _ready() -> void:
	var p := get_parent(); p.set_physics_process(false); var tot := 0; var ruins := 0; var plats := 0; var seg := 0
	for id in p.arg.corpos.split(","):
		var res := []; var g := Jogo.new(); g.mudo = true; g.monta(id); var ini: Array = g.f.inimigos.duplicate()
		for a in ini:
			g.renasce(); var cx: float = clampf(a.x - 230, 60, g.f.larg * 48 - 60); var ch: float = g.f.chao(cx, a.y - 60, 12); g.r.x = cx; g.r.y = ch if ch < INF else a.y; g.cam = g._alvo(); tot += 1; var dentro := {}; var nasceu := false
			for i in 240:
				g.r.inv = 9; g.r.estrela = 0; g.ctl = {"d": 0, "p": false, "c": false, "b": false, "u": false}; g.r.vx = 0; g.r.x = cx; g.r.y = ch if ch < INF else a.y; g.r.vy = 0; if g.estado != "joga": break
				g.passo()
				for e in g.inim:
					if e.fam == a.fam and absf(e.x - a.x) < 400: nasceu = true
					if e.morre > 0 or e.fam in ["toupeira", "areia", "camaleao", "pingente"] or e.voa: continue
					var m := Vector2(e.x, e.y - e.h * .5); if Fase.duro(g.f.em(floori(m.x / 48), floori(m.y / 48))): dentro[e.fam] = dentro.get(e.fam, 0) + 1
			if not nasceu: res.append("NAO_NASCE %s@%d" % [a.fam, a.x / 48])
			for k in dentro: if dentro[k] > 20: res.append("NA_PAREDE %s@%d,%d por %d" % [k, a.x / 48, a.y / 48, dentro[k]])
		# em cima de cada plataforma, parado por 6 s: ela leva, não solta nem espreme
		for i0 in g.f.plats.size():
			g.renasce(); var pl: Dictionary = g.f.plats[i0]; if pl.k in ["Q", "N"]: continue
			plats += 1; g.f.move_plats(g.q + 1); g.r.x = pl.x; g.r.y = pl.y; g.r.plat = pl; g.r.chao = true; g.cam = g._alvo(); var solta := 0; var preso := 0
			for i in 360:
				g.r.inv = 9; g.ctl = {"d": 0, "p": false, "c": false, "b": false, "u": false}; if g.estado != "joga": break
				g.passo(); if g.r.plat != pl and not g.r.chao: solta += 1
				if not g._cabe_em(g.r.x, g.r.y): preso += 1
			if preso > 30: res.append("ESPREME plat %s@%d,%d por %d" % [pl.k, pl.x0 / 48, pl.y0 / 48, preso])
			if solta > 60 and pl.k != "R": res.append("SOLTA plat %s@%d,%d por %d" % [pl.k, pl.x0 / 48, pl.y0 / 48, solta])
		# cada item de caixa cai num lugar que dá para pegar
		for c in g.f.dentro: g.renasce(); g.r.x = (c % g.f.larg) * 48 + 24.0; if g._queda_item(c % g.f.larg, c / g.f.larg).is_empty(): res.append("ITEM_FICA %d,%d" % [c % g.f.larg, c / g.f.larg])
		ruins += res.size(); seg += 1; print("FISICA %s inim=%d plat=%d %s" % [id, ini.size(), g.f.plats.size(), "ok" if res.is_empty() else " | ".join(res)]); g.free()
	print("FISICA fases=%d inimigos=%d plataformas=%d problemas=%d" % [seg, tot, plats, ruins]); get_tree().quit()
