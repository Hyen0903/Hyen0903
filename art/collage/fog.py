"""'안개 탓'의 그림. python fog.py ../../godot/fog [id ...]
모네 원화에서 오린 것을 배경 그림마다 다시 그려 넣는다: 원근에 맞춰 세우고, 색을 그 그림에 맞추고, 그림자를 눕히고, 같은 붓질로 덧칠한다(set_down)."""
import monet
from functools import lru_cache
from layers import *
from layers import R as rnd
L.clear()
# 배경: (작품, 왼쪽, 위, 오른쪽). 아래쪽은 화면 비율대로
PLACE = {'hay': (437122, .02, .16, .975), 'poplar': (437121, .02, .30, .97), 'river': (437125, .02, .28, .975), 'church': (437124, .03, .035, .97), 'cliff': (437113, .015, .20, .985), 'park': (437107, .015, .10, .985),
    'bridge': (437127, .02, .20, .975), 'lilies': (437137, .02, .04, .975), 'studio': (437115, .03, .20, .97)}
def scene(n):
    i, x0, y0, x1 = PLACE[n]; w, h = Image.open(f'src/{i}.jpg').size; a = src(i, (x0, y0, x1, y0 + (x1 - x0) * w / h * 9 / 16), W, H)
    if n == 'river':  # 물뿐이라 설 데가 없다. 모네의 다른 그림에서 배 두 척을 가져온다
        for w, x, y, flip in ((800, -30, 455, False), (560, 860, 560, True)): b = settled(put(blank(), ready('fog-skiff', w, flip), x, y), a, .8); a = over(a, monet.dabs(b, (11, 6, 3.2), .6, w)).astype(np.float32)
    if n == 'studio':  # 꽃이 화면을 다 채워 설 데가 없다. 바닥을 깐다
        y = np.arange(H)[:, None]; g = cv2.GaussianBlur(noise(1), (0, 0), sigmaX=70, sigmaY=2.2); g = g / g.std(); k = np.clip((y - 560) / 160, 0, 1); f = (np.array([.36, .30, .36]) * (1 - k[..., None]) + np.array([.66, .56, .54]) * k[..., None]) * (1 + g[..., None] * .10); m = np.clip((y - 556 + cv2.GaussianBlur(noise(1), (0, 0), 9) * 160) / 14, 0, 1)[..., None]; a = a * (1 - m) + monet.dabs(f.astype(np.float32), (20, 11, 6), .3, 5) * m
    if n == 'lilies':  # 물뿐이다. 아래에 둔치를 깐다
        x = np.arange(W)[None]; y = np.arange(H)[:, None]; b = scene('park')[575:715]; f = settled(full(cv2.resize(b, (W, 170), interpolation=cv2.INTER_CUBIC)), a, .45); top = 584 + cv2.GaussianBlur(noise(1), (0, 0), sigmaX=60, sigmaY=60) * 900; blade = np.abs(rnd(4).normal(0, 9, W)); blade = np.repeat(blade[::3], 3)[:W]
        g = blank(); g[550:] = f; g[..., 3] = np.clip((y - top + blade) / 6, 0, 1); a = over(np.dstack([a, np.ones((H, W), np.float32)]), monet.dabs(g.astype(np.float32), (14, 8, 4), .4, 5))[..., :3]
    return a.astype(np.float32)
# 오릴 것: (작품, 상자, 폭, 외곽선들(퍼센트)). 외곽선이 없으면 상자 안을 알아서
CUT = {'man': (437104, (.2, .13, .78, .92), 420, [[(38,8),(46,2),(56,3),(64,8),(66,15),(74,16),(75,20),(84,25),(92,38),(76,42),(77,52),(72,58),(72,70),(74,85),(66,86),(64,74),(62,64),(46,62),(40,72),(46,82),(34,84),(28,80),(26,84),(24,94),(15,96),(14,84),(10,82),(10,68),(4,54),(8,47),(2,43),(2,36),(16,30),(26,24),(40,19)]]),
    'couple': (437133, (.29, .455, .47, .68), 460, [[(28,9),(38,7),(48,11),(49,15),(45,22),(42,27),(47,36),(45,46),(49,75),(50,88),(46,94),(38,97),(22,93),(15,86),(18,72),(26,58),(30,48),(32,36),(34,30),(32,26),(25,28),(24,18)], [(67,6),(76,5),(79,12),(77,20),(85,25),(89,45),(87,55),(85,70),(84,88),(80,92),(68,91),(69,70),(67,56),(63,58),(63,92),(61,92),(60,57),(58,53),(62,38),(65,26),(70,21),(68,13)]]),
    'hat': (437133, (.29, .455, .47, .68), 460, [[(67,6),(76,5),(79,12),(77,20),(85,25),(89,45),(87,55),(85,70),(84,88),(80,92),(68,91),(69,70),(67,56),(63,58),(63,92),(61,92),(60,57),(58,53),(62,38),(65,26),(70,21),(68,13)]]), 'skiff': (437135, (0, .73, .32, .985), 900, None),
    'master': (437133, (.555, .685, .82, .985), 600, [[(55,6),(62,2),(69,4),(74,17),(68,21),(74,30),(76,45),(74,52),(71,76),(71,97),(67,97),(66,87),(56,90),(55,99),(50,99),(47,88),(38,95),(34,92),(39,75),(40,66),(33,78),(25,79),(23,74),(19,80),(6,76),(7,73),(14,71),(20,55),(25,46),(36,44),(45,34),(54,24),(57,20),(56,12)]]),
    'gent': (437136, (.055, .60, .115, .79), 300, [[(33,12),(45,4),(66,4),(76,8),(72,15),(66,17),(72,22),(82,30),(92,50),(95,64),(85,66),(82,72),(72,74),(66,82),(62,98),(48,98),(45,84),(42,72),(34,60),(24,52),(28,38),(34,24),(44,18)]]),
    'red': (437108, (.24, .54, .42, .70), 420, [[(18,14),(26,4),(40,3),(46,8),(42,18),(48,26),(52,50),(53,80),(36,82),(34,50),(30,30),(24,20)]]), 'black': (437108, (.24, .54, .42, .70), 420, [[(58,14),(66,8),(80,10),(88,20),(78,22),(79,50),(78,80),(64,80),(59,60),(62,32),(66,20)]]),
    'parasol': (437133, (.385, .69, .56, .915), 420, [[(36,12),(44,6),(66,1),(80,8),(88,20),(92,36),(84,42),(78,52),(68,50),(56,50),(48,44),(38,42),(40,32),(32,22)]]), 'chair': (437133, (.27, .74, .41, .90), 420, [[(14,10),(22,4),(34,4),(50,11),(66,18),(80,32),(92,33),(94,40),(86,56),(80,66),(66,68),(56,64),(48,68),(28,66),(24,40),(20,20),(15,18)]]),
    'sunflower': (437112, (.02, .02, .985, .95), 480, [[(36,6),(46,0),(56,3),(60,10),(60,18),(72,20),(72,10),(84,7),(95,10),(97,18),(88,24),(80,28),(92,32),(99,36),(98,46),(90,46),(96,48),(99,54),(96,64),(86,66),(78,68),(76,82),(70,82),(66,74),(63,74),(63,95),(54,98),(49,94),(48,82),(44,86),(39,80),(38,68),(28,74),(25,64),(14,60),(13,50),(24,48),(24,42),(16,48),(4,48),(1,40),(2,30),(14,27),(22,33),(20,26),(26,22),(34,28),(34,20),(24,20),(24,12),(36,12)]]),
    'mums': (437115, (.03, .05, .985, .815), 480, [[(26,4),(36,2),(40,8),(36,14),(40,18),(46,14),(50,4),(60,5),(66,12),(65,20),(68,27),(66,35),(72,35),(74,25),(84,26),(88,39),(98,41),(99,64),(92,72),(84,68),(76,70),(71,70),(70,84),(66,90),(67,98),(46,98),(46,90),(42,82),(34,86),(24,84),(22,76),(6,72),(1,64),(4,51),(14,49),(16,39),(24,39),(22,27),(30,27),(32,14),(26,10)]]),
    'sail': (437136, (.83, .31, .995, .625), 360, [[(48,5),(60,27),(64,24),(66,28),(74,50),(84,68),(95,83),(74,85),(72,92),(30,92),(28,86),(2,82),(14,74),(16,62),(20,54),(38,34),(42,30),(42,16)]]),
    'boat': (437128, (.36, .74, .66, .90), 520, None), 'pot': (437115, (.41, .64, .73, .81), 420, None), 'basket': (437130, (.11, .11, .64, .57), 480, None), 'stack': (437122, (.52, .32, .73, .62), 420, None), 'crowd': (437135, (.27, .27, .67, .57), 620, None),
    'bench': (437108, (.39, .62, .75, .80), 560, None), 'cloth': (437130, (.02, .68, .46, .985), 480, [[(2,4),(50,2),(98,5),(96,60),(99,95),(80,91),(60,97),(35,92),(10,97),(3,70)]]), 'redlily': (437137, (.34, .54, .45, .64), 300, None), 'bloom': (437112, (.68, .07, .97, .27), 420, None)}
