class_name Rules extends RefCounted
## 시나리오를 읽고 고르기 규칙을 계산한다. 화면은 모른다.
## picks = { 선택지id: 고른 횟수 }

var game := {}
var rows: Array[Dictionary] = []
var at := {}  # id → 선택지
var errors: Array[String] = []  # 시나리오의 오타. 비어 있어야 정상


func _init(dir := "res://scenario") -> void:
	for file in DirAccess.get_files_at(dir):  # 이름순
		if not file.ends_with(".cfg"):
			continue
		var cfg := ConfigFile.new()
		var path := dir.path_join(file)
		if cfg.load(path) != OK:
			errors.append("%s: 문법 오류 (따옴표나 괄호를 확인, 줄 번호는 출력 창에)" % file)
			continue
		if file == "game.cfg":
			game = _section(cfg, "game")
			continue
		_add_row(cfg, file, FileAccess.get_file_as_string(path))
	if not game.has("points"):
		errors.append("game.cfg: points가 없음")
	for thing in rows + at.values():
		for cond in thing.get("req", []):
			for t in _any(cond):
				if not _known(t.trim_prefix("!")):
					errors.append("%s: req에 없는 id '%s'" % [thing.title, t])
		for p in thing.get("cost", {}):
			if not game.get("points", {}).has(p):
				errors.append("%s: cost에 없는 점수 '%s'" % [thing.title, p])


func _section(cfg: ConfigFile, name: String) -> Dictionary:
	var out := {}
	if cfg.has_section(name):
		for key in cfg.get_section_keys(name):
			out[key] = cfg.get_value(name, key)
	return out


func _add_row(cfg: ConfigFile, file: String, raw: String) -> void:
	var row := _section(cfg, "row")
	if not row.has("title"):
		errors.append("%s: [row]에 title이 없음" % file)
		return
	row.choices = []
	row.chapter = (rows[-1].chapter if rows else 0) + (1 if row.has("intro") else 0)  # intro가 있는 줄부터 새 장
	rows.append(row)
	for id in cfg.get_sections():
		if id == "row":
			continue
		# 같은 파일에 같은 id가 두 번 나오면 ConfigFile은 말없이 합쳐 버린다
		if at.has(id) or raw.count("\n[%s]" % id) > 1:
			errors.append("%s: id가 겹침 '%s'" % [file, id])
		var choice := _section(cfg, id)
		choice.merge({"id": id, "title": id, "text": "", "z": row.get("z", 0), "stay": row.get("stay", false)})
		choice.row = row
		row.choices.append(choice)
		at[id] = choice


func _known(id: String) -> bool:  # req에 적을 수 있는 이름인가
	return at.has(id)


func _name(id: String) -> String:
	return at[id].title if at.has(id) else id


func _any(cond: Variant) -> Array:
	return cond if cond is Array else [cond]


func _unmet(picks: Dictionary, thing: Dictionary) -> Array:
	return thing.get("req", []).filter(func(cond): return not _any(cond).any(
		func(t): return not picks.has(t.substr(1)) if t.begins_with("!") else picks.has(t)))


func met(picks: Dictionary, thing: Dictionary) -> bool:
	return _unmet(picks, thing).is_empty()


func label(cond: Variant) -> String:
	if cond is String and cond.begins_with("!"):
		return "%s 선택 시 불가" % _name(cond.substr(1))
	return "필요: " + " 또는 ".join(_any(cond).map(func(t):
		return _name(t.substr(1)) + " 없음" if t.begins_with("!") else _name(t)))


func points(picks: Dictionary) -> Dictionary:
	var left: Dictionary = game.points.duplicate()
	for id in picks:
		var cost: Dictionary = at[id].get("cost", {})
		for p in cost:
			left[p] -= cost[p] * picks[id]
	return left


## 조건이 깨진 선택을 연쇄로 걷어낸다
func _settle(picks: Dictionary) -> Dictionary:
	var next := picks.duplicate()
	var again := true
	while again:
		again = false
		for id in next.keys():
			if not met(next, at[id].row) or not met(next, at[id]):
				next.erase(id)
				again = true
	return next


func _problem(picks: Dictionary) -> String:
	for id in picks:
		var row: Dictionary = at[id].row
		if picks[id] > at[id].get("max", 1):
			return "%s: %d번까지" % [at[id].title, at[id].get("max", 1)]
		if row.has("max") and row.choices.filter(func(c): return picks.has(c.id)).size() > row.max:
			return "%s: %d개까지" % [row.title, row.max]
	var left := points(picks)
	for p in left:
		if left[p] < 0:
			return "%s %d 모자람" % [p, -left[p]]
	return ""


## delta는 +1 또는 -1. { picks, dropped } 또는 { error }를 돌려준다. 원본 picks는 그대로 둔다
func change(picks: Dictionary, id: String, delta: int) -> Dictionary:
	var choice: Dictionary = at[id]
	var next := picks.duplicate()
	if delta < 0:
		if not next.has(id):
			return {"error": "고르지 않은 선택지"}
		next[id] -= 1
		if next[id] == 0:
			next.erase(id)
	else:
		if choice.row.get("max", 0) == 1:  # 하나만 고르는 줄은 막지 않고 갈아탄다
			for c in choice.row.choices:
				if c.id != id:
					next.erase(c.id)
		for other in next:
			if at[other].get("req", []).has("!" + id):
				return {"error": "%s 선택 시 불가" % at[other].title}
		next[id] = next.get(id, 0) + 1
	var settled := _settle(next)
	if delta > 0 and not settled.has(id):
		var why := (_unmet(settled, choice.row) + _unmet(settled, choice)).map(label)
		return {"error": ", ".join(why) if why else "조건이 서로 어긋남"}
	var error := _problem(settled)
	if error:
		return {"error": "빼면 " + error if delta < 0 else error}
	return {"picks": settled, "dropped": next.keys().filter(func(k): return not settled.has(k)).map(func(k): return at[k].title)}


## 저장본은 못 믿는다. 규칙에 안 맞으면(시나리오가 바뀐 경우 포함) 빈 상태로 시작
func restore(saved: Variant) -> Dictionary:
	var known := {}
	if saved is Dictionary:
		for id in saved:
			if at.has(id) and (saved[id] is float or saved[id] is int) and int(saved[id]) > 0:
				known[id] = int(saved[id])
	var next := _settle(known)
	return {} if _problem(next) else next
