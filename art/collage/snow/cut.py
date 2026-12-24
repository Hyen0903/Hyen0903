"""재료 오리기. python snow/cut.py ../../godot/snow [id ...]   (art/collage에서 실행, 원화는 snow/sheet.py가 받아 온 src/)
배경 지우는 모델은 @imgly/background-removal-node 1.4.5의 medium 모델(isnet.onnx). 모델이 못 따는 것은 아래 표에서 손으로 외곽을 준다."""
import sys, pathlib, cv2, numpy as np
from PIL import Image
HERE = pathlib.Path(__file__).parent
MATS = {l.split('|')[0]: l.split('|') for l in (HERE / 'materials.txt').read_text('utf8').splitlines()}
rng = np.random.default_rng(3)

# 방법: m 모델, k 종이색 빼기, p 외곽선(퍼센트)+다듬기, s 외곽선 그대로, e 타원(중심 x y, 반지름 x y), f 가장자리를 붓질로 풀기(왼 위 오른 아래), b 배경 한 장, g 바닥 띠(위쪽 시작), r 네모 그대로
HOW = {
    'snowfield': ('g', .36), 'meadow': ('g', .22), 'waves': ('g', .66), 'stars': 'b', 'moon': 'b', 'sunset': 'b', 'aurora': 'b',
    'studio': 'b', 'library': 'b', 'parlor': 'b', 'bedroom': 'b', 'conservatory': 'b', 'wallpaper': 'b',
    'snowwood': ('f', .16, .22, .16, .16), 'village': ('f', .12, .28, .12, .16), 'avenue': ('f', .16, .22, .16, .18), 'river': ('f', .14, .34, .14, .2),
    'clouds': ('f', .2, .1, .2, .3, (0, 0, 1, .8)), 'rainbow': ('f', .16, .14, .3, .24, (0, 0, .62, .62)), 'brook': ('f', .2, .16, .2, .14), 'canal': ('f', .12, .16, .1, .2), 'waterfall': ('f', .16, .14, .16, .16),
    'birches': ('f', .16, .12, .16, .2, (.03, .03, .97, .9)), 'skaters': ('e', .5, .5, .46, .455, 10), 'starlantern': ('e', .44, .34, .4, .3, 26), 'wayhome': ('f', .12, .2, .1, .2),
    'chess': ('p', [[(41,33),(46,27),(53,22),(57,21),(62,24),(64,21),(67,21),(69,28),(80,31),(80,44),(48,47),(46,38)]]), 'reader': ('f', .06, .06, .06, .06, (.06, 0, .9, .95)), 'crystal': 'm', 'mirrorface': ('e', .5, .5, .47, .48, 3),
    'cottage': ('m', [[(18,64),(20,46),(29,30),(35,29),(47,45),(57,62),(58,72),(62,82),(56,92),(0,97),(0,84),(12,74)]], 9), 'mountain': ('s', [[(0,48),(14,38),(22,33),(30,22),(34,27),(38,24),(42,33),(49,26),(58,31),(66,29),(76,31),(82,26),(86,18),(90,20),(100,30),(100,66),(84,70),(70,66),(56,60),(44,60),(28,66),(12,64),(0,66)]], 7),
    'iceberg': ('s', [[(11,60),(14,46),(26,36),(31,29),(34,36),(43,42),(50,53),(57,62),(62,64),(66,74),(48,80),(26,78),(4,82),(2,68)]], 5),
    'cypress': ('p', [[(32,1),(52,1),(53,12),(56,18),(60,13),(61,28),(64,38),(63,50),(66,60),(64,76),(60,88),(50,95),(20,95),(9,88),(8,74),(5,58),(6,48),(12,40),(18,30),(20,18),(24,22),(31,28)]]),
    'lighthouse': ('s', [[(48,9),(50,9),(54,15),(53,22),(57,24),(56,30),(53,32),(55,66),(66,67),(80,72),(84,78),(60,84),(36,84),(14,78),(20,72),(34,67),(43,66),(45,32),(42,30),(42,24),(46,22),(45,15)]], 2),
    'windmill': ('s', [[(40,17),(43,17),(49,29),(56,23),(58,26),(52,33),(54,41),(60,43),(64,37),(66,38),(66,44),(76,47),(90,47),(100,50),(100,86),(60,90),(30,90),(0,88),(0,72),(12,60),(18,52),(20,45),(14,38),(16,37),(21,42),(23,32),(25,33),(25,43),(36,50),(45,50),(45,42),(38,44),(37,41),(45,35),(46,31)]], 2),
    'church': ('p', [[(0,28),(5,26),(10,28),(13,42),(20,30),(28,27),(30,14),(35,1),(38,1),(42,14),(42,24),(53,22),(55,10),(57,10),(62,16),(64,30),(72,32),(78,38),(80,45),(82,34),(85,36),(88,43),(90,36),(100,36),(100,98),(0,98)]]),
    'castle': ('k', [[(37,1),(41,1),(42,14),(56,15),(57,22),(66,34),(80,50),(90,56),(56,60),(30,60),(27,36),(36,34)]]), 'owl': ('e', .53, .43, .40, .40, 12), 'angel': ('p', [[(5,1),(40,1),(46,10),(54,10),(58,1),(94,1),(94,60),(97,80),(99,95),(2,97),(3,80),(6,70),(4,40)]]),
    'geese': ('p', [[(31,56),(35,56),(38,70),(46,78),(48,84),(44,88),(36,87),(33,78),(35,68),(34,61)], [(45,54),(50,51),(51,65),(60,70),(65,72),(60,78),(50,80),(46,73),(48,62)], [(73,57),(77,55),(79,68),(86,72),(88,84),(80,86),(72,82),(72,74),(75,68),(76,60)], [(86,51),(88,50),(89,66),(89,74),(82,70),(85,64)]]),
    'rabbits': ('p', [[(10,64),(16,61),(24,66),(25,60),(28,60),(29,68),(30,78),(28,82),(22,82),(16,80),(9,78)], [(37,69),(42,62),(43,54),(46,54),(48,62),(50,70),(60,70),(66,76),(66,84),(60,88),(50,84),(42,82),(40,74)]]),
    'goldorange': ('e', .45, .47, .15, .051, 2), 'sheep': 'k', 'lacestar': ('e', .5, .5, .485, .485, 2), 'fireplace': ('s', [[(2,8),(30,3),(74,3),(93,2),(94,70),(92,82),(78,80),(99,90),(80,97),(40,99),(4,94),(12,80),(2,74)]], 4), 'stainedglass': ('s', [[(7,97),(7,33),(12,24),(24,12),(50,3),(76,12),(88,24),(92,33),(92,97)]], 2),
    'carpet': 'carpet', 'mirror': ('s', [[(1,3),(12,2),(97,2),(99,14),(99,99),(1,99)]], 2, (.0, .0, 1, 1)), 'candle': ('p', [[(45,20),(47,20),(49,48),(50,50),(50,63),(52,64),(50,78),(58,81),(56,86),(57,92),(52,95),(38,95),(34,92),(40,86),(36,81),(42,78),(40,64),(42,62),(42,50),(44,47),(43,34)]]), 'kettle': ('p', [[(20,52),(22,42),(32,35),(42,22),(56,13),(64,20),(67,36),(66,44),(76,51),(79,55),(72,58),(70,70),(66,82),(58,88),(50,82),(44,84),(30,84),(21,72)]]),
    'apple': ('e', .755, .735, .185, .162, 2), 'oranges': ('f', .10, .06, .10, .10), 'wine': ('p', [[(24,23),(34,21),(45,23),(45,38),(54,36),(66,22),(73,20),(73,24),(66,30),(76,42),(84,40),(98,42),(98,74),(74,82),(66,80),(56,76),(53,86),(49,90),(43,84),(41,79),(24,81),(12,76),(8,70),(2,66),(4,58),(12,52),(10,38),(16,37),(20,48),(26,47),(23,38)]]),
    'wreath': ('m', None, 0, (.49, .5, .2, .24)), 'doll': ('p', [[(8,26),(16,16),(30,13),(43,14),(46,24),(48,34),(52,44),(58,50),(60,58),(54,64),(46,66),(43,76),(43,85),(36,84),(32,74),(33,62),(32,50),(20,38),(9,34)]]), 'drum': ('p', [[(12,24),(20,21),(58,21),(64,24),(56,34),(48,50),(50,60),(56,66),(56,82),(46,85),(30,84),(14,79),(13,50)]]),
    'sampler': 'r', 'stairs': ('s', [[(3,50),(10,29),(20,27),(24,38),(56,59),(58,64),(57,86),(50,86),(47,80),(44,88),(20,92),(0,90),(0,54)]], 3), 'snowtoy': ('r', (.04, .05, .95, 1)), 'letterrack': 'r', 'greenbook': 'r',
    'violin': ('s', [[(31,10),(36,10),(38,14),(46,15),(46,18),(40,20),(41,39),(50,40),(54,46),(52,56),(55,64),(58,78),(52,87),(38,89),(23,87),(17,78),(19,66),(22,62),(20,52),(22,42),(34,40),(35,20),(28,19),(29,15),(34,14)]], 1), 'teacup': ('p', [[(16,37),(30,34),(60,34),(74,38),(73,48),(70,60),(66,68),(84,67),(82,72),(70,80),(50,84),(28,82),(14,74),(11,67),(24,68),(20,56),(17,46)]]), 'iris': ('m', [[(38,62),(52,64),(56,74),(55,88),(52,97),(42,98),(39,90),(36,72)]], 3), 'shoes': ('m', [[(32,18),(42,18),(47,32),(56,32),(62,44),(62,56),(68,74),(72,90),(66,98),(56,96),(44,82),(38,92),(20,92),(18,84),(20,62),(24,48),(28,34)]], 5),
    'gardener': ('p', [[(23,26),(28,18),(36,18),(46,14),(56,16),(62,26),(63,42),(58,56),(60,82),(50,84),(46,82),(44,58),(38,66),(28,68),(30,56),(33,46),(28,36)]]), 'silhouette': ('e', .505, .5, .455, .465, 2), 'letter': ('m', [[(28,40),(44,40),(52,46),(60,50),(68,44),(80,42),(92,46),(99,56),(99,99),(34,99),(33,72),(25,48)]], 6), 'santa': ('m', [[(2,22),(26,20),(44,24),(56,38),(55,46),(44,54),(44,70),(42,86),(16,86),(14,62),(3,48)]], -1),
    'cake': ('m', [[(22,14),(60,14),(98,44),(98,62),(60,76),(0,72),(0,46),(20,40)]], -1), 'chandelier': ('m', [[(33,2),(62,2),(60,20),(62,50),(62,72),(84,70),(86,78),(70,86),(60,90),(50,97),(42,97),(38,88),(20,86),(8,78),(8,71),(26,70),(32,55),(38,20)]], -1), 'tree': 'tree', 'train': ('s', [[(8,31),(20,31),(22,36),(28,36),(31,42),(50,41),(51,38),(57,38),(58,42),(61,41),(61,32),(66,29),(72,32),(73,42),(76,42),(76,24),(75,21),(83,21),(83,24),(81,46),(85,47),(85,66),(93,70),(87,75),(87,84),(76,86),(10,83),(8,78),(8,66),(9,52),(15,50),(16,42),(14,35),(8,34)]], 1), 'rose': ('k', None), 'lemons': ('k', [[(12,4),(60,4),(72,10),(90,14),(90,26),(86,40),(93,48),(88,62),(90,70),(90,92),(70,95),(36,90),(30,84),(14,80),(14,70),(18,60),(10,40),(4,34),(16,22)]], -1), 'desk': ('s', [[(23,21),(39,18),(39,8),(43,4),(66,3),(70,8),(70,17),(86,18),(86,37),(84,41),(89,45),(88,50),(76,53),(60,53),(48,55),(35,52),(20,50),(16,46),(24,40)], [(16,47),(22,50),(21,60),(24,75),(23,88),(19,90),(21,78),(17,64)], [(32,52),(35,52),(36,78),(33,80)], [(73,52),(78,52),(76,70),(77,86),(74,87),(73,70)], [(84,49),(89,47),(86,60),(86,76),(88,79),(83,78),(82,60)]], 1),
}
HOLES = {'birdcage', 'garland', 'candlestick', 'chandelier', 'fan', 'doorknob', 'winterberry', 'mistletoe', 'pansy', 'cardinal', 'holly', 'deer', 'poppy', 'tulip', 'maple', 'rose', 'horse', 'sheep'}  # 사이가 비어 있어야 하는 것
FADE = {'church': .3, 'mountain': .3, 'iceberg': .25, 'windmill': .22, 'cottage': .16, 'castle': .12, 'lighthouse': .08, 'angel': .16, 'crystal': .16, 'bubble': .1, 'letter': .14, 'littlegardener': .14, 'fireplace': .06, 'oranges': .3}  # 바닥에 풀리는 정도
BRIGHT = {'desk': .72, 'letter': .86, 'inkwell': .84, 'chandelier': .82, 'rockinghorse': 1.9, 'drum': 1.6, 'candle': 1.25, 'kettle': 1.7, 'stairs': 1.9, 'chess': 1.5, 'starlantern': 1.5, 'mirrorface': 1.35, 'crow': 1.1, 'santa': 1.3, 'violin': 1.2, 'bubble': 1.35, 'wine': 1.15, 'aurora': 1.45, 'crystal': 1.2, 'rainbow': 1.2, 'cheshire': 1.25, 'marbles': 1.15}
WIDE = {'snowwood', 'village', 'avenue', 'river', 'clouds', 'rainbow', 'brook', 'canal', 'waterfall', 'birches', 'skaters', 'wayhome', 'mountain', 'iceberg', 'church', 'cottage', 'windmill'}

