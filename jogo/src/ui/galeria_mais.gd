class_name GaleriaMais extends RefCounted
## cartões novos da galeria: subchefes, moradores, perigos e castelos. Tudo animado com a arte do próprio jogo, e só aparece o que o jogador já viveu
const SUB := {
	"cogumelo": ["Mago da Raiz Velha", "Guarda a raiz mais antiga da floresta. O problema é que ele cochila no serviço, e até o ronco dele solta veneno.", "Chuva de esporos, cochilo que ronca nuvens, salto do chapéu", "Quando ele dorme, as nuvens sobem devagar. Espere a última e pise no chapéu."],
	"escaravelho": ["Campeão dos Hieróglifos", "Treina braço todo santo dia e nunca treinou perna. Empurra uma bola de areia quente e chama isso de aquecimento.", "Bola que bate na parede e volta, investida de ombro", "A bola volta. Pule duas vezes e aproveite quando ele para para fazer pose."],
	"pinguim": ["Comandante do Inverno", "Manda numa tropa que só sabe fazer uma coisa: deslizar de barriga. Ele jura que é estratégia.", "Pelotão que desliza, cardume, salto de espada", "Os soldados saem do apito. Conte o ritmo, pule o pelotão e ataque depois do segundo apito."],
	"lanterna": ["Coveiro do Sino Esquecido", "Cuida das covas com todo o carinho. Educado, pontual e com um gancho do tamanho de um remo.", "Apaga a luz da sala, gancho com corrente, fogos-fátuos", "No escuro, olhe o brilho azul: ele sempre acende antes de puxar o gancho."],
	"caranguejo": ["Mestre de bateria da Caldeira", "Faz do chão um tambor e do tambor um vulcão. A fogueira na cabeça acende quando o samba é bom.", "Batucada de labaredas, investida de lado, pingos de lava", "O fogo segue a batida. Veja a luz no chão, conte um, dois, três e pule."],
	"abelha": ["Majestade da Colmeia", "Tomou o Templo dos Ventos e encheu tudo de cera. Aponta o cetro e a guarda faz o resto, de preferência em fila.", "Guarda real em mergulho, ferroadas, voo rasante", "As guardas param no ar antes de mergulhar. Saia de baixo delas e acerte a rainha no cansaço."],
	"quartzo": ["Peso-pesado de Ametista", "Dono do cinturão, do ringue e da plateia. Faz pose até quando perde, e racha com estilo.", "Pose que derruba cristais do teto, onda no chão, chuva de lascas", "Cada pose marca onde o cristal vai cair. Fique entre as luzes e bata enquanto ele agradece."],
	"vigia": ["Dono da hora certa", "Bate o ponto de quem passa. Os olhos dele viram ponteiros de luz, e atrasado leva advertência.", "Ponteiros de luz que giram, holofote, penas de aço", "O risco fino mostra onde a luz vai acender. Gire junto com o ponteiro, nunca contra."],
	"cavaleiro": ["Último guarda da Feiticeira", "O vácuo levou o nome dele e deixou a espada. Luta bonito, fala pouco e agradece no fim.", "Atravessa fendas, chuva de espadas, corte em corrida", "Olhe a segunda fenda: é por ela que ele sai. Espere o corte passar e responda."]}
const JATO := ["", "água", "areia", "gelo", "gosma", "lava", "vento", "cristal", "vapor", "chama sombria", "raio"]
const CHEFE := ["", "trollzito", "moneycoach", "climatico", "teorico", "ragegamer", "guruzinha", "haterzinho", "botnet", "rainha", "tiktreta"]
## nome do movimento na legenda
const MOV := {"parado": "PARADO", "anda": "ANDANDO", "corre": "CORRENDO", "fala": "CONVERSANDO", "pula": "PULANDO", "danca": "DANÇANDO", "dorme": "DORMINDO", "come": "COMENDO", "pega": "PEGANDO", "solta": "SOLTANDO", "palmas": "BATENDO PALMAS", "senta": "SENTADO", "uiva": "UIVANDO", "foto": "TIRANDO FOTO", "bebe": "BEBENDO", "aquece": "SE AQUECENDO", "solda": "SOLDANDO", "sopra": "SOPRANDO", "sino": "TOCANDO O SINO", "joga": "JOGANDO", "cava": "CAVANDO", "carrega": "CARREGANDO", "cospe": "CUSPINDO FOGO", "bola": "VIROU BOLA", "cansa": "CANSADO", "prepara": "SE PREPARANDO", "tonto": "TONTO", "ataca": "GOLPE"}
const RITMO := {"parado": 9.0, "anda": 9.0, "corre": 11.0, "come": 7.0, "dorme": 6.0, "senta": 6.0, "foto": 6.0, "carrega": 6.0, "pega": 8.0, "solta": 8.0}

