extends Node
## Música em duas camadas sincronizadas (exploração e ação), passagem suave entre faixas, abafado debaixo d'água e efeitos.
## tensao: 0 calmo .. 1 perigo. O jogo só diz como está a situação; aqui a música sobe e desce sozinha.
var mus: AudioStreamPlayer; var velho: AudioStreamPlayer; var fx := []; var atual := ""; var cache := {}; var mudo := false
var tensao := 0.0; var nivel := 0.0; var baixo := 1.0; var alvo_baixo := 1.0; var troca := 1.0; var dur := .8; var agua := 0.0; var na_agua := false; var filtro: AudioEffectLowPassFilter; var eco: AudioEffectReverb; var ultimo := {}
func _ready() -> void:
	mudo = DisplayServer.get_name() == "headless"; process_mode = Node.PROCESS_MODE_ALWAYS
	if AudioServer.get_bus_index("Musica") < 0:
		for n in ["Musica", "Efeitos"]: AudioServer.add_bus(); AudioServer.set_bus_name(AudioServer.bus_count - 1, n); AudioServer.set_bus_send(AudioServer.bus_count - 1, "Master")
		filtro = AudioEffectLowPassFilter.new(); filtro.cutoff_hz = 20000; AudioServer.add_bus_effect(AudioServer.get_bus_index("Musica"), filtro); AudioServer.set_bus_effect_enabled(AudioServer.get_bus_index("Musica"), 0, false)
		eco = AudioEffectReverb.new(); eco.room_size = .55; eco.wet = .16; eco.damping = .6; AudioServer.add_bus_effect(AudioServer.get_bus_index("Efeitos"), eco); AudioServer.set_bus_effect_enabled(AudioServer.get_bus_index("Efeitos"), 0, false)
	mus = _novo("Musica"); velho = _novo("Musica"); for i in 14: fx.append(_novo("Efeitos"))
func _novo(b: String) -> AudioStreamPlayer: var p := AudioStreamPlayer.new(); p.bus = b; add_child(p); return p
func _st(n: String):
	if not cache.has(n): cache[n] = load("res://som/%s.ogg" % n) if ResourceLoader.exists("res://som/%s.ogg" % n) else null
	return cache[n]
## o mesmo efeito não toca duas vezes no mesmo instante (evita estouro quando vários inimigos caem juntos)
func toca(n: String, tom := 1.0) -> void:
	if mudo or Dados.aj.efeitos <= 0: return
	var s = _st(n); var ag := Time.get_ticks_msec()
	if s == null or ag - int(ultimo.get(n, -99)) < 28: return
	ultimo[n] = ag
	for p in fx:
		if not p.playing: p.stream = s; p.volume_db = linear_to_db(Dados.aj.efeitos * .85); p.pitch_scale = tom * (randf_range(.97, 1.03) if not n in ["moeda", "clique", "vida", "poder", "joia", "bandeira", "pix", "segredo"] else 1.0); p.play(); return
## monta a faixa; quando existe a camada de ação, as duas tocam juntas e só o volume da segunda muda
func _faixa(n: String) -> AudioStream:
	var c: String = "m_" + n; var a = load("res://som/%s.ogg" % c) if ResourceLoader.exists("res://som/%s.ogg" % c) else null
	if a == null: return null
	var laco := not (n in ["vitoria", "vitoria_chefe"] or n.begins_with("perdeu")); a.loop = laco
	if not laco or not ResourceLoader.exists("res://som/%s_a.ogg" % c): return a
	var b = load("res://som/%s_a.ogg" % c); b.loop = true; var s := AudioStreamSynchronized.new(); s.stream_count = 2; s.set_sync_stream(0, a); s.set_sync_stream(1, b); s.set_sync_stream_volume(1, -60); return s
func musica(n: String, passa := -1.0) -> void:
	if mudo or atual == n: return
	var seco := n in ["vitoria", "vitoria_chefe"] or n.begins_with("perdeu"); atual = n; var s := _faixa(n); var x := velho; velho = mus; mus = x; mus.stop(); dur = passa if passa >= 0 else (.12 if seco else .9); troca = 0.0; tensao = 1.0 if n.begins_with("chefe") or n == "rickanjo" else 0.0; nivel = tensao * .5
	if s: mus.stream = s; mus.volume_db = -60; mus.play()
## queda do Ricky: a vinheta usa o tom e os instrumentos da música que estava tocando
func perde(t: String) -> void: var n := "perdeu_" + t; musica(n if ResourceLoader.exists("res://som/m_%s.ogg" % n) else "perdeu", .06)
func para(t := .8) -> void:
	if mudo: return
	atual = ""; var x := velho; velho = mus; mus = x; mus.stop(); dur = t; troca = 0.0
func abaixa(v := .45) -> void: alvo_baixo = v
func volume() -> void: pass
func sala(on: bool) -> void:
	if not mudo: AudioServer.set_bus_effect_enabled(AudioServer.get_bus_index("Efeitos"), 0, on)
func _process(d: float) -> void:
	if mudo: return
	troca = minf(1, troca + d / maxf(.01, dur)); baixo = move_toward(baixo, alvo_baixo, d * 1.6); var g: float = Dados.aj.musica * .85 * baixo
	mus.volume_db = linear_to_db(maxf(.0001, g * sin(troca * PI * .5))); velho.volume_db = linear_to_db(maxf(.0001, g * cos(troca * PI * .5)))
	if troca >= 1 and velho.playing: velho.stop(); velho.stream = null
	nivel = move_toward(nivel, tensao, d * (1.1 if tensao > nivel else .35)); var s := mus.stream
	if s is AudioStreamSynchronized: s.set_sync_stream_volume(1, linear_to_db(maxf(.001, nivel)))
	agua = move_toward(agua, 1.0 if na_agua else 0.0, d * 3); var i := AudioServer.get_bus_index("Musica"); var on := agua > .01
	if AudioServer.is_bus_effect_enabled(i, 0) != on: AudioServer.set_bus_effect_enabled(i, 0, on)
	if on and filtro: filtro.cutoff_hz = lerpf(16000, 700, agua)
