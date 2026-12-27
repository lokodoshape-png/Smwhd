class_name Jogo extends Node2D
## Uma fase em andamento: regras, câmera, desenho e painel. passo() pode ser chamado pelo robô sem tela.
signal cena(id: String)
signal acabou(como: String, seg: bool, mascara: int)
var f: Fase; var r: Ricky; var q := 0; var ctl := {"d": 0, "p": false, "c": false, "b": false, "u": false}
var inim := []; var novos := []; var tiros := []; var itens := []; var fx := []; var chefe: Chefe = null; var arena := Vector2.ZERO; var lutando := false; var fila := []
var cam := Vector2.ZERO; var tela := Vector2(960, 540); var treme := 0; var estado := "joga"; var et := 0; var volta := Vector2.ZERO; var marco := -1; var pego := 0; var com_chave := false; var seg := false
var cor := 3; var moedas_f := 0; var npoder := 0; var batidas := {}; var pausado := false; var mortes := 0; var danos := 0; var mudo := false; var capa := []; var titulo := 170; var rng := RandomNumberGenerator.new(); var tema := "colinas"; var mata := {}; var combo := 0; var causa := ""; var abertos := 0; var salvou := 0; var transf := 0; var amassa := 0; var trocar := false; var gelos := []; var hud: Node2D; var frente := false; var aviso := ""; var aviso_t := 0

var ganhou := 0; var palco: Palco; var capins := []
func monta(id: String) -> void:
	f = Fase.abre(id); tema = f.info.tema; r = Ricky.new(); r.x = f.inicio.x; r.y = f.inicio.y; volta = f.inicio; cor = int(Dados.jog.coracoes); r.poder = Dados.jog.poder; rng.seed = hash(id)
	if OS.get_cmdline_user_args().has("--tema"):
		tema = OS.get_cmdline_user_args()[OS.get_cmdline_user_args().find("--tema") + 1]
	for e in f.inimigos: fila.append(Inimigo.novo(e.fam, e.x, e.y, e.g))
	fila.sort_custom(func(a, b): return a.x < b.x)
	if f.info.has("arena"): var a: PackedStringArray = f.info.arena.split(" "); arena = Vector2(float(a[0]) * 48, float(a[1]) * 48)
	for i in 7: capa.append([Vector2(r.x, r.y - 40), Vector2(r.x, r.y - 40)])
	pego = int(Dados.jog.joias.get(id, 0)) & 7; var mk: Dictionary = Dados.jog.marco
	if mk.get("fase", "") == id and int(mk.get("i", -1)) >= 0 and int(mk.i) < f.bandeiras.size():
		marco = int(mk.i); volta = f.bandeiras[marco]; r.x = volta.x; r.y = volta.y; pego |= int(mk.get("pego", 0)); com_chave = bool(mk.get("chave", false)); fila = fila.filter(func(e): return e.x > volta.x - 300)
	palco = Palco.novo(self); cam = _alvo()
	if id == "1-1": dica = [["dir", "Andar"], ["pular", "Pular"], ["acao", "Correr e usar o poder"], ["troca", "Trocar de forma"], ["pausa", "Pausa"]]; dica_t = 900
	if ENSINA.has(id) and not Dados.teste: aprende = 150
const ENSINA := {"1-2": "Golpe especial: segure BAIXO e aperte AÇÃO!", "1-3": "No ar, aperte BAIXO para dar a bundada!", "1-4": "Pule de novo assim que cair: o segundo pulo vai mais alto!", "1-5": "Encoste na parede e pule para subir por ela!", "1-6": "Errou o pulo? O Ricky se segura na beirada. Aperte PULAR para subir!"}
var aprende := 0
func guarda() -> void:
	Dados.jog.onde = f.id; Dados.jog.poder = poder_salvo(); Dados.jog.coracoes = clampi(cor, 1, 3); Dados.jog.marco = {"fase": f.id, "i": marco, "pego": pego, "chave": com_chave} if marco >= 0 else {}
	if Dados.salva(): salvou = 100
func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR; texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	material = ShaderMaterial.new(); material.shader = load("res://efeitos/xbrz.gdshader"); material.set_shader_parameter("liga", 1.0 if Dados.aj.xbrz else 0.0)
	luz = Luz.liga(self)
	var cl := CanvasLayer.new(); cl.layer = 2; add_child(cl); hud = Node2D.new(); cl.add_child(hud); hud.draw.connect(_hud)
	if not Dados.teste: _ready_musica()
func _physics_process(_d: float) -> void:
	if pausado: return
	tela = get_viewport_rect().size; _marca(); passo()
func _process(_d: float) -> void: material.set_shader_parameter("liga", 1.0 if Dados.aj.xbrz else 0.0); queue_redraw(); hud.queue_redraw()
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
var luz: Luz = null; var brilha := []; var marcas := []; var raios := []; var vento := 0.0; var congela_t := 0; var dito := ""; var quem := ""; var dito_t := 0; var lento := 0
## fala de chefe em balão no alto da tela
func fala(s: String, n: String) -> void: dito = s; quem = n; dito_t = 190
## empurrão constante da fase (rajadas de vento) somado ao do chefe
func sopro() -> float:
	if f.sopro == 0: return vento + puxao
	var k := sin(q * .0135); return vento + puxao + (f.sopro * smoothstep(.15, .7, k) if k > 0 else 0.0)
func som(n: String, t := 1.0) -> void:
	if not mudo: Som.toca(n, t)
func pontua(_x: float, _y: float, _n: int) -> void: pass
func poeira(x: float, y: float, n := 2) -> void:
	if not mudo: for i in n: fx.append({"k": "po", "x": x + rng.randf_range(-8, 8), "y": y - 4, "vx": rng.randf_range(-40, 40), "vy": rng.randf_range(-70, -10), "t": 0, "d": 22, "r": rng.randf_range(4, 8), "c": Color(1, 1, 1, .7)})
func faisca(x: float, y: float, c: Color, n := 8, v := 200.0) -> void:
	if not mudo: for i in n: var a := rng.randf() * TAU; fx.append({"k": "po", "x": x, "y": y, "vx": cos(a) * v * rng.randf(), "vy": sin(a) * v * rng.randf() - 60, "t": 0, "d": 30, "r": rng.randf_range(2, 6), "c": c})
func caco(x: float, y: float, c: Color) -> void:
	if not mudo: for i in 6: fx.append({"k": "caco", "x": x, "y": y, "vx": rng.randf_range(-180, 180), "vy": rng.randf_range(-420, -160), "t": 0, "d": 60, "r": rng.randf_range(6, 11), "c": c})
func tiro(k: String, x: float, y: float, vx: float, vy: float, g: float, vida := 240) -> Dictionary:
	var t := {"k": k, "x": x, "y": y, "vx": vx, "vy": vy, "g": g, "t": 0, "v": vida, "meu": false}; tiros.append(t); return t
## efeito desenhado em 6 quadros (fx_gelo, fx_raio, fx_corte, fx_terra, fx_luz, fx_boom, fx_fruta, fx_grito, fx_agua, fx_sombra)
func efeito(n: String, x: float, y: float, e := 1.0, dr := 1, d := 24) -> void:
	if not mudo: fx.append({"k": "ef", "n": n, "x": x, "y": y, "vx": 0.0, "vy": 0.0, "t": 0, "d": d, "e": e, "dr": dr, "r": 1, "c": Color.WHITE})
const FIM_T := {"fogo": "fx_boom", "furia_p": "fx_boom", "bomba": "fx_boom", "tiro_verm": "fx_boom", "nucleo": "fx_boom", "bola_gelo": "fx_gelo", "neve": "fx_gelo", "cristal_gelo": "fx_gelo", "bola_raio": "fx_raio", "tiro_azul": "fx_raio", "hate": "fx_raio", "bolha": "fx_agua", "pena": "fx_luz", "nota": "fx_luz", "mic": "fx_luz", "orbe_h": "fx_sombra", "olho_t": "fx_sombra", "tiro_roxo": "fx_sombra", "morango": "fx_fruta", "semente": "fx_fruta", "geleia": "fx_fruta"}
const ESP := {"": "fx_grito", "nuvem": "fx_grito", "cabeludo": "fx_boom", "gelo": "fx_gelo", "eletrico": "fx_raio", "ninja": "fx_corte", "blindado": "fx_terra", "gigante": "fx_terra", "mineiro": "fx_terra", "capa": "fx_corte", "submarino": "fx_agua", "mini": "fx_luz"}
## golpe especial: acerta quem estiver perto e apaga os tiros ao redor
func _especial(p: String) -> void:
	var n: String = ESP.get(p, "fx_grito"); var chao_: bool = n in ["fx_gelo", "fx_terra", "fx_boom", "fx_agua"]; var y0 := r.y + (4 if chao_ else -40); treme = 8; brilha_esp = 24
	som({"fx_grito": "acerta", "fx_boom": "fogo", "fx_gelo": "gelo", "fx_raio": "raio", "fx_corte": "corte", "fx_terra": "impacto", "fx_agua": "agua", "fx_luz": "vida"}[n]); fx.append({"k": "anel", "x": r.x, "y": r.y - 36, "vx": 0.0, "vy": 0.0, "t": 0, "d": 20, "r": 130, "c": COR_F.get(p, Color(1, .85, .3))})
	if chao_: for s in [-1, 0, 1]: efeito(n, r.x + s * 88, y0, 1.35 if s == 0 else 1.0, 1 if s >= 0 else -1, 28 + absi(s) * 6)
	elif n in ["fx_grito", "fx_corte"]: for s in [-1, 1]: efeito(n, r.x + s * 74, y0, 1.3 if s == r.dir else .9, s, 28)
	else: efeito(n, r.x, y0, 2.0, 1, 30)
	for i in inim:
		if i.morre > 0 or absf(i.x - r.x) > 165 + i.w * .5 or i.y < r.y - 150 or i.y - i.h > r.y + 40: continue
		if p == "gelo" and i.gelo == 0 and i.fam != "chama": i.gelo = 300
		else: i.leva(self, "especial", 1 if not p in ["gigante", "blindado"] else 2)
	for t in range(tiros.size() - 1, -1, -1): if not tiros[t].meu and Vector2(tiros[t].x - r.x, tiros[t].y - r.y + 40).length() < 170: _fim_tiro(tiros[t]); tiros.remove_at(t)
	if chefe and chefe.morre == 0 and absf(chefe.x - r.x) < 140 + chefe.w * .5 and absf(chefe.y - r.y) < 130: chefe.leva(self, "especial")
var brilha_esp := 0
func _fim_tiro(t: Dictionary) -> void:
	var n: String = "fx_fruta" if (t.k.begins_with("fruta_") or t.k.begins_with("presente_")) else FIM_T.get(t.k, ""); if n != "": efeito(n, t.x, t.y + (14 if n in ["fx_boom", "fx_gelo", "fx_fruta", "fx_agua"] else 0), .55 if not t.k in ["fruta_abacaxi", "bomba"] else .9, 1 if t.vx >= 0 else -1, 18)
func explode(x: float, y: float, raio: float) -> void:
	efeito("fx_boom", x, y + 36, 1.0 if raio > 0 else .7); som("impacto"); faisca(x, y, Color(1, .7, .2), 16, 320); if not mudo: fx.append({"k": "bum", "x": x, "y": y, "vx": 0.0, "vy": 0.0, "t": 0, "d": 18, "r": maxf(raio, 50), "c": Color(1, .8, .3)})
	if raio > 0 and Vector2(r.x - x, r.y - 30 - y).length() < raio + 10: machuca("explosao")
func item(k: String, x: float, y: float, vy := -260.0) -> void: itens.append({"k": k, "x": x, "y": y, "vy": vy, "t": 0, "y0": y})

