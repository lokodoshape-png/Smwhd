extends Node
## Dados globais: sprites, mundos, progresso salvo e ajustes.
var meta := {}; var folha := {}; var ceus := {}; var tex := {}; var fonte: Font; var jog := {}; var vaga := -1; var teste := false
var aj := {"musica": .7, "efeitos": .8, "toque": 1.0, "opaco": .55, "auto": false, "tela": false, "tremor": true, "visual": true, "pad": 0, "filtro": 1, "xbrz": false}
const MUNDOS := [["Colinas Verdes", "colinas", "guardiao", "cogumelo"], ["Deserto Dourado", "deserto", "escorpiao_rei", "escaravelho"], ["Reino Congelado", "gelo", "dragao", "pinguim"], ["Floresta Assombrada", "sombra", "fantasma_rei", "lanterna"], ["Reino Vulcânico", "lava", "touro", "caranguejo"], ["Ilhas Celestiais", "ceu", "tempestade", "abelha"], ["Reino dos Cristais", "cristal", "golem", "quartzo"], ["Fortaleza Mecânica", "metal", "imperador", "vigia"], ["Estúdio das Trevas", "final", "soberano", "cavaleiro"], ["Neon TikCity", "cyber", "tiktreta", "cbtanque"]]
const ABRE := {1: [2], 2: [3, 14], 3: [4], 14: [], 4: [5], 5: [6], 6: [7], 7: [8], 8: [9], 9: [10], 10: [], 11: [6], 12: [13, 9], 13: []}
const SECRETO := {4: 11, 7: 12}
const TIPO := {1: "fase", 2: "fase", 3: "caverna", 4: "fase", 5: "forte", 6: "fase", 7: "casa", 8: "fase", 9: "ar", 10: "castelo", 11: "secreta", 12: "secreta", 13: "bonus", 14: "fase"}
## o mundo 10 é uma linha de 8 fases: a saída comum não abre nada; só o portal secreto libera a próxima
const TIPO10 := {1: "fase", 2: "fase", 3: "fase", 4: "fase", 5: "fase", 6: "fase", 7: "fase", 8: "castelo"}
func tipos(m: int) -> Dictionary: return TIPO if m < 10 else TIPO10
func viz_abre(m: int) -> Dictionary: return ABRE if m < 10 else {1: [2], 2: [3], 3: [4], 4: [5], 5: [6], 6: [7], 7: [8]}
func secretas(m: int) -> Array: return SECRETO.keys() if m < 10 else [1, 2, 3, 4, 5, 6, 7]
func _ready() -> void:
	meta = JSON.parse_string(FileAccess.get_file_as_string("res://arte/sprites.json")); ceus = JSON.parse_string(FileAccess.get_file_as_string("res://arte/ceus.json"))
	falas = JSON.parse_string(FileAccess.get_file_as_string("res://fases/falas.json"))
	teste = OS.get_cmdline_user_args().has("--robo")
	if DisplayServer.get_name() != "headless" or OS.get_cmdline_user_args().has("--fluxo"):
		for g in ["heroi", "inimigos", "cenario", "itens", "novos", "efeitos"]: folha[g] = load("res://arte/%s.png" % g)
	fonte = load("res://arte/fonte.ttf"); _le_aj(); nova(-1, false)
var fundos := {}
var falas := {}
## folha de sprites; as dos chefes (mestres/...) só entram na memória quando aparecem
func fo(n: String) -> Texture2D:
	if folha.has(n) or folha.is_empty(): return folha.get(n)
	var ms := folha.keys().filter(func(z): return z.begins_with("mestres/")); if ms.size() > 8: folha.erase(ms[0])
	folha[n] = load("res://arte/%s.png" % n); return folha[n]
## paisagem de um lugar (arquivo webp próprio, fora do importador, para o jogo ficar leve)
func fundo(n: String) -> Texture2D:
	if not fundos.has(n):
		if fundos.size() > 3: fundos.clear()
		var c := "res://fundos/%s.fundo" % n; var t: Texture2D = null
		if not FileAccess.file_exists(c) and "_" in n and n[0].is_valid_int(): c = "res://fundos/%s_%d.fundo" % [n[0], (int(n.split("_")[1]) - 1) % (3 if FileAccess.file_exists("res://fundos/%s_3.fundo" % n[0]) else 2) + 1] # outra paisagem do mesmo mundo
		if FileAccess.file_exists(c):
			var im := Image.new()
			if im.load_webp_from_buffer(FileAccess.get_file_as_bytes(c)) == OK: t = ImageTexture.create_from_image(im)
		fundos[n] = t
	return fundos[n]
func textura(n: String) -> Texture2D:
	if not tex.has(n):
		if tex.size() > 80: tex.clear()
		tex[n] = load("res://arte/%s.png" % n)
	return tex[n]
