extends Node
## --tela galeria --tudo 1 --galteste 1: fotografa todas as abas da galeria e confere se cada item tem desenho
func _ready() -> void:
	var p := get_parent(); await get_tree().create_timer(.6).timeout; var g = p.atual; var falhas := 0; var tot := 0; var k := 0
	for w in range(1, 11): for f in range(1, 15): g.feitas["%d-%d" % [w, f]] = true
	if p.arg.has("formas"): g.d.heroi = g.d.formas.filter(func(z): return z.id != "rickanjo"); p.arg.soaba = "0"
	for a in g.ABA.size():
		if p.arg.has("soaba") and not str(a) in str(p.arg.soaba).split(","): continue
		g._vai_aba(a)
		for i in g._l().size():
			g.it[a] = i; var x: Dictionary = g._i(); tot += 1; var ruim := ""
			if a in [0, 1]:
				var b: String = "tt1" if x.id == "tiktreta" else x.id
				for q in ["_anda"]: if not Dados.meta.has(b + q): ruim = b + q
			elif a == 3:
				for q in ["_anda", "_ataca"]: if not Dados.meta.has(x.id + q): ruim = x.id + q
				if x.mundos.is_empty(): ruim = x.id + " sem mundo"
			elif a == 9 and g._tx(x.id) == null: ruim = "imagem " + x.id
			if ruim != "": falhas += 1; print("GAL FALHA ", ruim)
			if a in [0, 1, 2, 3, 4, 5, 6, 7]:
				Dados.grava = true
				for z in 12: g.t = z * .8; g.queue_redraw(); await get_tree().process_frame
				Dados.grava = false
			if p.arg.has("formas"): # um retrato da bundada e, no Riky, de cada derrota
				var ac := 0.0; var nn := 0
				for z in g.MOSTRA.get(x.id, []):
					if x.id == "capa" and str(z[0]).begins_with("giro"): for fr in ([.3, .4] if z[0] == "giro" else [.16, .25, .36, .6, .75]): g.troca = 0; g.set_process(false); g.t = ac + z[3] * fr; g.queue_redraw(); await get_tree().process_frame; await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().get_region(Rect2i(66, 50, 600, 400)).save_jpg("/tmp/gf_zcapa_%s_%d.jpg" % [z[0], int(fr * 100)])
					if z[0] == "bunda" or str(z[0]).begins_with("derrota"):
						for fr in ([.52, .66] if z[0] == "bunda" else [.2, .6, .95]): g.troca = 0; g.set_process(false); g.t = ac + z[3] * fr; g.queue_redraw(); await get_tree().process_frame; await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().get_region(Rect2i(66, 50, 600, 400)).save_jpg("/tmp/gf_%s_%02d.jpg" % [x.id, nn], .9); nn += 1
					ac += z[3]
				g.set_process(true)
			g.troca = 0; g.t = 3.8 if i % 2 else 1.0
			if a not in [3] or i % 9 == 0: await get_tree().create_timer(.12).timeout; await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("/tmp/gal_%02d_%d_%s.png" % [k, a, x.id]); k += 1
	for n in Dados.visto_sp:
		if Dados.meta[n].folha in ["heroi", "novos", "nuvem", "nado", "nado13", "nadosub", "pendura", "efeitos", "inimigos", "chefes", "n98"] and not n.begins_with("fx_"): print("GAL VELHO ", n, " ", Dados.meta[n].folha)
	print("GAL itens=", tot, " falhas=", falhas); get_tree().quit()
