import json,re
p='src/jogo.gd'; s=open(p).read()
def t(a,b,n=1):
    global s
    assert s.count(a)>=1,a[:90]; s=s.replace(a,b,n)
# bandeira que tremula
a=s.index('Dados.sp(self, "bandeira", 0, b.x, b.y + 7'); b=s.index(';',a)
s=s[:a]+'_bandeira(b.x, b.y + 7, i <= marco)'+s[b:]
t('func _finca(x: float, y: float, w: float) -> void:','''## bandeira: o mastro fica parado e o pano ondula coluna por coluna, com luz e sombra nas dobras; ao ser tocada, sobe e vibra
var band_t := {}
func _bandeira(x: float, y: float, on: bool) -> void:
	var m: Dictionary = Dados.meta.bandeira; var a: Array = m.q[0]; var k: float = m.k; var tx: Texture2D = Dados.fo(m.folha); var c := Color.WHITE if on else Color(.62, .64, .80); var id_ := int(x)
	if on and not band_t.has(id_): band_t[id_] = q
	var novo := clampf(1.0 - (q - int(band_t.get(id_, -999))) / 70.0, 0, 1); var o := Vector2(x - a[4] * k, y - a[5] * k); var forca := (3.4 if on else 2.0) + novo * 5.0 + absf(f.sopro) * .6; var vel_ := .11 + novo * .16
	var desce := (0.0 if on else 62.0) * (1.0 if not on else 0.0)
	draw_texture_rect_region(tx, Rect2(o, Vector2(40, a[3]) * k), Rect2(a[0], a[1], 40, a[3]), c); draw_texture_rect_region(tx, Rect2(o + Vector2(40, 140) * k, Vector2(a[2] - 40, a[3] - 140) * k), Rect2(a[0] + 40, a[1] + 140, a[2] - 40, a[3] - 140), c)
	for z in 25:
		var sx := 40.0 + z * 3.2; var lw := minf(3.2, a[2] - sx); if lw <= 0: break
		var u := z / 25.0; var on_ := sin(q * vel_ - z * .36); var dy := roundf(on_ * forca * (.25 + u) * 1.0); var luz_ := 1.0 + .20 * cos(q * vel_ - z * .36) * (.3 + u)
		draw_texture_rect_region(tx, Rect2(o + Vector2(sx, 20 + dy + desce) * k, Vector2(lw + .4, 74) * k), Rect2(a[0] + sx, a[1] + 20, lw, 74), Color(c.r * luz_, c.g * luz_, c.b * luz_))
func _finca(x: float, y: float, w: float) -> void:''')
# tapete voador e xícara
t('	var c0 := Color(1, .80, .74) if p.k == "Q" else Color.WHITE; var bp :=','''	if p.k in ["M", "V", "Q"] and tema == "deserto": # tapete voador: ondula, inclina para onde vai e afunda com o peso
		var mt: Dictionary = Dados.meta.tapete; var a: Array = mt.q[0]; var tx: Texture2D = Dados.fo(mt.folha); var em_ := r.plat != null and is_same(r.plat, p); p.peso = lerpf(float(p.get("peso", 0.0)), 1.0 if em_ else 0.0, .12); var inc_ := clampf(p.vx * .035, -.09, .09); var esx := 104.0 / a[2]; var cq := Color(1, .62, .55) if p.k == "Q" and p.cai > 0 and (q / 4) % 2 == 0 else Color.WHITE
		draw_set_transform(Vector2(p.x + tr, p.y - 9), inc_); var nz := 22; for z in nz:
			var sx: float = a[2] * z / nz; var dy := sin(q * .13 - z * .42) * (3.2 - 1.6 * p.peso) + sin(PI * z / nz) * 5.0 * p.peso; draw_texture_rect_region(tx, Rect2(-52 + z * 104.0 / nz, dy - 2, 104.0 / nz + .5, a[3] * esx * .62), Rect2(a[0] + sx, a[1], a[2] / nz, a[3]), cq)
		draw_set_transform(Vector2.ZERO); if q % 9 == int(p.x0) % 9 and not pausado and not mudo and absf(p.x - r.x) < 700: fx.append({"k": "po", "x": p.x + rng.randf_range(-44, 44), "y": p.y + 22, "vx": 0.0, "vy": 22.0, "t": 0, "d": 26, "r": 3.0, "c": Color(1, .85, .4), "s": 0})
		return
	if p.k == "M" and tema in ["colinas", "sombra", "floresta"] and _tem_liq(p): # xícara que atravessa o rio, balançando na onda
		var em_ := r.plat != null and is_same(r.plat, p); p.peso = lerpf(float(p.get("peso", 0.0)), 1.0 if em_ else 0.0, .10); Dados.sp(self, "xicara", 0, p.x + tr + 6, p.y + 54 + p.peso * 4 + sin(q * .07 + p.x0) * 1.5, 1 if p.vx >= 0 else -1, 1.15, Color.WHITE, sin(q * .05 + p.x0) * .05 + clampf(p.vx * .02, -.05, .05)); return
	var c0 := Color(1, .80, .74) if p.k == "Q" else Color.WHITE; var bp :=''')
