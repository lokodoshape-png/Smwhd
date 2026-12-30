extends Node
## --poderteste 1: cada poder é coletado, muda mesmo o que o Riky faz, some no dano, volta como deve e não o prende em lugar apertado
var ok := 0; var ruim := 0
func e(c: bool, n: String) -> void: print(("PODER ok   " if c else "PODER FALHA ") + n); ok += 1 if c else 0; ruim += 0 if c else 1
func k(d := 0, p := false, a := false, b := false, u := false) -> Dictionary: return {"d": d, "p": p, "c": a, "b": b, "u": u}
func novo(lin: Array) -> Jogo: # fase 1-1 de verdade com o terreno trocado por uma sala de prova
	var g := Jogo.new(); g.mudo = true; g.monta("1-1"); g.licoes = []; g.f.t.clear(); g.f.alt = 0; g.f.larg = lin[0].length()
	for z in [g.f.moedas, g.f.joias, g.f.bandeiras, g.f.molas, g.f.plats, g.f.jatos, g.f.peds, g.f.canhoes, g.f.rodas, g.inim, g.fila, g.f.oc]: z.clear()
	g.f.inimigos.clear(); g.f.segredo = Vector2(1e9, 0); g.f.chave = Vector2(1e9, 0)
	for l in lin: g.f._linha(l)
	g.f.saida = Vector2(1e9, 0); g.r.x = 300; g.r.y = (lin.size() - 2) * 48; g.r.inv = 0; g.r.estrela = 0; g.estado = "joga"; g.titulo = 0; anda(g, k(), 12); return g
func anda(g: Jogo, c: Dictionary, n: int) -> void: for i in n: g.ctl = c; g.r.passo(c, g.f); g._eventos(); g._coleta(floori(g.r.x / 48), floori((g.r.y - 20) / 48)); g._tiros(); g._itens(); if g.transf > 0: g.transf -= 1
func altura(g: Jogo) -> float:
	var y0 := g.r.y; var t := y0; var pisca := false
	for i in 200: pisca = not pisca; var sobe := g.r.vy < -40 or i < 2; anda(g, k(0, sobe or pisca), 1); t = minf(t, g.r.y); if i > 20 and g.r.chao: break
	return y0 - t
