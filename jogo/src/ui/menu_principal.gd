extends Control
signal escolheu(o: String)
var t := 0.0
func _ready() -> void:
	Estilo.painel($Painel); Estilo.rebites($Painel); var bs := $Painel/Lista.get_children(); var ic := ["i_play", "ui_controle", "i_disquete", "ui_ajustes", "estrela"]
	for i in bs.size(): Estilo.botao(bs[i], 23, ic[i]); bs[i].pressed.connect(func(): Som.toca("moeda"); escolheu.emit(bs[i].name))
	var tem := Salvos.recente() >= 0; $Painel/Lista/continuar.disabled = not tem; $Painel/Lista/continuar.focus_mode = FOCUS_ALL if tem else FOCUS_NONE; ($Painel/Lista/continuar if tem else $Painel/Lista/novo).grab_focus.call_deferred(); Estilo.rotulo($Dica, 14, Color.WHITE, 5); $Dica.text = "Setas ou direcional: escolher    Enter ou A: confirmar"; $Ricky.pivot_offset = Vector2($Ricky.size.x * .5, $Ricky.size.y)
func _process(d: float) -> void: t += d; $Ricky.scale = Vector2(1, 1 + sin(t * 2) * .01); $Logo.position.y = 12 + sin(t * 1.5) * 3
func _unhandled_input(e: InputEvent) -> void: if e.is_action_pressed("ui_cancel"): Som.toca("bloco"); escolheu.emit("titulo")
