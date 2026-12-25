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
var panes := Node2D.new()  # 밤 상자에서 불 켜진 창문
var beam := Polygon2D.new()
var t := randf() * 9.0
var push := Vector2.ZERO  # 건드렸을 때 잠깐 움직이는 만큼
var turn := 0.0
var swell := 1.0

var last := []  # 지난번에 놓은 모습
var lively := false  # 가만히 두어도 움직이는 연출이 있다

static var stirred := true  # 유리 안에 다시 그릴 것이 생겼다
static var soft: Texture2D  # 그림자와 불빛에 쓰는 둥근 번짐
static var lamps: Texture2D  # 유리 안의 불빛만 모은 그림. Globe가 그린다
static var dusk := false  # 창문에 불을 켤 만큼 어둡다
static var moods := {}
static var mids := {}  # 그림의 평균 밝기
static var look := 1:  # 상자마다 다른 화풍. piece.gdshader에 이름이 있다
	set(v):
		look = v
		RenderingServer.global_shader_parameter_set("look", v)


static func pic(name: String) -> Texture2D:
	return load("res://snow/items/%s.webp" % name)


static func skin(role: int, name: String) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = preload("res://snow/piece.gdshader")
	m.set_shader_parameter("lamps", lamps)
	dress(m, role, name)
	return m


static func dress(m: ShaderMaterial, role: int, name: String) -> void:
	mood(name)
	m.set_shader_parameter("role", role)
	m.set_shader_parameter("mid", mids[name])


## 그림의 가로줄마다 평균색. [0]이 맨 위, [-1]이 맨 아래. 투명한 데는 치지 않는다
static func mood(name: String) -> Array:
	if not moods.has(name):
		var img := pic(name).get_image()
		img.clear_mipmaps()
		img.premultiply_alpha()
		while mini(img.get_width(), img.get_height()) > 7:
			img.shrink_x2()
		moods[name] = range(img.get_height()).map(func(y):
			var sum := Color(0, 0, 0, 0.001)
			for x in img.get_width():
				sum += img.get_pixel(x, y)
			return sum)
		var all: Color = moods[name].reduce(func(a, b): return a + b)
		mids[name] = all.get_luminance() / all.a
		moods[name] = moods[name].map(func(c): return Color(c / c.a, 1.0))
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
	art.material = skin(3, "empty1")
	glow.texture = soft
	glow.material = CanvasItemMaterial.new()
	glow.material.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	beam.material = glow.material
	beam.polygon = [Vector2.ZERO, Vector2(S, -70), Vector2(S, 70), Vector2.ZERO, Vector2(-S, 50), Vector2(-S, -50)]
	beam.polygons = [[0, 1, 2], [3, 4, 5]]
	beam.color = Color(1, 0.9, 0.6, 0.34)
	for n in [cast, shadow, art, panes, extra, glow, beam]:
		add_child(n)


