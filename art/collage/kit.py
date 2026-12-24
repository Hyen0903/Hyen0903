"""그림 오리기 도구. 원화는 src/<메트로폴리탄 작품 번호>.jpg"""
import cv2, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
Image.MAX_IMAGE_PIXELS = None
W, H = 1280, 720
rng = np.random.default_rng(3)
PAPER = np.array([243, 239, 229], np.float32) / 255

SWAP = {}
def src(i, box, w, h=None):  # 작품의 상자(비율)를 w폭으로
    a = Image.open(f'src/{SWAP.get(i, i)}.jpg').convert('RGB'); a = a.crop([int(v * d) for v, d in zip(box, a.size * 2)])
    return np.asarray(a.resize((w, h or round(w * a.height / a.width)), Image.LANCZOS), np.float32) / 255

lum = lambda a: a[..., :3] @ np.array([.299, .587, .114], np.float32)

def night(a, keep=.75, gain=1.0):  # 낮 그림을 군청 밤으로, 노란 데는 금색으로
    l = lum(a); t = np.clip((l - .12) / .8, 0, 1); xs = [0, .3, .55, .8, 1]
    ramp = lambda u, p: np.stack([np.interp(u, xs, np.array(p, np.float32)[:, k] / 255) for k in range(3)], -1)
    blue = ramp(t ** 1.25 * gain, [[8, 10, 34], [22, 34, 104], [40, 74, 176], [122, 158, 226], [232, 226, 190]])
    gold = ramp(t, [[14, 20, 36], [86, 66, 34], [196, 136, 44], [240, 188, 78], [252, 226, 140]])
    warm = np.clip((np.minimum(a[..., 0], a[..., 1]) - a[..., 2] - .05) * 3.2, 0, 1)[..., None] * keep
    return np.clip(blue * (1 - warm) + gold * warm + (a - l[..., None]) * .35, 0, 1).astype(np.float32)

M1 = np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]], np.float32)
M2 = np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .7827717662, -.8086757660]], np.float32)
def pigment(a, dim=0.0, n=None):  # 화면 색을 물감 색으로(OKLab). 고흐 원화의 파랑은 채도 .03~.06, 색상 233~281도였다. dim: 밤에 뜨는 흰색을 누르는 정도(금색은 그대로)
    v = a[..., :3]; v = np.where(v <= .04045, v / 12.92, ((np.maximum(v, 0) + .055) / 1.055) ** 2.4); L, x, y = np.moveaxis(np.cbrt(v @ M1.T) @ M2.T, -1, 0)
    C, h = np.hypot(x, y), np.degrees(np.arctan2(y, x)) % 360; blue, gold = (np.clip((1 - np.abs(h - c) / r) * 2.5, 0, 1) for c, r in ((268, 60), (80, 45)))
    h = h - blue * (h - 260) * .7 + gold * (82 - h) * .55; k = .095 - blue * .045; C = np.where(C > k, k + (C - k) * (.5 + blue * .04), C)
    L = np.where(L > .6, .6 + (L - .6) * (1 - dim * (1 - gold * np.clip(C / .08, 0, 1))), L); t = np.radians(h); v = np.maximum(((np.stack([L, C * np.cos(t), C * np.sin(t)], -1) @ np.linalg.inv(M2).T) ** 3) @ np.linalg.inv(M1).T, 0)
    r = a.copy(); r[..., :3] = np.clip(np.where(v <= .0031308, v * 12.92, 1.055 * v ** (1 / 2.4) - .055), 0, 1); return r.astype(np.float32)

lit = lambda a, k=1.0: np.clip(a * np.array([.80, .85, 1.0], np.float32) * k + np.array([0, .01, .04], np.float32), 0, 1)

def pencil(a, dark=.62):  # 같은 그림의 연필 밑그림
    g = lum(a); b = cv2.GaussianBlur(1 - g, (0, 0), max(3, a.shape[1] / 90)); d = np.clip(g / np.clip(1 - b, .05, 1), 0, 1)
    d = 1 - np.clip((1 - d) * 1.7, 0, 1) * dark
    return paper(a.shape[1], a.shape[0]) * d[..., None]

_p = None
def paper(w, h):
    global _p
    if _p is None:
        g = lum(src(333818, (.02, .02, .98, .115), 1600, 420)); g = np.vstack([g, g[::-1], g]); _p = g - cv2.GaussianBlur(g, (0, 0), 14)
    return np.clip(PAPER + _p[:h, :w, None] * 1.6, 0, 1).astype(np.float32)

