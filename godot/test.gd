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
	check(r.errors.is_empty(), "게임 시나리오에 오타 없음 %s" % [r.errors])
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
	]:
		var p := {}
		for id in path:
			p = r.change(p, id, 1).get("picks", {})
		check(p.size() == path.size(), "결말에 닿음: " + path[-1])
	var font: Font = load("res://ui/theme.tres").default_font
	var missing := {}
	for file in DirAccess.get_files_at("res://scenario"):
		for ch in FileAccess.get_file_as_string("res://scenario/" + file):
			if ch.unicode_at(0) > 32 and not font.has_char(ch.unicode_at(0)):
				missing[ch] = file
	check(missing.is_empty(), "글꼴에 없는 글자 없음 %s" % [missing])
	for dir in ["art", "layers"]:
		for file in DirAccess.get_files_at("res://" + dir):
			if not file.ends_with(".import"):
				check(r.at.has(file.get_basename()), "그림 이름이 id와 같음: %s/%s" % [dir, file])
	quit(1 if failed else 0)
