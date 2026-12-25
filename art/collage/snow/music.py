"""브금을 악기마다 따로 연주해 녹음한다. python music.py MuseScore_General_Full.sf3 ../../../godot/snow/music  (fluidsynth, ffmpeg, numpy 필요)
곡은 '고요한 밤'(그루버, 1818), 소리는 MuseScore General 사운드폰트(MIT). 모두 길이가 같아서 한꺼번에 틀면 박자가 맞고, 끝과 처음이 이어진다."""
import sys, subprocess, tempfile, struct, pathlib, numpy as np
BANK, OUT = sys.argv[1], pathlib.Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
BEAT, R = .56, 32000
TUNE = [(67, 1.5), (69, .5), (67, 1), (64, 3)] * 2 + [(74, 2), (74, 1), (71, 3), (72, 2), (72, 1), (67, 3)] + [(69, 2), (69, 1), (72, 1.5), (71, .5), (69, 1), (67, 1.5), (69, .5), (67, 1), (64, 3)] * 2 + [
    (74, 2), (74, 1), (77, 1.5), (74, .5), (71, 1), (72, 3), (76, 3), (72, 1), (67, 1), (64, 1), (67, 1.5), (65, .5), (62, 1), (60, 6)]
BARS = 'CCCCGGCCFFCCFFCCGGCCCGCCFCGC'  # 마지막 넉 마디는 숨 고르기
CHORD = {'C': (48, 52, 55), 'F': (53, 57, 60), 'G': (55, 59, 65)}
END = len(BARS) * 3
tune, t = [], 0
for n, d in TUNE: tune.append((t, n, d)); t += d

def box():
    for t, n, d in tune: yield t, n + 12, d, 96
    for i, c in enumerate(BARS):
        r, m, h = CHORD[c]
        for k, n in enumerate((r, h, m + 12) if i < 24 else (h + 12, m + 24, r + 24)): yield i * 3 + k, n + 12, 1, 46 - 4 * k
def piano():
    for t, n, d in tune: yield t, n, d, 70
    for i, c in enumerate(BARS):
        r, m, h = CHORD[c]
        yield i * 3, r - 12, 3, 60
        for k in (1, 2): yield i * 3 + k, m, 1, 38; yield i * 3 + k, h, 1, 40
        if i % 4 == 3:  # 노래가 쉬는 마디에 대답한다
            for k, n in enumerate((r + 12, m + 12, h + 12, r + 24, m + 24)): yield i * 3 + .5 + k * .5, n, 1, 50
def violin():
    for t, n, d in tune: yield t, n, d * 1.02, 74
    for t, n in ((75, 64), (78, 62), (81, 60)): yield t, n, 3, 56
def drum():
    for i in range(len(BARS)):
        yield i * 3, 36, .5, 58
        for k in (1, 2): yield i * 3 + k, 38, .5, 40
        if i % 8 == 7:
            for k in range(4): yield i * 3 + 2 + k / 4, 38, .2, 26 + k * 6
def bell():
    for i, c in enumerate(BARS):
        if i % 2 == 0: yield i * 3, CHORD[c][0] + (12 if c == 'C' else 0), 5, 62 if i % 4 == 0 else 44
def sleigh():
    for i in range(END): yield i, 83, .4, 70 if i % 3 == 0 else 44
def choir():
    for t, n, d in tune: yield t, n, d * 1.02, 66
    i = 0
    while i < len(BARS):
        n = i
        while n < len(BARS) and BARS[n] == BARS[i] and n - i < 4: n += 1
        for p in CHORD[BARS[i]]: yield i * 3, p, (n - i) * 3, 44
        i = n

#        이름: 연주, 악기 번호(음수면 타악기), 크기
PARTS = {'오르골': ('musicbox', box, 10, .50), '피아노': ('piano', piano, 0, .34), '바이올린': ('violin', violin, 40, .26), '북': ('drum', drum, -41, .17), '종': ('bell', bell, 14, .18), '썰매 방울': ('sleigh', sleigh, -1, .09), '합창': ('choir', choir, 52, .24)}

def midi(notes, prog):  # 같은 곡을 두 번 이어 적는다. 둘째 판에는 첫째 판의 여운이 남아 있다
    ch = 9 if prog < 0 else 0; ev = [(0, 0, bytes([0xC0 | ch, -prog - 1 if prog < 0 else prog]))]
    for turn in (0, END):
        for t, n, d, v in notes: ev += [(round((t + turn) * 480), 2, bytes([0x90 | ch, n, v])), (round((t + turn + d) * 480) - 2, 1, bytes([0x80 | ch, n, 0]))]
    ev.sort(key=lambda e: e[:2]); out, last = b'\0\xff\x51\x03' + round(BEAT * 1e6).to_bytes(3, 'big'), 0
    for t, _, m in ev:
        d, last = t - last, t; s = bytes([d & 127])
        while d := d >> 7: s = bytes([d & 127 | 128]) + s
        out += s + m
    out += b'\0\xff\x2f\0'; return b'MThd' + struct.pack('>IHHH', 6, 0, 1, 480) + b'MTrk' + struct.pack('>I', len(out)) + out

for name, (file, play, prog, peak) in PARTS.items():
    with tempfile.NamedTemporaryFile(suffix='.mid') as f:
        f.write(midi(list(play()), prog)); f.flush()
        raw = subprocess.run(['fluidsynth', '-niq', '-g', '.6', '-r', str(R), '-O', 'float', '-T', 'raw', '-F', '-', BANK, f.name], capture_output=True, check=True).stdout
    y = np.frombuffer(raw[:len(raw) // 8 * 8], '<f4').reshape(-1, 2).mean(1); n = round(END * BEAT * R); y = y[n:2 * n]; assert len(y) == n and abs(y).max() > .001, name
    y = y / np.sqrt((y ** 2).mean()) * .12 * peak * 2; y = np.tanh(y / .8) * .8
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(R), '-ac', '1', '-i', '-', '-c:a', 'libvorbis', '-q:a', '1' if name == '오르골' else '0', OUT / f'{file}.ogg'], input=y.astype('<f4').tobytes(), check=True)
    print(name, f'{len(y) / R:.2f}초, 최대 {abs(y).max():.2f}, {(OUT / (file + ".ogg")).stat().st_size // 1024}KB')
