class_name Scrap extends PanelContainer
## 가위로 오려 테이프로 붙인 종이. 아이가 오린 것처럼 귀가 조금씩 어긋난다

@export var tapes := 1


func _init() -> void:
	theme_type_variation = &"Scrap"
	resized.connect(queue_redraw)


## 오린 종이를 그리고 그 둘레를 돌려준다. salt가 같으면 늘 같은 모양이다
static func paper(on: CanvasItem, size: Vector2, salt: int, color := Color("f3ecdc"), jag := 6.0) -> PackedVector2Array:
	var rng := RandomNumberGenerator.new()
	rng.seed = salt
	var cut := PackedVector2Array()
	for p in [Vector2(0, 0), Vector2(0.45, 0), Vector2(1, 0), Vector2(1, 0.55), Vector2(1, 1), Vector2(0.55, 1), Vector2(0, 1), Vector2(0, 0.45)]:
		cut.append(p * size + Vector2(rng.randf_range(0, jag) * (1 - 2 * p.x), rng.randf_range(0, jag) * (1 - 2 * p.y)))
	var shade := cut.duplicate()
	for i in shade.size():
		shade[i] += Vector2(2, 4)
	on.draw_colored_polygon(shade, Color(0, 0, 0, 0.22))
	on.draw_colored_polygon(cut, color)
	cut.append(cut[0])
	return cut


static func tape(on: CanvasItem, at: Vector2, lean: float) -> void:
	on.draw_set_transform(at, lean)
	on.draw_colored_polygon([Vector2(-29, -8), Vector2(29, -9), Vector2(26, -3), Vector2(30, 2), Vector2(27, 9), Vector2(-28, 8), Vector2(-25, 2), Vector2(-30, -2)], Color(0.94, 0.80, 0.45, 0.82))
	on.draw_set_transform(Vector2.ZERO)


func _draw() -> void:
	paper(self, size, hash(name))
	for i in tapes:
		tape(self, Vector2(size.x * (0.5 if tapes == 1 else 0.12 + 0.76 * i), 2), -0.12 + 0.2 * i)
