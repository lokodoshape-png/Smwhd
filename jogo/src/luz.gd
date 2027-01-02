class_name Luz extends Node2D
## Clima da fase: luzes, raios de sol, partículas no ar, primeiro plano desfocado e acabamento da tela.
## Cada mundo: ambiente, cor das claras, cor das sombras, brilho, sol [cor, força], partícula, raios
const T := {
	"cyber": [Color(1.08, 1.04, 1.16), Color(1.06, 1.0, 1.10), Color(.05, .02, .09), 1.18, [Color(1, .3, .85), .34], "brilho", false],
	"colinas": [Color(0.92, 0.92, 0.96), Color(1.06, 1.02, .92), Color(.00, .012, .05), .60, [Color(1, .86, .55), .30], "polen", true],
	"floresta": [Color(0.89, 0.93, 0.92), Color(1.05, 1.06, .88), Color(.0, .03, .04), .75, [Color(.95, 1, .6), .50], "folha", true],
	"deserto": [Color(0.93, 0.90, 0.89), Color(1.08, 1.0, .88), Color(.05, .01, .04), .70, [Color(1, .75, .4), .32], "areia", true],
	"gelo": [Color(0.88, 0.91, 0.96), Color(1.0, 1.02, 1.06), Color(.01, .02, .07), .70, [Color(1, .90, .75), .22], "neve", true],
	"sombra": [Color(0.88, 0.86, 0.95), Color(1.06, .98, .92), Color(.03, .0, .06), 1.0, [Color(.55, .55, 1), .30], "vagalume", false],
	"lava": [Color(0.91, 0.84, 0.85), Color(1.10, .96, .84), Color(.05, .0, .02), 1.0, [Color(1, .4, .15), .36], "brasa", false],
	"ceu": [Color(0.92, 0.92, 0.97), Color(1.05, 1.02, .98), Color(.02, .02, .07), .75, [Color(1, .88, .65), .30], "pena", true],
	"cristal": [Color(0.88, 0.86, 0.96), Color(1.04, .98, 1.08), Color(.03, .0, .07), 1.05, [Color(.7, .5, 1), .30], "brilho", false],
	"pedra": [Color(0.82, 0.83, 0.89), Color(1.08, 1.0, .90), Color(.01, .01, .05), .95, [Color(.6, .75, 1), .24], "poeira", false],
	"metal": [Color(0.86, 0.85, 0.90), Color(1.10, 1.0, .86), Color(.02, .01, .05), .95, [Color(1, .7, .35), .30], "vapor", false],
	"final": [Color(0.96, 0.88, 0.90), Color(1.10, .97, .97), Color(.05, .0, .015), 1.0, [Color(1, .25, .28), .34], "petala", false]}
const CP := {"polen": Color(1, .95, .6), "folha": Color(.7, .95, .4), "areia": Color(1, .88, .6), "neve": Color(1, 1, 1), "vagalume": Color(.8, 1, .4), "brasa": Color(1, .55, .15), "pena": Color(1, 1, 1), "brilho": Color(.85, .7, 1), "poeira": Color(.8, .85, 1), "vapor": Color(.9, .85, .8), "petala": Color(1, .7, .85)}
var j: Jogo; var fr_: Node2D; var pos: ColorRect; var mat: ShaderMaterial; var bola: GradientTexture2D; var lz := []; var tem: Array; var hora := ""
static func liga(jg: Jogo) -> Luz:
	var l := Luz.new(); l.j = jg; jg.add_child(l); return l
