class_name Globe extends Control
## 스노볼. 재료를 놓고, 끌어 옮기고, 건드리고, 빈 데를 잡아 흔든다. 규칙은 모르고 놓을 것만 받는다

signal tapped(id: String)
signal changed  # 자리나 김에 쓴 글씨가 바뀌어 저장할 때

const S := Piece.S
## 자리마다 알아서 놓을 때의 범위
const LINE := 0.62  # 땅이 시작하는 높이
const FAR := Vector2(0.67, 0.74)  # 먼 풍경의 발치. 늘 땅에 가려져서 언덕 너머에 선 것처럼 보인다
const AREA := {"far": Rect2(0.16, 0.69, 0.68, 0.04), "sky": Rect2(0.3, 0.24, 0.4, 0.08), "air": Rect2(0.22, 0.17, 0.56, 0.24), "wall": Rect2(0.2, 0.27, 0.6, 0.2), "hang": Rect2(0.32, 0.02, 0.36, 0.01), "flat": Rect2(0.5, 0.86, 0, 0),
	"floor": Rect2(0.16, 0.68, 0.68, 0.13), "stand": Rect2(0.16, 0.70, 0.68, 0.21), "table": Rect2(0.2, 0.865, 0.6, 0.075), "back": Rect2(0.5, 0.5, 0, 0)}
const SOUNDS := {"똑똑": "knock", "새": "bird", "기적": "whistle", "째깍": "tick", "반짝": "glint", "바람": "wind", "물": "water", "불": "fire", "딩": "chime", "착": "stick"}  # 악기는 Band에 있다
const ROOM := {"stand": 2.1, "floor": 1.2, "table": 0.75, "far": 3.2}  # 자리마다 줄이지 않고 놓을 수 있는 너비의 합
## 때마다 위에서 내려오는 빛과 발치의 빛
const HOURS := {"그대로": [Vector3(1, 1, 1), Vector3(1, 1, 1)], "아침": [Vector3(0.84, 0.93, 1.10), Vector3(1.14, 1.0, 0.88)], "해질녘": [Vector3(0.66, 0.54, 0.86), Vector3(1.16, 0.76, 0.54)], "밤": [Vector3(0.18, 0.25, 0.48), Vector3(0.30, 0.38, 0.62)]}
const LANTERNS := {"끔": "00000000", "호박빛": "ffb45c", "달빛": "a9c8ff", "장밋빛": "ff9aac"}

var places := {}  # id → [x, y, 뒤집음, 색, 놓인 장과 자리, 깊이]. x, y는 유리를 돌리지 않았을 때 보이는 자리
var yaw := 0.0:  # 유리를 돌린 각도
	set(v):
		for f in snow.flakes:  # 내리던 것도 같이 돈다
			f.at.x -= f.get("z", 0.0) * Piece.RX * S * (v - yaw)
		yaw = v
		Piece.yaw = v
		wick.queue_redraw()
var whirl := 0.0  # 놓은 뒤에도 돌던 힘
var aim: Tween
var goal := 0.0  # aim이 끝나면 멈출 각도
var turned := 0  # 끌던 쪽. 바뀌면 흔든 것이다
var flipped := 0.0  # 마지막으로 끈 지
var moved := 0  # 마지막으로 끈 프레임
var was := 0.0  # 지난 프레임의 yaw
var kinds: Array = ["눈"]  # 내릴 수 있는 것
var kind := "눈":
	set(v):
		kind = v
		snow.kind = v
var tool := ""  # "김": 유리에 쓰기, "색칠": 색 바꾸기
var globals := {}  # 유리 전체에 걸린 연출
var hour := "그대로":
	set(v):
		var was: Array = HOURS[hour]
		hour = v
		Piece.dusk = v in ["해질녘", "밤"]
		band.hour = v
		for p in pieces.values():  # 창문에 불을 켜거나 끈다
			p.setup(p.spec)
		if is_inside_tree():
			create_tween().tween_method(func(k): _sky(was[0].lerp(HOURS[v][0], k), was[1].lerp(HOURS[v][1], k)), 0.0, 1.0, 0.9)
		else:
			_sky(HOURS[v][0], HOURS[v][1])
var lantern := "끔":  # 손으로 옮기는 등불의 빛깔
	set(v):
		lantern = v
		Piece.stirred = true
		wick.queue_redraw()
var lamp := Vector2(0.3, 0.36)  # 등불의 자리. 유리를 돌리지 않았을 때 보이는 데다
var lampz := 0.3  # 등불의 깊이
var pieces := {}  # id → Piece

