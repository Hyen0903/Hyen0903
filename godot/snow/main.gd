extends Control
## 스노볼 화면. 왼쪽(폰은 위)이 유리, 오른쪽(폰은 아래)이 재료 상자

const SAVE := "user://snow_picks.json"
const COLORS := {"흔들기": "4f86a0", "빛": "b07a12", "움직임": "4b7f52", "합체": "8a5a9e", "이별": "a8453a", "열쇠": "9a6a2c", "단서": "56607a", "지킴": "2f7f7a"}

## 상자마다 다른 책상과 단추 색. 순서는 game.cfg의 상자와 같다
const LOOKS := [
	{"page": "2b3638", "ink": "f1ead9", "dim": "c7ccc2", "gold": "f1cb75", "button": "344448"},
	{"page": "1c2c47", "ink": "f1ead9", "dim": "c3ccd9", "gold": "f1cb75", "button": "2f4a78"},
	{"page": "fbf8f1", "ink": "3a4252", "dim": "5d6675", "gold": "96601a", "button": "dbe3ea"},
	{"page": "3a2a22", "ink": "f4e9d8", "dim": "d9c8b4", "gold": "f3c06a", "button": "5d4231"},
	{"page": "0d1424", "ink": "e8ecf5", "dim": "aab6cf", "gold": "ffc65f", "button": "1e2e50"},
	{"page": "f4e7cb", "ink": "20345a", "dim": "4a5468", "gold": "b93429", "button": "20345a", "letters": "f4e7cb"}]

var rules := Combos.new()
var picks := {}
var fired := {}  # 지금 일어나 있는 조합
var found := {}  # 한 번이라도 본 조합. 처음부터 다시 해도 남는다
var read := []  # 편지를 읽은 장
var row := 0
var yes: Callable
var seam := RegEx.create_from_string("(?<=[\\x{AC00}-\\x{D7A3}])(?=[\\x{AC00}-\\x{D7A3}.,!?])")


