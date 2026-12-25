class_name Band extends Node
## 브금은 한 곡이다. 악기마다 따로 녹음한 것을 유리에 든 악기만큼 겹쳐 튼다

const PARTS := {"오르골": "musicbox", "피아노": "piano", "바이올린": "violin", "합창": "choir", "종": "bell", "썰매 방울": "sleigh", "북": "drum"}
const SONG := "res://snow/music/song.ogg"  # 있으면 이 노래를 먼저 튼다
## 웹에서는 노래를 게임에 넣지 않고 index.html 옆의 song.mp3를 브라우저가 흘려 튼다. 5분짜리를 풀어서 들고 있으면 120MB가 넘는다.
## 폰은 손이 닿은 순간에만 소리를 틀게 해 주므로 누를 때마다 한 번 더 시도한다
const PAGE := """(()=>{const a=new Audio();a.loop=true;a.volume=.5;let want=false;
const go=()=>{want&&!document.hidden?a.src&&a.paused&&a.play().catch(()=>{}):a.pause()};
window.snowPlay=on=>{want=on;go()};window.snowHush=on=>{a.muted=on};
fetch(window.snowSong).then(r=>r.ok?r.blob():Promise.reject(r.status)).then(b=>{a.src=URL.createObjectURL(b);go()}).catch(e=>console.warn('노래를 못 가져옴',e));
for(const e of ['pointerup','touchend','keydown'])addEventListener(e,go,true);document.addEventListener('visibilitychange',go)})()"""
const LOUD := -6.0  # 일곱이 다 겹쳐도 찌그러지지 않는 크기

var on: Array = []:  # 유리에 든 악기
	set(v):
		on = v
		mix()
var lead := "노래" if has_song() else "":  # 앞세운 악기. "노래"면 악기 대신 노래를 튼다. 비우면 다 같이. 유리에서 빠지면 저절로 물러난다
	set(v):
		lead = v
		mix()
var guest := ""  # 건드려서 잠깐 나선 악기. 유리에 없어도 부를 수 있다
var players := {}
var born := Time.get_ticks_msec()  # 곡이 시작한 때
var bow: Tween


static func has_song() -> bool:
	return JavaScriptBridge.eval("!!window.snowSong") if OS.has_feature("web") else ResourceLoader.exists(SONG)


func hush(off: bool) -> void:
	AudioServer.set_bus_mute(0, off)
	if OS.has_feature("web"):
		JavaScriptBridge.eval("window.snowHush&&snowHush(%s)" % off)


func _ready() -> void:
	if OS.has_feature("web"):
		if has_song():
			JavaScriptBridge.eval(PAGE)
		# 고도 4.4의 웹판은 곡이 끝나면 처음이 아니라 틀기 시작한 자리로, 틈을 두고 돌아간다. 긴 곡은 브라우저가 이어 틀게 한다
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
	if bow:
		bow.kill()
	if OS.has_feature("web"):  # 폰에서는 크기를 못 바꿔서 켜고 끄기만 한다
		JavaScriptBridge.eval("window.snowPlay&&snowPlay(%s)" % (want.get("노래", -60.0) == 0.0))
		want.erase("노래")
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
				if OS.has_feature("web"):  # 웹은 처음 트는 곡을 푸느라 멈칫한다. 미리 풀어 두어야 악기끼리 안 어긋난다
					AudioServer.register_stream_as_sample(players[n].stream)
		for n in want:  # 새로 온 악기에 맞춰 다 같이 다시 시작한다
			players[n].play(fmod((Time.get_ticks_msec() - born) / 1000.0, players[n].stream.get_length()))
	if not want:
		return
	bow = create_tween().set_parallel()
	for n in want:
		bow.tween_property(players[n], "volume_db", LOUD + want[n], 0.6)
