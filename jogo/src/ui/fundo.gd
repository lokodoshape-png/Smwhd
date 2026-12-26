class_name Fundo extends Control
## Cenário vivo dos menus: céu, nuvens, castelo, cachoeiras, ilhas, moedas e árvores de moldura.
@export_enum("dia", "tarde", "noite") var tom := "dia"
@export var moldura := true
@export var primeiro_plano := true
var t := 0.0; var arv: Texture2D; var cas: Texture2D
const TOM := {"dia": [Color("1378e6"), Color("9fe4ff"), Color(1, 1, 1), Color(.72, .88, 1)], "tarde": [Color("5a3fc0"), Color("ff9fc4"), Color(.88, .72, .98), Color(.80, .62, .95)], "noite": [Color("0a1450"), Color("2450b0"), Color(.42, .46, .82), Color(.36, .42, .82)]}
func _ready() -> void: arv = load("res://arte/ui/arvore.png"); cas = load("res://arte/ui/castelo.png"); set_anchors_preset(PRESET_FULL_RECT); mouse_filter = MOUSE_FILTER_IGNORE; texture_repeat = TEXTURE_REPEAT_ENABLED
func _notification(o: int) -> void:
	if o in [NOTIFICATION_APPLICATION_FOCUS_OUT, NOTIFICATION_APPLICATION_PAUSED]: set_process(false)
	elif o in [NOTIFICATION_APPLICATION_FOCUS_IN, NOTIFICATION_APPLICATION_RESUMED]: set_process(true)
func _process(d: float) -> void: t += d; queue_redraw()
func _ilha(x: float, y: float, w: int, h: float, m: Color) -> void:
	var so := Dados.textura("solo_colinas"); var to := Dados.textura("topo_colinas"); var yy := 0.0
	draw_rect(Rect2(x - 3, y, w * 48 + 6, h + 3), Color(.07, .04, .08))
	while yy < h:
		var a := minf(48, h - yy)
		for i in w: draw_texture_rect_region(so, Rect2(x + i * 48, y + yy, 48.4, a + .4), Rect2((i % 3) * 96, (int(yy / 48) % 3) * 96, 96, a * 2), m)
		yy += 48
	for i in w: draw_texture_rect_region(to, Rect2(x + i * 48, y - 4, 48.4, to.get_height() * .5), Rect2((i % 2) * 96, 0, 96, to.get_height()), m)
func _agua(x: float, y: float, w: float, h: float, m: Color) -> void:
	var c1 := Color(.55, .88, 1) * m; var c2 := Color(.18, .55, .95) * m; draw_polygon(PackedVector2Array([Vector2(x, y), Vector2(x + w, y), Vector2(x + w, y + h), Vector2(x, y + h)]), PackedColorArray([c1, c1, c2, c2]))
	for i in int(w / 7):
		for k in int(h / 90) + 1:
			var yy := fposmod(t * (150 + i * 17 % 60) + i * 61 + k * 90, h); var l := 26.0 + (i * 13) % 24; draw_line(Vector2(x + 5 + i * 7, y + yy), Vector2(x + 5 + i * 7, y + minf(h, yy + l)), Color(1, 1, 1, .55), 2.5)
	for i in 6: draw_circle(Vector2(x + (i + .5) * w / 6, y + h + sin(t * 5 + i * 1.7) * 3), 11 + sin(t * 4 + i) * 2, Color(1, 1, 1, .8) * m)
