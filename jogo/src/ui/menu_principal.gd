extends Control
signal escolheu(o: String)
var t := 0.0; var qd: AtlasTexture
## o Ricky fala: a boca de cada instante vem de fases/boca.json, tirada do próprio áudio (30 bocas por segundo)
const FALA := {"oi": "Seja bem-vindo ao Riky World! Já vamos começar a live!", "continuar": "Vamos continuar de onde paramos?", "novo": "Tem certeza? Aqui você começa do zero!", "selecionar": "Escolhe aí qual aventura você quer jogar!", "opcoes": "Deixa tudo do jeitinho que você gosta!", "galeria": "Vem ver essa turma toda de pertinho!", "conquistas": "Olha só quanta coisa a gente já conquistou!", "creditos": "Foi essa galera aqui que fez tudo acontecer!"}
static var saudou := false; static var bocas := {}
var diz := ""; var diz_t := 0.0; var disse := ""; var indo := false; var folha: Texture2D; var balao: Control
func fala(k: String) -> float:
	var v := Som.voz("ricky", FALA[k]); diz = FALA[k]; diz_t = v if v > 0 else 1.6; disse = k; ato = GESTO.get(k, []).duplicate(); ato_t = 0; ocio = 6.0; return v
func _boca() -> int:
	var p := Som.ponto_voz(); if p < 0: return 0
	var b: String = bocas.get(diz, ""); var i := int(p * 30); return int(b[i]) if i < b.length() else 0
func _balao() -> void:
	if diz_t <= 0: return
	var a := minf(1, diz_t * 6); var l := Dados.fonte.get_string_size(diz, HORIZONTAL_ALIGNMENT_LEFT, -1, 17).x + 28; var duas := l > 420; var f1 := diz; var f2 := ""
	if duas: var c := diz.find("! ") + 1; f1 = diz.substr(0, c); f2 = diz.substr(c + 1); l = maxf(Dados.fonte.get_string_size(f1, HORIZONTAL_ALIGNMENT_LEFT, -1, 17).x, Dados.fonte.get_string_size(f2, HORIZONTAL_ALIGNMENT_LEFT, -1, 17).x) + 28
	var r := Rect2(maxf(12, 250 - l * .5), 12, l, 52 if duas else 32); var cx := 272.0
	for z in 2: var g := 4.0 if z == 0 else 0.0; var c := Color("1a1030", a) if z == 0 else Color(1, 1, 1, a); balao.draw_rect(r.grow(g), c); balao.draw_rect(Rect2(r.position + Vector2(-g - 4, 4 - g), Vector2(r.size.x + g * 2 + 8, r.size.y - 8 + g * 2)), c); for k in 4: balao.draw_rect(Rect2(cx - g + k * 3, r.end.y + k * 4 - (0 if z == 0 else 0), 16 - k * 4 + g * 2, 4 + g), c)
	var tx := Color("2a1a48", a); balao.draw_string(Dados.fonte, Vector2(r.position.x, 34), f1, HORIZONTAL_ALIGNMENT_CENTER, l, 17, tx); if duas: balao.draw_string(Dados.fonte, Vector2(r.position.x, 55), f2, HORIZONTAL_ALIGNMENT_CENTER, l, 17, tx)
## pergunta antes de ir; quem já ouviu a pergunta (ou aperta de novo) vai na hora
func _aperta(n: String) -> void:
	if indo: escolheu.emit(n); return
	Som.toca("moeda")
	if FALA.has(n) and disse != n and not OS.get_cmdline_user_args().has("--uiteste"):
		var v := fala(n); indo = v > 0
		if indo:
			await get_tree().create_timer(v + .1).timeout
			if not is_inside_tree() or is_queued_for_deletion(): return
	escolheu.emit(n)
