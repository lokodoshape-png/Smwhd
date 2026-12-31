extends Node
## --retrato abertura|loja: tira retratos de momentos fixos (só para conferir a arte)
func _ready() -> void:
	var p := get_parent(); await get_tree().create_timer(.4).timeout; var que: String = p.arg.retrato
	if que == "abertura":
		var a = p.atual; a.set_process(false)
		for u in [.35, .9, 1.3, 1.7, 2.05, 2.5, 3.2, 3.95, 5.1]:
			a.T = u; a.W = a.size.x; a.H = a.size.y; a.queue_redraw(); a.frente.queue_redraw(); await get_tree().process_frame; await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("/tmp/fa_%03d.png" % int(u * 100))
	else:
		for w in [1, 2, 3, 4, 5, 7, 8, 9]:
			var l := LojaTela.new(); l.mundo = w; p.atual.set_process(false); p.atual.add_child(l); await get_tree().create_timer(3.2).timeout; await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("/tmp/fl_%d.png" % w); l.queue_free(); await get_tree().process_frame
	get_tree().quit()
