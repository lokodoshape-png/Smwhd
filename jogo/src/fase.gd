class_name Fase extends RefCounted
## Mapa de uma fase: lê o arquivo de texto e responde perguntas de colisão.
const T := 48.0
enum { VAZIO, SOLIDO, PLAT, RAMPA_D, RAMPA_E, TIJOLO, CAIXA, CAIXA_P, USADA, PEDRA, ESPINHO, LAVA, ESCADA, AGUA, GELO, MATO, PORTA, TERMINAL, RACHADA, TERRA, FRESTA, FRAGIL, PORTAO, PRESSAO, CORRENTE, ESTEIRA_D, ESTEIRA_E, SOBE, FINO, FALSA, CHAO_F, PISCA_A, PISCA_B, PISCA_X, CANHAO_E, CANHAO_D }
const LETRA := {"#": SOLIDO, "=": PLAT, "/": RAMPA_D, "\\": RAMPA_E, "B": TIJOLO, "C": CAIXA, "P": CAIXA_P, "S": PEDRA, "^": ESPINHO, "~": LAVA, "H": ESCADA, "w": AGUA, "c": CORRENTE, "g": GELO, "x": MATO, "Y": PORTA, "y": TERMINAL, "R": RACHADA, "J": TERRA, "m": FRESTA, "Z": FRAGIL, "X": PORTAO, "b": PRESSAO, ">": ESTEIRA_D, "<": ESTEIRA_E, "u": SOBE, "n": FINO, "f": FALSA, "h": CHAO_F, "a": PISCA_A, "e": PISCA_X, "L": CANHAO_E, "r": CANHAO_D}
const DURO := [0, 1, 0, 0, 0, 1, 1, 1, 1, 1, 0, 0, 0, 0, 1, 1, 1, 0, 1, 1, 1, 1, 1, 0, 0, 1, 1, 0, 1, 1, 1, 1, 1, 0, 1, 1]
static var regras := {}
var requer := {}; var peds := []; var dentro := {}
var id := ""; var larg := 0; var alt := 0; var t := PackedByteArray()
var info := {}; var inimigos := []; var inicio := Vector2.ZERO; var saida := Vector2(1e9, 0); var segredo := Vector2(1e9, 0); var chave := Vector2(1e9, 0)
var moedas := {}; var joias := []; var bandeiras := []; var molas := []; var plats := []; var jatos := []; var gelo := false; var mundo := 1; var sopro := 0.0; var piscas := {}; var canhoes := []; var rodas := []; var grav := 1.0

