class_name Ricky extends RefCounted
## Física do Ricky: aceleração progressiva, inércia, salto variável, rampas, escada, voo de capa.
## Referência de sensação: plataforma 16-bit, na proporção de 1 bloco = 48 unidades. Tudo ajustável aqui.
const ANDA := 195.0; const CORRE := 350.0; const DISPARA := 455.0
const ACEL := 1000.0; const ACEL_AR := 900.0; const FREIA := 2300.0; const ATRITO := 880.0
const G_SEGURA := 1780.0; const G_SOLTA := 3500.0; const QUEDA := 660.0
const PULO := 768.0; const PULO_VEL := .19; const EMBALO := 68   # quadros correndo até disparar
const DT := 1.0 / 60.0
## movimentos especiais: segundo salto seguido (mais alto), bundada, pulo na parede e beirada
const SALTO2 := 1.16; const GIRO := 24; const JANELA := 9; const BUNDADA := 900.0; const PAREDE_V := Vector2(330, 700); const ESCORREGA := 150.0
enum Voo { NADA, SUBINDO, PLANANDO, MERGULHO, PUXADA }
var x := 0.0; var y := 0.0; var vx := 0.0; var vy := 0.0; var w := 28.0; var h := 76.0
var dir := 1; var chao := false; var na_rampa := false; var plat = null; var coiote := 0; var quer_pulo := 0
var agachado := false; var escada := false; var embalo := 0; var voo := 0; var voo_t := 0; var pulos := 0
var poder := ""; var estrela := 0; var inv := 0; var giro := 0; var voltas := 0; var tonto := 0; var lanca := 0; var soco := 0; var desliza := false; var derrapa := 0; var passos := 0.0; var impulso := 0
var ar := 1500; var molhado := false; var forma_t := 0; var antes := ""; var racha := false; var corta := 0; var ap := false; var aa := false; var anim := 0.0; var morto := 0; var bunda := 0; var bunda_ok := 0; var afunda := 0.0; var calor := 0.0; var solo := 0; # solo: chão especial do mundo sob o pé
var borda := 0; var borda_l := 0; var parede := 0; var trava := 0; var seq := 0; var no_chao := 99; var salto_n := 0; var bx := false; var amassa_ := 0; var solta_ := 0; var eventos := []; var sim := false; var esp_dano := false; var esp_lado := 0; var empurra := 0.0
var jorro := INF; var jat_p := 0; var pesado := 0; var grude := 0; var leve := 0; var congel := 0; var lancado := 0; var molha := 0; var chama := 0; var chama_w := 5; var ctl_d := 0; var mortal := false # efeitos das nascentes (ver nascente.gd)

func copia() -> Ricky:
	var r := Ricky.new(); r.x = x; r.y = y; r.vx = vx; r.vy = vy; r.h = h; r.dir = dir; r.chao = chao; r.na_rampa = na_rampa; r.plat = plat; r.coiote = coiote; r.quer_pulo = quer_pulo
	r.agachado = agachado; r.baixo = baixo; r.braca = braca; r.br_u = br_u; r.gruda = gruda; r.desce = desce; r.parede = parede; r.ae = ae; r.impulso = impulso; r.escada = escada; r.embalo = embalo; r.voo = voo; r.voo_t = voo_t; r.pulos = pulos; r.poder = poder; r.estrela = estrela; r.inv = inv; r.ap = ap; r.aa = aa; r.w = w; r.ven = ven; r.ven_t = ven_t; r.ven_p = ven_p; r.molhado = molhado; r.ar = ar; r.bunda = bunda; r.borda = borda; r.borda_l = borda_l; r.trava = trava; r.seq = seq; r.no_chao = no_chao; r.nuv = nuv; r.triplo = triplo; r.pouso = pouso; r.rasteira = rasteira; r.tri = tri; r.ras = ras; r.ras_c = ras_c; r.pesado = pesado; r.grude = grude; r.leve = leve; r.sim = true; return r
func alt_pe() -> float: return 92.0 if poder == "gigante" else (30.0 if poder == "mini" else 76.0)
func alt_ag() -> float: return 60.0 if poder == "gigante" else (22.0 if poder == "mini" else 36.0)
func habil() -> Array: return Fase.regras.get("habilidades", {}).get(poder, []) if not Fase.regras.is_empty() else []
## parede para este corpo: a fresta deixa passar só o Mini (ou quem já está dentro dela)
func pode_ras() -> bool: return rasteira and chao and ras == 0 and ras_c == 0 and absf(vx) > 150 and not na_rampa and not molhado
func _du(f: Fase, cx: int, cy: int) -> bool:
	var c := f.em(cx, cy)
	if c == Fase.FRESTA: return poder != "mini" and f.em(floori(x / 48), floori((y - 10) / 48)) != Fase.FRESTA
	return Fase.duro(c)
func _ev(a: Array) -> void:
	if not sim: eventos.append(a)

