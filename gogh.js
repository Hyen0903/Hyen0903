// 그림을 고흐풍 붓질로 다시 그린다 (외부 라이브러리 없음).
// 굵은 붓 → 가는 붓 순으로 어긋난 곳만 덧칠: Hertzmann, SIGGRAPH 1998.
// 획 방향은 윤곽(구조 텐서)을 따르고, 밋밋한 곳은 소용돌이를 따른다.
// 원화에서 불투명도 98%로 둔 부분은 칠하지 않고 그대로 남긴다(= 미완성 스케치).
function gogh(src, w, h, seed = 7) {
  const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647;
  const sheet = (cw, ch, img) => {
    const c = document.createElement('canvas');
    c.width = cw; c.height = ch;
    const g = c.getContext('2d', { willReadFrequently: true });
    if (img) g.drawImage(img, 0, 0, cw, ch);
    return g;
  };
  const ref = sheet(w, h, src), px = ref.getImageData(0, 0, w, h).data;
  const clamp = (v, n) => Math.max(0, Math.min(n - 1, v | 0)); // 획이 화면 밖으로 삐져나가야 가장자리에 틈이 없다
  const at = (x, y) => (clamp(y, h) * w + clamp(x, w)) * 4;
  const paintable = (x, y) => px[at(x, y) + 3] > 252;
  const far = (d, i, c) => Math.abs(d[i] - c[0]) + Math.abs(d[i + 1] - c[1]) + Math.abs(d[i + 2] - c[2]);
  const size = Math.max(w, h) / 80;

  // 윤곽 방향: 줄인 그림에서 구조 텐서를 구해 넓게 번지게 한다. 각도는 2배각 벡터로 다뤄야 ±가 상쇄되지 않는다
  const G = 8, gw = Math.ceil(w / G), gh = Math.ceil(h / G), s = sheet(gw, gh, ref.canvas).getImageData(0, 0, gw, gh).data;
  let tx = new Float32Array(gw * gh), ty = new Float32Array(gw * gh);
  for (let y = 1; y < gh - 1; y++) for (let x = 1; x < gw - 1; x++) for (let k = 0; k < 3; k++) {
    const i = y * gw + x, dx = s[(i + 1) * 4 + k] - s[(i - 1) * 4 + k], dy = s[(i + gw) * 4 + k] - s[(i - gw) * 4 + k];
    tx[i] += dy * dy - dx * dx; ty[i] -= 2 * dx * dy;
  }
  const blur = a => {
    const o = new Float32Array(a.length);
    for (let y = 0; y < gh; y++) for (let x = 0; x < gw; x++) for (let j = -2; j <= 2; j++) for (let i = -2; i <= 2; i++)
      o[y * gw + x] += a[clamp(y + j, gh) * gw + clamp(x + i, gw)] / 25;
    return o;
  };
  for (let n = 0; n < 4; n++) { tx = blur(tx); ty = blur(ty); }

  const R = size * 9, eddies = Array.from({ length: Math.ceil(w * h / (R * R * 7)) }, () => [rnd() * w, rnd() * h, R * (.6 + rnd() * .7), rnd() < .5 ? -1 : 1]);
  // [방향, 결] - 결은 소용돌이 팔을 따라 밝고 어두운 획이 번갈아 나오게 한다
  const flow = (x, y) => {
    let vx = .55, vy = .12 * Math.sin(x / R + y / R * 2), band = 0;
    for (const [ex, ey, er, dir] of eddies) {
      const dx = x - ex, dy = y - ey, d = Math.hypot(dx, dy), f = Math.exp(-d * d / (2 * er * er));
      vx += (-dy * dir - dx * .25) / er * f * 3; vy += (dx * dir - dy * .25) / er * f * 3;
      band += f * Math.sin(d / size * 1.5 - Math.atan2(dy, dx) * dir);
    }
    const i = clamp(y / G, gh) * gw + clamp(x / G, gw), a = 2 * Math.atan2(vy, vx), edge = Math.hypot(tx[i], ty[i]) / 900;
    return [Math.atan2(ty[i] / 900 + Math.sin(a), tx[i] / 900 + Math.cos(a)) / 2, band / (1 + edge)];
  };

  const out = sheet(w, h), relief = sheet(w, h);
  relief.fillStyle = '#808080'; relief.fillRect(0, 0, w, h);
  out.lineCap = relief.lineCap = 'round'; out.lineJoin = relief.lineJoin = 'round';

  for (const [layer, r] of [size, size * .55, size * .3].entries()) {
    const now = out.getImageData(0, 0, w, h).data, step = r * (layer ? 1.3 : .85), spots = [];
    for (let y = 0; y < h; y += step) for (let x = 0; x < w; x += step) spots.push([x + (rnd() - .5) * step, y + (rnd() - .5) * step, rnd()]);
    spots.sort((a, b) => a[2] - b[2]);
    for (const [x0, y0] of spots) {
      if (!paintable(x0, y0)) continue;
      const i0 = at(x0, y0), c = [px[i0], px[i0 + 1], px[i0 + 2]];
      if (layer && far(now, i0, c) < 95 && rnd() > .1) continue;
      const trace = dir => {
        const pts = []; let x = x0, y = y0, pa = null;
        for (let n = 0; n < 5 + rnd() * 4; n++) {
          let a = flow(x, y)[0];
          if (pa === null) a += dir; else if (Math.cos(a - pa) < 0) a += Math.PI;
          x += Math.cos(a) * r * .75; y += Math.sin(a) * r * .75; pa = a;
          if (!paintable(x, y) || far(px, at(x, y), c) > 70) break;
          pts.push([x, y, a]);
        }
        return pts;
      };
      const [a0, band] = flow(x0, y0), path = [...trace(Math.PI).reverse().map(([x, y, a]) => [x, y, a + Math.PI]), [x0, y0, a0], ...trace(0)];
      if (path.length < 2) path.push([x0 + Math.cos(a0) * r, y0 + Math.sin(a0) * r, a0]);
      const tone = band * 22 + (rnd() - .5) * 34, warm = (rnd() - .5) * 26;
      for (let b = -1; b <= 1; b += 2.4 / (r + 2)) {
        const t = tone + (rnd() - .5) * 26, from = rnd() * rnd() * 2 | 0, width = 1.4 + rnd() * 1.8;
        const line = (g, color) => {
          g.strokeStyle = color; g.lineWidth = width; g.beginPath();
          for (const [x, y, a] of path.slice(from)) g.lineTo(x - Math.sin(a) * b * r * .8, y + Math.cos(a) * b * r * .8);
          g.stroke();
        };
        line(out, `rgb(${c[0] + t + warm},${c[1] + t},${c[2] + t - warm})`);
        const v = 70 + rnd() * 120 + (1 - b * b) * 50;
        line(relief, `rgb(${v},${v},${v})`);
      }
    }
  }

  // 물감 두께에 왼쪽 위에서 빛을 비춘다
  const img = out.getImageData(0, 0, w, h), d = img.data, z = relief.getImageData(0, 0, w, h).data;
  for (let y = 1; y < h - 1; y++) for (let x = 1; x < w - 1; x++) {
    const i = (y * w + x) * 4;
    if (px[i + 3] > 0 && px[i + 3] <= 252 && !d[i + 3]) { for (let k = 0; k < 3; k++) d[i + k] = px[i + k]; d[i + 3] = 255; continue; }
    const lit = Math.max(-46, Math.min(52, (z[i + 4] - z[i - 4] + z[i + w * 4] - z[i - w * 4]) * .17));
    for (let k = 0; k < 3; k++) d[i + k] += lit;
  }
  out.putImageData(img, 0, 0);
  return out.canvas;
}
