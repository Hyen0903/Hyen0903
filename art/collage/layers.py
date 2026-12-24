from kit import *
import bg, kit, sys
from concurrent.futures import ProcessPoolExecutor
L, G = {}, sys.argv[1]
# 조각들을 배경과 같은 달빛(군청, 금색, 종이색)으로 묶는 정도. 튀는 것일수록 세게
TONE = {**dict.fromkeys('coat wet wall seep drawer net lighthouse'.split(), .85), 'lamp': .2, 'gray': 0, 'blur': 0, 'moon': 0}
def layer(f): L[f.__name__.rstrip('_')] = f; return f
R = lambda n: np.random.default_rng(n)
def tex(i, box, w, h, k=1.0): return lit(src(i, box, int(w), int(h)), k)
SKY, TEAL, GREEN, YEL, WHEAT = (436535, (.05, .05, .45, .25)), (436524, (.02, .03, .35, .2)), (459123, (.75, .55, .97, .8)), (459123, (.05, .05, .27, .2)), (436535, (.25, .87, .75, .97))
def bristle(w, h, seed=0, rag=.22):  # 넓은 붓이 한 번 지나간 모양
    r = R(seed); y = np.linspace(-1, 1, h)[:, None]; x = np.linspace(0, 1, w)[None]
    e0, e1 = (cv2.GaussianBlur(r.standard_normal((h, 1)), (1, 5), 1.2) * rag * .35 for _ in 'ab')
    hair = cv2.GaussianBlur(r.standard_normal((h, w)), (0, 0), sigmaX=w / 9, sigmaY=1.1); hair /= hair.std()
    m = np.clip((x - .05 - np.abs(e0)) * w / 6, 0, 1) * np.clip((.97 - np.abs(e1) - x) * w / 6, 0, 1) * np.clip((1 - np.abs(y) ** 3 + r.standard_normal() * .02) * 5, 0, 1)
    return (m * np.clip(1.5 - x * .9 + hair * .55 * x, 0, 1)).astype(np.float32)
def dab(c, t, x, y, w, h, rot=0, seed=0, k=1.0, shadow=.35): return put(c, np.dstack([tex(*t, w, h, k), bristle(w, h, seed)]), x, y, rot, shadow=shadow)
def torn(x, amp=26, seed=1):  # x 오른쪽이 흰 종이
    r = R(seed); e = sum(cv2.GaussianBlur(r.standard_normal((H, 1)), (1, 0 + 2 * int(s * 3) + 1), 0, None, s) * a for s, a in ((40, amp * 6), (9, amp * 1.4), (2, 5)))
    d = np.arange(W)[None] - x - e; p = paper(W, H) * (1 - .10 * np.exp(-np.clip(d, 0, 99) / 7))[..., None]; m = np.clip(d + .5, 0, 1).astype(np.float32)
    c = blank(); c[..., :3] = [.02, .03, .1]; c[..., 3] = np.clip(cv2.GaussianBlur(m, (0, 0), 9) * .8, 0, 1); return over(c, np.dstack([p, m]).astype(np.float32))
def polar(t, r, inner=0):  # 결을 둥글게 감는다
    yy, xx = np.mgrid[:2 * r, :2 * r].astype(np.float32) - r; d = np.hypot(xx, yy); h, w = t.shape[:2]; th = (np.arctan2(yy, xx) / np.pi + 1) / 2
    return cv2.remap(np.hstack([t, t[:, ::-1]]).astype(np.float32), (th * (2 * w - 1)).astype(np.float32), np.clip(d / r * (h - 1), 0, h - 1).astype(np.float32), cv2.INTER_LINEAR), d
def sun(c, x=1010, y=128):
    r = 300; t, d = polar(tex(*WHEAT, 900, r, 1.45), r); n = noise(5, 2 * r, 2 * r); yy, xx = np.mgrid[:2 * r, :2 * r] - r; a = np.arctan2(yy, xx)
    ray = .5 + .5 * np.sin(a * 22 + n * .5); m = np.clip((r * (.52 + .30 * ray) - d + n * 7) / 60, 0, 1) * .92; t = t * .45 + np.array([1, .78, .26]) * .55 * (.7 + .6 * lum(t)[..., None])
    c = over(c, glow(x, y, 560, (1, .72, .30), .42)); c = put(c, np.dstack([t, m]).astype(np.float32), x - r, y - r)
    q, d2 = polar(grain(tex(*YEL, 700, 92, 1.12), *WHEAT, 1.8), 92); q = q * (1 - .45 * np.clip(d2 / 84, 0, 1)[..., None] ** 3 * np.array([.1, .55, .6])) * np.array([1.12, 1.0, .9]); return put(c, np.dstack([q, np.clip((82 - d2 + noise(4, 184, 184) * 2) / 2, 0, 1)]).astype(np.float32), x - 92, y - 92, shadow=.4)