func machuca(de := "") -> void:
	if r.inv > 0 or r.estrela > 0 or estado != "joga": return
	danos += 1; causa = de
	if anjo: # quem tem torcida não cai: um Pix sempre levanta o Rickanjo
		cor -= 1; r.inv = 100; r.vx = -r.dir * 200; treme = 6; som("dano"); faisca(r.x, r.y - 40, Color(1, .9, .5), 14)
		if cor <= 0: var px: Array = [["mãe_do_ricky", "1,00", "Levanta, filho!"], ["haterzinho", "0,50", "Nem ligo. Levanta."], ["trollzito", "5,00", "força, ricky"], ["ragegamer", "7,00", "FOI LAG! SEGUE!"]][pixs % 4]; pixs += 1; cor = 3; r.inv = 200; som("pix"); fala("%s (Pix de R$ %s)" % [px[2], px[1]], px[0])
		return
	if r.poder == "gigante" and not de in ["lava", "buraco"]: r.forma_t = maxi(1, r.forma_t - 240); r.inv = 50; som("bloco"); return
	if r.poder == "blindado" and not r.racha: r.racha = true; r.inv = 90; som("quebra"); caco(r.x, r.y - 40, Color(.6, .6, .65)); return
	if r.poder != "": r.poder = ""; r.racha = false; som("perde"); faisca(r.x, r.y - 34, Color(1, .4, .3), 14)
	else: cor -= 1; som("dano")
	r.inv = 110; r.voo = 0; r.vx = -r.dir * 170; r.vy = -380; r.escada = false; treme = 6; r.chao = false; r.plat = null
	if cor <= 0: morre(de)
var pixs := 0; var caiu := false
func morre(de := "") -> void:
	if estado != "joga": return
	if anjo: r.y = arena_y() - 160; r.vy = 0; cor = 3; return
	causa = de; estado = "morto"; et = 0; caiu = r.y > f.alt * 48 - 40 or de in ["lava", "buraco"]; r.vy = -760 if caiu else -430; r.vx = 0; mortes += 1; som("morre"); r.voo = 0; r.chao = false; r.dir = r.dir if r.dir != 0 else 1; efeito("fx_luz", r.x, r.y - 40, 1.6)
	if not mudo: Som.perde(_faixa() if not (chefe and lutando) else "castelo")
func renasce() -> void:
	var np := Ricky.new(); np.x = volta.x; np.y = volta.y; r = np; cor = 3; estado = "joga"; et = 0; tiros.clear(); itens.clear(); lutando = false; anjo = false; liq = 0; conversou = false; marcas.clear(); raios.clear(); vento = 0; congela_t = 0; r.inv = 90; inim.clear(); fila.clear(); chefe = null; frente = false
	for e in f.inimigos: if e.x > volta.x - 900: fila.append(Inimigo.novo(e.fam, e.x, e.y, e.g))
	fila.sort_custom(func(a, b): return a.x < b.x)
	for p in f.plats: p.cai = 0; p.vy = 0; if p.k == "Q": p.y = p.y0
	cam = _alvo(); titulo = 0
	if not mudo: Som.atual = ""; _ready_musica()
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
	Som.tensao = v; Som.na_agua = r.molhado
func vence(s: bool) -> void:
	estado = "venceu"; et = 0; seg = s; r.voo = 0; tiros.clear(); 
	if not mudo: Som.na_agua = false; Som.musica("vitoria" if chefe == null else "vitoria_chefe")
func _alvo() -> Vector2:
	var a := Vector2(r.x - tela.x * .5 + r.dir * 50 + clampf(r.vx * .12, -60, 60), cam.y)
	var py := r.y - 40 - cam.y
	if py < tela.y * .34: a.y = r.y - 40 - tela.y * .34
	elif py > tela.y * .72: a.y = r.y - 40 - tela.y * .72
	elif r.chao: a.y = lerpf(cam.y, r.y - 40 - tela.y * .66, .25)
	if lutando: a.x = clampf(a.x, minf(arena.x, (arena.x + arena.y - tela.x) * .5), maxf(arena.y - tela.x, (arena.x + arena.y - tela.x) * .5)); a.y = minf(arena_y() - tela.y * .73, r.y - 40 - tela.y * .16)
	a.x = clampf(a.x, 0, maxf(0, f.larg * 48 - tela.x)); a.y = clampf(a.y, minf(0, f.alt * 48 - tela.y), f.alt * 48 - tela.y - 48); return a

func passo() -> void:
	q += 1; et += 1; Dados.jog.tempo += Ricky.DT
	if salvou > 0: salvou -= 1
	if titulo > 0: titulo -= 1
	if dica_t > 0: dica_t -= 1
	if aprende > 0: aprende -= 1; if aprende == 0: diz(ENSINA[f.id]); aviso_t = 300
	if aviso_t > 0: aviso_t -= 1
	if treme > 0: treme -= 1
	if amassa > 0: amassa -= 1
	for i in range(fx.size() - 1, -1, -1):
		var p: Dictionary = fx[i]; p.t += 1; p.x += p.vx / 60; p.y += p.vy / 60; if p.k == "caco": p.vy += 24
		if p.t > p.d: fx.remove_at(i)
	if estado == "morto":
		if et > 20 and (caiu or not r.chao):
			r.vy = minf(r.vy + (34 if caiu else 26), 900); var ny := r.y + r.vy / 60; if not caiu: r.x -= r.dir * 1.1 if not f.duro_em(r.x - r.dir * 26, r.y - 30) else 0.0
			var ch := f.chao(r.x, r.y - 20, 3) if not caiu and r.vy > 0 else INF
			if ch < INF and ny >= ch: ny = ch; r.chao = true; r.vy = 0; som("impacto"); poeira(r.x, r.y, 5); treme = 5
			r.y = ny
		if et == 110: acabou.emit("morreu", false, 0)
		return
	if estado == "venceu":
		r.estrela = 0; r.agachado = false; if et < 70 or not r.chao: r.passo({"d": 0, "p": false, "c": false, "b": false, "u": false}, f); r.eventos.clear()
		if et % 9 == 0: faisca(r.x + rng.randf_range(-90, 90), r.y - rng.randf_range(60, 150), Color.from_hsv(rng.randf(), .6, 1), 10)
		if et == 190: Dados.jog.coracoes = maxi(cor, 1); Dados.jog.poder = poder_salvo(); acabou.emit("venceu", seg, pego)
		cam = cam.lerp(_alvo(), .1); return
	if transf > 0:
		transf -= 1; return
	if dito_t > 0: dito_t -= 1
	if not mudo: _parado()
	if congela_t > 0:
		congela_t -= 1; return
	r.empurra = sopro() * 14.0 if not r.molhado else 0.0
	f.move_plats(q); r.passo(ctl, f); _eventos()
	if lutando: r.x = clampf(r.x, arena.x + 18, arena.y - 18)
	if anjo: r.y = maxf(r.y, arena_y() - 300)
	if liq > 0: _luz_liq()
	r.x = maxf(r.x, 16); _tecido()
	if r.esp_dano: machuca("espinho"); r.vy = minf(r.vy, -560)
	var cx := floori(r.x / 48); var cy := floori((r.y - 6) / 48)
	if f.em(cx, floori((r.y - 14) / 48)) == Fase.LAVA: if r.estrela == 0: cor = 0; morre("lava")
	if r.y > f.alt * 48 + 90: cor = 0; morre("buraco"); return
	for jt in f.jatos: if absf(jt.x - r.x) < 26 and r.y > jt.y - 168 and r.y - r.h < jt.y and Fase.jato(jt, q) == 2: machuca("jato")
	for jt in f.jatos: if not mudo and absf(jt.x - r.x) < 500 and (q + jt.f) % 180 == 125: som("fogo")
	_perigos()
	if not mudo: _tensao()
	_coleta(cx, cy); _inimigos(); _tiros(); _itens(); _chefe()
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
func _perigos() -> void:
	for i in range(marcas.size() - 1, -1, -1): marcas[i].t += 1; if marcas[i].t > 62: marcas.remove_at(i)
	for i in range(raios.size() - 1, -1, -1):
		var l: Dictionary = raios[i]; l.t += 1
		if l.t == 38: som("raio"); treme = 5
		if l.t > 38 and l.t < 60 and estado == "joga" and (r.x - l.x) * l.dir > 0 and r.y > l.y - 14 and r.y - r.h < l.y + 14: machuca("laser")
		if l.t > 66: raios.remove_at(i)
func _eventos() -> void:
	var ev := r.eventos; r.eventos = []
	for e in ev:
		match e[0]:
			"som": som(e[1])
			"poeira": if q % 3 == 0: poeira(e[1], e[2], 1)
			"pousa": combo = 0; amassa = 6 if e[1] > 380 else 0; if e[1] > 380: poeira(r.x, r.y, 3); som("pousa")
			"cabeca": bate(e[1], e[2], 0)
			"parede": if r.poder in ["blindado", "gigante"]: bate(e[1], e[2], 2)
			"fogo":
				if e[1] == "rickanjo":
					if liq != 0 or chefe == null: continue
					var al := Vector2(chefe.x, chefe.y - chefe.h * .5) - Vector2(r.x, r.y - 40); r.dir = 1 if al.x > 0 else -1; al = al.normalized() * 640; tiros.append({"k": "pena", "x": r.x + r.dir * 24, "y": r.y - 40, "vx": al.x, "vy": al.y, "g": 0.0, "t": 0, "v": 80, "meu": true}); som("pena"); continue
				var n := 0; var k: String = {"cabeludo": "fogo", "gelo": "bola_gelo", "eletrico": "bola_raio", "submarino": "bolha"}[e[1]]
				for t in tiros: if t.meu: n += 1
				var reto := k in ["bola_raio", "bolha"]
				if n < 3: tiros.append({"k": k, "x": r.x + r.dir * 22, "y": r.y - (40 if not r.molhado else 22), "vx": r.dir * ((430 if not reto else 520) + absf(r.vx) * .4), "vy": 0.0 if reto else 120.0, "g": 0.0 if reto else 1900.0, "t": 0, "v": 60 if reto else 110, "meu": true}); som({"fogo": "fogo", "bola_gelo": "gelo", "bola_raio": "raio", "bolha": "nada"}[k])
			"soco": _soco()
			"especial": _especial(e[1])
			"agua": efeito("fx_agua", r.x, r.y - 8, .9); som("agua"); faisca(r.x, r.y - 40, Color(.6, .9, 1), 10, 160)
			"sufoca": diz("Sem fôlego! Suba para respirar."); r.inv = 0; machuca("falta de ar")
			"volta": r.poder = r.antes; r.antes = ""; som("perde"); faisca(r.x, r.y - 40, Color(.7, .5, 1), 16)
			"salto2": faisca(r.x, r.y, Color(1, .95, .6), 8, 200); fx.append({"k": "anel", "x": r.x, "y": r.y, "vx": 0.0, "vy": 0.0, "t": 0, "d": 16, "r": 34, "c": Color(1, .95, .6)})
			"bundada":
				efeito("fx_terra", r.x, r.y + 3, 1.25); treme = 8; amassa = 6; som("impacto"); poeira(r.x - 16, r.y, 4); poeira(r.x + 16, r.y, 4); fx.append({"k": "anel", "x": r.x, "y": r.y, "vx": 0.0, "vy": 0.0, "t": 0, "d": 18, "r": 70, "c": Color(1, .9, .6)})
				var by := floori((r.y + 6) / 48); for bx in ([floori((r.x - 10) / 48), floori((r.x + 10) / 48)] if floori((r.x - 10) / 48) != floori((r.x + 10) / 48) else [floori(r.x / 48)]): bate(bx, by, 1)
				for i in inim: if i.morre == 0 and absf(i.x - r.x) < 80 + i.w * .5 and absf(i.y - r.y) < 40: i.leva(self, "pisao" if i.pisa else "capa", 1)
			"impacto": treme = 10; som("impacto"); for i in inim: if absf(i.x - r.x) < 150 and absf(i.y - r.y) < 110: i.leva(self, "capa", 2)