## c: {d:-1..1, p:pular, c:correr/ação, b:baixo, u:cima}
var treno := false; const TRENO := 405.0 # no trenó ele só escolhe a hora de pular: o gelo leva
func passo(c: Dictionary, f: Fase) -> void:
	if treno: c = {"d": 1, "p": c.p, "c": false, "b": false, "u": false, "r": false}; dir = 1; agachado = false; ras = 0; giro = 0; soco = 0; bunda = 0; borda = 0; escada = false; tonto = 0
	var d: int = c.d; var pp: bool = c.p and not ap; var pa: bool = c.c and not aa; var pe: bool = c.get("e", false) and not ae; ae = c.get("e", false); ap = c.p; aa = c.c; corr = c.c or c.get("r", false)
	if inv > 0: inv -= 1
	ctl_d = d; if pesado > 0: pesado -= 1
	if grude > 0: grude -= 1
	if leve > 0: leve -= 1
	if molha > 0: molha -= 1
	if chama > 0: chama -= 1
	if estrela > 0: estrela -= 1
	if giro > 0: giro -= 1
	if tonto > 0: tonto -= 1; d = 0; pp = false; pa = false; if not chao or molhado: tonto = 0
	# capa: um toque dá uma volta de 360 graus. Segurando parado, são três voltas seguidas e ele fica tonto. Quem segura para correr não gira de novo
	if poder == "capa" and voltas > 0 and giro == 0:
		if c.c and d == 0 and chao and voltas < 3: voltas += 1; giro = GIRO; _ev(["som", "asa"])
		else:
			if voltas == 3 and chao: tonto = 96; vx = 0; _ev(["tonto"])
			voltas = 0
	if lanca > 0: lanca -= 1
	if poder == "mineiro": var cv := f.em(floori(x / 48), floori((y + 8) / 48)); cavavel = cv in [Fase.TERRA, Fase.RACHADA]
	if esp_t > 0 and not esp_fim: esp_t = maxi(0, esp_t - (2 if Loja.tem("grito") and not sim else 1))
	if esp_a > 0: esp_a -= 1
	if soco > 0: soco -= 1
	if sobe_b > 0: sobe_b -= 1
	if socos_t > 0: socos_t -= 1
	elif soco == 0: socos = 0
	if derrapa > 0: derrapa -= 1
	if corta > 0: corta -= 1
	w = 44.0 if poder == "gigante" else (18.0 if poder == "mini" else 28.0)
	if forma_t > 0:
		forma_t -= 1
		if forma_t == 0: _ev(["volta"])
	if poder == "rickanjo": _anjo(c, d, f); return
	if trava > 0: trava -= 1; d = 0
	if bunda_ok > 0: bunda_ok -= 1
	if solta_ > 0: solta_ -= 1
	no_chao = no_chao + 1 if chao else 0; if parede == 0: gruda = 0 if chao or gruda == 0 else gruda
	parede = 0; if chao: gruda = 0
	if desce > 0: desce -= 1
	olha = (clampi(olha, 0, 90) + 1 if c.b and not c.p else (clampi(olha, -90, 0) - 1 if c.u and not c.p else 0)) if chao and d == 0 and absf(vx) < 12 and not escada and not molhado and ras == 0 and soco == 0 and giro == 0 and lanca == 0 and baixo == 0 else 0
	if giro_t > 0: giro_t -= 1
	else: mortal = false
	if ras > 0: ras -= 1; if ras % 4 == 0 and chao: _ev(["poeira", x - dir * 20, y])
	if ras_c > 0: ras_c -= 1
	var qs: bool = c.get("s", false); var ss := qs and not sx; sx = qs # botão de rasteira do celular
	if (c.b and not bx or ss) and chao and rasteira and ras == 0 and ras_c == 0 and absf(vx) > 150 and not na_rampa and not molhado: ras = 30; ras_c = 48; _ev(["som", "tr_desliza"])
	if chao and (plat == null or plat.get("k", "") != "N") or molhado or borda > 0 or escada: nuv = true # nuvem nova só depois de pisar em lugar de verdade
	if borda > 0:
		_pendura(c, pp, f); return
	if chao and no_chao > JANELA: seq = 0
	quer_pulo = 7 if pp else maxi(0, quer_pulo - 1); coiote = 6 if chao else maxi(0, coiote - 1)
	if baixo > 0: baixo = baixo - 1 if chao else 0
	if pe: _golpe_especial()
	if pa and not escada and borda == 0: _acao()
	elif fila_s and soco <= 5: _soca()
	# água
	var ag := f.molhado(x, y - alt_pe() * .5)
	if ag != 0:
		_nada(c, d, pp, f, ag); return
	if molhado:
		molhado = false; bunda = 0
		if vy < 0: vy = -PULO * .82 if c.p else -420.0
	ar = mini(ar + 12, 1500)
	# escada
	var mt := f.em(floori(x / 48), floori((y - 20) / 48))
	if escada:
		if mt != Fase.ESCADA and f.em(floori(x / 48), floori((y + 2) / 48)) != Fase.ESCADA: escada = false
		elif pp: escada = false; vy = -PULO * .8; _ev(["som", "pula"])
		else:
			var s := (1 if c.b else 0) - (1 if c.u else 0); vx = d * 110.0; vy = s * 170.0; anim += absf(vy) * .0016 + absf(vx) * .001; h = alt_pe(); voo = 0
			_move_x(f); y += vy * DT
			if s > 0 and f.duro_em(x, y): y = floorf(y / 48) * 48; escada = false; chao = true
			if s < 0 and f.duro_em(x, y - h): y -= vy * DT
			return
	elif (c.u and mt == Fase.ESCADA and giro == 0) or (c.b and f.em(floori(x / 48), floori((y + 4) / 48)) == Fase.ESCADA and not f.duro_em(x, y + 4) and chao):
		escada = true; x = (floorf(x / 48) + .5) * 48; vx = 0; voo = 0; chao = false; plat = null; embalo = 0
		if c.b: y += 6
		return
	# bundada: no ar, para baixo. Para um instante, cai reto e forte
	if bunda == 0 and not chao and voo == 0 and coiote == 0 and c.b and not bx and vy > -520 and not no_vento(f) and not f.duro_em(x, y + 40): bunda = 1; vx = 0; agachado = false; h = alt_pe(); embalo = 0; seq = 0; _ev(["som", "asa"])
	bx = c.b
	if bunda > 1 and (vy < -45 or no_vento(f)): bunda = 0 # mola, sopro ou dano jogou para cima
	if bunda > 0:
		bunda += 1; h = alt_pe(); w = minf(w, 28.0) if poder != "gigante" else w
		if c.u or (c.d != 0 and pp): bunda = 0
		else:
			vx = 0; vy = -40.0 if bunda < 12 else BUNDADA; _move_y(f)
			if chao: bunda = 0; bunda_ok = 14; amassa_ = 10; trava = 7; _ev(["bundada"])
			return
	# agachar e deslizar
	var al := alt_pe() - 4; var lt := maxf(10.0, w * .5 - 4); var teto := f.duro_em(x - lt, y - al) or f.duro_em(x + lt, y - al)
	if chao: agachado = c.b or teto # ficou grande embaixo de teto baixo: abaixa sozinho
	elif agachado and not c.b and not teto: agachado = false
	h = alt_ag() if agachado else alt_pe()
	desliza = agachado and (na_rampa or ras > 0) and chao
	if ras > 0 and chao: agachado = true; h = alt_ag(); vx = dir * (300.0 + ras * 11.0)
	_solo(f)
	# horizontal
	var piso := f.em(floori(x / 48), floori((y + 4) / 48)); var liso: bool = (f.gelo or solo == 3 or solo == 7) and chao and poder != "gelo" and plat == null; var polido: bool = liso and (solo == 3 or solo == 7)
	if impulso > 0: impulso -= 1; if impulso > 8 and impulso % 3 == 0: _ev(["rastro"])
	if chao: impulso = 0
	if pp and poder == "capa" and not chao and coiote == 0 and pulos < 1 and voo != Voo.SUBINDO: pulos += 1; impulso = 28; vy = -PULO * 1.12; voo = 0; giro = 0; quer_pulo = 0; _ev(["som", "voo"]); _ev(["impulso"])
	if voo >= Voo.PLANANDO: _voa(d, c, f)
	else:
		var top := (DISPARA if embalo >= EMBALO else CORRE) if corr else ANDA
		match poder:
			"blindado": top *= .9
			"eletrico": top *= 1.12
			"ninja": top *= 1.3
			"gigante": top *= .82
		if estrela > 0: top *= 1.1
		if pesado > 0: top *= .52
		if grude > 0: top *= .78
		var gatinha: bool = agachado and chao and teto and not desliza # embaixo de teto baixo ele engatinha para fora, nunca fica preso
		if gatinha: top = 100.0
		if chao and SOLO_V.has(solo): top *= SOLO_V[solo] - (.35 * afunda if solo == 2 else 0.0)
		if treno: vx = move_toward(vx, TRENO * (1.14 if na_rampa else 1.0), (1500.0 if vx < TRENO else 500.0) * DT)
		elif ras > 0: pass
		elif desliza:
			var s := -1.0 if f.rampa(x, y - 1) < INF and f.em(floori(x / 48), floori((y - 1) / 48)) == Fase.RAMPA_D or f.em(floori(x / 48), floori((y + 2) / 48)) == Fase.RAMPA_D else 1.0
			vx = clampf(vx + s * 1500 * DT, -560, 560)
		elif d != 0 and (gatinha or not (agachado and chao)):
			if chao and dir != d and absf(vx) > 120: derrapa = 9
			dir = d
			if chao and absf(vx) < 24: vx = d * 24.0
			var a := (ACEL if chao else ACEL_AR) * (1.5 if poder == "ninja" or poder == "eletrico" else 1.0)
			if vx * d < 0: a = FREIA if chao else FREIA * .7
			if liso: a *= .3 if polido else .42
			if vx * d > top: vx = move_toward(vx, d * top, ATRITO * .6 * DT)
			else: vx = move_toward(vx, d * top, a * DT)
			if vx * d < -120 and chao: _ev(["poeira", x, y])
		elif chao: vx = move_toward(vx, 0, (ATRITO * (.7 if agachado else 1.0) * ((.1 if polido else .28) if liso else 1.0)) * DT)
		if chao and corr and absf(vx) > CORRE * .88 and vx * d > 0: embalo = mini(embalo + 1, EMBALO + 12)
		elif chao or absf(vx) < ANDA: embalo = maxi(0, embalo - 2)
		# salto
		if pp and c.b and chao and plat == null and _so_plat(f): desce = 12; chao = false; coiote = 0; quer_pulo = 0; y += 3.0; vy = 130.0; agachado = false; h = alt_pe(); bx = true; _ev(["som", "asa"])
		elif quer_pulo > 0 and (chao or coiote > 0): _pula()
		elif pp and poder == "ninja" and pulos < 1 and not chao and not (d != 0 and vy > -300 and _firme(f, floori((x + d * (w * .5 + 4)) / 48), floori((y - h * .55) / 48))): pulos += 1; vy = -PULO * .90; salto_n = 2; _ev(["som", "asa"]); _ev(["salto2"])
		elif pp and poder == "nuvem" and nuv and not chao: nuv = false; pulos += 1; vy = -PULO * .90; salto_n = 2; _ev(["nuvem"]); _ev(["som", "asa"]); _ev(["salto2"])
		elif pp and triplo and tri < 1 and not chao and coiote == 0 and poder != "capa" and bunda == 0: tri += 1; vy = -PULO * .96; giro_t = 24; _ev(["som", "voo"]); _ev(["salto2"]) # terceiro pulo, comprado na loja
		if voo == Voo.SUBINDO:
			voo_t -= 1; vy = -540.0
			if voo_t <= 0 or not c.p: voo = Voo.PLANANDO; vy = -260
		else:
			vy += (G_SEGURA if c.p else G_SOLTA) * DT * f.grav * (.42 if leve > 0 else 1.0)
			var q := QUEDA * (.62 if poder == "mini" else 1.0) * (.55 if leve > 0 else 1.0)
			if corta > 0: vy = minf(vy, 30.0) # no ar o corte só segura a queda um instante, sem empurrar
			if c.p and vy > 0 and not pp:
				if poder == "capa": q = 170.0
				elif poder == "nuvem": q = 120.0
				elif pouso and poder != "gigante": q = 250.0
			vy = minf(vy, q)
			if poder == "ninja" and gruda > 0 and gruda < 110 and d == dir and vy > 0 and _firme(f, floori((x + d * (w * .5 + 4)) / 48), floori((y - h * .55) / 48)): vy = .01 # preso pela lâmina: o peso não puxa
	_vento(c, d, pp, f)
	if jorro < INF: # a coluna d'água carrega o peso e leva até o alto
		vy = lerpf(vy - (G_SEGURA if c.p else G_SOLTA) * DT * f.grav, jorro, .34); ven = maxf(ven, .6); coiote = 0; chao = false; plat = null; embalo = 0; jorro = INF
	if lancado > 0: lancado = lancado - 1 if not f.duro_em(x, y - h - 8) else 0; vy = -900.0; ven = .6; if lancado % 3 == 0: _ev(["rastro"])
	var emp := empurra; empurra = 0.0
	if chao and piso == Fase.ESTEIRA_D and solo >= 8: emp += 105.0 if solo != 10 else 165.0
	elif chao and piso == Fase.ESTEIRA_E and solo >= 8: emp -= 105.0 if solo != 10 else 165.0
	if emp != 0: vx += emp; _move_x(f); vx = 0.0 if vx == 0 else vx - emp
	else: _move_x(f)
	_move_y(f)
	if chao: passos += absf(vx) * DT
	elif voo == 0 and not escada and not treno and poder != "gigante" and corta == 0: _agarra(c, pp, f)