var lamps := SubViewport.new()  # 불빛만 모아 그리는 작은 그림. 재료들이 이걸 보고 밝아진다
var flames := Node2D.new()
var wick := Node2D.new()  # 유리 위에 보이는 등불
var band := Band.new()
var world := SubViewport.new()
var grain := SubViewport.new()  # 유화 상자의 붓이 눕는 방향
var paint := SubViewport.new()  # 유화 상자가 한 붓으로 다시 그린 그림
var dry := 0.0  # 다시 칠할 때까지
var lagging := 0.0  # 요즘 한 장 그리는 데 걸리는 시간
var pad := SubViewport.new()
var fog := Scribble.new()
var view := TextureRect.new()
var stand := TextureRect.new()
var empty := Sprite2D.new()
var table := Sprite2D.new()
var land := Sprite2D.new()  # 땅을 안 골라도 하늘 밑에 깔리는 언덕
var snow := Snowfall.new()
var glass := ShaderMaterial.new()
var speaker := AudioStreamPlayer.new()
var chapter := 0
var sounds: Array = []  # 흔들면 나는 소리
var held: Piece
var grip := Vector2.ZERO  # 잡은 것이 가야 할 자리
var from := Vector2.ZERO
var dragged := false
var carry := false  # 등불을 들고 있다
var lag := Vector2.ZERO  # 흔들려서 밀려난 만큼
var speed := Vector2.ZERO
var rest := 0.0  # 한 번 흔든 것으로 치는 동안


func _ready() -> void:
	lamps.size = Vector2i(180, 180)
	lamps.transparent_bg = true
	lamps.render_target_update_mode = SubViewport.UPDATE_DISABLED
	lamps.add_child(flames)
	flames.material = CanvasItemMaterial.new()
	flames.material.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	flames.draw.connect(_draw_flames)
	Piece.lamps = lamps.get_texture()
	wick.draw.connect(_draw_wick)
	wick.material = flames.material
	speaker.volume_db = -4.0
	world.size = Vector2i(int(S), int(S))
	world.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_LINEAR_WITH_MIPMAPS  # 셰이더가 흐린 그림을 읽는다
	grain.size = Vector2i(180, 180)
	grain.render_target_update_mode = SubViewport.UPDATE_DISABLED
	paint.size = world.size
	paint.render_target_update_mode = SubViewport.UPDATE_DISABLED
	for v in [grain, paint]:
		var canvas := TextureRect.new()
		canvas.texture = world.get_texture()
		canvas.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		canvas.size = v.size
		canvas.material = ShaderMaterial.new()
		canvas.material.shader = preload("res://snow/grain.gdshader") if v == grain else preload("res://snow/strokes.gdshader")
		v.add_child(canvas)
	paint.get_child(0).material.set_shader_parameter("grain", grain.get_texture())
	world.child_exiting_tree.connect(func(_gone): Piece.stirred = true)
	pad.size = Vector2i(512, 512)
	pad.transparent_bg = true
	fog.size = pad.size
	fog.width = 0.03
	pad.add_child(fog)
	empty.position = Vector2(S, S) / 2
	empty.z_index = -200  # 고른 하늘보다도 뒤
	table.texture = Piece.pic("table")
	table.position = Vector2(S / 2, S * 0.9)
	table.z_index = 590
	land.texture = Piece.pic("land")
	land.scale = Vector2.ONE * S / land.texture.get_width()
	land.position = Vector2(S / 2, S * LINE + land.texture.get_height() * land.scale.y / 2)
	land.z_index = Piece.DEPTH.ground
	empty.material = Piece.skin(0, "empty1")
	table.material = Piece.skin(3, "table")
	land.material = Piece.skin(2, "land")
	stand.material = Piece.skin(4, "table")
	stand.texture_filter = TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	for n in [empty, table, land]:
		n.material.set_shader_parameter("px", Vector2.ONE / n.scale)
		world.add_child(n)
	view.add_child(wick)
	view.add_child(snow)  # 붓질을 거치면 눈송이가 뭉개져서 유리 위에 따로 그린다
	stand.texture = preload("res://snow/ui/stand.webp")
	glass.shader = preload("res://snow/glass.gdshader")
	view.material = glass
	glass.set_shader_parameter("ink", pad.get_texture())
	glass.set_shader_parameter("tint", Color.WHITE)  # 한 번 넣어 두어야 트윈할 수 있다
	glass.set_shader_parameter("smear", 0.0)
	for n in [stand, view]:
		n.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		n.mouse_filter = MOUSE_FILTER_IGNORE
	for n in [lamps, world, grain, paint, pad, stand, view, speaker, band]:
		add_child(n)


