extends Node
## Dados globais: sprites, mundos, progresso salvo e ajustes.
var meta := {}; var folha := {}; var ceus := {}; var tex := {}; var fonte: Font; var jog := {}; var vaga := 0; var teste := false
var aj := {"musica": .7, "efeitos": .8, "toque": 1.0, "opaco": .55, "auto": false, "tela": false, "tremor": true}
const MUNDOS := [["Colinas Verdes", "colinas", "guardiao", "cogumelo"], ["Deserto Dourado", "deserto", "escorpiao_rei", "escaravelho"], ["Reino Congelado", "gelo", "dragao", "pinguim"], ["Floresta Assombrada", "sombra", "fantasma_rei", "lanterna"], ["Reino Vulcânico", "lava", "touro", "caranguejo"], ["Ilhas Celestiais", "ceu", "tempestade", "abelha"], ["Reino dos Cristais", "cristal", "golem", "quartzo"], ["Fortaleza Mecânica", "metal", "imperador", "vigia"], ["Dimensão Final", "final", "soberano", "cavaleiro"]]
const NFASES := 14
const ABRE := {1: [2], 2: [3, 14], 3: [4], 14: [4], 4: [5], 5: [6], 6: [7], 7: [8], 8: [9], 9: [10], 10: [], 11: [6], 12: [13, 9], 13: []}
const SECRETO := {4: 11, 7: 12}
const TIPO := {1: "fase", 2: "fase", 3: "caverna", 4: "fase", 5: "forte", 6: "fase", 7: "casa", 8: "fase", 9: "ar", 10: "castelo", 11: "secreta", 12: "secreta", 13: "bonus", 14: "fase"}
func _ready() -> void:
	meta = JSON.parse_string(FileAccess.get_file_as_string("res://arte/sprites.json")); ceus = JSON.parse_string(FileAccess.get_file_as_string("res://arte/ceus.json"))
	teste = OS.get_cmdline_user_args().has("--robo")
	if DisplayServer.get_name() != "headless":
		for g in ["heroi", "inimigos", "chefes", "cenario", "itens"]: folha[g] = load("res://arte/%s.png" % g)
	fonte = load("res://arte/fonte.ttf"); _le_aj(); nova(0, false)
func textura(n: String) -> Texture2D:
	if not tex.has(n):
		if tex.size() > 14: tex.clear()
		tex[n] = load("res://arte/%s.png" % n)
	return tex[n]
## desenha um sprite com o pivô nos pés
func sp(ci: CanvasItem, nome: String, i: int, x: float, y: float, dir := 1, esc := 1.0, cor := Color.WHITE, rot := 0.0, sy := 1.0) -> void:
	if not meta.has(nome) or folha.is_empty(): return
	var m: Dictionary = meta[nome]; var q: Array = m.q[i % m.q.size()]
	ci.draw_set_transform(Vector2(x, y), rot, Vector2(.5 * esc * dir, .5 * esc * sy)); ci.draw_texture_rect_region(folha[m.folha], Rect2(-q[4], -q[5], q[2], q[3]), Rect2(q[0], q[1], q[2], q[3]), cor); ci.draw_set_transform(Vector2.ZERO)
## desenha centrado numa caixa
func ic(ci: CanvasItem, nome: String, c: Vector2, alt: float, cor := Color.WHITE, i := 0) -> void:
	var m: Dictionary = meta[nome]; var q: Array = m.q[i]; var k := alt / float(q[3]); var s := Vector2(q[2], q[3]) * k; ci.draw_texture_rect_region(folha[m.folha], Rect2(c - s * .5, s), Rect2(q[0], q[1], q[2], q[3]), cor)
func txt(ci: CanvasItem, p: Vector2, s: String, tam := 20, cor := Color.WHITE, al := 0, borda := 5) -> void:
	var l := fonte.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x; p.x -= l * .5 * al; ci.draw_string_outline(fonte, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, borda, Color(.08, .05, .12, cor.a)); ci.draw_string(fonte, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, cor)
# ---- progresso
func _arq(v: int) -> String: return "user://vaga%d.json" % v
func le(v: int):
	if not FileAccess.file_exists(_arq(v)): return null
	var d = JSON.parse_string(FileAccess.get_file_as_string(_arq(v))); return d if d is Dictionary and d.has("abertas") else null
func nova(v: int, grava := true) -> void:
	vaga = v; jog = {"vidas": 5, "moedas": 0, "poder": "", "coracoes": 3, "abertas": {"1-1": true}, "feitas": {}, "segredos": {}, "joias": {}, "onde": "1-1", "tempo": 0.0, "desbloq": {}, "reserva": ""}
	if grava: salva()
func continua(v: int) -> void: vaga = v; jog = le(v)
func apaga(v: int) -> void: DirAccess.remove_absolute(ProjectSettings.globalize_path(_arq(v)))
func salva() -> void:
	if teste: return
	var a := FileAccess.open(_arq(vaga), FileAccess.WRITE); a.store_string(JSON.stringify(jog)); a.close()
func _le_aj() -> void:
	if FileAccess.file_exists("user://ajustes.json"):
		var d = JSON.parse_string(FileAccess.get_file_as_string("user://ajustes.json"))
		if d is Dictionary: for k in d: aj[k] = d[k]
	aplica()
func salva_aj() -> void: var a := FileAccess.open("user://ajustes.json", FileAccess.WRITE); a.store_string(JSON.stringify(aj)); a.close(); aplica()
func aplica() -> void:
	if OS.has_feature("pc") and not teste and DisplayServer.get_name() != "headless": DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if aj.tela else DisplayServer.WINDOW_MODE_WINDOWED)
## conclui uma fase; devolve as que abriram
func conclui(id: String, seg: bool, mascara: int) -> Array:
	var p := id.split("-"); var m := int(p[0]); var n := int(p[1]); var novas := []
	if seg: jog.segredos[id] = true
	else: jog.feitas[id] = true
	jog.joias[id] = int(jog.joias.get(id, 0)) | mascara
	var alvo: Array = [SECRETO[n]] if seg else ABRE[n]
	var ids := alvo.map(func(a): return "%d-%d" % [m, a])
	if n == 10 and not seg and m < 9: ids.append("%d-1" % (m + 1))
	for i in ids:
		if not jog.abertas.has(i): jog.abertas[i] = true; novas.append(i)
	salva(); return novas
func total_joias() -> int:
	var s := 0
	for k in jog.joias: var v := int(jog.joias[k]); s += (v & 1) + ((v >> 1) & 1) + ((v >> 2) & 1)
	return s
