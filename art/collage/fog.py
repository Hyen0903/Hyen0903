"""'안개 탓'의 그림. 전부 모네 원화를 자르고 오려 붙였다. python fog.py ../../godot/fog [id ...]"""
import monet
from layers import *
from layers import R as rnd
L.clear()
# 배경: (작품, 왼쪽, 위, 오른쪽). 아래쪽은 화면 비율대로
PLACE = {'hay': (437122, .02, .16, .975), 'poplar': (437121, .02, .30, .97), 'river': (437125, .02, .28, .975), 'church': (437124, .03, .035, .97), 'cliff': (437113, .015, .20, .985), 'park': (437107, .015, .10, .985),
    'bridge': (437127, .02, .20, .975), 'lilies': (437137, .02, .04, .975), 'studio': (437115, .03, .20, .97)}
def scene(n):
    i, x0, y0, x1 = PLACE[n]; w, h = Image.open(f'src/{i}.jpg').size; return src(i, (x0, y0, x1, y0 + (x1 - x0) * w / h * 9 / 16), W, H)
# 오릴 것: (작품, 상자, 폭, 외곽선들(퍼센트)). 외곽선이 없으면 상자 안을 알아서
CUT = {'man': (437104, (.2, .13, .78, .92), 420, [[(38,8),(46,2),(56,3),(64,8),(66,15),(74,16),(75,20),(84,25),(92,38),(76,42),(77,52),(72,58),(72,70),(74,85),(66,86),(64,74),(62,64),(46,62),(40,72),(46,82),(34,84),(28,80),(26,84),(24,94),(15,96),(14,84),(10,82),(10,68),(4,54),(8,47),(2,43),(2,36),(16,30),(26,24),(40,19)]]),
    'couple': (437133, (.29, .455, .47, .68), 460, [[(28,9),(38,7),(48,11),(49,15),(45,22),(42,27),(47,36),(45,46),(49,75),(50,88),(46,94),(38,97),(22,93),(15,86),(18,72),(26,58),(30,48),(32,36),(34,30),(32,26),(25,28),(24,18)], [(67,6),(76,5),(79,12),(77,20),(85,25),(89,45),(87,55),(85,70),(84,88),(80,92),(68,91),(69,70),(67,56),(63,58),(63,92),(61,92),(60,57),(58,53),(62,38),(65,26),(70,21),(68,13)]]),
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

def fig(c, n, x, y, h, flip=False, k=1.0, lift=.05, shadow=.35):  # 발끝이 y에 닿게 세운다
    a = ready('fog-' + n, flip=flip); a[..., :3] = np.clip(a[..., :3] * (1 - lift) + np.array([.86, .88, 1]) * lift, 0, 1); return put(c, a, x, y - h, size=round(h * a.shape[1] / a.shape[0]), k=k, shadow=shadow)
def frame(a, m=5):  # 틀에 맨 캔버스: 흰 옆면과 모서리 그늘
    a = np.pad(a, ((m, m), (m, m), (0, 0)), constant_values=.93).copy(); a[-m:] *= .8; a[:, -m:] *= .86; return a
def canvas(c, a, x, y, rot=0): return put(c, frame(np.clip(a, 0, 1)), x, y, rot, shadow=.55)
def small(a, tag=None):  # 왼쪽 아래에 기대 둔 작은 캔버스
    c = canvas(blank(), a, 26, 700 - a.shape[0] - 14, 3); return put(c, sheet(74, 40, (12, 4, tag, 26)), 150, 640, -5, shadow=.4) if tag else c
def cataract(a, k=1.0):  # 선생님 눈: 번지고, 노랑이 갈색으로 가라앉는다. 푸른 데만 얼룩으로 남는다
    b = cv2.GaussianBlur(a, (0, 0), max(2, a.shape[1] / 110)); l = lum(b)[..., None]; cold = np.clip((b[..., 2:] - b[..., :1] - .02) * 3, 0, 1); q = np.array([.62, .42, .20]) * (.30 + l * 1.05); q = q * (1 - cold * .55) + np.array([.30, .38, .48]) * (.35 + l * .8) * cold * .55; return np.clip(a * (1 - k) + q * k, 0, 1).astype(np.float32)
def rag(h, w, e=26, seed=0):  # 붓이 지나가다 만 가장자리
    r = rnd(seed); n = cv2.GaussianBlur(r.standard_normal((h, w)).astype(np.float32), (0, 0), sigmaX=34, sigmaY=3); n /= n.std(); y, x = np.mgrid[:h, :w]; d = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)); return np.clip((d - e + n * e * .45) / 16, 0, 1).astype(np.float32)