func _exit_tree() -> void: Som.cala()
func _ready() -> void:
	qd = AtlasTexture.new(); folha = Dados.textura("ui/riky_menu"); if bocas.is_empty(): bocas = JSON.parse_string(FileAccess.get_file_as_string("res://fases/boca.json"))
	qd.atlas = folha; qd.region = Rect2(0, 0, 480, 640); $Ricky.texture = qd
	Estilo.nitido($Ricky, 4); Estilo.nitido($Logo, 6)
	$Painel.add_theme_stylebox_override("panel", StyleBoxEmpty.new()); var bs := $Painel/Lista.get_children(); var ic := ["st_live", "st_foguete", "i_disquete", "st_engrenagem", "st_camera", "st_trofeu", "st_estrela"]; $Painel/Lista.add_theme_constant_override("separation", 3)
	for i in bs.size(): Estilo.botao(bs[i], 21, ic[i]); bs[i].custom_minimum_size.y = 40; bs[i].pressed.connect(_aperta.bind(String(bs[i].name)))
	var tem := Salvos.recente() >= 0; $Painel/Lista/continuar.disabled = not tem; $Painel/Lista/continuar.focus_mode = FOCUS_ALL if tem else FOCUS_NONE;
	($Painel/Lista/continuar if tem else $Painel/Lista/novo).grab_focus.call_deferred(); Estilo.rotulo($Dica, 14, Color.WHITE, 5); $Dica.text = ""; $Dica.draw.connect(func(): Controle.linha($Dica, $Dica.size * .5, [["dir", "Escolher"], ["ok", "Confirmar"]], 15)); $Ricky.pivot_offset = Vector2($Ricky.size.x * .5, $Ricky.size.y)
	balao = Control.new(); balao.mouse_filter = MOUSE_FILTER_IGNORE; balao.texture_filter = TEXTURE_FILTER_NEAREST; add_child(balao); balao.draw.connect(_balao)
	if not saudou:
		saudou = true; await get_tree().create_timer(.55).timeout
		if is_inside_tree() and not indo and disse == "": fala("oi"); disse = ""
## quadros da folha riky_menu: 0 sorriso, 1 pisca, 2 A, 3 AH, 4 O, 5 ajeita o óculos, 6 aponta falando, 7 joia, 8 solta o braço, 9 mão sobe, 10 punho, 11 aponta, 12-13 tchau, 14 ri, 15 joia falando
const GESTO := {"oi": [[8, .10], [9, .10], [12, .24], [13, .24], [12, .24], [13, .24], [12, .24], [9, .10], [8, .10]], "continuar": [[8, .10], [10, .16], [-6, 1.5], [10, .10], [8, .10]], "novo": [[8, .10], [9, .10], [5, .85], [9, .10], [8, .10]], "selecionar": [[8, .10], [10, .14], [-6, 1.3], [10, .10], [8, .10]], "opcoes": [[8, .12], [-7, 1.8], [8, .12]], "galeria": [[8, .10], [9, .10], [12, .24], [13, .24], [12, .24], [13, .24], [9, .10], [8, .10]], "conquistas": [[8, .12], [-7, 2.0], [8, .12]], "creditos": [[14, .9]]}
const PARADO := [[[8, .11], [9, .11], [5, 1.15], [9, .10], [8, .10]], [[8, .12], [7, 1.3], [8, .12]], [[14, 1.2]], [[8, .10], [10, .16], [11, 1.1], [10, .10], [8, .10]]]
var ato := []; var ato_t := 0.0; var ocio := 5.0; var qual := 0; var quadro := -1; var mola := 0.0
func _process(d: float) -> void:
	t += d; if diz_t > 0: diz_t = maxf(0, diz_t - d)
	if diz_t <= 0 and ato.is_empty():
		ocio -= d
		if ocio <= 0: ato = PARADO[qual % 4].duplicate(); ato_t = 0; qual += 1; ocio = 6.5
	var boca := _boca() if diz_t > 0 else 0; var q: int = [0, 0, 2, 2, 3, 4][boca]; var z := fposmod(t, 4.3)
	if q == 0 and ((z > 2.0 and z < 2.13) or (z > 2.28 and z < 2.38)): q = 1
	if not ato.is_empty():
		var g: int = ato[0][0]; ato_t += d
		q = g if g >= 0 else ((6 if boca > 1 else 11) if g == -6 else (15 if boca > 1 else 7))
		if ato_t >= ato[0][1]: ato_t -= ato[0][1]; ato.pop_front()
	if q != quadro:
		if quadro >= 0 and (q > 4) != (quadro > 4): mola = 1.0
		quadro = q; qd.region = Rect2(q % 8 * 480, q / 8 * 640, 480, 640)
	mola = move_toward(mola, 0, d * 4.5); var m := sin(mola * PI) * .022; var fala_ := Som.boca() * .012 if diz_t > 0 else 0.0
	$Ricky.rotation = sin(t * 1.3) * .004; $Ricky.scale = Vector2(1 - sin(t * 2) * .004 - m * .6, 1 + sin(t * 2) * .010 + m + fala_)
	balao.queue_redraw(); $Dica.queue_redraw(); $Logo.position.y = 12 + sin(t * 1.5) * 3
func _unhandled_input(e: InputEvent) -> void: if e.is_action_pressed("ui_cancel"): Som.toca("bloco"); escolheu.emit("titulo")
