import re
R='src/ricky.gd'; J='src/jogo.gd'
s=open(R).read(); j=open(J).read()
def t(src,a,b,n=1):
    assert src.count(a)>=1,(a[:90]); return src.replace(a,b) if n==0 else src.replace(a,b,n)
# escada: nenhum poder sai agarrado nela
s=t(s,"	if pa: _acao()\n	elif fila_s","	if pa and not escada and borda == 0: _acao()\n	elif fila_s")
# golpe agachado mais lento
s=t(s,"const BAIXO_T := 16","const BAIXO_T := 28"); s=t(s,"	if baixo > 4: return\n	baixo = BAIXO_T; soco = 0; trava = maxi(trava, 8)","	if baixo > 6: return\n	baixo = BAIXO_T; soco = 0; trava = maxi(trava, 18)")
# ninja: mais veloz, corta parado
s=t(s,'			"eletrico": top *= 1.15\n','			"eletrico": top *= 1.12\n			"ninja": top *= 1.3\n')
s=t(s,"giro = 16; corta = 0 if chao else 8; if chao: vx = dir * maxf(absf(vx), 430.0)\n			_ev","giro = NINJA_T; corta = 0 if chao else 10\n			_ev")
s=t(s,"if corta > 0: vy = 0.0; vx = dir * 620.0","if corta > 0: vy = minf(vy, 30.0) # no ar o corte só segura a queda um instante, sem empurrar")
s=t(s,"const BAIXO_T := 28","const BAIXO_T := 28; const NINJA_T := 22")
# ninja gruda na parede
s=t(s,"""		parede = l; dir = l; vy = minf(vy, ESCORREGA)
		if fmod""","""		parede = l; dir = l; vy = minf(vy, ESCORREGA)
		if poder == "ninja": # crava a lâmina e fica: segura quase dois segundos e depois vai cedendo
			gruda += 1; pulos = 0; vy = 0.0 if gruda < 110 else minf(vy, 60.0); giro = 0
			if gruda == 1: _ev(["som", "tr_golpe"]); _ev(["poeira", px, y - 50])
			return_pulo(pp, l); return
		if fmod""")
