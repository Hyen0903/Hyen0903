class_name Piece extends Node2D
## 유리 안에 놓인 재료 하나. 원점은 발밑이고, 걸거나 띄우는 것은 가운데나 위다.
## spec = { pic, size, zone, name, on: [붙은 곳 id, 가로, 세로], over: [[그림, 크기, 가로, 세로]], fx: {연출: 인자들}, tint, tag }

const S := 720.0  # 유리 안쪽 그림판의 한 변
const FOOT := {"back": 0.5, "sky": 0.5, "air": 0.5, "wall": 0.5, "hang": 0.0, "ground": 0.0}  # 그림의 어디가 자리에 닿나. 나머지는 바닥(1)
const DEPTH := {"back": -100, "sky": 0, "far": 100, "ground": 215, "wall": 330, "flat": 340, "air": 400, "hang": 400, "floor": 400, "stand": 400, "table": 600}
const HAZE := {"sky": 0.15, "air": 0.18, "ground": 0.06, "wall": 0.12, "hang": 0.10, "floor": 0.10, "stand": 0.10, "flat": 0.06, "table": 0.05}  # 자리마다 공기에 묻히는 정도
const HUES := 7
const CELLS := 45  # 복잡함을 재는 칸. 유리 지름을 이만큼으로 나눈다
const RX := 0.40  # 유리 안을 원판으로 볼 때의 반지름
const RING := {"table": Vector2(0.90, 0.045), "floor": Vector2(0.745, 0.075), "air": Vector2(0.80, 0.04), "hang": Vector2(0.80, 0.02)}  # 원판 가운데의 높이와 세로 반지름. 나머지는 땅(0.80, 0.13)

var id := ""
var spec := {}
var spot := Vector2(0.5, 0.7)  # 놓인 자리, 0~1. 유리를 돌리지 않았을 때 보이는 데다
var z := 0.0  # 놓인 깊이. -1이 맨 뒤, 1이 맨 앞
var seen := Vector2(0.5, 0.7)  # 지금 보이는 자리
var near := 0.0  # 지금 보이는 깊이
var thin := 1.0  # 병풍이 옆으로 돌아 좁아 보이는 정도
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

static var yaw := 0.0:  # 유리를 돌린 각도. 늘면 앞이 왼쪽으로 간다
	set(v):
		if v != yaw:
			yaw = v
			stirred = true
			RenderingServer.global_shader_parameter_set("yaw", v)
static var stirred := true  # 유리 안에 다시 그릴 것이 생겼다
static var soft: Texture2D  # 그림자와 불빛에 쓰는 둥근 번짐
static var lamps: Texture2D  # 유리 안의 불빛만 모은 그림. Globe가 그린다
static var dusk := false  # 창문에 불을 켤 만큼 어둡다
static var moods := {}
static var mids := {}  # 그림의 평균 밝기
static var rough := {}  # 그림의 칸마다 얼마나 복잡한가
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
	var behind := "res://snow/items/%s-2.webp" % name  # 하늘의 뒤쪽 폭
	m.set_shader_parameter("paired", role == 0 and ResourceLoader.exists(behind))
	if role == 0 and ResourceLoader.exists(behind):
		m.set_shader_parameter("other", load(behind))


## 그림의 가로줄마다 평균색. [0]이 맨 위, [-1]이 맨 아래. 투명한 데는 치지 않는다
static func mood(name: String) -> Array:
	if not moods.has(name):
		var img: Image = pic(name).get_image().duplicate()  # 화면 없이 돌 때는 원본이 나와서, 그대로 줄이면 그림이 망가진다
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


## 그림을 유리 지름의 1/45짜리 칸으로 나눠 [가로 칸 수, 칸마다의 복잡함, 칸마다 채운 정도]를 낸다.
## 복잡함은 이웃한 점끼리 색이 바뀌는 폭의 평균이다. 재료의 중간값이 1쯤 된다.
## 하늘이나 벽은 온통 복잡하기도 해서(별, 벽지) 그 그림의 평소보다 더 복잡한 만큼만 친다
static func busy(name: String, size: float, back := false) -> Array:
	var key := "%s %.2f" % [name, size]
	if not rough.has(key):
		var img: Image = pic(name).get_image().duplicate()  # 화면 없이 돌 때는 원본이 나와서, 그대로 줄이면 그림이 망가진다
		img.clear_mipmaps()
		img.convert(Image.FORMAT_RGBA8)
		var k := size * CELLS * 4.0 / maxf(img.get_width(), img.get_height())
		var w := maxi(1, roundi(img.get_width() * k / 4))
		var h := maxi(1, roundi(img.get_height() * k / 4))
		img.resize(w * 4, h * 4, Image.INTERPOLATE_TRILINEAR if img.has_mipmaps() else Image.INTERPOLATE_BILINEAR)
		var d := img.get_data()
		var much := PackedFloat32Array()
		var full := PackedFloat32Array()
		much.resize(w * h)
		full.resize(w * h)
		for y in h * 4:
			for x in w * 4:
				var i := (y * w * 4 + x) * 4
				var c := (y >> 2) * w + (x >> 2)
				full[c] += d[i + 3] / 4080.0
				var r := i + 4 if x < w * 4 - 1 else i
				var u := i + w * 16 if y < h * 4 - 1 else i
				if d[i + 3] > 128 and d[r + 3] > 128 and d[u + 3] > 128:
					much[c] += maxi(maxi(maxi(absi(d[i] - d[r]), absi(d[i + 1] - d[r + 1])), absi(d[i + 2] - d[r + 2])), maxi(maxi(absi(d[i] - d[u]), absi(d[i + 1] - d[u + 1])), absi(d[i + 2] - d[u + 2]))) / 326.0
		if back:
			var usual := much.duplicate()
			usual.sort()
			for c in much.size():
				much[c] = maxf(0.0, much[c] - usual[usual.size() / 2])
		rough[key] = [w, much, full]
	return rough[key]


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
	if spec.zone == "ground":
		mat.set_shader_parameter("top", spec.y)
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


