extends Node
## --engenfase 1|id,id : usa cada mecânica no lugar em que ela está, na fase de verdade (sem inimigos), e confere se dá para alcançar
var p; var j: Jogo; var ok := 0; var tot := 0; var nome := ""
func diz(a: bool, t: String) -> void: tot += 1; ok += 1 if a else 0; print("ENF ", "ok   " if a else "FALHA ", nome, ": ", t)
func um(c: Dictionary) -> void: j.ctl = {"d": c.get("d", 0), "p": c.get("p", false), "c": c.get("c", false), "b": c.get("b", false), "u": c.get("u", false)}; j.inim = []; j.novos = []; j.fila = []; j.tiros = []; j.surp_ok = true; j.estado = "joga" if j.estado != "morto" else "morto"; j._marca(); j.passo()
func poe(x: float, y: float) -> void: j.eng = {}; j.r.poder = ""; j.transf = 0; j.f.peds = []; j.estado = "joga"; j.cor = 3; j.r.inv = 0; j.r.x = x; j.r.y = y; j.r.vx = 0; j.r.vy = 0; j.r.plat = null; j.r.trava = 0; j.r.bunda = 0; j.r.chao = false; j.r.escada = false; j.r.borda = 0; j.r.ap = false; j.r.voo = 0; for i in 6: um({})
## existe um pulo do ponto (ou da plataforma) até a plataforma alvo?
func salta(x0: float, y0: float, meia: float, alvo: Dictionary) -> bool:
	var f: Fase = j.f; var guarda := f.plats; var ori := alvo.duplicate(); ori.x = x0; ori.x0 = x0; ori.nx = x0; ori.y = y0; ori.y0 = y0; ori.ny = y0; ori.w = meia * 2; f.plats = [alvo, ori]; var achou := false; var s := 1 if alvo.x >= x0 else -1
	for z in [0.0, .5, -.5, .85, -.85]:
		for hold in [30, 22, 15, 9]:
			for corre in [false, true]:
				for vira in [0, 14, 22, 30]:
					var r := Ricky.new(); r.sim = true; r.x = x0 + z * meia; r.y = y0; r.chao = true; r.plat = ori
					for i in 90:
						var d := s; if vira > 0 and i < vira: d = -s
						if vira == 0 and absf(alvo.x - r.x) < 12: d = 0
						r.passo({"d": d, "p": i > 2 and i < 3 + hold, "c": corre, "b": false, "u": false}, f)
						if r.plat != null and is_same(r.plat, alvo): achou = true; break
						if r.y > y0 + 400: break
					if achou: break
				if achou: break
			if achou: break
		if achou: break
	f.plats = guarda; return achou
