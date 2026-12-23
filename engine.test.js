// 실행: node --test
const test = require('node:test');
const assert = require('node:assert/strict');
const createEngine = require('./engine.js');

const make = () => createEngine({
  points: [{ id: 'p', name: '점수', start: 10 }],
  rows: [
    { title: '하나', max: 1, choices: [{ id: 'a', title: 'A' }, { id: 'b', title: 'B', cost: { p: 4 } }] },
    { title: '여럿', choices: [
      { id: 'needA', title: 'needA', req: ['a'] },
      { id: 'chain', title: 'chain', req: ['needA'] },
      { id: 'notX', title: 'notX', req: ['!x'] },
      { id: 'x', title: 'X' },
      { id: 'either', title: 'either', req: [['a', 'x']] },
      { id: 'stack', title: 'stack', max: 2, cost: { p: 1 } },
      { id: 'gain', title: 'gain', cost: { p: -5 } },
      { id: 'big', title: 'big', cost: { p: 12 } },
    ] },
    { title: '둘까지', max: 2, choices: [{ id: 'k1', title: 'k1' }, { id: 'k2', title: 'k2' }, { id: 'k3', title: 'k3' }] },
    { title: '숨은 줄', req: ['x'], choices: [{ id: 'h', title: 'h' }] },
  ],
});
const e = make();
const pick = (...ids) => ids.reduce((s, id) => {
  const r = e.change(s, id, 1);
  assert.equal(r.error, undefined, `${id}: ${r.error}`);
  return r.picks;
}, {});

test('하나만 고르는 줄은 갈아타고, 딸린 선택은 연쇄로 빠진다', () => {
  const r = e.change(pick('a', 'needA', 'chain'), 'b', 1);
  assert.deepEqual(r.picks, { b: 1 });
  assert.deepEqual(r.dropped, ['needA', 'chain']);
});
test('점수: 지불·획득·부족, 그리고 이미 쓴 점수는 환불 불가', () => {
  assert.equal(e.points(pick('b', 'gain')).p, 11);
  assert.match(e.change({}, 'big', 1).error, /점수 2 모자람/);
  assert.match(e.change(pick('gain', 'big'), 'gain', -1).error, /빼면 점수 2 모자람/);
});
test('양립 불가는 어느 쪽을 먼저 골라도 막힌다', () => {
  assert.ok(e.change(pick('x'), 'notX', 1).error);
  assert.ok(e.change(pick('notX'), 'x', 1).error);
});
test('또는 조건, 중복 횟수, 줄 개수 제한', () => {
  assert.match(e.change({}, 'either', 1).error, /A 또는 X/);
  pick('x', 'either');
  assert.ok(e.change(pick('stack', 'stack'), 'stack', 1).error);
  assert.ok(e.change(pick('k1', 'k2'), 'k3', 1).error);
});
test('숨은 줄은 조건이 풀리면 선택까지 걷힌다', () => {
  assert.ok(e.change({}, 'h', 1).error);
  assert.deepEqual(e.change(pick('x', 'h'), 'x', -1).picks, {});
});
test('저장본 복원: 정상은 그대로, 조작·구버전은 버린다', () => {
  assert.deepEqual(e.restore({ a: 1, needA: 1 }), { a: 1, needA: 1 });
  assert.deepEqual(e.restore({ a: 1, ghost: 1, x: -3 }), { a: 1 });
  assert.deepEqual(e.restore({ a: 1, b: 1 }), {});
  assert.deepEqual(e.restore(null), {});
});
test('시나리오의 id 오타는 시작할 때 터진다', () => {
  const bad = extra => () => createEngine({ points: [], rows: [{ title: 'r', choices: [{ id: 'a', title: 'A', ...extra }] }] });
  assert.throws(bad({ req: ['typo'] }), /typo/);
  assert.throws(bad({ cost: { typo: 1 } }), /typo/);
});
test('동봉한 시나리오가 유효하다', () => { createEngine(require('./cyoa.js')); });
