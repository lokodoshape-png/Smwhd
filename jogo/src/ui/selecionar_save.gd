extends Control
## Lista dos 3 arquivos. modo "novo" cria campanha; modo "abrir" continua.
signal jogar(v: int); signal criar(v: int); signal voltar; signal confirmar(d: Dictionary)
var modo := "abrir"; var sel := 0; var novo_foco := false; var info := []
func _ready() -> void:
	Estilo.rotulo($Titulo, 36, Color.WHITE, 10); $Titulo.text = "NOVO JOGO: ESCOLHA O ARQUIVO" if modo == "novo" else "SELECIONAR ARQUIVO"; if modo == "novo": $Titulo.add_theme_font_size_override("font_size", 30)
	$Titulo.draw.connect(func(): var w: float = Dados.fonte.get_string_size($Titulo.text, HORIZONTAL_ALIGNMENT_LEFT, -1, $Titulo.get_theme_font_size("font_size")).x * .5 + 34; for s in [-1, 1]: Dados.ic($Titulo, "estrela", Vector2($Titulo.size.x * .5 + s * w, $Titulo.size.y * .5), 34))
	for i in 3:
		var b: Button = $Lista.get_child(i); Estilo.botao(b, 20); b.text = ""; b.add_theme_stylebox_override("normal", Estilo.caixa(Color("142063"), Color("7fa8f0"), 4, 10, 6)); b.add_theme_stylebox_override("hover", Estilo.caixa(Color("1c2c80"), Color("b8d4ff"), 4, 10, 6)); b.add_theme_stylebox_override("focus", Estilo.caixa(Color("1b2f96"), Estilo.OURO, 5, 10, 10)); b.add_theme_stylebox_override("pressed", Estilo.caixa(Color("2a42b8"), Color.WHITE, 5, 10))
		b.focus_entered.connect(func(): sel = i; novo_foco = Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT); _botoes()); b.pressed.connect(_aperta.bind(i)); b.draw.connect(_desenha.bind(b, i))
		var m := Miniatura.new(); m.name = "Mini"; m.position = Vector2(12, 10); m.size = Vector2(196, 90); b.add_child(m)
	var acs := ["ok", "voltar", "excluir", "copiar"]; var txt := [["A", "Selecionar"], ["B", "Voltar"], ["Y", "Excluir"], ["X", "Copiar"]]
	for i in 4:
		var b: Button = $Rodape.get_child(i); Estilo.botao(b, 17); b.focus_mode = FOCUS_NONE; b.text = txt[i][1]; for sb in ["normal", "hover", "pressed", "disabled"]: b.get_theme_stylebox(sb).content_margin_left = 56; b.draw.connect(_ic_rodape.bind(b, i, acs[i]))
		b.pressed.connect([func(): _aperta(sel, true), func(): Som.toca("bloco"); voltar.emit(), _exclui, _copia][i])
	Estilo.rotulo($Aviso, 17, Color("ffe89a"), 6); atualiza(); $Lista.get_child(sel).grab_focus.call_deferred()
func _ic_rodape(b: Button, i: int, a: String) -> void:
	var c := Vector2(32, b.size.y * .5); var cor := Color.WHITE if not b.disabled else Color(1, 1, 1, .4)
	if Controle.atual() != "toque": Controle.icone(b, a, c, 12)
	elif i == 1: b.draw_colored_polygon(PackedVector2Array([c + Vector2(-10, 0), c + Vector2(7, -10), c + Vector2(7, 10)]), cor)
	else: Estilo._icone(b, ["i_play", "", "i_x", "i_disquete"][i], c, 22)
var _uso := ""
func _process(_d: float) -> void: if Controle.atual() + Controle.nome != _uso: _uso = Controle.atual() + Controle.nome; for b in $Rodape.get_children(): b.queue_redraw()
func atualiza() -> void:
	info = []
	for i in 3:
		var d = Salvos.le(i); info.append([Salvos.estado(i), d, "" if d == null else _nome(d.onde)]); var m: Miniatura = $Lista.get_child(i).get_node("Mini"); m.vazio = d == null; m.mundo = Salvos.mundo(d.onde) if d != null else 0; m.poder = d.poder if d != null else ""; $Lista.get_child(i).queue_redraw()
	_botoes()
func _nome(id: String) -> String: var f := Fase.abre(id); return ("Fase %s: " % id if "-" in id else "") + (f.info.nome if f else "")
func _botoes() -> void:
	if info.size() > sel and info[sel][1] != null: $Fundo.muda(Salvos.mundo(info[sel][1].onde))
	var e: String = info[sel][0] if info.size() > sel else "vazio"; $Rodape/excluir.disabled = e == "vazio"; $Rodape/copiar.disabled = e != "ok"