func _draw() -> void:
	var W := size.x; var H := size.y; var c: Array = TOM[tom]; var m: Color = c[2]; var lg: Color = c[3]
	draw_polygon(PackedVector2Array([Vector2.ZERO, Vector2(W, 0), Vector2(W, H), Vector2(0, H)]), PackedColorArray([c[0], c[0], c[1], c[1]]))
	if tom == "noite": for i in 60: var b := .4 + .6 * absf(sin(t * 1.3 + i * 2.1)); draw_circle(Vector2(fposmod(i * 197.3, W), fposmod(i * 83.7, H * .7)), 1.2 + i % 3 * .5, Color(1, 1, 1, b * .8))
	var tx := Dados.textura("longe_colinas"); draw_texture_rect_region(tx, Rect2(0, H - 610, W, 540), Rect2(fposmod(t * 14, tx.get_width() * .75) / .75, 0, W / .75, 720), lg)
	# castelo no penhasco com cachoeira
	var bx := W - 268; _ilha(bx - 6, H - 262, 5, 262, m.lerp(lg, .5) * Color(.86, .94, 1)); draw_texture_rect_region(cas, Rect2(bx - 18, H - 262 - 214, 262, 220), Rect2(2, 2, cas.get_width() - 4, cas.get_height() - 3), m); _agua(bx + 26, H - 258, 58, 200, m)
	_ilha(34, H - 210, 3, 210, m.lerp(lg, .5) * Color(.86, .94, 1)); _agua(150, H - 180, 46, 130, m); _ilha(132, H - 184, 2, 12, m); 
	tx = Dados.textura("perto_colinas"); draw_texture_rect_region(tx, Rect2(0, H - 240, W, 240), Rect2(fposmod(t * 34, tx.get_width() * .75) / .75, 0, W / .75, 320), m)
	for i in 5: var p := Vector2([W * .16, W * .22, W * .28, W * .80, W * .86][i], [H * .52, H * .47, H * .52, H * .60, H * .60][i] + sin(t * 2 + i) * 6); var s := absf(cos(t * 3 + i * .5)) * .8 + .2; var q: Array = Dados.meta.moeda.q[0]; if primeiro_plano: draw_texture_rect_region(Dados.folha.itens, Rect2(p.x - 16 * s, p.y - 16, 32 * s, 32), Rect2(q[0], q[1], q[2], q[3]), m)
	if primeiro_plano:
		_ilha(-20, H - 78, 5, 90, m); _ilha(W - 228, H - 92, 6, 100, m); _ilha(220 - 48, H - 34, int((W - 380) / 48) + 1, 60, m)
		Dados.sp(self, "colinas_flor1", 0, 60, H - 76, 1, 1.0, m); Dados.sp(self, "colinas_flor2", 0, W - 60, H - 90, 1, 1.0, m); Dados.sp(self, "bloco_colinas", 0, W * .115, H * .40 + sin(t * 1.8) * 7, 1, .9, m)
		var e := fposmod(t * 26, W - 420); var ida := int(t * 26 / (W - 420)) % 2 == 0; Dados.sp(self, "cogumelo_anda", int(t * 7) % 5, 210 + (e if ida else W - 420 - e), H - 34, 1 if ida else -1, 1.0, m); Dados.sp(self, "abelha_anda", int(t * 12) % 5, W * .5 + sin(t * .5) * W * .36, H * .12 + sin(t * 2.2) * 12, 1 if cos(t * .5) > 0 else -1, 1.0, m)
	if moldura:
		var b := sin(t * .9) * .008; draw_set_transform(Vector2(-70, H + 6), b, Vector2.ONE); draw_texture_rect_region(arv, Rect2(0, -H - 20, 310 * H / 545, H + 20), Rect2(1, 3, arv.get_width() - 5, arv.get_height() - 5), m); draw_set_transform(Vector2(W + 70, H + 6), -b, Vector2(-1, 1)); draw_texture_rect_region(arv, Rect2(0, -H - 20, 310 * H / 545, H + 20), Rect2(1, 3, arv.get_width() - 5, arv.get_height() - 5), m); draw_set_transform(Vector2.ZERO)
	for i in 14: var y := fposmod(t * (22 + i * 3) + i * 91, H + 40) - 20; var xx := fposmod(i * 173.0 + sin(t + i) * 30 + t * 8, W); draw_rect(Rect2(xx, y, 3 + i % 3, 3 + i % 3), Color(1, 1, .75, .5) if tom != "tarde" else Color(1, .8, .95, .6))
