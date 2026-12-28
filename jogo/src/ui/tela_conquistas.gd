extends Control
signal voltar
var rol := 0.0; var alvo := 0.0; var arr := false; var col := 2; const ALT := 86.0
func _ready() -> void:
	Estilo.painel($Painel); Estilo.rebites($Painel); $Painel/Rolo.clip_contents = true; $Painel/Rolo.draw.connect(_lista); Estilo.rotulo($Titulo, 32, Color("ffd83a"), 12); $Titulo.text = "CONQUISTAS  %d / %d" % [Conquistas.total(), Conquistas.LISTA.size()]
	Estilo.botao($voltar, 19, "i_play"); $voltar.pressed.connect(_sai); $voltar.grab_focus.call_deferred()
func _max() -> float: return maxf(0, ceilf(Conquistas.LISTA.size() / float(col)) * ALT - $Painel/Rolo.size.y)
func _process(d: float) -> void:
	var v := Input.get_axis("ui_up", "ui_down"); alvo = clampf(alvo + v * 520 * d, 0, _max()); rol = lerpf(rol, alvo, 1 - exp(-d * 14)); $Painel/Rolo.queue_redraw()
func _lista() -> void:
	var r: Control = $Painel/Rolo; var w := r.size.x / col
	for i in Conquistas.LISTA.size():
		var q: Array = Conquistas.LISTA[i]; var b := Rect2(i % col * w + 4, i / col * ALT - rol + 3, w - 8, ALT - 6); if b.end.y < 0 or b.position.y > r.size.y: continue
		var ok: bool = Conquistas.tem(q[0]); var v := mini(Conquistas.valor(q[4]), q[5]); r.draw_style_box(Estilo.caixa(Color("23307c"), Estilo.OURO, 3, 10, 0) if ok else Estilo.caixa(Color("1a1440"), Color("5a5a90"), 2, 9, 0), b)
		Dados.ic(r, q[1], b.position + Vector2(40, 40), 42, Color.WHITE if ok else Color(.22, .20, .34)); var x := b.position.x + 72; var lt := b.size.x - 96
		Dados.txt(r, Vector2(x, b.position.y + 29), q[2], Dados.cabe(q[2], 17, lt), Color("ffe48a") if ok else Color("b9b9d8"), 0, 4); Dados.txt(r, Vector2(x, b.position.y + 47), q[3], Dados.cabe(q[3], 13, lt), Color.WHITE if ok else Color("9a9ac0"), 0, 3)
		if ok: Dados.txt(r, Vector2(x, b.position.y + 65), "Conquistada!", 12, Color("7dffa0"), 0, 3)
		else:
			var tx := "%d / %d" % [v, q[5]]; var bw := lt - 78; r.draw_rect(Rect2(x, b.position.y + 56, bw, 8), Color(0, 0, 0, .5)); r.draw_rect(Rect2(x, b.position.y + 56, bw * v / float(q[5]), 8), Color("5ad07a")); Dados.txt(r, Vector2(x + lt, b.position.y + 64), tx, 12, Color("c8c8e8"), 2, 3)
	if _max() > 0: var h := r.size.y * r.size.y / (r.size.y + _max()); r.draw_rect(Rect2(r.size.x - 4, (r.size.y - h) * rol / _max(), 4, h), Color(1, .85, .3, .8))
func _input(e: InputEvent) -> void:
	if e is InputEventScreenDrag or e is InputEventMouseMotion and e.button_mask & 1: alvo = clampf(alvo - e.relative.y, 0, _max())
	elif e is InputEventMouseButton and e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]: alvo = clampf(alvo + (70 if e.button_index == MOUSE_BUTTON_WHEEL_DOWN else -70), 0, _max())
func _sai() -> void: Som.toca("bloco"); voltar.emit()
func _unhandled_input(e: InputEvent) -> void: if e.is_action_pressed("ui_cancel"): _sai(); get_viewport().set_input_as_handled()
