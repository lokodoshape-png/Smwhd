extends Node
## --pracafilme N: grava a praça com N mundos abertos
func _ready() -> void:
	var p := get_parent(); await get_tree().create_timer(.3).timeout; var m = p.atual; Dados.jog.abertas = {"1-1": true}; Dados.jog.feitas = {}
	for z in range(1, int(p.arg.pracafilme) + 1): Dados.jog.abertas["%d-1" % z] = true
	m.mundo = -1; m._mundo(10); m.troca_t = 0; m.no = 99; m.pos = m._acha(m._p(99) + Vector2(120, 20)); m._perto(); m.cam = m._alvo(); m.camy = m._alvoy()