func _ready() -> void:
	if rules.errors:
		%Title.text = "시나리오에 고칠 곳이 있습니다"
		%Say.text = "\n".join(rules.errors)
		%Tray.hide()
		return
	rules.luck = randi() % 1000
	var saved: Variant = JavaScriptBridge.eval("try{localStorage.getItem('snow_picks')}catch(e){null}") if OS.has_feature("web") else null
	if not saved is String and FileAccess.file_exists(SAVE):
		saved = FileAccess.get_file_as_string(SAVE)
	var data: Variant = JSON.parse_string(saved) if saved is String else null
	if data is Dictionary:
		restore(data)
	fired = rules.play(picks).fired
	%Title.text = rules.game.title
	%Globe.tapped.connect(_on_tapped)
	%Globe.changed.connect(save)
	%Shake.pressed.connect(%Globe.jolt)
	%Fall.pressed.connect(func():
		%Globe.kind = %Globe.kinds[(%Globe.kinds.find(%Globe.kind) + 1) % %Globe.kinds.size()]
		%Globe.jolt()
		refresh()
		save())
	%Fog.toggled.connect(func(on): use("김" if on else "", "유리에 손가락으로 써 보세요. 다시 누르면 끝납니다."))
	%Paint.toggled.connect(func(on): use("색칠" if on else "", "놓은 재료를 누르면 색이 바뀝니다."))
	%Reply.pressed.connect(open_reply)
	%Book.pressed.connect(open_book)
	%Days.pressed.connect(func(): open_sheet("[font_size=32]남은 엿새[/font_size]\n%s\n%s" % [rules.game.days, days("\n[color=#8a5a2c]%d일[/color]")]))
	%Box.pressed.connect(open_boxes)
	%Letter.pressed.connect(func(): open_letter(rules.rows[row].chapter))
	%Copy.pressed.connect(func():
		DisplayServer.clipboard_set(summary())
		say("고른 결과를 복사했습니다."))
	%Mute.toggled.connect(func(on):
		AudioServer.set_bus_mute(0, on)
		save())
	%Reset.pressed.connect(ask.bind("유리를 비우고 처음부터 할까요? 찾은 조합은 수첩에 남습니다.", func():
		read = []
		rules.luck = randi() % 1000
		%Globe.places = {}
		%Globe.fog.lines = []
		%Draw.lines = []
		apply({})
		row = 0
		open_boxes()))
	%Confirm.confirmed.connect(func(): yes.call())
	%Close.pressed.connect(func():
		%Sheet.hide()
		%Globe.fade(1.0)
		save())
	%Erase.pressed.connect(%Draw.clear)
	%Draw.changed.connect(save)
	%Again.pressed.connect(func():
		%Sheet.hide()
		%Globe.fade(1.0)
		open_row(rules.rows.size() - 1))
	for ch in rules.rows.filter(func(r): return r.has("intro")):
		var b := Button.new()
		b.text = ch.intro.get_slice("\n", 0)
		b.toggle_mode = true
		b.clip_text = true
		b.size_flags_horizontal = SIZE_EXPAND_FILL
		b.custom_minimum_size.y = 48
		b.pressed.connect(open_row.bind(rules.rows.find(ch)))
		%Chapters.add_child(b)
	for i in rules.boxes.size():
		var b := _tile(rules.boxes[i], "res://snow/ui/box-%d.webp" % (i + 1), choose.bind(i + 1))
		b.get_node("%Cost").text = "덤: " + rules.at[rules.boxes[i].gift].title
		b.get_node("%Name").add_theme_font_size_override("font_size", 27)
		b.get_node("%Text").text = whole(rules.boxes[i].text)
		b.get_node("%Text").show()
		b.get_node("%Thumb").custom_minimum_size.y = 172
		b.custom_minimum_size = Vector2(186, 352)
		%BoxList.add_child(b)
	%BoxText.text = whole(rules.game.boxes)
	get_window().size_changed.connect(arrange)
	arrange()
	row = maxi(0, rules.rows.rfind_custom(func(r): return r.choices.any(func(c): return picks.has(c.id))))
	dress()
	if rules.box:
		open_row(row)
	else:
		open_boxes()


func open_boxes() -> void:
	for i in %BoxList.get_child_count():
		%BoxList.get_child(i).set_pressed_no_signal(i + 1 == rules.box)
	%Boxes.show()


## 상자를 연다. 재료는 그대로 두고 화풍과 덤만 바뀐다
func choose(n: int) -> void:
	var was := rules.box
	rules.box = n
	var wrong := rules._problem(picks)
	if wrong:  # 덤으로 받은 재료값을 이제 와서 못 낸다
		rules.box = was
		say("%s: 지금 유리에 든 것과 안 맞습니다. %s" % [rules.boxes[n - 1].title, wrong])
	%Boxes.hide()
	dress()
	open_row(row)
	save()


func dress() -> void:
	var look: Dictionary = LOOKS[maxi(rules.box, 1) - 1]
	%Globe.dress(maxi(rules.box, 1))
	%Split.visible = rules.box > 0  # 상자를 고르기 전에는 뒤 화면을 그리지 않는다. 그만큼 빨리 켜진다
	%Ground.material.set_shader_parameter("page", Color(look.page))
	var worn := theme  # 벗어 놓고 고친다. 입은 채 고치면 색 하나마다 화면 전체를 다시 짠다
	theme = null
	worn.set_color("font_color", "Label", Color(look.ink))
	%RowText.add_theme_color_override("font_color", Color(look.dim))
	%Points.add_theme_color_override("font_color", Color(look.gold))
	for state in ["", "hover_"]:
		worn.set_color("font_color" if state == "" else "font_hover_color", "Button", Color(look.get("letters", look.ink)))
	worn.get_stylebox("normal", "Button").bg_color = Color(look.button)
	worn.get_stylebox("hover", "Button").bg_color = Color(look.button).lightened(0.12)
	theme = worn
	if rules.box:
		%Box.text = rules.boxes[rules.box - 1].title


