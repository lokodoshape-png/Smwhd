extends Node
## --f18teste 1 --fase 1-1: física nova (espinho, descer da plataforma, ninja, nado, escada, capa tonta, curto na água, troca com especial)
var ok := 0; var ruim := 0; var j: Jogo
const N := {"d": 0, "p": false, "c": false, "b": false, "u": false, "r": false, "e": false}
func e(c: bool, s: String) -> void:
	if c: ok += 1
	else: ruim += 1
	print("F18 ", "ok    " if c else "FALHA ", s)
func c(d: Dictionary) -> Dictionary: var x := N.duplicate(); x.merge(d, true); return x
func sala(mapa: Callable, fm := "", x := 600.0, y := 912.0) -> Ricky:
	j.f.t = PackedByteArray(); j.f.larg = 60; j.f.alt = 0
	for l in 24:
		var s := ""
		for k in 60: s += mapa.call(k, l) if mapa.call(k, l) != "" else ("#" if l > 18 else ".")
		j.f._linha(s)
	var r := Ricky.new(); r.poder = fm; r.x = x; r.y = y; r.chao = true; r.dir = 1; j.r = r; j.sup = null; j.esp_usos = 0; j.transf = 0; j.cor = 9; j.estado = "joga"; j.inim.clear(); j.tiros.clear(); j.itens.clear(); j.congela_t = 0; j.espera_f = ""; if fm == "gigante": r.forma_t = 90000
	return r
