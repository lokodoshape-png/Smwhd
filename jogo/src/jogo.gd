class_name Jogo extends Node2D
## Uma fase em andamento: regras, câmera, desenho e painel. passo() pode ser chamado pelo robô sem tela.
signal cena(id: String)
signal acabou(como: String, seg: bool, mascara: int)
var f: Fase; var r: Ricky; var q := 0; var ctl := {"d": 0, "p": false, "c": false, "b": false, "u": false}
var inim := []; var novos := []; var tiros := []; var itens := []; var fx := []; var chefe: Chefe = null; var arena := Vector2.ZERO; var lutando := false; var fila := []
var cam := Vector2.ZERO; var tela := Vector2(960, 540); var treme := 0; var estado := "joga"; var et := 0; var volta := Vector2.ZERO; var marco := -1; var pego := 0; var com_chave := false; var chave_t := 0; var rev := 0; var entra := 0; var orb0 := Vector2.ZERO; var acao_a := false; var perto_p := false; var seg := false
var cor := 3; var moedas_f := 0; var npoder := 0; var batidas := {}; var pausado := false; var mortes := 0; var danos := 0; var mudo := false; var titulo := 170; var rng := RandomNumberGenerator.new(); var tema := "colinas"; var mata := {}; var combo := 0; var causa := ""; var abertos := 0; var salvou := 0; var transf := 0; var amassa := 0; var trocar := false; var gelos := []; var hud: Node2D; var frente := false; var aviso := ""; var aviso_t := 0

var ganhou := 0; var palco: Palco; var capins := []
func monta(id: String) -> void:
	f = Fase.abre(id); tema = f.info.tema; r = Ricky.new(); r.x = f.inicio.x; r.y = f.inicio.y; volta = f.inicio; cor = int(Dados.jog.coracoes); r.poder = Dados.jog.poder; rng.seed = hash(id)
	if OS.get_cmdline_user_args().has("--tema"):
		tema = OS.get_cmdline_user_args()[OS.get_cmdline_user_args().find("--tema") + 1]
	for e in f.inimigos: fila.append(Inimigo.novo(e.fam, e.x, e.y, e.g))
	fila.sort_custom(func(a, b): return a.x < b.x)
	if not mudo: for e in fila: if Dados.meta.has(e.fam + "_anda"): Dados.fo(Dados.meta[e.fam + "_anda"].folha) # a folha de cada bicho da fase entra antes, sem engasgo
	if f.info.get("chefe", "") in ["rainha", "rainhaf"]: Dados.fo("chefes") # 34 MB que só a Feiticeira usa
	for z in {"tiktreta": ["tt1", "tt2", "tt3", "tt4", "tt5"], "rainha": ["rainha", "rainha2", "rainha3"], "rainhaf": ["rainhaf"]}.get(f.info.get("chefe", ""), []): if not mudo: Dados.fo(Dados.meta[z + "_anda"].folha) # as formas seguintes entram antes, sem engasgo na troca
	if f.info.has("chefe") and Chefe.NOVO.has(f.info.chefe): Dados.fo(Dados.meta[f.info.chefe + "_anda"].folha)
	if f.info.has("arena"): var a: PackedStringArray = f.info.arena.split(" "); arena = Vector2(float(a[0]) * 48, float(a[1]) * 48)
	pego = int(Dados.jog.joias.get(id, 0)) & 7; var mk: Dictionary = Dados.jog.marco
	if mk.get("fase", "") == id and int(mk.get("i", -1)) >= 0 and int(mk.i) < f.bandeiras.size():
		marco = int(mk.i); volta = f.bandeiras[marco]; r.x = volta.x; r.y = volta.y; pego |= int(mk.get("pego", 0)); com_chave = bool(mk.get("chave", false)); fila = fila.filter(func(e): return e.x > volta.x - 300 or f.alt > 30)
	_melhorias(); palco = Palco.novo(self); cam = _alvo()
	if id == "tutorial": licoes = JSON.parse_string(FileAccess.get_file_as_string("res://fases/tutorial.json"))
	if id == "1-1": dica = [["dir", "Andar"], ["pular", "Pular"], ["acao", "Correr e usar o poder"], ["troca", "Trocar de forma"], ["pausa", "Pausa"]]; dica_t = 900
	if ENSINA.has(id) and not Dados.teste: aprende = 150
## tutorial: cada lição aparece quando o Ricky chega à sala dela, com a voz dele e o botão certo do aparelho
var licoes := []; var lic := -1; var lic_t := 0
func _licao() -> void:
	if lic + 1 < licoes.size() and r.x >= float(licoes[lic + 1].x) * 48 and estado == "joga" and titulo < 60:
		lic += 1; lic_t = 0
		if not mudo: Som.voz("ricky", licoes[lic].t)
	lic_t += 1
