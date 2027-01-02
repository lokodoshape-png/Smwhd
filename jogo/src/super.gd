class_name Super extends RefCounted
## Especiais de cada forma. Cada um tem um papel: ataque, defesa, controle, cura, voo ou invocação.
## No máximo 2 por fase; no chefe, cada uso tira no máximo o que está em "chefe".
const RECARGA := 3600; const USOS := 2
const TAB := {
	"": {"nome": "Chuva de Like", "papel": "Ataque e cura", "txt": "Corações caem na tela inteira e derrubam os inimigos. Pegue 4 deles para ganhar um coração.", "dur": 330, "para": 45, "chefe": 1, "voz": "Chuva de like!", "som": "sup_luz"},
	"cabeludo": {"nome": "Tocha Viva", "papel": "Ataque em movimento", "txt": "O corpo vira fogo por 8 segundos: quem encosta queima e nada machuca você.", "dur": 480, "para": 26, "chefe": 2, "voz": "Tô pegando fogo!", "som": "sup_tocha"},
	"eletrico": {"nome": "Tempestade", "papel": "Ataque na tela toda", "txt": "Parado, com as mãos para o céu, ele chama raios que castigam a tela inteira sem parar.", "dur": 330, "para": 330, "chefe": 2, "voz": "TEMPESTADE!", "som": "sup_tempestade"},
	"gelo": {"nome": "Era do Gelo", "papel": "Controle", "txt": "Congela todos os inimigos da tela, até o chefe, por um bom tempo. Não machuca: aproveite para passar ou bater.", "dur": 420, "para": 40, "chefe": 0, "voz": "Era do gelo!", "som": "sup_nevasca"},
	"ninja": {"nome": "Mil Cortes", "papel": "Execução", "txt": "O tempo para, ele some e corta cada inimigo da tela, um por um.", "dur": 150, "para": 150, "chefe": 2, "voz": "Mil cortes!", "som": "corte"},
	"blindado": {"nome": "Fortaleza", "papel": "Defesa", "txt": "Pedras giram em volta dele por 10 segundos: quebram os tiros e ninguém consegue ferir você.", "dur": 600, "para": 0, "chefe": 1, "voz": "Fortaleza de pedra!", "som": "sup_terremoto"},
	"gigante": {"nome": "Terremoto", "papel": "Ataque no chão", "txt": "Três pisadas que abrem o chão para os dois lados e acertam todos que estão no solo.", "dur": 190, "para": 190, "chefe": 2, "voz": "TERREMOTO!", "som": ""},
	"mineiro": {"nome": "Dinamite", "papel": "Ataque e tesouro", "txt": "Espalha dinamites que explodem inimigos e pedra rachada. Cada explosão solta moedas.", "dur": 250, "para": 0, "chefe": 2, "voz": "Olha a bomba!", "som": ""},
	"capa": {"nome": "Furacão", "papel": "Voo", "txt": "Vira um furacão e voa livre por 6 segundos: segure PULO para subir. Puxa as moedas e joga longe quem encosta.", "dur": 360, "para": 0, "chefe": 1, "voz": "FURACÃO!", "som": "sup_furacao"},
	"submarino": {"nome": "Tsunami", "papel": "Limpa a tela", "txt": "Duas ondas gigantes varrem a tela e levam inimigos e tiros embora.", "dur": 230, "para": 60, "chefe": 1, "voz": "TSUNAMI!", "som": "sup_tsunami"},
	"mini": {"nome": "Ataque dos Minis", "papel": "Invocação", "txt": "Uma multidão de Rikys pequenininhos passa correndo e atropela todo mundo.", "dur": 300, "para": 0, "chefe": 1, "voz": "Ataque dos minis!", "som": "mini_vence"},
	"nuvem": {"nome": "Céu Aberto", "papel": "Cura e proteção", "txt": "O sol aparece, devolve 2 corações, dá um escudo e apaga os tiros da tela.", "dur": 240, "para": 90, "chefe": 0, "voz": "Abre o tempo, São Pedro!", "som": "sup_luz"}}
