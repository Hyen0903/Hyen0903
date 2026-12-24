"""그림 한 장을 획 5천여 개로 다시 그린다. 획마다 위치, 각도, 길이, 휨, 굵기, 색을 고흐 원화와 비슷해지도록 움직인다.
Kotovenko 외 "Rethinking Style Transfer: From Pixels to Parameterized Brushstrokes"(CVPR 2021)의 생각을 새로 짠 것.

    pip install numpy pillow opencv-python-headless tensorflow-cpu h5py
    curl -o vgg19.h5 https://storage.googleapis.com/tensorflow/keras-applications/vgg19/vgg19_weights_tf_dim_ordering_tf_kernels_notop.h5
    python strokes.py 밑그림.png 고흐그림.jpg 결과.png [초=200]      # 16:9, 결과는 1280x720
"""
import os, sys, time
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
import cv2, h5py, numpy as np, tensorflow as tf
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
CONTENT, STYLE, OUT = sys.argv[1:4]; SEC = float(sys.argv[4]) if len(sys.argv) > 4 else 200; t0 = time.time()
W=h5py.File('vgg19.h5'); L=[(1,2),(2,2),(3,4),(4,2)]
K={f'{b}_{c}':[tf.constant(np.array(W[f'block{b}_conv{c}'][f'block{b}_conv{c}_{x}_1:0' if f'block{b}_conv{c}_{x}_1:0' in W[f'block{b}_conv{c}'] else f'block{b}_conv{c}_{x}:0'])) for x in('W','b')] for b,n in L for c in range(1,n+1)}
S=['1_1','2_1','3_1','4_1']; C='4_2'
def feats(x):
    o={};x=x[...,::-1]*255.-tf.constant([103.939,116.779,123.68])
    for b,n in L:
        for c in range(1,n+1):
            k,z=K[f'{b}_{c}'];x=tf.nn.relu(tf.nn.conv2d(tf.pad(x,[[0,0],[1,1],[1,1],[0,0]],'REFLECT'),k,1,'VALID')+z);o[f'{b}_{c}']=x
        x=tf.nn.avg_pool2d(x,2,2,'VALID')
    return o
def img(p, size): return np.asarray(Image.open(p).convert('RGB').resize(size, Image.LANCZOS), np.float32) / 255
luma = lambda a: a @ np.array([.299, .587, .114], np.float32)
rng = np.random.default_rng(1)
w, h = 384, 216
con = img(CONTENT, (w, h)); cf = feats(tf.constant(con[None]))[C]
LAY = [9, 4.6]  # 굵은 획, 잔획의 칸 크기
P0, IDX = [], []; yy, xx = np.mgrid[:h, :w].astype(np.float32); base = 0; org = []
g = cv2.GaussianBlur(luma(con), (0, 0), 1.5); gx, gy = cv2.Sobel(g, 5, 1, 0), cv2.Sobel(g, 5, 0, 1)
def lines(d):  # 폭 d 안에서 윤곽이 흐르는 방향과 그 확신
    a, b, m = (cv2.GaussianBlur(q, (0, 0), d) for q in (gx * gx - gy * gy, 2 * gx * gy, gx * gx + gy * gy)); return a, b, np.clip(np.hypot(a, b) / (m + 2e-3), 0, 1)
