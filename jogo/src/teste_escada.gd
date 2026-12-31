extends "res://src/teste_98.gd"
## mede a subida e a descida na escada em cada forma: --escadateste formas
func _ready() -> void:
	pr = get_parent(); g = pr.jogo; await espera(5); Dados.jog.vidas = 99; var fs: Array = str(pr.arg.escadateste).split(","); if fs[0] == "1": fs = ["", "gelo", "gigante", "mini", "nuvem", "ninja", "capa"]
	var topos := {"piso": "############H###################", "tabua": "............H...................", "lado": "############H..................."}
	for tp in topos:
		for p in fs:
			var l := []; for i in 4: l.append(".".repeat(32))
			l.append(topos[tp]); for i in 5: l.append("............H...................")
			l.append("........@...H..................."); for i in 4: l.append("#".repeat(32))
			campo(l); var r = g.r; r.poder = p; r.x = 12.5 * 48; r.y = 11 * 48; r.vx = 0; r.vy = 0; r.escada = false; r.inv = 0; await espera(20)
			tecla([KEY_UP], true); var troca := 0; var ant := false; var ys := []; var vai := 0
			for i in 220:
				await get_tree().physics_frame
				if r.escada != ant: troca += 1; ant = r.escada
				if i > 150: ys.append(r.y)
				if i % 3 == 0 and tp == "piso" and i < 60 and pr.arg.has("fotos"): await pr.foto("/tmp/ec_%s_%d.png" % [p if p != "" else "ricky", i / 3])
			tecla([KEY_UP], false); var mi: float = ys.min(); var ma: float = ys.max(); await espera(40); var ytop: float = r.y; var chao: bool = r.chao
			tecla([KEY_DOWN], true); await espera(130); tecla([KEY_DOWN], false); var yb: float = r.y; await espera(10)
			print("ESC %s %-8s trocas=%d topo y=%.0f..%.0f solta=%.0f chao=%s desce=%.0f chao=%s" % [tp, p, troca, mi, ma, ytop, chao, yb, r.chao])
	get_tree().quit()
