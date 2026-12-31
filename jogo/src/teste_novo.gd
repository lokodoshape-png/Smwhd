extends Node
## --novoteste tema : fotografa transformação, gelo no terreno, escada, blocos quebrando; e mede o Submarino (tamanho e velocidade)
var j: Jogo
func foto(n: String, c: Vector2, t: Vector2) -> void:
	j.queue_redraw(); await get_tree().process_frame; await RenderingServer.frame_post_draw; var im := get_viewport().get_texture().get_image(); var e: float = im.get_size().x / j.tela.x; im.get_region(Rect2i(Vector2i((c - j.cam - t * .5) * e), Vector2i(t * e))).save_png("/tmp/nv_%s.png" % n)
func _ready() -> void:
	var p := get_parent(); j = p.jogo; await get_tree().create_timer(.3).timeout; p.set_physics_process(false); j.licoes = []; j.titulo = 0
	var L := 40; j.f.t = PackedByteArray(); j.f.larg = L; j.f.alt = 0
	for z in [j.f.moedas, j.f.joias, j.f.bandeiras, j.f.molas, j.f.plats, j.f.jatos, j.f.peds, j.f.canhoes, j.f.rodas, j.inim, j.fila, j.f.oc]: z.clear()
	j.f.piscas.clear(); j.f.saida = Vector2(1e9, 0); j.f.segredo = Vector2(1e9, 0); j.f.chave = Vector2(1e9, 0)
	var B := "...CBSPg.xYyRJmZX".rpad(L, ".")
	for y in 20: j.f._linha("#".repeat(L) if y > 14 and y != 15 and y != 16 else ("#".repeat(22) + "~".repeat(10) + "#".repeat(8) if y in [15, 16] else (B if y == 12 else ".".repeat(L))))
	var nada := {"d": 0, "p": false, "c": false, "b": false, "u": false, "r": false}; j.ctl = nada
	j.r.x = 10 * 48; j.r.y = 15 * 48; j.r.poder = ""; for q in 50: j.passo()
	await foto("blocos", Vector2(10 * 48, 12.5 * 48), Vector2(860, 240))
	for a in 3: # quebra tijolo, pedra e gelo
		var x: int = [4, 5, 8][a]
		if a < 2: j.bate(x, 12, 2)
		else: j.reage(x, 12, "fogo")
	for n in 6: await foto("quebra%d" % n, Vector2(6 * 48, 12.8 * 48), Vector2(330, 260)); for q in [3, 3, 5, 8, 10, 1][n]: j.passo()
	# congela a lava
	j.congela(26 * 48 + 24, 15 * 48 + 8); j.r.x = 24 * 48 - 120; for q in 2: j.passo()
	j.cam.x = 20 * 48
	var ta := 0; var dois := false
	for m in [3, 7, 11, 15, 19, 30, 110, 250, 320, 370, 400, 424, 432, 440]:
		if m == 250: j.congela(28 * 48 + 24, 15 * 48 + 8)
		while ta < m: j.passo(); ta += 1
		print("GELO m=%d cai=%s estado=%s x=%.1f cam=%s" % [m, j.gelos.map(func(z): return z.cai), j.estado, j.r.x / 48, j.cam]); j.r.inv = 9; await foto("gelo%03d" % m, Vector2(26 * 48 + 24, 15 * 48), Vector2(300, 170))
	for fm in ["cabeludo", "gelo", "eletrico", "ninja", "capa", "gigante", "mineiro", "blindado", "submarino", "nuvem", "mini", ""]:
		j.r.x = 12 * 48; j.r.y = 15 * 48; j.r.vx = 0; for q in 30: j.passo()
		if fm == "": j._normal()
		else: j.veste(fm)
		for n in 8: await foto("tr_%s_%d" % [fm if fm != "" else "riky", n], Vector2(j.r.x, j.r.y - 50), Vector2(150, 150)); for q in 5: j.passo()
	get_tree().quit()
