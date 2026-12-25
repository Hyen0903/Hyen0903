class_name Piece extends Node2D
## 유리 안에 놓인 재료 하나. 원점은 발밑이고, 걸거나 띄우는 것은 가운데나 위다.
## spec = { pic, size, zone, name, on: [붙은 곳 id, 가로, 세로], over: [[그림, 크기, 가로, 세로]], fx: {연출: 인자들}, tint, tag }

const S := 720.0  # 유리 안쪽 그림판의 한 변
const FOOT := {"back": 0.5, "sky": 0.5, "air": 0.5, "wall": 0.5, "hang": 0.0, "ground": 0.0}  # 그림의 어디가 자리에 닿나. 나머지는 바닥(1)
const DEPTH := {"back": -100, "sky": 0, "far": 100, "ground": 215, "air": 320, "wall": 330, "hang": 340, "flat": 350, "floor": 400, "stand": 400, "table": 600}
const HAZE := {"sky": 0.15, "air": 0.18, "ground": 0.06, "wall": 0.12, "hang": 0.10, "floor": 0.10, "stand": 0.10, "flat": 0.06, "table": 0.05}  # 자리마다 공기에 묻히는 정도
const HUES := 7

var id := ""
var spec := {}
var spot := Vector2(0.5, 0.7)  # 놓인 자리, 0~1
var flip := false
var hue := 0  # 0은 원래 색
var host: Piece  # 붙어 있는 곳
var shakes := 0
var small := 1.0
var art := Sprite2D.new()
var shadow := Sprite2D.new()
var cast := Sprite2D.new()  # 바닥에 눕힌 그림자
var glow := Sprite2D.new()
var extra := Node2D.new()  # 얹은 그림, 빛살, 이름표
var beam := Polygon2D.new()
var t := randf() * 9.0
var push := Vector2.ZERO  # 건드렸을 때 잠깐 움직이는 만큼
var turn := 0.0
var swell := 1.0

static var soft: Texture2D  # 그림자와 불빛에 쓰는 둥근 번짐
static var moods := {}


static func pic(name: String) -> Texture2D:
	return load("res://snow/items/%s.webp" % name)


## 그림의 가로줄마다 평균색. [0]이 맨 위, [-1]이 맨 아래
static func mood(name: String) -> Array:
	if not moods.has(name):
		var img := pic(name).get_image()
		while mini(img.get_width(), img.get_height()) > 7:
			img.shrink_x2()
		moods[name] = range(img.get_height()).map(func(y):
			var sum := Color(0, 0, 0)
			for x in img.get_width():
				sum += img.get_pixel(x, y) / img.get_width()
			return sum)
	return moods[name]


func _init() -> void:
	if not soft:
		var g := Gradient.new()
		g.set_color(0, Color.WHITE)
		g.set_color(1, Color(1, 1, 1, 0))
		soft = GradientTexture2D.new()
		soft.gradient = g
		soft.fill = GradientTexture2D.FILL_RADIAL
		soft.fill_from = Vector2(0.5, 0.5)
		soft.fill_to = Vector2(0.5, 0.0)
	shadow.texture = soft
	shadow.modulate = Color(0.10, 0.10, 0.20, 0.5)
	cast.skew = -0.9
	art.material = ShaderMaterial.new()
	art.material.shader = preload("res://snow/piece.gdshader")
	glow.texture = soft
	glow.material = CanvasItemMaterial.new()
	glow.material.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	beam.material = glow.material
	beam.polygon = [Vector2.ZERO, Vector2(S, -70), Vector2(S, 70), Vector2.ZERO, Vector2(-S, 50), Vector2(-S, -50)]
	beam.polygons = [[0, 1, 2], [3, 4, 5]]
	beam.color = Color(1, 0.9, 0.6, 0.34)
	for n in [cast, shadow, art, extra, glow, beam]:
		add_child(n)


