extends Control
## créditos com a turma passeando pelos mundos em paz: cada mundo é uma ceninha, e no fim todo mundo se junta
signal voltar; var uma := false; var saiu := false # depois do final os créditos rolam uma vez só e a história continua
const T := [["RIKY WORLD", 1], ["Desenvolvido por", 2], ["RAFIUX", 0], ["Criação e direção", 2], ["Rafiux", 0], ["Personagens e referências de arte", 2], ["Rafiux", 0], ["Programação, arte complementar, músicas e efeitos", 2], ["Feitos com ajuda do Claude, da Anthropic", 0], ["Músicas dos mapas", 2], ["Tanner Helland (CC BY 4.0), trechos editados", 0], ["github.com/tannerhelland/free-music", 0], ["Personagens, inimigos, chefes, cenários e cenas", 2], ["Desenhados com IA: ElevenLabs, Gemini, ChatGPT, SpriteCook e Z-Image", 0], ["Música da abertura e do final", 2], ["Pixel Drift, de Pecan Pie", 0], ["Frutas e objetos", 2], ["Pixel Art Atlas, de Angais, e PtDesigns, CC0", 0], ["Efeitos de golpes e explosões", 2], ["pixelfx, de Patch, licença MIT", 0], ["Trilha das fases e efeitos sonoros", 2], ["Soundza (soundza.com)", 0], ["Voz do Riky", 2], ["Riky Soares, recriada por IA com autorização", 0], ["Vozes dos chefes, moradores e esquilos", 2], ["Criadas com IA no ElevenLabs", 0], ["Vozes dos subchefes", 2], ["Criadas com IA no Estúdio de Vozes. Built with Fish Audio", 0], ["Portais", 2], ["Rift Garden, de HandPress, CC0", 0], ["Motor do jogo", 2], ["Godot Engine, licença MIT", 0], ["© Juan Linietsky, Ariel Manzur e colaboradores", 0], ["Instrumentos da trilha", 2], ["FluidR3 GM, de Frank Wen, licença MIT", 0], ["Fonte", 2], ["Jersey 15, licença SIL Open Font", 0], ["Obrigado por jogar!", 1]]
const D := 7.6 # segundos de cada ceninha
## [sprite, jeito, x (0 a 1) ou atraso em segundos, velocidade ou altura, tamanho, lado]
## corre: atravessa; salta: atravessa pulando; voa: atravessa pelo ar; fica: parado; pula: pula no lugar
const CENAS := [
	[1, ["npg_kyra", "fica", .16, 0, .56, 1], ["abelha_anda", "voa", .2, 190, 1.0, 1], ["r13_ricky_corre", "corre", .3, 235, 1.0, 1], ["bode_anda", "salta", 1.2, 235, 1.0, 1], ["moranguinho_anda", "salta", 2.0, 235, 1.0, 1], ["cogumelo_anda", "pula", .84, 26, 1.0, -1], ["abelha_anda", "voa", 3.2, 170, .9, 1]],
	[2, ["npg_najita", "fica", .82, 0, .56, -1], ["cacto_anda", "pula", .12, 18, 1.0, 1], ["r13_mineiro_corre", "corre", .3, 250, 1.0, 1], ["escorpiao_anda", "corre", 1.1, 245, 1.0, 1], ["camera_ataca", "pula", .28, 10, 1.0, 1], ["mumia_anda", "corre", 2.4, 170, 1.0, 1], ["corvo_anda", "voa", 1.6, 200, 1.0, 1]],
	[3, ["npg_rafaela", "fica", .15, 0, .56, 1], ["pinguim_anda", "corre", .2, 260, 1.0, 1], ["pinguim_anda", "corre", .75, 260, 1.0, 1], ["pinguim_anda", "corre", 1.3, 260, 1.0, 1], ["r13_gelo_corre", "salta", 2.1, 260, 1.0, 1], ["foca_ataca", "fica", .84, 0, 1.0, -1], ["boneco_anda", "pula", .7, 14, 1.0, -1]],
	[4, ["npg_osni", "fica", .84, 0, .56, -1], ["r13_mini_corre", "corre", .3, 230, 1.0, 1], ["fantasma_anda", "voa", .9, 225, 1.0, 1], ["abobora_anda", "salta", 1.8, 225, 1.0, 1], ["lobo_anda", "corre", 2.7, 245, 1.0, 1], ["esqueleto_anda", "pula", .14, 24, 1.0, 1], ["morcego_anda", "voa", 2.2, 250, 1.0, 1]],
	[5, ["npg_gabriel", "salta", .4, 250, .56, 1], ["vulcao_anda", "pula", .14, 14, 1.0, 1], ["r13_eletrico_corre", "corre", 1.6, 255, 1.0, 1], ["chama_anda", "salta", 2.4, 250, 1.0, 1], ["brasa_anda", "salta", 3.0, 250, 1.0, 1], ["rochedo_anda", "pula", .86, 10, 1.0, -1]],
	[6, ["npg_henrique", "fica", .16, 0, .56, 1], ["r13_rickanjo_pula", "voa", .3, 240, 1.0, 1], ["cegonha_anda", "voa", 1.2, 235, 1.0, 1], ["foguete_anda", "voa", 2.6, 330, 1.0, 1], ["r13_nuvem_corre", "salta", 1.8, 230, 1.0, 1], ["balao_anda", "pula", .82, 40, 1.0, -1], ["pipa_anda", "voa", 3.4, 190, 1.0, 1]],
	[7, ["npg_evelin", "fica", .5, 0, .56, 1], ["toupeira_anda", "pula", .2, 20, 1.0, 1], ["sapo_anda", "pula", .33, 42, 1.0, 1], ["morcristal_anda", "voa", .4, 150, 1.0, 1], ["quartzo_anda", "pula", .82, 12, 1.0, -1], ["r13_submarino_festa", "pula", .68, 34, 1.0, -1], ["geodo_anda", "pula", .08, 22, 1.0, 1]],
	[8, ["npg_rafiux", "fica", .84, 0, .56, -1], ["r13_blindado_corre", "corre", .3, 240, 1.0, 1], ["ima_anda", "corre", 1.2, 240, 1.0, 1], ["impressora_anda", "pula", .14, 16, 1.0, 1], ["patrulha_anda", "corre", 2.1, 230, 1.0, 1], ["clone_anda", "salta", 2.9, 240, 1.0, 1], ["drone_anda", "voa", 1.5, 260, 1.0, 1]],
	[9, ["trollzito_anda", "pula", .10, 20, .8, 1], ["moneycoach_anda", "pula", .21, 28, .8, 1], ["climatico_anda", "pula", .32, 18, .8, 1], ["teorico_anda", "pula", .43, 26, .8, 1], ["r13_capa_festa", "pula", .53, 44, 1.1, 1], ["ragegamer_anda", "pula", .63, 22, .8, -1], ["guruzinha_anda", "pula", .73, 30, .8, -1], ["haterzinho_anda", "pula", .83, 16, .8, -1], ["botnet_anda", "pula", .93, 24, .8, -1]],
	[10, ["r13_ninja_corre", "salta", .3, 290, 1.0, 1], ["cbcao_anda", "corre", .9, 285, 1.0, 1], ["cbrato_anda", "corre", 1.5, 280, 1.0, 1], ["cbbomba_anda", "salta", 2.0, 280, 1.0, 1], ["cbtv_ataca", "pula", .14, 18, 1.0, 1], ["cbdrone_anda", "voa", 1.1, 270, 1.0, 1], ["cbtanque_anda", "fica", .86, 0, 1.0, -1]],
	[1, ["npg_osni", "pula", .06, 10, .5, 1], ["npg_najita", "pula", .14, 16, .5, 1], ["npg_rafaela", "pula", .22, 12, .5, 1], ["npg_kyra", "pula", .30, 18, .5, 1], ["r13_mineiro_festa", "pula", .385, 24, 1.0, 1], ["r13_ricky_festa", "pula", .5, 34, 1.35, 1], ["r13_ninja_festa", "pula", .615, 24, 1.0, -1], ["npg_henrique", "pula", .70, 14, .5, -1], ["npg_evelin", "pula", .78, 18, .5, -1], ["npg_gabriel", "pula", .86, 26, .5, -1], ["npg_rafiux", "pula", .94, 12, .5, -1], ["abelha_anda", "voa", .3, 160, .9, 1], ["morcego_anda", "voa", 1.8, 190, .9, 1], ["pinguim_anda", "corre", .8, 200, .8, 1], ["pinguim_anda", "corre", 1.3, 200, .8, 1], ["sapo_anda", "salta", 2.0, 200, .8, 1], ["bode_anda", "salta", 2.7, 200, .8, 1], ["fantasma_anda", "voa", 3.1, 150, .9, 1]]]