FAR = {'snowwood', 'village', 'avenue', 'river', 'brook', 'canal', 'waterfall', 'birches', 'wayhome'}  # 먼 풍경. 네모난 티가 안 나게 옆과 위를 넓게 푼다

blur = lambda a, s: cv2.GaussianBlur(a.astype(np.float32), (0, 0), s)
def noise(h, w, s): n = blur(rng.standard_normal((h, w)), s); return n / n.std()
def load(i):
    _, _, _, n, box, *_ = MATS['oranges' if i == 'goldorange' else i]; im = Image.open(f"src/{'CHSDM-' + n[2:] + '-000001' if n[:2] == 'C:' else n}.jpg").convert('RGB')
    if box: im = im.crop([int(float(v) * im.size[q % 2]) for q, v in enumerate(box.split(','))])
    im.thumbnail((1400, 1400)); return np.asarray(im, np.float32) / 255
net = None
def model(a):
    global net
    if net is None: import onnxruntime as o; net = o.InferenceSession('isnet.onnx')
    x = cv2.resize(a, (1024, 1024)).transpose(2, 0, 1)[None] * 255; m = net.run(None, {net.get_inputs()[0].name: (x - 128) / 256})[0].squeeze()
    return np.clip((cv2.resize(m, a.shape[1::-1]) - .18) / .5, 0, 1)