static func abre(nome: String) -> Fase:
	var f := Fase.new(); f.id = nome
	var a := FileAccess.open("res://fases/%s.txt" % nome, FileAccess.READ)
	if a == null: return null
	var lin := a.get_as_text().split("\n"); var i := 0
	if regras.is_empty(): regras = JSON.parse_string(FileAccess.get_file_as_string("res://fases/obstaculos.json"))
	for k in regras.obstaculos: f.requer[LETRA[regras.obstaculos[k].letra]] = regras.obstaculos[k].requer
	while lin[i] != "---":
		var p := lin[i].find("=")
		if lin[i].begins_with("inimigo="):
			var q := lin[i].substr(p + 1).split(" ")
			f.inimigos.append({"fam": q[0], "x": (float(q[1]) + .5) * T, "y": (float(q[2]) + 1) * T, "g": q.size() > 3 and q[3] == "G"})
		else: f.info[lin[i].substr(0, p)] = lin[i].substr(p + 1)
		i += 1
	if f.info.has("regra"): for g in f.info.regra.split(";"): f.requer[LETRA[g.split(":")[0]]] = Array(g.split(":")[1].split(","))
	i += 1; f.larg = lin[i].length()
	while i < lin.size() and lin[i].length() == f.larg: f._linha(lin[i]); i += 1
	f._agua_cheia()
	f.peds.sort_custom(func(a, b): return a.x < b.x)
	var pd: PackedStringArray = f.info.get("ped", "").split(","); for k in f.peds.size(): f.peds[k].k = pd[mini(k, pd.size() - 1)]
	if f.info.has("caixas"): for z in f.info.caixas.split(";"): var u: PackedStringArray = z.split(":"); f.dentro[int(u[1]) * f.larg + int(u[0])] = u[2] # o que há em cada caixa de poder
	var od: String = f.info.get("ordem", "")
	f.bandeiras.sort_custom((func(a, b): return a.y > b.y) if od == "sobe" else ((func(a, b): return a.y < b.y) if od == "desce" else (func(a, b): return a.x < b.x)))
	if od == "vai": # serpentina: a ordem vem escrita no arquivo, como colunas,linhas
		var ob := []; for z in f.info.bandeiras.split(";"): var u: PackedStringArray = z.split(","); ob.append(Vector2((float(u[0]) + .5) * T, (float(u[1]) + 1) * T))
		f.bandeiras = ob
	if f.info.has("lampadas"): # x:y:degraus (x,y x,y ...) — a lâmpada fica no chão e os degraus só existem depois do raio
		for z in f.info.lampadas.split(";"):
			var u: PackedStringArray = z.split(":"); var cs := []; for c in u[2].split(" "): var v: PackedStringArray = c.split(","); cs.append([int(v[0]), int(v[1])])
			f.luzes.append({"x": int(u[0]), "y": int(u[1]), "c": cs}); f.t[int(u[1]) * f.larg + int(u[0])] = TERMINAL
	if f.info.has("flores"): for z in f.info.flores.split(";"): var u: PackedStringArray = z.split(":"); f.flores.append({"x": (float(u[0]) + .5) * T, "y": (float(u[1]) + 1) * T, "t": 0})
	f._assenta(); f._base()
	f.mundo = maxi(1, int(nome.split("-")[0])) # as mecânicas escolhem a pintura pelo mundo
	if f.info.has("engenhos"): f.engenhos = Engenho.le(f.info.engenhos); Engenho.monta(f)
	f.grav = float(f.info.get("grav", "1")); f._salas(); f.gelo = f.info.has("gelo"); f.mundo = maxi(1, int(nome.split("-")[0])); f.sopro = float(f.info.get("vento", "0"))
	return f

## bandeira, pedestal, mola e jato sempre com os pés em chão de verdade: quem ficou no ar vai para o piso mais perto
var movidos := []; var flores := []; var luzes := []; var engenhos := []
func _assenta() -> void:
	for i in bandeiras.size(): bandeiras[i] = _piso_perto(bandeiras[i], "bandeira")
	for l in [peds, molas, jatos]:
		for o in l: var n := _piso_perto(Vector2(o.x, o.y), "ped" if l == peds else ("mola" if l == molas else "jato")); o.x = n.x; o.y = n.y
func _tem_piso(x: int, y: int) -> bool: var c := em(x, y); return duro(c) and not c in [TIJOLO, FRAGIL, PISCA_A, PISCA_X, MATO] or c == PLAT
func _piso_perto(p: Vector2, n: String) -> Vector2:
	var x := floori(p.x / T); var y := roundi(p.y / T)
	if _tem_piso(x, y) or em(x, y) in [RAMPA_D, RAMPA_E] or em(x, y - 1) in [RAMPA_D, RAMPA_E] or plats.any(func(z): return absf(z.x0 - p.x) < 70 and absf(z.y0 - p.y) < 60): return p
	var best := p; var nota := 1e9
	for dx in range(-7, 8): for dy in range(-3, 7):
		var a := x + dx; var b := y + dy
		if a < 1 or a >= larg - 1 or b < 2 or b >= alt or not _tem_piso(a, b) or em(a, b - 1) != VAZIO or em(a, b - 2) != VAZIO: continue
		if not (_tem_piso(a - 1, b) or _tem_piso(a + 1, b)) or em(a - 1, b - 1) == ESPINHO or em(a + 1, b - 1) == ESPINHO: continue
		var v := absf(dx) * 1.0 + absf(dy) * .8
		if v < nota: nota = v; best = Vector2((a + .5) * T, b * T)
	movidos.append([n, x, y, floori(best.x / T), roundi(best.y / T)]); return best
