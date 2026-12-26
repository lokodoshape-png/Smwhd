class_name Miniatura extends Control
## Quadro vivo com o mundo e a forma atual do Ricky.
var mundo := 0; var poder := ""; var vazio := false; var t := 0.0
func _ready() -> void: clip_contents = true; mouse_filter = MOUSE_FILTER_IGNORE
func _process(d: float) -> void: t += d; queue_redraw()
func _draw() -> void:
	var s := size; var tm: String = Dados.MUNDOS[mundo][1]; var c: Array = Dados.ceus[tm]; var a := Color(.35, .35, .55) if vazio else Color.WHITE
	draw_polygon(PackedVector2Array([Vector2.ZERO, Vector2(s.x, 0), s, Vector2(0, s.y)]), PackedColorArray([Color(c[0]) * a, Color(c[0]) * a, Color(c[1]) * a, Color(c[1]) * a]))
	for l in ["longe_", "perto_"]: var w := s.y * 2.3; var x := -fposmod(t * (5.0 if l == "longe_" else 11.0) + 60, w); while x < s.x: draw_texture_rect(Dados.textura(l + tm), Rect2(x, s.y * -.12, w + 1, w * .5), false, a); x += w
	var k := s.y / 130.0; var y := s.y - 22 * k
	for i in int(s.x / (48 * k)) + 1: draw_texture_rect_region(Dados.textura("solo_" + tm), Rect2(i * 48 * k, y, 48 * k + 1, 48 * k), Rect2(i % 3 * 96, 0, 96, 96), a); draw_texture_rect_region(Dados.textura("topo_" + tm), Rect2(i * 48 * k, y - 3 * k, 48 * k + 1, 26 * k), Rect2(0, 0, 96, 58), a)
	if vazio: Dados.txt(self, Vector2(s.x * .5, s.y * .64), "?", int(56 * k), Color(1, 1, 1, .8), 1, 8); return
	var p := {"capa": "ricky", "nuvem": "ricky", "mini": "ricky", "gigante": "ricky", "": "ricky"}.get(poder, poder) as String; var e := 1.22 * k * (.6 if poder == "mini" else 1.0)
	if poder == "capa": Dados.sp(self, "capa_item", int(t * 6) % 4, s.x * .5 - 16 * k, y - 8 * k, 1, 1.1 * k)
	Dados.sp(self, p + "_parado", int(t * 4), s.x * .5, y + 2, 1, e)