## forca 0 = cabeçada, 2 = quebra pedra
func bate(x: int, y: int, forca: int) -> void:
	var c := f.em(x, y); var px := x * 48 + 24; var py := y * 48 + 24
	if c < Fase.TIJOLO or c > Fase.PEDRA: return
	if c == Fase.TIJOLO and (r.poder != "" and r.poder != "mini" or forca >= 1) or c == Fase.PEDRA and forca == 2: f.poe(x, y, 0); caco(px, py, Color(.72, .45, .27) if c == Fase.TIJOLO else Color(.6, .62, .68)); som("quebra")
	elif c == Fase.CAIXA: f.poe(x, y, Fase.USADA); moeda(px, py - 40); batidas[y * f.larg + x] = 10
	elif c == Fase.CAIXA_P:
		f.poe(x, y, Fase.USADA); batidas[y * f.larg + x] = 10; var l: PackedStringArray = f.info.get("poder", "cabeludo").split(","); var k: String = l[(x * 5 + y) % l.size()] 
		if r.poder == "" and cor < 2: k = "coracao" if npoder % 2 == 0 else k
		npoder += 1; item(k, px, y * 48); som("item")
	else: batidas[y * f.larg + x] = 10; som("bloco")
	for i in inim: if absf(i.x - px) < 34 and absf(i.y - y * 48) < 8: i.leva(self, "soco")
## soco: quebra na frente; com BAIXO, embaixo; com CIMA, em cima
func _soco() -> void:
	som("bica"); var hb := r.habil(); var x0 := floori(r.x / 48); var y0 := floori((r.y - 8) / 48); var cel := []
	if ctl.b: cel = [[x0, y0 + 1], [x0, y0 + 2]] if r.poder != "gigante" else [[x0, y0 + 1]]
	elif ctl.u: cel = [[x0, floori((r.y - r.h - 10) / 48)], [x0, floori((r.y - r.h - 50) / 48)]]
	else: for k in [1, 2]: for m in (3 if r.poder == "gigante" else 2): cel.append([floori((r.x + r.dir * (r.w * .5 + 24 * k)) / 48), y0 - m])
	for c in cel:
		if f.em(c[0], c[1]) in [Fase.TIJOLO, Fase.CAIXA, Fase.CAIXA_P, Fase.PEDRA]: bate(c[0], c[1], 2)
		else: for h in hb: reage(c[0], c[1], h)
func reage(x: int, y: int, hab: String) -> bool:
	var c := f.em(x, y); var ab := f.reage(x, y, hab)
	if ab.is_empty(): return false
	var cr: Color = {Fase.GELO: Color(.7, .93, 1), Fase.MATO: Color(1, .55, .15), Fase.PORTA: Color(1, .9, .3), Fase.TERMINAL: Color(1, .9, .3)}.get(c, Color(.62, .45, .32)); som({Fase.GELO: "gelo", Fase.MATO: "fogo", Fase.PORTA: "raio", Fase.TERMINAL: "raio"}.get(c, "quebra")); treme = 5
	for p in ab: caco(p.x * 48 + 24, p.y * 48 + 24, cr); faisca(p.x * 48 + 24, p.y * 48 + 24, cr, 5)
	abertos += 1; return true
func moeda(x: float, y: float) -> void:
	moedas_f += 1; Dados.jog.moedas += 1; som("moeda", 1.0 + (moedas_f % 6) * .04); if not mudo: fx.append({"k": "moeda", "x": x, "y": y, "vx": 0.0, "vy": -170.0, "t": 0, "d": 24, "r": 1, "c": Color.WHITE})
	if Dados.jog.moedas >= 100: Dados.jog.moedas -= 100; Dados.jog.vidas = mini(99, Dados.jog.vidas + 1); som("vida"); ganhou = 130; faisca(r.x, r.y - 50, Color(1, .85, .3), 30, 340); diz(["O chat mandou uma ROSA! +1 vida", "O chat mandou um LEÃO! +1 vida", "O chat mandou um CHAPÉU! +1 vida", "100 moedas de live! +1 vida"][rng.randi() % 4])
func congela(x: float, y: float) -> void:
	if gelos.size() > 5: f.plats.erase(gelos.pop_front())
	var p := {"x0": x, "y0": y, "x": x, "y": y, "vx": 0.0, "vy": 0.0, "w": 104.0, "k": "I", "cai": 1, "fase": 0.0}; f.plats.append(p); gelos.append(p); som("gelo")
func _reserva() -> void:
	var k: String = Dados.jog.get("reserva", "")
	if k == "": som("bloco"); return
	Dados.jog.reserva = r.poder if r.poder != "gigante" else ""; veste(k, false)
const NOMES := {"cabeludo": ["Ricky Cabeludo", "Ação lança bolas de fogo que quicam"], "capa": ["Ricky Capa", "Corra, pule e segure para voar"], "eletrico": ["Ricky Elétrico", "Ação dispara um raio que atravessa tudo"], "gelo": ["Ricky Gelo", "Ação congela inimigos, água e lava"], "blindado": ["Ricky de Pedra", "Ação dá um soco que quebra rocha"], "ninja": ["Ricky Ninja", "Pule de novo no ar; ação corta"], "submarino": ["Ricky Submarino", "Nade para qualquer lado e vença a correnteza"], "mineiro": ["Ricky Mineiro", "Ação escava; com baixo, cava o chão"], "mini": ["Ricky Mini", "Passe pelas frestas"], "gigante": ["Ricky Gigante", "Derrube tudo por 15 segundos"], "nuvem": ["Ricky Nuvem", "Pule de novo e segure para planar"]}
func veste(k: String, guarda := true) -> void:
	if guarda and r.poder != "" and r.poder != "gigante" and r.poder != k: Dados.jog.reserva = r.poder
	var novo: bool = not Dados.jog.desbloq.has(k); Dados.jog.desbloq[k] = true
	if k == "gigante": r.antes = r.poder if r.poder != "gigante" else r.antes; r.forma_t = 900
	else: r.forma_t = 0
	if r.poder != k: transf = 34
	r.poder = k; r.racha = false; r.voo = 0; som("poder"); efeito("fx_luz", r.x, r.y - 38, 1.4); faisca(r.x, r.y - 34, COR_F.get(k, Color(1, .9, .4)), 26, 320); fx.append({"k": "anel", "x": r.x, "y": r.y - 34, "vx": 0.0, "vy": 0.0, "t": 0, "d": 26, "r": 70, "c": COR_F.get(k, Color(1, .9, .4))}); diz(("Nova forma! " if novo else "") + NOMES[k][0] + ": " + NOMES[k][1] + ".")
const COR_F := {"rickanjo": Color(1, .88, .45), "cabeludo": Color(1, .5, .1), "capa": Color(1, .2, .25), "eletrico": Color(1, .9, .2), "gelo": Color(.5, .85, 1), "blindado": Color(.65, .65, .72), "ninja": Color(.75, .35, 1), "submarino": Color(.2, .9, .85), "mineiro": Color(1, .7, .15), "mini": Color(.4, .95, .4), "gigante": Color(.7, .4, 1), "nuvem": Color(.95, .97, 1)}
const ITEM := {"cabeludo": "tonico", "capa": "capa_item", "eletrico": "raio_item", "gelo": "floco", "blindado": "armadura", "ninja": "bandana", "submarino": "barbatana", "mineiro": "picareta", "mini": "frasco_mini", "gigante": "halter", "nuvem": "nuvem_item"}
func diz(s: String) -> void: aviso = s; aviso_t = 200
func _coleta(cx: int, cy: int) -> void:
	for dy in [0, -1]:
		var k: int = (cy + dy) * f.larg + cx
		if f.moedas.has(k): f.moedas.erase(k); moeda(cx * 48 + 24, (cy + dy) * 48 + 10)
	for j in f.joias:
		if not (pego >> j.n) & 1 and absf(r.x - j.x) < 32 and absf(r.y - 30 - j.y) < 46: pego |= 1 << j.n; som("joia"); faisca(j.x, j.y, Color(.7, .5, 1), 14)
	for i in f.bandeiras.size():
		var b: Vector2 = f.bandeiras[i]
		if i > marco and absf(r.x - b.x) < 40 and absf(r.y - b.y) < 200: marco = i; volta = b; som("bandeira"); cor = maxi(cor, 2); faisca(b.x, b.y - 80, Color(1, .3, .3), 14); diz("Ponto de retorno!"); guarda()
	for m in f.molas:
		if m.t > 0: m.t -= 1
		if r.vy >= 0 and absf(r.x - m.x) < 34 and r.y > m.y - 34 and r.y < m.y + 12 and m.t < 8: r.y = m.y - 36; r.vy = -1330; r.chao = false; r.voo = 0; r.plat = null; m.t = 16; som("mola")
	for p in f.peds:
		if p.t > 0: p.t -= 1
		elif absf(r.x - p.x) < 34 and absf(r.y - p.y) < 70 and r.poder != p.k: p.t = 200; veste(p.k)
	if r.chao and f.em(cx, cy) == Fase.PRESSAO and f.requer[Fase.PRESSAO].any(func(h): return r.habil().has(h)):
		f.poe(cx, cy, 0); som("porta"); treme = 8; abertos += 1
		for k in f.t.size(): if f.t[k] == Fase.PORTAO and absi(k % f.larg - cx) < 26: f.t[k] = 0; caco(k % f.larg * 48 + 24, k / f.larg * 48 + 24, Color(.6, .65, .75))
	if r.poder == "gigante" and absf(r.vx) > 60: for k in 3: reage(floori((r.x + r.dir * 34) / 48), cy - k, "gigante"); bate(floori((r.x + r.dir * 34) / 48), cy - k, 0)
	for i in range(gelos.size() - 1, -1, -1):
		var gl: Dictionary = gelos[i]; gl.cai += 1; if gl.cai > 420: f.plats.erase(gl); gelos.remove_at(i); faisca(gl.x, gl.y, Color(.8, .95, 1), 8)
	if trocar: trocar = false; _reserva()
	if not com_chave and absf(r.x - f.chave.x) < 34 and absf(r.y - 30 - f.chave.y) < 50: com_chave = true; som("segredo"); diz("Você achou a chave do portal secreto!")
	if absf(r.x - f.segredo.x) < 30 and absf(r.y - f.segredo.y) < 40:
		if com_chave: vence(true)
		elif aviso_t == 0: diz("O portal secreto precisa de uma chave.")
	if chefe == null and not f.info.has("chefe") and absf(r.x - f.saida.x) < 26 and absf(r.y - f.saida.y) < 260: vence(false)
var puxao := 0.0
func _inimigos() -> void:
	puxao = 0.0
	while not fila.is_empty() and fila[0].x < r.x + 760: inim.append(fila.pop_front())
	if not novos.is_empty(): inim.append_array(novos); novos.clear()
	for i in range(inim.size() - 1, -1, -1):
		var e: Inimigo = inim[i]
		if absf(e.x - r.x) > 1100: if e.x < r.x: inim.remove_at(i)
		if absf(e.x - r.x) > 1100: continue
		if e.gelo > 0:
			e.gelo -= 1; var tp := e.y - e.h - 4
			if e.gelo == 0: faisca(e.x, e.y - 20, Color(.8, .95, 1), 8)
			if (r.giro > 0 or r.soco > 6) and absf(e.x - r.x) < 60 + e.w * .5 and absf(e.y - r.y) < 60: e.gelo = 0; e.leva(self, "soco", 3)
			if estado == "joga" and r.vy >= 0 and absf(e.x - r.x) < e.w * .5 + 16 and r.y > tp and r.y < tp + 26: r.y = tp; r._pousa(false); r.vy = 0; r.coiote = 6
			continue
		e.passo(self)
		if e.some: inim.remove_at(i); continue
		if e.morre > 0 or estado != "joga": continue
		if r.giro > 0 and absf(e.x - r.x) < 62 + e.w * .4 and absf((e.y - e.h * .5) - (r.y - 32)) < 48 + e.h * .3: e.leva(self, "capa", 2); continue
		if r.soco > 6 and (e.x - r.x) * r.dir > -8 and absf(e.x - r.x) < 60 + e.w * .5 and absf(e.y - r.y) < 54: e.leva(self, "soco", 3); continue
		if absf(e.x - r.x) < (e.w + r.w) * .5 - 4 and r.y > e.y - e.h and r.y - r.h < e.y - 3:
			if r.estrela > 0 or r.poder == "gigante" and e.fere or r.desliza and absf(r.vx) > 200: e.leva(self, "capa", 3)
			elif r.vy > 40 and r.y < e.y - e.h * .35 + r.vy / 60 and (e.pisa or not e.fere):
				if e.pisa and e.leva(self, "pisao"): combo += 1; faisca(e.x, e.y - e.h, Color(1, 1, .7), 6); if combo == 8: Dados.jog.vidas += 1; som("vida")
				if r.bunda > 0: r.vy = 0; continue
				if e.pisa: r.vy = (-900 if ctl.p else -520) if not e.fam in ["sapo", "balao"] else (-1330.0 if e.fam == "sapo" else (-1120.0 if ctl.p else -900.0)); r.voo = 0; r.y = minf(r.y, e.y - e.h); r.coiote = 0; r.pulos = 0
			elif r.bunda > 0 and r.vy > 0 and e.fam in ["moderador", "ourico", "arbusto", "cacto", "pingente"]: e.leva(self, "capa", 2); r.vy = -420; r.bunda = 0; r.inv = maxi(r.inv, 24)
			elif e.fere and e.inv == 0:
				if e.fam == "corvo":
					if e.est == 1: e._est(2); Dados.jog.moedas = maxi(0, Dados.jog.moedas - 10); som("perde"); diz("O corvo roubou 10 moedas!")
				elif e.fam == "maoleve":
					if e.est == 0 and r.inv == 0: e._est(1); e.roubo = mini(10, Dados.jog.moedas); Dados.jog.moedas -= e.roubo; e.inv = 24; som("perde"); diz("Mão-Leve roubou %d moedas! Pegue ele!" % e.roubo if e.roubo > 0 else "Mão-Leve não achou nada no seu bolso!")
				else: machuca(e.fam)