func _ready() -> void:
	tem = T[j.tema].duplicate(true); hora = j.f.info.get("hora", "")
	match hora: # a mesma região em outra hora do dia muda a cor de tudo
		"tarde": tem[0] = tem[0] * Color(1.02, .82, .78); tem[1] = Color(1.12, .96, .78); tem[2] = Color(.07, .01, .05); tem[4] = [Color(1, .55, .25), .62]
		"noite": tem[0] = tem[0] * Color(.50, .56, .82); tem[1] = Color(1.0, 1.0, 1.06); tem[2] = Color(.0, .01, .07); tem[4] = [Color(.6, .75, 1), .34]; tem[3] = 1.0; tem[6] = false
		"nevoa": tem[0] = tem[0] * Color(.86, .90, .94); tem[2] = Color(.05, .06, .08); tem[4] = [Color(.9, .95, 1), .25]; tem[6] = false
		"manha": tem[0] = tem[0] * Color(1.0, .95, .94); tem[1] = Color(1.10, 1.02, .90); tem[4] = [Color(1, .8, .55), .56]
	if j.tema == "final": var cl9 := T.final[0] as Color; tem[0] = cl9 * (Color(1, 1, 1) if hora != "noite" else Color(.90, .80, .82)); tem[2] = T.final[2]; tem[4] = [Color(1, .25, .28), .34]
	if j.f.info.has("escuro"): tem[0] = tem[0] * (Color(.56, .58, .68) if j.tema != "final" else Color(.74, .62, .64)); tem[4][1] *= .15; tem[6] = false
	var ad := CanvasItemMaterial.new(); ad.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD; material = ad
	var g := Gradient.new(); g.set_color(0, Color.WHITE); g.set_color(1, Color(1, 1, 1, 0)); g.add_point(.35, Color(1, 1, 1, .42)); g.add_point(.7, Color(1, 1, 1, .10)); bola = GradientTexture2D.new(); bola.gradient = g; bola.fill = GradientTexture2D.FILL_RADIAL; bola.fill_from = Vector2(.5, .5); bola.fill_to = Vector2(1, .5); bola.width = 128; bola.height = 128
	fr_ = Node2D.new(); j.add_child(fr_); fr_.draw.connect(_frente); fr_.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	var cl := CanvasLayer.new(); cl.layer = 1; j.add_child(cl); pos = ColorRect.new(); pos.set_anchors_preset(Control.PRESET_FULL_RECT); pos.mouse_filter = Control.MOUSE_FILTER_IGNORE; mat = ShaderMaterial.new(); mat.shader = load("res://efeitos/tela.gdshader"); pos.material = mat; cl.add_child(pos)
	mat.set_shader_parameter("clara", Vector3(tem[1].r, tem[1].g, tem[1].b)); mat.set_shader_parameter("escura", Vector3(tem[2].r, tem[2].g, tem[2].b)); mat.set_shader_parameter("brilho", tem[3])
func _process(_d: float) -> void:
	var on: bool = Dados.aj.visual; visible = on; fr_.visible = on; pos.visible = on
	if on: queue_redraw(); fr_.queue_redraw(); _luzes()