t('func _des_plat(p: Dictionary) -> void:','''func _tem_liq(p: Dictionary) -> bool:
	if p.has("liq_"): return p.liq_
	p.liq_ = false; for z in range(1, 12): if f.em(floori(p.x0 / 48), floori(p.y0 / 48) + z) in [Fase.LAVA, Fase.AGUA]: p.liq_ = true
	return p.liq_
func _des_plat(p: Dictionary) -> void:''')
# lâmpada gigante no lugar do aparelho: apagada até levar o raio
t('Fase.TERMINAL: Dados.ic(self, "terminal", p + Vector2(24, 24), 48.5)','''Fase.TERMINAL:
				var ac_: int = lampadas.get(kk, -1); var pv := 0.0
				if ac_ >= 0: var dl := q - ac_; pv = 1.0 if dl > 26 else (1.0 if (dl / 3) % 2 == 0 else .2); brilha.append([p + Vector2(24, -14), Color(1, .88, .45), 330.0 * pv, .55]); brilha.append([p + Vector2(24, -14), Color.WHITE, 120.0 * pv, .5])
				Dados.sp(self, "lampada", 1 if pv > .5 else 0, p.x + 24, p.y + 50, 1, 1.0)
				if ac_ < 0 and q % 50 < 6 and absf(p.x - r.x) < 420: draw_polyline(PackedVector2Array([p + Vector2(16, -24), p + Vector2(23, -14), p + Vector2(19, -8), p + Vector2(28, 2)]), Color(1, .95, .5, .9), 2)''')
