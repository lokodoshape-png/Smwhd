class_name Estilo extends RefCounted
## Aparência da interface: painéis roxo-azulados com borda clara e seleção dourada.
const OURO := Color("ffc526"); const LILAS := Color("8f8be6"); const FUNDO := Color("251c5c"); const ESCURO := Color("140c30")
static func caixa(f: Color, b: Color, esp := 3, raio := 9, sombra := 0) -> StyleBoxFlat:
	var s := StyleBoxFlat.new(); s.bg_color = f; s.border_color = b; s.set_border_width_all(esp); s.set_corner_radius_all(raio); s.anti_aliasing_size = .7; s.shadow_color = Color(.04, .02, .12, .55); s.shadow_size = sombra; s.shadow_offset = Vector2(0, sombra * .4); s.content_margin_left = 16; s.content_margin_right = 14; return s
static func botao(b: Button, tam := 23, icone := "", centro := false) -> void:
	b.add_theme_font_override("font", Dados.fonte); b.add_theme_font_size_override("font_size", tam); b.focus_mode = Control.FOCUS_ALL; b.alignment = HORIZONTAL_ALIGNMENT_CENTER if centro else HORIZONTAL_ALIGNMENT_LEFT
	var n := caixa(Color("3a2f86"), Color("7c76d6")); var f := caixa(OURO, Color("fff3b8"), 4, 9, 8); var p := caixa(Color("f0a010"), Color.WHITE, 4); var d := caixa(Color("2a2450"), Color("4c4880"))
	if icone != "" and not centro: for s in [n, f, p, d]: s.content_margin_left = 62
	b.add_theme_stylebox_override("normal", n); b.add_theme_stylebox_override("hover", caixa(Color("4c40a6"), Color("b9b4ff"))); b.add_theme_stylebox_override("focus", f); b.add_theme_stylebox_override("pressed", p); b.add_theme_stylebox_override("disabled", d)
	b.add_theme_color_override("font_color", Color.WHITE); b.add_theme_color_override("font_hover_color", Color.WHITE); b.add_theme_color_override("font_focus_color", ESCURO); b.add_theme_color_override("font_pressed_color", ESCURO); b.add_theme_color_override("font_disabled_color", Color(1, 1, 1, .35))
	b.add_theme_color_override("font_hover_pressed_color", ESCURO)
	if icone != "": b.draw.connect(func(): _icone(b, icone, Vector2(34, b.size.y * .5), b.size.y * (.46 if icone.begins_with("i_") else .56)))
	b.focus_entered.connect(func(): Som.toca("clique"))
static func _icone(ci: CanvasItem, n: String, c: Vector2, alt: float) -> void:
	var cor := Color(1, 1, 1, .4) if ci is Button and ci.disabled else Color.WHITE
	if n.begins_with("i_"): var t: Texture2D = Dados.textura("ui/" + n); ci.draw_texture_rect(t, Rect2(c - Vector2(alt, alt) * .5, Vector2(alt, alt)), false, cor)
	else: Dados.ic(ci, n, c, alt, cor)
static func rotulo(l: Label, tam: int, cor := Color.WHITE, borda := 6) -> void:
	l.add_theme_font_override("font", Dados.fonte); l.add_theme_font_size_override("font_size", tam); l.add_theme_color_override("font_color", cor); l.add_theme_color_override("font_outline_color", Color(.06, .03, .14)); l.add_theme_constant_override("outline_size", borda)
static func painel(p: Control, f := Color(.13, .09, .33, .93), raio := 14) -> void: p.add_theme_stylebox_override("panel", caixa(f, LILAS, 5, raio, 14))
## enfeite: rebites nos cantos e brilho no topo
static func rebites(p: Control) -> void:
	p.draw.connect(func():
		for c in [Vector2(16, 16), Vector2(p.size.x - 16, 16), Vector2(16, p.size.y - 16), p.size - Vector2(16, 16)]: p.draw_circle(c, 6, Color(.08, .05, .2)); p.draw_circle(c - Vector2(.5, .5), 4, Color(.8, .78, 1))
		p.draw_rect(Rect2(28, 7, p.size.x - 56, 2), Color(1, 1, 1, .25)))