static func _nome_fase(w: int, n: int) -> String:
	var a := FileAccess.open("res://fases/%d-%d.txt" % [w, n], FileAccess.READ); if a == null: return ""
	while not a.eof_reached():
		var l := a.get_line()
		if l == "---": break
		if l.begins_with("nome="): return l.substr(5)
	return ""
static func _sala(w: int, n: int) -> String:
	var a := FileAccess.open("res://fases/%d-%d.txt" % [w, n], FileAccess.READ); var r := "%d_b" % w
	while a != null and not a.eof_reached():
		var l := a.get_line()
		if l == "---": break
		if l.begins_with("interior="): r = l.substr(9)
	return r
static func listas(d: Dictionary) -> void:
	d.subs = []; d.moradores = []; d.perigos = []; d.casas = []; d.truques = GaleriaTruques.lista(); var w := 0
	for k in Chefe.MINI:
		w += 1; var s: Array = SUB[k]; d.subs.append({"id": k, "nome": Chefe.MINI[k][0], "titulo": s[0], "texto": s[1], "golpes": s[2], "dica": s[3], "w": w, "fase": "%d-5" % w, "casa": _nome_fase(w, 5), "sala": "f_%d" % w})
	var p: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://fases/moradores.json")); var onde := {}; var ditos := {}
	for m in p: for b in p[m]:
		if not onde.has(b): onde[b] = []; ditos[b] = []
		onde[b].append(int(m)); ditos[b] += p[m][b]
	for b in onde:
		var ac := []
		for a in MOV: if Dados.meta.has(b + "_" + a) and not a in ["ataca"]: ac.append(a)
		var t0: Array = Inimigo.TAB[b] if Inimigo.TAB.has(b) else (Inimigo2.TAB[b] if Inimigo2.TAB.has(b) else [30, 30, 1, true, true, b.capitalize()])
		d.moradores.append({"id": b, "nome": t0[5], "mundos": onde[b], "ditos": ditos[b], "acoes": ac, "voa": not Dados.meta.has(b + "_parado")})
	var ja := {}
	for m in Loja.ONDE.size():
		var q_: String = Loja.ONDE[m]
		if ja.has(q_): ja[q_].mundos.append(m + 1)
		else: ja[q_] = {"id": "npg_" + q_, "loja": true, "nome": Loja.GENTE[q_].nome, "sub": Loja.GENTE[q_].sub, "mundos": [m + 1], "ditos": Loja.GENTE[q_].papo + Loja.GENTE[q_].oi, "acoes": [], "voa": false}
	d.moradores = ja.values() + d.moradores
	for m in range(1, 11): d.perigos.append({"id": "perigo%d" % m, "w": m, "nome": "Perigos do mundo %d" % m, "flor": m in [1, 4, 9], "luz": m in [1, 4, 7, 8, 9, 10]})
	for m in range(1, 11):
		if m < 10: d.casas.append({"id": "forte%d" % m, "w": m, "tipo": "forte", "fase": "%d-5" % m, "nome": _nome_fase(m, 5), "dono": Chefe.MINI.keys()[m - 1], "sala": "f_%d" % m, "fora": "fot_%d" % m})
		var n := 8 if m == 10 else 10; d.casas.append({"id": "castelo%d" % m, "w": m, "tipo": "castelo", "fase": "%d-%d" % [m, n], "nome": _nome_fase(m, n), "dono": CHEFE[m], "sala": _sala(m, n), "fora": "cas_%d" % m})