def clip(n):
    i, b, w, p = CUT[n]; a = src(i, b, w); h = a.shape[0]; cv2.setRNGSeed(1)
    if p: out = cut(a, [[(x * w / 100, y * h / 100) for x, y in q] for q in p], 9, 9)
    else:
        m = np.full((h, w), cv2.GC_BGD, np.uint8); m[4:h - 4, 4:w - 4] = cv2.GC_PR_FGD; cv2.grabCut((a[..., ::-1] * 255).astype(np.uint8), m, None, np.zeros((1, 65)), np.zeros((1, 65)), 5, cv2.GC_INIT_WITH_MASK); out = np.dstack([a, soft((m == 1) | (m == 3))])
    k, l, s, _ = cv2.connectedComponentsWithStats((out[..., 3] > .5).astype(np.uint8)); keep = np.isin(l, [j for j in range(1, k) if s[j, 4] > s[1:, 4].max() * .12]); out[..., 3] *= cv2.dilate(keep.astype(np.uint8), np.ones((3, 3)))  # 부스러기는 버린다
    Image.fromarray((out * 255).astype(np.uint8)).save(f'cutout/fog-{n}.png')

def cataract(a, k=1.0):  # 선생님 눈: 번지고, 노랑이 갈색으로 가라앉는다. 푸른 데만 얼룩으로 남는다
    b = cv2.GaussianBlur(a, (0, 0), max(2, a.shape[1] / 110)); l = lum(b)[..., None]; cold = np.clip((b[..., 2:] - b[..., :1] - .02) * 3, 0, 1); q = np.array([.62, .42, .20]) * (.30 + l * 1.05); q = q * (1 - cold * .55) + np.array([.30, .38, .48]) * (.35 + l * .8) * cold * .55; return np.clip(a * (1 - k) + q * k, 0, 1).astype(np.float32)
def disc(c, a, x, y, r):  # 동그랗게 잘라 얹는다(유리알)
    yy, xx = np.mgrid[:H, :W]; d = np.hypot(xx - x, yy - y); rim = np.clip(1 - np.abs(d - r) / 5, 0, 1)[..., None]; q = np.dstack([np.clip(a * (1 - rim) + rim * [.45, .34, .2], 0, 1), np.clip(r + 4 - d, 0, 1)]); return over(c, q.astype(np.float32))
YELLOW, OCHRE, BLUE, GREEN, PINK, BROWN = (.93, .77, .22), (.80, .58, .20), (.33, .43, .68), (.36, .52, .36), (.86, .58, .62), (.42, .29, .16)
WOOD, WHITE = (.38, .27, .18), (.93, .92, .88)
FLOWERS, MISTY = (437138, (.35, .45, .95, .95)), (437123, (.03, .12, .97, .92))
lab, rgb = monet.lab, monet.rgb

# 장소마다: hor 눈높이, k 사람 키 비율(fix면 고정), sun 그림자가 눕는 쪽(옆, 아래), dark 그림자 세기, bury 풀에 묻히는 깊이, 그리고 물건 놓는 자리
STAGE = {
    'hay': dict(hor=230, k=.44, sun=(.45, .36), dark=.55, me=(425, 668), umbrella=(215, 640), lunch=(318, 704), mums=(545, 700), tags=(120, 690), tubes=(645, 706), easel=(735, 640), master=(868, 668), doctor=(1165, 692), couple=(1040, 560), sunflower=(985, 706), boat=(1120, 268, 130)),
    'poplar': dict(hor=300, k=.46, sun=(.3, .15), dark=.35, bury=16, me=(330, 660), umbrella=(110, 660), lunch=(235, 706), mums=(455, 700), tags=(560, 704), tubes=(655, 708), easel=(800, 664), master=(925, 684), doctor=(1185, 704), couple=(1050, 650), sunflower=(1010, 712), boat=(118, 716, 170)),
    'river': dict(hor=300, k=.50, sun=(.2, .1), dark=.45, bury=6, me=(330, 640), umbrella=(150, 678), lunch=(245, 706), mums=(420, 684), tags=(505, 640), tubes=(360, 712), easel=(600, 590), master=(520, 668), doctor=(1150, 700), couple=(1015, 672), sunflower=(1245, 690), boat=(880, 350, 120)),
    'church': dict(hor=180, k=.42, sun=(0, .1), dark=0, me=(130, 850), held=(262, 850), doctor=(1180, 850), couple=(985, 840), sunflower=(672, 790), old=(425, 850), sign=(330, 690), glass=(835, 716), book=(560, 714), flowers=(20, 560), boat=(450, 700, 150)),
    'cliff': dict(hor=80, k=.33, sun=(-.35, .22), dark=.45, bury=12, me=(230, 668), held=(335, 692), doctor=(1165, 700), couple=(1015, 676), sunflower=(905, 706), old=(500, 640), sign=(80, 690), glass=(770, 700), book=(600, 706), flowers=(120, 640), boat=(1000, 210, 110)),
    'park': dict(hor=545, k=1.25, sun=(.5, .2), dark=.5, bury=8, me=(215, 700), held=(330, 708), doctor=(1160, 708), couple=(1000, 692), sunflower=(890, 712), old=(455, 684), sign=(75, 706), glass=(760, 706), book=(590, 712), flowers=(60, 640), boat=(840, 590, 130)),
    'bridge': dict(fix=350, sun=(0, .1), dark=0, me=(105, 450), held=(228, 440), doctor=(1165, 440), couple=(975, 410), sunflower=(1240, 474), old=(352, 420), master=(640, 404), easel=(492, 408), chair=(800, 404), pot=(40, 480), leaf=(860, 404), glass=(205, 440), boat=(980, 560, 190)),
    'lilies': dict(hor=240, k=.60, sun=(.2, .10), dark=.5, bury=10, me=(100, 700), held=(212, 712), doctor=(1180, 706), couple=(985, 684), sunflower=(1088, 716), old=(330, 672), master=(630, 700), easel=(480, 690), chair=(790, 690), pot=(35, 716), leaf=(890, 714), glass=(178, 716), boat=(1010, 150, 170)),
    'studio': dict(hor=240, k=.62, sun=(.2, .10), dark=.5, bury=3, me=(100, 704), held=(212, 710), doctor=(1180, 706), couple=(985, 684), sunflower=(1085, 714), old=(330, 676), master=(640, 700), easel=(492, 690), chair=(800, 690), pot=(35, 714), leaf=(890, 714), glass=(178, 714), boat=(250, 606, 130))}
