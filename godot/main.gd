extends Control
## 카드 고르기 화면. 왼쪽에서 줄을 고르고 오른쪽에서 카드를 고른다.

const LOOK := "user://look.txt"

@export var dir := ""  ## 게임 폴더. 비우면 덧칠된 세계, "fog/"는 안개 탓

var rules: Rules
var save: String  # 게임마다 따로 저장
var picks := {}
var current := 0
var cards: Array[Card] = []
var layers := {}  # id → 그림판에 얹는 겹
var yes: Callable  # 확인 창에서 누르면 할 일


func _ready() -> void:
	rules = Rules.new("res://%sscenario" % dir)
	save = "user://%spicks.json" % dir.replace("/", "_")
	if rules.errors:
		%RowTitle.text = "시나리오에 고칠 곳이 있습니다"
		%RowText.text = "\n".join(rules.errors)
		%Bar.hide()
		return
	if FileAccess.file_exists(save):
		picks = rules.restore(JSON.parse_string(FileAccess.get_file_as_string(save)))
	%Title.text = rules.game.get("title", "")
	%Say.text = ""
	for i in rules.rows.size():
		var tab := Button.new()
		tab.text = rules.rows[i].get("intro", rules.rows[i].title).get_slice("\n", 0)  # 첫 줄은 장 제목
		tab.alignment = HORIZONTAL_ALIGNMENT_LEFT
		tab.toggle_mode = true
		tab.pressed.connect(open_row.bind(i))
		%Tabs.add_child(tab)
	for id in rules.at:  # 시나리오 순서대로 쌓인다. z가 크면 더 앞
		var layer := TextureRect.new()
		layer.set_anchors_preset(PRESET_FULL_RECT)
		layer.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		layer.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
		layer.z_index = rules.at[id].z
		layer.mouse_filter = MOUSE_FILTER_IGNORE  # 아래 깔린 %Look이 눌리게
		layer.modulate.a = 0
		%Picture.add_child(layer)
		layers[id] = layer
	%Copy.pressed.connect(func():
		DisplayServer.clipboard_set(summary())
		%Say.text = "고른 결과를 복사했습니다")
	%Reset.pressed.connect(ask.bind("고른 것을 전부 지울까요?", "전부 지우기", func():
		apply({}, "처음부터 다시")
		open_row(0)))
	%Confirm.confirmed.connect(func(): yes.call())
	%Back.pressed.connect(close_ending)
	%Next.pressed.connect(func():
		close_ending()
		open_row(current + 1))
	%Look.pressed.connect(func(): change_look("" if Card.sets[0] else "monet/"))
	get_window().size_changed.connect(arrange)
	arrange()
	current = maxi(0, rules.rows.rfind_custom(func(r): return r.choices.any(func(c): return picks.has(c.id))))  # 하던 데서 이어서
	if dir:
		show_set([dir])
	else:
		change_look("monet/" if FileAccess.file_exists(LOOK) and FileAccess.get_file_as_string(LOOK) == "monet/" else "")


## 창이 세로로 길면(폰) 그림판을 위로 올리고 글씨를 키운다
func arrange() -> void:
	var tall := get_window().size.x < get_window().size.y
	get_window().content_scale_size = Vector2i(620, 720) if tall else Vector2i(1280, 720)
	%Split.vertical = tall
	%EndSplit.vertical = tall
	%EndFrame.size_flags_stretch_ratio = 0.5 if tall else 1.6
	%Picture.custom_minimum_size.y = 317 if tall else 191
	%Points.size_flags_horizontal = SIZE_EXPAND_FILL if tall else SIZE_FILL
	%TabScroll.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED if tall else ScrollContainer.SCROLL_MODE_AUTO
	for tab in %Tabs.get_children():
		tab.custom_minimum_size.x = 0 if tall else 330
	%Say.reparent(%Rows if tall else %Box)
	(%Say.get_parent() as Node).move_child(%Say, 0 if tall else 1)


## 고흐와 모네를 바꾼다. 고른 것은 그대로고 그림만 갈아 끼운다
func change_look(look: String) -> void:
	var file := FileAccess.open(LOOK, FileAccess.WRITE)
	if file:
		file.store_string(look)
	%Look.text = "고흐로 보기" if look else "모네로 보기"
	show_set([look, ""])


func show_set(sets: Array) -> void:
	Card.sets = sets
	%Ground.texture = Card.picture("ui", "ground")
	open_row(current)