## pontos da tela por unidade do jogo: os sprites param sempre num ponto inteiro, para o movimento não borrar
var px := 0.0
## desenha um sprite com o pivô nos pés
var roupa := "" # "nv_" enquanto o Ricky Nuvem é desenhado: troca cada pose pela versão com roupa de nuvem
var grava := false; var visto_sp := {}; var visto_som := {} # só nos testes: anota cada desenho usado
## a capa balança em todo desenho do Riky de capa, no ritmo de cada pose; no jogo pausado, para
var parou := -1; var sem_vento := false
func vento(m: Dictionary) -> int: return (parou if parou >= 0 else Time.get_ticks_msec()) / int(m.ms)
func sp(ci: CanvasItem, nome: String, i: int, x: float, y: float, dir := 1.0, esc := 1.0, cor := Color.WHITE, rot := 0.0, sy := 1.0) -> void:
	if roupa != "" and meta.has(roupa + nome): nome = roupa + nome
	if not meta.has(nome) or folha.is_empty(): return
	if grava: visto_sp[nome] = true
	var m: Dictionary = meta[nome]; var q: Array = m.q[i % m.q.size()]; var fl: String = m.folha
	if m.has("f") and not sem_vento: var fr: Array = m.f[i % m.q.size()]; q = fr[vento(m) % fr.size()]; fl = m.ff
	if px > 0: x = roundf(x * px) / px; y = roundf(y * px) / px
	if m.has("vivo"): _vivas(ci, m, i, Transform2D(rot, Vector2(float(m.k) * esc * dir, float(m.k) * esc * sy), 0, Vector2(x, y)), cor, true)
	ci.draw_set_transform(Vector2(x, y), rot, Vector2(float(m.k) * esc * dir, float(m.k) * esc * sy)); ci.draw_texture_rect_region(fo(fl), Rect2(-q[4], -q[5], q[2], q[3]), Rect2(q[0], q[1], q[2], q[3]), cor); ci.draw_set_transform(Vector2.ZERO)
	if m.has("vivo"): _vivas(ci, m, i, Transform2D(rot, Vector2(float(m.k) * esc * dir, float(m.k) * esc * sy), 0, Vector2(x, y)), cor, false); ci.draw_set_transform(Vector2.ZERO)
## boca do mundo + jato saindo de DENTRO dela: a boca inteira, o jato cortado na linha da boca e a borda da frente por cima
## kj: relógio de 0 a 179 (90 a 124 avisa, 125 a 179 jorra)
const CAI := [1, 2, 3, 4] # água, areia, gelo e gosma voltam para o buraco; fogo, vento, cristal, vapor e raio se soltam e somem no ar
## a nascente mora dentro do terreno: boca afundada no chão, o que escorre pela frente e as peças do mundo dos dois lados (lados: 1 esquerda, 2 direita)
func jorra(ci: CanvasItem, w: int, kj: int, rel: int, x: float, y: float, d := 1.0, esc := 1.0, lados := 3, teto := 999.0) -> void:
	_corte = teto; _jorra(ci, w, kj, rel, x, y, d, esc); var b := "bo%d_" % w
	if meta.has(b + "s"): sp(ci, b + "s", rel / (6 if kj < 90 else 4), x, y, 1, esc)
	var tr := lados & 4 # algumas nascentes trocam as peças de lado e viram o desenho, para não repetir o arranjo
	if lados & 1: sp(ci, b + ("e1" if tr else "e0"), 0, x - (36 if lados & 8 else 40) * esc, y + 3 * esc, -1 if tr else 1, esc)
	if lados & 2: sp(ci, b + ("e0" if tr else "e1"), 0, x + (43 if lados & 8 else 39) * esc, y + 3 * esc, -1 if tr else 1, esc)
var _corte := 999.0 # altura livre até o teto
func _jorra(ci: CanvasItem, w: int, kj: int, rel: int, x: float, y: float, d: float, esc: float) -> void:
	var b := "bo%d_" % w; var j := "jn%d_" % w; var bc: Array = meta[b + "t"].boca; var bx := x + float(bc[0]) * esc; var by := y - (float(bc[1]) - 1.5) * esc; var alto := 174.0
	if kj < 90: sp(ci, b + "v", rel / 7, x, y, 1, esc); return
	if kj < 125:
		sp(ci, b + "c", mini(7, (kj - 90) * 8 / 35), x, y, 1, esc); var f_ := (kj - 90) / 35.0
		if kj > 100: _jn(ci, j + "b", rel / 3, bx, by, d, alto - (5.0 + 15.0 * f_) * (.45 + .55 * absf(sin(kj * .42))), esc); sp(ci, b + "f", 0, x, y, 1, esc) # borbulha na beira antes de jorrar
		return
	var t := kj - 125; sp(ci, b + ("t" if t < 50 else "v"), rel / 3, x, y, 1, esc)
	if t < 9: _jn(ci, j + "b", rel / 3, bx, by, d, alto * pow(1.0 - (t + 1) / 9.0, 2.0), esc)
	elif t < 44: _jn(ci, j + "b", rel / 3, bx, by, d, 3.0 + 3.0 * sin(t * .5), esc)
	elif w in CAI: _jn(ci, j + "b", rel / 3, bx, by, d, alto * pow((t - 43) / 11.0, 1.7), esc)
	else: _jn(ci, j + "m", mini(5, (t - 44) / 2), bx, by, d, 0, esc)
	sp(ci, b + "f", 0, x, y, 1, esc)
