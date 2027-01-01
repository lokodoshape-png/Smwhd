J='src/jogo.gd'; j=open(J).read()
def t(src,a,b):
    assert src.count(a)>=1,a[:100]; return src.replace(a,b,1)
# espinhos do mundo, contínuos de duas em duas casas
j=t(j,'Fase.ESPINHO: _tema("esp_", (b[1] * 7 + b[2]) % 3, p + Vector2(0, 7), Vector2(48, 42))','''Fase.ESPINHO:
				var me: Dictionary = Dados.meta["esp18_%d" % palco.w]; var qe: Array = me.q[0]; var xi := 0
				while f.em(b[1] - xi - 1, b[2]) == Fase.ESPINHO: xi += 1
				var mei := xi % 2; var he: float = qe[3] * 1.1; draw_texture_rect_region(Dados.fo("arte18"), Rect2(p.x, p.y + 50 - he, 48, he), Rect2(qe[0] + qe[2] * .5 * mei, qe[1], qe[2] * .5, qe[3]))''')
# canhões: boca fechada, treme carregando, abre e recua no tiro
a=j.index('				var mc: Dictionary = Dados.meta["can_%d" % palco.w]'); b=j.index('				if kc < 34: brilha.append',a)
j=j[:a]+'''				var atira := kc > 136 or kc < 12; var mc: Dictionary = Dados.meta["can18_%d" % palco.w]; var qc: Array = mc.q[1 if atira else 0]; var carga := clampf((40 - kc) / 40.0, 0, 1) if kc < 40 else 0.0; var inc := .05 * carga * sin(kc * 1.1) - (.10 * clampf((kc - 138) / 12.0, 0, 1))
				draw_set_transform(p + Vector2(24 - dc_ * rec + sin(kc * 2.3) * carga * 1.6, 50), 0, Vector2(-1.1 * dc_ * (1 + inc), 1.1 * (1 - inc))); draw_texture_rect_region(Dados.fo("arte18"), Rect2(-qc[4], -qc[5], qc[2], qc[3]), Rect2(qc[0], qc[1], qc[2], qc[3]), Color.WHITE.lerp(Color(1.35, 1.25, 1.1), carga * .6)); draw_set_transform(Vector2.ZERO)
'''+j[b:]
j=t(j,'const BOCA := [0, 46, 38, 44, 42, 42, 46, 40, 40, 40, 36]','const BOCA := [0, 58, 52, 52, 52, 56, 52, 50, 44, 46, 46]')
# olhar para cima
j=t(j,'	elif a > 230: n = _pose("corre")','	elif r.olha < -8 and a < 12 and _nova("olha") != "" and not (sup != null and sup.p == "cabeludo"): n = _nova("olha"); i = 0; py += sin(q * .07) * .8\n	elif a > 230: n = _pose("corre")')
# ninja: katana nova, parede e varrida
j=t(j,'i = [0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 5, 5, 5, 6, 6, 6, 6, 7, 7, 7, 7, 7][clampi(pk, 0, 22)]; n = _nova("golpe") if _nova("golpe") != "" else n; _uma("golpe", 3, pk,','''n = "k18_golpe"; i = [1, 2, 2, 2, 3, 4, 4, 4, 4, 4, 5, 5, 5, 5, 5, 5, 6, 6, 6, 7, 7, 7, 0][clampi(pk, 0, 22)]
		if not r.chao and pk < 4: n = "k18_salto"; i = 0
		_uma("golpe", 4, pk,''')
