extends Control
signal escolheu(o: String)
var fase := ""
func _ready() -> void:
	Estilo.painel($Painel); Estilo.rebites($Painel); Estilo.rotulo($Painel/Titulo, 36, Color("ffd83a"), 9); var ic := ["i_play", "st_claquete", "ui_mapa", "st_engrenagem", "i_disquete"]; var bs := $Painel/Lista.get_children()
	for i in bs.size(): Estilo.botao(bs[i], 20, ic[i]); bs[i].pressed.connect(func(): Som.toca("moeda"); escolheu.emit(bs[i].name))
	if fase == "tutorial": $Painel/Lista/mapa.text = "Pular o tutorial"; Estilo.botao($Painel/Lista/mapa, 20, "i_play")
	elif not Dados.jog.feitas.has(fase): $Painel/Lista/mapa.visible = false # sair para o mapa só em fase que já foi vencida
	bs[0].grab_focus.call_deferred()
func _process(_d: float) -> void: queue_redraw()
func _draw() -> void: Controle.linha(self, Vector2(size.x * .5, size.y - 26), [["dir", "Andar"], ["pular", "Pular"], ["acao", "Correr e poder"], ["troca", "Trocar de forma"], ["pausa", "Continuar"]], 15)
func _unhandled_input(e: InputEvent) -> void: if e.is_action_pressed("ui_cancel") or (e is InputEventJoypadButton and e.pressed and e.button_index == JOY_BUTTON_START): escolheu.emit("continuar"); get_viewport().set_input_as_handled()
