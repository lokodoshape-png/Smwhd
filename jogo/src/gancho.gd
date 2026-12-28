class_name Gancho extends Control
## Gancho da continuação, depois dos créditos: a câmera se afasta da festa e mostra os irmãos esquilos Tik e Treta escondidos na moita.
## Quadros animados em arte/tik.png e arte/treta.png (tools/tiktreta94.py); a boca acompanha o volume da voz de cada um.
const FALA := ["Tão todos felizes, né?", "Isso... é o que veremos."]; const N := ["tik", "treta"]; const E := 2.44 # a folha está em pixels grandes
var t := 0.0; var P := {}; var tx := {}; var toca := 0; var nf := 0; var fim_f := [1e9, 1e9]; var ini := [10.2, 1e9]; var S := 1e9; var ac := ["", ""]; var ac_t := [0.0, 0.0]; var treme := 0.0; var mb := [0.0, 0.0]
func _ready() -> void:
	texture_filter = TEXTURE_FILTER_NEAREST; P = JSON.parse_string(FileAccess.get_file_as_string("res://fases/esquilos.json")); for k in N: tx[k] = load("res://arte/%s.png" % k)
	Som.musica("creditos", .6)
func _som(quando: float, n: String, passo: int) -> void: if toca == passo and t >= quando: toca += 1; Som.toca(n)
func _process(d: float) -> void:
	t += d; treme = maxf(0, treme - d * 3); queue_redraw()
	if toca == 0 and t > 2.6: toca = 1; Som.para(2.4)
	if toca == 1 and t > 4.8: toca = 2; Som.musica("suspense", .2)
	_som(6.2, "ab_nuvem", 2); _som(6.9, "ab_nuvem", 3); _som(8.2, "ab_pio", 4)
	if nf == 0 and t >= ini[0]: nf = 1; fim_f[0] = t + maxf(1.8, Som.voz("tik", FALA[0])); ini[1] = fim_f[0] + 1.35
	if nf == 1 and t >= ini[1]: nf = 2; fim_f[1] = t + maxf(2.2, Som.voz("treta", FALA[1])); S = fim_f[1] + .55
	_som(S + .32, "ab_soco", 5); if toca == 6 and treme == 0 and t < S + .5: treme = 1.0
	_som(S + 1.35, "esq_riso", 6); _som(S + 3.1, "ab_nuvem", 7)
	for i in 2:
		var a := _acao(i); if a != ac[i]: ac[i] = a; ac_t[i] = t
		var alvo := 0.0; if a == "fala": alvo = Som.boca() if Som.falando > 0 else (.5 + .5 * sin(t * 17) if t < fim_f[i] - .2 else 0.0)
		mb[i] = lerpf(mb[i], alvo, 1 - exp(-26 * d))
func _exit_tree() -> void: Som.cala()
func _acao(i: int) -> String:
	if t > S + 3.05: return "abaixa"
	if t > S + 1.3: return "ri"
	if t > S: return "soquinho"
	if i == 0:
		if t < 8.2: return "espreita"
		if t < 9.0: return "olha"
		if t < ini[0]: return "cochicha"
		if t < fim_f[0] + .05: return "fala"
		if t < fim_f[0] + 1.3: return "aponta"
		return "sorri" if t > fim_f[1] - .8 else "olha"
	if t < 8.7: return "espreita"
	if t < 9.5: return "olha"
	if t < fim_f[0]: return "lado"
	if t < ini[1]: return "sorri" if t > fim_f[0] + .6 else "lado"
	return "fala" if t < fim_f[1] + .05 else "sorri"
func _draw() -> void:
	var W := size.x; var H := size.y; var a := smoothstep(2.2, 6.2, t); var tr := Vector2(sin(t * 90), cos(t * 77)) * 6 * treme; draw_rect(Rect2(0, 0, W, H), Color(.03, .03, .08))
	var z := lerpf(1.06, .80, a); var r := Rect2(Vector2(W * .5, H * lerpf(.5, .43, a)) - Vector2(W, H) * z * .5 + tr * .4, Vector2(W, H) * z); Cena.cine(self, "festa", t, r); draw_rect(r, Color(.05, .02, .16, smoothstep(5.0, 9.0, t) * .30))
	for l in 2: var x0 := r.position.x - 4 if l == 0 else r.end.x + 4; var x1 := x0 + (150.0 if l == 0 else -150.0); var c0 := Color(.03, .03, .08, a); var c1 := Color(.03, .03, .08, 0); draw_polygon(PackedVector2Array([Vector2(x0, r.position.y - 9), Vector2(x1, r.position.y - 9), Vector2(x1, r.end.y + 9), Vector2(x0, r.end.y + 9)]), PackedColorArray([c0, c1, c1, c0]))
	# copas escuras fecham os lados e o alto conforme a câmera recua
	var cp := Dados.textura("ui/copa_1"); var ce := maxf(W / 960.0, 1.0) * 1.30; var b := sin(t * .9) * .008; var cc := Color(.16, .20, .30)
	for l in 2: draw_set_transform_matrix(Transform2D(Vector2(1, b * (1 if l else -1)), Vector2(b * 1.6, 1), Vector2(0 if l == 0 else W, 0) + tr)); var fx_ := (1 - a) * 760.0; draw_texture_rect_region(cp, Rect2(-215 - fx_ if l == 0 else -450 * ce + 215 + fx_, -30 - (1 - a) * 90, 450 * ce, 330 * ce), Rect2(l * 450 + (0 if l == 0 else 450), 0, 450 if l == 0 else -450, 330), cc)
	draw_set_transform(Vector2.ZERO)
	var sobe := (1 - smoothstep(3.2, 6.0, t)) * 330.0; var chao := H - 128 + sobe; _moitas(W, chao + 34, .78, Color(.13, .19, .26), 0.4, 9)
	for i in 2: _bicho(i, chao)
	_moitas(W, H + 6 + sobe, .92, Color(.32, .42, .48), 0.0, 8)
	if t > S + 4.1: draw_rect(Rect2(0, 0, W, H), Color(0, 0, .01, smoothstep(S + 4.1, S + 5.0, t)))
	if t < 1.0: draw_rect(Rect2(0, 0, W, H), Color(.02, .01, .05, 1 - t))
	for i in 2: if ac[i] == "fala": Dados.txt(self, Vector2(W * .5, H - 48), FALA[i], 30, [Color("7fe4ff"), Color("ffb06a")][i], 1, 10)
	if t > S + 5.2: var u := t - S - 5.2; Dados.tit(self, Vector2(W * .5, H * .54), "CONTINUA...".substr(0, int(u * 9)), 74, minf(1, u * 2))