func _jn(ci: CanvasItem, nome: String, i: int, x: float, y: float, d: float, desce: float, esc: float) -> void:
	if not meta.has(nome) or folha.is_empty(): return
	if grava: visto_sp[nome] = true
	var m: Dictionary = meta[nome]; var q: Array = m.q[i % m.q.size()]; var k: float = float(m.k) * esc; var s := roundf(desce / float(m.k)); var h := minf(float(q[3]), float(q[5]) - s)
	var c := maxf(0.0, ceilf(float(q[5]) - s - (_corte + 2.0) / float(m.k))); h -= c # o que passaria do teto não aparece
	if h < 1: return
	ci.draw_set_transform(Vector2(x, y), 0, Vector2(k * d, k)); ci.draw_texture_rect_region(fo(m.folha), Rect2(-q[4], -(float(q[5]) - s) + c, q[2], h), Rect2(q[0], q[1] + c, q[2], h)); ci.draw_set_transform(Vector2.ZERO)
## partes vivas: fogo, lava, capa, cabelo. Cada camada tem relógio próprio e continua viva com o corpo parado.
## no cadastro do sprite: vivo = [{n: sprite da camada, atras, fps, vento: quanto deita com a velocidade, ps: [[x, y, giro] por quadro do corpo]}] ou {n, pulso} para brilho por cima
var embalo := 0.0 # velocidade de quem está sendo desenhado (quem chama avisa; volta a zero sozinho)
var deita := {}; var relogio := -1.0 # filme de teste manda a hora
func _vivas(ci: CanvasItem, m: Dictionary, i: int, base: Transform2D, cor: Color, atras: bool) -> void:
	var t := relogio if relogio >= 0 else Time.get_ticks_msec() * .001; var p := base.origin; var dir := -1.0 if base.determinant() < 0 else 1.0
	for v in m.vivo:
		if bool(v.get("atras", 0)) != atras or not meta.has(v.n): continue
		var mv: Dictionary = meta[v.n]; var nq: int = mv.q.size(); var q: Array; var c := cor; var local := Transform2D.IDENTITY
		if v.has("pulso"): # mesma pose do corpo, acendendo e apagando como brasa
			q = mv.q[i % nq]; var b := .5 + .5 * sin(t * 3.4 + p.x * .01) * (.75 + .25 * sin(t * 11.0)); c = Color(cor.r * 1.9, cor.g * 1.7, cor.b * 1.3, cor.a * (.12 + .50 * b))
		else:
			var ps: Array = v.ps[i % v.ps.size()]; q = mv.q[int(t * float(v.get("fps", 10)) + p.y * .01) % nq]
			var ch := "%s%d" % [v.n, ci.get_instance_id()]; var alvo := clampf(-embalo * dir * float(v.get("vento", 0.0)), -.5, .5); deita[ch] = lerpf(float(deita.get(ch, 0.0)), alvo, .12); local = Transform2D(float(ps[2]) + float(deita[ch]) + sin(t * 2.3) * .03, Vector2.ONE, 0, Vector2(ps[0], ps[1]))
		ci.draw_set_transform_matrix(base * local); ci.draw_texture_rect_region(fo(mv.folha), Rect2(-q[4], -q[5], q[2], q[3]), Rect2(q[0], q[1], q[2], q[3]), c)
	if not atras: embalo = 0.0
## desenha centrado numa caixa
func ic(ci: CanvasItem, nome: String, c: Vector2, alt: float, cor := Color.WHITE, i := 0) -> void:
	if alt <= 44 and i == 0 and meta.has("mi_" + nome): nome = "mi_" + nome # versão miúda, na grade do jogo
	elif nome == "st_engrenagem": nome = "ui_ajustes"
	var m: Dictionary = meta[nome]; var q: Array = m.q[i]; var k := alt / float(q[3]); var s := Vector2(q[2], q[3]) * k; ci.draw_texture_rect_region(fo(m.folha), Rect2(c - s * .5, s), Rect2(q[0], q[1], q[2], q[3]), cor)
