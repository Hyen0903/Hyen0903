class_name Card extends PanelContainer
## 선택지 한 장. 누르면 changed를 보내고, 칠해진 겹 수는 show_state로 받는다.

signal changed(id: String, delta: int)

var choice: Dictionary
var coats: Array[TextureProgressBar] = []


func setup(c: Dictionary, rules: Rules, color: int) -> void:
	choice = c
	for i in c.get("max", 1):
		var coat := TextureProgressBar.new()
		coat.texture_progress = load("res://ui/coat-%d.webp" % ((color + i * 2) % 6 + 1))
		coat.nine_patch_stretch = true
		coat.step = 0.1
		coat.mouse_filter = MOUSE_FILTER_IGNORE
		add_child(coat)
		move_child(coat, i)
		coats.append(coat)
	var art := "res://art/%s.webp" % c.id
	for ext in ["webp", "png", "jpg"]:
		if ResourceLoader.exists("res://art/%s.%s" % [c.id, ext]):
			art = "res://art/%s.%s" % [c.id, ext]
	%Art.visible = ResourceLoader.exists(art)
	if %Art.visible:
		%Art.texture = load(art)
	%Title.text = c.title
	%Text.text = c.text
	var tags := []
	for p in c.get("cost", {}):
		tags.append("%s %s%d" % [p, "−" if c.cost[p] > 0 else "+", absi(c.cost[p])])
	%Tags.text = "  ".join(tags + c.get("req", []).map(rules.label))
	%Tags.visible = %Tags.text != ""
	%Hit.tooltip_text = c.title
	%Hit.pressed.connect(func(): changed.emit(c.id, -1 if coats.size() == 1 and coats[0].value > 0 else 1))
	%Minus.pressed.connect(func(): changed.emit(c.id, -1))


func show_state(count: int, locked: bool, animate: bool) -> void:
	for i in coats.size():
		var to := 100.0 if i < count else 0.0
		if animate and coats[i].value != to:
			create_tween().tween_property(coats[i], "value", to, 0.4).set_trans(Tween.TRANS_SINE)
		else:
			coats[i].value = to
	self_modulate = Color("c4c6d4") if locked else Color.WHITE
	%Art.modulate = Color(0.6, 0.6, 0.7) if locked else Color.WHITE
	%Minus.visible = coats.size() > 1 and count > 0
	%Minus.text = "− %d겹" % count
