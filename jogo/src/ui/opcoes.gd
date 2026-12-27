extends Control
## Ajustes: esquerda/direita muda o valor; no toque, encoste no lado desejado da barra.
signal voltar
const L := [["musica", "Música", "ui_som"], ["efeitos", "Efeitos sonoros", "ui_som"], ["toque", "Tamanho dos botões de toque", "ui_controle"], ["opaco", "Visibilidade dos botões de toque", "ui_controle"], ["visual", "Luzes e efeitos visuais", "ui_ajustes"], ["tremor", "Tremor da tela", "ui_ajustes"], ["tela", "Tela cheia", "ui_mundo"]]
const LIM := {"musica": [0.0, 1.0, .1], "efeitos": [0.0, 1.0, .1], "toque": [.7, 1.4, .1], "opaco": [.2, 1.0, .1]}
func _ready() -> void:
	Estilo.rotulo($Titulo, 36, Color.WHITE, 10); Estilo.painel($Painel); Estilo.rebites($Painel); var pri: Button = null
	for l in L:
		if l[0] == "tela" and not OS.has_feature("pc"): continue
		var b := Button.new(); b.name = l[0]; b.custom_minimum_size = Vector2(0, 46); $Painel/Lista.add_child(b); Estilo.botao(b, 18, l[2]); b.text = l[1]; b.draw.connect(_valor.bind(b, l[0])); b.gui_input.connect(_ev.bind(b, l[0])); if pri == null: pri = b
	var v := Button.new(); v.name = "voltar"; v.custom_minimum_size = Vector2(0, 46); $Painel/Lista.add_child(v); Estilo.botao(v, 19, "i_play"); v.text = "Voltar"; v.pressed.connect(_sai); pri.grab_focus.call_deferred()
func _valor(b: Button, k: String) -> void:
	var r := Rect2(b.size.x - 232, b.size.y * .5 - 9, 200, 18); var v = Dados.aj[k]
	if v is bool: Dados.txt(b, Vector2(r.get_center().x, b.size.y * .5 + 7), "LIGADO" if v else "DESLIGADO", 18, Color("9affa0") if v else Color("ffb0a0"), 1); return
	var a: Array = LIM[k]; var f: float = (v - a[0]) / (a[1] - a[0]); b.draw_rect(r.grow(3), Color(.07, .04, .16)); b.draw_rect(r, Color(.25, .2, .5)); b.draw_rect(Rect2(r.position, Vector2(r.size.x * f, r.size.y)), Color("36c46a")); b.draw_rect(Rect2(r.position, Vector2(r.size.x * f, 6)), Color(1, 1, 1, .35)); b.draw_circle(r.position + Vector2(r.size.x * f, 9), 12, Color(.07, .04, .16)); b.draw_circle(r.position + Vector2(r.size.x * f, 9), 9, Color.WHITE)
func _muda(b: Button, k: String, s: int) -> void:
	if Dados.aj[k] is bool: Dados.aj[k] = not Dados.aj[k]
	else: var a: Array = LIM[k]; Dados.aj[k] = clampf(snappedf(Dados.aj[k] + s * a[2], .1), a[0], a[1])
	Dados.salva_aj(); Som.volume(); Som.toca("moeda"); b.queue_redraw()
func _ev(e: InputEvent, b: Button, k: String) -> void:
	if e.is_action_pressed("ui_left"): _muda(b, k, -1); accept_event()
	elif e.is_action_pressed("ui_right"): _muda(b, k, 1); accept_event()
	elif e.is_action_pressed("ui_accept") and Dados.aj[k] is bool: _muda(b, k, 1); accept_event()
	elif e is InputEventMouseButton and e.pressed and e.button_index == 1 and e.position.x > b.size.x - 260:
		if Dados.aj[k] is bool: _muda(b, k, 1)
		else: var a: Array = LIM[k]; Dados.aj[k] = clampf(snappedf(a[0] + (e.position.x - b.size.x + 232) / 200.0 * (a[1] - a[0]), .1), a[0], a[1]); Dados.salva_aj(); Som.volume(); Som.toca("moeda"); b.queue_redraw()
func _sai() -> void: Som.toca("bloco"); voltar.emit()
func _unhandled_input(e: InputEvent) -> void: if e.is_action_pressed("ui_cancel"): _sai(); get_viewport().set_input_as_handled()