var p := ""; var t := 0; var d := {}; var resta := 0; var L := []; var alvos := []; var pegos := 0; var lado := 1; var x0 := 0.0; var y0 := 0.0
static func novo(j, forma: String) -> Super:
	var s := Super.new(); s.p = forma; s.d = TAB[forma]; s.resta = s.d.chefe; s.lado = j.r.dir; s.x0 = j.r.x; s.y0 = j.r.y
	if j.chefe != null and (j.chefe.mini or int(Chefe.TAB.get(j.chefe.id, [0, 0, 0, 0, 5])[4]) <= 5): s.resta = mini(1, s.resta)
	j.treme = 8; j.clarao = .5; j.brilha_esp = 24; j._cq("especiais"); if d_som(s) != "": j.som(d_som(s))
	if not j.mudo: Som.voz("ricky", s.d.voz); j.diz(s.d.nome + "!")
	j.fx.append({"k": "anel", "x": j.r.x, "y": j.r.y - 36, "vx": 0.0, "vy": 0.0, "t": 0, "d": 26, "r": 170, "c": j.COR_F.get(forma, Color(1, .85, .3))})
	match forma:
		"ninja":
			for i in s.vistos(j): s.alvos.append(i)
			s.alvos.sort_custom(func(a, b): return absf(a.x - s.x0) < absf(b.x - s.x0)); s.alvos = s.alvos.slice(0, 12)
		"blindado": j.efeito("fx_terra", j.r.x, j.r.y + 4, 1.4)
		"cabeludo": Morte.solta(j, "px_brasa", j.r.x, j.r.y + 4, 34, 1.5)
	return s
static func d_som(s: Super) -> String: return s.d.som
func parado() -> bool: return t < int(d.para)
func para_tempo() -> bool: return p == "ninja"
func prende_chefe() -> bool: return p == "gelo" and t < 210
func vistos(j) -> Array: return j.inim.filter(func(i): return i.morre == 0 and i.x > j.cam.x - 30 and i.x < j.cam.x + j.tela.x + 30 and i.y > j.cam.y - 20 and i.y - i.h < j.cam.y + j.tela.y + 20)
func fere(j, i, n := 2) -> bool: i.inv = 0; return i.leva(j, "especial", n)
func chefe(j) -> void:
	if resta > 0 and j.chefe != null and j.chefe.morre == 0 and not j.chefe.ocupado() and j.chefe.leva(j, "especial"): resta -= 1
func perto(j, x: float, y: float, r: float) -> bool: return j.chefe != null and j.chefe.morre == 0 and absf(j.chefe.x - x) < r + j.chefe.w * .5 and absf(j.chefe.y - j.chefe.h * .5 - y) < r + j.chefe.h * .5
func apaga_tiros(j, x: float, y: float, r: float) -> void:
	for k in range(j.tiros.size() - 1, -1, -1): if not j.tiros[k].meu and Vector2(j.tiros[k].x - x, j.tiros[k].y - y).length() < r: j._fim_tiro(j.tiros[k]); j.tiros.remove_at(k)