## no ar, encostado numa parede: agarra a beirada, escorrega devagar ou pula para o outro lado
func _agarra(c: Dictionary, pp: bool, f: Fase) -> void:
	var l: int = c.d; var solto := l == 0
	if solto: l = dir # sem segurar o direcional ele também se agarra, se estiver rente e de frente para a quina
	var px := x + l * (w * .5 + 4); var cx := floori(px / 48); var ym := floori((y - h * .55) / 48)
	# beirada: bloco firme com espaço livre em cima, mãos na altura da quina
	if vy > -60 and not c.b and solta_ == 0:
		var cy := floori((y - h + 10) / 48)
		for k in [cy, cy + 1]:
			var topo: float = k * 48.0
			if Fase.duro(f.em(cx, k)) and f.em(cx, k - 1) == 0 and f.em(cx, k - 2) == 0 and f.em(floori(x / 48), k - 1) == 0 and (y - h) - topo < 16.0 and (y - h) - topo > -20.0 and not f.duro_em(x, y + 26) and not f.duro_em(x, topo + 8) and not f.duro_em(x, topo + h * .5) and not f.duro_em(x, topo + h - 8):
				borda = 1; impulso = 0; voo = 0; giro = 0; bunda = 0; giro_t = 0; borda_l = l; dir = l; y = topo + h - 2.0; vx = 0; vy = 0; embalo = 0; seq = 0; _ev(["som", "pousa"]); _ev(["poeira", px, topo + 6]); return
	if solto or not _firme(f, cx, ym) or chao: return
	if vy > 0:
		parede = l; dir = l; vy = minf(vy, ESCORREGA)
		if poder == "ninja": # crava a lâmina e fica: segura quase dois segundos e depois vai cedendo
			gruda += 1; pulos = 0; vy = 0.0 if gruda < 110 else minf(vy, 60.0); giro = 0
			if gruda == 1: _ev(["som", "tr_golpe"]); _ev(["poeira", px, y - 50])
			return_pulo(pp, l); return
		if fmod(y, 26) < 3: _ev(["poeira", px, y - 6])
	if pp and vy > -300: _pula_parede(l)