func roda(d: Dictionary, n: int) -> void: for i in n: j.ctl = c(d); j.passo()
func _ready() -> void:
	var p := get_parent(); j = p.jogo; await get_tree().create_timer(.3).timeout; p.set_physics_process(false); j.set_physics_process(false); j.licoes = []; j.titulo = 0
	for z in [j.f.moedas, j.f.joias, j.f.bandeiras, j.f.molas, j.f.plats, j.f.jatos, j.f.peds, j.f.canhoes, j.f.rodas, j.inim, j.fila, j.f.oc]: z.clear()
	j.f.piscas.clear(); for z in ["saida", "segredo", "chave"]: j.f.set(z, Vector2(1e9, 0))
	var vz := func(_x, _y): return ""
	for fm in ["", "cabeludo", "capa", "eletrico", "gelo", "blindado", "ninja", "submarino", "mineiro", "mini", "nuvem", "gigante"]:
		var duro: bool = fm in ["blindado", "gigante"]
		# espinho de lado
		var r := sala(func(x, y): return "^" if x == 15 and y == 18 else "", fm, 620.0); j.cor = 9; var mx := 0.0; var fu := 0
		for i in 80: j.ctl = c({"d": 1}); var ci: int = j.cor; var pi_ := r.poder; j.passo(); mx = maxf(mx, r.x + r.w * .5); if (j.cor < ci or r.poder != pi_) and fu == 0: fu = i; if fu == 0 and r.inv > 0: fu = i
		if not duro: e(fu > 0, fm + ": encostar de lado no espinho fura")
		e(mx <= 15 * 48 + 1 or r.inv > 0 or duro, fm + ": não atravessa o espinho de lado (%.0f)" % mx)
		# espinho por cima
		r = sala(func(x, y): return "^" if x >= 10 and x <= 16 and y == 18 else "", fm, 624.0, 700.0); r.chao = false; var my := 0.0; r.inv = 0; var c0: int = j.cor
		for i in 200: j.ctl = N; r.x = 624.0; j.passo(); my = maxf(my, r.y)
		e(my <= 18 * 48 + 21, fm + ": não afunda no espinho (%.0f)" % (my - 18 * 48)); e(duro or j.cor < c0 or fm != "", fm + ": cair no espinho machuca")
		# descer da plataforma fina
		r = sala(func(x, y): return "=" if y == 14 else "", fm, 600.0, 14 * 48.0); roda({}, 5); roda({"b": true}, 3); roda({"b": true, "p": true}, 1); roda({"b": true}, 40); e(r.y > 16 * 48, fm + ": baixo + pulo desce da plataforma")
		r = sala(func(x, y): return "=" if y == 14 else "", fm, 600.0, 14 * 48.0); roda({}, 5); roda({"b": true}, 30); e(absf(r.y - 14 * 48) < 2, fm + ": só baixo não cai"); e(r.olha > 20, fm + ": segurar baixo olha para baixo")
		r = sala(vz, fm); roda({"u": true}, 40); e(r.olha < -20, fm + ": segurar cima olha para cima")
		# escada: nenhum poder
		r = sala(func(x, y): return "H" if x == 12 and y > 8 and y < 19 else "", fm, 600.0); roda({"u": true}, 30); var es := r.escada; roda({"u": true, "c": true}, 1); roda({"u": true}, 2); e(es and r.escada and j.tiros.is_empty() and r.giro == 0 and r.soco == 0 and r.lanca == 0, fm + ": na escada não sai golpe")
	# ninja
	var r := sala(vz, "ninja", 300.0); roda({"d": 1, "r": true}, 60); var vn := absf(r.vx); r = sala(vz, "", 300.0); roda({"d": 1, "r": true}, 60); e(vn > absf(r.vx) * 1.2, "ninja corre mais (%.0f x %.0f)" % [vn, absf(r.vx)])
	r = sala(vz, "ninja"); roda({}, 5); var x0 := r.x; roda({"c": true}, 1); roda({}, 30); e(absf(r.x - x0) < 1, "corte do ninja parado não anda (%.1f)" % (r.x - x0))
	r = sala(func(x, y): return "#" if x == 14 and y > 5 else "", "ninja", 14 * 48 - 20.0, 700.0); r.chao = false; r.vy = 60; roda({"d": 1}, 8); var yg := r.y; roda({"d": 1}, 60); e(r.parede == 1 and absf(r.y - yg) < 3, "ninja gruda na parede (%.1f)" % (r.y - yg)); roda({"d": 1, "p": true}, 1); roda({"d": -1, "p": true}, 14); var v1 := r.vy; roda({"d": -1}, 2); roda({"d": -1, "p": true}, 1); e(r.vx < 0 and r.vy < -500 and v1 > r.vy, "solta da parede e ainda tem o pulo duplo (vx %.0f v1 %.0f vy %.0f pulos %d x %.0f y %.0f)" % [r.vx, v1, r.vy, r.pulos, r.x, r.y])
	# capa tonta
	r = sala(vz, "capa"); roda({}, 5); roda({"c": true}, 90); e(r.tonto > 0, "segurar o giro da capa deixa tonto"); roda({}, 120); e(r.tonto == 0, "a tontura passa")
	# nado
	var ag := func(x, y): return "w" if y > 2 and y < 19 else ""
	for fm in ["", "ninja", "capa", "gigante", "mini", "submarino"]:
		r = sala(ag, fm, 300.0, 600.0); roda({}, 10); x0 = r.x; var vs := []; for i in 180: roda({"d": 1}, 1); vs.append(r.vx)
		var vm := (r.x - x0) / 3.0; var pico: float = vs.slice(60).max(); var vale: float = vs.slice(60).min(); roda({}, 30); var des := r.vx; print("F18 nado '%s' media %.0f pico %.0f vale %.0f deslize %.0f" % [fm, vm, pico, vale, des])
		if fm != "submarino": e(vm > 110 and vm < 230 and pico > vale * 1.15 and des > 20, fm + ": nado com braçada e deslize")
		r = sala(ag, fm, 300.0, 800.0); roda({}, 20); var y0 := r.y; roda({"p": true}, 120); e(y0 - r.y > 130, fm + ": segurar pulo sobe nadando (%.0f em 2 s)" % (y0 - r.y)); y0 = r.y; r.y = 400; roda({}, 20); y0 = r.y; roda({}, 60); print("F18 afunda %.0f por s" % (r.y - y0))
	# elétrico na água
	r = sala(func(x, y): return "w" if y > 12 and y < 19 else "", "eletrico", 600.0, 480.0); r.chao = false; r.inv = 0; roda({}, 60); e(r.poder == "" and j.cor == 9, "elétrico perde a forma na água, sem perder coração")
	# trocar de forma com o especial
	r = sala(vz, "cabeludo"); roda({}, 3); roda({"e": true}, 1); roda({}, 3); e(j.sup != null, "especial começou"); j.veste("gelo"); roda({}, 60); e(j.sup != null and r.poder == "cabeludo", "pegar outra forma não corta o especial"); roda({}, 700); e(j.sup == null and r.poder == "gelo", "a forma nova entra quando o especial acaba (%s)" % r.poder)
	# moeda e prêmio por cima e por baixo
	r = sala(func(x, y): return "P" if x == 12 and y == 12 else "", "", 600.0, 500.0); r.chao = false; roda({"b": true}, 1); roda({"b": true}, 40); e(j.itens.size() == 1 and (j.itens[0].y > 13 * 48 if j.itens.size() else false), "bundada: prêmio cai por baixo"); roda({}, 90); e(j.itens.size() == 1 and j.itens[0].y > 17 * 48 if j.itens.size() else true, "prêmio chega ao chão")
	j.mudo = false; r = sala(func(x, y): return "C" if x == 12 and y == 15 else "", "", 600.0); j.fx.clear(); roda({"p": true}, 30); e(j.fx.any(func(z): return z.k == "moedab" and z.r == -1), "cabeçada: moeda sobe"); j.fx.clear(); r = sala(func(x, y): return "C" if x == 12 and y == 12 else "", "", 600.0, 500.0); r.chao = false; roda({"b": true}, 41); e(j.fx.any(func(z): return z.k == "moedab" and z.r == 1), "bundada: moeda desce")
	print("F18 ok=%d falhas=%d" % [ok, ruim]); get_tree().quit()
