extends Node
## --fase N-10 --chega 1: o chefe está ocupado, percebe o Riky, toma posição, fala e só então luta; tira fotos de cada momento
func _ready() -> void:
	var p := get_parent(); await get_tree().create_timer(1.2).timeout; var g = p.jogo; var id: String = p.arg.fase; var ok := func(c: bool, n: String) -> void: print("CHEGA ", id, " ok    " if c else " FALHA ", n)
	Dados.jog.vidas = 50; g.inim.clear(); await seg(1.0); print("CHEGA x ", g.r.x, " arena ", g.arena, " chefe ", g.f.info.get("chefe"))
	var c = g.chefe; ok.call(c != null and c.golpe == "ocupa" and not g.lutando and g.dito_t <= 0 and p.filmezinho == null, "chefe já está na arena, ocupado e calado"); var ch: float = g.f.chao(c.x, c.y - 60, g.f.alt) if c else 0.0; ok.call(c != null and absf(c.y - ch) < 60, "com os pés no chão"); await foto(p, "a")
	var hp: int = c.hp; g.r.inv = 0; ok.call(not c.leva(g, "soco") and c.hp == hp, "não leva golpe antes da luta")
	g.r.x = g.arena.x + 170; await seg(.9); var na_tela: bool = c.x > g.cam.x and c.x < g.cam.x + g.tela.x; ok.call(na_tela and c.golpe == "ocupa" and p.filmezinho == null, "a câmera mostra o chefe distraído"); await foto(p, "b"); g.r.x = c.x - 420
	await ate(func(): return c.golpe == "nota", 5); await seg(.45); ok.call(c.golpe == "nota" and p.filmezinho == null and g.lutando, "percebe o Riky antes de falar"); await foto(p, "c")
	await ate(func(): return c.golpe == "pose", 4); await seg(.7); var teve: bool = p.filmezinho != null; await foto(p, "d"); var t0 := Time.get_ticks_msec()
	while p.filmezinho != null and Time.get_ticks_msec() - t0 < 60000: var e := InputEventKey.new(); e.keycode = KEY_SPACE; e.physical_keycode = KEY_SPACE; e.pressed = true; Input.parse_input_event(e); await seg(.15); e = e.duplicate(); e.pressed = false; Input.parse_input_event(e); await seg(.1)
	ok.call(teve or c.mini, "a conversa abre com o chefe em posição, na frente do Riky"); await seg(.45); await foto(p, "e"); await ate(func(): return not c.ocupado(), 6); ok.call(not c.ocupado() and c.fere, "a luta começa com o golpe " + c.golpe); await seg(.2); await foto(p, "f"); get_tree().quit()
func seg(s: float) -> void: await get_tree().create_timer(s).timeout
func ate(f: Callable, s: float) -> void: var t0 := Time.get_ticks_msec(); while not f.call() and Time.get_ticks_msec() - t0 < s * 1000: await get_tree().process_frame
func foto(p, n: String) -> void: await get_tree().process_frame; get_viewport().get_texture().get_image().save_png("/tmp/ch_%s_%s.png" % [p.arg.fase, n])