t('func reage(x: int, y: int, hab: String) -> bool:\n','var lampadas := {} # lâmpadas gigantes já acesas\nfunc reage(x: int, y: int, hab: String) -> bool:\n')
i=s.index('func reage(x: int, y: int, hab'); k=s.index('	if ab.is_empty(): return false\n',i)
s=s[:k]+'	if c == Fase.TERMINAL and hab == "eletrico" and not lampadas.has(y * f.larg + x): lampadas[y * f.larg + x] = q; som("raio"); som("segredo"); clarao = maxf(clarao, .5); treme = 5; faisca(x * 48 + 24, y * 48 - 20, Color(1, .95, .5), 26, 320); if ab.is_empty(): return true\n'+s[k:]
# flor espinhenta
t('func _canhoes() -> void:','''## flor carnívora: fecha quando pisam nela. Apertar PULAR várias vezes abre antes de ela morder
var flor := {}
func _flores() -> void:
	for fl in f.flores:
		if fl.t > 0: fl.t -= 1
		if flor.is_empty() and fl.t == 0 and estado == "joga" and r.chao and absf(r.x - fl.x) < 20 and absf(r.y - fl.y) < 10 and r.estrela == 0 and not r.poder in ["gigante", "mini"]:
			flor = {"f": fl, "t": 0, "n": 0, "ap": ctl.p}; som("ch_mastiga" if ResourceLoader.exists("res://som/ch_mastiga.ogg") else "impacto"); treme = 5; if not Dados.jog.has("viu_flor"): Dados.jog.viu_flor = true; diz("Preso na flor! Aperte PULAR sem parar!")
	if flor.is_empty(): return
	var fl: Dictionary = flor.f; flor.t += 1; if ctl.p and not flor.ap: flor.n += 1; som("bloco", 1.0 + flor.n * .1); faisca(fl.x, fl.y - 40, Color("7ad048"), 4, 120)
	flor.ap = ctl.p; r.x = fl.x; r.vx = 0; r.trava = 3; r.quer_pulo = 0; r.agachado = false; r.giro = 0
	if flor.n >= 5 or flor.t > 110 or r.poder == "cabeludo" and r.lanca > 0 or estado != "joga":
		var morde: bool = flor.n < 5 and flor.t > 110; flor = {}; fl.t = 110; r.trava = 0; r.y -= 4; r.chao = false; r.vy = -560.0; r.vx = r.dir * 190.0; som("mola"); faisca(fl.x, fl.y - 30, Color("e84858"), 12, 220)
		if morde: machuca("planta")
func _des_flor(fl: Dictionary) -> void:
	var pr: bool = not flor.is_empty() and is_same(flor.f, fl); var d := 1.0
	if pr: d = 1.0 - minf(flor.t / 6.0, 1.0) * .42 + sin(q * .9) * .03 * (1 + flor.n)
	elif fl.t > 0: d = lerpf(.62, 1.0, clampf((110 - fl.t) / 40.0, 0, 1))
	var m: Dictionary = Dados.meta.florespinho; var a: Array = m.q[0]; var k: float = m.k * .82; var alt_ := k * (1.0 + (1.0 - d) * .45 + sin(q * .05 + fl.x) * .02)
	draw_set_transform(Vector2(fl.x + (sin(q * 1.7) * 2.0 if pr else 0.0), fl.y + 4), sin(q * .04 + fl.x) * .03, Vector2(k * d, alt_)); draw_texture_rect_region(Dados.fo(m.folha), Rect2(-a[4], -a[5], a[2], a[3]), Rect2(a[0], a[1], a[2], a[3])); draw_set_transform(Vector2.ZERO)
	if pr: for z in 5 - int(flor.n): draw_rect(Rect2(fl.x - 24 + z * 10, fl.y - 92, 7, 7), Color("2a1020")); draw_rect(Rect2(fl.x - 23 + z * 10, fl.y - 91, 5, 5), Color("ffd24a"))
## canhões embutidos na parede''' .replace('## canhões embutidos na parede','')+'func _canhoes() -> void:')
t('_sons_corpo(); _canhoes();','_sons_corpo(); _canhoes(); _flores();')
t('	if estado != "morto": _sombra(r.x, r.y,','	for fl in f.flores: if flor.is_empty() or not is_same(flor.f, fl): if absf(fl.x - cam.x - tela.x * .5) < tela.x: _des_flor(fl)\n	if estado != "morto": _sombra(r.x, r.y,')
# Pedrão: pedras no soco e bola de rocha no terceiro golpe
t('func _soco() -> void:\n','''var ped_n := 0; var ped_q := -99 # sequência do Riky de Pedra
func _soco() -> void:
	if r.poder == "blindado" and not ctl.b and not ctl.u and estado == "joga":
		ped_n = ped_n % 3 + 1 if q - ped_q < 46 else 1; ped_q = q; var px := r.x + r.dir * 40; var py := r.y - 40
		if ped_n == 3: # gancho: arranca uma bola de rocha do chão e manda rolando
			var b := tiro("t_rocha", px, py + 4, r.dir * 330.0, -140.0, 980.0, 100); b.meu = true; b.esc = 2.1; b.raio = 20.0; som("impacto"); treme = 9; poeira(px, r.y, 5); faisca(px, r.y - 6, Color(.7, .68, .66), 12, 260)
		else: for z in 3: var b := tiro("t_rocha", px, py - 6 + z * 8, r.dir * (270.0 + z * 60), -130.0 + z * 50, 760.0, 26); b.meu = true; b.esc = .62 + z * .12
''')
t('elif e.gelo == 0 or t.k == "fogo": e.gelo = 0; e.leva(self, "fogo" if t.k != "bola_raio" else "raio")','elif t.k == "t_rocha": e.gelo = 0; e.leva(self, "soco", 3 if t.has("raio") else 1)\n				elif e.gelo == 0 or t.k == "fogo": e.gelo = 0; e.leva(self, "fogo" if t.k != "bola_raio" else "raio")')
t('absf(e.x - t.x) > e.w * .5 + 12 or t.y < e.y - e.h - 12','absf(e.x - t.x) > e.w * .5 + 12 + t.get("raio", 0.0) or t.y < e.y - e.h - 12 - t.get("raio", 0.0)')
t('if t.k != "bola_raio": fim = true; break','if t.k != "bola_raio" and not t.has("raio"): fim = true; break')
t('var es_: float = 1.0; var al_ := 1.0;','var es_: float = t.get("esc", 1.0); var al_ := 1.0;')
# tocha: o fogo sobe pelo corpo antes de tomar conta, e pisca no fim
t('	if sup != null and sup.p == "cabeludo" and Dados.meta.has("r13_tocha_" + a): return','	if sup != null and sup.p == "cabeludo" and (sup.t < 26 and not (sup.t > 9 and (sup.t / 3) % 2 == 0) or sup.t > 440 and (sup.t / 4) % 2 == 0): return "r13_cabeludo_" + a if Dados.meta.has("r13_cabeludo_" + a) else ""\n	if sup != null and sup.p == "cabeludo" and Dados.meta.has("r13_tocha_" + a): return')
open(p,'w').write(s)
p='src/super.gd'; s=open(p).read()
t('			if t % 4 == 0: Morte.solta(j, "fogo_r"','''			if t <= 30: # pega fogo dos pés à cabeça
				var hy := r.y - t * 2.7; if t % 2 == 0: for z in 2: Morte.solta(j, "fogo_r", r.x + (z * 2 - 1) * (10 + t % 5), hy + j.rng.randf_range(-4, 8), 20, 1.5, 0, -40)
				if t == 30: Morte.solta(j, "px_brasa", r.x, r.y + 4, 30, 1.6); j.som("fogo"); j.treme = 6; j.clarao = .35
			if t > 440 and t % 5 == 0: Morte.solta(j, "puf", r.x + j.rng.randf_range(-12, 12), r.y - j.rng.randf_range(20, 70), 20, .9, 0, -50)
			if t % 4 == 0: Morte.solta(j, "fogo_r"''')
t('"dur": 480, "para": 0, "chefe": 2, "voz": "Tô pegando fogo!"','"dur": 480, "para": 26, "chefe": 2, "voz": "Tô pegando fogo!"')
open(p,'w').write(s)
p='src/cena.gd'; s=open(p).read()
t('int(ft * 11) % 8 if fal.get("q", "") == k and _soa() else int(t * 5.5) %','int(ft * 5.5) % 8 if fal.get("q", "") == k and _soa() else int(t * 2.6) %')
open(p,'w').write(s)
p='src/fase.gd'; s=open(p).read()
t('	f._assenta();','	if f.info.has("flores"): for z in f.info.flores.split(";"): var u: PackedStringArray = z.split(":"); f.flores.append({"x": (float(u[0]) + .5) * T, "y": (float(u[1]) + 1) * T, "t": 0})\n	f._assenta();')
t('var movidos := []','var movidos := []; var flores := []')
open(p,'w').write(s)
