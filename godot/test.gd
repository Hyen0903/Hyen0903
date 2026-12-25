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

## 게임 폴더 하나를 통째로 검사한다. sure는 따로 골라 본 카드
func playable(game: String, r := R.new("res://%sscenario" % game), runs := 400, sure := {}) -> void:
	check(r.errors.is_empty(), "%s시나리오에 오타 없음 %s" % [game, r.errors])
	# 아무렇게나 골라도 막다른 길 없이 끝까지 가고, 못 고르는 카드가 없다
	var seen := sure
	var stuck := {}
	seed(1)
	for n in runs:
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
	for dir in ["art", "layers"].filter(func(d): return DirAccess.dir_exists_absolute("res://" + game + d)):
		for file in DirAccess.get_files_at("res://" + game + dir):
			if not file.ends_with(".import"):
				check(r.at.has(file.get_basename()), "그림 이름이 id와 같음: %s%s/%s" % [game, dir, file])
	# 배경마다 따로 그린 그림은 그 카드가 나올 수 있는 배경 전부에 있어야 한다
	var layers := "res://%slayers" % game
	for place in DirAccess.get_directories_at(layers) if DirAccess.dir_exists_absolute(layers) else PackedStringArray():
		check(r.at.has(place) and r.at[place].row.get("background", false), "그림 폴더 이름이 배경 id와 같음: " + place)
		for file in DirAccess.get_files_at(layers + "/" + place):
			var id := file.trim_suffix(".import").get_basename()
			check(r.at.has(id), "그림 이름이 id와 같음: %s/%s" % [place, file])
			if file.ends_with(".import") or not r.at.has(id):
				continue
			for b in r.at.values():
				if b.row.get("background", false) and (b.row.chapter == r.at[id].row.chapter or r.at[id].stay and b.row.chapter > r.at[id].row.chapter):
					check(FileAccess.file_exists("%s/%s/%s" % [layers, b.id, file]), "배경마다 그림이 있음: %s/%s" % [b.id, file])

## 스노볼: 조합 하나를 일으키는 재료들. 집이 있어야 2장 재료를 고를 수 있어서 마을부터 놓는다
func recipe(r: Combos, name: String) -> Array:
	var out := ["village"]
	for n in r.combos[name].needs if r.combos.has(name) else [name]:
		var id: String = r.id_of.get(n, n)
		for need in recipe(r, n) if r.combos.has(n) else recipe(r, r.at[id].req[0]) + [id] if r.at[id].has("req") else [id]:
			if need not in out:
				out.append(need)
	return out

