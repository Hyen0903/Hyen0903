class_name Guide extends Control
## 처음 온 사람에게 화면을 하나씩 비춰 가며 알려준다. 아무 데나 누르면 다음으로 간다

signal done

var steps: Array = []  # [[비출 것, 글], ...]
var at := 0


func _ready() -> void:
	%GuideNext.pressed.connect(turn)
	%GuideSkip.pressed.connect(turn.bind(99))
	resized.connect(func(): if visible: _place())


func begin(list: Array) -> void:
	steps = list
	at = -1
	show()
	turn()


func turn(by := 1) -> void:
	at += by
	if at >= steps.size():
		hide()
		done.emit()
		return
	%GuideText.text = steps[at][1]
	%GuideNext.text = "다음 %d/%d" % [at + 1, steps.size()] if at < steps.size() - 1 else "시작하기"
	%GuideSkip.visible = at < steps.size() - 1
	%GuideNext.grab_focus()
	_place()


func _hole() -> Rect2:
	return steps[at][0].get_global_rect().grow(6).intersection(Rect2(Vector2.ZERO, size).grow(-2))


## 종이는 비춘 데를 안 가리는 쪽에 놓는다. 자리가 없으면 비춘 데의 아래쪽에 겹친다
func _place() -> void:
	queue_redraw()
	await get_tree().process_frame  # 글 높이가 나온 다음에 맞춘다
	if at >= steps.size():
		return
	var h := _hole()
	var p: Vector2 = %GuidePaper.get_combined_minimum_size()
	%GuidePaper.size = p
	var mid := h.get_center() - p / 2
	var room := Rect2(Vector2.ZERO, size).grow(-10)
	var spots := [Vector2(mid.x, h.end.y + 12), Vector2(mid.x, h.position.y - p.y - 12), Vector2(h.position.x - p.x - 12, mid.y), Vector2(h.end.x + 12, mid.y)]
	spots = spots.map(func(s): return s.clamp(room.position, room.end - p))
	var free := spots.filter(func(s): return not Rect2(s, p).intersects(h))
	%GuidePaper.position = free[0] if free else Vector2(mid.x, h.end.y - p.y - 12).clamp(room.position, room.end - p)


func _draw() -> void:
	if at < 0 or at >= steps.size():
		return
	var h := _hole()
	var dim := Color(0.04, 0.06, 0.08, 0.72)
	draw_rect(Rect2(0, 0, size.x, h.position.y), dim)
	draw_rect(Rect2(0, h.end.y, size.x, size.y - h.end.y), dim)
	draw_rect(Rect2(0, h.position.y, h.position.x, h.size.y), dim)
	draw_rect(Rect2(h.end.x, h.position.y, size.x - h.end.x, h.size.y), dim)
	draw_rect(h, Color("f1cb75"), false, 4.0)


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT and event.pressed:
		turn()