func _moitas(W: float, y: float, e: float, c: Color, f: float, n: int) -> void:
	if Palco.json.is_empty(): Palco.json = JSON.parse_string(FileAccess.get_file_as_string("res://arte/mundos.json"))
	var m := Dados.textura("mundo_1"); var q: Array = Palco.json["1"]["p5"]; var o := Rect2(q[0] * 3, q[1] * 3, q[2] * 3, q[3] * 3); var w := o.size.x * e; var h := o.size.y * e; var ps := (W + w * .5) / n
	var mexe := maxf(0, 1 - absf(t - 6.5) * 1.6) + maxf(0, 1 - absf(t - S - 3.3) * 2)
	for k in n + 1: var x := -w * .5 + (k + f) * ps; var s := sin(t * 1.3 + k * 1.7) * .012 + sin(t * 31 + k) * .02 * mexe; draw_set_transform_matrix(Transform2D(Vector2(-1 if k % 2 else 1, 0), Vector2(s, 1), Vector2(x + (w if k % 2 else 0.0), y))); draw_texture_rect_region(m, Rect2(0, -h, w, h), o, c)
	draw_set_transform(Vector2.ZERO)
func _pos(i: int, chao: float) -> Vector2:
	var W := size.x; var l := -1 if i == 0 else 1; var px := lerpf(268, 150, smoothstep(S - .05, S + .30, t) * (1 - smoothstep(S + 1.1, S + 1.4, t))); var nasce := 6.2 + i * .55; var y := pow(1 - clampf((t - nasce) / .75, 0, 1), 2) * 260.0
	if t > S + 3.25: y = pow(clampf((t - S - 3.25) / .5, 0, 1), 2) * 260.0
	return Vector2(W * .5 + l * px, chao + y)
func _bicho(i: int, chao: float) -> void:
	if t < 6.1 or t > S + 3.8: return
	var n: String = N[i]; var m: Dictionary = P[n]; var A: Dictionary = m[ac[i]]; var u: float = t - ac_t[i]; var qd := 0
	if ac[i] == "fala": qd = clampi(int(mb[i] * 3.7), 0, 3) * 4 + int(u * 7) % 4
	elif ac[i] == "espreita": qd = int(u * A.fps) % int(A.n)
	else: qd = int(u * A.fps) % int(A.n)
	var f := int(A.ini) + qd; var w: float = P.w; var h: float = P.h; var sq := 1.0 # troca de pose: achata, estica e assenta
	if u < .30 and ac[i] != "espreita": sq = 1.0 - .13 * sin(clampf(u / .10, 0, 1) * PI) + .07 * sin(clampf((u - .10) / .20, 0, 1) * PI)
	var p := _pos(i, chao); var l := 1 if i == 0 else -1; draw_set_transform(p, 0, Vector2(l * E * (2 - sq), E * sq)); var luz := .62 + .38 * smoothstep(7.6, 8.6, t)
	draw_texture_rect_region(tx[n], Rect2(-w * .5, -h, w, h), Rect2(f % int(m.col) * w, f / int(m.col) * h, w, h), Color(luz, luz, luz * 1.04))
	if ac[i] == "ri" and int(u * 7) % 2 == 0: var k: Array = m.risco[0]; draw_texture_rect_region(tx[n], Rect2(-w * .5 + k[4], -h + k[5], k[2], k[3]), Rect2(k[0], k[1], k[2], k[3]))
	draw_set_transform(Vector2.ZERO)
	if i == 1 and ac[1] == "soquinho" and t > S + .30 and t < S + .75: var v := (t - S - .30) / .45; Dados.sp(self, "px_crit", int(v * 10), size.x * .5, chao - 58, 1, 1.4)