func _ready() -> void:
	p = get_parent(); p.set_physics_process(false); await get_tree().create_timer(.2).timeout; var L := []
	for a in DirAccess.get_files_at("res://fases"): if a.ends_with(".txt") and FileAccess.get_file_as_string("res://fases/" + a).contains("\nengenhos="): L.append(a.trim_suffix(".txt"))
	if p.arg.engenfase != "1": L = Array(String(p.arg.engenfase).split(","))
	for id in L:
		Dados.nova(-1, false); if p.jogo: p.jogo.queue_free()
		p._inicia(id); await get_tree().process_frame; j = p.jogo; j.titulo = 0; j.licoes = []; j.mudo = true; j.set_physics_process(false); j.set_process(false); j.f.flores = []; j.f.jatos = []; j.f.canhoes = []; j.f.sopro = 0.0
		for g in j.f.engenhos:
			nome = "%s %s %d" % [id, g.k, int(g.x / 48)]; var n := 0
			match g.k:
				"dente":
					poe(g.x - 76, g.y); for i in 14: um({"d": 1, "p": i > 3})
					for i in 30: if j.eng.is_empty(): um({"d": 1, "p": i < 8})
					diz(not j.eng.is_empty(), "agarra"); var m0: int = j.moedas_f; for i in 420: if not j.eng.is_empty(): um({"d": 1})
					diz(j.moedas_f - m0 >= 3, "a trilha de moedas acompanha o voo (%d)" % (j.moedas_f - m0))
				"ampulheta": poe(g.x - 60, g.y); um({"d": 1}); um({"c": true}); for i in 24: um({})
				"bolona": poe(g.x - 90, g.y); for i in 500: if g.e != 2: um({"d": 1})
				"cipo":
					var pegou := false
					for lado in [-1, 1]:
						for dist in [3, 4, 5, 6]:
							var cx: float = g.x + lado * dist * 48.0; var ch: float = j.f.chao(cx, g.y + g.L, 9)
							if pegou or ch == INF or j.f.duro_em(cx, ch - 40): continue
							for par in [6, 12, 18]:
								if pegou: break
								Engenho.zera(j); poe(cx, ch); for i in 60: if j.eng.is_empty(): um({"d": -lado, "p": i > par, "c": dist > 4})
								pegou = not j.eng.is_empty()
					if not j.f.engenhos.any(func(z): return z.k == "cipo" and g.x - z.x > 10 and g.x - z.x < 530): diz(pegou, "dá para agarrar do chão")
				"balanca":
					var ch: float = j.f.chao(g.x, g.y + 10, 9); poe(g.x, ch); for i in 60: um({"p": i > 2 and i < 30})
					diz(j.r.plat != null and is_same(j.r.plat, g.ps[0]), "sobe na primeira laje"); for i in 150: um({})
					diz(g.d > g.D - 8, "ela desce inteira (%.1f)" % (g.d / 48)); var b: Dictionary = g.ps[1].duplicate(); var a2: Dictionary = g.ps[0]; b.ny = g.ps[1].y0 - 40; b.y = b.ny; b.y0 = b.ny; diz(salta(a2.x, a2.y0 + 20, 55.0, b), "dá para pular para a outra")
				"concha":
					var mx := 0
					for al in [0.0, .45, -.45, .85, -.85]:
						poe(g.x, g.y); for i in 4: um({"u": true})
						if j.eng.is_empty(): continue
						n += 1; var m0: int = j.moedas_f; var k := 0
						while k < 200 and (g.n < 18 or absf(Engenho.mira(g) - al) > .05): um({}); k += 1
						um({"p": true}); for i in 90: um({"p": true, "d": signi(int(al * 10))})
						mx += j.moedas_f - m0; g.t = 0; g.e = 0
					diz(n == 5, "entra sempre"); diz(mx >= 3, "alcança as moedas do alto (%d)" % mx)
				"espelho":
					poe(g.x - 60, g.y); var foi := false
					for i in 60: if not foi: um({"d": 1}); foi = absf(j.r.x - g.x2) < 50 and absf(j.r.y - g.y2) < 60
					diz(foi and not j.f.duro_em(j.r.x, j.r.y - 30), "vai"); for i in 60: um({}); g.t = 0; poe(g.x2 + 60, g.y2); foi = false
					for i in 60: if not foi: um({"d": -1}); foi = absf(j.r.x - g.x) < 50 and absf(j.r.y - g.y) < 60
					diz(foi and not j.f.duro_em(j.r.x, j.r.y - 30), "volta")
				"roda":
					var s := 1 if g.ps[0].x > g.x else -1; poe(g.x - s * 60, g.y); for i in 300: if g.e == 0: um({"d": s, "c": true})
					diz(g.e > 0, "liga"); var pt: Dictionary = g.ps[0]; for z in g.ps: if absf(z.x - g.x) < absf(pt.x - g.x): pt = z
					var bom := false
					for dist in range(1, 12): # de qualquer chão entre a roda e a ponte
						var cx: float = g.x + s * dist * 48.0; var ch: float = j.f.chao(cx, g.y - 90, 8); if ch == INF or bom: continue
						bom = salta(cx, ch, 30.0, pt)
					diz(bom, "a ponte é alcançável")
			match g.k:
				"ampulheta": diz(j.tempo_p > 0, "para o tempo"); j.tempo_p = 0
				"bolona": diz(g.dist > 200, "rola %.0f blocos" % (g.dist / 48))
				"notas", "troca":
					var ch: float = j.f.chao(g.x, g.y + 4, 9); var b0 := false
					for dx in [0, -1, 1, -2, 2, -3, 3]: var c2: float = j.f.chao(g.x + dx * 48.0, g.y + 4, 9); if c2 < INF and not b0: b0 = salta(g.x + dx * 48.0, c2, 30.0, g.ps[0])
					diz(b0, "sobe no primeiro"); var ruim := []; for i in g.ps.size() - 1: if not salta(g.ps[i].x, g.ps[i].y, 42.0, g.ps[i + 1]): ruim.append(i + 1)
					diz(ruim.is_empty(), "todos os pulos dão certo %s" % str(ruim))
	print("ENF ", ok, "/", tot); get_tree().quit()
