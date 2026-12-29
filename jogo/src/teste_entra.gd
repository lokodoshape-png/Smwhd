extends Node
## Regressão: JOGAR tocado no meio da transição do mapa precisa entrar na fase.
func _ready() -> void:
	var pr = get_parent(); await get_tree().create_timer(1.0).timeout; var falhas := 0
	for atraso in [0.0, .05, .15, .22, .4]:
		Salvos.apaga(0); pr._criar(0); while pr.filmezinho == null: await get_tree().process_frame
		await get_tree().create_timer(.3).timeout; pr.filmezinho._pula()
		while pr.nome != "mapa":
			if pr.fase == "tutorial" and pr.jogo != null and not pr.trocando: pr._fim_tuto()
			await get_tree().process_frame
		if atraso > 0: await get_tree().create_timer(atraso).timeout
		pr.atual._entra(); await get_tree().create_timer(2.0).timeout; var bom: bool = pr.nome == "jogo" and pr.jogo != null; print("JOGAR após %.2fs do mapa: %s" % [atraso, "entrou" if bom else "TRAVOU"]); falhas += 0 if bom else 1
		pr._fecha_jogo(); pr.mostra("menu_principal"); await get_tree().create_timer(.3).timeout
	print("ENTRA falhas=%d" % falhas); get_tree().quit()
