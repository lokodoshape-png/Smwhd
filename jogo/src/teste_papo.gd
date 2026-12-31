extends Node
## --papo: todo morador dos 11 mapas fala quando o Riky chega, com frase e voz gravada, e cala quando ele vai embora
func _ready() -> void:
	var p := get_parent(); await get_tree().create_timer(.4).timeout; var m = p.atual; m.set_process(false); var falhas := 0; var n := 0
	var js: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://fases/moradores.json"))
	for w in js: for b in js[w]: for s in js[w][b]: n += 1; if not ResourceLoader.exists("res://som/voz/np_%s_%d.ogg" % [b, str(s).hash()]): falhas += 1; print("PAPO SEM VOZ ", w, " ", b, " ", s)
	print("PAPO frases=", n)
	for w in range(1, 11): for k in range(1, 15): Dados.jog.abertas["%d-%d" % [w, k]] = true; Dados.jog.feitas["%d-%d" % [w, k]] = true
	for w in range(1, 12):
		m.set_process(false); m.mundo = -1; m._mundo(w - 1); m.troca_t = -1; m.foco.clear(); m.passa_t = -1; m.entrando = false; var vistas := {}
		for i in m.vivos.size():
			var z: Dictionary = m.vivos[i]
			m.pos = Vector2(-9000, -9000); for g in 90: m._vive(1.0 / 60)
			if not m.quem_fala.is_empty(): falhas += 1; print("PAPO m%d %s nao calou" % [w, z.n])
			m.pos = z.a + z.p + Vector2(26, 12); for g in 60: m._vive(1.0 / 60)
			if m.quem_fala.is_empty(): falhas += 1; print("PAPO m%d %s MUDO" % [w, z.n]); continue
			if vistas.has(m.papo): falhas += 1; print("PAPO m%d repetiu %s" % [w, m.papo])
			vistas[m.papo] = true
			if DisplayServer.get_name() != "headless" and i < 3:
				m.papo_t = m.papo_d * .6; m.set_process(true); for g in 3: await get_tree().process_frame
				m.cam = clampf(m.pos.x - m.size.x * .5, 0, 9999); await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("/tmp/pp_%d_%d.png" % [w, i]); m.set_process(false)
	print("PAPO falhas=", falhas); get_tree().quit()