func setup(new_spec: Dictionary) -> void:
	spec = new_spec
	last = []
	lively = ["돌기", "흔들", "뛰기", "날기", "일렁", "소용돌이", "빛", "빛살"].any(func(k): return spec.fx.has(k))
	art.texture = pic(spec.pic)
	glow.modulate = Color(spec.fx["빛"][2] if spec.fx.has("빛") else "ffffff00") * Color(1, 1, 1, 0.45 if look in [3, 6] else 1.0)
	beam.visible = spec.fx.has("빛살")
	var standing: bool = spec.zone in ["stand", "floor", "table"] and not spec.on
	shadow.visible = standing and look not in [2, 6]  # 종이는 셰이더가 제 그림자를 그린다
	shadow.modulate.a = 0.22 if look == 3 else 0.5
	art.modulate = spec.tint * (Color.from_hsv((hue - 1) / float(HUES - 1), 0.45, 1.0) if hue else Color.WHITE)
	cast.visible = standing and spec.zone != "table" and look not in [2, 3, 6]
	cast.texture = art.texture
	cast.modulate = Color(spec.mood.soil * 0.25, 0.34)
	var mat: ShaderMaterial = art.material
	dress(mat, {"back": 0, "far": 1, "ground": 2}.get(spec.zone, 3), spec.pic)
	mat.set_shader_parameter("indoor", spec.chapter == 2)
	mat.set_shader_parameter("snowy", spec.chapter == 1 and (spec.zone == "far" or standing))
	for i in spec.tones.size():
		mat.set_shader_parameter(["deep", "pale"][i], Color(spec.tones[i]))
	for k in spec.mood:
		mat.set_shader_parameter(k, spec.mood[k])
	mat.set_shader_parameter("haze", HAZE.get(spec.zone, 0.0))
	mat.set_shader_parameter("root", 0.55 if standing else 0.0)
	mat.set_shader_parameter("wave", 2 if spec.fx.has("소용돌이") else 1 if spec.fx.has("일렁") else 0)
	for n in extra.get_children() + panes.get_children():
		n.queue_free()
	var dim := art.texture.get_size()
	for o in spec.over + ([[spec.pic, 1.0, 1.35, 0.5]] if spec.fx.has("겹") else []):
		var s := Sprite2D.new()
		s.texture = pic(o[0])
		s.scale = Vector2.ONE * maxf(dim.x, dim.y) * o[1] / maxf(s.texture.get_width(), s.texture.get_height())
		s.position = (Vector2(o[2], o[3]) - Vector2(0.5, 0.5)) * dim
		if spec.fx.has("겹"):
			s.scale.x *= -1
			s.modulate.a = 0.75
		s.material = mat.duplicate()
		dress(s.material, 3, o[0])
		s.material.set_shader_parameter("root", 0.0)  # 얹은 그림은 땅에 안 닿는다
		s.material.set_shader_parameter("px", Vector2.ONE / (s.scale * box() / dim))
		extra.add_child(s)
	if (look == 5 or dusk) and spec.pic == id:
		for i in range(0, spec.lit.size(), 2):
			var pane := Polygon2D.new()
			var w := dim.x * 0.0085
			pane.polygon = [Vector2(-w, -w * 1.5), Vector2(w, -w * 1.5), Vector2(w, w * 1.5), Vector2(-w, w * 1.5)]
			pane.color = Color("ffc65f")
			pane.position = (Vector2(spec.lit[i], spec.lit[i + 1]) - Vector2(0.5, 0.5)) * dim
			var halo := Sprite2D.new()
			halo.texture = soft
			halo.material = glow.material
			halo.modulate = Color(1.0, 0.62, 0.22, 0.42)
			halo.scale = Vector2.ONE * w * 16 / soft.get_width()
			halo.position = pane.position
			panes.add_child(halo)
			panes.add_child(pane)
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
	art.material.set_shader_parameter("px", Vector2(-1 if back else 1, 1) / art.scale)
	panes.transform = art.transform
	panes.scale.x *= -1 if back else 1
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


var flame: bool:  # 불꽃은 일렁이고 달이나 전등은 가만히 있다
	get:
		return spec.glow and Color(spec.glow[0]).r - Color(spec.glow[0]).b > 0.35


## 이 재료가 내는 빛들. [자리, 반지름, 색], 자리와 반지름은 유리 지름에 대한 비율
func lights() -> Array:
	var out := []
	var at := func(p: Vector2): return (position + art.transform * ((p - Vector2(0.5, 0.5)) * art.texture.get_size() * Vector2(-1 if art.flip_h else 1, 1))) / S
	var flicker := (0.9 + 0.1 * sin(t * 5.0) * sin(t * 1.7) if flame else 1.0) * modulate.a
	if spec.glow:
		var g: Array = spec.glow
		out.append([at.call(Vector2(g[1], g[2]) if spec.pic == id else Vector2(0.5, 0.7)), g[3], Color(g[0]) * flicker])
	if spec.fx.has("빛"):
		out.append([at.call(Vector2(0.5, 0.5)), 0.4, Color(spec.fx["빛"][2]) * flicker])
	for p in panes.get_children():
		if p is Polygon2D and not p.is_queued_for_deletion():
			out.append([at.call(p.position / art.texture.get_size() + Vector2(0.5, 0.5)), 0.09, p.color * 0.5 * modulate.a])
	return out


## 가장 센 빛을 등지고 그림자를 떨군다. 빛이 없으면 화풍마다 정해 둔 쪽에서 온다
func face(all: Array) -> void:
	var b := box()
	var body := (position + Vector2(0, -b.y * 0.4 if cast.visible else 0.0)) / S
	var best := 0.12
	var away := Vector2.ZERO
	for l in all:
		var d: Vector2 = body - l[0]
		var k: float = l[2].get_luminance() * (1.0 - d.length() / l[1])
		if k > best and d.length() > 0.04:  # 제 빛은 치지 않는다
			best = k
			away = d.normalized()
			var rise := maxf(spot.y - l[0].y, 0.08)
			cast.skew = atan2(clampf(d.x / rise * 0.5, -0.9, 0.9), 0.2)
			cast.scale.y = art.scale.y * Vector2(clampf(d.x / rise * 0.5, -0.9, 0.9), 0.2).length()
	if not away:
		cast.skew = -0.9
		cast.scale.y = art.scale.y * 0.30
	for n in [art] + extra.get_children().filter(func(e): return e is Sprite2D):
		n.material.set_shader_parameter("away", away)


func _process(delta: float) -> void:
	t += delta
	if not spec:
		return
	var now := [spot, push, turn, swell, small, flip, modulate, glow.modulate, host.last if host else null]
	if now != last or lively or host and host.lively:
		last = now
		stirred = true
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
