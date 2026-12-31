extends Node
## --velhoteste 1: passa cada forma por todas as situações e lista os desenhos do Riky que ainda vêm das folhas antigas
const VELHAS := ["heroi", "novos", "nuvem", "n98", "nadosub", "nado", "nado13", "pendura", "efeitos"]
func _ready() -> void:
	var p := get_parent(); var j: Jogo = p.jogo; await get_tree().create_timer(.3).timeout; p.set_physics_process(false); j.set_physics_process(false); j.licoes = []; j.titulo = 0; var tot := 0; var achou := {}
	for z in [j.f.moedas, j.f.joias, j.f.bandeiras, j.f.molas, j.f.plats, j.f.jatos, j.f.peds, j.f.canhoes, j.f.rodas, j.inim, j.fila, j.f.oc]: z.clear()
	j.f.t = PackedByteArray(); j.f.larg = 60; j.f.alt = 0; j.f.piscas.clear(); for z in ["saida", "segredo", "chave"]: j.f.set(z, Vector2(1e9, 0))
	for y in 24: j.f._linha("#".repeat(60) if y > 18 else "#...................H....uuu....#....." + ("." if y < 6 else "w").repeat(16) + "." .repeat(5) + "#")
	var N := {"d": 0, "p": false, "c": false, "b": false, "u": false, "r": false}; var k := func(o: Dictionary) -> Dictionary: var c := N.duplicate(); c.merge(o, true); return c
	for fm in ["", "cabeludo", "capa", "eletrico", "gelo", "blindado", "ninja", "submarino", "mineiro", "mini", "nuvem", "gigante", "rickanjo"]:
		for cn in [["parado", 6, 19, [[N, 60]]], ["descanso", 6, 19, [[N, 1300]]], ["anda", 4, 19, [[k.call({"d": 1}), 40]]], ["corre", 4, 19, [[k.call({"d": 1, "r": true, "c": true}), 70], [k.call({"d": -1}), 12]]], ["pula", 6, 19, [[k.call({"p": true, "d": 1}), 26], [N, 3], [k.call({"p": true}), 30], [N, 60]]],
			["agacha", 6, 19, [[k.call({"b": true}), 20], [k.call({"b": true, "d": 1}), 20]]], ["rasteira", 4, 19, [[k.call({"d": 1, "r": true}), 30], [k.call({"b": true, "d": 1}), 30]]], ["bundada", 6, 12, [[N, 3], [k.call({"b": true}), 60]]], ["ataca", 6, 19, [[k.call({"c": true}), 2], [N, 9], [k.call({"c": true}), 2], [N, 9], [k.call({"c": true}), 2], [N, 40]]], ["ataca no ar", 6, 14, [[k.call({"c": true}), 2], [N, 40]]], ["ataca baixo", 6, 19, [[k.call({"d": 1}), 3], [k.call({"u": true, "c": true}), 12]]],
			["especial", 6, 19, [[k.call({"b": true}), 6], [k.call({"e": true}), 3], [N, 240]]], ["escada", 20.5, 14, [[k.call({"u": true}), 40], [k.call({"b": true}), 20]]], ["vento", 26, 12, [[N, 60]]], ["parede", 30, 10, [[k.call({"d": 1}), 40]]], ["agua", 44, 12, [[N, 30], [k.call({"d": 1}), 40], [k.call({"u": true, "p": true}), 30], [k.call({"b": true}), 40], [k.call({"d": -1, "c": true}), 20], [k.call({"p": true}), 5], [N, 20]]], ["fundo", 44, 19, [[k.call({"b": true}), 20], [k.call({"d": 1}), 30], [N, 30]]], ["beirada", 31.2, 0, []], ["dano", 6, 19, []], ["tonto", 6, 19, []], ["cambalhota", 6, 10, []], ["morte", 6, 19, []], ["morte queda", 6, 19, []], ["venceu", 6, 19, []], ["vira", 6, 19, []]]:
			j.estado = "joga"; j.et = 0; j.cor = 9; j.sup = null; j.esp_usos = 0; j.transf = 0; j.ocio = 0; j.ocio_fim = 0; j.tiros.clear()
			var r := Ricky.new(); r.poder = fm; r.x = cn[1] * 48.0; r.y = cn[2] * 48.0; r.rasteira = true; r.triplo = true; r.pouso = true; r.ar = 1500; j.r = r; if fm == "gigante": r.forma_t = 90000
			j.ctl = N; Dados.visto_sp.clear(); Dados.visto_som.clear(); Dados.grava = true
			match cn[0]:
				"beirada": r.y = 11 * 48; r.x = 31 * 48 - 4; r.borda = 1; r.borda_l = 1
				"dano": r.inv = 110
				"tonto": r.tonto = 40; r.chao = true
				"cambalhota": r.giro_t = 24
				"morte": j.estado = "morto"; j.caiu = false
				"morte queda": j.estado = "morto"; j.caiu = true
				"venceu": j.estado = "venceu"; r.chao = true
				"vira": j.forma_a = "gelo" if fm != "gelo" else "ninja"; j.transf = 34; j.transf_d = 34
			var ps: Array = cn[3] if cn[3].size() else [[N, 40]]
			for z in ps:
				for q in z[1]:
					j.ctl = z[0]; j.passo(); j.cor = 9; if cn[0] in ["agua", "fundo"]: r.ar = 1500
					if q % (4 if z[1] < 300 else 60) == 0: j.queue_redraw(); await get_tree().process_frame
			Dados.grava = false; tot += 1; if Dados.visto_som.is_empty() and not cn[0] in ["parado", "descanso", "agacha", "anda", "vento", "beirada", "tonto", "cambalhota", "dano", "morte", "morte queda", "venceu", "vira", "fundo"]: print("MUDO %s/%s" % [fm if fm != "" else "riky", cn[0]])
			for n in Dados.visto_sp:
				var fo: String = Dados.meta.get(n, {}).get("folha", ""); if not fo in VELHAS: continue
				var eh := false; for z in ["ricky", "x_", "nv_", "capa_", "mini_", "gigante_", "ninja_", "gelo_", "eletrico_", "mineiro_", "blindado_", "cabeludo_", "submarino_", "rickanjo"]: if n.begins_with(z): eh = true
				if n in ["gelo_lasca", "nv_plat"]: eh = false
				if eh: achou[n] = achou.get(n, []) + ["%s/%s" % [fm if fm != "" else "riky", cn[0]]]
	for n in achou: print("VELHO %s [%s] %s" % [n, Dados.meta[n].folha, ", ".join(achou[n].slice(0, 9))])
	print("VELHO situações=%d desenhos antigos=%d" % [tot, achou.size()]); get_tree().quit()
