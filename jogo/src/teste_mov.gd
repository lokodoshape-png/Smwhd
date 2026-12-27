extends Node
## --movteste 1: mede os movimentos novos numa sala de prova feita na hora
const N := {"d": 0, "p": false, "c": false, "b": false, "u": false}
var ok := 0; var ruim := 0
func e(c: bool, n: String) -> void: print(("ok   " if c else "FALHA ") + n); ok += 1 if c else 0; ruim += 0 if c else 1
func c(d := 0, p := false, b := false, u := false) -> Dictionary: return {"d": d, "p": p, "c": false, "b": b, "u": u}
func sala(lin: Array) -> Fase:
	var f := Fase.new(); f.id = "prova"; f.larg = lin[0].length(); for l in lin: f._linha(l)
	return f
func _ready() -> void:
	var v := "......................"
	var f := sala([v, v, v, v, v, v, v, v, v, v, v, "######################", "######################"]); var ch := 11 * 48.0
	var r := Ricky.new(); r.x = 300; r.y = ch; for i in 10: r.passo(N, f)
	# altura do salto normal e do segundo seguido
	var alt := [0.0, 0.0]
	for k in 2:
		r.passo(c(0, true), f); while not r.chao: alt[k] = maxf(alt[k], ch - r.y); r.passo(c(0, r.vy < 0), f)
		r.passo(N, f)
	print("salto 1: %.0f  salto 2 seguido: %.0f (%.2f blocos)" % [alt[0], alt[1], alt[1] / 48]); e(alt[1] > alt[0] * 1.2, "segundo salto seguido sobe mais")
	for i in 30: r.passo(N, f)
	var a3 := 0.0; r.passo(c(0, true), f); while not r.chao: a3 = maxf(a3, ch - r.y); r.passo(c(0, r.vy < 0), f)
	e(absf(a3 - alt[0]) < 4, "depois de esperar volta ao salto normal")
	for i in 30: r.passo(N, f)
	# bundada
	r.passo(c(0, true), f); for i in 14: r.passo(c(0, true), f)
	r.passo(N, f); r.passo(c(0, false, true), f); e(r.bunda > 0, "baixo no ar começa a bundada"); var n := 0; r.eventos.clear(); while not r.chao and n < 200: r.passo(c(0, false, true), f); n += 1
	var bateu := false; for z in r.eventos: if z[0] == "bundada": bateu = true
	e(bateu, "bundada chega ao chão com impacto (%d quadros)" % n)
	# parede e beirada
	var g := sala(["....................", "....................", "....................", "....................", "....................", "............########", "............########", "............########", "............########", "............########", "............########", "####################"])
	r = Ricky.new(); r.x = 12 * 48 - 40; r.y = 11 * 48; for i in 5: r.passo(N, g)
	r.passo(c(1, true), g); n = 0; var esc := false; while n < 80 and not esc: r.passo(c(1, r.vy < -100), g); esc = r.parede == 1 and r.vy > 0; n += 1
	e(esc and r.vy <= Ricky.ESCORREGA + 1, "encostado na parede escorrega devagar"); var y0 := r.y; r.passo(c(1, false), g); r.passo(c(1, true), g); e(r.vx < -200 and r.vy < -500, "pulo na parede joga para o outro lado"); n = 0; while r.vy < 0 and n < 60: r.passo(c(0, true), g); n += 1
	e(r.y < y0 - 60, "pulo na parede ganha altura (%.0f)" % (y0 - r.y))
	r = Ricky.new(); r.x = 12 * 48 - 30; r.y = 5 * 48 + 20; r.vy = 40; n = 0; while r.borda == 0 and n < 60: r.passo(c(1), g); n += 1
	e(r.borda > 0, "caindo rente ao abismo ele segura na beirada"); for i in 40: r.passo(N, g)
	e(r.borda > 0, "fica pendurado sem cair"); r.passo(c(0, true), g); n = 0; while n < 70: r.passo(c(1, true), g); n += 1
	e(r.chao and absf(r.y - 5 * 48) < 2 and r.x > 12 * 48 - 14, "pular na beirada sobe para o topo (y=%.0f x=%.0f)" % [r.y, r.x])
	print("MOV ok=%d falhas=%d" % [ok, ruim]); get_tree().quit()