var t := 0.0; var pal: Control; var texto: Control; var ordem := []
func _ready() -> void:
	$Fundo.visible = false; $Painel.visible = false; pal = _folha(_cena, 0); texto = _folha(_rolo, 1)
	for i in CENAS.size(): if CENAS[i][0] != 10 or uma or Dados.jog.abertas.has("10-1"): ordem.append(i)
	Estilo.botao($voltar, 19, "i_play"); $voltar.pressed.connect(_sai); $voltar.grab_focus.call_deferred(); $voltar.modulate.a = .82
	$voltar.anchor_left = 1; $voltar.anchor_right = 1; $voltar.offset_left = -176; $voltar.offset_right = -16; $voltar.anchor_top = 0; $voltar.anchor_bottom = 0; $voltar.offset_top = 14; $voltar.offset_bottom = 60
func _folha(f: Callable, i: int) -> Control:
	var c := Control.new(); c.set_anchors_preset(PRESET_FULL_RECT); c.mouse_filter = MOUSE_FILTER_IGNORE; c.texture_filter = TEXTURE_FILTER_NEAREST; add_child(c); move_child(c, i); c.draw.connect(f); return c
func _process(d: float) -> void:
	t += d; pal.queue_redraw(); texto.queue_redraw()
	if uma and not saiu and t > _dura() + 5.0: saiu = true; voltar.emit()
