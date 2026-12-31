class_name Maquete extends Control
## Abertura do mapa: os mundos são uma maquete na mesa da live. A câmera desce até ela, o Riky pula lá dentro e o mapa aparece.
signal fim
const DUR := 4.4; const ALVO := Vector2(657, 560) # centro da maquete na pintura de 1536 x 864
var t := 0.0; var foi := false; var tx: Texture2D
func _ready() -> void: set_anchors_and_offsets_preset(PRESET_FULL_RECT); mouse_filter = MOUSE_FILTER_IGNORE; texture_filter = TEXTURE_FILTER_NEAREST; tx = Dados.fundo("mesa_mapa"); Som.toca("item")
func pula() -> void: t = maxf(t, DUR - .28)
func _process(d: float) -> void:
	var a := t; t += d; queue_redraw()
	if a < 1.35 and t >= 1.35: Som.toca("pulo")
	if a < 2.5 and t >= 2.5: Som.toca("poder")
	if t >= DUR and not foi: foi = true; fim.emit()
func _draw() -> void:
	var W := size.x; var H := size.y; var b := maxf(W / 1536.0, H / 864.0); var u := clampf((t - 1.5) / 2.3, 0, 1); u = u * u * (3 - 2 * u); var e := b * lerpf(1.02 + t * .012, 7.0, u * u); var c := Vector2(768, 432).lerp(ALVO, minf(1, u * 2.2 + smoothstep(0, 1.6, t) * .25)); var o := Vector2(W, H) * .5 - c * e
	if e < b * 1.6: o.x = clampf(o.x, W - 1536 * e, 0); o.y = clampf(o.y, H - 864 * e, 0)
	var al := 1.0 - smoothstep(DUR - .3, DUR, t); draw_rect(Rect2(0, 0, W, H), Color(.05, .03, .12, al)); draw_set_transform(o, 0, Vector2(e, e)); draw_texture(tx, Vector2.ZERO, Color(1, 1, 1, al))
	# vapor do café, luz do anel e do abajur, mensagens da live correndo no monitor
	for i in 5: var v := fposmod(t * .5 + i * .2, 1.0); draw_rect(Rect2((Vector2(236 + sin(t * 2 + i * 2) * 8, 530 - v * 90)).snapped(Vector2(4, 4)), Vector2(12, 12) * (1 - v * .4)), Color(1, 1, 1, .34 * sin(v * PI) * al))
	var p := .5 + .5 * sin(t * 3); draw_circle(Vector2(1120, 340), 120 + p * 8, Color(1, 1, 1, .06 * al)); draw_circle(Vector2(869, 232), 170 + p * 10, Color(1, .8, .4, .06 * al))
	for i in 5:
		var y := fposmod(i * 58 - t * 46, 250); var cor: Color = [Color("ffd23a"), Color("7ae8ff"), Color("ff8ac8"), Color("8aff9a"), Color("ffffff")][i]; draw_set_transform_matrix(Transform2D(Vector2(e, -e * .19), Vector2(0, e), o + Vector2(286, 214) * e)); draw_rect(Rect2(14, y, 14, 12), Color(cor, al * .95)); draw_rect(Rect2(36, y, 120 + i * 37 % 130, 12), Color(1, 1, 1, .75 * al)); draw_set_transform(o, 0, Vector2(e, e))
	for i in 9: var v := fposmod(t * .4 + i * .11, 1.0); var an := i * 2.4 + t; draw_rect(Rect2((ALVO + Vector2(cos(an) * 170, sin(an) * 60 - v * 130)).snapped(Vector2(3, 3)), Vector2(6, 6)), Color(1, .95, .6, sin(v * PI) * al))
	draw_set_transform(Vector2.ZERO)
	if t > 1.35 and t < 3.1: # o Riky encolhe e pula para dentro da maquete
		var k := clampf((t - 1.35) / 1.15, 0, 1); var q := (Vector2(1180, 760).lerp(ALVO + Vector2(0, 40), k) - Vector2(0, sin(k * PI) * 330)) * e + o; Dados.sp(self, "r13_ricky_pula" if k < 1 else "r13_ricky_festa", int(t * 10), q.x, q.y, -1, lerpf(2.1, .5, k) * e / b, Color(1, 1, 1, al), -k * TAU if k < 1 else 0.0)
	if t < 2.6: var s := minf(1, t * 3) * minf(1, (2.6 - t) * 4); Dados.txt(self, Vector2(W * .5, H - 46), "Cabe um mundo inteiro na mesa da live", 26, Color(1, .93, .65, s), 1, 8)
	var f := smoothstep(3.1, 3.75, t) * al; if f > 0: draw_rect(Rect2(0, 0, W, H), Color(1, 1, 1, f))
