class_name Card extends PanelContainer
## 선택지 한 장. 누르면 changed를 보내고, 칠해진 겹 수는 show_state로 받는다.

signal changed(id: String, delta: int)

var choice: Dictionary
var coats: Array[TextureProgressBar] = []


static var look := ""  # 그림 세트의 폴더. ""는 고흐, "monet/"는 모네


## dir 폴더에서 id와 이름이 같은 그림. 지금 세트에 없으면 고흐 것, 그것도 없으면 null
static func picture(dir: String, id: String) -> Texture2D:
	for base in [look, ""]:
		for ext in ["webp", "png", "jpg"]:
			var path := "res://%s%s/%s.%s" % [base, dir, id, ext]
			if ResourceLoader.exists(path):
				return load(path)
	return null


func setup(c: Dictionary, rules: Rules, color: int) -> void:
	choice = c
	for i in c.get("max", 1):
		var coat := TextureProgressBar.new()
		coat.texture_progress = picture("ui", "coat-%d" % ((color + i * 2) % 6 + 1))
		coat.nine_patch_stretch = true
		coat.step = 0.1
		coat.mouse_filter = MOUSE_FILTER_IGNORE
		add_child(coat)
		move_child(coat, i)
		coats.append(coat)
	%Art.texture = picture("art", c.id)
	%Art.visible = %Art.texture != null
	%Title.text = c.title
	%Text.text = c.text
	var tags := []
	for p in c.get("cost", {}):
		tags.append("%s %s%d" % [p, "-" if c.cost[p] > 0 else "+", absi(c.cost[p])])
	%Tags.text = "  ".join(tags + ([] if c.has("secret") else c.get("req", []).map(rules.label)))  # 숨은 카드의 조건은 스포일러
	%Tags.visible = %Tags.text != ""
	%Hit.tooltip_text = c.title
	%Hit.pressed.connect(func(): changed.emit(c.id, -1 if coats.size() == 1 and coats[0].value > 0 else 1))
	%Minus.pressed.connect(func(): changed.emit(c.id, -1))


func show_state(count: int, locked: bool, animate: bool) -> void:
	# 고르면 결과 글로 바뀐다. 결말은 따로 큰 화면에 나온다
	%Text.text = choice.after if count and choice.has("after") and not choice.row.has("ending") else choice.text
	for i in coats.size():
		var to := 100.0 if i < count else 0.0
		if animate and coats[i].value != to:
			create_tween().tween_property(coats[i], "value", to, 0.4).set_trans(Tween.TRANS_SINE)
		else:
			coats[i].value = to
	self_modulate = Color("c1c4c6") if locked else Color.WHITE
	%Art.modulate = Color(0.6, 0.6, 0.7) if locked else Color.WHITE
	%Minus.visible = coats.size() > 1 and count > 0
	%Minus.text = "- %d겹" % count
