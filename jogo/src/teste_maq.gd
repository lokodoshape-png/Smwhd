extends Node
func _ready() -> void:
	var p := get_parent(); await get_tree().create_timer(.5).timeout; var m = p.atual; m.maq = Maquete.new(); m.add_child(m.maq); m.maq.fim.connect(func(): m.maq.queue_free(); m.maq = null)
	for i in 9: m.maq.t = [.6, 1.6, 2.0, 2.4, 2.8, 3.2, 3.5, 3.9, 4.25][i]; await get_tree().process_frame; await get_tree().process_frame; await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("/tmp/mq_%d.png" % i)
	get_tree().quit()