func _tiros() -> void:
	for i in range(tiros.size() - 1, -1, -1):
		if i >= tiros.size(): continue
		var t: Dictionary = tiros[i]; t.t += 1; _guia(t); t.vy += t.g / 60.0; t.x += t.vx / 60.0; t.y += t.vy / 60.0; var fim: bool = t.t > t.v or t.y > f.alt * 48 + 60
		if t.meu:
			var ch: bool = f.duro_em(t.x, t.y + 9) or f.em(floori(t.x / 48), floori((t.y + 9) / 48)) == Fase.PLAT and t.vy > 0; var rp := f.rampa(t.x, t.y + 9)
			if t.k == "pena": ch = false; rp = INF
			if rp < INF and t.y + 9 >= rp: t.y = rp - 10; t.vy = -430.0
			elif ch and t.vy > 0: t.y = floorf((t.y + 9) / 48) * 48 - 10; t.vy = -430.0
			var hb: String = {"fogo": "fogo", "bola_gelo": "gelo", "bola_raio": "eletrico"}.get(t.k, "")
			if hb != "":
				for o in [Vector2(12, 0), Vector2(0, 14)]: if reage(floori((t.x + signf(t.vx) * o.x) / 48), floori((t.y + o.y) / 48), hb) if not f.em(floori((t.x + signf(t.vx) * o.x) / 48), floori((t.y + o.y) / 48)) in [Fase.AGUA, Fase.LAVA] else false: fim = true
			var liq := f.em(floori(t.x / 48), floori((t.y + 6) / 48))
			if liq in [Fase.LAVA, Fase.AGUA] and not r.molhado and t.k != "bolha" and t.k != "bola_raio":
				if f.requer[liq].has(hb): congela((floorf(t.x / 48) + .5) * 48, floorf((t.y + 6) / 48) * 48 + 8)
				fim = true
			if f.duro_em(t.x + signf(t.vx) * 10, t.y): fim = true
			for e in inim:
				if e.morre > 0 or absf(e.x - t.x) > e.w * .5 + 12 or t.y < e.y - e.h - 12 or t.y > e.y + 10 or e.alfa < .3: continue
				if e.fam == "chama" and t.k in ["bola_gelo", "bolha"]: e.leva(self, "gelo"); efeito("fx_agua", e.x, e.y, .8); fim = true; break
				if t.k == "bola_gelo" and e.gelo == 0 and e.fogo_ok(): e.gelo = 300; som("gelo")
				elif e.gelo == 0 or t.k == "fogo": e.gelo = 0; e.leva(self, "fogo" if t.k != "bola_raio" else "raio")
				if t.k != "bola_raio": fim = true; break
			if chefe and chefe.morre == 0 and absf(chefe.x - t.x) < chefe.w * .5 + 8 and t.y > chefe.y - chefe.h and t.y < chefe.y + 8: chefe.leva(self, "fogo"); fim = true
			if fim: _fim_tiro(t)
		else:
			var hh := 34 if t.k == "onda" else 22
			if t.k == "onda":
				if f.chao(t.x, t.y - 10, 2) == INF or f.duro_em(t.x, t.y - 20):
					fim = true
			elif t.k in ["bomba"]:
				if f.duro_em(t.x, t.y):
					explode(t.x, t.y, 52)
					fim = true
			elif t.has("boom"):
				if f.duro_em(t.x, t.y) or t.t >= t.v: fim = true; som("impacto"); faisca(t.x, t.y, Color(1, .85, .2), 16, 300); for z in 6: tiro("semente", t.x, t.y - 14, cos(z * TAU / 6 + .5) * 215, sin(z * TAU / 6 + .5) * 215, 0, 70)
			elif t.has("quica") or t.has("volta") or t.has("guia"): pass
			elif t.g > 0 and t.t > 12 and f.duro_em(t.x, t.y): fim = true
			elif t.t > 6 and f.duro_em(t.x, t.y) and t.k != "lamina": fim = true
			if estado == "joga" and absf(t.x - r.x) < 24 and t.y > r.y - r.h - 2 and t.y - hh < r.y - 4:
				if r.giro > 0 or r.soco > 6: fim = true; som("bloco")
				else: machuca("tiro " + t.k); if t.k != "onda" and t.k != "grito": fim = true
			if fim: _fim_tiro(t); faisca(t.x, t.y - 8, Color(.9, .9, 1), 4)
		if fim and i < tiros.size(): tiros.remove_at(i)
## projéteis especiais: bumerangue, teleguiado e o que quica
func _guia(t: Dictionary) -> void:
	if t.has("volta"): t.vx -= t.volta * signf(t.vx if t.t < 5 else t.get("s0", t.vx)); t.s0 = t.get("s0", signf(t.vx))
	if t.has("guia") and t.t < 90:
		var d := Vector2(r.x - t.x, r.y - 36 - t.y).normalized() * 175.0; t.vx = move_toward(t.vx, d.x, t.guia); t.vy = move_toward(t.vy, d.y, t.guia)
	if t.has("quica"):
		if t.vy > 0 and f.duro_em(t.x, t.y + 6): t.vy = -430.0; t.y -= 6; som("bloco")
		if lutando and (t.x < arena.x + 20 and t.vx < 0 or t.x > arena.y - 20 and t.vx > 0): t.vx = -t.vx
func _itens() -> void:
	for i in range(itens.size() - 1, -1, -1):
		var t: Dictionary = itens[i]; t.t += 1
		if t.t < 40: t.y = maxf(t.y + t.vy / 60, t.y0 - 6); t.vy += 0 
		if t.t > 14 and absf(t.x - r.x) < 38 and t.y > r.y - r.h - 26 and t.y - 40 < r.y:
			itens.remove_at(i); pega(t.k)
func pega(k: String) -> void:
	if NOMES.has(k): veste(k); return
	som("poder"); faisca(r.x, r.y - 34, Color(1, .9, .4), 20, 280)
	match k:
		"estrela": r.estrela = 600; diz("Ricky Dourado! Invencível por 10 segundos.")
		"coracao": cor = mini(cor + 1, 3); som("cura")
		"vida": Dados.jog.vidas += 1; som("vida")
func _chefe() -> void:
	if not f.info.has("chefe"): return
	if chefe == null:
		if r.x > arena.x + 150: chefe = Chefe.novo(f.info.chefe, arena.y - 190, arena_y(), f.info.tipo == "forte"); lutando = true; if not mudo and not filme and not chefe.mini: cena.emit("pre_" + f.info.chefe)
		if chefe and chefe.t == 0 and not mudo: Som.musica("chefe_" + f.info.chefe if ResourceLoader.exists("res://som/m_chefe_%s.ogg" % f.info.chefe) else "chefe")
		return
	chefe.passo(self); var e := chefe
	if e.morre > (110 if e.id == "rainha" else 150):
		if e.id == "rainha": e.morre = -1; _virada()
		else: vence(false)
		return
	if e.golpe == "vencida": return
	if e.morre > 0: return
	if (e.golpe == "muda" and e.et == 60 or e.id in ["rainha", "rainhaf"] and e.t % 1500 == 0) and cor < 3: item("coracao", (arena.x + arena.y) * .5, arena_y() - 260)
	if r.giro > 0 and absf(e.x - r.x) < 60 + e.w * .5 and absf(e.y - r.y) < 90: e.leva(self, "capa")
	elif r.soco > 6 and absf(e.x - r.x) < 56 + e.w * .5 and absf(e.y - r.y) < 90: e.leva(self, "soco")
	elif absf(e.x - r.x) < (e.w + r.w) * .5 - 8 and r.y > e.y - e.h and r.y - r.h < e.y - 4 and e.alfa > .7:
		if r.vy > 0 and r.y < e.y - e.h * .45 + r.vy / 60: e.leva(self, "pisao"); r.vy = -900 if ctl.p else -700; r.vx = (-1 if r.x < e.x else 1) * 260.0; r.voo = 0; r.y = e.y - e.h
		elif e.inv == 0 and e.fere: machuca("chefe " + e.golpe)
func arena_y() -> float: return f.chao(arena.x + 60, 96, f.alt)
# ------------------------------------------------ desenho
func _tecido() -> void:
	return
	var o := Vector2(r.x - r.dir * 9, r.y - r.h * .62); var vento := Vector2(-r.vx * .020 - r.dir * .25 + sin(q * .13) * .35, .55 - r.vy * .006 + sin(q * .21) * .15)
	if r.voo >= Ricky.Voo.PLANANDO: o = Vector2(r.x + r.dir * 16, r.y - 34 - clampf(-r.vy * .02, -8, 8))
	if r.voo > 0: vento = Vector2(-r.dir * 2.6, -.25 + sin(q * .35) * .5)
	if r.giro > 0: vento = Vector2(cos(r.giro * .9) * 5, 0)
	capa[0][0] = o
	for i in range(1, capa.size()): var p: Array = capa[i]; var n: Vector2 = p[0] + (p[0] - p[1]) * .82 + vento; p[1] = p[0]; p[0] = n
	for k in 3: for i in range(1, capa.size()): var a: Vector2 = capa[i - 1][0]; var d: Vector2 = capa[i][0] - a; if d.length() > (7.6 if r.voo < 2 else 11.0): capa[i][0] = a + d.normalized() * (7.6 if r.voo < 2 else 11.0)
	if capa[6][0].distance_to(o) > 120: for p in capa: p[0] = o; p[1] = o
func _des_capa() -> void:
	var e := PackedVector2Array(); var dd := PackedVector2Array()
	for i in capa.size():
		var a: Vector2 = capa[maxi(0, i - 1)][0]; var b: Vector2 = capa[mini(6, i + 1)][0]; var n := (b - a).normalized().orthogonal(); if n == Vector2.ZERO: n = Vector2(1, 0)
		var l = (6.0 + i * 2.0 if r.voo < 2 else 9.0 + i * 2.6) + sin(q * .25 + i) * 1.2; e.append(capa[i][0] + n * l); dd.append(capa[i][0] - n * l)
	for i in 6:
		var p := PackedVector2Array([e[i], e[i + 1], dd[i + 1], dd[i]]); var c := Color(.88, .13, .2).darkened(.1 + .07 * (i % 2) + i * .02)
		draw_line(e[i], e[i + 1], Color(.1, .03, .06), 7); draw_line(dd[i], dd[i + 1], Color(.1, .03, .06), 7); if i == 5: draw_line(e[6], dd[6], Color(.1, .03, .06), 7)
		draw_primitive(PackedVector2Array([p[0], p[1], p[2]]), PackedColorArray([c, c, c.darkened(.25)]), PackedVector2Array()); draw_primitive(PackedVector2Array([p[0], p[2], p[3]]), PackedColorArray([c, c.darkened(.25), c.darkened(.2)]), PackedVector2Array())
