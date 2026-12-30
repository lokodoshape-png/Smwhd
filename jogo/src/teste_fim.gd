extends Node
## percorre o final como o jogador veria: zera a Rainha, assiste, luta, liga o liquidificador e chega aos créditos
var pr
func _ready() -> void:
	pr = get_parent(); await _ate(func(): return pr.jogo != null, 5); var g = pr.jogo; g.r.x = g.arena.x + 220; g.r.y = g.arena_y(); Dados.jog.vidas = 50; Dados.vaga = 1; print("FIM chefe: ", await _ate(func(): return pr.filmezinho != null, 6)); pr.filmezinho._fecha(); await _ate(func(): return pr.filmezinho == null, 6); print("FIM conversa fechou, pausado=", g.pausado, " conversou=", g.conversou)
	await _ate(func(): return g.chefe != null and not g.chefe.ocupado() and g.chefe.golpe != "entra", 40); while g.chefe.id == "rainha" and g.chefe.hp > 0: g.r.inv = 60; g.chefe.inv = 0; g.chefe.golpe = "anda" if g.chefe.golpe == "muda" else g.chefe.golpe; g.chefe.leva(g, "soco"); await get_tree().create_timer(.15).timeout
	print("FIM virada: ", await _ate(func(): return pr.filmezinho != null and pr.filmezinho.id == "virada", 12)); pr.filmezinho._fecha(); print("FIM anjo: ", await _ate(func(): return g.anjo and not g.pausado, 8), " poder=", g.r.poder)
	await get_tree().create_timer(4).timeout; print("FIM rainha das frutas golpe=", g.chefe.golpe); var n := 0
	while g.liq == 0 and n < 400: n += 1; g.r.inv = 60; g.chefe.inv = 0; g.chefe.golpe = "anda" if g.chefe.golpe in ["muda", "entra"] else g.chefe.golpe; g.chefe.leva(g, "soco"); await get_tree().create_timer(.1).timeout
	await get_tree().create_timer(1.5).timeout; await pr.foto("/tmp/fim_liq.png"); var ev := InputEventKey.new(); ev.physical_keycode = KEY_X; ev.keycode = KEY_X; ev.pressed = true; Input.parse_input_event(ev)
	print("FIM liquidificador: ", await _ate(func(): return pr.filmezinho != null and pr.filmezinho.id == "liquidificador", 8)); pr.filmezinho._fecha(); print("FIM final: ", await _ate(func(): return pr.filmezinho != null and pr.filmezinho.id == "final", 10)); pr.filmezinho._fecha(); print("FIM creditos: ", await _ate(func(): return pr.nome == "creditos", 10), " feita=", Dados.jog.feitas.has("9-10"), " poder salvo='", Dados.jog.poder, "'"); get_tree().quit()
func _ate(f: Callable, s: float) -> bool:
	var t := 0.0
	while t < s: 
		if f.call(): return true
		await get_tree().create_timer(.1).timeout; t += .1
	return false