func return_pulo(pp: bool, l: int) -> void: if pp: _pula_parede(l)
var gruda := 0; var olha := 0; var desce := 0 # ninja na parede; olhar para cima e para baixo; atravessando a plataforma fina
func _firme(f: Fase, cx: int, cy: int) -> bool: return f.em(cx, cy) == Fase.SOLIDO
func _pula_parede(l: int) -> void:
	gruda = 0; vx = -l * PAREDE_V.x; vy = -PAREDE_V.y; dir = -l; trava = 9; quer_pulo = 0; borda = 0; parede = 0; pulos = 0; salto_n = 1; solta_ = 12; _ev(["som", "pula"]); _ev(["poeira", x + l * 14, y - 30])
## pendurado: pular ou cima sobe, para trás com pulo salta da parede, baixo solta
func _pendura(c: Dictionary, pp: bool, f: Fase) -> void:
	borda += 1; vx = 0; vy = 0; chao = false; h = alt_pe(); quer_pulo = 0
	if not Fase.duro(f.em(floori((x + borda_l * (w * .5 + 8)) / 48), floori((y - h + 12) / 48))): borda = 0; return
	if borda < 8: return
	if c.d == -borda_l and pp: _pula_parede(borda_l)
	elif pp or c.u:
		borda = 0; solta_ = 14; vy = -640.0; vx = borda_l * 70.0; salto_n = 0; sobe_b = 13; _ev(["som", "pula"])
	elif c.b or c.d == -borda_l and borda > 14: borda = 0; solta_ = 20; vy = 60.0