func chao(j, x: float, y: float) -> float: var c: float = j.f.chao(x, y, 12); return c if c < INF else y0
## um quadro. Devolve true quando acabou
func passo(j) -> bool:
	t += 1; var r = j.r; var du: int = d.dur
	if r.poder != p or t > du: fim(j); return true
	r.inv = maxi(r.inv, 2)
	if parado(): r.vx = 0
	match p:
		"":
			if t < du - 70 and t % 7 == 0: L.append({"x": j.cam.x + j.rng.randf_range(20, j.tela.x - 20), "y": j.cam.y - 30, "v": j.rng.randf_range(230, 330), "f": j.rng.randi() % 4})
			for k in range(L.size() - 1, -1, -1):
				var c: Dictionary = L[k]; c.y += c.v / 60; var some := false
				for i in vistos(j): if absf(i.x - c.x) < 26 + i.w * .5 and absf(i.y - i.h * .5 - c.y) < 24 + i.h * .5: fere(j, i, 1); some = true; break
				if not some and perto(j, c.x, c.y, 18): chefe(j); some = true
				if absf(r.x - c.x) < 34 and absf(r.y - 36 - c.y) < 50:
					some = true; pegos += 1; j.som("joia", 1.0 + pegos * .06)
					if pegos == 4: j.cor = mini(j.cor + 1, Loja.coracoes()); j.som("cura"); j.efeito("fx_luz", r.x, r.y - 38, 1.3)
				if some or c.y > j.cam.y + j.tela.y + 20 or c.y > j.cam.y + 60 and j.f.duro_em(c.x, c.y + 16): Morte.solta(j, "px_amor", c.x, c.y, 24, 1.1); L.remove_at(k)
		"cabeludo":
			if t <= 30: # pega fogo dos pés à cabeça
				var hy: float = r.y - t * 2.7; if t % 2 == 0: for z in 2: Morte.solta(j, "fogo_r", r.x + (z * 2 - 1) * (10 + t % 5), hy + j.rng.randf_range(-4, 8), 20, 1.5, 0, -40)
				if t == 30: Morte.solta(j, "px_brasa", r.x, r.y + 4, 30, 1.6); j.som("fogo"); j.treme = 6; j.clarao = .35
			if t > 440 and t % 5 == 0: Morte.solta(j, "puf", r.x + j.rng.randf_range(-12, 12), r.y - j.rng.randf_range(20, 70), 20, .9, 0, -50)
			if t % 4 == 0: Morte.solta(j, "fogo_r", r.x - r.dir * 10 + j.rng.randf_range(-12, 12), r.y - j.rng.randf_range(10, 66), 18, 1.3, -r.vx * .05, -50)
			if t % 9 == 0 and r.chao and absf(r.vx) > 40: Morte.solta(j, "px_fogo", r.x - r.dir * 20, r.y + 4, 26, .28)
			j.brilha.append([Vector2(r.x, r.y - 40), Color(1, .5, .15), 200.0, .16 + .04 * sin(t * .4)]); apaga_tiros(j, r.x, r.y - 38, 84)
			for i in vistos(j): if absf(i.x - r.x) < 48 + i.w * .5 and absf(i.y - i.h * .5 - r.y + 38) < 56 + i.h * .5: if fere(j, i, 3): Morte.solta(j, "px_brasa", i.x, i.y + 4, 26, 1.0)
			if perto(j, r.x, r.y - 38, 40): chefe(j)
		"eletrico":
			if t > 24 and t % 8 == 0:
				var V := vistos(j); var a = V[j.rng.randi() % V.size()] if V.size() and j.rng.randf() < .65 else null; var x: float = a.x if a else j.cam.x + j.rng.randf_range(30, j.tela.x - 30); var y: float = a.y if a else chao(j, x, j.cam.y + 90)
				if j.chefe != null and t % 24 == 0: x = j.chefe.x; y = j.chefe.y
				Morte.solta(j, "px_raio", x, y + 6, 30, 1.35); j.brilha.append([Vector2(x, y - 90), Color(.7, .9, 1), 260.0, 1.0]); j.treme = maxi(j.treme, 3); if t % 24 == 0: j.som("mt_raio", j.rng.randf_range(.85, 1.15)); j.clarao = maxf(j.clarao, .28)
				if a: fere(j, a, 2)
			if t > 30 and t % 40 == 0: for i in vistos(j): fere(j, i, 1); Morte.solta(j, "px_choque", i.x, i.y - i.h * .5, 24, .9)
			if t in [90, 240]: chefe(j)
			if t % 10 == 0: apaga_tiros(j, j.cam.x + j.tela.x * .5, j.cam.y + j.tela.y * .5, j.tela.x)
		"gelo":
			if t % 12 == 2:
				for i in vistos(j):
					if i.gelo >= 60: continue
					if i.fam == "chama": fere(j, i, 9)
					else: i.gelo = 420 - t + 90; Morte.solta(j, "px_flocos", i.x, i.y - i.h * .5, 24, .9)
			if t < 220 and t % 10 == 0: apaga_tiros(j, j.cam.x + j.tela.x * .5, j.cam.y + j.tela.y * .5, j.tela.x)
		"ninja":
			var n := maxi(alvos.size(), 5); var k := (t - 26) / 8
			if t > 24 and (t - 26) % 8 == 0 and k < n:
				var a := Vector2(j.cam.x + j.rng.randf_range(120, j.tela.x - 120), y0 - j.rng.randf_range(20, 190)) if k >= alvos.size() else Vector2(alvos[k].x, alvos[k].y - alvos[k].h * .5)
				if j.chefe != null and j.chefe.morre == 0 and k % 2 == 1: a = Vector2(j.chefe.x, j.chefe.y - j.chefe.h * .5)
				L.append({"x": a.x, "y": a.y, "t": t, "d": 1 if k % 2 else -1}); Morte.solta(j, "px_corte", a.x, a.y, 26, 1.7, (1 if k % 2 else -1) * .01); j.som("mt_corte", 1.0 + k * .03); j.treme = 4
			if t == 36 + n * 8:
				j.clarao = .9; j.treme = 12; j.som("quebra"); for i in alvos: if i.morre == 0: fere(j, i, 5)
				chefe(j)
			if t == 40 + n * 8 and t < du - 14: t = du - 14
			if t == du - 1 and resta > 0: if j.chefe and not j.chefe.ocupado(): j.chefe.inv = 0; chefe(j)
		"blindado":
			for k in 6:
				var q := pedra(j, k); apaga_tiros(j, q.x, q.y, 38)
				for i in vistos(j): if absf(i.x - q.x) < 20 + i.w * .5 and absf(i.y - i.h * .5 - q.y) < 20 + i.h * .5 and i.inv == 0: fere(j, i, 2); Morte.solta(j, "px_bate", q.x, q.y, 20, .7); j.som("impacto")
				if perto(j, q.x, q.y, 14): chefe(j)
			if t % 3 == 0: apaga_tiros(j, r.x, r.y - 38, 76)
		"gigante":
			for s in 3:
				var u := t - 26 - s * 54
				if u == 0: j.treme = 18; j.som("sup_terremoto"); Morte.solta(j, "px_baque", r.x, r.y + 4, 34, 1.5); chefe_no_chao(j)
				if u >= 0 and u < 32 and u % 4 == 0:
					for l in [-1, 1]: var x: float = r.x + l * (80 + u * 20.0); var y := chao(j, x, r.y - 90); Morte.solta(j, "px_terra", x, y + 4, 26, .75 + s * .12, l * .01); if u % 8 == 0: j.som("mt_pedra", .8)
				if u >= 0 and u < 34: for i in vistos(j): if absf(absf(i.x - r.x) - 70 - u * 20) < 60 and i.inv == 0 and chao(j, i.x, i.y - 20) - i.y < 60: fere(j, i, 3)
		"mineiro":
			if t % 18 == 6 and t < 150: var k := t / 18; L.append({"x": r.x, "y": r.y - 50, "vx": r.dir * (90.0 + k * 62) * (1 if k % 3 != 2 else -.8), "vy": -470.0 - k % 2 * 90, "t": 0}); j.som("some", 1.3)
			for k in range(L.size() - 1, -1, -1):
				var b: Dictionary = L[k]; b.t += 1; b.vy += 24; var nx: float = b.x + b.vx / 60
				if j.f.duro_em(nx, b.y): b.vx *= -.4
				else: b.x = nx
				b.y += b.vy / 60; var bate: bool = b.vy > 0 and j.f.duro_em(b.x, b.y + 14)
				for i in vistos(j): bate = bate or absf(i.x - b.x) < 24 + i.w * .5 and absf(i.y - i.h * .5 - b.y) < 20 + i.h * .5
				if bate or perto(j, b.x, b.y, 12) or b.t > 110: explode(j, b.x, b.y); L.remove_at(k)
		"capa":
			r.vy = move_toward(r.vy, -290.0 if j.ctl.p or j.ctl.u else (300.0 if j.ctl.b else 60.0), 60); r.pulos = 0; r.voo = 0; if r.y < maxf(130, j.cam.y + 112): r.vy = maxf(r.vy, 40.0) # o furacão não sai pelo alto da tela
			if j.ctl.d != 0: r.vx = move_toward(r.vx, j.ctl.d * 360.0, 40)
			apaga_tiros(j, r.x, r.y - 50, 100)
			for iy in range(-4, 3): for ix in range(-4, 5):
				var cx := floori(r.x / 48) + ix; var km: int = (floori(r.y / 48) + iy) * j.f.larg + cx
				if t % 3 == 0 and cx >= 0 and cx < j.f.larg and j.f.moedas.has(km): j.f.moedas.erase(km); j.ima.append([cx * 48 + 24.0, (floori(r.y / 48) + iy) * 48 + 24.0])
			for i in vistos(j): if absf(i.x - r.x) < 70 + i.w * .5 and absf(i.y - i.h * .5 - r.y + 50) < 80 + i.h * .5 and i.inv == 0: fere(j, i, 2)
			if perto(j, r.x, r.y - 50, 60): chefe(j)
		"submarino":
			for s in 2:
				var x := onda(j, s); if t < 24 + s * 70 or x < j.cam.x - 420 or x > j.cam.x + j.tela.x + 420: continue
				if t == 24 + s * 70 and s > 0: j.som("sup_tsunami")
				j.treme = maxi(j.treme, 3); if t % 5 == 0: Morte.solta(j, "px_respingo", x + lado * 170, y0 + 6, 26, 1.0, lado * 200)
				for i in vistos(j): if absf(i.x - x) < 190: i.x += 0.0 if j.f.duro_em(i.x + lado * (i.w * .5 + 6), i.y - 10) else lado * 4.0; if i.inv == 0: fere(j, i, 2)
				for k in range(j.tiros.size() - 1, -1, -1): if not j.tiros[k].meu and absf(j.tiros[k].x - x) < 190: j.tiros.remove_at(k)
				if j.chefe != null and absf(j.chefe.x - x) < 120: chefe(j)
		"mini":
			if t < 200 and t % 9 == 0: L.append({"x": j.cam.x - 40 if lado > 0 else j.cam.x + j.tela.x + 40, "y": r.y - 40, "vy": 0.0, "h": j.rng.randf_range(330, 470), "f": j.rng.randi() % 5})
			for k in range(L.size() - 1, -1, -1):
				var m: Dictionary = L[k]; m.x += lado * m.h / 60; m.vy = minf(m.vy + 28, 620); m.y += m.vy / 60; var c := chao(j, m.x, m.y - 40)
				if m.y >= c - 1 and m.vy >= 0: m.y = c; m.vy = 0.0
				if j.f.duro_em(m.x + lado * 18, m.y - 12): m.vy = -560.0
				elif m.vy == 0 and (t + k * 7) % 46 == 0: m.vy = -330.0
				for i in vistos(j): if absf(i.x - m.x) < 16 + i.w * .5 and absf(i.y - i.h * .5 - m.y + 16) < 18 + i.h * .5 and i.inv == 0: fere(j, i, 1); m.vy = -380.0; Morte.solta(j, "px_bate", i.x, i.y - i.h * .5, 18, .6); j.som("mini_bate")
				if perto(j, m.x, m.y - 16, 14): chefe(j)
				if m.x < j.cam.x - 90 or m.x > j.cam.x + j.tela.x + 90 or m.y > j.f.alt * 48: L.remove_at(k)
		"nuvem":
			if t in [50, 90]: j.cor = mini(j.cor + 1, Loja.coracoes()); j.som("cura"); j.efeito("fx_luz", r.x, r.y - 38, 1.5); Morte.solta(j, "px_amor", r.x, r.y - 96, 40, 1.2)
			if t == 110: j.escudo = true; j.som("ab_cristal")
			if t % 10 == 0: apaga_tiros(j, j.cam.x + j.tela.x * .5, j.cam.y + j.tela.y * .5, j.tela.x)
			if t % 24 == 20 and t < 200: var V := vistos(j); if V.size(): var a = V[j.rng.randi() % V.size()]; Morte.solta(j, "px_pilar", a.x, a.y + 6, 36, 1.0); fere(j, a, 1)
	return false
