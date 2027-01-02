extends Node
## --morador 1,7 --tela mapa [--qm bode] [--bn 32] [--bd .2] [--dentro 1]: prancha de cada morador do mapa -> /tmp/mr_<mundo>_<i>_<nome>.png
func _ready() -> void:
	var p := get_parent(); await get_tree().create_timer(.4).timeout; var m = p.atual; var n := int(p.arg.get("bn", "32")); var bd := float(p.arg.get("bd", ".2"))
	for z in range(1, 11): for k in range(1, 15): Dados.jog.abertas["%d-%d" % [z, k]] = true; Dados.jog.feitas["%d-%d" % [z, k]] = true
	for w in String(p.arg.morador).split(","):
		m.mundo = -1; m._mundo(int(w) - 1); m.troca_t = -1; m.passa_t = -1; var i := -1; var ja := {}
		for z in m.vivos:
			i += 1; var nm := str(z.n).trim_suffix("_anda"); if p.arg.has("qm") and nm != p.arg.qm or ja.has(nm): continue
			ja[nm] = true; var fo := []; var hist := ""
			for k in n:
				var alvo: Vector2 = z.a + z.p; m.pos = m._acha(alvo + Vector2(260 if alvo.x < 1024 * m.E else -260, 120) * m.U) if not p.arg.has("perto") or k < n / 2 else m._acha(alvo + Vector2(30, 10) * m.U); m.cam = clampf(alvo.x - m.size.x * .5, 0, maxf(0, 2048 * m.E - m.size.x)); m.camy = clampf(alvo.y - m.size.y * .54, 0, maxf(0, 1152 * m.E - m.size.y))
				await get_tree().create_timer(bd).timeout; await RenderingServer.frame_post_draw
				var im := get_viewport().get_texture().get_image(); var e: float = im.get_width() / m.size.x; var c: Vector2 = (m.Bm * (z.a + z.p - Vector2(0, z.z + z.h * .45))) * e; var q := Image.create(200, 170, false, im.get_format()); q.blit_rect(im, Rect2i(Vector2i(c) - Vector2i(100, 90), Vector2i(200, 170)).intersection(Rect2i(Vector2i.ZERO, im.get_size())), Vector2i.ZERO); fo.append(q); hist += str(z.ac) + " "
			var V := Image.create(200 * 9, 170 * ((fo.size() + 8) / 9), false, fo[0].get_format()); for k in fo.size(): V.blit_rect(fo[k], Rect2i(0, 0, 200, 170), Vector2i(k % 9 * 200, k / 9 * 170))
			V.save_png("/tmp/mr_%s_%s.png" % [w, nm]); print("BICHO ", w, " ", nm, " ", hist)
	get_tree().quit()