func _ready() -> void:
	Dados.nova(-1, false); var v := "........................................"; var c := "########################################"; var ar := []; for i in 22: ar.append(v)
	var sala := ar + [c, c]; var base := altura(novo(sala)); print("PODER salto sem poder: %.0f" % base)
	for p in Jogo.NOMES:
		var g := novo(sala); g.item(p, g.r.x, g.r.y - 30); anda(g, k(), 24); e(g.r.poder == p, "%s: pegar o item veste o poder" % p)
		g.r.inv = 0; g.machuca("prova")
		if p == "blindado": e(g.r.poder == p and g.r.racha, "blindado: aguenta o primeiro golpe"); g.r.inv = 0; g.machuca("prova")
		if p == "gigante":
			e(g.r.poder == p, "gigante: golpe gasta o tempo, não tira a forma"); g.r.forma_t = 2; anda(g, k(), 4)
		e(g.r.poder == "" and g.cor > 0, "%s: some sem tirar coração (%s, %d)" % [p, g.r.poder, g.cor])
		g.veste(p); g.r.inv = 0; g.volta = Vector2(300, g.r.y); g.cor = 1; var ruim_c := false; g.r.poder = ""; g.machuca("prova"); ruim_c = g.estado == "morto"; e(ruim_c, "%s: sem poder e sem coração perde a vida" % p); g.free()
	for p in ["capa", "ninja", "nuvem"]: var g := novo(sala); g.veste(p); var a := altura(g); e(a > base * 1.45, "%s: sobe mais que o salto comum (%.0f contra %.0f)" % [p, a, base]); g.free()
	for p in ["cabeludo", "gelo", "eletrico"]: var g := novo(sala); g.veste(p); anda(g, k(), 3); anda(g, k(0, false, true), 2); e(not g.tiros.is_empty(), "%s: ação solta o tiro" % p); g.free()
	var ob := {"cabeludo": ["g", "x"], "capa": ["x"], "ninja": ["x"], "eletrico": ["Y"], "blindado": ["R"], "gigante": ["Z", "R"], "mineiro": ["J", "R"]}
	for p in ob: for o: String in ob[p]:
		var l1 := "########"; var par := v.substr(0, 8) + o + v.substr(9); var g := novo(ar.slice(0, 20) + [par, par, c, c]); g.r.x = 8 * 48 - 40; g.veste(p); anda(g, k(1), 12); var achou := false
		for i in 40: anda(g, k(1), 6); anda(g, k(0, false, true), 6); if g.f.em(8, 20) == 0 or g.f.em(8, 21) == 0: achou = true; break
		e(achou, "%s: abre o obstáculo dele (%s)" % [p, o]); g.free()
		g = novo(ar.slice(0, 20) + [par, par, c, c]); g.r.x = 8 * 48 - 40; for i in 20: anda(g, k(1), 6); anda(g, k(0, false, true), 6)
		e(g.f.em(8, 20) != 0 and g.f.em(8, 21) != 0, "sem poder o obstáculo %s segura" % o); g.free()
	# mini no corredor baixo: passa, e perder a forma lá dentro não prende
	var tub := "..........##########...................."; var fre := "..........mmmmmmmmmm...................."; var g2 := novo(ar.slice(0, 20) + [tub, fre, c, c]); g2.r.x = 9 * 48; g2.veste("mini"); anda(g2, k(1), 90); e(g2.r.x > 11 * 48, "mini: entra na fresta (x=%d)" % (g2.r.x / 48))
	g2.r.x = 15 * 48; g2.r.inv = 0; g2.machuca("prova"); g2.r.y = 22 * 48; anda(g2, k(), 10); anda(g2, k(1), 420); e(g2.r.x > 20 * 48 or g2.r.x < 10 * 48, "mini: perdeu a forma na fresta e conseguiu sair (x=%.1f)" % (g2.r.x / 48)); g2.free()
	# gigante embaixo de teto de dois blocos: acaba o tempo ou começa ali e continua andando
	for p in ["gigante", "mini"]:
		var tt := "....................########............"; var g := novo(ar.slice(0, 18) + [tt, tt, v, v, c, c] if p == "gigante" else ar.slice(0, 19) + [tt, tt, v, c, c]); g.r.x = 23 * 48; if p == "mini": g.r.poder = "mini"; g.r.h = 30
		g.r.y = 22 * 48; anda(g, k(), 6); g.veste("gigante" if p == "gigante" else "cabeludo"); anda(g, k(), 6); var x0 := g.r.x; anda(g, k(1), 200); e(absf(g.r.x - x0) > 96, "%s: troca de forma em teto baixo não prende (andou %.0f)" % [p, g.r.x - x0]); g.free()
	# reserva guarda, troca e não duplica
	var g3 := novo(sala); Dados.jog.reserva = ""; g3.veste("capa"); g3.veste("gelo"); e(Dados.jog.reserva == "capa", "reserva guarda o poder antigo"); g3._reserva(); e(g3.r.poder == "capa" and Dados.jog.reserva == "gelo", "reserva troca de verdade"); g3.veste("gigante"); g3.r.forma_t = 2; anda(g3, k(), 4); e(g3.r.poder == "capa", "gigante devolve a forma de antes (%s)" % g3.r.poder)
	g3.r.y = 22 * 48; g3.volta = Vector2(300, 22 * 48); g3.cor = 1; g3.r.poder = ""; g3.r.inv = 0; g3.machuca("prova"); g3.renasce(); e(g3.r.poder == "" and g3.cor >= 3 and g3.estado == "joga", "depois de perder volta sem poder e com os corações cheios"); g3.free()
	# botão de troca: poder 1, poder 2, normal, poder 1...
	var g5 := novo(sala); var J: Dictionary = Dados.jog; J.reserva = ""; J.reserva2 = ""; J.normal = false; var tr := func() -> String: g5.transf = 0; g5._reserva(); return g5.r.poder
	e(tr.call() == "", "troca: sem poder nenhum não acontece nada"); g5.veste("capa"); var s1 := []; for z in 4: s1.append(tr.call())
	e(s1 == ["", "capa", "", "capa"], "troca com um poder alterna com o normal %s" % [s1]); g5.veste("gelo"); var s2 := []; for z in 7: s2.append(tr.call())
	e(s2 == ["capa", "", "gelo", "capa", "", "gelo", "capa"], "troca com dois poderes passa pelo normal no fim da volta %s" % [s2])
	tr.call(); g5.r.inv = 0; var ca := g5.cor; g5.machuca("prova"); e(g5.r.poder == "" and g5.cor == ca - 1, "troca: na forma normal o golpe tira coração, como sempre"); e(tr.call() == "gelo" and J.reserva == "capa", "troca: os dois poderes continuam guardados"); g5.r.inv = 0; g5.machuca("prova"); e(g5.r.poder == "" and tr.call() == "capa" and tr.call() == "" and tr.call() == "capa", "troca: perdeu um no golpe, sobra o outro")
	g5.veste("gelo"); tr.call(); tr.call(); g5.veste("ninja"); e(g5.r.poder == "ninja" and J.reserva == "gelo" and J.reserva2 == "", "troca: poder novo pego na forma normal entra sem repetir"); var v5 = Salvos.valida(JSON.parse_string(JSON.stringify(J))); e(v5 != null and v5.reserva == "gelo", "troca: os poderes guardados vão para o save"); g5.free()
	# caixa de poder com pouca vida dá coração primeiro e poder depois; pedestal devolve quantas vezes precisar
	var g4 := novo(ar.slice(0, 18) + [v.substr(0, 6) + "P" + v.substr(7), v, v, v, c, c]); g4.r.x = 6.5 * 48; g4.cor = 3; anda(g4, k(), 4); anda(g4, k(0, true), 40); e(g4.f.em(6, 18) == Fase.USADA, "caixa a três blocos de altura abre com o salto comum"); anda(g4, k(), 80); anda(g4, k(1), 16); anda(g4, k(), 30); e(g4.r.poder != "" , "o poder da caixa chega ao Riky (%s, itens=%d)" % [g4.r.poder, g4.itens.size()]); g4.free()
	# cada poder contra os inimigos que ele deve vencer, na luta de verdade
	var luta := {"cabeludo": ["mumia", "iglu", "sorvete", "boneco", "arbusto", "slime"], "gelo": ["chama", "brasa", "caranguejo"], "eletrico": ["fantasma", "bateria", "cbcao", "cbrato"], "blindado": ["rochedo", "geodo", "quartzo"], "mineiro": ["geodo", "rochedo"], "ninja": ["coruja", "pipa", "moderador", "maoleve"], "capa": ["tornado", "pipa", "ventilador"], "gigante": ["slime", "mumia", "cogumelo", "panela"], "submarino": ["peixe"], "mini": ["elefante"]}
	for p in luta: for fam: String in luta[p]:
		var g := novo(sala); g.f.larg = 40; g.r.x = 12 * 48; g.veste(p); g.r.forma_t = 0 if p != "gigante" else 900; var en := Inimigo.novo(fam, 15 * 48, 22 * 48); g.inim.append(en); var seg := -1.0
		for i in 1500:
			g.r.inv = 9; g.r.poder = p; var dx: float = en.x - g.r.x; var d := 0 if absf(dx) < 70 else (1 if dx > 0 else -1)
			if p == "gigante": d = 1 if dx > 0 else -1
			if i % 40 == 0 and absf(dx) > 12: g.r.dir = 1 if dx > 0 else -1
			g.ctl = k(d, p != "mini" and en.y < g.r.y - 60 and i % 50 < 20, i % 24 < 3); g.passo()
			if en.morre > 0 or p == "gelo" and en.gelo > 0 or not g.inim.has(en) or fam == "elefante" and i > 60 and en.vx * dx > 0 or fam == "bateria" and en.est == 1: seg = i / 60.0; break
		e(seg >= 0, "%s vence %s (%.1f s)" % [p, fam, seg]); g.free()
	print("PODER ok=%d falhas=%d" % [ok, ruim]); get_tree().quit()
