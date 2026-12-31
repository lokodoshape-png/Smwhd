extends Control
signal pronto; var abertura := false # quando o fim da abertura usa esta mesma tela
var t := 0.0; var foi := false
var qd: AtlasTexture
func _ready() -> void:
	qd = AtlasTexture.new(); qd.atlas = Dados.textura("ui/ricky_titulo"); qd.region = Rect2(0, 0, 480, 480); $Ricky.texture = qd;
	Estilo.nitido($Ricky, 4); Estilo.nitido($Logo, 6)
	Estilo.rotulo($Start, 32, Color("fff4dc"), 14); Estilo.rotulo($Direitos, 14, Color.WHITE, 5); $Direitos.text = "© 2026 Riky World – Todos os direitos reservados"; $Logo.pivot_offset = $Logo.size * .5; $Ricky.pivot_offset = Vector2($Ricky.size.x * .5, $Ricky.size.y); $Start.draw.connect(_estrelas)
func _estrelas() -> void: for x in [-28.0, $Start.size.x + 28]: Dados.ic($Start, "ui_moeda" if false else "estrela", Vector2(x, $Start.size.y * .52 + sin(t * 4) * 3), 34)
## 0 punho embaixo, 1 sobe, 2 comemora, 3 desce, 4 parado, 5 pisca, 6 pisca um olho, 7 ri
func _pose(z: float) -> int:
	if foi: return 7
	if abertura and t >= .94 and t < 2.3: # "Ri-ky World!" com a voz da abertura (começa em 50.50): 8 i, 9 entreaberta, 10 u, 11 ô, 12 or, 13 l, 14 d
		for q in [[.05, 9], [.17, 8], [.21, 9], [.26, 8], [.31, 10], [.40, 11], [.50, 12], [.56, 13], [.64, 14], [.72, 9], [1.4, 8]]: if t - .94 < q[0]: return q[1]
	var c := t - .7 if t < 7.0 else fposmod(t - 7.0, 9.0) - 6.0 # comemora na entrada e depois de tempos em tempos
	if c < 0: return 0 if t < .7 else (6 if c > -3.2 and c < -2.5 else (5 if (z > 2.2 and z < 2.33) or (z > 4.2 and z < 4.32) else 4))
	for q in [[.14, 0], [.24, 1], [.95, 2], [1.07, 3], [1.19, 2], [1.31, 3], [1.75, 2], [1.87, 3]]: if c < q[0]: return q[1]
	return 5 if (z > 2.2 and z < 2.33) or (z > 4.2 and z < 4.32) else 4
func _process(d: float) -> void:
	if $Start.text != Controle.start(): $Start.text = Controle.start()
	if OS.get_cmdline_user_args().has("--filme") and not OS.get_cmdline_user_args().has("--start"): $Start.visible = false
	t += d; var z := fposmod(t, 4.6); var fq := _pose(z); qd.region = Rect2(fq % 4 * 480, fq / 4 * 480, 480, 480); var e := minf(1, t / .7); var q := 1.0 + pow(1 - e, 3) * -.6; $Logo.scale = Vector2.ONE * q * (1 + sin(t * 1.6) * .012); $Ricky.scale = Vector2(1 - sin(t * 2.4) * .008, 1 + sin(t * 2.4) * .016) * Vector2(1, clampf((t - .35) * 3.2, 0.02, 1))
	if abertura and t < 2.0 and not foi: $Start.modulate.a = 0.0; return
	$Start.modulate.a = 1.0 if foi and int(t * 14) % 2 == 0 else (.15 if foi else (1.0 if fposmod(t, 1.1) < .72 else .12)); $Start.queue_redraw()
func _input(ev: InputEvent) -> void:
	if foi or t < .15: return
	if (ev is InputEventKey and ev.pressed and not ev.echo) or (ev is InputEventJoypadButton and ev.pressed) or (ev is InputEventMouseButton and ev.pressed) or (ev is InputEventScreenTouch and ev.pressed):
		get_viewport().set_input_as_handled(); aperta()
## um aperto só basta, também quando esta tela é o fim da abertura
func aperta() -> void:
	if foi: return
	foi = true; Som.toca("poder"); await get_tree().create_timer(.45).timeout; pronto.emit()