func chefe_no_chao(j) -> void: if j.chefe != null and chao(j, j.chefe.x, j.chefe.y - 20) - j.chefe.y < 60: chefe(j)
func explode(j, x: float, y: float) -> void:
	var c := chao(j, x, y - 30); Morte.solta(j, "px_bum", x, (c if c - y < 60 else y + 40) + 6, 40, .62); j.som("ch_bomba"); j.treme = 10; j.clarao = maxf(j.clarao, .3); j.moeda(x, y - 40); j.moeda(x + 20, y - 60)
	for i in vistos(j): if Vector2(i.x - x, i.y - i.h * .5 - y).length() < 120 + i.w * .5: fere(j, i, 3)
	if perto(j, x, y, 80): chefe(j)
	for iy in range(-1, 2): for ix in range(-1, 2): if j.f.em(floori(x / 48) + ix, floori(y / 48) + iy) == Fase.RACHADA: j.bate(floori(x / 48) + ix, floori(y / 48) + iy, 2)
func fim(j) -> void:
	if p == "cabeludo": j.efeito("fx_boom", j.r.x, j.r.y + 4, 1.2)
	if p == "gelo": j.som("mt_gelo")
	if p == "ninja" or p == "gigante": j.r.inv = 40
func pedra(j, k: int) -> Vector2: var a := t * .075 + k * TAU / 6; var e := minf(1, t / 24.0) * (minf(1, (int(d.dur) - t) / 20.0)); return Vector2(j.r.x + cos(a) * 92 * e, j.r.y - 40 + sin(a) * 74 * e)
func onda(j, s: int) -> float: return (j.cam.x - 380 if lado > 0 else j.cam.x + j.tela.x + 380) + lado * (t - 24 - s * 70) * 13.5
## pose do Riky durante o especial: [sprite, quadro] ou vazio para a pose normal
func pose() -> Array:
	match p:
		"eletrico", "gelo", "submarino", "nuvem": if parado(): return ["r13_%s_ceu" % p, t / 6 % 4]
		"": if parado(): return ["r13_ricky_ceu", t / 6 % 4]
		"gigante": var u := (t - 0) % 54; return ["r13_gigante_pula", 1] if u < 24 and t < 160 else ["r13_gigante_bunda", 1] if u < 34 else ["r13_gigante_parado", 0]
		"capa": return ["r13_capa_giro", 7 + t / 2 % 6] # só o miolo do pião, que emenda
		"mineiro": if t < 150 and t % 18 < 12: return ["r13_mineiro_golpe", [0, 2, 4, 5, 6, 7][t % 18 / 2]]
	return []
