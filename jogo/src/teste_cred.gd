extends Node
## --creditos 1 com --tela creditos: retrata cada ceninha
func _ready() -> void:
	var a = get_parent().atual; await get_tree().create_timer(.5).timeout; a.uma = true; a.ordem = range(a.CENAS.size()); a.set_process(false)
	for i in a.ordem.size(): a.t = i * a.D + 3.7; a.pal.queue_redraw(); a.texto.queue_redraw(); await get_tree().process_frame; await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("/tmp/cr_%02d.png" % i)
	get_tree().quit()
