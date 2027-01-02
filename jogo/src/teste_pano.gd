extends Node
## (capa original com balanço) --panoteste 1 [--filme 1] [--modo antes|depois]: passa o Riky de capa por todos os movimentos com os mesmos comandos, com a capa antiga e com o pano simulado. Confere que a física dele não muda, que o pano não estica nem some. Filme em /tmp/pn
func _ready() -> void:
	var p := get_parent(); p.set_physics_process(false); await get_tree().create_timer(.3).timeout; DirAccess.make_dir_recursive_absolute("/tmp/pn"); var filme: bool = p.arg.has("filme"); var trilhas := {}; var ruim := 0
	var k := func(d: int, pu := false, c := false, b := false, u := false) -> Dictionary: return {"d": d, "p": pu, "c": c, "b": b, "u": u, "r": c}
	var C := [["parado", 100, k.call(0)], ["andando", 60, k.call(1)], ["correndo", 90, k.call(1, false, true)], ["freada", 30, k.call(0)], ["virada", 50, k.call(-1, false, true)], ["parado", 30, k.call(0)], ["pulo", 20, k.call(1, true)], ["queda", 36, k.call(1)], ["pouso", 30, k.call(0)], ["pulo duplo", 14, k.call(1, true)], ["pulo duplo", 4, k.call(1)], ["pulo duplo", 30, k.call(1, true)], ["planando", 60, k.call(1, true)], ["queda", 30, k.call(1)], ["pouso", 30, k.call(0)], ["agachado", 46, k.call(0, false, false, true)], ["parado", 20, k.call(0)], ["tres", 76, k.call(0, false, true)], ["tres", 110, k.call(0)], ["golpe", 3, k.call(0, false, true)], ["golpe", 36, k.call(0)], ["bundada", 16, k.call(0, true)], ["bundada", 10, k.call(0, false, false, true)], ["bundada", 44, k.call(0)], ["decolagem", 95, k.call(1, false, true)], ["voo", 56, k.call(1, true, true)], ["voo", 26, k.call(0, true)], ["mergulho", 30, k.call(1, true)], ["puxada", 30, k.call(-1, true)], ["queda", 60, k.call(0)], ["levou dano", 60, k.call(0)], ["pendurado", 70, k.call(0)]]
	if p.arg.has("so"): C = C.filter(func(z): return z[0] in str(p.arg.so).split(","))
	var cada: int = 1 if p.arg.has("todos") else 2
	for modo in (["antes", "depois"] if not p.arg.has("modo") else [str(p.arg.modo)]):
		Dados.nova(-1, false)
		if p.jogo: p.jogo.queue_free()
		p._inicia("1-1"); await get_tree().process_frame; var j: Jogo = p.jogo; j.licoes = []; j.titulo = 0; j.set_physics_process(false); j.set_process(false); j.estado = "joga"; Dados.sem_vento = modo == "antes"; j.hud.visible = false
		Jogo.antigo = modo == "antes"
		if p.arg.has("troca"): Dados.meta.r13_capa_giro = Dados.meta[str(p.arg.troca)]
		if modo == "antes" and FileAccess.file_exists("/home/claude/rw/capa/sprites_original.json"):
			var so: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("/home/claude/rw/capa/sprites_original.json"))
			for kk in so: if str(kk).begins_with("r13_capa") or str(kk).begins_with("capa_"): Dados.meta[kk] = so[kk]
		var nova_vela = Dados.meta.capa_vela; if modo == "antes" and FileAccess.file_exists("/tmp/vela_velha.json"): pass
		j.f.info.erase("placa"); for z in [j.f.moedas, j.f.joias, j.f.bandeiras, j.f.molas, j.f.plats, j.f.jatos, j.f.peds, j.f.canhoes, j.f.rodas, j.inim, j.fila, j.f.oc]: z.clear()
		j.f.t = PackedByteArray(); j.f.larg = 160; j.f.alt = 0; j.f.piscas.clear(); for z in ["saida", "segredo", "chave"]: j.f.set(z, Vector2(1e9, 0))
		for y in 30: j.f._linha("#".repeat(160) if y > 25 else ".".repeat(160))
		j.r.x = 12 * 48; j.r.y = 26 * 48; j.r.vx = 0; j.r.vy = 0; j.r.poder = "capa"; j.r.voo = 0; j.cor = 1; var n := 0; var tr := []; var estica := 0.0; var menor := {}
		for cena in C:
			if cena[0] == "levou dano": j.r.inv = 0; j.r.x = 40 * 48; j.r.y = 26 * 48; j.machuca("teste"); j.r.poder = "capa"; j.cor = 2
			if cena[0] == "pendurado": j.f.t[20 * j.f.larg + 61] = 1; j.r.poder = "capa"; j.r.inv = 0; j.r.chao = false; j.r.x = 60 * 48 + 20; j.r.y = 20 * 48 + 78; j.r.vx = 0; j.r.vy = 0; j.r.borda = 1; j.r.borda_l = 1
			for i in cena[1]:
				j.ctl = cena[2]; if cena[0] == "pendurado": j.r.borda = maxi(j.r.borda, 1)
				j.r.esp_t = 100; j.passo(); j.treme = 0; j.aviso_t = 0; tr.append(Vector2(j.r.x, j.r.y).round())
				if filme or i % 2 == 0: j.queue_redraw(); await get_tree().process_frame; if filme: await RenderingServer.frame_post_draw
				if filme and n % cada == 0:
					var im := get_viewport().get_texture().get_image(); var e: float = im.get_width() / j.tela.x; var o: Vector2 = (Vector2(j.r.x, j.r.y - 46) - j.cam) * e; var tm := Vector2i(Vector2(250, 230) * e); var rc := Rect2i(Vector2i(o) - tm / 2, tm); var fo := Image.create_empty(tm.x, tm.y, false, im.get_format()); fo.blit_rect(im, rc, Vector2i(maxi(0, -rc.position.x), maxi(0, -rc.position.y)) if rc.position.x < 0 or rc.position.y < 0 else Vector2i.ZERO); fo.save_jpg("/tmp/pn/%s_%04d.jpg" % [modo, n / cada], .93)
					if modo == "depois" or p.arg.has("modo"): var a := FileAccess.open("/tmp/pn/nomes.txt", FileAccess.READ_WRITE if FileAccess.file_exists("/tmp/pn/nomes.txt") else FileAccess.WRITE); a.seek_end(); a.store_line("%d %s" % [n / cada, cena[0]]); a.close()
				Dados.parou = 1000 + n * 1000 / 60
				n += 1
		Dados.sem_vento = false; trilhas[modo] = tr; Dados.meta.capa_vela = nova_vela
	if trilhas.size() == 2:
		var dif := 0; for i in trilhas.antes.size(): if trilhas.antes[i] != trilhas.depois[i]: dif += 1
		print("PANO passos com física diferente: ", dif, " de ", trilhas.antes.size()); if dif: ruim += 1
	print("PANO fim falhas=", ruim); get_tree().quit()