func _draw() -> void:
	if f == null: return
	fr = 1.0 if pausado else clampf(Engine.get_physics_interpolation_fraction(), 0, 1); _suave(true); _cena(); _suave(false)
func _cena() -> void:
	var esc := maxf(.5, get_viewport().get_final_transform().get_scale().x * get_viewport().get_screen_transform().get_scale().x) if is_inside_tree() else 1.0; var cs: Vector2 = cam_a.lerp(cam, fr) if cam_a.distance_squared_to(cam) < 40000 else cam
	var o: Vector2 = (cs * esc).round() / esc + (Vector2(rng.randf_range(-3, 3), rng.randf_range(-3, 3)) if treme > 0 and Dados.aj.tremor else Vector2.ZERO); position = -o
	var ce: Array = Dados.ceus[tema]; var c1 := Color(ce[0]); var c2 := Color(ce[1]); var R := Rect2(o - Vector2(8, 8), tela + Vector2(16, 16))
	draw_polygon(PackedVector2Array([R.position, R.position + Vector2(R.size.x, 0), R.end, R.position + Vector2(0, R.size.y)]), PackedColorArray([c1, c1, c2, c2]))
	palco.fundo(o)
	_terreno(o)
	for i in f.bandeiras.size(): var b: Vector2 = f.bandeiras[i]; Dados.sp(self, "bandeira", 0, b.x, b.y, 1, 1, Color.WHITE if i <= marco else Color(.55, .6, .75), sin(q * .05) * .03 if i <= marco else 0.0)
	if f.segredo.x < 1e8: _portal()
	if f.saida.x < 1e8 and not f.info.has("chefe"): _saida()
	if not com_chave and f.chave.x < 1e8: Dados.ic(self, "chave", f.chave + Vector2(0, sin(q * .07) * 5), 34)
	for m in f.molas: Dados.sp(self, "mola", 0, m.x, m.y, 1, .62, Color.WHITE, 0, .55 if m.t > 11 else 1.12 if m.t > 0 else 1.0)
	for p in f.plats: if p.x > o.x - 100 and p.x < o.x + tela.x + 100: Dados.sp(self, "plataforma", 0, p.x + (rng.randf_range(-1.5, 1.5) if p.cai > 0 and p.cai < 34 else 0.0), p.y + 17, 1, 1.0, Color(1, .75, .7) if p.k == "Q" else (Color(.6, .95, 1.25) if p.k == "I" else Color.WHITE))
	for p in f.peds:
		Dados.sp(self, "pedestal", 0, p.x, p.y + 1)
		if p.t == 0: draw_circle(Vector2(p.x, p.y - 44), 26 + sin(q * .1) * 3, Color(COR_F[p.k], .28)); Dados.sp(self, ITEM[p.k], (q / 8) % 4, p.x, p.y - 24 + sin(q * .08) * 3, 1, .8 if p.k != "nuvem" else .5)
	for j in f.joias: if not (pego >> j.n) & 1: Dados.ic(self, ["gema_v", "gema_a", "gema_l"][j.n], Vector2(j.x, j.y + sin(q * .06 + j.n) * 4), 34)
	for t in itens: Dados.sp(self, ITEM.get(t.k, t.k), (q / 8) % 4, t.x, t.y - 2 + sin(q * .1) * 2, 1, .85 if t.k != "nuvem" else .55)
	_avisos(o)
	for e in inim: if e.morre == 0 and e.alfa > .4: _sombra(e.x, e.y, e.w)
	if chefe and chefe.morre == 0: _sombra(chefe.x, chefe.y, chefe.w * chefe.alfa)
	if estado != "morto": _sombra(r.x, r.y, 46.0 if r.poder != "gigante" else 74.0)
	for e in inim: _des_inimigo(e)
	if chefe: _des_chefe()
	_des_ricky()
	for t in tiros: _des_tiro(t)
	for c in capins: palco.capim(c[0], c[1])
	_agua(o)
	for p in fx:
		var a: float = 1.0 - float(p.t) / p.d
		if p.k == "po" and p.c.r > .8 and p.c.g > .8 and p.c.b > .75: Dados.sp(self, "fumaca", 0, p.x, p.y + 6, 1, 1.0 if a > .5 else .667, Color(1, 1, 1, minf(1, a * 1.6)))
		elif p.k == "po": var l := ceilf(p.r * (.4 + a * .6)) * 1.5; draw_rect(Rect2(p.x - l, p.y - l, l * 2, l * 2), Color(p.c, p.c.a * (1.0 if a > .3 else .5)))
		elif p.k == "caco": var v := Vector2(p.x, p.y) - Vector2(p.r, p.r); draw_rect(Rect2(v - Vector2(2, 2), Vector2(p.r * 2 + 4, p.r * 2 + 4)), Color(.07, .04, .08)); draw_rect(Rect2(v, Vector2(p.r * 2, p.r * 2)), p.c); draw_rect(Rect2(v, Vector2(p.r * 2, 3)), p.c.lightened(.35))
		elif p.k == "moeda": Dados.ic(self, "moeda", Vector2(p.x, p.y), 26, Color(1, 1, 1, minf(1, a * 2)))
		elif p.k == "anel": draw_arc(Vector2(p.x, p.y), p.r * (1.1 - a), 0, TAU, 32, Color(p.c, a), 7)
		elif p.k == "ef": Dados.sp(self, p.n, mini(5, p.t * 6 / int(p.d)), p.x, p.y, p.dr, p.e)
		elif p.k == "bum": draw_circle(Vector2(p.x, p.y), p.r * (1.1 - a * .5), Color(1, .6, .2, a * .7)); draw_circle(Vector2(p.x, p.y), p.r * (.8 - a * .4), Color(1, .95, .6, a))
## jatos, marcas no chão, raios e vento
func _avisos(o: Vector2) -> void:
	var cj: Color = {"gelo": Color(.6, .9, 1), "ceu": Color(.95, 1, 1), "metal": Color(.9, .9, .95), "cristal": Color(.9, .5, 1), "sombra": Color(.6, 1, .5), "colinas": Color(.6, .85, 1), "floresta": Color(.6, .85, 1), "deserto": Color(1, .85, .5), "final": Color(1, .5, .7)}.get(tema, Color(1, .55, .15))
	for jt in f.jatos:
		if absf(jt.x - o.x - tela.x * .5) > tela.x * .6: continue
		var e := Fase.jato(jt, q); draw_rect(Rect2(jt.x - 20, jt.y - 9, 40, 10), Color(.10, .07, .14)); draw_rect(Rect2(jt.x - 16, jt.y - 9, 32, 3), cj.darkened(.2))
		if e == 1: for i in 4: var yy := fposmod(q * 1.6 + i * 9, 30); draw_rect(Rect2(jt.x - 9 + i * 5, jt.y - 12 - yy, 3, 3), Color(cj, 1 - yy / 30))
		if e == 2:
			brilha.append([Vector2(jt.x, jt.y - 70), cj, 170.0, .7])
			for i in 28: var u := fposmod(q * 5.2 + i * 6.1, 168); var l := (13.0 - u * .035) * (1.0 + .3 * sin(i * 2.4)); draw_rect(Rect2(floorf((jt.x + sin(i * 1.7 + q * .3) * 6 - l) / 1.5) * 1.5, floorf((jt.y - 8 - u) / 1.5) * 1.5, l * 2, 9), Color(cj.lerp(Color.WHITE, clampf(1.0 - u / 110, 0, .8)), 1.0 - u / 200))
	for m in marcas:
		var k: float = m.t / 62.0; var c := Color(1, .25, .3, .25 + .3 * absf(sin(m.t * .3))); draw_set_transform(Vector2(m.x, m.y - 2), 0, Vector2(1, .28)); draw_circle(Vector2.ZERO, 12 + 18 * k, c); draw_set_transform(Vector2.ZERO)
		draw_polygon(PackedVector2Array([Vector2(m.x - 16, m.y - 420), Vector2(m.x + 16, m.y - 420), Vector2(m.x + 16, m.y), Vector2(m.x - 16, m.y)]), PackedColorArray([Color(1, .4, .4, 0), Color(1, .4, .4, 0), c, c]))
	for l in raios:
		var x2: float = arena.y if l.dir > 0 else arena.x; var a := minf(l.x + l.dir * 30, x2); var b := maxf(l.x + l.dir * 30, x2)
		if l.t < 38: draw_rect(Rect2(a, l.y - 1.5, b - a, 3), Color(1, .3, .3, .35 + .4 * absf(sin(l.t * .5))))
		else: var h := 15.0 * clampf((66 - l.t) / 12.0, 0, 1); draw_rect(Rect2(a, l.y - h, b - a, h * 2), chefe.cor_luz if chefe else Color(1, .4, .4)); draw_rect(Rect2(a, l.y - h * .5, b - a, h), Color(1, .95, .95)); brilha.append([Vector2((a + b) * .5, l.y), Color(1, .4, .4), 300.0, .7])
	var sp := sopro()
	if absf(sp) > .5: for i in 26: var y := fposmod(i * 71.0 + q * .4, tela.y); var x := fposmod(i * 163.0 + q * signf(sp) * (9 + i % 4 * 2), tela.x + 120) - 60; draw_rect(Rect2(o + Vector2(x, y), Vector2(30 + i % 3 * 16, 1.5)), Color(1, 1, 1, .32))
## sombra oval no chão, menor e mais clara quanto mais alto está o corpo
func _sombra(x: float, y: float, w: float) -> void:
	var c := f.chao(x, y - 10, 8)
	if c == INF: return
	var k := clampf(1.0 - (c - y) / 300.0, .25, 1); draw_set_transform(Vector2(x, c - 1), 0, Vector2(w * .62 * k / 20, .27 * k)); draw_circle(Vector2.ZERO, 20, Color(.03, .01, .10, .36 * k)); draw_set_transform(Vector2.ZERO)
func _agua(o: Vector2) -> void:
	if not f.info.has("agua"): return
	var x0 := maxi(0, floori(o.x / 48)); var x1 := mini(f.larg - 1, floori((o.x + tela.x) / 48) + 1)
	for x in range(x0, x1 + 1):
		var ini := -1
		for y in f.alt + 1:
			var a := y < f.alt and f.em(x, y) in [Fase.AGUA, Fase.CORRENTE]
			if a and f.em(x, y) == Fase.CORRENTE: var s := fposmod(-q * 4.0 + x * 13 + y * 31, 48); draw_line(Vector2(x * 48 + s, y * 48 + 24), Vector2(x * 48 + s - 26, y * 48 + 24), Color(1, 1, 1, .6), 3)
			if a and ini < 0: ini = y
			elif not a and ini >= 0:
				var top := f.em(x, ini - 1) == 0; var s := sin(q * .05 + x * .9) * 3 if top else 0.0; draw_rect(Rect2(x * 48, ini * 48 + (10 + s if top else 0.0), 48, (y - ini) * 48 - (10 + s if top else 0.0)), Color(.12, .5, .9, .42)); if top: draw_rect(Rect2(x * 48, ini * 48 + 6 + s, 48, 6), Color(.8, .97, 1, .75))
				ini = -1
func _saida() -> void:
	var s := f.saida; draw_circle(s + Vector2(0, -70), 60 + sin(q * .06) * 4, Color(1, .95, .5, .18)); Dados.sp(self, "cristal_save", 0, s.x, s.y, 1, 1.15); Dados.ic(self, "estrela", s + Vector2(0, -118 + sin(q * .05) * 6), 40)