## a terra de baixo desce até a base do mapa: a câmera nunca mostra o fim cortado do terreno
func _base() -> void:
	if info.get("tipo", "") in ["ar", "chefe"] or info.get("tema", "") == "ceu": return
	for x in larg:
		var y := alt - 1
		while y > 0 and not em(x, y) in [SOLIDO, LAVA]: y -= 1
		if y >= alt - 1 or y < alt - 14: continue
		var livre := true
		for z in range(y + 1, alt): if em(x, z) != VAZIO or moedas.has(z * larg + x): livre = false
		if not livre or plats.any(func(o): return absf(o.x0 - (x + .5) * T) < 100 and o.y0 > y * T): continue
		if em(x, y) == SOLIDO and not (em(x - 1, y) in [SOLIDO, LAVA] or em(x + 1, y) in [SOLIDO, LAVA]): continue
		if _passa_por_baixo(x, y, -1) and _passa_por_baixo(x, y, 1): continue # teto em cima de um buraco: fechar aqui taparia o caminho
		for z in range(y + 1, alt): t[z * larg + x] = SOLIDO
## saindo desta coluna para o lado, debaixo da linha y, chega-se num chão? (então ali embaixo é corredor, não base do mapa)
func _passa_por_baixo(x: int, y: int, d: int) -> bool:
	for k in range(1, 13):
		var c := x + d * k; if c < 0 or c >= larg: return false
		for z in range(y + 1, alt):
			if moedas.has(z * larg + c) or em(c, z) in [VAZIO]: continue
			if z == y + 1 or em(c, z) == LAVA: return false
			if em(c, z) in [SOLIDO, PLAT]: return true
			break
	return false
func _linha(s: String) -> void:
	var y := alt; alt += 1
	for x in larg:
		var c := s[x]; t.append(LETRA.get(c, VAZIO)); var p := Vector2((x + .5) * T, (y + 1) * T)
		match c:
			"o": moedas[y * larg + x] = true
			"1", "2", "3": joias.append({"x": p.x, "y": p.y - 24, "n": int(c) - 1})
			"@": inicio = p
			"G": saida = p
			"D": segredo = p
			"a", "e": piscas[y * larg + x] = c
			"L", "r": canhoes.append({"x": p.x, "y": p.y - 24, "d": -1 if c == "L" else 1, "f": (x * 31 + y * 17) % 150})
			"W":
				rodas.append(p - Vector2(0, 24)); for z in 4: plats.append({"x0": p.x, "y0": p.y - 24, "x": p.x + cos(z * TAU / 4) * 132, "y": p.y - 24 + sin(z * TAU / 4) * 132, "vx": 0.0, "vy": 0.0, "w": 84.0, "k": "R", "cai": 0, "fase": z / 4.0, "s": 1 if (x / 5) % 2 == 0 else -1})
			"K": chave = p - Vector2(0, 24)
			"F": bandeiras.append(p)
			"T": peds.append({"x": p.x, "y": p.y, "t": 0})
			"E": molas.append({"x": p.x, "y": p.y, "t": 0})
			"!": jatos.append({"x": p.x, "y": p.y, "f": (x * 37) % 180})
			"M", "V", "Q": plats.append({"x0": p.x, "y0": p.y - 40, "x": p.x, "y": p.y - 40, "vx": 0.0, "vy": 0.0, "w": 96.0, "k": c, "cai": 0, "fase": float((x * 7) % 10) / 10.0})

## a água ocupa tudo que está entre água e parede, debaixo de água ou de pedra: nenhum buraco de ar no meio, nem em volta de moeda
var nivel := {} # célula de água -> linha da superfície do poço dela
func _agua_cheia() -> void:
	if t.find(AGUA) < 0 and t.find(CORRENTE) < 0: return
	info.agua = "1"; var cheio := func(c: int) -> bool: return c in [AGUA, CORRENTE] or duro(c)
	for v in 6:
		var mudou := false
		for y in range(1, alt):
			var x := 0
			while x < larg:
				if em(x, y) != VAZIO: x += 1; continue
				var a := x; var teto := true
				while x < larg and em(x, y) == VAZIO: teto = teto and cheio.call(em(x, y - 1)); x += 1
				if teto and (em(a - 1, y) in [AGUA, CORRENTE] or em(x, y) in [AGUA, CORRENTE] or em(a, y - 1) == AGUA) and a > 0 and x < larg:
					for k in range(a, x): t[y * larg + k] = AGUA
					mudou = true
		if not mudou: break
	var visto := {}
	for i in t.size():
		if visto.has(i) or not t[i] in [AGUA, CORRENTE]: continue
		var fila := [i]; var grupo := []; var sup := i / larg; visto[i] = true
		while not fila.is_empty():
			var c: int = fila.pop_back(); grupo.append(c); sup = mini(sup, c / larg)
			for e in [1, -1, larg, -larg]: var z: int = c + e; if z >= 0 and z < t.size() and not visto.has(z) and t[z] in [AGUA, CORRENTE]: visto[z] = true; fila.append(z)
		for c in grupo: nivel[c] = sup