func _bt_tuto() -> Rect2: return Rect2(tela.x - 196, 66, 180, 34)
func _painel_licao(h: Node2D, W: float) -> void:
	var b := _bt_tuto(); h.draw_style_box(Estilo.arte("botao", 14), b); var tq := Controle.atual() == "toque"; var s := "Pular tutorial"; var tc := "" if tq else ("Select" if Controle.atual() == "pad" else "T"); Dados.txt(h, Vector2(b.get_center().x, b.position.y + 22), s if tc == "" else "%s  [%s]" % [s, tc], 16 if tc == "" else 14, Color.WHITE, 1, 4)
	if lic < 0: return
	var l: Dictionary = licoes[lic]; var u := clampf(lic_t / 14.0, 0, 1); var e := 1.0 - pow(1.0 - u, 3); var tam := Dados.cabe(l.t, 20, W - 150); var lw := maxf(Dados.fonte.get_string_size(l.t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x + 120, 420); var y := 106.0 - (1 - e) * 24; var dois: bool = not l.k.is_empty()
	var c := Rect2(W * .5 - lw * .5, y, lw, 76 if dois else 50); h.draw_style_box(Estilo.arte("painel", 22, Color(1, 1, 1, e)), c); Dados.ic(h, ITEM[l.p] if l.p != "" else "ui_ricky", Vector2(c.position.x + 36, c.get_center().y), 36.0, Color(1, 1, 1, e)); Dados.txt(h, Vector2(W * .5 + 18, y + 32), l.t, tam, Color(1, .93, .6, e), 1, 5)
	if not dois or u < 1: return
	if tq: Dados.txt(h, Vector2(W * .5 + 18, y + 60), l.tq, 16, Color.WHITE, 1, 4)
	else: Controle.linha(h, Vector2(W * .5 + 18, y + 55), l.k, 15, 1, 11.0)
const ENSINA := {"1-2": "Golpe especial: aperte o botão do RAIO! São só 2 por fase.", "1-3": "No ar, aperte BAIXO para dar a bundada!", "1-4": "Pule de novo assim que cair: o segundo pulo vai mais alto!", "1-5": "Encoste na parede e pule para subir por ela!", "1-6": "Errou o pulo? O Riky se segura na beirada. Aperte PULAR para subir!"}
var aprende := 0
func guarda() -> void:
	if f.id == "tutorial": return # o tutorial não mexe no save
	Dados.jog.onde = f.id; Dados.jog.dentro = f.id; Dados.jog.poder = poder_salvo(); Dados.jog.coracoes = clampi(cor, 1, Loja.coracoes()); Dados.jog.marco = {"fase": f.id, "i": marco, "pego": pego, "chave": com_chave} if marco >= 0 else {}
	if Dados.salva(): salvou = 100
func _ready() -> void:
	Dados.parou = -1; tree_exiting.connect(func(): Dados.parou = -1)
	Estilo.w = palco.w if palco else Estilo.w; texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	material = ShaderMaterial.new(); material.shader = load("res://efeitos/xbrz.gdshader"); material.set_shader_parameter("liga", 1.0 if Dados.aj.xbrz else 0.0)
	luz = Luz.liga(self)
	var cl := CanvasLayer.new(); cl.layer = 2; add_child(cl); hud = Node2D.new(); cl.add_child(hud); hud.draw.connect(_hud)
	if not Dados.teste: _ready_musica()
func _physics_process(_d: float) -> void:
	if pausado: return
	tela = get_viewport_rect().size; _marca(); passo()
func _process(_d: float) -> void: Dados.parou = -1 if not pausado else (Dados.parou if Dados.parou >= 0 else Time.get_ticks_msec()); material.set_shader_parameter("liga", 1.0 if Dados.aj.xbrz else 0.0); queue_redraw(); hud.queue_redraw()
## guarda a posição do quadro anterior para desenhar o movimento suave em telas de 60, 90 ou 120 Hz
var ant := {}; var cam_a := Vector2.ZERO; var fr := 1.0
func _marca() -> void:
	ant.clear(); cam_a = cam; ant[r] = Vector2(r.x, r.y)
	for e in inim: ant[e] = Vector2(e.x, e.y)
	if chefe: ant[chefe] = Vector2(chefe.x, chefe.y)
	for t in tiros: t.xa = t.x; t.ya = t.y
	for p in f.plats: p.xa = p.x; p.ya = p.y
	for p in fx: p.xa = p.x; p.ya = p.y
func _suave(liga: bool) -> void:
	for o in ant:
		if liga:
			var a: Vector2 = ant[o]; var b := Vector2(o.x, o.y); real[o] = b
			if a.distance_squared_to(b) < 6400: b = a.lerp(b, fr); o.x = b.x; o.y = b.y
		elif real.has(o): o.x = real[o].x; o.y = real[o].y
	for l in [tiros, f.plats, fx]:
		for t in l:
			if not t.has("xa"): continue
			if liga: t.xr = t.x; t.yr = t.y; t.x = lerpf(t.xa, t.x, fr); t.y = lerpf(t.ya, t.y, fr)
			elif t.has("xr"): t.x = t.xr; t.y = t.yr
	if not liga: real.clear()
var real := {}
# ---- história: conversa antes do chefe, virada da Rainha e Rickanjo
var dica := []; var dica_t := 0; var conversou := false; var anjo := false; var antes_anjo := ""; var liq := 0
## corpo livre de blocos duros nesta posição?
func _cabe_em(px: float, py: float) -> bool:
	var n := maxi(1, ceili((r.h - 4) / 40.0)); for k in n + 1: var yy := lerpf(py - 2, py - r.h + 2, float(k) / n); for xx in [px - r.w * .5 + 1, px, px + r.w * .5 - 1]: if f.duro_em(xx, yy): return false
	return px > r.w and px < f.larg * 48 - r.w
## bloco que pisca nasceu em cima do Riky: vai para o vão livre mais perto, para o lado ou para cima, até de coluna alta
func _desprende() -> void:
	if _cabe_em(r.x, r.y): return
	var m := []; var cx := floorf(r.x / 48) * 48; var cy := floorf((r.y - 1) / 48) * 48
	for i in 4:
		m.append(Vector2(cx - i * 48 - r.w * .5 - .5, r.y)); m.append(Vector2(cx + (i + 1) * 48 + r.w * .5 + .5, r.y))
	for i in 9: m.append(Vector2(r.x, cy - i * 48))
	for i in 3: for z in [0, -1, -2]: m.append(Vector2(cx - i * 48 - r.w * .5 - .5, cy + (z + 1) * 48)); m.append(Vector2(cx + (i + 1) * 48 + r.w * .5 + .5, cy + (z + 1) * 48))
	var de := Vector2(r.x, r.y); m.sort_custom(func(a, b): return a.distance_squared_to(de) < b.distance_squared_to(de))
	for v in m: if _cabe_em(v.x, v.y): r.x = v.x; r.y = v.y; r.vy = minf(r.vy, 0.0); return
func poder_salvo() -> String: return antes_anjo if r.poder == "rickanjo" else (r.antes if r.poder == "gigante" else r.poder)
## ao zerar a terceira fase: com tela, a cena conta a virada; sem tela, a luta segue direto
func _virada() -> void:
	tiros.clear(); marcas.clear(); raios.clear(); inim.clear(); fila.clear(); vento = 0
	if mudo or filme: vira_anjo()
	else: cena.emit("virada")
func vira_anjo() -> void:
	var y := arena_y(); antes_anjo = poder_salvo(); anjo = true; r.poder = "rickanjo"; r.forma_t = 0; r.racha = false; r.estrela = 0; r.x = arena.x + 150; r.y = y - 90; r.vx = 0; r.vy = 0; r.dir = 1; r.inv = 100; r.eventos = []; cor = 3; tiros.clear(); itens.clear(); chefe = Chefe.novo("rainhaf", arena.y - 170, y, false); lutando = true; conversou = true; ant.clear(); cam = _alvo(); cam_a = cam
	dica = [["dir", "Voar"], ["pular", "Subir"], ["acao", "Segure: atirar penas"]]; dica_t = 480; if Controle.atual() == "toque": diz("Segure PULAR para voar e AÇÃO para atirar penas!"); aviso_t = 330
	if not mudo: Som.atual = ""; _ready_musica()
func fim_rainha() -> void: liq = 1; treme = 14
func _luz_liq() -> void:
	liq += 1
	if liq % 7 == 0: faisca(chefe.x + rng.randf_range(-60, 60), chefe.y - rng.randf_range(10, 130), Color(1, .85, .3), 6, 200)
	if mudo or filme:
		if liq > 60: vence(false)
	elif liq > 40 and ctl.c or liq > 900: liq = -99999; cena.emit("liquidificador")
var luz: Luz = null; var brilha := []; var marcas := []; var raios := []; var vento := 0.0; var congela_t := 0; var dito := ""; var quem := ""; var dito_t := 0; var dito_d := 190; 
## fala de chefe em balão no alto da tela
func fala(s: String, n: String, id := "") -> void:
	dito = s; quem = n; var v := 0.0 if mudo or id == "" else Som.voz(id, s); dito_d = maxi(190, int(v * 60) + 30); dito_t = dito_d
## empurrão constante da fase (rajadas de vento) somado ao do chefe
func sopro() -> float:
	if f.sopro == 0: return vento + puxao
	var k := sin(q * .0135); return vento + puxao + (f.sopro * smoothstep(.15, .7, k) if k > 0 else 0.0)
func som(n: String, t := 1.0) -> void:
	if Dados.grava: Dados.visto_som[n] = true
	if not mudo: Som.toca(n, t)
func poeira(x: float, y: float, n := 2) -> void:
	if not mudo: for i in mini(n, 3): fx.append({"k": "ef", "n": "puf", "x": x + (i - (mini(n, 3) - 1) * .5) * 17.0, "y": y + 2, "vx": rng.randf_range(-12, 12), "vy": 0.0, "t": 0, "d": 20 + i * 3, "e": rng.randf_range(.8, 1.0) if n < 3 else 1.0, "dr": 1 if i % 2 else -1, "r": 1, "c": Color.WHITE})
## chuva de confete e estrelas ao terminar a fase
const CONF := ["ff5a6a", "ffd23a", "5ad07a", "5cb8ff", "c08aff", "ff9a3c"]
func confete(x: float, y: float, n := 44) -> void:
	if not mudo: for i in n: var l := -1 if i % 2 else 1; fx.append({"k": "conf", "x": x + l * rng.randf_range(4, 26), "y": y, "vx": l * rng.randf_range(20, 230), "vy": rng.randf_range(-520, -250), "t": -(i / 8), "d": rng.randi_range(80, 125), "r": rng.randi() % 9, "s": rng.randi() % 5, "c": Color(CONF[i % 6]) if true else Color.WHITE})
func fumaca(x: float, y: float) -> void:
	if not mudo: fx.append({"k": "ef", "n": "puf2", "x": x, "y": y + 5, "vx": 0.0, "vy": 0.0, "t": 0, "d": 24, "e": 1.0, "dr": 1, "r": 1, "c": Color.WHITE})
func faisca(x: float, y: float, c: Color, n := 8, v := 200.0) -> void:
	if not mudo: for i in n: var a := rng.randf() * TAU; fx.append({"k": "po", "x": x, "y": y, "vx": cos(a) * v * rng.randf(), "vy": sin(a) * v * rng.randf() - 60, "t": 0, "d": rng.randi_range(22, 34), "r": rng.randf_range(2, 6), "c": c, "s": rng.randi() % 2})
const LASCA := [[Vector2(-24, -24), Vector2(-3, -24), Vector2(1, -8), Vector2(-9, -3), Vector2(-24, -6)], [Vector2(-3, -24), Vector2(24, -24), Vector2(24, -9), Vector2(11, -4), Vector2(1, -8)], [Vector2(-24, -6), Vector2(-9, -3), Vector2(-6, 9), Vector2(-24, 13)], [Vector2(-9, -3), Vector2(1, -8), Vector2(11, -4), Vector2(12, 10), Vector2(-6, 9)], [Vector2(11, -4), Vector2(24, -9), Vector2(24, 12), Vector2(12, 10)], [Vector2(-24, 13), Vector2(-6, 9), Vector2(0, 24), Vector2(-24, 24)], [Vector2(-6, 9), Vector2(12, 10), Vector2(24, 12), Vector2(24, 24), Vector2(0, 24)]]
## o bloco racha em sete pedaços da própria textura, que voam girando, quicam e somem piscando
func caco(x: float, y: float, _c: Color, n := "", q_ := 0) -> void:
	if mudo: return
	if n == "": n = "bloco_" + tema; q_ = 3
	fx.append({"k": "estala", "n": n, "q": q_, "x": x, "y": y, "vx": 0.0, "vy": 0.0, "t": 0, "d": 5, "r": 1, "c": Color.WHITE}) # trinca num clarão antes de voar
	var cm := _cor_bloco(n, q_); for i in 8: var an := rng.randf() * TAU; fx.append({"k": "migalha", "x": x + rng.randf_range(-16, 16), "y": y + rng.randf_range(-16, 16), "vx": cos(an) * rng.randf_range(60, 260), "vy": sin(an) * 200.0 - 190.0, "t": -4, "d": rng.randi_range(30, 46), "r": [3.0, 4.5, 6.0][i % 3], "c": cm.lightened(.18 * (i % 2)) if i % 3 else cm.darkened(.25)})
	for i in 7:
		var l: Array = LASCA[i]; var m := Vector2.ZERO
		for v in l: m += v / l.size()
		fx.append({"k": "lasca", "n": n, "q": q_, "i": i, "m": m, "x": x + m.x, "y": y + m.y, "vx": m.x * rng.randf_range(8, 14), "vy": -270.0 + m.y * 8.0 - rng.randf() * 110, "t": -4, "d": 58 + i * 3, "r": 1, "g": rng.randf_range(-.22, .22), "c": Color.WHITE})
	fx.append({"k": "ef", "n": "puf", "x": x - 10, "y": y + 22, "vx": 0.0, "vy": 0.0, "t": 0, "d": 22, "e": 1.1, "dr": 1, "r": 1, "c": Color.WHITE}); fx.append({"k": "ef", "n": "puf", "x": x + 12, "y": y + 24, "vx": 0.0, "vy": 0.0, "t": 0, "d": 28, "e": .9, "dr": -1, "r": 1, "c": Color.WHITE})
static var cores_b := {}
static var folha_b := {}
func _cor_bloco(n: String, i: int) -> Color:
	var ch := n + str(i); if cores_b.has(ch): return cores_b[ch]
	var m: Dictionary = Dados.meta[n]; if not folha_b.has(m.folha): folha_b[m.folha] = Dados.fo(m.folha).get_image()
	var im: Image = folha_b[m.folha]; if im == null: return Color(.6, .5, .45)
	var rg: Array = m.q[i % m.q.size()]; var c := Color(0, 0, 0); var k := 0
	for y in range(2, int(rg[3]) - 2, 3): for x in range(2, int(rg[2]) - 2, 3): var p := im.get_pixel(rg[0] + x, rg[1] + y); if p.a > .5 and p.get_luminance() > .12: c += p; k += 1
	c = c / maxf(1, k); c.a = 1; cores_b[ch] = c; return c
func _estala(p: Dictionary) -> void:
	var m: Dictionary = Dados.meta[p.n]; var rg: Array = m.q[p.q % m.q.size()]; var e: float = 1.0 + p.t * .022; var c := Vector2(p.x, p.y); var b: float = 1.0 + p.t * .35
	draw_texture_rect_region(Dados.fo(m.folha), Rect2(c - Vector2(24, 24) * e, Vector2(48, 48) * e), Rect2(rg[0], rg[1], rg[2], rg[3]), Color(b, b, b))
	for l in LASCA: for i in l.size(): var u: Vector2 = l[i]; var v: Vector2 = l[(i + 1) % l.size()]; if absf(u.x) < 24 and absf(u.y) < 24 or absf(v.x) < 24 and absf(v.y) < 24: draw_line(c + u * e, c + v * e, Color("1b0f16"), 1.5 + p.t * .5)
func _lasca(p: Dictionary, a: float) -> void:
	if p.t < 0 or a < .3 and int(p.t) % 4 < 2: return
	var m: Dictionary = Dados.meta[p.n]; var rg: Array = m.q[p.q % m.q.size()]; var tx: Texture2D = Dados.fo(m.folha); var ts := tx.get_size(); var l: Array = LASCA[p.i]; var an := snappedf(p.t * p.g, PI / 8); var c := Vector2(p.x, p.y).snapped(Vector2(1.5, 1.5)); var fora := PackedVector2Array(); var den := PackedVector2Array(); var uv := PackedVector2Array()
	for v in l:
		var d: Vector2 = v - p.m; fora.append(c + (d + d.normalized() * 2.4).rotated(an)); den.append(c + d.rotated(an) * .97); uv.append(Vector2(rg[0] + (v.x + 24) / 48.0 * (rg[2] - 2) + 1, rg[1] + (v.y + 24) / 48.0 * (rg[3] - 2) + 1) / ts)
	draw_colored_polygon(fora, Color("1b0f16")); draw_polygon(den, PackedColorArray([Color.WHITE]), uv, tx)
func tiro(k: String, x: float, y: float, vx: float, vy: float, g: float, vida := 240) -> Dictionary:
	var t := {"k": k, "x": x, "y": y, "vx": vx, "vy": vy, "g": g, "t": 0, "v": vida, "meu": false, "sx": x}; tiros.append(t); return t
func _tem_liq(p: Dictionary) -> bool:
	if p.has("liq_"): return p.liq_
	p.liq_ = false; for z in range(1, 12): if f.em(floori(p.x0 / 48), floori(p.y0 / 48) + z) in [Fase.LAVA, Fase.AGUA]: p.liq_ = true
	return p.liq_
func _des_plat(p: Dictionary) -> void:
	if p.k == "E": return # quem desenha é o engenho
	if p.k == "N": # nuvem do Ricky Nuvem: incha ao nascer, balança e se desfaz piscando
		var v := clampf(p.cai / 9.0, 0, 1); var fi := 260 - int(p.cai); if fi < 50 and (q / 4) % 2 == 0: return
		var af := 3.0 if r.plat != null and is_same(r.plat, p) else 0.0; Dados.sp(self, "nv_plat", q / 7, p.x, p.y + af, 1, .5 + .5 * v + .14 * sin(v * PI), Color.WHITE, 0.0, 1.0 - af * .03); return
	var tr := rng.randf_range(-1.5, 1.5) if p.k != "I" and p.cai > 0 and p.cai < 34 else 0.0
	if p.k == "I" or tema == "gelo":
		var ig := 6 if p.k != "Q" else 10 # laje inteira; a que cai já vem trincada
		if p.k == "I": # congela da ponta de cristal até virar laje, brilha de vez em quando, trinca e estala no fim
			var ca := int(p.cai); ig = ca / 3 if ca < 21 else (9 if ca > 300 else (7 if ca % 100 < 8 else (8 if ca % 100 < 16 else 6))); if ca > 345: ig = 10; if ca > 385: ig = 11; tr = rng.randf_range(-1.5, 1.5)
			if ca > 385 and q % 6 == 0 and not pausado: faisca(p.x + rng.randf_range(-44, 44), p.y + 10, Color(.8, .95, 1), 1, 60)
		elif p.k == "Q" and p.cai > 0: ig = 11
		if p.k == "I": _des_gelo(p, ig, tr)
		else: Dados.sp(self, "gelo_chao", ig, p.x + tr, p.y - 6, 1)
		return
	if p.k in ["M", "V", "Q"] and tema == "deserto": # tapete voador: ondula, inclina para onde vai e afunda com o peso
		var mt: Dictionary = Dados.meta.tapete; var a: Array = mt.q[0]; var tx: Texture2D = Dados.fo(mt.folha); var em_ := r.plat != null and is_same(r.plat, p); p.peso = lerpf(float(p.get("peso", 0.0)), 1.0 if em_ else 0.0, .12); var inc_ := clampf(p.vx * .035, -.09, .09); var esx: float = 126.0 / a[2]; var cq := Color(1, .62, .55) if p.k == "Q" and p.cai > 0 and (q / 4) % 2 == 0 else Color.WHITE
		draw_set_transform(Vector2(p.x + tr, p.y - 9), inc_); var nz := 22; for z in nz:
			var sx: float = a[2] * z / nz; var dy: float = sin(q * .13 - z * .42) * (3.2 - 1.6 * p.peso) + sin(PI * z / nz) * 5.0 * p.peso; draw_texture_rect_region(tx, Rect2(-63 + z * 126.0 / nz, dy - 6, 126.0 / nz + .5, a[3] * esx * .80), Rect2(a[0] + sx, a[1], a[2] / nz, a[3]), cq)
		draw_set_transform(Vector2.ZERO); if q % 9 == int(p.x0) % 9 and not pausado and not mudo and absf(p.x - r.x) < 700: fx.append({"k": "po", "x": p.x + rng.randf_range(-44, 44), "y": p.y + 22, "vx": 0.0, "vy": 22.0, "t": 0, "d": 26, "r": 3.0, "c": Color(1, .85, .4), "s": 0})
		return
	if p.k == "M" and tema in ["colinas", "sombra", "floresta"] and _tem_liq(p): # xícara que atravessa o rio, balançando na onda
		var em_ := r.plat != null and is_same(r.plat, p); p.peso = lerpf(float(p.get("peso", 0.0)), 1.0 if em_ else 0.0, .10); Dados.sp(self, "xicara", 0, p.x + tr + 6, p.y + 54 + p.peso * 4 + sin(q * .07 + p.x0) * 1.5, 1 if p.vx >= 0 else -1, 1.15, Color.WHITE, sin(q * .05 + p.x0) * .05 + clampf(p.vx * .02, -.05, .05)); return
	var c0 := Color(1, .80, .74) if p.k == "Q" else Color.WHITE; var bp := Vector2(p.x + tr - 48, p.y); palco.poe("", bp + Vector2(-9, -9), palco.reg("pe", 0, 38, 0, 34), c0); palco.poe("", bp + Vector2(48, -9), palco.reg("pd", 18, 38, 0, 34), c0) # a mesma laje do mundo, solta no ar
	if p.k == "Q": for z in [[40, 6, 3, 6], [43, 11, 6, 3], [47, 13, 3, 7], [52, 5, 3, 8], [55, 12, 5, 3]]: draw_rect(Rect2(bp + Vector2(z[0], z[1]), Vector2(z[2], z[3])), Color(.08, .04, .06, .8)) # rachada: vai cair
## gelo no líquido: nasce no ponto do impacto, corre para os dois lados levantando cristais, vira uma onda congelada e emenda com o gelo vizinho numa pista só
func _des_gelo(p: Dictionary, _ig: int, tr: float) -> void:
	var m: Dictionary = Dados.meta.gelo_lago; var ca := int(p.cai); var fq := 7
	if ca < 28: fq = mini(6, ca / 4)
	elif ca <= 300: fq = 8 if ca % 130 < 7 else (9 if ca % 130 < 14 else 7)
	else: fq = 10 if ca <= 360 else 11
	var esq := false; var dir_ := false # do lado em que já há gelo a onda da ponta some e o miolo continua
	for g in gelos:
		if is_same(g, p) or absf(g.y - p.y) > 6 or g.cai < 20 or absf(g.x - p.x) > p.w + 14: continue
		if g.x < p.x: esq = true
		else: dir_ = true
	var qd: Array = m.q[fq]; var tx: Texture2D = Dados.fo(m.folha); var o := Vector2(p.x + tr - 97.5, p.y - 47.0); var y1 := Rect2(o, Vector2(195, 90)); var ini := 26.0; var fim := 104.0
	if fq < 5: draw_texture_rect_region(tx, y1, Rect2(qd[0], qd[1], 130, 60))
	else:
		draw_texture_rect_region(tx, Rect2(o + Vector2(ini * 1.5, 0), Vector2((fim - ini) * 1.5 + .4, 90)), Rect2(qd[0] + ini, qd[1], fim - ini, 60))
		for z in [[esq, 0.0, ini, ini], [dir_, fim, 130.0, fim - 26]]: var lg: float = z[2] - z[1]; draw_texture_rect_region(tx, Rect2(o + Vector2(z[1] * 1.5, 0), Vector2(lg * 1.5 + .4, 90)), Rect2(qd[0] + (z[3] if z[0] else z[1]), qd[1], lg, 60))
	brilha.append([Vector2(p.x, p.y), Color(.6, .9, 1), 120.0, .28 if ca > 28 else .6])
	if not mudo and not pausado and (q + int(p.x)) % 19 == 0: fx.append({"k": "ef", "n": "puf", "x": p.x + sin(q * 1.7) * 60, "y": p.y - 2, "vx": 5.0, "vy": -13.0, "t": 0, "d": 40, "e": .75, "dr": 1 if q % 2 else -1, "r": 1, "c": Color.WHITE}) # névoa fria
static func _acaso_v(k: float) -> float: return fposmod(sin(k * 12.9898) * 43758.5453, 1.0)
func _estala_gelo(p: Dictionary) -> void:
	som("quebra", 1.4); efeito("gelo_lago_x", p.x, p.y - 2, 1.0, 1, 34); treme = maxi(treme, 2); faisca(p.x, p.y + 8, Color(.8, .95, 1), 10, 220)
## nuvem criada no ar: só uma por vez, e a próxima só depois de pisar em chão ou plataforma de verdade
var nuvs := []
func _cria_nuvem() -> void:
	for n in nuvs: f.plats.erase(n)
	nuvs.clear(); var p := {"x0": r.x, "y0": r.y + 6, "x": r.x, "y": r.y + 6, "vx": 0.0, "vy": 0.0, "w": 100.0, "k": "N", "cai": 1, "fase": 0.0}; f.plats.append(p); nuvs.append(p); som("ab_nuvem"); fumaca(r.x - 30, r.y + 8); fumaca(r.x + 30, r.y + 8)
func _nuvens() -> void:
	for i in range(nuvs.size() - 1, -1, -1):
		var n: Dictionary = nuvs[i]; n.cai += 1
		if n.cai > 260: f.plats.erase(n); nuvs.remove_at(i); fumaca(n.x - 26, n.y + 6); fumaca(n.x + 26, n.y + 6)
## jato d'água do Submarino: um esguicho contínuo que fura a água, empurra e derruba quem estiver na frente
var jato := 0
var sub_rot := 0.0; var turbo_f := 0.0; var turbo_q := -999
## água empurrada pelo propulsor do Submarino: sai do bocal e cresce com a velocidade
## o desenho deitado é maior que o corpo: perto de parede, teto ou chão ele se ajeita em vez de entrar no bloco
var nd := "boia"; var nd_t := 0; var nd_q := -1; var nd_v := 0.0; var nado_f := 0.0; var nd_o := Vector2.ZERO
## pulo duplo em três tempos: impulso com o braço no alto, corpo fechado girando, corpo aberto para cair. Volta: [pose, quadro, giro, altura do centro]
func _cambalhota(u: float) -> Array:
	if u < .14: return ["pula", 1, .0, .0]
	if u > .84: return ["cai", 0, .0, .0]
	var v := smoothstep(.0, 1.0, (u - .14) / .70); var voltas := 2.0 if r.poder in ["ninja", "eletrico"] else 1.0
	return ["salto2", 0, TAU * voltas * v, 40.0 if r.poder != "mini" else 16.0]
func _encaixa(n: String, i: int, x: float, y: float, d: int, e: float, rot: float) -> Vector2:
	var m: Dictionary = Dados.meta[n]; var u: Array = m.q[i % m.q.size()]; var k := float(m.k) * e; var c := Vector2(x, y) + (Vector2(u[2] * .5 - u[4], u[3] * .5 - u[5]) * k * Vector2(d, 1)).rotated(rot)
	var fk := .49 if n.begins_with("r13_") else .44
	var hx: float = (absf(cos(rot)) * u[2] + absf(sin(rot)) * u[3]) * k * fk; var hy: float = (absf(sin(rot)) * u[2] + absf(cos(rot)) * u[3]) * k * fk; var o := Vector2.ZERO; var my := r.y - 22 * e
	if f.duro_em(c.x + hx, my): o.x = minf(0, floorf((c.x + hx) / 48) * 48 - (c.x + hx))
	if f.duro_em(c.x - hx, my): o.x = maxf(0, ceilf((c.x - hx) / 48) * 48 - (c.x - hx)) if o.x == 0 else o.x * .5
	if f.duro_em(r.x, c.y + hy): o.y = minf(0, floorf((c.y + hy) / 48) * 48 - (c.y + hy))
	if f.duro_em(r.x, c.y - hy): o.y = maxf(0, ceilf((c.y - hy) / 48) * 48 - (c.y - hy)) if o.y == 0 else o.y * .5
	return o.clamp(Vector2(-34, -34), Vector2(34, 34))
var nd_d := 1.0
## quadro do nado: acompanha a braçada da física (força rápida, deslize devagar)
func _braca_q() -> float: var u := 1.0 - float(r.braca) / Ricky.BRACA; return fposmod(2.0 + 8.0 * (u * 1.25 if u < .4 else .5 + (u - .4) * .8333), 8.0)
func _giro_n() -> float: return nd_d if absf(nd_d) > .8 else .8 * signf(nd_d if nd_d != 0 else 1.0)
func _turbo(n: String, i: int, p: Vector2, d: float, rot: float) -> void:
	var m: Dictionary = Dados.meta[n]; var b: Array = m.bico[i % m.bico.size()]; var k := float(m.k); var t := deg_to_rad(-float(b[2])); var bo := p + Vector2(float(b[0]) * k * d, float(b[1]) * k).rotated(rot); var an := Vector2(sin(t) * d, cos(t)).rotated(rot).angle()
	turbo_f = lerpf(turbo_f, (.55 if Vector2(r.vx, r.vy).length() > 300 else 0.0) * (absf(d) * absf(d)), .14 if absf(d) > .95 else .35); var l := 128.0 * turbo_f * (1.0 + .16 * sin(q * 1.7) + .08 * sin(q * 2.9)); var g := 9.0 + 13.0 * turbo_f
	if turbo_f > .2: draw_set_transform(bo, an)
	for z in (3 if turbo_f > .2 else 0):
		var ll: float = l * [1.0, .74, .42][z]; var gg: float = g * [1.0, .66, .34][z]; var np := maxi(2, int(ll / 6.0)); var cc: Color = [Color("1c78d8"), Color("58c8ff"), Color.WHITE][z]
		for w in np: var u := float(w) / np; draw_rect(Rect2(roundf(u * ll / 1.5) * 1.5, roundf((sin(q * .9 - w * .9) * 2.4 * u - gg * .5 * (1.0 - u * .72)) / 1.5) * 1.5, ll / np + 1.5, gg * (1.0 - u * .72)), Color(cc, .92 - u * .5))
	for w in (4 if turbo_f > .2 else 0): var u := fmod(q * .045 + w * .25, 1.0); draw_rect(Rect2(u * (l + 26), sin(w * 2.4 + q * .3) * g * (.4 + u * .7) - 1.5, 3.6, 3.6), Color(.9, 1, 1, (1 - u) * minf(1.0, turbo_f * 2.2)))
	draw_set_transform(Vector2.ZERO); if turbo_f > .2: brilha.append([bo + Vector2.from_angle(an) * l * .4, Color(.4, .85, 1), 60.0 + 70.0 * turbo_f, .18 + .16 * turbo_f])
	if not mudo and not pausado and q != turbo_q and q % (3 if turbo_f > .7 else (7 if turbo_f > .3 else 18)) == 0: turbo_q = q; var v := Vector2.from_angle(an + sin(q * 1.3) * .35); fx.append({"k": "bolha", "x": bo.x + v.x * l * .8, "y": bo.y + v.y * l * .8, "vx": v.x * 60, "vy": v.y * 30 - 34.0, "t": 0, "d": 34, "r": q % 3, "c": Color.WHITE})
func _jato() -> void:
	if jato <= 0: return
	jato -= 1
	if not r.molhado or r.poder != "submarino": jato = 0; return
	if jato % 2 == 0: tiros.append({"k": "jato", "x": r.x + r.dir * 40, "y": r.y - 28 + sin(jato * 1.7) * 3, "vx": r.dir * 760.0 + r.vx * .5, "vy": sin(jato * 2.3) * 22.0, "g": 0.0, "t": 0, "v": 26, "meu": true, "p": jato})
	if not mudo and jato % 3 == 0: fx.append({"k": "bolha", "x": r.x + r.dir * 46, "y": r.y - 26, "vx": r.dir * 90.0, "vy": -40.0, "t": 0, "d": 40, "r": jato % 3, "c": Color.WHITE})
## xingamentos do Trollzito: os leves saem inteiros, os pesados saem com o bipe da censura
const XINGA := [["LIXO!", "tz_lixo"], ["#$@%!", "tz_bip"], ["FLOPOU!", "tz_flopou"], ["C*@#%!", "tz_bip"], ["NOOB!", "tz_noob"], ["RUIM!", "tz_ruim"], ["P#$@!", "tz_bip"], ["CHATO!", "tz_chato"], ["F%#*!", "tz_bip"], ["PERDEU!", "tz_perdeu"]]
var nx := 0
func xinga(x: float, y: float, vx: float, vida: int, fala_ := true) -> void:
	var p: Array = XINGA[nx % XINGA.size()]; nx += 1; var t := tiro("xinga", x, y, vx, 0, 0, vida); t.s = p[0]; t.lw = Dados.fonte.get_string_size(p[0], HORIZONTAL_ALIGNMENT_LEFT, -1, 27).x * .5 + 8; t.y -= 3
	if fala_: som(p[1])
## efeito desenhado em 6 quadros (fx_gelo, fx_raio, fx_corte, fx_terra, fx_luz, fx_boom, fx_fruta, fx_grito, fx_agua, fx_sombra)
func efeito(n: String, x: float, y: float, e := 1.0, dr := 1, d := 24) -> void:
	if not mudo: fx.append({"k": "ef", "n": n, "x": x, "y": y, "vx": 0.0, "vy": 0.0, "t": 0, "d": d, "e": e, "dr": dr, "r": 1, "c": Color.WHITE})
const FIM_T := {"t_magma": "fx_boom", "t_rocha": "fx_boom", "t_laser": "fx_raio", "t_raio": "fx_raio", "t_olhar": "fx_raio", "t_peixe": "fx_agua", "t_neve": "fx_gelo", "t_sorvete": "fx_gelo", "t_caco": "fx_gelo", "fogo": "fx_boom", "furia_p": "fx_boom", "bomba": "fx_boom", "tiro_verm": "fx_boom", "nucleo": "fx_boom", "bola_gelo": "fx_gelo", "neve": "fx_gelo", "cristal_gelo": "fx_gelo", "bola_raio": "fx_raio", "tiro_azul": "fx_raio", "hate": "fx_raio", "bolha": "fx_agua", "jato": "fx_agua", "lagrima": "fx_agua", "lenco": "fx_luz", "moedao": "fx_luz", "pena": "fx_luz", "nota": "fx_luz", "mic": "fx_luz", "orbe_h": "fx_sombra", "olho_t": "fx_sombra", "tiro_roxo": "fx_sombra", "morango": "fx_fruta", "semente": "fx_fruta", "geleia": "fx_fruta", "t_torta": "torta_fim"}
const ESP := {"": "fx_grito", "nuvem": "fx_grito", "cabeludo": "fx_boom", "gelo": "fx_gelo", "eletrico": "fx_raio", "ninja": "fx_corte", "blindado": "fx_terra", "gigante": "fx_terra", "mineiro": "fx_terra", "capa": "fx_corte", "submarino": "fx_agua", "mini": "fx_luz"}
## golpe especial: acerta quem estiver perto e apaga os tiros ao redor
func _cq_combo() -> void: if not mudo: Conquistas.maior("combo", combo)
func _cq(c: String) -> void: if not mudo: Conquistas.soma(c)
var sup: Super = null; var esp_usos := 0
func _especial(p: String) -> void:
	esp_usos += 1; r.esp_fim = esp_usos >= Super.USOS; sup = Super.novo(self, p if Super.TAB.has(p) else "")
var brilha_esp := 0
func _fim_tiro(t: Dictionary) -> void:
	if t.k in ["fogo", "bola_gelo", "bola_raio"]: # estouro próprio, com fumacinha e fagulhas
		if not mudo: fx.append({"k": "ef", "n": t.k + "_x", "x": t.x, "y": t.y, "vx": 0.0, "vy": 0.0, "t": 0, "d": 20, "e": 1.0, "dr": 1 if t.vx >= 0 else -1, "r": 1, "c": Color.WHITE}); fx.append({"k": "ef", "n": "puf", "x": t.x, "y": t.y + 10, "vx": 0.0, "vy": -24.0, "t": -10, "d": 24, "e": .9, "dr": 1, "r": 1, "c": Color.WHITE})
		faisca(t.x, t.y, {"fogo": Color(1, .7, .2), "bola_gelo": Color(.7, .95, 1), "bola_raio": Color(1, .95, .4)}[t.k], 7, 210); return
	var n: String = "fx_fruta" if (t.k.begins_with("fruta_") or t.k.begins_with("presente_")) else FIM_T.get(t.k, ""); if n != "": efeito(n, t.x, t.y + (14 if n in ["fx_boom", "fx_gelo", "fx_fruta", "fx_agua"] else 0), .55 if not t.k in ["fruta_abacaxi", "bomba", "t_torta"] else .9, 1 if t.vx >= 0 else -1, 18)
func explode(x: float, y: float, raio: float) -> void:
	efeito("fx_boom", x, y + 36, 1.0 if raio > 0 else .7); som("impacto"); faisca(x, y, Color(1, .7, .2), 16, 320); if not mudo: fx.append({"k": "bum", "x": x, "y": y, "vx": 0.0, "vy": 0.0, "t": 0, "d": 18, "r": maxf(raio, 50), "c": Color(1, .8, .3)})
	if raio > 0 and Vector2(r.x - x, r.y - 30 - y).length() < raio + 10: machuca("explosao")
## para que lado o item da caixa cai: um vão livre com chão de verdade embaixo, de preferência do lado do Riky
func _queda_item(x: int, y: int) -> Dictionary:
	var l := 1 if r.x > x * 48 + 24 else (-1 if r.x < x * 48 + 23 else r.dir)
	for n in 4: # caixa cercada de outras caixas: o item pula por cima delas até o primeiro vão
		for s in [l * (n + 1), -l * (n + 1)]:
			var livre := true; for z in range(1, n + 2): livre = livre and not f.duro_em((x + signi(s) * z) * 48 + 24, y * 48 - 10)
			if not livre or f.duro_em((x + s) * 48 + 24, y * 48 + 20): continue
			for k in range(y, mini(f.alt, y + 9)):
				var c := f.em(x + s, k)
				if c in [Fase.LAVA, Fase.ESPINHO]: break
				if Fase.duro(c) or c == Fase.PLAT or c in [Fase.RAMPA_D, Fase.RAMPA_E]: return {"cai": s, "x1": (x + s) * 48.0 + 24, "y1": k * 48.0 - 4 + (24 if c in [Fase.RAMPA_D, Fase.RAMPA_E] else 0)}
	return {}
func item(k: String, x: float, y: float, vy := -260.0) -> void: itens.append({"k": k, "x": x, "y": y, "vy": vy, "t": 0, "y0": y})

func machuca(de := "") -> void:
	if r.inv > 0 or r.estrela > 0 or estado != "joga": return
	if r.congel > 0: Nascente.solta_gelo(self); r.inv = 50; return # o gelo aguenta o golpe no lugar dele
	if escudo and not anjo: escudo = false; r.inv = 80; som("quebra"); faisca(r.x, r.y - 40, Color(1, .5, .6), 22, 300); efeito("fx_luz", r.x, r.y - 38, 1.3); return
	danos += 1; causa = de
	if anjo: # quem tem torcida não cai: um Pix sempre levanta o Rickanjo
		cor -= 1; r.inv = 100; r.vx = -r.dir * 200; treme = 6; som("dano"); faisca(r.x, r.y - 40, Color(1, .9, .5), 14)
		if cor <= 0: var px: Array = [["mãe_do_riky", "1,00", "Levanta, filho!"], ["haterzinho", "0,50", "Nem ligo. Levanta."], ["trollzito", "5,00", "força, ricky"], ["ragegamer", "7,00", "FOI LAG! SEGUE!"]][pixs % 4]; pixs += 1; cor = 3; r.inv = 200; som("pix"); fala("%s (Pix de R$ %s)" % [px[2], px[1]], px[0])
		return
	if r.poder == "gigante" and not de in ["lava", "buraco"]: r.forma_t = maxi(1, r.forma_t - 240); r.inv = 50; som("bloco"); return
	if r.poder == "blindado" and not r.racha: r.racha = true; r.inv = 90; som("quebra"); caco(r.x, r.y - 40, Color(.6, .6, .65)); return
	if r.poder != "": r.poder = ""; r.racha = false; som("perde"); faisca(r.x, r.y - 34, Color(1, .4, .3), 14)
	else: cor -= 1; som("dano")
	r.inv = 110; r.voo = 0; r.vx = -r.dir * 170; r.vy = -380; r.escada = false; treme = 6; r.chao = false; r.plat = null
	if cor <= 0: morre(de)
var pixs := 0; var caiu := false; var pousou := 0
var lava_y := INF
func _topo_lava() -> float:
	var lx := floori(r.x / 48); var ly := floori((r.y - 14) / 48)
	while ly > 0 and f.em(lx, ly - 1) == Fase.LAVA: ly -= 1
	return ly * 48.0 + 6
func morre(de := "") -> void:
	if estado != "joga": return
	if anjo: r.y = arena_y() - 160; r.vy = 0; cor = 3; return
	lava_y = INF
	if de == "lava": lava_y = _topo_lava()
	causa = de; estado = "morto"; et = 0; caiu = r.y > f.alt * 48 - 40 or de in ["lava", "buraco"]; r.vy = -760 if caiu else -430; r.vx = 0; mortes += 1; _cq("mortes"); som("morre"); pousou = 0; r.voo = 0; r.chao = false; r.dir = r.dir if r.dir != 0 else 1; efeito("fx_luz", r.x, r.y - 40, 1.6)
	if not mudo: Som.perde(_faixa() if not (chefe and lutando) else "castelo")
## melhorias compradas nas lojas do mapa
## a moeda puxada pelo ímã corre até o Ricky
func _ima_puxa(i: int) -> void:
	var mi: Array = ima[i]; var dv := Vector2(r.x - mi[0], r.y - 36 - mi[1])
	if dv.length() < 26: ima.remove_at(i); moeda(mi[0], mi[1])
	else: dv = dv.normalized() * 11.0; mi[0] += dv.x; mi[1] += dv.y
var escudo := false
func _melhorias() -> void:
	r.triplo = Loja.tem("triplo"); r.rasteira = Loja.tem("rasteira"); r.pouso = Loja.tem("pouso"); r.pulmao = 3 if Loja.tem("folego") else 1; escudo = Loja.tem("escudo"); if Loja.tem("estrela") and not mudo: r.estrela = 300
func renasce() -> void:
	var np := Ricky.new(); am = {}; tr = {}; surp_ok = false; surp.clear(); chuva_m.clear(); apagao = 0; q = q - q % (Fase.PISCA * 2) + Fase.PISCA * 2; np.x = volta.x; np.y = volta.y; r = np; cor = Loja.coracoes(); estado = "joga"; et = 0; tiros.clear(); itens.clear(); lutando = false; anjo = false; liq = 0; conversou = false; marcas.clear(); raios.clear(); vento = 0; congela_t = 0; r.inv = 90; inim.clear(); novos.clear(); fila.clear(); chefe = null; frente = false; entra = 0; combo = 0; transf = 0; ima.clear()
	for e in f.inimigos: if e.x > volta.x - 900 or f.alt > 30: fila.append(Inimigo.novo(e.fam, e.x, e.y, e.g))
	fila.sort_custom(func(a, b): return a.x < b.x); _melhorias()
	for p in f.plats: p.cai = 0; p.vy = 0; if p.k == "Q": p.y = p.y0
	_restaura(); Engenho.zera(self)
	cam = _alvo(); titulo = 0
	if not mudo: Som.atual = ""; _ready_musica()
## depois de morrer, blocos quebrados, paredes, caixas e transformações voltam ao lugar (moedas e joias pegas continuam pegas)
func _restaura() -> void:
	var n := Fase.abre(f.id); if n == null or n.t.size() != f.t.size(): return
	for k in f.t.size():
		if n.t[k] == Fase.PORTAO and f.t[k] == 0: n.t[k] = 0 # portão já aberto com a chave continua aberto
	f.t = n.t; f.oc = n.oc; batidas.clear(); for g in gelos + nuvs: f.plats.erase(g)
	nuvs.clear()
	gelos.clear(); for i in mini(f.peds.size(), n.peds.size()): f.peds[i] = n.peds[i]
	for i in mini(f.molas.size(), n.molas.size()): f.molas[i] = n.molas[i]
func _ready_musica() -> void: Som.musica(_faixa()); Som.sala(f.info.tipo in ["caverna", "casa", "forte", "castelo"] or f.info.has("escuro")); Som.abaixa(1.0)
## cada tipo de lugar tem a sua música; à noite e nas fases de água a mesma região soa diferente
func _faixa() -> String:
	if anjo: return "rickanjo"
	var tp: String = f.info.tipo
	if tp in ["caverna", "casa", "forte", "castelo", "bonus", "secreta"]: return tp
	if tp == "ar": return "ceu"
	if f.info.get("hora", "") == "noite" and tp == "fase": return "noite"
	return tema if tema != "floresta" else "colinas"
## quanto a situação aperta: inimigos por perto, pouca vida, corrida disparada
var sub_t := 0
func _tensao() -> void:
	if q % 10 != 0: return
	var v := .0
	if chefe and chefe.morre == 0: v = 1.0 if chefe.fa > 0 or chefe.id == "rainhaf" else .8
	else:
		for e in inim: if e.morre == 0 and e.fere: var dd := absf(e.x - r.x) + absf(e.y - r.y) * .6; v = maxf(v, clampf(1.15 - dd / 520.0, 0, .85))
		if cor == 1: v = maxf(v, .7)
		if r.embalo >= Ricky.EMBALO: v = maxf(v, .75)
		if r.estrela > 0 or r.poder == "gigante": v = 1.0
		for jt in f.jatos: if absf(jt.x - r.x) < 260: v = maxf(v, .5)
	Som.tensao = v; Som.na_agua = r.molhado; var s_ag := 0 if chefe != null else 1; sub_t = mini(sub_t + 1, 9) if r.molhado else maxi(sub_t - 1, 0)
	if s_ag == 1 and estado == "joga" and not anjo and f.info.tipo != "bonus":
		if sub_t >= 5 and not Som.atual.begins_with("sub_"): Som.musica("sub_" + Som.atual if ResourceLoader.exists("res://som/m_sub_%s.ogg" % Som.atual) else "sub_geral", .7)
		elif sub_t == 0 and Som.atual.begins_with("sub_"): Som.musica(_faixa(), .9)
func vence(s: bool) -> void:
	estado = "venceu"; et = 0; seg = s; r.voo = 0; tiros.clear(); 
	if not mudo: Som.na_agua = false; Som.musica("vitoria" if chefe == null else "vitoria_chefe")
func _alvo() -> Vector2:
	var a := Vector2(r.x - tela.x * .5 + r.dir * 50 + clampf(r.vx * .12, -60, 60), cam.y)
	var py := r.y - 40 - cam.y
	if py < tela.y * .34: a.y = r.y - 40 - tela.y * .34
	elif py > tela.y * .72: a.y = r.y - 40 - tela.y * .72
	elif r.chao: a.y = lerpf(cam.y, r.y - 40 - tela.y * .66, .25)
	if chefe and chefe.morre > 0: a.x = lerpf(a.x, (r.x + chefe.x * 2) / 3 - tela.x * .5, .85) # a câmera acompanha a queda do chefe
	if chefe and not chefe.tron.is_empty() and chefe.ocupado() and lutando: a.x = maxf(a.x, minf(chefe.tron.x - tela.x * .70, r.x - tela.x * .12)) # conversa: o trono inteiro aparece, e o Riky também
	if lutando: a.x = clampf(a.x, minf(arena.x, (arena.x + arena.y - tela.x) * .5), maxf(arena.y - tela.x, (arena.x + arena.y - tela.x) * .5)); a.y = minf(arena_y() - tela.y * .73, r.y - 40 - tela.y * .16)
	if not lutando and absi(r.olha) > 22: a.y = r.y - 40 - tela.y * .66 + signf(r.olha) * minf(170.0, tela.y * .30)
	a.x = clampf(a.x, 0, maxf(0, f.larg * 48 - tela.x)); a.y = clampf(a.y, minf(0, f.alt * 48 - tela.y), f.alt * 48 - tela.y - 48); return a

var clarao := 0.0
func passo() -> void:
	clarao = maxf(0, clarao - .05)
	if (rev > 0 and rev < 112) or entra > 0: ctl = {"d": 0, "p": false, "c": entra > 0, "b": false, "u": false}; r.inv = maxi(r.inv, 2)
	q += 1; et += 1; Dados.jog.tempo += Ricky.DT
	if salvou > 0: salvou -= 1
	if not licoes.is_empty(): _licao()
	_jato(); _nuvens()
	if titulo > 0: titulo -= 1
	if dica_t > 0: dica_t -= 1
	if aprende > 0: aprende -= 1; if aprende == 0: diz(ENSINA[f.id]); aviso_t = 300
	if aviso_t > 0: aviso_t -= 1
	if treme > 0: treme -= 1
	if amassa > 0: amassa -= 1
	for i in range(fx.size() - 1, -1, -1):
		var p: Dictionary = fx[i]; p.t += 1; if p.t <= 0 and p.k in ["lasca", "migalha"]: continue
		p.x += p.vx / 60; p.y += p.vy / 60; if p.k == "conf": p.vy = minf(p.vy + 13, 95.0); p.vx *= .972
		if p.k in ["lgelo", "migalha", "torrao"]: p.vy += 22
		elif p.k == "bdp": Bundada.anda(p, f)
		elif p.has("g"): p.vy += p.g
		if p.k == "pedaco": Trono.anda_pedaco(p, f)
		if p.k == "lasca": p.vy += 21; if p.vy > 0 and p.vy < 900 and p.t < p.d - 14 and f.duro_em(p.x, p.y + 6): p.vy *= -.38; p.vx *= .55; p.g *= .5
		if p.t > p.d: fx.remove_at(i)
	if estado == "morto": _solta_poder(et)
	if estado == "morto" and causa == "lava" and lava_y < INF: # no líquido gelado ele vira bloco e boia; na lava sai pulando queimado e afunda
		if et > 18:
			r.vy = minf(r.vy + 26, 640); r.y += r.vy / 60
			if r.vy > 0 and r.y >= lava_y + 12:
				if pousou == 0 or pousou == 1 and _morte18() != "m18_gela":
					pousou += 1; r.vy = -430.0 if _morte18() != "m18_gela" else 0.0; r.y = lava_y + 12; faisca(r.x, lava_y, COR_LIQ[palco.w].lightened(.3), 18, 300); som("agua" if _morte18() == "m18_gela" else "fogo"); treme = 5
				if r.vy >= 0: r.vy = 0.0; r.y = lava_y + 16 + sin(et * .07) * 3.0 if _morte18() == "m18_gela" else minf(r.y, lava_y + 12 + maxf(0, et - 110) * .9)
		if et == 165 or mudo and et == 110: et = 215; acabou.emit("morreu", false, 0)
		return
	if estado == "morto":
		var mk_ := _morte18() if not caiu else ""
		if mk_ != "": Derrota.passo(self, mk_)
		elif et > 20 and (caiu or not r.chao):
			r.vy = minf(r.vy + (21 if caiu else 26), 620 if caiu else 900); var ny := r.y + r.vy / 60; if not caiu: r.x -= r.dir * 1.1 if not f.duro_em(r.x - r.dir * 26, r.y - 30) else 0.0
			var ch := f.chao(r.x, r.y - 20, 3) if not caiu and r.vy > 0 else INF
			if ch < INF and ny >= ch: ny = ch; r.chao = true; pousou = et; r.vy = 0; som("impacto"); poeira(r.x, r.y, 5); treme = 5
			r.y = ny
		if et == (135 if caiu else 215) or mudo and et == 110 or et > 60 and et < 200 and (ctl.p or ctl.c) and not caiu and (et - pousou > 70 and r.chao or _morte18() == "m18_afoga" and et > 90): et = 215; acabou.emit("morreu", false, 0)
		return
	if estado == "venceu":
		r.estrela = 0; r.agachado = false; if et < 70 or not r.chao: r.passo({"d": 0, "p": false, "c": false, "b": false, "u": false}, f); r.eventos.clear()
		if et in [6, 60]: confete(r.x, r.y - 70)
		if et in [10, 34, 58] and not mudo: Morte.solta(self, "px_festa", r.x + [-130, 120, 0][(et - 10) / 24], r.y - [150, 190, 230][(et - 10) / 24], 44)
		if et == 40 and chefe == null and not mudo: Som.voz("ricky", VIVA[(int(Dados.jog.moedas) + f.id.hash()) % 3])
		if et % 14 == 0 and et < 150: faisca(r.x + rng.randf_range(-90, 90), r.y - rng.randf_range(70, 150), Color(CONF[rng.randi() % 6]), 4, 90)
		if et in [84, 99, 114] and (pego >> ((et - 84) / 15)) & 1: som("joia")
		if et == 215: Dados.jog.coracoes = maxi(cor, 1); Dados.jog.poder = poder_salvo(); acabou.emit("venceu", seg, pego)
		cam = cam.lerp(_alvo(), .1); return
	if transf > 0:
		transf -= 1; return
	if dito_t > 0: dito_t -= 1
	if not mudo: _parado()
	if congela_t > 0:
		congela_t -= 1; return
	r.empurra = sopro() * 14.0 if not r.molhado else 0.0
	if sup != null and sup.parado(): ctl = {"d": 0, "p": false, "c": false, "b": false, "u": false}
	if f.bate_pisca(q): som("clique"); _desprende() # o bloco pode ter nascido em volta dele
	if tempo_p == 0: f.move_plats(q)
	else: for p in f.plats: p.vx = 0.0; p.vy = 0.0 # a ampulheta parou tudo
	Nascente.passo(self); Engenho.passo(self)
	if not flor.is_empty(): flor.p = ctl.p; flor.c = ctl.c; flor.dd = ctl.d; ctl = {"d": 0, "p": false, "c": false, "b": false, "u": false}
	r.passo(ctl, f); _eventos(); Engenho.depois(self); Nascente.mundo(self); Nascente.marca(self); _sons_corpo(); if tempo_p == 0: _canhoes()
	_flores(); _treno(); _ameaca(); _surpresas()
	if lutando: r.x = clampf(r.x, arena.x + 18, arena.y - 18)
	if anjo: r.y = maxf(r.y, arena_y() - 300)
	if liq > 0: _luz_liq()
	r.x = maxf(r.x, 16)
	if (r.esp_dano or r.esp_lado != 0) and r.inv == 0 and estado == "joga": # furou: salta para fora, para o lado de onde veio
		var la := -r.esp_lado if r.esp_lado != 0 else -r.dir; machuca("espinho"); if estado == "joga": r.vy = -470.0; r.vx = la * 250.0; r.trava = maxi(r.trava, 14); r.chao = false
	var cx := floori(r.x / 48); var cy := floori((r.y - 6) / 48)
	if f.em(cx, floori((r.y - 14) / 48)) == Fase.LAVA: if r.estrela == 0: cor = 0; morre("lava")
	if r.y > f.alt * 48 + 90: cor = 0; morre("buraco"); return
	for jt in f.jatos: if not mudo and absf(jt.x - r.x) < 500 and (q + jt.f) % 180 == 125: som(Nascente.SOM[mundo_nasc()], 1.0 if absf(jt.x - r.x) < 260 else .92)
	_perigos()
	if not mudo: _tensao()
	if not chuva_m.is_empty(): _chuva_moedas()
	_coleta(cx, cy)
	if tempo_p > 0: _itens(); _chefe()
	elif sup != null and sup.para_tempo(): _itens()
	else:
		_inimigos(); _tiros(); _itens(); if sup == null or not sup.prende_chefe(): _chefe()
	if sup != null: if estado != "joga" or rev > 0 or liq != 0 or sup.passo(self): sup = null
	if sup == null and espera_f != "": var ef := espera_f; espera_f = ""; if estado == "joga": veste(ef, espera_g)
	var al := _alvo(); cam = Vector2(lerpf(cam.x, al.x, .16), lerpf(cam.y, al.y, .12)); cam.x = clampf(cam.x, 0, maxf(0, f.larg * 48 - tela.x))

## ficou parado? o Ricky tira o videogame do bolso e joga até você voltar
const OC := 360
var ocio := 0; var ocio_fim := 0
func _parado() -> void:
	var quieto: bool = r.chao and absf(r.vx) < 6 and ctl.d == 0 and not ctl.p and not ctl.c and not ctl.b and not ctl.u and chefe == null and r.inv == 0 and not r.molhado and not anjo and not filme
	if quieto: for e in inim: if e.morre == 0 and absf(e.x - r.x) < 230: quieto = false
	if not quieto:
		if ocio > OC: som("item", 1.4)
		ocio = 0; ocio_fim = 0; return
	ocio += 1; var k := ocio - OC
	if k == 1: som("item")
	if ocio_fim > 0: ocio_fim -= 1; return
	if k > 40 and k % 27 == 0 and rng.randf() < .8: som(["mini_pulo", "mini_ponto", "mini_pulo", "mini_tiro", "mini_ponto", "mini_bate"][rng.randi() % 6], [.89, 1.0, 1.12, 1.26][rng.randi() % 4])
	if k > 0 and k % 620 == 0: ocio_fim = 110; som("mini_vence" if (k / 620) % 3 != 0 else "mini_perde")
## avisos no chão e raios dos chefes
func _aviso_cai(m: Dictionary) -> void:
	m.t += 1
	if not m.has("fx"): return
	if m.t == 54: Morte.solta(self, m.fx, m.x, m.y + 6, 44, 1.35 if m.fx == "px_raio" else 1.1); som("raio" if m.fx == "px_raio" else "ch_erup"); treme = maxi(treme, 6); brilha.append([Vector2(m.x, m.y - 80), Color(.7, .9, 1) if m.fx == "px_raio" else Color(1, .55, .15), 260.0, 1.0])
	if m.t > 56 and m.t < 67 and estado == "joga" and absf(r.x - m.x) < 27 and r.y > m.y - 230: machuca("raio" if m.fx == "px_raio" else "fogo")
func _perigos() -> void:
	for i in range(marcas.size() - 1, -1, -1): _aviso_cai(marcas[i]); if marcas[i].t > (62 if not marcas[i].has("fx") else 70): marcas.remove_at(i)
	for i in range(raios.size() - 1, -1, -1):
		var l: Dictionary = raios[i]; l.t += 1
		if l.t == 38: som("agua" if l.has("agua") else "raio"); treme = 5
		if l.t > 38 and l.t < 60 and estado == "joga" and (r.x - l.x) * l.dir > 0 and r.y > l.y - 14 and r.y - r.h < l.y + 14: machuca("laser")
		if l.t > 66: raios.remove_at(i)
var som_y := 0.0; var som_x := 0.0; var voo_a := 0
## sons que vêm do corpo: passo pesado, degrau de escada, mão raspando na parede, capa no ar, asas
func _sons_corpo() -> void:
	if r.escada:
		if absf(r.y - som_y) > 30: som_y = r.y; som("tr_escada")
	else: som_y = r.y
	if r.chao and r.ras == 0 and r.poder in ["gigante", "blindado", "mineiro"]:
		if absf(r.x - som_x) > (78 if r.poder == "gigante" else 60): som_x = r.x; som("tr_passo_g" if r.poder == "gigante" else "tr_passo_m", 1.0 if r.poder != "mineiro" else 1.3)
	elif not r.chao: som_x = r.x
	if r.parede != 0 and r.vy > 60 and q % 12 == 0: som("tr_raspa")
	if r.voo != voo_a and r.voo in [Ricky.Voo.PLANANDO, Ricky.Voo.MERGULHO]: som("tr_plana", 1.0 if r.voo == Ricky.Voo.PLANANDO else 1.35)
	voo_a = r.voo
	if r.poder == "rickanjo" and not r.chao and q % 34 == 0: som("tr_asas")
	if r.poder == "nuvem" and not r.chao and absf(r.vy) < 90 and q % 50 == 0: som("tr_flutua")
func _eventos() -> void:
	if r.solo == 5 and r.calor > .45 and q % (10 if r.calor < .75 else 5) == 0: poeira(r.x + (q % 3 - 1) * 9, r.y - 4, 1); faisca(r.x, r.y - 6, Color("ff8a28"), 2, 90) # o sapato fumega antes de queimar
	if r.solo == 2 and r.afunda > .35 and q % 12 == 0: poeira(r.x + (q % 5 - 2) * 8, r.y, 1)
	var ev := r.eventos; r.eventos = []
	for e in ev:
		match e[0]:
			"som": som(e[1])
			"poeira": if q % 3 == 0: poeira(e[1], e[2], 1)
			"pousa" when r.poder in ["blindado", "gigante"] and e[1] > 300: # o peso levanta poeira e pedrinha dos dois lados
				combo = 0; amassa = 6; som("pousa"); if e[1] > 520: som("impacto", 1.25); treme = maxi(treme, 5 if r.poder == "blindado" else 8)
				for z in 4: poeira(r.x + (z - 1.5) * 18, r.y, 2)
				if not mudo:
					for l in [-1, 1]: for z in 2: fx.append({"k": "ef", "n": "puf", "x": r.x + l * (20 + z * 14), "y": r.y + 4, "vx": l * (90.0 - z * 30), "vy": -18.0 - z * 14, "t": -z * 3, "d": 26, "e": 1.0 + z * .25, "dr": l, "r": 1, "c": Color(.86, .78, .68)})
					for z in 4: var l_ := -1 if z < 2 else 1; Bundada._pedra(self, r.x + l_ * (14 + (z % 2) * 10), r.y - 8, l_ * rng.randf_range(50, 140), -rng.randf_range(150, 290), 1 + z % 2, rng.randf_range(.5, .8), 46)
			"pousa": combo = 0; amassa = 6 if e[1] > 380 else 0; if e[1] > 380: poeira(r.x, r.y, 3); som("pousa")
			"cabeca": vem_de = 0; bate(e[1], e[2], 0)
			"engole": machuca("areia"); r.vy = -620.0; som("ch_murcha"); for z in 10: poeira(r.x + z * 7 - 35, r.y, 1)
			"queima_pe": machuca("calor"); r.vy = -560.0; som("fogo"); efeito("fx_fogo", r.x, r.y - 6, .8)
			"pisa_solo": match int(e[1]):
				1: som("ch_murcha", 1.5); faisca(r.x, r.y - 4, Color("7c5028"), 7, 130)
				2: poeira(r.x, r.y, 2)
				3: som("ab_desliza", 1.3)
				4: som("ab_nuvem", .7)
				5: som("fogo", 1.6); faisca(r.x, r.y - 4, Color("ffa030"), 6, 150)
				6: som("ab_nuvem"); poeira(r.x, r.y, 3)
				7: som("ab_cristal", 1.4); faisca(r.x, r.y - 4, Color("a0f4ff"), 6, 150)
			"solo": if e[1] in [1, 4]: faisca(r.x, r.y - 4, Color("7c5028") if e[1] == 1 else Color("c8c4dc"), 8, 170)
			"parede": if r.poder in ["blindado", "gigante"]: bate(e[1], e[2], 2)
			"fogo":
				if e[1] == "rickanjo":
					if liq != 0 or chefe == null: continue
					var al := Vector2(chefe.x, chefe.y - chefe.h * .5) - Vector2(r.x, r.y - 40); r.dir = 1 if al.x > 0 else -1; al = al.normalized() * 640; tiros.append({"k": "pena", "x": r.x + r.dir * 24, "y": r.y - 40, "vx": al.x, "vy": al.y, "g": 0.0, "t": 0, "v": 80, "meu": true}); som("tr_pena"); continue
				if e[1] == "nuvem": # nuvenzinha de tempestade: vai rolando devagar e solta um raio em quem estiver embaixo
					var nn := 0; for t in tiros: if t.k == "nuvinha": nn += 1
					if nn < 2: tiros.append({"k": "nuvinha", "x": r.x + r.dir * 26, "y": r.y - (58 if not r.molhado else 30), "vx": r.dir * (250.0 + absf(r.vx) * .5), "vy": 0.0, "g": 0.0, "t": 0, "v": 120, "meu": true, "z": 0, "n": 0, "alt": 0.0}); som("tr_nuvem")
					continue
				var n := 0; var k: String = {"cabeludo": "fogo", "gelo": "bola_gelo", "eletrico": "bola_raio", "submarino": "bolha"}[e[1]]
				for t in tiros: if t.meu: n += 1
				var reto := k in ["bola_raio", "bolha"]
				if k == "bolha" and r.molhado: jato = 18; r.lanca = 18; som("tr_bolha", .7); som("agua"); r.vx -= r.dir * 90.0; continue # debaixo d'água o Submarino solta um jato forte
				if n < 3: tiros.append({"k": k, "x": r.x + r.dir * 22, "y": r.y - (40 if not r.molhado else 22), "vx": r.dir * ((430 if not reto else 520) + absf(r.vx) * .4), "vy": 0.0 if reto else 120.0, "g": 0.0 if reto else 1900.0, "t": 0, "v": 60 if reto else 110, "meu": true}); som({"fogo": "tr_fogo", "bola_gelo": "tr_gelo", "bola_raio": "tr_raio", "bolha": "tr_bolha"}[k])
			"nuvem": _cria_nuvem()
			"soco": _soco()
			"golpe_baixo": _golpe_baixo()
			"socos": _socos(e[1])
			"especial": _especial(e[1])
			"agua" when r.poder == "eletrico" and sup == null:
				clarao = 1.0; treme = 12; som("raio"); som("agua"); som("perde"); congela_t = maxi(congela_t, 5); r.poder = ""; r.inv = maxi(r.inv, 70); r.vy = -240.0; faisca(r.x, r.y - 30, Color(1, .95, .4), 34, 420); efeito("fx_agua", r.x, r.y - 8, 1.1); brilha.append([Vector2(r.x, r.y - 30), Color(.8, .95, 1), 420.0, 1.0]); diz("Curto-circuito! Raio e água não combinam.")
				if not mudo: Morte.solta(self, "px_choque", r.x, r.y - 30, 30, 1.6)
				for i in inim: if i.morre == 0 and absf(i.x - r.x) < 260 and f.molhado(i.x, i.y - 10) != 0: i.leva(self, "raio", 3)
			"agua": efeito("fx_agua", r.x, r.y - 8, .9); som("agua"); faisca(r.x, r.y - 40, Color(.6, .9, 1), 10, 160)
			"sufoca": diz("Sem fôlego! Suba para respirar."); r.inv = 0; machuca("falta de ar")
			"volta": r.poder = r.antes; r.antes = ""; som("perde"); faisca(r.x, r.y - 40, Color(.7, .5, 1), 16)
			"salto2": fumaca(r.x, r.y)
			"impulso": fumaca(r.x, r.y + 4); treme = 3; faisca(r.x, r.y, Color(1, 1, 1), 7, 190)
			"rastro": if not mudo: fx.append({"k": "ef", "n": "puf", "x": r.x - r.dir * 6 + rng.randf_range(-7, 7), "y": r.y + 12, "vx": 0.0, "vy": 26.0, "t": 0, "d": 22, "e": rng.randf_range(.7, 1.0), "dr": 1 if q % 2 else -1, "r": 1, "c": Color.WHITE})
			"bundada":
				Bundada.ativa = true; Bundada.cai(self); var ra := Bundada.raio(r.poder)
				var by := floori((r.y + 6) / 48); for bx in ([floori((r.x - 10) / 48), floori((r.x + 10) / 48)] if floori((r.x - 10) / 48) != floori((r.x + 10) / 48) else [floori(r.x / 48)]): vem_de = 1; bate(bx, by, 1); vem_de = 0
				for i in inim: if i.morre == 0 and i.gelo > 0 and absf(i.x - r.x) < ra * .75 + i.w * .5 and absf(i.y - r.y) < 60: _quebra_gelo(i)
				for i in inim: if i.morre == 0 and absf(i.x - r.x) < ra + i.w * .5 and absf(i.y - r.y) < 40: i.leva(self, "pisao" if i.pisa else "capa", 1)
				Bundada.ativa = false
			"impacto": treme = 10; som("impacto"); for i in inim: if absf(i.x - r.x) < 150 and absf(i.y - r.y) < 110: i.leva(self, "capa", 2)

## forca 0 = cabeçada, 2 = quebra pedra
func bate(x: int, y: int, forca: int) -> void:
	var c := f.em(x, y); var px := x * 48 + 24; var py := y * 48 + 24
	if c == Fase.CHAO_F and forca >= 1: # chão rachado cede com a bundada ou o soco de pedra
		som("quebra"); som("segredo"); treme = 9; for z in f.desvenda(x, y): caco(z.x * 48 + 24, z.y * 48 + 24, Color.WHITE)
		return
	if c < Fase.TIJOLO or c > Fase.PEDRA: return
	if c == Fase.TIJOLO and (r.poder != "" and r.poder != "mini" or forca >= 1) or c == Fase.PEDRA and forca == 2: f.poe(x, y, 0); caco(px, py, Color.WHITE, "bloco_" + tema, 3 if c == Fase.TIJOLO else 4); som("quebra")
	elif c == Fase.CAIXA: f.poe(x, y, Fase.USADA); moeda(px, py, vem_de if not f.duro_em(px, py + (48 if vem_de == 1 else -48)) else 2); batidas[y * f.larg + x] = 10
	elif c == Fase.CAIXA_P:
		f.poe(x, y, Fase.USADA); batidas[y * f.larg + x] = 10; var l: PackedStringArray = f.info.get("poder", "cabeludo").split(","); var k: String = f.dentro.get(y * f.larg + x, l[(x * 5 + y) % l.size()])
		if r.poder == "" and cor < 2: k = "coracao" if npoder % 2 == 0 else k
		npoder += 1
		if vem_de == 1 and not f.duro_em(px, py + 48): # bundada: o prêmio sai por baixo e cai até o chão
			item(k, px, (y + 1) * 48 + 40, 0.0); var yc := f.chao(px, (y + 1) * 48 + 6, 9); itens[-1].merge({"cai": 1, "x1": px, "y1": maxf((y + 1) * 48 + 40, yc - 4) if yc < INF else (y + 1) * 48.0 + 40})
		else: item(k, px, y * 48); itens[-1].merge(_queda_item(x, y))
		som("item")
	else: batidas[y * f.larg + x] = 10; som("bloco")
	for i in inim: if absf(i.x - px) < 34 and absf(i.y - y * 48) < 8: i.leva(self, "soco")
## soco: quebra na frente; com BAIXO, embaixo; com CIMA, em cima
func _abre_falsa(x: float, y: float) -> bool:
	var a := floori(x / 48); var b := floori(y / 48)
	if f.em(a, b) != Fase.FALSA: return false
	som("quebra"); som("segredo"); treme = 8; for c in f.desvenda(a, b): caco(c.x * 48 + 24, c.y * 48 + 24, Color.WHITE)
	return true
## sequência de socos do Ricky normal
func _socos(n: int) -> void:
	var al := 1.0 if r.poder != "mini" else .5; var px: float = r.x + r.dir * [0, 44, 44, 52][n] * al; var py: float = r.y - [0, 38, 38, 42][n] * al; var pegou := false
	som("asa" if n < 3 else "corte", 1.5 if n < 3 else 1.1)
	for y in [-20, -52]: if _abre_falsa(r.x + r.dir * (r.w * .5 + 30), r.y + y): pegou = true
	for i in inim:
		if i.morre > 0 or i.gelo > 0 and false or (i.x - r.x) * r.dir < -10 or absf(i.x - r.x) > (50 if n < 3 else 62) * al + i.w * .5 or i.y - i.h > r.y - 8 or i.y < r.y - (62 if n < 3 else 92) * al: continue
		i.inv = 0 if i.inv < 14 else i.inv
		if i.gelo > 0: _quebra_gelo(i); pegou = true; continue
		if i.leva(self, "soco", 1 if n < 3 else 2):
			pegou = true
			if i.morre == 0 and not i.voa: i.vx = r.dir * (90 if n < 3 else 320)
	if chefe and chefe.morre == 0 and (chefe.x - r.x) * r.dir > -10 and absf(chefe.x - r.x) < 56 * al + chefe.w * .5 and absf(chefe.y - r.y) < 90 and n == 3: pegou = chefe.leva(self, "soco") or pegou
	if pegou:
		som("impacto" if n >= 3 else "acerta", 1.25); treme = [0, 3, 3, 5, 9][n]; congela_t = maxi(congela_t, [0, 2, 2, 3, 6][n]); faisca(px, py, Color(1, .9, .45), [0, 6, 6, 10, 18][n], 200 + n * 40); if n == 4: efeito("fx_boom", px, py + 26, .7)
## arco rente ao chão: acerta quem estiver na frente, baixo, e empurra
func _golpe_baixo() -> void:
	var al := 1.35 if r.poder == "gigante" else (.55 if r.poder == "mini" else 1.0); var pegou := false; som("tr_golpe", .85)
	if not mudo: fx.append({"k": "arco", "x": r.x + r.dir * 20 * al, "y": r.y - 14 * al, "vx": 0.0, "vy": 0.0, "t": 0, "d": 19, "r": 46.0 * al, "dr": r.dir, "c": {"cabeludo": Color("ffa030"), "gelo": Color("a0f0ff"), "eletrico": Color("ffe94a"), "submarino": Color("6ad0ff"), "ninja": Color("ff6a7a"), "mineiro": Color("ffc86a"), "rickanjo": Color("ffe9a0")}.get(r.poder, Color(1, 1, 1))}); poeira(r.x + r.dir * 34 * al, r.y, 2)
	for y in [-16, -40]: if _abre_falsa(r.x + r.dir * (r.w * .5 + 30), r.y + y): pegou = true
	for i in inim:
		if i.morre > 0 or (i.x - r.x) * r.dir < -8 or absf(i.x - r.x) > 66 * al + i.w * .5 or i.y < r.y - 40 * al or i.y - i.h > r.y + 6: continue
		if i.gelo > 0: _quebra_gelo(i); pegou = true; continue
		if i.leva(self, "soco", 1):
			pegou = true; if i.morre == 0 and not i.voa: i.vx = r.dir * 200.0
	if chefe and chefe.morre == 0 and (chefe.x - r.x) * r.dir > -10 and absf(chefe.x - r.x) < 62 * al + chefe.w * .5 and absf(chefe.y - r.y) < 60: pegou = chefe.leva(self, "soco") or pegou
	if pegou: som("acerta", 1.1); treme = maxi(treme, 3); congela_t = maxi(congela_t, 2); faisca(r.x + r.dir * 50 * al, r.y - 14, Color(1, .9, .45), 7, 220)
var ped_n := 0; var ped_q := -99 # sequência do Riky de Pedra
func _soco() -> void:
	if r.poder == "blindado" and not ctl.b and not ctl.u and estado == "joga":
		ped_n = ped_n % 3 + 1 if q - ped_q < 46 else 1; ped_q = q; var px := r.x + r.dir * 40; var py := r.y - 40
		if ped_n == 3: # gancho: arranca uma bola de rocha do chão e manda rolando
			var b := tiro("t_rocha", px, py + 4, r.dir * 330.0, -140.0, 980.0, 100); b.meu = true; b.esc = 2.1; b.raio = 20.0; som("impacto"); treme = 9; poeira(px, r.y, 5); faisca(px, r.y - 6, Color(.7, .68, .66), 12, 260)
		else: for z in 3: var b := tiro("t_rocha", px, py - 6 + z * 8, r.dir * (270.0 + z * 60), -130.0 + z * 50, 760.0, 26); b.meu = true; b.esc = .62 + z * .12
	som("tr_broca" if r.poder == "mineiro" else "tr_golpe"); var hb := r.habil(); var x0 := floori(r.x / 48); var y0 := floori((r.y - 8) / 48); var cel := []
	if ctl.b: cel = [[x0, y0 + 1], [x0, y0 + 2]] if r.poder != "gigante" else [[x0, y0 + 1]]
	elif ctl.u: cel = [[x0, floori((r.y - r.h - 10) / 48)], [x0, floori((r.y - r.h - 50) / 48)]]
	else: for k in [1, 2]: for m in (3 if r.poder == "gigante" else 2): cel.append([floori((r.x + r.dir * (r.w * .5 + 24 * k)) / 48), y0 - m])
	for c in cel:
		if f.em(c[0], c[1]) in [Fase.TIJOLO, Fase.CAIXA, Fase.CAIXA_P, Fase.PEDRA]: bate(c[0], c[1], 2)
		else: for h in hb: reage(c[0], c[1], h)
## parede ligada: o desenho continua de um bloco para o outro e muda com o mundo (raiz, cipó, gelo, brasa, nuvem, cristal, cano, espinho, fio)
const PAREDE_M := {"colinas": 0, "deserto": 1, "gelo": 2, "sombra": 3, "floresta": 3, "lava": 4, "ceu": 5, "cristal": 6, "metal": 7, "final": 8, "cyber": 9}
func _liga(b: Array, p: Vector2) -> void:
	var c: int = b[0]; var x: int = b[1]; var y: int = b[2]; var i: int = 10 if c == Fase.GELO else PAREDE_M.get(tema, 0); var e := Color(.05, .03, .09); var l := Color(1, 1, 1, .30)
	draw_texture_rect_region(Dados.textura("paredes17"), Rect2(p, Vector2(48, 48)), Rect2(i % 4 * 256 + posmod(x, 8) * 32, i / 4 * 256 + posmod(y, 8) * 32, 32, 32))
	var es := f.em(x - 1, y) != c; var di := f.em(x + 1, y) != c; var ci := f.em(x, y - 1) != c; var ba := f.em(x, y + 1) != c
	if ci: draw_rect(Rect2(p.x, p.y + 3, 48, 3), l); draw_rect(Rect2(p, Vector2(48, 3)), e)
	if es: draw_rect(Rect2(p.x + 3, p.y + (3 if ci else 0), 1.5, 45 if ci else 48), l); draw_rect(Rect2(p, Vector2(3, 48)), e)
	if di: draw_rect(Rect2(p.x + 39, p.y, 6, 48), Color(0, 0, 0, .22)); draw_rect(Rect2(p.x + 45, p.y, 3, 48), e)
	if ba: draw_rect(Rect2(p.x, p.y + 39, 48, 6), Color(0, 0, 0, .28)); draw_rect(Rect2(p.x, p.y + 45, 48, 3), e)
## o giro da capa corta o que prende os blocos (abre o grupo inteiro) e quebra tijolos e caixas
func _capa_abre() -> void:
	var cy := floori((r.y - 8) / 48)
	for d in [34, 58]:
		for k in 2:
			var x := floori((r.x + r.dir * d) / 48); var c := f.em(x, cy - k)
			if c in [Fase.MATO, Fase.GELO, Fase.FRAGIL] and f.requer.has(c): reage(x, cy - k, f.requer[c][0])
			elif c in [Fase.TIJOLO, Fase.CAIXA, Fase.CAIXA_P]: bate(x, cy - k, 1)
## a lâmpada acesa materializa degraus de luz, com moedas em cima e um coração no alto
func _ponte_luz(x: int, y: int) -> void:
	for l in f.luzes:
		if l.x != x or l.y != y: continue
		for c in l.c:
			if f.em(c[0], c[1]) != Fase.VAZIO: continue
			f.poe(c[0], c[1], Fase.PLAT); luz_c[c[1] * f.larg + c[0]] = q; f.moedas[(c[1] - 1) * f.larg + c[0]] = true; faisca(c[0] * 48 + 24, c[1] * 48 + 8, Color(1, .95, .6), 6, 160)
		var u: Array = l.c.back(); item("coracao", u[0] * 48 - 24, (u[1] - 1) * 48.0, 0.0)
var luz_c := {}; var pontes := []; var pontes_ok := false
## ponte de energia das lâmpadas: um suporte de metal com bobina em cada ponta e um raio vivo entre eles
func _pontes(o: Vector2) -> void:
	if not pontes_ok:
		pontes_ok = true
		for l in f.luzes:
			var cs: Array = l.c.duplicate(); cs.sort_custom(func(a, b): return a[1] < b[1] or a[1] == b[1] and a[0] < b[0])
			for c in cs:
				if pontes.size() and pontes[-1].l == l and pontes[-1].y == c[1] and pontes[-1].x1 == c[0] - 1: pontes[-1].x1 = c[0]
				else: pontes.append({"l": l, "y": c[1], "x0": c[0], "x1": c[0]})
	var m: Dictionary = Dados.meta.el_raio; var tx: Texture2D = Dados.fo(m.folha)
	for p in pontes:
		var a: float = p.x0 * 48.0; var b: float = (p.x1 + 1) * 48.0; var y: float = p.y * 48.0 + 10.0
		if b < o.x - 90 or a > o.x + tela.x + 90 or y < o.y - 60 or y > o.y + tela.y + 60: continue
		var ac: int = lampadas.get(int(p.l.y) * f.larg + int(p.l.x), -1); var dt := q - ac if ac >= 0 else -1; var on := dt > 8 or dt >= 0 and dt % 3 == 0
		if dt > 8:
			var u := clampf((dt - 8) / 12.0, 0, 1); var meio := (b - a) * .5; var g: Array = m.q[(q / 3) % m.q.size()]; var k: float = m.k; var x := a + 4.0
			while x < b - 4.0: # nasce dos dois lados e se encontra no meio
				var c := minf(48.0, b - 4.0 - x); var ce := x + c * .5
				if minf(ce - a, b - ce) <= meio * u + 24: draw_texture_rect_region(tx, Rect2(x, y - 14 * k, c, g[3] * k), Rect2(g[0], g[1], c / k, g[3])); brilha.append([Vector2(ce, y), Color(.5, .86, 1), 120.0, .34 + .08 * sin(q * .31 + x)])
				x += 48.0
			if r.chao and absf(r.y - p.y * 48.0) < 3 and r.x > a and r.x < b and q % 7 == 0 and not pausado: faisca(r.x + rng.randf_range(-12, 12), r.y + 4, Color(.7, .96, 1), 2, 120)
			if dt == 20 and not pausado: faisca((a + b) * .5, y, Color(.8, .98, 1), 18, 300); som("mt_raio")
		for s in [[a + 5.0, 1], [b - 5.0, -1]]:
			Dados.sp(self, "el_on" if on else "el_off", q / 4 + (3 if s[1] < 0 else 0), s[0], y, s[1], 1.0, Color.WHITE if on else Color(.80, .80, .88))
			if on: brilha.append([Vector2(s[0], y), Color(.6, .92, 1), 80.0, .5])
			elif q % 74 == (11 if s[1] > 0 else 48) and not pausado: faisca(s[0], y, Color(.6, .9, 1), 2, 70) # avisa que ali cabe energia
var eng := {}; var eng_p := false; var eng_c := {"d": 0, "p": false, "c": false, "b": false, "u": false}; var tempo_p := 0; var larga := {}; var empurra := 0; var espelha := 0; var festeja := 0 # mecânicas de cada mundo (engenho.gd)
var lampadas := {} # lâmpadas gigantes já acesas
func reage(x: int, y: int, hab: String) -> bool:
	var c := f.em(x, y); var ab := f.reage(x, y, hab)
	if c == Fase.TERMINAL and hab == "eletrico" and not lampadas.has(y * f.larg + x): lampadas[y * f.larg + x] = q; som("raio"); som("segredo"); _ponte_luz(x, y); clarao = maxf(clarao, .5); treme = 5; faisca(x * 48 + 24, y * 48 - 20, Color(1, .95, .5), 26, 320); if ab.is_empty(): return true
	if ab.is_empty(): return false
	var cr: Color = {Fase.GELO: Color(.7, .93, 1), Fase.MATO: Color(1, .55, .15), Fase.PORTA: Color(1, .9, .3), Fase.TERMINAL: Color(1, .9, .3)}.get(c, Color(.62, .45, .32)); som({Fase.GELO: "gelo", Fase.MATO: "fogo", Fase.PORTA: "raio", Fase.TERMINAL: "raio"}.get(c, "quebra")); treme = 5
	var tn: String = {Fase.GELO: "gelo_esp", Fase.MATO: "mato", Fase.PORTA: "porta_el", Fase.TERMINAL: "terminal", Fase.RACHADA: "rachada", Fase.TERRA: "terra", Fase.FRESTA: "fresta", Fase.FRAGIL: "fragil", Fase.PORTAO: "portao"}.get(c, "")
	for p in ab: caco(p.x * 48 + 24, p.y * 48 + 24, cr, tn, 0); faisca(p.x * 48 + 24, p.y * 48 + 24, cr, 5)
	abertos += 1; return true
var moeda_n := 0; var moeda_q := -99 # moedas em sequência sobem de nota, como uma escadinha
var vem_de := 0 # de onde veio a pancada no bloco: 0 de baixo, 1 de cima
## bl: 0 salta do bloco para cima, 1 para baixo, 2 preso (só some), -1 moeda pega no caminho
func moeda(x: float, y: float, bl := -1) -> void:
	var vm := 2 if Loja.tem("mel") else 1; moedas_f += vm; Dados.jog.moedas = mini(9999, int(Dados.jog.moedas) + vm); Dados.jog.conta = int(Dados.jog.get("conta", 0)) + 1; _cq("moedas"); moeda_n = mini(moeda_n + 1, 9) if q - moeda_q < 48 else 0; moeda_q = q; som("moeda", [1.0, 1.122, 1.26, 1.498, 1.682, 1.682, 1.888, 1.888, 2.0, 2.0][moeda_n]); 
	if mudo: return
	if bl < 0 or bl == 2: fx.append({"k": "moeda", "x": x, "y": y - (30 if bl == 2 else 0), "vx": 0.0, "vy": -170.0, "t": 0, "d": 24, "r": 1, "c": Color.WHITE})
	else: fx.append({"k": "moedab", "x": x, "y": y, "vx": 0.0, "vy": 0.0, "t": 0, "d": 36, "r": 1 if bl == 1 else -1, "c": Color.WHITE})
	if Dados.jog.conta >= 100: Dados.jog.conta -= 100; Dados.jog.vidas = mini(99, Dados.jog.vidas + 1); som("vida"); ganhou = 130; faisca(r.x, r.y - 50, Color(1, .85, .3), 30, 340); diz(["O chat mandou uma ROSA! +1 vida", "O chat mandou um LEÃO! +1 vida", "O chat mandou um CHAPÉU! +1 vida", "100 moedas de live! +1 vida"][rng.randi() % 4])
func congela(x: float, y: float) -> void:
	if gelos.size() > 5: _estala_gelo(gelos[0]); f.plats.erase(gelos.pop_front())
	var p := {"x0": x, "y0": y, "x": x, "y": y, "vx": 0.0, "vy": 0.0, "w": 148.0, "k": "I", "cai": 1, "fase": 0.0}; f.plats.append(p); gelos.append(p); som("gelo"); faisca(x, y, Color(.85, .97, 1), 16, 260); efeito("fx_gelo", x, y + 4, .9, 1, 26); if not mudo: treme = maxi(treme, 3)
	if not mudo and f.em(floori(x / 48), floori((y + 6) / 48)) == Fase.LAVA: for z in 3: fumaca(x + (z - 1) * 34, y - 4) # a lava apaga chiando
## botão de troca: poder 1, poder 2, forma normal, e de novo. Com um poder só, alterna entre ele e a forma normal
func _reserva() -> void:
	var J: Dictionary = Dados.jog; var a: String = r.poder; var b: String = J.reserva; var c: String = J.reserva2
	if anjo or a == "" and b == "": som("bloco"); return
	if a == "gigante": # o gigante é por tempo: trocar encerra
		J.normal = false; J.reserva2 = ""; J.reserva = r.antes if b != "" and r.antes != b else ""; r.forma_t = 0
		if b != "": veste(b, false)
		else: J.reserva = r.antes; _normal()
	elif a == "": J.reserva = c; J.reserva2 = ""; J.normal = false; veste(b, false)
	elif b == "" or J.normal: J.reserva = a if b == "" else b; J.reserva2 = "" if b == "" else a; J.normal = false; _normal()
	else: J.reserva = a; J.normal = true; veste(b, false)
var forma_a := ""; var transf_d := 34
func _normal() -> void:
	forma_a = r.poder; transf_d = 24; r.poder = ""; r.racha = false; r.voo = 0; r.forma_t = 0; r.lanca = 0; r.giro = 0; transf = 24; som("perde", 1.3); efeito("fx_luz", r.x, r.y - 38, 1.1); faisca(r.x, r.y - 34, Color(1, .95, .8), 16, 240)
const NOMES := {"cabeludo": ["Riky Cabeludo", "Ação lança bolas de fogo que quicam"], "capa": ["Riky Capa", "Corra, pule e segure para voar"], "eletrico": ["Riky Elétrico", "Ação dispara um raio que atravessa tudo"], "gelo": ["Riky Gelo", "Ação congela inimigos, água e lava"], "blindado": ["Riky de Pedra", "Ação dá um soco que quebra rocha"], "ninja": ["Riky Ninja", "Pule de novo no ar; ação corta"], "submarino": ["Riky Submarino", "Nade rápido para qualquer lado; ação solta um jato d'água"], "mineiro": ["Riky Mineiro", "Ação escava; com baixo, cava o chão"], "mini": ["Riky Mini", "Passe pelas frestas"], "gigante": ["Riky Gigante", "Derrube tudo por 15 segundos"], "nuvem": ["Riky Nuvem", "No ar, pule de novo: nasce uma nuvem para pisar. Ação lança uma nuvem de tempestade"]}
var espera_f := ""; var espera_g := true # forma que espera o especial terminar
func veste(k: String, guarda := true) -> void:
	if sup != null and k != r.poder and k != "gigante": espera_f = k; if guarda: som("item"); diz("%s guardado até o especial acabar." % NOMES[k][0])
	if sup != null and k != r.poder: espera_g = guarda; espera_f = k; return
	if guarda: # poder novo: o que estava em uso vai para a reserva; cabem dois
		var J: Dictionary = Dados.jog; J.normal = false
		if r.poder != "" and r.poder != "gigante" and r.poder != k and k != "gigante": J.reserva = r.poder
		if k != "gigante": if J.reserva == k: J.reserva = J.reserva2
		if k != "gigante": J.reserva2 = ""
	if not mudo and licoes.is_empty(): Conquistas.marca("poderes", k)
	var novo: bool = not Dados.jog.desbloq.has(k); Dados.jog.desbloq[k] = true
	if k == "gigante": r.antes = r.poder if r.poder != "gigante" else r.antes; r.forma_t = 900
	else: r.forma_t = 0
	if r.poder != k: forma_a = r.poder; transf = 34; transf_d = 34
	r.poder = k; r.racha = false; r.voo = 0; som("poder"); efeito("fx_luz", r.x, r.y - 38, 1.4); faisca(r.x, r.y - 34, COR_F.get(k, Color(1, .9, .4)), 26, 320); fx.append({"k": "anel", "x": r.x, "y": r.y - 34, "vx": 0.0, "vy": 0.0, "t": 0, "d": 26, "r": 70, "c": COR_F.get(k, Color(1, .9, .4))}); if novo and licoes.is_empty(): diz("Nova forma: %s! %s." % [NOMES[k][0], NOMES[k][1]])
	_grita(k, novo)
const COR_F := {"rickanjo": Color(1, .88, .45), "cabeludo": Color(1, .5, .1), "capa": Color(1, .2, .25), "eletrico": Color(1, .9, .2), "gelo": Color(.5, .85, 1), "blindado": Color(.65, .65, .72), "ninja": Color(.75, .35, 1), "submarino": Color(.2, .9, .85), "mineiro": Color(1, .7, .15), "mini": Color(.4, .95, .4), "gigante": Color(.7, .4, 1), "nuvem": Color(.95, .97, 1)}
const ITEM := {"cabeludo": "tonico", "capa": "capa_item", "eletrico": "raio_item", "gelo": "floco", "blindado": "armadura", "ninja": "bandana", "submarino": "barbatana", "mineiro": "picareta", "mini": "frasco_mini", "gigante": "halter", "nuvem": "nuvem_item"}
func mundo_nasc() -> int: return clampi(palco.w if palco != null else f.mundo, 1, 10)
func diz(s: String) -> void: aviso = s; aviso_t = 200
## o Riky comemora em voz alta: na primeira vez de cada poder na fase, sem atropelar outra fala
const GRITO := {"cabeludo": "Agora esquentou, chat!", "capa": "Olha a capa do pai!", "eletrico": "Tô ligado no duzentos e vinte!", "gelo": "Brrr! Vou gelar geral!", "blindado": "Hater nenhum me arranha!", "ninja": "Modo ninja... ninguém viu nada.", "submarino": "Bora mergulhar, família!", "mineiro": "Sai da frente que eu vou quebrar tudo!", "mini": "Ué, o mundo cresceu ou eu encolhi?", "gigante": "Agora é tamanho família!", "nuvem": "Tô nas nuvens, literalmente!"}
const VIVA := ["É isso aí, família!", "Jogou demais! Clipa isso, chat!", "Fase limpa! Deixa o like aí!"]
var gritou := {}
func _grita(k: String, novo: bool) -> void:
	if mudo or not licoes.is_empty() or gritou.has(k) or not GRITO.has(k) or dito_t > 0 or Som.falando > 0: return
	gritou[k] = true; Som.voz("ricky", GRITO[k])
	if not novo: diz(GRITO[k])
func _coleta(cx: int, cy: int) -> void:
	for dy in [0, -1]:
		var k: int = (cy + dy) * f.larg + cx
		if f.moedas.has(k): f.moedas.erase(k); moeda(cx * 48 + 24, (cy + dy) * 48 + 10)
	if Loja.tem("ima") and q % 2 == 0:
		for iy in range(-3, 3): for ix in range(-3, 4): var km: int = (cy + iy) * f.larg + cx + ix; if cx + ix >= 0 and cx + ix < f.larg and f.moedas.has(km): f.moedas.erase(km); ima.append([(cx + ix) * 48 + 24.0, (cy + iy) * 48 + 24.0])
	for i in range(ima.size() - 1, -1, -1): _ima_puxa(i)
	for j in f.joias:
		if not (pego >> j.n) & 1 and absf(r.x - j.x) < 32 and absf(r.y - 30 - j.y) < 46: pego |= 1 << j.n; som("joia"); faisca(j.x, j.y, Color(.7, .5, 1), 14)
	for i in f.bandeiras.size():
		var b: Vector2 = f.bandeiras[i]
		if i > marco and absf(r.x - b.x) < 40 and absf(r.y - b.y) < 200: marco = i; volta = b; som("bandeira"); cor = maxi(cor, 2) if not Loja.tem("cura") else Loja.coracoes(); faisca(b.x, b.y - 80, Color(1, .3, .3), 14); diz("Ponto de retorno!"); guarda()
	for m in f.molas:
		if m.t > 0: m.t -= 1
		if r.vy >= 0 and absf(r.x - m.x) < 34 and r.y > m.y - 34 and r.y < m.y + 12 and m.t < 8: r.y = m.y - 36; r.vy = -1330; r.chao = false; r.voo = 0; r.plat = null; m.t = 16; som("mola")
	for p in f.peds:
		if p.t > 0: p.t -= 1
		elif absf(r.x - p.x) < 34 and absf(r.y - p.y) < 70 and r.poder != p.k: p.t = 200; veste(p.k)
	if r.chao and f.em(cx, cy) == Fase.PRESSAO and f.requer[Fase.PRESSAO].any(func(h): return r.habil().has(h)):
		f.poe(cx, cy, 0); som("porta"); treme = 8; abertos += 1
		for k in f.t.size(): if f.t[k] == Fase.PORTAO and absi(k % f.larg - cx) < 26: f.t[k] = 0; caco(k % f.larg * 48 + 24, k / f.larg * 48 + 24, Color(.6, .65, .75))
	if r.giro > 0 and r.poder in ["ninja", "capa"]: for k in 2: for h in r.habil(): reage(floori((r.x + r.dir * 34) / 48), cy - k, h) # lâmina e capa cortam o mato seco
	if r.giro > 0 and r.poder == "capa": _capa_abre()
	if r.poder == "gigante" and absf(r.vx) > 60: for k in 3: reage(floori((r.x + r.dir * 34) / 48), cy - k, "gigante"); bate(floori((r.x + r.dir * 34) / 48), cy - k, 0)
	for i in range(gelos.size() - 1, -1, -1):
		var gl: Dictionary = gelos[i]; gl.cai += 1; if gl.cai > 420: f.plats.erase(gl); gelos.remove_at(i); _estala_gelo(gl)
	if trocar: trocar = false; _reserva()
	if not com_chave and absf(r.x - f.chave.x) < 34 and absf(r.y - 30 - f.chave.y) < 50: com_chave = true; som("segredo"); chave_t = 90; if not mudo: fx.append({"k": "guarda", "x": f.chave.x, "y": f.chave.y, "vx": 0.0, "vy": 0.0, "t": 0, "d": 30, "r": 1, "c": Color.WHITE})
	if chave_t > 0: chave_t -= 1; if chave_t == 58: som("item"); faisca(r.x - r.dir * 7, r.y - 30, Color(1, .85, .3), 5, 110); diz("Orbe guardado no bolso! Ele revela um portal secreto.")
	perto_p = absf(r.x - f.segredo.x) < 74 and absf(r.y - f.segredo.y) < 60
	if rev == 0 and perto_p and r.chao:
		if com_chave: rev = 1; orb0 = Vector2(r.x, r.y); r.vx = 0; som("segredo"); aviso_t = 0
		elif aviso_t == 0 and Salvos.mundo(f.id) < 4: diz("Tem alguma coisa escondida aqui... mas falta um orbe.")
	elif rev > 0:
		rev += 1
		if rev == 54: som("ab_carrega" if ResourceLoader.exists("res://som/ab_carrega.ogg") else "item")
		if rev == 76: # estouro
			var pc := f.segredo + Vector2(0, -92); som("quebra"); som("vida"); treme = 9; clarao = 1.0; for z in 2: fx.append({"k": "anel", "x": pc.x, "y": pc.y, "vx": 0.0, "vy": 0.0, "t": -z * 5, "d": 26, "r": 90 + z * 50, "c": cor_p()})
			faisca(pc.x, pc.y, cor_p(), 30, 380); faisca(pc.x, pc.y, Color.WHITE, 12, 220); fumaca(f.segredo.x, f.segredo.y); com_chave = false
		if rev > 112 and entra == 0 and perto_p and ctl.c and not acao_a: entra = 1; som("poder"); r.vx = 0; r.giro = 0; r.soco = 0
		if entra > 0: entra += 1; r.x = lerpf(r.x, f.segredo.x, .14); if entra > 34: vence(true)
	acao_a = ctl.c
	if r.giro > 0 or r.soco > 6 and r.poder not in ["", "nuvem", "mini"] or r.voo > 0 and absf(r.vx) > 300 or r.poder == "gigante" and absf(r.vx) > 60: _abre_falsa(r.x + r.dir * (r.w * .5 + 26), r.y - 20); _abre_falsa(r.x + r.dir * (r.w * .5 + 26), r.y - 52)
	if chefe == null and not f.info.has("chefe") and absf(r.x - f.saida.x) < 26 and absf(r.y - f.saida.y) < 260: vence(false)
## canhões embutidos na parede: avisam com um brilho e atiram a cada 2,5 s
## flor carnívora: fecha quando pisam nela. Apertar PULAR várias vezes abre antes de ela morder
var flor := {}
## flor carnívora: puxa para o meio, engole (o Riky some e ela fica gordinha), leva soco e chute por dentro e no fim cospe ele num mortal para trás
const FLOR_N := 5; const FLOR_D := [0, 1, 2, 3, 4]
func _flores() -> void:
	for fl in f.flores:
		if fl.t > 0: fl.t -= 1
		if flor.is_empty() and fl.t == 0 and estado == "joga" and absf(r.x - fl.x) < 31 and r.estrela == 0 and not r.poder in ["gigante", "mini", "rickanjo"] and (r.chao and absf(r.y - fl.y) < 10 or not r.chao and r.vy > 0 and r.y > fl.y - 36 and r.y < fl.y + 10):
			flor = {"f": fl, "t": 0, "n": 0, "ap": true, "aa": true, "p": true, "c": true, "dd": 0, "s": 0, "d": 0, "sai": 0, "fim": false}; som("ch_mastiga" if ResourceLoader.exists("res://som/ch_mastiga.ogg") else "impacto"); treme = 4; if not Dados.jog.get("viu_flor2", false): Dados.jog.viu_flor2 = true; diz("Engolido! Aperte PULAR ou SOCAR sem parar!")
	if flor.is_empty(): return
	var fl: Dictionary = flor.f; flor.t += 1; r.x = lerpf(r.x, fl.x, .38) if flor.t < 9 else float(fl.x); r.y = fl.y; r.vx = 0; r.vy = 0; r.chao = true; r.trava = 3; r.quer_pulo = 0; r.agachado = false; r.giro = 0; r.soco = 0; r.bunda = 0; r.voo = 0; r.inv = maxi(r.inv, 2); r.plat = null
	if flor.t == 9: som("ch_incha"); poeira(fl.x, fl.y, 3)
	if flor.s > 0: flor.s -= 1
	var chute: bool = flor.p and not flor.ap; var soco_: bool = flor.c and not flor.aa; flor.ap = flor.p; flor.aa = flor.c
	if flor.sai == 0 and flor.t > 10 and (chute or soco_):
		flor.n += 1; flor.s = 12; flor.d = (0 if flor.dd > 0 else 1) if soco_ and flor.dd != 0 else FLOR_D[flor.n % 5]; var an: float = [.14, 3.0, .91, 2.23, 1.57][flor.d]; som("tr_golpe" if soco_ else "bloco", .92 + flor.n * .05); treme = 3
		faisca(fl.x + cos(an) * 70, fl.y - 55 - sin(an) * 60, Color(1, .95, .6), 7, 220); faisca(fl.x, fl.y - 40, Color("7ad048"), 3, 120); if r.poder == "cabeludo" and soco_: flor.n = FLOR_N; efeito("fx_boom", fl.x, fl.y - 30, .9)
	if estado != "joga": flor = {}; fl.t = 110; return
	if flor.sai == 0 and (flor.n >= FLOR_N or flor.t > 124): flor.sai = 1; flor.fim = flor.n < FLOR_N; som("ch_incha", 1.3)
	elif flor.sai > 0:
		flor.sai += 1
		if flor.sai > 15: _cospe(fl)
func _cospe(fl: Dictionary) -> void:
	var morde: bool = flor.fim; r.ap = flor.p; r.aa = flor.c; flor = {}; fl.t = 110; r.trava = 0; r.inv = 0; r.x = fl.x; var d := r.dir; r.y = fl.y - (62.0 if not f.duro_em(fl.x, fl.y - 62 - r.h) else 4.0); r.chao = false
	som("cospe"); som("mola", 1.1); faisca(fl.x, fl.y - 80, Color("e84858"), 14, 260); faisca(fl.x, fl.y - 80, Color("7ad048"), 8, 200); poeira(fl.x, fl.y, 4)
	if morde: machuca("planta")
	else: r.inv = 44
	if estado == "joga": r.dir = d; r.vy = -640.0; r.vx = -d * 200.0; r.trava = 20; r.giro_t = 24; r.mortal = true # mortal para trás, olhando para a flor
func _des_flor(fl: Dictionary) -> void:
	var pr: bool = not flor.is_empty() and is_same(flor.f, fl); var nf := "florespinho_v"; var qf := int(q / 6.0 + fl.x); var bx := 0.0
	if pr:
		var t: int = flor.t
		if flor.sai > 0: nf = "gorda_c"; qf = mini(4, int(flor.sai - 1) / 3); bx = sin(q * 2.1) * 1.5
		elif t < 9: nf = "florespinho_m"; qf = mini(2, t / 3)
		elif t < 27: nf = "gorda_e"; qf = mini(5, (t - 9) / 3)
		elif flor.s > 0: nf = "gorda_s"; qf = int(flor.d) * 4 + mini(3, (12 - int(flor.s)) / 3)
		else: nf = "gorda_m"; qf = q / 5
	elif fl.t > 92: nf = "gorda_e"; qf = clampi(int(fl.t - 92) / 3, 0, 5) # murcha de volta
	elif fl.t > 70: nf = "florespinho_f"; qf = q / 5
	elif fl.t > 40: nf = "florespinho_a"; qf = mini(5, int(70 - fl.t) / 5)
	Dados.sp(self, nf, qf, fl.x + bx, fl.y + 4, 1, 1.10 if nf.begins_with("flor") else 1.14, Color(1.18, 1.14, 1.12))
	brilha.append([Vector2(fl.x, fl.y - 44), Color(1, .62, .58), 150.0, .42 + .06 * sin(q * .05 + fl.x)]); brilha.append([Vector2(fl.x, fl.y - 8), Color(.55, 1, .45), 90.0, .30]) # ela se destaca no escuro
	if pr and flor.t > 10: _raizes(fl, bx)
## as raízes que amarram a planta fechada são o contador: cada golpe de dentro arrebenta uma, de cima para baixo
func _raizes(fl: Dictionary, bx: float) -> void:
	var ar: Array = flor.get("raiz", []); if ar.is_empty(): ar.resize(FLOR_N); ar.fill(-1); flor.raiz = ar
	for z in range(FLOR_N - 1, -1, -1):
		if ar[z] < 0 and (z < int(flor.n) or flor.sai > 0):
			ar[z] = 0; if not pausado: som("quebra", 1.25 + z * .06); faisca(fl.x + bx, fl.y - 18 - [78, 64, 50, 37, 24][z] * 1.25, Color("dfbd84"), 6, 190)
		if ar[z] >= 0:
			var i: int = ar[z] / 2; if not pausado: ar[z] += 1
			if i < Dados.meta["rz%d_s" % z].q.size(): Dados.sp(self, "rz%d_s" % z, i, fl.x + bx, fl.y + 5, 1, 1.0)
			continue
		var nasce: int = flor.t - 12 - z * 4 # brotam uma depois da outra e laçam a boca
		if nasce < 0: continue
		if nasce < 15: Dados.sp(self, "rz%d_e" % z, nasce / 3, fl.x + bx, fl.y + 5, 1, 1.0)
		else: var puxa: float = sin(q * 2.3 + z) * 1.8 if flor.s > 4 and z == int(flor.n) else 0.0; Dados.sp(self, "rz%d_p" % z, q / 7 + z, fl.x + bx + puxa, fl.y + 5, 1, 1.0 + (.02 if flor.s > 6 else 0.0), Color.WHITE)
func _canhoes() -> void:
	for c in f.canhoes:
		if absf(c.x - r.x) > 760 or absf(c.y - r.y) > 460: continue
		var k: int = (q + c.f) % 150
		if k == 0: var b := tiro("bomba_c", c.x + c.d * 34, c.y + 24 - BOCA[clampi(int(f.id), 1, 10)] * .72, c.d * (250.0 + 12.0 * Salvos.mundo(f.id)), 0, 0, 260); b.lw = 22.0; som("ch_bomba" if absf(c.x - r.x) < 420 else "cospe", 1.3); fumaca(c.x + c.d * 34, c.y + 14)
## descida de trenó: embarca sozinho ao passar pela marca, atropela quem estiver na pista e desce do trenó no fim
var tr := {}
func _treno() -> void:
	if tr.is_empty():
		if f.info.has("treno"): var a: PackedStringArray = f.info.treno.split(" "); tr = {"a": float(a[0]) * 48, "b": float(a[1]) * 48, "t": 0, "x": float(a[0]) * 48 + 40, "y": 0.0, "v": 0.0}; tr.y = f.chao(tr.x, r.y - 200 if r.x > tr.a - 500 else 200.0, 60)
		else: tr = {"a": INF, "b": -INF}
	if tr.a == INF: return
	var dentro_: bool = r.x > tr.a and r.x < tr.b and not r.molhado and estado == "joga"
	if dentro_ and not r.treno and r.chao: r.treno = true; tr.t = 0; tr.v = 0.0; som("tr_desliza"); treme = 5; _treno_diz()
	elif r.treno and not dentro_: r.treno = false; tr.x = r.x; tr.y = r.y; tr.v = r.vx; som("tr_desliza", .7)
	if r.treno:
		tr.t += 1; tr.x = r.x; tr.y = r.y; tr.r = lerpf(float(tr.get("r", 0.0)), (.55 if r.na_rampa and r.chao else clampf(r.vy * .0006, -.32, .32) if not r.chao else 0.0), .22)
		if r.chao and q % 3 == 0 and not mudo: fx.append({"k": "ef", "n": "puf", "x": r.x - 62 + rng.randf_range(-7, 7), "y": r.y + 4, "vx": -70.0, "vy": -46.0, "t": 0, "d": 22, "e": rng.randf_range(.6, 1.0), "dr": 1 if q % 2 else -1, "r": 1, "c": Color(.92, .98, 1)})
		for e in inim: # o trenó derruba quem estiver na pista
			if e.morre == 0 and e.fere and absf(e.x - r.x) < 62 + e.w * .5 and absf((e.y - e.h * .5) - (r.y - 30)) < 46 + e.h * .5: e.leva(self, "capa", 3); treme = 6; som("ch_gelo" if ResourceLoader.exists("res://som/ch_gelo.ogg") else "impacto", 1.1)
	elif tr.v > 0: tr.v = maxf(0, tr.v - 7.0); tr.x += tr.v / 60.0; tr.y = f.chao(tr.x, tr.y - 60, 8); tr.r = 0.0
func _treno_diz() -> void:
	if r.x < tr.a + 400: diz("A avalanche vem aí! O trenó corre sozinho: só PULE na hora certa."); aviso_t = 260
func _des_treno(frente: bool) -> void:
	if tr.is_empty() or tr.a == INF: return
	var rot: float = tr.get("r", 0.0); var p := Vector2(tr.x, tr.y + 3); if absf(p.x - cam.x - tela.x * .5) > tela.x: return
	var n := "v_treno_f" if frente else "v_treno"; if not Dados.meta.has(n): return
	Dados.sp(self, n, 0, p.x, p.y - 27 * .72, 1.0, .72, Color.WHITE, rot)
## perseguição: a parede de perigo vem de trás (caca) ou sobe do fundo (sobe). Nunca fica longe demais nem alcança quem segue andando
var am := {}
func _ameaca() -> void:
	if am.is_empty():
		if f.info.has("caca"): var a: PackedStringArray = f.info.caca.split(" "); am = {"k": "x", "v": float(a[0]), "fim": float(a[1]) * 48, "p": r.x - 640.0, "t": 0, "on": true, "de": float(a[2]) * 48 if a.size() > 2 else -1.0}
		elif f.info.has("sobe"): var a: PackedStringArray = f.info.sobe.split(" "); am = {"k": "y", "v": float(a[0]), "fim": float(a[1]) * 48, "p": r.y + 420.0, "t": 0, "on": true}
		else: am = {"k": ""}
	if am.k == "" or estado != "joga": return
	if float(am.get("de", -1.0)) >= r.x: am.p = r.x - 900.0; return # a avalanche só desce depois que ele embarca
	am.t += 1
	if am.t < 130: return
	if am.k == "x":
		if am.p > am.fim or lutando: am.on = false # a parede nunca entra na sala do chefe
		if not am.on: am.v = 0.0; return
		am.p = maxf(am.p + am.v / 60.0, r.x - 610.0)
		if r.x < am.p + 6: cor = 1; r.inv = 0; r.estrela = 0; r.poder = "" if r.poder != "rickanjo" else r.poder; cor = 0; morre("buraco")
	else:
		if r.y < am.fim or lutando: am.on = false
		if not am.on: am.p = minf(am.p + 1.2, f.alt * 48 + 300.0); return
		am.p = minf(am.p - am.v / 60.0, r.y + 520.0)
		if r.y - 8 > am.p: cor = 0; morre("lava")
	if am.t % 40 == 0: treme = maxi(treme, 2)
	if am.t % 95 == 0: som("ch_ferve" if am.k == "y" else "impacto", .7)
func _des_ameaca(o: Vector2) -> void:
	if am.is_empty() or am.k == "" or am.t < 60: return
	var cs: Array = {"deserto": ["8a5a28", "c98a3c", "f0c878"], "gelo": ["7aa8d8", "c0e0f8", "ffffff"], "sombra": ["1c0a34", "4a1a70", "9a4ad0"], "lava": ["b82a08", "ff7a18", "ffe070"], "ceu": ["5a6a9a", "9ab0dc", "f0f6ff"], "cristal": ["4a1080", "a040e0", "f0b0ff"], "metal": ["3a7a20", "7ad030", "e8ff90"], "final": ["5a0818", "d01838", "ff98a8"], "cyber": ["500a60", "f030b0", "7af8ff"]}.get(tema, ["4a2c14", "8a5a28", "c8a060"])
	for z in 3:
		var c := Color(cs[z]); var ps := PackedVector2Array(); var rec := z * 26.0
		if am.k == "x":
			var x0: float = am.p - rec; if x0 < o.x - 60: continue
			ps.append(Vector2(o.x - 80, o.y - 60)); for i in 24: var y: float = o.y - 60 + i * (tela.y + 120) / 23.0; ps.append(Vector2(roundf((x0 + sin(y * .021 + q * .09 + z) * 18 + sin(y * .053 - q * .13) * 9) / 3) * 3, y))
			ps.append(Vector2(o.x - 80, o.y + tela.y + 60))
		else:
			var y0: float = am.p + rec; if y0 > o.y + tela.y + 60: continue
			ps.append(Vector2(o.x - 60, o.y + tela.y + 80)); for i in 34: var x: float = o.x - 60 + i * (tela.x + 120) / 33.0; ps.append(Vector2(x, roundf((y0 + sin(x * .02 + q * .06 + z) * 9 + sin(x * .05 - q * .09) * 5) / 3) * 3))
			ps.append(Vector2(o.x + tela.x + 60, o.y + tela.y + 80))
		draw_colored_polygon(ps, Color(c.darkened(.25) if z == 2 else c, .96))
	if am.k == "x" and am.on: for i in 9: var yy := o.y + fposmod(i * 83.0 + q * (2 + i % 3), tela.y + 60) - 30; Dados.sp(self, "puf", (q / 5 + i) % 8, am.p + 8 + sin(q * .1 + i) * 14, yy, -1, 1.5, Color(cs[2]))
	brilha.append([Vector2(am.p, r.y) if am.k == "x" else Vector2(r.x, am.p), Color(cs[1]), 360.0, .6])
## surpresas: cada fase tem a sua, disparada uma vez quando ele passa pela coluna (ou linha) marcada
var surp := []; var surp_ok := false; var apagao := 0
func _surpresas() -> void:
	if not surp_ok:
		surp_ok = true; for z in f.info.get("surpresa", "").split(";", false): var a: PackedStringArray = z.split(":"); surp.append([float(a[0]), float(a[1]), a[2]])
	if apagao > 0: apagao -= 1
	for s in surp.duplicate():
		if absf(r.x / 48 - s[0]) > 2.0 or absf(r.y / 48 - s[1]) > 7.0: continue
		surp.erase(s); if mudo: continue
		match s[2]:
			"moedas": som("vida"); diz("CHUVA DE MOEDAS! O chat ficou rico!"); for k in 26: chuva_m.append([r.x + rng.randf_range(-300, 340), r.y - 380 - k * 34.0, 0.0])
			"emboscada": som("ch_erup"); treme = 10; diz("EMBOSCADA!"); for k in 3: var fa: String = f.inimigos[(k * 7 + int(s[0])) % f.inimigos.size()].fam if not f.inimigos.is_empty() else "slime"; var e := Inimigo.novo(fa, r.x + (170 + k * 74) * (1 if k != 1 else -1), r.y - 260 - k * 40); if not f.duro_em(e.x, e.y) and f.chao(e.x, e.y, 12) < INF: novos.append(e); fumaca(e.x, e.y)
			"tremor": som("ch_erup"); treme = 40; diz("O chão tremeu! Tem alguma coisa acordando..."); for k in 8: tiro("pedra_c", r.x + rng.randf_range(-60, 520), r.y - 430 - k * 70, 0, 60, 420, 260)
			"apagao": som("some"); apagao = 420; diz("Caiu a energia! Vai no escuro mesmo!")
			"presente": som("poder"); diz("Um seguidor mandou um presente!"); item(["estrela", "coracao", "vida"][int(s[0]) % 3], r.x + 90, r.y - 130, -200.0)
var chuva_m := []; var ima := []
func _chuva_moedas() -> void:
	for i in range(chuva_m.size() - 1, -1, -1):
		var m: Array = chuva_m[i]; m[2] = minf(m[2] + 9, 330.0); m[1] += m[2] / 60.0
		if absf(m[0] - r.x) < 32 and m[1] > r.y - r.h - 14 and m[1] < r.y + 10: chuva_m.remove_at(i); moeda(m[0], m[1])
		elif m[1] > r.y + 700 or f.duro_em(m[0], m[1] + 10): chuva_m.remove_at(i); if not mudo: faisca(m[0], m[1], Color(1, .85, .3), 3, 90)
var puxao := 0.0
func _inimigos() -> void:
	puxao = 0.0
	while not fila.is_empty() and fila[0].x < r.x + 760: inim.append(fila.pop_front())
	if not novos.is_empty(): inim.append_array(novos); novos.clear()
	for i in range(inim.size() - 1, -1, -1):
		var e: Inimigo = inim[i]
		if absf(e.x - r.x) > 1100: if e.x < r.x: inim.remove_at(i)
		if absf(e.x - r.x) > 1100 or absf(e.y - r.y) > 900: continue
		if e.gelo > 0:
			e.gelo -= 1; var tp := e.y - e.h - 4
			if e.gelo == 0: faisca(e.x, e.y - 20, Color(.8, .95, 1), 8); _lascas_gelo(e, 5)
			if (r.giro > 0 or r.soco > 6) and absf(e.x - r.x) < 60 + e.w * .5 and absf(e.y - r.y) < 60: _quebra_gelo(e); continue
			var lx: float = e.w * .5 + 12; var dxg: float = r.x - e.x
			if estado == "joga" and absf(dxg) < lx + r.w * .5 and r.y - r.h < e.y - 2 and r.y > tp - 2:
				if r.bunda > 0 or r.estrela > 0 or r.poder == "gigante" or r.ras > 0 or r.desliza:
					_quebra_gelo(e)
					if r.bunda > 0: r.bunda = 0; r.vy = -430.0; r.bunda_ok = 0; treme = 9
				elif r.vy < 0 and r.y - r.h > e.y - e.h * .72 and absf(dxg) < lx: _quebra_gelo(e); r.vy = 90.0 # cabeçada de baixo para cima quebra o bloco e o inimigo
				elif r.vy < 0 or r.y > tp + 26: # o bloco é sólido: não dá para atravessar
					var nxg: float = e.x + signf(dxg if dxg != 0 else 1.0) * (lx + r.w * .5); if not f.duro_em(nxg, r.y - 20): r.x = nxg; if r.vx * signf(dxg) < 0: r.vx = 0.0; r.embalo = 0
			if e.gelo > 0 and estado == "joga" and r.vy >= 0 and r.bunda == 0 and absf(e.x - r.x) < e.w * .5 + 16 and r.y > tp and r.y < tp + 26: r.y = tp; r._pousa(false); r.vy = 0; r.coiote = 6
			continue
		e.passo(self)
		if e.some: inim.remove_at(i); continue
		if e.morre > 0 or estado != "joga": continue
		if r.giro > 0 and absf(e.x - r.x) < 62 + e.w * .4 and absf((e.y - e.h * .5) - (r.y - 32)) < 48 + e.h * .3: e.leva(self, "capa", 2); continue
		if r.soco > 6 and not r.poder in ["", "nuvem", "mini"] and (e.x - r.x) * r.dir > -8 and absf(e.x - r.x) < 60 + e.w * .5 and absf(e.y - r.y) < 54: e.leva(self, "soco", 3); continue
		if absf(e.x - r.x) < (e.w + r.w) * .5 - 4 and r.y > e.y - e.h and r.y - r.h < e.y - 3:
			if r.estrela > 0 or r.poder == "gigante" and e.fere or r.desliza and absf(r.vx) > 200: e.leva(self, "capa", 3)
			elif r.vy > 40 and r.y < e.y - e.h * .35 + r.vy / 60 and (e.pisa or not e.fere):
				if e.pisa and e.leva(self, "pisao"): combo += 1; _cq_combo(); faisca(e.x, e.y - e.h, Color(1, 1, .7), 6); if combo == 8: Dados.jog.vidas = mini(99, int(Dados.jog.vidas) + 1); som("vida")
				if r.bunda > 0: r.vy = 0; continue
				if e.pisa: r.vy = (-900 if ctl.p else -520) if not e.fam in ["sapo", "balao"] else (-1330.0 if e.fam == "sapo" else (-1120.0 if ctl.p else -900.0)); r.voo = 0; r.y = minf(r.y, e.y - e.h); r.coiote = 0; r.pulos = 0
			elif r.bunda > 0 and r.vy > 0 and e.fam in ["moderador", "ourico", "arbusto", "cacto", "pingente"]: e.leva(self, "capa", 2); r.vy = -420; r.bunda = 0; r.inv = maxi(r.inv, 24)
			elif e.fere and e.inv == 0:
				if e.fam == "corvo":
					if e.est == 1: e._est(2); Dados.jog.moedas = maxi(0, Dados.jog.moedas - 10); som("perde"); diz("O corvo roubou 10 moedas!")
				elif e.fam == "maoleve":
					if e.est == 0 and r.inv == 0: e._est(1); e.roubo = mini(10, Dados.jog.moedas); Dados.jog.moedas -= e.roubo; e.inv = 24; som("perde"); diz("Mão-Leve roubou %d moedas! Pegue ele!" % e.roubo if e.roubo > 0 else "Mão-Leve não achou nada no seu bolso!")
				else: machuca(e.fam)
## o gelo estoura em lascas e leva o inimigo junto
func _lascas_gelo(e, n := 11) -> void:
	if not mudo: for z in n: var l := -1 if z % 2 else 1; fx.append({"k": "lgelo", "x": e.x + l * rng.randf_range(2, e.w * .5), "y": e.y - rng.randf_range(4, e.h), "vx": l * rng.randf_range(50, 260), "vy": rng.randf_range(-420, -140), "t": 0, "d": rng.randi_range(34, 52), "r": z, "c": Color.WHITE})
func _quebra_gelo(e) -> void:
	e.gelo = 0; e.inv = 0; e.esc = minf(e.esc, .99); som("quebra"); som("gelo", 1.35); treme = maxi(treme, 6); congela_t = maxi(congela_t, 3); efeito("fx_gelo", e.x, e.y + 4, 1.0); _lascas_gelo(e); faisca(e.x, e.y - e.h * .5, Color(.75, .95, 1), 14, 280)
	for z in 4: if e.morre == 0: e.inv = 0; e.est = e.est if e.fam != "toupeira" else 1; e.leva(self, "soco", 9)
	if e.morre == 0: e.some = true; inim.erase(e)
func _tiros() -> void:
	for i in range(tiros.size() - 1, -1, -1):
		if i >= tiros.size(): continue
		var t: Dictionary = tiros[i]; t.t += 1; _guia(t); t.vy += t.g / 60.0; t.x += t.vx / 60.0; t.y += t.vy / 60.0; var fim: bool = t.t > t.v or t.y > f.alt * 48 + 60
		if t.k == "nuvinha":
			fim = _nuvinha(t) or fim
			if fim: efeito("nuvinha_x", t.x, t.y, 1.0, 1 if t.vx >= 0 else -1, 20); tiros.remove_at(i)
			continue
		if t.meu:
			var ch: bool = f.duro_em(t.x, t.y + 9) or f.em(floori(t.x / 48), floori((t.y + 9) / 48)) == Fase.PLAT and t.vy > 0; var rp := f.rampa(t.x, t.y + 9)
			if t.k == "pena": ch = false; rp = INF
			if rp < INF and t.y + 9 >= rp: t.y = rp - 10; t.vy = -350.0; t.qk = 7; som("tr_quica", 1.3 if t.k == "bola_gelo" else 1.0)
			elif ch and t.vy > 0: t.y = floorf((t.y + 9) / 48) * 48 - 10; t.vy = -350.0; t.qk = 7; som("tr_quica", 1.3 if t.k == "bola_gelo" else 1.0)
			var hb: String = {"fogo": "fogo", "bola_gelo": "gelo", "bola_raio": "eletrico"}.get(t.k, "")
			if hb != "":
				for o in [Vector2(12, 0), Vector2(0, 14)]: if reage(floori((t.x + signf(t.vx) * o.x) / 48), floori((t.y + o.y) / 48), hb) if not f.em(floori((t.x + signf(t.vx) * o.x) / 48), floori((t.y + o.y) / 48)) in [Fase.AGUA, Fase.LAVA] else false: fim = true
			var liq := f.em(floori(t.x / 48), floori((t.y + 6) / 48))
			if liq in [Fase.LAVA, Fase.AGUA] and not r.molhado and not t.k in ["bolha", "bola_raio", "jato"]:
				if f.requer[liq].has(hb): congela((floorf(t.x / 48) + .5) * 48, floorf((t.y + 6) / 48) * 48 + 8)
				fim = true
			if f.duro_em(t.x + signf(t.vx) * 10, t.y): fim = true
			for e in inim:
				if e.morre > 0 or absf(e.x - t.x) > e.w * .5 + 12 + t.get("raio", 0.0) or t.y < e.y - e.h - 12 - t.get("raio", 0.0) or t.y > e.y + 10 or e.alfa < .3: continue
				if e.fam == "chama" and t.k in ["bola_gelo", "bolha"]: e.leva(self, "gelo"); efeito("fx_agua", e.x, e.y, .8); fim = true; break
				if t.k == "bola_gelo" and e.gelo == 0 and e.fogo_ok(): e.gelo = 300; som("gelo")
				elif t.k == "t_rocha": e.gelo = 0; e.leva(self, "soco", 3 if t.has("raio") else 1)
				elif e.gelo == 0 or t.k == "fogo": e.gelo = 0; e.leva(self, "fogo" if t.k != "bola_raio" else "raio")
				if t.k != "bola_raio" and not t.has("raio"): fim = true; break
			if chefe and chefe.morre == 0 and absf(chefe.x - t.x) < chefe.w * .5 + 8 and t.y > chefe.y - chefe.h and t.y < chefe.y + 8: chefe.leva(self, "fogo"); fim = true
			if fim: _fim_tiro(t)
		else:
			var hh: float = t.get("hh", 34.0 if t.k == "onda" else 22.0)
			if t.k == "onda":
				if f.chao(t.x, t.y - 10, 2) == INF or f.duro_em(t.x, t.y - 20):
					fim = true
			elif t.k == "t_poca" or t.has("preso") or t.has("paira"): pass
			elif t.has("volta_parede"):
				if t.x < arena.x + 30 and t.vx < 0 or t.x > arena.y - 30 and t.vx > 0:
					som("impacto"); treme = 7; t.volta_parede -= 1; t.vx = -t.vx * .92; faisca(t.x, t.y, Color(1, .85, .45), 14, 260)
					if t.volta_parede < 0: fim = true; for z in 10: faisca(t.x, t.y, Color(.95, .8, .45), 4, 220)
			elif t.has("chao_"): fim = t.x < arena.x - 10 or t.x > arena.y + 10
			elif t.has("racha"):
				if t.y > arena_y() - 24: fim = true; som("ab_cristal", 1.2); faisca(t.x, arena_y() - 10, Color(.85, .65, 1), 14, 260); efeito("fx_terra", t.x, arena_y() + 3, .7)
			elif t.has("poca") and t.t > 6 and f.duro_em(t.x, t.y): # a gota estoura e vira poça no chão
				fim = true; som("ch_murcha", 1.6); faisca(t.x, t.y - 8, Color("9cf048"), 8, 140); var px_ := floorf(t.y / 48) * 48; if not f.duro_em(t.x, px_ - 10): tiro("t_poca", t.x, px_ - 6, 0, 0, 0, 150).lw = 27.0
			elif t.k in ["bomba", "t_bala"]:
				if f.duro_em(t.x, t.y):
					explode(t.x, t.y, 52)
					fim = true
			elif t.has("boom"):
				if f.duro_em(t.x, t.y) or t.t >= t.v: fim = true; som("impacto"); faisca(t.x, t.y, Color(1, .85, .2), 16, 300); for z in 6: tiro("semente", t.x, t.y - 14, cos(z * TAU / 6 + .5) * 215, sin(z * TAU / 6 + .5) * 215, 0, 70)
			elif t.has("quica") or t.has("volta") or t.has("guia"): pass
			elif t.g > 0 and t.t > 12 and f.duro_em(t.x, t.y): fim = true
			elif t.t > 6 and f.duro_em(t.x, t.y) and t.k != "lamina": fim = true
			if t.k in ["t_esporo", "sb_esporo"] and (t.t < 10 or t.t > t.v * .72): pass # nascendo ou já se desfazendo, não machuca
			elif estado == "joga" and absf(t.x - r.x) < t.get("lw", 24.0) and t.y > r.y - r.h - 2 and t.y - hh < r.y - 4:
				if (r.giro > 0 or r.soco > 6) and not t.k in ["t_poca", "sb_bola", "sb_gancho"]: fim = true; som("bloco")
				else: machuca("tiro " + t.k); if not t.k in ["onda", "grito", "xinga", "t_poca", "t_esporo", "sb_bola", "sb_esporo", "sb_soldado", "sb_gancho"]: fim = true
			if fim: _fim_tiro(t); faisca(t.x, t.y - 8, Color(.9, .9, 1), 4)
		if fim and i < tiros.size(): tiros.remove_at(i)
const RAIO_N := 150.0 # até onde o raio da nuvenzinha desce
func _nuvinha(t: Dictionary) -> bool:
	t.vx = move_toward(t.vx, signf(t.vx) * 120.0, 2.2) if t.z == 0 else t.vx; t.y += sin(t.t * .16) * .5
	if t.z > 0: # parada, descarregando
		t.x -= t.vx / 60.0; t.z += 1; t.t -= 1
		if t.z == 7:
			som("raio"); treme = maxi(treme, 3); faisca(t.x, t.y + t.alt, Color(1, .95, .4), 10, 220)
			for e in inim: if e.morre == 0 and absf(e.x - t.x) < e.w * .5 + 22 and e.y - e.h < t.y + t.alt + 12 and e.y > t.y - 44: e.gelo = 0; e.leva(self, "raio")
			if chefe and chefe.morre == 0 and absf(chefe.x - t.x) < chefe.w * .5 + 18 and chefe.y > t.y and chefe.y - chefe.h < t.y + t.alt + 12: chefe.leva(self, "fogo")
		if t.z > 24: t.z = 0; t.n += 1; t.esp = 14
		return t.n >= 2
	if f.duro_em(t.x + signf(t.vx) * 22, t.y): _abre_falsa(t.x + signf(t.vx) * 26, t.y); return true
	t.esp = maxi(0, int(t.get("esp", 0)) - 1); if t.esp > 0 or t.t < 5: return false
	var fundo := RAIO_N; for k in range(1, 7): if f.duro_em(t.x, t.y + k * 25): fundo = minf(fundo, floorf((t.y + k * 25) / 48) * 48 - t.y); break
	var alvos: Array = inim.filter(func(e): return e.morre == 0 and e.alfa >= .3); if chefe and chefe.morre == 0 and chefe.inv == 0: alvos.append(chefe)
	for e in alvos: if absf(e.x - t.x) < e.w * .5 + 8 and e.y > t.y - 34 and e.y - e.h < t.y + fundo: t.z = 1; t.alt = clampf(e.y - e.h * .4 - t.y, 34.0, maxf(34.0, fundo)); return false
	return false
## projéteis especiais: bumerangue, teleguiado e o que quica
func _guia(t: Dictionary) -> void:
	if t.has("volta"): t.vx -= t.volta * signf(t.vx if t.t < 5 else t.get("s0", t.vx)); t.s0 = t.get("s0", signf(t.vx))
	if t.has("guia") and t.t < 90:
		var d := Vector2(r.x - t.x, r.y - 36 - t.y).normalized() * 175.0; t.vx = move_toward(t.vx, d.x, t.guia); t.vy = move_toward(t.vy, d.y, t.guia)
	if t.has("paira"): # guarda real: paira no lugar dela, aponta a lança e mergulha
		if t.t < t.paira: t.x = t.cx + sin(t.t * .09 + t.cx) * 5; t.y = t.cy + sin(t.t * .13) * 5; t.vx = 0; t.vy = 0; t.mira = signf(r.x - t.x)
		elif t.t == t.paira: var d := Vector2(r.x - t.x, r.y - 30 - t.y).normalized() * 400.0; t.vx = d.x; t.vy = d.y; som("asa", 1.6)
		elif t.t > t.paira + 3 and f.duro_em(t.x, t.y + 12): t.erase("paira"); t.t = t.v + 1
	if t.has("bal"): t.vx *= .972; t.vy = lerpf(t.vy, -9.0, .05); t.x += sin(t.t * .075 + t.bal) * .5 # nuvem de esporos: perde força e fica pairando
	if t.has("quica"):
		if t.vy > 0 and f.duro_em(t.x, t.y + 6): t.vy = -430.0; t.y -= 6; som("bloco")
		if lutando and (t.x < arena.x + 20 and t.vx < 0 or t.x > arena.y - 20 and t.vx > 0): t.vx = -t.vx
func _itens() -> void:
	for i in range(itens.size() - 1, -1, -1):
		var t: Dictionary = itens[i]; t.t += 1
		if t.t < 34: t.y = maxf(t.y + t.vy / 60, t.y0 - 6)
		elif t.has("cai") and t.y < t.y1: # pula da caixa e cai no chão ao lado
			if t.t == 34: t.vy = -150.0 - 50 * (absi(t.cai) - 1)
			t.x = move_toward(t.x, t.x1, 2.4 + 1.8 * (absi(t.cai) - 1)); t.vy = minf(t.vy + 14, 420); t.y = minf(t.y + t.vy / 60, t.y1)
		if t.t > 14 and absf(t.x - r.x) < 42 and t.y > r.y - r.h - 26 and t.y - 40 < r.y:
			itens.remove_at(i); pega(t.k)
func pega(k: String) -> void:
	if NOMES.has(k): veste(k); return
	som("poder"); faisca(r.x, r.y - 34, Color(1, .9, .4), 20, 280)
	match k:
		"estrela": r.estrela = 600; if not Dados.jog.has("viu_estrela"): Dados.jog.viu_estrela = true; diz("Riky Dourado! Invencível por 10 segundos.")
		"coracao": cor = mini(cor + 1, Loja.coracoes()); som("cura")
		"vida": Dados.jog.vidas = mini(99, int(Dados.jog.vidas) + 1); som("vida")
func _chefe() -> void:
	if not f.info.has("chefe"): return
	if chefe == null:
		var direto: bool = filme or f.info.chefe == "rainhaf"
		if direto and r.x > arena.x + 150: chefe = Chefe.novo(f.info.chefe, arena.y - 190, arena_y(), f.info.tipo == "forte"); lutando = true; _musica_chefe()
		elif not direto and r.x > arena.x - 760: chefe = Chefe.novo(f.info.chefe, arena.y - 230, arena_y(), f.info.tipo == "forte"); chefe.xf = chefe.x; chefe.golpe = "ocupa"; chefe.dir = -1; chefe.fere = false
		return
	chefe.passo(self); var e := chefe
	if e.morre > (110 if e.id == "rainha" else 150):
		if e.id == "rainha": e.morre = -1; _virada()
		else: vence(false)
		return
	if e.ocupado(): # ele está na dele; quando o Ricky entra na arena ele percebe, toma posição, fala e só então a luta começa
		if e.golpe == "ocupa":
			if r.x > arena.x + 150: lutando = true # a câmera enquadra a arena inteira, com o chefe ainda distraído
			if lutando: e.espera += 1
			if e.espera > (40 if conversou or mudo else 95) and (absf(e.x - r.x) < 520 or e.espera > 260): e.golpe = "nota"; e.et = 0
		if e.golpe == "nota":
			r.vx = 0
			if e.et > (34 if conversou or mudo else 58):
				e.golpe = "pose"; e.et = 0; e.t = 0; _musica_chefe(); if not mudo and not e.mini: cena.emit("pre_" + f.info.chefe)
		return
	if e.golpe == "vencida": return
	if e.morre > 0: return
	if (e.golpe == "muda" and e.et == 60 or e.id in ["rainha", "rainhaf", "tiktreta"] and e.t % 1500 == 0) and cor < Loja.coracoes(): item("coracao", (arena.x + arena.y) * .5, arena_y() - 260)
	if r.giro > 0 and absf(e.x - r.x) < 60 + e.w * .5 and absf(e.y - r.y) < 90: e.leva(self, "capa")
	elif r.soco > 6 and not r.poder in ["", "nuvem", "mini"] and absf(e.x - r.x) < 56 + e.w * .5 and absf(e.y - r.y) < 90: e.leva(self, "soco")
	elif absf(e.x - r.x) < (e.w + r.w) * .5 - 8 and r.y > e.y - e.h and r.y - r.h < e.y - 4 and e.alfa > .7:
		if r.vy > 0 and r.y < e.y - e.h * .45 + r.vy / 60: e.leva(self, "pisao"); r.vy = -900 if ctl.p else -700; r.vx = (-1 if r.x < e.x else 1) * 260.0; r.voo = 0; r.y = e.y - e.h
		elif e.inv == 0 and e.fere: machuca("chefe " + e.golpe)
func _musica_chefe() -> void: if not mudo: Som.musica("chefe_" + f.info.chefe if ResourceLoader.exists("res://som/m_chefe_%s.ogg" % f.info.chefe) else "chefe")
## chão da arena: sobe da base do mapa até a superfície, para uma plataforma baixa nunca ser confundida com o piso
var _ay := -1.0
func arena_y() -> float:
	if _ay >= 0: return _ay
	var cx := int((arena.x + 60) / 48); var y := f.alt - 1
	while y > 0 and f.em(cx, y) != Fase.SOLIDO: y -= 1
	while y > 0 and f.duro(f.em(cx, y - 1)): y -= 1
	_ay = y * 48.0 if y > 2 else f.chao(arena.x + 60, 96, f.alt)
	var vv := f.chao(arena.x + 60, 96, f.alt)
	if Engine.has_meta("ver_arena") and vv != _ay: print("BICHO arena ", f.id, " antes ", vv, " agora ", _ay)
	return _ay
# ------------------------------------------------ desenho
func _draw() -> void:
	if f == null: return
	fr = 1.0 if pausado else clampf(Engine.get_physics_interpolation_fraction(), 0, 1); _suave(true); _cena(); _suave(false)
func _cena() -> void:
	var esc := maxf(.5, get_viewport().get_final_transform().get_scale().x * get_viewport().get_screen_transform().get_scale().x) if is_inside_tree() else 1.0; var cs: Vector2 = cam_a.lerp(cam, fr) if cam_a.distance_squared_to(cam) < 40000 else cam
	if treme > 0 and Dados.aj.tremor: cs += Vector2(rng.randf_range(-3, 3), rng.randf_range(-3, 3))
	var o: Vector2 = (cs * esc).round() / esc; position = -o; Dados.px = esc
	var ce: Array = Dados.ceus[tema]; var c1 := Color(ce[0]); var c2 := Color(ce[1]); var R := Rect2(o - Vector2(8, 8), tela + Vector2(16, 16))
	draw_polygon(PackedVector2Array([R.position, R.position + Vector2(R.size.x, 0), R.end, R.position + Vector2(0, R.size.y)]), PackedColorArray([c1, c1, c2, c2]))
	palco.fundo(o); _sala(o, 2)
	_terreno(o)
	if not f.luzes.is_empty(): _pontes(o)
	if not torres.is_empty(): _torres()
	for i in f.bandeiras.size(): var b: Vector2 = f.bandeiras[i]; _base(b.x, b.y, 46); _bandeira(b.x, b.y + 7, i <= marco); _finca(b.x, b.y, 46)
	if f.segredo.x < 1e8: _portal()
	if f.saida.x < 1e8 and not f.info.has("chefe"): _saida()
	if not com_chave and rev == 0 and f.chave.x < 1e8 and f.sala(int(f.chave.x / 48), int(f.chave.y / 48)) != 1: Dados.sp(self, "orbe", q / 6, f.chave.x, f.chave.y + sin(q * .07) * 5, 1, 1.15, cor_p().lightened(.12)); brilha.append([f.chave, cor_p(), 110.0, .45])
	for m in f.molas: _base(m.x, m.y, 44); Dados.sp(self, "mola", 0, m.x, m.y + 6, 1, .62, Color.WHITE, 0, .55 if m.t > 11 else 1.12 if m.t > 0 else 1.0); _finca(m.x, m.y, 44)
	for c in f.rodas: if absf(c.x - o.x - tela.x * .5) < tela.x: _roda(c)
	for p in f.plats: if p.x > o.x - 100 and p.x < o.x + tela.x + 100: _des_plat(p)
	for p in f.peds:
		_base(p.x, p.y, 58); Dados.sp(self, "pedestal", 0, p.x, p.y + 6); _finca(p.x, p.y, 58)
		if p.t == 0: draw_circle(Vector2(p.x, p.y - 44), 26 + sin(q * .1) * 3, Color(COR_F[p.k], .28)); Dados.sp(self, ITEM[p.k], q / 8, p.x, p.y - 24 + sin(q * .08) * 3, 1, .8)
	for j in f.joias: if not (pego >> j.n) & 1: Dados.ic(self, ["gema_v", "gema_a", "gema_l"][j.n], Vector2(j.x, j.y + sin(q * .06 + j.n) * 4), 34, Color.WHITE, (q / 7 + j.n * 3) % (Dados.meta.gema_a.q.size() as int))
	for t in itens: Dados.sp(self, ITEM.get(t.k, t.k), q / 7, t.x, t.y - 2 + sin(q * .1) * 2, 1, .85)
	if sup != null: sup.atras(self, o)
	Engenho.des(self, o, false)
	_avisos(o)
	for e in inim: if e.morre == 0 and e.alfa > .4: _sombra(e.x, e.y, e.w)
	if chefe and chefe.morre == 0: _sombra(chefe.x, chefe.y, chefe.w * chefe.alfa)
	for fl in f.flores: if flor.is_empty() or not is_same(flor.f, fl): if absf(fl.x - cam.x - tela.x * .5) < tela.x: _des_flor(fl)
	if estado != "morto": _sombra(r.x, r.y, 46.0 if r.poder != "gigante" else 74.0)
	for e in inim: _des_inimigo(e)
	if chefe: _des_chefe()
	var na_quina := r.borda > 0 or r.sobe_b > 0 or r.parede != 0 # agarrado na quina: o Ricky fica na frente do capim, com a mão por cima
	_des_treno(false)
	if not na_quina: _des_ricky()
	_des_treno(true)
	for t in tiros: _des_tiro(t)
	for c in capins: if not fincado.has(Vector2i(c[1] / 48.0)): palco.capim(c[0], c[1])
	if na_quina: _des_ricky()
	Engenho.des(self, o, true)
	if not flor.is_empty(): _des_flor(flor.f)
	_agua(o); _sala(o, 1)
	for m in chuva_m + ima: Dados.ic(self, "moeda", Vector2(m[0], m[1]), 34, Color.WHITE, (q / 5) % 8)
	_des_ameaca(o)
	if sup != null and sup.p != "eletrico": sup.frente(self, o)
	for p in fx:
		var a: float = 1.0 - float(p.t) / p.d
		if p.k == "po": Dados.sp(self, "brilho", mini(5, int((1.0 - a) * 6) + int(p.get("s", 0))), p.x, p.y, 1, 1.0 if p.r > 3.4 else .667, Color(p.c, 1.0).lightened(.12))
		elif p.k == "conf":
			if a > .22 or int(p.t) % 4 < 2: Dados.sp(self, "confete" if p.s < 4 else "estrela_m", (int(p.t) / 5 + int(p.r)) % 5 if p.s < 4 else 0, p.x + sin(p.t * .13 + p.r) * 7, p.y, 1, 1.0, p.c)
		elif p.k == "bolha":
			if p.t >= 0: Dados.sp(self, "bolha_m", int(p.r) % 3 if a > .12 else 3, p.x + sin(p.t * .16 + p.r) * 4, p.y, 1, 1.0, Color(1, 1, 1, .85))
		elif p.k == "lasca": _lasca(p, a)
		elif p.k in ["bl", "bdp"]: Bundada.des(self, p)
		elif p.k == "pedaco": Trono.des_pedaco(self, p)
		elif p.k == "estala": _estala(p)
		elif p.k == "migalha":
			if p.t >= 0 and (a > .3 or int(p.t) % 4 < 2): var v := (Vector2(p.x, p.y) - Vector2(p.r, p.r) * .5).snapped(Vector2(1.5, 1.5)); draw_rect(Rect2(v - Vector2(1.5, 1.5), Vector2(p.r + 3, p.r + 3)), Color("1b0f16")); draw_rect(Rect2(v, Vector2(p.r, p.r)), p.c)
		elif p.k == "lgelo": Dados.sp(self, "gelo_lasca", int(p.r) % 5, p.x, p.y, 1 if int(p.r) % 2 else -1, 1.0, Color(1, 1, 1, minf(1, a * 2.5)), snappedf(p.t * .24 * (1 if int(p.r) % 2 else -1), PI / 8))
		elif p.k == "torrao": Dados.sp(self, Toca.nome("c", int(palco.w)), int(p.r), p.x, p.y, 1, 1.0, Color(1, 1, 1, minf(1, a * 3)), snappedf(p.t * .22 * (1 if int(p.r) % 2 else -1), PI / 4))
		elif p.k == "caco": var v := Vector2(p.x, p.y) - Vector2(p.r, p.r); draw_rect(Rect2(v - Vector2(2, 2), Vector2(p.r * 2 + 4, p.r * 2 + 4)), Color(.07, .04, .08)); draw_rect(Rect2(v, Vector2(p.r * 2, p.r * 2)), p.c); draw_rect(Rect2(v, Vector2(p.r * 2, 3)), p.c.lightened(.35))
		elif p.k == "moedab": # sobe girando, para no alto, desce um pouco e estoura em brilho
			var u := float(p.t) / 30.0; var yy: float = p.y + p.r * (34.0 + 84.0 * sin(minf(u, 1.0) * PI * .72))
			if p.t < 30: Dados.ic(self, "moeda", Vector2(p.x, yy), 34, Color.WHITE, (p.t / 2) % 8)
			else: for z in 6: var an := z * TAU / 6 + .3; var rr: float = 8.0 + (p.t - 30) * 4.0; draw_rect(Rect2(p.x + cos(an) * rr - 2, yy + sin(an) * rr - 2, 4, 4), Color(1, .95, .5, 1.0 - (p.t - 30) / 6.0))
		elif p.k == "moeda": Dados.ic(self, "moeda", Vector2(p.x, p.y), 26, Color(1, 1, 1, minf(1, a * 2)))
		elif p.k == "arco": # meia-lua que varre de trás para a frente, rente ao chão
			var u := 1.0 - a; var de := -2.5 + u * 1.5; var ate := minf(.35, de + 2.3 * sin(minf(1, u * 1.6 + .25) * PI * .5)); var cc: Color = p.c
			for z in 15:
				var g: float = lerpf(de, ate, z / 14.0); var gr_: float = sin(z / 14.0 * PI) * 9.0 * (.5 + a * .5) * float(p.r) / 46.0; var q0 := Vector2(p.x + cos(g) * p.r * p.dr, p.y + sin(g) * p.r * .55).snapped(Vector2(1.5, 1.5)); var tm := Vector2(gr_, gr_).snapped(Vector2(1.5, 1.5))
				draw_rect(Rect2(q0 - tm * .5, tm), Color(cc.r, cc.g, cc.b, .85 * minf(1, a * 1.8))); draw_rect(Rect2(q0 - tm * .25, tm * .5), Color(1, 1, 1, .95 * minf(1, a * 1.8)))
		elif p.k == "anel": for z in 16: var an: float = z * TAU / 16.0; Dados.sp(self, "brilho", clampi(int((1.0 - a) * 6), 0, 5), p.x + cos(an) * p.r * (1.1 - a * a), p.y + sin(an) * p.r * (1.1 - a * a), 1, 1.0, p.c)
		elif p.k == "ef": var nq: int = Dados.meta[p.n].q.size(); Dados.sp(self, p.n, mini(nq - 1, p.t * nq / int(p.d)), p.x, p.y, p.dr, p.e)
		elif p.k == "guarda": var u := 1.0 - a; var de := Vector2(p.x, p.y).lerp(Vector2(r.x - r.dir * 7, r.y - 30), u * u); Dados.sp(self, "orbe", int(p.t) / 2, de.x, de.y - sin(u * PI) * 46, 1, 1.15 - .75 * u * u, cor_p().lightened(.12))
		elif p.k == "bum": for z in 9: var an: float = z * TAU / 9.0 + p.r; Dados.sp(self, "puf", clampi(int((1.0 - a) * 8), 0, 7), p.x + cos(an) * p.r * (1.0 - a), p.y + 14 + sin(an) * p.r * (1.0 - a), 1, 1.0, Color(1, .86, .6))
static var antigo := false # só para gravar o antes e depois
const COR_JT := [Color.WHITE, Color(.45, .8, 1), Color(1, .85, .5), Color(.6, .9, 1), Color(.5, 1, .45), Color(1, .55, .15), Color(.9, .97, 1), Color(.9, .5, 1), Color(.92, .92, .95), Color(1, .3, .35), Color(.4, .9, 1)]
## jato do mundo: a boca borbulha, treme e incha no aviso; o jato nasce do buraco, corre e se solta lá em cima quando acaba
func _des_jato(jt: Dictionary) -> void:
	var w := palco.w; var kj: int = (q + jt.f) % 180; var c: Color = COR_JT[w]; var d: int = 1 if (jt.f / 7) % 2 == 0 else -1; var viva := not pausado and not mudo
	if not jt.has("lados"): # peça do lado só onde há chão embaixo e nada na frente
		jt.lados = 0
		for z in [[-1, 1], [1, 2]]: if f.duro_em(jt.x + z[0] * 56, jt.y + 10) and f.duro_em(jt.x + z[0] * 26, jt.y + 10) and not f.duro_em(jt.x + z[0] * 52, jt.y - 12): jt.lados |= z[1]
	for z in [-1, 0, 1]: # o capim da frente abre espaço para a nascente
		if z == 0 or jt.lados & (1 if z < 0 else 2): fincado[Vector2i(Vector2(jt.x + z * 48, jt.y + 4) / 48.0)] = true
		var vr := int(jt.x / 48.0) * 7 % 5; jt.lados |= (4 if vr % 2 == 1 else 0) | (8 if vr > 2 else 0)
	Dados.jorra(self, w, kj, q + jt.f, jt.x, jt.y + 13, d, 1.0, jt.lados, Nascente.teto(f, jt))
	if kj >= 90 and kj < 125 and kj % 6 == 0 and viva: faisca(jt.x + rng.randf_range(-9, 9), jt.y - 24, c, 1, 70 + (kj - 90) * 3)
	if kj >= 125:
		var t := kj - 125; brilha.append([Vector2(jt.x, jt.y - 80), c, 180.0, [.7, .35, .0, .18, .7, .9, .1, .7, .0, .7, .9][w]])
		var tt := Nascente.teto(f, jt); if tt < 180 and t > 7 and t < 46 and q % 3 == 0 and viva: faisca(jt.x, jt.y - tt + 6, c, 3, 230) # bate no teto e espirra
		if t == 1 and viva: faisca(jt.x, jt.y - 24, c, 9, 190)
## jatos, marcas no chão, raios e vento
func _avisos(o: Vector2) -> void:
	var cj: Color = {"gelo": Color(.6, .9, 1), "ceu": Color(.95, 1, 1), "metal": Color(.9, .9, .95), "cristal": Color(.9, .5, 1), "sombra": Color(.6, 1, .5), "colinas": Color(.6, .85, 1), "floresta": Color(.6, .85, 1), "deserto": Color(1, .85, .5), "final": Color(1, .5, .7)}.get(tema, Color(1, .55, .15))
	for jt in f.jatos:
		if absf(jt.x - o.x - tela.x * .5) > tela.x * .6: continue
		if not antigo and Dados.meta.has("jn%d_b" % palco.w): _des_jato(jt); continue
		var e := Fase.jato(jt, q); draw_rect(Rect2(jt.x - 24, jt.y - 9, 48, 9), Color(.13, .07, .06)); draw_rect(Rect2(jt.x - 22.5, jt.y - 9, 45, 3), Color(.72, .42, .20)); for z in 5: draw_rect(Rect2(jt.x - 18 + z * 9, jt.y - 9, 4.5, 3), Color(.20, .08, .06) if e == 0 else cj.darkened(.1)); draw_rect(Rect2(jt.x - 21, jt.y - 3, 42, 3), Color(.42, .22, .12))
		if e == 1: for i in 4: var yy := fposmod(q * 1.6 + i * 9, 30); draw_rect(Rect2(jt.x - 9 + i * 5, jt.y - 12 - yy, 3, 3), Color(cj, 1 - yy / 30))
		if e == 2:
			brilha.append([Vector2(jt.x, jt.y - 70), cj, 170.0, .7])
			var kj: int = (q + jt.f) % 180 - 125; var nj: String = "jato_" + {"gelo": "gelo", "ceu": "gelo", "colinas": "gelo", "floresta": "gelo", "cristal": "roxo", "final": "roxo", "sombra": "verde"}.get(tema, "fogo"); Dados.sp(self, nj, q / 3, jt.x, jt.y - 5, 1 if (jt.f / 7) % 2 == 0 else -1, 1.0, Color.WHITE, 0.0, minf(1, minf((kj + 2) / 9.0, (56 - kj) / 9.0))); if q % 7 == 0 and not pausado: faisca(jt.x, jt.y - 90, cj, 1, 90)
	if sup != null and sup.p == "eletrico": sup.frente(self, o)
	for m in marcas:
		if m.t < 0 or m.t > 58: continue
		var k: float = m.t / 62.0; var c := Color(1, .25, .3, .25 + .3 * absf(sin(m.t * .3))); draw_set_transform(Vector2(m.x, m.y - 2), 0, Vector2(1, .28)); draw_circle(Vector2.ZERO, 12 + 18 * k, c); draw_set_transform(Vector2.ZERO)
		draw_polygon(PackedVector2Array([Vector2(m.x - 16, m.y - 420), Vector2(m.x + 16, m.y - 420), Vector2(m.x + 16, m.y), Vector2(m.x - 16, m.y)]), PackedColorArray([Color(1, .4, .4, 0), Color(1, .4, .4, 0), c, c]))
	for l in raios:
		var x2: float = arena.y if l.dir > 0 else arena.x; var a := minf(l.x + l.dir * 30, x2); var b := maxf(l.x + l.dir * 30, x2)
		if l.t < 38: draw_rect(Rect2(a, l.y - 1.5, b - a, 3), Color(1, .3, .3, .35 + .4 * absf(sin(l.t * .5))))
		elif l.has("agua"): _jorro(l, a, b)
		elif not antigo: _feixe(l, a, b, chefe.cor_luz if chefe else Color(1, .4, .4))
		else: var h := 15.0 * clampf((66 - l.t) / 12.0, 0, 1); draw_rect(Rect2(a, l.y - h, b - a, h * 2), chefe.cor_luz if chefe else Color(1, .4, .4)); draw_rect(Rect2(a, l.y - h * .5, b - a, h), Color(1, .95, .95)); brilha.append([Vector2((a + b) * .5, l.y), Color(1, .4, .4), 300.0, .7])
	var sp := sopro()
	if absf(sp) > .5: for i in 26: var y := fposmod(i * 71.0 + q * .4, tela.y); var x := fposmod(i * 163.0 + q * signf(sp) * (9 + i % 4 * 2), tela.x + 120) - 60; draw_rect(Rect2(o + Vector2(x, y), Vector2(30 + i % 3 * 16, 1.5)), Color(1, 1, 1, .32))
## feixe de energia: nasce da mira, engrossa, corre com nós de luz, solta estalos na borda e afina até sumir
func _feixe(l: Dictionary, a: float, b: float, cor_: Color) -> void:
	var k := minf(clampf((l.t - 37) / 4.0, 0, 1), clampf((66 - l.t) / 9.0, 0, 1)); var x0: float = l.x + l.dir * 30; var n := int((b - a) * minf(1.0, (l.t - 37) / 4.0) / 6)
	var es := cor_.darkened(.62); var me := cor_; var cl := cor_.lightened(.55)
	for i in n:
		var x: float = x0 + l.dir * i * 6 - (6 if l.dir < 0 else 0); var u: float = i * 6 - l.t * 26.0; var no := pow(maxf(0, sin(u * .035)), 6.0); var h := roundf((11.0 + 2.5 * sin(u * .09) + 1.5 * sin(u * .23 + l.t) + no * 7.0) * k * minf(1.0, .45 + i * .08) / 1.5) * 1.5; var oy := roundf(sin(u * .05) * 1.5 / 1.5) * 1.5
		if h < 1: continue
		draw_rect(Rect2(x, l.y + oy - h - 3, 6, h * 2 + 6), es); draw_rect(Rect2(x, l.y + oy - h, 6, h * 2), me); draw_rect(Rect2(x, l.y + oy - h * .62, 6, h * 1.24), cl); draw_rect(Rect2(x, l.y + oy - h * .30, 6, maxf(1.5, h * .60)), Color.WHITE)
		if posmod(i * 7 + l.t / 2, 23) == 0: # estalo na borda
			var s := -1.0 if (i / 3) % 2 == 0 else 1.0; var p0 := Vector2(x, l.y + s * (h + 3)); for z in 4: var p1 := p0 + Vector2(l.dir * 4.5, s * (4.5 if z % 2 == 0 else -1.5)); draw_rect(Rect2(p0.snapped(Vector2(1.5, 1.5)), Vector2(4.5, 3)), cl if z < 2 else me); p0 = p1
	var bx := x0; for z in 3: draw_circle(Vector2(bx, l.y), (17.0 - z * 5) * k * (1 + .08 * sin(l.t * 1.9)), [es, me, Color.WHITE][z]) # bola de luz na saída
	var px: float = x0 + l.dir * n * 6; if not pausado and q % 2 == 0: faisca(px, l.y, cl, 5, 240)
	brilha.append([Vector2((a + b) * .5, l.y), cor_, 320.0, .8])
## jato de lágrimas: degraus de um pixel, espuma correndo na borda e respingo na ponta
func _jorro(l: Dictionary, a: float, b: float) -> void:
	var k := minf(clampf((l.t - 37) / 5.0, 0, 1), clampf((66 - l.t) / 10.0, 0, 1)); var cum := (b - a) * minf(1.0, (l.t - 37) / 6.0); var x0: float = l.x + l.dir * 24; var n := int(cum / 6)
	for i in n:
		var x: float = x0 + l.dir * i * 6 - (6 if l.dir < 0 else 0); var u: float = i * 6 - l.t * 22.0; var ab := minf(1.0, .35 + i * .03); var h := roundf((13.0 + 3.0 * sin(u * .045) + 2.0 * sin(u * .11 + 1.0)) * k * ab / 1.5) * 1.5; var oy := roundf(sin(u * .03) * 2.0 / 1.5) * 1.5
		draw_rect(Rect2(x, l.y + oy - h - 3, 6, h * 2 + 6), Color("123c78")); draw_rect(Rect2(x, l.y + oy - h, 6, h * 2), Color("1f8fe0")); draw_rect(Rect2(x, l.y + oy - h, 6, h * 1.35), Color("46c4ff")); draw_rect(Rect2(x, l.y + oy - h * .72, 6, maxf(1.5, h * .4)), Color("a8f0ff") if fposmod(u, 66.0) < 42 else Color("6cd6ff"))
		if posmod(int(u / 6), 13) == 0: draw_rect(Rect2(x, l.y + oy - h - 9 - absf(sin(i * 1.7)) * 9, 4.5, 4.5), Color("a8f0ff"))
	var px: float = x0 + l.dir * n * 6; if not pausado and q % 2 == 0: faisca(px, l.y, Color(.6, .9, 1), 5, 240)
	brilha.append([Vector2((a + b) * .5, l.y), Color(.4, .8, 1), 300.0, .5])
## sombra oval no chão, menor e mais clara quanto mais alto está o corpo
func _sombra(x: float, y: float, w: float) -> void:
	var c := f.chao(x, y - 10, 8)
	if c == INF: return
	var k := clampf(1.0 - (c - y) / 300.0, .25, 1); draw_set_transform(Vector2(x, c - 1), 0, Vector2(w * .62 * k / 20, .27 * k)); draw_circle(Vector2.ZERO, 20, Color(.03, .01, .10, .36 * k)); draw_set_transform(Vector2.ZERO)
## objetos fincados: sombra de contato embaixo e tufos do próprio chão na frente da base
var fincado := {} # casas onde o capim não passa por cima da base do objeto
func _base(x: float, y: float, w: float) -> void:
	for px in [x - w * .5, x + w * .5]: fincado[Vector2i(floori(px / 48), floori((y + 4) / 48))] = true
	for z in [[1.25, .20], [1.0, .30]]: draw_set_transform(Vector2(x + 2, y + 5), 0, Vector2(w * z[0] * .5 / 20, .30 * z[0])); draw_circle(Vector2.ZERO, 20, Color(.03, .02, .06, z[1]))
	draw_set_transform(Vector2.ZERO)
## bandeira: o mastro fica parado e o pano ondula coluna por coluna, com luz e sombra nas dobras; ao ser tocada, sobe e vibra
var band_t := {}
func _bandeira(x: float, y: float, on: bool) -> void:
	var m: Dictionary = Dados.meta.bandeira; var a: Array = m.q[0]; var k: float = m.k; var tx: Texture2D = Dados.fo(m.folha); var c := Color.WHITE if on else Color(.62, .64, .80); var id_ := int(x)
	if on and not band_t.has(id_): band_t[id_] = q
	var novo := clampf(1.0 - (q - int(band_t.get(id_, -999))) / 70.0, 0, 1); var o := Vector2(x - a[4] * k, y - a[5] * k); var forca := (3.4 if on else 2.0) + novo * 5.0 + absf(f.sopro) * .6; var vel_ := .11 + novo * .16
	var ab := .32 # sem tocar: no alto do mastro, recolhida; ao tocar abre num estalo
	if on: var u_ := clampf((1.0 - novo) * 70.0 / 20.0, 0, 1); ab = lerpf(.32, 1.0, 1.0 + 2.2 * pow(u_ - 1.0, 3) + 1.2 * pow(u_ - 1.0, 2))
	draw_texture_rect_region(tx, Rect2(o, Vector2(40, a[3]) * k), Rect2(a[0], a[1], 40, a[3]), c); draw_texture_rect_region(tx, Rect2(o + Vector2(40, 140) * k, Vector2(a[2] - 40, a[3] - 140) * k), Rect2(a[0] + 40, a[1] + 140, a[2] - 40, a[3] - 140), c)
	for z in 25:
		var sx := 40.0 + z * 3.2; var lw := minf(3.2, a[2] - sx); if lw <= 0: break
		var u := z / 25.0; var on_ := sin(q * vel_ - z * .36); var dy := roundf(on_ * forca * (.25 + u) * 1.0 + (1.0 - minf(ab, 1.0)) * u * 40.0); var luz_ := 1.0 + .20 * cos(q * vel_ - z * .36) * (.3 + u)
		draw_texture_rect_region(tx, Rect2(o + Vector2(40.0 + z * 3.2 * ab, 20 + dy) * k, Vector2(lw * ab + .4, 74) * k), Rect2(a[0] + sx, a[1] + 20, lw, 74), Color(c.r * luz_, c.g * luz_, c.b * luz_))
func _finca(x: float, y: float, w: float) -> void:
	var c := palco.cor_chao(); if palco.cast: return
	var n := "tufo" if palco.w in [1, 4, 6] else "monte"
	for z in [[-.72, 1, 9.0], [.72, 2, 9.0], [-.60, 2, 13.0], [.60, 0, 13.0]]: Dados.sp(self, n, z[1], x + w * z[0], y + z[2], 1 if z[0] > 0 else -1, 1.0, c)
## altura da onda (em degraus de um pixel) num ponto da superfície
func _onda(x: float) -> float: return roundf((sin(q * .040 + x * .030) * 2.2 + sin(q * .027 - x * .013) * 1.7) / 1.5) * 1.5
func _agua(o: Vector2) -> void:
	if not f.info.has("agua"): return
	var x0 := maxi(0, floori(o.x / 48)); var x1 := mini(f.larg - 1, floori((o.x + tela.x) / 48) + 1); var c1 := Color(.16, .62, .92, .34); var c2 := Color(.03, .16, .46, .66)
	for x in range(x0, x1 + 1):
		var ini := -1
		for y in f.alt + 1:
			var a := y < f.alt and f.em(x, y) in [Fase.AGUA, Fase.CORRENTE]
			if a and f.em(x, y) == Fase.CORRENTE: for z in 3: var s := fposmod(-q * 4.0 + x * 13 + y * 31 + z * 17, 60) - 12; Dados.sp(self, "bolha_m", z % 2, x * 48 + clampf(s, 0, 48), y * 48 + 10 + z * 14, 1, .9, Color(1, 1, 1, .75))
			if a and ini < 0: ini = y
			elif not a and ini >= 0:
				var livre: bool = f.em(x, ini - 1) == 0; var yb := y * 48.0; var yt := ini * 48.0; var base := yt + (15.0 if livre else 0.0); var fundo_ := 420.0; var ys: float = f.nivel.get(ini * f.larg + x, ini) * 48.0 # a cor é a da profundidade de verdade, também embaixo de pedra
				var ca := c1.lerp(c2, clampf((base - ys) / fundo_, 0, 1)); var cb := c1.lerp(c2, clampf((yb - ys) / fundo_, 0, 1))
				draw_polygon(PackedVector2Array([Vector2(x * 48, base), Vector2(x * 48 + 48, base), Vector2(x * 48 + 48, yb), Vector2(x * 48, yb)]), PackedColorArray([ca, ca, cb, cb]))
				if livre: # crista: degraus de um pixel, espuma fina e um fio de luz logo abaixo
					for k in 16:
						var xs := x * 48.0 + k * 3; var h := yt + 8.0 + _onda(xs); draw_rect(Rect2(xs, h, 3, base - h), ca); draw_rect(Rect2(xs, h, 3, 1.5), Color(.92, 1, 1, .95)); draw_rect(Rect2(xs, h + 1.5, 3, 1.5), Color(.55, .90, 1, .60)); if fposmod(xs * .7 - q * .35, 57) < 17: draw_rect(Rect2(xs, h + 6, 3, 1.5), Color(.85, 1, 1, .38))
				for yy in range(ini, y): # riscos de luz passeando no fundo
					var u := fposmod(x * 37.0 + yy * 61.0 + q * .22, 96.0); if u < 48 and (x + yy) % 2 == 0: draw_rect(Rect2(floorf((x * 48 + u) / 1.5) * 1.5, yy * 48 + 9 + (x * 13 + yy * 7) % 30, minf(48 - u, 9 + (x * 5 + yy) % 3 * 6), 1.5), Color(.75, .96, 1, .20 * sin(u / 48.0 * PI)))
				if (x * 7) % 5 == 0: var al := yb - yt - 20; if al > 30: var u := fposmod(q * .75 + x * 91.0, al + 60); if u < al: Dados.sp(self, "bolha_m", x % 3, x * 48 + 24 + sin(q * .05 + x) * 5, yb - u, 1, .8, Color(1, 1, 1, .55))
				ini = -1
func _saida() -> void:
	var s := f.saida; draw_circle(s + Vector2(0, -70), 60 + sin(q * .06) * 4, Color(1, .95, .5, .18)); _base(s.x, s.y, 60); Dados.sp(self, "cristal_save", 0, s.x, s.y + 7, 1, 1.15); _finca(s.x, s.y, 60); Dados.ic(self, "estrela", s + Vector2(0, -118 + sin(q * .05) * 6), 40)
func _terreno(o: Vector2) -> void:
	var x0 := maxi(0, floori(o.x / 48) - 1); var x1 := mini(f.larg - 1, floori((o.x + tela.x) / 48) + 1); var y0 := maxi(0, floori(o.y / 48) - 1); var y1 := mini(f.alt - 1, floori((o.y + tela.y) / 48) + 1)
	var esc := Color(.07, .04, .08); var obj := []; var bord := []; var lados := []; var ramp := []; brilha.clear(); capins.clear(); palco.enfeites(o)
	for y in range(y0, y1 + 1):
		for x in range(x0, x1 + 1):
			var c := f.ve(x, y); var p := Vector2(x * 48, y * 48)
			if c == 0: continue
			if c == Fase.SOLIDO:
				var ac := f.ve(x, y - 1); var topo := ac != Fase.SOLIDO and ac != Fase.RAMPA_D and ac != Fase.RAMPA_E and not ac in [Fase.ESTEIRA_D, Fase.ESTEIRA_E, Fase.LAVA] and y > 0; var fu := _fundura(x, y)
				if topo: palco.chao(x, y, p, Color.WHITE); capins.append([x, p])
				else: palco.corpo(x, y, p, fu)
				if f.ve(x - 1, y) != Fase.SOLIDO and f.ve(x - 1, y) != Fase.RAMPA_D and x > 0: lados.append([true, topo, y, p, fu])
				if f.ve(x + 1, y) != Fase.SOLIDO and f.ve(x + 1, y) != Fase.RAMPA_E and x < f.larg - 1: lados.append([false, topo, y, p, fu])
				if y < f.alt - 1 and f.ve(x, y + 1) != Fase.SOLIDO: bord.append(Rect2(p + Vector2(0, 45), Vector2(48, 3)))
			elif c == Fase.RAMPA_D or c == Fase.RAMPA_E: ramp.append([p, 48.0 if c == Fase.RAMPA_D else 0.0, 0.0 if c == Fase.RAMPA_D else 48.0, x, y])
			else: obj.append([c, x, y, p])
	for l in lados: palco.lado(l[0], l[1], l[2], l[3], l[4])
	for l in ramp: palco.rampa(l[0], l[1], l[2], l[3], l[4]) # a ladeira vem por último: nenhum canto de terra passa por cima da grama
	var mb := palco.w # a borda do próprio mundo
	for l in lados: # pedras e mato saindo da parede
		if palco.cast: break
		var p: Vector2 = l[3]; var xb := int(p.x / 48); var vz := f.em(xb + (-1 if l[0] else 1), l[2]); if Fase.duro(vz) or vz == Fase.ESCADA: continue
		var hv: int = (xb * 7 + l[2] * 5) % 4; Dados.sp(self, "tl_%d" % mb, hv, p.x + (1.5 if l[0] else 46.5), p.y + (12 if l[1] else 0), -1 if l[0] else 1, 1.0, l[4], 0.0, .75 if l[1] else 1.0)
		if not Fase.duro(f.em(xb, l[2] + 1)) and l[2] < f.alt - 1: Dados.sp(self, "tc_%d" % mb, hv % 2, p.x + (1.5 if l[0] else 46.5), p.y + 46.5, -1 if l[0] else 1, 1.0, l[4])
	var dc := float(f.info.get("dica", "0")) # rachaduras que denunciam os esconderijos: claras no mundo 1, quase nada no 9
	if dc > 0:
		for y in range(y0, y1 + 1):
			for x in range(x0, x1 + 1):
				var cf := f.em(x, y)
				if cf != Fase.FALSA and cf != Fase.CHAO_F: continue
				var pc := Vector2(x * 48, y * 48); var mk: int = (x * 3 + y) % 2
				for z in [[8, 12, 6, 3], [14, 15, 3, 9], [17, 24, 9, 3], [26, 27, 3, 9], [29, 36, 9, 3], [23, 18, 3, 6], [11, 24, 3, 9], [32, 24, 3, 12]]: var qx: float = z[0] if mk == 0 else 45 - z[0] - z[2]; draw_rect(Rect2(pc + Vector2(qx, z[1]), Vector2(z[2], z[3])), Color(.05, .03, .05, .85 * dc)); draw_rect(Rect2(pc + Vector2(qx, z[1] + z[3]), Vector2(z[2], 1.5)), Color(1, .9, .7, .5 * dc))
				var al_ := 900.0 if Loja.tem("radar") else 330.0
				if Vector2(pc.x + 24, pc.y + 24).distance_to(Vector2(r.x, r.y - 36)) < al_ and (cf == Fase.CHAO_F or not Fase.duro(f.em(x, y - 1)) or f.em(x, y - 1) == Fase.FALSA): var bq := (q + x * 37 + y * 11) % (150 if al_ > 400 else 210); if bq < 36: Dados.sp(self, "brilho", bq / 6, pc.x + 24, pc.y + (4 if cf == Fase.CHAO_F else 24), 1, 1.5, cor_p().lightened(.35)); if al_ > 400: brilha.append([pc + Vector2(24, 24), cor_p(), 90.0, .5])
				if absf(pc.x + 24 - r.x) < 150 and (q + x * 7) % 230 == 0 and not pausado: poeira(pc.x + 24, pc.y + (0 if cf == Fase.CHAO_F else 40), 1) # um sopro de poeira por perto
	for b in bord:
		var xb := int(b.position.x / 48); var yb := int(b.position.y / 48); if Fase.duro(f.em(xb, yb + 1)) or f.em(xb, yb + 1) == Fase.ESCADA: draw_rect(b, Color(esc, .6)); continue
		if palco.cast: palco.barra(xb, b.position, _fundura(xb, yb)); continue
		Dados.sp(self, "tb_%d" % mb, (xb * 5 + yb * 3) % 4, b.position.x, b.position.y + 1.5, 1, 1.0, _fundura(xb, yb))
	for b in obj:
		var p: Vector2 = b[3]; var kk: int = b[2] * f.larg + b[1]; var sob := 0.0
		if batidas.has(kk): sob = -sin(batidas[kk] / 10.0 * PI) * 12; batidas[kk] -= 1; if batidas[kk] <= 0: batidas.erase(kk)
		match b[0]:
			Fase.TIJOLO: _bloco(3, p, sob)
			Fase.CAIXA: _bloco(0, p, sob)
			Fase.CAIXA_P: _bloco(1, p, sob); draw_rect(Rect2(p + Vector2(8, 8 + sob), Vector2(32, 32)), Color(1, .95, .6, .16 + .14 * sin(q * .12)))
			Fase.USADA: _bloco(2, p, sob)
			Fase.PEDRA: _bloco(4, p, sob)
			Fase.PLAT when luz_c.has(b[2] * f.larg + b[1]):
				pass # a ponte de raio é desenhada inteira, de um suporte ao outro
			Fase.PLAT: palco.plat(b[1], b[2], p)
			Fase.PISCA_A, Fase.PISCA_B, Fase.PISCA_X:
				var rosa: bool = f.piscas.get(kk, "a") == "a"; var cp := Color("ff4fa8") if rosa else Color("35b8ff"); var falta := Fase.PISCA - q % Fase.PISCA
				if b[0] == Fase.PISCA_X:
					for z in 4: draw_rect(Rect2(p + Vector2([3, 33, 3, 33][z], [3, 3, 42, 42][z]), Vector2(12, 3)), Color(cp, .75)); draw_rect(Rect2(p + Vector2([3, 42, 3, 42][z], [3, 3, 33, 33][z]), Vector2(3, 12)), Color(cp, .75))
					if falta < 40 and (falta / 6) % 2 == 0: _tema("pis_a" if rosa else "pis_e", 0, p, Vector2(48, 48), Color(1, 1, 1, .45))
				else:
					_tema("pis_a" if rosa else "pis_e", 0, p, Vector2(48, 48), Color.WHITE if falta >= 40 or (falta / 6) % 2 == 0 else Color(1.7, 1.7, 1.7)); if (b[1] + b[2]) % 3 == 0: brilha.append([p + Vector2(24, 24), cp, 110.0, .35])
			Fase.CANHAO_E, Fase.CANHAO_D:
				if not antigo: # respira, puxa o ar, cospe, recua e volta
					var ld := -1 if b[0] == Fase.CANHAO_E else 1; var k_: int = 150 - (q + (b[1] * 31 + b[2] * 17) % 150) % 150
					torres.append([Vector2(p.x + 24, p.y + 48), ld, k_, b[1]])
					if k_ < 34 or k_ > 138: brilha.append([p + Vector2(24 + ld * 34, 20), COR_LIQ[palco.w], 80.0, .5])
					continue
				var dc_ := -1 if b[0] == Fase.CANHAO_E else 1; var kc: int = 150 - (q + (b[1] * 31 + b[2] * 17) % 150) % 150; var rec := maxf(0, kc - 138) * .7 # coice do tiro; antes dele a boca incha e acende
				var atira := kc > 136 or kc < 12; var mc: Dictionary = Dados.meta["can18_%d" % palco.w]; var qc: Array = mc.q[1 if atira else 0]; var carga := clampf((40 - kc) / 40.0, 0, 1) if kc < 40 else 0.0; var inc := .05 * carga * sin(kc * 1.1) - (.10 * clampf((kc - 138) / 12.0, 0, 1))
				draw_set_transform(p + Vector2(24 - dc_ * rec + sin(kc * 2.3) * carga * 1.6, 50), 0, Vector2(-1.1 * dc_ * (1 + inc), 1.1 * (1 - inc))); draw_texture_rect_region(Dados.fo("arte18"), Rect2(-qc[4], -qc[5], qc[2], qc[3]), Rect2(qc[0], qc[1], qc[2], qc[3]), Color.WHITE.lerp(Color(1.35, 1.25, 1.1), carga * .6)); draw_set_transform(Vector2.ZERO)
				if kc < 34: brilha.append([p + Vector2(24 + dc_ * 34, 20), COR_LIQ[palco.w], 70.0, .5])
			Fase.ESPINHO:
				var me: Dictionary = Dados.meta["esp18_%d" % palco.w]; var qe: Array = me.q[0]; var xi := 0
				if not antigo and Dados.meta.has("esp18_%d_v" % palco.w): me = Dados.meta["esp18_%d_v" % palco.w]; qe = me.q[(q / (5 if palco.w in [6, 10] else 7)) % 8]
				while f.em(b[1] - xi - 1, b[2]) == Fase.ESPINHO: xi += 1
				var mei := xi % 2; var he: float = qe[3] * 1.1; draw_texture_rect_region(Dados.fo(me.folha), Rect2(p.x, p.y + 50 - he, 48, he), Rect2(qe[0] + qe[2] * .5 * mei, qe[1], qe[2] * .5, qe[3]))
			Fase.ESCADA: pass
			Fase.LAVA: pass
			Fase.GELO: _liga(b, p)
			Fase.MATO: _liga(b, p)
			Fase.PORTA: Dados.ic(self, "porta_el", p + Vector2(24, 24), 48.5, Color(1, 1, 1).lerp(Color(1.3, 1.3, .9), sin(q * .15) * .5 + .5))
			Fase.TERMINAL:
				var ac_: int = lampadas.get(kk, -1); var pv := 0.0
				if ac_ >= 0: var dl := q - ac_; pv = 1.0 if dl > 26 else (1.0 if (dl / 3) % 2 == 0 else .2); brilha.append([p + Vector2(24, -14), Color(1, .88, .45), 330.0 * pv, .55]); brilha.append([p + Vector2(24, -14), Color.WHITE, 120.0 * pv, .5])
				Dados.sp(self, "lampada", 1 if pv > .5 else 0, p.x + 24, p.y + 50, 1, 1.0)
				if ac_ < 0 and q % 50 < 6 and absf(p.x - r.x) < 420: draw_polyline(PackedVector2Array([p + Vector2(16, -24), p + Vector2(23, -14), p + Vector2(19, -8), p + Vector2(28, 2)]), Color(1, .95, .5, .9), 2)
			Fase.RACHADA: Dados.ic(self, "rachada", p + Vector2(24, 24), 48.5)
			Fase.TERRA: Dados.ic(self, "terra", p + Vector2(24, 24), 48.5)
			Fase.FRESTA: Dados.ic(self, "fresta", p + Vector2(24, 24), 48.5)
			Fase.FRAGIL: Dados.ic(self, "fragil", p + Vector2(24, 24), 48.5)
			Fase.PORTAO: Dados.ic(self, "portao", p + Vector2(24, 24), 48.5)
			Fase.ESTEIRA_D, Fase.ESTEIRA_E: _piso_vivo(b[1], b[2], b[0])
			Fase.SOBE:
				var bv := .55 if f.em(b[1] - 1, b[2]) != Fase.SOBE or f.em(b[1] + 1, b[2]) != Fase.SOBE else 1.0; var tv := 0.0; while tv < 3 and f.em(b[1], b[2] - int(tv) - 1) == Fase.SOBE: tv += 1 # some no topo e afina na borda
				for i in 4: var ve := 3.4 + _acaso_v(b[1] * 4 + i) * 3.2; var u := fposmod(-q * ve + _acaso_v(b[1] * 7 + i * 3) * 480 - b[2] * 0.0, 144.0) - fposmod(b[2] * 48.0, 144.0); var cv := 14.0 + ve * 3.0; if u > -cv and u < 48: draw_rect(Rect2((p + Vector2(5 + i * 12 + sin(q * .045 + i * 2 + b[1]) * 3.5, u)).snapped(Vector2(1.5, 1.5)), Vector2(1.5 if i % 2 else 3.0, cv)), Color(1, 1, 1, .30 * bv * (.35 + tv * .22)))
				if (b[1] + b[2]) % 2 == 0: var u := fposmod(-q * 3.1 + b[1] * 29 + b[2] * 48, 96); var fo_: Array = palco.FOLHA[palco.w]; Dados.sp(self, "folha", int(q / 5 + b[1]) % 6, p.x + 24 + sin(q * .09 + b[2]) * 15, p.y + u, 1, 1.0, Color(fo_[(b[1] + b[2]) % fo_.size()])) # o vento leva para cima o que há no chão daquele mundo
			Fase.PRESSAO: Dados.sp(self, "pressao", 0, p.x + 24, p.y + 49)
		if b[0] == Fase.ESCADA and palco.cast: palco.poe("esc", p, palco.reg("esc", 0, 32, 32 * posmod(b[2], 2), 32)) # escada do castelo
		elif b[0] == Fase.ESCADA: var m: Dictionary = Dados.meta.get(tema + "_escada", Dados.meta.colinas_escada); var qq: Array = m.q[0]; draw_texture_rect_region(Dados.fo(m.folha), Rect2(p, Vector2(48, 48.3)), Rect2(qq[0], qq[1] + 32 * posmod(b[2], 2), 32, 32)) # escada do mundo: três degraus a cada dois blocos, sem emenda
		if b[0] == Fase.LAVA:
			var top := f.em(b[1], b[2] - 1) != Fase.LAVA; var fr_ := int(q * (.10 if palco.w in [1, 2] else (.17 if palco.w != 10 else .22))) % 12
			if top and b[1] % 3 == 0: brilha.append([p + Vector2(24, 8), COR_LIQ[palco.w], 170.0, .0 if palco.w in [1, 2, 6] else .55])
			if palco.w == 3: _gelada(b[1], b[2], p, top); continue
			var ql: Array = Dados.meta[("liq_t%d" if top else "liq_c%d") % palco.w].q[fr_]; var ry := 0 if top else posmod(b[2] * 32 + 32, 64); var rx := posmod(b[1], 2) * 32
			draw_texture_rect_region(Dados.fo("tema13"), Rect2(p + Vector2(0, 0 if top else 0), Vector2(48.3, 48.3)), Rect2(ql[0] + rx, ql[1] + ry, 32, 32), Color.WHITE if top else Color.WHITE.lerp(Color(.62, .58, .66), clampf(_fundo_liq(b[1], b[2]) / 5.0, 0, 1)))
	for k in f.moedas:
		var x: int = k % f.larg; var y: int = k / f.larg
		if x >= x0 and x <= x1 and y >= y0 and y <= y1: Dados.ic(self, "moeda", Vector2(x * 48 + 24, y * 48 + 24 + sin(q * .06 + x * .7) * 2), 34, Color.WHITE, (q / 5 + x) % 8)
## água glacial: clara e transparente em cima, funda e escura embaixo, com placas de gelo boiando e luz quebrada
func _gelada(x: int, y: int, p: Vector2, top: bool) -> void:
	var fu := clampf(_fundo_liq(x, y) / 5.0, 0, 1); var cima := Color(.30, .74, .92, .80); var fim_ := Color(.04, .17, .42, .96); var c0 := cima.lerp(fim_, fu); var c1 := cima.lerp(fim_, clampf(fu + .2, 0, 1))
	if top:
		for i in 8:
			var xx := p.x + i * 6; var h := 9.0 + _onda(xx); draw_rect(Rect2(xx, p.y + h, 6.2, 24 - h + .3), c0); draw_rect(Rect2(xx, p.y + h, 6.2, 3), Color(.94, 1, 1)); draw_rect(Rect2(xx, p.y + h + 3, 6.2, 3), Color(.62, .92, 1, .9))
	else: draw_rect(Rect2(p.x, p.y, 48.3, 24.3), c0)
	draw_rect(Rect2(p.x, p.y + 24, 48.3, 24.3), c1)
	for i in 2: # raios de luz que passeiam pela água
		var u := fposmod(q * .006 + _acaso_v(x * 3 + y * 7 + i), 1.0); var lx := 9.0 + _acaso_v(x * 5 + i * 3 + y) * 15; draw_rect(Rect2((p + Vector2(u * (48 - lx), 21 + i * 15 + sin(q * .03 + x + i) * 2)).snapped(Vector2(1.5, 1.5)), Vector2(lx, 1.5)), Color(.8, 1, 1, .34 * sin(u * PI) * (1 - fu)))
	if (q + x * 53) % 210 < 60: var ub := ((q + x * 53) % 210) / 60.0; draw_circle(Vector2(p.x + 20 + sin(q * .1 + x) * 4, p.y + 46 - ub * 30), 2.2, Color(.85, 1, 1, .5 * sin(ub * PI)))
	if top and (x * 7 + y * 3) % 4 == 1: # placa de gelo boiando
		var by := _onda(p.x + 24) + 4; var la := 30.0 + _acaso_v(x) * 14; var x0 := p.x + 24 - la * .5; draw_rect(Rect2(x0 + 3, p.y + by + 7, la - 6, 7), Color(.45, .78, .95)); draw_rect(Rect2(x0, p.y + by, la, 7), Color(.90, .98, 1)); draw_rect(Rect2(x0, p.y + by + 5, la, 2), Color(.68, .90, 1)); draw_rect(Rect2(x0 + 5, p.y + by + 1.5, la * .35, 1.5), Color.WHITE)
## arte do mundo atual para um obstáculo
func _tema(n: String, i: int, p: Vector2, t: Vector2, c := Color.WHITE) -> void: var qt: Array = Dados.meta[n + str(palco.w)].q[i]; draw_texture_rect_region(Dados.fo(Dados.meta[n + str(palco.w)].folha), Rect2(p, t), Rect2(qt[0], qt[1], qt[2], qt[3]), c)
## chão natural do mundo (1 a 7) ou o que corre de verdade (8 a 10)
func _piso_vivo(cx: int, cy: int, c: int, fundo_ := true) -> void:
	var p := Vector2(cx * 48, cy * 48); var m: int = palco.w
	if m >= 8: _tema("est_", int(q * (.584 if m != 10 else .92)) % 8, p, Vector2(48.3 if c == Fase.ESTEIRA_D else -48.3, 48)); return
	var qt: Array = Dados.meta["est_%d" % m].q[int(q * [0, .07, .09, .06, .05, .05, .06, .16][m]) % 8]; var cor_ := Color.WHITE
	if m == 5 and r.calor > 0: cor_ = Color.WHITE.lerp(Color(1.9, 1.15, .8), r.calor * clampf(1.0 - absf(p.x + 24 - r.x) / 110.0, 0, 1))
	var ve := func(k: int) -> bool: return f.em(k, cy) in [Fase.ESTEIRA_D, Fase.ESTEIRA_E]
	var i := 0
	while ve.call(cx - i - 1): i += 1
	var sx: int = 0 if i == 0 else (1 + (i - 1) % 3 if ve.call(cx + 1) else 4 + (i - 1) % 3) # ponta redonda, meio, ponta redonda
	if fundo_: palco.corpo(cx, cy, p, Color.WHITE)
	draw_texture_rect_region(Dados.fo("tema13"), Rect2(p - Vector2(0, 12), Vector2(48.3 if sx in [1, 2, 3] else 48.0, 60)), Rect2(qt[0] + sx * 32, qt[1], 32, 40), cor_)
	if m == 5 and (cx + q / 9) % 7 == 0 and q % 9 == 0 and not pausado: faisca(p.x + 24, p.y, Color("ff9a30"), 1, 60)
var mole := 0.0
func _fundo_liq(x: int, y: int) -> float:
	var n := 0; while n < 6 and f.em(x, y - n - 1) == Fase.LAVA: n += 1
	return n
const COR_LIQ := [Color.WHITE, Color(.7, .45, .2), Color(1, .75, .35), Color(.4, .75, 1), Color(.6, 1, .25), Color(1, .5, .12), Color(.75, .75, 1), Color(1, .4, .95), Color(1, .6, .2), Color(1, .2, .2), Color(.2, .85, 1)]
## altura da boca de cada canhão, em unidades acima do chão dele
const BOCA_V := [0, 7, 10, 4, -2, 3, 11, 6, 11, 4, 4] # só no desenho: a bala sai do meio da boca e assenta na altura de sempre
const BOCA := [0, 58, 52, 52, 52, 56, 52, 50, 44, 46, 46]
## o chão escurece conforme afunda
## roda gigante: braços de madeira girando devagar, com uma plataforma em cada ponta
func _roda(c: Vector2) -> void:
	for p in f.plats:
		if p.k != "R" or p.x0 != c.x or p.y0 != c.y: continue
		var a := Vector2(p.x, p.y + 6); draw_line(c, a, Color("1c100c"), 13.5); draw_line(c, a, Color("8a5426") if tema != "cyber" else Color("6a3ab0"), 7.5); draw_line(c, a, Color("c88a48") if tema != "cyber" else Color("5af0ff"), 2.5)
	draw_circle(c, 21, Color("1c100c")); draw_circle(c, 17, Color("a8682e") if tema != "cyber" else Color("5a2a98")); draw_circle(c, 10, Color("e0b060") if tema != "cyber" else Color("7af8ff")); draw_circle(c, 5, Color("1c100c"))
## salas secretas: escondidas viram terra maciça; abertas ganham parede de caverna no fundo
func _sala(o: Vector2, k: int) -> void:
	if f.oc.is_empty(): return
	for y in range(maxi(0, floori(o.y / 48)), mini(f.alt, ceili((o.y + tela.y) / 48) + 1)):
		for x in range(maxi(0, floori(o.x / 48)), mini(f.larg, ceili((o.x + tela.x) / 48) + 1)):
			if f.sala(x, y) == k: palco.corpo(x, y, Vector2(x * 48, y * 48), _fundura(x, y) if k == 1 else Color(.36, .33, .42))
func _fundura(x: int, y: int) -> Color:
	var k := 0
	while k < 6 and f.ve(x, y - k - 1) in [Fase.SOLIDO, Fase.RACHADA, Fase.TERRA] and y - k > 0: k += 1 # bloco solto em cima não escurece a terra
	var v := 1.0 - minf(k, 6) * .10; return Color(v, v * .97, minf(1, v * 1.05))
func _bloco(i: int, p: Vector2, sob: float) -> void:
	var mt_: Dictionary = Dados.meta["bloco_" + tema]; var m: Array = mt_.q[i]; draw_texture_rect_region(Dados.fo(mt_.get("folha", "itens")), Rect2(p.x - .5, p.y + sob - .5, 49, 49), Rect2(m[0], m[1], m[2], m[3]))
const ENF := {"cyber": ["metal_servidor", "metal_bobina", "metal_gerador", "metal_cano"], "colinas": ["colinas_arvore1", "colinas_flor1", "colinas_placa", "colinas_cerca", "colinas_carroca", "colinas_flor2", "colinas_casinha", "colinas_arvore2", "colinas_fonte", "colinas_flor1"], "floresta": ["colinas_arvore1", "colinas_arvore2", "colinas_tronco", "colinas_flor2", "colinas_samambaia", "sombra_cog", "colinas_casinha", "colinas_arvore1", "colinas_flor1"], "deserto": ["deserto_palmeira", "deserto_cacto", "deserto_anfora", "deserto_templo", "deserto_obelisco", "deserto_cacto", "deserto_escudo", "deserto_pilar", "deserto_bandeira"], "gelo": ["gelo_pinheiro", "gelo_pedras", "gelo_fonte", "gelo_arvore", "gelo_troncos", "gelo_pinheiro", "gelo_pedra", "gelo_cogumelo"], "sombra": ["sombra_pinheiro", "sombra_cog", "sombra_abobora", "sombra_arco", "sombra_seca", "sombra_cipo", "sombra_lapide", "sombra_cog", "sombra_portao", "sombra_gargula"], "lava": ["lava_rocha", "lava_corrente", "lava_braseiro", "lava_dolmen", "lava_gargula", "lava_rocha", "lava_forja", "lava_coluna"], "ceu": ["colinas_flor2", "deserto_coluna", "ceu_balao", "colinas_arvore2", "ceu_vento", "colinas_flor1", "ceu_ventilador"], "cristal": ["cristal_c1", "cristal_c3", "cristal_orbe", "cristal_c4", "cristal_suporte", "cristal_col", "cristal_geodo", "cristal_c2", "cristal_c3"], "pedra": ["cristal_c3", "gelo_pedras", "cristal_geodo", "cristal_c1", "lava_braseiro", "lava_dolmen"], "metal": ["metal_eng", "metal_bigorna", "metal_servidor", "metal_forno", "metal_bobina", "metal_cano", "metal_valvula", "metal_mesa", "metal_gerador"], "final": ["final_obelisco", "final_casa1", "final_coroa", "final_torre", "final_espelho", "final_casa2", "final_trono", "final_portal"]}
const BRILHO := {"lava_braseiro": Color(1, .55, .15), "lava_forja": Color(1, .5, .15), "sombra_abobora": Color(1, .55, .1), "cristal_orbe": Color(.55, .4, 1), "cristal_suporte": Color(.8, .4, 1), "metal_bobina": Color(.4, .8, 1), "metal_servidor": Color(.5, .5, 1), "sombra_cog": Color(1, .4, 1), "lava_corrente": Color(1, .5, .15), "lava_rocha": Color(1, .4, .1), "lava_coluna": Color(1, .45, .1), "cristal_c1": Color(.9, .4, 1), "cristal_c2": Color(.9, .4, 1), "cristal_c3": Color(1, .5, 1), "cristal_c4": Color(.3, .7, 1), "metal_forno": Color(1, .5, .2), "final_casa1": Color(1, .75, .4), "final_casa2": Color(1, .75, .4), "final_portal": Color(.8, .5, 1), "final_torre": Color(1, .5, .9)}
var mk_ := []; var mk_ok := false
## marcos da fase: escolhe os lugares uma vez, longe de buracos e de paredes
## portal secreto: invisível até o Ricky chegar com o orbe
func _portal() -> void:
	if rev <= 0:
		if absf(f.segredo.x - r.x) < 260: for z in 2: var u := fposmod(q * .008 + z * .5, 1.0); Dados.sp(self, "brilho", int(u * 6), f.segredo.x + sin(z * 4.0 + floorf(q * .008 + z * .5) * 2.3) * 26, f.segredo.y - 20 - u * 60, 1, .667, Color(cor_p(), .55 if Salvos.mundo(f.id) < 3 else .28))
		return
	var n := "portal_" + tema; if not Dados.meta.has(n): n = "portal_cristal"
	var c := cor_p(); var alvo := f.segredo + Vector2(0, -92)
	if rev < 76: # o orbe sai do bolso, sobe em espiral e treme antes de estourar
		var u := clampf(rev / 52.0, 0, 1); u = 1 - pow(1 - u, 2.4); var de := Vector2(orb0.x, orb0.y - 30); var p := de.lerp(alvo, u) + Vector2(sin(u * TAU * 1.5) * 26 * (1 - u), 0); var k := 1.0
		if rev > 52: k = 1.0 + (rev - 52) * .035; p += Vector2(sin(rev * 2.7), cos(rev * 3.1)) * (rev - 52) * .16
		Dados.sp(self, "orbe", rev / 3, p.x, p.y, 1, k, c.lightened(.15)); brilha.append([p, c, 120.0 + rev * 1.6, .55])
		if rev % 3 == 0 and not pausado: fx.append({"k": "po", "x": p.x, "y": p.y, "vx": rng.randf_range(-30, 30), "vy": rng.randf_range(10, 70), "t": 0, "d": 26, "r": 5.0, "c": c, "s": 0})
	else:
		var v := clampf((rev - 76) / 30.0, 0, 1); var e := 1.0 - pow(2.0, -9.0 * v) * cos(v * 11.0); Dados.sp(self, n, int(Time.get_ticks_msec() * .011) % Dados.meta[n].q.size(), f.segredo.x, f.segredo.y, 1, maxf(.02, e), Color.WHITE); brilha.append([Vector2(f.segredo.x, f.segredo.y - 50), c, 190.0, .45])
func cor_p() -> Color: return {"colinas": Color("5af07a"), "floresta": Color("5af07a"), "deserto": Color("ffc64a"), "gelo": Color("7ad4ff"), "sombra": Color("b07aff"), "lava": Color("ff7a3a"), "ceu": Color("8fc4ff"), "cristal": Color("f07aff"), "metal": Color("5af0d0"), "final": Color("ff5a9a")}.get(tema, Color("b07aff"))
## enfeites do mundo: um ponto sorteado a cada 4 blocos, só onde a peça inteira cabe no chão
func _enfeite(x: int, y: int, p: Vector2) -> void:
	var g := floori(x / 4.0); var s := posmod(g * 7919 + y * 1047, 97)
	if posmod(x, 4) != s % 4 or s % 5 == 0: return
	for z in f.peds + f.molas: if absf(z.x - p.x - 24) < 80: return
	for z in f.bandeiras: if absf(z.x - p.x - 24) < 80: return
	for z in mk_: if absf(z[1] - p.x - 24) < 120: return
	for z in f.jatos: if absf(z.x - p.x - 24) < 60: return
	var l: Array = ENF[f.info.get("deco", tema)] if ENF.has(f.info.get("deco", tema)) else ENF.colinas; var n: String = l[(g + y) % l.size()]; var q: Array = Dados.meta[n].q[0]; var m := ceili((q[2] * .25 - 22) / 48.0)
	for i in range(-m, m + 1): if f.em(x + i, y + 1) != Fase.SOLIDO or f.em(x + i, y) != 0: n = l[1]; break
	for i in range(1, ceili(q[3] * .5 / 48)): if f.em(x, y - i) != 0: n = l[1]; break
	draw_set_transform(Vector2(p.x + 24 + 7, p.y + 41), 0, Vector2(q[2] * .5 * .42 / 20, .20)); draw_circle(Vector2.ZERO, 20, Color(.03, .01, .10, .30)); draw_set_transform(Vector2.ZERO)
	if BRILHO.has(n): brilha.append([Vector2(p.x + 24, p.y + 10), BRILHO[n], 140.0, .55])
	Dados.sp(self, n, 0, p.x + 24, p.y + 41, 1 if s % 2 else -1)
func _des_inimigo(e: Inimigo) -> void:
	if e.voa or f.jatos.is_empty(): _des_inimigo0(e); return
	var y_: float = e.y; e.y = Nascente.borda(f, e.x, e.y); _des_inimigo0(e); e.y = y_
func _des_inimigo0(e: Inimigo) -> void:
	if e.morre > 0 and e.como != "": Morte.des(self, e); return
	if e.fam == "toupeira" and e.morre == 0 and Toca.des(self, e, e.esc, e.dir, Color.WHITE if e.inv % 4 < 2 else Color(3, 3, 3)): return
	var qd := e.quadro(); if qd[0] == "": return
	var c := Color.WHITE if e.inv % 4 < 2 else Color(3, 3, 3); c = c * e.tom; c.a = e.alfa * (1.0 if e.morre == 0 else 1.0 - e.morre / 42.0); var k := e.esc
	if e.fam == "camaleao" and e.ataca > 12 and e.morre == 0: var lg := 170.0 * sin(clampf((44 - e.ataca) / 32.0, 0, 1) * PI); var b0 := Vector2(e.x + e.dir * 24, e.y - 24); draw_line(b0, b0 + Vector2(e.dir * lg, -4), Color(.35, .05, .2), 11); draw_line(b0, b0 + Vector2(e.dir * lg, -4), Color(1, .45, .6), 7); draw_circle(b0 + Vector2(e.dir * lg, -4), 7, Color(1, .45, .6))
	if e.fam == "tatu" and e.est == 1 and e.morre == 0: var nr := posmod(int(e.giro / TAU * 28.0), 8); Dados.sp(self, "tatu_bola", nr, e.x, e.y + 2, 1 if e.dir > 0 else -1, k, c); return
	if e.fam == "ourico" and e.est in [1, 2] and e.morre == 0: # bola: rola encostada no chão, sem escorregar
		Dados.sp(self, "ourico_bola", posmod(int(absf(e.giro) / TAU * 24.0), 24), e.x, e.y + 3, 1 if e.dir > 0 else -1, k * (1.0 if e.est == 2 else minf(1.0, .8 + e.et * .02)), c)
		if e.est == 2 and e.chao and q % 7 == 0 and not pausado: poeira(e.x - e.dir * 24, e.y, 1)
		return
	if e.fam in ["ourico", "bode"] and e.est == 3 and e.morre == 0: for z in 3: var an := e.t * .12 + z * TAU / 3; Dados.ic(self, "estrela", Vector2(e.x + cos(an) * 22, e.y - e.h - 12 + sin(an) * 5), 14)
	if e.g and not Dados.meta.has(e.fam + "G_anda"): k *= 1.25
	if e.fam == "aranha" and e.morre == 0: draw_line(Vector2(e.x, e.y0 - 190), Vector2(e.x, e.y - 36), Color(1, 1, 1, .55), 2)
	if e.fam == "vigia" and e.est < 2 and e.morre == 0: draw_primitive(PackedVector2Array([Vector2(e.x + e.dir * 10, e.y - 14), Vector2(e.x + e.dir * 250, e.y + 60), Vector2(e.x + e.dir * 110, e.y + 190)]), PackedColorArray([Color(1, .9, .4, .45) if e.est == 0 else Color(1, .2, .2, .55), Color(1, .9, .4, 0), Color(1, .9, .4, 0)]), PackedVector2Array())
	if e.fam == "raio" and e.ataca > 0: draw_line(Vector2(e.x, e.y), Vector2(e.x, e.y + 260), Color(.6, .9, 1, .25), 6)
	var olha := e.dir
	if e.gelo > 0: c = Color(.62, .84, 1.25)
	if e.fam == "pingente" and e.morre == 0 and e.gelo == 0 and (e.est < 3 or e.est == 3 and e.et < 46):
		var tp := e.y - e.h - 3; match e.est:
			0: Dados.sp(self, "sincelo", 1 if absf(e.x - r.x) < 210 and (q / 9) % 3 > 0 else 0, e.x, tp, 1, k, c)
			1: Dados.sp(self, "sincelo", 1, e.x + sin(e.et * 2.1) * 2.6, tp, 1, k, c); if q % 5 == 0 and not pausado: faisca(e.x + sin(e.et) * 14, tp + 8, Color(.8, .97, 1), 2, 70)
			2: Dados.sp(self, "sincelo", 2, e.x, tp - 6, 1, k, c)
			3: if e.et < 20: Dados.sp(self, "sincelo", 3, e.x, e.y + 3, 1, k, c)
			else: var nb := clampf((e.et - 20) / 18.0, 0, 1); Dados.sp(self, "sincelo_bicho", 0, e.x, e.y + 2, e.dir, k * (.35 + .65 * nb + .12 * sin(nb * PI)), c, sin(e.et * .9) * .10 * (1 - nb)) # os cacos se juntam e viram o bicho
		return
	if e.fam == "besouro" and e.est == 2 or e.fam == "pinguim" and e.est == 1: Dados.sp(self, qd[0], qd[1], e.x + (e.giro * -15.0 if e.fam == "pinguim" else 0.0), e.y - (absf(e.giro) * 9.0 if e.fam == "pinguim" else 0.0), olha, k, c, e.giro if e.fam == "pinguim" else sin(e.giro) * .5); return
	Dados.sp(self, qd[0], qd[1], e.x, e.y + 2, olha, k, c, e.giro if e.voa else 0.0, 1.0)
	if e.gelo > 0: # bloco de gelo translúcido no tamanho do inimigo; racha quando está para derreter
		var tr := sin(q * .9) * 1.5 if e.gelo < 70 else 0.0; var mq: Dictionary = Dados.meta[qd[0]]; var qs: Array = mq.q[qd[1] % mq.q.size()]; var ks: float = mq.k * k; var lw: float = clampf(qs[2] * ks * .92, e.w + 14, e.w + 60) + 8; var lh: float = clampf(qs[3] * ks, e.h, e.h * 2.1) + 12; var pz := lw / lh; var z := 0 if maxf(lw, lh) < 60 and pz > .8 and pz < 1.25 else (1 if pz >= .95 and pz < 1.35 else (2 if pz < .95 else 3)); if maxf(lw, lh) > 96: z = 3 if pz > .9 else 2
		var m: Dictionary = Dados.meta["casca_%d" % z]; var qg: Array = m.q[0 if e.gelo > 110 else (1 if e.gelo > 50 else 2)]; var ex: float = lw / (qg[2] * 1.5); var ey: float = lh / (qg[3] * 1.5); draw_set_transform(Vector2(e.x + tr, e.y + 5), 0, Vector2(1.5 * ex, 1.5 * ey)); draw_texture_rect_region(Dados.fo("n98"), Rect2(-qg[4], -qg[5], qg[2], qg[3]), Rect2(qg[0], qg[1], qg[2], qg[3])); draw_set_transform(Vector2.ZERO)
		if q % 37 == int(e.x) % 37 and not pausado: fx.append({"k": "po", "x": e.x + rng.randf_range(-lw, lw) * .4, "y": e.y - rng.randf_range(6, lh), "vx": 0.0, "vy": -14.0, "t": 0, "d": 26, "r": 5.0, "c": Color(.8, .97, 1), "s": 0})
func _des_chefe() -> void:
	if chefe.morre > 0: Morte.des_chefe(self, chefe); return
	var e := chefe; var qd := e.quadro(); var c := Color.WHITE; if e.inv > 0 and e.morre == 0: c = Color(3, 2.4, 2.4) if e.invm - e.inv < 6 else Color.WHITE.lerp(Color(1.45, 1.12, 1.12), .5 - .5 * cos((e.invm - e.inv) * .22)) # um clarão no golpe e depois só um brilho que respira: nada de estroboscópio
	c.a = e.alfa * (1.0 if e.morre < 100 else maxf(0, 1 - (e.morre - 100) / 45.0)); var am := sin(e.t * .1) * .03; var nv: bool = Chefe.NOVO.has(e.id) and not e.mini; if nv: am = 0.0
	Trono.des(self, e, false); Dados.embalo = e.vx
	e.des_extra(self, false)
	Dados.sp(self, qd[0], qd[1], e.x, e.y + 3 - ((9.0 + sin(e.t * .07) * 6.0) if e.id in ["climatico", "haterzinho"] and not e.golpe in ["dislike"] else 0.0), e.dir, e.esc, c, e.g_rot * e.dir, (1.0 + am if not e.golpe in ["salto"] or nv else 1.06) * e.g_sy)
	Trono.des(self, e, true)
	e.des_extra(self, true)
	var mq: Dictionary = Dados.meta.get(qd[0], {}); var topo: float = e.y - (float(mq.q[qd[1] % mq.q.size()][5]) * float(mq.k) * e.esc if mq.has("q") else e.h)
	if e.golpe == "ocupa": # fala sozinho, em balão pequeno
		var c_: Array = Chefe.FAZ.get(e.id, ["dorme", ["Zzz..."]]); var u := e.et % 130; if u < 92: var tx: String = c_[1][(e.et / 130) % c_[1].size()]; var a := minf(1, minf(u / 10.0, (92 - u) / 14.0)); Dados.txt(self, Vector2(e.x, topo - 14 - u * .06), tx, 17, Color(1, 1, 1, a), 1, 5)
	elif e.golpe == "nota" and e.et > 8: var a := clampf((e.et - 8) / 6.0, 0, 1); Dados.txt(self, Vector2(e.x, topo - 8 - 12 * sin(a * PI * .5)), "!", int(24 + 16 * a), Color(1, .85, .2), 1, 7)
	if e.golpe == "tonto" and e.morre == 0: for k in 3: var a := e.t * .1 + k * TAU / 3; Dados.ic(self, "estrela", Vector2(e.x + cos(a) * e.w * .5, e.y - e.h - 22 + sin(a) * 8), 18)
func _des_tiro(t: Dictionary) -> void:
	if t.k == "jato": # gotas esticadas em pixel: miolo branco, corpo azul e espuma na ponta
		var u: float = t.t / 26.0; var l := 34.0 + u * 14; var g := roundf((13.0 - u * 6.0) / 1.5) * 1.5; var s := signf(t.vx); var y0: float = roundf(t.y / 1.5) * 1.5; var x0: float = roundf(t.x / 1.5) * 1.5; var al := 1.0 - u * u
		Dados.sp(self, "jato_ponta", (t.t / 3 + int(t.get("p", 0))) % 3, x0, y0, 1 if s > 0 else -1, .72 + u * .30, Color(1, 1, 1, al))
		brilha.append([Vector2(t.x, t.y), Color(.4, .85, 1), 60.0, .25]); return
	if t.k == "bomba_c": # bala de canhão com carinha
		Dados.sp(self, ("canp_%d" if torre_modo == "z" else "bola_%d") % palco.w, t.t / 4, t.x, t.y - BOCA_V[palco.w] * maxf(0.0, 1.0 - t.t / 24.0), (-1 if t.vx >= 0 else 1) * (1 if torre_modo == "z" else -1)); if q % 6 == 0 and not mudo and not pausado: fx.append({"k": "ef", "n": "puf", "x": t.x - signf(t.vx) * 20, "y": t.y + 12, "vx": 0.0, "vy": -14.0, "t": 0, "d": 18, "e": .55, "dr": 1, "r": 1, "c": Color.WHITE})
		return
	if t.k == "pedra_c": var pr_ := Vector2(t.x, t.y).snapped(Vector2(1.5, 1.5)); _bloco(4, pr_ - Vector2(24, 40), 0.0); return
	if t.k == "xinga": # a palavra incha ao sair e treme; a censurada pisca em vermelho
		var ce: bool = not t.s[1] in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"; var e := minf(1.0, .35 + t.t * .08) * (1.0 + sin(t.t * .5) * .05); draw_set_transform(Vector2(t.x, t.y) + Vector2(sin(t.t * 1.9), cos(t.t * 2.3)) * (2.0 if ce else 1.0), sin(t.t * .22) * .05, Vector2(e, e)); var l: float = t.lw - 8
		for z in 3: var xx := -signf(t.vx) * (l + 10 + z * 9); draw_rect(Rect2(xx - 3, -12 + z * 6 + t.t / 3 % 2 * 2, 7, 3), Color(1, 1, 1, .7 - z * .2))
		var cb := (Color("e02838") if t.t / 5 % 2 else Color("b8142c")) if ce else (Color("ffd23a") if t.t / 6 % 2 else Color("ffb42a")); var dr := signf(t.vx)
		for z in 3: var g := [7.0, 4.0, 0.0][z] as float; var cc: Color = [Color("1a0c1e"), Color.WHITE, cb][z]; draw_rect(Rect2(-l - 6 - g, -17 - g, l * 2 + 12 + g * 2, 32 + g * 2), cc); draw_rect(Rect2(-l - 10 - g, -13 - g, l * 2 + 20 + g * 2, 24 + g * 2), cc); draw_rect(Rect2(dr * (l + 8) - 5 - g, -5 - g, 14 + g * 2, 10 + g * 2), cc) # bico do balão aponta para onde ele voa
		Dados.txt(self, Vector2(0, 9), t.s, 27, Color.WHITE if ce else Color("2a1230"), 1, 5 if ce else 0); draw_set_transform(Vector2.ZERO); return
	if t.k.begins_with("sb_"): # o que os subchefes jogam, desenhado junto com eles
		var nq: int = Dados.meta[t.k].q.size(); var ds := 1 if t.vx > 0 or t.vx == 0 and t.get("mira", 1.0) > 0 else -1; var ks: float = t.get("esc", 1.0)
		match t.k:
			"sb_bola": Dados.sp(self, t.k, posmod(int((t.get("gira_", 0.0) if t.has("preso") else absf(t.x - t.sx) * .02) * 8.0 / TAU * 2.2), nq), t.x, t.y, ds, ks); _sombra(t.x, arena_y() + 2, 46 * ks)
			"sb_soldado": Dados.sp(self, t.k, (t.t / 4) % nq, t.x, t.y + 4, ds); if q % 4 == 0 and not pausado: faisca(t.x - ds * 24, t.y - 4, Color(.85, .95, 1), 2, 70)
			"sb_guarda": var gr: float = clampf(Vector2(absf(t.vx), t.vy).angle(), -.9, .9) * ds if t.t >= t.get("paira", 0) and t.vx != 0 else sin(t.t * .1) * .06; Dados.sp(self, t.k, (t.t / 2) % nq, t.x, t.y, ds, 1.0, Color.WHITE, gr)
			"sb_cristal": Dados.sp(self, t.k, 0, t.x, t.y - 20, 1, 1.0); brilha.append([Vector2(t.x, t.y), Color(.75, .5, 1), 80.0, .5])
			"sb_gancho": # corrente esticada da mão até o gancho
				if chefe: var m0 := Vector2(chefe.x + chefe.dir * 46, chefe.y - 76); var n_ := int(m0.distance_to(Vector2(t.x, t.y)) / 11); for z in n_: var pz := m0.lerp(Vector2(t.x, t.y), float(z) / maxi(1, n_)) + Vector2(0, sin(z * .5 + t.t * .5) * 3); draw_rect(Rect2(pz - Vector2(4.5, 3 if z % 2 == 0 else 1.5), Vector2(9, 6 if z % 2 == 0 else 3)), Color("2a1a18")); draw_rect(Rect2(pz - Vector2(3, 1.5 if z % 2 == 0 else 0), Vector2(6, 3 if z % 2 == 0 else 1.5)), Color("a06a48"))
				Dados.sp(self, t.k, 0, t.x, t.y, chefe.dir if chefe else ds)
			"sb_esporo": var ue := clampf(t.t / float(t.v), 0, .999); Dados.sp(self, t.k, 0, t.x, t.y, 1, minf(1.0, .3 + t.t * .05) * (1 + .06 * sin(t.t * .13)), Color(1, 1, 1, 1.0 if ue < .7 else 1.0 - (ue - .7) * 3.2))
			_: Dados.sp(self, t.k, (t.t / 4) % nq, t.x, t.y, ds, ks)
		return
	if t.k.begins_with("t_"): # munição própria de cada inimigo
		var gi_: float = Vector2(absf(t.vx), t.vy * (1.0 if t.vx >= 0 else 1.0)).angle() if t.k in ["t_espinho", "t_peixe", "t_sopro", "t_pena", "t_magma"] and t.vx != 0 else 0.0; var dr_ := 1 if t.vx >= 0 else -1; var es_: float = t.get("esc", 1.0); var al_ := 1.0; var ty_: float = t.y
		if t.k == "t_sopro": es_ = .55 + t.t * .03; al_ = 1.0 - maxf(0, t.t - 18) / 10.0
		if t.k == "t_esporo": var ue := clampf(t.t / float(t.v), 0, .999); Dados.sp(self, "t_esporo", [0, 1, 2, 3, 4, 3, 4, 3, 5, 6, 7][int(ue * 11)], t.x, ty_, 1 if t.bal < 3 else -1, 1.0 + sin(t.t * .11 + t.bal) * .05, Color(.66, .92, .5, .95 if ue < .7 else .95 - (ue - .7) * 1.6)); return
		if t.k == "t_poca": es_ = minf(1.0, .3 + t.t * .08); al_ = clampf((t.v - t.t) / 24.0, 0, 1); ty_ += 1
		if t.k in ["t_magma", "t_laser", "t_sopro", "t_rocha", "t_raio", "t_olhar"]: brilha.append([Vector2(t.x, t.y), {"t_raio": Color(.6, .85, 1), "t_olhar": Color(.8, .4, 1), "t_laser": Color(1, .3, .3)}.get(t.k, Color(1, .6, .2)), 70.0, .4])
		if t.k in ["t_magma", "t_rocha"] and q % 5 == 0 and not pausado: faisca(t.x, t.y, Color("ff9a30"), 1, 40)
		if t.k == "t_veneno" and q % 6 == 0 and not pausado: faisca(t.x, t.y, Color("9cf048"), 1, 30)
		Dados.sp(self, t.k, (t.t / (4 if t.k != "t_poca" else 7)) % (Dados.meta[t.k].q.size() as int), t.x, ty_, dr_, es_, Color(1, 1, 1, al_), gi_ * dr_); return
	if t.k == "nuvinha":
		var dn := 1 if t.vx >= 0 else -1; brilha.append([Vector2(t.x, t.y), Color(1, .95, .6), 46.0 if t.z == 0 else 130.0, .12 if t.z == 0 else .30]); if t.z == 0: Dados.sp(self, "nuvinha", (t.t / 5) % 4, t.x, t.y, dn, minf(1.0, .4 + t.t * .1)); return
		var zf := 0 if t.z < 7 else (1 if t.z < 14 else (2 if t.z < 19 else 3)); Dados.sp(self, "nuvinha_z", zf, t.x, t.y, dn)
		if zf < 3: var mb: Dictionary = Dados.meta.nuvinha_b; var qb: Array = mb.q[zf]; var lb: float = (t.alt - 18.0) * (.5 if zf == 0 else 1.0); draw_set_transform(Vector2(t.x, t.y + 20), 0, Vector2(dn, 1)); draw_texture_rect_region(Dados.fo(mb.folha), Rect2(-qb[4] * 1.5, 0, qb[2] * 1.5, lb), Rect2(qb[0], qb[1], qb[2], qb[3])); draw_set_transform(Vector2.ZERO)
		return
	var n := Dados.meta[t.k].q.size() as int
	if t.meu: brilha.append([Vector2(t.x, t.y), {"fogo": Color(1, .6, .15), "bola_gelo": Color(.5, .9, 1), "bola_raio": Color(1, .95, .4)}.get(t.k, Color(.6, .8, 1)), 90.0, .45])
	if t.k in ["fogo", "bola_gelo", "bola_raio"]: # gira sem parar, estica no ar, amassa ao quicar e solta um rastro de chama
		var qk: int = t.get("qk", 0); var e_y := 1.0 - .30 * sin(clampf(qk / 7.0, 0, 1) * PI)
		if not pausado:
			if qk > 0 and q != int(t.get("qv", -1)): t.qk = qk - 1; t.qv = q
			if q % 3 == 0 and q != int(t.get("qr", -1)) and not mudo: t.qr = q; fx.append({"k": "ef", "n": t.k + "_r", "x": t.x - signf(t.vx) * 9, "y": t.y + rng.randf_range(-3, 3), "vx": t.vx * .10, "vy": -16.0, "t": 0, "d": 17, "e": 1.0, "dr": 1 if q % 2 else -1, "r": 1, "c": Color.WHITE})
		Dados.sp(self, t.k, (t.t / 2) % 8, t.x, t.y + (1.0 - e_y) * 9, 1 if t.vx >= 0 else -1, 1.0, Color.WHITE, 0.0, e_y); return
	if t.k == "pena": var q_: Array = Dados.meta.pena.q[0]; draw_set_transform(Vector2(t.x, t.y), Vector2(t.vx, t.vy).angle()); draw_texture_rect_region(Dados.fo(Dados.meta.pena.folha), Rect2(-24, -12, 48, 24), Rect2(q_[0], q_[1], q_[2], q_[3])); draw_set_transform(Vector2.ZERO); return
	if t.k == "mt_tecla":
		var gi: float = 0.0 if t.vx == 0 else t.t * .07 * signf(t.vx); Dados.sp(self, "mt_tecla", 0, t.x, t.y - 6, 1, 1.7, Color.WHITE, gi); draw_set_transform(Vector2(t.x, t.y - 6), gi); draw_string(Dados.fonte, Vector2(-8, 6), Morte.LETRAS[posmod(int(t.get("sx", t.x)), 12)], HORIZONTAL_ALIGNMENT_CENTER, 16, 20, Color("2a2636")); draw_set_transform(Vector2.ZERO); return
	Dados.sp(self, t.k, (t.t / 4) % n, t.x, t.y + (13 if t.k != "onda" else 0), 1 if t.vx >= 0 else -1, {"onda": 1.1, "mt_tecla": 2.4, "geleia": .7}.get(t.k, 1.15), Color(.45, 1.15, 2.1) if t.k == "onda" and chefe and chefe.id == "guruzinha" else Color.WHITE, (t.t * .09 * signf(t.vx)) if t.k in ["lenco", "mt_tecla"] else 0.0)
## quadro da forma atual; se a forma não tiver aquela pose, usa a do Ricky normal
## folha nova da forma atual, desenhada pose por pose ("" quando a forma ainda não tem)
func _nova(a: String) -> String:
	if sup != null and sup.p == "cabeludo" and (sup.t < 26 and not (sup.t > 9 and (sup.t / 3) % 2 == 0) or sup.t > 440 and (sup.t / 4) % 2 == 0): return "r13_cabeludo_" + a if Dados.meta.has("r13_cabeludo_" + a) else ""
	if sup != null and sup.p == "cabeludo" and Dados.meta.has("r13_tocha_" + a): return "r13_tocha_" + a
	if sup != null and sup.p == "cabeludo": var tk: String = {"salto2": "pula", "bunda": "cai", "parede": "cai", "agacha": "parado", "desliza": "corre", "lanca": "parado", "golpe": "parado", "transf": "parado", "festa": "parado", "pousa": "parado", "sobe_n": "pula", "nada": "corre", "desce_n": "cai"}.get(a, ""); if tk != "" and Dados.meta.has("r13_tocha_" + tk): return "r13_tocha_" + tk
	var n: String = "r13_" + ("ricky" if r.poder == "" else r.poder) + "_" + a; return n if Dados.meta.has(n) else ""
func _pose(a: String) -> String:
	var nv := _nova(a); if nv != "": return nv
	var p: String = {"": "ricky", "nuvem": "ricky"}.get(r.poder, r.poder); if Dados.meta.has("x_" + p + "_" + a) and not (r.poder == "mineiro" and ocio > OC): return "x_" + p + "_" + a
	return p + "_" + a if Dados.meta.has(p + "_" + a) else "ricky_" + a
## quadro do ciclo pela distância andada: volta = unidades de uma passada completa
func _ciclo(n: String, volta: float) -> int: var k: int = Dados.meta[n].q.size(); return int(r.passos / (volta / k)) % k
var _um := {}
## dispara o efeito uma vez só por golpe, no quadro certo
func _uma(k: String, em_: int, pk: int, fn: Callable) -> void:
	if pausado or pk < em_ or absi(q - pk - int(_um.get(k, -99))) < 3: return
	_um[k] = q - pk; fn.call()
var incl := 0.0; var capa_rot := 0.0
var morte_q := -1; var quique := 0; var solo_m := false
const MORTE_T := {"m18_queima": ["magma", "sopro", "fogo", "bomba", "tiro_verm"], "m18_veneno": ["veneno", "poca", "esporo", "caroco", "verde"], "m18_gela": ["peixe", "neve", "sorvete", "cristal"], "m18_choca": ["raio", "laser", "olhar", "nucleo", "olho", "bala"], "m18_fura": ["espinho", "lamina", "pena"], "m18_amassa": ["rocha", "osso", "onda"], "m18_areia": ["faixa"]}
const MORTE18 := {"m18_queima": ["fogo", "jato", "calor", "explosao", "chama", "brasa", "caranguejo", "vulcao", "panela", "foguete", "abobora", "garcom_f", "lava"], "m18_gela": ["polvo", "pinguim", "lobo", "sorvete", "iglu", "foca", "pingente", "boneco"],
	"m18_choca": ["raio", "laser", "abelha", "drone", "torre", "bateria", "patrulha", "ima", "camera", "aguaviva", "impressora", "cbdrone", "cbrato", "cbtv", "cbcao", "cbninja", "cbcaveira", "cbtanque", "cbbomba", "botnet"], "m18_amassa": ["quartzo", "bode", "tatu", "rochedo", "escaravelho", "geodo", "cavaleiro", "blindado", "ragegamer", "vigia"],
	"m18_fura": ["espinho", "besouro", "ourico", "cacto", "arbusto", "escorpiao", "moranguinho", "planta"], "m18_afoga": ["falta de ar", "peixe", "balao"], "m18_veneno": ["slime", "cogumelo", "aranha", "garcom", "cegonha", "lesma"], "m18_areia": ["areia", "tornado", "mumia"]}
## que tipo de derrota combina com o que acertou o Riky
func _morte18() -> String:
	if causa == "buraco": return ""
	var c := causa; if c == "lava": return "m18_gela" if tema in ["gelo", "ceu"] else "m18_queima"
	for k in MORTE18: if c in MORTE18[k]: return k if Dados.meta.has(k) else ""
	if c.begins_with("tiro"):
		for z in MORTE_T.keys(): for w in MORTE_T[z]: if c.contains(w): return z
	return "m18_tonto"
const SOLTA_T := 16
## derrotado com um poder: o poder explode do corpo e quem cai é o Riky, com a derrota própria do que o acertou
func _solta_poder(a: int) -> void:
	if r.poder in ["", "nuvem", "mini"] or _morte18() == "" or a > SOLTA_T: return
	if a == 1: som("perde")
	if a % 4 == 0: efeito("fx_luz", r.x + rng.randf_range(-18, 18), r.y - rng.randf_range(20, 60), .5)
	if a == SOLTA_T:
		faisca(r.x, r.y - 38, cor_p().lightened(.35), 30, 380); efeito("fx_luz", r.x, r.y - 38, 1.3); treme = maxi(treme, 6)
		for i in 8: var an := i * TAU / 8; fx.append({"k": "ef", "n": "puf", "x": r.x + cos(an) * 16, "y": r.y - 36 + sin(an) * 16, "vx": cos(an) * 90, "vy": sin(an) * 70 - 20, "t": 0, "d": 30, "e": 1.1, "dr": 1, "r": 1, "c": Color.WHITE})
func _des_ricky() -> void:
	if not flor.is_empty() and flor.t >= 8 or Engenho.esconde(self): return # está dentro da flor ou da concha
	var y_ := r.y; r.y = Nascente.borda(f, r.x, r.y) + (minf(flor.t * 1.2, 7.0) if not flor.is_empty() else 0.0); _des_ricky0(); Nascente.corpo(self); Nascente.casca(self); r.y = y_ # pisa na borda de pedra das nascentes
## pião de capa: 0 a 23 é o giro solto; 24 a 59 são três laços de uma volta (o vento cresce). Segurando o botão as três voltas emendam sem parar
func _piao(t: int) -> int:
	t = clampi(t, 0, Ricky.GIRO - 1); var segue: bool = ctl.c and ctl.d == 0 and r.chao and r.voltas < 3
	if t < 12: return t if r.voltas <= 1 else 24 + (clampi(r.voltas, 1, 3) - 1) * 12 + t
	return 24 + (clampi(r.voltas, 1, 3) - 1) * 12 + t - 12 if segue else t
var giro_po := -1; var torres := []; static var torre_modo := "z"
## as torretas entram por cima do chão pronto: [pé, lado, quadros até o tiro, coluna]
func _torres() -> void:
	for t in torres:
		var px := floori(t[0].x / 48); var py := floori((t[0].y - 8) / 48); var par := f.duro_em((px - t[1]) * 48 + 24, py * 48 + 24); var pe: String = "tr_" + palco.pk; var tem: bool = Dados.meta.has(pe + "_p"); var sob := 3.0
		if torre_modo == "n": # só no comparativo
			var co: float = maxf(0.0, t[2] - 126) / 24.0; var sy_: float = 1.0 + .012 * sin(q * .08) - (.05 * (1 - t[2] / 50.0) if t[2] < 50 else 0.0) + .05 * sin(co * PI)
			if par: Dados.sp(self, pe + "_w", 0, t[0].x, t[0].y, -t[1]); Dados.sp(self, "cann_b%d" % palco.w, 0, t[0].x - t[1] * 7 * co, t[0].y - 33, -t[1], .84, Color.WHITE, 0.0, sy_); Dados.sp(self, pe + "_f", 0, t[0].x, t[0].y, 1)
			else: Dados.sp(self, "cann_a%d" % palco.w, 0, t[0].x - t[1] * 4 * co, t[0].y + 52, -t[1], 1.0, Color.WHITE, 0.0, sy_); Dados.sp(self, pe + "_f", 0, t[0].x, t[0].y + 48, 1)
			continue
		if tem: Dados.sp(self, pe + ("_w" if par else "_p"), 0, t[0].x, t[0].y, -t[1] if par else 1) # o terreno se molda: capitel no pilar, nicho com beirada na parede
		var n := "canz_%d_" % palco.w; var a: Array = [n + "t", (150 - t[2]) / 4] if t[2] > 114 else ([n + "c", (50 - t[2]) / 5] if t[2] < 50 else [n + "v", q / 7 + t[3]])
		Dados.sp(self, a[0], a[1], t[0].x, t[0].y + sob, -t[1], 1.15)
		if tem: Dados.sp(self, pe + "_f", 0, t[0].x, t[0].y, 1) # capim, neve, pedra ou aro passando na frente do pé
	torres.clear()
func _des_ricky0() -> void:
	mole = lerpf(mole, [0.0, 7.0, 6.0 + 34.0 * r.afunda, 0.0, 3.0, 0.0, 10.0, 0.0, 0.0, 0.0, 0.0][r.solo] if r.chao else 0.0, .25)
	_des_ricky1()
	if antigo and r.giro > 0 and r.poder == "capa" and r.voo == 0: var vg := float(Ricky.GIRO - r.giro) / Ricky.GIRO; Dados.sp(self, "vento_capa", (Ricky.GIRO - r.giro) / 2 % 8, r.x, r.y - 30, r.dir, .8 + vg * .3, Color(1, 1, 1, .9 if vg < .75 else (1 - vg) * 3.6))
	if (r.giro == Ricky.GIRO - 7 or r.voltas > 1 and r.giro in [Ricky.GIRO - 1, Ricky.GIRO - 13]) and r.poder == "capa" and r.voo == 0 and r.chao and not mudo and giro_po != q: # a capa abre e o vento varre o chão dos dois lados
		giro_po = q; for z in [-1, 1]: fx.append({"k": "ef", "n": "puf", "x": r.x + z * 20, "y": r.y - 2, "vx": z * 150.0, "vy": -18.0, "t": 0, "d": 20, "e": .8, "dr": z, "r": 1, "c": Color(1, 1, 1, .8)})
	if r.chao and mole > 1.0: # a lama, a areia e a nuvem passam na frente do pé
		var cy := floori((r.y + 4) / 48); for cx in range(floori(r.x / 48) - 1, floori(r.x / 48) + 2): var c := f.em(cx, cy); if c in [Fase.ESTEIRA_D, Fase.ESTEIRA_E]: _piso_vivo(cx, cy, c, false)
func _des_ricky1() -> void:
	var mk := _morte18() if estado == "morto" and not caiu and (r.poder in ["", "nuvem", "mini"] or et >= SOLTA_T) else ""; var em := 1.0 if r.poder != "mini" else .56
	if mk != "": Derrota.corpo(self, mk, em, true)
	Dados.roupa = "nv_" if r.poder == "nuvem" else ""; _des_ricky2(); Dados.roupa = ""
	if mk != "": Derrota.corpo(self, mk, em, false)
func _des_ricky2() -> void:
	if sup != null and estado == "joga":
		if sup.some(): return
		var ps: Array = sup.pose(); if ps.size() and Dados.meta.has(ps[0]): Dados.sp(self, ps[0], ps[1], r.x, r.y + 2 + sup.pulo(), r.dir); return
	if r.inv % 8 > 4 and estado == "joga" and transf == 0 and rev == 0 or estado == "venceu" and seg: return
	if estado == "joga" and transf == 0 and Engenho.pose(self): return
	var a := absf(r.vx); var n := _pose("parado"); var i := q / 11; if _nova("parado") != "": i = [0, 0, 1, 1, 2, 2, 3, 4, 4, 0, 1, 1, 2, 2, 3, 0, 0, 1, 5, 5, 5, 6, 7, 7][(q / 9) % 24]
	var tinge := Nascente.tinta(r) if estado == "joga" else Color.WHITE; var rot := 0.0; var d := r.dir; var py := r.y + 2 + mole; var e := 1.0; var sy := 1.0; var px_ := 0.0
	if transf > 0: # pisca entre a forma de antes e a nova, junta força, salta e termina na pose
		var tt: int = maxi(0, transf_d - transf); n = _pose("transf"); i = 1 if tt < 12 else (2 if tt < 24 else 3); var va := "r13_%s_transf" % ("ricky" if forma_a == "" else forma_a)
		if tt < 12 and (tt / 3) % 2 == 0 and Dados.meta.has(va): n = va
		py -= sin(clampf((tt - 12) / 12.0, 0, 1) * PI) * 13.0; if tt < 12: tinge = Color.WHITE.lerp(Color(2.1, 2.1, 2.1), 1.0 - tt / 14.0)
	elif estado == "morto" and _morte18() != "" and (r.poder in ["", "nuvem", "mini"] or et >= SOLTA_T): # as outras formas soltam o poder e caem como Riky
		var mk := _morte18(); var qm := Derrota.quadro(self, mk); n = qm[0]; i = qm[1]; rot = qm[2]; px_ = qm[3]; py += qm[4]; e = 1.0 if r.poder != "mini" else .56
		if not pausado and not mudo and q != morte_q: morte_q = q; Derrota.solta(self, mk)
	elif estado == "morto": 
		if caiu: n = _pose("cai"); i = et / 6; rot = -r.dir * sin(et * .09) * .22; py = r.y + 2
		elif r.chao and et - pousou > 26 and _nova("morte") == "":
			n = "x_chora"
			i = (et - pousou) / 4
			e = 1.0 if r.poder != "mini" else .5
			if (et - pousou) % 34 == 30 and not pausado: som("dano", 1.9)
		else: n = _pose("morte"); i = clampi((et - 6) / 7, 0, 5) if not r.chao else 5; if not r.chao: i = mini(i, 3)
		if et < SOLTA_T and not r.poder in ["", "nuvem", "mini"] and _morte18() != "": tinge = Color.WHITE.lerp(Color(2.2, 2.2, 2.2), float(et) / SOLTA_T * (.55 + .45 * absf(sin(et * 1.3)))); px_ = sin(et * 2.7) * 2.5
		if r.chao and et > 30 and not caiu and et - pousou <= 26: for z in 4: var an := et * .11 + z * TAU / 4; Dados.ic(self, "estrela", Vector2(r.x - d * 26 + cos(an) * 26, r.y - 46 + sin(an) * 8), 15)
	elif estado == "venceu" and r.chao: n = _pose("festa"); i = (et / 18) % 2
	elif r.treno: # sentado no trenó: rédea na mão, braço para cima no salto
		n = "m18_senta" if r.poder in ["", "nuvem", "mini"] else _pose("agacha"); i = (0 if r.vy < 0 and not r.chao else 1) if n == "m18_senta" else 0; e = .62 if r.poder == "mini" else 1.0; rot = float(tr.get("r", 0.0)); py = r.y - 27 * .72; px_ = 9.0; d = 1
	elif r.soco > 0 and r.poder == "mineiro": 
		var pk := 18 - r.soco; n = "mineiro_p_golpe" if _nova("golpe") == "" else _nova("golpe"); i = [0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 5, 6, 6, 6, 7, 7, 7][clampi(pk, 0, 18)]
		_uma("golpe", 8, pk, func(): Morte.solta(self, "px_bate", r.x + d * 58, r.y - 16, 26, .8, d * .01); faisca(r.x + d * 60, r.y - 14, Color(1, .85, .5), 7); treme = maxi(treme, 4))
	elif r.soco > 0 and r.poder in ["", "nuvem", "mini"]:
		var pas: int = Ricky.DUR_S[r.socos] - r.soco; e = .5 if r.poder == "mini" else 1.0
		if _nova("combo") != "": # jab, direto e gancho: arma, estica no quadro da pancada e recolhe
			e = 1.0; n = _nova("combo"); i = ([0, 1, 1, 1, 1, 1, 1, 1, 2, 2, 2, 0, 0, 0] if r.socos == 1 else ([2, 2, 3, 3, 3, 3, 3, 3, 3, 4, 4, 0, 0, 0] if r.socos == 2 else [4, 4, 5, 5, 5, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 7, 7, 7, 7, 0, 0, 0]))[clampi(pas, 0, 13 if r.socos < 3 else 22)]
		else: match r.socos:
			1: n = "x_soco_dir"; i = [0, 1, 2, 2, 3, 3, 3, 3, 4, 4, 4, 0, 0, 0][clampi(pas, 0, 13)]
			2: n = "x_soco_esq"; i = [0, 0, 1, 1, 2, 2, 3, 3, 3, 3, 2, 0, 0, 0][clampi(pas, 0, 13)]
			_: n = "x_gancho"; i = [0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 6, 6, 6, 6, 6, 1, 1, 0, 0][clampi(pas, 0, 22)]
	elif r.soco > 0: # pedra e gigante: arma o braço para trás, solta o murro e o corpo vai junto
		var pk := 18 - r.soco; n = _pose("soco") if _nova("golpe") == "" else _nova("golpe"); i = [0, 1, 2, 3, 3, 4, 5, 5, 5, 5, 5, 6, 6, 6, 6, 7, 7, 7, 7][clampi(pk, 0, 18)] if n.begins_with("r13_") else ([0, 0, 1, 2, 2, 3, 3, 3, 4, 4, 4, 5, 5, 5, 6, 6, 6, 6, 6] if r.poder == "gigante" else [0, 0, 1, 1, 2, 2, 3, 3, 3, 4, 4, 4, 5, 5, 5, 6, 6, 6, 6])[clampi(pk, 0, 18)]
		var gg := 1.0 if r.poder == "gigante" else 0.0; _uma("golpe", 5, pk, func(): Morte.solta(self, "px_bate", r.x + d * (62 + gg * 6), r.y - (40 if gg == 0 else 10), 20, .9 + gg * .7, d * .01); faisca(r.x + d * (60 + gg * 6), r.y - (38 if gg == 0 else 12), Color(1, .9, .6), 6 + int(gg) * 4); treme = maxi(treme, 5 + int(gg) * 3))
	elif r.giro > 0 and r.poder == "ninja":
		var pk := Ricky.NINJA_T - r.giro; n = "ninja_p_golpe"; n = "k18_golpe"; i = [1, 2, 2, 2, 3, 4, 4, 4, 4, 4, 5, 5, 5, 5, 5, 5, 6, 6, 6, 7, 7, 7, 0][clampi(pk, 0, 22)]
		if not r.chao and pk < 4: n = "k18_salto"; i = 0
		_uma("golpe", 4, pk, func(): Morte.solta(self, "px_corte", r.x + d * 84, r.y - 34, 20, .8, d * .01))
	elif r.escada: n = "ricky_escada"; n = _pose("escada"); i = int(r.anim * (3.4 if n.begins_with("x_") else (.62 if n.begins_with("r13_") else .40)))
	elif r.molhado:
		var sub: bool = r.poder == "submarino"; var pf: String = "ricky" if r.poder in ["", "nuvem", "mini"] else r.poder; e = .5 if r.poder == "mini" else 1.0; var nw := _nova("sobe_n") != "" and _nova("nada") != ""
		if nw: pf = "r13_" + ("ricky" if r.poder == "" else r.poder); e = 1.0
		if r.chao and f.duro_em(r.x, r.y + 6) and (not sub or a <= 14 and r.lanca == 0): n = _pose("anda") if a > 14 else _pose("parado"); i = int(r.passos / 24) if a > 14 else q / 22; rot = d * clampf(a * .0006, 0, .10); py += sin(q * .06) * 1.5; nd = "boia" # andando no fundo, devagar
		else:
			# cada direção tem a sua pose; só troca depois de alguns quadros, para nunca ficar piscando entre duas
			var al := "boia"
			if not pausado and q != nd_q: nd_d = move_toward(nd_d, d, .34) # vira o corpo aos poucos em vez de espelhar de um quadro para o outro
			if r.vy < -70 and -r.vy > a * 1.15: al = "sobe"
			elif r.vy > 90 and r.vy > a * 1.15 and (sub or ctl.b): al = "desce"
			elif a > 40 or sub and absf(r.vy) > 60: al = "nada"
			if not pausado and q != nd_q: nd_q = q; nd_t += 1; nado_f = (fposmod(nado_f, 8.0) + .07 if r.braca == 0 else _braca_q()) if not sub else nado_f + clampf(.085 + Vector2(a, r.vy).length() * .00034, .085, .21); if al != nd and nd_t > 7: nd = al; nd_t = 0
			nd_v = r.vy; var vel := Vector2(a, r.vy).length(); i = int(nado_f) % 8; var piv := -22.0; var alvo := 0.0
			match nd:
				"sobe": n = pf + "_sobe_n"; alvo = clampf(a * .0016, 0, .45)
				"desce": n = pf + "_desce_n" if Dados.meta.has(pf + "_desce_n") else pf + "_nada"; alvo = -clampf(a * .0014, 0, .45) if n.ends_with("desce_n") else .95
				"nada": n = pf + "_nada"; alvo = clampf(atan2(r.vy, maxf(a, 60.0)), -.85, .75); piv = -38.0
				_: n = pf + ("_boia" if sub else "_sobe_n"); i = i if sub else [3, 4, 5, 6, 5, 4][int(nado_f * .8) % 6]; piv = -38.0 if sub else -22.0
			if sub and r.lanca > 0 and nd in ["nada", "boia"]: n = pf + "_nada"; i = 7; piv = -38.0 # atira deitado, com o braço para a frente, sem parar de bater as nadadeiras
			sub_rot = lerpf(sub_rot, alvo, .16); rot = sub_rot * nd_d; var cz := Vector2(0, piv * e); var dz := cz - cz.rotated(rot); px_ = dz.x; py = r.y + dz.y - (2 if piv < -30 else 0) + (sin(q * .06) * 3 if vel <= 70 else 0.0)
			var enc := _encaixa(n, i, r.x + px_, py, d, e, rot); nd_o = Vector2(lerpf(nd_o.x, enc.x, .8 if absf(enc.x) > absf(nd_o.x) else .25), lerpf(nd_o.y, enc.y, .4)); px_ += nd_o.x; py += nd_o.y
		if q % 46 == 0 and not mudo: for z in 3: fx.append({"k": "bolha", "x": r.x + d * (26 + z * 4), "y": r.y - 44 - z * 5, "vx": rng.randf_range(-8, 14), "vy": -58.0 - z * 12, "t": -z * 4, "d": 58, "r": z, "c": Color.WHITE})
	elif r.esp_a > 0:
		n = _nova("transf") if _nova("transf") != "" else (_nova("festa") if _nova("festa") != "" else _pose("especial")); i = (1 if r.esp_a > 20 else 2) if n.ends_with("transf") else (0 if r.esp_a > 6 else 1)
	elif r.lanca > 5: # o disparo empurra o corpo e estoura na mão
		var pk := (24 if r.poder == "eletrico" else (18 if r.poder == "submarino" else 14)) - r.lanca; n = _pose("lanca"); i = 0; px_ = -d * 5.0 * maxf(0, 1 - pk / 8.0); rot = -d * .06 * maxf(0, 1 - pk / 8.0)
		if _nova("golpe") == "" and _nova("lanca") != "": n = _nova("lanca"); i = [0, 1, 1, 2, 2, 2, 2, 3, 3][clampi(pk / (2 if r.poder == "eletrico" else 1), 0, 8)]
		if _nova("golpe") != "": n = _nova("golpe"); i = [3, 4, 5, 5, 5, 5, 6, 6, 7][clampi(pk / (2 if r.poder == "eletrico" else 1), 0, 8)]
		if r.poder != "rickanjo": _uma("golpe", 1, pk, func(): Morte.solta(self, {"cabeludo": "sopro_fogo", "gelo": "px_flocos", "eletrico": "px_choque", "submarino": "px_agua"}.get(r.poder, "px_poof"), r.x + d * (46 if r.poder != "submarino" else 76), r.y - (34 if r.poder != "submarino" else 42), 18, .7, d * .01))
	elif r.baixo > 4 and r.poder == "ninja": n = "k18_baixo"; i = 0; rot = d * .05 * sin(float(Ricky.BAIXO_T - r.baixo) * .5)
	elif r.baixo > 0 and _nova("desliza") != "": n = _nova("desliza") if r.baixo > 3 else _pose("agacha"); i = (0 if r.baixo > 25 or r.baixo < 8 else 1) if n.ends_with("desliza") else 1
	elif r.agachado and (r.ras > 0 or r.desliza) and _nova("desliza") != "": n = _nova("desliza"); i = 0 if r.ras > 7 or r.desliza else 1
	elif r.agachado: n = _pose("agacha"); i = (1 if a <= 20 else 2 + int(r.passos / 24) % 2) if n.begins_with("r13_") else 1 + (int(r.passos / 22) % 2 if a > 20 else 0)
	elif r.tonto > 0 and _nova("tonto") != "": n = _nova("tonto"); i = clampi((96 - r.tonto) / 3, 0, 31); rot = 0.0 # olhos em espiral, pernas bambas, e no fim sacode a cabeça
	elif r.tonto > 0: # três voltas seguidas: cambaleia com estrelas na cabeça
		n = _pose("dano"); i = 1 if n.begins_with("r13_") else 0; rot = sin(q * .16) * .09; for z in (0 if n.begins_with("r13_") else 3): var ae := q * .11 + z * TAU / 3; Dados.ic(self, "estrela", Vector2(r.x + cos(ae) * 24, r.y - 84 + sin(ae) * 7), 15)
	elif r.inv > 92: n = _pose("dano"); i = 0 if r.inv > 106 or not n.begins_with("r13_") else 1
	elif r.impulso > 0 and r.poder == "capa": n = "capa_impulso"; i = [0, 1, 2, 3, 3, 3, 4, 4, 5, 5][clampi((28 - r.impulso) / 3, 0, 9)] # encolhe, estica, punho no alto e inclina
	elif r.voo > 0:
		match r.voo:
			Ricky.Voo.SUBINDO: var ts := 50 - r.voo_t; n = "capa_impulso" if ts < 24 else "capa_voa"; i = 2 + ts / 4 if ts < 24 else q / 5; rot = -d * .42 * smoothstep(20.0, 34.0, float(ts)) # decola de pé e vai deitando
			Ricky.Voo.MERGULHO: n = "capa_merg" if r.vy > 150 else "capa_voa"; i = q / 4; rot = d * clampf(r.vy * .0011 - (.40 if r.vy > 150 else .0), -.3, .22)
			Ricky.Voo.PUXADA: n = "capa_voa"; i = q / 5; rot = -d * .4
			_: n = "capa_voa"; i = q / 6; rot = d * clampf(r.vy * .0005, -.1, .1)
		py = r.y - 6
	elif r.borda > 0 or r.sobe_b > 0: # pendurado por um braço só: o corpo balança em volta da mão
		var ep := .5 if r.poder == "mini" else 1.0; var qp := 5 if r.sobe_b < 7 else 4; var mao := Vector2(r.x + r.borda_l * (r.w * .5 + 7 * ep), r.y - r.h + 2); var gp := 0.0
		if r.borda > 0:
			var tb := r.borda; gp = r.borda_l * (sin(tb * .07) * .07 + sin(minf(tb, 60) * .22) * .30 * exp(-tb * .045)); qp = 3 if tb < 16 or tb % 300 > 262 else [0, 1, 0, 2][(tb / 22) % 4]
		if _nova("pendura") != "": Dados.sp(self, _nova("pendura"), qp, mao.x, mao.y, r.borda_l * (1 if Dados.meta[_nova("pendura")].get("certo") else -1), 1.0, Color.WHITE if not r.racha else Color(1, .8, .75), gp); return
		if r.poder in ["", "nuvem", "mini"]: Dados.sp(self, "ricky_pendura", qp, mao.x, mao.y, r.borda_l, ep, Color.WHITE, gp); return
		if r.poder == "rickanjo": Cena.asas(self, Vector2(r.x, r.y), r.borda_l, 1.0, q / 60.0, false)
		Dados.sp(self, r.poder + "_pendura", [0, 0, 1, 2, 0, 0][qp], mao.x, mao.y, r.borda_l, 1.0, Color.WHITE if not r.racha else Color(1, .8, .75), gp); return
	elif r.bunda > 0: n = _pose("salto2" if r.bunda < 12 else "bunda"); i = 1; rot = d * TAU * r.bunda / 11.0 if r.bunda < 12 else 0.0; py -= 40.0 if r.bunda < 12 else 0.0
	elif r.bunda_ok > 4: n = _pose("bunda"); i = 1; sy = .86
	elif r.parede != 0 and r.poder == "ninja": n = "k18_gruda"; i = (q / 22) % 2; d = r.parede; px_ = r.parede * (r.w * .5 + 3.0); py = r.y + 4 + sin(q * .08) * .8
	elif r.parede != 0: n = _pose("parede"); i = 0; d = r.parede
	elif not r.chao and r.salto_n == 2 and r.vy < 100 and r.vy > -760: var c2 := _cambalhota(clampf((r.vy + 760.0) / 860.0, 0, 1)); n = _pose(c2[0]); i = c2[1]; rot = d * c2[2]; py -= c2[3]
	elif not r.chao:
		if r.vy < 0: n = _pose("pula"); i = 0 if r.vy < -620 else (1 if r.vy < -260 else 2); i = mini(i, Dados.meta[n].q.size() - 1) if Dados.meta[n].q.size() != 5 else (0 if r.vy < -640 else (1 if r.vy < -500 else (2 if r.vy < -300 else (3 if r.vy < -140 else 4))))
		else: n = _pose("cai"); i = q / 9 if not n.begins_with("r13_") else (0 if r.vy < 210 else (1 if r.vy < 700 or f.chao(r.x, r.y, 3) == INF else 2))
		if r.poder == "capa" and r.vy > -60 and r.vy <= 175 and ctl.p: n = "capa_vela"; i = q / 7; rot = sin(q * .05) * .05 + clampf(r.vx * .0002, -.08, .08) # segura o pulo: a capa abre e ele plana
	elif amassa > 2 and a < 90 and _nova("pousa") != "": n = _nova("pousa"); i = 0 if amassa > 5 else 1 # amortece a queda
	elif r.derrapa > 0: n = _pose("anda"); i = 1; rot = -d * .16; d = -d
	elif r.olha < -8 and a < 12 and _nova("olha") != "" and not (sup != null and sup.p == "cabeludo"): n = _nova("olha"); i = 0; py += sin(q * .07) * .8
	elif a > 230: n = _pose("corre"); i = (int(r.passos / 20) if not n.begins_with("r13_") else int(r.passos / ((128.0 if r.poder != "mini" else 72.0) / Dados.meta[n].q.size()))) if not n.begins_with("x_") else _ciclo(n, 190.0); rot = d * .05 if n[0] != "x" and not n.begins_with("r13_") else 0.0
	elif a > 14: n = _pose("anda"); i = int(r.passos / (14.0 if r.poder != "mini" else 8.0) * maxf(1.0, Dados.meta[n].q.size() / 8.0)) if not n.begins_with("x_") else _ciclo(n, 128.0 if r.poder != "mineiro" else 170.0)
	if pose_teste != "": n = _pose(pose_teste)
	if rev > 0 and rev < 112 and entra == 0:
		rot = 0.0; py = r.y + 2; d = 1 if f.segredo.x >= r.x else -1; if rev < 76: n = _pose("parado"); i = q / 11
		elif _nova("susto") != "": n = _nova("susto"); i = mini((rev - 76) / 4, 7); py -= absf(sin((rev - 76) * .30)) * maxf(0, 9 - (rev - 76) * .4)
		elif r.poder in ["", "nuvem"]: n = "ricky_susto"; i = (rev - 76) / 4; py -= absf(sin((rev - 76) * .30)) * maxf(0, 9 - (rev - 76) * .4)
		else: n = _pose("dano"); i = 0; py -= absf(sin((rev - 76) * .30)) * maxf(0, 9 - (rev - 76) * .4)
		if rev > 78: Dados.sp(self, "exclama", 0 if rev < 83 else 1, r.x + d * 24, r.y - 84, 1, 1.0)
	if entra > 0: var ue := entra / 34.0; n = _pose("salto2"); i = 0; rot = d * entra * .5; e = maxf(.05, 1.0 - ue); py = r.y - 40 * ue - 40 * e
	if ocio > OC and estado == "joga" and transf == 0: n = _pose("parado") if ocio_fim == 0 else (_pose("festa") if (((ocio - OC) / 620) % 3) != 0 else _pose("agacha")); i = q / 40; py += (1.5 if (q / 9) % 2 == 0 and ocio_fim == 0 else 0.0)
	var joga := ocio > OC and ocio_fim == 0 and estado == "joga" and r.poder in ["", "nuvem", "mini"]
	if r.poder == "ninja" and r.giro == 0 and not n.begins_with("k18_") and not n.ends_with("_olha") and estado != "morto" and n != "ninja_festa" and rot == 0.0: Dados.sp(self, "katana_costas", 0, r.x - d * 17, py - 52, d, 1.0) # espada nas costas
	if joga:
		n = "ricky_joga"; i = [0, 0, 1, 0, 1, 2, 2, 0, 3, 3, 1, 2][(q / 34) % 12]; e = .5 if r.poder == "mini" else 1.0; py = r.y + 2 + (1.5 if (q / 9) % 2 == 0 else 0.0)
		if r.poder == "nuvem": n = _pose("festa"); e = 1.0; i = (q / 14) % 4
		elif _nova("joga") != "": n = _nova("joga"); e = 1.0; i = [0, 0, 1, 1, 2, 3, 2, 3, 0, 4, 4, 0, 1, 5, 6, 6, 5, 7][(q / 26) % 18]
	if r.giro > 0 and r.poder == "capa" and r.voo == 0: n = _nova("giro") if _nova("giro") != "" else ("capa_giro" if _nova("golpe") == "" else _nova("golpe")); i = _piao(Ricky.GIRO - r.giro) if Dados.meta[n].q.size() == 60 else clampi((Ricky.GIRO - r.giro) * Dados.meta[n].q.size() / Ricky.GIRO, 0, Dados.meta[n].q.size() - 1); rot = 0.0; py = r.y + 2
	if r.poder == "gigante" and r.forma_t < 180 and q % 8 < 4: rot += .05
	if r.estrela > 0: draw_circle(Vector2(r.x, r.y - 34), 46 + sin(q * .3) * 5, Color(1, .85, .2, .35))
	if r.chao: sy = 1.0 - clampf(amassa, 0, 6) * .02
	if r.poder == "rickanjo":
		if not r.chao: py += sin(q * .09) * 3; if r.lanca <= 5 and r.inv <= 92: n = _pose("cai"); i = q / 9; rot = clampf(r.vx * .0004, -.2, .2)
		Cena.asas(self, Vector2(r.x, py), d, 1.0, q / 60.0, not r.chao); brilha.append([Vector2(r.x, r.y - 40), Color(1, .85, .4), 190.0, .5])
	var ic_ := 0.0
	if r.na_rampa and r.chao and estado == "joga" and r.bunda == 0 and r.ras == 0: ic_ = .13 if f.em(floori(r.x / 48), floori((r.y - 1) / 48)) == Fase.RAMPA_E or f.em(floori(r.x / 48), floori((r.y + 2) / 48)) == Fase.RAMPA_E else -.13
	incl = lerpf(incl, ic_, .22); if absf(incl) > .01: rot += incl; py += absf(incl) * 13.0
	if r.ven > .35 and not r.chao and transf == 0 and r.lanca <= 5 and r.giro == 0 and r.soco <= 0 and estado == "joga": n = _pose("cai"); i = 0 if r.vy > -200 else 1; rot = sin(q * .085) * .07 + clampf(r.vx * .0004, -.16, .16) # flutua de braços abertos
	if r.giro_t > 0 and r.poder != "rickanjo": var c3 := _cambalhota((24 - r.giro_t) / 24.0); n = _pose(c3[0]); i = c3[1]; rot = d * c3[2] * (-1.0 if r.mortal else 1.0); py -= c3[3]
	if r.poder == "capa": capa_rot = lerpf(capa_rot, rot, .22) if n.begins_with("capa_") and not r.chao else rot; if n.begins_with("capa_") and r.giro == 0: rot = capa_rot
	if Dados.grava: Dados.visto_sp[n] = true
	if r.poder == "capa" and estado == "joga" and not r.escada and r.borda == 0 and r.giro_t == 0 and transf == 0: _capa(n, i, py, d, e, rot, sy)
	else:
		if r.molhado and r.poder == "submarino" and Dados.meta.get(n, {}).has("bico"): _turbo(n, i, Vector2(r.x + px_, py), _giro_n(), rot)
		Dados.sp(self, n, i, r.x + px_, py, float(d) if not r.molhado or nd_d == d or r.chao and r.poder != "submarino" else _giro_n(), e, tinge * ((Color(1.45, 1.4, 1.3) if r.molhado else Color.WHITE) if not r.racha else Color(1, .8, .75)), rot, sy)
	if ocio > OC and ocio_fim == 0 and estado == "joga" and transf == 0 and r.poder != "gigante":
		var ab := minf(1, (ocio - OC) / 14.0); var es: float = (.5 if r.poder == "mini" else 1.0) * (1.0 + .25 * sin(ab * PI)) * ab; if not joga: Dados.sp(self, "portatil", (q / 13) % 8, r.x + d * 9 * es, py - 19 * (.5 if r.poder == "mini" else 1.0), d, maxf(.05, es))
		brilha.append([Vector2(r.x + d * 9, r.y - 34), Color.from_hsv(float((q / 13) % 8) / 8, .35, 1), 70.0, .35]); if (q / 30) % 3 == 0: Dados.txt(self, Vector2(r.x + d * 26, r.y - 92 - (q % 30) * .5), ["+1", "!", "+5"][(q / 90) % 3], 18, Color(1, 1, .8, 1 - (q % 30) / 30.0), 1, 4)
	if r.poder == "rickanjo": Cena.aureola(self, Vector2(r.x + d * 2, py - 88), 1.0, q / 60.0)
## o Ricky Capa é bem mais largo que a área de colisão: no voo e no giro o desenho sobe do chão e se afasta da parede;
## de pé, o pano que passaria da parede fica escondido atrás dela
func _capa(n: String, i: int, py: float, d: int, e: float, rot: float, sy: float) -> void:
	var m: Dictionary = Dados.meta[n]; var qd: Array = m.q[i % m.q.size()]; var k: float = m.k * e; var mn := Vector2(INF, INF); var mx := Vector2(-INF, -INF)
	for c in [Vector2(-qd[4], -qd[5]), Vector2(qd[2] - qd[4], -qd[5]), Vector2(-qd[4], qd[3] - qd[5]), Vector2(qd[2] - qd[4], qd[3] - qd[5])]:
		var v: Vector2 = Vector2(c.x * k * d, c.y * k * sy).rotated(rot); mn = mn.min(v); mx = mx.max(v)
	var gira: bool = n == "capa_giro"; var solto: bool = not gira and (r.voo > 0 or (rot != 0.0 and not r.chao) or n in ["capa_voa", "capa_impulso", "capa_merg", "capa_vela"]); var x := r.x
	if solto:
		var piso := INF
		for s in [-26.0, 0.0, 26.0]:
			var c := f.chao(r.x + s, r.y - 14, 3)
			if c < INF and c >= r.y - 6: piso = minf(piso, c)
		if py + mx.y > piso + 2: py = piso + 2 - mx.y
	var corta := [0.0, 0.0] # quanto passa da parede à esquerda e à direita
	for z in (2 if not r.na_rampa else 0): # na ladeira o morro atrás não é parede: a capa aparece inteira
		var s := z * 2 - 1; var ext: float = (mx.x if s > 0 else -mn.x) - (7.0 if solto else 0.0)
		var passo_ := 15.0
		while passo_ < ext + 12 and corta[z] == 0.0:
			var px := r.x + s * minf(passo_, ext)
			for yy in [14.0, 38.0, 62.0]:
				if f.duro_em(px, r.y - yy): var bor: float = floorf(px / 48) * 48 if s > 0 else (floorf(px / 48) + 1) * 48; corta[z] = maxf(corta[z], ext - absf(bor - r.x))
			passo_ += 12
	if solto: Dados.sp(self, n, i, x + corta[0] - corta[1], py, d, e, Color.WHITE, rot, sy); return
	if not gira: x -= d * minf(corta[1] if d > 0 else corta[0], 26.0) # de frente para a parede ele recua; só o pano das costas some atrás dela
	var ce: float = (corta[0] if d > 0 else corta[1]) / k; var cd: float = (corta[1] if d > 0 else corta[0]) / k if gira else 0.0; var fl: String = m.folha
	if m.has("f") and not Dados.sem_vento: var fr: Array = m.f[i % m.q.size()]; var qv: Array = fr[Dados.vento(m) % fr.size()]; ce = maxf(0.0, ce - float(qd[4]) + float(qv[4])) if ce > 0 else 0.0; qd = qv; fl = m.ff # o balanço do pano
	var lw: float = qd[2] - ce - cd
	if lw <= 2: return
	draw_set_transform(Vector2(x, py), rot, Vector2(k * d, k * sy)); draw_texture_rect_region(Dados.fo(fl), Rect2(-qd[4] + ce, -qd[5], lw, qd[3]), Rect2(qd[0] + ce, qd[1], lw, qd[3])); draw_set_transform(Vector2.ZERO)
var filme := false; var pose_teste := ""
func _aperte(h: Node2D, p: Vector2) -> void:
	if Controle.atual() == "toque": Dados.txt(h, p + Vector2(0, 8), "Aperte AÇÃO!", 24, Color.WHITE, 1, 7)
	else: Controle.linha(h, p, [["acao", "PUXAR DA TOMADA"]], 22, 1, 17)
## placa com o nome da fase: moldura do jogo com a fita vermelha presa em cima, tudo no mesmo eixo

func _placa(h: Node2D, W: float) -> void:
	var al := minf(1, titulo / 16.0); var v := clampf((170 - titulo) / 22.0, 0, 1); var k := 1.0 - pow(2.0, -8.0 * v) * cos(v * 8.0); var nm: String = f.info.nome; var tam := Dados.cabe(nm, 36, W * .60); var lw := maxf(Dados.fonte.get_string_size(nm, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x + 90, 340); var c := Vector2(W * .5, tela.y * .17 + 44 - (1 - al) * 40)
	h.draw_set_transform(c, 0, Vector2(maxf(.01, k), 1)); h.draw_style_box(Estilo.arte("painel", 22, Color(1, 1, 1, al)), Rect2(-lw * .5, -34, lw, 68)); h.draw_set_transform(Vector2.ZERO)
	if v > .35: Dados.tit(h, c + Vector2(0, tam * .34), nm, tam, al * clampf((v - .35) * 3, 0, 1))
	var s: String = "TUTORIAL" if f.id == "tutorial" else "MUNDO %s" % f.id if "-" in f.id else str(Dados.MUNDOS[Salvos.mundo(f.id)][0]).to_upper(); var fw := maxf(190, Dados.fonte.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 18).x * 1.75); var fh := fw * 61 / 210; var fy := c.y - 34 - fh * .60
	h.draw_texture_rect(Dados.textura("ui/m_faixa"), Rect2(c.x - fw * .5, fy, fw, fh), false, Color(1, 1, 1, al)); Dados.txt(h, Vector2(c.x, fy + fh * .33 + 6.5), s, 18, Color(1, .93, .62, al), 1, 3)
	for z in [-1, 1]: Dados.sp(h, "estrela_m", 0, c.x + z * (lw * .5 - 24), c.y + 1 + sin(q * .1 + z) * 2, 1, 1.3, Color(1, 1, 1, al))
## medidor de pixel (fôlego, gigante, estrela)
func _medidor(h: Node2D, c: Vector2, v: float, co: Color, ic := "") -> void:
	var w := 150.0; var p := (c - Vector2(w * .5, 6)).snapped(Vector2(1.5, 1.5)); h.draw_rect(Rect2(p - Vector2(3, 3), Vector2(w + 6, 18)), Color("1b0f1e")); h.draw_rect(Rect2(p - Vector2(1.5, 1.5), Vector2(w + 3, 15)), Color("d99a35")); h.draw_rect(Rect2(p, Vector2(w, 12)), Color("2c201a"))
	var n := ceili(v * 20); for i in n: var x := p.x + 1.5 + i * 7.4; h.draw_rect(Rect2(x, p.y + 1.5, 6, 9), co); h.draw_rect(Rect2(x, p.y + 1.5, 6, 3), co.lightened(.5)); h.draw_rect(Rect2(x, p.y + 9, 6, 1.5), co.darkened(.35))
	if ic != "": Dados.sp(h, ic, 1 if ic == "bolha_m" else 0, p.x - 14, c.y, 1, 1.3 if ic == "bolha_m" else 1.1)
## barra do golpe especial: 12 gomos. Ao usar, eles estouram da direita para a esquerda; depois enchem um a um e, cheia, um brilho corre por ela
var esp_n := 12; var esp_f := 0
func _esp_barra(h: Node2D, p: Vector2) -> void:
	var usa := Super.RECARGA - r.esp_t if r.esp_t > Super.RECARGA - 30 else -1; var cheio := r.esp_t == 0 and not r.esp_fim; var n := int((1.0 - float(r.esp_t) / Super.RECARGA) * 12.0); if usa >= 0: n = maxi(0, 12 - usa / 2)
	if n > esp_n and usa < 0: esp_f = 8
	esp_n = n; if esp_f > 0: esp_f -= 1
	if usa >= 0 and usa < 24: p += Vector2(sin(usa * 2.9), cos(usa * 2.3)) * 2.2
	Dados.sp(h, "esp_m", 0, p.x + 12, p.y)
	for i in 12:
		var x := p.x + 12 + 4.5 + i * 8.25; var qd := -1
		if i < n: qd = 3 if usa >= 0 else (1 if cheio else 0); if cheio and posmod(q / 2 - i, 46) < 3: qd = 2
		if i == n - 1 and esp_f > 0 and usa < 0: qd = 2
		if qd >= 0: Dados.sp(h, "esp_s", qd, x, p.y + 4.5)
		if usa >= 0 and i >= n and i < n + 3: Dados.sp(h, "brilho", clampi((i - n) * 2 + 1, 0, 5), x + 4, p.y + 10 - (i - n) * 5, 1, 1.0, Color("ffb03a"))
	var kr := 1.0 + (.22 * absf(sin(q * .10)) if cheio else 0.0) + (.6 * (1 - usa / 24.0) if usa >= 0 and usa < 24 else 0.0); Dados.sp(h, "esp_r", 2 if usa >= 0 and usa < 24 or cheio and (q / 10) % 6 == 0 else (1 if cheio else 0), p.x + 7, p.y + 10, 1, kr)
	for z in Super.USOS: h.draw_circle(Vector2(p.x + 122 + z * 13, p.y + 11), 5.5, Color(.08, .05, .12)); h.draw_circle(Vector2(p.x + 122 + z * 13, p.y + 11), 3.8, Color("ffd23a") if z < Super.USOS - esp_usos else Color(.32, .28, .38))
	if r.esp_fim and usa < 0: Dados.txt(h, Vector2(p.x + 66, p.y + 34), "USADO", 12, Color(.75, .7, .8), 1, 3)
	if cheio and Controle.atual() != "toque": # aviso discreto com o botão do comando que está na mão
		var al := .62 + .2 * sin(q * .08); var wi := Controle.icone(h, "especial", Vector2(p.x + 20, p.y + 34), 9.0); Dados.txt(h, Vector2(p.x + 26 + wi * .5 + 4, p.y + 39), "ESPECIAL", 13, Color(1, .95, .72, al), 0, 3)
	elif cheio: Dados.txt(h, Vector2(p.x + 66, p.y + 34), "PRONTO!", 12, Color(1, .93, .55, .6 + .4 * sin(q * .12)), 1, 3)
func _hud() -> void:
	if filme: return
	var h := hud; var W := tela.x; var m := 18.0
	if DisplayServer.is_touchscreen_available(): m = 30.0
	h.draw_style_box(Estilo.arte("barra", 18), Rect2(m + 14, 8, 382, 48)); h.draw_texture_rect(Dados.textura("ui/m_medalha"), Rect2(m - 14, -2, 66, 66), false)
	Dados.ic(h, "ui_ricky", Vector2(m + 19, 32), 34); Dados.txt(h, Vector2(m + 54, 39), "x%d" % Dados.jog.vidas, 18)
	var nc := Loja.coracoes(); var pc := 31.0 if nc <= 3 else 93.0 / nc
	for i in nc: Dados.ic(h, "ui_coracao", Vector2(m + 105 + i * pc, 32), (27 if nc <= 3 else 27 - (nc - 3) * 1.6) + (2.5 * maxf(0, sin(q * .12)) if cor == 1 and i == 0 else 0.0), Color.WHITE if i < cor else Color(.16, .14, .22, .75))
	Dados.ic(h, "ui_moeda", Vector2(m + 226, 32), 27); Dados.txt(h, Vector2(m + 242, 39), "%02d" % Dados.jog.moedas, 20 if Dados.jog.moedas < 1000 else 16)
	if escudo: Dados.ic(h, "ui_coracao", Vector2(m + 105, 52), 14, Color(.6, .9, 1.4))
	for i in 3: Dados.ic(h, ["gema_v", "gema_a", "gema_l"][i], Vector2(m + 306 + i * 30, 32), 23, Color.WHITE if (pego >> i) & 1 else Color(.14, .12, .2, .65))
	var ip: String = ITEM.get(r.poder, "")
	h.draw_texture_rect(Estilo.tex("slot"), Rect2(m + 402, 5, 54, 54), false); if ip != "": Dados.ic(h, ip, Vector2(m + 429, 32), 30)
	var rs: String = Dados.jog.get("reserva", ""); h.draw_texture_rect(Estilo.tex("slot"), Rect2(m + 462, 9, 46, 46), false, Color(1, 1, 1, 1.0 if rs != "" else .55)); if rs != "" and Controle.atual() != "toque": Controle.troca(h, Vector2(m + 485, 62))
	if rs != "" and r.poder != "" and Dados.jog.normal: Dados.ic(h, "ui_ricky", Vector2(m + 485, 32), 26) # o próximo toque volta ao normal
	elif rs != "": Dados.ic(h, ITEM[rs], Vector2(m + 485, 32), 24)
	var lv := Vector2(m + 19, 71); h.draw_texture_rect(Dados.textura("ui/m_faixa"), Rect2(lv.x - 37, lv.y - 9, 74, 22), false); Dados.txt(h, lv + Vector2(4, 1.5), "AO VIVO", 10, Color.WHITE, 1, 2); h.draw_circle(lv + Vector2(-22, -1.5), 2.2, Color(1, 1, 1, .35 + .65 * absf(sin(q * .05))))
	if f.segredo.x < 1e8 and not com_chave and rev == 0: Dados.sp(h, "orbe", 0, lv.x + 52, lv.y + 1, 1, .6, Color(.24, .2, .36, .9)); Dados.txt(h, lv + Vector2(52, 6), "?", 14, Color(1, .92, .6, .75 + .25 * sin(q * .06)), 1, 3) # esta fase esconde um orbe
	if com_chave: var pu_ := 1.0 + .5 * maxf(0, sin(chave_t * .25)) if chave_t > 0 else 1.0; Dados.sp(h, "orbe", q / 7, lv.x + 52, lv.y + 1, 1, .667 * pu_, cor_p().lightened(.12))
	if not anjo: _esp_barra(h, Vector2(m + 516, 21))
	if r.forma_t > 0: _medidor(h, Vector2(W * .5, 98), r.forma_t / 900.0, Color("b06aff"))
	if r.ar < 1490: _medidor(h, Vector2(W * .5, 80), r.ar / 1500.0, Color("5cd0ff") if r.ar > 450 or (q / 8) % 2 == 0 else Color("ff5a4a"), "bolha_m")
	if r.embalo > 0 and estado == "joga":
		for i in 7: var on := r.embalo >= (i + 1) * Ricky.EMBALO / 7.0; var cc := Color(1, .85, .2) if on else Color(.15, .12, .2, .6); if on and r.embalo >= Ricky.EMBALO and (q / 5) % 2 == 0: cc = Color(1, .4, .2)
		for i in 7: var on := r.embalo >= (i + 1) * Ricky.EMBALO / 7.0; var cc := (Color(1, .4, .2) if r.embalo >= Ricky.EMBALO and (q / 5) % 2 == 0 else Color(1, .85, .2)) if on else Color(.15, .12, .2, .6); var x := m + 62 + i * 17.0; h.draw_primitive(PackedVector2Array([Vector2(x, 60), Vector2(x + 13, 67), Vector2(x, 74)]), PackedColorArray([cc, cc, cc]), PackedVector2Array())
	if r.estrela > 0: _medidor(h, Vector2(W * .5, 116), r.estrela / 600.0, Color("ffd23a"), "estrela_m")
	if dito_t > 0 and dito != "":
		var al := minf(1, minf(dito_t / 14.0, (dito_d - dito_t) / 10.0)); var lw := maxf(Dados.fonte.get_string_size(dito, HORIZONTAL_ALIGNMENT_LEFT, -1, 20).x, 180) + 44; var bx0 := W * .5 - lw * .5; h.draw_style_box(Estilo.arte("painel", 30, Color(1, 1, 1, al)), Rect2(bx0 - 14, 66, lw + 28, 88)); Dados.txt(h, Vector2(W * .5, 101), quem, 16, Color(1, .8, .35, al), 1); Dados.txt(h, Vector2(W * .5, 128), dito, 20, Color(1, 1, 1, al), 1)
	if chefe and chefe.morre == 0 and chefe.t < 210 and not chefe.golpe in ["ocupa", "nota"]: # só o nome, na chegada: ninguém sabe quantos golpes faltam
		var ac := clampf(chefe.t / 18.0, 0, 1) * clampf((210 - chefe.t) / 30.0, 0, 1); var lx := 1 - pow(1 - clampf(chefe.t / 22.0, 0, 1), 3); Dados.txt(h, Vector2(W * .5 - 60 * (1 - lx), tela.y - 74), chefe.nome, 34, Color(1, 1, 1, ac), 1); if chefe.titulo != "": Dados.txt(h, Vector2(W * .5 + 60 * (1 - lx), tela.y - 46), chefe.titulo, 18, Color(1, .85, .5, ac), 1)
	if liq > 20: var pu := 1 + .06 * sin(q * .16); h.draw_rect(Rect2(0, tela.y * .30, W, 104), Color(.05, .02, .12, .72)); h.draw_set_transform(Vector2(W * .5, tela.y * .30 + 46), 0, Vector2(pu, pu)); Dados.txt(h, Vector2.ZERO, "ROTEADOR DOS ANJOS", 40, Color(1, .86, .3), 1, 10); h.draw_set_transform(Vector2.ZERO); _aperte(h, Vector2(W * .5, tela.y * .30 + 78))
	if dica_t > 0 and not pausado and Controle.atual() != "toque" and liq == 0 and Cena.atual_n == 0: Controle.linha(h, Vector2(W * .5, tela.y - (24 if chefe == null else 98)), dica, 16)
	if ganhou > 0:
		ganhou -= 1; var gt := (130 - ganhou) / 130.0; var ga := minf(1, ganhou / 25.0); var gk := 1.0 + pow(maxf(0, 1 - gt * 5), 2) * 1.4; var gc := Vector2(W * .5, tela.y * .36 - gt * 26)
		for i in 10: var an := i * TAU / 10 + gt * 3; h.draw_colored_polygon(PackedVector2Array([gc, gc + Vector2(cos(an - .13), sin(an - .13)) * 120, gc + Vector2(cos(an + .13), sin(an + .13)) * 120]), Color(1, .85, .3, .16 * ga))
		Dados.ic(h, "vida", gc, 92 * gk, Color(1, 1, 1, ga)); Dados.txt(h, gc + Vector2(0, 78), "+1 VIDA!", 34, Color(1, .88, .35, ga), 1, 9)
	if salvou > 0: Dados.txt(h, Vector2(W - 96, tela.y - 18), "Salvo", 16, Color(.8, 1, .8, minf(1, salvou / 25.0)), 1)
	if not licoes.is_empty() and estado == "joga" and not pausado: _painel_licao(h, W)
	if titulo > 0: _placa(h, W)
	if aviso_t > 0 and estado == "joga": _recado(h, W)
	if perto_p and rev > 112 and entra == 0 and estado == "joga":
		var pp := f.segredo + position + Vector2(0, -150 + sin(q * .08) * 2); var t0 := "Entrar no portal?"; var l0 := Dados.fonte.get_string_size(t0, HORIZONTAL_ALIGNMENT_LEFT, -1, 21).x; var ic0 := 0.0 if Controle.atual() == "toque" else 34.0; var rr := Rect2(pp - Vector2((l0 + ic0) * .5 + 20, 22), Vector2(l0 + ic0 + 40, 44)); h.draw_style_box(Estilo.arte("caixa", 14), rr)
		if ic0 > 0: Controle.icone(h, "acao", Vector2(rr.position.x + 32, pp.y), 12)
		Dados.txt(h, Vector2(rr.position.x + 20 + ic0, pp.y + 7.5), t0, 21, Color("ffe9a3"), 0, 3)
	if clarao > 0: h.draw_rect(Rect2(Vector2.ZERO, tela), Color(cor_p().lightened(.6), clarao * .45))
	if estado == "venceu" and et > 22: _fim_fase(h, W)
## recado do jogo: caixa de pixel que se ajusta ao texto
func _recado(h: Node2D, W: float) -> void:
	var l: Array = Dados.quebra(aviso, 18, 470); var lw := 0.0; for s in l: lw = maxf(lw, Dados.fonte.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 18).x)
	var al := minf(1, aviso_t / 14.0); var y := 84.0 if titulo <= 0 else tela.y * .17 + 84; var ra := Rect2(W * .5 - lw * .5 - 24, y - (1 - al) * 12, lw + 48, 24 * l.size() + 24); h.draw_style_box(Estilo.arte("caixa", 14, Color(1, 1, 1, al)), ra)
	for i in l.size(): Dados.txt(h, Vector2(W * .5, ra.position.y + 30 + i * 24), l[i], 18, Color(1, .96, .84, al), 1, 0)
