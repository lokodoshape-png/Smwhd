extends Node
## --tour pasta: passa por todos os menus e pelos mapas e guarda uma foto de cada
var pr; var pa := ""
func _ready() -> void:
	pr = get_parent(); process_mode = PROCESS_MODE_ALWAYS; pa = pr.arg.tour; await _vai(); print("TOUR fim"); get_tree().quit()
func w(s: float) -> void: await get_tree().create_timer(s).timeout
func f(n: String) -> void: await pr.foto(pa + "/" + n + ".png")
func _vai() -> void:
	if pr.arg.has("cheio"):
		for m in range(1, 11): for n in Dados.tipos(m): Dados.jog.feitas["%d-%d" % [m, n]] = true; Dados.jog.abertas["%d-%d" % [m, n]] = true
		await _mapas(); return
	Salvos.apaga(1); Salvos.apaga(2); await w(.5)
	for n in ["tela_titulo", "menu_principal"]: pr.mostra(n); await w(1.3); await f(n)
	for m in ["abrir", "novo"]: pr.modo = m; pr.mostra("selecionar_save"); await w(1.0); await f("save_" + m)
	pr.mostra("opcoes"); await w(1.0); await f("opcoes1")
	var ult: Control = null
	for c in pr.atual.find_children("*", "Button", true, false): if c.visible: ult = c
	if ult: ult.grab_focus()
	await w(.6); await f("opcoes2")
	pr.mostra("conquistas"); await w(1.0); await f("conq1"); pr.atual.alvo = pr.atual._max(); await w(1.2); await f("conq2")
	pr.mostra("creditos"); await w(1.5); await f("cred1"); pr.atual.t = pr.atual._dura() * .4; await w(.4); await f("cred2"); pr.atual.t = pr.atual._dura() * .8; await w(.4); await f("cred3")
	pr.mostra("galeria"); await w(.8)
	for a in 9: pr.atual.aba = a; pr.atual.troca = 0.0; await w(.9); await f("gal%d" % a)
	await _mapas()
func _mapas() -> void:
	for m in range(1, 11): Dados.jog.onde = "%d-3" % m; Dados.jog.dentro = ""; pr.praca = false; pr.mostra("mapa"); await w(2.2); await f("mapa%02d" % m)
	pr.praca = true; pr.mostra("mapa"); await w(2.2); await f("mapa_praca")
