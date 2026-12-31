class_name Controle extends RefCounted
## Sabe com o que o jogador está jogando (teclado, toque ou controle) e desenha o ícone certo do botão.
## Modelos: Xbox, PlayStation e Nintendo, reconhecidos pelo nome do aparelho ou escolhidos nas opções.
static var uso := ""; static var nome := ""
const TECLA := {"ok": "Enter", "voltar": "Esc", "pular": "Espaço", "acao": "X", "troca": "C", "especial": "V", "pausa": "Esc", "excluir": "Del", "copiar": "C", "dir": "+", "mundos": "Q/E", "segredos": "X", "colecao": "C", "start": "Enter", "opcoes": "O"}
const BOTAO := {"ok": "A", "voltar": "B", "pular": "A", "acao": "X", "troca": "Y", "especial": "RB", "pausa": "S", "excluir": "Y", "copiar": "X", "dir": "D", "mundos": "LR", "segredos": "X", "colecao": "Y", "start": "S", "opcoes": "S"}
static func ouve(e: InputEvent) -> void:
	if (e is InputEventJoypadButton or e is InputEventJoypadMotion) and not e.device in Toque.pads: return
	if e is InputEventJoypadButton or (e is InputEventJoypadMotion and absf(e.axis_value) > .5): uso = "pad"; nome = Input.get_joy_name(e.device)
	elif e is InputEventKey and e.pressed: uso = "teclado"
	elif e is InputEventScreenTouch and e.pressed: uso = "toque"
static func atual() -> String:
	if uso != "": return uso
	if not Toque.pads.is_empty(): return "pad"
	return "toque" if DisplayServer.is_touchscreen_available() else "teclado"
static func de_nome(n: String) -> String:
	var s := n.to_lower()
	for p in ["xbox", "xinput", "x-box", "microsoft"]: if p in s: return "xbox"
	for p in ["playstation", "dualshock", "dualsense", "sony", "ps3", "ps4", "ps5"]: if p in s: return "ps"
	for p in ["nintendo", "switch", "joy-con", "joycon", "pro controller"]: if p in s: return "nintendo"
	return "ps" if s.strip_edges() == "wireless controller" else "xbox"
static func modelo() -> String:
	var i := int(Dados.aj.get("pad", 0)); return ["", "xbox", "ps", "nintendo"][i] if i > 0 else de_nome(nome)
static func start() -> String:
	match atual():
		"pad": return {"xbox": "APERTE MENU", "ps": "APERTE OPTIONS", "nintendo": "APERTE  +"}[modelo()]
		"toque": return "TOQUE PARA COMEÇAR"
	return "APERTE ENTER"
static func _larg(a: String, r: float) -> float:
	if atual() == "pad": return r * (4.6 if BOTAO[a] == "LR" else 2.0)
	return maxf(r * 2, Dados.fonte.get_string_size(TECLA[a], HORIZONTAL_ALIGNMENT_LEFT, -1, int(r * 1.05)).x + r * 1.1) if a != "dir" else r * 2.3
