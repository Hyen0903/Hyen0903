"""원화에 없는 것: 눈사람, 이글루, 발자국, 빈 방과 받침대. cut.py가 부른다. 색과 결은 재료로 쓴 명화에서 가져온다."""
import sys, pathlib, cv2, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from monet import dabs
rng = np.random.default_rng(7); blur = lambda a, s: cv2.GaussianBlur(a.astype(np.float32), (0, 0), s)
def blank(h, w): return np.zeros((h, w, 4), np.float32)
def over(c, b): al = b[..., 3:]; o = al + c[..., 3:] * (1 - al); c[...] = np.dstack([(b[..., :3] * al + c[..., :3] * c[..., 3:] * (1 - al)) / np.maximum(o, 1e-5), o]); return c
def disc(h, w, x, y, r, s=1.0): yy, xx = np.mgrid[:h, :w]; return np.clip((r - np.hypot(xx - x, yy - y)) / s, 0, 1).astype(np.float32)
def flat(h, w, col, m): return np.dstack([np.zeros((h, w, 3), np.float32) + col, m]).astype(np.float32)
def paste(c, a, x, y, w=None, rot=0):
    a = np.dstack([a[..., :3] * a[..., 3:], a[..., 3]]).astype(np.float32)
    if w: a = cv2.resize(a, (w, round(w * a.shape[0] / a.shape[1])), interpolation=cv2.INTER_AREA)
    if rot: h, v = a.shape[:2]; q = int(np.hypot(h, v)) + 2; M = cv2.getRotationMatrix2D((v / 2, h / 2), rot, 1); M[:, 2] += (q / 2 - v / 2, q / 2 - h / 2); a = cv2.warpAffine(a, M, (q, q)); x, y = x - (q - v) // 2, y - (q - h) // 2
    b = blank(*c.shape[:2]); y0, x0 = max(y, 0), max(x, 0); y1, x1 = min(y + a.shape[0], c.shape[0]), min(x + a.shape[1], c.shape[1]); b[y0:y1, x0:x1] = a[y0 - y:y1 - y, x0 - x:x1 - x]; b[..., :3] /= np.maximum(b[..., 3:], 1e-4); return over(c, b)
