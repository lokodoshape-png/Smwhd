extends Control
signal escolheu(o: String)
func _ready() -> void:
	Estilo.painel($Painel); Estilo.rebites($Painel); Estilo.rotulo($Painel/Titulo, 36, Color("ffd83a"), 9); var ic := ["i_play", "bandeira", "ui_mapa", "ui_ajustes", "i_disquete"]; var bs := $Painel/Lista.get_children()
	for i in bs.size(): Estilo.botao(bs[i], 20, ic[i]); bs[i].pressed.connect(func(): Som.toca("moeda"); escolheu.emit(bs[i].name))
	bs[0].grab_focus.call_deferred()
func _unhandled_input(e: InputEvent) -> void: if e.is_action_pressed("ui_cancel") or (e is InputEventJoypadButton and e.pressed and e.button_index == JOY_BUTTON_START): escolheu.emit("continuar"); get_viewport().set_input_as_handled()
