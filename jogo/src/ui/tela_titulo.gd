extends Control
signal pronto; var abertura := false # quando o fim da abertura usa esta mesma tela
var t := 0.0; var foi := false
var qd: AtlasTexture
func _ready() -> void:
	qd = AtlasTexture.new(); qd.atlas = Dados.textura("ui/ricky_titulo"); qd.region = Rect2(0, 0, 480, 312); $Ricky.texture = qd; $Ricky.offset_left -= 14; $Ricky.offset_right += 14; $Ricky.offset_top -= 8
	Estilo.nitido($Ricky, 4); Estilo.nitido($Logo, 6)
	Estilo.rotulo($Start, 38, Color("fff4dc"), 14); Estilo.rotulo($Direitos, 14, Color.WHITE, 5); $Direitos.text = "© 2026 Ricky World – Todos os direitos reservados"; $Logo.pivot_offset = $Logo.size * .5; $Ricky.pivot_offset = Vector2($Ricky.size.x * .5, $Ricky.size.y); $Start.draw.connect(_estrelas)
func _estrelas() -> void: for x in [-28.0, $Start.size.x + 28]: Dados.ic($Start, "ui_moeda" if false else "estrela", Vector2(x, $Start.size.y * .52 + sin(t * 4) * 3), 34)
func _process(d: float) -> void:
	if $Start.text != Controle.start(): $Start.text = Controle.start()
	if OS.get_cmdline_user_args().has("--filme"): $Start.visible = false
	t += d; var z := fposmod(t, 4.6); var fq := 1 if (z > 2.2 and z < 2.33) or (z > 4.2 and z < 4.32) else 0; qd.region = Rect2(fq * 480, 0, 480, 312); var e := minf(1, t / .7); var q := 1.0 + pow(1 - e, 3) * -.6; $Logo.scale = Vector2.ONE * q * (1 + sin(t * 1.6) * .012); $Ricky.scale = Vector2(1 - sin(t * 2.4) * .008, 1 + sin(t * 2.4) * .016) * Vector2(1, clampf((t - .35) * 3.2, 0.02, 1))
	if abertura: $Start.modulate.a = 0.0; return
	$Start.modulate.a = 1.0 if foi and int(t * 14) % 2 == 0 else (.15 if foi else (1.0 if fposmod(t, 1.1) < .72 else .12)); $Start.queue_redraw()
func _input(ev: InputEvent) -> void:
	if foi or t < .5: return
	if (ev is InputEventKey and ev.pressed and not ev.echo) or (ev is InputEventJoypadButton and ev.pressed) or (ev is InputEventMouseButton and ev.pressed) or (ev is InputEventScreenTouch and ev.pressed):
		foi = true; Som.toca("poder"); get_viewport().set_input_as_handled(); await get_tree().create_timer(.45).timeout; pronto.emit()