def outline(a, polys, s=1.0):
    h, w = a.shape[:2]; m = np.zeros((h, w), np.uint8)
    for p in polys: cv2.fillPoly(m, [np.int32([(x * w / 100, y * h / 100) for x, y in p])], 1)
    return blur(m, s)
def brushy(m, s): h, w = m.shape; return np.clip((blur(m, s) - .5 + noise(h, w, 6) * .06) / .34 + .5, 0, 1)  # 가장자리가 붓질처럼 들쭉날쭉
def trim(a, polys):  # 손으로 딴 외곽을 다듬는다
    h, w = a.shape[:2]; t = (outline(a, polys, .1) > .5).astype(np.uint8); e = max(3, w // 60); k = np.ones((e, e)); m = np.full((h, w), 0, np.uint8); m[cv2.dilate(t, k) > 0] = 2; m[t > 0] = 3; m[cv2.erode(t, np.ones((e * 2, e * 2))) > 0] = 1
    cv2.setRNGSeed(1); cv2.grabCut((a[..., ::-1] * 255).astype(np.uint8), m, None, np.zeros((1, 65)), np.zeros((1, 65)), 3, cv2.GC_INIT_WITH_MASK); return blur(cv2.morphologyEx(((m == 1) | (m == 3)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3))), 1)