func _terreno(o: Vector2) -> void:
	var x0 := maxi(0, floori(o.x / 48) - 1); var x1 := mini(f.larg - 1, floori((o.x + tela.x) / 48) + 1); var y0 := maxi(0, floori(o.y / 48) - 1); var y1 := mini(f.alt - 1, floori((o.y + tela.y) / 48) + 1)
	var esc := Color(.07, .04, .08); var obj := []; var bord := []; var lados := []; brilha.clear(); capins.clear(); palco.enfeites(o)
	for y in range(y0, y1 + 1):
		for x in range(x0, x1 + 1):
			var c := f.em(x, y); var p := Vector2(x * 48, y * 48)
			if c == 0: continue
			if c == Fase.SOLIDO:
				var ac := f.em(x, y - 1); var topo := ac != Fase.SOLIDO and ac != Fase.RAMPA_D and ac != Fase.RAMPA_E and y > 0; var fu := _fundura(x, y)
				if topo: palco.chao(x, y, p, Color.WHITE); capins.append([x, p])
				else: palco.corpo(x, y, p, fu)
				if f.em(x - 1, y) != Fase.SOLIDO and f.em(x - 1, y) != Fase.RAMPA_D and x > 0: lados.append([true, topo, y, p, fu])
				if f.em(x + 1, y) != Fase.SOLIDO and f.em(x + 1, y) != Fase.RAMPA_E and x < f.larg - 1: lados.append([false, topo, y, p, fu])
				if y < f.alt - 1 and f.em(x, y + 1) != Fase.SOLIDO: bord.append(Rect2(p + Vector2(0, 45), Vector2(48, 3)))
			elif c == Fase.RAMPA_D or c == Fase.RAMPA_E: palco.rampa(p, 48.0 if c == Fase.RAMPA_D else 0.0, 0.0 if c == Fase.RAMPA_D else 48.0, x, y)
			else: obj.append([c, x, y, p])
	for l in lados: palco.lado(l[0], l[1], l[2], l[3], l[4])
	for b in bord: draw_rect(b, Color(esc, .6))
	for b in obj:
		var p: Vector2 = b[3]; var kk: int = b[2] * f.larg + b[1]; var sob := 0.0
		if batidas.has(kk): sob = -sin(batidas[kk] / 10.0 * PI) * 12; batidas[kk] -= 1; if batidas[kk] <= 0: batidas.erase(kk)
		match b[0]:
			Fase.TIJOLO: _bloco(3, p, sob)
			Fase.CAIXA: _bloco(0, p, sob)
			Fase.CAIXA_P: _bloco(1, p, sob); draw_rect(Rect2(p + Vector2(8, 8 + sob), Vector2(32, 32)), Color(1, .95, .6, .16 + .14 * sin(q * .12)))
			Fase.USADA: _bloco(2, p, sob)
			Fase.PEDRA: _bloco(4, p, sob)
			Fase.PLAT: palco.plat(b[1], b[2], p)
			Fase.ESPINHO: var n := "gelo" if tema == "ceu" else "colinas"; var m: Dictionary = Dados.meta[n + "_espinho"]; var qq: Array = m.q[0]; draw_texture_rect_region(Dados.folha.cenario, Rect2(p + Vector2(0, 14), Vector2(48, 36)), Rect2(qq[0], qq[1], qq[2], qq[3]))
			Fase.ESCADA: var tt := tema + "_escada"; if not Dados.meta.has(tt): tt = "pedra_escada" if tema in ["metal", "final"] else "gelo_escada"
			Fase.LAVA: pass
			Fase.GELO: Dados.ic(self, "gelo_esp", p + Vector2(24, 24), 48.5)
			Fase.MATO: Dados.ic(self, "mato", p + Vector2(24, 24), 49)
			Fase.PORTA: Dados.ic(self, "porta_el", p + Vector2(24, 24), 52, Color(1, 1, 1).lerp(Color(1.3, 1.3, .9), sin(q * .15) * .5 + .5))
			Fase.TERMINAL: Dados.ic(self, "terminal", p + Vector2(24, 24), 48.5)
			Fase.RACHADA: Dados.ic(self, "rachada", p + Vector2(24, 24), 48.5)
			Fase.TERRA: Dados.ic(self, "terra", p + Vector2(24, 24), 48.5)
			Fase.FRESTA: Dados.ic(self, "fresta", p + Vector2(24, 24), 48.5)
			Fase.FRAGIL: Dados.ic(self, "fragil", p + Vector2(24, 24), 48.5)
			Fase.PORTAO: Dados.ic(self, "portao", p + Vector2(24, 24), 52)
			Fase.ESTEIRA_D, Fase.ESTEIRA_E:
				var sg := 1 if b[0] == Fase.ESTEIRA_D else -1; draw_rect(Rect2(p, Vector2(48.3, 48)), Color(.13, .12, .20)); draw_rect(Rect2(p + Vector2(0, 3), Vector2(48.3, 13.5)), Color(.36, .38, .50)); draw_rect(Rect2(p, Vector2(48.3, 3)), Color(.62, .66, .80))
				for i in 2: var u := fposmod(q * 1.75 * sg + i * 24, 48); draw_colored_polygon(PackedVector2Array([p + Vector2(minf(48, u), 5), p + Vector2(clampf(u + 7 * sg, 0, 48), 9.5), p + Vector2(minf(48, u), 14)]), Color(1, .8, .25)) if u > 7 and u < 41 else null
				draw_circle(p + Vector2(24, 31), 10.5, Color(.32, .34, .46)); draw_circle(p + Vector2(24, 31), 6, Color(.85, .62, .25)); draw_line(p + Vector2(24, 31) - Vector2(cos(q * .12 * sg), sin(q * .12 * sg)) * 9, p + Vector2(24, 31) + Vector2(cos(q * .12 * sg), sin(q * .12 * sg)) * 9, Color(.13, .12, .20), 3)
			Fase.SOBE:
				for i in 3: var u := fposmod(-q * 2.6 + i * 16 + b[1] * 13, 48); draw_rect(Rect2(p + Vector2(8 + i * 14 + sin(q * .05 + i) * 3, u), Vector2(2, 12)), Color(1, 1, 1, .30))
			Fase.PRESSAO: Dados.sp(self, "pressao", 0, p.x + 24, p.y + 49)
		if b[0] == Fase.ESCADA: var tt := tema + "_escada"; if not Dados.meta.has(tt): tt = "colinas_escada"
		if b[0] == Fase.ESCADA: var m: Dictionary = Dados.meta[tema + "_escada" if tema != "gelo" and Dados.meta.has(tema + "_escada") else "colinas_escada"]; var qq: Array = m.q[0]; draw_texture_rect_region(Dados.folha.cenario, Rect2(p + Vector2(5, 0), Vector2(38, 48.5)), Rect2(qq[0], qq[1] + 6, qq[2], qq[3] - 12))
		if b[0] == Fase.LAVA and b[1] % 3 == 0 and f.em(b[1], b[2] - 1) != Fase.LAVA: brilha.append([p + Vector2(24, 8), Color(1, .5, .15) if tema not in ["cristal", "final", "sombra", "metal"] else Color(.5, 1, .3), 170.0, .6])
		if b[0] == Fase.LAVA:
			var agua: bool = tema in ["gelo", "ceu", "colinas", "floresta"]; var c1 := Color(1, .55, .1) if tema not in ["cristal", "final", "sombra", "metal"] else Color(.55, .95, .2); var top := f.em(b[1], b[2] - 1) != Fase.LAVA; var s := sin(q * .06 + b[1] * 1.1) * 4
			draw_rect(Rect2(p + Vector2(0, 14 + s if top else 0.0), Vector2(48.5, 34.5 - s if top else 48.5)), c1.darkened(.18)); if top: draw_rect(Rect2(p + Vector2(0, 10 + s), Vector2(48.5, 9)), c1.lightened(.45)); draw_circle(p + Vector2(fposmod(b[1] * 17 + q * .3, 48), 30 + sin(q * .05 + b[1]) * 8), 4, c1.lightened(.3))
			if agua: pass
	for k in f.moedas:
		var x: int = k % f.larg; var y: int = k / f.larg
		if x >= x0 and x <= x1 and y >= y0 and y <= y1: Dados.ic(self, "moeda", Vector2(x * 48 + 24, y * 48 + 24 + sin(q * .06 + x * .7) * 2), 34, Color.WHITE, (q / 6 + x) % 6)
## o chão escurece conforme afunda
func _fundura(x: int, y: int) -> Color:
	var k := 0
	while k < 6 and Fase.duro(f.em(x, y - k - 1)) and y - k > 0: k += 1
	var v := 1.0 - minf(k, 6) * .10; return Color(v, v * .97, minf(1, v * 1.05))
func _bloco(i: int, p: Vector2, sob: float) -> void:
	var m: Array = Dados.meta["bloco_" + tema].q[i]; draw_texture_rect_region(Dados.folha.itens, Rect2(p.x - .5, p.y + sob - .5, 49, 49), Rect2(m[0], m[1], m[2], m[3]))
const ENF := {"colinas": ["colinas_arvore1", "colinas_flor1", "colinas_placa", "colinas_cerca", "colinas_carroca", "colinas_flor2", "colinas_casinha", "colinas_arvore2", "colinas_fonte", "colinas_flor1"], "floresta": ["colinas_arvore1", "colinas_arvore2", "colinas_tronco", "colinas_flor2", "colinas_samambaia", "sombra_cog", "colinas_casinha", "colinas_arvore1", "colinas_flor1"], "deserto": ["deserto_palmeira", "deserto_cacto", "deserto_anfora", "deserto_templo", "deserto_obelisco", "deserto_cacto", "deserto_escudo", "deserto_pilar", "deserto_bandeira"], "gelo": ["gelo_pinheiro", "gelo_pedras", "gelo_fonte", "gelo_arvore", "gelo_troncos", "gelo_pinheiro", "gelo_pedra", "gelo_cogumelo"], "sombra": ["sombra_pinheiro", "sombra_cog", "sombra_abobora", "sombra_arco", "sombra_seca", "sombra_cipo", "sombra_lapide", "sombra_cog", "sombra_portao", "sombra_gargula"], "lava": ["lava_rocha", "lava_corrente", "lava_braseiro", "lava_dolmen", "lava_gargula", "lava_rocha", "lava_forja", "lava_coluna"], "ceu": ["colinas_flor2", "deserto_coluna", "ceu_balao", "colinas_arvore2", "ceu_vento", "colinas_flor1", "ceu_ventilador"], "cristal": ["cristal_c1", "cristal_c3", "cristal_orbe", "cristal_c4", "cristal_suporte", "cristal_col", "cristal_geodo", "cristal_c2", "cristal_c3"], "pedra": ["cristal_c3", "gelo_pedras", "cristal_geodo", "cristal_c1", "lava_braseiro", "lava_dolmen"], "metal": ["metal_eng", "metal_bigorna", "metal_servidor", "metal_forno", "metal_bobina", "metal_cano", "metal_valvula", "metal_mesa", "metal_gerador"], "final": ["final_obelisco", "final_casa1", "final_coroa", "final_torre", "final_espelho", "final_casa2", "final_trono", "final_portal"]}
const BRILHO := {"lava_braseiro": Color(1, .55, .15), "lava_forja": Color(1, .5, .15), "sombra_abobora": Color(1, .55, .1), "cristal_orbe": Color(.55, .4, 1), "cristal_suporte": Color(.8, .4, 1), "metal_bobina": Color(.4, .8, 1), "metal_servidor": Color(.5, .5, 1), "sombra_cog": Color(1, .4, 1), "lava_corrente": Color(1, .5, .15), "lava_rocha": Color(1, .4, .1), "lava_coluna": Color(1, .45, .1), "cristal_c1": Color(.9, .4, 1), "cristal_c2": Color(.9, .4, 1), "cristal_c3": Color(1, .5, 1), "cristal_c4": Color(.3, .7, 1), "metal_forno": Color(1, .5, .2), "final_casa1": Color(1, .75, .4), "final_casa2": Color(1, .75, .4), "final_portal": Color(.8, .5, 1), "final_torre": Color(1, .5, .9)}
var mk_ := []; var mk_ok := false
## marcos da fase: escolhe os lugares uma vez, longe de buracos e de paredes
func _marcos(o: Vector2) -> void:
	if not mk_ok:
		mk_ok = true; var l: PackedStringArray = f.info.get("marcos", "").split(",", false); var u := -99; var k := 0
		if not l.is_empty():
			for x in range(8, f.larg - 8):
				if x - u < 23: continue
				var y := 4; while y < f.alt and f.em(x, y) == 0: y += 1
				if y >= f.alt or f.em(x, y) != Fase.SOLIDO or y < 8: continue
				var n: String = l[k % l.size()]
				if not Dados.meta.has(n): k += 1; continue
				var m := ceili(Dados.meta[n].q[0][2] * .25 / 48.0 - .3); var ok := true
				for i in range(-m, m + 1): if f.em(x + i, y) != Fase.SOLIDO or f.em(x + i, y - 1) != 0 or f.em(x + i, y - 3) != 0: ok = false
				for z in f.peds + f.molas: if absf(z.x - x * 48 - 24) < 130: ok = false
				if ok: mk_.append([n, x * 48 + 24.0, y * 48.0, 1 if (x / 3) % 2 else -1]); u = x; k += 1
	for m in mk_:
		if absf(m[1] - o.x - tela.x * .5) < tela.x * .5 + 180:
			draw_set_transform(Vector2(m[1] + 12, m[2] - 9), 0, Vector2(3.2, .32)); draw_circle(Vector2.ZERO, 20, Color(.03, .01, .10, .30)); draw_set_transform(Vector2.ZERO); Dados.sp(self, m[0], 0, m[1], m[2] - 9, m[3], 1.0, Color(.80, .80, .88))
			if BRILHO.has(m[0].substr(2)): brilha.append([Vector2(m[1], m[2] - 60), BRILHO[m[0].substr(2)], 210.0, .6])
