extends Node
## --ataqueteste 1 : cada inimigo de tiro num chão liso; confere que ataca, que a munição é só dele e tira foto
var p; var ok := 0; var tot := 0
func diz(a: bool, t: String) -> void: tot += 1; ok += 1 if a else 0; print("ATQ ", "ok   " if a else "FALHA ", t)
func _ready() -> void:
	p = get_parent(); p.set_physics_process(false); await get_tree().create_timer(.2).timeout; var n := 0; var dono := {}
	var L := [["cogumelo", "1-1", 180], ["areia", "2-1", 30], ["cacto", "2-1", 260], ["escorpiao", "2-1", 260], ["escorpiao", "2-1", 80], ["mumia", "2-1", 230], ["pinguim", "3-1", 260], ["boneco", "3-1", 260], ["raio", "3-1", 60], ["polvo", "3-1", 200], ["esqueleto", "4-1", 260], ["olho", "4-1", 240], ["coruja", "4-1", 240], ["planta", "6-1", 240], ["caranguejo", "5-1", 200], ["vulcao", "5-1", 180], ["brasa", "5-1", 150], ["tatu", "7-1", 200], ["patrulha", "8-1", 260], ["torre", "8-1", 260], ["drone", "8-1", 40], ["geodo", "7-1", 80], ["bateria", "8-1", 60], ["lesma", "4-1", 90], ["cavaleiro", "9-1", 130], ["lobo", "3-1", 150], ["garcom", "9-1", 240], ["sorvete", "9-1", 240]]
	for z in L:
		Dados.nova(-1, false); if p.jogo: p.jogo.queue_free()
		p._inicia(z[1]); await get_tree().process_frame; var j: Jogo = p.jogo; j.titulo = 0; j.licoes = []; j.inim = []; j.novos = []; j.f.canhoes = []; j.f.jatos = []; j.f.plats = []; j.f.moedas = {}; j.set_physics_process(false); j.set_process(false)
		var yy: int = j.f.alt - 8
		for x in range(4, 50): for y in range(yy - 14, j.f.alt): j.f.t[y * j.f.larg + x] = Fase.SOLIDO if y >= yy or x in [4, 49] else Fase.VAZIO
		j.palco = load("res://src/palco.gd").novo(j)
		var voa: bool = z[0] in ["raio", "olho", "coruja", "drone"]; var e := Inimigo.novo(z[0], 24 * 48.0, yy * 48.0 - (170 if voa else 0)); e.dir = -1; j.inim = [e]
		j.r.x = 24 * 48.0 - z[2]; j.r.y = yy * 48.0; j.r.dir = 1; j.cor = 3; var tipos := {}; var foto := false; var dano := 0; var poca := false
		for i in 520:
			j.inim = [e] if not e in j.inim or j.inim.size() > 1 else j.inim; j.novos = []
			j.estado = "joga"; j.lutando = false; j.r.inv = 0; j.r.vx = 0; if voa: j.r.x = 24 * 48.0 - z[2]
			else: j.r.x = clampf(j.r.x, e.x - z[2] - 60, e.x - z[2] + 10) if e.est != 1 else j.r.x
			if z[0] == "tatu" and i == 30: e.leva(j, "fogo")
			j.ctl = {"d": 0, "p": false, "c": false, "b": false, "u": false}; j.cor = 3; j.passo(); if e.fam != z[0]: break
			for t in j.tiros: if not t.meu: tipos[t.k] = true; poca = poca or t.k == "t_poca"
			if j.causa in ["soco de pedra", "choque", "soco de areia"]: tipos[j.causa] = true; j.causa = ""
			if e.fam in ["lesma", "cavaleiro", "lobo"] and e.quadro()[0].ends_with("_ataca") and e.quadro()[1] in [5, 6]: tipos["golpe de " + e.fam] = true
			if j.causa == "ferrao": tipos["ferroada"] = true; j.causa = ""
			if not foto and (not j.tiros.is_empty() and j.tiros[0].t > (46 if j.tiros[0].k == "t_esporo" else 9 if j.tiros[0].k != "t_sopro" else 14) or tipos.size() > 0 and j.tiros.is_empty()):
				foto = true; j.cam = Vector2(clampf(e.x - z[2] * .5 - j.tela.x * .5, 0, j.f.larg * 48 - j.tela.x), clampf(yy * 48.0 - j.tela.y * .7, 0, j.f.alt * 48 - j.tela.y - 48)); j.cam_a = j.cam; j.queue_redraw()
				for k in 2: await get_tree().process_frame
				await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("/tmp/cn_%02d.png" % n); n += 1
		var ts := tipos.keys(); diz(not ts.is_empty(), "%s ataca com %s" % [z[0], ts])
		if z[0] == "escorpiao": diz(poca if z[2] > 100 else tipos.has("ferroada"), "escorpião %s" % ("deixa poça" if z[2] > 100 else "dá ferroada de perto"))
		for k in ts: if k != "t_poca": diz(not dono.has(k) or dono[k] == z[0], "%s é só de %s" % [k, z[0]]); dono[k] = z[0]
	print("ATQ ", ok, "/", tot); get_tree().quit()