def glow(x, y, r, col, k):
    yy, xx = np.mgrid[:H, :W]; d = np.hypot(xx - x, yy - y) / r; g = blank(); g[..., :3] = col; g[..., 3] = np.clip(1 - d, 0, 1) ** 1.8 * k; return g
def stroke(pts, w, col=(.07, .07, .2), seed=0):  # 펜이나 붓으로 그은 선
    c = blank(); m = np.zeros((H, W), np.float32); r = R(seed); P = np.array(pts, np.float32); n = 90; q = []
    for i in range(len(P) - 1):  # Catmull-Rom
        a, b, d, e = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for t in np.linspace(0, 1, n, endpoint=False): q.append(.5 * ((2 * b) + (d - a) * t + (2 * a - 5 * b + 4 * d - e) * t * t + (3 * b - a - 3 * d + e) * t ** 3))
    v = cv2.GaussianBlur(r.standard_normal((len(q), 1)), (1, 61), 14); v = v / v.std() * .22 + 1
    for a, b, k in zip(q, q[1:], v[:, 0]): cv2.line(m, tuple(int(z * 8) for z in a), tuple(int(z * 8) for z in b), 1, max(1, round(w * k)), cv2.LINE_AA, 3)
    c[..., :3] = col; c[..., 3] = np.clip(m * (1.02 + noise(1.2) * .12), 0, 1); return c

arm = np.asarray(Image.open('cutout/arm.png'), np.float32) / 255; onlyhand = np.asarray(Image.open('cutout/hand.png'), np.float32)[..., 3] / 255
def hand(a): return put(blank(), a, -112, 222, -58, size=480, shadow=.55)
@layer
def keep(): return hand(np.dstack([lit(pencil(arm[..., :3], .85), 1.12), arm[..., 3]]))
@layer
def trim():
    p = lit(pencil(arm[..., :3], .85), 1.12); return hand(np.dstack([np.where(onlyhand[..., None] > .5, p, arm[..., :3]), arm[..., 3]]))
@layer
def paint():  # 서툰 손: 색이 튀고 검지가 조금 길다
    h, w = arm.shape[:2]; tip = np.dstack([arm[..., :3], arm[..., 3] * poly([(140, 60), (215, 90), (262, 140), (222, 190), (150, 130)], 1, w, h)]); c = np.zeros((h + 80, w + 80, 4), np.float32)
    for k in (48, 32, 16):
        b = np.zeros_like(c); y, x = 80 - int(k * .63), 80 - int(k * .78); b[y:y + h, x:x + w] = tip[:c.shape[0] - y, :c.shape[1] - x]; c = over(c, b)
    b = np.zeros_like(c); b[80:, 80:] = arm; c = over(c, b); g = c[..., :3]; c[..., :3] = np.clip((g - .5) * 1.12 + .5 + [.04, -.02, -.02], 0, 1); return put(blank(), c, -146, 180, -58, size=524, shadow=.55)
@layer
def ask(): return hand(np.dstack([np.clip(lum(arm)[..., None] * [1.18, .98, .80] * .75 + arm[..., :3] * [.42, .33, .55] + .03, 0, 1) * onlyhand[..., None] + arm[..., :3] * (1 - onlyhand[..., None]), arm[..., 3]]))

SELF = [(x * 556 / 440, y * 556 / 440) for x, y in [(0,150),(20,112),(60,105),(125,100),(150,40),(200,20),(270,35),(320,80),(350,105),(420,140),(440,195),(435,240),(400,262),(345,262),(325,262),(318,300),(350,330),(390,370),(425,400),(440,430),(440,528),(0,528),(0,440),(30,400),(60,370),(120,330),(150,310),(135,270),(130,210),(60,185),(10,170)]]
def bust():
    a = np.asarray(Image.open('cutout/self.png').convert('RGB'), np.float32) / 255; h, w = a.shape[:2]; return np.dstack([a, poly(SELF, 1.2, w, h)])
@layer
def painter():
    a = bust(); a[..., :3] = lit(a[..., :3], 1.02); return put(blank(), a, 268, 372, size=292, shadow=.6)
@layer
def raincoat():  # 옷과 모자만 남은 사람
    a = bust(); h, w = a.shape[:2]; l = lum(a)[..., None]; f = poly([(x * 556 / 440, y * 556 / 440) for x, y in [(118,172),(200,158),(300,162),(330,215),(322,262),(316,300),(262,362),(205,425),(160,350),(128,300)]], 3, w, h)[..., None]
    y = np.clip(np.stack([l[..., 0] * 1.75 + .06, l[..., 0] * 1.30, l[..., 0] * .30], -1), 0, 1); k = np.clip(l * .16, 0, 1) * np.array([.6, .7, 1.4])
    a[..., :3] = lit(y * (1 - f) + k * f, 1.0); return put(blank(), a, 268, 372, size=292, shadow=.6)