## portal secreto do mundo: parado e apagado sem a chave, girando e aceso com ela
func _portal() -> void:
	var n := "portal_" + tema; if not Dados.meta.has(n): n = "portal_cristal"
	Dados.sp(self, n, int(Time.get_ticks_msec() * .011) % Dados.meta[n].q.size() if com_chave else 0, f.segredo.x, f.segredo.y, 1, 1.0, Color.WHITE if com_chave else Color(.50, .47, .60))
	if com_chave: brilha.append([Vector2(f.segredo.x, f.segredo.y - 50), {"colinas": Color(.4, 1, .5), "deserto": Color(1, .8, .4), "lava": Color(1, .45, .15), "metal": Color(.4, 1, .8), "final": Color(1, .5, 1)}.get(tema, Color(.5, .7, 1)), 170.0, .28])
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
	var qd := e.quadro(); if qd[0] == "": return
	var c := Color.WHITE if e.inv % 4 < 2 else Color(3, 3, 3); c = c * e.tom; c.a = e.alfa * (1.0 if e.morre == 0 else 1.0 - e.morre / 42.0); var k := e.esc
	if e.fam == "camaleao" and e.ataca > 12 and e.morre == 0: var lg := 170.0 * sin(clampf((44 - e.ataca) / 32.0, 0, 1) * PI); var b0 := Vector2(e.x + e.dir * 24, e.y - 24); draw_line(b0, b0 + Vector2(e.dir * lg, -4), Color(.35, .05, .2), 11); draw_line(b0, b0 + Vector2(e.dir * lg, -4), Color(1, .45, .6), 7); draw_circle(b0 + Vector2(e.dir * lg, -4), 7, Color(1, .45, .6))
	if e.fam in ["ourico", "tatu"] and e.giro != 0: Dados.sp(self, qd[0], qd[1], e.x + sin(e.giro) * e.h * .5, e.y - e.h * .5 + cos(e.giro) * e.h * .5, e.dir, k, c, e.giro); return
	if e.fam in ["ourico", "bode"] and e.est == 3 and e.morre == 0: for z in 3: var an := e.t * .12 + z * TAU / 3; Dados.ic(self, "estrela", Vector2(e.x + cos(an) * 22, e.y - e.h - 12 + sin(an) * 5), 14)
	if e.g and not Dados.meta.has(e.fam + "G_anda"): k *= 1.25
	if e.fam == "aranha" and e.morre == 0: draw_line(Vector2(e.x, e.y0 - 190), Vector2(e.x, e.y - 36), Color(1, 1, 1, .55), 2)
	if e.fam == "vigia" and e.est < 2 and e.morre == 0: draw_primitive(PackedVector2Array([Vector2(e.x + e.dir * 10, e.y - 14), Vector2(e.x + e.dir * 250, e.y + 60), Vector2(e.x + e.dir * 110, e.y + 190)]), PackedColorArray([Color(1, .9, .4, .45) if e.est == 0 else Color(1, .2, .2, .55), Color(1, .9, .4, 0), Color(1, .9, .4, 0)]), PackedVector2Array())
	if e.fam == "raio" and e.ataca > 0: draw_line(Vector2(e.x, e.y), Vector2(e.x, e.y + 260), Color(.6, .9, 1, .25), 6)
	var olha := e.dir
	if e.fam == "besouro" and e.est == 2 or e.fam == "pinguim" and e.est == 1: Dados.sp(self, qd[0], qd[1], e.x + (e.dir * -20 if e.fam == "pinguim" else 0), e.y - (12 if e.fam == "pinguim" else 0), olha, k, c, e.giro if e.fam == "pinguim" else sin(e.giro) * .5); return
	Dados.sp(self, qd[0], qd[1], e.x, e.y + 2, olha, k, c, e.giro if e.voa else 0.0, 1.0)
	if e.gelo > 0:
		var tr := sin(q * .9) * 1.5 if e.gelo < 70 else 0.0; var m: Array = Dados.meta.gelo_esp.q[0]; var hh: float = maxf(e.h, 40) + 14; draw_texture_rect_region(Dados.folha.itens, Rect2(e.x - e.w * .5 - 10 + tr, e.y - hh + 4, e.w + 20, hh), Rect2(m[0], m[1], m[2], m[3]), Color(1, 1, 1, .62))
func _des_chefe() -> void:
	var e := chefe; var qd := e.quadro(); var c := Color.WHITE if e.inv % 6 < 3 or e.morre > 0 else Color(3, 2.4, 2.4); c.a = e.alfa * (1.0 if e.morre < 100 else maxf(0, 1 - (e.morre - 100) / 45.0)); var am := sin(e.t * .1) * .03
	Dados.sp(self, qd[0], qd[1], e.x, e.y + 3, e.dir, e.esc, c, clampf(e.vx * .0004, -.12, .12) if e.golpe == "investida" else 0.0, 1.0 + am if not e.golpe in ["salto"] else 1.06)
	if e.golpe == "tonto" and e.morre == 0: for k in 3: var a := e.t * .1 + k * TAU / 3; Dados.ic(self, "estrela", Vector2(e.x + cos(a) * e.w * .5, e.y - e.h - 22 + sin(a) * 8), 18)
func _des_tiro(t: Dictionary) -> void:
	var n := Dados.meta[t.k].q.size() as int
	if t.meu: draw_circle(Vector2(t.x, t.y), 17, Color(1, .6, .15, .3))
	if t.k == "pena": var q_: Array = Dados.meta.pena.q[0]; draw_set_transform(Vector2(t.x, t.y), Vector2(t.vx, t.vy).angle()); draw_texture_rect_region(Dados.folha[Dados.meta.pena.folha], Rect2(-24, -12, 48, 24), Rect2(q_[0], q_[1], q_[2], q_[3])); draw_set_transform(Vector2.ZERO); return
	Dados.sp(self, t.k, (t.t / 4) % n, t.x, t.y + (13 if t.k != "onda" else 0), 1 if t.vx >= 0 else -1, 1.15 if t.k != "onda" else 1.1)
## quadro da forma atual; se a forma não tiver aquela pose, usa a do Ricky normal
func _pose(a: String) -> String:
	var p: String = {"": "ricky", "nuvem": "ricky"}.get(r.poder, r.poder); return p + "_" + a if Dados.meta.has(p + "_" + a) else "ricky_" + a
func _des_ricky() -> void:
	if r.inv % 8 > 4 and estado == "joga" and transf == 0: return
	var a := absf(r.vx); var n := _pose("parado"); var i := q / 11; var rot := 0.0; var d := r.dir; var py := r.y + 2; var e := 1.0; var sy := 1.0
	if transf > 0: n = _pose("transf") if Dados.meta.has(r.poder + "_transf") else _pose("festa"); i = q / 6
	elif estado == "morto": 
		n = _pose("morte"); i = clampi((et - 6) / 7, 0, 5) if not r.chao else 5; rot = 0.0 if not caiu else -r.dir * et * .06; if not r.chao: i = mini(i, 3)
		if r.chao and et > 30 and not caiu: for z in 4: var an := et * .11 + z * TAU / 4; Dados.ic(self, "estrela", Vector2(r.x - d * 26 + cos(an) * 26, r.y - 46 + sin(an) * 8), 15)
	elif estado == "venceu" and r.chao: n = _pose("festa"); i = (et / 18) % 2
	elif r.soco > 0 and r.poder == "mineiro": n = "mineiro_cava"; i = (18 - r.soco) / 5
	elif r.soco > 0: n = _pose("soco"); i = 0 if r.soco > 9 else 1
	elif r.giro > 0 and r.poder == "ninja": n = "ninja_corta"; i = 0
	elif r.escada: n = "ricky_escada"; n = _pose("escada"); i = int(r.anim * 12)
	elif r.molhado:
		if r.poder == "submarino": n = "submarino_" + ("sobe" if absf(r.vy) > 90 and a < 120 else ("rapido" if a > 300 else "nada")); i = q / 7; py = r.y - 2
		else: n = _pose("pula"); i = q / 10; rot = d * clampf(a * .003, 0, .8)
	elif r.esp_a > 0: n = _pose("especial"); i = 0 if r.esp_a > 6 else 1
	elif r.lanca > 5: n = _pose("lanca"); i = 0
	elif r.agachado: n = _pose("agacha"); i = 1 + (int(r.passos / 22) % 2 if a > 20 else 0)
	elif r.inv > 92: n = _pose("dano"); i = 0
	elif r.voo > 0:
		match r.voo:
			Ricky.Voo.SUBINDO: n = "capa_sobe"; i = q / 6; rot = -d * .5
			Ricky.Voo.MERGULHO: n = "capa_mergulha" if r.vy < 380 else "capa_desce"; i = q / 5; rot = d * .15 if r.vy < 380 else 0.0
			Ricky.Voo.PUXADA: n = "capa_sobe"; i = q / 6; rot = -d * .3
			_: n = "capa_plana"; i = q / 7
		py = r.y - 6
	elif r.borda > 0: n = _pose("borda"); i = 0; d = r.borda_l; rot = sin(r.borda * .07) * .05; py = r.y
	elif r.bunda > 0: n = _pose("salto2" if r.bunda < 12 else "bunda"); i = 1; rot = d * TAU * r.bunda / 11.0 if r.bunda < 12 else 0.0; py -= 40.0 if r.bunda < 12 else 0.0
	elif r.bunda_ok > 4: n = _pose("bunda"); i = 1; sy = .86
	elif r.parede != 0: n = _pose("parede"); i = 0; d = r.parede
	elif not r.chao and r.salto_n == 2 and r.vy < 100 and r.vy > -760: n = _pose("salto2"); i = 0; rot = d * q * .42; py -= 40 if r.poder != "mini" else 16
	elif not r.chao:
		if r.vy < 0: n = _pose("pula"); i = 0 if r.vy < -620 else (1 if r.vy < -260 else 2); i = mini(i, Dados.meta[n].q.size() - 1)
		else: n = _pose("cai"); i = q / 9
		if r.poder == "capa" and r.vy > 0 and r.vy <= 175: n = "capa_plana"; i = q / 8
	elif r.derrapa > 0: n = _pose("anda"); i = 1; rot = -d * .16; d = -d
	elif a > 230: n = _pose("corre"); i = int(r.passos / 20); rot = d * .05
	elif a > 14: n = _pose("anda"); i = int(r.passos / 13)
	if pose_teste != "": n = _pose(pose_teste)
	if ocio > OC and estado == "joga": n = _pose("parado") if ocio_fim == 0 else (_pose("festa") if (((ocio - OC) / 620) % 3) != 0 else _pose("agacha")); i = q / 40; py += (1.5 if (q / 9) % 2 == 0 and ocio_fim == 0 else 0.0)
	if r.giro > 0 and r.poder == "capa": n = "capa_sobe"; d = 1 if (r.giro / 3) % 2 == 0 else -1
	if r.poder == "gigante" and r.forma_t < 180 and q % 8 < 4: rot += .05
	if r.estrela > 0: draw_circle(Vector2(r.x, r.y - 34), 46 + sin(q * .3) * 5, Color(1, .85, .2, .35))
	if r.chao: sy = 1.0 - clampf(amassa, 0, 6) * .02
	if r.poder == "rickanjo":
		if not r.chao: py += sin(q * .09) * 3; if r.lanca <= 5 and r.inv <= 92: n = "rickanjo_cai"; i = 0; rot = clampf(r.vx * .0004, -.2, .2)
		Cena.asas(self, Vector2(r.x, py), d, 1.0, q / 60.0, not r.chao); brilha.append([Vector2(r.x, r.y - 40), Color(1, .85, .4), 190.0, .5])
	Dados.sp(self, n, i, r.x, py, d, e, Color.WHITE if not r.racha else Color(1, .8, .75), rot, sy)
	if ocio > OC and ocio_fim == 0 and estado == "joga" and r.poder != "gigante":
		var ab := minf(1, (ocio - OC) / 14.0); var es: float = (.5 if r.poder == "mini" else 1.0) * (1.0 + .25 * sin(ab * PI)) * ab; Dados.sp(self, "portatil", (q / 13) % 8, r.x + d * 9 * es, py - 19 * (.5 if r.poder == "mini" else 1.0), d, maxf(.05, es))
		brilha.append([Vector2(r.x + d * 9, r.y - 34), Color.from_hsv(float((q / 13) % 8) / 8, .35, 1), 70.0, .35]); if (q / 30) % 3 == 0: Dados.txt(self, Vector2(r.x + d * 26, r.y - 92 - (q % 30) * .5), ["+1", "!", "+5"][(q / 90) % 3], 18, Color(1, 1, .8, 1 - (q % 30) / 30.0), 1, 4)
	if r.poder == "rickanjo": Cena.aureola(self, Vector2(r.x + d * 2, py - 88), 1.0, q / 60.0)
	if r.poder == "nuvem" and not r.chao: Dados.ic(self, "nuvem_item", Vector2(r.x, r.y + 8), 26)
	if com_chave: Dados.ic(self, "chave", Vector2(r.x - r.dir * 30, r.y - 78 + sin(q * .1) * 4), 24)