## nado: todo mundo nada; o Submarino tem controle total, fôlego longo e vence a corrente
func _nada(c: Dictionary, d: int, pp: bool, f: Fase, ag: int) -> void:
	var s := poder == "submarino"
	if not molhado: molhado = true; vy *= .35; _ev(["agua"])
	voo = 0; escada = false; agachado = false; h = alt_pe() if poder == "mini" else 44.0; w = minf(w, 30.0); ar = mini(1500, ar + 3) if s else ar - (1 if pulmao == 1 or passo_n % pulmao == 0 else 0); passo_n += 1
	if d != 0: dir = d
	if s:
		var v := 370.0 if corr else 270.0; var a := (1 if c.b else 0) - (1 if c.u or c.p else 0); vx = move_toward(vx, d * v, (1250 if d != 0 else 700) * DT); vy = move_toward(vy, a * v * .8 + (0.0 if a != 0 else 14.0), (1250 if a != 0 else 800) * DT)
	else:
		# cada braçada empurra e depois o corpo desliza; a água freia conforme a velocidade
		if braca > 0: braca -= 1
		var sobe_: bool = c.p or c.u
		if (pp or sobe_ or d != 0) and braca == 0:
			braca = BRACA; br_u = 1 if sobe_ or pp else 0
			if sobe_ or pp: _ev(["som", "nada"])
		elif pp and braca < BRACA - 9: braca = BRACA; br_u = 1; _ev(["som", "nada"])
		var u := 1.0 - float(braca) / BRACA; var emp_ := sin(minf(u / .55, 1.0) * PI) if braca > 0 else 0.0 # força só na primeira metade da braçada
		vx += d * (165.0 + 780.0 * emp_) * (1.22 if corr else 1.0) * DT; vx *= 1.0 - (2.6 if d != 0 else 1.9) * DT
		vy += ((-2200.0 * emp_ if br_u == 1 else 0.0) + (260.0 if not c.b else 700.0)) * DT; vy *= 1.0 - (2.9 if not c.b else 3.4) * DT
		if ag == Fase.CORRENTE: vx = move_toward(vx, -260, 1500 * DT)
	_move_x(f); _move_y(f); anim += .02 + absf(vx) * .0002; embalo = 0; impulso = 0; if chao: passos += absf(vx) * DT
	if ar <= 0: ar = 240; _ev(["sufoca"])

## coluna de vento: pega o corpo com maciez, mais forte no miolo que na borda; perto do topo perde força e ele flutua ali.
## segurar o pulo sobe mais rápido, apertar o pulo salta para fora, baixo desce devagar e, sem comando, o corpo volta para o meio
var ven := 0.0; var ven_t := 0; var ven_p := 0
func _lv(f: Fase) -> int: # linha do vento que pega este corpo; o Nuvem é leve e ainda sente o sopro bem acima do topo
	var cx := floori(x / 48)
	for k in ([-20, 16] if poder != "nuvem" else [-20, 16, 64, 112, 160, 200]):
		var cy := floori((y + k) / 48); if f.em(cx, cy) == Fase.SOBE: return cy
		if k > 16 and Fase.duro(f.em(cx, cy)): return -1
	return -1
