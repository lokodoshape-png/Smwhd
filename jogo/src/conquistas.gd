extends Node
## Conquistas do aparelho (valem para todos os saves): conta os acontecimentos, guarda em user://conquistas.json e mostra o aviso.
## [id, ícone, nome, descrição, contador, meta]
const LISTA := [
	["primeira", "st_live", "Ao vivo, enfim", "Termine a primeira fase.", "fases", 1],
	["fases25", "st_foguete", "Engajamento orgânico", "Termine 25 fases.", "fases", 25],
	["fases60", "st_estrela", "Rotina de criador", "Termine 60 fases.", "fases", 60],
	["fases126", "st_trofeu", "Zerou de verdade", "Termine todas as 134 fases, com as do mundo secreto.", "fases", 134],
	["chefe1", "ret_trollzito", "Não alimente o troll", "Vença o Trollzito.", "chefe_1", 1],
	["chefes4", "st_troll", "Bloqueado e denunciado", "Vença 4 chefes.", "chefes", 4],
	["chefes8", "st_anel", "Painel de haters", "Vença 8 chefes.", "chefes", 8],
	["final", "ret_vitamina", "Tirou da tomada", "Derrote a Feiticeira Tiktoker.", "chefe_9", 1],
	["moedas100", "ui_moeda", "Primeiro salário", "Pegue 100 moedas.", "moedas", 100],
	["moedas1000", "st_saco", "Monetizou", "Pegue 1.000 moedas.", "moedas", 1000],
	["moedas5000", "st_presente", "Já dá um pastel", "Pegue 5.000 moedas.", "moedas", 5000],
	["pisa50", "st_rindo", "Limpando o chat", "Derrote 50 inimigos.", "inimigos", 50],
	["pisa500", "st_balao", "Moderador do ano", "Derrote 500 inimigos.", "inimigos", 500],
	["combo5", "st_joystick", "Nem pisou no chão", "Pise em 5 inimigos sem tocar o chão.", "combo", 5],
	["poder1", "st_olho", "Mudança de visual", "Use a primeira transformação.", "poderes", 1],
	["poderes", "st_claquete", "Guarda-roupa completo", "Use 10 transformações diferentes.", "poderes", 10],
	["especial", "st_mic", "Grito de guerra", "Solte 10 golpes especiais.", "especiais", 10],
	["segredo1", "ui_chave", "Curioso", "Saia por um portal secreto.", "segredos", 1],
	["segredos", "ui_mapa", "Leu os termos de uso", "Ache os 18 portais secretos.", "segredos", 18],
	["joias30", "gema_a", "Olho de colecionador", "Junte 30 joias num mesmo save.", "joias", 30],
	["joias150", "gema_v", "Joalheria Soares", "Junte 150 joias num mesmo save.", "joias", 150],
	["limpa", "coracao", "Sem um arranhão", "Vença um chefe sem levar dano.", "limpo", 1],
	["morre50", "st_partido", "Conteúdo de fracasso", "Perca 50 vidas. Rende corte.", "mortes", 50],
	["abertura", "st_camera", "Não pulou a intro", "Assista à abertura inteira.", "abertura", 1]]
signal mudou
const ARQ := "user://conquistas.json"; var n := {}; var marcas := {}; var g := {}; var ativo := true; var fila := []; var t := 0.0; var tela: Control; var suja := false; var relogio := 0.0; var ouro: StyleBox
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS; var a := OS.get_cmdline_user_args(); ativo = DisplayServer.get_name() != "headless" and (a.is_empty() or "--conquista" in a)
	if FileAccess.file_exists(ARQ):
		var d = JSON.parse_string(FileAccess.get_file_as_string(ARQ)); if d is Dictionary: n = _dic(d.get("n")); marcas = _dic(d.get("marcas")); g = _dic(d.get("g"))
	var cl := CanvasLayer.new(); cl.layer = 95; add_child(cl); tela = Control.new(); tela.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); tela.mouse_filter = Control.MOUSE_FILTER_IGNORE; cl.add_child(tela); tela.draw.connect(_aviso); ouro = Estilo.arte("ouro", 14)