j=t(j,'	elif r.parede != 0: n = _pose("parede"); i = 0; d = r.parede\n','	elif r.parede != 0 and r.poder == "ninja": n = "k18_gruda"; i = (q / 22) % 2; d = r.parede; px_ = r.parede * (r.w * .5 + 3.0); py = r.y + 4 + sin(q * .08) * .8\n	elif r.parede != 0: n = _pose("parede"); i = 0; d = r.parede\n')
j=t(j,'	elif r.baixo > 0 and _nova("desliza") != "":','	elif r.baixo > 4 and r.poder == "ninja": n = "k18_baixo"; i = 0; rot = d * .05 * sin(float(Ricky.BAIXO_T - r.baixo) * .5)\n	elif r.baixo > 0 and _nova("desliza") != "":')
j=t(j,'if r.poder == "ninja" and r.giro == 0 and estado != "morto"','if r.poder == "ninja" and r.giro == 0 and not n.begins_with("k18_") and not n.ends_with("_olha") and estado != "morto"')
# mortes por causa
j=t(j,'	elif estado == "morto": \n		if caiu:','''	elif estado == "morto" and r.poder in ["", "nuvem", "mini"] and _morte18() != "":
		var mk := _morte18(); var mt: Dictionary = Dados.meta[mk]; var nq: int = mt.q.size(); var no_ch: bool = r.chao; e = 1.0 if r.poder != "mini" else .56; n = mk; var ts := et - pousou if no_ch else 0
		i = 0 if not no_ch or ts < 16 else nq - 1
		if no_ch and ts > 62 and mk != "m18_gela": n = "m18_triste"; i = 0 if (ts / 40) % 2 == 0 else 1
		if not no_ch and mk in ["m18_tonto", "m18_amassa", "m18_fura", "m18_veneno", "m18_areia"]: rot = -r.dir * et * .05 if mk != "m18_areia" else 0.0
		if no_ch and ts < 10: sy = 1.0 - sin(ts / 10.0 * PI) * (.30 if mk != "m18_gela" else .0)
		if mk == "m18_choca" and i == 0: px_ = sin(et * 2.9) * 3.0; brilha.append([Vector2(r.x, r.y - 40), Color(1, .95, .5), 240.0, .5 + .4 * sin(et * 1.7)])
		if not pausado and not mudo and q != morte_q: morte_q = q; _morte_fx(mk, et, ts)
	elif estado == "morto": 
		if caiu:''')
j=t(j,'func _des_ricky() -> void:','''var morte_q := -1
const MORTE18 := {"m18_queima": ["fogo", "jato", "calor", "explosao", "chama", "brasa", "caranguejo", "vulcao", "panela", "foguete", "abobora", "garcom_f", "lava"], "m18_gela": ["polvo", "pinguim", "lobo", "sorvete", "iglu", "foca", "pingente", "boneco"],
	"m18_choca": ["raio", "laser", "abelha", "drone", "torre", "bateria", "patrulha", "ima", "camera", "aguaviva", "impressora", "cbdrone", "cbrato", "cbtv", "cbcao", "cbninja", "cbcaveira", "cbtanque", "cbbomba", "botnet"], "m18_amassa": ["quartzo", "bode", "tatu", "rochedo", "escaravelho", "geodo", "cavaleiro", "blindado", "ragegamer", "vigia"],
	"m18_fura": ["espinho", "besouro", "ourico", "cacto", "arbusto", "escorpiao", "moranguinho", "planta"], "m18_afoga": ["falta de ar", "peixe", "balao"], "m18_veneno": ["slime", "cogumelo", "aranha", "garcom", "cegonha", "lesma"], "m18_areia": ["areia", "tornado", "mumia"]}
## que tipo de derrota combina com o que acertou o Riky
func _morte18() -> String:
	if causa == "buraco": return ""
	var c := causa; if c == "lava": return "m18_gela" if tema in ["gelo", "ceu"] else "m18_queima"
	for k in MORTE18: if c in MORTE18[k]: return k if Dados.meta.has(k) else ""
	var mu := Salvos.mundo(f.id); return {2: "m18_areia", 3: "m18_gela", 5: "m18_queima", 8: "m18_amassa", 10: "m18_choca"}.get(mu, "m18_tonto") if c == "tiro" or c.begins_with("t_") else "m18_tonto"
func _morte_fx(k: String, a: int, ts: int) -> void:
	match k:
		"m18_queima": if a % 7 == 0: fx.append({"k": "ef", "n": "puf", "x": r.x + rng.randf_range(-12, 12), "y": r.y - 66, "vx": 0.0, "vy": -46.0, "t": 0, "d": 34, "e": .9, "dr": 1, "r": 1, "c": Color(.35, .32, .34)}); if a < 30 and a % 4 == 0: faisca(r.x, r.y - 30, Color(1, .55, .15), 3, 140)
		"m18_gela": if a == 2 or ts == 16: faisca(r.x, r.y - 40, Color(.75, .95, 1), 16, 220); som("gelo"); if ts == 96: faisca(r.x, r.y - 40, Color(.8, .97, 1), 12, 260)
		"m18_choca": if a % 9 == 0 and a < 60: Morte.solta(self, "px_choque", r.x, r.y - 36, 18, .9); som("raio", 1.4)
		"m18_veneno": if a % 10 == 0: faisca(r.x, r.y - 70, Color(.45, .9, .3), 2, 60)
		"m18_fura": if a == 1: faisca(r.x, r.y - 30, Color(.9, .95, .6), 10, 220)
		"m18_areia": if a % 6 == 0: poeira(r.x + rng.randf_range(-22, 22), r.y, 1)
		"m18_afoga": if a % 9 == 0: fx.append({"k": "bolha", "x": r.x + r.dir * 14, "y": r.y - 50, "vx": rng.randf_range(-8, 14), "vy": -60.0, "t": 0, "d": 50, "r": a % 3, "c": Color.WHITE})
func _des_ricky() -> void:''')
# sincelo: coluna de gelo no teto que racha, cai, estoura e vira bicho
j=t(j,'	if e.fam == "toupeira" and e.est in [1, 3]','''	if e.fam == "pingente" and e.morre == 0 and e.gelo == 0 and (e.est < 3 or e.est == 3 and e.et < 46):
		var tp := e.y - e.h - 3; match e.est:
			0: Dados.sp(self, "sincelo", 1 if absf(e.x - r.x) < 210 and (q / 9) % 3 > 0 else 0, e.x, tp, 1, k, c)
			1: Dados.sp(self, "sincelo", 1, e.x + sin(e.et * 2.1) * 2.6, tp, 1, k, c); if q % 5 == 0 and not pausado: faisca(e.x + sin(e.et) * 14, tp + 8, Color(.8, .97, 1), 2, 70)
			2: Dados.sp(self, "sincelo", 2, e.x, tp - 6, 1, k, c)
			3: if e.et < 20: Dados.sp(self, "sincelo", 3, e.x, e.y + 3, 1, k, c)
			else: var nb := clampf((e.et - 20) / 18.0, 0, 1); Dados.sp(self, "sincelo_bicho", 0, e.x, e.y + 2, e.dir, k * (.35 + .65 * nb + .12 * sin(nb * PI)), c, sin(e.et * .9) * .10 * (1 - nb)) # os cacos se juntam e viram o bicho
		return
	if e.fam == "toupeira" and e.est in [1, 3]''')
