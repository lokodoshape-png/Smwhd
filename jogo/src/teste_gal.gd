extends Node
## --tela galeria --tudo 1 --galteste 1: fotografa todas as abas da galeria e confere se cada item tem desenho
func _ready() -> void:
	var p := get_parent(); await get_tree().create_timer(.6).timeout; var g = p.atual; var falhas := 0; var tot := 0; var k := 0
	for w in range(1, 11): for f in range(1, 15): g.feitas["%d-%d" % [w, f]] = true
	for a in 5:
		g._vai_aba(a)
		for i in g._l().size():
			g.it[a] = i; var x: Dictionary = g._i(); tot += 1; var ruim := ""
			if a in [0, 1]:
				var b: String = "tt1" if x.id == "tiktreta" else x.id
				for q in ["_anda"]: if not Dados.meta.has(b + q): ruim = b + q
			elif a == 3:
				for q in ["_anda", "_ataca"]: if not Dados.meta.has(x.id + q): ruim = x.id + q
				if x.mundos.is_empty(): ruim = x.id + " sem mundo"
			elif a == 4 and g._tx(x.id) == null: ruim = "imagem " + x.id
			if ruim != "": falhas += 1; print("GAL FALHA ", ruim)
			if a in [0, 1, 3]:
				Dados.grava = true
				for z in 12: g.t = z * .8; g.queue_redraw(); await get_tree().process_frame
				Dados.grava = false
			g.troca = 0; g.t = 3.8 if i % 2 else 1.0
			if a != 3 or i % 9 == 0: await get_tree().create_timer(.12).timeout; await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("/tmp/gal_%02d_%d_%s.png" % [k, a, x.id]); k += 1
	for n in Dados.visto_sp:
		if Dados.meta[n].folha in ["heroi", "novos", "nuvem", "nado", "nado13", "nadosub", "pendura", "efeitos", "inimigos", "chefes", "n98"] and not n.begins_with("fx_"): print("GAL VELHO ", n, " ", Dados.meta[n].folha)
	print("GAL itens=", tot, " falhas=", falhas); get_tree().quit()