## 상자를 고르면 유리도 갈아입는다
func dress(look: int) -> void:
	Piece.look = look
	view.texture = (paint if look == 1 else world).get_texture()
	Piece.stirred = true
	snow.look = look


## 보이는 유리의 자리. 아래에는 받침대가 들어간다
func rect() -> Rect2:
	var d := minf(size.x, size.y / 1.13)
	return Rect2((size.x - d) / 2, (size.y - d * 1.13) / 2, d, d)


## 하늘빛을 바꾼다
func _sky(top: Vector3, low: Vector3) -> void:
	RenderingServer.global_shader_parameter_set("over", top)
	RenderingServer.global_shader_parameter_set("under", low)
	snow.self_modulate = Color.WHITE.lerp(Color(low.x, low.y, low.z), 0.5)
	Piece.stirred = true


## 유리 안의 빛을 모두 모은다
func _lights() -> Array:
	var out := [] if lantern == "끔" else [[_lamp(), 0.55, Color(LANTERNS[lantern])]]
	for p in pieces.values():
		out += p.lights()
	return out


func _draw_flames() -> void:
	var side := float(lamps.size.x)
	for l in _lights():
		var r: float = l[1] * side
		flames.draw_texture_rect(Piece.soft, Rect2(l[0] * side - Vector2(r, r), Vector2(r, r) * 2), false, Color(l[2] * 0.4, 1.0))


## 등불이 지금 보이는 자리
func _lamp() -> Vector2:
	return Piece.view("air", lamp, lampz, yaw)[0]


func _draw_wick() -> void:
	if lantern != "끔":
		var at := _lamp() * S
		var c := Color(LANTERNS[lantern])
		for r in [58.0, 22.0]:
			wick.draw_texture_rect(Piece.soft, Rect2(at - Vector2(r, r), Vector2(r, r) * 2), false, Color(c, 0.5 if r > 30 else 1.0))
		wick.draw_circle(at, 7.0, Color.WHITE)


func play(sound: String) -> void:
	if Band.PARTS.has(sound):
		band.solo(sound)
		return
	speaker.stream = load("res://snow/sounds/%s.ogg" % SOUNDS[sound])
	speaker.play()


## 고른 것과 일어난 조합에서 무엇이 어디에 어떻게 보이는지 뽑는다
func _specs(rules: Combos, picks: Dictionary, fired: Dictionary) -> Dictionary:
	var specs := {}
	globals = {"내림": ["눈"], "소리": [], "악기": ["오르골"]}
	for id in picks:
		var c: Dictionary = rules.at[id]
		var zone: String = c.get("zone", c.row.get("zone", ""))
		if c.has("plays"):
			globals["악기"].append(c.plays)
		if zone:
			specs[id] = {"pic": id, "zone": zone, "chapter": c.row.chapter, "on": [], "over": [], "fx": {}, "lit": c.get("lit", []), "tones": c.get("tones", []), "glow": c.get("glow", []), "tint": Color.WHITE, "tag": "", "gone": false,
				"size": 1.0 if zone in ["back", "ground"] else c.get("size", c.row.get("size", 0.3)), "y": c.get("y", 0.0)}
	for c in fired.values():
		for n in c.gone:
			if rules.id_of.has(n):
				specs[rules.id_of[n]].gone = true
		for act in c.acts:
			var of := func(i): return specs.get(rules.id_of.get(act[i], "")) if act.size() > i else null
			var s: Variant = of.call(1)
			match act[0]:
				"붙음":
					s.merge({"on": [rules.id_of[act[2]]] + _xy(act), "size": float(act[3]), "gone": false}, true)
				"옮김":
					var to: Dictionary = of.call(2)
					s.merge({"chapter": to.chapter, "zone": "floor" if to.zone == "back" else to.zone, "gone": false}, true)
				"바뀜":
					s.merge({"pic": act[2], "size": float(act[3])}, true)
					if act[1] in c.gone:  # 남은 짝이 있는 데로 가서 선다
						s.gone = false
						for n in c.needs:
							if n not in c.gone and rules.id_of.has(n):
								s.merge({"chapter": specs[rules.id_of[n]].chapter, "zone": "stand"}, true)
				"얹기": of.call(2).over.append([act[1], float(act[3])] + _xy(act))
				"물들임": s.tint *= Color(act[2])
				"이름표":
					for n in c.needs:
						specs[rules.id_of[n]].tag = n
				"내림", "소리", "악기": globals[act[0]].append(act[1])
				_:
					if s:
						s.fx[act[0]] = act
					else:
						globals[act[0]] = act
	for i in 3:  # 붙은 것은 붙은 곳과 운명을 같이한다. 두세 번 겹쳐 붙을 수 있다
		for s in specs.values():
			if s.on:
				s.chapter = specs[s.on[0]].chapter
				s.gone = s.gone or specs[s.on[0]].gone
	return specs


