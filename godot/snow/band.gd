class_name Band extends Node
## 브금은 한 곡이다. 악기마다 따로 녹음한 것을 유리에 든 악기만큼 겹쳐 튼다

const PARTS := {"오르골": "musicbox", "피아노": "piano", "바이올린": "violin", "합창": "choir", "종": "bell", "썰매 방울": "sleigh", "북": "drum"}
const SONG := "res://snow/music/song.ogg"  # 있으면 이 노래를 먼저 튼다
const LOUD := -6.0  # 일곱이 다 겹쳐도 찌그러지지 않는 크기

var on: Array = []:  # 유리에 든 악기
	set(v):
		on = v
		mix()
var lead := "노래" if ResourceLoader.exists(SONG) else "":  # 앞세운 악기. "노래"면 악기 대신 노래를 튼다. 비우면 다 같이. 유리에서 빠지면 저절로 물러난다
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


## 지금 들려야 할 것과 크기(LOUD에 더할 만큼)
func voices() -> Dictionary:
	if lead == "노래":  # 다른 곡이라 악기와 섞지 않는다. 악기를 건드리는 동안은 비켜 준다
		return {"노래": -60.0, guest: 5.0} if guest else {"노래": 0.0}
	var front := guest if guest else lead if lead in on else ""
	var out := {}
	for n in on + ([front] if front else []):
		out[n] = 0.0 if not front else 5.0 if n == front else -14.0
	return out


func mix() -> void:
	if not on or not is_inside_tree():
		return
	var want := voices()
	for n in players:
		if n not in want:
			players[n].stop()
	if want.keys().any(func(n): return not players.has(n) or not players[n].playing):
		if not players.values().any(func(p): return p.playing):
			born = Time.get_ticks_msec()  # 처음 트는 것이면 첫머리부터
		for n in want:
			if not players.has(n):
				players[n] = AudioStreamPlayer.new()
				players[n].stream = load(SONG if n == "노래" else "res://snow/music/%s.ogg" % PARTS[n])
				players[n].stream.loop = true
				players[n].volume_db = LOUD
				add_child(players[n])
				# shortcut: 웹은 곡을 통째로 풀어 메모리에 둔다(1분에 약 23MB). 몇 분짜리 노래를 넣으면 <audio>로 바꾼다
				if OS.has_feature("web"):  # 웹은 처음 트는 곡을 푸느라 멈칫한다. 미리 풀어 두어야 악기끼리 안 어긋난다
					AudioServer.register_stream_as_sample(players[n].stream)
		for n in want:  # 새로 온 악기에 맞춰 다 같이 다시 시작한다
			players[n].play(fmod((Time.get_ticks_msec() - born) / 1000.0, players[n].stream.get_length()))
	if bow:
		bow.kill()
	bow = create_tween().set_parallel()
	for n in want:
		bow.tween_property(players[n], "volume_db", LOUD + want[n], 0.6)
