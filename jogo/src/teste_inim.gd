extends Node
## --inimteste 1: cada inimigo novo numa sala de prova, com a física de verdade do jogo
var ok := 0; var ruim := 0; var g: Jogo; const CH := 480.0
func e(c: bool, n: String) -> void: print(("ok   " if c else "FALHA ") + n); ok += 1 if c else 0; ruim += 0 if c else 1
func novo(fam: String, dx := 200.0, dy := 0.0, poder := "", agua := false) -> Inimigo:
	if g: g.free()
	Dados.nova(-1, false); Dados.jog.moedas = 20; g = Jogo.new(); g.mudo = true; g.monta("1-1"); var v := "#" + ".".repeat(58) + "#"; var a := "#" + "w".repeat(58) + "#"; var f := Fase.new(); f.id = "prova"; f.larg = 60; f.info = {"tipo": "fase"}
	for i in 10: f._linha(a if agua else v)
	f._linha("#".repeat(60)); f._linha("#".repeat(60)); f.alt = 12; f.saida = Vector2(1e9, 0); g.f = f; g.fila.clear(); g.inim.clear(); g.r.x = 1000; g.r.y = CH; g.r.poder = poder; g.r.inv = 0; g.cor = 3; g.estado = "joga"; g.ctl = {"d": 0, "p": false, "c": false, "b": false, "u": false}
	var i := Inimigo.novo(fam, 1000 + dx, CH + dy); i.t = 0; g.inim.append(i); return i
func ate(c: Callable, n: int) -> int:
	for k in n:
		if c.call(): return k
		g.passo()
	return -1