func pulo() -> float: return -absf(sin(((t % 54) / 26.0) * PI)) * 64 if p == "gigante" and t % 54 < 26 and t < 160 else 0.0
func some() -> bool: return p == "ninja" and t > 14 and t < int(d.dur) - 12
## atrás dos personagens
func atras(j, o: Vector2) -> void:
	var a := minf(1, minf(t / 20.0, (int(d.dur) - t) / 24.0)); var R := Rect2(o - Vector2(8, 8), j.tela + Vector2(16, 16)); var W: float = j.tela.x
	match p:
		"eletrico": j.draw_rect(R, Color(.03, .02, .14, .52 * a))
		"gelo": j.draw_rect(R, Color(.35, .62, 1, .34 * a))
		"ninja": j.draw_rect(R, Color(.10, .02, .16, .66 * a))
		"nuvem", "": j.draw_rect(R, Color(1, .85, .55, .13 * a) if p == "nuvem" else Color(1, .5, .7, .12 * a))
		"cabeludo": j.draw_rect(R, Color(.5, .12, 0, .14 * a))
	if p == "nuvem": Dados.sp(j, "sup_sol", t / 9 % 4, o.x + W * .5, o.y + 132 - (1 - a) * 240, 1, 1.15)
	if p == "capa": Dados.sp(j, "px_tufao", (t / 3 + 3) % 8, j.r.x, j.r.y + 26, -1, 1.45 * a, Color(.8, .92, 1, .5))
	if p == "blindado": for k in 6: var q := pedra(j, k); if sin(t * .075 + k * TAU / 6) < 0: Dados.sp(j, "sup_rocha", t / 7 + k, q.x, q.y)
