extends Node
## --desceteste 1: em toda escada que sai pelo chão de uma sala, em todas as formas, o Riky consegue descer de volta (andando até ela e apertando para baixo)
func _ready() -> void:
	var tot := 0; var ruim := 0
	for id in _ids():
		var g := Jogo.new(); g.mudo = true; g.monta(id); var f: Fase = g.f
		for y in range(1, f.alt - 2):
			for x in range(1, f.larg - 1):
				if f.em(x, y) != Fase.ESCADA or f.em(x, y - 1) == Fase.ESCADA or f.em(x, y + 1) != Fase.ESCADA or f.em(x, y + 2) != Fase.ESCADA: continue
				if Fase.duro(f.em(x, y - 1)) or Fase.duro(f.em(x, y - 2)): continue
				for p in ["", "capa", "gigante", "mini", "ninja", "blindado", "nuvem", "submarino"]:
					for lado in [-1, 1]:
						if not Fase.duro(f.em(x + lado, y)) or Fase.duro(f.em(x + lado, y - 1)) or Fase.duro(f.em(x + lado, y - 2)) or (p == "gigante" and Fase.duro(f.em(x + lado, y - 3))): continue
						var r := Ricky.new(); r.poder = p; r.x = (x + .5 + lado) * 48; r.y = y * 48.0; r.chao = true; r.sim = true; var ok := false; tot += 1
						for k in 260:
							var perto: bool = absf(r.x - (x + .5) * 48) < 8
							r.passo({"d": 0 if perto else (1 if r.x < (x + .5) * 48 else -1), "p": false, "c": false, "b": perto, "u": false}, f)
							if r.y > (y + 2) * 48: ok = true; break
						if not ok: ruim += 1; print("DESCE FALHA %s escada %d,%d %s lado %d parou em %.1f,%.1f" % [id, x, y, p if p != "" else "riky", lado, r.x / 48, r.y / 48])
		g.free()
	var g2 := Jogo.new(); g2.mudo = true; g2.monta("2-3") # sala alagada das Minas: toda forma atravessa nadando e sai pelo poço
	for p in ["", "capa", "gigante", "mini", "ninja", "blindado", "nuvem", "submarino", "cabeludo", "gelo", "eletrico", "mineiro"]:
		var r := Ricky.new(); r.poder = p; r.x = 51.5 * 48; r.y = 87 * 48.0; r.chao = true; r.sim = true; var ok := -1; tot += 1; var mx := 0.0
		for k in 1500:
			r.passo({"d": 1 if r.x < 72 * 48 else 0, "p": k % 24 < 12 and r.x < 71 * 48, "c": false, "b": false, "u": false}, g2.f); mx = maxf(mx, r.x)
			if r.y > 96 * 48: ok = k; break
		if ok < 0: ruim += 1
		print("DESCE nado 2-3 ", p if p != "" else "riky", " saiu em ", ok, " quadros, x max ", snappedf(mx / 48, .1), " fim ", (Vector2(r.x, r.y) / 48).snapped(Vector2(.1, .1)), " chao ", r.chao, " borda ", r.borda, " parede ", r.get("parede"))
	g2.free()
	print("DESCE testes=", tot, " falhas=", ruim); get_tree().quit()
func _ids() -> Array:
	var o := []; for w in range(1, 11): for n in range(1, 15): if FileAccess.file_exists("res://fases/%d-%d.txt" % [w, n]): o.append("%d-%d" % [w, n])
	return o
