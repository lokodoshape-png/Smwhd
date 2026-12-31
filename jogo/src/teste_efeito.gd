extends Node
## --efeitoteste 1 : num chão liso, cada tipo de derrota, cada efeito e cada golpe das formas, com fotos em /tmp/efx_*.png
var p; var j: Jogo; var n := 0
func foto(nm: String) -> void:
	j.queue_redraw()
	for k in 2: await get_tree().process_frame
	await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("/tmp/efx_%s.png" % nm)
func arena(cx: float) -> void:
	Dados.nova(-1, false); if p.jogo: p.jogo.queue_free()
	p._inicia("1-1"); await get_tree().process_frame; j = p.jogo; j.titulo = 0; j.licoes = []; j.inim = []; j.novos = []; j.f.canhoes = []; j.f.jatos = []; j.f.plats = []; j.f.moedas = {}; j.set_physics_process(false); j.set_process(false)
	var yy: int = j.f.alt - 6
	for x in range(2, 60): for y in range(yy - 16, j.f.alt): j.f.t[y * j.f.larg + x] = Fase.SOLIDO if y >= yy or x in [2, 59] else Fase.VAZIO
	j.palco = load("res://src/palco.gd").novo(j); j.r.x = cx; j.r.y = yy * 48.0; j.estado = "joga"; j.cor = 3
	j.cam = Vector2(24 * 48.0 - j.tela.x * .5, clampf(yy * 48.0 - j.tela.y * .78, 0, j.f.alt * 48 - j.tela.y)); j.cam_a = j.cam
func passo(c := false, b := false) -> void: j.ctl = {"d": 0, "p": false, "c": c, "b": b, "u": false}; j.r.inv = 0; var ca := j.cam; j.passo(); j.cam = ca; j.cam_a = ca; await get_tree().process_frame
func _ready() -> void:
	p = get_parent(); p.set_physics_process(false); await get_tree().create_timer(.2).timeout
	var y0: float
	var T := [["", "pisao"], ["", "soco"], ["cabeludo", "fogo"], ["gelo", "fogo"], ["eletrico", "raio"], ["capa", "capa"], ["ninja", "capa"], ["gigante", "pisao"], ["mineiro", "soco"], ["submarino", "fogo"], ["rickanjo", "fogo"]]
	await arena(5 * 48.0); y0 = j.r.y
	for i in T.size(): var e := Inimigo.novo("boneco" if i % 2 else "cogumelo", 24 * 48.0 + (i - 5) * 112.0, y0); e.dir = -1; j.inim.append(e)
	for k in 6: await passo()
	for i in T.size(): j.r.poder = T[i][0]; j.inim[i].hp = 1; j.inim[i].inv = 0; j.inim[i].leva(j, T[i][1], 9)
	j.r.poder = ""
	for u in 46:
		await passo()
		if u in [5, 13, 21, 29, 40]: await foto("morte_%02d" % u)
	var L := ["px_bum", "px_coluna", "px_raio", "px_geada", "px_baque", "px_respingo", "px_zap", "px_mana", "px_terra"]
	await arena(5 * 48.0)
	for i in L.size(): Morte.solta(j, L[i], 24 * 48.0 + (i - 4) * 150.0, y0 + (4 if not L[i] in ["px_zap", "px_mana"] else -60), 40)
	for i in 6: j.efeito(["fx_boom", "fx_gelo", "fx_raio", "fx_terra", "fx_agua", "fx_luz"][i], 24 * 48.0 + (i - 3) * 180.0, y0 - 260, 1.0, 1, 40)
	for u in 36:
		await passo()
		if u in [6, 14, 22, 30]: await foto("solto_%02d" % u)
	for f in ["cabeludo", "gelo", "eletrico", "submarino", "capa", "ninja", "gigante", "mineiro", ""]:
		await arena(21 * 48.0); j.r.poder = f; j.r.dir = 1
		for u in 8: await passo()
		for u in 30:
			await passo(u < 24 if f == "submarino" else u < 2)
			if u in [5, 10, 16, 24]: await foto("golpe_%s_%02d" % [f if f != "" else "riky", u])
	print("EFX fim"); get_tree().quit()