s=t(s,"func _firme(f","func return_pulo(pp: bool, l: int) -> void: if pp: _pula_parede(l)\nvar gruda := 0; var olha := 0; var desce := 0 # ninja na parede; olhar para cima e para baixo; atravessando a plataforma fina\nfunc _firme(f")
s=t(s,"	no_chao = no_chao + 1 if chao else 0; parede = 0","	no_chao = no_chao + 1 if chao else 0; if parede == 0: gruda = 0 if chao or gruda == 0 else gruda\n	parede = 0; if chao: gruda = 0\n	if desce > 0: desce -= 1\n	olha = (clampi(olha, 0, 90) + 1 if c.b and not c.p else (clampi(olha, -90, 0) - 1 if c.u and not c.p else 0)) if chao and d == 0 and absf(vx) < 12 and not escada and not molhado and ras == 0 and soco == 0 and giro == 0 and lanca == 0 and baixo == 0 else 0")
s=t(s,"vx = -l * PAREDE_V.x; vy = -PAREDE_V.y;","gruda = 0; vx = -l * PAREDE_V.x; vy = -PAREDE_V.y;")
# descer da plataforma fina: baixo + pulo
s=t(s,"		if quer_pulo > 0 and (chao or coiote > 0): _pula()","		if pp and c.b and chao and plat == null and _so_plat(f): desce = 12; chao = false; coiote = 0; quer_pulo = 0; y += 3.0; vy = 130.0; agachado = false; h = alt_pe(); bx = true; _ev([\"som\", \"asa\"])\n		elif quer_pulo > 0 and (chao or coiote > 0): _pula()")
s=t(s,"func _pula() -> void:","## só há plataforma fina embaixo dos dois pés?\nfunc _so_plat(f: Fase) -> bool:\n	var cy := floori((y + 4) / 48); var l := minf(maxf(10.0, w * .5 - 4), w * .5 - 2); var tem := false\n	for s in [-l, 0.0, l]:\n		var c := f.em(floori((x + s) / 48), cy)\n		if c == Fase.PLAT: tem = true\n		elif Fase.duro(c) or c == Fase.ESPINHO: return false\n	return tem\nfunc _pula() -> void:")
s=t(s,"or c == Fase.PLAT or (c == Fase.ESCADA","or c == Fase.PLAT and desce == 0 or (c == Fase.ESCADA")
# espinho é sólido: fura, joga para trás e, enquanto pisca, dá para pisar em cima
s=t(s,"""					if poder in ["blindado", "gigante"] or estrela > 0: y = topo + 20; _pousa(foi); return
					esp_dano = true
""","""					y = topo + 20; esp_dano = not (poder in ["blindado", "gigante"] or estrela > 0); _pousa(foi); return
""")
s=t(s,"""			if poder in ["blindado", "gigante"] or estrela > 0: y = topo + 20; _pousa(foi); return
			esp_dano = true
""","""			y = topo + 20; esp_dano = not (poder in ["blindado", "gigante"] or estrela > 0); _pousa(foi); return
""")
s=t(s,"func _move_x(f: Fase) -> void:\n	if vx == 0: return","func _move_x(f: Fase) -> void:\n	esp_lado = 0\n	if vx == 0: return")
s=t(s,"	for r in range(a, b + 1):\n		if _du(f, cx, r):\n			x = (cx","	var ec := floori((y - 4) / 48)\n	if y - 4 > ec * 48 + 24 and f.em(cx, ec) == Fase.ESPINHO and f.em(floori(x0 / 48), ec) != Fase.ESPINHO and not na_rampa: # bateu de lado na ponta: para ali e leva o furo\n		x = (cx * 48 - w * .5 - .01) if s > 0 else ((cx + 1) * 48 + w * .5 + .01)\n		if absf(x - x0) > 16: x = x0\n		vx = 0; embalo = 0; esp_lado = 0 if poder in [\"blindado\", \"gigante\"] or estrela > 0 else int(s); return\n	for r in range(a, b + 1):\n		if _du(f, cx, r):\n			x = (cx")
s=t(s,"var esp_dano := false;","var esp_dano := false; var esp_lado := 0;")
# nado: braçada com arranque, deslize e peso; nada de velocidade constante
a=s.index("		vx = move_toward(vx, d * (215.0 if corr"); b=s.index("		if ag == Fase.CORRENTE: vx = move_toward(vx, -260")
s=s[:a]+"""		# cada braçada empurra e depois o corpo desliza; a água freia conforme a velocidade
		if braca > 0: braca -= 1
		var sobe_: bool = c.p or c.u
		if (pp or sobe_ or d != 0) and braca == 0: braca = BRACA; br_u = 1 if sobe_ or pp else 0; if sobe_ or pp: _ev(["som", "nada"])
		elif pp and braca < BRACA - 9: braca = BRACA; br_u = 1; _ev(["som", "nada"])
		var u := 1.0 - float(braca) / BRACA; var emp_ := sin(minf(u / .55, 1.0) * PI) if braca > 0 else 0.0 # força só na primeira metade da braçada
		vx += d * (190.0 + 900.0 * emp_) * (1.22 if corr else 1.0) * DT; vx *= 1.0 - (2.6 if d != 0 else 1.9) * DT
		vy += ((-1750.0 * emp_ if br_u == 1 else 0.0) + (330.0 if not c.b else 720.0)) * DT; vy *= 1.0 - (2.9 if not c.b else 3.4) * DT
"""+s[b:]
s=t(s,"vx = move_toward(vx, -260, 2600 * DT)","vx = move_toward(vx, -260, 1500 * DT)")
s=t(s,"var passo_n := 0;","const BRACA := 46; var braca := 0; var br_u := 0; var passo_n := 0;")
s=t(s,"r.agachado = agachado; r.baixo = baixo;","r.agachado = agachado; r.baixo = baixo; r.braca = braca; r.br_u = br_u; r.gruda = gruda; r.desce = desce; r.parede = parede;")
# tontura da capa mais clara
s=t(s,"tonto = 58; vx = 0","tonto = 96; vx = 0")
open(R,'w').write(s)
# ---- jogo
j=t(j,'	if r.esp_dano: machuca("espinho"); r.vy = minf(r.vy, -560)','''	if (r.esp_dano or r.esp_lado != 0) and r.inv == 0 and estado == "joga": # furou: salta para fora, para o lado de onde veio
		var la := -r.esp_lado if r.esp_lado != 0 else -r.dir; machuca("espinho"); if estado == "joga": r.vy = -470.0; r.vx = la * 250.0; r.trava = maxi(r.trava, 14); r.chao = false''')