func setup(new_spec: Dictionary) -> void:
	spec = new_spec
	art.texture = pic(spec.pic)
	glow.modulate = Color(spec.fx["빛"][2] if spec.fx.has("빛") else "ffffff00")
	beam.visible = spec.fx.has("빛살")
	shadow.visible = spec.zone in ["stand", "floor", "table"] and not spec.on
	art.modulate = spec.tint * (Color.from_hsv((hue - 1) / float(HUES - 1), 0.45, 1.0) if hue else Color.WHITE)
	cast.visible = shadow.visible and spec.zone != "table"
	cast.texture = art.texture
	cast.modulate = Color(spec.mood.soil * 0.25, 0.34)
	var mat: ShaderMaterial = art.material
	for k in spec.mood:
		mat.set_shader_parameter(k, spec.mood[k])
	mat.set_shader_parameter("haze", HAZE.get(spec.zone, 0.0))
	mat.set_shader_parameter("root", 0.55 if shadow.visible else 0.0)
	mat.set_shader_parameter("wave", 2 if spec.fx.has("소용돌이") else 1 if spec.fx.has("일렁") else 0)
	var plain: ShaderMaterial = mat.duplicate()  # 얹은 그림은 땅에 안 닿는다
	plain.set_shader_parameter("root", 0.0)
	for n in extra.get_children():
		n.queue_free()
	var dim := art.texture.get_size()
	for o in spec.over + ([[spec.pic, 1.0, 1.35, 0.5]] if spec.fx.has("겹") else []):
		var s := Sprite2D.new()
		s.texture = pic(o[0])
		s.material = plain
		s.scale = Vector2.ONE * maxf(dim.x, dim.y) * o[1] / maxf(s.texture.get_width(), s.texture.get_height())
		s.position = (Vector2(o[2], o[3]) - Vector2(0.5, 0.5)) * dim
		if spec.fx.has("겹"):
			s.scale.x *= -1
			s.modulate.a = 0.75
		extra.add_child(s)
	if spec.tag:
		var l := Label.new()
		l.text = spec.tag
		l.add_theme_font_override("font", preload("res://ui/theme.tres").default_font)
		l.add_theme_font_size_override("font_size", int(maxf(dim.x, dim.y) * 0.13))
		l.add_theme_color_override("font_color", Color("f3ecd8"))
		l.add_theme_color_override("font_outline_color", Color("2c3133"))
		l.add_theme_constant_override("outline_size", int(maxf(dim.x, dim.y) * 0.03))
		l.position = dim * Vector2(-0.1, 0.38)
		extra.add_child(l)


## 보이는 크기. 바닥에 선 것은 앞으로 올수록 커진다
func box() -> Vector2:
	var side: float = spec.size * S
	if spec.on and host:
		var h := host.box()
		side = spec.size * maxf(h.x, h.y)
	elif spec.zone == "stand":
		side *= remap(spot.y, 0.70, 0.95, 0.62, 1.08) * small
	elif spec.zone in ["floor", "table"]:
		side *= small
	var tex := art.texture.get_size()
	return tex * side / maxf(tex.x, tex.y) * swell


