extends Node
## --nevteste 1 --tela mapa: praça de um jogo novo, sem nuvem em cima do Riky, da casa e do mundo aberto
func _ready() -> void:
	var p := get_parent(); await get_tree().create_timer(.3).timeout; Dados.jog.abertas = {"1-1": true}; Dados.jog.feitas = {}; p.praca = true; p.mostra("mapa"); await get_tree().create_timer(1.5).timeout; var m = p.atual; print("NEV começa em ", (m.pos / m.E).round())
	var i := 0
	for q in [null, Vector2(300, 640), Vector2(520, 625), Vector2(560, 480)]:
		if q != null: m.pos = m._acha(q * m.E)
		await get_tree().create_timer(2.0).timeout; await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("/tmp/nev%d.png" % i); i += 1
	get_tree().quit()