@layer
def critic():
    a = ready('arles'); a[..., :3] = lit(a[..., :3], 1.12); i = 355; return put(blank(), a, 545, H + 14 - a.shape[0] * i / a.shape[1], size=i, shadow=.6)
def kitty(w):
    a = ready('cat', w); h = a.shape[0]; p = pencil(np.clip(a[..., :3] * 2.2, 0, 1), .9); e = np.clip((np.arange(w)[None] - w * .42 + noise(6, h, w) * w * .03) / 4, 0, 1)[..., None]
    a[..., :3] = lit(np.clip(a[..., :3] * 1.75, 0, 1), 1.05) * e + lit(p, 1.1) * (1 - e); return a
@layer
def cat(): return put(blank(), kitty(250), 885, 520, shadow=.6)
def cyp(k=1.25):
    t = ready('cypress'); h, w = t.shape[:2]; t = t[:int(h * .86)]; h = t.shape[0]; t[..., 3] *= np.clip((h - np.arange(h)[:, None] - 16 + noise(6, h, w) * 9) / 3, 0, 1) * np.clip((h * 1.06 - np.arange(h)[:, None] - np.abs(np.arange(w)[None] / w - .5) * h * .22) / 3, 0, 1); t[..., :3] = lit(np.clip(t[..., :3] * k * 1.25, 0, 1), 1.0); return t
def legs(c, x, y, k):  # 뿌리째 걷는 다리
    m = np.zeros((H, W), np.float32)
    for i, p in enumerate(([(0, -40), (-6, 30), (-34, 62), (-78, 84)], [(-4, 0), (4, 44), (-14, 88)], [(6, -40), (16, 26), (40, 54), (92, 66)], [(10, 10), (26, 50), (22, 92), (44, 104)])): m = np.maximum(m, stroke([(x + u * k, y + v * k) for u, v in p], int((17, 10, 16, 9)[i] * k), seed=i + 3)[..., 3])
    t = grain(np.zeros((H, W, 3), np.float32) + [.34, .23, .13], 436536, (.05, .72, .6, .98), 2.2); return put(c, np.dstack([lit(t, 1.1), soft(m, .8)]).astype(np.float32), 0, 0, shadow=.6)
@layer
def tree(): t = cyp(); return put(legs(blank(), 385, 612, 1.0), t, 285, 628 - t.shape[0] * 200 / t.shape[1], size=200, shadow=.5)
@layer
def count():
    t = cyp(1.1); h, w = t.shape[:2]; m = int(w * .8); t = np.pad(t, ((0, 0), (m, m), (0, 0))); u = np.arange(h, dtype=np.float32)[:, None] / h; xx, yy = np.meshgrid(np.arange(t.shape[1], dtype=np.float32), np.arange(h, dtype=np.float32))
    p = np.dstack([t[..., :3] * t[..., 3:], t[..., 3:]]); p = cv2.remap(p, xx + (1 - u) ** 2 * w * 1.0, np.clip(yy - (1 - u) ** 2 * h * .16, 0, h - 1), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); p[..., :3] /= np.maximum(p[..., 3:], 1e-4)
    p[..., 3] *= (yy >= (1 - u) ** 2 * h * .16); c = put(blank(), p, 655, 285, size=330, shadow=.4); r = R(4)
    for g in range(4):
        for i in range(3 if g == 3 else 4): x = 770 + g * 62 + i * 11; c = over(c, stroke([(x + r.integers(-2, 3), 28), (x + r.integers(-3, 4), 70)], 5, (.95, .93, .86), g * 9 + i))
        if g < 3: c = over(c, stroke([(762 + g * 62, 64), (812 + g * 62, 34)], 5, (.95, .93, .86), g))
    return c

@layer
def coat():
    c = blank()
    for t, x, y, w, h, r, s in ((SKY, 205, 30, 280, 46, 3, 1), (TEAL, 180, 68, 250, 44, -2, 2), (YEL, 300, 100, 150, 30, 4, 5)): c = dab(c, t, x, y, w, h, r, s, 1.05)
    return c
def under(w, h): a = paper(w, h).copy(); k = ink(336318, (.05, .12, .95, .95), w, h); return a * (1 - k[..., 3:] * .8) + k[..., :3] * k[..., 3:] * .8  # 물감 밑의 펜 밑그림
@layer
def knife():
    c = blank(); u = paper(W, H)
    for i, (x, y, w, h) in enumerate(((850, 70, 210, 34), (880, 104, 170, 26))): c = put(c, np.dstack([u[y:y + h, x:x + w], bristle(w, h, i + 20, .4)]), x, y, 24, shadow=.5)
    return c