func no_vento(f: Fase) -> bool: return _lv(f) >= 0
func _vento(c: Dictionary, d: int, pp: bool, f: Fase) -> void:
	if ven_p > 0: ven_p -= 1
	if ven_p > 0 or not no_vento(f): ven = maxf(0.0, ven - .10); return
	var cx := floori(x / 48); var cy := _lv(f); var leve := poder == "nuvem"
	while f.em(cx, cy - 1) == Fase.SOBE: cy -= 1
	var e := cx; var r := cx
	while f.em(e - 1, cy) == Fase.SOBE: e -= 1
	while f.em(r + 1, cy) == Fase.SOBE: r += 1
	if chao and c.d == 0 and not pp and not c.p and not c.u: return # de pé no chão ele só vai se quiser
	var alt := y - cy * 48.0 + (150.0 if leve else 0.0); var meio := (e + r + 1) * 24.0; var borda_ := clampf(minf(x - e * 48.0, (r + 1) * 48.0 - x) / 26.0, .45, 1.0)
	ven = minf(1.0, ven + .14); ven_t += 1; coiote = 0; voo = 0; pulos = 0; tri = 0
	if pp and not chao and ven > .5: vy = minf(vy, -PULO * .95); ven_p = 12; ven = .3; _ev(["som", "pula"]); return
	var alvo := 130.0 if c.b else -(580.0 if c.p else 450.0) * (1.3 if leve else 1.0) * clampf((alt + 18.0) / 130.0, 0.0, 1.0)
	if alt < 60 and not c.b: alvo += sin(ven_t * .085) * 34.0
	vy -= (G_SEGURA if c.p else G_SOLTA) * DT * f.grav * ven; vy = lerpf(vy, alvo, .15 * ven * borda_) # o vento carrega o peso; a velocidade chega aos poucos
	if d == 0: vx = move_toward(vx, clampf((meio - x) * 2.2, -80.0, 80.0), 620.0 * DT)
	else: vx *= .988

## chão natural de cada mundo: 1 lama, 2 areia movediça, 3 gelo, 4 teia, 5 crosta de lava, 6 nuvem, 7 cristal polido, 8 esteira, 9 tapete vivo, 10 pista de energia
const SOLO_V := {1: .68, 2: .74, 4: .55, 7: 1.22}; const SOLO_P := {1: .94, 2: 1.0, 4: .86, 6: 1.2}
func _solo(f: Fase) -> void:
	var c := f.em(floori(x / 48), floori((y + 4) / 48)); var antes_ := solo
	if chao and plat == null and c != Fase.ESTEIRA_D and c != Fase.ESTEIRA_E: c = f.em(floori((x + dir * w * .4) / 48), floori((y + 4) / 48))
	solo = f.mundo if chao and plat == null and c in [Fase.ESTEIRA_D, Fase.ESTEIRA_E] else 0
	if solo != 0 and solo != antes_: _ev(["pisa_solo", solo])
	if solo == 2 and estrela == 0 and poder != "mini":
		afunda += 1.0 / (125.0 if absf(vx) > 60 else 95.0) * (1.4 if poder in ["gigante", "blindado"] else 1.0)
		if afunda >= 1.0: afunda = .3; _ev(["engole"])
	else: afunda = maxf(0.0, afunda - (.05 if chao else .012))
	if solo == 5 and estrela == 0 and not poder in ["blindado", "gelo"]:
		calor += 1.0 / 85.0
		if calor >= 1.0: calor = .25; _ev(["queima_pe"])
	else: calor = maxf(0.0, calor - (.03 if chao else .008))
## só há plataforma fina embaixo dos dois pés?
func _so_plat(f: Fase) -> bool:
	var cy := floori((y + 4) / 48); var l := minf(maxf(10.0, w * .5 - 4), w * .5 - 2); var tem := false
	for s in [-l, 0.0, l]:
		var c := f.em(floori((x + s) / 48), cy)
		if c == Fase.PLAT: tem = true
		elif Fase.duro(c) or c == Fase.ESPINHO: return false
	return tem
func _pula() -> void:
	var alto := seq == 1 and no_chao <= JANELA and not agachado; seq = 0 if alto else 1; salto_n = 2 if alto else 0
	vy = -(PULO + absf(vx) * PULO_VEL) * (SALTO2 if alto else 1.0); quer_pulo = 0; if alto: _ev(["salto2"])
	if pesado > 0: vy *= .90
	if grude > 0: vy *= .62; _ev(["som", "ch_murcha"])
	if SOLO_P.has(solo): vy *= SOLO_P[solo] - (.22 * afunda if solo == 2 else 0.0); _ev(["solo", solo])
	if solo == 2: afunda = maxf(0.0, afunda - .5) # cada pulo solta um pouco o pé
	coiote = 0; chao = false; pulos = 0; na_rampa = false; solo = 0
	if plat != null: vx += plat.vx * 60.0; plat = null
	if poder == "capa" and embalo >= EMBALO: voo = Voo.SUBINDO; voo_t = 50; _ev(["som", "voo"])
	else: _ev(["som", "pula"])

## Rickanjo: voo livre. Pular ou cima sobe, baixo desce, solto ele plana. Segurar ação atira penas.
func _anjo(c: Dictionary, d: int, f: Fase) -> void:
	h = 76.0; voo = 0; escada = false; agachado = false; plat = null; embalo = 0
	if d != 0: dir = d
	vx = move_toward(vx, d * (430.0 if corr else 370.0), (1900.0 if d != 0 else 1100.0) * DT)
	var s := -1 if c.p or c.u else (1 if c.b else 0); vy = move_toward(vy, [-350.0, 60.0, 400.0][s + 1], 1900.0 * DT)
	if c.c and lanca == 0: lanca = 11; _ev(["fogo", poder])
	_move_x(f); _move_y(f); if chao: passos += absf(vx) * DT