## 남은 엿새를 글로. head는 날짜를 적는 틀
func days(head: String) -> String:
	var out := ""
	var plan := rules.days(picks)
	for i in 6:
		out += head % (26 + i) + "\n" + ("\n".join(plan[i].map(func(c): return "%s: %s" % [c.title, c.fate])) if plan[i] else "아직 아무도 안 맡았습니다.") + "\n"
	return out


func _day(c: Dictionary, p: Dictionary) -> String:
	var i := rules.days(p).find_custom(func(d): return d.has(c))
	return "\n%d일: %s" % [26 + i, c.fate] if i >= 0 else ""


## 저장본은 못 믿는다. 모양이 이상한 것은 버린다
func restore(data: Dictionary) -> void:
	if data.get("box") is float:
		rules.box = clampi(int(data.box), 0, rules.boxes.size())
	if data.get("luck") is float:
		rules.luck = int(data.luck)
	picks = rules.restore(data.get("picks"))
	if data.get("found") is Array:
		for n in data.found:
			if rules.combos.has(n):
				found[n] = true
	if data.get("read") is Array:
		read = data.read.filter(func(n): return n is float).map(func(n): return int(n))
	if data.get("places") is Dictionary:
		for id in data.places:
			if data.places[id] is Array and data.places[id].size() == 5:
				%Globe.places[id] = data.places[id]
	for pair in [["fog", %Globe.fog], ["reply", %Draw]]:
		if data.get(pair[0]) is Array:
			pair[1].lines = data[pair[0]].filter(func(l): return l is Array and l.size() > 1)
	if Snowfall.KINDS.has(data.get("fall")):
		%Globe.kind = data.fall
	%Mute.set_pressed_no_signal(data.get("mute") is bool and data.mute)
	AudioServer.set_bus_mute(0, %Mute.button_pressed)


func save() -> void:
	# 고른 순서가 곧 규칙이라 열쇠를 정렬하면 안 된다
	var text := JSON.stringify({"box": rules.box, "picks": picks, "places": %Globe.places, "found": found.keys(), "read": read, "luck": rules.luck,
		"fog": %Globe.fog.lines, "reply": %Draw.lines, "fall": %Globe.kind, "mute": %Mute.button_pressed}, "", false)
	if OS.has_feature("web"):  # 웹에서는 파일이 1~2초 뒤에야 적힌다. 그 전에 창을 닫아도 남게 바로 적어 둔다
		JavaScriptBridge.eval("try{localStorage.setItem('snow_picks',%s)}catch(e){}" % JSON.stringify(text))
	var file := FileAccess.open(SAVE, FileAccess.WRITE)
	if not file:
		say("저장하지 못했습니다.")
		return
	file.store_string(text)


## 창이 세로로 길면(폰) 유리를 위로 올린다
func arrange() -> void:
	var win := get_window()
	var tall := win.size.x < win.size.y
	%Ground.material.set_shader_parameter("ratio", float(win.size.x) / win.size.y)
	win.content_scale_size = Vector2i(620, 720) if tall else Vector2i(1280, 720)
	%Split.vertical = tall
	%Left.size_flags_stretch_ratio = 1.25 if tall else 0.92
	%Paper.custom_minimum_size.x = 520 if tall else 620
	%Paper.size_flags_horizontal = SIZE_SHRINK_CENTER if tall else SIZE_SHRINK_END  # 종이가 유리를 덜 가리는 쪽
	%Paper.size_flags_vertical = SIZE_SHRINK_END if tall else SIZE_SHRINK_CENTER


## 낱말 중간에서 줄이 끊기지 않게 글자 사이에 붙임표(보이지 않는 글자)를 넣는다
func whole(text: String) -> String:
	return seam.sub(text, "\u2060", true)


func say(text: String) -> void:
	%Say.text = whole(text)


func use(tool: String, hint: String) -> void:
	%Globe.tool = tool
	%Globe.breathe()
	%Fog.set_pressed_no_signal(tool == "김")
	%Paint.set_pressed_no_signal(tool == "색칠")
	if tool:
		say(hint)
	save()


