extends Node
## fotos do mapa com vendedores, caverna, porta e loja
func _ready() -> void:
	var p := get_parent(); await get_tree().create_timer(.6).timeout
	var ms: Array = p.arg.get("mundos", "1,2,3,4,5,6,7,8,9,10").split(",")
	for w in range(1, 11): for n in range(1, 15): Dados.jog.abertas["%d-%d" % [w, n]] = true; Dados.jog.joias["%d-%d" % [w, n]] = 7 if w % 2 == 1 else 3
	Dados.jog.moedas = 1234
	for s in ms:
		var w := int(s); var m = p.atual; if m.mundo != w - 1: m._mundo(w - 1, 1)
		if w < 10: m.no = 21; m.pos = m._p(21)
		m.painel = ""; m.cam = m._alvo(); m.camy = m._alvoy(); m.troca_t = 0; await get_tree().create_timer(.7).timeout
		get_viewport().get_texture().get_image().save_png("/tmp/mp_%d.png" % w)
		if w < 10 and not p.arg.has("semloja"):
			m._entra(); await get_tree().create_timer(2.6).timeout; get_viewport().get_texture().get_image().save_png("/tmp/lj_%d.png" % w); m.loja._sai(); await get_tree().create_timer(.6).timeout
	get_tree().quit()
