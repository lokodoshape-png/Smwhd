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
		if pr.atual.mundo == 10: pr.atual._mundo(0, 1); pr.atual.no = 1; pr.atual.pos = pr.atual._p(1) # jogo novo começa na praça
		pr.atual._entra(); await get_tree().create_timer(2.0).timeout; var bom: bool = pr.nome == "jogo" and pr.jogo != null; print("JOGAR após %.2fs do mapa: %s" % [atraso, "entrou" if bom else "TRAVOU"]); falhas += 0 if bom else 1; if not bom: print("   nome ", pr.nome, " mundo ", pr.atual.get("mundo"), " sel ", pr.atual.get("sel"), " onde ", Dados.jog.get("onde"), " nov ", pr.atual.get("novid"), " trocando ", pr.trocando)
		pr._fecha_jogo(); pr.mostra("menu_principal"); await get_tree().create_timer(.3).timeout
	print("ENTRA falhas=%d" % falhas); get_tree().quit()
