extends Node
## --caos id1,id2 [--sem N] [--quadros N]: joga errado de propósito em cada fase e confere se o jogo se mantém são
## começa em pontos sorteados da fase, troca de forma, aperta tudo fora de hora, morre no meio de golpes e reinicia
const PODER := ["", "cabeludo", "capa", "eletrico", "gelo", "blindado", "ninja", "submarino", "mineiro", "mini", "gigante", "nuvem"]
var pr; var g: Jogo; var rng := RandomNumberGenerator.new(); var achou := {}; var fora_c := 0
func anota(k: String) -> void:
	var c := "%s @%d,%d %s" % [k, int(g.r.x / 48), int(g.r.y / 48), g.r.poder if g.r.poder != "" else "normal"]
	if not achou.has(k): achou[k] = [0, c]
	achou[k][0] += 1
## o corpo está dentro de um bloco? (centro do peito, que nunca deveria entrar em parede)
func dentro() -> bool: return g.f.duro_em(g.r.x, g.r.y - g.r.h * .5) and g.f.em(floori(g.r.x / 48), floori((g.r.y - g.r.h * .5) / 48)) != Fase.FRESTA
func lugar() -> Vector2:
	for k in 400:
		var x := rng.randi_range(2, (g.f.larg - 3) if g.arena.y == 0 else int(g.arena.y / 48) - 3); var y := rng.randi_range(3, g.f.alt - 2); var a := g.f.em(x, y)
		if a != Fase.SOLIDO and a != Fase.PLAT: continue
		if g.f.em(x, y - 1) == 0 and g.f.em(x, y - 2) == 0 and g.f.sala(x, y - 1) != 1: return Vector2(x * 48 + 24, y * 48)
	return g.f.inicio