func diz(s: String) -> void: $Aviso.text = s; $Aviso.modulate.a = 1; var tw := create_tween(); tw.tween_interval(2.6); tw.tween_property($Aviso, "modulate:a", 0.0, .5)
func _desenha(b: Button, i: int) -> void:
	var e: String = info[i][0]; var d = info[i][1]; var W := b.size.x; var x := 226.0; var on := b.has_focus(); b.draw_rect(Rect2(11, 9, 198, 92), Color(1, 1, 1, .5) if not on else Estilo.OURO, false, 2)
	Dados.txt(b, Vector2(x, 32), "SAVE 0%d" % (i + 1), 25, Color("ffd83a"), 0, 7)
	if e == "vazio": Dados.txt(b, Vector2(x, 66), "NOVO JOGO", 20); Dados.txt(b, Vector2(x, 90), "Arquivo vazio", 15, Color(.75, .82, 1)); return
	if e == "ruim": Dados.txt(b, Vector2(x, 66), "Arquivo danificado", 20, Color(1, .6, .55)); Dados.txt(b, Vector2(x, 90), "Exclua para usar este espaço de novo.", 15, Color(.85, .85, 1)); return
	Dados.txt(b, Vector2(x, 53), "Mundo %d – %s" % [Salvos.mundo(d.onde) + 1, Dados.MUNDOS[Salvos.mundo(d.onde)][0]], 16); Dados.txt(b, Vector2(x, 73), info[i][2], Dados.cabe(info[i][2], 16, W - 326 - x), Color(.82, .9, 1)); Dados.txt(b, Vector2(x, 91), "Salvo em " + Salvos.quando(d.salvo_em), 12, Color(.7, .78, 1), 0, 4)
	Dados.ic(b, "estrela", Vector2(W - 236, 26), 24); Dados.txt(b, Vector2(W - 220, 34), "%d%%" % Salvos.porcento(d), 20)
	var ks: Array = d.desbloq.keys(); var k := 0
	for p in Jogo.ITEM: var c := Vector2(W - 304 + (k % 6) * 28, 54 + (k / 6) * 27); var tem := ks.has(p); var qq: Array = Dados.meta[Jogo.ITEM[p]].q[0]; Dados.ic(b, Jogo.ITEM[p], c, minf(23, 23.0 * qq[3] / qq[2]), Color.WHITE if tem else Color(.10, .10, .3, .75)); k += 1
	Dados.ic(b, "ui_ricky", Vector2(W - 116, 24), 25); Dados.txt(b, Vector2(W - 96, 31), "x %02d" % d.vidas, 17); Dados.ic(b, "ui_moeda", Vector2(W - 116, 53), 23); Dados.txt(b, Vector2(W - 96, 60), "x " + Salvos.milhar(d.moedas), 17); Estilo._icone(b, "i_relogio", Vector2(W - 116, 81), 23); Dados.txt(b, Vector2(W - 96, 87), Salvos.tempo(d.tempo), 16)
func _aperta(i: int, direto := false) -> void:
	if novo_foco and not direto: novo_foco = false; return
	novo_foco = false; var e: String = info[i][0]
	if e == "vazio": Som.toca("moeda"); criar.emit(i)
	elif e == "ruim": Som.toca("bloco"); diz("Este arquivo está danificado. Exclua para começar outro.")
	elif modo == "novo": confirmar.emit({"titulo": "NOVO JOGO", "save": i, "texto": "Deseja iniciar um novo jogo no SAVE 0%d?" % (i + 1), "alerta": "O progresso atual será apagado.", "sim": "INICIAR NOVO JOGO", "acao": "criar"})
	else: Som.toca("moeda"); jogar.emit(i)
func _exclui() -> void:
	if info[sel][0] == "vazio": return
	confirmar.emit({"titulo": "EXCLUIR ARQUIVO", "save": sel, "texto": "Deseja excluir o SAVE 0%d?" % (sel + 1), "alerta": "Não dá para recuperar depois.", "sim": "EXCLUIR", "acao": "excluir"})
func _copia() -> void:
	if info[sel][0] != "ok": return
	var n := Salvos.copia(sel); Som.toca("item" if n >= 0 else "bloco"); diz("SAVE 0%d copiado para o SAVE 0%d." % [sel + 1, n + 1] if n >= 0 else "Não há arquivo vazio para receber a cópia."); atualiza()
func _unhandled_input(e: InputEvent) -> void:
	if e.is_action_pressed("ui_cancel"): Som.toca("bloco"); voltar.emit(); get_viewport().set_input_as_handled()
	elif e is InputEventKey and e.pressed and not e.echo:
		if e.keycode == KEY_DELETE: _exclui()
		elif e.keycode == KEY_C: _copia()
	elif e is InputEventJoypadButton and e.pressed:
		if e.button_index == JOY_BUTTON_Y: _exclui()
		elif e.button_index == JOY_BUTTON_X: _copia()