def grain(a, i, box, k=1.0):  # 다른 고흐 그림의 붓 자국(명암의 잔결)만 옮긴다
    h, w = a.shape[:2]; g = lum(src(i, box, w, h)); g = g - cv2.GaussianBlur(g, (0, 0), 9)
    return np.clip(a * (1 + 2.2 * k * g[..., None]), 0, 1)

def cut(a, polys, inner=9, outer=9):  # 손으로 딴 외곽선을 grabCut으로 다듬는다
    h, w = a.shape[:2]; t = np.zeros((h, w), np.uint8)
    for p in polys: cv2.fillPoly(t, [np.array(p, np.int32)], 1)
    m = np.full((h, w), cv2.GC_BGD, np.uint8); m[cv2.dilate(t, np.ones((outer, outer))) > 0] = cv2.GC_PR_BGD
    m[t > 0] = cv2.GC_PR_FGD; m[cv2.erode(t, np.ones((inner, inner))) > 0] = cv2.GC_FGD
    cv2.grabCut((a[..., ::-1] * 255).astype(np.uint8), m, None, np.zeros((1, 65)), np.zeros((1, 65)), 3, cv2.GC_INIT_WITH_MASK)
    f = ((m == 1) | (m == 3)).astype(np.uint8); return np.dstack([a, soft(cv2.morphologyEx(f, cv2.MORPH_OPEN, np.ones((3, 3))))])

soft = lambda f, s=1.0: cv2.GaussianBlur(f.astype(np.float32), (0, 0), s)
def ready(n, w=None, flip=False):  # cuts.py가 오려 둔 것
    i = Image.open(f'cutout/{n}.png'); i = i.crop(i.getchannel('A').point(lambda v: 255 * (v > 40)).getbbox())
    if w: i = i.resize((w, round(w * i.height / i.width)), Image.LANCZOS)
    a = np.asarray(i, np.float32) / 255; return a[:, ::-1].copy() if flip else a

def blank(): return np.zeros((H, W, 4), np.float32)
def put(c, a, x, y, rot=0, size=None, k=1.0, shadow=0):
    if a.shape[2] == 3: a = np.dstack([a, np.ones(a.shape[:2], np.float32)])
    i = Image.fromarray((np.clip(np.dstack([a[..., :3], a[..., 3] * k]), 0, 1) * 255).astype(np.uint8))
    if size: i = i.resize((size, round(size * i.height / i.width)), Image.LANCZOS)
    if rot:  # 투명한 데의 검정이 번지지 않게 색을 먼저 채워 돌린다
        i = i.convert('RGBa').rotate(rot, Image.BICUBIC, expand=True).convert('RGBA')
    b = Image.new('RGBA', (W, H)); b.paste(i, (int(x), int(y))); b = np.asarray(b, np.float32) / 255
    if shadow:
        s = cv2.GaussianBlur(np.roll(b[..., 3], (6, 8), (0, 1)), (0, 0), 7) * shadow; c = over(c, np.dstack([np.zeros((H, W, 3), np.float32) + [.02, .03, .1], s]).astype(np.float32))
    return over(c, b)
def over(c, b):
    if c.shape[2] == 3: return c * (1 - b[..., 3:]) + b[..., :3] * b[..., 3:]
    al = b[..., 3:] + c[..., 3:] * (1 - b[..., 3:]); rgb = (b[..., :3] * b[..., 3:] + c[..., :3] * c[..., 3:] * (1 - b[..., 3:])) / np.maximum(al, 1e-6)
    return np.dstack([rgb, al]).astype(np.float32)
def noise(s, h=H, w=W):
    n = cv2.GaussianBlur(rng.standard_normal((h, w)).astype(np.float32), (0, 0), s); return n / n.std()
def poly(pts, s=1.0, w=W, h=H):
    m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.array(pts, np.int32)], 1); return soft(m, s)
def ink(i, box, w, h=None):  # 펜 그림에서 잉크만
    g = lum(src(i, box, w, h)); bg = np.percentile(g, 80); return np.dstack([np.zeros(g.shape + (3,), np.float32) + np.array([.07, .07, .2], np.float32), np.clip((bg - .06 - g) / .28, 0, 1)])
def save(c, p, q=86): Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).save(p, quality=q, method=6)
MONET = os.environ.get('STYLE') == 'monet'
if MONET: from monet import night, pigment, SWAP
