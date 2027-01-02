extends Node
## --movidoteste 1: lista o que o jogo precisou mudar de lugar ao abrir cada fase (bandeira, pedestal, mola, jato sem chão) 
func _ready() -> void:
	var n := 0
	for w in range(1, 11):
		for m in range(1, 15):
			if not FileAccess.file_exists("res://fases/%d-%d.txt" % [w, m]): continue
			var f := Fase.abre("%d-%d" % [w, m])
			for z in f.movidos: n += 1; print("MOVIDO %d-%d %s de %d,%d para %d,%d" % [w, m, z[0], z[1], z[2] - 1, z[3], z[4] - 1])
			for b in f.bandeiras: if not f._tem_piso(floori(b.x / 48), roundi(b.y / 48)) and not f.em(floori(b.x / 48), roundi(b.y / 48)) in [3, 4] and not f.em(floori(b.x / 48), roundi(b.y / 48) - 1) in [3, 4]: print("SOLTA %d-%d bandeira %d,%d" % [w, m, floori(b.x / 48), roundi(b.y / 48) - 1])
	print("MOVIDOS ", n); get_tree().quit()