def paperless(a):  # 종이색에서 먼 만큼 남긴다
    q = cv2.cvtColor(a.astype(np.float32), cv2.COLOR_RGB2LAB); e = np.concatenate([q[:12].reshape(-1, 3), q[-12:].reshape(-1, 3), q[:, :12].reshape(-1, 3), q[:, -12:].reshape(-1, 3)]); d = np.linalg.norm((blur(q, 1) - np.median(e, 0)) * [1, 1.6, 1.6], axis=2); return np.clip((d - 9) / 14, 0, 1)
def solid(m):  # 안쪽 구멍 메우기
    f = np.zeros((m.shape[0] + 2, m.shape[1] + 2), np.uint8); b = cv2.copyMakeBorder((m > .4).astype(np.uint8), 1, 1, 1, 1, cv2.BORDER_CONSTANT); g = b.copy(); cv2.floodFill(g, np.zeros((g.shape[0] + 2, g.shape[1] + 2), np.uint8), (0, 0), 1); return np.maximum(m, blur((g == 0)[1:-1, 1:-1], .7))
def crumbs(m, least=.03):  # 부스러기 버리기
    n, l, s, _ = cv2.connectedComponentsWithStats((m > .3).astype(np.uint8)); keep = np.isin(l, [j for j in range(1, n) if s[j, 4] > s[1:, 4].max() * least]) if n > 1 else l > 0; return m * cv2.dilate(keep.astype(np.uint8), np.ones((5, 5)))