@lru_cache(None)
def ground(p): return scene(p)
@lru_cache(None)
def value(p): return lab(ground(p))[..., 0]
@lru_cache(None)
def air(p):  # 그 그림의 밝기 범위와, 밝기마다 쓴 색
    q = lab(ground(p)[::3, ::3].reshape(-1, 3)); q = q[np.argsort(q[:, 0])]; k = np.linspace(0, len(q), 21).astype(int); return q[len(q) // 50, 0], q[-len(q) // 100, 0], np.array([q[s:e].mean(0) for s, e in zip(k, k[1:])])
def settle(a, p, own=.72, fit=.8, part=True):  # 색 맞추기: 밝기를 그 그림의 범위 안으로 접고, 같은 밝기에 쓴 색을 섞는다
    lo, hi, m = air(p); q = lab(a[..., :3]); L = q[..., 0]; L = L * (1 - fit) + (lo - .06 + (hi + .09 - lo) * np.clip((L - .12) / .86, 0, 1)) * fit
    n, one = cv2.connectedComponents((a[..., 3] > .5).astype(np.uint8)); one = cv2.dilate(one.astype(np.float32), np.ones((5, 5)))
    for k in range(1, n if part else 1):  # 뒤와 밝기가 같아 묻히면 하나씩 벌린다
        m1 = one == k; b = value(p)[m1].mean(); d = L[m1].mean() - b
        if m1.sum() > 400 and abs(d) < .13: L[m1] += (1 if b < .45 else np.copysign(1, d)) * .13 - d
    q[..., 0] = L
    q[..., 1:] = q[..., 1:] * own + np.stack([np.interp(L, m[:, 0], m[:, k]) for k in (1, 2)], -1) * (1 - own * .55); r = a.copy(); r[..., :3] = rgb(q); return r
def paintin(c, bed, sizes=(11, 6, 3.2), sharp=.5, seed=0):  # 다시 칠한다. 가장자리도 획이 되고, 밑에 깔린 캔버스 결이 이어진다
    ys, xs = np.where(c[..., 3] > .02); m = 24; s = np.s_[max(ys.min() - m, 0):ys.max() + m, max(xs.min() - m, 0):xs.max() + m]; r = blank(); r[s] = monet.dabs(c[s].copy(), sizes, sharp, seed)
    g = lum(bed); r[..., :3] = np.clip(r[..., :3] + (g - cv2.GaussianBlur(g, (0, 0), 2.5))[..., None] * .7, 0, 1); return r
def lying(p, S, y):  # 발밑에서 눕는 그림자. 검정이 아니라 그 그림의 어두운 색
    s = STAGE[p]; sx, sy = s['sun']; d = cv2.warpAffine(S, np.float32([[1, -sx, sx * y], [0, -sy, y + sy * y]]), (W, H)); d[:int(y) - 3] = 0; far = np.clip((np.arange(H)[:, None] - y) / 160, 0, 1); d = cv2.GaussianBlur(d, (0, 0), 2) * (1 - far) + cv2.GaussianBlur(d, (0, 0), 7) * far
    q = air(p)[2][3].copy(); q[1:] = q[1:] * 1.2 + [.004, -.022]; c = blank(); c[..., :3] = rgb(q[None])[0]; c[..., 3] = d * s['dark'] * (1 - far * .35); return c
def deck(p):  # 다리 난간은 사람 앞에 온다
    a = ground(p); y = np.arange(H)[:, None]; x = np.arange(W)[None]; b = 350 + ((x - 690) / 690) ** 2 * 85; return soft(np.maximum(np.clip((cv2.GaussianBlur(a[..., 2] - a[..., 0], (0, 0), 1.2) - .005) * 16, 0, 1), y > b).astype(np.float32), 1)
FINE = (6, 4, 2.2)  # 그림 속 그림은 붓을 가늘게, 밝기는 그대로
def set_down(c, p, obj, y=0, front=True, sizes=(11, 6, 3.2), **k):  # 물건 하나(RGBA 한 장)를 그 그림 속 y에 앉힌다
    st = STAGE[p]; obj = settle(obj, p, part=sizes != FINE, **k); S = obj[..., 3].copy(); seed = int(S.sum()) % 9999
    b = st.get('bury', 4); obj[..., 3] *= np.clip((y - np.arange(H)[:, None] - 1 + noise(3) * b * .8) / b, 0, 1)
    if p == 'bridge' and front: obj[..., 3] *= 1 - deck(p)
    return over(c, paintin(over(lying(p, S, y), obj), ground(p), sizes, seed=seed))
def tall(p, y): s = STAGE[p]; return s['fix'] if 'fix' in s else s['k'] * (y - s['hor'])
def prop(n, p, x, y, u=1.0, flip=False, px=None):  # 사람 키의 u배로, 발은 y
    a = ready('fog-' + n, flip=flip); h = max(12, round(px or u * tall(p, y))); w = round(h * a.shape[1] / a.shape[0]); return put(blank(), a, x - w // 2, y - h, size=w)
WHO = {'me': ('gent', 1), 'lunch': ('basket', .34), 'mums': ('mums', .5), 'pot': ('pot', .26), 'doctor': ('man', .80, True), 'couple': ('couple', 1), 'sunflower': ('sunflower', .62), 'master': ('master', .74), 'old': ('black', .97), 'chair': ('chair', .42)}
def at(p, n, who=None, c=None, **k):  # 정해 둔 자리에 놓는다
    x, y = STAGE[p][n][:2]; w = WHO[who or n]; return set_down(blank() if c is None else c, p, prop(w[0], p, x, y, w[1], len(w) > 2), y, **k)
def easel(p, art, x, y, u=.5, cloth=False):  # 이젤에 얹은 캔버스
    t = tall(p, y); h = round(u * t); w = round(h * art.shape[1] / art.shape[0]); top = round(y - 1.02 * t); c = blank()
    for a, b in (((x - w * .1, top - t * .06), (x - w * .40, y)), ((x + w * .1, top - t * .06), (x + w * .40, y)), ((x, top), (x + w * .16, y - t * .1))): c = over(c, stroke([a, b], max(2, round(t * .024)), WOOD, 1))
    a = cv2.resize(art, (w, h), interpolation=cv2.INTER_AREA).copy(); e = max(2, w // 60); a[:e] = a[-e:] = a[:, :e] = a[:, -e:] = [.86, .82, .74]; c = put(c, a, x - w // 2, top + t * .06); c = over(c, stroke([(x - w * .5, top + t * .07 + h), (x + w * .5, top + t * .07 + h)], max(3, round(t * .03)), WOOD, 2))
    if cloth: c = put(c, cv2.resize(ready('fog-cloth'), (round(w * 1.12), round(h * 1.12))), x - w * .56, top + t * .02)
    return c
def leaning(p, art, x, y, u=.42):  # 땅에 기대 둔 캔버스. 위가 살짝 멀다
    h = round(u * tall(p, y)); w = round(h * art.shape[1] / art.shape[0]); a = np.dstack([cv2.resize(art, (w, h), interpolation=cv2.INTER_AREA), np.ones((h, w), np.float32)]); a[-3:, :, :3] = a[:, -3:, :3] = [.72, .66, .56]
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), np.float32([[x - w * .44, y - h * .97], [x + w * .47, y - h], [x + w * .5, y - 2], [x - w * .5, y + 3]])); return cv2.warpPerspective(a.astype(np.float32), M, (W, H))
def board(p, text, x, y, s=.26):  # 말뚝에 박은 판
    t = tall(p, y); h = round(t * s); a = write(paper(round(h * (.5 + .86 * len(text.replace(' ', ''))) + 4), h + 8).copy() * .96, h * .16, -h * .04, text, round(h * .86)); c = stroke([(x, y - t * .75), (x + 2, y)], max(3, round(t * .04)), WOOD, 1); return put(c, a, x - a.shape[1] // 2, y - t * .92, 3)
def full(a): return np.dstack([np.clip(a, 0, 1), np.ones(a.shape[:2], np.float32)]).astype(np.float32)
def region(p, a, x, y, rx, ry, k=1.0, e=.35):  # 배경 자체를 그 자리만 바꾼다. 가장자리는 붓질로 풀린다
    yy, xx = np.mgrid[:H, :W]; m = np.clip((1 - np.hypot((xx - x) / rx, (yy - y) / ry) + cv2.GaussianBlur(noise(1), (0, 0), sigmaX=12, sigmaY=5) * .9) / e, 0, 1) * k; return np.dstack([a, m]).astype(np.float32)
def specks(p, col, n, box, s, seed=0, jit=.08):  # 짧은 획을 흩뿌린다(꽃, 벌, 빛)
    c = blank(); r = rnd(seed); x0, y0, x1, y1 = box
    for _ in range(n): v = np.clip(np.array(col[r.integers(len(col))]) + r.normal(0, jit, 3), 0, 1); x, y = r.uniform(x0, x1), r.uniform(y0, y1); q = s * r.uniform(.6, 1.4); cv2.ellipse(c, (int(x), int(y)), (int(q), max(1, int(q * .5))), r.uniform(-35, 35), 0, 360, (*map(float, v), 1.0), -1, cv2.LINE_AA)
    return c
def flowers(p, x, y, w=760, h=150, k=1.0, seed=2):  # 앞쪽에 피는 노란 꽃밭
    f = np.clip(cv2.resize(src(437138, (.37, .70, .97, .93), 1000), (w, h), interpolation=cv2.INTER_AREA) * [1.12, 1.04, .72], 0, 1).astype(np.float32); n = noise(9, h, w); yy, xx = np.mgrid[:h, :w]; m = np.clip((yy - h * .42 + n * h * .16) / 9, 0, 1) * np.clip((np.minimum(xx, w - xx) - 26 + n * 22) / 30, 0, 1); return settle(put(blank(), np.dstack([f, m * k]).astype(np.float32), x, y), p, .95, .5)
@lru_cache(None)
def BROWNED(w): a = cataract(cv2.resize(scene('bridge'), (w, round(w * 9 / 16)), interpolation=cv2.INTER_AREA)); return np.clip(a + (a - a.mean((0, 1))) * (1.6 if w < 400 else 0), 0, 1).astype(np.float32)  # 작게 걸 때는 다리가 보이게
def noted(a, s): h, w = a.shape[:2]; return write(a, w * .52, h - s * 1.7, '오늘. 정확히.', s, (.93, .86, .66), .9)

S = {}  # 배경마다 따로 그리는 것: id → (장소들, 함수(장소))
def shared(*places):
    def reg(f): S[f.__name__.rstrip('_')] = (places, f); return f
    return reg
ONE, TWO, THREE = ('hay', 'poplar', 'river'), ('church', 'cliff', 'park'), ('bridge', 'lilies', 'studio')

# 1장. 당신이 그림 안에 선다
@shared(*ONE)
def ad(p): return at(p, 'me')
@shared(*ONE)
def debt(p): x, y = STAGE[p]['me']; return at(p, 'me', c=set_down(blank(), p, prop('pot', p, x + 42, y + 6, .24), y + 6))
@shared(*ONE)
def copyist(p): x, y = STAGE[p]['me']; return at(p, 'me', c=set_down(blank(), p, leaning(p, cv2.resize(ground(p), (160, 90)), x + 62, y + 6, .34), y + 6))
@shared(*ONE)
def lost(p): x, y = STAGE[p]['me']; return at(p, 'me', c=set_down(blank(), p, board(p, '옆 마을', x + round(tall(p, y) * .7), y - 8), y - 8, sizes=FINE))
@shared(*ONE)
def umbrella(p): x, y = STAGE[p]['umbrella']; t = tall(p, y); return set_down(blank(), p, over(stroke([(x + 6, y - t * .55), (x - 4, y)], max(3, round(t * .03)), WOOD, 3), put(blank(), ready('fog-parasol'), x - t * .4, y - t * .98, size=round(t * .8))), y)
@shared(*ONE)
def lunch(p): return at(p, 'lunch', own=.85)
@shared(*ONE)
def mums(p): return at(p, 'mums')
@shared(*ONE)
def tags(p):  # 뒤집어 기대 둔 캔버스 셋에 흰 번호표
    x, y = STAGE[p]['tags']; c = blank()
    for i, n in enumerate(('3', '7', '12')): a = grain(np.zeros((90, 120, 3), np.float32) + [.74, .62, .46], 437122, (.1, .75, .5, .95), .8); a[:8] = a[-8:] = a[:, :8] = a[:, -8:] = [.50, .36, .22]; a[24:70, 34:88] = WHITE; a = write(a, 38 if len(n) == 1 else 34, 16, n, 52); c = over(c, leaning(p, a, x + i * round(tall(p, y) * .16), y + i * 4, .36 + i * .03))
    return set_down(blank(), p, c, y + 6)
@shared(*ONE)
def tubes(p):  # 열어 둔 물감 상자
    x, y = STAGE[p]['tubes']; t = tall(p, y); w, h = t * .30, t * .13; m = lambda pts, col: np.dstack([np.zeros((H, W, 3), np.float32) + col, poly(pts, .8)]).astype(np.float32); c = m([(x - w, y - h * 2.6), (x + w, y - h * 2.6), (x + w, y - h), (x - w, y - h)], (.62, .46, .30)); c = over(c, m([(x - w, y - h), (x + w, y - h), (x + w * 1.1, y), (x - w * 1.1, y)], (.48, .34, .21)))
    for i, col in enumerate((YELLOW, GREEN, BLUE, PINK, YELLOW)): c = over(c, stroke([(x - w * .75 + i * w * .37, y - h * 1.1), (x - w * .7 + i * w * .37, y - h * 1.9)], max(4, round(t * .045)), col, i))
    return set_down(blank(), p, c, y, own=.8, sizes=FINE)
# 따라오는 사람들. 어느 장에 가든 그 그림 속에 있다
@shared(*ONE, *TWO, *THREE)
def doctor(p): return at(p, 'doctor')
@shared(*ONE, *TWO, *THREE)
def couple(p): return at(p, 'couple')
@shared(*ONE, *TWO, *THREE)
def sunflower(p): return at(p, 'sunflower', own=.85)
def mistbank(p, x, y, rx, ry, k=.8, seed=6): return paintin(region(p, np.zeros((H, W, 3), np.float32) + [.84, .85, .90], x, y, rx, ry, k, 1.1), ground(p), (18, 10, 5), .2, seed)
def ferry(p, dx=0, dy=0, z=1.0, k=.7, fog=True):
    x, y, w = STAGE[p]['boat']; x, y, w = x + dx, y + dy, w * z; a = ready('fog-boat', round(w)); a[..., :3] = a[..., :3] * .6; o = settle(put(blank(), a, x - w // 2, y - a.shape[0]), p, .5, .9); o[..., 3] *= k; o = paintin(o, ground(p), (8, 5, 3), .5, 7)
    return over(mistbank(p, x, y - w * .15, w * 1.3, w * .55), o) if fog else o
@shared(*ONE, *TWO, *THREE)
def boatman(p): return ferry(p)
# 열일곱 번째
@shared(*ONE)
def peek(p): x, y = STAGE[p]['easel']; return set_down(blank(), p, easel(p, BROWNED(200), x, y), y, own=.92, sizes=FINE)
@shared(*ONE)
def cover(p): x, y = STAGE[p]['easel']; return set_down(blank(), p, easel(p, BROWNED(200), x, y, cloth=True), y, sizes=FINE)
@shared(*ONE)
def askhim(p): return at(p, 'master', c=cover(p))
# 밭
@layer
def farmer(): return set_down(blank(), 'hay', prop('hat', 'hay', 800, 474), 474)
@layer
def shadow():  # 그림자 끝을 따라 꽂은 흰 말뚝
    c = blank()
    for i in range(9): x = 235 + i * 60; y = 600 + int(74 * np.sin(i / 8 * np.pi)); c = set_down(c, 'hay', stroke([(x, y - 34), (x + 1, y)], 6, WHITE, i), y, own=.9)
    return c
@layer
def straw(): return set_down(blank(), 'hay', prop('stack', 'hay', 985, 500, .62), 500)
# 강둑
@layer
def woodman(): return set_down(blank(), 'poplar', prop('hat', 'poplar', 575, 610), 610)
@layer
def count():
    a = src(437121, (.52, .30, .64, .30 + .95 * 3689 / 3658 * 9 / 16), 162, H); m = np.clip((.70 - lum(a)) / .22, 0, 1); m[:, :40] = 0; m[:, 125:] = 0; return put(blank(), np.dstack([a, cv2.GaussianBlur(m, (0, 0), 1) * .5]).astype(np.float32), 880, 0)
@layer
def hide(): o = prop('gent', 'poplar', 772, 570, 1.15); m = np.clip((.62 - lum(ground('poplar'))) / .12, 0, 1) * (np.abs(np.arange(W) - 738) < 40); o[..., 3] *= 1 - m; return set_down(blank(), 'poplar', o, 570)
# 배
@layer
def passing():
    c = blank()
    for i in range(6): c = over(c, leaning('river', monet.tint(src(437125, (.2, .2, .9, .8), 118), (437129, 437121, 437122, 437138, 437109, 437127)[i]), 420 + i * 34, 612 - i * 9, .36))
    return set_down(blank(), 'river', c, 620, own=.9, sizes=FINE)
@layer
def bucket(): c = set_down(blank(), 'river', prop('pot', 'river', 690, 560, .34), 560); m = region('river', np.zeros((H, W, 3), np.float32) + [.80, .82, .86], 700, 480, 90, 46, .7, .9); return over(c, paintin(m, ground('river'), seed=3))
@layer
def shade(): a = ground('river') * [.42, .47, .66]; q = full(a); q[..., 3] = np.clip((470 - np.arange(W)[None] + noise(30) * 40) / 90, 0, 1) * np.clip((560 - np.arange(H)[:, None] + noise(30) * 30) / 130, 0, 1) * .85; return q
# 1장 결말. 그림 하나가 화면을 채운다
def act(c, q, n, x, y, h, flip=False, own=.72): return over(c, paintin(settled(prop(n, 'hay', x, y, flip=flip, px=h), q, own), q, seed=x))
def settled(o, q, own=.72, fit=.75):  # q(배경 그림)에 색을 맞춘다
    v = lab(q[::4, ::4].reshape(-1, 3)); v = v[np.argsort(v[:, 0])]; lo, hi = v[len(v) // 50, 0], v[-len(v) // 100, 0]; u = lab(o[..., :3]); L = u[..., 0]; L = L * (1 - fit) + (lo - .04 + (hi + .05 - lo) * np.clip((L - .12) / .86, 0, 1)) * fit; k = np.linspace(0, len(v) - 1, 16).astype(int); g = cv2.GaussianBlur(v[:, 1:].astype(np.float32), (1, 2001), 0)[k]; u[..., 0] = L; u[..., 1:] = u[..., 1:] * own + np.stack([np.interp(L, v[k, 0], g[:, j]) for j in (0, 1)], -1) * (1 - own * .55); r = o.copy(); r[..., :3] = rgb(u); return r
def dark_under(c, x, y, rx, ry, k=.4, col=(.20, .20, .32)): yy, xx = np.mgrid[:H, :W]; q = blank(); q[..., :3] = col; q[..., 3] = np.clip(1.25 - np.hypot((xx - x) / rx, (yy - y) / ry), 0, 1) * k; return over(c, monet.dabs(q, (12, 7, 4), .3, 3) if k else q)
def stand_easel(c, q, art, x, y, t, cloth=False): STAGE['_'] = dict(fix=t); return over(c, paintin(settled(easel('_', art, x, y, .52, cloth), q, .9), q, seed=x))
@layer
def right(): q = src(437109, (.02, .1, .98, .1 + .96 * 3811 / 2310 * 9 / 16 * .97), W, H); c = dark_under(dark_under(full(q), 470, 690, 150, 26), 830, 690, 190, 26); c = stand_easel(c, q, src(437109, (.05, .1, .95, .95), 240, 135), 480, 690, 300); return act(act(c, q, 'master', 800, 694, 240), q, 'gent', 990, 690, 285, True)
@layer
def wrong():
    a = src(437130, (.02, .05, .98, .05 + .96 * 3811 / 2882 * 9 / 16), W, H); s = src(437136, (.05, .05, .95, .05 + .9 * 3811 / 2822 * 9 / 16), W, H); n = cv2.GaussianBlur(noise(1), (0, 0), sigmaX=40, sigmaY=5); m = np.clip((330 - np.arange(H)[:, None] + n / n.std() * 34) / 26, 0, 1)[..., None]; q = a * (1 - m) + s * m; return full(monet.dabs(q.astype(np.float32), (13, 7, 3.6), .75, 4))
def meadow(): return np.clip(src(437138, (.02, .28, .98, .28 + .96 * 3809 / 3083 * 9 / 16), W, H) * [1.05, 1.02, .88], 0, 1).astype(np.float32)
@layer
def blank_(): q = meadow(); c = stand_easel(full(q), q, paper(240, 150) * .99, 560, 660, 400); return over(act(c, q, 'master', 900, 690, 260), flowers('park', 300, 560, 760, 170))
@layer
def blame(): return full(src(437133, (.36, .625, .86, .998), W, H))
@layer
def give17(): c = full(noted(BROWNED(W).copy(), 70)); a = cv2.resize(ready('fog-cloth'), (700, 330)); a[..., :3] *= [.86, .76, .62]; return over(c, paintin(put(blank(), a, -90, 470, 9, shadow=.6), c[..., :3], (13, 7, 3.6), .6, 2))

# 2장. 아침에 건넨 것을 들고 다닌다
def holding(p, art): x, y = STAGE[p]['held']; return at(p, 'me', c=set_down(blank(), p, leaning(p, art, x, y, .5 if p == 'church' else .42), y, own=.9, sizes=FINE))
def sky_fruit(): a = src(437130, (.02, .05, .98, .75), 200, 112).copy(); a[:52] = src(437136, (.1, .05, .9, .42), 200, 52); return a
@shared(*TWO)
def v_right(p): return holding(p, src(437109, (.05, .05, .95, .95), 200, 118))
@shared(*TWO)
def v_wrong(p): return holding(p, sky_fruit())
@shared(*TWO)
def v_blank(p): return holding(p, paper(200, 118) * .99)
@shared(*TWO)
def v_blame(p): return holding(p, src(437133, (.36, .625, .86, .95), 200, 118))
@shared(*TWO)
def v_17(p): return holding(p, BROWNED(200))
# 대성당
@layer
def bell(): return set_down(blank(), 'church', prop('gent', 'church', 765, 398, px=88), 398)
@layer
def scratch(): a = ground('church'); g = lum(a)[..., None] * np.array([.80, .84, .92]); return paintin(region('church', np.clip(g, 0, 1).astype(np.float32), 180, 440, 130, 100, .95, .5), ground('church'), seed=5)
@layer
def porch(): a = ground('church') * [.50, .47, .66]; yy, xx = np.mgrid[:H, :W]; q = full(a); q[..., 3] = np.clip((1.12 - np.hypot((xx - 748) / 128, np.minimum(yy - 640, 0) / 122) + noise(9) * .03) / .12, 0, 1) * (yy > 505) * .8; o = prop('red', 'church', 750, 760, px=190); return over(q, paintin(settle(o * np.float32([.8, .78, .9, 1]), 'church'), ground('church'), seed=2))
# 절벽
@layer
def cabin(): a = ground('cliff'); r = np.clip(a * [1.14, .88, .80], 0, 1); warm = np.clip((a[..., 0] - a[..., 1] - .06) * 9, 0, 1); yy, xx = np.mgrid[:H, :W]; warm = warm * (abs(xx - 450) < 85) * (abs(yy - 268) < 62); return set_down(np.dstack([r, soft(warm, 1.5)]).astype(np.float32), 'cliff', prop('red', 'cliff', 562, 345, px=66), 345)
@layer
def sails():
    c = blank()
    for i in range(11): r = rnd(i); y = int(112 + (i * 37 % 11) * 17); h = (y - 62) * .42; c = over(c, prop('sail', 'cliff', int(560 + i * 64 + r.integers(-14, 14)), y, px=h, flip=i % 2 > 0))
    return paintin(settle(c, 'cliff'), ground('cliff'), (6, 4, 2.4), .6, 4)
@layer
def blown(): c = blank(); a = write(paper(150, 44).copy(), 8, 2, '못 찾아도 괜찮다.', 21); return paintin(settle(put(c, a, 590, 300, 16), 'cliff', .9, .7), ground('cliff'), (6, 3, 2), .85, 4)
# 공원
@layer
def bush(): B = (250, 190, 690, 470); return paintin(over(specks('park', [(.18, .13, .1)], 30, B, 9, 4, .03), specks('park', [YELLOW], 30, B, 7, 4, .04)), ground('park'), (6, 4, 2.4), .15, 4)
@layer
def bench():
    x, y, c = 660, 640, blank()
    for a, b, w in (((-78, 0), (-76, -78), 6), ((78, 0), (76, -78), 6), ((-62, 8), (-62, -30), 6), ((62, 8), (62, -30), 6), ((-84, -70), (84, -70), 9), ((-84, -54), (84, -54), 9), ((-88, -32), (88, -32), 14)): c = over(c, stroke([(x + a[0], y + a[1]), (x + b[0], y + b[1])], w, (.36, .40, .30), w))
    for i in range(4):  # 흰옷 입은 사람들. 오른쪽 끝 한 자리가 빈다
        u = x - 66 + i * 34
        for a, b, w, col in (((0, -64), (1, -36), 20, WHITE), ((1, -34), (4, -4), 19, (.74, .78, .90)), ((0, -84), (1, -83), 13, (.70, .50, .42)), ((-9, -92), (9, -93), 8, ((.80, .62, .30), (.78, .36, .34), (.30, .36, .56), (.80, .62, .30))[i])): c = over(c, stroke([(u + a[0], y + a[1]), (u + b[0], y + b[1])], w, col, i))
    return set_down(blank(), 'park', c, y + 8, own=.95, sizes=FINE)
@layer
def sunnyspot(): return region('park', np.clip(ground('park') * [1.26, 1.18, .95] + [.07, .055, 0], 0, 1).astype(np.float32), 640, 662, 330, 58, .95, .5)
# 따라온 사람들의 말
@shared(*TWO)
def doctor_v(p): x, y = STAGE[p]['doctor']; return region(p, cataract(ground(p)), x - 10, y - tall(p, y) * 1.15, 200, 170, .6, .9)  # 의사 머리 위만 갈색으로 가라앉는다
@shared(*TWO)
def couple_v(p): x, y = STAGE[p]['couple']; x -= 150; return set_down(blank(), p, easel(p, src(*MISTY, 200, 118), x, y, .46), y, own=.9, sizes=FINE)
@shared(*TWO)
def boatman_v(p): return ferry(p, 150, -14, .55, 1, False)
@shared(*TWO)
def sunflower_v(p):
    x = {'church': 560, 'cliff': 640, 'park': 690}[p]; yy, xx = np.mgrid[:H, :W]; d = np.hypot(xx - x, yy - 50); c = blank(); c[..., :3] = [1, .92, .62]; c[..., 3] = np.clip(1 - d / 330, 0, 1) ** 1.7 * .75; r = rnd(3)
    for t, q, g, b in zip(r.uniform(0, 6.28, 70), 46 * r.uniform(0, 1, 70) ** .6, r.uniform(.84, .96, 70), r.uniform(.5, .74, 70)): X, Y, u, v = x + np.cos(t) * q, 50 + np.sin(t) * q, np.sin(t) * 12, np.cos(t) * 12; cv2.line(c, (int(X - u), int(Y + v)), (int(X + u), int(Y - v)), (1, g, b, 1), 9, cv2.LINE_AA)
    return paintin(c, ground(p), (12, 7, 4), .5, 5)
# 물감 가게
@shared(*TWO)
def lemon(p): x, y = STAGE[p]['book']; return paintin(settle(specks(p, [YELLOW], 16, (x + 90, min(y, 706) - 34, x + 190, min(y, 706)), 7, 3, .05), p, 1, .3), ground(p), (7, 4, 2.4), .4, 2)
@shared(*TWO)
def bulk(p): x, y = STAGE[p]['flowers']; return paintin(flowers(p, x, y - 40, 860, 720 - y + 60), ground(p), (9, 5, 3), .6, 3)
@shared(*TWO)
def label(p): x, y = STAGE[p]['sign']; return set_down(blank(), p, board(p, '노랑', x + 30, y, .34), y, own=.95)
def shard(p, x, y):  # 땅에 세워 둔 갈색 유리. 지나간 빛이 갈색으로 눕는다
    h = min(tall(p, y), 260) * .30; m = poly([(x - h * .42, y - h * .55), (x - h * .05, y - h), (x + h * .45, y - h * .70), (x + h * .30, y), (x - h * .30, y)], 1); e = np.clip(m - cv2.erode(m, np.ones((4, 4))), 0, 1)[..., None]
    return over(paintin(region(p, cataract(ground(p)), x + h * .9, y + h * .02, h * 1.5, h * .30, .6, .7), ground(p), seed=2), np.dstack([cataract(ground(p)) * 1.15 * (1 - e) + np.array([.93, .74, .42]) * e, m * .8]).astype(np.float32))
@shared(*TWO)
def amber(p): x, y = STAGE[p]['glass']; return shard(p, x, y)
@shared(*TWO)
def ledger(p):  # 펼쳐 둔 장부
    x, y = STAGE[p]['book']; t = min(tall(p, y), 260) * .16; m = lambda pts, col: np.dstack([np.zeros((H, W, 3), np.float32) + col, poly(pts, .8)]).astype(np.float32); c = m([(x - t * 2.1, y - t * .2), (x - t * 1.7, y - t * 1.3), (x, y - t * 1.1), (x + t * 1.7, y - t * 1.3), (x + t * 2.1, y - t * .2), (x, y)], WHITE)
    for i in range(4): c = over(c, stroke([(x - t * 1.6, y - t * (.35 + i * .24)), (x - t * .3, y - t * (.25 + i * .24))], 3, OCHRE, i))
    return set_down(blank(), p, over(over(c, stroke([(x, y - t * 1.1), (x, y)], 3, BROWN, 1)), stroke([(x + t * .4, y - t * .5), (x + t * 1.5, y - t * .6)], 4, (.7, .2, .15), 2)), y, own=.95)
# 마차에서 만난 사람
WHO.update(o1=('hat', 1), o2=('red', .97), o3=('black', .97))
@shared(*TWO)
def first(p): return at(p, 'old', 'o1')
@shared(*TWO)
def second(p): return at(p, 'old', 'o2')
@shared(*TWO)
def third(p): return at(p, 'old', 'o3')
# 2장 결말
@layer
def fine(): q = meadow(); return over(act(act(full(q), q, 'master', 470, 640, 250), q, 'gent', 760, 650, 290, True), flowers('park', 260, 560, 760, 170))
def fogland(): return src(*MISTY, W, H)
@layer
def fogged():
    q = fogland(); o = settled(prop('gent', 'hay', 760, 650, px=300, flip=True), q, .6); y = np.arange(H)[:, None, None]; k = np.clip((y - 430) / 30, 0, 1) * np.clip((620 - y) / 30, 0, 1); o[..., :3] = o[..., :3] * (1 - k * .75) + lum(o)[..., None] * np.array([1.5, 1.22, .40]) * k * .75; c = act(full(q), q, 'master', 480, 640, 250)
    return over(over(c, paintin(np.clip(o, 0, 1), q, seed=1)), paintin(specks('hay', [YELLOW], 40, (700, 520, 850, 660), 5, 2), q, (6, 4, 2.4), .5, 2))
@layer
def squeeze():
    q = paper(W, H).copy() * [.98, .97, .95]; P = [([(478, 416), (492, 380), (506, 348)], 104)] + [([(490 + dx * .5, 342), (490 + dx * .8, 270), (490 + dx, 342 - l)], 42) for dx, l in ((-82, 168), (-20, 222), (46, 218), (106, 166))] + [([(466, 424), (396, 392), (346, 334)], 45)]; m = np.zeros((H, W), np.float32)
    for p, w in P: m = np.maximum(m, stroke(p, w, YELLOW, w)[..., 3])
    a = grain(np.zeros((H, W, 3), np.float32) + YELLOW, 437122, (.1, .75, .5, .95), .8); return over(full(q), np.dstack([a, m * np.clip(.90 + noise(3) * .10, 0, 1)]).astype(np.float32))
def orchard(): return src(437106, (.02, .05, .98, .05 + .96 * 3811 / 2363 * 9 / 16 * .96), W, H)
@layer
def bigtags():
    q = orchard(); c = stroke([(150, 250), (620, 330), (1130, 236)], 5, WOOD, 1)
    for i, n in enumerate(('노랑', '파랑', '초록', '분홍')):
        a = paper(190, 150).copy(); a[-30:] = a[-30:] * .3 + np.array((YELLOW, BLUE, GREEN, PINK)[i]) * .7; c = put(c, write(a, 30, -4, n, 88), 200 + i * 232, (276, 316, 312, 266)[i], (-6, -2, 3, 7)[i])
    c = over(full(q), paintin(settled(c, q, .95, .5), q, (9, 5, 2.6), .85, 3)); return act(c, q, 'master', 640, 700, 200)
@layer
def throughglass(): a = scene('bridge'); yy, xx = np.mgrid[:H, :W]; d = np.hypot(xx - 800, yy - 350); c = disc(full(a), cataract(a), 800, 350, 270); return over(c, paintin(settled(easel_at(BROWNED(300), 290, 690, 470), a, .92), a, seed=2))
def easel_at(art, x, y, t): STAGE['_'] = dict(fix=t); return easel('_', art, x, y, .52)

# 3장. 어젯밤의 결과
@shared(*THREE)
def d_fine(p): x, y = STAGE[p]['me']; return at(p, 'me', c=set_down(blank(), p, prop('bloom', p, x + 58, y - round(tall(p, y) * .42), .22), y, own=.9))
@shared(*THREE)
def d_fogged(p):
    x, y = STAGE[p]['me']; t = tall(p, y); o = prop('gent', p, x, y); v = np.arange(H)[:, None, None]; k = np.clip((v - y + t * .62) / 12, 0, 1) * np.clip((y - t * .22 - v) / 12, 0, 1); o[..., :3] = np.clip(o[..., :3] * (1 - k * .8) + lum(o)[..., None] * np.array([1.7, 1.38, .42]) * k * .8, 0, 1); return set_down(blank(), p, o, y, own=.92)
@shared(*THREE)
def d_squeeze(p): return holding(p, cv2.resize(L['squeeze']()[60:560, 230:1118, :3], (200, 113), interpolation=cv2.INTER_AREA))
@shared(*THREE)
def d_bigtags(p): x, y = STAGE[p]['held']; return at(p, 'me', c=set_down(blank(), p, board(p, '문', x - 10, y, .30), y, own=.95))
@shared(*THREE)
def d_glass(p): return over(at(p, 'me'), shard(p, *STAGE[p]['glass']))
# 다리
@layer
def rail(): a = ground('bridge'); q = np.clip(a * [.80, .96, 1.14], 0, 1); x = np.arange(W)[None]; m = np.clip((a[..., 2] - a[..., 0] + .02) * 8, 0, 1) * (np.arange(H)[:, None] < 400) * np.clip((330 - np.abs(x - 640) + noise(20) * 20) / 30, 0, 1); return np.dstack([q, soft(m, 1.2)]).astype(np.float32)
@layer
def under():  # 넷이 다리 그늘에 서 있다
    c = blank()
    for n, x, y, f in (('hat', 440, 566, 0), ('gent', 520, 574, 0), ('red', 590, 568, 0), ('gent', 668, 572, 1)): c = set_down(c, 'bridge', prop(n, 'bridge', x, y, px=128, flip=bool(f)) * np.float32([.8, .8, .9, 1]), y, front=False, sizes=FINE)
    return c
@layer
def willow(): a = src(437137, (.02, .04, .20, .42), 330, 400); m = np.clip((lum(a) - .30) / .22, 0, 1); return paintin(settle(put(blank(), np.dstack([a, soft(m, 1)]).astype(np.float32), 20, 0), 'bridge', .8, .5), ground('bridge'), (8, 5, 3), .7, 3)
# 물가
@layer
def lily(): return paintin(prop('redlily', 'lilies', 640, 470, px=110), ground('lilies'), (9, 5, 3), .7, 3)
@layer
def wade():  # 물에 비친 얼굴과 물결
    c = blank()
    for i in range(4): cv2.ellipse(c, (300, 455), (70 + i * 52, 16 + i * 12), 0, 0, 360, (.55, .68, .80, .75 - i * .15), 5 - i, cv2.LINE_AA)
    return over(paintin(c, ground('lilies'), (10, 6, 3.4), .5, 3), set_down(blank(), 'lilies', prop('red', 'lilies', 300, 458, px=190), 458))
@layer
def skyin(): a = src(437110, (.03, .1, .97, .1 + .94 * 2820 / 3722 * 9 / 16), W, H)[::-1]; return paintin(region('lilies', np.clip(a * [.62, .74, .90], 0, 1).astype(np.float32), 700, 300, 420, 120, .72, .8), ground('lilies'), (16, 9, 5), .3, 6)
# 작업실
@layer
def curtain(): c = blank(); c[..., :3] = [1, .96, .82]; x = np.arange(W)[None]; y = np.arange(H)[:, None]; c[..., 3] = np.clip(1 - np.abs(x - 900 + y * .5) / 210, 0, 1) ** .8 * .62; return c
@layer
def stack():
    c = blank(); a = src(437138, (.1, .3, .9, .9), 200, 128)
    for i in range(6): c = over(c, leaning('studio', cataract(a, i / 5), 255 + i * 142, 716 - i % 2 * 5, .30))
    return set_down(blank(), 'studio', c, 730, own=.95, fit=.5)
@layer
def stove():
    a = cataract(src(437109, (.1, .1, .9, .9), 230, 140)); h, w = a.shape[:2]; yy, xx = np.mgrid[:h, :w]; d = (w - xx) + yy * 1.2 + noise(9, h, w) * 14; m = np.clip((d - 120) / 5, 0, 1); a = a * np.clip((d - 120) / 60, .08, 1)[..., None]; c = put(blank(), np.dstack([a, m]).astype(np.float32), 372, 606, -8, size=165)
    return set_down(blank(), 'studio', over(specks('studio', [(.22, .20, .24), (.4, .38, .4)], 40, (350, 680, 600, 716), 7, 2, .04), c), 740, own=.9)
# 모인 사람들
@shared(*THREE)
def back(p): return at(p, 'old', 'o3')
@shared(*THREE)
def doctor_w(p): return at(p, 'chair')
@shared(*THREE)
def couple_w(p): x, y = STAGE[p]['leaf']; return set_down(blank(), p, leaning(p, BROWNED(200), x, y, .28), y, own=.92, sizes=FINE)
@shared(*THREE)
def boatman_w(p): x, y = STAGE[p]['pot']; o = prop('pot', p, x, y, .30); a = cv2.resize(ready('fog-cloth'), (round(tall(p, y) * .40), round(tall(p, y) * .16))); return set_down(blank(), p, put(o, a, x - a.shape[1] // 2, y - tall(p, y) * .36), y)
@shared(*THREE)
def sunflower_w(p): x, y = STAGE[p]['sunflower']; t = tall(p, y); o = stroke([(x - 10, y - t * .5), (x - t * .10, y - t * .85), (x - t * .28, y - t * .88), (x - t * .36, y - t * .70)], max(5, round(t * .03)), (.27, .40, .22), 4); return set_down(blank(), p, put(o, ready('fog-bloom'), x - t * .50, y - t * .78, -150, size=round(t * .27)), y, own=.9)
# 둘이
@shared(*THREE)
def say(p): return at(p, 'master')
@shared(*THREE)
def askfog(p): x, y = STAGE[p]['master']; t = tall(p, y); return over(at(p, 'master'), mistbank(p, x + 60, y - t * .45, t * .8, t * .42, .5, 3))
@shared(*THREE)
def givebrush(p): x, y = STAGE[p]['easel']; return at(p, 'master', c=set_down(blank(), p, easel(p, cv2.resize(ground(p)[:, 160:1120], (150, 113)), x, y, .40), y, own=.9, sizes=FINE))
# 마지막 빛
@layer
def brown(): q = blank(); n = cv2.GaussianBlur(noise(1), (0, 0), sigmaX=16, sigmaY=3); n /= n.std(); q[..., :3] = np.array([.44, .29, .12]) * (1 + n[..., None] * .10); q[..., 3] = .74; cold = np.clip(noise(46) * .8 - .9, 0, 1)[..., None]; q[..., :3] = q[..., :3] * (1 - cold) + np.array([.34, .44, .56]) * cold; return q
BLOOM = {'bridge': (120, 500, 1180, 710), 'lilies': (120, 380, 1200, 700), 'studio': (60, 60, 1220, 640)}
@shared(*THREE)
def byheart(p): return paintin(settle(specks(p, [PINK, (.95, .80, .82), (.80, .42, .50)], 130, BLOOM[p], 11, 5, .04), p, 1.05, .35), ground(p), (10, 6, 3), .15, 5)
@shared(*THREE)
def aloud(p): return paintin(settle(specks(p, [YELLOW, (.93, .62, .18), (.96, .84, .36), (.80, .60, .30), (.98, .90, .62)], 130, BLOOM[p], 11, 9, .03), p, 1.05, .35), ground(p), (10, 6, 3), .15, 5)

# 3장 결말
@layer
def surgery(): a = src(437111, (.015, .05, .985, .05 + .97 * 3811 / 2292 * 9 / 16 * .97), W, H); b = np.clip(a * [.62, .82, 1.18], 0, 1).astype(np.float32); c = disc(full(b), a, 440, 360, 190); c = disc(c, a, 860, 360, 190); return over(c, stroke([(628, 350), (650, 330), (672, 350)], 9, (.45, .34, .2), 1))
@layer
def hang17():  # 어두운 벽. 여기서는 액자가 맞다
    q = np.zeros((H, W, 3), np.float32) + [.33, .29, .35]; q = grain(q, 437137, (.5, .3, .95, .9), 1.2).astype(np.float32); y = np.arange(H)[:, None]; q[610:] = q[610:] * [.72, .66, .62]; c = over(full(q), glow(640, 250, 620, (1, .9, .7), .5)); a = np.pad(noted(BROWNED(640).copy(), 42), ((16, 16), (16, 16), (0, 0))); a[:16] = a[-16:] = a[:, :16] = a[:, -16:] = [.50, .38, .20]
    c = put(c, a, 304, 70, shadow=.7); c = put(c, write(paper(96, 30).copy() * .9, 6, 0, '오늘. 정확히.', 17), 1010, 380, 0, shadow=.3); q = c[..., :3].astype(np.float32); return act(dark_under(c, 830, 690, 90, 18, .5, (.08, .07, .12)), q, 'black', 830, 694, 270)
@layer
def confess(): return full(src(437135, (.03, .13, .97, .13 + .94 * 3811 / 2880 * 9 / 16), W, H))
@layer
def eyes():
    a = src(437137, (.02, .04, .975, .96), W, 640); q = np.zeros((H, W, 3), np.float32) + [.90, .89, .88]; x = np.linspace(-1, 1, W); y = np.arange(H)[:, None]; top, bot = 150 - 110 * x ** 2, 560 + 110 * x ** 2; v = (y - top) / (bot - top); m = cv2.remap(a, np.broadcast_to(((np.arcsin(x * .96) / np.arcsin(.96) + 1) / 2 * (W - 1)), (H, W)).astype(np.float32), (np.clip(v, 0, 1) * 639).astype(np.float32), cv2.INTER_LINEAR)
    k = np.clip(np.minimum(y - top, bot - y), 0, 1)[..., None]; q = q * (1 - .12 * np.clip((y - bot) / 200, 0, 1)[..., None]); q = (q * (1 - k) + m * k).astype(np.float32); c = dark_under(dark_under(full(q), 660, 700, 110, 16, .4), 520, 696, 50, 12, .4); return act(act(c, q, 'master', 660, 700, 190), q, 'red', 520, 696, 200)
@layer
def closed():
    q = orchard(); c = full(q)
    for x, y, rx in ((560, 650, 150), (810, 664, 130), (400, 640, 60), (1060, 654, 120), (190, 650, 130)): c = dark_under(c, x, y, rx, 18, .4, (.22, .28, .18))
    c = stand_easel(c, q, paper(240, 150) * .99, 570, 650, 380); return act(act(act(act(c, q, 'master', 810, 664, 235), q, 'gent', 400, 640, 250), q, 'couple', 1060, 654, 250), q, 'bench', 190, 650, 170)
@layer
def quit(): q = src(437110, (.03, .28, .97, .28 + .94 * 2820 / 3722 * 9 / 16), W, H); return over(act(full(q), q, 'gent', 590, 640, 210), np.dstack([q, np.clip((np.arange(H)[:, None] - 612 + noise(5) * 12) / 10, 0, 1)]).astype(np.float32))
@layer
def realfog():
    q = fogland(); c = full(q)
    for n, x, y, h, k in (('crowd', 250, 330, 90, .16), ('black', 965, 440, 150, .30), ('hat', 1090, 470, 170, .24)): o = settled(prop(n, 'hay', x, y, px=h), q, .5); o[..., 3] *= k; c = over(c, paintin(o, q, seed=x))
    return act(act(dark_under(c, 720, 612, 130, 14, .25, (.45, .46, .52)), q, 'red', 660, 606, 215, own=.55), q, 'gent', 770, 612, 225, True, own=.55)

def ui():  # 바탕은 안개 낀 강, 카드 색은 원화에서
    a = src(437126, (.03, .05, .97, .95), 900, 1400); q = monet.lab(cv2.GaussianBlur(a, (0, 0), 1.2)); q[..., 0] = .885 + (q[..., 0] - q[..., 0].mean()) * .35; q[..., 1:] = q[..., 1:] * .6; save(monet.rgb(q), f'{G}/ui/ground.webp')
    for i, (p, b) in enumerate(((437122, (.05, .8, .5, .97)), (437121, (.05, .32, .24, .60)), (437138, (.45, .5, .9, .9)), (437127, (.1, .55, .9, .85)), (437107, (.18, .32, .5, .6)), (437129, (.05, .45, .95, .75))), 1):
        a = np.asarray(Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f'../../godot/ui/coat-{i}.webp')).convert('RGBA'), np.float32) / 255; h, w = a.shape[:2]; q = monet.lab(src(p, b, w, h)); m = q.reshape(-1, 3).mean(0); q[..., 0] = .845 + (q[..., 0] - m[0]) * .28; q[..., 1:] = m[1:] + (q[..., 1:] - m[1:]) * .7; Image.fromarray((np.dstack([monet.rgb(q), a[..., 3]]) * 255).astype(np.uint8)).save(f'{G}/ui/coat-{i}.webp', quality=86)
def one(n):  # n: 배경, 결말처럼 한 장뿐인 것, 또는 (장소, id)
    cv2.setNumThreads(1); kit.rng = globals()['rng'] = rnd(sum(map(ord, ''.join(n)))); f = f'{G}/layers/{n if isinstance(n, str) else "/".join(n)}.webp'; os.makedirs(os.path.dirname(f), exist_ok=True)
    if n in PLACE: return save(scene(n), f'{G}/art/{n}.webp', 88)
    Image.fromarray((np.clip(L[n]() if isinstance(n, str) else S[n[1]][1](n[0]), 0, 1) * 255).astype(np.uint8)).save(f, quality=86, alpha_quality=90, method=4)
if __name__ == '__main__':
    want = sys.argv[2:]; jobs = [n for n in [*PLACE, *L, *((p, i) for i, (ps, _) in S.items() for p in ps)] if not want or (n if isinstance(n, str) else n[1]) in want or n[0] in want]
    with ProcessPoolExecutor(4) as x: list(x.map(clip, [n for n in CUT if not os.path.exists(f'cutout/fog-{n}.png')])); list(x.map(one, jobs))
    if not want: ui()