def patch(c, a, x, y, k=1.0, e=26, seed=0, rot=0): return put(c, np.dstack([a, rag(*a.shape[:2], e, seed) * k]), x, y, rot)
def strokes(c, col, x, y, w, h, rot=0, seed=0):  # 물감 한 번 찍기
    a = np.zeros((h, w, 3), np.float32) + col; a = grain(a, 437122, (.1, .75, .5, .95), .5); return put(c, np.dstack([a, bristle(w, h, seed)]).astype(np.float32), x, y, rot, shadow=.2)
def disc(c, a, x, y, r):  # 동그랗게 잘라 얹는다(유리알)
    yy, xx = np.mgrid[:H, :W]; d = np.hypot(xx - x, yy - y); rim = np.clip(1 - np.abs(d - r) / 5, 0, 1)[..., None]; q = np.dstack([np.clip(a * (1 - rim) + rim * [.45, .34, .2], 0, 1), np.clip(r + 4 - d, 0, 1)]); return over(c, q.astype(np.float32))
def mist(k=.66):  # 결말 뒤에 까는 옅은 안개. 앞에 쌓인 것들을 가라앉힌다
    a = blank(); a[..., :3] = [.88, .885, .92]; a[..., 3] = np.clip(k + noise(90) * .06, 0, 1); return a