func pisa(i: Inimigo) -> void: g.r.x = i.x; g.r.y = i.y - i.h - 14; g.r.vy = 300; g.r.chao = false; g.r.inv = 0; for k in 4: g.passo()
func _ready() -> void:
	# todos: 20 segundos sem erro, sem sumir do mapa nem gerar número inválido
	for fam in Inimigo.TAB.keys() + Inimigo2.TAB.keys():
		var i := novo(fam, 300, -90.0 if fam in Inimigo.VOA or fam in Inimigo2.VOA else 0.0, "", fam == "aguaviva"); var bom := true; var dano := false
		for k in 1200:
			g.r.x = 1000 + sin(k * .01) * 260; g.r.inv = 0; g.cor = 3; g.passo()
			if g.estado != "joga": g.renasce(); g.f.saida = Vector2(1e9, 0)
			if g.danos > 0: dano = true
			for z in g.inim: if z.morre == 0 and not z.some: if is_nan(z.x) or is_nan(z.y) or z.y > CH + 90 or z.x < -400 or z.x > 3300: bom = false
			if not bom or g.inim.size() > 14: print('  %s k=%d n=%d %s' % [fam, k, g.inim.size(), g.inim.map(func(z): return [z.fam, int(z.x), int(z.y)])]); bom = false; break
		if not bom: e(false, "%s ficou estável por 20 s" % fam)
		elif not dano and not fam in ["tornado", "maoleve", "ima", "ventilador", "sapo", "camera", "cegonha", "toupeira"]: print("nota  %s não feriu parado" % fam)
	e(true, "todas as %d famílias rodaram 20 s" % (Inimigo.TAB.size() + Inimigo2.TAB.size())); e(Inimigo.TAB.size() + Inimigo2.TAB.size() == 78, "são 78 famílias")
	for fam in Inimigo.TAB.keys() + Inimigo2.TAB.keys(): if not Dados.meta.has(fam + "_anda") or not Dados.meta.has(fam + "_morto") and not Inimigo.IA.has(fam): e(false, "falta desenho: " + fam)
	var i := novo("sapo"); pisa(i); var y0 := g.r.y; var top := [0.0]; ate(func(): top[0] = maxf(top[0], y0 - g.r.y); return g.r.vy > 0, 90); e(top[0] > 215 and i.morre == 0, "Sapo-Mola joga para o alto (%.1f blocos) e continua lá" % (top[0] / 48))
	i = novo("ourico", 260); e(ate(func(): return i.est == 2, 200) >= 0, "Ouriço vira bola"); g.r.x = i.x - 700; e(ate(func(): g.r.x = i.x - 700; return i.est == 3 and i.pisa, 300) >= 0, "Ouriço fica tonto e dá para pisar"); pisa(i); e(i.morre > 0, "Ouriço tonto cai no pisão")
	i = novo("panela", 200); pisa(i); e(i.est == 1 and i.morre == 0, "Panela: pisão tampa"); var v := Inimigo.novo("cogumelo", i.x + 260, CH); g.inim.append(v); g.r.inv = 999; g.r.x = i.x - 30; g.r.y = CH; g.r.vy = 0; ate(func(): return absf(i.vx) > 200, 40); e(i.vx > 200, "Panela sai chutada para a frente"); ate(func(): return i.some, 200); e(i.some and v.morre > 0 or v.some, "Panela explode e derruba o vizinho")
	i = novo("bode", 280); e(ate(func(): return i.est == 2, 260) >= 0, "Bode investe"); e(ate(func(): return i.est in [0, 3], 300) >= 0, "Bode termina a investida")
	i = novo("maoleve", 90); g.r.x = i.x; ate(func(): g.r.x = i.x; return i.est == 1, 60); e(i.roubo == 10 and Dados.jog.moedas == 10, "Mão-Leve rouba 10 moedas"); i.inv = 0; i.leva(g, "capa", 1); e(Dados.jog.moedas == 30, "derrotar o Mão-Leve devolve em dobro"); e(g.danos == 0, "Mão-Leve não tira vida")
	i = novo("pingente", 300); g.passo(); g.passo(); e(i.y < CH - 100, "Pingente começa no alto"); g.r.x = i.x - 40; e(ate(func(): return i.est == 3, 120) >= 0 and absf(i.y - CH) < 3, "Pingente cai quando passo embaixo")
	i = novo("camaleao", 420); for k in 60: g.passo()
	e(i.alfa < .3 and not i.fere, "Camaleão some de longe"); g.r.x = i.x - 180; var x0 := g.r.x; ate(func(): return g.r.x > x0 + 30, 260); e(g.r.x > x0 + 30, "Camaleão puxa com a língua (%.0f)" % (g.r.x - x0))
	i = novo("clone", 200); x0 = i.x; g.ctl.d = 1; for k in 30: g.passo()
	e(i.x < x0 - 20, "Clone anda ao contrário")
	i = novo("ima", 200); x0 = g.r.x; i.t = 118; for k in 90: g.passo()
	print("  puxao=", g.puxao, " t=", i.t, " x=", i.x, " rx=", g.r.x, " inv=", g.r.inv); e(g.r.x > x0 + 40, "Ímã puxa quem está parado (%.0f)" % (g.r.x - x0)); i = novo("ima", 200); i.t = 118; x0 = g.r.x; g.ctl.d = -1; for k in 90: g.passo()
	e(g.r.x < x0 - 60, "dá para andar contra o Ímã (%.0f)" % (g.r.x - x0))
	i = novo("ventilador", 200); i.dir = -1; i.t = 12; g.ctl.d = 1; x0 = g.r.x; for k in 50: g.passo()
	e(g.r.x > x0 + 20 and g.r.x < x0 + 170, "Ventilador atrasa, mas não trava (%.0f)" % (g.r.x - x0))
	i = novo("foguete", 300, -60); e(ate(func(): return i.some, 420) >= 0, "Foguetinho persegue e acaba explodindo")
	i = novo("moderador", 120); i.dir = -1; e(not i.leva(g, "fogo"), "Moderador bloqueia tiro de frente"); i.dir = 1; i.inv = 0; e(i.leva(g, "fogo"), "Moderador toma tiro pelas costas"); i = novo("moderador", 0); g.r.y = CH - 200; g.r.chao = false; g.r.vy = 100; g.ctl.b = true; g.r.inv = 0; ate(func(): return i.hp < 2 or i.morre > 0, 120); print("  bunda=", g.r.bunda, " y=", g.r.y, " danos=", g.danos, " x=", i.x); e(i.hp < 2, "bundada passa pelo escudo")
	i = novo("cacto", 200); for k in 3: i.inv = 0; i.leva(g, "fogo")
	e(i.morre > 0, "Cacto cai em três golpes")
	i = novo("foca", 200); pisa(i); e(i.est == 1, "Foca para no pisão"); v = Inimigo.novo("cogumelo", i.x + 220, CH); g.inim.append(v); g.r.x = i.x - 34; g.r.y = CH; g.r.vy = 0; ate(func(): return i.est == 2, 60); e(i.est == 2 and i.dir == 1, "Foca sai chutada"); ate(func(): return v.morre > 0, 90); e(v.morre > 0, "Foca derruba outro inimigo")
	i = novo("abobora", 400); i.t = 20; g.passo(); var a: bool = i.pisa; i.t = 150; g.passo(); e(not a and i.pisa, "Abóbora só dá para pisar apagada")
	i = novo("tatu", 200); var hp := i.hp; i.leva(g, "raio"); e(i.hp == hp and g.tiros.size() == 1 and g.tiros[0].vx < 0, "Tatu devolve o tiro")
	i = novo("impressora", 300); ate(func(): return g.inim.size() > 1, 400); e(g.inim.size() > 1 and g.inim[1].est == 9, "Impressora imprime cópia"); for k in 1500: g.r.inv = 9; g.passo()
	e(g.inim.size() <= 4, "Impressora para em 3 cópias (%d)" % (g.inim.size() - 1))
	i = novo("camera", 200); g.r.dir = 1; ate(func(): return g.r.trava > 0, 400); e(g.r.trava > 0, "flash paralisa quem olha"); i = novo("camera", 200); g.r.dir = -1; e(ate(func(): return g.r.trava > 0, 400) < 0, "de costas o flash não pega")
	# ligados aos poderes
	i = novo("arbusto", 200, 0, "cabeludo"); v = Inimigo.novo("arbusto", i.x + 150, CH); g.inim.append(v); i.leva(g, "fogo"); e(i.morre > 0 and v.morre > 0, "Moita: fogo espalha para a vizinha")
	i = novo("mumia", 200); i.leva(g, "pisao"); e(i.est == 1 and i.morre == 0, "Múmia cai no pisão"); g.r.x = i.x - 700; ate(func(): return i.est == 0, 300); e(i.est == 0, "Múmia levanta"); i.inv = 0; i.leva(g, "fogo"); e(i.morre > 0, "Múmia queimada não volta")
	i = novo("iglu", 200); i.leva(g, "fogo"); e(i.morre > 0, "Caracol-Iglu derrete com um fogo"); i = novo("sorvete", 200); i.leva(g, "fogo"); e(i.morre > 0, "Sorvetão derrete com um fogo")
	i = novo("chama", 150); i.leva(g, "fogo"); i.inv = 0; i.leva(g, "soco", 3); e(i.morre == 0, "Chama ignora fogo e soco"); g.r.poder = "gelo"; g.r.dir = 1; g.r.inv = 999; ate(func(): g.ctl.c = g.q % 30 < 2; return i.morre > 0 or i.some, 400); e(i.morre > 0 or i.some, "Chama apaga com a bola de gelo")
	i = novo("fantasma", 200, -20); i.leva(g, "fogo"); i.leva(g, "capa", 2); e(i.morre == 0, "Fantasma ignora golpe comum"); i.inv = 0; i.leva(g, "raio"); e(i.morre > 0, "Fantasma cai com raio")
	i = novo("coruja", 200, -100, "ninja"); for k in 400: g.r.inv = 9; g.passo()
	e(g.tiros.is_empty() and i.est == 0, "Coruja não vê o Ninja"); g.r.poder = ""; ate(func(): return not g.tiros.is_empty(), 300); e(not g.tiros.is_empty(), "Coruja atira em quem ela vê")
	i = novo("rochedo", 200); pisa(i); e(i.morre == 0 and g.r.vy < 0, "Rochedo serve de degrau"); i.inv = 0; i.leva(g, "soco", 3); e(i.morre > 0, "Rochedo quebra no soco de pedra")
	i = novo("tornado", 60); g.r.y = CH - 6; ate(func(): g.r.x = i.x; return g.r.vy < -700, 60); e(g.r.vy < -700 and g.danos == 0, "Tornado joga para cima sem ferir"); i.inv = 0; i.leva(g, "capa", 2); e(i.morre > 0, "capa desfaz o Tornado")
	i = novo("geodo", 200, 0, "mineiro"); var mo: int = Dados.jog.moedas; i.leva(g, "soco", 3); e(i.morre > 0 and Dados.jog.moedas == mo + 5, "Geodo abre na picareta e dá 5 moedas")
	i = novo("bateria", 300); v = Inimigo.novo("cogumelo", i.x + 60, CH); g.inim.append(v); i.leva(g, "raio"); ate(func(): return i.some, 90); e(i.some and (v.morre > 0 or v.some), "Pilha sobrecarrega e explode os vizinhos")
	i = novo("aguaviva", 200, -140, "submarino", true); g.r.y = CH - 150; g.r.dir = 1; g.r.inv = 9999; ate(func(): g.r.y = i.y - 4; g.r.vy = 0; g.r.dir = 1; g.ctl.c = g.q % 30 < 2; return i.morre > 0 or i.some, 500); e(i.morre > 0 or i.some, "Água-viva estoura com a bolha")
	i = novo("elefante", 180, 0, "mini"); g.r.inv = 0; x0 = i.x; for k in 24: g.passo()
	e(i.x > x0 + 70 and not i.fere, "Elefante foge do Riky Mini (%.0f est=%d poder=%s)" % [i.x - x0, i.est, g.r.poder]); i = novo("elefante", 200); e(ate(func(): return i.est == 2, 300) >= 0, "Elefante investe nos outros")
	# golpe especial
	for p in Jogo.ESP:
		if p == "nuvem": continue
		i = novo("cogumelo", 110, 0, p); g.r.inv = 0; g.r.esp_fim = false; g.esp_usos = 0; g.sup = null; if p in ["gigante"]: g.r.forma_t = 900
		g.ctl.b = true; for k in 4: g.passo()
		g.ctl.c = true; g.passo(); g.ctl.c = false; for k in 330: g.cor = 5; g.passo(); if i.morre > 0 or i.gelo > 0 or i.some: break
		e((i.morre > 0 or i.gelo > 0 or i.some) and g.r.esp_t > 200, "especial de %s acerta e entra em recarga" % (p if p != "" else "ricky"))
	print("INIM ok=%d falhas=%d" % [ok, ruim]); get_tree().quit()