static func ring(zone: String) -> Vector2:
	return RING.get(zone, Vector2(0.80, 0.13))


## 원판 위의 점 (가로, 깊이)를 a만큼 돌린다
static func spin(p: Vector2, a: float) -> Vector2:
	return Vector2(p.x * cos(a) - p.y * sin(a), p.y * cos(a) + p.x * sin(a))


## 깊이를 안 적은 자리의 깊이. 바닥에 선 것은 발 높이가 곧 깊이다
static func depth(zone: String, at: Vector2) -> float:
	if zone in ["far", "sky"]:
		return -sqrt(maxf(0.0, 1.0 - pow((at.x - 0.5) / RX, 2.0)))
	if zone in ["air", "hang", "wall", "back", "ground"]:
		return {"air": -0.35, "wall": -1.0}.get(zone, 0.0)
	return clampf((at.y - ring(zone).x) / ring(zone).y, -1.0, 1.0)


## 놓인 자리가 지금 어디로 보이나. [보이는 자리, 깊이, 좁아진 정도]
static func view(zone: String, at: Vector2, deep: float, a: float) -> Array:
	if zone in ["back", "ground"]:
		return [at, deep, 1.0]
	if zone == "wall":  # 벽에 붙어서 벽과 같이 돈다
		return [Vector2(0.5 + wrapf(at.x - 0.5 + a / PI, -1.0, 1.0), at.y), -1.0, 1.0]
	var p := spin(Vector2((at.x - 0.5) / RX, deep), a)
	if zone in ["far", "sky"]:  # 둘레에 세운 병풍. 앞쪽 반은 안 보인다
		p = p.normalized()
		return [Vector2(0.5 + RX * p.x, at.y), p.y, maxf(0.0, -p.y)]
	return [Vector2(0.5 + RX * p.x, at.y + ring(zone).y * (p.y - deep)), p.y, 1.0]


## 보이는 자리 v에 놓으려면 어디에 두어야 하나. [자리, 깊이]. deep은 지금 보이는 깊이
static func ground(zone: String, v: Vector2, deep: float, a: float) -> Array:
	if zone in ["back", "ground"]:
		return [v, 0.0]
	if zone == "wall":
		return [Vector2(0.5 + wrapf(v.x - 0.5 - a / PI, -1.0, 1.0), v.y), -1.0]
	var x := clampf((v.x - 0.5) / RX, -0.96, 0.96)
	var rim := sqrt(1.0 - x * x)
	var g := ring(zone)
	if zone in ["far", "sky"]:
		deep = -rim
	elif zone in ["air", "hang"]:
		deep = clampf(deep, -rim, rim)
	else:
		deep = (v.y - g.x) / g.y
		if deep < -rim:  # 땅보다 위로 들어 올렸다. 가운데쯤에 띄운다
			deep = -rim * 0.4
		deep = minf(deep, rim)
	var p := spin(Vector2(x, deep), -a)
	return [Vector2(0.5 + RX * p.x, v.y if zone in ["far", "sky"] else v.y - g.y * (deep - p.y)), p.y]


## 보이는 크기. 바닥에 선 것은 앞으로 올수록 커진다
func box() -> Vector2:
	var side: float = spec.size * S
	if spec.on and host:
		var h := host.box() / Vector2(maxf(host.thin, 0.04), 1.0)
		side = spec.size * maxf(h.x, h.y)
	else:
		side *= grow(spec.zone, near) * small
	var tex := art.texture.get_size()
	return tex * side / maxf(tex.x, tex.y) * swell * Vector2(maxf(thin, 0.04), 1.0)


static func grow(zone: String, deep: float) -> float:
	return {"stand": 0.80 + 0.24 * deep, "floor": 1.0 + 0.10 * deep, "table": 1.0 + 0.06 * deep, "air": 1.05 + 0.15 * deep}.get(zone, 1.0)