func _ready() -> void:
	pr = get_parent(); pr.set_physics_process(false); var ruins := 0
	for id in pr.arg.caos.split(","):
		achou = {}; rng.seed = hash(id) + int(pr.arg.get("sem", "1")); Dados.nova(-1, false); Dados.jog.vidas = 50
		for k in ["triplo", "rasteira", "pouso", "ima", "grito"]: if rng.randf() < .5: Dados.jog.melhorias[k] = true
		g = Jogo.new(); g.mudo = true; g.monta(id); var fim := [""]; g.acabou.connect(func(c, _s, _m): fim[0] = c)
		var ctl := {"d": 0, "p": false, "c": false, "b": false, "u": false}; var preso := 0; var pior := 0; var mortes := 0; var venceu := 0; var maxi_ := [0, 0, 0, 0]; var soma := 0; var N := int(pr.arg.get("quadros", "9000")); var ym := 0.0; var ult := []
		for n in N:
			if n % 300 == 0:
				var l := lugar(); if g.estado == "joga" and not g.lutando: g.r.x = l.x; g.r.y = l.y; g.r.vx = 0; g.r.vy = 0; g.r.plat = null; g.r.escada = false; g.r.borda = 0; g.r.chao = true; preso = 0
			if n % 220 == 110 and g.estado == "joga": var pv: String = PODER[rng.randi() % PODER.size()]; g.veste(pv, rng.randf() < .5) if pv != "" else g.machuca("teste")
			if rng.randf() < .09: ctl.d = [-1, 1, 1, 0][rng.randi() % 4]
			if rng.randf() < .16: ctl.p = rng.randf() < .55
			if rng.randf() < .12: ctl.c = rng.randf() < .5
			if rng.randf() < .05: ctl.b = rng.randf() < .35
			if rng.randf() < .05: ctl.u = rng.randf() < .3
			if rng.randf() < .004: g.trocar = true
			if n % 1777 == 1776 and g.estado == "joga": g.morre(["buraco", "lava", "teste"][rng.randi() % 3])
			g.ctl = ctl.duplicate(); var t0 := Time.get_ticks_usec(); g.passo(); var us := Time.get_ticks_usec() - t0; pior = maxi(pior, us); soma += us
			var r := g.r
			if not (is_finite(r.x) and is_finite(r.y) and is_finite(r.vx) and is_finite(r.vy)): anota("posição inválida"); break
			if g.estado == "joga":
				if r.x < 0 or r.x > g.f.larg * 48: anota("saiu pela lateral")
				if absf(r.vx) > 1200 or absf(r.vy) > 1500: anota("velocidade absurda vx=%d vy=%d imp=%d plat=%s" % [int(r.vx) , int(r.vy), int(g.f.sopro) if "sopro" in g.f else 0, r.plat.k if r.plat else "-"])
				if g.cor > Loja.coracoes(): anota("corações a mais")
				if dentro(): preso += 1
				else: preso = 0
				if preso == 1 and pr.arg.has("ver"): print("ENTROU q=", n, " x=%.1f y=%.1f h=%.0f vx=%.0f vy=%.0f %s chao=%s borda=%d esc=%s bloco=%d ag=%s antes=%s" % [r.x, r.y, r.h, r.vx, r.vy, r.poder, r.chao, r.borda, r.escada, g.f.em(floori(r.x / 48), floori((r.y - r.h * .5) / 48)), r.agachado, ult]); for ze in g.inim: if absf(ze.x - r.x) < 120: print("   perto ", ze.fam, " gelo=", ze.gelo, " x=", ze.x, " y=", ze.y, " w=", ze.w, " h=", ze.h)
				if preso == 25: anota("preso dentro de bloco")
				ym = minf(ym, r.y)
				# a câmera nunca perde o Riky (fora dos primeiros quadros depois de um sorteio de lugar)
				if n % 300 > 70 and g.transf == 0 and r.y > 0 and r.y < g.f.alt * 48 and (r.x < g.cam.x or r.x > g.cam.x + g.tela.x or r.y - 30 < g.cam.y or r.y - r.h > g.cam.y + g.tela.y): fora_c += 1
				else: fora_c = 0
				if fora_c in [1, 8, 60] and pr.arg.has("ver"): print("CAM n=", n, " f=", fora_c, " r=", [int(g.r.x), int(g.r.y), int(g.r.vx), int(g.r.vy)], " cam=", g.cam.round(), " alvo=", g._alvo().round(), " luta=", g.lutando, " q=", g.q, " et=", g.et)
				if fora_c == 45: anota("câmera perdeu o Riky cam=%s tela=%s" % [g.cam.round(), g.tela])
			ult = [r.x, r.y, r.h, r.poder, r.vy, g.f.em(floori(r.x / 48), floori((r.y - r.h * .5) / 48))]
			if Dados.jog.vidas > 99 or Dados.jog.moedas < 0 or Dados.jog.moedas > 9999: anota("contagem fora do limite")
			for e in g.inim: if not (is_finite(e.x) and is_finite(e.y)): anota("inimigo inválido " + e.fam)
			maxi_ = [maxi(maxi_[0], g.inim.size()), maxi(maxi_[1], g.tiros.size()), maxi(maxi_[2], g.fx.size()), maxi(maxi_[3], g.itens.size())]
			if maxi_[1] > 90 or maxi_[0] > 90 or maxi_[3] > 40: anota("objetos acumulando"); break
			if fim[0] == "morreu":
				fim[0] = ""; mortes += 1; g.renasce(); ctl = {"d": 0, "p": false, "c": false, "b": false, "u": false}
				if g.estado != "joga" or g.cor <= 0 or g.r.inv <= 0 or not g.tiros.is_empty() or g.chefe != null or g.r.x != g.volta.x: anota("renasceu errado")
				g.ctl = ctl; for k in 12: g.passo()
				if g.estado != "joga": anota("morreu ao renascer")
				elif dentro(): anota("renasceu dentro de bloco")
			elif fim[0] != "":
				venceu += 1; fim[0] = ""; g.free(); g = Jogo.new(); g.mudo = true; g.monta(id); g.acabou.connect(func(c, _s, _m): fim[0] = c)
		ruins += achou.size(); var tx := []; for k in achou: tx.append("%dx %s" % [achou[k][0], achou[k][1]])
		print("CAOS %s %s mortes=%d vitorias=%d media=%dus pior=%dus max(inim,tiros,fx,itens)=%s %s" % [id, "ok" if achou.is_empty() else "PROBLEMA", mortes, venceu, soma / N, pior, maxi_, " | ".join(tx)]); g.free()
	print("CAOS fim problemas=%d orfaos=%d" % [ruins, int(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT))]); get_tree().quit()