## painel de fase concluída: entra com um quique, conta as moedas e estampa as joias
var fim_t := 0
func _fim_fase(h: Node2D, W: float) -> void:
	var u := (et - 22) / 26.0; var k := 1.0 if u >= 1 else 1.0 - pow(2.0, -8.0 * u) * cos(u * 9.0); var c := Vector2(W * .5, tela.y * .46); var L := Vector2(430, 236); var co := cor_p() if seg else Color("ffe27a")
	h.draw_set_transform(c, 0, Vector2(maxf(.01, k), maxf(.01, k)))
	for z in 14: var an := z * TAU / 14 + et * .012; h.draw_colored_polygon(PackedVector2Array([Vector2.ZERO, Vector2(cos(an - .10), sin(an - .10)) * 330, Vector2(cos(an + .10), sin(an + .10)) * 330]), Color(co, .10))
	h.draw_style_box(Estilo.arte("painel", 22), Rect2(-L * .5, L)); var fw := 372.0; h.draw_texture_rect(Dados.textura("ui/m_faixa"), Rect2(-fw * .5, -L.y * .5 - 62, fw, 96), false)
	h.draw_set_transform(c + Vector2(0, (-L.y * .5 - 21) * k), 0, Vector2(k, k)); Dados.tit(h, Vector2(0, 5), "PORTAL SECRETO!" if seg else "FASE CONCLUÍDA!", 32); h.draw_set_transform(c, 0, Vector2(k, k))
	var nm: String = ("%s  " % f.id if "-" in f.id else "") + f.info.nome; Dados.txt(h, Vector2(0, -56), nm, Dados.cabe(nm, 18, 380), Color("ecd6b4"), 1, 0)
	h.draw_set_transform(Vector2.ZERO)
	if u < 1: return
	var fo := _pose("festa"); h.draw_style_box(Estilo.arte("caixa", 14), Rect2(c + Vector2(-194, -40), Vector2(122, 136))); Dados.sp(h, fo, (et / 14) % Dados.meta[fo].q.size(), c.x - 133, c.y + 84 - absf(sin(et * .12)) * 7, 1, 1.15)
	var x := c.x - 50; var tm := clampf((et - 52) / 34.0, 0, 1); Dados.ic(h, "ui_moeda", Vector2(x + 12, c.y - 20), 26, Color.WHITE); Dados.txt(h, Vector2(x + 34, c.y - 12), "%d" % int(moedas_f * tm), 24, Color.WHITE, 0, 5)
	var sg := q / 60 if fim_t == 0 else fim_t; if fim_t == 0: fim_t = sg
	Dados.ic(h, "st_relogio" if Dados.meta.has("st_relogio") else "estrela", Vector2(x + 128, c.y - 20), 24); Dados.txt(h, Vector2(x + 148, c.y - 12), "%d:%02d" % [sg / 60, sg % 60], 24, Color.WHITE, 0, 5)
	for i in 3:
		var tem: bool = (pego >> i) & 1; var ti := clampf((et - 84 - i * 15) / 12.0, 0, 1); var pj := Vector2(x + 30 + i * 76, c.y + 48); h.draw_texture_rect(Estilo.tex("slot"), Rect2(pj - Vector2(31, 31), Vector2(62, 62)), false); Dados.ic(h, ["gema_v", "gema_a", "gema_l"][i], pj, 30, Color(.20, .15, .12))
		if tem and ti > 0: Dados.ic(h, ["gema_v", "gema_a", "gema_l"][i], pj, 34 * (1.0 + pow(1 - ti, 2) * 1.8)); if ti < 1 or et % 40 < 12: Dados.sp(h, "brilho", (et / 3 + i * 2) % 6, pj.x + 14, pj.y - 14)
	if et > 130: Dados.txt(h, c + Vector2(76, 100), "Todas as joias!" if pego == 7 else "Joias %d de 3" % ((pego & 1) + ((pego >> 1) & 1) + ((pego >> 2) & 1)), 15, Color("ffe27a") if pego == 7 else Color("cdb491"), 1, 0)