def feather(a, l, t, r, b):
    h, w = a.shape[:2]; x = np.arange(w)[None] / w; y = np.arange(h)[:, None] / h; f = lambda d, k: np.clip(d / max(k, 1e-3), 0, 1)
    m = np.minimum(np.minimum(f(x, l), f(1 - x, r)), np.minimum(f(y, t), f(1 - y, b))); n = noise(h, w, w / 40); q = np.clip((m + n * .10 * (m < .98) - .12) / .8, 0, 1); return q * q * (3 - 2 * q) * np.clip(m * 12, 0, 1)

def tree():  # 원화의 트리는 너무 어두워서, 월컷의 전나무 가지로 한 그루를 세운다
    a = load('fir'); m = crumbs(model(a)); ys, xs = np.where(m > .3); b = np.dstack([a, m])[ys.min():ys.max(), xs.min():xs.max()]; H, W = 1000, 760; c = np.zeros((H, W, 4), np.float32); r = np.random.default_rng(5)
    for y in np.linspace(.90, .04, 17):
        half = (W * .44) * y ** 1.05
        for x in np.linspace(-1, 1, max(2, int(3 + y * 7))):
            s = int(150 + 130 * y); t = cv2.resize(b, (int(s * b.shape[1] / b.shape[0]), s), interpolation=cv2.INTER_AREA); ang = x * -62 + 180 + r.normal(0, 7); q = int(np.hypot(*t.shape[:2])) + 2; p = np.zeros((q, q, 4), np.float32); p[(q - t.shape[0]) // 2:(q - t.shape[0]) // 2 + t.shape[0], (q - t.shape[1]) // 2:(q - t.shape[1]) // 2 + t.shape[1]] = t; p[..., :3] *= p[..., 3:]
            p = cv2.warpAffine(p, cv2.getRotationMatrix2D((q / 2, q / 2), ang, 1), (q, q)); p[..., :3] *= (.55 + .5 * (1 - abs(x)) * .6 + r.uniform(0, .18)) * np.array([.72, .95, .72]); X, Y = int(W / 2 + x * half - q / 2), int(y * H * .92 + 20 - q / 2); x0, y0 = max(X, 0), max(Y, 0); x1, y1 = min(X + q, W), min(Y + q, H)
            if x1 > x0 and y1 > y0: o = p[y0 - Y:y1 - Y, x0 - X:x1 - X]; c[y0:y1, x0:x1] = o + c[y0:y1, x0:x1] * (1 - o[..., 3:])
    c[..., :3] /= np.maximum(c[..., 3:], 1e-4); tr = np.zeros((H, W, 4), np.float32); tr[int(H * .88):int(H * .99), W // 2 - 34:W // 2 + 34] = (.33, .23, .16, 1); o = c[..., 3:]; return np.dstack([c[..., :3] * o + tr[..., :3] * (1 - o), np.maximum(c[..., 3], tr[..., 3])])
def carpet():  # 원화는 귀퉁이 한 조각이다. 네 번 뒤집어 붙이고 바닥에 눕힌다
    a = load('carpet'); h, w = a.shape[:2]; a = a[int(h * .02):int(h * .985), int(w * .03):int(w * .975)]; a = np.hstack([a, a[:, ::-1]]); a = np.vstack([a[::-1][:-2], a]); a = cv2.resize(a, (1000, 1400), interpolation=cv2.INTER_AREA); a = cv2.rotate(a, cv2.ROTATE_90_CLOCKWISE); h, w = a.shape[:2]
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), np.float32([[170, 6], [730, 6], [894, 254], [6, 254]])); return cv2.warpPerspective(np.dstack([a, np.ones((h, w), np.float32)]), M, (900, 260), flags=cv2.INTER_AREA)

