class_name Fundo extends Control
## Cenário vivo dos menus: céu, nuvens, castelo, cachoeiras, ilhas, moedas e árvores de moldura.
@export_enum("dia", "tarde", "noite") var tom := "dia"
@export var moldura := true
@export var primeiro_plano := true
var mundo := 0; var t := 0.0
## [paisagem, bloco, enfeites, inimigo, chefe, cor das partículas]
const VISTA := [[], ["2_1", "deserto", ["deserto_palmeira", "deserto_cacto", "deserto_anfora"], "escorpiao", "moneycoach", "ffe08a"], ["3_1", "gelo", ["gelo_pinheiro", "gelo_fonte", "gelo_cogumelo"], "pinguim", "climatico", "ffffff"], ["4_1", "sombra", ["sombra_arvore", "sombra_abobora", "sombra_lapide"], "lanterna", "teorico", "b8ff70"], ["5_1", "lava", ["lava_gargula", "lava_braseiro", "lava_rocha"], "caranguejo", "ragegamer", "ff9a3c"], ["6_1", "ceu", ["ceu_arco", "ceu_balao", "ceu_vento"], "abelha", "guruzinha", "ffffff"], ["7_1", "cristal", ["cristal_torre", "cristal_c1", "cristal_geodo"], "morcristal", "haterzinho", "d8a8ff"], ["8_1", "metal", ["metal_gerador", "metal_servidor", "metal_cano"], "patrulha", "botnet", "ffd0a0"], ["9_1", "final", ["final_torre", "final_espelho", "final_coroa"], "cavaleiro", "rainha", "ff9ac8"], ["10_a", "cyber", ["metal_servidor", "metal_bobina"], "cbrato", "botnet", "ff7af0"]]
## o menu mostra o mundo em que o jogador parou no save mais recente
static func do_save() -> int:
	var v := Dados.vaga if Dados.vaga >= 0 and Salvos.le(Dados.vaga) != null else Salvos.recente(); var d = Salvos.le(v) if v >= 0 else null; return Salvos.mundo(d.onde) if d != null else 0
func muda(m: int) -> void:
	if m == mundo: return
	mundo = m; Estilo.w = m + 1; modulate = Color(.35, .35, .45); create_tween().tween_property(self, "modulate", Color.WHITE, .35)
func _ready() -> void: mundo = do_save(); Estilo.w = mundo + 1; set_anchors_and_offsets_preset(PRESET_FULL_RECT); mouse_filter = MOUSE_FILTER_IGNORE; texture_repeat = TEXTURE_REPEAT_ENABLED
func _notification(o: int) -> void:
	if o in [NOTIFICATION_APPLICATION_FOCUS_OUT, NOTIFICATION_APPLICATION_PAUSED]: set_process(false)
	elif o in [NOTIFICATION_APPLICATION_FOCUS_IN, NOTIFICATION_APPLICATION_RESUMED]: set_process(true)
func _process(d: float) -> void: t += d; queue_redraw()
## pintura do mundo do save, com quedas d'água, copas ao vento, folhas e a perseguição no gramado
func _draw() -> void:
	var W := size.x; var H := size.y; var n := mundo + 1; var tf := Dados.fundo("tela_%d" % n); var e := maxf(W / 480.0, H / 270.0) * 1.03; var iw := 480 * e; var ih := 270 * e; var o := Vector2((W - iw) * .5 + sin(t * .16) * W * .010, (H - ih) * .86 + sin(t * .23) * 2)
	draw_texture_rect(tf, Rect2(o, Vector2(iw, ih)), false); Palco.corre(self, "t%d" % n, o, e, false, 480, t, -50, W + 50)
	var cp := Dados.textura("ui/copa_%d" % n); var b := sin(t * .9) * .010 + sin(t * 2.3) * .004
	for l in 2: draw_set_transform_matrix(Transform2D(Vector2(1, b * (1 if l else -1)), Vector2(b * 1.6, 1), o + Vector2(0 if l == 0 else iw, 0))); draw_texture_rect_region(cp, Rect2(0 if l == 0 else -150 * e, 0, 150 * e, 110 * e), Rect2(l * 450 + (0 if l == 0 else 450), 0, 450 if l == 0 else -450, 330))
	draw_set_transform(Vector2.ZERO)
	for i in 18: var u := absf(sin(t * (.9 + i % 4 * .3) + i * 1.9)); if u > .45: draw_rect(Rect2(o + Vector2((210 + i * 47 % 170) * e, (222 + i * 13 % 20) * e), Vector2((2 + i % 3 * 2) * u * e, e)), Color(1, 1, 1, .5 * u))
	if primeiro_plano:
		var ch: float = H - 13; var v: Array = VISTA[mundo]; var fam: String = v[3] if v.size() > 3 else "cogumelo"; var vai := W + 700; var x := fposmod(t * 150, vai * 2); var ida := x < vai; var px := (x - 350) if ida else (vai * 2 - x - 350); var dr := 1 if ida else -1
		var ra: Array = Dados.meta["ricky_corre" if Dados.meta.has("ricky_corre") else "ricky_anda"].q; Dados.sp(self, "ricky_corre" if Dados.meta.has("ricky_corre") else "ricky_anda", int(t * 14) % ra.size(), px, ch, dr, 1.0)
		for k in 3: var fa := fam + "_anda"; Dados.sp(self, fa, int(t * 10 + k * 3) % (Dados.meta[fa].q.size() as int), px - dr * (150 + k * 80), ch - absf(sin(t * 7 + k)) * (10 if not fam in Inimigo.VOA else 40), dr, 1.0)
		for k in 5: Dados.ic(self, "moeda", Vector2(px + dr * (110 + k * 46), ch - 34 + sin(t * 3 + k) * 5), 32, Color(1, 1, 1, clampf(1.0 - k * .16, 0, 1)), int(t * 10 + k) % 6)
	var cs: Array = Palco.FOLHA[n]
	for i in 26:
		var y := fposmod((t * (30 + i % 5 * 9)) * (-1.0 if n == 5 else 1.0) + i * 71, H + 40) - 20; var xx := fposmod(i * 173.0 + sin(t + i) * 34 - t * 26, W + 40) - 20; var an := t * (1.3 + i % 3 * .5) + i; var c := Color(cs[i % cs.size()])
		Dados.sp(self, "folha", int(an * 1.6) % 6, xx, y, 1 if i % 2 else -1, 1.0, c)
	draw_set_transform(Vector2.ZERO)
