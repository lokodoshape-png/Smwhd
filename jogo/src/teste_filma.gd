extends Node
## --filmafam corvo,drone --n 300 [--perto 90] : filma o inimigo num chão liso, com o Riky perto -> /tmp/ff/<fam>_%03d.jpg (um retrato a cada 2 quadros)
func _ready() -> void:
	var p := get_parent(); p.set_physics_process(false); await get_tree().create_timer(.2).timeout; DirAccess.make_dir_recursive_absolute("/tmp/ff"); var N := int(p.arg.get("n", "300")); var PE := float(p.arg.get("perto", "90"))
	for fam in String(p.arg.filmafam).split(","):
		Dados.nova(-1, false); if p.jogo: p.jogo.queue_free()
		p._inicia({"tornado": "2-1", "areia": "2-1", "corvo": "4-1", "drone": "8-1"}.get(fam, "1-1")); await get_tree().process_frame; var j: Jogo = p.jogo; j.titulo = 0; j.licoes = []; j.inim = []; j.novos = []; j.f.canhoes = []; j.f.jatos = []; j.f.plats = []; j.f.moedas = {}; j.set_physics_process(false); j.set_process(false)
		var yy: int = j.f.alt - 8
		for x in range(4, 50): for y in range(yy - 14, j.f.alt): j.f.t[y * j.f.larg + x] = Fase.SOLIDO if y >= yy or x in [4, 49] else Fase.VAZIO
		j.palco = load("res://src/palco.gd").novo(j); var voa: bool = fam in Inimigo.VOA and fam != "areia"; var e := Inimigo.novo(fam, 24 * 48.0, yy * 48.0 - (170 if voa else 0)); e.dir = -1; j.inim = [e]; j.r.x = 24 * 48.0 - PE; j.r.y = yy * 48.0; j.r.dir = 1; j.cor = 3; var c := Vector2(24 * 48.0 - 60, yy * 48.0 - 110)
		for i in N:
			j.inim = [e]; j.novos = []; j.estado = "joga"; j.lutando = false; j.r.inv = 20; j.cor = 3
			if i % 150 == 149 and fam != "areia": j.r.x = 24 * 48.0 - PE; j.r.y = yy * 48.0
			if fam == "areia": j.r.x = clampf(j.r.x, 24 * 48.0 - 200, 24 * 48.0 + 200)
			j.ctl = {"d": 0, "p": false, "c": false, "b": false, "u": false}; j.passo(); if e.some: break
			if i % 2: continue
			j.cam = Vector2(clampf(c.x - j.tela.x * .5, 0, j.f.larg * 48 - j.tela.x), clampf(c.y - j.tela.y * .5, 0, j.f.alt * 48 - j.tela.y)); j.cam_a = j.cam; j.fr = 1.0; j.queue_redraw(); await get_tree().process_frame; await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_jpg("/tmp/ff/%s_%03d.jpg" % [fam, i / 2], .92)
		print("FILMA ", fam)
	get_tree().quit()