func _xy(act: Array) -> Array:
	return [float(act[4]), float(act[5])] if act.size() > 5 else [0.5, 0.5]


## 이 장에 보일 것을 맞춘다
func show_state(rules: Combos, picks: Dictionary, fired: Dictionary, now: int) -> void:
	var all := _specs(rules, picks, fired)
	for id in places.keys():
		if not picks.has(id):
			places.erase(id)
	var leaving := now == chapter
	chapter = now
	Piece.stirred = true
	empty.texture = Piece.pic("empty%d" % now)
	Piece.dress(empty.material, 0, "empty%d" % now)
	empty.material.set_shader_parameter("indoor", now == 2)
	table.material.set_shader_parameter("indoor", true)
	table.visible = now == 2
	land.visible = now != 2
	# 3장에는 1장에서 꾸민 풍경이 저녁 빛으로 남는다
	var want := all.keys().filter(func(id): return not all[id].gone and (all[id].chapter == now or now == 3 and all[id].chapter == 1 and all[id].zone in ["back", "sky", "ground", "far", "flat"]))
	var moods := _mood(want, all)
	land.modulate = (moods.near.soil.lerp(moods.near.air, 0.3) * 1.1).lerp(moods.near.light, 0.2) if Piece.look < 3 else Color.WHITE
	for id in pieces.keys():
		if id not in want:
			var p: Piece = pieces[id]
			pieces.erase(id)
			if leaving:
				var tw := p.create_tween().set_parallel()
				tw.tween_property(p, "modulate:a", 0.0, 0.5)
				tw.tween_property(p, "push:x", 90.0, 0.5)
				tw.chain().tween_callback(p.queue_free)
			else:
				p.queue_free()
	want.sort_custom(func(a, b): return all[a].size > all[b].size)
	var fresh := []
	for id in want:
		var s: Dictionary = all[id]
		var key := "%d%s" % [s.chapter, s.zone]
		if not places.has(id) or places[id][4] != key:
			var at := _free_spot(id, s, all)
			places[id] = [at[0].x, at[0].y, false, places[id][3] if places.has(id) else 0, key, at[1]]
			fresh.append(at[2])
		var p: Piece = pieces.get(id)
		if not p:
			p = Piece.new()
			p.id = id
			world.add_child(p)
			pieces[id] = p
			p.modulate.a = 0.0
			p.push.y = -26.0
			p.swell = 1.2  # 손바닥으로 눌러 붙이듯이
			p.create_tween().tween_property(p, "swell", 1.0, 0.25).set_ease(Tween.EASE_OUT)
			p.create_tween().tween_property(p, "modulate:a", 1.0, 0.35)
			p.create_tween().tween_property(p, "push:y", 0.0, 0.45).set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)
		p.spot = Vector2(places[id][0], places[id][1])
		p.z = places[id][5] if places[id].size() > 5 else Piece.depth(s.zone, p.spot)
		p.flip = places[id][2]
		p.hue = int(places[id][3])
		p.small = _small(s, all)
	for id in want:
		all[id].mood = (moods.road if all[id].zone == "far" else moods.lamp) if now == 3 and all[id].chapter == 3 else moods.table if all[id].zone == "table" else moods.back if all[id].zone == "back" else moods.air if all[id].zone in ["air", "hang", "sky"] else moods.near
		pieces[id].spec = all[id]
		pieces[id].host = pieces.get(all[id].on[0]) if all[id].on else null
	for id in want:
		pieces[id].setup(all[id])
	if fresh.size() == 1 and fresh[0]:  # 새로 놓은 것이 보이는 데까지 돌아간다
		turn_to(_facing() + fresh[0])
	kinds = globals["내림"]
	if kind not in kinds:
		kind = kinds[-1]
	sounds = globals["소리"]
	band.indoors = now == 2
	if band.on != globals["악기"]:
		band.on = globals["악기"]
	snow.up = globals.has("거꾸로")
	for m in [glass, paint.get_child(0).material]:
		m.set_shader_parameter("brush", 1.6 if globals.has("붓질") else 1.0)
	breathe()
	var tint := Color(globals["빛깔"][1]) if globals.has("빛깔") else Color.WHITE
	create_tween().tween_property(glass, "shader_parameter/tint", tint.lerp(Color.WHITE, 0.6 if Piece.look == 5 else 0.0), 0.8)  # 밤은 이미 어둡다


