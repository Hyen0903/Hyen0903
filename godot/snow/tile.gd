extends Button
## 재료 카드. 저마다 조금씩 삐뚤고, 고르면 테이프로 붙는다


func _ready() -> void:
	$Tape.draw.connect(func():
		if button_pressed:
			Scrap.tape($Tape, Vector2(size.x / 2, 9), _lean() * 4))
	resized.connect(func():
		$Box.pivot_offset = $Box.size / 2
		$Box.rotation = _lean())


func _lean() -> float:
	return (hash(%Name.text) % 100 / 100.0 - 0.5) * 9.0 / size.y


func _draw() -> void:
	draw_set_transform(size / 2 - (size / 2).rotated(_lean()), _lean())
	var cut := Scrap.paper(self, size, hash(%Name.text), Color("fff4cf") if button_pressed else Color("f3ecdc"))
	if button_pressed:
		draw_polyline(cut, Color("e0a53e"), 4.0, true)
	$Tape.queue_redraw()
