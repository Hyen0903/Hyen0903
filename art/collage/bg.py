from kit import *
import os
def lugger():  # 오른쪽 큰 배: (원본색 그림, 오려 낸 모양)
    m = src(438144, (.01, .02, .99, .02 + .98 * 3807 / 3104 * 9 / 16), W, H)
    return m, cut(m, [LUG], 15, 25)[..., 3] * np.clip((.60 - cv2.GaussianBlur(lum(m), (0, 0), 1.2)) / .06, 0, 1)
LUG = [(1005, 0), (1095, 0), (1175, 40), (1245, 72), (1225, 110), (1190, 132), (1275, 128), (1240, 330), (1180, 480), (1135, 545), (1110, 590), (1075, 650), (960, 655), (885, 620), (870, 560), (890, 535), (925, 532), (930, 548), (986, 552), (996, 420), (1010, 270), (985, 255), (1020, 210), (1010, 60)]
def harbor():
    m, k = lugger(); n = night(m); hor = int(H * .435); g = lum(m)
    sea = grain(n, 437998, (.02, .62, .98, .97), .9); n[hor:] = sea[hor:]
    # 배 자리를 바다와 하늘로 메운다
    hole = cv2.dilate((k > .05).astype(np.uint8), np.ones((15, 15))); f = np.clip(cv2.GaussianBlur(hole.astype(np.float32), (0, 0), 4) * 1.4, 0, 1)[..., None]
    n[hor:] = (n * (1 - f) + np.roll(n, 430, 1) * f)[hor:]
    sky = night(src(436535, (.02, .03, .78, .03 + .76 * 3811 / 3016 * (hor + 30) / W), W, hor + 30))
    ship = np.clip((.50 - g) / .12, 0, 1); far = np.clip((np.maximum(cv2.GaussianBlur(g, (0, 0), 26), .55) - g - .10) / .10, 0, 1)
    ship = np.maximum(ship, far) * (1 - f[..., 0]); fade = np.clip((hor - np.arange(H)[:, None]) / 9, 0, 1); q = (ship * fade + 1 - fade)[:hor + 30, :, None]
    n[:hor + 30] = n[:hor + 30] * q + sky * (1 - q)
    # 앞은 물감, 뒤는 연필
    e = np.clip((1010 - np.arange(W)[None] + noise(10) * 16) / 5, 0, 1)[..., None]
    b = (np.clip(night(m) * 1.25, 0, 1) * e + lit(pencil(np.clip(m * 1.5, 0, 1), .8), .95) * (1 - e)); n = n * (1 - k[..., None]) + b * k[..., None]
    r = np.zeros((H, W), np.uint8)  # 비
    for _ in range(170):
        x, y, l = rng.integers(0, W + 120), rng.integers(-20, H), rng.integers(14, 46); cv2.line(r, (x, y), (int(x - l * .42), int(y + l)), int(rng.integers(90, 230)), int(rng.integers(1, 4)), cv2.LINE_AA)
    r = (cv2.GaussianBlur(r, (0, 0), .7) / 255. * (.75 + .25 * noise(1.5)))[..., None].clip(0, 1) * .75
    return (n * (1 - r) + np.array([.80, .88, 1], np.float32) * r).astype(np.float32)
def frame(c, i, box, x, y, w, rot, part=1.0, h=None):  # 기대 놓은 그림. part 오른쪽은 연필
    a = src(i, box, w, h); hh = a.shape[0]; s = pencil(a); e = np.clip((part * w + noise(9, hh, w) * 14 - np.arange(w)[None]) / 5, 0, 1)[..., None]
    a = lit(a, 1.05) * e + lit(s, .88) * (1 - e); a[:3] = a[-3:] = .25; a[:, :3] = a[:, -3:] = .25
    return put(c, a, x, y, rot, shadow=.75)
def room():  # 빈 방. room.webp는 이걸 strokes.py로 다시 그린 것
    a = np.asarray(Image.open('src/441933.jpg').convert('RGB').resize((960, 766), Image.LANCZOS), np.float32) / 255
    a = a[24:744, 12:950]; pad = W - a.shape[1]; a = np.hstack([np.pad(a[:, :190], ((0, 0), (pad, 0), (0, 0)), 'symmetric')[:, :pad], a])
    a = np.clip((a - .06) * 1.75, 0, 1); l = lum(a)[..., None]; n = night(l + (a - l) * .25, keep=.35, gain=1.2)
    n = grain(n, 437998, (.03, .04, .75, .26), .55)
    return n
