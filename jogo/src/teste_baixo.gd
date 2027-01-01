extends Node
## --baixoteste 1: golpe agachado em todas as formas, botão próprio do especial (teclado, controle e toque) e fotos
var ok := 0; var ruim := 0
func e(c: bool, s: String) -> void:
	if c: ok += 1
	else: ruim += 1; print("BAIXO FALHA ", s)
func _ready() -> void:
	var p := get_parent(); var j: Jogo = p.jogo; await get_tree().create_timer(.3).timeout; p.set_physics_process(false); j.set_physics_process(false); j.licoes = []; j.titulo = 0; var N := {"d": 0, "p": false, "c": false, "b": false, "u": false, "r": false, "e": false}; var fotos := []; var chao := 0.0
	for z in [j.f.moedas, j.f.joias, j.f.bandeiras, j.f.molas, j.f.plats, j.f.jatos, j.f.peds, j.f.canhoes, j.f.rodas, j.inim, j.fila, j.f.oc]: z.clear()
	j.f.t = PackedByteArray(); j.f.larg = 60; j.f.alt = 0; j.f.piscas.clear(); for z in ["saida", "segredo", "chave"]: j.f.set(z, Vector2(1e9, 0))
	for y in 24: j.f._linha("#".repeat(60) if y > 18 else "." .repeat(60))
	for fm in ["", "cabeludo", "capa", "eletrico", "gelo", "blindado", "ninja", "submarino", "mineiro", "mini", "nuvem", "gigante"]:
		var r := Ricky.new(); r.poder = fm; r.x = 600; r.y = 19 * 48.0; r.ar = 1500; r.dir = 1; j.r = r; j.inim.clear(); j.tiros.clear(); j.sup = null; j.esp_usos = 0; j.transf = 0; j.cor = 9; j.estado = "joga"; if fm == "gigante": r.forma_t = 90000
		var ini: Inimigo = Inimigo.novo("cogumelo", 600 + (34 if fm == "mini" else 60), 19 * 48.0); j.inim.append(ini); var c := N.duplicate(); c.b = true
		for i in 8: j.ctl = c; ini.vx = 0; ini.x = 600 + (34 if fm == "mini" else 60); r.inv = 9; j.passo()
		c.c = true; j.ctl = c; r.inv = 9; j.passo(); e(r.baixo > 0, fm + ": agachado + ação começa o golpe baixo"); e(r.esp_t == 0 and j.sup == null, fm + ": agachado + ação não gasta o especial"); e(ini.morre > 0 or ini.hp < Inimigo.TAB.cogumelo[2], fm + ": acerta quem está na frente"); var n := j.tiros.size(); e(n == 0, fm + ": agachado não atira")
		c.c = false
		for i in 5: j.ctl = c; r.inv = 0; j.passo()
		Dados.visto_sp.clear(); Dados.grava = true; j.cam = Vector2(r.x - 300, r.y - 400) if j.cam is Vector2 else j.cam; j.queue_redraw(); await get_tree().process_frame; await RenderingServer.frame_post_draw; Dados.grava = false; e(Dados.visto_sp.keys().any(func(k): return str(k).ends_with("_desliza") or str(k) == "k18_baixo"), fm + ": pose do golpe baixo")
		var im := get_viewport().get_texture().get_image(); fotos.append(im)
		for i in 30: j.ctl = c; r.inv = 0; j.passo()
		e(r.baixo == 0 and r.agachado and not r.trava > 0, fm + ": termina e continua agachado"); j.inim.clear()
		for i in 12: j.ctl = N; j.passo()
		c = N.duplicate(); c.e = true; j.ctl = c; j.passo(); e(j.sup != null and r.esp_t > 0, fm + ": botão próprio solta o especial de pé"); j.sup = null
	var tq: Toque = p.ctl; tq.ativo = true; tq.tem_e = true; tq.tela = Vector2(960, 540); var b := tq._botoes()
	for a in ["p", "c", "r", "s", "dir"]: e(b.e[0].distance_to(b[a][0]) > b.e[1] + b[a][1], "botão especial não encosta em " + a)
	var t := InputEventScreenTouch.new(); t.index = 3; t.position = b.e[0]; t.pressed = true; tq._input(t); var l := tq.le(); e(l.e and not l.c and not l.p, "toque no botão especial"); t = t.duplicate(); t.pressed = false; tq._input(t); l = tq.le(); e(not l.e, "soltou o especial")
	var g := InputEventJoypadButton.new(); g.button_index = JOY_BUTTON_RIGHT_SHOULDER; g.pressed = true; tq._input(g); l = tq.le(); e(l.e and not l.c, "ombro direito = especial"); var kk := InputEventKey.new(); kk.physical_keycode = KEY_V; kk.pressed = true; tq._input(kk); l = tq.le(); e(l.e, "tecla V = especial")
	var W := Image.create(960, 810, false, Image.FORMAT_RGB8)
	for i in fotos.size(): var im: Image = fotos[i]; im.convert(Image.FORMAT_RGB8); W.blit_rect(im, Rect2i(int(im.get_width() * .5) - 300, im.get_height() - 320 if im.get_height() > 320 else 0, 320, 200), Vector2i((i % 3) * 320, i / 3 * 202))
	W.save_png("/tmp/baixo.png")
	for m in 4: # aviso do botão conforme o comando
		Controle.uso = ["pad", "pad", "teclado", "toque"][m]; Dados.aj.pad = [1, 2, 0, 0][m]; tq.visivel = m == 3; tq.pode_e = true; j.r.esp_t = 0; j.r.esp_fim = false; j.queue_redraw(); j.hud.queue_redraw(); tq.queue_redraw(); await get_tree().process_frame; await get_tree().process_frame; await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("/tmp/avisa%d.png" % m)
	print("BAIXO ok=%d falhas=%d" % [ok, ruim]); get_tree().quit()
