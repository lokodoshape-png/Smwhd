extends Node
## --nuvemteste 1: a nuvenzinha acerta quem está embaixo e à frente, não atravessa parede, no máximo duas na tela; e fotos do vento e das escadas
var ok := 0; var mal := 0; var j: Jogo; var p
func e(c: bool, t: String) -> void:
	if c: ok += 1; print("NUVEM ok ", t)
	else: mal += 1; print("NUVEM FALHA ", t)
func foto(n: String, c: Vector2, t: Vector2) -> void: j.queue_redraw(); await get_tree().process_frame; await RenderingServer.frame_post_draw; var im := get_viewport().get_texture().get_image(); var z: float = im.get_size().x / j.tela.x; im.get_region(Rect2i(Vector2i((c - j.cam - t * .5) * z), Vector2i(t * z))).save_png("/tmp/nu_%s.png" % n)
func sala(id: String, vento := false) -> void:
	if p.jogo: p.jogo.queue_free()
	Dados.nova(-1, false); p._inicia(id); await get_tree().process_frame; j = p.jogo; j.titulo = 0; j.licoes = []; j.inim = []; j.novos = []; j.fila = []; j.set_physics_process(false)
	for z in [j.f.moedas, j.f.joias, j.f.bandeiras, j.f.molas, j.f.plats, j.f.jatos, j.f.peds, j.f.canhoes, j.f.rodas, j.f.oc]: z.clear()
	j.f.t = PackedByteArray(); j.f.larg = 44; j.f.alt = 0; j.f.piscas.clear(); for z in ["saida", "segredo", "chave"]: j.f.set(z, Vector2(1e9, 0))
	for y in 22: j.f._linha("#".repeat(44) if y > 16 else ("#" + "." .repeat(42) + "#" if not vento else "#....." + ("uuu" if y > 5 else "...") + "....H" + ".".repeat(29) + "#"))
	j.r.x = 6 * 48; j.r.y = 17 * 48; j.r.dir = 1
func _ready() -> void:
	p = get_parent(); await get_tree().create_timer(.3).timeout; p.set_physics_process(false); var nada := {"d": 0, "p": false, "c": false, "b": false, "u": false}; var bate := nada.duplicate(); bate.c = true
	for cs in [["embaixo", 5, 17.0], ["perto", 2, 17.0], ["no ar", 6, 15.4]]:
		await sala("1-1"); j.veste("nuvem"); j.ctl = nada; for k in 60: j.passo()
		var i := Inimigo.novo("cogumelo" if cs[2] > 16 else "abelha", (6 + cs[1]) * 48.0, cs[2] * 48.0); i.dir = -1; j.inim = [i]; j.ctl = bate; j.passo(); j.ctl = nada; var mx := 0
		for k in 150:
			j.passo(); mx = maxi(mx, j.tiros.filter(func(t): return t.k == "nuvinha").size())
			for t in j.tiros: if t.k == "nuvinha" and cs[1] == 5 and t.z in [4, 9, 16]: await foto("raio%02d" % t.z, Vector2(j.r.x + 130, j.r.y - 60), Vector2(420, 240))
			if i.morre > 0: break
		e(i.morre > 0, "acerta inimigo %s" % cs[0])
	await sala("1-1"); j.veste("nuvem"); j.ctl = nada; for k in 60: j.passo()
	for k in 200: j.ctl = bate if k % 20 < 3 else nada; j.passo(); e(false, "mais de duas nuvens") if j.tiros.filter(func(t): return t.k == "nuvinha").size() > 2 else null
	for x in 3: j.f.poe(9, 14 + x, Fase.SOLIDO)
	j.tiros.clear(); j.r.x = 6 * 48; j.r.dir = 1; j.r.lanca = 0; j.ctl = bate; j.passo(); j.ctl = nada; var alem := false
	for k in 130: j.passo(); for t in j.tiros: if t.k == "nuvinha" and t.x > 9 * 48 + 10: alem = true
	e(not alem, "some na parede"); print("NUVEM ok=%d falhas=%d" % [ok, mal])
	for w in range(1, 11):
		await sala("%d-1" % w, true); j.r.x = 13.5 * 48; j.r.y = 13 * 48; j.r.escada = true; j.ctl = nada.duplicate(); j.r.poder = ["", "gelo", "ninja", "capa", "eletrico", "gigante", "mineiro", "submarino", "nuvem", "cabeludo"][w - 1]
		for k in 30: j.ctl = {"d": 0, "p": false, "c": false, "b": false, "u": k > 10}; j.passo()
		await foto("esc%02d" % w, Vector2(10 * 48, 11 * 48), Vector2(430, 330))
	get_tree().quit()
