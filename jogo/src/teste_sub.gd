extends Node
## --sub cogumelo,abelha [--golpe x] [--n 150] [--passo 2] [--cai 1]: luta do subchefe no forte dele -> /tmp/sb/<id>_<golpe>_%03d.jpg
func _ready() -> void:
	var p := get_parent(); p.set_physics_process(false); await get_tree().create_timer(.3).timeout; DirAccess.make_dir_recursive_absolute("/tmp/sb"); var ids := Chefe.MINI.keys(); var n := int(p.arg.get("n", "150")); var ps := int(p.arg.get("passo", "2"))
	for id in str(p.arg.sub).split(","):
		var w: int = ids.find(id) + 1; Dados.nova(-1, false)
		if p.jogo: p.jogo.queue_free()
		p._inicia("%d-5" % w); await get_tree().process_frame; var j: Jogo = p.jogo; j.titulo = 0; j.licoes = []; j.conversou = true; j.set_physics_process(false); j.set_process(false)
		if p.arg.has("prova"): # pisar tira vida, encostar machuca, e os quatro corações acabam em derrota
			var r_ := []; var b := Chefe.novo(id, (j.arena.x + j.arena.y) * .5, j.arena_y(), true); j.chefe = b; j.lutando = true; j.inim.clear(); j.fila.clear()
			for v in 6:
				if b.hp <= 0 or b.morre > 0: break
				var h0 := b.hp; b.inv = 0; b.golpe = "tonto"; b.et = 10; b.fere = true; j.tiros.clear(); j.r.x = b.x; j.r.y = b.y - b.h - 70; j.r.vy = 120; j.r.vx = 0; j.r.inv = 0; j.cor = 3
				for i in 60:
					j.ctl = {"d": 0, "p": false, "c": false, "b": false, "u": false}; j._marca(); j.passo()
					if b.hp < h0: break
				if b.hp == h0: print("SUB falhou ", id, " ", b.golpe, " et ", b.et, " inv ", b.inv, " fere ", b.fere, " alfa ", b.alfa, " b ", Vector2(b.x, b.y), " r ", Vector2(j.r.x, j.r.y), " est ", j.estado, " cor ", j.cor, " t ", j.transf)
				r_.append("%d>%d" % [h0, b.hp]); for i in 50: j.tiros.clear(); j.r.inv = 9; j.r.x = j.arena.x + 90; j._marca(); j.passo()
			var fim := b.morre; b = Chefe.novo(id, (j.arena.x + j.arena.y) * .5, j.arena_y(), true)
			j.chefe = b; j.lutando = true; j.estado = "joga"; b.golpe = "anda"; b.et = 5; j.cor = 3; var tocou := -1
			for i in 90:
				j.tiros.clear(); j.r.inv = 0 if tocou < 0 else 9; j.r.x = b.x + b.w * .5 + 10 - i * .6; j.r.y = j.arena_y(); j.r.vy = 0; j._marca(); j.passo()
				if j.cor < 3: tocou = i; break
			print("BICHO prova ", id, " pisoes ", r_, " caiu ", fim > 0, " encostar machuca ", tocou >= 0); continue
		var lista: PackedStringArray = str(p.arg.golpe).split("+") if p.arg.has("golpe") else PackedStringArray(Chefe.MINI[id][1]); if p.arg.has("cai"): lista.append("morte")
		for g in lista:
			j.r.x = j.arena.x + 250; j.r.y = j.arena_y(); j.r.vx = 0; j.inim.clear(); j.fila.clear(); j.tiros.clear(); j.marcas.clear(); j.apagao = 0
			var b := Chefe.novo(id, j.arena.y - 260, j.arena_y(), true); j.chefe = b; j.lutando = true; b.golpe = g if g != "morte" else "anda"; b.et = 0; b.dir = -1; if p.arg.has("fa"): b.hp = 2; b.fa = 1
			j.cam = j._alvo(); var k := 0
			for i in n * ps:
				j.r.inv = 82; j.cor = 3; j.ctl = {"d": (1 if sin(i * .041 + .8) > .25 else (-1 if sin(i * .041 + .8) < -.25 else 0)) if p.arg.has("joga") else 0, "p": p.arg.has("joga") and i % 74 > 24 and i % 74 < 40, "c": false, "b": false, "u": false}; j.estado = "joga"; j.r.x = clampf(j.r.x, j.arena.x + 60, j.arena.y - 60)
				if g == "morte" and i == int(p.arg.get("quando", "12")): b.inv = 0; b.hp = 1; b.leva(j, "pisa")
				j._marca(); j.passo(); if j.chefe == null: break
				if p.arg.has("diz") and i % 6 == 0: print("SUB ", id, " ", g, " ", i, " ", b.golpe, " et ", b.et, " x ", int(b.x), " q ", b.quadro(), " tiros ", j.tiros.size(), " morre ", b.morre)
				if i % ps == 0: j.cam = j._alvo(); j.cam_a = j.cam; j.fr = 1.0; j.queue_redraw(); await get_tree().process_frame; await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_jpg("/tmp/sb/%s_%s_%03d.jpg" % [id, g, k], .93); k += 1
			print("BICHO sub ", id, " ", g, " quadros ", k)
	get_tree().quit()
