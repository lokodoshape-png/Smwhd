extends Node
## --ventoteste 1: mede a coluna de vento (entrada macia, flutuar no topo, sair pulando, descer, não cair nos espinhos)
var ok := 0; var mal := 0
func e(c: bool, t: String) -> void:
	if c: ok += 1; print("VENTO ok ", t)
	else: mal += 1; print("VENTO FALHA ", t)
func _ready() -> void:
	var f := Fase.new(); var L := 30; f.larg = L
	for y in 30: f._linha("#".repeat(L) if y > 26 else ("^".repeat(L) if y == 26 else ".".repeat(12) + ("uuu" if y >= 10 else "...") + ".".repeat(15)))
	var nada := {"d": 0, "p": false, "c": false, "b": false, "u": false}; var topo := {}
	for pd in ["", "nuvem", "gigante", "mini", "capa"]:
		var r := nova(pd); r.y = 4 * 48; r.vy = 600; var tr := 0.0; var va := r.vy; var fundo := 0.0; var fim := []
		for k in 520:
			r.passo(nada, f); if r.ven > 0: tr = maxf(tr, absf(r.vy - va))
			va = r.vy; fundo = maxf(fundo, r.y); if k > 400: fim.append(r.y)
		var amp: float = fim.max() - fim.min(); topo[pd] = (fim.max() + fim.min()) * .5
		e(fundo < 25.5 * 48, "%s cai de cima e não chega ao espinho (fundo %.1f blocos)" % [pd, fundo / 48]); e(amp > 2 and amp < 44, "%s flutua: balanço de %.0f px, a %.1f blocos do topo" % [pd, amp, (topo[pd] - 480) / 48]); e(tr < 130, "%s sem tranco: maior mudança de velocidade por quadro %.0f" % [pd, tr])
	e(topo[""] - topo["nuvem"] > 110, "o Nuvem flutua %.1f blocos acima do Riky" % ((topo[""] - topo["nuvem"]) / 48))
	var r := nova(""); r.y = 25 * 48; var t0 := 0
	for k in 300:
		r.passo(nada, f); if r.y < 11.5 * 48: t0 = k; break
	e(t0 > 0 and t0 < 140, "sobe 13 blocos em %d quadros" % t0)
	for k in 200: r.passo(nada, f)
	var c := nada.duplicate(); c.d = 1; c.p = true; var alto := 1e9; var x0 := r.x
	for k in 60:
		r.passo(c, f); alto = minf(alto, r.y); if r.vy > 0 and r.y > 480: break
	e((480 - alto) / 48 > 2.2 and (r.x - x0) / 48 > 2, "pulo do topo: sobe %.1f blocos e anda %.1f" % [(480 - alto) / 48, (r.x - x0) / 48])
	r = nova(""); r.y = 12 * 48; c = nada.duplicate(); c.b = true; for k in 60: r.passo(c, f)
	e(r.y / 48 > 12.6 and r.y / 48 < 16 and r.bunda == 0, "baixo desce devagar: %.1f blocos em 1 s" % (r.y / 48 - 12))
	print("VENTO ok=%d falhas=%d" % [ok, mal]); get_tree().quit()
func nova(pd: String) -> Ricky: var r := Ricky.new(); r.poder = pd; r.x = 13.2 * 48; r.sim = true; r.dir = 1; return r
