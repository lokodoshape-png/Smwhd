class_name Chefe extends RefCounted
## Chefes de castelo (9) e guardiões de fortaleza (mini-chefes). Cada um tem um roteiro de golpes por fase de combate.
const TAB := {
	"guardiao": ["Guardião da Mata", 100, 88, 6, [["anda", "salto", "leque"], ["salto", "chuva", "anda", "leque"], ["salto", "salto", "chuva", "leque"]], "tiro_verde"],
	"escorpiao_rei": ["Escorpião Dourado", 110, 74, 7, [["anda", "arco", "investida"], ["investida", "arco", "invoca"], ["investida", "arco", "salto", "arco"]], "tiro_verde"],
	"dragao": ["Dragão Glacial", 72, 90, 7, [["leque", "anda", "arco"], ["chuva", "leque", "investida"], ["chuva", "salto", "leque", "investida"]], "tiro_azul"],
	"fantasma_rei": ["Rei Fantasma", 90, 100, 7, [["some", "leque", "invoca"], ["some", "leque", "some", "chuva"], ["some", "roda", "some", "leque"]], "tiro_roxo"],
	"touro": ["Touro de Magma", 90, 72, 8, [["investida", "anda", "onda"], ["investida", "investida", "chuva"], ["investida", "salto", "investida", "onda"]], "tiro_verm"],
	"tempestade": ["Dragão das Tempestades", 84, 90, 8, [["voo", "leque", "anda"], ["voo", "chuva", "voo"], ["voo", "roda", "voo", "chuva"]], "tiro_azul"],
	"golem": ["Golem de Cristal", 110, 108, 9, [["onda", "anda", "salto"], ["salto", "onda", "leque"], ["salto", "salto", "roda", "onda"]], "tiro_roxo"],
	"imperador": ["Imperador Mecânico", 84, 90, 9, [["arco", "anda", "invoca"], ["investida", "roda", "arco"], ["roda", "salto", "investida", "chuva"]], "lamina"],
	"soberano": ["Soberano Dimensional", 80, 104, 12, [["some", "leque", "arco"], ["some", "roda", "voo", "invoca"], ["some", "chuva", "roda", "voo", "onda"]], "tiro_roxo"]}
const MINI := {"cogumelo": ["Cogumelo Ancião", ["salto", "anda", "leque"], "tiro_verde"], "escaravelho": ["Escaravelho-Mor", ["investida", "anda", "arco"], "tiro_verde"], "pinguim": ["Marechal Pinguim", ["arco", "salto", "arco"], "neve"], "lanterna": ["Lanterna Maldita", ["voo", "leque", "some"], "tiro_roxo"], "caranguejo": ["Carapaça de Lava", ["investida", "arco", "onda"], "tiro_verm"], "abelha": ["Abelha-Rainha", ["voo", "invoca", "leque"], "tiro_verde"], "quartzo": ["Titã de Quartzo", ["onda", "salto", "anda"], "tiro_roxo"], "vigia": ["Vigia-Mestre", ["voo", "roda", "chuva"], "lamina"], "cavaleiro": ["Cavaleiro do Vazio", ["investida", "salto", "leque"], "tiro_roxo"]}
var id := ""; var nome := ""; var mini := false; var x := 0.0; var y := 0.0; var vx := 0.0; var vy := 0.0; var w := 80.0; var h := 80.0; var dir := -1; var hp := 6; var maxhp := 6
var chao := false; var rampa := false; var t := 0; var et := 0; var golpe := "entra"; var ig := 0; var rot := []; var tk := ""; var inv := 0; var morre := 0; var ataca := 0; var alfa := 1.0; var fere := true; var esc := 1.0; var y0 := 0.0; var fogo := 0; var som_fim := false
static func novo(k: String, px: float, py: float, m: bool) -> Chefe:
	var c := Chefe.new(); c.id = k; c.mini = m; c.x = px; c.y = py; c.y0 = py
	if m:
		var d: Array = MINI[k]; var b: Array = Inimigo.TAB[k]; c.nome = d[0]; c.rot = [d[1], d[1], d[1]]; c.tk = d[2]; c.hp = 4; c.esc = 1.75; c.w = b[0] * 1.6; c.h = b[1] * 1.6
	else: var d: Array = TAB[k]; c.nome = d[0]; c.w = d[1]; c.h = d[2]; c.hp = d[3]; c.rot = d[4]; c.tk = d[5]
	c.maxhp = c.hp; return c
func fase() -> int: return 0 if hp > maxhp * .66 else (1 if hp > maxhp * .33 else 2)
func _prox() -> void:
	var l: Array = rot[fase()]; ig = (ig + 1) % l.size(); golpe = l[ig]; et = 0; ataca = 0; vx = 0