## 배경 그림에서 공기 색과 땅 색과 빛을 뽑는다. 재료는 여기에 맞춰 물든다
func _mood(want: Array, all: Dictionary) -> Dictionary:
	var of := func(zone): return want.filter(func(id): return all[id].zone == zone)
	var rows := Piece.mood(of.call("back")[0] if of.call("back") else "empty%d" % chapter)
	var ground: Array = of.call("ground")
	var dusk := Color(0.62, 0.56, 0.78) if chapter == 3 and of.call("back") else Color.WHITE
	var sky: Color = rows[0] * dusk
	var air: Color = rows[rows.size() / 2] * dusk
	var soil: Color = (Piece.mood(ground[-1])[-1] if ground else rows[-1]) * dusk
	var mid := sky.lerp(air, 0.5)
	var light := Color.WHITE.lerp(mid / maxf(0.2, maxf(mid.r, maxf(mid.g, mid.b))), 0.4) * lerpf(1.0, clampf(mid.get_luminance() / 0.55, 0.4, 1.1), 0.45)
	light *= Color.WHITE.lerp(dusk, 0.6)
	return {"back": {"air": air, "soil": soil, "light": dusk}, "near": {"air": air, "soil": soil, "light": light}, "air": {"air": sky, "soil": soil, "light": light},
		"lamp": {"air": air, "soil": soil, "light": Color(1.12, 1.0, 0.84)},  # 3장 사람들은 등불을 받는다
		"road": {"air": air, "soil": soil, "light": light.lerp(Color(1.12, 1.0, 0.84), 0.6)},
		"table": {"air": air, "soil": Color("7a4a22"), "light": light}}


## 김은 글씨를 쓸 때만 짙게 서린다
func breathe() -> void:
	glass.set_shader_parameter("fog", 0.0 if not globals.has("김") else 1.0 if tool == "김" else 0.3)


## 먼 풍경은 하늘로도 땅 앞으로도 못 나온다
func _keep(zone: String, p: Vector2) -> Vector2:
	return p.clamp(Vector2(0.08, FAR.x if zone == "far" else 0.05), Vector2(0.92, FAR.y if zone == "far" else 0.96))


## 이 재료가 a만큼 돌린 유리에서 차지할 네모
func _frame(s: Dictionary, at: Vector2, deep: float, small: float, a: float) -> Rect2:
	var v := Piece.view(s.zone, at, deep, a)
	var tex := Piece.pic(s.pic).get_size()
	var b: Vector2 = tex * s.size / maxf(tex.x, tex.y) * Piece.grow(s.zone, v[1]) * small * Vector2(v[2], 1.0)
	return Rect2(v[0].x - b.x / 2, v[0].y - b.y * Piece.FOOT.get(s.zone, 1.0), b.x, b.y)


## 자리에 비해 많이 놓으면 조금씩 작아져서 서로 비켜 준다
func _small(s: Dictionary, all: Dictionary) -> float:
	if s.on or not ROOM.has(s.zone):
		return 1.0
	var wide := 0.0
	for o in all.values():
		if o.zone == s.zone and o.chapter == s.chapter and not o.on and not o.gone:
			var tex := Piece.pic(o.pic).get_size()
			wide += o.size * tex.x / maxf(tex.x, tex.y)
	return clampf(sqrt(ROOM[s.zone] / wide), 0.68, 1.0) * (0.6 if globals.has("작게") and s.zone != "far" else 1.0)


