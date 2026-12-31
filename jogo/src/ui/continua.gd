class_name Continua extends Control
## Vidas zeradas: primeiro CONTINUE com contagem de 10 segundos; quem desiste ou deixa o tempo acabar vê o GAME OVER.
signal volta; signal mapa; signal menu
var t := 0.0; var falta := 10.99; var fim := false; var bts := []; var fase := ""; var muda := 0.0
func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT); mouse_filter = MOUSE_FILTER_STOP; texture_filter = TEXTURE_FILTER_NEAREST; _filme("continua"); _monta([["CONTINUAR", "i_play", _sim], ["DESISTIR", "i_x", _nao]]); _diz("Opa... tá tudo rodando aqui. Me dá uma mão, chat? Bora mais uma!")
var fala := ""
func _diz(s: String) -> void: fala = s; Som.voz("ricky", s)
func _exit_tree() -> void: Som.cala()
## o vídeo passa uma vez e depois fica indo e voltando nos últimos segundos
var fita: VideoStreamPlayer; var volta_f: VideoStreamPlayer
func _filme(n: String) -> void:
	for f in [fita, volta_f]: if f != null: f.queue_free()
	fita = null; volta_f = null; if DisplayServer.get_name() == "headless" or not ResourceLoader.exists("res://filmes/fin_%s.ogv" % n): return
	volta_f = _fita(n + "_l", true); fita = _fita(n, false); volta_f.play(); volta_f.paused = true; fita.play()
	fita.finished.connect(func(): if is_instance_valid(volta_f): volta_f.paused = false; volta_f.stream_position = 0.0; if is_instance_valid(fita): fita.visible = false)
func _fita(n: String, lac: bool) -> VideoStreamPlayer:
	var v := VideoStreamPlayer.new(); v.stream = load("res://filmes/fin_%s.ogv" % n); v.expand = true; v.loop = lac; v.volume_db = -80; v.mouse_filter = MOUSE_FILTER_IGNORE; v.show_behind_parent = true; v.texture_filter = TEXTURE_FILTER_LINEAR; add_child(v); return v
func _ajeita() -> void: # no CONTINUE o Riky fica sempre inteiro à esquerda; no GAME OVER o centro manda
	var e := maxf(size.x / 1024.0, size.y / 576.0); var s := Vector2(1024, 576) * e
	for f in [fita, volta_f]: if f != null: f.size = s; f.position = Vector2((size.x - s.x) * (.5 if fim else 0.0), (size.y - s.y) * .5)
func _monta(l: Array) -> void:
	for b in bts: b.queue_free()
	bts.clear()
	for o in l:
		var b := Button.new(); b.text = o[0]; Estilo.botao(b, 22, o[1]); b.pressed.connect(o[2]); add_child(b); bts.append(b)
	for i in bts.size(): bts[i].focus_neighbor_top = bts[i].get_path_to(bts[i - 1]); bts[i].focus_neighbor_bottom = bts[i].get_path_to(bts[(i + 1) % bts.size()])
	_lugar(); bts[0].grab_focus.call_deferred()
func _lugar() -> void:
	for i in bts.size():
		var b: Button = bts[i]; b.size = Vector2(286 if not fim else 312, 52)
		b.position = Vector2(size.x * .72 - 143, size.y * .62 + i * 62) if not fim else Vector2(size.x * .5 - 156 + (i - 1) * 324, size.y - 84)
func _sim() -> void: Som.toca("vida"); volta.emit()
func _nao() -> void:
	if fim: return
	fim = true; muda = 1.0; _filme("fim"); t = 0; Som.toca("perde"); Som.musica("noite")
	get_tree().create_timer(1.1).timeout.connect(func(): if is_inside_tree(): _diz("É... a live caiu. Mas você ficou, né, gatinho?"))
	fala = ""
	_monta([["TENTAR DE NOVO", "i_play", _sim], ["IR PARA O MAPA", "ui_mapa", func(): Som.toca("item"); mapa.emit()], ["MENU PRINCIPAL", "i_x", func(): Som.toca("bloco"); menu.emit()]])
func _process(d: float) -> void:
	t += d; muda = maxf(0, muda - d * 1.6); _lugar(); _ajeita()
	if not fim:
		var a := int(falta); falta -= d
		if int(falta) != a and falta > 0: Som.toca("clique", 1.0 if falta > 4 else 1.4)
		if falta <= 0: _nao()
	queue_redraw()
func _unhandled_input(e: InputEvent) -> void:
	if e.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		if fim: menu.emit()
		else: _nao()
func _draw() -> void:
	var W := size.x; var H := size.y; if fita == null: draw_rect(Rect2(0, 0, W, H), Color(.03, .02, .08)); Cena.cine(self, "fim" if fim else "continua", t, Rect2(0, 0, W, H), false, 0.0 if fim else -1.0)
	if fim:
		var y := H * .19 + sin(t * 1.6) * 3; draw_rect(Rect2(0, 0, W, H * .36), Color(.02, .03, .12, .35)); Dados.txt(self, Vector2(W * .5, y), "GAME OVER", 66, Color("ff5a6a"), 1, 14); Dados.txt(self, Vector2(W * .5, y + 40), "Live encerrada. O gato ficou até o final.", 20, Color("f0e2c8"), 1, 6)
	else:
		var c := Vector2(W * .72, H * .33); var n := clampi(int(falta), 0, 10); var pul := 1 + .28 * pow(fposmod(falta, 1.0), 3); var cor := Color("ffd23a") if n > 3 else Color("ff5a5a"); Dados.txt(self, Vector2(c.x, H * .15), "CONTINUE?", 46, Color.WHITE, 1, 11)
		draw_arc(c + Vector2(0, 14), 62, -PI / 2, -PI / 2 + TAU, 48, Color(0, 0, 0, .5), 13, true); draw_arc(c + Vector2(0, 14), 62, -PI / 2, -PI / 2 + TAU * clampf(falta / 10.99, .001, 1), 48, cor, 8, true)
		draw_set_transform(c + Vector2(0, 14), 0, Vector2(pul, pul)); Dados.txt(self, Vector2(0, 24), str(n), 66, cor, 1, 12); draw_set_transform(Vector2.ZERO)
		Dados.txt(self, Vector2(c.x, H * .56), "Você volta com 5 vidas no começo da %s." % fase, 16, Color("e8d2ad"), 1, 5)
	if fala != "" and (not fim or t > 1.1):
		var lf := Dados.fonte.get_string_size("“" + fala + "”", HORIZONTAL_ALIGNMENT_LEFT, -1, 19).x; var cx := maxf(W * (.30 if not fim else .5), lf * .5 + 26) # a frase inteira cabe na tela
		Dados.txt(self, Vector2(cx, H - (34 if not fim else 104)), "“" + fala + "”", 19, Color(1, .95, .8, clampf((t - (1.1 if fim else .0)) * 3, 0, 1)), 1, 7)
	if muda > 0: draw_rect(Rect2(0, 0, W, H), Color(0, 0, 0, muda))