## só o que já foi vivido: subchefe e castelo vencidos, moradores e perigos dos mundos em que alguma fase foi vencida
static func filtra(d: Dictionary, feitas: Dictionary, tot: Dictionary) -> void:
	for k in ["subs", "moradores", "perigos", "casas", "truques"]: tot[k] = d[k].size()
	var foi := func(m: int) -> bool: return range(1, 15).any(func(n): return feitas.has("%d-%d" % [m, n]))
	d.subs = d.subs.filter(func(z): return feitas.has(z.fase)); d.casas = d.casas.filter(func(z): return feitas.has(z.fase))
	var us: Array = Dados.jog.get("engen", []); d.truques = d.truques.filter(func(z): return z.k in us)
	d.perigos = d.perigos.filter(func(z): return foi.call(z.w)); d.moradores = d.moradores.filter(func(z): return z.mundos.any(func(m): return foi.call(m) if m < 11 else false))

# ---- desenho
## salão pintado ocupando a vitrine, com o piso do próprio castelo
static func _salao(g, r: Rect2, sala: String, w: int, cor: Color) -> float:
	g.draw_rect(r.grow(4), cor); var tf := Dados.fundo(sala)
	if tf != null:
		var e := maxf(r.size.y / tf.get_height(), r.size.x / (tf.get_width() * .5)); var s := r.size / e; var x0 := (tf.get_width() * .5 - s.x) * (.5 + .5 * sin(g.t * .11)); g.draw_texture_rect_region(tf, r, Rect2(x0, (tf.get_height() - s.y) * .5, s.x, s.y))
	var pk := "f6" if sala == "f_6" else "c%d" % w; var b := r.size.x / ceilf(r.size.x / 46.0); var y := r.end.y - b
	if Palco.json.is_empty(): Palco.json = JSON.parse_string(FileAccess.get_file_as_string("res://arte/mundos.json"))
	var a: Dictionary = Palco.json[pk]; var tt := Dados.textura("mundo_" + pk); var nn := int(a.meio[2]) / 32; var k := b / 48.0
	for i in int(round(r.size.x / b)): g.draw_texture_rect_region(tt, Rect2(r.position.x + i * b, y - 9 * k, b, b + 9 * k), Rect2((a.meio[0] + i % nn * 32) * 3, a.meio[1] * 3, 96, minf(a.meio[3], 38) * 3))
	return y
static var halo: GradientTexture2D = null
static func _luz(g, p: Vector2, c: Color, t: float) -> void:
	if halo == null:
		halo = GradientTexture2D.new(); halo.width = 128; halo.height = 128; halo.fill = GradientTexture2D.FILL_RADIAL; halo.fill_from = Vector2(.5, .5); halo.fill_to = Vector2(1, .5)
		var d := Gradient.new(); d.offsets = PackedFloat32Array([0, .45, 1]); d.colors = PackedColorArray([Color(1, 1, 1, .34), Color(1, 1, 1, .14), Color(1, 1, 1, 0)]); halo.gradient = d
	g.draw_texture_rect(halo, Rect2(p - Vector2(t, t), Vector2(t, t) * 2), false, c)