func ask(text: String, todo: Callable) -> void:
	yes = todo
	%Confirm.dialog_text = text
	%Confirm.popup_centered()


func open_row(i: int) -> void:
	var r := rules.rows[i]
	if not rules.met(picks, r):
		say("%s 들어갈 집이 있어야 합니다. %s" % [r.intro.get_slice("\n", 0), rules.label(r.req[0])])
		refresh()
		return
	row = i
	%RowText.text = whole(r.get("text", "") + (" 하나만 고릅니다." if r.get("max", 0) == 1 else ""))
	for c in %Rows.get_children():
		c.queue_free()
	for j in rules.rows.size():
		if rules.rows[j].chapter == r.chapter:
			var b := Button.new()
			b.text = rules.rows[j].title
			b.toggle_mode = true
			b.button_pressed = j == i
			b.custom_minimum_size.y = 44
			b.add_theme_font_size_override("font_size", 21)
			b.pressed.connect(open_row.bind(j))
			%Rows.add_child(b)
	for t in %Tiles.get_children():
		t.queue_free()
		%Tiles.remove_child(t)
	for c in r.choices:
		%Tiles.add_child(_tile(c, "res://snow/thumbs/%s.webp" % c.id, toggle.bind(c.id)))
	%Scroll.scroll_vertical = 0
	refresh()
	if r.chapter not in read:
		read.append(r.chapter)
		open_letter(r.chapter)
		save()


func _tile(c: Dictionary, thumb: String, todo: Callable) -> Button:
	var b: Button = preload("res://snow/tile.tscn").instantiate()
	b.set_meta("c", c)
	b.tooltip_text = c.text
	b.get_node("%Name").text = c.title
	if ResourceLoader.exists(thumb):
		b.get_node("%Thumb").texture = load(thumb)
		if c.title.length() > 7:  # 긴 이름도 한 줄에
			b.get_node("%Name").add_theme_font_size_override("font_size", 17)
	else:  # 그림 없는 선택지는 글로 보여준다
		b.get_node("%Thumb").hide()
		b.get_node("%Name").add_theme_font_size_override("font_size", 26)
		b.get_node("%Text").text = whole(c.text)
		b.get_node("%Text").show()
		b.custom_minimum_size = Vector2(250, 126)
	b.pressed.connect(todo)
	return b


func toggle(id: String) -> void:
	var r := rules.change(picks, id, -1 if picks.has(id) else 1)
	if r.has("error"):
		say("%s: %s" % [rules.at[id].title, r.error])
		refresh()
	elif r.dropped.size() > 3:
		refresh()
		ask("딸린 %d개가 같이 빠집니다. 뺄까요?" % r.dropped.size(), apply.bind(r.picks, "%d개가 같이 빠졌습니다." % r.dropped.size()))
	else:
		var c: Dictionary = rules.at[id]
		var on: bool = r.picks.has(id)
		apply(r.picks, "같이 빠짐: " + ", ".join(r.dropped) if r.dropped else c.text + _day(c, r.picks) if on else c.title + ": 도로 상자에 넣었습니다.")
		if on and c.row.has("ending"):
			open_ending(c)


func apply(next: Dictionary, message := "") -> void:
	var before := fired
	var gifts: Dictionary = rules.play(picks).free
	picks = next
	var now := rules.play(picks)
	fired = now.fired
	say(message)
	var fresh: Array = fired.keys().filter(func(n): return not before.has(n))
	for n in fresh:
		toast(fired[n], now.free.keys().filter(func(id): return not gifts.has(id)))
		found[n] = true
	refresh()
	if fresh:
		%Globe.play("딩")
		var falls: Array = fired[fresh[-1]].acts.filter(func(a): return a[0] == "내림")
		if falls:
			%Globe.kind = falls[0][1]
			refresh()
		peek(fired[fresh[-1]])
		%Globe.shake(0.7)
	else:
		%Globe.snow.stir(0.15)
	save()