## junta as fontes de luz visíveis, escolhe as 12 mais próximas do centro
func _luzes() -> void:
	lz.clear(); var o := -j.position; var tl := j.tela; var m := o + tl * .5; var q := j.q; var fl := func(k): return 1.0 + sin(q * .23 + k) * .05 + sin(q * .61 + k * 2) * .04
	lz.append([o + Vector2(tl.x * .16, -20), tem[4][0], tl.y * 1.35, tem[4][1]])
	var r := j.r; var c: Color = {"cabeludo": Color(1, .55, .2), "eletrico": Color(1, .9, .3), "gelo": Color(.5, .8, 1), "mineiro": Color(1, .92, .65)}.get(r.poder, Color(1, .92, .8)); var forte: bool = r.poder in ["cabeludo", "eletrico", "gelo", "mineiro"]
	if r.estrela > 0: c = Color.from_hsv(fmod(q * .02, 1), .5, 1); forte = true
	lz.append([Vector2(r.x, r.y - 40), c, (210.0 if forte else 190.0) * (1.6 if j.f.info.has("escuro") else 1.0), (.62 if forte else .36) * (2.2 if j.f.info.has("escuro") else 1.0) * fl.call(0)])
	var res := []
	for t in j.tiros: if not t.k in ["t_espinho", "t_veneno", "t_poca", "t_peixe", "t_neve", "t_sorvete", "t_pena", "t_caroco", "t_bala", "t_osso", "t_faixa", "t_torta"]: res.append([Vector2(t.x, t.y), Color(1, .6, .25) if t.k in ["fogo", "tiro_verm", "bomba"] else (Color(.6, .8, 1) if t.k in ["bola_gelo", "bola_raio", "neve", "tiro_azul"] else Color(.8, .6, 1)), 120.0, .6])
	for p in j.f.peds: res.append([Vector2(p.x, p.y - 44), Jogo.COR_F.get(p.k, Color.WHITE), 150.0, .55])
	for b in j.f.bandeiras.size(): if b <= j.marco: res.append([j.f.bandeiras[b] - Vector2(0, 60), Color(1, .85, .5), 130.0, .4])
	for jo in j.f.joias: if not (j.pego >> jo.n) & 1: res.append([Vector2(jo.x, jo.y), [Color(.4, 1, .6), Color(.4, .7, 1), Color(.9, .5, 1)][jo.n], 110.0, .5])
	if j.f.saida.x < 1e8 and not j.f.info.has("chefe"): res.append([j.f.saida - Vector2(0, 90), Color(1, .9, .5), 220.0, .6])
	if j.f.segredo.x < 1e8: res.append([j.f.segredo - Vector2(0, 50), Color(.7, .4, 1), 170.0, .6])
	for x in j.brilha: if j.f.sala(int(x[0].x / 48), int(x[0].y / 48)) != 1: res.append([x[0], x[1], x[2] * fl.call(x[0].x), x[3]])
	for e in j.inim: if e.fam in ["lanterna", "brasa", "raio", "olho", "vigia"]: res.append([Vector2(e.x, e.y - 20), {"brasa": Color(1, .5, .2), "raio": Color(.6, .8, 1), "olho": Color(.9, .4, 1)}.get(e.fam, Color(1, .85, .4)), 130.0, .5])
	if j.chefe and j.chefe.morre == 0: res.append([Vector2(j.chefe.x, j.chefe.y - j.chefe.h * .5), j.chefe.cor_luz, 270.0 if Chefe.NOVO.has(j.chefe.id) else 230.0, .80 if j.chefe.id in ["climatico", "haterzinho", "botnet", "teorico"] else .5])
	for p in j.fx: if p.k == "bum": res.append([Vector2(p.x, p.y), Color(1, .7, .3), 240.0, 1.0 - float(p.t) / p.d])
	res = res.filter(func(a): return absf(a[0].x - m.x) < tl.x * .5 + a[2] and absf(a[0].y - m.y) < tl.y * .5 + a[2])
	if res.size() > 10: res.sort_custom(func(a, b): return a[0].distance_squared_to(m) < b[0].distance_squared_to(m)); var lim: float = (res[10][0] as Vector2).distance_to(m); res.resize(10); for a in res: a[3] *= clampf((lim - (a[0] as Vector2).distance_to(m)) / 90.0, 0, 1) # a luz mais distante some aos poucos, sem piscar
	lz.append_array(res); var v := []; var cs := []
	for l in lz: var u: Vector2 = (l[0] - o) / tl; v.append(Vector4(u.x, u.y, l[2] / tl.y, l[3])); cs.append(Vector3(l[1].r, l[1].g, l[1].b))
	while v.size() < 12: v.append(Vector4.ZERO); cs.append(Vector3.ZERO)
	var am: Color = tem[0]; if j.apagao > 0: var fa_ := minf(1, minf(j.apagao, 420 - j.apagao) / 24.0) * ((.86 if j.chefe == null or j.chefe.id != "lanterna" else .68) if not (j.apagao % 97 < 5) else .3); am = Color(am.r * (1 - fa_), am.g * (1 - fa_), am.b * (1 - fa_ * .92))
	mat.set_shader_parameter("amb", Vector3(am.r, am.g, am.b)); mat.set_shader_parameter("luz", v); mat.set_shader_parameter("lcor", cs); mat.set_shader_parameter("nl", lz.size()); mat.set_shader_parameter("asp", tl.x / tl.y)