func open_row(i: int) -> void:
	current = i
	var row := rules.rows[i]
	%RowTitle.text = row.title
	var limit := "원하는 만큼 고릅니다."
	if row.has("max"):
		limit = "하나만 고릅니다." if row.max == 1 else "%d개까지 고릅니다." % row.max
	%RowText.text = "%s %s" % [row.get("text", ""), limit]
	if row.has("intro"):
		%RowText.text = row.intro + "\n\n" + %RowText.text
	for card in cards:
		card.queue_free()
	cards.clear()
	for c in row.choices:
		var card: Card = preload("res://card.tscn").instantiate()
		%Cards.add_child(card)
		card.setup(c, rules, i)
		card.changed.connect(_on_changed)
		cards.append(card)
	%Scroll.scroll_vertical = 0
	refresh(false)
	show_ending()


## 결말 줄에서 고른 것이 있으면 그림을 크게 옮겨 보여준다
func show_ending() -> void:
	if not rules.rows[current].has("ending") or %End.visible:
		return
	for c in rules.rows[current].choices:
		if picks.has(c.id):
			%EndText.text = c.get("after", c.text)
			%Picture.reparent(%EndFrame)
			%End.show()
			%Next.visible = current + 1 < rules.rows.size()
			(%Next if %Next.visible else %Back).grab_focus()


func close_ending() -> void:
	%End.hide()
	%Picture.reparent(%Side)
	%Side.move_child(%Picture, 1)


func ask(text: String, ok: String, todo: Callable) -> void:
	yes = todo
	%Confirm.dialog_text = text
	%Confirm.ok_button_text = ok
	%Confirm.popup_centered()


func _on_changed(id: String, delta: int) -> void:
	var r := rules.change(picks, id, delta)
	if r.has("error"):
		%Say.text = r.error
	elif r.dropped.size() > 3:  # 앞 장을 바꾸면 뒤 장이 통째로 빠질 수 있다
		ask("뒤에서 고른 %d개가 같이 빠집니다. 바꿀까요?" % r.dropped.size(), "바꾸기", func():
			apply(r.picks, "%d개가 같이 빠짐" % r.dropped.size())
			show_ending())
	else:
		apply(r.picks, "같이 빠짐: " + ", ".join(r.dropped) if r.dropped else "")
		show_ending()


func apply(next: Dictionary, message: String) -> void:
	picks = next
	%Say.text = message
	var file := FileAccess.open(save, FileAccess.WRITE)
	if file:
		file.store_string(JSON.stringify(picks))
	else:
		%Say.text = "저장하지 못했습니다"
	refresh(true)


func refresh(animate: bool) -> void:
	var opened: Array[String] = []
	var chapter: int = rules.rows[current].chapter
	for i in rules.rows.size():
		var tab: Button = %Tabs.get_child(i)
		var row := rules.rows[i]
		var open: bool = rules.met(picks, row) and (row.chapter == chapter or row.has("intro"))
		if animate and open and not tab.visible:
			opened.append(tab.text)
		tab.visible = open
		tab.set_pressed_no_signal(i == current)
	if opened:
		%Say.text += "  새로 열림: " + ", ".join(opened)
	for card in cards:
		var n: int = picks.get(card.choice.id, 0)
		card.show_state(n, n == 0 and rules.change(picks, card.choice.id, 1).has("error"), animate)
		card.visible = n > 0 or not card.choice.has("secret") or rules.met(picks, card.choice)
	var place := ""  # 이 장에서 고른 배경
	for id in picks:
		if rules.at[id].row.chapter == chapter and rules.at[id].row.get("background", false):
			place = "/" + id
	for id in layers:
		var layer: TextureRect = layers[id]
		var c: Dictionary = rules.at[id]
		var to := 1.0 if picks.has(id) and (c.row.chapter == chapter or c.stay and c.row.chapter < chapter) else 0.0
		if to:  # 수백 장을 한꺼번에 올리지 않게, 고를 때 읽는다. 배경마다 따로 그린 그림이 먼저
			layer.texture = Card.picture("layers" + place, id)
			if not layer.texture:
				layer.texture = Card.picture("layers", id)
			if not layer.texture and c.row.get("background", false):
				layer.texture = Card.picture("art", id)
		if not animate:
			layer.modulate.a = to
		elif layer.modulate.a != to:
			create_tween().tween_property(layer, "modulate:a", to, 0.4)
	var left := rules.points(picks)
	%Points.text = "   ".join(left.keys().map(func(p): return "%s %d" % [p, left[p]]))


func summary() -> String:
	var out := ["[%s]" % rules.game.get("title", ""), %Points.text]
	for row in rules.rows:
		var got: Array = row.choices.filter(func(c): return picks.has(c.id))
		if got:
			out.append("\n■ " + row.title)
			for c in got:
				out.append("- " + c.title + (" ×%d" % picks[c.id] if picks[c.id] > 1 else ""))
	return "\n".join(out)
