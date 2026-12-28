class_name Estilo extends RefCounted
## Aparência da interface: painéis roxo-azulados com borda clara e seleção dourada.
const OURO := Color("ffc526"); const LILAS := Color("c98f55"); const FUNDO := Color("241914"); const ESCURO := Color("2a1408")
static var tx := {}
## moldura desenhada (9 partes); nome: painel, caixa, botao, ouro, aperta, off, barra, slot
## w: mundo em que o jogador está; cada um tem a sua família de molduras (madeira, arenito, gelo, musgo, lava, mármore, cristal, aço, ferro)
static var w := 1; static var guarda := {}
const FAM := ["botao", "off", "painel", "caixa", "barra", "slot"]
static func tex(n: String) -> Texture2D: return Dados.textura("ui/t%d_%s" % [w, n] if n in FAM else "ui/m_" + n)
static func arte(n: String, margem: float, cor := Color.WHITE) -> StyleBoxTexture:
	var k := "%d %s %s" % [w, n, cor.to_html()]
	if guarda.has(k) and cor.a == 1.0: return guarda[k]
	var s := StyleBoxTexture.new(); s.texture = tex(n); s.modulate_color = cor; s.set_texture_margin_all(minf(margem, 14)); s.content_margin_left = 16; s.content_margin_right = 14; s.content_margin_top = 4; s.content_margin_bottom = 4
	if n in FAM: s.axis_stretch_horizontal = StyleBoxTexture.AXIS_STRETCH_MODE_TILE
	if cor.a == 1.0: guarda[k] = s
	return s
## escolhe a moldura pela cor pedida; caixas finas e pequenas continuam lisas
static func caixa(f: Color, b: Color, esp := 3, raio := 9, sombra := 0) -> StyleBox:
	var k := f.to_html() + b.to_html() + "%d_%d_%d_%d" % [esp, raio, sombra, w]
	if tx.has(k): return tx[k]
	var r: StyleBox
	if DisplayServer.get_name() == "headless" or esp < 2 or f.a < .5: r = lisa(f, b, esp, raio, sombra)
	elif f.is_equal_approx(OURO): r = arte("ouro", 14)
	elif f.is_equal_approx(Color("f0a010")): r = arte("aperta", 14)
	elif b.is_equal_approx(OURO): r = arte("caixa", 20, Color(1.35, 1.25, 1.6))
	elif esp >= 3: r = arte("caixa", 20) if raio >= 10 else arte("botao", 14)
	else: r = arte("caixa", 20, Color(.8, .8, .9))
	tx[k] = r; return r
static func lisa(f: Color, b: Color, esp := 3, raio := 9, sombra := 0) -> StyleBoxFlat:
	var s := StyleBoxFlat.new(); s.bg_color = f; s.border_color = b; s.set_border_width_all(esp); s.set_corner_radius_all(raio); s.anti_aliasing_size = .7; s.shadow_color = Color(.04, .02, .12, .55); s.shadow_size = sombra; s.shadow_offset = Vector2(0, sombra * .4); s.content_margin_left = 16; s.content_margin_right = 14; return s
static func botao(b: Button, tam := 23, icone := "", centro := false) -> void:
	b.add_theme_font_override("font", Dados.fonte); b.add_theme_font_size_override("font_size", tam); b.focus_mode = Control.FOCUS_ALL; b.alignment = HORIZONTAL_ALIGNMENT_CENTER if centro else HORIZONTAL_ALIGNMENT_LEFT
	var n: StyleBox = arte("botao", 14); var f: StyleBox = arte("ouro", 14); var p: StyleBox = arte("aperta", 14); var d: StyleBox = arte("off", 14, Color(.75, .75, .85)); var hv: StyleBox = arte("botao", 14, Color(1.3, 1.3, 1.3))
	if icone != "" and not centro:
		var ln: bool = tam <= 16 # linhas de opção ficam à esquerda; botões, no centro
		if not ln: b.alignment = HORIZONTAL_ALIGNMENT_CENTER
		n = n.duplicate(); f = f.duplicate(); p = p.duplicate(); d = d.duplicate(); hv = hv.duplicate()
		for s in [n, f, p, d, hv]: s.content_margin_left = 62 if ln else 54; s.content_margin_right = 14 if ln else 54
	b.add_theme_stylebox_override("normal", n); b.add_theme_stylebox_override("hover", hv); b.add_theme_stylebox_override("focus", f); b.add_theme_stylebox_override("pressed", p); b.add_theme_stylebox_override("disabled", d)
	b.add_theme_color_override("font_outline_color", Color(.08, .05, .04, .85)); b.add_theme_constant_override("outline_size", 0); b.add_theme_color_override("font_color", Color("fff6e4")); b.add_theme_color_override("font_hover_color", Color.WHITE); b.add_theme_color_override("font_focus_color", ESCURO); b.add_theme_color_override("font_pressed_color", ESCURO); b.add_theme_color_override("font_disabled_color", Color(1, 1, 1, .35))
	b.add_theme_color_override("font_hover_pressed_color", ESCURO)
	if icone != "": b.draw.connect(func(): _icone(b, icone, Vector2(34, b.size.y * .5), b.size.y * (.56 if icone.begins_with("i_") else .78)))
	b.focus_entered.connect(func(): Som.toca("clique"))
static func _icone(ci: CanvasItem, n: String, c: Vector2, alt: float) -> void:
	var cor := Color(1, 1, 1, .4) if ci is Button and ci.disabled else Color.WHITE
	if n.begins_with("i_"): var t: Texture2D = Dados.textura("ui/" + n); alt *= 1.25; ci.draw_texture_rect(t, Rect2(c - Vector2(alt, alt) * .5, Vector2(alt, alt)), false, cor)
	else:
		var q: Array = Dados.meta[n].q[0]; alt = minf(alt, 34.0 * float(q[3]) / float(q[2])) # ícone largo encolhe para não encostar no texto
		Dados.ic(ci, n, c, alt, cor)
static func nitido(c: CanvasItem, g: float) -> void: var m := ShaderMaterial.new(); m.shader = load("res://efeitos/pix.gdshader"); m.set_shader_parameter("g", g); c.material = m
static func rotulo(l: Label, tam: int, cor := Color.WHITE, borda := 6) -> void:
	l.add_theme_font_override("font", Dados.fonte); l.add_theme_font_size_override("font_size", tam); l.add_theme_color_override("font_color", cor); l.add_theme_color_override("font_outline_color", Color(.06, .03, .14)); l.add_theme_constant_override("outline_size", borda)
static func painel(p: Control, f := Color(.13, .09, .33, .93), raio := 14) -> void: p.add_theme_stylebox_override("panel", arte("painel", 34) if raio >= 10 else arte("barra", 16))
## a moldura desenhada já traz os cantos trabalhados
static func rebites(_p: Control) -> void: pass