j=t(j,'	if f.em(cx, cy) == -99','') if '	if f.em(cx, cy) == -99' in j else j
j=t(j,'"cabeca": bate(e[1], e[2], 0)','"cabeca": vem_de = 0; bate(e[1], e[2], 0)')
j=t(j,'floori(r.x / 48)]): bate(bx, by, 1)','floori(r.x / 48)]): vem_de = 1; bate(bx, by, 1); vem_de = 0')
j=t(j,'f.poe(x, y, Fase.USADA); moeda(px, py - 40); batidas','f.poe(x, y, Fase.USADA); moeda(px, py, vem_de if not f.duro_em(px, py + (48 if vem_de == 1 else -48)) else 2); batidas')
j=t(j,'npoder += 1; item(k, px, y * 48); itens[-1].merge(_queda_item(x, y)); som("item")','''npoder += 1
		if vem_de == 1 and not f.duro_em(px, py + 48): # bundada: o prêmio sai por baixo e cai até o chão
			item(k, px, (y + 1) * 48 + 40, 0.0); var yc := f.chao(px, (y + 1) * 48 + 6, 9); itens[-1].merge({"cai": 1, "x1": px, "y1": maxf((y + 1) * 48 + 40, yc - 4) if yc < INF else (y + 1) * 48.0 + 40})
		else: item(k, px, y * 48); itens[-1].merge(_queda_item(x, y))
		som("item")''')
j=t(j,'func moeda(x: float, y: float) -> void:','var vem_de := 0 # de onde veio a pancada no bloco: 0 de baixo, 1 de cima\n## bl: 0 salta do bloco para cima, 1 para baixo, 2 preso (só some), -1 moeda pega no caminho\nfunc moeda(x: float, y: float, bl := -1) -> void:')
j=t(j,'if not mudo: fx.append({"k": "moeda", "x": x, "y": y, "vx": 0.0, "vy": -170.0, "t": 0, "d": 24, "r": 1, "c": Color.WHITE})','''
	if mudo: return
	if bl < 0 or bl == 2: fx.append({"k": "moeda", "x": x, "y": y - (30 if bl == 2 else 0), "vx": 0.0, "vy": -170.0, "t": 0, "d": 24, "r": 1, "c": Color.WHITE})
	else: fx.append({"k": "moedab", "x": x, "y": y, "vx": 0.0, "vy": 0.0, "t": 0, "d": 36, "r": 1 if bl == 1 else -1, "c": Color.WHITE})''')
j=t(j,'		elif p.k == "moeda": Dados.ic','''		elif p.k == "moedab": # sobe girando, para no alto, desce um pouco e estoura em brilho
			var u := float(p.t) / 30.0; var yy: float = p.y + p.r * (34.0 + 84.0 * sin(minf(u, 1.0) * PI * .72))
			if p.t < 30: Dados.ic(self, "moeda", Vector2(p.x, yy), 34, Color.WHITE, (p.t / 2) % 8)
			else: for z in 6: var an := z * TAU / 6 + .3; var rr := 8.0 + (p.t - 30) * 4.0; draw_rect(Rect2(p.x + cos(an) * rr - 2, yy + sin(an) * rr - 2, 4, 4), Color(1, .95, .5, 1.0 - (p.t - 30) / 6.0))
		elif p.k == "moeda": Dados.ic''')
# trocar de forma não corta a super
j=t(j,'func veste(k: String, guarda := true) -> void:\n','func veste(k: String, guarda := true) -> void:\n	if sup != null and k != r.poder and k != "gigante": espera_f = k; if guarda: som("item"); diz("%s guardado até o especial acabar." % NOMES[k][0])\n	if sup != null and k != r.poder: espera_g = guarda; espera_f = k; return\n')
j=t(j,'func veste(k','var espera_f := ""; var espera_g := true # forma que espera o especial terminar\nfunc veste(k')
j=t(j,'sup.passo(self): sup = null','sup.passo(self): sup = null\n	if sup == null and espera_f != "": var ef := espera_f; espera_f = ""; if estado == "joga": veste(ef, espera_g)')
# elétrico cai na água: curto e perde a forma
j=t(j,'			"agua": efeito("fx_agua"','''			"agua" when r.poder == "eletrico" and sup == null:
				clarao = 1.0; treme = 12; som("raio"); som("agua"); som("perde"); congela_t = maxi(congela_t, 5); r.poder = ""; r.inv = maxi(r.inv, 70); r.vy = -240.0; faisca(r.x, r.y - 30, Color(1, .95, .4), 34, 420); efeito("fx_agua", r.x, r.y - 8, 1.1); brilha.append([Vector2(r.x, r.y - 30), Color(.8, .95, 1), 420.0, 1.0]); diz("Curto-circuito! Raio e água não combinam.")
				if not mudo: Morte.solta(self, "px_choque", r.x, r.y - 30, 30, 1.6)
				for i in inim: if i.morre == 0 and absf(i.x - r.x) < 260 and f.molhado(i.x, i.y - 10) != 0: i.leva(self, "raio", 3)
			"agua": efeito("fx_agua"''')
