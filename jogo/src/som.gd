extends Node
## Música e efeitos.
var mus: AudioStreamPlayer; var fx := []; var atual := ""; var cache := {}; var mudo := false
func _ready() -> void:
	mudo = DisplayServer.get_name() == "headless"; process_mode = Node.PROCESS_MODE_ALWAYS
	mus = AudioStreamPlayer.new(); add_child(mus)
	for i in 10: var p := AudioStreamPlayer.new(); add_child(p); fx.append(p)
func _st(n: String):
	if not cache.has(n): cache[n] = load("res://som/%s.ogg" % n) if ResourceLoader.exists("res://som/%s.ogg" % n) else null
	return cache[n]
func toca(n: String, tom := 1.0) -> void:
	if mudo or Dados.aj.efeitos <= 0: return
	var s = _st(n)
	if s == null: return
	for p in fx:
		if not p.playing: p.stream = s; p.volume_db = linear_to_db(Dados.aj.efeitos * .8); p.pitch_scale = tom; p.play(); return
func musica(n: String) -> void:
	if mudo or atual == n: return
	atual = n; var s = _st("m_" + n); mus.stop()
	if s: s.loop = n != "vitoria" and n != "perdeu"; mus.stream = s; volume(); mus.play()
func volume() -> void: mus.volume_db = linear_to_db(maxf(.0001, Dados.aj.musica * .6))
