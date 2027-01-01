extends Node
## --presoteste 1: cada inimigo de chão das 134 fases anda 15 s sozinho: fica preso em canto, dentro de bloco ou solto no ar?
func _ready() -> void:
	var tot := 0; var mal := 0; var ids := []; for m in JSON.parse_string(FileAccess.get_file_as_string("res://fases/matriz.json")): ids.append(m.id)
	for id in ids:
		Dados.nova(-1, false); var g := Jogo.new(); g.mudo = true; g.monta(id); for z in g.f.movidos: print("ASSENTA ", id, " ", z)
		g.r.x = -4000; g.r.y = 400
		for i in g.fila + g.inim:
			if i.voa or i.fam in Inimigo.FIXO: continue
			tot += 1; var x0: float = i.x; var y0: float = i.y; var mn := x0; var mx := x0; var vira := 0; var dd: int = i.dir; var dentro := 0; var andou := 0.0; var xa: float = i.x
			for k in 900:
				i.passo(g); mn = minf(mn, i.x); mx = maxf(mx, i.x); andou += absf(i.x - xa); xa = i.x
				if i.dir != dd: vira += 1; dd = i.dir
				if g.f.duro_em(i.x, i.y - i.h * .5): dentro += 1
			var q := ""
			if dentro > 30: q = "DENTRO"
			elif i.y > g.f.alt * 48: q = "CAIU"
			elif vira > 6 and mx - mn < 112: q = "PRESO"
			if q == "PRESO" and i.fam in ["chama", "tornado", "bode", "sapo", "camera"] and mx - mn > 38 and vira < 200: q = ""
			if q != "" and q != "CAIU" and get_parent().arg.has("muda"): _acha(g, id, i, x0, y0)
			if q != "": mal += 1; print("PRESO %s %s em %d,%d -> %d,%d faixa %d viradas %d %s" % [id, i.fam, x0 / 48, y0 / 48, i.x / 48, i.y / 48, mx - mn, vira, q])
		g.free()
	print("PRESO total %d, com problema %d" % [tot, mal]); get_tree().quit()

## procura perto um chão mais largo para o mesmo inimigo
func _acha(g: Jogo, id: String, v: Inimigo, x0: float, y0: float) -> void:
	var cx := floori(x0 / 48); var cy := roundi(y0 / 48) - 1; var li := []
	for dx in range(-16, 17): for dy in range(-7, 8): li.append([absi(dx) + absi(dy) * 2, dx, dy])
	li.sort_custom(func(a, b): return a[0] < b[0])
	for c in li:
		var x: int = cx + c[1]; var y: int = cy + c[2]; if x < 8 or x > g.f.larg - 8 or y < 3 or y >= g.f.alt - 1: continue
		if g.f.em(x, y) != 0 or g.f.em(x, y - 1) != 0 or not (Fase.duro(g.f.em(x, y + 1)) or g.f.em(x, y + 1) == Fase.PLAT): continue
		if (g.fila + g.inim).any(func(o): return o != v and absf(o.x0 - (x + .5) * 48) < 150 and absf(o.y0 - (y + 1) * 48) < 150): continue
		if absf(g.f.inicio.x - x * 48) < 500: continue
		var i := Inimigo.novo(v.fam, (x + .5) * 48, (y + 1) * 48.0, v.g); var mn := i.x; var mx := i.x; var ruim := false
		for k in 900:
			i.passo(g); mn = minf(mn, i.x); mx = maxf(mx, i.x)
			if g.f.duro_em(i.x, i.y - i.h * .5) or i.y > g.f.alt * 48: ruim = true; break
		if not ruim and mx - mn > 190: print("MUDA ", id, " ", v.fam, " ", cx, " ", cy, " ", x, " ", y); v.x0 = (x + .5) * 48; v.y0 = (y + 1) * 48.0; return
	print("SEMLUGAR ", id, " ", v.fam, " ", cx, " ", cy)