def crop(c): ys, xs = np.where(c[..., 3] > .04); return c[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
def line(c, pts, w, col, a=1.0): m = np.zeros(c.shape[:2], np.uint8); cv2.polylines(m, [np.int32(pts)], False, 255, w, cv2.LINE_AA); return over(c, flat(*c.shape[:2], col, m / 255 * a))

def make(root, item, load, save, thumb):
    cut = lambda i: item(i)[0]; put = lambda n, a, q=86: save(a, root / 'items' / f'{n}.webp', q)
    snow = load('snowfield'); h, w = snow.shape[:2]; snow = snow[int(h * .55):int(h * .95), int(w * .1):int(w * .9)]; hat = cut('hat'); wood = load('chest'); lid = load('letterrack')
    def ball(c, x, y, r):  # 눈밭 그림을 감아 만든 눈덩이
        H, W = c.shape[:2]; t = cv2.resize(snow, (2 * r + 4, 2 * r + 4), interpolation=cv2.INTER_AREA); tex = np.zeros((H, W, 3), np.float32) + 1; tex[y - r - 2:y + r + 2, x - r - 2:x + r + 2] = t * .45 + .55
        yy, xx = np.mgrid[:H, :W]; d = np.clip(((xx - x) * .55 + (yy - y) * .85) / r, -1, 1)[..., None]; tex = tex * (1 - np.clip(d, 0, 1) * np.array([.42, .32, .16])); return over(c, np.dstack([np.clip(tex, 0, 1), disc(H, W, x, y, r, 3)]).astype(np.float32))
    for nose in (0, 1):
        c = blank(560, 420); ball(c, 200, 420, 128); ball(c, 200, 262, 92); line(c, [(112, 262), (50, 214), (26, 190)], 6, (.27, .19, .13)); line(c, [(60, 222), (44, 236)], 4, (.27, .19, .13)); line(c, [(288, 262), (350, 226), (380, 176)], 6, (.27, .19, .13)); line(c, [(352, 224), (376, 222)], 4, (.27, .19, .13)); ball(c, 200, 148, 68)
        for x, y, r in ((176, 138, 7), (224, 138, 7), (200, 236, 7), (200, 268, 7), (200, 300, 7)): over(c, flat(560, 420, (.13, .12, .15), disc(560, 420, x, y, r, 1.5)))
        if nose: a = cut('goldorange'); paste(c, a, 183, 146, 34)
        else: over(c, flat(560, 420, (.13, .12, .15), disc(560, 420, 200, 160, 5, 1.5)))
        paste(c, hat[:int(hat.shape[0] * .62)], 118, 4, 170, 6); put('snowman_nose' if nose else 'snowman', crop(dabs(c, (9, 5, 3), .75, 1)))
    c = blank(300, 300); t = cv2.resize(snow, (300, 300)); yy, xx = np.mgrid[:300, :300]; d = np.hypot(xx - 150, yy - 150) / 140; g = np.clip((yy / 300 - .56 + .04 * np.sin(xx / 24)) * 30, 0, 1)[..., None]; col = np.array([.70, .82, .93]) * (1 - g) + (t * .4 + .6) * g; col = col * (1 - np.clip(d - .72, 0, 1)[..., None] * 1.3) + np.clip(1 - np.hypot(xx - 100, yy - 86) / 34, 0, 1)[..., None] * .7
    put('icebubble', np.dstack([np.clip(col, 0, 1), disc(300, 300, 150, 150, 140, 2) * (.72 + .28 * np.clip(d ** 3 + g[..., 0], 0, 1))]))
    ice = load('iceberg'); h, w = ice.shape[:2]; ice = cv2.resize(ice[int(h * .42):int(h * .62), int(w * .14):int(w * .42)], (520, 320)); c = blank(330, 520); m = disc(330, 520, 260, 316, 246, 3) * (np.arange(330)[:, None] < 316); q = np.clip(ice * .5 + np.array([.46, .47, .52]), 0, 1); yy, xx = np.mgrid[:330, :520]; q = np.vstack([q, q[-10:]]); q = q * (1 - np.clip((xx - 260) / 500, 0, 1)[..., None] * .5); over(c, np.dstack([q, m]).astype(np.float32))
    for k, r in enumerate((62, 122, 182, 246)): cv2.ellipse(c, (260, 316), (246, r), 0, 180, 360, (.55, .56, .66, 1), 2, cv2.LINE_AA)
    for r, off in ((62, 0), (122, 20), (182, 0), (246, 20)):
        for a in range(18 + off, 180, 38): p = lambda R: (int(260 - np.cos(np.radians(a)) * 246), int(316 - np.sin(np.radians(a)) * R)); cv2.line(c, p(r), p(max(r - 60, 0)), (.55, .56, .66, 1), 2, cv2.LINE_AA)
    c[..., 3] = np.minimum(c[..., 3], m); over(c, np.dstack([np.zeros((330, 520, 3)) + (.82, .85, .92), np.maximum(disc(330, 520, 260, 262, 78, 2), ((abs(xx - 260) < 78) & (yy > 262) & (yy < 318)))]).astype(np.float32)); glow = np.clip(1 - np.hypot(xx - 260, yy - 300) / 90, 0, 1)[..., None]; over(c, np.dstack([np.array([.25, .16, .12]) * (1 - glow) + np.array([1, .72, .34]) * glow, np.maximum(disc(330, 520, 260, 266, 56, 2), ((abs(xx - 260) < 56) & (yy > 266) & (yy < 318)))]).astype(np.float32)); put('igloo', crop(dabs(c, (9, 5, 3), .8, 2)[:314]))
    c = blank(200, 520)
    for k in range(9): x, y, s = 40 + k * 54, 170 - k * 17 + (k % 2) * 16 * (1 - k * .06), 1 - k * .075; [cv2.ellipse(c, (int(x + dx * s), int(y + dy * s)), (int(a * s), int(b * s)), -16, 0, 360, (.17, .25, .47, .95), -1, cv2.LINE_AA) for dx, dy, a, b in ((0, 0, 11, 6), (16, -4, 7, 5))]
    c[..., 3] = blur(c[..., 3], .8); put('footprints', c)
    def moon(n):
        c = blank(260, 260); yy, xx = np.mgrid[:260, :260]; tex = 1 + blur(rng.standard_normal((260, 260)), 14)[..., None] * 1.6; over(c, np.dstack([np.clip(np.array([.97, .95, .86]) * tex, 0, 1), disc(260, 260, 130, 130, 116, 3)]).astype(np.float32)); return c
    c = moon(0); r = cut('rabbits'); r = r[:, int(r.shape[1] * .46):].copy(); r[..., :3] = (.60, .62, .68); r[..., 3] *= .8; paste(c, r, 66, 86, 120); over(c, flat(260, 260, (.60, .62, .68), disc(260, 260, 198, 186, 15, 2) * .8)); line(c, [(176, 116), (206, 150)], 7, (.60, .62, .68), .8); put('moonrabbit', c)
    c = moon(1); m = np.zeros((260, 260), np.uint8); cv2.ellipse(m, (130, 118), (78, 62), 0, 12, 168, 255, 20, cv2.LINE_AA); c2 = flat(260, 260, (.36, .25, .20), m / 255); over(c, c2); [line(c, [(130 + np.cos(np.radians(a)) * 68, 118 + np.sin(np.radians(a)) * 52), (130 + np.cos(np.radians(a)) * 88, 118 + np.sin(np.radians(a)) * 72)], 2, (.97, .95, .86)) for a in range(20, 170, 12)]; [cv2.ellipse(c, (x, 92), (e, 8), 0, 0, 360, col, -1, cv2.LINE_AA) for x in (92, 168) for e, col in ((13, (.55, .66, .30, 1)), (3, (.15, .15, .12, 1)))]; put('smile', c)
    s = cut('sleigh'); put('sled', crop(s[:, int(s.shape[1] * .50):]))
    c = blank(300, 160)
    for k, y in enumerate((270, 228, 190, 156, 120, 40)): line(c, [(20, y + 2), (88 + (k % 3) * 14, y - 2)], 4, (.95, .92, .83), .95); line(c, [(112, y + 4), (112 + 8 * (k % 2 + 1), y - 8), (124, y + 6)], 3, (.95, .92, .83), .85)
    put('marks', c)
    c = blank(260, 420); yy, xx = np.mgrid[:260, :420]; d = np.hypot(xx - 210, (yy - 250) * .95)
    for k, col in enumerate(((.82, .34, .32), (.92, .60, .30), (.95, .86, .46), (.45, .68, .48), (.36, .56, .80), (.52, .42, .68))): over(c, flat(260, 420, col, np.clip(1 - np.abs(d - 200 + k * 13) / 10, 0, 1).astype(np.float32) * .62 * np.clip((258 - yy) / 90, 0, 1).astype(np.float32)))
    put('minibow', c)
    c = blank(260, 420)
    for k, col in enumerate(((.95, .62, .30), (.40, .66, .86), (.90, .42, .44), (.98, .84, .40), (.55, .74, .46), (.72, .52, .80))): x, y = 40 + k % 3 * 118, 26 + k // 3 * 104; m = np.zeros((260, 420), np.uint8); cv2.fillPoly(m, [np.int32([(x + 34, y), (x + 128, y), (x + 100, y + 90), (x, y + 90)])], 255); over(c, flat(260, 420, col, blur(m / 255, 7) * .62))
    put('colors', c)
    # 비밀 재료 셋
    st = load('stars'); h, w = st.shape[:2]; gold = cv2.resize(st[:int(h * .3), int(w * .3):int(w * .6)], (300, 300)); gold = gold * .25 + np.array([.98, .80, .32]) * .75; m = np.zeros((300, 300), np.uint8); cv2.fillPoly(m, [np.int32([(150 + (138 if k % 2 == 0 else 62) * np.sin(k * np.pi / 5), 152 - (138 if k % 2 == 0 else 62) * np.cos(k * np.pi / 5)) for k in range(10)])], 255); star = dabs(np.dstack([gold, blur(m / 255, 1)]).astype(np.float32), (13, 8, 4), .3, 3)
    save(cv2.resize(star, (64, 64), interpolation=cv2.INTER_AREA), root / 'ui' / 'mark.webp', 90)
    b = np.zeros((220, 220, 3), np.float32); yy, xx = np.mgrid[:220, :220]; d = np.hypot(xx - 110, yy - 110) / 104; t = cv2.resize(st[:int(h * .5), :int(w * .5)], (220, 220)); a = np.sin(np.arctan2(yy - 110, xx - 110) * 2 + d * 5)[..., None]; b = np.where(a > .1, np.array([.25, .48, .62]) * .7 + t * .3, np.array([.86, .93, .92]) * .8 + t * .2); b = b * (1.15 - d[..., None] ** 2 * .6) + np.clip(1 - np.hypot(xx - 76, yy - 66) / 26, 0, 1)[..., None]; marble = np.dstack([np.clip(b, 0, 1), disc(220, 220, 110, 110, 104, 2)]).astype(np.float32)
    for n, a in (('fallenstar', star), ('pillowmarble', marble), ('goldorange', cut('goldorange'))): put(n, a); save(thumb(n, a, 'x'), root / 'thumbs' / f'{n}.webp', 80)
    # 비어 있을 때의 세 장
    S = 760; yy, xx = np.mgrid[:S, :S]; y = (yy / S)[..., None]; x = (xx / S)[..., None]; mix = lambda a, b, k: np.array(a) * (1 - k) + np.array(b) * k; n = lambda s: (blur(rng.standard_normal((S, S)), s) / blur(rng.standard_normal((S, S)), s).std())[..., None]
    sky = mix((.62, .70, .74), (.86, .88, .86), np.clip(y / .6, 0, 1)); gr = mix((.80, .82, .82), (.93, .92, .88), np.clip((y - .58) / .3, 0, 1)); k = np.clip((y - .585 + n(40) * .006) * 60, 0, 1); soft = lambda a, z, sh, sd: a.astype(np.float32) * .55 + dabs(a.astype(np.float32), z, sh, sd) * .45; put('empty1', soft(sky * (1 - k) + gr * k + n(18) * .008, (26, 14, 7), .2, 1))
    wall = mix((.72, .66, .56), (.82, .76, .66), np.clip(1 - np.abs(x - .45) * 1.6, 0, 1)); fl = mix((.40, .28, .19), (.58, .42, .28), np.clip((y - .62) / .3, 0, 1)); u = (x - .5) / (y - .38); plank = (np.abs((u * 5) % 1 - .5) > .46) * .10; k = np.clip((y - .62) * 200, 0, 1); board = np.clip(1 - np.abs(y - .605) * 60, 0, 1) * .5; put('empty2', soft((wall * (1 - board) + np.array([.62, .55, .45]) * board) * (1 - k) + (fl - plank) * k + n(14) * .008, (22, 12, 6), .45, 2))
    sky = mix((.13, .16, .27), (.55, .44, .46), np.clip(y / .6, 0, 1) ** 1.6); gr = mix((.24, .21, .20), (.38, .29, .22), np.clip((y - .6) / .3, 0, 1)); mound = np.clip((y - .60 + np.exp(-((x - .5) / .22) ** 2) * .06 + n(30) * .004) * 60, 0, 1); put('empty3', soft(sky * (1 - mound) + gr * mound + n(12) * .012, (24, 13, 6), .3, 3))
    h, w = lid.shape[:2]; pl = cv2.resize(lid[int(h * .05):int(h * .14), int(w * .02):int(w * .24)], (900, 150)); pl = pl[..., :3] * np.array([.82, .72, .66]); pl[:10] *= 1.25; pl[10:16] *= .6; pl[90:] *= np.linspace(1, .6, 60)[:, None, None]; put('table', np.dstack([np.clip(pl, 0, 1), np.ones((150, 900))]))
    # 받침대: 콜스가 그린 궤짝의 조각을 두른다
    h, w = wood.shape[:2]; p = wood[int(h * .42):int(h * .80), int(w * .16):int(w * .84)]; B = cv2.resize(p, (900, 190), interpolation=cv2.INTER_AREA); M = cv2.getPerspectiveTransform(np.float32([[0, 0], [900, 0], [900, 190], [0, 190]]), np.float32([[110, 30], [650, 30], [740, 176], [20, 176]])); b = cv2.warpPerspective(np.dstack([B, np.ones((190, 900), np.float32)]), M, (760, 210)); X = np.arange(760)[None, :, None]; b[..., :3] *= .62 + .55 * np.exp(-((X - 300) / 210.) ** 2); [cv2.ellipse(b, (380, yy0), (rx, ry), 0, 0, 180, (*col, 1), th, cv2.LINE_AA) for yy0, rx, ry, col, th in ((176, 360, 26, (.24, .15, .10), -1), (170, 360, 24, (.52, .36, .22), 5), (34, 272, 20, (.30, .19, .12), 12), (30, 272, 20, (.66, .48, .28), 4))]
    save(b, root / 'ui' / 'stand.webp', 88)
    W, H = 1280, 1280; g = np.zeros((H, W, 3), np.float32) + (.125, .165, .185); yy, xx = np.mgrid[:H, :W]; g += np.exp(-(((xx - 420) / 520.) ** 2 + ((yy - 420) / 460.) ** 2))[..., None] * np.array([.11, .10, .075]); g = g.astype(np.float32); g = g * .62 + dabs(g, (30, 16, 8), .1, 9) * .38; save(g, root / 'ui' / 'ground.webp', 80)
    # 흔들면 내리는 것들. 한 장에 하나
    F = lambda: blank(48, 48); fall = {}
    c = F(); over(c, flat(48, 48, (1, 1, 1), disc(48, 48, 24, 24, 15, 9))); fall['눈'] = c
    c = F(); cv2.ellipse(c, (24, 24), (19, 11), 30, 0, 360, (.96, .66, .68, 1), -1, cv2.LINE_AA); cv2.ellipse(c, (18, 21), (9, 5), 30, 0, 360, (1, .84, .84, 1), -1, cv2.LINE_AA); fall['꽃잎'] = c
    c = F(); leaf = cut('maple'); q = int(leaf.shape[0] * .45); leaf = leaf[:q, :int(leaf.shape[1] * .62)].copy(); H, W = leaf.shape[:2]; leaf[..., 3] *= disc(H, W, W * .5, H * .54, W * .50, W * .05); paste(c, leaf, 1, 1, 46); fall['단풍'] = c
    c = F(); cv2.ellipse(c, (24, 24), (21, 6), -35, 0, 360, (.97, .97, .98, .95), -1, cv2.LINE_AA); line(c, [(6, 38), (42, 10)], 1, (.62, .64, .70)); fall['깃털'] = c
    c = F(); over(c, flat(48, 48, (.98, .95, .88), disc(48, 48, 24, 24, 9, 7))); fall['떡가루'] = c
    c = F(); over(c, flat(48, 48, (.96, .90, .76), disc(48, 48, 24, 24, 8, 8))); fall['밀가루'] = c
    c = F(); line(c, [(22, 2), (26, 16), (21, 30), (25, 46)], 2, (.92, .94, .98)); fall['은실'] = c
    c = F(); cv2.circle(c, (24, 24), 19, (.86, .94, 1, .28), -1, cv2.LINE_AA); cv2.circle(c, (24, 24), 19, (.92, .97, 1, .95), 2, cv2.LINE_AA); cv2.circle(c, (17, 16), 4, (1, 1, 1, 1), -1, cv2.LINE_AA); fall['방울'] = c
    names = {'눈': 'snow', '꽃잎': 'petal', '단풍': 'leaf', '깃털': 'feather', '떡가루': 'ricecake', '밀가루': 'flour', '은실': 'tinsel', '방울': 'soap'}
    for n, c in fall.items(): save(c, root / 'ui' / f'fall-{names[n]}.webp', 90)