static func _lado(g, c: Rect2, r: Rect2, x: Dictionary, cor: Color, etiqueta: String, tit: String) -> Array:
	var X := r.end.x + 26; var lw := c.end.x - X - 22; var tl := Dados.fonte.get_string_size(etiqueta, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x + 22
	g.draw_style_box(Estilo.caixa(cor.darkened(.5), cor, 2, 8), Rect2(c.end.x - tl - 18, c.position.y + 16, tl, 28)); Dados.txt(g, Vector2(c.end.x - tl * .5 - 18, c.position.y + 35), etiqueta, 14, Color.WHITE, 1, 3)
	var y: float = g._par(x.nome, Vector2(X, c.position.y + 48), lw - tl, 28, cor.lightened(.3)); if tit != "": Dados.txt(g, Vector2(X, y - 6), tit, 17, Color("e8d2ad"), 0, 5); y += 22
	return [X, lw, y]
static func _conta(g, c: Rect2) -> void: Dados.txt(g, Vector2(c.end.x - 24, c.end.y - 18), "%d / %d" % [g.it[g.aba] + 1, g._l().size()], 15, Color("e8d2ad"), 2, 4)

static func sub(g, c: Rect2, x: Dictionary) -> void:
	var lp := c.size.x * .50; var r := Rect2(c.position + Vector2(18, 18), Vector2(lp, c.size.y - 36)); var cor: Color = Chefe.LUZ_SUB[x.id]; var y := _salao(g, r, x.sala, x.w, cor.darkened(.15)); var p: String = x.id + "G_"
	var F := [["parado", "PARADO", 1.9], ["anda", "ANDANDO", 2.8], ["corre", "CORRENDO", 1.8], ["ataca", "ATACANDO", 1.6]]
	for z in [["dorme", "COCHILANDO", 2.0], ["tambor", "BATUCANDO", 2.0], ["asas", "DE ASAS ABERTAS", 2.0]]: if Dados.meta.has(p + z[0]): F.append(z)
	F += [["salta", "SALTANDO", 1.1], ["tonto", "TONTO", 1.5], ["cai", "DERROTA", 3.2]]
	var som_ := 0.0; for z in F: som_ += z[2]
	var tt := fposmod(g.t, som_); var k := 0
	while tt > F[k][2]: tt -= F[k][2]; k += 1
	var a: String = F[k][0]; var u: float = tt / F[k][2]; if not Dados.meta.has(p + a): a = "parado"
	var nq: int = Dados.meta[p + a].q.size(); var px := r.get_center().x; var py := y + 3; var dr := -1; var q := int(tt * 10)
	match a:
		"anda", "corre": var am := r.size.x * .24; var va := u * TAU; px += sin(va) * am; dr = 1 if cos(va) > 0 else -1; q = int(tt * (11 if a == "anda" else 14))
		"ataca": q = mini(nq - 1, int(u * 1.15 * nq))
		"salta": q = mini(nq - 1, int(u * nq)); py -= sin(u * PI) * 90
		"cai": q = mini(nq - 1, int(u * 1.25 * nq))
		"dorme", "parado", "tonto": q = int(tt * 8)
	var es := minf(1.55, (y - r.position.y - 30) / 165.0); _luz(g, Vector2(px, py - 70 * es), cor, 120 * es)
	if a != "cai" or u < .6: g._sombra(Vector2(px, y + 4), Chefe.CORPO_SUB[x.id][0] * .5 * es)
	Dados.sp(g, p + a, q % nq, px, py, dr, es); g._legenda(r, F[k][1])
	var L := _lado(g, c, r, x, cor, "Mundo %d" % x.w, x.titulo); var X: float = L[0]; var lw: float = L[1]; var yy: float = L[2]
	var fl: Array = Dados.falas.get(x.id, {}).get("marcos", []); if fl.size(): yy = g._par("“%s”" % fl[0], Vector2(X, yy + 14), lw, 17, Color("ffe08a"))
	yy = g._par(x.texto, Vector2(X, yy + 8), lw, 16, Color.WHITE); yy += 4
	for i in 4: Dados.ic(g, "ui_coracao", Vector2(X + 10 + i * 24, yy), 20)
	yy += 30
	for z in [["Mora em", x.casa], ["Golpes", x.golpes], ["Dica", x.dica]]: Dados.txt(g, Vector2(X, yy), z[0], 14, cor.lightened(.3), 0, 4); yy = g._par(z[1], Vector2(X + 76, yy), lw - 76, 14, Color(.92, .94, 1)) + 3
## lojista: todos os gestos da prancha dele
const GESTO := [["PARADO", 0, 12, 7.0, 2.4], ["CONVERSANDO", 12, 12, 8.0, 3.0], ["ACENANDO", 26, 10, 7.0, 1.4], ["O GESTO DE SEMPRE", 36, 12, 7.0, 1.7], ["COMEMORANDO A VENDA", 48, 6, 9.0, 2.0]]
static func lojista(g, c: Rect2, x: Dictionary) -> void:
	var r := Rect2(c.position + Vector2(18, 18), Vector2(c.size.x * .52, c.size.y - 36)); var mu := clampi(int(x.mundos[0]), 1, 10); var cor := Color(Loja.GENTE[str(x.id).trim_prefix("npg_")].cor); var y: float = g._vitrine(r, mu, cor.darkened(.15)); var som_ := 0.0; for z in GESTO: som_ += z[4]
	var tt := fposmod(g.t, som_); var k := 0
	while tt > GESTO[k][4]: tt -= GESTO[k][4]; k += 1
	var G: Array = GESTO[k]; var i: int = G[1] + int(tt * G[3]) % int(G[2]); var e := minf(1.5, (r.size.y - 90) / 215.0); g._sombra(Vector2(r.get_center().x, y + 4), 52 * e); Dados.sp(g, x.id, i, r.get_center().x, y + 4, 1, e); g._legenda(r, G[0])
	var ms: Array = x.mundos.map(func(m): return str(m)); var L := _lado(g, c, r, x, cor, "Lojista", x.sub); var X: float = L[0]; var lw: float = L[1]; var yy: float = g._par("“%s”" % x.ditos[int(g.t / 7.0) % x.ditos.size()], Vector2(X, L[2] + 16), lw, 18, Color("ffe08a"))
	Dados.txt(g, Vector2(X, yy + 12), "Lojinha " + ("do mundo " if ms.size() == 1 else "dos mundos ") + " e ".join(ms), 16, Color.WHITE, 0, 4); _conta(g, c)
static func morador(g, c: Rect2, x: Dictionary) -> void:
	if x.has("loja"): lojista(g, c, x); return
	var r := Rect2(c.position + Vector2(18, 18), Vector2(c.size.x * .52, c.size.y - 36)); var mu := clampi(int(x.mundos[0]), 1, 10); var cor := Color(Palco.FOLHA[mu][0]).lightened(.15); var y: float = g._vitrine(r, mu, cor); var A: Array = x.acoes; var D := 2.9
	var k := int(g.t / D) % A.size(); var a: String = A[k]; var tt := fposmod(g.t, D); var n: String = x.id + "_" + a; var nq: int = Dados.meta[n].q.size(); var px := r.get_center().x; var py := y + 3; var dr := 1; var q := int(tt * float(RITMO.get(a, 10.0)))
	if a in ["anda", "corre"]: var va := tt / D * TAU; px += sin(va) * r.size.x * .26; dr = 1 if cos(va) > 0 else -1
	if a == "pula": py -= absf(sin(tt * 5.0)) * 34; q = int(fposmod(tt * 5.0 / PI, 1.0) * nq)
	if a in ["come", "pega", "solta", "foto", "uiva"]: q = mini(nq - 1, int(tt * nq / (D - .25)))
	if x.voa: py -= 70 + sin(g.t * 3) * 10
	g._sombra(Vector2(px, y + 4), 34); Dados.sp(g, n, q % nq, px, py, dr, 1.35); g._legenda(r, "VOANDO" if x.voa and a == "anda" else MOV[a])
	var ms: Array = x.mundos.filter(func(m): return m < 11).map(func(m): return str(m)); var praca := " e na Praça" if 11 in x.mundos else ""; var L := _lado(g, c, r, x, cor, "Morador", "Vive " + ("no mundo " if ms.size() == 1 else "nos mundos ") + " e ".join(ms) + praca); var X: float = L[0]; var lw: float = L[1]
	var yy: float = g._par("“%s”" % x.ditos[int(g.t / 7.0) % x.ditos.size()], Vector2(X, L[2] + 16), lw, 18, Color("ffe08a")); Dados.txt(g, Vector2(X, yy + 14), "Tudo o que ele faz", 15, cor.lightened(.3), 0, 4); yy += 40; var xx := X
	for i in A.size():
		var s: String = MOV[A[i]].capitalize().to_lower(); s = s[0].to_upper() + s.substr(1); var w_ := Dados.fonte.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x + 20
		if xx + w_ > X + lw: xx = X; yy += 32
		g.draw_style_box(Estilo.caixa(cor.darkened(.35) if i == k else Color(.15, .12, .34), cor if i == k else Color(.45, .44, .7), 2, 8), Rect2(xx, yy - 18, w_, 26)); Dados.txt(g, Vector2(xx + w_ * .5, yy), s, 14, Color("ffd84a") if i == k else Color(.84, .85, .95), 1, 3); xx += w_ + 8
	_conta(g, c)
const TORRE := [["", ""], ["Tronco atirador", "bolotas"], ["Esfinge solar", "bolas de sol"], ["Dragão de gelo", "lanças de gelo"], ["Gárgula", "esferas sombrias"], ["Serpente de lava", "pedras de lava"], ["Trombeta celeste", "sopros de som"], ["Canhão de cristal", "cristais"], ["Canhão de latão", "balas em brasa"], ["Canhão das rosas", "esferas rubras"], ["Torreta neon", "descargas"]]
static func perigo(g, c: Rect2, x: Dictionary) -> void:
	var r := Rect2(c.position + Vector2(18, 18), Vector2(c.size.x * .60, c.size.y - 36)); var w: int = x.w; var cor := Color(Palco.FOLHA[w][0]).lightened(.15); var y: float = g._vitrine(r, w, cor) + 2; var q := int(g.t * 60); var tem: bool = x.flor
	# jato: o bocal respira, carrega, solta a coluna e descansa, no mesmo relógio da fase
	var jx := r.position.x + r.size.x * .17; var kj := q % 180; var cj: Color = Jogo.COR_JT[w]
	if kj >= 125: _luz(g, Vector2(jx, y - 90), cj, 110)
	Dados.jorra(g, w, kj, q, jx, y + 9, 1, 1.0)
	# canhão: junta força, cospe a bala com carinha e volta
	var cx := r.position.x + r.size.x * .42; var kc := 150 - q % 150; var nc := "canz_%d_" % w
	var fc: Array = [nc + "t", (150 - kc) / 4] if kc > 114 else ([nc + "c", (50 - kc) / 5] if kc < 50 else [nc + "v", q / 7]); Dados.sp(g, "tr_%d_p" % w, 0, cx, y - 20, 1, 1.15); Dados.sp(g, fc[0], fc[1], cx, y - 17, -1, 1.2); Dados.sp(g, "tr_%d_f" % w, 0, cx, y - 20, 1, 1.15)
	var vb := (150 - kc) * 4.2; var bx := cx + 52 + vb; var by: float = y - 17 - [0, 45, 44, 39, 33, 40, 45, 39, 40, 35, 35][w] * 1.2
	if bx < r.end.x - 30: Dados.sp(g, "canp_%d" % w, q / 4, bx, by, -1, 1.2)
	# espinhos do mundo, e a flor onde ela nasce
	var me := "esp18_%d_v" % w
	for i in 2: Dados.sp(g, me, q / (5 if w in [6, 10] else 7), r.position.x + r.size.x * (.64 if tem else .78) + (i - .5) * 88 * 1.1 * .96, y + 3, 1, .98)
	if tem:
		var kf := q % 300; var nf := "florespinho_v"; var qf := q / 6
		if kf > 170 and kf < 194: nf = "florespinho_m" if kf < 179 else "gorda_e"; qf = (kf - 170) / 3 if kf < 179 else mini(5, (kf - 179) / 3)
		elif kf >= 194 and kf < 250: nf = "gorda_m"; qf = q / 5; if kf % 20 > 7: nf = "gorda_s"; qf = (kf / 20 % 4) * 4 + mini(3, (kf % 20 - 8) / 3)
		elif kf >= 250 and kf < 280: nf = "florespinho_a"; qf = mini(5, (kf - 250) / 5)
		Dados.sp(g, nf, qf, r.position.x + r.size.x * .875, y + 4, 1, 1.05)
		if kf >= 176 and kf < 276: # as raízes que prendem a planta, arrebentando uma a cada golpe
			for z in range(4, -1, -1):
				var quebra_ := 200 + z * 11; var i_ := (kf - quebra_) / 2; if kf < 180 + z * 3: continue
				if kf >= quebra_: if i_ < Dados.meta["rz%d_s" % z].q.size(): Dados.sp(g, "rz%d_s" % z, i_, r.position.x + r.size.x * .875, y + 5, 1, .92)
				elif kf < 190 + z * 3: Dados.sp(g, "rz%d_e" % z, (kf - 180 - z * 3) / 2, r.position.x + r.size.x * .875, y + 5, 1, .92)
				else: Dados.sp(g, "rz%d_p" % z, q / 7 + z, r.position.x + r.size.x * .875, y + 5, 1, .92)
	if x.luz: # ponte das lâmpadas: os dois suportes acendem e o raio nasce dos lados
		var kl := q % 260; var pa := r.position.x + r.size.x * .50; var pb := pa + 150.0; var py_ := r.position.y + r.size.y * .40; var on := kl > 70; var m: Dictionary = Dados.meta.el_raio; var u_ := clampf((kl - 78) / 14.0, 0, 1)
		if on and u_ > 0:
			var ga: Array = m.q[(q / 3) % m.q.size()]; var xx := pa + 4.0
			while xx < pb - 4.0:
				var cc := minf(48.0, pb - 4.0 - xx); var ce := xx + cc * .5
				if minf(ce - pa, pb - ce) <= 75.0 * u_ + 24: g.draw_texture_rect_region(Dados.fo(m.folha), Rect2(xx, py_ - 14 * m.k, cc, ga[3] * m.k), Rect2(ga[0], ga[1], cc / float(m.k), ga[3]))
				xx += 48.0
			_luz(g, Vector2((pa + pb) * .5, py_), Color(.5, .86, 1), 110)
		for s_ in [[pa + 5.0, 1], [pb - 5.0, -1]]: Dados.sp(g, "el_on" if on else "el_off", q / 4, s_[0], py_, s_[1], 1.0)
	g._legenda(r, "NASCENTE DE " + JATO[w].to_upper() if kj >= 125 else ("CANHÃO ATIRANDO" if kc > 110 else "CUIDADO ONDE PISA"))
	var L := _lado(g, c, r, x, cor, "Mundo %d" % w, ""); var X: float = L[0]; var lw: float = L[1]; var yy: float = L[2] - 6
	var T: Array = [["Nascente de " + JATO[w], Nascente.FAZ[w] + " Borbulha antes de jorrar."], [TORRE[w][0], "Junta força e atira " + TORRE[w][1] + ". Pule por cima ou passe logo depois do tiro."], ["Espinhos", "Machucam de qualquer lado. Só a forma Blindada pisa neles."]] + ([["Flor carnívora", "Engole quem encosta e se amarra com raízes. Cada aperto de pular ou socar arrebenta uma: na quinta ela cospe você."]] if tem else []) + ([["Ponte das lâmpadas", "Acerte a lâmpada com raio: o raio liga os suportes e vira chão."]] if x.luz else [])
	var ap := 1.0 if T.size() < 4 else (.86 if T.size() == 4 else .74) # cinco textos cabem na mesma ficha
	for z in T:
		Dados.txt(g, Vector2(X, yy), z[0], int(18 * ap), cor.lightened(.3), 0, 5); yy = g._par(z[1], Vector2(X, yy + 24 * ap), lw, maxi(12, int(15 * ap)), Color(.94, .95, 1)) + 12 * ap * ap
	if T.size() < 5: _conta(g, c) # com cinco textos a ficha vai até embaixo; as bolinhas já dizem a página
## castelo ou forte: por fora, o salão e, nos castelos, o trono com o dono sentado
static func casa(g, c: Rect2, x: Dictionary) -> void:
	var r := Rect2(c.position + Vector2(18, 18), Vector2(c.size.x * .62, c.size.y - 36)); var cast: bool = x.tipo == "castelo"; var D := 5.0; var k := int(g.t / D) % (3 if cast else 2); var cor := Color(Palco.FOLHA[x.w][0]).lightened(.1); var fx_ := minf(1, fposmod(g.t, D) * 3); var leg := "POR FORA"
	if k == 0:
		g._vitrine(r, x.w, cor); var m: Dictionary = Dados.meta[x.fora]; var qa: Array = m.q[0]; var e: float = minf((r.size.y - 30) / (qa[3] * m.k), (r.size.x - 40) / (qa[2] * m.k))
		Dados.sp(g, x.fora, 0, r.get_center().x + (qa[4] - qa[2] * .5) * m.k * e, r.end.y - 8 - (qa[3] - qa[5]) * m.k * e, 1, e)
	elif k == 1:
		var y := _salao(g, r, x.sala, x.w, cor); leg = "SALÃO"
		if not cast: var p: String = x.dono + "G_anda"; var va := fposmod(g.t, D) / D * TAU; var px := r.get_center().x + sin(va) * r.size.x * .28; g._sombra(Vector2(px, y + 4), 44); Dados.sp(g, p, int(g.t * 11), px, y + 3, 1 if cos(va) > 0 else -1, 1.1)
	else:
		var y := _salao(g, r, x.sala, x.w, cor); leg = "TRONO"; var px := r.get_center().x; var e := minf(1.45, (y - r.position.y - 20) / 270.0); _luz(g, Vector2(px, y - 120 * e), Color(Trono.Q[x.dono].cor), 190 * e); g._sombra(Vector2(px, y + 4), 90 * e)
		Dados.sp(g, "trono_" + x.dono, 0, px, y + 6, 1, e); Dados.sp(g, x.dono + "_senta", int(g.t * 7.5) % 8, px, y + 3, -1, e); if Dados.meta.has("trono_" + x.dono + "_f"): Dados.sp(g, "trono_" + x.dono + "_f", 0, px, y + 6, 1, e)
	if fx_ < 1: g.draw_rect(r, Color(.04, .02, .10, 1 - fx_))
	g._legenda(r, leg); var dono: String = Chefe.TAB[x.dono][0] if cast else Chefe.MINI[x.dono][0]; var L := _lado(g, c, r, x, cor, "Mundo %d" % x.w, ("Dono: " if cast else "Guardião: ") + dono); var X: float = L[0]; var lw: float = L[1]
	var yy: float = g._par(CASA[x.id], Vector2(X, L[2] + 18), lw, 17, Color.WHITE) + 10; var v := ["Por fora", "Salão"] + (["Trono"] if cast else [])
	for i in v.size(): g.draw_circle(Vector2(X + 8, yy + i * 30 - 5), 6 if i == k else 4, Estilo.OURO if i == k else Color(.6, .6, .85)); Dados.txt(g, Vector2(X + 24, yy + i * 30), v[i], 16, Color("ffe08a") if i == k else Color(.8, .82, .95), 0, 4)
	_conta(g, c)
const CASA := {
	"forte1": "Uma torre que cresceu dentro de um cogumelo gigante. As paredes guardam frascos de esporos, e a lareira nunca apaga porque ninguém lembra de apagar.",
	"castelo1": "O Rei do Caps Lock mandou fazer um estúdio que grita. As caixas de som são maiores que as janelas.",
	"forte2": "Academia e tumba no mesmo lugar. Os faraós deixaram o ouro; o Escaravelho trouxe os halteres.",
	"castelo2": "Uma pirâmide que ensina a vender pirâmides. Cada tijolo foi pago em doze vezes.",
	"forte3": "Quartel de gelo com mapa de batalha na parede. Todas as setas do mapa apontam para a geladeira.",
	"castelo3": "Quatro torres, quatro estações, nenhuma previsão certa. Leve casaco e chapéu de praia.",
	"forte4": "O sino parou de tocar há cem anos. O coveiro continua ouvindo.",
	"castelo4": "Um arquivo debaixo das raízes, com uma pasta para cada desconfiança. Falta espaço.",
	"forte5": "Uma forja com cara de quadra de ensaio. A lava marca o ritmo.",
	"castelo5": "Um coliseu dentro de uma caldeira. A plateia assiste de longe, e faz bem.",
	"forte6": "O antigo Templo dos Ventos, agora com favos dourados até no corrimão. A guarda troca de turno zumbindo.",
	"castelo6": "Um santuário cor-de-rosa nas nuvens, com espelho em todos os cantos e luz boa em todos eles.",
	"forte7": "Um ringue no meio de uma catedral de ametista. O cinturão fica pendurado para todo mundo ver.",
	"castelo7": "Cada palavra dita aqui volta mais alta. Por isso o dono nunca esquece uma crítica.",
	"forte8": "A ponte abre na hora certa, fecha na hora certa e reclama de quem chega na hora errada.",
	"castelo8": "Uma fundição que monta robôs que montam robôs. Ninguém sabe onde fica o botão de parar.",
	"forte9": "Aqui ficavam os retratos dos campeões. Sobrou a espada de um deles, e quem a segura.",
	"castelo9": "O trono da Feiticeira Tiktoker, de onde ela via todas as telas ao mesmo tempo.",
	"castelo10": "A cobertura de onde o Senhor TikTreta olha a cidade. Lá em cima não chega barulho, só notificação."}