## 유리를 a만큼 돌렸을 때 칸마다 얼마나 복잡해 보이나. 복잡한 데에는 이미 그림이 있다.
## behind는 하늘과 먼 풍경을 얼마나 칠지. 땅에 서는 것이 풍경을 조금 가리는 것은 당연하다
func _crowd(others: Array, all: Dictionary, sizes: Dictionary, a: float, behind: float) -> PackedFloat32Array:
	var n := Piece.CELLS
	var map := PackedFloat32Array()
	map.resize(n * n)
	var backs := all.keys().filter(func(o): return all[o].zone == "back" and pieces.has(o) and pieces[o].spec)
	var sky := Piece.busy(all[backs[0]].pic if backs else "empty%d" % chapter, 1.0, true)
	for i in n * n:
		map[i] = sky[1][mini((i / n) * sky[0] / n, sky[0] - 1) * sky[0] + clampi(int((1.0 - absf(fposmod((i % n + 0.5) / n - a / PI, 2.0) - 1.0)) * sky[0]), 0, sky[0] - 1)] * behind
	others.sort_custom(func(p, q): return Piece.DEPTH[all[p].zone] < Piece.DEPTH[all[q].zone])
	var ground := chapter == 2
	for o in others:
		if not ground and all[o].zone not in ["far", "sky"]:  # 땅이 먼 풍경의 발치를 가린다
			ground = true
			for i in range(int(LINE * n + 2) * n, n * n):
				map[i] = 0.0
		var far: bool = all[o].zone in ["far", "sky"]
		var least := 0.0 if far else 0.7  # 밋밋한 재료도 재료다. 먼 풍경은 밋밋한 데라면 가려도 된다
		_stamp(all[o], _frame(all[o], Vector2(places[o][0], places[o][1]), _deep(o, all), sizes[o], a), func(i, much, full): map[i] = lerpf(map[i], maxf(much * (behind if far else 1.0), least), minf(full, 1.0)))
	var soft := map.duplicate()  # 바로 곁도 조금은 복잡하다
	for y in range(1, n - 1):
		for x in range(1, n - 1):
			var i := y * n + x
			soft[i] = maxf(map[i], (map[i - 1] + map[i + 1] + map[i - n] + map[i + n]) * 0.2)
	return soft


## 재료가 덮는 칸마다 todo(칸, 복잡함, 채운 정도)를 부른다
func _stamp(s: Dictionary, f: Rect2, todo: Callable) -> void:
	var n := Piece.CELLS
	var g := Piece.busy(s.pic, s.size)
	var tall: int = g[1].size() / g[0]
	for y in range(maxi(0, int(f.position.y * n)), mini(n, ceili(f.end.y * n))):
		var v := int(((y + 0.5) / n - f.position.y) / f.size.y * tall)
		if v < 0 or v >= tall:
			continue
		for x in range(maxi(0, int(f.position.x * n)), mini(n, ceili(f.end.x * n))):
			var u := int(((x + 0.5) / n - f.position.x) / f.size.x * g[0])
			if u >= 0 and u < g[0]:
				todo.call(y * n + x, g[1][v * g[0] + u], g[2][v * g[0] + u])


func _deep(id: String, all: Dictionary) -> float:
	return places[id][5] if places[id].size() > 5 else Piece.depth(all[id].zone, Vector2(places[id][0], places[id][1]))