(ax, ay, near), (bx, by, _) = lines(4), lines(32); n1, n2 = np.hypot(ax, ay) + 1e-9, np.hypot(bx, by) + 1e-9
flow = np.arctan2(ay / n1 * near + by / n2 * (1 - near), ax / n1 * near + bx / n2 * (1 - near)) / 2 + np.pi / 2  # 윤곽이 없는 데는 주변의 큰 결을 따른다
for c in LAY:
    nx, ny = int(w // c) + 3, int(h // c) + 3; cx, cy = np.meshgrid((np.arange(nx) - .5) * c, (np.arange(ny) - .5) * c); cx = cx + rng.uniform(-.3, .3, cx.shape) * c; cy = cy + rng.uniform(-.3, .3, cy.shape) * c
    ix, iy = (np.clip(q, 0, m - 1).astype(int) for q, m in ((cx, w), (cy, h))); co = cv2.GaussianBlur(con, (0, 0), c / 4)[iy, ix]; th = flow[iy, ix] + rng.normal(0, .12, ix.shape)
    P0.append(dict(o=np.stack([cx, cy], -1).reshape(-1, 2), c=np.full(cx.size, c), th=th.ravel(), co=co.reshape(-1, 3))); i0, j0 = (xx / c + .5).astype(int) - 1, (yy / c + .5).astype(int) - 1
    IDX.append((nx, ny, base, c)); base += cx.size
O = np.concatenate([p['o'] for p in P0]).astype(np.float32); CC = np.concatenate([p['c'] for p in P0]).astype(np.float32); M = len(O); pri = rng.permutation(M)
def neigh(X, Y):  # 픽셀마다 닿을 수 있는 획 32개, 앞에 있는 것부터
    out = []
    for nx, ny, b, c in IDX[::-1]:
        i0, j0 = np.floor(X / c + .5).astype(int) - 1, np.floor(Y / c + .5).astype(int) - 1
        q = np.stack([b + np.clip(j0 + dj, 0, ny - 1) * nx + np.clip(i0 + di, 0, nx - 1) for dj in range(4) for di in range(4)], -1); q = np.take_along_axis(q, np.argsort(pri[q], -1), -1); out.append(q)
    return np.concatenate(out, -1)
nb = tf.constant(neigh(xx.ravel(), yy.ravel()), tf.int32); PX = tf.constant(np.stack([xx.ravel(), yy.ravel()], -1)[:, None, None])
V = dict(off=tf.Variable(tf.zeros([M, 2])), th=tf.Variable(np.concatenate([p['th'] for p in P0]).astype(np.float32)), ln=tf.Variable(tf.zeros([M]) + .3), bd=tf.Variable(tf.random.normal([M], 0, .2)), wd=tf.Variable(tf.zeros([M])), op=tf.Variable(tf.zeros([M]) + 2.), co=tf.Variable(np.concatenate([p['co'] for p in P0]).astype(np.float32)))
def curve(S):
    d = tf.stack([tf.cos(V['th']), tf.sin(V['th'])], -1); n = tf.stack([-d[:, 1], d[:, 0]], -1); c = CC[:, None]; m = O + .45 * c * tf.tanh(V['off']); L = c * (.55 + .85 * tf.sigmoid(V['ln'])[:, None]); b = c * .16 * tf.tanh(V['bd'])[:, None]
    t = tf.reshape(tf.linspace(-1., 1., S), [1, S, 1]); return m[:, None] + d[:, None] * L[:, None] * t + n[:, None] * b[:, None] * (1 - t * t)
def width(): return CC * (.16 + .26 * tf.sigmoid(V['wd']))
back = tf.constant(cv2.GaussianBlur(con, (0, 0), 6).reshape(-1, 3))
def render():
    q = tf.gather(curve(6), nb); a, b = q[:, :, :-1], q[:, :, 1:]; pa, ba = PX - a, b - a; u = tf.clip_by_value(tf.reduce_sum(pa * ba, -1) / (tf.reduce_sum(ba * ba, -1) + 1e-6), 0, 1); d2 = tf.reduce_min(tf.reduce_sum((pa - ba * u[..., None]) ** 2, -1), -1)
    al = tf.sigmoid((tf.gather(width(), nb) - tf.sqrt(d2 + 1e-4)) / .35) * tf.gather(tf.sigmoid(V['op']), nb); T = tf.math.cumprod(1 - al, 1, exclusive=True); wt = al * T
    return tf.reshape(tf.reduce_sum(wt[..., None] * tf.gather(V['co'], nb), 1) + (T[:, -1] * (1 - al[:, -1]))[:, None] * back, [1, h, w, 3])
a = Image.open(STYLE); st = img(STYLE, (int(w * 1.3), int(w * 1.3 * a.height / a.width)))  # 색은 밑그림의 분포에 맞춘다
X, Y = st.reshape(-1, 3), con.reshape(-1, 3); mx, my = X.mean(0), Y.mean(0); cx, cy = np.cov(X.T) + 1e-5 * np.eye(3), np.cov(Y.T) + 1e-5 * np.eye(3); qq = lambda c, p: (lambda e, v: (v * e ** p) @ v.T)(*np.linalg.eigh(c))
st = np.clip((X - mx) @ (qq(cy, .5) @ qq(cx, -.5)).T + my, 0, 1).reshape(st.shape).astype(np.float32); sf = {k: tf.reshape(v, [-1, v.shape[-1]]) for k, v in feats(tf.constant(st[None])).items() if k in S}
TH0 = tf.constant(V['th'].numpy()); geo = tf.keras.optimizers.Adam(.05); col = tf.keras.optimizers.Adam(.012); gv = [V[k] for k in ('off', 'th', 'ln', 'bd', 'wd', 'op')]; pool = lambda x: tf.nn.avg_pool2d(x, 6, 6, 'VALID'); pc = pool(con[None])
@tf.function
def step():
    with tf.GradientTape() as g:
        v = render(); f = feats(v); l = 2.4 * tf.reduce_mean((f[C] - cf) ** 2) / tf.reduce_mean(cf ** 2) + 60. * tf.reduce_mean((pool(v) - pc) ** 2) + 2. * tf.reduce_mean(1 - tf.cos(2 * (V['th'] - TH0)))  # 이웃한 획끼리 나란하게
        for k in S:
            ch = sf[k].shape[-1]; F = tf.reshape(f[k], [-1, ch]); n = tf.minimum(tf.shape(F)[0], 8192); pick = lambda q: tf.gather(q, tf.random.uniform([n], 0, tf.shape(q)[0], tf.int32)); a, b = pick(F), pick(sf[k]); p = tf.math.l2_normalize(tf.random.normal([ch, 48]), 0)
            l += tf.reduce_mean((tf.sort(a @ p, 0) - tf.sort(b @ p, 0)) ** 2) / (tf.reduce_mean((b @ p) ** 2) + 1e-6)
    gr = g.gradient(l, gv + [V['co']]); geo.apply_gradients(zip(gr[:-1], gv)); col.apply_gradients([(gr[-1], V['co'])]); V['co'].assign(tf.clip_by_value(V['co'], 0, 1)); return l
t1 = time.time(); i = 0
while time.time() - t1 < SEC:
    l = step(); i += 1
    if i in (1, 2) or i % 40 == 0: print(i, float(l), round(time.time() - t1), 's', M, 'strokes', flush=True)
# 큰 그림: 같은 획을 1280폭에 붓털과 두께까지 넣어 다시 긋는다
Q, WD, OP, CO = curve(12).numpy(), width().numpy(), tf.sigmoid(V['op']).numpy(), V['co'].numpy(); W2, H2 = 1280, 720; z = w / W2
tab = cv2.GaussianBlur(rng.standard_normal((256, 40)).astype(np.float32), (5, 1), .9); tab /= tab.std()
def rows(y0):
    Y, X = np.mgrid[y0:min(y0 + 12, H2), :W2].astype(np.float32); sh = X.shape; X, Y = X.ravel() * z, Y.ravel() * z; n = neigh(X, Y); q = Q[n]; a, ba = q[:, :, :-1], np.diff(q, axis=2); pa = np.stack([X, Y], -1)[:, None, None] - a; u = np.clip((pa * ba).sum(-1) / ((ba * ba).sum(-1) + 1e-6), 0, 1); e = pa - ba * u[..., None]; d2 = (e * e).sum(-1); k = d2.argmin(-1)[..., None]
    d = np.sqrt(np.take_along_axis(d2, k, -1)[..., 0]); s = np.sign(np.take_along_axis(ba[..., 0] * pa[..., 1] - ba[..., 1] * pa[..., 0], k, -1)[..., 0]); t = (k[..., 0] + np.take_along_axis(u, k, -1)[..., 0]) / 11; wd = WD[n] * (1 - .35 * t ** 3); v = np.clip(s * d / wd, -1, 1)
    p = (v + 1) * 19; i0 = np.clip(p.astype(int), 0, 38); f = p - i0; b = tab[n % 256, i0] * (1 - f) + tab[n % 256, i0 + 1] * f; al = np.clip((wd - d) / .28 + .5, 0, 1) * OP[n] * np.clip(1.35 - np.clip(t - .7, 0, 1) * 2.4 + b * np.clip(t - .55, 0, 1) * 1.6, 0, 1)
    T = np.cumprod(np.concatenate([np.ones_like(al[:, :1]), 1 - al], 1), 1); wt = al * T[:, :-1]; bg = cv2.resize(J_back, (W2, H2))[y0:y0 + 12].reshape(-1, 3); c = (wt[..., None] * CO[n] * (1 + .10 * b[..., None])).sum(1) + T[:, -1:] * bg; hh = (wt * (.55 * np.sqrt(1 - v * v) + .16 * b + .35 * np.exp(-((np.abs(v) - .82) / .13) ** 2))).sum(1)
    return c.reshape(sh + (3,)), hh.reshape(sh)
J_back = cv2.GaussianBlur(con, (0, 0), 6)
with ThreadPoolExecutor(4) as x: r = list(x.map(rows, range(0, H2, 12)))
c = np.concatenate([a for a, _ in r]); hh = cv2.GaussianBlur(np.concatenate([b for _, b in r]).astype(np.float32), (0, 0), .7); li = (np.roll(hh, -1, 0) - np.roll(hh, 1, 0) + np.roll(hh, -1, 1) - np.roll(hh, 1, 1)) * .55
c = np.clip(c * (1 + li[..., None]) + np.clip(li, 0, 1)[..., None] * .10, 0, 1); Image.fromarray((c * 255).astype('uint8')).save(OUT); print('done', i, 'steps', round(time.time() - t0), 's', flush=True)