func copia_leve() -> Fase:
	var f := Fase.new(); f.t = t; f.larg = larg; f.alt = alt; f.plats = plats.duplicate(true); f.gelo = gelo; f.mundo = mundo; f.jatos = jatos; f.sopro = sopro; f.grav = grav; return f

func em(x: int, y: int) -> int:
	if x < 0 or x >= larg: return SOLIDO
	if y < 0 or y >= alt: return VAZIO
	return t[y * larg + x]
## como o bloco aparece no desenho: parede falsa parece parede de verdade
func ve(x: int, y: int) -> int: var c := em(x, y); return SOLIDO if c == FALSA or c == CHAO_F or sala(x, y) == 1 else c
## sala secreta: 0 não é, 1 ainda escondida atrás de uma parede falsa ou chão rachado, 2 já revelada (fundo de caverna)
var oc := PackedByteArray()
func sala(x: int, y: int) -> int: return 0 if oc.is_empty() or x < 0 or y < 0 or x >= larg or y >= alt else oc[y * larg + x]
func _salas() -> void:
	if t.find(FALSA) < 0 and t.find(CHAO_F) < 0: return
	oc.resize(t.size()); oc.fill(0); var visto := {}
	for i in t.size():
		if t[i] != FALSA and t[i] != CHAO_F: continue
		for d in [1, -1, larg, -larg]:
			var fila := [i + d]; var grupo := []; var fora := false
			while not fila.is_empty():
				var c: int = fila.pop_back()
				if c < 0 or c >= t.size(): fora = true; continue
				if visto.has(c) or duro(t[c]): continue
				visto[c] = true; grupo.append(c)
				if c < larg: fora = true
				for e in [1, -1, larg, -larg]: fila.append(c + e)
			if not fora and grupo.size() < 140: for c in grupo: oc[c] = 1
## abre a parede falsa inteira; devolve as células
func desvenda(x: int, y: int) -> Array:
	var r := []; var fila := [Vector2i(x, y)]; var tp := em(x, y)
	while not fila.is_empty():
		var p: Vector2i = fila.pop_back()
		if p.x < 0 or em(p.x, p.y) != tp: continue
		poe(p.x, p.y, VAZIO); r.append(p); if not oc.is_empty(): _mostra(p)
		for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]: fila.append(p + d)
	return r
func _mostra(p: Vector2i) -> void:
	oc[p.y * larg + p.x] = 2; var fila := [p]
	while not fila.is_empty():
		var a: Vector2i = fila.pop_back()
		for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]: if sala(a.x + d.x, a.y + d.y) == 1: oc[(a.y + d.y) * larg + a.x + d.x] = 2; fila.append(a + d)
func poe(x: int, y: int, c: int) -> void: t[y * larg + x] = c
static func duro(c: int) -> bool: return DURO[c] == 1
func molhado(px: float, py: float) -> int: var c := em(floori(px / T), floori(py / T)); return c if c == AGUA or c == CORRENTE else 0
func duro_em(px: float, py: float) -> bool: return duro(em(floori(px / T), floori(py / T)))
## altura do chão da rampa na coluna central, ou INF
func rampa(px: float, py: float) -> float:
	var cx := floori(px / T); var cy := floori(py / T); var c := em(cx, cy); var fx := px - cx * T
	if c == RAMPA_D: return cy * T + T - fx
	if c == RAMPA_E: return cy * T + fx
	return INF
## chão sólido abaixo de um ponto (até n blocos)
func chao(px: float, py: float, n := 14) -> float:
	var cx := floori(px / T); var cy := floori(py / T)
	for k in n:
		var c := em(cx, cy + k)
		if duro(c) or c == PLAT: return (cy + k) * T
		if c == RAMPA_D or c == RAMPA_E: return rampa(px, (cy + k) * T + 1)
		if c == LAVA: return INF
	return INF
## jato de fogo, vapor ou gelo: 0 desligado, 1 avisando, 2 aceso
static func jato(j: Dictionary, q: int) -> int:
	var k: int = (q + j.f) % 180; return 0 if k < 90 else (1 if k < 125 else 2)
