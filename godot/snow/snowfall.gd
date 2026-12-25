class_name Snowfall extends Node2D
## 흔들면 떠올랐다가 가라앉는 것들. 빈 공간이 많을수록 많이 내린다

const KINDS := {"눈": "snow", "꽃잎": "petal", "단풍": "leaf", "깃털": "feather", "떡가루": "ricecake", "밀가루": "flour", "은실": "tinsel", "방울": "soap"}
const BIG := {"눈": 13.0, "떡가루": 10.0, "밀가루": 7.0, "방울": 26.0, "단풍": 24.0, "깃털": 26.0, "은실": 26.0}

var kind := "눈":
	set(v):
		kind = v
		tex = load("res://snow/ui/fall-%s.webp" % KINDS[v])
var tex: Texture2D = load("res://snow/ui/fall-snow.webp")
var up := false  # 거꾸로
var look := 1:
	set(v):
		look = v
		modulate = {3: Color("fbf8f1"), 5: Color("c4d4f0"), 6: Color("f4e7cb")}.get(v, Color.WHITE)
var amount := 0.0  # 0~1
var flakes: Array[Dictionary] = []


func stir(power: float) -> void:
	flakes.resize(int(190 * amount))
	for i in flakes.size():
		if not flakes[i] or not flakes[i].live or randf() < power * 0.5:
			var a := randf() * TAU
			var r := sqrt(randf()) * 330.0
			flakes[i] = {"live": true, "at": Vector2(360, 360) + Vector2.from_angle(a) * r, "v": Vector2.ZERO, "s": randf_range(0.55, 1.25), "r": randf() * TAU, "w": randf_range(-1.6, 1.6), "z": randf_range(-1, 1)}
		flakes[i].v += Vector2(randf_range(-1, 1), randf_range(-1.1, 0.5)) * 330.0 * power
	set_process(true)


func _process(delta: float) -> void:
	var live := false
	var g := -58.0 if up else 58.0
	for f in flakes:
		if not f.live:
			continue
		live = true
		f.v = f.v.lerp(Vector2(sin(f.at.y * 0.02 + f.r) * 24.0, g * f.s), minf(1.0, delta * 1.5))
		f.at += f.v * delta
		f.r += f.w * delta
		var d: Vector2 = f.at - Vector2(360, 360)
		if d.length() > 345.0:
			if d.y * g > 0 and absf(f.v.y) < 120.0:
				f.live = false
			else:
				f.at = Vector2(360, 360) + d.normalized() * 344.0
				f.v = f.v.bounce(-d.normalized()) * 0.4
	queue_redraw()
	set_process(live)


func _draw() -> void:
	var big: float = BIG.get(kind, 18.0)
	for f in flakes:
		if f.live:
			draw_set_transform(f.at, f.r, Vector2.ONE * big * f.s / tex.get_width())
			if look == 2 and kind == "눈":  # 펀치로 뚫은 종이 눈
				draw_circle(Vector2(8, 14).rotated(-f.r), tex.get_width() * 0.5, Color(0.05, 0.07, 0.15, 0.35))
				draw_circle(Vector2.ZERO, tex.get_width() * 0.5, Color("fbf6ea"))
			else:
				draw_texture(tex, -tex.get_size() / 2)