func _dura() -> float: return ordem.size() * D
func _chao() -> float: return size.y - 104.0
func _cena() -> void:
	var W := size.x; var H := size.y; var n := ordem.size(); var tt := t if uma else fposmod(t, _dura() + 5.0); var i := mini(int(tt / D), n - 1); var u := tt - i * D; var c: Array = CENAS[ordem[i]]; var mu: int = c[0]; var gy := _chao(); var fim := i == n - 1
	Palco.paisagem(pal, "%d_a" % mu, Rect2(-24, -14, W + 48, H + 28), t, Color.WHITE, sin(t * .12) * 16)
	pal.draw_rect(Rect2(0, 0, W, H), Color(.05, .02, .12, .26)); Palco.piso(pal, mu, -fposmod(t * 6, 48) - 48 if false else -48.0, W + 48, gy, H, 1.0, t)
	for k in range(1, c.size()): _ator(c[k], u, W, gy, k)
	if fim: for k in 22: var a := k * 2.39; var p := Vector2(fposmod(k * 137.5 + sin(t * .8 + k) * 40, W), fposmod(k * 71.3 + t * (46 + k % 4 * 13), gy)); pal.draw_set_transform(p, t * 2 + a, Vector2(1, absf(cos(t * 3 + a)))); pal.draw_rect(Rect2(-4, -4, 8, 8), [Color("ffd23a"), Color("ff5a4a"), Color("58c7ff"), Color("7be05a"), Color("c58bff")][k % 5]); pal.draw_set_transform(Vector2.ZERO)
	var esc := maxf(1.0 - u / .45, 0.0 if fim else (u - D + .45) / .45); if esc > 0: pal.draw_rect(Rect2(0, 0, W, H), Color(.04, .02, .10, clampf(esc, 0, 1)))
func _ator(a: Array, u: float, W: float, gy: float, k: int) -> void:
	if not Dados.meta.has(a[0]): return
	var x: float; var y := gy + 5.0 + (k % 3) * 5.0; var e: float = a[4]; var f := int(t * 11 + k * 2); var am := 0.0
	match a[1]:
		"fica": x = a[2] * W
		"pula": x = a[2] * W; am = absf(sin(t * 4.2 + k * .9)) * float(a[3])
		_:
			var v: float = a[3] * W / 1152.0 * 1.12; x = -90.0 + (u - float(a[2])) * v if u > a[2] else -999.0
			if a[1] == "salta": am = absf(sin((u - float(a[2])) * 4.6)) * 46.0
			if a[1] == "voa": am = 118.0 + sin(u * 2.4 + k) * 26.0 + k * 7.0
	if x < -200 or x > W + 200: return
	if a[0].begins_with("npg_"): var cr := int(t * 7 + k * 5) % 60; f = cr % 12 if cr < 22 else (26 + cr - 22 if cr < 32 else (36 + cr - 32 if cr < 44 else 48 + (cr - 44) % 6)) if a[1] != "salta" else [0, 41][int(am > 12)]
	pal.draw_set_transform(Vector2(x, y), 0, Vector2(1, .28)); pal.draw_circle(Vector2.ZERO, clampf(34.0 * e - am * .10, 8, 40), Color(0, 0, 0, .28)); pal.draw_set_transform(Vector2.ZERO)
	Dados.sp(pal, a[0], f, x, y - am, a[5], e); pal.draw_set_transform(Vector2.ZERO)
func _alt(l: Array) -> float: return [34.0, 74.0, 54.0][l[1]]
func _total() -> float:
	var s := 0.0
	for l in T: s += _alt(l)
	return s
func _rolo() -> void:
	var W := size.x; var gy := _chao() - 150.0; var tt := t if uma else fposmod(t, _dura() + 5.0); var ul := T.size() - 1; var ph := (_total() + gy * .14) / (_dura() - 2.5); var y := gy * .66 - tt * ph
	for i in T.size():
		var l: Array = T[i]; y += _alt(l); var yy := y; if i == ul: yy = maxf(y, gy * .52) # o obrigado para no meio da tela
		if yy < 6 or yy > gy + 30: continue
		var al := minf(clampf((yy - 6) / 46.0, 0, 1), clampf((gy + 30 - yy) / 50.0, 0, 1)); var c: Color = [Color.WHITE, Color("ffd83a"), Color("ffe6b8")][l[1]]; c.a = al; Dados.txt(texto, Vector2(W * .5, yy), l[0], [23, 40, 18][l[1]], c, 1, 7)
func _sai() -> void:
	if saiu: return
	saiu = uma; Som.toca("bloco"); voltar.emit()
func _unhandled_input(e: InputEvent) -> void: if e.is_action_pressed("ui_cancel"): _sai(); get_viewport().set_input_as_handled()