static func plat_em(p: Dictionary, q: int) -> Vector2:
	var a = (q / 60.0 / (3.6 if p.k == "M" else 3.2) + p.fase) * TAU
	if p.k == "M": return Vector2(p.x0 + sin(a) * 108.0, p.y0)
	if p.k == "R": var b: float = (q / 60.0 / 6.4 * p.s + p.fase) * TAU; return Vector2(p.x0 + cos(b) * 132.0, p.y0 + sin(b) * 132.0)
	if p.k == "V": return Vector2(p.x0, p.y0 + sin(a) * 96.0)
	if p.k == "E": return Vector2(p.nx, p.ny) # levada por uma mecânica (engenho.gd)
	return Vector2(p.x, p.y)
## blocos que piscam: os rosas e os azuis trocam de lugar a cada batida. bate: 0..PISCA
const PISCA := 132
func bate_pisca(q: int) -> bool:
	if piscas.is_empty() or q % PISCA != 0: return false
	var on := "a" if (q / PISCA) % 2 == 0 else "e"
	for k in piscas: t[k] = (PISCA_A if piscas[k] == "a" else PISCA_B) if piscas[k] == on else PISCA_X
	return true
func move_plats(q: int) -> void:
	for p in plats:
		if p.k == "Q":
			if p.cai > 0:
				p.cai += 1
				if p.cai > 34: p.vy = minf(p.vy + 26, 700); p.y += p.vy / 60.0
				if p.cai > 260: p.cai = 0; p.vy = 0; p.y = p.y0
		else:
			var n := plat_em(p, q); p.vx = n.x - p.x; p.vy = n.y - p.y; if absf(p.vx) > 12 or absf(p.vy) > 12: p.vx = 0.0; p.vy = 0.0 # o relógio pulou (renasceu): não é velocidade
			p.x = n.x; p.y = n.y
## corpo simples (inimigos, itens): anda com gravidade e devolve se bateu em parede
func anda(e, dt: float) -> bool:
	var bateu := false; var nx: float = e.x + e.vx * dt; var hw: float = e.lg if e is Inimigo else e.w * .5; var l: float = nx + signf(e.vx) * hw
	if e.vx != 0 and (duro_em(l, e.y - 8 - (12 if e.rampa else 0)) or duro_em(l, e.y - e.h + 4)): bateu = true
	else: e.x = nx
	var ny: float = e.y + e.vy * dt; e.rampa = false
	if e.vy >= 0:
		var r := minf(rampa(e.x, ny), rampa(e.x, ny + (16.0 if e.chao else 0.0)))
		if r < INF and ny >= r - (16.0 if e.chao else 0.0): e.y = r; e.vy = 0; e.chao = true; e.rampa = true; return bateu
		e.chao = false
		for s in [-.35, .35]:
			var cy := floori(ny / T); var c := em(floori((e.x + s * e.w) / T), cy)
			if (duro(c) or c == PLAT) and e.y <= cy * T + 1.0: e.y = cy * T; e.vy = 0; e.chao = true; return bateu
	elif duro_em(e.x, ny - e.h) or duro_em(e.x - e.w * .5 + 3, ny - e.h) or duro_em(e.x + e.w * .5 - 3, ny - e.h): e.vy = 0; ny = e.y
	e.y = ny
	if e.vy != 0: e.chao = false
	return bateu
## um obstáculo reage a uma habilidade ("fogo", "eletrico", "pedra"...). Devolve as células abertas.
func reage(x: int, y: int, hab: String) -> Array:
	var c := em(x, y)
	if not requer.has(c) or not requer[c].has(hab): return []
	if c == TERMINAL:
		var ab := []
		for k in t.size(): if t[k] == PORTA and absi(k % larg - x) < 26: t[k] = 0; ab.append(Vector2i(k % larg, k / larg))
		return ab
	var r := []; var fila := [Vector2i(x, y)]; var junto := c in [GELO, MATO, PORTA, FRAGIL]
	while not fila.is_empty() and r.size() < 60:
		var p: Vector2i = fila.pop_back()
		if em(p.x, p.y) != c or p.x < 0 or p.x >= larg: continue
		poe(p.x, p.y, 0); r.append(p)
		if junto: for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]: fila.append(p + d)
	return r