func txt(ci: CanvasItem, p: Vector2, s: String, tam := 20, cor := Color.WHITE, al := 0, borda := 5) -> void:
	var l := fonte.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x; p.x -= l * .5 * al; ci.draw_string_outline(fonte, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, borda, Color(.08, .05, .12, cor.a)); ci.draw_string(fonte, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, cor)
## título em letra de pixel com relevo: sombra, lateral escura e frente clara
func tit(ci: CanvasItem, p: Vector2, s: String, tam: int, a := 1.0, frente_ := Color("ffe27a"), lado := Color("d9791c")) -> void:
	var l := fonte.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x; p.x -= l * .5; var u := maxf(1.5, tam / 24.0); var b := int(maxf(6, tam * .28))
	ci.draw_string_outline(fonte, p + Vector2(0, u * 2.4), s, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, b, Color(.10, .05, .13, a)); ci.draw_string_outline(fonte, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, b, Color(.10, .05, .13, a))
	for z in 3: ci.draw_string(fonte, p + Vector2(0, u * (2.4 - z * .8)), s, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, Color(lado.darkened(.25 - z * .12), a))
	ci.draw_string(fonte, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, Color(frente_, a))
## quebra o texto em linhas de tamanho parecido, sem deixar uma palavra sozinha no fim
func quebra(s: String, tam: int, larg: float) -> Array:
	var tot := fonte.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x; var n := maxi(1, ceili(tot / larg)); var alvo := minf(larg, tot / n * 1.10 + tam); var o := []; var a := ""
	for w in s.split(" "):
		var t: String = (a + " " + w) if a != "" else w
		if a != "" and fonte.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x > (alvo if o.size() < n - 1 else larg): o.append(a); a = w
		else: a = t
	if a != "": o.append(a)
	return o
## maior tamanho de letra que cabe na largura
func cabe(s: String, tam: int, larg: float) -> int:
	while tam > 9 and fonte.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x > larg: tam -= 1
	return tam
# ---- progresso
func nova(v: int, grava := true) -> void:
	vaga = v; jog = Salvos.vazio(); jog.abertas[jog.onde] = true
	if grava: salva()
func continua(v: int) -> bool:
	var d = Salvos.le(v)
	if d == null: return false
	vaga = v; jog = d; return true
func salva() -> bool: return true if teste or vaga < 0 else Salvos.grava(vaga, jog)
func _le_aj() -> void:
	if FileAccess.file_exists("user://ajustes.json"):
		var d = JSON.parse_string(FileAccess.get_file_as_string("user://ajustes.json"))
		if d is Dictionary: for k in d: if aj.has(k) and (typeof(aj[k]) == typeof(d[k]) or typeof(aj[k]) in [TYPE_INT, TYPE_FLOAT] and typeof(d[k]) in [TYPE_INT, TYPE_FLOAT]): aj[k] = d[k]
	aplica()
func salva_aj() -> void: var a := FileAccess.open("user://ajustes.json", FileAccess.WRITE); a.store_string(JSON.stringify(aj)); a.close(); aplica()
func aplica() -> void:
	if OS.has_feature("pc") and not teste and DisplayServer.get_name() != "headless": DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if aj.tela else DisplayServer.WINDOW_MODE_WINDOWED)
## conclui uma fase; devolve as que abriram
func conclui(id: String, seg: bool, mascara: int) -> Array:
	if not "-" in id:
		jog.feitas[id] = true; jog.joias[id] = int(jog.joias.get(id, 0)) | mascara; jog.marco = {}; salva(); return []
	jog.marco = {} # fase vencida: os checkpoints voltam ao começo
	var p := id.split("-"); var m := int(p[0]); var n := int(p[1]); var novas := []
	if seg: jog.segredos[id] = true
	else: jog.feitas[id] = true
	jog.joias[id] = int(jog.joias.get(id, 0)) | mascara
	var alvo: Array = ([SECRETO[n]] if seg else ABRE[n]) if m < 10 else ([n + 1] if seg and n < 8 else [])
	var ids := alvo.map(func(a): return "%d-%d" % [m, a])
	if m == 10 and n == 8: jog.verdadeiro = true
	if n == 10 and not seg and m < 9: ids.append("%d-1" % (m + 1))
	for i in ids:
		if not jog.abertas.has(i): jog.abertas[i] = true; novas.append(i)
	salva(); return novas
func total_joias() -> int:
	var s := 0
	for k in jog.joias: var v := int(jog.joias[k]); s += (v & 1) + ((v >> 1) & 1) + ((v >> 2) & 1)
	return s
