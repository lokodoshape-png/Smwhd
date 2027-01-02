extends Node
## --bicho toupeira,bode --fase 7-1 [--bn 24] [--bd .15] [--perto 190] [--foge 1] : põe cada bicho num chão reto e monta uma prancha com fotos seguidas -> /tmp/bi_<familia>.png
func _ready() -> void:
	var p := get_parent(); await get_tree().create_timer(2.0).timeout; var g = p.jogo; p.set_physics_process(false); g.set_physics_process(false); var ps := int(p.arg.get("passo", "4")); var pula := int(p.arg.get("pula", "0")); var n := int(p.arg.get("bn", "24")); var bd := float(p.arg.get("bd", ".15")); var me := _reto(g.f); var re := float(p.arg.get("perto", "190"))
	for fam in str(p.arg.bicho).split(","):
		g.inim.clear(); g.fila.clear(); g.tiros.clear(); g.fx.clear(); g.r.x = me.x; g.r.y = me.y; g.r.vx = 0; g.r.vy = 0; var i := Inimigo.novo(fam, me.x + re, me.y); i.dir = -1; g.inim.append(i); g.titulo = 0; g.aviso_t = 0; g.dica_t = 0
		var fo := []; for k in n:
			g.r.inv = 999; g.estado = "joga"; g.r.x = (i.x - re * float(p.arg.get("segue", "0")) if p.arg.has("segue") else me.x) + (0 if not p.arg.has("foge") or k < n * .55 else -260); g.r.y = me.y; g.r.vx = 0
			for z in (ps if k > 0 else ps + 40 + pula): g.r.inv = 999; g.estado = "joga"; p._physics_process(1.0 / 60); g._physics_process(1.0 / 60)
			g.queue_redraw(); await get_tree().process_frame; await RenderingServer.frame_post_draw
			if p.arg.has("video"): DirAccess.make_dir_recursive_absolute("/tmp/bv"); get_viewport().get_texture().get_image().save_jpg("/tmp/bv/%s_%03d.jpg" % [fam, k], .92)
			var im := get_viewport().get_texture().get_image(); var e: float = im.get_width() / g.tela.x; var c: Vector2 = (Vector2(i.x if not p.arg.has("fixo") else me.x + re, me.y - 50) - g.cam) * e; var r := Rect2i(Vector2i(c) - Vector2i(120, 90), Vector2i(240, 150)).intersection(Rect2i(Vector2i.ZERO, im.get_size())); var q := Image.create(240, 150, false, im.get_format()); q.blit_rect(im, r, Vector2i.ZERO); fo.append(q); if p.arg.has("diz"): print("BICHO ", k, " est ", i.est, " et ", i.et, " x ", int(i.x), " y ", int(i.y), " chao ", i.chao, " q ", i.quadro())
			if g.inim.is_empty(): break
		var V := Image.create(240 * 8, 150 * ((fo.size() + 7) / 8), false, fo[0].get_format()); for k in fo.size(): V.blit_rect(fo[k], Rect2i(0, 0, 240, 150), Vector2i(k % 8 * 240, k / 8 * 150))
		V.save_png("/tmp/bi_%s.png" % fam); print("BICHO ", fam, " fotos ", fo.size(), " est ", i.est, " vivo ", i.morre == 0)
	get_tree().quit()
func _reto(f) -> Vector2:
	for l in [16, 13, 10]:
		for x in range(4, f.larg - l - 2): for y in range(5, f.alt - 1):
			if range(l).all(func(z): return Fase.duro(f.em(x + z, y)) and f.em(x + z, y - 1) == 0 and f.em(x + z, y - 2) == 0 and f.em(x + z, y - 3) == 0 and f.em(x + z, y - 4) == 0): return Vector2((x + l * .4) * 48, y * 48.0)
	return Vector2(400, 400)
