class_name Miniatura extends Control
## Quadro vivo com o mundo e a forma atual do Ricky.
var mundo := 0; var poder := ""; var vazio := false; var t := 0.0
func _ready() -> void: clip_contents = true; mouse_filter = MOUSE_FILTER_IGNORE
func _process(d: float) -> void: t += d; queue_redraw()
func _draw() -> void:
	var s := size; var a := Color(.35, .35, .55) if vazio else Color(.999, 1, 1); var k := s.y / 130.0; var y := s.y - 20 * k
	Palco.paisagem(self, "%d_a" % (mundo + 1), Rect2(0, 0, s.x, s.y), t, a, sin(t * .2) * 20); Palco.piso(self, mundo + 1, 0, s.x, y, s.y, k * .8, t, a)
	if vazio: Dados.txt(self, Vector2(s.x * .5, s.y * .64), "?", int(56 * k), Color(1, 1, 1, .8), 1, 8); return
	var p := {"nuvem": "ricky", "": "ricky"}.get(poder, poder) as String; var e := 1.22 * k * (.62 if poder == "gigante" else 1.0)
	Dados.sp(self, p + "_parado", int(t * 2.4), s.x * .5, y + 2, 1, e)