def make(i):
    how = HOW.get(i, 'm'); how = (how,) if isinstance(how, str) else how; k = how[0]
    if k in ('tree', 'carpet'): out = globals()[k]()
    else:
        a = load(i)
        if isinstance(how[-1], tuple) and len(how[-1]) == 4 and k in 'frs' and isinstance(how[-1][0], (int, float)): x0, y0, x1, y1 = how[-1]; h, w = a.shape[:2]; a = a[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]; how = how[:-1]
        h, w = a.shape[:2]; yy, xx = np.mgrid[:h, :w]
        if k == 'm':
            m = model(a)
            if len(how) > 1 and how[1]: o = outline(a, how[1], 1.2); m = m * (blur(o, 3) > .4) if how[2] < 0 else np.maximum(m, brushy(o, how[2]) if how[2] > 4 else o)
            m = crumbs(m, .01) if i in HOLES else solid(crumbs(m))
            if len(how) > 3: cx, cy, rx, ry = how[3]; m = m * np.clip((np.hypot((xx / w - cx) / rx, (yy / h - cy) / ry) - 1) * 14, 0, 1)
        elif k == 'k': m = paperless(a); m = m if len(how) < 2 or not how[1] else m * outline(a, how[1], 3) if how[-1] == -1 else np.maximum(m, trim(a, how[1])); m = crumbs(m, .002) if i in HOLES else solid(crumbs(m, .002))
        elif k == 'p': m = trim(a, how[1])
        elif k == 's': m = outline(a, how[1], 1.2); m = brushy(m, how[2]) if how[2] > 2 else m
        elif k == 'e': _, cx, cy, rx, ry, s = how; d = 1 - np.hypot((xx / w - cx) / rx, (yy / h - cy) / ry); n = noise(h, w, w / 40) * .03 if s > 3 else 0; m = np.clip((d + n) * min(w, h) * .5 / (s * (6 if s > 3 else 1)), 0, 1)
        elif k == 'f': m = feather(a, *(np.maximum(how[1:5], (.38, .34, .38, .16)) if i in FAR else how[1:5]))
        elif k == 'r': m = np.ones((h, w), np.float32)
        elif k == 'b': s = 760 / min(h, w); a = cv2.resize(a, None, fx=s, fy=s, interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC); h, w = a.shape[:2]; y0 = 0 if i in ('moon',) else (h - 760) // 2; a = a[y0:y0 + 760, (w - 760) // 2:(w - 760) // 2 + 760]; m = np.ones((760, 760), np.float32)
        elif k == 'g': a = cv2.resize(a[int(h * how[1]):], (900, 420), interpolation=cv2.INTER_AREA); n = noise(420, 900, 14); y = np.arange(420)[:, None]; m = np.clip((y - 34 - n * 9) / 16, 0, 1) * np.ones((420, 900), np.float32)
        if i == 'rainbow': L = blur(a.mean(-1), 2); m = m * np.clip((L - blur(L, w * .08)) * 11 + .10, 0, 1)  # 하늘은 거의 비우고 무지개만 남긴다
        out = np.dstack([a, m])
    if i in FADE: ys = np.where(out[..., 3].max(1) > .06)[0]; h, w = out.shape[:2]; y = np.arange(h)[:, None]; b = ys.max() - ys.min(); out[..., 3] *= np.clip((ys.max() - y + noise(h, w, w / 45) * b * .02) / (b * FADE[i]), 0, 1)
    out = out.astype(np.float32); g = BRIGHT.get(i, 1); out[..., :3] = np.clip(1 - (1 - np.clip(out[..., :3], 0, 1)) ** g, 0, 1)
    if k not in 'bg': ys, xs = np.where(out[..., 3] > .06); out = out[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return out, k
def save(a, p, q=84): Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(p, quality=q, method=6)
def thumb(i, out, k):  # 고르는 칸에 넣을 작은 그림. 풍경은 원화 그대로, 물건은 종이 위에
    S = 176
    if k in 'bgfr' or i in WIDE and i != 'castle': a = load(i); s = S / min(a.shape[:2]); a = cv2.resize(a, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); y, x = int((a.shape[0] - S) * .4), (a.shape[1] - S) // 2; a = a[y:y + S, x:x + S]; return np.clip(1 - (1 - a) ** BRIGHT.get(i, 1), 0, 1)
    s = (S - 18) / max(out.shape[:2]); t = cv2.resize(np.dstack([out[..., :3] * out[..., 3:], out[..., 3]]), None, fx=s, fy=s, interpolation=cv2.INTER_AREA); c = np.zeros((S, S, 3), np.float32) + [.945, .915, .855]; y, x = (S - t.shape[0]) // 2, (S - t.shape[1]) // 2; q = c[y:y + t.shape[0], x:x + t.shape[1]]; q[:] = t[..., :3] + q * (1 - t[..., 3:]); return c
if __name__ == '__main__':
    root = pathlib.Path(sys.argv[1]); [(root / d).mkdir(parents=True, exist_ok=True) for d in ('items', 'thumbs', 'ui')]
    for i in sys.argv[2:] or [*MATS, 'extras']:
        if i == 'extras': import extras; extras.make(root, make, load, save, thumb); continue
        rng = np.random.default_rng(3); out, k = make(i); save(thumb(i, out, k), root / 'thumbs' / f'{i}.webp', 80)
        s = min(1, (720 if i in WIDE else 760 if k in 'bg' else 440) / max(out.shape[:2])) if k not in 'g' else 1
        if s < 1: q = np.dstack([out[..., :3] * out[..., 3:], out[..., 3]]); q = cv2.resize(q, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); out = np.dstack([q[..., :3] / np.maximum(q[..., 3:], 1e-3), q[..., 3]])
        save(out[..., :3] if k == 'b' else out, root / 'items' / f'{i}.webp')
