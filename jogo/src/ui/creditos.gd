extends Control
signal voltar; var uma := false; var saiu := false # depois do final os créditos rolam uma vez só e a história continua
const T := [["RICKY WORLD", 1], ["Desenvolvido por", 2], ["RAFIUX", 0], ["Criação e direção", 2], ["Rafiux", 0], ["Personagens e referências de arte", 2], ["Rafiux", 0], ["Programação, arte complementar, músicas e efeitos", 2], ["Feitos com ajuda do Claude, da Anthropic", 0], ["Personagens, inimigos, chefes, cenários e cenas", 2], ["Desenhados com o SpriteCook", 0], ["Música da abertura e do final", 2], ["Pixel Drift, de Pecan Pie", 0], ["Frutas e objetos", 2], ["Pixel Art Atlas, de Angais, e PtDesigns, CC0", 0], ["Efeitos de golpes e explosões", 2], ["pixelfx, de Patch, licença MIT", 0], ["Trilha das fases e efeitos sonoros", 2], ["Soundza (soundza.com)", 0], ["Vozes do Ricky, dos chefes e dos esquilos", 2], ["Criadas com inteligência artificial", 0], ["Portais", 2], ["Rift Garden, de HandPress, CC0", 0], ["Motor do jogo", 2], ["Godot Engine, licença MIT", 0], ["© Juan Linietsky, Ariel Manzur e colaboradores", 0], ["Instrumentos da trilha", 2], ["FluidR3 GM, de Frank Wen, licença MIT", 0], ["Fonte", 2], ["Jersey 15, licença SIL Open Font", 0], ["Obrigado por jogar!", 1]]
var t := 0.0
func _ready() -> void: Estilo.painel($Painel); Estilo.rebites($Painel); $Painel/Rolo.draw.connect(_rolo); $Painel/Rolo.clip_contents = true; Estilo.botao($voltar, 19, "i_play"); $voltar.pressed.connect(_sai); $voltar.grab_focus.call_deferred()
func _process(d: float) -> void:
	t += d; $Painel/Rolo.queue_redraw()
	if uma and not saiu and (t - 1.5) * 34 > _total() + 40: saiu = true; voltar.emit()
func _rolo() -> void:
	var r: Control = $Painel/Rolo; var tot := 0.0; for l in T: tot += [30, 66, 50][l[1]]
	var y := r.size.y - fposmod(maxf(0, t - 1.5) * 34 + r.size.y * .97, tot + r.size.y)
	for l in T: y += [30, 66, 50][l[1]]; if y > -20 and y < r.size.y + 40: Dados.txt(r, Vector2(r.size.x * .5, y), l[0], [20, 34, 17][l[1]], [Color.WHITE, Color("ffd83a"), Color("e8d2ad")][l[1]], 1)
func _total() -> float:
	var s := 0.0
	for l in T: s += [30, 66, 50][l[1]]
	return s
func _sai() -> void:
	if saiu: return
	saiu = uma; Som.toca("bloco"); voltar.emit()
func _unhandled_input(e: InputEvent) -> void: if e.is_action_pressed("ui_cancel"): _sai(); get_viewport().set_input_as_handled()
