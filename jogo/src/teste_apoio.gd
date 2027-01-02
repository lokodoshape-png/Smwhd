extends Node
## --apoioteste 1 : toda corda, balança e palco precisa nascer de alguma coisa (chão ou teto)
func _ready() -> void:
	var p := get_parent(); p.set_physics_process(false); var n := 0; var ruim := 0
	for a in DirAccess.get_files_at("res://fases"):
		if not a.ends_with(".txt"): continue
		var f: Fase = Fase.abre(a.get_basename())
		for g in f.engenhos:
			if g.k == "cipo": n += 1; if g.sup == 0: ruim += 1; print("SOLTO %s cipo %s" % [a, Vector2(g.x, g.y) / 48.0])
			elif g.k == "balanca": n += 1; if g.sup == 0: ruim += 1; print("SOLTO %s balanca %s" % [a, Vector2(g.x, g.chao) / 48.0])
	print("APOIO pecas=%d soltas=%d" % [n, ruim]); get_tree().quit()
