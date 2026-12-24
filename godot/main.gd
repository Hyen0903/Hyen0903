extends Control
## 카드 고르기 화면. 왼쪽에서 줄을 고르고 오른쪽에서 카드를 고른다.

const SAVE := "user://picks.json"

var rules := Rules.new()
var picks := {}
var current := 0
var cards: Array[Card] = []


func _ready() -> void:
	if rules.errors:
		%RowTitle.text = "시나리오에 고칠 곳이 있습니다"
		%RowText.text = "\n".join(rules.errors)
		%Bar.hide()
		return
	if FileAccess.file_exists(SAVE):
		picks = rules.restore(JSON.parse_string(FileAccess.get_file_as_string(SAVE)))
	%Title.text = rules.game.get("title", "")
	%Say.text = ""
	for i in rules.rows.size():
		var tab := Button.new()
		tab.text = rules.rows[i].title
		tab.alignment = HORIZONTAL_ALIGNMENT_LEFT
		tab.toggle_mode = true
		tab.pressed.connect(open_row.bind(i))
		%Tabs.add_child(tab)
	%Copy.pressed.connect(func():
		DisplayServer.clipboard_set(summary())
		%Say.text = "고른 결과를 복사했습니다")
	%Reset.pressed.connect(%Confirm.popup_centered)
	%Confirm.confirmed.connect(func(): apply({}, "처음부터 다시"))
	open_row(0)


func open_row(i: int) -> void:
	current = i
	var row := rules.rows[i]
	%RowTitle.text = row.title
	var limit := "원하는 만큼 고릅니다."
	if row.has("max"):
		limit = "하나만 고릅니다." if row.max == 1 else "%d개까지 고릅니다." % row.max
	%RowText.text = "%s %s" % [row.get("text", ""), limit]
	if i == 0 and rules.game.has("intro"):
		%RowText.text = rules.game.intro + "\n\n" + %RowText.text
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


func _on_changed(id: String, delta: int) -> void:
	var r := rules.change(picks, id, delta)
	if r.has("error"):
		%Say.text = r.error
	else:
		apply(r.picks, "같이 빠짐: " + ", ".join(r.dropped) if r.dropped else "")


func apply(next: Dictionary, message: String) -> void:
	picks = next
	%Say.text = message
	var file := FileAccess.open(SAVE, FileAccess.WRITE)
	if file:
		file.store_string(JSON.stringify(picks))
	else:
		%Say.text = "저장하지 못했습니다"
	refresh(true)


func refresh(animate: bool) -> void:
	for i in rules.rows.size():
		var tab: Button = %Tabs.get_child(i)
		tab.visible = rules.met(picks, rules.rows[i])
		tab.set_pressed_no_signal(i == current)
	for card in cards:
		var n: int = picks.get(card.choice.id, 0)
		card.show_state(n, n == 0 and rules.change(picks, card.choice.id, 1).has("error"), animate)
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