func _dic(v) -> Dictionary: return v if v is Dictionary else {}
func valor(c: String) -> int: return int(n.get(c, 0))
func tem(id: String) -> bool: return g.has(id)
func total() -> int: return LISTA.filter(func(c): return tem(c[0])).size()
func soma(c: String, v := 1) -> void: if ativo: _poe(c, valor(c) + v)
func maior(c: String, v: int) -> void: if ativo and v > valor(c): _poe(c, v)
## conta coisas diferentes: a mesma chave só vale uma vez
func marca(c: String, k: String) -> void:
	if not ativo: return
	if not marcas.has(c): marcas[c] = {}
	if not marcas[c].has(k): marcas[c][k] = true; _poe(c, marcas[c].size())
func _poe(c: String, v: int) -> void:
	n[c] = v; suja = true
	for q in LISTA: if q[4] == c and v >= q[5] and not tem(q[0]): g[q[0]] = int(Time.get_unix_time_from_system()); fila.append(q); salva(); mudou.emit()
## conquistas que dependem do save (vale também para saves antigos)
func confere(j: Dictionary) -> void:
	if not ativo: return
	var fs: Dictionary = j.get("feitas", {}); maior("fases", fs.keys().filter(func(k): return "-" in str(k)).size()); maior("segredos", (j.get("segredos", {}) as Dictionary).size()); maior("joias", Dados.total_joias())
	for w in range(1, 10): if fs.has("%d-10" % w): marca("chefes", str(w)); maior("chefe_%d" % w, 1)
	for k in j.get("desbloq", {}): marca("poderes", str(k))
func salva() -> void: suja = false; var a := FileAccess.open(ARQ, FileAccess.WRITE); if a: a.store_string(JSON.stringify({"n": n, "marcas": marcas, "g": g})); a.close()
func _notification(q: int) -> void: if suja and q in [NOTIFICATION_WM_CLOSE_REQUEST, NOTIFICATION_APPLICATION_PAUSED, NOTIFICATION_WM_GO_BACK_REQUEST]: salva()
func _process(d: float) -> void:
	relogio += d; if relogio > 15: relogio = 0; if suja: salva()
	if fila.is_empty(): return
	if t == 0: Som.toca("clique")
	t += d; if t > 2.8: t = 0; fila.pop_front()
	tela.queue_redraw()
func _aviso() -> void: # plaquinha dourada na linha do botão de pausa, à esquerda dele
	if fila.is_empty(): return
	var q: Array = fila[0]; var e := clampf(minf(t / .25, (2.8 - t) / .35), 0, 1); e = 1 - pow(1 - e, 3); var lt: float = Dados.fonte.get_string_size(q[2], HORIZONTAL_ALIGNMENT_LEFT, -1, 12).x; var w := lt + 50.0
	var jg = get_tree().current_scene.get("jogo"); var c := Vector2(tela.size.x - (76.0 if jg else 12.0) - w * .5, 36.0 if jg else 24.0); var k := 1 + .16 * exp(-t * 7) * cos(t * 20); tela.modulate.a = e
	var tr := Transform2D(0, Vector2(k, k), 0, c + Vector2(0, (1 - e) * -20)); tela.draw_set_transform_matrix(tr * Transform2D(0, Vector2(.55, .55), 0, Vector2.ZERO)); tela.draw_style_box(ouro, Rect2(-w * .5 / .55, -25.5, w / .55, 51))
	var u := (t - .35) / .5; if u > 0 and u < 1: var x := lerpf(-w * .5 + 8, w * .5 - 18, u) / .55; tela.draw_colored_polygon(PackedVector2Array([Vector2(x, 17), Vector2(x + 14, 17), Vector2(x + 28, -17), Vector2(x + 14, -17)]), Color(1, 1, 1, .65))
	tela.draw_set_transform_matrix(tr); Dados.ic(tela, q[1], Vector2(-w * .5 + 21, 0), 19); Dados.txt(tela, Vector2(-w * .5 + 36, 4.4), q[2], 12, Color("3a1c08"), 0, 0); tela.draw_set_transform_matrix(Transform2D.IDENTITY)