@layer
def ink_():
    a = ink(336318, (.70, .40, .98, .72), 210, 170); m = np.zeros((170, 210), np.float32); cv2.ellipse(m, (105, 85), (78, 58), 0, 0, 360, 1, -1); a[..., 3] *= cv2.GaussianBlur(m, (0, 0), 16)
    c = put(blank(), a, 385, 170); b = blank(); r = R(6)
    for i in range(16): cv2.circle(b, (int(440 + r.normal() * 60), int(232 + r.normal() * 34)), int(1 + r.random() ** 3 * 13), (.07, .07, .2, 1), -1, cv2.LINE_AA)
    n = noise(5); m = np.clip((26 - np.hypot(*(np.mgrid[:H, :W] - np.array([[[235]], [[450]]]))) + n * 5) / 1.5, 0, 1); b[..., :3] = [.07, .07, .2]; b[..., 3] = np.maximum(b[..., 3], m); return over(c, b)
@layer
def eraser():
    c = blank(); p = paper(W, H); r = R(8)
    for i, (x, y, w, h) in enumerate(((560, 610, 270, 34), (600, 640, 310, 36), (640, 672, 230, 28))): c = put(c, np.dstack([p[:h, :w], bristle(w, h, 40 + i, .5) * .8]), x, y, -5)
    s = blank()
    for _ in range(150): x, y = int(r.normal(770, 170)), int(r.normal(668, 26)); cv2.ellipse(s, (x, y), (int(r.integers(3, 9)), int(r.integers(1, 4))), int(r.integers(0, 180)), 0, 360, (.95, .93, .88, 1), -1, cv2.LINE_AA)
    s[..., :3] = [.95, .93, .88]; d = np.roll(s[..., 3], (2, 2), (0, 1)); b = blank(); b[..., :3] = [.03, .04, .12]; b[..., 3] = d * .7; return over(over(c, b), s)
@layer
def lamp():
    c = over(blank(), glow(815, 178, 300, (1, .80, .32), .62)); t, d = polar(grain(tex(*YEL, 260, 46, 1.2), *WHEAT, 1.6), 46); m = np.clip((38 - d + noise(5, 92, 92) * 4) / 2, 0, 1); c = put(c, np.dstack([t, m]).astype(np.float32), 769, 132, shadow=.3)
    for k in range(11): a = k * 2 * np.pi / 11 + .2; c = put(c, np.dstack([tex(*YEL, 34, 9, 1.2), bristle(34, 9, k)]), 815 + np.cos(a) * 66 - 17, 178 + np.sin(a) * 66 - 12, -np.degrees(a), k=.9)
    return c

@layer
def boat(): 
    m, k = bg.lugger(); a = np.clip(m * 1.15 + np.array([.10, .03, 0]) * lum(m)[..., None], 0, 1); y = np.arange(H)[:, None]; w = np.exp(-((y - 655) / 9.) ** 2 - ((np.arange(W)[None] - 985) / 120.) ** 4) * np.clip(.6 + noise(3) * .5, 0, 1)
    c = np.dstack([lit(a, 1.18), k]); f = blank(); f[..., :3] = .93; f[..., 3] = w * .8; return over(over(c, f.astype(np.float32)), glow(905, 545, 90, (1, .78, .3), .5))
@layer
def net():
    c = blank(); r = R(9); X = lambda u, v: (620 + u * 250 + 20 * np.sin(v * 3), 372 + v * 120 + 46 * np.sin(u * np.pi) * (v + .15))
    for i, (u, v) in enumerate(((.2, .75), (.42, .95), (.6, .8), (.8, .7), (.35, .6), (.68, .55))): x, y = X(u, v); c = dab(c, (SKY, TEAL)[i % 3 == 2], x - 40, y - 18, 80, 34, r.integers(-25, 25), 60 + i, 1.35)
    for i in range(11): c = over(c, stroke([X(np.clip(i / 10 + s * v * .1, 0, 1), v) for v in np.linspace(0, 1, 6) for s in (1,)], 2, (.90, .84, .66), i)); 
    for j in range(7): c = over(c, stroke([X(u, j / 6) for u in np.linspace(0, 1, 7)], 2, (.90, .84, .66), 30 + j))
    return over(c, stroke([X(u, 0) for u in np.linspace(0, 1, 7)], 6, (.62, .42, .2), 3))