def attic():
    n = np.asarray(Image.open(os.path.join(os.path.dirname(__file__), 'room.webp')).convert('RGB'), np.float32) / 255
    n = n * .5 + night(n, .9) * .5
    n = frame(n, 436524, (.03, .04, .97, .96), 20, 330, 330, 6, .55)
    n = frame(n, 436533, (.03, .04, .97, .96), 205, 420, 250, -7, .4)
    return n
def forest(moon=True):
    n = night(src(437125, (.03, .16, .97, .76), W, H) if MONET else src(436535, (.02, .13, .98, .13 + .96 * 3811 / 3016 * 9 / 16), W, H))[:, ::-1].copy(); c = n
    t = ready('cypress'); t = np.dstack([night(t[..., :3], .5) * .75, t[..., 3]])
    t[..., 3] *= np.clip((t.shape[0] - np.arange(t.shape[0])[:, None] - 22 + noise(7, *t.shape[:2]) * 12) / 8, 0, 1)
    for x, y, w in ((330, 250, 120), (905, 250, 150), (500, 300, 90), (1050, 130, 235)): c = put(c, t if x % 4 else t[:, ::-1], x, y, size=w)
    if not moon: return c
    r = 78; yy, xx = np.mgrid[:200, :200] - 100; d = np.hypot(xx, yy) + noise(6, 200, 200) * 1.3
    p = np.dstack([paper(200, 200) * .98, np.clip((r - d) / 1.5, 0, 1)]); k = ink(336318, (.35, .55, .55, .8), 200, 200); k[..., 3] *= p[..., 3] * .35
    c = put(c, p, 540, 40, shadow=.9); return over(c, put(blank(), k, 540, 40))

# 2, 3장: 남의 그림. (작품, 위, 아래, 왼쪽 여백, 오른쪽 여백, 밝게, 금색으로 남길 정도)
ROOMS = {'wave': (45434, .05, .888, 0, 0, 1, .12), 'harvest': (435809, .2, .97, 0, 0, 1.05, .8), 'vanitas': (435904, .08, .92, 0, 0, 1.75, .75),
    'shore': (437133, .05, .905, 130, 50, 1.15, .75), 'show': (437654, .008, .85, 0, 0, 1.6, .9), 'cards': (435868, .015, .72, 0, 0, 1.05, .7)}
def day(n):  # 원래 색 그대로
    i, y0, y1, left, right, k, _ = ROOMS[n]; w = W - left - right; a = src(i, (.012, y0, .988, y1), w); a = a[:H] if a.shape[0] >= H else src(i, (.012, y0, .988, y1), w, H)
    if left: a = widen(widen(a, left)[:, ::-1], right)[:, ::-1]
    return np.clip(a * k, 0, 1)
def widen(a, w, hor=292, m=24):  # 왼쪽을 w만큼 넓힌다. 그냥 비추면 만화경이 되니 수평선 아래를 늘려 비추고 이음매를 섞는다
    b = cv2.resize(a[:, m:m + int(w * .7)], (w + m, H))[:, ::-1]; b = np.vstack([b[:hor], cv2.resize(b[hor:hor + int((H - hor) / 1.3)], (w + m, H - hor))])
    t = np.linspace(0, 1, m)[None, :, None]; return np.hstack([b[:, :w], b[:, w:] * (1 - t) + a[:, :m] * t, a[:, m:]]).astype(np.float32)
def room_at_night(n):
    a = day(n)
    if n == 'wave':  # 종이색 하늘만 어둡게
        _, l = cv2.connectedComponents(cv2.erode((cv2.GaussianBlur(lum(a), (0, 0), 1.5) > .74).astype(np.uint8), np.ones((5, 5)))); sky = np.isin(l, [l[150, 1000], l[60, 250]]) & (l > 0)
        a = a * (1 - soft(cv2.dilate(sky.astype(np.uint8), np.ones((9, 9))), 2)[..., None] * np.linspace(.62, .35, H)[:, None, None])
    return night(a, ROOMS[n][-1])
wave, harvest, vanitas, shore, show, cards = (lambda n=n: room_at_night(n) for n in ROOMS)