## voo com capa: para frente mergulha, para trás puxa e troca velocidade por altura
func _voa(d: int, c: Dictionary, _f: Fase) -> void:
	var fr := d * dir; var v := absf(vx); voo_t += 1
	if fr > 0:
		if voo != Voo.MERGULHO: voo = Voo.MERGULHO; voo_t = 0
		vy = move_toward(vy, 560, 1150 * DT); v = move_toward(v, 540, 520 * DT)
	elif fr < 0:
		if voo == Voo.MERGULHO and vy > 190: vy = -clampf(vy * 1.05, 0, 560); voo = Voo.PUXADA; voo_t = 0; _ev(["som", "asa"])
		elif voo == Voo.PUXADA: vy = move_toward(vy, 90, 760 * DT); v = move_toward(v, 250, 200 * DT)
		else: vy = move_toward(vy, 105, 900 * DT); v = move_toward(v, 200, 260 * DT)
		if voo == Voo.PUXADA and vy > 60: voo = Voo.PLANANDO
	else:
		if voo != Voo.PLANANDO and vy > 0: voo = Voo.PLANANDO
		vy = move_toward(vy, 135, (900 if vy < 0 else 1500) * DT); v = move_toward(v, 330, 120 * DT)
	vx = dir * v
	if c.b or v < 90: voo = 0

## golpe especial de cada forma: baixo + ação, com os pés no chão; recarrega em 1 minuto e só pode ser usado duas vezes por fase
var triplo := false; var rasteira := false; var sx := false; var tri := 0; var giro_t := 0; var ras := 0; var ras_c := 0; var pouso := false; var pulmao := 1; # melhorias da loja
const BRACA := 46; var braca := 0; var br_u := 0; var passo_n := 0; var nuv := true; var corr := false # correndo: botão de ação segurado ou direcional de toque empurrado até a borda
var esp_t := 0; var esp_a := 0; var esp_fim := false; var cavavel := false # esp_fim: já usou os dois desta fase; cavavel: o mineiro está em cima de terra que ele cava
var sobe_b := 0; var socos := 0; var socos_t := 0; var fila_s := false # sequência do Ricky normal: direita, esquerda e gancho de direita
const DUR_S := [0, 13, 13, 22]
func _soca() -> void:
	if soco > 6: fila_s = true; return # apertou cedo: o próximo golpe sai logo depois
	fila_s = false; socos = socos % 3 + 1; soco = DUR_S[socos]; socos_t = soco + 20
	if chao and absf(vx) < 110: vx = dir * [0, 90.0, 90.0, 150.0][socos]; trava = maxi(trava, soco - 5) # correndo, soca sem perder o embalo
	_ev(["socos", socos])
var ae := false
## o especial tem botão próprio (ombro direito no controle, V no teclado, botão no celular); só sai com o pé no chão
func _golpe_especial() -> void:
	if chao and not escada and esp_t == 0 and not esp_fim and poder != "rickanjo": esp_t = Super.RECARGA; esp_a = 30; vx = 0; trava = maxi(trava, 12); _ev(["especial", poder])
var baixo := 0 # golpe agachado: quadros que faltam
const BAIXO_T := 28; const NINJA_T := 22
## abaixado, a ação varre o chão na frente com a perna: vale para todas as formas
func _golpe_baixo() -> void:
	if baixo > 6: return
	baixo = BAIXO_T; soco = 0; trava = maxi(trava, 18); _ev(["golpe_baixo"])
func _acao() -> void:
	if agachado and chao and ras == 0 and not molhado and not (poder == "mineiro" and cavavel):
		_golpe_baixo()
		if poder == "gigante": _ev(["soco"]) # o peso dele também racha o que está embaixo
		return
	match poder:
		"", "mini": if not molhado: _soca()
		"nuvem":
			if lanca == 0: lanca = 16; _ev(["fogo", poder])
		"cabeludo", "gelo", "eletrico":
			if lanca == 0: lanca = 14 if poder != "eletrico" else 24; _ev(["fogo", poder])
		"submarino":
			if lanca == 0: lanca = 18; _ev(["fogo", poder])
		"capa":
			if giro == 0 and voo == 0 and tonto == 0: giro = GIRO; voltas = 1; _ev(["som", "asa"])
		"ninja":
			if giro == 0: giro = NINJA_T; corta = 0 if chao else 10
			_ev(["som", "tr_golpe"])
		"blindado", "gigante", "mineiro":
			if soco == 0: soco = 18; _ev(["soco"])

func _move_x(f: Fase) -> void:
	esp_lado = 0
	if vx == 0: return
	var x0 := x; x += vx * DT; var s := signf(vx); var l := x + s * w * .5; var cx := floori(l / 48)
	var a := floori((y - h + 3) / 48); var b := floori((y - (maxf(20.0, w * .5 + 4.0) if na_rampa else 3.0)) / 48)
	var ec := floori((y - 4) / 48)
	if y - 4 > ec * 48 + 24 and f.em(cx, ec) == Fase.ESPINHO and f.em(floori(x0 / 48), ec) != Fase.ESPINHO and not na_rampa: # bateu de lado na ponta: para ali e leva o furo
		x = (cx * 48 - w * .5 - .01) if s > 0 else ((cx + 1) * 48 + w * .5 + .01)
		if absf(x - x0) > 16: x = x0
		vx = 0; embalo = 0; esp_lado = 0 if poder in ["blindado", "gigante"] or estrela > 0 else int(s); return
	for r in range(a, b + 1):
		if _du(f, cx, r):
			x = (cx * 48 - w * .5 - .01) if s > 0 else ((cx + 1) * 48 + w * .5 + .01)
			if absf(x - x0) > 16: x = x0 # raspou no teto ao levantar: a parede segura, mas nunca joga para dentro de outra
			if voo > 0: voo = 0
			if absf(vx) > 300: _ev(["parede", cx, r])
			vx = 0; embalo = 0; return