@layer
def lighthouse():
    c = blank(); yy, xx = np.mgrid[:H, :W].astype(np.float32); a = np.arctan2(yy - 108, xx - 112); b = blank(); b[..., :3] = [1, .88, .52]
    b[..., 3] = np.clip(1 - np.abs(a - .06) / .10, 0, 1) ** .7 * np.clip(1 - (xx - 112) / 900, 0, 1) * (xx > 112) * np.clip(.62 + cv2.GaussianBlur(noise(1), (0, 0), sigmaX=30, sigmaY=1) * 3, .3, 1) * 1.0; c = over(over(c, b), glow(112, 108, 150, (1, .8, .35), .7))
    m = poly([(88, 128), (136, 128), (152, 338), (70, 338)], .8); w = grain(np.zeros((H, W, 3), np.float32) + [.90, .88, .82], 459123, (.35, .55, .5, .7), 1.2); red = tex(437984, (.92, .63, .98, .72), W, H, 1.1); band = ((yy - 128) // 42 % 2 > 0)[..., None]
    t = np.where(band, red, w) * np.clip(1.15 - (xx - 88) / 90, .45, 1)[..., None]; c = over(c, np.dstack([lit(t), m]).astype(np.float32))
    c = over(c, np.dstack([tex(436535, (.75, .2, .83, .3), W, H, .8), np.maximum(poly([(80, 122), (144, 122), (144, 132), (80, 132)], .6), poly([(92, 88), (112, 66), (132, 88)], .6))]).astype(np.float32)); c = over(c, np.dstack([tex(*YEL, W, H, 1.25), poly([(95, 88), (129, 88), (129, 122), (95, 122)], .6)]).astype(np.float32))
    s = src(438144, (.01, .3, .99, .8), W, H); return over(c, np.dstack([night(tex(437998, (.02, .7, .98, .95), W, H), .1) * .55, np.clip((np.abs(xx - 112) < 78 - np.abs(yy - 338) * 2.2 + noise(4) * 5) * 1., 0, 1)]).astype(np.float32))

def easel(c, x, y, w, h):
    for p in ([(x + w * .5, y - 46), (x + w * .5, y + h + 40)], [(x + w * .42, y - 20), (x - 18, y + h + 120)], [(x + w * .58, y - 20), (x + w + 18, y + h + 120)]): c = over(c, stroke(p, 13, (.34, .22, .12), 2))
    return c
@layer
def canvas():
    x, y, w = 385, 150, 215; a = src(437984, (.03, .04, .97, .985), w); h = a.shape[0]; s = pencil(a, .9); m = poly([(118, 176), (150, 170), (150, 208), (122, 216), (96, 206), (98, 190)], 2, w, h)[..., None]
    a = lit(a, 1.15) * (1 - m) + lit(s, 1.15) * m; a[:4] = a[-4:] = a[:, :4] = a[:, -4:] = [.55, .38, .16]; c = put(easel(blank(), x, y, w, h), a, x, y, shadow=.6)
    t = src(437130, (.02, .74, .42, .98), 300, 190); q = np.dstack([lit(np.clip(t * 1.15, 0, 1), 1.05), poly([(18, 8), (110, 0), (225, 4), (262, 26), (268, 100), (250, 172), (236, 118), (205, 92), (170, 112), (130, 104), (92, 124), (60, 104), (40, 150), (22, 110), (8, 50)], 1, 300, 190)]); return put(c, q, x - 30, y - 22, shadow=.6)
@layer
def letters():
    c = blank(); r = R(12); hw = ink(337497, (.095, .915, .42, .957), 74, 22)
    for i in range(15):
        w, h = 104, 64; e = paper(w, h) * r.uniform(.86, 1.0) * np.array([1, .97, .88 + r.random() * .1]); m = np.ones((h, w), np.float32); g = np.zeros((h, w), np.float32)
        if i % 3: [cv2.line(g, a, b, .5, 1, cv2.LINE_AA) for a, b in (((2, 2), (52, 36)), ((102, 2), (52, 36)))]; cv2.circle(g, (52, 34), 6, 1, -1, cv2.LINE_AA); e = e * (1 - g[..., None]) + np.array([.55, .10, .10]) * g[..., None]
        else: e[24:46, 15:89] = e[24:46, 15:89] * (1 - hw[..., 3:]) + hw[..., :3] * hw[..., 3:]
        e[:2] = e[-2:] = e[:, :2] = e[:, -2:] = [.55, .5, .42]; c = put(c, np.dstack([lit(e, 1.05), m]).astype(np.float32), 420 + (i * 137) % 520 + r.integers(-14, 14), 588 + (i * 53) % 74, float(r.uniform(-32, 32)), shadow=.5)
    return c
@layer
def drawer():
    c = blank()
    for i, (n, w, col, x) in enumerate((('vase', 104, None, 800), ('jug', 124, None, 884), ('jug', 104, (1.05, .42, .28), 996))):
        a = ready(n, w, i == 2); 
        if col: a[..., :3] = lum(a)[..., None] * col
        a[..., :3] = lit(np.clip(a[..., :3], 0, 1), 1.05); c = put(c, a, x, 596 - a.shape[0], shadow=.6)
    return c
@layer
def pond():
    f = bg.forest(); h, w = 128, 560; m = cv2.resize(f[:560][::-1], (w, h), interpolation=cv2.INTER_AREA); q = night(src(438008, (.05, .1, .95, .9), w, h), .3); yy, xx = np.mgrid[:h, :w].astype(np.float32)
    m = cv2.remap(m, xx + 4 * np.sin(yy * .9 + noise(6, h, w)), yy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); g = lum(q); k = np.clip((g - .42) * 2.4, 0, .75)[..., None]; m = m * .80 * (1 - k) + q * k
    d = ((xx - w / 2) / (w * .47)) ** 2 + ((yy - h / 2) / (h * .45)) ** 2 + noise(9, h, w) * .05; return put(blank(), np.dstack([m, np.clip((1 - d) * 14, 0, 1)]).astype(np.float32), 500, 588, shadow=.7)
@layer
def moon():
    d = blank(); d[..., :3] = [.015, .02, .09]; yy, xx = np.mgrid[:H, :W]; r = np.hypot(xx - 640, yy - 140); d[..., 3] = .50 + .22 * np.clip(r / 700, 0, 1)
    s = bg.forest(False); c = np.dstack([s * .33, np.clip((96 - r + noise(6) * 3) / 6, 0, 1)]).astype(np.float32); c = over(d, c); p = np.clip((np.abs(r - 74) < 5 + noise(5) * 4) * (noise(9) > .75) * 1., 0, 1); c = over(c, np.dstack([paper(W, H) * .85, soft(p, .7)]).astype(np.float32))
    return put(c, np.dstack([tex(*YEL, 70, 40, 1.05), bristle(70, 40, 5)]), 610, 122, 20, shadow=.6)

@layer
def gray(): c = blank(); c[..., :3] = [.545, .55, .575]; c[..., 3] = .66; return c
def label(sign=False):
    w, h = 236, 62; p = paper(w, h) * .98; p[:2] = p[-2:] = p[:, :2] = p[:, -2:] = [.45, .4, .34]; m = np.ones((h, w), np.float32); cv2.circle(m, (18, 31), 6, 0, -1, cv2.LINE_AA)
    c = put(blank(), np.dstack([lit(p, 1.12), m]).astype(np.float32), 1022, 640, 3, shadow=.6)
    if not sign: 
        for i in range(10): c = over(c, stroke([(1072 + i * 16, 685 - i * .8), (1081 + i * 16, 684.5 - i * .8)], 2, (.4, .4, .45), i))
        return c
    return over(over(c, stroke([(1068, 676), (1084, 655), (1090, 690), (1106, 664), (1116, 686), (1130, 668), (1140, 684), (1158, 664), (1166, 684), (1188, 670), (1236, 664)], 4, seed=2)), stroke([(1070, 694), (1150, 690), (1232, 682)], 3, seed=5))
@layer
def noname(): return label()
def drips(c, xs, y0=0, lens=(60, 190), seed=0, cols=(SKY, TEAL, GREEN, YEL)):
    r = R(seed)
    for i, x in enumerate(xs):
        w, l = int(r.integers(12, 26)), int(r.integers(*lens)); m = np.zeros((l + 30, w + 14), np.float32); q = np.linspace(0, 1, l); half = w / 2 * (.72 + .28 * np.exp(-q * 5)); 
        for y, z in enumerate(half): m[y, int(w / 2 + 7 - z):int(w / 2 + 7 + z)] = 1
        cv2.ellipse(m, (w // 2 + 7, l), (w // 2 + 1, int(w * .62)), 0, 0, 360, 1, -1); t = tex(*cols[i % len(cols)], m.shape[1], m.shape[0], 1.25); hl = np.exp(-((np.arange(m.shape[1])[None] - w * .35 - 7) / 1.8) ** 2)[..., None] * .22; c = put(c, np.dstack([np.clip(t + hl, 0, 1), soft(m, .8)]).astype(np.float32), x, y0, shadow=.45)
    return c
@layer
def wet(): return drips(blank(), (70, 385, 420, 738, 940, 1165), -6, (40, 130), 3)

SHROUD = [(262,0),(330,30),(352,80),(345,130),(420,330),(470,560),(455,700),(380,760),(140,770),(90,650),(120,420),(190,200),(200,120),(190,60),(215,20)]
def figure(kind):
    a = ready('cloak'); 
    if kind == 'white': a[..., :3] = np.clip(pencil(np.clip(a[..., :3] * 1.7, 0, 1), .42) * 1.02, 0, 1)
    else: l = lum(a)[..., None]; g = np.clip(l * 1.9 + .10, 0, 1); a[..., :3] = grain((g * [1.12, .82, .30] + [.10, .03, 0]).clip(0, 1).astype(np.float32), *YEL, 1.4)
    return a
@layer
def run():
    c = torn(1068, 26, 1); a = ready('shoes'); a[..., :3] = lit(np.clip(a[..., :3] * 1.1, 0, 1), 1.05); return put(c, a, 1128, 470, -18, size=135, shadow=.35)
@layer
def wall():
    c = torn(1150, 10, 2); w, h = 150, H + 60; t = cv2.rotate(src(436535, (.2, .85, .8, .975), h, w), cv2.ROTATE_90_CLOCKWISE); t = grain(lit(np.clip(t * 1.1, 0, 1), 1.05), 436535, (.05, .86, .3, .97), 1.4); e = noise(16, h, w) * 9 + noise(5, h, w) * 4; x = np.arange(w)[None]
    c = put(c, np.dstack([t, np.clip((x - 14 + e) / 2, 0, 1) * np.clip((w - 14 - x + e) / 2, 0, 1)]).astype(np.float32), 1030, -30, shadow=.8)
    for i in range(42): r = R(100 + i); c = dab(c, (SKY, SKY, SKY, WHEAT)[r.integers(4)], 1012 + i % 3 * 40 + r.integers(-8, 9), i // 3 * 56 - 90 + r.integers(-20, 20), 150, 42, float(r.uniform(72, 108)), i, 1.0, .5)
    return c
@layer
def line(): return over(torn(1100, 9, 3), stroke([(1096, -20), (1080, 120), (1102, 260), (1082, 400), (1100, 540), (1084, 740)], 18, seed=7))
@layer
def blur():
    yy, xx = np.mgrid[:H, :W]; d = np.hypot((xx - 560) / 760, (yy - 350) / 440) + noise(30) * .035 + noise(8) * .012; return np.dstack([paper(W, H), np.clip((d - .80) / .36, 0, 1) ** 1.1 * .97]).astype(np.float32)
@layer
def talk(): return put(torn(1172, 14, 4), figure('white'), 925, 250, size=200, shadow=.7)

@layer
def still():
    pts = rng.uniform([0, 0], [W, H], (260, 2)).astype(np.float32); yy, xx = np.mgrid[:H, :W].astype(np.float32); q = np.dstack([xx + noise(12) * 6, yy + noise(12) * 6]); D = np.full((2, H, W), 1e9, np.float32)
    for p in pts: d = np.hypot(q[..., 0] - p[0], q[..., 1] - p[1]); lo = d < D[0]; D[1] = np.where(lo, D[0], np.minimum(D[1], d)); D[0] = np.where(lo, d, D[0])
    e = D[1] - D[0]; k = np.clip(.8 + noise(60) * .35, .25, 1.2); m = np.clip(1.9 * k - e, 0, 1); hi = np.roll(m, (1, 2), (0, 1)); c = sun(blank()); a = blank(); a[..., :3] = [1, .95, .8]; a[..., 3] = hi * .5; b = blank(); b[..., :3] = [.04, .04, .10]; b[..., 3] = m * .85; return over(over(c, a.astype(np.float32)), b.astype(np.float32))
@layer
def seep():
    c = sun(blank()); n = noise(40) * 34 + noise(12) * 12 + noise(3) * 2.5; yy, xx = np.mgrid[:H, :W]
    for i, (t, x, y, r) in enumerate((((437984, (.92, .63, .98, .72)), 60, 480, 120), (SKY, 610, 690, 110), (TEAL, 440, 640, 120), (GREEN, 90, 700, 170), (YEL, 270, 590, 135), (SKY, 820, 715, 60))):
        d = r - np.hypot(xx - x, (yy - y) * 1.2) + np.roll(n, i * 211, 1); a = tex(*t, W, H, 1.15) * (1 - .35 * np.exp(-np.clip(d, 0, 99) / 5))[..., None]; c = over(c, np.dstack([a, np.clip(d / 2.5, 0, 1) * .93]).astype(np.float32))
    return c
@layer
def leave():
    c = sun(blank()); d = np.asarray(Image.open('cutout/door.png').convert('RGB'), np.float32) / 255; fx0, fx1, fy0, fy1 = 52, 352, 42, 540; ox0, ox1, oy0, oy1 = 98, 304, 92, 536
    d = np.clip((d - .05) * 1.9, 0, 1); g = lum(d)[..., None]; w = (np.array([.80, .55, .26]) * g * 1.15 + .02).clip(0, 1).astype(np.float32); f = w[fy0:fy1, fx0:fx1].copy(); hall = src(336327, (.18, .20, .86, .93), ox1 - ox0, oy1 - oy0); hall = np.clip(hall * 1.12 + [.05, .03, -.02], 0, 1); f[oy0 - fy0:oy1 - fy0, ox0 - fx0:ox1 - fx0] = hall
    leaf = w[oy0:oy1, ox0:ox1]; lh, lw = leaf.shape[:2]; M = cv2.getPerspectiveTransform(np.float32([[0, 0], [lw, 0], [lw, lh], [0, lh]]), np.float32([[88, 0], [0, 34], [0, lh + 60], [88, lh + 28]])); al = np.ones((lh, lw), np.float32)
    leaf = grain(leaf, *WHEAT, .8); cv2.circle(leaf, (lw - 26, lh // 2 + 14), 11, (1, .85, .4), -1, cv2.LINE_AA); lf = cv2.warpPerspective(np.dstack([leaf, al]), M, (90, lh + 64)); c = over(c, glow(850, 330, 330, (1, .85, .5), .55)); c = put(c, grain(f, *WHEAT, .7), 740, 96, shadow=.8); return put(c, lf, 740 + ox0 - fx0 - 86, 96 + oy0 - fy0 - 28, shadow=.6)
@layer
def scrape():
    c = sun(blank()); u = under(W, H)
    for i, (x, y, w, h) in enumerate(((10, 210, 520, 84), (150, 330, 620, 96), (420, 60, 470, 80), (520, 250, 560, 92), (300, 470, 620, 90), (760, 400, 440, 84), (820, 560, 400, 70), (40, 560, 330, 74), (980, 250, 260, 64))): c = put(c, np.dstack([u[y:y + h, x:x + w], bristle(w, h, 70 + i, .5)]), x, y, 27, shadow=.7)
    return c
@layer
def sign(): return over(sun(blank()), label(True))
@layer
def sail():
    c = sun(blank()); e = noise(20) * 10 + noise(4) * 3; yy, xx = np.mgrid[:H, :W]; d = np.minimum(xx - 760 + e - (yy - 420) * .25, np.minimum(yy - 300 + (xx - 760) * .06 + e, 515 - yy + e)); m = np.clip(d / 1.5, 0, 1); s = blank(); s[..., :3] = [.02, .03, .1]; s[..., 3] = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 9) * .7; c = over(over(c, s), np.dstack([paper(W, H), m]).astype(np.float32))
    c = over(c, stroke([(560, 545), (700, 500), (840, 474), (960, 444), (1090, 412), (1150, 404)], 9, (.12, .22, .62), 4)); a = ready('skiff'); a[..., :3] = lit(a[..., :3], 1.15); return put(c, a, 1095, 300, 5, size=130, shadow=.35)
@layer
def root(): t = cyp(1.5); t[..., :3] = np.clip(t[..., :3] * [1.5, 1.25, .75], 0, 1); return put(legs(sun(blank()), 532, 640, .7), t[:, ::-1], 462, 652 - t.shape[0] * 140 / t.shape[1], size=140, shadow=.5)
@layer
def reply():
    a = ready('magpie'); g = np.clip(a[..., :3] * 1.9, 0, 1); x = np.arange(a.shape[1])[None] / a.shape[1]; y = np.arange(a.shape[0])[:, None] / a.shape[0]; card = ((x > .775) & (y > .53))[..., None]; g = np.where(card, np.clip(g * [1.25, 1.2, 1.05], 0, 1), g); a[..., :3] = lit(g, 1.1); return put(sun(blank()), a, 520, 505, size=430, shadow=.6)
@layer
def finish():
    c = blank(); w, h = 250, H + 60; m = np.clip((np.arange(w)[None] - 22 + noise(18, h, w) * 9 + noise(4, h, w) * 3) / 2, 0, 1); t = cv2.rotate(src(436535, (.05, .85, .95, .975), h, w), cv2.ROTATE_90_CLOCKWISE); c = put(c, np.dstack([lit(np.clip(lum(t)[..., None] * [1.35, 1.0, .32] * .7 + t * .45, 0, 1), 1.08), m]).astype(np.float32), 1040, -30, shadow=.6); s = ready('sunflower'); s[..., :3] = lit(np.clip(s[..., :3] * [1.2, 1.08, .8], 0, 1), 1.08)
    c = sun(c)
    for x, y, z, r in ((1120, 250, 165, 10), (1060, 360, 150, 80), (1150, 470, 170, 200), (1055, 580, 160, 140)): c = put(c, s, x, y, r, size=z, shadow=.7)
    return put(c, figure('gold'), 915, 236, size=200, shadow=.7)

def bgs(n):
    kit.rng = bg.rng = np.random.default_rng(3); save(getattr(bg, n)(), f'out/{n}.png')
def make(n):
    kit.rng = globals()['rng'] = np.random.default_rng(sum(map(ord, n))); c = L[n](); k = TONE.get(n, .5) * np.clip((.92 - lum(c)) / .15, 0, 1)[..., None]; c[..., :3] = c[..., :3] * (1 - k) + night(c[..., :3], .9) * k; a = c[..., 3:]; c = np.dstack([np.where(a > .003, c[..., :3], 0), a])
    Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).save(f'{G}/layers/{n}.webp', quality=86, alpha_quality=90, method=4)
if __name__ == '__main__':  # python layers.py <godot 폴더> [id ...]
    cv2.setNumThreads(1)
    with ProcessPoolExecutor(4) as x: list(x.map(make, sys.argv[2:] or L)); sys.argv[2:] or list(x.map(bgs, ('harbor', 'attic', 'forest')))
    if not sys.argv[2:]:
        for n in ('harbor', 'attic', 'forest'): Image.open(f'out/{n}.png').save(f'{G}/art/{n}.webp', quality=88, method=6)
        c = grain(night(tex(*SKY, W, H, 1.2)), *WHEAT, .4); a = kitty(760); save(put(c, a, 260, H + 20 - a.shape[0], shadow=.7)[..., :3], f'{G}/art/cat.webp', 88)