func place() -> void:
	var fx: Dictionary = spec.fx
	var b := box()
	var at := spot
	var off := push
	var rot := turn
	var back := flip
	if fx.has("돌기"):  # 유리 안을 한 바퀴 돈다
		var a := t * TAU / 9.0 * (float(fx["돌기"][2]) if fx["돌기"].size() > 2 else 1.0)
		at = Vector2(0.5 + 0.33 * cos(a), clampf(spot.y, 0.66, 0.86) + 0.05 * sin(a))
		back = sin(a) < 0
	if fx.has("흔들"):
		rot += sin(t * 1.8) * 0.045
	if fx.has("뛰기"):
		off.y -= absf(sin(t * 3.0)) * 20
	if fx.has("날기"):
		off += Vector2(sin(t * 0.6) * 40, sin(t * 1.3) * 14 - (150 if spec.zone in ["stand", "floor", "flat", "table"] else 0))
	var foot: float = FOOT.get(spec.zone, 1.0)
	position = at * S
	if spec.on and host:  # 붙은 것은 붙은 곳을 따라다닌다
		foot = 0.5
		var h := host.box()
		position = host.position + host.art.position + (Vector2(spec.on[1], spec.on[2]) - Vector2(0.5, 0.5)) * h * Vector2(-1 if host.art.flip_h else 1, 1)
		z_index = host.z_index + 1
	else:
		z_index = DEPTH[spec.zone] + int(at.y * 150)
	if spec.zone == "far":  # 뒤에 선 것일수록 공기에 묻힌다
		art.material.set_shader_parameter("haze", remap(at.y, 0.67, 0.74, 0.42, 0.16))
	art.flip_h = back
	art.scale = b / art.texture.get_size()
	art.rotation = rot
	art.position = off + Vector2(0, b.y * (0.5 - foot)).rotated(rot)
	extra.position = art.position
	extra.rotation = rot
	extra.scale = art.scale
	extra.modulate = art.modulate if spec.fx.has("겹") else Color.WHITE
	shadow.scale = Vector2(b.x * 0.95, b.x * 0.2) / soft.get_size()
	shadow.position = Vector2(0, -b.x * 0.02)
	shadow.self_modulate.a = clampf(1.0 + off.y / 200.0, 0.2, 1.0)
	cast.flip_h = back
	cast.offset = Vector2(0, -art.texture.get_height() / 2.0)
	cast.scale = art.scale * Vector2(1, 0.30)
	cast.self_modulate.a = shadow.self_modulate.a
	glow.position = art.position
	glow.scale = Vector2.ONE * maxf(b.x, b.y) * 1.7 / soft.get_width()
	glow.self_modulate.a = 0.34 + 0.06 * sin(t * 5.0) + 0.04 * sin(t * 13.0)
	beam.position = art.position - Vector2(0, b.y * 0.42)
	beam.scale = Vector2(cos(t * 0.9), 1)


func _process(delta: float) -> void:
	t += delta
	if spec:
		place()


## p는 그림판 위의 점. 투명한 데는 안 눌린다
func hit(p: Vector2) -> bool:
	var q := art.global_transform.affine_inverse() * p
	return art.get_rect().has_point(q) and art.is_pixel_opaque(q)


## 유리를 흔들었을 때 저마다 하는 일
func shaken() -> void:
	shakes += 1
	var fx: Dictionary = spec.fx
	if fx.has("지나감"):
		var tw := create_tween()
		push.x = -S * 0.75
		tw.tween_property(self, "push:x", S * 0.75, 3.2)
		tw.tween_property(self, "push:x", 0.0, 0.0)
	if fx.has("숨기"):
		spot.x = fposmod(spot.x + randf_range(0.2, 0.5) - 0.18, 0.64) + 0.18
	if fx.has("한뼘"):
		create_tween().tween_property(self, "push:x", 40.0 * minf(shakes, 6), 0.8)
	if fx.has("줄기"):  # shortcut: 열매를 하나씩 지우지 않고 통째로 줄인다. 열매마다 따로 오린 그림이 생기면 바꾼다
		create_tween().tween_property(self, "swell", maxf(0.45, 1.0 - 0.09 * shakes), 0.6)
	if fx.has("다가옴"):
		create_tween().tween_property(self, "swell", minf(1.7, 1.0 + 0.12 * shakes), 0.8)


## 건드렸을 때의 반응. 소리는 Globe가 낸다
func react(tap: String) -> void:
	var a := tap.split(":")
	var tw := create_tween().set_trans(Tween.TRANS_SINE)
	match a[0]:
		"뛰기", "소리":
			tw.tween_property(self, "push:y", -34.0 if a[0] == "뛰기" else -8.0, 0.16)
			tw.tween_property(self, "push:y", 0.0, 0.3).set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)
		"날기":
			tw.tween_property(self, "push", Vector2(60, -90), 0.8)
			tw.tween_property(self, "push", Vector2.ZERO, 1.1)
		"돌기", "돌리기":
			tw.tween_property(self, "turn", TAU, 1.1)
			tw.tween_property(self, "turn", 0.0, 0.0)
		"뒤집기":
			flip = not flip
		"사라짐":
			tw.tween_property(self, "modulate:a", 0.06, 0.7)
			tw.tween_property(self, "modulate:a", 1.0, 0.9).set_delay(0.6)
		"빛":
			var was := glow.modulate
			glow.modulate = Color(a[1])
			tw.tween_property(glow, "modulate", was, 1.6).set_delay(0.5)
		_:
			for r in [0.10, -0.08, 0.05, 0.0]:
				tw.tween_property(self, "turn", r, 0.13)
