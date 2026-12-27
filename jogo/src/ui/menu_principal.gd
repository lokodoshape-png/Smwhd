extends Control
signal escolheu(o: String)
var t := 0.0; var qd: AtlasTexture
func _ready() -> void:
	qd = AtlasTexture.new(); qd.atlas = Dados.textura("ui/ricky_bracos_vivo"); qd.region = Rect2(0, 0, 480, 640); $Ricky.texture = qd
	Estilo.painel($Painel); Estilo.rebites($Painel); var bs := $Painel/Lista.get_children(); var ic := ["st_live", "st_foguete", "i_disquete", "st_engrenagem", "st_camera", "st_trofeu"]; $Painel/Lista.add_theme_constant_override("separation", 6)
	for i in bs.size(): Estilo.botao(bs[i], 21, ic[i]); bs[i].custom_minimum_size.y = 45; bs[i].pressed.connect(func(): Som.toca("moeda"); escolheu.emit(bs[i].name))
	var tem := Salvos.recente() >= 0; $Painel/Lista/continuar.disabled = not tem; $Painel/Lista/continuar.focus_mode = FOCUS_ALL if tem else FOCUS_NONE; ($Painel/Lista/continuar if tem else $Painel/Lista/novo).grab_focus.call_deferred(); Estilo.rotulo($Dica, 14, Color.WHITE, 5); $Dica.text = ""; $Dica.draw.connect(func(): Controle.linha($Dica, $Dica.size * .5, [["dir", "Escolher"], ["ok", "Confirmar"]], 15)); $Ricky.pivot_offset = Vector2($Ricky.size.x * .5, $Ricky.size.y)
func _process(d: float) -> void: t += d; var fq := int(t * 7) % 12; qd.region = Rect2(fq % 4 * 480, fq / 4 * 640, 480, 640); $Dica.queue_redraw(); $Ricky.scale = Vector2(1, 1 + sin(t * 2) * .01); $Logo.position.y = 12 + sin(t * 1.5) * 3
func _unhandled_input(e: InputEvent) -> void: if e.is_action_pressed("ui_cancel"): Som.toca("bloco"); escolheu.emit("titulo")