var filme := false; var pose_teste := ""
func _aperte(h: Node2D, p: Vector2) -> void:
	if Controle.atual() == "toque": Dados.txt(h, p + Vector2(0, 8), "Aperte AÇÃO!", 24, Color.WHITE, 1, 7)
	else: Controle.linha(h, p, [["acao", "PUXAR DA TOMADA"]], 22, 1, 17)
func _hud() -> void:
	if filme: return
	var h := hud; var W := tela.x; var m := 18.0
	if DisplayServer.is_touchscreen_available(): m = 30.0
	h.draw_style_box(Estilo.arte("barra", 18), Rect2(m + 14, 8, 440, 48)); h.draw_texture_rect(Dados.textura("ui/m_medalha"), Rect2(m - 14, -2, 66, 66), false)
	Dados.ic(h, "ui_ricky", Vector2(m + 19, 32), 34); Dados.txt(h, Vector2(m + 54, 39), "x%d" % Dados.jog.vidas, 18)
	for i in 3: Dados.ic(h, "ui_coracao", Vector2(m + 108 + i * 31, 32), 27 + (2.5 * maxf(0, sin(q * .12)) if cor == 1 and i == 0 else 0.0), Color.WHITE if i < cor else Color(.16, .14, .22, .75))
	Dados.ic(h, "ui_moeda", Vector2(m + 226, 32), 27); Dados.txt(h, Vector2(m + 242, 40), "%02d" % Dados.jog.moedas, 20); h.draw_rect(Rect2(m + 214, 49, 64, 4), Color(0, 0, 0, .55)); h.draw_rect(Rect2(m + 214, 49, 64 * minf(1, Dados.jog.moedas / 100.0), 4), Color(1, .82, .25))
	for i in 3: Dados.ic(h, ["gema_v", "gema_a", "gema_l"][i], Vector2(m + 308 + i * 32, 32), 25, Color.WHITE if (pego >> i) & 1 else Color(.14, .12, .2, .65))
	var ip: String = ITEM.get(r.poder, "")
	if ip != "": Dados.ic(h, ip, Vector2(m + 424, 32), 38 if ip != "nuvem_item" else 24)
	var rs: String = Dados.jog.get("reserva", ""); h.draw_texture_rect(Dados.textura("ui/m_slot"), Rect2(m + 460, 4, 56, 56), false)
	if rs != "": Dados.ic(h, ITEM[rs], Vector2(m + 488, 32), 30 if rs != "nuvem" else 18)
	h.draw_style_box(Estilo.lisa(Color(.86, .12, .20, .92), Color(1, 1, 1, .85), 2, 9), Rect2(m + 524, 20, 90, 24)); h.draw_circle(Vector2(m + 537, 32), 4.5, Color(1, 1, 1, .5 + .5 * sin(q * .1))); Dados.txt(h, Vector2(m + 546, 38), "AO VIVO", 14, Color.WHITE, 0, 0)
	var pe := 1.0 - r.esp_t / 300.0; if not anjo: h.draw_rect(Rect2(m + 525, 48, 88, 9), Color(.08, .05, .16, .85)); h.draw_rect(Rect2(m + 527, 50, 84 * pe, 5), Color(1, .82, .25) if pe >= 1 else Color(.55, .45, .95)); Dados.txt(h, Vector2(m + 569, 70), "ESPECIAL", 11, Color(1, .88, .4) if pe >= 1 else Color(.8, .8, .95, .7), 1, 3)
	if r.forma_t > 0: h.draw_rect(Rect2(W * .5 - 80, 30, 160, 10), Color(.1, .08, .15, .7)); h.draw_rect(Rect2(W * .5 - 78, 32, 156 * r.forma_t / 900.0, 6), Color(.7, .4, 1))
	if r.ar < 1490: h.draw_rect(Rect2(W * .5 - 80, 46, 160, 10), Color(.1, .08, .15, .7)); h.draw_rect(Rect2(W * .5 - 78, 48, 156 * r.ar / 1500.0, 6), Color(.4, .85, 1))
	if r.embalo > 0 and estado == "joga":
		for i in 7: var on := r.embalo >= (i + 1) * Ricky.EMBALO / 7.0; var cc := Color(1, .85, .2) if on else Color(.15, .12, .2, .6); if on and r.embalo >= Ricky.EMBALO and (q / 5) % 2 == 0: cc = Color(1, .4, .2)
		for i in 7: var on := r.embalo >= (i + 1) * Ricky.EMBALO / 7.0; var cc := (Color(1, .4, .2) if r.embalo >= Ricky.EMBALO and (q / 5) % 2 == 0 else Color(1, .85, .2)) if on else Color(.15, .12, .2, .6); var x := m + 6 + i * 17.0; h.draw_primitive(PackedVector2Array([Vector2(x, 60), Vector2(x + 13, 67), Vector2(x, 74)]), PackedColorArray([cc, cc, cc]), PackedVector2Array())
	if r.estrela > 0: h.draw_rect(Rect2(W * .5 - 80, 14, 160, 12), Color(.1, .08, .15, .7)); h.draw_rect(Rect2(W * .5 - 78, 16, 156 * r.estrela / 600.0, 8), Color(1, .85, .2))
	if dito_t > 0 and dito != "":
		var al := minf(1, minf(dito_t / 14.0, (190 - dito_t) / 10.0)); var lw := maxf(Dados.fonte.get_string_size(dito, HORIZONTAL_ALIGNMENT_LEFT, -1, 20).x, 180) + 44; var bx0 := W * .5 - lw * .5; h.draw_style_box(Estilo.arte("painel", 30, Color(1, 1, 1, al)), Rect2(bx0 - 14, 66, lw + 28, 88)); Dados.txt(h, Vector2(W * .5, 101), quem, 16, Color(1, .8, .35, al), 1); Dados.txt(h, Vector2(W * .5, 128), dito, 20, Color(1, 1, 1, al), 1)
	if chefe and chefe.morre == 0 and chefe.titulo != "": Dados.txt(h, Vector2(W * .5, tela.y - 66), chefe.titulo, 14, Color(1, .85, .5), 1)
	if chefe and chefe.morre == 0: var bx := W * .5 - 170; Dados.txt(h, Vector2(W * .5, tela.y - 44), chefe.nome, 20, Color.WHITE, 1); h.draw_style_box(Estilo.arte("barra", 18), Rect2(bx - 26, tela.y - 46, 392, 40)); h.draw_rect(Rect2(bx, tela.y - 32, 340.0 * chefe.hp / chefe.maxhp, 12), Color(.92, .2, .3)); h.draw_rect(Rect2(bx, tela.y - 32, 340.0 * chefe.hp / chefe.maxhp, 4), Color(1, .6, .6))
	if liq > 20: var pu := 1 + .06 * sin(q * .16); h.draw_rect(Rect2(0, tela.y * .30, W, 104), Color(.05, .02, .12, .72)); h.draw_set_transform(Vector2(W * .5, tela.y * .30 + 46), 0, Vector2(pu, pu)); Dados.txt(h, Vector2.ZERO, "ROTEADOR DOS ANJOS", 40, Color(1, .86, .3), 1, 10); h.draw_set_transform(Vector2.ZERO); _aperte(h, Vector2(W * .5, tela.y * .30 + 78))
	if dica_t > 0 and not pausado and Controle.atual() != "toque" and liq == 0 and Cena.atual_n == 0: Controle.linha(h, Vector2(W * .5, tela.y - (24 if chefe == null else 98)), dica, 16)
	if ganhou > 0:
		ganhou -= 1; var gt := (130 - ganhou) / 130.0; var ga := minf(1, ganhou / 25.0); var gk := 1.0 + pow(maxf(0, 1 - gt * 5), 2) * 1.4; var gc := Vector2(W * .5, tela.y * .36 - gt * 26)
		for i in 10: var an := i * TAU / 10 + gt * 3; h.draw_colored_polygon(PackedVector2Array([gc, gc + Vector2(cos(an - .13), sin(an - .13)) * 120, gc + Vector2(cos(an + .13), sin(an + .13)) * 120]), Color(1, .85, .3, .16 * ga))
		Dados.ic(h, "vida", gc, 92 * gk, Color(1, 1, 1, ga)); Dados.txt(h, gc + Vector2(0, 78), "+1 VIDA!", 34, Color(1, .88, .35, ga), 1, 9)
	if salvou > 0: Dados.txt(h, Vector2(W - 96, tela.y - 18), "Salvo", 16, Color(.8, 1, .8, minf(1, salvou / 25.0)), 1)
	if titulo > 0: var al := minf(1, titulo / 30.0); h.draw_texture_rect(Dados.textura("ui/m_faixa"), Rect2(W * .5 - 118, tela.y * .17 - 34, 236, 62), false, Color(1, 1, 1, al)); Dados.txt(h, Vector2(W * .5, tela.y * .17), ("Mundo %s" % f.id if "-" in f.id else Dados.MUNDOS[Salvos.mundo(f.id)][0]), 22, Color(1, .9, .5, al), 1); Dados.txt(h, Vector2(W * .5, tela.y * .17 + 40), f.info.nome, 36, Color(1, 1, 1, al), 1, 8)
	if aviso_t > 0: Dados.txt(h, Vector2(W * .5, 104 if titulo <= 0 else tela.y * .17 + 78), aviso, 20, Color(1, 1, .85, minf(1, aviso_t / 20.0)), 1)
	if estado == "venceu" and et > 20: Dados.txt(h, Vector2(W * .5, tela.y * .36), "Saída secreta encontrada!" if seg else "Fase concluída!", 44, Color(1, .9, .4), 1, 9)