## desenha o botão; p é o centro. Devolve a largura usada
static func icone(ci: CanvasItem, a: String, p: Vector2, r := 13.0) -> float:
	var w := _larg(a, r)
	if atual() != "pad": _tecla(ci, a, p, r, w); return w
	var b: String = BOTAO[a]; var m := modelo(); var fundo := Color(.10, .10, .15)
	if b == "LR":
		for s in 2:
			var q := p + Vector2((s * 2 - 1) * r * 1.2, 0); ci.draw_style_box(Estilo.caixa(fundo, Color(.75, .78, .9), 2, 6), Rect2(q - Vector2(r * 1.08, r * .8), Vector2(r * 2.16, r * 1.6))); Dados.txt(ci, q + Vector2(0, r * .36), ([["LB", "RB"], ["L1", "R1"], ["L", "R"]][["xbox", "ps", "nintendo"].find(m)])[s], int(r * 1.0), Color.WHITE, 1, 0)
		return w
	if b == "RB":
		ci.draw_style_box(Estilo.caixa(fundo, Color(.75, .78, .9), 2, 6), Rect2(p - Vector2(r * 1.08, r * .8), Vector2(r * 2.16, r * 1.6))); Dados.txt(ci, p + Vector2(0, r * .36), {"xbox": "RB", "ps": "R1", "nintendo": "R"}[m], int(r), Color.WHITE, 1, 0); return w
	ci.draw_circle(p + Vector2(0, r * .12), r + 1.5, Color(0, 0, .05, .55)); ci.draw_circle(p, r, Color(.88, .89, .95)); ci.draw_circle(p, r - 1.6, fundo)
	if b == "D":
		for v in [Vector2(r * .34, r * .78), Vector2(r * .78, r * .34)]: ci.draw_rect(Rect2(p - v, v * 2), Color(.88, .89, .95))
		return w
	if b == "S":
		if m == "nintendo": ci.draw_rect(Rect2(p - Vector2(r * .5, r * .14), Vector2(r, r * .28)), Color.WHITE); ci.draw_rect(Rect2(p - Vector2(r * .14, r * .5), Vector2(r * .28, r)), Color.WHITE)
		else: for i in 3: ci.draw_rect(Rect2(p + Vector2(-r * .45, (i - 1) * r * .32 - r * .07), Vector2(r * .9, r * .15)), Color.WHITE)
		return w
	if m == "ps":
		var c: Color = {"A": Color("8fb4ff"), "B": Color("ff7a86"), "X": Color("f0a0e0"), "Y": Color("6fe0b8")}[b]; var k := r * .46; var l := r * .17
		match b:
			"A": ci.draw_line(p + Vector2(-k, -k), p + Vector2(k, k), c, l, true); ci.draw_line(p + Vector2(k, -k), p + Vector2(-k, k), c, l, true)
			"B": ci.draw_arc(p, k * 1.12, 0, TAU, 28, c, l, true)
			"X": ci.draw_rect(Rect2(p - Vector2(k, k) * .95, Vector2(k, k) * 1.9), c, false, l)
			"Y": var t := PackedVector2Array([p + Vector2(0, -k * 1.15), p + Vector2(k * 1.1, k * .75), p + Vector2(-k * 1.1, k * .75), p + Vector2(0, -k * 1.15)]); ci.draw_polyline(t, c, l, true)
		return w
	var le: String = b if m == "xbox" else {"A": "B", "B": "A", "X": "Y", "Y": "X"}[b]; var co: Color = {"A": Color("7ee05a"), "B": Color("ff6a5c"), "X": Color("5cb8ff"), "Y": Color("ffd83a")}[b] if m == "xbox" else Color.WHITE
	Dados.txt(ci, p + Vector2(0, r * .46), le, int(r * 1.32), co, 1, 0); return w
## botão que usa o poder guardado: LB, L1 ou L no controle, C no teclado
static func troca(ci: CanvasItem, p: Vector2) -> void:
	var s: String = {"xbox": "LB", "ps": "L1", "nintendo": "L"}[modelo()] if atual() == "pad" else TECLA.troca; var w := 26.0 if s.length() > 1 else 18.0; var r := Rect2(p - Vector2(w * .5, 8), Vector2(w, 16)); ci.draw_rect(r.grow(1.5), Color("1b0f1e")); ci.draw_rect(r, Color("e6e9f2")); ci.draw_rect(Rect2(r.position + Vector2(0, 13), Vector2(w, 3)), Color("9aa6c4")); Dados.txt(ci, p + Vector2(0, 4), s, 13, Color("2a2030"), 1, 0)
static func _tecla(ci: CanvasItem, a: String, p: Vector2, r: float, w: float) -> void:
	ci.draw_style_box(Estilo.caixa(Color(.30, .31, .42), Color(.10, .09, .18), 1, 6), Rect2(p + Vector2(-w * .5, -r + 3), Vector2(w, r * 2))); ci.draw_style_box(Estilo.caixa(Color(.93, .94, 1), Color(.10, .09, .18), 1, 6), Rect2(p + Vector2(-w * .5, -r), Vector2(w, r * 2 - 2)))
	if a == "dir": for i in 4: var v := Vector2.RIGHT.rotated(i * PI / 2); var n := v.orthogonal() * r * .22; ci.draw_colored_polygon(PackedVector2Array([p + v * r * .72, p + v * r * .32 + n, p + v * r * .32 - n]), Color(.15, .12, .28))
	else: Dados.txt(ci, p + Vector2(0, r * .34), TECLA[a], int(r * 1.05), Color(.15, .12, .28), 1, 0)
## linha de dicas: lista de [ação, texto]; al 0 = começa em p, 1 = centrada em p. No toque não desenha nada.
static func linha(ci: CanvasItem, p: Vector2, l: Array, tam := 15, al := 1, r := 13.0) -> void:
	if atual() == "toque": return
	var tot := 0.0; for i in l: tot += _larg(i[0], r) + 7 + Dados.fonte.get_string_size(i[1], HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x + 20
	var x := p.x - ((tot - 20) * .5 if al == 1 else 0.0)
	for i in l: var w := _larg(i[0], r); icone(ci, i[0], Vector2(x + w * .5, p.y), r); x += w + 7; Dados.txt(ci, Vector2(x, p.y + tam * .36), i[1], tam, Color.WHITE, 0, 5); x += Dados.fonte.get_string_size(i[1], HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x + 20
