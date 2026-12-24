"""모네 버전. STYLE=monet 으로 부르면 kit.py의 night와 pigment 대신 이것이 쓰인다: 밤 대신 안개, 윤곽 대신 짧은 붓질"""
import cv2, os, numpy as np, zlib
from functools import lru_cache
from PIL import Image
# 배경마다 빛을 빌려 올 모네 그림
SWAP = {436535: 437138, 436524: 437112, 436533: 437122}  # 결과 액자 속 그림도 모네로: 강가 꽃밭, 해바라기, 건초더미
LIGHT = {'harbor': 437129, 'attic': 437124, 'forest': 437125, 'wave': 437109, 'harvest': 437122, 'vanitas': 437137, 'shore': 437129, 'show': 437125, 'cards': 437124}
M1 = np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]], np.float32)
M2 = np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .7827717662, -.8086757660]], np.float32)
I1, I2 = np.linalg.inv(M1), np.linalg.inv(M2)
def lab(v): return np.cbrt(np.where(v <= .04045, v / 12.92, ((np.maximum(v, 0) + .055) / 1.055) ** 2.4) @ M1.T) @ M2.T
def rgb(q): v = np.maximum((q @ I2.T) ** 3 @ I1.T, 0); return np.clip(np.where(v <= .0031308, v * 12.92, 1.055 * v ** (1 / 2.4) - .055), 0, 1).astype(np.float32)
@lru_cache(None)
def light(i):  # 그림 한 장의 빛: 밝기 분포와, 밝기마다 어떤 색을 썼는지
    a = Image.open(f'src/{i}.jpg').convert('RGB'); w, h = a.size; q = lab(np.asarray(a.crop((w // 20, h // 20, w - w // 20, h - h // 20)).resize((240, 180)), np.float32).reshape(-1, 3) / 255)
    q = q[np.argsort(q[:, 0])]; k = np.linspace(0, len(q), 25).astype(int); m = np.array([q[s:e].mean(0) for s, e in zip(k, k[1:])]); m[:, 1:] = cv2.GaussianBlur(m[:, 1:], (1, 5), 1.2); return m, q[::40, 0]
def tint(a, i, tone=.8, hue=.75, own=.6):  # 그림 i의 빛으로 물들인다
    m, dist = light(i); q = lab(a[..., :3]); L = q[..., 0]; s = np.sort(L[::7, ::7].ravel()); r = np.interp(L, s, np.linspace(0, 1, len(s))); L = L * (1 - tone) + np.interp(r, np.linspace(0, 1, len(dist)), dist) * tone
    q[..., 0] = L; q[..., 1:] = q[..., 1:] * own + np.stack([np.interp(L, m[:, 0], m[:, k]) for k in (1, 2)], -1) * hue; r = a.copy(); r[..., :3] = rgb(q); return r
def night(a, keep=.75, gain=1.0):  # 밤 대신 안개
    q = lab(a[..., :3]); q[..., 0] = .30 + .60 * np.clip(q[..., 0] * (.8 + .2 * gain), 0, 1); f = np.clip((q[..., :1] - .3) / .6, 0, 1); q[..., 1:] = q[..., 1:] * (.45 + .4 * keep) + np.array([.012, -.045]) * (1 - f) + np.array([.010, -.006]) * f; return rgb(q)
def dabs(a, sizes=(24, 13, 6.5), sharp=.3, seed=0):  # 짧고 굵은 붓질로 다시 칠한다. RGBA면 가장자리도 붓질이 된다
    h, w = a.shape[:2]; rng = np.random.default_rng(seed); al = a[..., 3] if a.shape[2] == 4 else np.ones((h, w), np.float32); p = np.dstack([a[..., :3] * al[..., None], al]).astype(np.float32)
    g = cv2.GaussianBlur(p[..., :3].mean(-1) + al * .3, (0, 0), 1.6); gx, gy = cv2.Sobel(g, 5, 1, 0), cv2.Sobel(g, 5, 0, 1); b = lambda v, s: cv2.GaussianBlur(v, (0, 0), s)
    A, B = b(gx * gx - gy * gy, 5), b(2 * gx * gy, 5); th = np.arctan2(B, A - 3e-4) / 2 + np.pi / 2; detail = np.clip(np.sqrt(b(gx * gx + gy * gy, 2.5)) * 9, 0, 1)
    out, hi = b(p, 3), np.zeros((h, w), np.float32)
    for n, s in enumerate(sizes):
        y, x = np.mgrid[0:h:s * .62, 0:w:s * .85].reshape(2, -1); x, y = (np.clip(v + rng.uniform(-.5, .5, v.size) * s, 0, m - 1).astype(int) for v, m in ((x, w), (y, h))); o = rng.permutation(x.size); x, y = x[o], y[o]
        k = al[y, x] > .06; k &= rng.random(x.size) < ((1, .75, 0)[n] + detail[y, x] * (0, .6, 1.6)[n]); x, y = x[k], y[k]
        c = b(p, s * .28)[y, x]; q = lab(c[:, :3] / np.maximum(c[:, 3:], .02)); u = rng.normal(0, 1, (len(q), 3)) * ([.012, .012, .016] if n else [.018, .016, .022]); q = q + u; c = np.concatenate([rgb(q) * c[:, 3:], c[:, 3:]], 1)  # 섞지 않고 곁에 놓은 색
        t = th[y, x] + rng.normal(0, .22, len(x)); l = s * rng.uniform(.45, 1.0, len(x)); dx, dy = np.cos(t) * l, np.sin(t) * l; z = rng.uniform(.2, 1, len(x)); wd = np.maximum(1, s * rng.uniform(.3, .55, len(x))).astype(int)
        P = np.stack([x - dx, y - dy, x + dx, y + dy], -1); P = (P * 8).astype(int)
        for (x0, y0, x1, y1), v, e, f in zip(P.tolist(), c.tolist(), z.tolist(), wd.tolist()): cv2.line(out, (x0, y0), (x1, y1), v, f, cv2.LINE_AA, 3); cv2.line(hi, (x0, y0), (x1, y1), e, f, cv2.LINE_AA, 3)
    d = (detail * sharp)[..., None]; out = b(out, .55) * (1 - d) + p * d; hi = b(hi, .8); li = (np.roll(hi, -1, 0) - np.roll(hi, 1, 0) + np.roll(hi, -1, 1) - np.roll(hi, 1, 1))[..., None] * .035
    o = np.clip(out[..., 3:], 0, 1); c = np.clip(out[..., :3] / np.maximum(o, 1e-3) * (1 + li), 0, 1); return (np.dstack([c, o]) if a.shape[2] == 4 else c).astype(np.float32)
def pigment(a, dim=0.0, n=None):  # kit.pigment 자리에 들어간다. n이 있으면 배경, dim이 작으면 해가 든 자리
    if n: return dabs(tint(night(a), LIGHT[n], own={'harbor': .25, 'attic': .45}.get(n, .6)), seed=zlib.crc32(n.encode()))
    q = lab(a[..., :3])
    if dim < .3: q[..., 0] = .28 + .71 * q[..., 0]; C = np.hypot(q[..., 1], q[..., 2])[..., None]; q[..., 1:] *= np.where(C > .08, (.08 + (C - .08) * .5) / np.maximum(C, 1e-3), 1); r = a.copy(); r[..., :3] = rgb(q)
    else: q[..., 0] = .27 + .66 * q[..., 0]; q[..., 1:] *= .95; r = a.copy(); r[..., :3] = rgb(q); f = np.clip((q[..., :1] - .3) / .55, 0, 1); q[..., 1:] = q[..., 1:] * .8 + np.array([.010, -.034]) * (1 - f) + np.array([.006, .004]) * f; r[..., :3] = rgb(q)
    return dabs(r, (12, 7, 3.6), .55)
COATS = ['#e3c49a', '#a9bfd6', '#c3b5d3', '#a9c4ab', '#e0bcbc', '#e6dfc6']  # 건초더미, 강물, 라일락, 수련 잎, 장미, 안개
def ui(G):  # 화면 바탕은 수련 연못, 카드 색칠은 고흐판을 물들인 것
    a = Image.open('src/437137.jpg').convert('RGB'); w, h = a.size; u = int(h * .9 * 9 / 14); a = a.crop((w // 2 - u // 2, int(h * .05), w // 2 + u // 2, int(h * .95))).resize((900, 1400), Image.LANCZOS); q = lab(np.asarray(a, np.float32) / 255)
    q[..., 0] = .34 + (q[..., 0] - q[..., 0].mean()) * .25; q[..., 1:] = q[..., 1:] * .4 + [.006, -.046]; os.makedirs(f'{G}/ui', exist_ok=True); Image.fromarray((rgb(q) * 255).astype(np.uint8)).save(f'{G}/ui/ground.webp', quality=86)
    for i, c in enumerate(COATS, 1):
        a = np.asarray(Image.open(os.path.join(os.path.dirname(__file__), f'../../godot/ui/coat-{i}.webp')).convert('RGBA'), np.float32) / 255; q = lab(a[..., :3]); m = q[a[..., 3] > .9].mean(0); t = lab(np.array([int(c[k:k + 2], 16) / 255 for k in (1, 3, 5)], np.float32))
        Image.fromarray((np.dstack([rgb((q - m) * [1, .6, .6] + t), a[..., 3]]) * 255).astype(np.uint8)).save(f'{G}/ui/coat-{i}.webp', quality=88)
