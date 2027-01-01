extends Node
## --trenoteste 1 --fase 3-14: desce a pista inteira com um piloto que só enxerga o que está na frente e só tem o botão de pular
func topo(f: Fase, cx: int, de: int) -> int:
	for y in range(de, mini(f.alt, de + 16)): if Fase.duro(f.em(cx, y)) or f.em(cx, y) in [Fase.RAMPA_D, Fase.RAMPA_E, Fase.ESPINHO]: return y
	return 999
func _ready() -> void:
	var p := get_parent(); await get_tree().create_timer(.3).timeout; p.set_physics_process(false); var ok := 0; var tot := 0
	for forma in (["gigante"] if p.arg.trenoteste == "3" else ["", "mini", "gigante", "ninja", "capa", "blindado"]):
		for atraso in [0, 1, 2]:
			if p.jogo: p.jogo.queue_free()
			p._inicia("3-14"); await get_tree().process_frame; var j: Jogo = p.jogo; j.set_physics_process(false); j.titulo = 0; j.mudo = true; j.licoes = []; j.r.poder = forma; var x0 := float(j.f.info.treno.split(" ")[0]) * 48; var fim := float(j.f.info.treno.split(" ")[1]) * 48; j.r.x = x0 - 60; j.r.y = j.f.chao(j.r.x, 200, 60); j.volta = Vector2(j.r.x, j.r.y); var c := {"d": 1, "p": false, "c": false, "b": false, "u": false}; var seg_ := 0; var mort := []; var n := 0; var parado := 0; var menor := 9999.0
			j.ctl = c
			while n < 60 * 150 and j.r.x < fim + 60:
				n += 1; c.d = 1
				if j.estado == "joga" and j.r.chao and j.r.treno:
					var cy := int((j.r.y - 4) / 48); var cx := int(j.r.x / 48); var vai := 0
					for k in range(1, 4):
						var tp := topo(j.f, cx + k, cy - 5); var dx: float = (cx + k) * 48.0 - j.r.x - j.r.w * .5
						if tp == 999 or tp > cy + 4: vai = 30 if dx < 26 + atraso * 11 else 0
						elif j.f.em(cx + k, tp) == Fase.ESPINHO and dx < 70 + atraso * 11: vai = 16
						elif Fase.duro(j.f.em(cx + k, tp)) and tp <= cy and j.f.em(cx + k - 1, tp) != Fase.RAMPA_D and j.f.em(cx + k - 1, tp + 1) != Fase.RAMPA_D and dx < 74 + atraso * 11: vai = 22 if tp == cy else 30
						if vai > 0: break
					if vai > 0 and seg_ <= 0: seg_ = vai
				seg_ -= 1; c.p = seg_ > 0
				if p.arg.trenoteste == "2" and j.r.x > 356 * 48 and n < 2600 and n % 3 == 0: print("T ", n, " x ", snappedf(j.r.x / 48, .01), " y ", snappedf(j.r.y / 48, .01), " vx ", int(j.r.vx), " vy ", int(j.r.vy), " chao ", j.r.chao, " p ", c.p, " ag ", j.r.agachado, " sg ", seg_)
				var antes: String = j.estado; j._physics_process(1.0 / 60)
				if antes == "joga" and j.estado == "morto": mort.append([int(j.r.x / 48), int(j.r.y / 48), j.causa, int(j.r.x - j.am.get("p", 0))]); seg_ = 0
				if j.estado == "joga" and j.r.treno: menor = minf(menor, j.r.x - float(j.am.p)); parado = parado + 1 if absf(j.r.vx) < 20 else 0
				if mort.size() > 5: break
			tot += 1; var bom: bool = j.r.x >= fim and mort.is_empty(); ok += 1 if bom else 0
			print("TRENO ", "ok " if bom else "FALHA ", forma if forma else "riky", " atraso ", atraso, " seg ", n / 60, " col ", int(j.r.x / 48), " mortes ", mort, " avalanche mais perto ", int(menor), " danos ", j.danos)
	print("TRENO ok=%d falhas=%d" % [ok, tot - ok]); get_tree().quit()
