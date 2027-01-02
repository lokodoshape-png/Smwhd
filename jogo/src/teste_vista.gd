extends Node
## --vista id:x:y,... : fotografa trechos das fases sem jogar (coluna e linha do centro), em /tmp/vista
func _ready() -> void:
	var p := get_parent(); p.set_physics_process(false); DirAccess.make_dir_recursive_absolute("/tmp/vista"); await get_tree().create_timer(.3).timeout
	for z in str(p.arg.vista).split(","):
		var q := z.split(":"); Dados.nova(-1, false)
		if p.jogo: p.jogo.queue_free()
		p._inicia(q[0]); await get_tree().process_frame; var j: Jogo = p.jogo; j.licoes = []; j.titulo = 0; j.estado = "joga"; j.set_physics_process(false); j.hud.visible = false
		j.r.inv = 9999; j.r.x = float(q[1]) * 48; j.r.y = (float(q[2]) - 3) * 48
		for i in 30: j.ctl = {"d": 0, "p": false, "c": false, "b": false, "u": false}; j.r.inv = 99; j.r.y = (float(q[2]) - 3) * 48; j.r.vy = 0; j.passo()
		j.cam = Vector2(clampf(float(q[1]) * 48 - j.tela.x * .5, 0, maxf(0, j.f.larg * 48 - j.tela.x)), clampf(float(q[2]) * 48 - j.tela.y * .5, 0, maxf(0, j.f.alt * 48 - j.tela.y))); j.cam_a = j.cam; j.aviso_t = 0; j.queue_redraw()
		await get_tree().process_frame; await get_tree().process_frame; await p.foto("/tmp/vista/%s_%s.png" % [q[0], q[1]])
	get_tree().quit()
