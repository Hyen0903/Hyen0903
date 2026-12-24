extends SceneTree
## 실행: godot --headless --path godot -s test.gd
const R := preload("res://rules.gd")
var failed := 0

func check(ok: bool, name: String) -> void:
	print("ok   " if ok else "FAIL ", name)
	if not ok:
		failed += 1

func pick(r: RefCounted, ids: Array) -> Dictionary:
	var p := {}
	for id in ids:
		p = r.change(p, id, 1).picks
	return p

func broken(text: String) -> Array:
	DirAccess.make_dir_recursive_absolute("user://bad")
	for f in {"game.cfg": "[game]\npoints={\"물감\": 1}\n", "01.cfg": text}:
		var file := FileAccess.open("user://bad/" + f, FileAccess.WRITE)
		file.store_string(text if f == "01.cfg" else "[game]\npoints={\"물감\": 1}\n")
	return R.new("user://bad").errors

## 게임 폴더 하나를 통째로 검사한다
func playable(game: String) -> void:
	var r := R.new("res://%sscenario" % game)
	check(r.errors.is_empty(), "%s시나리오에 오타 없음 %s" % [game, r.errors])
	# 아무렇게나 골라도 막다른 길 없이 끝까지 가고, 못 고르는 카드가 없다
	var seen := {}
	var stuck := {}
	seed(1)
	for n in 400:
		var p := {}
		for row in r.rows:
			if not r.met(p, row):
				continue
			var ways: Array = row.choices.duplicate()
			ways.shuffle()
			ways.sort_custom(func(a, b): return not seen.has(a.id) and seen.has(b.id))
			for c in ways:
				var got: Dictionary = r.change(p, c.id, 1)
				if got.has("picks") and not got.dropped and not (row.get("max", 0) == 1 and row.choices.any(func(o): return p.has(o.id))):
					p = got.picks
					seen[c.id] = true
		if not r.rows[-1].choices.any(func(c): return p.has(c.id)):
			stuck[p.keys()[-1]] = true
	check(stuck.is_empty(), "%s막다른 길 없음 %s" % [game, stuck.keys()])
	check(seen.size() == r.at.size(), "%s못 고르는 카드 없음 %s" % [game, r.at.keys().filter(func(k): return not seen.has(k))])
	var font: Font = load("res://ui/theme.tres").default_font
	var missing := {}
	for file in DirAccess.get_files_at("res://%sscenario" % game):
		for ch in FileAccess.get_file_as_string("res://%sscenario/%s" % [game, file]):
			if ch.unicode_at(0) > 32 and not font.has_char(ch.unicode_at(0)):
				missing[ch] = file
	check(missing.is_empty(), "%s글꼴에 없는 글자 없음 %s" % [game, missing])
	for dir in ["art", "layers"]:
		for file in DirAccess.get_files_at("res://" + game + dir):
			if not file.ends_with(".import"):
				check(r.at.has(file.get_basename()), "그림 이름이 id와 같음: %s%s/%s" % [game, dir, file])
	# 배경마다 따로 그린 그림은 그 카드가 나올 수 있는 배경 전부에 있어야 한다
	var root := "res://%slayers" % game
	for place in DirAccess.get_directories_at(root):
		check(r.at.has(place) and r.at[place].row.get("background", false), "그림 폴더 이름이 배경 id와 같음: " + place)
		for file in DirAccess.get_files_at(root + "/" + place):
			var id := file.trim_suffix(".import").get_basename()
			check(r.at.has(id), "그림 이름이 id와 같음: %s/%s" % [place, file])
			if file.ends_with(".import") or not r.at.has(id):
				continue
			for b in r.at.values():
				if b.row.get("background", false) and (b.row.chapter == r.at[id].row.chapter or r.at[id].stay and b.row.chapter > r.at[id].row.chapter):
					check(FileAccess.file_exists("%s/%s/%s" % [root, b.id, file]), "배경마다 그림이 있음: %s/%s" % [b.id, file])

