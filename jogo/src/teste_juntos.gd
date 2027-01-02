extends Node
## --juntos 1: em todas as fases, procura coisa grudada em coisa: bandeira, pedestal, mola, porta e começo não podem dividir o lugar com jato, espinho, flor, canhão ou outro objeto
func _ready() -> void:
	var p := get_parent(); p.set_physics_process(false); await get_tree().create_timer(.3).timeout; var tot := 0; var fs := 0
	for arq in DirAccess.get_files_at("res://fases"):
		if not arq.ends_with(".txt"): continue
		var id := arq.get_basename(); var f := Fase.abre(id); if f == null: continue
		fs += 1; var bons := []; var maus := []; var T := 48.0
		for b in f.bandeiras: bons.append(["bandeira", b])
		for b in f.peds: bons.append(["pedestal", Vector2(b.x, b.y)])
		for b in f.molas: bons.append(["mola", Vector2(b.x, b.y)])
		for b in f.jatos: maus.append(["jato", Vector2(b.x, b.y)])
		for b in f.flores: maus.append(["flor", Vector2(b.x, b.y)])
		for y in f.alt: for x in f.larg:
			var c := f.em(x, y); var q := Vector2((x + .5) * T, (y + 1) * T)
			if c == Fase.ESPINHO: maus.append(["espinho", q])
			elif c in [Fase.CANHAO_E, Fase.CANHAO_D]: maus.append(["canhao", q])
		var R := []
		for a in bons: for m in maus:
			var d: Vector2 = (m[1] - a[1]).abs(); var lim := 118.0 if m[0] in ["jato", "flor"] else (70.0 if m[0] == "espinho" else 80.0)
			if a[0] == "mola" and m[0] == "espinho": continue # mola no meio dos espinhos é desafio de propósito
			if d.x < lim and d.y < (150.0 if m[0] == "jato" else 60.0): R.append("%s+%s %d,%d / %d,%d" % [a[0], m[0], a[1].x / T, a[1].y / T - 1, m[1].x / T, m[1].y / T - 1])
		for i in bons.size(): for k in range(i + 1, bons.size()):
			var d: Vector2 = (bons[i][1] - bons[k][1]).abs(); if d.x < 80 and d.y < 90: R.append("%s+%s %d,%d / %d,%d" % [bons[i][0], bons[k][0], bons[i][1].x / T, bons[i][1].y / T - 1, bons[k][1].x / T, bons[k][1].y / T - 1])
		for i in maus.size(): for k in range(i + 1, maus.size()):
			if maus[i][0] == "espinho" and maus[k][0] == "espinho" or maus[i][0] == "canhao" and maus[k][0] == "canhao": continue
			var d: Vector2 = (maus[i][1] - maus[k][1]).abs(); if d.x < 60 and d.y < 60: R.append("%s+%s %d,%d / %d,%d" % [maus[i][0], maus[k][0], maus[i][1].x / T, maus[i][1].y / T - 1, maus[k][1].x / T, maus[k][1].y / T - 1])
		for z in R: tot += 1; print("JUNTO ", id, " ", z)
	print("JUNTOS fases=", fs, " casos=", tot); get_tree().quit()
