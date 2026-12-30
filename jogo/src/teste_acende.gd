extends Node
## --acende M-F: grava a volta ao mapa logo depois de vencer uma fase (a onda de luz)
func _ready() -> void:
	var p := get_parent(); await get_tree().create_timer(.3).timeout; var a: PackedStringArray = String(p.arg.acende).split("-"); var w := int(a[0]); var f := int(a[1]); var m = p.atual
	Dados.jog.abertas = {"1-1": true}; Dados.jog.feitas = {}
	for z in range(1, w): for k in range(1, 15): Dados.jog.abertas["%d-%d" % [z, k]] = true; Dados.jog.feitas["%d-%d" % [z, k]] = true
	for k in range(1, f + 1): Dados.jog.abertas["%d-%d" % [w, k]] = true; if k < f: Dados.jog.feitas["%d-%d" % [w, k]] = true
	m.mundo = -1; m._mundo(w - 1); m.troca_t = 0; m.no = f; m.pos = m._frente(f); m._perto(); m.cam = m._alvo(); m.camy = m._alvoy(); await get_tree().create_timer(1.2).timeout
	m.novas = Dados.conclui("%d-%d" % [w, f], false, 1); m._revela()