def show(a, w=700, y=40, rot=0): a = cv2.resize(a, (w, round(w * a.shape[0] / a.shape[1])), interpolation=cv2.INTER_AREA); return canvas(mist(), a, (W - w) // 2, y, rot)
def tube(c, col, x, y, rot=0, w=120, name=None):  # 물감 튜브. 몸통은 붓질한 납색, 끝에 짠 물감
    h = int(w * .30); q = np.zeros((h, w, 4), np.float32); t = np.arange(h)[:, None] / h; q[..., :3] = np.array([.74, .75, .78]) * (.72 + .42 * np.sin(t * np.pi))[..., None]; b = int(w * .74); q[int(h * .06):int(h * .94), :b, 3] = 1; q[int(h * .22):int(h * .78), b:int(w * .86), 3] = 1; q[:, :int(w * .05), :3] *= .8
    q[int(h * .06):int(h * .94), int(w * .26):int(w * .62), :3] = np.array(col) * (.8 + .3 * np.sin(t[int(h * .06):int(h * .94)] * np.pi))[..., None]; q[int(h * .3):int(h * .7), int(w * .86):, :3] = col; q[int(h * .3):int(h * .7), int(w * .86):, 3] = 1
    q[..., :3] = grain(q[..., :3], 437122, (.1, .75, .5, .95), .8); q = write(q, w * .27, h * .08, name, int(h * .72)) if name else q; return put(c, q, x, y, rot, shadow=.4)
YELLOW, OCHRE, BLUE, GREEN, PINK, BROWN = (.93, .77, .22), (.80, .58, .20), (.33, .43, .68), (.36, .52, .36), (.86, .58, .62), (.42, .29, .16)
SEAT = (437133, (.56, .66, .86, .985)); FLOWERS = (437138, (.35, .45, .95, .95)); MISTY = (437123, (.03, .12, .97, .92)); POND = (437127, (.05, .45, .95, .95)); GOLD = (437129, (.20, .26, .62, .60))

# 1장. 들어온 사정(왼쪽 아래)
@layer
def ad(): return put(blank(), sheet(196, 118, (20, 12, '눈 좋은 사람', 32), (20, 46, '구함', 32), (20, 84, '말수 적으면 우대', 22, (.5, .5, .56))), 24, 566, -4, shadow=.5)
@layer
def debt(): return put(blank(), sheet(150, 150, (18, 8, '외상', 34), (18, 50, '물감', 24), (18, 76, '물감', 24), (18, 102, '아버지 것', 24, RED)), 30, 540, 5, shadow=.5)
@layer
def copyist(): a = src(437122, (.18, .2, .76, .8), 176); return canvas(canvas(blank(), a, 20, 520, -5), np.clip(a * [.92, 1.02, 1.12], 0, 1), 62, 552, 4)
@layer
def lost(): c = put(blank(), sheet(150, 56, (18, 8, '옆 마을', 32)), 40, 560, -14, shadow=.5); return over(stroke([(110, 596), (114, 716)], 9, (.36, .26, .18), 2), c)
# 손수레(아래 가운데)
@layer
def umbrella(): return over(stroke([(300, 560), (312, 700)], 6, (.35, .25, .16), 3), fig(blank(), 'parasol', 210, 610, 170))
@layer
def lunch(): return fig(blank(), 'basket', 350, 712, 150)
@layer
def tags():
    c = blank()
    for i, (n, s) in enumerate((('3', 60), ('7', 74), ('12', 96))): c = put(c, sheet(s, s, (s * .16, -s * .02, n, int(s * .8))), 590 + i * 44, 690 - s - i * 6, (-8, 5, -3)[i], shadow=.4)
    return c
@layer
def tubes():
    c = blank()
    for i, (col, n) in enumerate(((YELLOW, '노랑'), (GREEN, '초록'), (BLUE, '파랑'))): c = tube(c, col, 560 + i * 10, 548 + i * 50, -3 + i * 3, 172, n)
    return c
@layer
def mums(): return fig(blank(), 'mums', 440, 604, 210)
# 밭
@layer
def farmer(): return fig(blank(), 'gent', 838, 470, 150)
@layer
def shadow():
    p = sheet(330, 34); [cv2.line(p, (12 + i * 17, 0), (12 + i * 17, 20 if i % 5 == 0 else 11), (.3, .3, .4), 2) for i in range(19)]; return put(blank(), p, 330, 536, -3, shadow=.4)
@layer
def straw(): return fig(blank(), 'stack', 930, 560, 92, shadow=.3)
# 강둑
@layer
def woodman(): return fig(blank(), 'black', 640, 470, 150)
@layer
def count():
    a = src(437121, (.52, .30, .64, .30 + .95 * 3689 / 3658 * 9 / 16), 162, H); m = np.clip((.70 - lum(a)) / .22, 0, 1); m[:, :40] = 0; m[:, 125:] = 0; return put(blank(), np.dstack([a, cv2.GaussianBlur(m, (0, 0), 1) * .5]).astype(np.float32), 880, 0)
@layer
def hide(): c = fig(blank(), 'gent', 676, 520, 170, shadow=0); a = scene('poplar'); m = np.clip((.62 - lum(a)) / .12, 0, 1) * (np.abs(np.arange(W) - 742) < 40); c[..., 3] *= 1 - m; return c
# 배
@layer
def passing():
    c = blank()
    for i in range(7): t = i / 6; c = canvas(c, monet.tint(src(437125, (.2, .2, .9, .8), 118), (437129, 437121, 437122, 437138, 437109, 437124, 437127)[i]), 250 + i * 86, 400 - abs(3 - i) * 5, 5 - i * 1.6)
    return c
@layer
def bucket(): c = fig(blank(), 'pot', 800, 600, 110, lift=.28); return patch(c, src(437123, (.2, .2, .8, .5), 150, 56), 818, 480, .95, 10)
@layer
def shade(): a = cataract(scene('river')) * .4 + scene('river') * [.45, .5, .7] * .6; q = blank(); q[..., :3] = a; q[..., 3] = np.clip((420 - np.arange(W)[None] + noise(30) * 40) / 60, 0, 1) * np.clip((500 - np.arange(H)[:, None]) / 90, 0, 1) * .85; return q
# 따라오는 사람들(오른쪽 아래, 장이 바뀌어도 남는다)
@layer
def doctor(): return fig(blank(), 'man', 1060, 716, 330, True, lift=.10)
@layer
def couple(): return fig(blank(), 'couple', 838, 706, 240)
@layer
def boatman(): return fig(blank(), 'boat', 40, 420, 96, k=.9, lift=0, shadow=0)
@layer
def sunflower(): return fig(blank(), 'sunflower', 1010, 714, 235)
# 열일곱 번째(왼쪽 위)
BROWNED = lambda w: cataract(cv2.resize(scene('bridge'), (w, round(w * 9 / 16)), interpolation=cv2.INTER_AREA))
def noted(a, s): h, w = a.shape[:2]; return write(a, w * .52, h - s * 1.5, '오늘. 정확히.', s, (.93, .86, .66), .9)
def covered(c, x, y, w): c = canvas(c, BROWNED(w), x, y, -3); a = ready('fog-cloth'); a = cv2.resize(a, (int(w * 1.12), int(w * .56))); return put(c, a, x - w * .04, y - 8, -3, shadow=.4)
@layer
def peek(): return canvas(blank(), noted(BROWNED(290), 24), 60, 70, -3)
@layer
def cover(): return covered(blank(), 60, 80, 270)
@layer
def askhim(): return fig(covered(blank(), 60, 80, 270), 'master', 690, 572, 160)
# 1장 결말
@layer
def right(): return put(show(src(437109, (.02, .1, .98, .95), 760)), sheet(120, 110, (34, -8, '7', 96)), 880, 440, 6, shadow=.5)
@layer
def wrong():
    a = src(437130, (.02, .04, .98, .75), 760); s = src(437136, (.1, .05, .9, .42), 760, 250); h = a.shape[0]; n = cv2.GaussianBlur(noise(1, h, 760), (0, 0), sigmaX=40, sigmaY=4); m = np.clip((205 - np.arange(h)[:, None] + n / n.std() * 18) / 8, 0, 1)[..., None]; q = np.zeros_like(a); q[:250] = s; return show(a * (1 - m) + q * m)
@layer
def blank_():
    a = paper(760, 430).copy(); a = write(a, 600, 366, '서명', 46, (.55, .3, .2)); c = show(a); f = src(437138, (.35, .72, .97, .935), W, 330); m = np.clip((np.arange(330)[:, None] - 130 + noise(18, 330, W) * 24) / 40, 0, 1); return put(c, np.dstack([f, m]).astype(np.float32), 0, 390)
@layer
def blame(): a = src(437133, (.26, .60, .86, .975), 760); return show(a)
@layer
def give17(): c = canvas(mist(), noted(BROWNED(700), 46), 290, 50); a = cv2.resize(ready('fog-cloth'), (560, 240)); return put(c, a, 170, 430, 5, shadow=.5)

# 2장. 아침의 결과(왼쪽 아래)
@layer
def v_right(): return small(src(437109, (.1, .1, .9, .95), 200), '7')
@layer
def v_wrong(): return small(L['wrong']()[45:470, 290:990, :3][::3, ::3].copy())
@layer
def v_blank(): return small(write(paper(200, 120).copy(), 128, 84, '서명', 30, (.55, .3, .2)))
@layer
def v_blame(): return small(src(*SEAT, 200))
@layer
def v_17(): return small(noted(BROWNED(210), 18))
# 대성당
@layer
def bell(): return fig(blank(), 'gent', 1010, 150, 110)
@layer
def scratch(): a = scene('church')[300:520, 230:470]; g = lum(a)[..., None] * [.92, .94, 1.0] * .95; return patch(blank(), np.clip(g, 0, 1).astype(np.float32), 230, 300, .95, 30, 5)
@layer
def porch(): a = np.clip(src(437124, (.30, .60, .80, .97), 300) * [.80, .76, .92], 0, 1).astype(np.float32); return fig(patch(blank(), a, 470, 700 - a.shape[0] + 30, 1, 30, 4), 'red', 590, 690, 120)
# 절벽
@layer
def cabin(): c = blank(); a = scene('cliff')[210:330, 370:530]; r = np.clip(a * [1.25, .82, .72], 0, 1); warm = np.clip((a[..., 0] - a[..., 1] - .06) * 9, 0, 1); c = put(c, np.dstack([r, soft(warm, 1.5)]).astype(np.float32), 370, 210); return fig(c, 'red', 540, 372, 84)
@layer
def sails():
    c = blank()
    for i in range(11): r = rnd(i); h = int(28 + (i % 4) * 14); c = fig(c, 'sail', 560 + i * 62 + r.integers(-10, 10), 196 + (i % 4) * 16 + h // 3, h, i % 2, shadow=0)
    return c
@layer
def blown(): return put(blank(), sheet(250, 60, (16, 10, '못 찾아도 괜찮다.', 32)), 560, 330, 14, shadow=.4)
# 공원
@layer
def bush():
    c = blank()
    for i in range(16): r = rnd(40 + i); x, y = int(r.uniform(230, 640)), int(r.uniform(150, 430)); c = strokes(strokes(c, (.16, .12, .1), x, y, 30, 15, r.uniform(-40, 40), i), YELLOW, x + 8, y - 1, 20, 13, r.uniform(-40, 40), i + 50)
    return c
@layer
def bench(): return fig(blank(), 'bench', 470, 600, 170)
@layer
def sunnyspot(): return patch(blank(), np.clip(src(437138, (.40, .70, .95, .93), 460, 156) * [1.15, 1.05, .6], 0, 1).astype(np.float32), 330, 520, .95, 22, 2)
# 따라온 사람들의 말(위쪽)
@layer
def doctor_v():
    p = sheet(300, 170, (18, 6, '노랑', 26), (18, 58, '빨강', 26), (18, 110, '파랑', 26)); c = put(blank(), p, 940, 60, 4, shadow=.45)
    for i, (a, b) in enumerate((((YELLOW), BROWN), ((.78, .25, .18), (.38, .27, .2)), (BLUE, (.36, .40, .42)))): c = strokes(strokes(c, a, 1010, 72 + i * 52, 80, 30, -2, i), b, 1120, 80 + i * 52, 86, 30, 3, i + 9)
    return c
@layer
def couple_v(): return put(blank(), sheet(210, 130, (18, 6, '안개  비쌈', 32), (18, 46, '갈색  안 팔림', 32), (18, 90, '걷히면 곤란', 24, RED)), 700, 70, -4, shadow=.45)
@layer
def boatman_v(): return canvas(blank(), src(437128, (.05, .05, .97, .95), 220), 50, 60, -3)
@layer
def sunflower_v():
    c = blank(); yy, xx = np.mgrid[:H, :W]; d = np.hypot(xx - 640, yy - 40); c[..., :3] = [1, .90, .55]; c[..., 3] = np.clip(1 - d / 420, 0, 1) ** 1.6 * .8
    for i in range(26): r = rnd(i); t = r.uniform(0, 6.28); q = r.uniform(20, 74); c = strokes(c, (1, r.uniform(.80, .92), r.uniform(.35, .6)), 640 + np.cos(t) * q - 40, 44 + np.sin(t) * q - 14, 86, 28, -np.degrees(t) + 90, i)
    return c
# 물감 가게(아래 가운데)
@layer
def lemon(): return tube(blank(), YELLOW, 300, 640, -8, 170)
@layer
def bulk():
    c = blank()
    for i in range(20): c = tube(c, YELLOW, 260 + i % 5 * 62 + i // 5 * 16, 664 - i // 5 * 30, (-6, 4, 9, -3)[i % 4], 112)
    return c
@layer
def label(): return put(blank(), sheet(230, 150, (26, 6, '노랑', 104)), 520, 548, -5, shadow=.5)
@layer
def amber():
    m = poly([(700, 560), (790, 540), (822, 610), (770, 668), (706, 640)], 1); c = blank(); c[..., :3] = [.55, .33, .10]; c[..., 3] = m * .72; e = np.clip(m - cv2.erode(m, np.ones((7, 7))), 0, 1); c[..., :3] = c[..., :3] * (1 - e[..., None]) + np.array([.95, .78, .45]) * e[..., None]; return c
@layer
def ledger(): return put(blank(), sheet(200, 190, (20, 4, '노랑', 32), (20, 38, '노랑', 32), (20, 72, '노랑', 32), (20, 106, '노랑', 32), (20, 146, '받지 말 것', 30, RED)), 420, 500, 4, shadow=.5)
# 마차에서 만난 사람(가운데)
@layer
def first(): return fig(blank(), 'gent', 250, 500, 220)
@layer
def second(): return fig(blank(), 'red', 250, 500, 220)
@layer
def third(): return fig(blank(), 'black', 260, 500, 215)
# 2장 결말
@layer
def fine(): return show(np.clip(src(437138, (.02, .28, .98, .94), 760) * [1.08, 1.03, .8], 0, 1))
@layer
def fogged(): c = show(src(*MISTY, 760)); return strokes(strokes(c, YELLOW, 560, 210, 150, 60, 18, 3), (.97, .86, .45), 640, 250, 110, 40, 30, 5)
@layer
def squeeze():
    c = show(paper(760, 440).copy()); P = [([(478, 316), (492, 290), (506, 268)], 74)] + [([(490 + dx * .5, 262), (490 + dx * .8, 210), (490 + dx, 262 - l)], 30) for dx, l in ((-58, 120), (-14, 158), (32, 156), (74, 118))] + [([(470, 322), (420, 300), (384, 258)], 32)]
    m = blank()[..., 3]
    for p, w in P: m = np.maximum(m, stroke(p, w, YELLOW, w)[..., 3])
    a = grain(np.zeros((H, W, 3), np.float32) + YELLOW, 437122, (.1, .75, .5, .95), .8); return put(c, np.dstack([a, m * np.clip(.93 + noise(3) * .06, 0, 1)]).astype(np.float32), 0, 0, shadow=.15)
@layer
def bigtags():
    c = show(src(437106, (.02, .05, .98, .95), 760)); c = over(c, stroke([(250, 150), (640, 205), (1030, 140)], 4, (.35, .28, .22), 1))
    for i, (n, col) in enumerate((('노랑', YELLOW), ('파랑', BLUE), ('초록', GREEN), ('분홍', PINK))): x = 300 + i * 178; y = 172 + (18, 34, 32, 12)[i]; c = tube(put(c, sheet(150, 104, (20, 0, n, 72)), x, y, (-3, 2, -5, 4)[i], shadow=.4), col, x + 24, y + 112, 80, 104)
    return c
@layer
def throughglass(): a = cv2.resize(scene('bridge'), (W, H)); c = over(mist(), np.dstack([a, np.ones((H, W), np.float32)])); c = disc(c, cataract(a), 860, 330, 225); return canvas(c, noted(BROWNED(470), 32), 80, 190, -2)

# 3장. 어젯밤의 결과(왼쪽 아래)
@layer
def d_fine(): return small(src(*FLOWERS, 200))
@layer
def d_fogged(): return small(src(*MISTY, 200), '안개')
@layer
def d_squeeze(): return small(cv2.resize(L['squeeze']()[45:480, 262:1018, :3], (200, 115), interpolation=cv2.INTER_AREA))
@layer
def d_bigtags():
    c = blank()
    for i, (n, x, y, r) in enumerate((('문', 34, 560, -5), ('의자', 104, 590, 4), ('계단 조심', 40, 648, -2))): c = put(c, sheet(len(n) * 30 + 22, 50, (12, 3, n, 38)), x, y, r, shadow=.4)
    return c
@layer
def d_glass(): return np.roll(L['amber'](), (30, -640), (0, 1))
# 다리
@layer
def rail(): a = scene('bridge')[30:330, 330:900]; q = np.clip(a * [.80, .96, 1.14], 0, 1); m = np.clip((a[..., 2] - a[..., 0] + .02) * 8, 0, 1) * rag(300, 570, 20, 3); return put(blank(), np.dstack([q, soft(m, 1.2)]).astype(np.float32), 330, 30)
@layer
def under(): return fig(blank(), 'crowd', 470, 625, 140)
@layer
def willow(): a = src(437137, (.02, .04, .20, .42), 330, 400); m = np.clip((lum(a) - .30) / .22, 0, 1); return put(blank(), np.dstack([a, soft(m, 1)]).astype(np.float32), 40, 0)
# 물가
@layer
def lily(): return fig(blank(), 'redlily', 560, 420, 130)
@layer
def wade(): a = ready('fog-master', 420)[::-1].copy(); a[..., :3] = a[..., :3] * .8 + np.array([.42, .54, .66]) * .30; a[..., 3] *= np.clip(.62 + noise(5, *a.shape[:2]) * .22, 0, .85); h, w = a.shape[:2]; a = np.stack([np.roll(a[y], int(3 * np.sin(y / 7)), 0) for y in range(h)]); return put(blank(), a, 300, 330)
@layer
def skyin(): a = src(437110, (.03, .1, .7, .32), 560, 240)[::-1].copy(); return patch(blank(), np.clip(a * [.72, .8, .95], 0, 1).astype(np.float32), 300, 60, .62, 30, 6)
# 작업실
@layer
def curtain(): c = blank(); c[..., :3] = [1, .96, .82]; x = np.arange(W)[None]; y = np.arange(H)[:, None]; c[..., 3] = np.clip(1 - np.abs(x - 1010 + y * .5) / 190, 0, 1) ** .8 * .62; return c
@layer
def stack():
    c = blank()
    for i in range(6): a = src(437138, (.1, .3, .9, .9), 190); c = canvas(c, cataract(a, i / 5), 250 + i * 112, 420 + i % 2 * 10, (-3, 2, -2, 3, -1, 2)[i])
    return c
@layer
def stove():
    a = cataract(src(437109, (.1, .1, .9, .9), 230)); h, w = a.shape[:2]; yy, xx = np.mgrid[:h, :w]; d = (w - xx) + yy * 1.2 + noise(9, h, w) * 14; m = np.clip((d - 120) / 5, 0, 1); a = a * np.clip((d - 120) / 60, .08, 1)[..., None]; c = put(blank(), np.dstack([a, m]).astype(np.float32), 540, 150, -6, shadow=.5)
    for i in range(9): r = rnd(i); x, y = r.uniform(560, 760), r.uniform(320, 380); c = over(c, stroke([(x, y), (x + r.uniform(10, 20), y + r.uniform(-8, 8))], 3, (.25, .25, .3), i))
    return c
# 모인 사람들
@layer
def back(): return fig(fig(fig(blank(), 'red', 330, 560, 150), 'gent', 250, 566, 150), 'black', 410, 566, 145)
@layer
def doctor_w(): return fig(blank(), 'chair', 700, 690, 150)
@layer
def couple_w(): return put(canvas(blank(), BROWNED(220), 990, 60, 3), sheet(92, 46, (12, 2, '걸 것', 34)), 1120, 170, -6, shadow=.4)
@layer
def boatman_w(): c = fig(blank(), 'pot', 520, 700, 120); a = cv2.resize(ready('fog-cloth'), (150, 60)); return put(c, a, 545, 566, 2, shadow=.4)
@layer
def sunflower_w(): c = over(stroke([(1110, 560), (1080, 400), (1010, 340), (950, 390)], 9, (.27, .40, .22), 4), blank()); return put(c, ready('fog-bloom'), 872, 350, -150, size=140, shadow=.3)
# 둘이
def two(c): return fig(c, 'master', 620, 470, 230)
@layer
def say(): return two(blank())
@layer
def askfog(): c = two(blank()); a = src(*MISTY, 260, 300); return patch(c, a, 740, 190, .85, 40, 3)
@layer
def givebrush(): return brush(two(blank()), 420, 330, 590, 420)
# 마지막 빛
@layer
def brown(): q = blank(); n = cv2.GaussianBlur(noise(1), (0, 0), sigmaX=16, sigmaY=3); n /= n.std(); q[..., :3] = np.array([.44, .29, .12]) * (1 + n[..., None] * .10); q[..., 3] = .74; cold = np.clip(noise(46) * .8 - .9, 0, 1)[..., None]; q[..., :3] = q[..., :3] * (1 - cold) + np.array([.34, .44, .56]) * cold; return q
@layer
def byheart(): return canvas(blank(), np.clip(src(437127, (.05, .55, .95, .92), 330) * [1.12, .98, 1.0], 0, 1), 450, 60, -2)
@layer
def aloud():
    c = put(blank(), sheet(330, 230), 440, 50, -2, shadow=.45)
    for i, (n, col) in enumerate((('귤껍질', (.93, .62, .18)), ('꽃가루', (.96, .84, .36)), ('빵 겉', (.80, .60, .30)), ('아침', (.98, .90, .62)))): c = strokes(c, col, 460, 66 + i * 50, 130, 40, -2, i); c = put(c, write(paper(130, 40).copy() * .98, 4, 0, n, 32), 612, 64 + i * 50, -2)
    return c

# 3장 결말. 그림 한 장이 화면을 채운다
def full(a): return np.dstack([np.clip(a, 0, 1), np.ones((H, W), np.float32)]).astype(np.float32)
@layer
def surgery(): a = src(437111, (.015, .05, .985, .05 + .97 * 3811 / 2292 * 9 / 16 * .97), W, H); b = np.clip(a * [.62, .82, 1.18], 0, 1).astype(np.float32); c = disc(full(b), a, 440, 360, 190); c = disc(c, a, 860, 360, 190); return over(c, stroke([(628, 350), (650, 330), (672, 350)], 9, (.45, .34, .2), 1))
@layer
def hang17(): c = full(src(437131, (.02, .03, .98, .75), W, H) * .0 + np.array([.30, .27, .33])); c[..., :3] = grain(c[..., :3], 437137, (.5, .3, .95, .9), 1.2); c = over(c, glow(640, 260, 620, (1, .9, .7), .5)); c = canvas(c, noted(BROWNED(680), 44), 296, 60); return fig(put(c, sheet(190, 56, (18, 8, '오늘. 정확히.', 32)), 1030, 360, 0, shadow=.4), 'black', 930, 716, 230)
@layer
def confess(): return full(src(437135, (.03, .13, .97, .13 + .94 * 3811 / 2880 * 9 / 16), W, H))
@layer
def eyes():
    a = src(437137, (.02, .04, .975, .96), W, 640); q = np.zeros((H, W, 3), np.float32) + [.93, .92, .90]; x = np.linspace(-1, 1, W); y = np.arange(H)[:, None]; top, bot = 150 - 110 * x ** 2, 560 + 110 * x ** 2; v = (y - top) / (bot - top); m = cv2.remap(a, np.broadcast_to(((np.arcsin(x * .96) / np.arcsin(.96) + 1) / 2 * (W - 1)), (H, W)).astype(np.float32), (np.clip(v, 0, 1) * 639).astype(np.float32), cv2.INTER_LINEAR)
    k = np.clip(np.minimum(y - top, bot - y), 0, 1)[..., None]; q = q * (1 - .12 * np.clip((y - bot) / 200, 0, 1)[..., None]); c = full(q * (1 - k) + m * k); return fig(fig(c, 'master', 560, 700, 190), 'red', 500, 696, 170)
@layer
def closed(): c = full(src(437106, (.02, .05, .98, .05 + .96 * 3811 / 2363 * 9 / 16 * .96), W, H)); c = canvas(c, paper(430, 270).copy(), 425, 150, -1); c = fig(fig(c, 'master', 770, 640, 250, True), 'bench', 120, 640, 170); return fig(fig(c, 'gent', 380, 640, 190), 'couple', 1010, 650, 210)
@layer
def quit(): c = full(src(437110, (.03, .28, .97, .28 + .94 * 2820 / 3722 * 9 / 16), W, H)); return fig(c, 'gent', 560, 600, 210)
@layer
def realfog():
    c = full(src(*MISTY, W, H))
    for n, x, y, h, k in (('crowd', 90, 330, 90, .16), ('black', 930, 440, 150, .28), ('man', 1010, 470, 190, .22)): c = fig(c, n, x, y, h, k=k, lift=.45, shadow=0)
    return fig(fig(c, 'red', 610, 600, 210, k=.75, lift=.25, shadow=0), 'gent', 700, 606, 220, True, lift=.12, shadow=0)

def ui():  # 바탕은 안개 낀 강, 카드 색은 원화에서
    a = src(437126, (.03, .05, .97, .95), 900, 1400); q = monet.lab(cv2.GaussianBlur(a, (0, 0), 1.2)); q[..., 0] = .885 + (q[..., 0] - q[..., 0].mean()) * .35; q[..., 1:] = q[..., 1:] * .6; save(monet.rgb(q), f'{G}/ui/ground.webp')
    for i, (p, b) in enumerate(((437122, (.05, .8, .5, .97)), (437121, (.05, .32, .24, .60)), (437138, (.45, .5, .9, .9)), (437127, (.1, .55, .9, .85)), (437107, (.18, .32, .5, .6)), (437129, (.05, .45, .95, .75))), 1):
        a = np.asarray(Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f'../../godot/ui/coat-{i}.webp')).convert('RGBA'), np.float32) / 255; h, w = a.shape[:2]; q = monet.lab(src(p, b, w, h)); m = q.reshape(-1, 3).mean(0); q[..., 0] = .845 + (q[..., 0] - m[0]) * .28; q[..., 1:] = m[1:] + (q[..., 1:] - m[1:]) * .7; Image.fromarray((np.dstack([monet.rgb(q), a[..., 3]]) * 255).astype(np.uint8)).save(f'{G}/ui/coat-{i}.webp', quality=86)
def one(n):
    cv2.setNumThreads(1); kit.rng = globals()['rng'] = rnd(sum(map(ord, n)))
    if n in PLACE: return save(scene(n), f'{G}/art/{n}.webp', 88)
    Image.fromarray((np.clip(L[n](), 0, 1) * 255).astype(np.uint8)).save(f'{G}/layers/{n}.webp', quality=86, alpha_quality=90, method=4)
if __name__ == '__main__':
    with ProcessPoolExecutor(4) as x:
        if not os.path.exists('cutout/fog-master.png'): list(x.map(clip, CUT))
        list(x.map(one, sys.argv[2:] or [*PLACE, *L]))
    if not sys.argv[2:]: ui()