# câmera: segurar cima ou baixo espia; nunca mostra abaixo do fim do mapa
j=t(j,'	a.x = clampf(a.x, 0, maxf(0, f.larg * 48 - tela.x)); a.y = clampf(a.y, minf(0, f.alt * 48 - tela.y), f.alt * 48 - tela.y - 48); return a','''	if not lutando and absi(r.olha) > 22: a.y = r.y - 40 - tela.y * .66 + signf(r.olha) * minf(170.0, tela.y * .30)
	a.x = clampf(a.x, 0, maxf(0, f.larg * 48 - tela.x)); a.y = clampf(a.y, minf(0, f.alt * 48 - tela.y), f.alt * 48 - tela.y - 48); return a''')
# nado: desenho no ritmo da braçada
j=t(j,'nado_f += clampf(.10 + Vector2(a, r.vy).length() * .0009, .10, .52) if not sub else','nado_f = (fposmod(nado_f, 8.0) + .07 if r.braca == 0 else _braca_q()) if not sub else nado_f +')
j=t(j,"			if not sub and r.vy < -318 and nd == \"sobe\" and nd_v > -300: nado_f = 2.6 # cada braçada para cima começa com os braços no alto\n","")
j=t(j,'func _giro_n() -> float:','## quadro do nado: acompanha a braçada da física (força rápida, deslize devagar)\nfunc _braca_q() -> float: var u := 1.0 - float(r.braca) / Ricky.BRACA; return fposmod(2.0 + 8.0 * (u * 1.25 if u < .4 else .5 + (u - .4) * .8333), 8.0)\nfunc _giro_n() -> float:')
# ninja: 22 quadros
j=t(j,'var pk := 16 - r.giro; n = "ninja_p_golpe"; i = [0, 0, 1, 1, 2, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 6, 6][clampi(pk, 0, 16)] if _nova("golpe") == "" else [1, 2, 3, 4, 5, 5, 5, 5, 5, 5, 5, 6, 6, 6, 6, 7, 7][clampi(pk, 0, 16)]','var pk := Ricky.NINJA_T - r.giro; n = "ninja_p_golpe"; i = [0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 5, 5, 5, 6, 6, 6, 6, 7, 7, 7, 7, 7][clampi(pk, 0, 22)]')
j=t(j,'i = (0 if r.baixo > 14 or r.baixo < 6 else 1) if n.ends_with("desliza")','i = (0 if r.baixo > 25 or r.baixo < 8 else 1) if n.ends_with("desliza")')
j=t(j,'"t": 0, "d": 11, "r": 46.0 * al, "dr": r.dir','"t": 0, "d": 19, "r": 46.0 * al, "dr": r.dir')
# cabeludo em chamas no segundo pulo: usa a pose de fogo
j=t(j,'	var n: String = "r13_" + ("ricky" if r.poder == ""','	if sup != null and sup.p == "cabeludo": var tk: String = {"salto2": "pula", "bunda": "cai", "parede": "cai", "agacha": "parado", "desliza": "corre", "lanca": "parado", "golpe": "parado", "transf": "parado", "festa": "parado", "pousa": "parado", "sobe_n": "pula", "nada": "corre", "desce_n": "cai"}.get(a, ""); if tk != "" and Dados.meta.has("r13_tocha_" + tk): return "r13_tocha_" + tk\n	var n: String = "r13_" + ("ricky" if r.poder == ""')
open(J,'w').write(j)
import json
p='arte/sprites.json'; d=json.load(open(p)); d['capa_impulso']['k']=0.98; json.dump(d,open(p,'w'),separators=(',',':'),ensure_ascii=False)