# água: depois de um instante submerso entra a versão de dentro d'água; fora, a música volta do ponto em que estava
j=t(j,'	Som.tensao = v; Som.na_agua = r.molhado','	Som.tensao = v; Som.na_agua = r.molhado; var s_ag := 0 if chefe != null else 1; sub_t = mini(sub_t + 1, 9) if r.molhado else maxi(sub_t - 1, 0)\n	if s_ag == 1 and estado == "joga" and not anjo and not f.info.tipo == "bonus": if sub_t >= 5 and not Som.atual.begins_with("sub_"): Som.musica("sub_" + tema if ResourceLoader.exists("res://som/m_sub_%s.ogg" % tema) else "sub_geral", 1.2); elif sub_t == 0 and Som.atual.begins_with("sub_"): Som.musica(_faixa(), .9)')
j=t(j,'func _tensao() -> void:','var sub_t := 0\nfunc _tensao() -> void:')
open(J,'w').write(j)
p='src/som.gd'; s=open(p).read()
s=t(s,'func musica(n: String, passa := -1.0) -> void:\n	if mudo or atual == n: return\n','var onde_ := {} # de onde cada música de fase continua depois de um mergulho\nfunc musica(n: String, passa := -1.0) -> void:\n	if mudo or atual == n: return\n	var volta := atual.begins_with("sub_"); if n.begins_with("sub_") and mus.playing: onde_ = {atual: mus.get_playback_position()}\n')
s=t(s,'mus.volume_db = -60; mus.play()\n','mus.volume_db = -60; mus.play(float(onde_.get(n, 0.0)) if volta and not s is AudioStreamSynchronized else 0.0)\n')
s=s.replace("lerpf(16000, 700, agua)","lerpf(16000, 3200 if atual.begins_with(\"sub_\") else 900, agua)")
open(p,'w').write(s)
p='src/ui/mapa.gd'; s=open(p).read()
s=t(s,'Som.musica("mapa"); gr =','Som.musica(_trilha()); gr ='); s=t(s,'loja = null; Som.musica("mapa")','loja = null; Som.musica(_trilha())')
s=t(s,'func _mede() -> void:','func _trilha() -> String: return "mapa_%d" % (mundo + 1) if ResourceLoader.exists("res://som/m_mapa_%d.ogg" % (mundo + 1)) else "mapa" # cada mundo tem a sua\nfunc _mede() -> void:')
open(p,'w').write(s)