func _halo(p: Vector2, raio: float, c: Color) -> void: draw_texture_rect(bola, Rect2(p - Vector2(raio, raio), Vector2(raio, raio) * 2), false, c)
func _draw() -> void:
	var o := -j.position; var tl := j.tela; var q := j.q
	for i in range(1, lz.size()): var l: Array = lz[i]; _halo(l[0], l[2] * (.55 if i > 1 else .4), Color(l[1], .30 * l[3] if i > 1 else .16 * l[3]))
	_halo(o + Vector2(tl.x * .13, tl.y * .02), tl.y * .62, Color(tem[4][0], tem[4][1] * .5))
	if tem[6]: # raios de sol entre as folhas
		for i in 6:
			var x := o.x + fposmod(i * 263.0 - o.x * .22 + sin(q * .004 + i) * 30, tl.x + 500) - 250; var w := 34.0 + (i * 37) % 60; var a: float = (.055 + .035 * sin(q * .011 + i * 1.9)) * (tem[4][1] / .30); var c := Color(tem[4][0], maxf(0, a)); var z := Color(tem[4][0], 0); var h := tl.y * .92
			draw_polygon(PackedVector2Array([Vector2(x, o.y - 10), Vector2(x + w, o.y - 10), Vector2(x + w * 1.9 + h * .42, o.y + h), Vector2(x + h * .42, o.y + h)]), PackedColorArray([c, c, z, z]))
	_ar(o, tl, q)
## partículas no ar; o lugar vem do tempo, então não gastam memória nem física
func _ar(o: Vector2, tl: Vector2, q: int) -> void:
	var k: String = tem[5]; var c: Color = CP[k]; var n: int = {"neve": 70, "brasa": 46, "areia": 54, "petala": 34}.get(k, 32); var t := q / 60.0; var A := tl + Vector2(60, 60)
	var v: Vector2 = {"polen": Vector2(10, -8), "folha": Vector2(-34, 42), "areia": Vector2(-210, 12), "neve": Vector2(-26, 62), "vagalume": Vector2(6, -5), "brasa": Vector2(14, -58), "pena": Vector2(-18, 20), "brilho": Vector2(3, -8), "poeira": Vector2(5, 6), "vapor": Vector2(8, -34), "petala": Vector2(-28, 34)}[k]
	for i in n:
		var pr := .55 + (i % 5) * .22; var s := floorf(1.0 + pr) * 1.5; var b := Vector2(i * 197.3, i * 131.7) + v * t * pr - o * pr + Vector2(sin(t * (.6 + i % 3 * .3) + i) * 22, cos(t * .7 + i * 2) * 12)
		var p := o + Vector2(fposmod(b.x, A.x) - 30, fposmod(b.y, A.y) - 30); var a := .55 + .45 * sin(t * (1.2 + i % 4 * .5) + i * 1.7)
		match k:
			"vagalume", "brilho", "brasa": _halo(p, s * (4.5 + a * 3), Color(c, .5 * a)); draw_rect(Rect2(p - Vector2(s, s) * .5, Vector2(s, s)), Color(1, 1, .85, a))
			"areia": draw_rect(Rect2(p, Vector2(s * 5, 1.5)), Color(c, .20 * a))
			"folha", "petala": Dados.sp(self, "folha", int(t * 3 + i) % 6, p.x, p.y, 1, .667, Color(c, .8))
			"vapor": _halo(p, 26 * pr, Color(c, .07 * a))
			_: draw_rect(Rect2(p - Vector2(s, s) * .5, Vector2(s, s)), Color(c, (.75 if k == "neve" else .5) * (a * .5 + .5)))
func _frente() -> void:
	j.palco.folhas(fr_, -j.position)