## 조합은 장을 넘나든다. 다른 장에서 일어났으면 잠깐 그쪽을 비춰 준다
func peek(c: Dictionary) -> void:
	var here: int = rules.rows[row].chapter
	for n in c.needs:
		if rules.id_of.has(n) and rules.at[rules.id_of[n]].row.chapter == here and n not in c.gone:
			return
	for n in c.needs:
		if rules.id_of.has(n) and n not in c.gone:
			%Globe.show_state(rules, picks, fired, rules.at[rules.id_of[n]].row.chapter)
			var shown := picks
			await get_tree().create_timer(3.2).timeout
			if shown == picks:
				refresh()
			return


func toast(c: Dictionary, gifts: Array) -> void:
	var t: PanelContainer = preload("res://snow/toast.tscn").instantiate()
	%Toasts.add_child(t)
	if %Toasts.get_child_count() > 2:  # 유리를 다 가리지 않게
		var old := %Toasts.get_child(0)
		%Toasts.remove_child(old)
		old.queue_free()
	t.get_node("%Kind").text = c.kind
	t.get_node("%Kind").add_theme_color_override("font_color", Color(COLORS[c.kind]))
	t.get_node("%Name").text = c.name
	var gain := []
	for i in 2:
		if c.gain[i]:
			gain.append("%s %+d" % [["공간", "동심"][i], c.gain[i]])
	for id in gifts:
		gain.append("공짜: " + rules.at[id].title)
	t.get_node("%Gain").text = "  ".join(gain)
	t.get_node("%Text").text = whole(c.say)
	t.modulate.a = 0
	var tw := t.create_tween()
	tw.tween_property(t, "modulate:a", 1.0, 0.25)
	tw.tween_property(t, "modulate:a", 0.0, 0.6).set_delay(5.0)
	tw.tween_callback(t.queue_free)


func refresh() -> void:
	var ch: int = rules.rows[row].chapter
	var left := rules.points(picks)
	%Points.text = "   ".join(left.keys().map(func(p): return "%s %d" % [p, left[p]]))
	%Globe.snow.amount = clampf(left.values()[0] / float(rules.game.points.values()[0]), 0.0, 1.0)
	%Globe.show_state(rules, picks, fired, ch)
	for i in %Chapters.get_child_count():
		%Chapters.get_child(i).set_pressed_no_signal(i + 1 == ch)
	%Fall.visible = %Globe.kinds.size() > 1
	%Fall.text = "내리는 것: " + %Globe.kind
	%Fog.visible = %Globe.globals.has("김")
	%Paint.visible = %Globe.globals.has("색칠")
	%Reply.visible = %Globe.globals.has("답장")
	if %Globe.tool and not %Globe.globals.has(%Globe.tool):
		use("", "")
	%Book.text = "조합 수첩 %d/%d" % [found.size(), rules.combos.size()]
	var free: Dictionary = rules.play(picks).free
	var gone := {}
	for c in fired.values():
		for n in c.gone:
			gone[n] = c.name
	for b in %Tiles.get_children():
		var c: Dictionary = b.get_meta("c")
		var on := picks.has(c.id)
		var way := {} if on else rules.change(picks, c.id, 1)
		b.set_pressed_no_signal(on)
		b.visible = on or not c.has("secret") or rules.met(picks, c)
		b.modulate.a = 0.45 if way.has("error") else 1.0
		var tag := []
		var cost: Dictionary = c.get("cost", {})
		for p in cost:
			if cost[p] < 0 or not free.has(c.id):
				tag.append("%s %s%d" % ["동심" if p == "동심" else "공간", "+" if cost[p] < 0 else "-", absi(cost[p])])
		if free.has(c.id):
			tag.push_front("공짜")
		if gone.has(c.title):
			tag = ["> " + gone[c.title]]
		b.get_node("%Cost").text = "  ".join(tag)
		b.get_node("%Mark").visible = way.has("picks") and rules.play(way.picks).fired.keys().any(func(n): return not fired.has(n))


func _on_tapped(id: String) -> void:
	var c: Dictionary = rules.at[id]
	var tap: String = c.get("tap", "흔들")
	%Globe.pieces[id].react(tap)
	if tap.begins_with("소리:"):
		%Globe.play(tap.substr(3))
	say("%s. %s" % [c.title, c.text])


