class_name Band extends Node
## 브금은 한 곡이다. 악기마다 따로 녹음한 것을 유리에 든 악기만큼 겹쳐 튼다

const PARTS := {"오르골": "musicbox", "피아노": "piano", "바이올린": "violin", "합창": "choir", "종": "bell", "썰매 방울": "sleigh", "북": "drum"}
const LOUD := -6.0  # 일곱이 다 겹쳐도 찌그러지지 않는 크기

var on: Array = []:  # 유리에 든 악기
	set(v):
		on = v
		mix()
var lead := "":  # 앞세운 악기. 비우면 다 같이. 유리에서 빠지면 저절로 물러난다
	set(v):
		lead = v
		mix()
var guest := ""  # 건드려서 잠깐 나선 악기. 유리에 없어도 부를 수 있다
var players := {}
var born := Time.get_ticks_msec()  # 곡이 시작한 때
var bow: Tween


func _ready() -> void:
	if OS.has_feature("web"):  # 고도 4.4의 웹판은 곡이 끝나면 처음이 아니라 틀기 시작한 자리로, 틈을 두고 돌아간다. 긴 곡은 브라우저가 이어 틀게 한다
		JavaScriptBridge.eval("(()=>{const p=AudioBufferSourceNode.prototype,s=p.start;p.start=function(...a){if(this.buffer&&this.buffer.duration>20)this.loop=true;return s.apply(this,a)}})()")


func solo(part: String) -> void:
	if not on:
		return
	guest = part
	mix()
	bow.chain().tween_interval(5.0)
	bow.chain().tween_callback(func():
		guest = ""
		mix.call_deferred())


func mix() -> void:
	if not on or not is_inside_tree():
		return
	var front := guest if guest else lead if lead in on else ""
	var want := on + ([front] if front and front not in on else [])
	for n in players:
		if n not in want:
			players[n].stop()
	if want.any(func(n): return not players.has(n) or not players[n].playing):
		for n in want:
			if not players.has(n):
				players[n] = AudioStreamPlayer.new()
				players[n].stream = load("res://snow/music/%s.ogg" % PARTS[n])
				players[n].volume_db = LOUD
				add_child(players[n])
				if OS.has_feature("web"):  # 웹은 처음 트는 곡을 푸느라 멈칫한다. 미리 풀어 두어야 악기끼리 안 어긋난다
					AudioServer.register_stream_as_sample(players[n].stream)
		var at := fmod((Time.get_ticks_msec() - born) / 1000.0, players[want[0]].stream.get_length())
		for n in want:  # 새로 온 악기에 맞춰 다 같이 다시 시작한다
			players[n].play(at)
	if bow:
		bow.kill()
	bow = create_tween().set_parallel()
	for n in players:
		bow.tween_property(players[n], "volume_db", LOUD + (0.0 if not front else 5.0 if n == front else -14.0), 0.6)
