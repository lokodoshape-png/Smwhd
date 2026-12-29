extends Node
## cenas gravadas para o trailer: --trailer loja|mapa10|capa|chefe (com --forma e --golpe)
var pr; var g
func espera(n: int) -> void: for i in n: await get_tree().physics_frame
func _ready() -> void:
	pr = get_parent(); await espera(4); g = pr.jogo
	match pr.arg.trailer:
		"loja":
			var m = pr.atual; Dados.jog.moedas = 2450; for w in range(1, 11): for n in range(1, 15): Dados.jog.abertas["%d-%d" % [w, n]] = true; Dados.jog.joias["%d-%d" % [w, n]] = 3
			m._mundo(int(pr.arg.mundo) - 1, 1); m.no = 21; m.pos = m._p(21); m.cam = m._alvo(); m.camy = m._alvoy(); await espera(14); m._entra(); await espera(46)
			for k in 2: m.loja.sel = 1 if k == 0 else 0; Som.toca("clique"); await espera(20)
			m.loja._ok(); await espera(400)
		"mapa10":
			var m = pr.atual; for n in range(1, 9): Dados.jog.abertas["10-%d" % n] = true
			m.mundo = 8; m._mundo(9, 1); m.no = 1; m.pos = m._p(1); m.cam = m._alvo(); m.camy = m._alvoy(); m.troca_t = 0; await espera(10); m.rota = m._caminho(4)
		"maquete":
			var m = pr.atual; m.texto.visible = false; m.maq = Maquete.new(); m.add_child(m.maq)
		"vale": # --mundo M --abre n --de a --ate b [--volta 1]: passeio pelo vale, ou a cor voltando
			var m = pr.atual; var w := int(pr.arg.mundo); var n := int(pr.arg.get("abre", "14")); Dados.jog.abertas = {"1-1": true}; Dados.jog.feitas = {}
			for z in range(1, w): Dados.jog.abertas["%d-1" % z] = true; Dados.jog.feitas["%d-10" % z] = true
			if w < 11: for k in range(1, n + 1): Dados.jog.abertas["%d-%d" % [w, k]] = true; if k < n or n == 14: Dados.jog.feitas["%d-%d" % [w, k]] = true
			m.mundo = -1; m._mundo(w - 1); m.troca_t = 0; m.texto.visible = false; m.sem_rumo = true; var de := int(pr.arg.de); m.no = de if de < 90 else 1; m.pos = m._acha(m._p(de)); m.cam = m._alvo(); m.camy = m._alvoy()
			if pr.arg.has("volta"): await espera(6); m.novas = Array(Dados.conclui("%d-%d" % [w, de], false, 7)); m.no = de; m._revela(); m.av_t = 0; m.foco_t = 0.4
			else: await espera(4); m.solto = m._acha(m._p(int(pr.arg.ate))); m.linha = m._traca(m.pos, m.solto); m.rota = [-1]; m.corrida = 1.0
		"capa":
			var L := 60; g.f.t = PackedByteArray(); g.f.larg = L; g.f.alt = 0; g.f.moedas.clear(); g.f.joias.clear(); g.f.bandeiras.clear(); g.f.molas.clear(); g.f.plats.clear(); g.f.jatos.clear(); g.f.peds.clear(); g.f.piscas.clear(); g.f.canhoes.clear(); g.f.rodas.clear(); g.f.oc = PackedByteArray(); g.f.saida = Vector2(1e9, 0); g.f.segredo = Vector2(1e9, 0); g.f.chave = Vector2(1e9, 0)
			for y in 50: g.f._linha(".".repeat(L) if y < 44 else "#".repeat(L))
			g.inim.clear(); g.fila.clear(); g.palco.dec.clear(); g.palco.pronto = false; g.r.poder = "capa"; g.r.x = 25 * 48; g.r.y = 4 * 48; g.r.vx = 60; g.r.vy = 90; g.r.chao = false; g.cam = g._alvo(); g.cam_a = g.cam
		"chefe":
			g.r.x = g.arena.x + 230; g.r.y = g.arena_y(); g.cam = g._alvo(); await espera(6); var c = g.chefe; var fo := int(pr.arg.forma)
			c.x = g.arena.x + 640; c.golpe = "anda"; c.et = 60; c.ig = 0; c.hp = 25 - fo * 5; c.fa = fo; c.w = [84.0, 140.0, 92.0, 110.0, 130.0][fo]; c.h = [140.0, 120.0, 130.0, 170.0, 190.0][fo]; c.tk = ["presente_anel", "nucleo", "olho_t", "hate", "nucleo"][fo]
			c.golpe = pr.arg.golpe; c.et = 0; c.dir = -1; pr.robo = Robo.new(g, int(pr.arg.get("sem", "1")))
			while true: await get_tree().physics_frame; g.cor = 3; c.hp = 25 - fo * 5