## 지금 보이는 데서 가장 덜 겹치는 자리. 마땅한 데가 없으면 유리를 돌려야 보이는 데까지 찾는다. [자리, 깊이, 돌릴 각도]
func _free_spot(id: String, s: Dictionary, all: Dictionary) -> Array:
	if s.zone in ["back", "ground"]:
		return [Vector2(0.5, s.y if s.zone == "ground" else 0.5), 0.0, 0.0]
	var others := places.keys().filter(func(o): return o != id and all.has(o) and places[o][4] and not all[o].on and not all[o].gone and all[o].chapter == s.chapter and all[o].zone not in ["back", "ground", "flat"])
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(id)
	var area: Rect2 = AREA[s.zone]
	var held_pic := Piece.pic(s.pic)  # 쥐고 있지 않으면 물어볼 때마다 디스크에서 다시 읽는다
	var small := _small(s, all)
	var front := _facing()
	var best := []
	var least := 99.0
	if s.zone in ["far", "sky"]:  # 병풍은 둘레를 나눠 선다. 새로 온 것을 가운데에 놓고 유리를 그쪽으로 돌린다
		for i in 16:
			var a := wrapf(i * PI / 8, -PI, PI)
			var cost := absf(a) * 0.1
			for o in others:
				if all[o].zone == s.zone:
					var there := atan2((places[o][0] - 0.5) / Piece.RX, -_deep(o, all)) + front
					cost += maxf(0.0, 1.0 - absf(wrapf(there - a, -PI, PI)) / ((s.size + all[o].size) / 1.45 * PI / 2))
			if cost < least - 0.001:
				least = cost
				var y: float = s.y if s.y else rng.randf_range(area.position.y, area.end.y)
				best = [Vector2(0.5 + Piece.RX * sin(a - front), y), -cos(a - front), -a]
		return best
	var want := remap(s.size, 0.18, 0.45, 0.7, 0.15)  # 큰 것은 가운데로, 작은 것은 둘레로. 어디서 봐도 큰 것이 앞을 안 막는다
	var sizes := {}
	for o in others:
		sizes[o] = _small(all[o], all)
	for turn in [0.0, 0.7, -0.7, 1.4, -1.4, 2.1, -2.1, PI]:
		var map := _crowd(others, all, sizes, front + turn, 0.35 if s.zone in ["stand", "floor", "table"] else 1.0)
		for i in 40:
			var v := area.position + area.size * Vector2(rng.randf(), rng.randf())
			var to := Piece.ground(s.zone, v, rng.randf_range(-0.7, 0.3), front + turn)
			var f := _frame(s, to[0], to[1], small, front + turn)
			var on: Vector2 = (to[0] - Vector2(0.5, Piece.ring(s.zone).x)) / Vector2(Piece.RX, Piece.ring(s.zone).y)
			var cost: float = absf(turn) * 0.12 + absf(on.length() - want) * (0.2 if s.zone == "stand" else 0.0)
			for c in [f.position, f.end, Vector2(f.position.x, f.end.y), Vector2(f.end.x, f.position.y)]:  # 유리 가장자리에서 잘리지 않게
				cost += maxf(0.0, c.distance_to(Vector2(0.5, 0.5)) - 0.45) * 3.0
			var sum := [0.0, 0.001]
			_stamp(s, f, func(c, _much, full):
				sum[0] += map[c] * full
				sum[1] += full)
			cost += sum[0] / sum[1]
			for o in others:
				if all[o].zone == s.zone:  # 발이 겹치면 어디서 봐도 포개진다
					cost += maxf(0.0, 0.5 - Vector2((to[0].x - places[o][0]) / Piece.RX, to[1] - _deep(o, all)).length())
			if cost < least:
				least = cost
				best = [to[0], to[1], turn]
		if least < 0.5:  # 유리는 정말 비좁을 때만 돌린다
			break
	return best


## 돌아가는 중이면 멈춰 설 각도
func _facing() -> float:
	return goal if aim and aim.is_running() else yaw


## 유리를 a까지 돌린다
func turn_to(a: float) -> void:
	whirl = 0.0
	goal = a
	if not is_inside_tree():
		yaw = a
		return
	if aim:
		aim.kill()
	aim = create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	aim.tween_property(self, "yaw", a, 1.1)
	aim.tween_callback(changed.emit)


## 놓은 것들의 자리를 처음부터 다시 잡는다. 다음 show_state 때 큰 것부터 새 자리를 찾는다
func tidy() -> void:
	for id in places:
		places[id][4] = ""


func shake(power: float) -> void:
	snow.stir(power)
	if rest > 0:
		return
	rest = 1.5
	band.jar()
	for p in pieces.values():
		p.shaken()
	if sounds:
		play(sounds[-1])
	if globals.has("번짐"):
		glass.set_shader_parameter("smear", 1.0)
		create_tween().tween_property(glass, "shader_parameter/smear", 0.0, 3.5)


## 결말에서 재료를 희미하게 지운다
func fade(to: float) -> void:
	for p in pieces.values():
		p.create_tween().tween_property(p, "modulate:a", to, 1.6)


## 단추로 흔들기
func jolt() -> void:
	speed += Vector2([-1, 1].pick_random() * 900, -260)
	shake(1.0)