func place() -> void:
	var fx: Dictionary = spec.fx
	var now := view(spec.zone, spot, z, yaw)
	var off := push
	var rot := turn
	var back := flip
	if fx.has("돌기"):  # 유리 안을 한 바퀴 돈다
		var a := t * TAU / 9.0 * (float(fx["돌기"][2]) if fx["돌기"].size() > 2 else 1.0)
		var g := ring(spec.zone)
		var p := Vector2(cos(a), sin(a)) * 0.8
		now = view(spec.zone, Vector2(0.5 + RX * p.x, g.x + g.y * p.y), p.y, yaw)
		back = spin(Vector2(-sin(a), cos(a)), yaw).x > 0
	if spec.zone in ["stand", "air", "wall", "table"] and not spec.on:  # 아이가 붙인 것처럼 저마다 조금 기운다
		rot += (hash(id) % 100 / 100.0 - 0.5) * 0.1
	if fx.has("흔들"):
		rot += sin(t * 1.8) * 0.045
	if fx.has("뛰기"):
		off.y -= absf(sin(t * 3.0)) * 20
	if fx.has("날기"):
		off += Vector2(sin(t * 0.6) * 40, sin(t * 1.3) * 14 - (150 if spec.zone in ["stand", "floor", "flat", "table"] else 0))
	seen = now[0]
	near = now[1]
	thin = now[2]
	visible = thin > 0.05
	if spec.on and host:
		thin = host.thin
		visible = host.visible
	var b := box()
	var foot: float = FOOT.get(spec.zone, 1.0)
	position = seen * S
	if spec.on and host:  # 붙은 것은 붙은 곳을 따라다닌다
		foot = 0.5
		var h := host.box()
		position = host.position + host.art.position + (Vector2(spec.on[1], spec.on[2]) - Vector2(0.5, 0.5)) * h * Vector2(-1 if host.art.flip_h else 1, 1)
		z_index = host.z_index + 1
	else:
		z_index = DEPTH[spec.zone] + int((near + 1.0) * (10 if spec.zone == "flat" else 60))
	if spec.zone == "far":  # 뒤에 선 것일수록 공기에 묻힌다
		art.material.set_shader_parameter("haze", remap(spot.y, 0.67, 0.74, 0.42, 0.16))
	elif spec.zone in ["stand", "floor", "air"]:
		art.material.set_shader_parameter("haze", remap(near, -1.0, 1.0, 0.34, 0.02))
	art.flip_h = back
	art.scale = b / art.texture.get_size()
	art.rotation = rot
	art.position = off + Vector2(0, b.y * (0.5 - foot)).rotated(rot)
	art.material.set_shader_parameter("px", Vector2(-1 if back else 1, 1) / art.scale)
	if spec.zone == "flat" and not spec.on and not fx.has("날기"):  # 바닥에 깔린 것은 원판과 같이 누워서 돈다
		var g := ring("flat").y / RX
		art.transform = Transform2D(Vector2(cos(yaw), sin(yaw) * g), Vector2(-sin(yaw) / g, cos(yaw)), art.position) * Transform2D(0, art.scale, 0, Vector2.ZERO)
	panes.transform = art.transform
	panes.scale.x *= -1 if back else 1
	extra.position = art.position
	extra.rotation = rot
	extra.scale = art.scale
	extra.modulate = art.modulate if spec.fx.has("겹") else Color.WHITE
	if spec.zone == "back":  # 하늘에 얹은 것은 하늘과 같이 돈다
		var wide := float(art.texture.get_width())
		for n in extra.get_children():
			if not n.has_meta("x"):
				n.set_meta("x", n.position.x)
			n.position.x = wrapf(n.get_meta("x") / wide + yaw / PI, -1.0, 1.0) * wide
	shadow.scale = Vector2(b.x * 0.95, b.x * 0.2) / soft.get_size()
	var lift := maxf(0.0, (ring(spec.zone).x + ring(spec.zone).y * near - seen.y) * S) if shadow.visible or cast.visible else 0.0  # 들어 올린 것의 그림자는 땅에 남는다
	shadow.position = Vector2(0, lift - b.x * 0.02)
	shadow.self_modulate.a = clampf(1.0 + (off.y - lift) / 200.0, 0.2, 1.0)
	cast.position.y = lift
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
	if not visible:
		return out
	if spec.zone == "back" and spec.glow:  # 하늘의 달은 하늘과 같이 돈다
		var x := wrapf(spec.glow[1] - 0.5 + yaw / PI, -1.0, 1.0)
		if absf(x) < 0.5:
			out.append([Vector2(0.5 + x, spec.glow[2]), spec.glow[3], Color(spec.glow[0]) * flicker * smoothstep(0.5, 0.35, absf(x))])
	elif spec.glow:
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
			var rise := maxf(seen.y - l[0].y, 0.08)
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
	var now := [spot, z, yaw, push, turn, swell, small, flip, modulate, glow.modulate, host.last if host else null]
	if now != last or lively or host and host.lively:
		last = now
		stirred = true
		place()


## p는 그림판 위의 점. 투명한 데는 안 눌린다
func hit(p: Vector2) -> bool:
	if not visible:
		return false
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
