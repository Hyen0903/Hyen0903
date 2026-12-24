// 표지·바탕·덧칠 물감을 그린다. paint.hero() 처럼 부르면 canvas를 돌려준다.
// 요소: 얼룩진 군청 바탕, 눌러 찍은 나선, 속 빈 네모, 빗금 리본, 금색 조각 도시.
const paint = (() => {
  let seed = 5;
  const rnd = (a = 0, b = 1) => a + (b - a) * ((seed = seed * 16807 % 2147483647) / 2147483647);
  const pick = a => a[rnd(0, a.length) | 0];
  const sheet = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); g.lineCap = 'round'; g.lineJoin = 'round'; return g; };
  const line = (g, pts, color, width, alpha = 1) => {
    g.globalAlpha = alpha; g.strokeStyle = color; g.lineWidth = width;
    g.beginPath(); for (const [x, y] of pts) g.lineTo(x, y); g.stroke(); g.globalAlpha = 1;
  };

  // 캔버스 천의 결: 화면 전체를 한 겹으로 묶는다
  function weave(g, w, h, amount) {
    const img = g.getImageData(0, 0, w, h), d = img.data;
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const v = (Math.sin(x * 2.1) + Math.sin(y * 2.1) + rnd(-2.4, 2.4)) * amount, i = (y * w + x) * 4;
      for (let k = 0; k < 3; k++) d[i + k] += v;
    }
    g.putImageData(img, 0, 0);
  }
  function ground(g, w, h, cx, cy, lit = '#2d549f') {
    const r = g.createRadialGradient(cx, cy, 0, cx, cy, Math.hypot(w, h) * .56);
    r.addColorStop(0, lit); r.addColorStop(.38, '#1b3d80'); r.addColorStop(.7, '#0c2354'); r.addColorStop(1, '#020921');
    g.fillStyle = r; g.fillRect(0, 0, w, h);
    for (let n = 70; n > 0; n--) { // 물감이 뭉친 큰 얼룩
      const x = rnd(0, w), y = rnd(0, h), s = rnd(60, 220), b = g.createRadialGradient(x, y, 0, x, y, s), c = pick(['#051436', '#335caa', '#263c7a', '#0b255b']);
      b.addColorStop(0, c + '40'); b.addColorStop(1, c + '00'); g.fillStyle = b; g.fillRect(x - s, y - s, s * 2, s * 2);
    }
    for (let n = w * h / 170; n > 0; n--) {
      const x = rnd(0, w), y = rnd(-40, h), l = rnd(14, 110);
      line(g, [[x, y], [x + rnd(-5, 5), y + l]], pick(['#06173c', '#204387', '#3b64b0', '#0d2555', '#040f2c', '#294182']), rnd(1, 9), rnd(.03, .15));
    }
  }
  function spiral(g, x, y, r) {
    const pts = [], dir = pick([-1, 1]), a0 = rnd(0, 6.3);
    for (let t = 0; t <= 1; t += .008) pts.push([x + Math.cos(a0 + t * 17 * dir) * r * t, y + Math.sin(a0 + t * 17 * dir) * r * t]);
    line(g, pts.map(([a, b]) => [a - r * .035, b - r * .035]), '#779de1', r * .05, .22);
    line(g, pts, '#020b28', r * .075, .42);
  }
  function square(g, x, y, s) {
    const c = pick(['#61bfdd', '#638fd2', '#416ab4', '#637dc6']);
    for (let n = 0; n < 5; n++) {
      g.globalAlpha = rnd(.08, .26); g.strokeStyle = c; g.lineWidth = s * rnd(.1, .22);
      g.strokeRect(x + rnd(-2, 2), y + rnd(-2, 2), s, s * rnd(.94, 1.1));
    }
    g.globalAlpha = 1;
  }
  // 띠를 촘촘한 빗금으로만 그려 꼬인 끈처럼 보이게 한다
  function ribbon(g, x, y, a, len, width, color) {
    const wob = rnd(0, 9), twist = rnd(.012, .022);
    let heading = a;
    for (let s = 0; s < len; s += 2) {
      heading = a + Math.sin(s * .011 + wob) * .42 + Math.sin(s * .027 + wob * 2) * .2;
      x += Math.cos(heading) * 2; y += Math.sin(heading) * 2;
      const t = s / len, fade = Math.min(1, t * 9) * (1 - t) ** .7, half = width * (.22 + .78 * Math.abs(Math.cos(s * twist + wob))) * (1 - t * .75) / 2;
      const nx = Math.cos(heading + 1.15) * half, ny = Math.sin(heading + 1.15) * half;
      line(g, [[x - nx, y - ny], [x + nx, y + ny]], color, 2.6, .2 * fade);
      if (s % 4 < 2) line(g, [[x - nx, y - ny], [x + nx, y + ny]], pick(['#eaf3ff', '#bfe3ff', color]), 1.1, rnd(.35, .95) * fade);
    }
    return [x, y];
  }
  const TILE = ['#0d1450', '#1a2a96', '#1f1fc0', '#2f56c8', '#40409a', '#6a78c8', '#8f9ccc', '#0a0e36', '#5a3f9e'], GOLD = ['#e2a93a', '#f4d35e', '#c98a2c', '#efe08a'];
  function house(g, x, base, w, h, glow, bare) {
    const y = base - h, roof = pick(['spire', 'gable', 'flat', 'flat', 'dome']);
    g.save(); g.beginPath();
    if (roof === 'spire') { g.moveTo(x, y); g.lineTo(x + w / 2, y - w * rnd(1, 1.7)); g.lineTo(x + w, y); }
    else if (roof === 'gable') { g.moveTo(x - 3, y); g.lineTo(x + w / 2, y - w * .5); g.lineTo(x + w + 3, y); }
    else if (roof === 'dome') g.arc(x + w / 2, y, w / 2, Math.PI, 0); else g.moveTo(x, y);
    g.lineTo(x + w, y); g.lineTo(x + w, base); g.lineTo(x, base); g.lineTo(x, y); g.closePath();
    const outline = () => { g.lineWidth = bare ? 1.8 : 1.4; g.strokeStyle = bare ? '#5f5953' : '#060a2c'; g.stroke(); };
    g.fillStyle = bare ? '#f1eee8' : pick(TILE); g.fill();
    if (bare) {
      outline(); g.beginPath(); g.moveTo(x, y); g.lineTo(x + w, y);
      for (let v = y + 14; v < base - 22; v += 26) for (let u = x + 8; u < x + w - 12; u += 20) g.rect(u, v, 9, 13);
      g.stroke(); g.restore(); return;
    }
    g.clip();
    const warm = rnd() < .13 + glow * .25, s = pick([7, 9, 12, 16]), mode = rnd();
    for (let v = y - w * 1.7; v < base; v += s * pick([1, 1, 1.5])) for (let u = x; u < x + w; u += s) {
      const gold = rnd() < (warm ? .5 : .07);
      g.globalAlpha = rnd(.35, 1); g.fillStyle = gold ? pick(GOLD) : pick(TILE);
      if (mode < .3) { g.beginPath(); g.moveTo(u, v + s); g.lineTo(u + s / 2, v); g.lineTo(u + s, v + s); g.fill(); }
      else if (rnd() < .82) g.fillRect(u + .6, v + .6, s - 1.2, s * rnd(.8, 1.4));
      if (rnd() < .07 && s > 8) { g.strokeStyle = pick(GOLD); g.lineWidth = 1.6; g.strokeRect(u + 2, v + 2, s - 4, s - 3); }
    }
    g.globalAlpha = 1; g.fillStyle = `rgba(9,14,54,${.74 - glow * .74})`; g.fillRect(x - 4, y - w * 1.8, w + 8, h + w * 1.8);
    g.restore();
  }
  function city(g, w, base, cx, tall, bareAt = []) {
    for (const [layer, k] of [1, .72, .42].entries()) for (let x = -10; x < w;) {
      const bw = rnd(20, 58), mid = Math.exp(-(((x - cx) / (w * .3)) ** 2));
      const bare = layer === 1 && bareAt.length && x > bareAt[0] && x < bareAt[1];
      house(g, x, base, bw, tall * k * rnd(.35, .6 + mid * .4), Math.max(0, mid - rnd(0, .25)), bare);
      x += bw - 1;
    }
  }
  // 색은 셋: 바탕, 밝은 결, 악센트. 글씨가 올라가므로 밝기 차이를 작게 둔다
  function coat(base, light, accent) {
    const w = 640, h = 480, g = sheet(w, h);
    for (let n = 0; n < 5200; n++) {
      const y = rnd(16, h - 16), x = rnd(4, w - 60), l = rnd(30, 150), c = rnd();
      line(g, [[Math.max(8 + rnd(0, 9), x), y], [Math.min(w - 8 - rnd(0, 12), x + l), y + rnd(-5, 5)]], c < .66 ? base : c < .93 ? light : accent, rnd(1.5, 8), rnd(.35, .9));
    }
    for (let n = 0; n < 4; n++) { g.globalCompositeOperation = 'source-atop'; ribbon(g, rnd(0, 200), rnd(40, h - 40), rnd(-.4, .4), rnd(300, 560), rnd(18, 34), light); }
    for (let n = 0; n < 7; n++) { const s = rnd(16, 40), x = rnd(20, w - 60), y = rnd(20, h - 60); g.globalAlpha = .4; g.strokeStyle = accent; g.lineWidth = s * .16; g.strokeRect(x, y, s, s); }
    g.globalAlpha = 1; weave(g, w, h, 4);
    return g.canvas;
  }

  return {
    hero() {
      seed = 11;
      const w = 1400, h = 1000, g = sheet(w, h), cx = 700, cy = 250, R = 118, base = 820;
      ground(g, w, h, cx, 380);
      for (const [x, y, r] of [[150, 200, 70], [300, 420, 52], [90, 560, 44], [1240, 170, 74], [1120, 430, 56], [1330, 540, 46], [420, 120, 40], [980, 90, 42], [470, 560, 34], [930, 610, 32]]) spiral(g, x, y, r);
      for (let n = 0; n < 26; n++) { const x = rnd(0, w); if (Math.abs(x - cx) > 230) square(g, x, rnd(60, 640), rnd(14, 44)); }
      const dots = [];
      for (let n = 0; n < 44; n++) {
        const a = rnd(-.45, Math.PI + .45), c = pick(['#2f8ff0', '#38b6e0', '#5f7df0', '#8a78e8']);
        const end = ribbon(g, cx + Math.cos(a) * R * 1.2, cy + Math.sin(a) * R * 1.2, a * .8 + .32, rnd(260, 700), rnd(10, 38), c);
        if (n % 3 === 0) dots.push(end);
      }
      for (const [x, y] of dots) { g.fillStyle = '#e8c65a'; g.globalAlpha = .85; g.beginPath(); g.arc(x, y, rnd(4, 7), 0, 7); g.fill(); g.globalAlpha = 1; }
      city(g, w, base, cx, 250, [800, 960]);
      // 달을 감싸고 돌다 깔때기처럼 모여 흘러내리는 물감: 가는 선 수천 가닥
      const halo = g.createRadialGradient(cx, cy, R, cx, cy, R * 2.6);
      halo.addColorStop(0, '#b9bff0b0'); halo.addColorStop(.35, '#6f7fe055'); halo.addColorStop(1, '#6f7fe000');
      g.fillStyle = halo; g.fillRect(cx - R * 3, cy - R * 3, R * 6, R * 6);
      const PALE = ['#ffffff', '#eceefc', '#c3c8ee', '#8f93d0', '#4a48a0'], end = base + 8;
      for (let n = 0; n < 2600; n++) {
        const a = rnd(0, 6.3), out = Math.abs(rnd(-1, 1) * rnd(-1, 1)), d = rnd(.1, .5), grow = rnd(-6, 16), gold = rnd() < .3 * (1 - out);
        line(g, Array.from({ length: 9 }, (_, i) => i / 8).map(t => { const r = R + out * 105 + grow * t; return [cx + Math.cos(a + d * t) * r, cy + Math.sin(a + d * t) * r]; }), gold ? pick(GOLD) : pick(PALE), rnd(.7, 2.8), rnd(.2, .85) * (1 - out * .8));
      }
      for (let n = 0; n < 5200; n++) {
        const u = rnd(-1, 1), from = rnd(-.02, 1) ** 1.3 || 0, to = Math.min(1, from + rnd(.05, .22)), pts = [];
        for (let t = from; t <= to; t += .02) pts.push([cx + u * ((R + 22) * (1 - t) ** 3.2 + 5), cy + 40 + (end - cy - 40) * t]);
        const gold = rnd() < .3 * (1 - from) ** 3 * (.4 + Math.abs(u));
        if (pts.length > 1) line(g, pts, gold ? pick(GOLD) : pick(PALE), rnd(.7, gold ? 3.6 : 2.6) * (1 - from * .6), rnd(.25, .9));
      }
      for (let n = 0; n < 2100; n++) {
        const a = rnd(0, 6.3), r = R - 5 + Math.abs(rnd(-1, 1) + rnd(-1, 1)) * 19, d = rnd(.02, .08), arc = [a - d, a, a + d].map(t => [cx + Math.cos(t) * r, cy + Math.sin(t) * r]);
        line(g, arc, pick(['#f7c93a', '#f0a02e', '#ffe98a', '#ffffff', '#f7d95a']), rnd(1.5, 5.5), rnd(.5, 1));
      }
      // 아직 칠하지 않은 달
      g.save(); g.beginPath(); g.arc(cx, cy, R, 0, 7); g.clip(); g.fillStyle = '#f1eee8'; g.fillRect(cx - R, cy - R, R * 2, R * 2);
      for (let n = 0; n < 90; n++) { const a = rnd(0, 6.3), r = R * rnd(.2, 1) ** .4, d = rnd(.1, .5); line(g, Array.from({ length: 8 }, (_, i) => a + d * i / 7).map(t => [cx + Math.cos(t) * r, cy + Math.sin(t) * r]), '#6a645e', rnd(.6, 1.5), rnd(.12, .5)); }
      line(g, [[cx - R, cy], [cx + R, cy]], '#6a645e', 1.1, .45); line(g, [[cx, cy - R], [cx, cy + R]], '#6a645e', 1.1, .45);
      g.restore();
      for (let n = 0; n < 260; n++) { g.globalAlpha = rnd(.3, 1); g.fillStyle = '#fff'; const s = rnd(.6, 2.2); g.fillRect(cx + (rnd(-1, 1) + rnd(-1, 1)) * 330, rnd(300, base - 20), s, s); }
      // 물에 비친 도시, 아래로 갈수록 어둠
      g.save(); g.globalAlpha = .34; g.translate(0, base * 2); g.scale(1, -1); g.drawImage(g.canvas, 0, base - (h - base), w, h - base, 0, base - (h - base), w, h - base); g.restore();
      const fog = g.createLinearGradient(0, base - 60, 0, h); fog.addColorStop(0, '#0b124500'); fog.addColorStop(1, '#0b1245');
      g.fillStyle = fog; g.fillRect(0, base - 60, w, h);
      weave(g, w, h, 4.5);
      return g.canvas;
    },
    ground() {
      seed = 23;
      const w = 900, h = 1400, g = sheet(w, h);
      ground(g, w, h, 450, 620, '#1e3f7f');
      for (let n = 0; n < 15; n++) spiral(g, rnd(0, w), n * 95 + rnd(0, 60), rnd(34, 84));
      for (let n = 0; n < 24; n++) square(g, rnd(0, w), rnd(0, h), rnd(18, 54));
      for (let n = 0; n < 9; n++) { g.save(); ribbon(g, pick([-10, w * .3, w * .6]), rnd(0, h), rnd(-.5, .7), rnd(300, 620), rnd(8, 18), '#416ab4'); g.restore(); }
      g.fillStyle = '#081b44'; g.globalAlpha = .38; g.fillRect(0, 0, w, h); g.globalAlpha = 1; // 위에 글씨가 올라간다
      weave(g, w, h, 4);
      return g.canvas;
    },
    // 고흐 원화에서 뽑은 색: 밀밭, 붓꽃 배경, 벽돌색, 올리브, 회백, 마른 밀
    'coat-1': () => coat('#dcbc58', '#ecd795', '#bd9430'),
    'coat-2': () => coat('#9db3c2', '#c4d2d8', '#7391a9'),
    'coat-3': () => coat('#d3a988', '#e8cdb2', '#b57f58'),
    'coat-4': () => coat('#a7bba2', '#cbd7c2', '#7c9a83'),
    'coat-5': () => coat('#c9c3b9', '#e1dcd6', '#a39a8c'),
    'coat-6': () => coat('#ddd8b6', '#eeead2', '#bda967'),
  };
})();
