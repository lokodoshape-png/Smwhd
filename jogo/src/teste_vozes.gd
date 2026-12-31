extends Node
## --vozesteste 1: cada fala escrita do jogo tem o arquivo de voz?
func _ready() -> void:
	var P: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://fases/moradores.json")); var tem := 0; var falta := []
	for w in P: for b in P[w]: for s in P[w][b]:
		if ResourceLoader.exists("res://som/voz/np_%s_%d.ogg" % [b, s.hash()]): tem += 1
		else: falta.append([w, b, s])
	print("VOZES moradores ok=%d falta=%d" % [tem, falta.size()]); for f in falta: print("VOZES falta ", f)
	get_tree().quit()