func snowglobe() -> void:
	var r := Combos.new()
	var globe: Globe = load("res://snow/globe.gd").new()
	globe._ready()  # 화면 없이도 딸린 노드를 갖추게
	var words := FileAccess.get_file_as_string("res://snow/scenario/combos.txt").get_slice("\n[", 0)
	var seen := {}
	r.game.points = {"빈 공간": 99, "동심": 99}
	for c in r.combos.values():
		var p := pick(r, recipe(r, c.name))
		var fired: Dictionary = r.play(p).fired
		seen.merge(p)
		if not fired.has(c.name) or p.size() != recipe(r, c.name).size():
			check(false, "조합이 일어남: %s %s" % [c.name, fired.keys()])
		for s in globe._specs(r, p, fired).values():
			for pic in [[s.pic]] + s.over:
				if not FileAccess.file_exists("res://snow/items/%s.webp.import" % pic[0]):
					check(false, "조합 그림이 있음: %s %s" % [c.name, pic[0]])
		for act in c.acts:
			if not words.contains(act[0]):
				check(false, "조합표 머리말에 적힌 연출: %s %s" % [c.name, act[0]])
	for c in r.at.values():
		if c.has("req"):
			seen.merge(pick(r, recipe(r, c.req[0]) + [c.id]))
			check(seen.has(c.id), "숨은 카드를 고를 수 있음: " + c.id)
		if not c.row.has("ending"):
			for dir in ["items", "thumbs"]:
				if not FileAccess.file_exists("res://snow/%s/%s.webp.import" % [dir, c.id]):
					check(false, "재료 그림이 있음: %s/%s" % [dir, c.id])
	globe.free()
	for c in r.at.values().filter(func(c): return c.get("zone", c.row.get("zone", "")) in ["back", "ground"]):  # 재료를 물들일 색이 나오나
		var rows := Piece.mood(c.id)
		check(rows.size() > 2 and rows[-1].get_luminance() > 0.02 and rows[-1].get_luminance() < 1.0, "%s: 배경색을 뽑는다" % c.id)
	for c in r.at.values().filter(func(c): return c.get("zone", c.row.get("zone", "")) in ["far", "sky"]):  # 네모난 그림이면 하늘 위에 하늘이 겹친다
		var img := Piece.pic(c.id).get_image()
		var top := range(img.get_width()).filter(func(x): return img.get_pixel(x, img.get_height() / 20).a > 0.5).size()
		check(top < img.get_width() * 0.5, "%s: 제 하늘을 지웠다" % c.id)
	check(Piece.DEPTH.sky + 60 < Piece.DEPTH.far and Piece.DEPTH.far + 60 < Piece.DEPTH.ground, "하늘, 먼 풍경, 땅 순으로 앞에 온다")
	for zone in ["stand", "floor", "table", "air", "hang", "wall", "far", "sky"]:  # 돌린 유리에서 놓은 데가 그 자리에 보이나
		for a in [0.0, 1.0, 2.5, -2.0]:
			var v: Vector2 = Vector2(0.4, 0.3) if zone in ["air", "wall", "sky", "hang"] else Vector2(0.4, 0.71) if zone == "far" else Vector2(0.4, Piece.ring(zone).x + 0.01)
			var to := Piece.ground(zone, v, 0.2, a)
			check(Piece.view(zone, to[0], to[1], a)[0].distance_to(v) < 0.002, "%s: %.1f만큼 돌린 유리에 놓아도 손 밑에 놓인다" % [zone, a])
	check(Piece.view("far", Vector2(0.5, 0.7), -1.0, PI)[2] == 0.0, "먼 풍경은 반대편으로 돌아가면 안 보인다")
	var sky := Piece.busy("moon", 1.0, true)
	var usual: Array = Array(sky[1]).slice(0, sky[0] * 28)
	usual.sort()
	check(sky[1][int(0.24 * sky[0]) * sky[0] + int(0.72 * sky[0])] > usual[usual.size() / 2] + 0.3, "달 언저리는 하늘의 평소보다 복잡하다")
	var stars: Array = Array(Piece.busy("stars", 1.0, true)[1])
	stars.sort()
	check(stars[stars.size() / 2] < 0.05, "온통 복잡한 하늘은 빈 데로 친다")
	var font: Font = load("res://snow/theme.tres").default_font
	for file in DirAccess.get_files_at("res://snow"):
		var code := FileAccess.get_file_as_string("res://snow/" + file) if file.get_extension() in ["gd", "tscn"] else ""
		for ch in RegEx.create_from_string("(?m)(^|\\s)#.*").sub(code, "", true):  # 주석은 화면에 안 나온다
			if ch.unicode_at(0) > 32 and not font.has_char(ch.unicode_at(0)):
				check(false, "글꼴에 없는 글자: %s '%s'" % [file, ch])
	var still := Piece.new()
	root.add_child(still)
	still.setup({"pic": "deer", "zone": "stand", "chapter": 1, "on": [], "over": [], "fx": {}, "lit": [], "glow": [], "tones": [], "tint": Color.WHITE, "tag": "", "size": 0.3, "mood": {"soil": Color.WHITE}})
	still._process(0.1)
	Piece.stirred = false
	still._process(0.1)
	check(not Piece.stirred, "가만히 있으면 다시 그리지 않음")
	still.push.y = -9
	still._process(0.1)
	check(Piece.stirred, "움직이면 다시 그림")
	still.free()
	var main: Control = load("res://snow/main.gd").new()  # 분위기 단추: 잠긴 것은 여는 법을 알려 줄 수 있어야 한다
	main.rules = r
	for group in ["음악", "내리는 것", "손장난"]:
		for name in main.moods[group][0].filter(func(n): return n not in ["노래", "다 같이", "오르골", "눈"]):
			var way: Array = main.way(group, name)
			check(way.size() > 0 and way.all(func(n): return r.id_of.has(n)), "%s %s: 여는 재료를 안다 %s" % [group, name, way])
	check(r.game.guide.size() == 5, "하는 법이 다섯 장")
	main.free()
	var band := Band.new()
	band.on = ["오르골", "피아노"]
	band.lead = "노래"
	check(band.voices() == {"노래": 0.0}, "노래를 트는 동안 악기는 쉰다")
	band.guest = "북"
	check(band.voices() == {"노래": -60.0, "북": 5.0}, "악기를 건드리면 노래가 잠깐 비킨다")
	band.guest = ""
	band.lead = ""
	check(band.voices() == {"오르골": 0.0, "피아노": 0.0}, "다 같이")
	band.lead = "피아노"
	check(band.voices() == {"오르골": -14.0, "피아노": 5.0}, "하나를 앞세움")
	band.lead = ""
	band.on = ["오르골", "종"]
	band.indoors = true
	check(band.voices() == {"오르골": 0.0, "종": -7.0}, "집 안에서는 종소리가 멀다")
	check(is_equal_approx(band.chords.bars.size() * 3 * band.chords.beat, load("res://snow/music/musicbox.ogg").get_length()), "화음표와 곡의 길이가 같다")
	band.clock = band.chords.beat * 3 * 57.5  # 한 바퀴 돌고 둘째 마디
	band.pluck(0)
	check(is_equal_approx(band.chime.pitch_scale, pow(2.0, (band.chords.bars[1][0] - 84) / 12.0)), "재료는 지금 마디의 화음으로 운다")
	band.free()
	for name in Band.PARTS:
		check(load("res://snow/music/%s.ogg" % Band.PARTS[name]).loop and absf(fposmod(load("res://snow/music/musicbox.ogg").get_length() / load("res://snow/music/%s.ogg" % Band.PARTS[name]).get_length() + 0.5, 1.0) - 0.5) < 0.0001, name + ": 오르골 길이와 나누어떨어지고 되풀이된다")
	for c in r.combos.values() + r.at.values():
		for act in c.get("acts", []).map(func(a): return Array(a)) + [["소리", c.get("tap", "").trim_prefix("소리:")]] + [["악기", c.get("plays", "오르골")]]:
			if act[0] == "악기" and not Band.PARTS.has(act[1]) or act[0] == "소리" and (c.has("acts") or c.get("tap", "").begins_with("소리:")) and act[1] and not Band.PARTS.has(act[1]) and not Globe.SOUNDS.has(act[1]):
				check(false, "소리가 있음: %s" % [act])
	still = Piece.new()  # 빛: 등불 반대쪽으로 그림자가 눕는다
	root.add_child(still)
	still.setup({"pic": "deer", "zone": "stand", "chapter": 1, "on": [], "over": [], "fx": {}, "lit": [], "glow": [], "tones": [], "tint": Color.WHITE, "tag": "", "size": 0.3, "mood": {"soil": Color.WHITE}})
	still.spot = Vector2(0.5, 0.8)
	still._process(0.1)
	still.face([[Vector2(0.3, 0.5), 0.6, Color.WHITE]])
	check(still.cast.skew > 0, "왼쪽 등불이면 그림자는 오른쪽")
	still.face([[Vector2(0.7, 0.5), 0.6, Color.WHITE]])
	check(still.cast.skew < 0, "오른쪽 등불이면 그림자는 왼쪽")
	still.free()
	var ring: Globe = load("res://snow/globe.gd").new()  # 먼 풍경 넷은 둘레를 나눠 서고, 새것은 앞에 보인다
	root.add_child(ring)
	ring._ready()
	var far := {}
	for id in ["village", "snowwood", "canal", "castle"]:
		far[id] = 1
		ring.show_state(r, far, {}, 1)
		var here: Array = ring.places[id]
		check(absf(Piece.view("far", Vector2(here[0], here[1]), here[5], ring.yaw)[0].x - 0.5) < 0.02, id + ": 새로 놓은 먼 풍경이 가운데에 온다")
	var angles := far.keys().map(func(id): return atan2(ring.places[id][0] - 0.5, -ring.places[id][5] * Piece.RX))
	for i in 4:
		for k in i:
			check(absf(wrapf(angles[i] - angles[k], -PI, PI)) > 0.9, "먼 풍경끼리 떨어져 선다 %.2f" % absf(wrapf(angles[i] - angles[k], -PI, PI)))
	ring.free()
	Piece.yaw = 0.0
	var few: Globe = load("res://snow/globe.gd").new()  # 넉넉할 때는 유리를 괜히 돌리지 않고, 재료끼리 안 겹친다
	root.add_child(few)
	few._ready()
	var some := {}
	for id in ["moon", "snowfield", "cottage", "fir", "deer", "santa"]:
		some[id] = 1
		few.show_state(r, some, {}, 1)
	check(few.yaw == 0.0, "재료가 몇 안 되면 유리가 가만히 있다")
	var specs := few._specs(r, some, {})
	var frame := func(id): return few._frame(specs[id], Vector2(few.places[id][0], few.places[id][1]), few.places[id][5], 1.0, 0.0)
	check(frame.call("fir").intersection(frame.call("deer")).get_area() < frame.call("deer").get_area() * 0.25, "사슴이 전나무에 안 가린다")
	few.free()
	var town: Globe = load("res://snow/globe.gd").new()
	root.add_child(town)
	town._ready()
	town.dress(3)
	town.show_state(r, {"village": 1}, {}, 1)
	town.hour = "밤"
	check(town.pieces.village.lights().size() > 2, "밤에는 어느 화풍에서나 창문에 불이 켜짐")
	town.hour = "그대로"
	check(not town.pieces.village.lights(), "낮에는 꺼짐")
	town.free()
	check(r.boxes.size() == 6 and load("res://snow/main.gd").LOOKS.size() == 6 and range(1, 7).all(func(i): return FileAccess.file_exists("res://snow/ui/box-%d.webp.import" % i)), "상자 여섯 개에 화풍과 그림이 있음")
	for c in r.at.values():
		check(c.has("fate") != c.row.has("ending"), "운세가 있음: " + c.id)
	var week := pick(r, ["moon", "snowfield", "village", "deer", "hat", "fir", "rose", "keep"])
	check(r.days(week).map(func(d): return d.map(func(c): return c.id)) == [["moon", "rose"], ["snowfield"], ["village"], ["deer"], ["hat"], ["fir"]], "넣은 순서대로 하루씩, 일곱 번째는 다시 26일")
	var paid: int = r.points(week)["빈 공간"]
	r.box = 4
	check(r.points(week)["빈 공간"] == paid + 1, "덤으로 받은 사슴은 공짜")
	r.box = 0
	r.game.points = {"빈 공간": 9, "동심": 9}
	check(r.points(pick(r, ["village", "snowfield", "hat"])) == {"빈 공간": 4, "동심": 11}, "조합이 점수를 줌")
	check(r.points(pick(r, ["village", "snowfield", "hat", "fireplace"])) == {"빈 공간": 4, "동심": 9}, "조합의 결과가 다시 조합됨")
	check(r.change(pick(r, ["village", "snowfield", "hat", "fireplace"]), "fireplace", -1).picks == pick(r, ["village", "snowfield", "hat"]), "빼면 조합 전으로 돌아감")
	check(r.play(pick(r, ["castle", "crow", "snowfield", "butterfly"])).fired.keys() == ["까마귀가 지키는 성"], "지킴이 이별을 한 번 막음")
	check(r.points(pick(r, ["village", "snowfield", "rockinghorse", "sleigh"])) == r.points(pick(r, ["village", "sleigh", "snowfield", "rockinghorse"])), "공짜는 먼저 골라 두었어도 돌려받음")
	var wish := pick(r, ["village", "candlestick", "cake"])
	check(r.points(r.change(wish, "bed", 1).picks) == r.points(wish), "소원 다음 재료는 공짜")
	var kept: Dictionary = JSON.parse_string(JSON.stringify(wish, "", false))
	check(r.restore(kept).keys() == wish.keys(), "저장해도 고른 순서가 남음")
	r = Combos.new()
	playable("snow/", r, 60, seen)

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
	snowglobe()
	Card.sets = ["monet/", ""]
	check(Card.picture("layers", "keep").resource_path.begins_with("res://monet/"), "모네 세트를 씀")
	Card.sets = ["없는 세트/", ""]
	check(Card.picture("layers", "keep").resource_path.begins_with("res://layers/"), "세트에 없는 그림은 고흐 것을 씀")
	quit(1 if failed else 0)