# 종이 한 장: 편지, 수첩, 결말, 답장이 같이 쓴다

func open_sheet(text: String, writing := false, ending := false) -> void:
	%SheetText.text = whole(text)
	%SheetText.custom_minimum_size.x = %Paper.custom_minimum_size.x - 32
	%Draw.visible = writing
	%Erase.visible = writing
	%Again.visible = ending
	%Sheet.color.a = 0.25 if ending else 0.72
	%Sheet.show()
	%SheetScroll.scroll_vertical = 0
	await get_tree().process_frame  # 글 높이가 나온 다음에 맞춘다
	var side: float = minf(%Paper.custom_minimum_size.x - 32, size.y - 330) if writing else 0.0
	%Draw.custom_minimum_size = Vector2(side, side)
	%SheetScroll.custom_minimum_size.y = minf(%SheetText.get_content_height() + 8, size.y - 190 - side)
	%Close.grab_focus()


func open_letter(ch: int) -> void:
	var intro: String = rules.rows[rules.rows.find_custom(func(r): return r.chapter == ch)].intro
	var text := "[font_size=32]%s[/font_size]%s" % [intro.get_slice("\n", 0), intro.substr(intro.find("\n"))]
	var clues: Array = fired.values().filter(func(c): return c.kind == "단서")
	if ch == 3 and clues:
		text += "\n\n봉투 뒤에는 본 것이 적혀 있습니다.\n" + "\n".join(clues.map(func(c): return "- %s: %s" % [c.name, c.say]))
	open_sheet(text)


func open_reply() -> void:
	open_sheet("[font_size=32]답장[/font_size]\n손가락으로 씁니다. 받는 사람 주소는 안 적어도 됩니다.", true)


func open_ending(c: Dictionary) -> void:
	open_sheet("[font_size=32]%s[/font_size]\n\n%s\n\n[font_size=26]남은 엿새[/font_size]%s\n[color=#7a6a50]%s, 재료 %d개, 조합 %d개, %s[/color]" % [c.title, c.after, days("\n[color=#8a5a2c]%d일[/color]"), %Box.text, picks.size() - 1, fired.size(), %Points.text], false, true)
	%Globe.jolt()
	%Globe.fade(c.get("fade", 1.0))


func open_book() -> void:
	var text := "[font_size=32]조합 수첩[/font_size]\n재료를 같이 놓으면 일이 생깁니다. 별이 붙은 재료를 고르면 지금 바로 생깁니다.\n"
	var part := ""
	for c in rules.combos.values():
		if c.part != part:
			part = c.part
			text += "\n[font_size=26][color=#8a5a2c]%s[/color][/font_size]\n" % part
		if found.has(c.name):
			text += "[color=#%s]%s[/color]  %s\n    %s\n" % [COLORS[c.kind], c.name, " + ".join(c.needs), c.say]
		elif part != "비밀":  # 놓아 둔 재료가 있으면 그것까지는 알려준다
			text += "[color=#9a9484]%s + ?[/color]\n" % " + ".join(c.needs.map(func(n): return n if fired.has(n) or picks.has(rules.id_of.get(n, "")) else "?").filter(func(n): return n != "?") if c.needs.any(func(n): return picks.has(rules.id_of.get(n, ""))) else ["?"])
		else:
			text += "[color=#9a9484]?[/color]\n"
	open_sheet(text)


func summary() -> String:
	var out := ["[%s] %s" % [rules.game.title, %Box.text], %Points.text]
	for r in rules.rows:
		var got: Array = r.choices.filter(func(c): return picks.has(c.id))
		if got:
			out.append("\n[%s]\n%s" % [r.title, ", ".join(got.map(func(c): return c.title))])
	if fired:
		out.append("\n[조합 %d개]\n%s" % [fired.size(), ", ".join(fired.keys())])
	out.append(days("\n[%d일]"))
	return "\n".join(out)
