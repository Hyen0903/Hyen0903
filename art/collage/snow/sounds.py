"""효과음을 만든다. python sounds.py ../../../godot/snow/sounds  (numpy와 ffmpeg 필요). 브금은 music.py가 만든다"""
import sys, subprocess, pathlib, numpy as np
R = 32000; rng = np.random.default_rng(3); out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
T = lambda s: np.arange(int(R * s)) / R
def tone(f, s, parts, decay, attack=.004): t = T(s); return sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * decay * (1 + .5 * i)) for i, (k, a) in enumerate(parts)) * np.minimum(t / attack, 1)
def hiss(s, lo, hi): n = int(R * s); f = np.fft.rfftfreq(n, 1 / R); x = np.fft.rfft(rng.standard_normal(n)); y = np.fft.irfft(x * np.exp(-((f - (lo + hi) / 2) / ((hi - lo) / 2 + 1)) ** 2), n); return y / abs(y).max()
def mix(s, *at):
    y = np.zeros(int(R * s))
    for w, a in at: i = int(R * w); a = a[:len(y) - i]; y[i:i + len(a)] += a
    return y
BOX = [(1, 1), (3.0, .22), (6.2, .08)]; hz = lambda n: 440 * 2 ** ((n - 69) / 12)
def chirp(a, b, s): t = T(s); return np.sin(2 * np.pi * np.cumsum(np.linspace(a, b, len(t))) / R) * np.sin(np.pi * t / s) ** .7
S = {
    '똑똑': mix(.8, *[(d, tone(210, .2, [(1, 1), (2.7, .5)], 34)) for d in (0, .22)]),
    '새': mix(1.2, *[(d, chirp(3200, 4300, .09) * .8) for d in (0, .13, .26)], (.5, chirp(4500, 2900, .22)), (.8, chirp(4500, 2900, .22))),
    '기적': sum(np.sin(2 * np.pi * f * T(1.8)) for f in (311, 370, 466)) * np.minimum(T(1.8) / .1, 1) * np.minimum((1.8 - T(1.8)) / .4, 1) * .4 + hiss(1.8, 600, 2400) * .12 * np.minimum((1.8 - T(1.8)) / .5, 1),
    '째깍': mix(2.1, *[(i * .5, tone(2100 if i % 2 else 1700, .06, [(1, 1), (2.3, .5)], 90)) for i in range(4)]),
    '반짝': mix(1.4, *[(i * .07, .7 * tone(hz(n), 1.0, BOX, 5)) for i, n in enumerate((84, 88, 91, 96))]),
    '바람': hiss(2.2, 200, 900) * np.sin(np.pi * T(2.2) / 2.2) ** 1.5,
    '물': mix(1.6, *[(i * .11 + rng.uniform(0, .05), chirp(rng.uniform(500, 900), rng.uniform(1000, 1600), .09) * rng.uniform(.3, .8)) for i in range(12)]) + hiss(1.6, 400, 1500) * .14 * np.sin(np.pi * T(1.6) / 1.6),
    '불': mix(2, *[(rng.uniform(0, 1.8), hiss(.05, 1500, 6000) * np.exp(-T(.05) * 90) * rng.uniform(.3, 1)) for _ in range(26)]) + hiss(2, 60, 300) * .25 * np.sin(np.pi * T(2) / 2),
    '태엽': mix(.07, (0, tone(2500, .05, [(1, 1), (2.3, .5)], 110))),
    '착': mix(.22, (0, hiss(.12, 900, 5200) * np.exp(-T(.12) * 45)), (0, .6 * tone(150, .16, [(1, 1)], 40))),
    '딩': mix(1.6, (0, tone(hz(76), 1.4, BOX, 3)), (.12, tone(hz(83), 1.4, BOX, 3))),
}
NAME = {'똑똑': 'knock', '새': 'bird', '기적': 'whistle', '째깍': 'tick', '반짝': 'glint', '바람': 'wind', '물': 'water', '불': 'fire', '딩': 'chime', '착': 'stick', '태엽': 'crank'}
for n, y in S.items():
    y = y / abs(y).max() * .7; y[-800:] *= np.linspace(1, 0, 800)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(R), '-ac', '1', '-i', '-', '-c:a', 'libvorbis', '-q:a', '3', out / f'{NAME[n]}.ogg'], input=y.astype(np.float32).tobytes(), check=True)
