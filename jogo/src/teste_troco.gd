extends "res://src/teste_rota.gd"
## --troco arquivo: prova local de trechos recortados. Cada linha: nome;lado. Entra por um lado e diz até onde chega, o que não pega e onde fica preso
func _ready() -> void:
	arg = get_parent().arg; get_parent().set_physics_process(false)
	for l in FileAccess.get_file_as_string(arg.troco).split("\n", false):
		var q := l.split(";"); var id: String = q[0]; var t0 := Time.get_ticks_msec(); var f := Fase.abre(id); var ps := []
		for x in ([1, 2] if q[1] == "L" else [f.larg - 2, f.larg - 3]):
			for y in range(2, f.alt - 1):
				var livre: bool = not f.duro(f.em(x, y)) and not f.em(x, y) in [Fase.PLAT, Fase.LAVA, Fase.ESPINHO]
				if livre and not f.duro(f.em(x, y - 1)) and (f.duro(f.em(x, y + 1)) or f.em(x, y + 1) == Fase.PLAT or f.em(x, y) in [Fase.AGUA, Fase.CORRENTE] and y % 4 == 0): ps.append(Vector2((x + .5) * 48, (y + 1) * 48))
		if ps.is_empty(): print("TROCO %s;%s;vazio" % [id, q[1]]); continue
		var e := explora(id, "", {}, ps); var ld := {}; var bor := []
		for ch in e.lugar:
			var p: Vector2 = e.lugar[ch][1]; var xx := floori(p.x / 48)
			if xx <= 2: ld["L%d" % floori((p.y + 4) / 48)] = true; bor.append(ch)
			elif xx >= f.larg - 3: ld["R%d" % floori((p.y + 4) / 48)] = true; bor.append(ch)
		var volta := {}; for a in e.lig: for b in e.lig[a]: volta.get_or_add(b, []).append(a)
		var ok := {}; var fl: Array = bor + e.mata.keys()
		while not fl.is_empty():
			var a: String = fl.pop_back()
			if ok.has(a): continue
			ok[a] = true; fl.append_array(volta.get(a, []))
		var pre: Array = e.visto.keys().filter(func(a): return not ok.has(a)); var fa: Array = e.falta.keys().map(func(k): return str(k).replace(" ", "_"))
		print("TROCO %s;%s;%s;%s;%d;%d;%d;%s" % [id, q[1], " ".join(ld.keys()), " ".join(fa), pre.size(), e.visto.size(), Time.get_ticks_msec() - t0, " ".join(pre.slice(0, 3)).replace(";", ",")])
	get_tree().quit()
