extends Node
## fotos dos casos relatados: --caso rampa|escada|gelo
var pr; var g
func tecla(ks: Array, on: bool) -> void:
	for c in ks: var e := InputEventKey.new(); e.keycode = c; e.physical_keycode = c; e.pressed = on; Input.parse_input_event(e)
func espera(n: int) -> void: for i in n: await get_tree().physics_frame
func campo(linhas: Array) -> void: # terreno próprio, com o tema da fase aberta
	var L: int = linhas[0].length(); g.f.t = PackedByteArray(); g.f.larg = L; g.f.alt = 0; g.f.moedas.clear(); g.f.joias.clear(); g.f.bandeiras.clear(); g.f.molas.clear(); g.f.plats.clear(); g.f.jatos.clear(); g.f.peds.clear(); g.f.oc = PackedByteArray(); g.f.piscas.clear(); g.f.canhoes.clear(); g.f.rodas.clear(); g.f.saida = Vector2(1e9, 0); g.f.segredo = Vector2(1e9, 0); g.f.chave = Vector2(1e9, 0); g.f.info.erase("chefe")
	for l in linhas: g.f._linha(l)
	g.inim.clear(); g.fila.clear(); g.r.x = g.f.inicio.x; g.r.y = g.f.inicio.y; g.titulo = 0; g.aviso_t = 0; g.dica_t = 0; g.aprende = 0; g.palco.dec.clear(); g.palco.pronto = false; g.cam = g._alvo(); g.ant.clear(); g.cam_a = g.cam
