"""브금을 악기마다 따로 연주해 녹음한다. python music.py MuseScore_General_Full.sf3 ../../../godot/snow/music  (fluidsynth, ffmpeg, numpy 필요)
곡은 '고요한 밤'(그루버, 1818), 소리는 MuseScore General 사운드폰트(MIT). 첫째 절은 원래 화음, 둘째 절은 쓸쓸하게 다시 짠 화음이다.
가락과 화음을 맡은 악기는 두 절(56마디), 박자를 맡은 악기는 그 절반을 되풀이한다. 한꺼번에 틀면 박자가 맞고, 끝과 처음이 이어진다."""
import sys, subprocess, tempfile, struct, pathlib, json, numpy as np
BANK, OUT = sys.argv[1], pathlib.Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
BEAT, R = .58, 32000
TUNE = [(67, 1.5), (69, .5), (67, 1), (64, 3)] * 2 + [(74, 2), (74, 1), (71, 3), (72, 2), (72, 1), (67, 3)] + [(69, 2), (69, 1), (72, 1.5), (71, .5), (69, 1), (67, 1.5), (69, .5), (67, 1), (64, 3)] * 2 + [
    (74, 2), (74, 1), (77, 1.5), (74, .5), (71, 1), (72, 3), (76, 3), (72, 1), (67, 1), (64, 1), (67, 1.5), (65, .5), (62, 1), (60, 6)]
CHORD = {'C': (48, 55, 60, 64), 'C9': (48, 55, 62, 64), 'CE': (52, 55, 60, 67), 'G': (43, 55, 59, 62), 'G7': (43, 53, 59, 62), 'Gs': (43, 55, 60, 62), 'F': (41, 57, 60, 65), 'FM': (41, 57, 60, 64), 'F9': (41, 57, 60, 67), 'Am': (45, 55, 60, 64), 'Em': (40, 55, 59, 62), 'Dm': (50, 57, 60, 65), 'Dm9': (50, 57, 60, 64)}
A = 'C C9 C C9 G G7 C C9 F F C C9 F F C C9 G G7 C C C G7 C C9'.split(); B = 'Am Em FM CE Dm Em Am C9 FM Dm CE Am FM Dm Em Am Dm9 G7 Am FM C G7 F9 C9'.split()
BARS = A + 'FM CE Dm Gs'.split() + B + 'FM Em Dm Gs'.split(); LONG = len(BARS) * 3; SHORT = LONG // 2
REST1 = [(0, 76, 1), (1, 72, 1), (2, 67, 1), (3, 74, 1.5), (4.5, 72, .5), (5, 67, 1), (6, 69, 1), (7, 72, 1), (8, 65, 1), (9, 67, 3)]
REST2 = [(0, 72, 1.5), (1.5, 69, 1.5), (3, 71, 3), (6, 69, 1.5), (7.5, 65, 1.5), (9, 67, 2), (11, 62, 1)]
one, t = [], 0
for n, d in TUNE: one.append((t, n, d)); t += d
assert t == 72 and len(BARS) == 56
song = [(t, n, d, 0) for t, n, d in one] + [(72 + t, n, d, 1) for t, n, d in REST1] + [(84 + t, n, d, 2) for t, n, d in one] + [(156 + t, n, d, 3) for t, n, d in REST2]
second = lambda i: 28 <= i < 52

def box():
    for t, n, d, part in song:
        yield t, n + 12, d, 96 if part in (0, 2) else 80
        if part == 2 and d >= 1.5: yield t + 1, n + 24, d - 1, 42  # 메아리
    for i, c in enumerate(BARS):
        _, a, b, h = CHORD[c]
        for k, n in enumerate((a, b, h, a + 12, h, b) if second(i) else (a, b, h)): yield i * 3 + k * (.5 if second(i) else 1), n + 12, 1, 44 - 2 * k
def piano():
    for t, n, d, part in song:
        yield t, n, d, 74 if part in (0, 2) else 62
        if part == 2: yield t, n + 12, d, 46
    for i, c in enumerate(BARS):
        r, a, b, h = CHORD[c]; yield i * 3, r - (12 if r > 47 else 0), 3, 56
        for k, n in enumerate((r, a, b, h, b, a) if second(i) else (a, b, h)): yield i * 3 + (k * .5 if second(i) else .5 + k * .75), n, 1.6, 36 + (k == 3) * 6