func passo(j) -> void:
	var r: Ricky = j.r; var f: Fase = j.f; var dx := r.x - x; var fr: int = 1 if dx > 0 else -1; t += 1; et += 1; var p := 1.0 + fase() * .18
	if inv > 0: inv -= 1
	if ataca > 0: ataca -= 1
	if morre > 0: morre += 1; vy += 40; vx = 0; f.anda(self, Ricky.DT); if morre % 9 == 0 and morre < 100: j.explode(x + randf_range(-w, w) * .5, y - randf() * h, 0); 
	if morre > 0: return
	var voando := golpe == "voo"
	if not voando: vy = minf(vy + 40, 780)
	match golpe:
		"entra": dir = fr; f.anda(self, Ricky.DT); if et > 80: golpe = rot[0][0]; et = 0; ig = 0
		"anda": dir = fr if et % 40 == 1 else dir; vx = dir * 85.0 * p; f.anda(self, Ricky.DT); if et > 130: _prox()
		"investida":
			if et < 42: dir = fr; vx = -dir * 26.0; f.anda(self, Ricky.DT); ataca = 2
			else:
				vx = dir * 380.0 * p; ataca = 2; if et % 5 == 0: j.poeira(x, y)
				if f.anda(self, Ricky.DT) or et > 130: j.treme = 12; j.som("impacto"); golpe = "tonto"; et = 0; vx = 0
		"tonto": f.anda(self, Ricky.DT); if et > 70: _prox()
		"salto":
			if et == 24: vy = -930; chao = false; vx = clampf(dx * 1.05, -330, 330); dir = fr; ataca = 60
			f.anda(self, Ricky.DT)
			if et > 30 and chao: j.treme = 12; j.som("impacto"); vx = 0; for s in [-1, 1]: j.tiro("onda", x + s * w * .5, y, s * 230 * p, 0, 0, 70); 
			if et > 30 and chao: golpe = "tonto"; et = 20
		"onda": vx = 0; f.anda(self, Ricky.DT); dir = fr; if et > 24: ataca = 2; if et in [40, 74]: j.treme = 8; j.som("impacto"); j.tiro("onda", x + dir * w * .5, y, dir * 270 * p, 0, 0, 110)
		"leque": vx = 0; f.anda(self, Ricky.DT); dir = fr; if et > 20: ataca = 2; if et == 40 or (et == 70 and fase() > 0): j.som("cospe"); for k in range(-1 - (1 if fase() > 1 else 0), 2 + (1 if fase() > 1 else 0)): var a: float = atan2(r.y - 40 - (y - h * .6), dx) + k * .34; j.tiro(tk, x + dir * w * .4, y - h * .6, cos(a) * 210 * p, sin(a) * 210 * p, 0)
		"arco": vx = 0; f.anda(self, Ricky.DT); dir = fr; if et > 16: ataca = 2; if et in [30, 52, 74]: j.som("cospe"); j.tiro(tk, x + dir * w * .3, y - h * .8, clampf(dx * (.7 + (et - 30) * .012), -380, 380), -470, 900)
		"chuva": vx = 0; f.anda(self, Ricky.DT); ataca = 2; if et % int(17 / p) == 0 and et < 110: j.tiro(tk, r.x + randf_range(-190, 190), y0 - 420, 0, 60, 330)
		"roda": vx = 0; f.anda(self, Ricky.DT); ataca = 2; if et in [30, 64]: j.som("laser"); for k in 8: var a := k * TAU / 8 + et * .01; j.tiro(tk, x, y - h * .5, cos(a) * 190, sin(a) * 190, 0)
		"invoca": vx = 0; f.anda(self, Ricky.DT); ataca = 2; if et == 40 and j.inim.size() < 3: j.som("some"); j.novos.append(Inimigo.novo({"escorpiao_rei": "escorpiao", "fantasma_rei": "morcego", "imperador": "drone", "soberano": "olho", "abelha": "abelha"}.get(id, "slime"), x - dir * 60, y - (150 if id != "escorpiao_rei" else 20)))
		"some":
			vx = 0; f.anda(self, Ricky.DT); alfa = maxf(0, 1 - et / 24.0) if et < 50 else minf(1, (et - 50) / 24.0); fere = alfa > .8
			if et == 48: x = clampf(r.x + (230 if randf() < .5 else -230), j.arena.x + w, j.arena.y - w); j.som("some"); dir = 1 if r.x > x else -1
			if et > 90: alfa = 1; fere = true; _prox()
		"voo":
			if et < 40: vy = move_toward(vy, -300, 40); y = maxf(y + vy / 60, y0 - 230); dir = fr
			elif et < 80:
				x += dir * 40 / 60.0
				ataca = 2
				if et == 79:
					var a: float = atan2(r.y - y, dx)
					vx = cos(a) * 460 * p
					vy = maxf(150, sin(a) * 460 * p)
			else:
				ataca = 2; x += vx / 60; y += vy / 60; if y >= y0: y = y0; golpe = "tonto"; et = 0; vx = 0; vy = 0; j.som("impacto"); j.treme = 8
	x = clampf(x, j.arena.x + w * .5, j.arena.y - w * .5)
	if golpe in ["leque", "arco", "onda", "roda", "invoca", "chuva"] and et > 120 / p: _prox()
func leva(j, de: String, n := 1) -> bool:
	if inv > 0 or morre > 0 or alfa < .7: return false
	if de == "fogo":
		fogo += 1; j.som("acerta"); if fogo < 3: return true
		fogo = 0
	hp -= n; inv = 80; j.som("chefe_dano"); j.treme = 8
	if hp <= 0: morre = 1; ataca = 0; alfa = 1; j.tiros.clear()
	elif golpe != "voo": golpe = "tonto"; et = 36
	return true
func quadro() -> Array:
	var p := id + ("G" if mini and Dados.meta.has(id + "G_anda") else ""); if morre > 0: return [p + "_morto", 0]
	if ataca > 0 and Dados.meta.has(p + "_ataca"): return [p + "_ataca", (t / 14) % Dados.meta[p + "_ataca"].q.size()]
	return [p + "_anda", (t / 9) % Dados.meta[p + "_anda"].q.size()]
