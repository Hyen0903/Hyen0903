class_name Combos extends Rules
## 스노볼의 규칙. Rules에 조합표(scenario/combos.txt)를 더했다.
## 일어난 조합은 저장하지 않는다. 고른 순서대로 다시 놓아 보며 계산하므로, 재료를 빼면 저절로 되돌아간다.

const KINDS := ["흔들기", "빛", "움직임", "합체", "이별", "열쇠", "단서", "지킴"]

var combos := {}  # 이름 → {name, kind, needs, gone, gain, say, acts, part}
var id_of := {}  # 재료 이름 → id
var uses := {}  # 재료나 조합 이름 → 그것이 들어가는 조합들
var luck := 0  # 판마다 다른 수. '공짜:아무거나'가 무엇인지 정한다
var boxes: Array[Dictionary] = []  # 처음에 고르는 재료 상자. 몇 번째인지가 화풍 번호다
var box := 0  # 고른 상자. 0은 아직


func _init(dir := "res://snow/scenario") -> void:
	var part := ""
	for line in FileAccess.get_file_as_string(dir.path_join("combos.txt")).split("\n"):
		line = line.strip_edges()
		if line.begins_with("["):
			part = line.trim_prefix("[").trim_suffix("]")
		if line == "" or line[0] in "[#":
			continue
		var f := line.split(" | ")
		if f.size() < 6 or combos.has(f[1]) or f[2] not in KINDS or not f[3].is_valid_int() or not f[4].is_valid_int():
			errors.append("combos.txt: 칸 수, 겹친 이름, 효과, 숫자를 확인 '%s'" % line)
			continue
		var c := {"name": f[1], "kind": f[2], "gain": [int(f[3]), int(f[4])], "say": f[5], "part": part, "needs": [], "gone": [],
			"acts": Array(f[6].split(";")).map(func(a): return a.split(":")) if f.size() > 6 else []}
		for n in f[0].split(" + "):
			c.needs.append(n.trim_prefix("-"))
			if n.begins_with("-"):
				c.gone.append(n.substr(1))
			uses.get_or_add(c.needs[-1], []).append(c)
		combos[c.name] = c
	super(dir)
	for id in at:
		id_of[at[id].title] = id
	var cfg := ConfigFile.new()
	cfg.load(dir.path_join("game.cfg"))
	for name in cfg.get_sections():
		if name != "game":
			boxes.append(_section(cfg, name))
			if not at.has(boxes[-1].get("gift")):
				errors.append("game.cfg: %s의 덤(gift)에 없는 id" % name)
	for n in uses:
		if not id_of.has(n) and not combos.has(n):
			errors.append("combos.txt: 없는 재료 '%s'" % n)
	for c in combos.values():
		for act in c.acts:
			for a in act.slice(1, 3):
				if act[0] in ["빛", "빛살", "물들임", "흔들", "뛰기", "날기", "돌기", "붙음", "옮김", "바뀜", "겹"] and a == act[1] and not id_of.has(a):
					errors.append("combos.txt: %s의 연출에 없는 재료 '%s'" % [c.name, a])


func _known(id: String) -> bool:
	return at.has(id) or combos.has(id)


## req에는 조합 이름도 적을 수 있다
func _unmet(picks: Dictionary, thing: Dictionary) -> Array:
	return super(picks.merged(play(picks).fired), thing) if thing.has("req") else []


## 고른 순서대로 놓아 본다. { fired: {조합 이름: 조합}, free: {공짜가 된 재료 id: true} }
func play(picks: Dictionary) -> Dictionary:
	var here := {}
	var fired := {}
	var free := {boxes[box - 1].gift: true} if box else {}
	var wish := false
	var guard := 0
	for id in picks:
		if wish and at[id].has("cost") and not at[id].row.has("ending"):
			wish = false
			free[id] = true
		var fresh: Array[String] = [at[id].title]
		while fresh:
			var name: String = fresh.pop_front()
			here[name] = true
			for c in uses.get(name, []):  # 표에서 먼저 나온 조합이 먼저
				if fired.has(c.name) or not c.needs.all(func(n): return here.has(n)):
					continue
				if c.kind == "이별" and guard > 0:
					guard -= 1
					continue
				fired[c.name] = c
				fresh.append(c.name)
				for g in c.gone:
					here.erase(g)
				for act in c.acts:
					match act[0]:
						"지킴": guard += 1
						"소원": wish = true
						"공짜": free[id_of[act[1]] if act[1] != "아무거나" else _gift(c.name)] = true
	return {"fired": fired, "free": free}


## 남은 엿새에 벌어질 일. 넣은 순서대로 26일부터 하루씩 맡고, 일곱 번째부터는 다시 26일에 붙는다
func days(picks: Dictionary) -> Array:
	var out := [[], [], [], [], [], []]
	var told := picks.keys().filter(func(id): return at[id].has("fate"))
	for i in told.size():
		out[i % 6].append(at[told[i]])
	return out


func _gift(name: String) -> String:
	var pool := at.keys().filter(func(id): return at[id].get("cost", {}).values().max() == 1 and not at[id].has("secret"))
	return pool[hash(name + str(luck)) % pool.size()]


func points(picks: Dictionary) -> Dictionary:
	var r := play(picks)
	var left: Dictionary = game.points.duplicate()
	for id in picks:
		var cost: Dictionary = at[id].get("cost", {})
		for p in cost:
			if cost[p] < 0 or not r.free.has(id):
				left[p] -= cost[p]
	for c in r.fired.values():
		for i in 2:
			left[left.keys()[i]] += c.gain[i]
	return left