def violin():
    for t, n, d, part in song:
        yield t, n, d * 1.03, 76 if part in (0, 2) else 60
        if part == 2 and d >= 1: yield t, max(p for p in [x + o for x in CHORD[BARS[int(t // 3)]][1:] for o in (0, 12)] if p < n - 2), d, 46  # 아래 성부
def choir():
    for t, n, d, part in song: yield t, n, d * 1.03, (64 if part == 0 else 74 if part == 2 else 50)
    i = 0
    while i < len(BARS):
        j = i
        while j < len(BARS) and BARS[j] == BARS[i]: j += 1
        for p in CHORD[BARS[i]][1:]: yield i * 3, p, (j - i) * 3, 46
        i = j
def bell():  # 두 절에 다 어울리는 음만 친다
    for i in range(0, 28, 2):
        both = {p % 12 for p in CHORD[BARS[i]]} & {p % 12 for p in CHORD[BARS[i + 28]]}
        yield i * 3, 60 + min(both, key=lambda p: (p != CHORD[BARS[i]][0] % 12, p)), 5, 62 if i % 4 == 0 else 46
def sleigh():
    for i in range(SHORT):
        yield i, 83, .4, 70 if i % 3 == 0 else 44
        if i % 12 > 8: yield i + .5, 83, .3, 32
def drum():
    for i in range(28):
        yield i * 3, 36, .5, 58
        for k in (1, 2): yield i * 3 + k, 38, .5, 40
        if i % 8 == 7:
            for k in range(4): yield i * 3 + 2 + k / 4, 38, .2, 26 + k * 6

#        이름: 파일, 연주, 악기 번호(음수면 타악기), 크기, 길이
PARTS = {'오르골': ('musicbox', box, 10, .50, LONG), '피아노': ('piano', piano, 0, .36, LONG), '바이올린': ('violin', violin, 40, .27, LONG), '합창': ('choir', choir, 52, .25, LONG), '종': ('bell', bell, 14, .18, SHORT), '썰매 방울': ('sleigh', sleigh, -1, .09, SHORT), '북': ('drum', drum, -41, .17, SHORT)}
warp = lambda t: t + .11 * np.sin(2 * np.pi * t / 12)  # 네 마디마다 조금 밀고 당긴다. 모두 같이 움직인다

def midi(notes, prog, end, rng, turns=2):  # 같은 곡을 두 번 이어 적는다. 둘째 판에는 첫째 판의 여운이 남아 있다
    ch = 9 if prog < 0 else 0; ev = [(0, 0, bytes([0xC0 | ch, -prog - 1 if prog < 0 else prog]))]; human = [(.04 + np.clip(rng.normal(0, .010), -.03, .03), rng.normal(0, 3)) for _ in notes]
    for turn in range(turns):
        for (t, n, d, v), (late, hard) in zip(notes, human):
            bar = t / 3 % 28; v = v * (.90 + .14 * np.sin(np.pi * (bar % 8) / 8)) * (1.08 if 16 <= bar < 22 else 1) + hard  # 악구마다 부풀었다 가라앉는다
            on = max(0, warp(t) + late + turn * end); ev += [(round(on * 480), 2, bytes([0x90 | ch, n, int(np.clip(v, 8, 120))])), (round((on + d) * 480) - 2, 1, bytes([0x80 | ch, n, 0]))]
    ev.sort(key=lambda e: e[:2]); out, last = b'\0\xff\x51\x03' + round(BEAT * 1e6).to_bytes(3, 'big'), 0
    for t, _, m in ev:
        d, last = t - last, t; s = bytes([d & 127])
        while d := d >> 7: s = bytes([d & 127 | 128]) + s
        out += s + m
    out += b'\0\xff\x2f\0'; return b'MThd' + struct.pack('>IHHH', 6, 0, 1, 480) + b'MTrk' + struct.pack('>I', len(out)) + out

def play(score):
    with tempfile.NamedTemporaryFile(suffix='.mid') as f:
        f.write(score); f.flush()
        raw = subprocess.run(['fluidsynth', '-niq', '-g', '.6', '-r', str(R), '-o', 'synth.reverb.active=1', '-o', 'synth.reverb.room-size=.72', '-o', 'synth.reverb.level=.55', '-o', 'synth.reverb.damp=.35', '-O', 'float', '-T', 'raw', '-F', '-', BANK, f.name], capture_output=True, check=True).stdout
    return np.frombuffer(raw[:len(raw) // 8 * 8], '<f4').reshape(-1, 2)
def write(file, y, q): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(R), '-ac', '2', '-i', '-', '-c:a', 'libvorbis', '-q:a', q, OUT / f'{file}.ogg'], input=y.astype('<f4').tobytes(), check=True)

def record(name):
    file, part, prog, loud, end = PARTS[name]; y = play(midi(list(part()), prog, end, np.random.default_rng(len(file)))); n = round(end * BEAT * R); y = y[n:2 * n]; assert len(y) == n and abs(y).max() > .001, name
    y = y / np.sqrt((y ** 2).mean()) * .24 * loud; y = np.tanh(y / .8) * .8; write(file, y, '1' if name == '오르골' else '0')
    return f'{name} {len(y) / R:.2f}초, 최대 {abs(y).max():.2f}, {(OUT / (file + ".ogg")).stat().st_size // 1024}KB'
if __name__ == '__main__':
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as pool: print('\n'.join(pool.map(record, PARTS)))
    y = play(midi([(0, 84, 2, 100)], 10, 4, np.random.default_rng(1), 1))[:int(R * 2.2)]; y = y / abs(y).max() * .5; y[-R // 4:] *= np.linspace(1, 0, R // 4)[:, None]; write('note', y, '1')  # 재료가 울리는 한 음(도)
    (OUT / 'chords.json').write_text(json.dumps({'beat': BEAT, 'bars': [[p + 12 for p in CHORD[c][1:]] for c in BARS]}))