func _process(delta: float) -> void:
	rest -= delta
	dry -= delta
	lagging = lerpf(lagging, delta, 0.1)
	# 유리 안은 움직인 것이 있을 때만 초당 30번, 유화는 20번 그린다. 느린 기기에서는 더 뜸하게 그려서 눈과 흔들림을 살린다
	if is_visible_in_tree() and dry < (0.0 if Piece.stirred else -0.07 if Piece.look == 5 and chapter != 2 or Piece.look != 1 and pieces.values().any(func(p): return p.flame) else -INF):  # 밤하늘의 별과 촛불은 늘 깜박인다. 유화는 마른 그림이라 가만히 있다
		Piece.stirred = false
		var all := _lights()
		for p in pieces.values():
			p.face(all)
		flames.queue_redraw()
		lamps.render_target_update_mode = SubViewport.UPDATE_ONCE
		dry = maxf(0.05 if Piece.look == 1 else 0.033, lagging * 4.0 if lagging > 0.03 else 0.0)
		for v in [world, grain, paint] if Piece.look == 1 else [world]:
			v.render_target_update_mode = SubViewport.UPDATE_ONCE
	flipped += delta
	band.wind = absf(yaw - was) / maxf(delta, 0.001)
	if floorf(yaw / 0.35) != floorf(was / 0.35):  # 태엽 감기는 소리
		band.crank.play()
	was = yaw
	if absf(whirl) > 0.02 and not dragged:
		yaw += clampf(whirl, -9.0, 9.0) * delta
		whirl *= exp(-2.4 * delta)
		if absf(whirl) > 3.0:
			snow.stir(0.04)
		if absf(whirl) <= 0.02:
			changed.emit()
	if not dragged or held or flipped > 0.05:
		var step := minf(delta, 0.03)  # 화면이 느려도 용수철이 튀지 않게
		speed += (-lag * 160.0 - speed * 9.0) * step
		lag = (lag + speed * step).limit_length(size.x * 0.15)
	var r := rect()
	view.position = r.position + lag
	view.size = r.size
	snow.scale = r.size / S
	wick.scale = snow.scale
	stand.size = Vector2(r.size.x * 0.80, r.size.x * 0.80 * 210 / 760)
	stand.position = r.position + Vector2(r.size.x * 0.10, r.size.y * 0.915) + lag * 0.7


func _gui_input(event: InputEvent) -> void:
	var r := rect()
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		var p: Vector2 = (event.position - r.position) / r.size
		if event.pressed:
			from = event.position
			dragged = false
			held = null
			if tool == "김":
				fog.begin(p)
				return
			carry = lantern != "끔" and p.distance_to(_lamp()) < 0.09
			whirl = 0.0
			if aim:
				aim.kill()
			if carry:
				return
			for q in pieces.values():
				if q.hit(p * S) and (not held or q.z_index > held.z_index):
					held = q
		elif tool == "김" or carry:
			carry = false
			changed.emit()
		else:
			if not dragged and held:
				if tool == "색칠":
					places[held.id][3] = (int(places[held.id][3]) + 1) % Piece.HUES
					held.hue = places[held.id][3]
					held.setup(held.spec)
					changed.emit()
				else:
					tapped.emit(held.id)
			elif dragged:
				if not held and flipped > 0.12 and Engine.get_process_frames() - moved > 3:
					whirl = 0.0  # 멈췄다가 놓았다
				changed.emit()
			dragged = false
			held = null
	elif event is InputEventMouseMotion and event.button_mask & MOUSE_BUTTON_MASK_LEFT:
		if tool == "김":
			fog.extend((event.position - r.position) / r.size)
			return
		if carry:
			var to := Piece.ground("air", ((event.position - r.position) / r.size - Vector2(0.5, 0.5)).limit_length(0.46) + Vector2(0.5, 0.5), Piece.view("air", lamp, lampz, yaw)[1], yaw)
			lamp = to[0]
			lampz = to[1]
			wick.queue_redraw()
			Piece.stirred = true
			return
		if not dragged and event.position.distance_to(from) < 8:
			return
		if not dragged:
			turned = 0
			if held and (held.spec.zone in ["back", "ground"] or held.spec.on):
				held = null  # 바탕을 잡으면 유리째 돌린다
			if held:
				grip = held.seen
		dragged = true
		if held:
			grip += event.relative / r.size
			var to := Piece.ground(held.spec.zone, _keep(held.spec.zone, grip), held.near, yaw)
			held.spot = to[0]
			held.z = to[1]
			var rest_of: Array = places[held.id]
			places[held.id] = [held.spot.x, held.spot.y, rest_of[2], rest_of[3], rest_of[4], held.z]
		else:  # 빈 데를 끌면 돌아가고, 좌우로 빠르게 흔들거나 위아래로 흔들면 눈이 날린다
			var pull: float = event.relative.x / r.size.x
			yaw -= pull * 2.6
			whirl = -event.velocity.x / r.size.x * 2.6
			var side := signi(roundi(event.relative.x))
			if side and turned and side != turned and absf(event.velocity.x) > r.size.x * 0.8 or absf(event.relative.y) > absf(event.relative.x) and absf(event.velocity.y) > r.size.x * 1.2:
				lag = (lag + event.relative * 0.6).limit_length(r.size.x * 0.12)
				speed = event.velocity * 0.4
				shake(clampf(event.relative.length() / 40.0, 0.2, 0.9))
			if side:
				turned = side
			flipped = 0.0
			moved = Engine.get_process_frames()
