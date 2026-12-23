// 규칙만 담당한다. 화면(DOM)은 모른다. picks = { 선택지id: 고른 횟수 }
function createEngine(cyoa) {
  const at = new Map();
  for (const row of cyoa.rows) for (const choice of row.choices) {
    if (at.has(choice.id)) throw Error(`id가 겹칩니다: ${choice.id}`);
    at.set(choice.id, { row, choice });
  }
  // 오타 난 id는 조용히 "영원히 못 고르는 선택지"나 NaN 점수가 되므로 시작할 때 터뜨린다
  const pointIds = cyoa.points.map(p => p.id);
  for (const x of cyoa.rows.flatMap(r => [r, ...r.choices])) {
    for (const t of (x.req ?? []).flat()) if (!at.has(t.replace('!', ''))) throw Error(`"${x.title}"의 req에 없는 id: ${t}`);
    for (const p in x.cost) if (!pointIds.includes(p)) throw Error(`"${x.title}"의 cost에 없는 점수: ${p}`);
  }

  const title = id => at.get(id).choice.title;
  const holds = (picks, t) => t[0] === '!' ? !picks[t.slice(1)] : !!picks[t];
  const unmet = (picks, req = []) => req.filter(cond => ![cond].flat().some(t => holds(picks, t)));
  const met = (picks, req) => !unmet(picks, req).length;

  const label = cond => typeof cond === 'string' && cond[0] === '!'
    ? `${title(cond.slice(1))} 선택 시 불가`
    : `필요: ${[cond].flat().map(t => t[0] === '!' ? `${title(t.slice(1))} 없음` : title(t)).join(' 또는 ')}`;

  const points = picks => Object.fromEntries(cyoa.points.map(p => [p.id,
    Object.entries(picks).reduce((sum, [id, n]) => sum - n * (at.get(id).choice.cost?.[p.id] ?? 0), p.start)]));

  // 조건이 깨진 선택을 연쇄로 걷어낸다
  function settle(picks) {
    const next = { ...picks };
    for (let again = true; again;) {
      again = false;
      for (const id in next) {
        const { row, choice } = at.get(id);
        if (!met(next, row.req) || !met(next, choice.req)) { delete next[id]; again = true; }
      }
    }
    return next;
  }

  function problem(picks) {
    for (const row of cyoa.rows) {
      const got = row.choices.filter(c => picks[c.id]);
      if (row.max && got.length > row.max) return `${row.title}: ${row.max}개까지`;
      const over = got.find(c => picks[c.id] > (c.max ?? 1));
      if (over) return `${over.title}: ${over.max ?? 1}번까지`;
    }
    const left = points(picks);
    const short = cyoa.points.find(p => left[p.id] < 0);
    return short && `${short.name} ${-left[short.id]} 모자람`;
  }

  // delta는 +1 또는 -1. 성공하면 { picks, dropped }, 막히면 { error }. 원본 picks는 건드리지 않는다
  function change(picks, id, delta) {
    const { row, choice } = at.get(id);
    const next = { ...picks };
    if (delta < 0) {
      if (!next[id]) return { error: '고르지 않은 선택지' };
      if (!--next[id]) delete next[id];
    } else {
      // 하나만 고르는 줄은 막지 않고 갈아탄다
      if (row.max === 1) for (const c of row.choices) if (c.id !== id) delete next[c.id];
      const foe = Object.keys(next).find(k => at.get(k).choice.req?.includes('!' + id));
      if (foe) return { error: `${title(foe)} 선택 시 불가` };
      next[id] = (next[id] ?? 0) + 1;
    }
    const settled = settle(next);
    if (delta > 0 && !settled[id]) {
      return { error: [...unmet(settled, row.req), ...unmet(settled, choice.req)].map(label).join(', ') || '조건이 서로 어긋남' };
    }
    const error = problem(settled);
    if (error) return { error: delta < 0 ? `빼면 ${error}` : error };
    return { picks: settled, dropped: Object.keys(next).filter(k => !settled[k]).map(title) };
  }

  // 저장본은 못 믿는다. 규칙에 안 맞으면(시나리오가 바뀐 경우 포함) 빈 상태로 시작
  function restore(saved) {
    const known = Object.entries(saved ?? {}).filter(([id, n]) => at.has(id) && Number.isInteger(n) && n > 0);
    const next = settle(Object.fromEntries(known));
    return problem(next) ? {} : next;
  }

  return { points, met, label, change, restore };
}

if (typeof module !== 'undefined') module.exports = createEngine;
