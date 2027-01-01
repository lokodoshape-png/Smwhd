class_name Salvos extends RefCounted
## Três arquivos independentes em user://saves, em JSON com versão, cópia de segurança e validação.
const VERSAO := 2; const N := 3; const PASTA := "user://saves"
static func arq(v: int) -> String: return "%s/save_%02d.json" % [PASTA, v + 1]
static func vazio() -> Dictionary:
	return {"versao": VERSAO, "dentro": "", "lugar": {}, "viu_flor": false, "vidas": 5, "moedas": 0, "poder": "", "coracoes": 3, "abertas": {}, "feitas": {}, "segredos": {}, "joias": {}, "onde": lista()[0], "tempo": 0.0, "desbloq": {}, "reserva": "", "reserva2": "", "normal": false, "marco": {}, "salvo_em": 0, "melhorias": {}, "gastas": 0, "chaves": {}, "portas": {}, "visitas": {}, "cavernas": {}, "baus": {}, "conta": 0, "veio": 1, "verdadeiro": false}
static func lista() -> Array: return JSON.parse_string(FileAccess.get_file_as_string("res://fases/lista.json"))
static func _parse(cam: String):
	if not FileAccess.file_exists(cam): return null
	var j := JSON.new()
	if j.parse(FileAccess.get_file_as_string(cam)) != OK: return null
	return valida(j.data)
## completa campos ausentes, corrige valores e migra versões antigas; null se não for um save
static func valida(d):
	if not d is Dictionary or not d.has("onde") or not d.has("vidas"): return null
	var b := vazio(); var ver := int(d.get("versao", 1)) if typeof(d.get("versao", 1)) in [TYPE_INT, TYPE_FLOAT] else 0
	if ver < 1 or ver > VERSAO: return null
	for k in b:
		if not d.has(k): continue
		var a = d[k]; var num := typeof(b[k]) in [TYPE_INT, TYPE_FLOAT]
		if num and typeof(a) in [TYPE_INT, TYPE_FLOAT]: b[k] = a if typeof(b[k]) == TYPE_FLOAT else int(a)
		elif typeof(a) == typeof(b[k]): b[k] = a
	b.versao = VERSAO; b.vidas = clampi(b.vidas, 1, 99); b.moedas = clampi(b.moedas, 0, 9999); b.coracoes = clampi(b.coracoes, 1, 8); b.conta = clampi(b.conta, 0, 99); b.tempo = maxf(0, b.tempo)
	if not lista().has(b.onde): b.onde = lista()[0]
	if b.poder != "" and not Jogo.NOMES.has(b.poder): b.poder = ""
	if b.reserva != "" and not Jogo.NOMES.has(b.reserva): b.reserva = ""
	if b.reserva2 != "" and (not Jogo.NOMES.has(b.reserva2) or b.reserva == "" or b.poder != ""): b.reserva2 = ""
	return b
## "vazio", "ok" ou "ruim"
static func estado(v: int) -> String:
	if le(v) != null: return "ok"
	return "ruim" if FileAccess.file_exists(arq(v)) or FileAccess.file_exists(arq(v) + ".bak") else "vazio"
static func le(v: int):
	var d = _parse(arq(v)); return d if d != null else _parse(arq(v) + ".bak")
## grava num arquivo temporário e só então troca: queda de energia não estraga o save
static func grava(v: int, d: Dictionary) -> bool:
	if v < 0 or v >= N: return false
	DirAccess.make_dir_recursive_absolute(PASTA); d.versao = VERSAO; d.salvo_em = int(Time.get_unix_time_from_system()); var c := arq(v)
	var a := FileAccess.open(c + ".tmp", FileAccess.WRITE)
	if a == null: return false
	a.store_string(JSON.stringify(d, "\t")); a.close()
	if _parse(c + ".tmp") == null: return false
	if _parse(c) != null: DirAccess.copy_absolute(c, c + ".bak")
	return DirAccess.rename_absolute(c + ".tmp", c) == OK
static func apaga(v: int) -> void:
	for s in ["", ".bak", ".tmp"]: if FileAccess.file_exists(arq(v) + s): DirAccess.remove_absolute(arq(v) + s)
## copia para o primeiro arquivo vazio; -1 se não houver (nunca sobrescreve)
static func copia(v: int) -> int:
	var d = le(v)
	if d == null: return -1
	for i in N:
		if estado(i) == "vazio":
			var quando: int = d.salvo_em
			if not grava(i, d.duplicate(true)): return -1
			var n = le(i); n.salvo_em = quando; var a := FileAccess.open(arq(i), FileAccess.WRITE); a.store_string(JSON.stringify(n, "\t")); a.close(); return i
	return -1
static func recente() -> int:
	var m := -1; var t := -1
	for i in N: var d = le(i); if d != null and int(d.salvo_em) > t: t = d.salvo_em; m = i
	return m
## conclusão: metade pelas fases vencidas, metade pelas joias
static func porcento(d: Dictionary) -> int:
	var n := 0; var j := 0; var l := lista()
	for id in l: n += 1 if d.feitas.has(id) else 0; var v := int(d.joias.get(id, 0)); j += (v & 1) + ((v >> 1) & 1) + ((v >> 2) & 1)
	return int(round(50.0 * n / l.size() + 50.0 * j / (3.0 * l.size())))
static func tempo(s: float) -> String: var i := int(s); return "%02d:%02d:%02d" % [i / 3600, i / 60 % 60, i % 60]
static func quando(t: int) -> String:
	var d := Time.get_datetime_dict_from_unix_time(t + int(Time.get_time_zone_from_system().bias) * 60); return "%02d/%02d/%d %02d:%02d" % [d.day, d.month, d.year, d.hour, d.minute]
static func mundo(id: String) -> int: return clampi(int(id.split("-")[0]) - 1, 0, 9) if "-" in id else 0
static func milhar(n: int) -> String: return str(n) if n < 1000 else "%d.%03d" % [n / 1000, n % 1000]