func _ready() -> void:
	pr = get_parent(); g = pr.jogo; await espera(5); var caso: String = pr.arg.caso; Dados.jog.vidas = 99
	match caso:
		"rampa":
			campo(["................................................................", "................................................................", "................................................................", "................................................................", "................................................................", "................................................................", "................................................................", ".@..............................................................", "########\\...........................................############", "#########\\........................................./############", "##########\\......................................../#############", "###########\\....................###.............../##############", "############\\..................#####............./###############", "#############\\########......########/###\\#######/################", "################################################################", "################################################################"])
			await espera(20)
			for v in [["", "a"], ["capa", "b"]]:
				g.r.poder = v[0]; g.r.x = 60; g.r.y = 8 * 48; g.r.vx = 0; await espera(6); tecla([KEY_RIGHT, KEY_SHIFT], true); var l := []
				for i in 90:
					await get_tree().physics_frame; l.append("%d%s" % [int(g.r.x / 48), "" if g.r.chao else "!"])
					if i % 9 == 0: await pr.foto("/tmp/rp_%s%d.png" % [v[1], i / 9])
				tecla([KEY_RIGHT, KEY_SHIFT], false); print(" ".join(l)); await espera(50)
		"escada":
			campo(["...............H................", "...............H................", "...............H................", "...............H................", "...............H................", "...............H................", "...............H................", ".............@.H................", "################################", "################################", "################################", "################################", "################################"])
			g.r.poder = pr.arg.get("poder", "gelo"); g.r.x = 15.5 * 48; await espera(10); tecla([KEY_UP], true)
			for i in 24: await espera(3); await pr.foto("/tmp/es_%d.png" % i)
		"gelo":
			campo(["................................", "................................", "................................", "................................", "................................", "..........====..................", "................................", ".............@..................", "################################", "################################", "################################", "################################", "################################"])
			var fs := ["cogumelo", "ourico", "sapo", "abelha", "trollinho", "slime"]
			for i in fs.size():
				if Inimigo.TAB.has(fs[i]): var e := Inimigo.novo(fs[i], (17 + i * 2) * 48 - 150, 8 * 48 - (40 if fs[i] == "abelha" else 0)); e.gelo = 300 - i * 45; g.inim.append(e)
			await espera(12); await pr.foto("/tmp/ge_0.png")
		"gelo2": # congela um a um e testa bundada, pisao e cabecada
			var ar := []; for i in 10: ar.append(".".repeat(40))
			ar[8] = "...@" + ".".repeat(36); ar.append("#".repeat(40)); ar.append("#".repeat(40)); campo(ar); g.palco.dec.clear(); g.f.info.erase("marcos")
			var fs := ["lobo", "pinguim", "sapo", "ourico", "slime", "besouro"]
			for i in fs.size(): var e := Inimigo.novo(fs[i], (8 + i * 2.2) * 48, 10 * 48); e.gelo = 300 - i * 44; g.inim.append(e)
			g.r.x = 6 * 48; await espera(14); await pr.foto("/tmp/ge_1.png")
			for modo in ["pisao", "bundada", "cabeca"]:
				g.inim.clear(); var e := Inimigo.novo("slime", 12 * 48, (10 if modo != "cabeca" else 7.5) * 48); e.gelo = 290; g.inim.append(e); await espera(2)
				if modo == "cabeca": e.y = 7.5 * 48; e.voa = true
				g.r.x = 12 * 48; g.r.vx = 0; g.r.vy = 0; g.r.y = 10 * 48 if modo == "cabeca" else 5 * 48; g.r.inv = 0; await espera(3)
				if modo == "bundada": tecla([KEY_DOWN], true)
				if modo == "cabeca": tecla([KEY_SPACE], true)
				var quebrou := -1
				for i in 70:
					await get_tree().physics_frame
					if modo == "cabeca" and i % 4 == 0 and i < 40: print(int(g.r.y), " ", int(e.y), " vy", int(g.r.vy), " g", e.gelo, " m", e.morre, " ", g.estado, " x", int(g.r.x), " ex", int(e.x), " h", g.r.h, " eh", e.h, " inv", g.r.inv)
					if quebrou < 0 and (e.morre > 0 or e.some or not g.inim.has(e)): quebrou = i; await pr.foto("/tmp/ge_%s.png" % modo)
				tecla([KEY_DOWN, KEY_SPACE], false); print("GELO2 ", modo, " quebrou=", quebrou, " dano=", g.danos); await espera(30)
		"tiktreta": # as cinco formas, todos os golpes, sem trapaça do lado dele
			g.filme = true; g.titulo = 0; g.r.x = g.arena.x + 210; g.r.y = g.arena_y(); g.cam = g._alvo(); await espera(20); var c = g.chefe; print("CHEFE ", c != null, " ", c.nome if c else ""); var n := 0
			for fo in range(int(pr.arg.get("forma", "0")), 5):
				if fo > 0: c.inv = 0; c.golpe = "anda"; c.alfa = 1; c.hp = 25 - fo * 5 + 1; c.leva(g, "pisao"); await espera(110)
				var vistos := {}
				for k in 1500:
					g.r.inv = 90; g.cor = 3; await get_tree().physics_frame; vistos[c.golpe] = true
					if k in [150, 420, 700]: n += 1; await pr.foto("/tmp/tk_%d.png" % n)
				print("FORMA ", c.fa + 1, " hp ", c.hp, " y ", int(c.y - g.arena_y()), " golpes ", vistos.keys())
			c.inv = 0; c.golpe = "anda"; c.alfa = 1; c.hp = 1; c.leva(g, "pisao"); await espera(60); await pr.foto("/tmp/tk_16.png"); await espera(140); print("ESTADO ", g.estado)
		"loja": # carteira, compras, chave, porta, caverna, mundo secreto e os dois finais
			var ok := 0; var mal := 0; var e := func(c: bool, n: String) -> void: print("LOJA ", "ok    " if c else "FALHA ", n)
			Dados.nova(2, true); var j: Dictionary = Dados.jog; j.moedas = 1000; for n in range(1, 15): j.joias["1-%d" % n] = 7
			for k in ["1-1", "1-2", "1-3", "1-9", "1-14"]: j.abertas[k] = true
			pr.vai("mapa"); await espera(90); var m = pr.atual; m.no = 14; m.pos = m._p(14); m._entra(); await espera(24); e.call(not m.entrando and m.av.begins_with("Trancada"), "porta trancada não deixa entrar")
			m.no = 21; m.pos = m._p(21); m._entra(); await espera(40); e.call(m.loja != null, "loja abre"); e.call(Loja.coracoes() == 3 and Loja.joias() == 42, "3 corações e 42 joias na carteira")
			tecla([KEY_ENTER], true); tecla([KEY_ENTER], false); await espera(24); e.call(Loja.coracoes() == 4 and int(Dados.jog.moedas) == 700, "Enter compra o coração por 300"); tecla([KEY_ENTER], true); tecla([KEY_ENTER], false); await espera(24); e.call(int(Dados.jog.moedas) == 700, "não vende duas vezes")
			tecla([KEY_DOWN], true); tecla([KEY_DOWN], false); await espera(20); tecla([KEY_ENTER], true); tecla([KEY_ENTER], false); await espera(24); e.call(Loja.joias() == 8 and Dados.total_joias() == 42, "gastar joia não mexe no progresso")
			tecla([KEY_DOWN], true); tecla([KEY_DOWN], false); await espera(20); tecla([KEY_ENTER], true); tecla([KEY_ENTER], false); await espera(24); e.call(Dados.jog.chaves.has("1") and int(Dados.jog.moedas) == 580, "chave comprada")
			tecla([KEY_RIGHT], true); tecla([KEY_RIGHT], false); await espera(20); tecla([KEY_RIGHT], true); tecla([KEY_RIGHT], false); await espera(20); tecla([KEY_ENTER], true); tecla([KEY_ENTER], false); await espera(20); tecla([KEY_ENTER], true); tecla([KEY_ENTER], false); await espera(60); await pr.foto("/tmp/loja_dica.png"); e.call("1-" in m.loja.fala, "a dica fala de uma fase do mundo: " + m.loja.fala)
			tecla([KEY_ESCAPE], true); tecla([KEY_ESCAPE], false); await espera(40); e.call(m.loja == null and pr.nome == "mapa", "Esc fecha só a loja")
			m.no = 14; m.pos = m._p(14); m._entra(); await espera(24); e.call(Loja.porta_aberta(1), "a chave abre a porta"); Dados.salva(); var sv = Salvos.le(2); e.call(sv.melhorias.has("coracao1") and int(sv.gastas) == 34 and sv.portas.has("1"), "tudo fica no arquivo salvo")
			m.no = 22; m.pos = m._p(22); m._entra(); await espera(75); e.call(m.mundo == 9 and Dados.jog.abertas.has("10-1"), "a caverna cheia leva ao mundo secreto"); await pr.foto("/tmp/loja_m10.png")
			Dados.conclui("10-1", false, 0); e.call(not Dados.jog.abertas.has("10-2"), "no mundo 10 a bandeira não abre caminho"); Dados.conclui("10-1", true, 0); e.call(Dados.jog.abertas.has("10-2"), "a saída secreta abre")
			pr.vai("mapa"); await espera(80); pr.nome = "cena"; Dados.jog.abertas["2-1"] = true; Dados.jog.onde = "1-10"; pr._viagem(1); await espera(60); pr.filmezinho.fim.emit(); await espera(90); e.call(pr.nome == "mapa" and pr.atual.mundo == 1, "depois da viagem o Riky já está no mundo novo")
			pr._troca(pr._inicia.bind("10-8")); await espera(120); g = pr.jogo; e.call(g != null and g.cor == 4, "a fase começa com os 4 corações"); pr._acabou("venceu", false, 0); await espera(150); e.call(pr.filmezinho != null and pr.filmezinho.id == "final_v" and Dados.jog.verdadeiro, "vencer o TIKTRETA toca o final verdadeiro"); pr.filmezinho._fecha(); await espera(150); e.call(pr.nome == "creditos", "créditos"); pr._volta_opcoes(); await espera(150); e.call(pr.filmezinho != null and pr.filmezinho.id == "gancho", "depois dos créditos vêm os esquilos"); pr.filmezinho._fecha(); await espera(150)
			pr._troca(pr._inicia.bind("9-10")); await espera(120); pr._acabou("venceu", false, 0); await espera(150); e.call(pr.filmezinho != null and pr.filmezinho.id == "final", "vencer a Feiticeira toca o final comum"); var ce = pr.filmezinho; for k in ce.passos.size(): if ce.passos[k][0] == "titulo": ce._roda(ce.passos[k])
			await espera(40); await pr.foto("/tmp/loja_fim.png"); pr.filmezinho._fecha(); await espera(150); e.call(pr.nome == "creditos", "créditos do final comum"); pr._volta_opcoes(); await espera(120); e.call(pr.nome != "cena", "sem esquilos no final comum")
		"capa":
			var ar := []; for i in 26: ar.append(".".repeat(40))
			ar[23] = "...@" + ".".repeat(36); ar.append("#".repeat(40)); ar.append("#".repeat(40)); campo(ar); g.palco.dec.clear(); g.r.poder = "capa"; g.r.x = 480; g.r.y = 200; g.r.vx = 0; g.r.chao = false; tecla([KEY_RIGHT], true)
			for i in 6: await espera(7); await pr.foto("/tmp/cp_%d.png" % i)
	get_tree().quit()