## empurrão pequeno (plataforma, correção de quina): também respeita parede. Devolve se coube
func _empurra(f: Fase, dx: float) -> bool:
	if dx == 0: return true
	var s := signf(dx); var nx := x + dx; var cx := floori((nx + s * w * .5) / 48)
	for r in range(floori((y - h + 3) / 48), floori((y - (maxf(20.0, w * .5 + 4.0) if na_rampa else 3.0)) / 48) + 1):
		if _du(f, cx, r): return false
	x = nx; return true
## tem teto encostando na cabeça nesta altura?
func _teto(f: Fase, py: float) -> bool:
	var l := w * .5 - 4; var cy := floori(py / 48); return _du(f, floori((x - l) / 48), cy) or _du(f, floori(x / 48), cy) or _du(f, floori((x + l) / 48), cy)
var passa := 0 # a plataforma que ia espremer contra o teto deixa ele passar por um instante
func _move_y(f: Fase) -> void:
	if passa > 0: passa -= 1
	var y0 := y; var foi := chao; y += vy * DT; chao = false; esp_dano = false
	if plat != null and vy >= 0: # vai junto com a plataforma
		_empurra(f, plat.vx)
		if plat.y < y and _teto(f, plat.y - h + 2): plat = null; passa = 24; return
		y = plat.y; vy = 0; var cp := floori((y - 1) / 48)
		if f.duro_em(x, y - 1) and y > y0: y = cp * 48.0; plat = null; _pousa(foi); return # a plataforma afundou no chão: ele fica em cima dele
		if absf(x - plat.x) < plat.w * .5 + 12: chao = true; return
		plat = null; y0 = y
	if vy >= 0:
		var r := f.rampa(x, y); var folga := 0.0
		if foi:
			folga = 18.0
			if r == INF: r = f.rampa(x, y + 17)
			if r == INF: r = f.rampa(x, y - 17)
		elif r == INF and y - y0 > 1: r = f.rampa(x, y0 + 1); if r < y0: r = INF
		if r < INF and y >= r - folga: y = r; _pousa(foi); na_rampa = true; return
		na_rampa = false; var cy := floori(y / 48); var topo := cy * 48.0
		if y0 <= topo + 1.0 or (foi and y0 <= topo + 18):
			var lp := minf(maxf(10.0, w * .5 - 4), w * .5 - 2) # nunca passa da largura: o Mini encostado na parede não fica em pé na emenda dela; o pé acompanha a largura do corpo: o Gigante não afunda na lateral do bloco
			for s in [0.0, -lp, lp]:
				var c := f.em(floori((x + s) / 48), cy)
				if _du(f, floori((x + s) / 48), cy) or c == Fase.PLAT and desce == 0 or (c == Fase.ESCADA and f.em(floori((x + s) / 48), cy - 1) != Fase.ESCADA): y = topo; _pousa(foi); return
				if c == Fase.ESPINHO and y >= topo + 20:
					y = topo + 20; esp_dano = not (poder in ["blindado", "gigante"] or estrela > 0); _pousa(foi); return
		elif f.em(floori(x / 48), cy) == Fase.ESPINHO and y >= topo + 20:
			y = topo + 20; esp_dano = not (poder in ["blindado", "gigante"] or estrela > 0); _pousa(foi); return
		if passa == 0: for p in f.plats:
			if absf(x - p.x) < p.w * .5 + 10 and y >= p.y and y0 <= p.y + maxf(4.0, p.vy + 6):
				y = p.y; _pousa(foi); plat = p
				if p.k == "Q" and p.cai == 0: p.cai = 1
				return
	else:
		na_rampa = false; plat = null; var cy := floori((y - h) / 48); var lb := minf(12, w * .5 - 2); var e := _du(f, floori((x - lb) / 48), cy); var m := _du(f, floori(x / 48), cy); var g := _du(f, floori((x + lb) / 48), cy)
		if m or (e and g):
			y = (cy + 1) * 48 + h
			vy = 0
			_ev(["cabeca", floori(x / 48), cy])
			if voo == Voo.SUBINDO:
				voo = Voo.PLANANDO
		elif e or g: # raspou só a quina: desvia, se do outro lado couber
			if not _empurra(f, 5.0 if e else -5.0): y = (cy + 1) * 48 + h; vy = 0; _ev(["cabeca", floori(x / 48), cy]); if voo == Voo.SUBINDO: voo = Voo.PLANANDO

func _pousa(foi: bool) -> void:
	if not foi:
		_ev(["pousa", vy])
		if poder == "gigante" and vy > 560: _ev(["impacto"])
		if voo == Voo.MERGULHO: _ev(["impacto"])
	vy = 0; chao = true; pulos = 0; tri = 0; voo = 0; plat = null
