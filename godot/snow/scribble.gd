class_name Scribble extends Control
## 손가락으로 쓴 줄. 0~1 좌표로 들고 있어서 크기가 달라져도 그대로다

signal changed

@export var ink := Color("3d3a44")
@export var width := 0.007  # 한 변에 대한 굵기

@export var ruled := false  # 줄 친 편지지

var lines: Array = []  # [[x, y, x, y, ...], ...]


func begin(p: Vector2) -> void:
	lines.append([])
	extend(p)


func extend(p: Vector2) -> void:
	if lines:
		lines[-1].append_array([snappedf(p.x, 0.001), snappedf(p.y, 0.001)])
		queue_redraw()


func clear() -> void:
	lines = []
	queue_redraw()
	changed.emit()


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		if event.pressed:
			begin(event.position / size)
		else:
			changed.emit()
	elif event is InputEventMouseMotion and event.button_mask & MOUSE_BUTTON_MASK_LEFT:
		extend(event.position / size)


func _draw() -> void:
	var w := width * size.x
	if ruled:
		for i in range(1, 9):
			draw_line(Vector2(0, i / 9.0) * size, Vector2(1, i / 9.0) * size, Color(ink, 0.16), 1.5)
	for l in lines:
		var pts := PackedVector2Array()
		for i in range(0, l.size() - 1, 2):
			pts.append(Vector2(l[i], l[i + 1]) * size)
		if pts.size() > 1:
			draw_polyline(pts, ink, w, true)
		for p in [pts[0], pts[-1]]:
			draw_circle(p, w / 2, ink)