func _init() -> void:
	var r := R.new("res://test_scenario")
	check(r.errors.is_empty(), "테스트 시나리오에 오타 없음 %s" % [r.errors])
	var a := pick(r, ["attic", "critic", "painter"])
	var swap: Dictionary = r.change(a, "harbor", 1)
	check(swap.picks == {"critic": 1, "harbor": 1} and swap.dropped == ["다락방 주인"], "갈아타면 딸린 선택이 빠짐")
	check(r.points(pick(r, ["wet"])) == {"물감": 24, "배짱": 2}, "점수 획득과 지불")
	check(r.change(pick(r, ["ink"]), "eraser", 1).has("error") and r.change(pick(r, ["eraser"]), "ink", 1).has("error"), "양립 불가는 양쪽 다 막힘")
	check(r.change({}, "door", 1).error == "필요: 먹물 또는 덧칠", "또는 조건")
	check(r.change(pick(r, ["coat", "coat", "coat"]), "coat", 1).error == "덧칠: 3번까지", "중복 횟수 제한")
	check(r.change(pick(r, ["cat", "critic", "attic"]), "painter", 1).error == "동행: 2개까지", "줄 개수 제한")
	check(r.change(pick(r, ["ink", "door", "home"]), "ink", -1).picks == {}, "숨은 줄의 선택까지 걷힘")
	check(r.change(pick(r, ["critic", "eraser"]), "critic", -1).has("picks"), "여유 있으면 뺄 수 있음")
	check(r.change(pick(r, ["wet", "eraser", "knife", "face", "flat", "cat"]), "wet", -1).error == "빼면 물감 3 모자람", "이미 쓴 점수는 환불 불가")
	check(r.restore({"cat": 1.0, "ghost": 1.0, "harbor": -2.0}) == {"cat": 1} and r.restore({"harbor": 1, "attic": 1}) == {} and r.restore(null) == {}, "저장본 검사")
	check(broken("[row]\ntitle=\"줄\"\n[a]\nreq=[\"typo\"]\ncost={\"물김\": 1}\n").size() == 2, "id와 점수 오타를 알려줌")
	check(broken("[row]\ntitle=\"줄\"\n[a]\ntext=\"1\"\n[a]\ntext=\"2\"\n").size() == 1, "겹친 id를 알려줌")
	check(broken("[row]\ntitle=\"줄\n").size() == 1, "문법 오류를 알려줌")
	r = R.new()
	for path in [  # 결말마다 한 가지 길
		["forest", "count", "run", "keep", "still"],
		["harbor", "boat", "wet", "run", "keep", "seep"],
		["attic", "canvas", "painter", "run", "ask", "leave"],
		["forest", "knife", "count", "run", "keep", "scrape"],
		["forest", "ink", "count", "run", "paint", "sign"],
		["harbor", "boat", "run", "keep", "sail"],
		["forest", "count", "tree", "run", "keep", "root"],
		["attic", "letters", "talk", "keep", "reply"],
		["harbor", "lighthouse", "talk", "paint", "finish"],
		["harvest", "nap", "pose", "untitled", "hang"],
		["wave", "oar", "pose", "untitled", "swap"],
		["wave", "foam", "gilt", "shield", "scenery", "auction"],
		["vanitas", "quill", "solvent", "xray", "duck", "selfportrait", "two"],
		["harvest", "farpath", "pose", "masterpiece", "exit"],
		["wave", "fuji", "torch", "dazzle", "untitled", "night"],
		["vanitas", "glass", "chart", "askwhy", "selfportrait", "truth"],
		["shore", "chair", "why", "hush", "rest", "tomorrow"],
		["show", "horn", "showhand", "tea", "give", "walkout"],
		["cards", "seat", "sit", "honest", "take", "switch"],
		["show", "dots", "why", "hush", "rest", "recoat"],
		["shore", "flags", "sit", "honest", "give", "handover"],
		["cards", "bluff", "sit", "tea", "lend", "blank"],
		["shore", "sails", "why", "hush", "give", "group"],
		["cards", "seat", "showhand", "meaning", "both", "portrait"],
	]:
		var full: Array = path
		if r.at[path[0]].row.chapter > 1:
			full = ["harbor", "boat", "critic", "run", "keep", "still", "w_still"] + path
		if r.at[path[0]].row.chapter > 2:
			full = full.slice(0, 7) + ["harvest", "nap", "chart", "pose", "untitled", "hang", "d_hang"] + path
		var p := {}
		for id in full:
			p = r.change(p, id, 1).get("picks", {})
		check(p.size() == full.size(), "결말에 닿음: " + path[-1])
	playable("")
	playable("fog/")
	Card.sets = ["monet/", ""]
	check(Card.picture("layers", "keep").resource_path.begins_with("res://monet/"), "모네 세트를 씀")
	Card.sets = ["없는 세트/", ""]
	check(Card.picture("layers", "keep").resource_path.begins_with("res://layers/"), "세트에 없는 그림은 고흐 것을 씀")
	quit(1 if failed else 0)
