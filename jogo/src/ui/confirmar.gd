extends Control
## Janela de confirmação. O foco começa em CANCELAR para evitar perda por engano.
signal resposta(sim: bool)
var d := {}
func _ready() -> void:
	Estilo.painel($Painel, Color("2a2168")); Estilo.rebites($Painel); Estilo.painel($Painel/Faixa, Color("4a42a8"), 8); Estilo.rotulo($Painel/Faixa/Titulo, 28, Color("ffd83a"), 8); $Painel/Faixa/Titulo.text = d.titulo; Estilo.rotulo($Painel/Texto, 19, Color.WHITE, 5); $Painel/Texto.text = d.texto; Estilo.rotulo($Painel/Alerta, 17, Color("ffb0a0"), 5); $Painel/Alerta.text = d.alerta; Estilo.rotulo($Painel/Save, 23, Color("ffd83a"), 7); $Painel/Save.text = "SAVE 0%d" % (d.save + 1)
	$Painel/Faixa.draw.connect(func(): for x in [30.0, $Painel/Faixa.size.x - 30]: Dados.ic($Painel/Faixa, "estrela", Vector2(x, $Painel/Faixa.size.y * .5), 30))
	var s = Salvos.le(d.save); var m := Miniatura.new(); m.position = Vector2(34, 66); m.size = Vector2(230, 150); m.vazio = s == null; if s != null: m.mundo = Salvos.mundo(s.onde); m.poder = s.poder
	$Painel.add_child(m); $Painel.draw.connect(func(): $Painel.draw_rect(Rect2(31, 63, 236, 156), Color("e8d2ad"), false, 3))
	Estilo.botao($Painel/sim, 20, "i_play"); $Painel/sim.text = d.sim; Estilo.botao($Painel/nao, 20, "i_x"); $Painel/sim.pressed.connect(func(): resposta.emit(true)); $Painel/nao.pressed.connect(func(): Som.toca("bloco"); resposta.emit(false)); $Painel/nao.grab_focus.call_deferred()
	$Painel.pivot_offset = $Painel.size * .5; $Painel.scale = Vector2.ONE * .8; create_tween().tween_property($Painel, "scale", Vector2.ONE, .16).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
func _input(e: InputEvent) -> void: if e.is_action_pressed("ui_cancel"): Som.toca("bloco"); resposta.emit(false); get_viewport().set_input_as_handled()