## na frente dos personagens
func frente(j, o: Vector2) -> void:
	var a := minf(1, minf(t / 20.0, (int(d.dur) - t) / 24.0)); var W: float = j.tela.x; var H: float = j.tela.y
	match p:
		"": for c in L: Dados.sp(j, "sup_coracao", t / 7 + c.f, c.x + sin(t * .07 + c.f) * 5, c.y)
		"eletrico":
			for k in 6: Dados.sp(j, "sup_nuvem", t / 5 + k, o.x + fposmod(k * W / 4.6 + t * (1.0 + k % 2 * .5) - 200, W + 400) - 200, o.y + 44 + k % 2 * 26 - (1 - a) * 200, 1 if k % 2 else -1, 1.12)
			for k in 60: var x := fposmod(k * 137.0 - t * 5, W + 60) - 30; var y := fposmod(k * 71.0 + t * 21, H + 40) - 20; j.draw_line(o + Vector2(x, y), o + Vector2(x - 5, y + 20), Color(.65, .8, 1, .42 * a), 1.5)
		"gelo":
			for k in 150: var v := 5.0 + k % 5 * 2; var g := 3.0 + k % 3 * 1.5; j.draw_rect(Rect2(o + Vector2(fposmod(k * 97.0 - t * v, W + 20) - 10, fposmod(k * 53.0 + t * (1.5 + k % 4) + sin(t * .05 + k) * 14, H + 20) - 10), Vector2(g, g)), Color(1, 1, 1, .85 * a))
			if j.chefe != null and j.chefe.morre == 0 and prende_chefe(): Dados.sp(j, "px_caco", 7, j.chefe.x, j.chefe.y + 6, 1, j.chefe.h / 62.0 * .82, Color(1, 1, 1, .72))
		"ninja":
			for c in L: var u: int = t - c.t; if u < 14: Dados.sp(j, "r13_ninja_golpe", 5, c.x - c.d * (46 - u * 7), c.y + 40, c.d, 1.0, Color(1, .8, 1, 1 - u / 14.0)); j.draw_line(Vector2(c.x - 150 * c.d, c.y + 46), Vector2(c.x + 150 * c.d, c.y - 46), Color(1, 1, 1, .9 - u * .064), 5 - u * .35)
		"blindado": for k in 6: var q := pedra(j, k); if sin(t * .075 + k * TAU / 6) >= 0: Dados.sp(j, "sup_rocha", t / 7 + k, q.x, q.y)
		"mineiro": for b in L: Dados.sp(j, "sup_dinamite", b.t / 5, b.x, b.y)
		"capa": Dados.sp(j, "px_tufao", t / 3 % 8, j.r.x, j.r.y + 26, 1, 1.3 * a, Color(1, 1, 1, .55)); Dados.sp(j, "vento_capa", t / 2 % 8, j.r.x, j.r.y - 30, 1, 1.2, Color(1, 1, 1, .55 * a)); Dados.sp(j, "vento_capa", (t / 2 + 4) % 8, j.r.x, j.r.y + 4, -1, .8, Color(1, 1, 1, .5 * a))
		"submarino":
			for s in 2:
				if t < 24 + s * 70: continue
				var x := onda(j, s); var c := chao(j, x, y0 - 40); var yy := maxf(y0, c) if c < y0 + 200 else y0
				for z in [[330, .42, 3], [235, .62, 2], [130, .80, 1]]: Dados.sp(j, "sup_onda", t / 6 + z[2], x - lado * z[0], yy + 14, lado, z[1], Color(.86, .94, 1, .92)) # o rabo da onda vai baixando
				Dados.sp(j, "sup_onda", t / 6, x, yy + 14, lado, 1.05)
				for z in 5: Dados.sp(j, "px_respingo", (t / 3 + z * 2) % 6, x + lado * (190 - z * 118), yy + 12, lado, .7 + z % 2 * .25, Color(1, 1, 1, .9))
		"mini": for m in L: Dados.sp(j, "r13_mini_corre", t / 4 + m.f, m.x, m.y + 2, lado)
