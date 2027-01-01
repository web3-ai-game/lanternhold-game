/* 寒冬：公庫的消耗與補給、日出結算、寒意、舊存檔升級、三十天穩定 */
import test from 'node:test'; import assert from 'node:assert/strict';
import { map, abil, econ, T0 } from './data.mjs'; import { Host } from '../web/js/link/host.js'; import { pack, unpack } from '../web/js/sim/save.js'; import * as C from '../web/js/sim/cold.js';
const DATA = { map, abil, econ }, H = 36e5, DAY = 24 * H, Z = econ.life.cold, mk = (o = {}) => new Host(DATA, { seed: 7, now: T0, tz: 480, ...o }), zero = w => assert.deepEqual(w.audit(), {}), near = (a, b, e = 1e-6) => assert.ok(Math.abs(a - b) < e, `${a} ≠ ${b}`);
const at = (w, h) => { let t = w.now; const z = w.tz * 6e4; t = Math.ceil((t + z) / DAY) * DAY - z + h * H; return t; };
const stand = (w, p = C.hearth(w)) => { const e = w.ents.get('player'); e.x = p.x + 2; e.z = -p.n; e.y = w.terrain.height(e.x, e.z); return e; };
const hold = (w, id, n) => { const f = w.folk.get('player'); f.bag.fill(null, 20); f.bag[20] = null; w.mint('player', id, n, 'test'); };
test('消耗照日夜分段算，算一次和分很多次算一樣', () => {
  const a = mk({ bots: 0 }).world, b = mk({ bots: 0 }).world, t = at(a, 12); for (const w of [a, b]) { w.clock(t); w.sky = 'clear'; Object.assign(w.cold, { wood: 200, oil: 200, food: 200 }); } a.clock(t + 8 * H); for (let i = 1; i <= 96; i++) b.clock(t + i * H / 12); for (const k of C.KINDS) { near(a.cold[k], b.cold[k]); near(a.cold[k], 200 - 3 * Z.burn[k][0] - 5 * Z.burn[k][1]); }
  assert.equal(C.sun(a).night, true); near(C.sun(a).left, 13 * H, 1); const l = C.lasts(a, 'wood'), v = a.cold.wood; a.clock(a.now + l - 1000); assert.ok(a.cold.wood < 1 && v > 20); a.clock(a.now + 2000); assert.equal(a.cold.wood, 0);
});
test('玩家補貨：扣材料、給錢、不超收、夠份量給一次謝禮，總帳平', () => {
  const w = mk({ bots: 0 }).world, f = w.folk.get('player'), go = o => w.now1('player', { op: 'cold.give', ...o }) ?? null; stand(w); w.cold.wood = 100; hold(w, 'coal', 20); const has = () => f.bag.reduce((n, q) => n + (q?.id === 'coal' ? q.n : 0), 0), n0 = has(), c0 = f.coin;
  assert.equal(go({ k: 'wood', id: 'coal', n: 20 }), null); assert.equal(has(), n0 - 20); assert.equal(w.cold.wood, 160); assert.equal(f.coin, c0 + 20 * econ.items.coal.v + Z.prize); assert.equal(w.cold.paid, true); zero(w); hold(w, 'coal', 20); const c1 = f.coin; go({ k: 'wood', id: 'coal', n: 20 }); assert.equal(f.coin, c1 + 20 * econ.items.coal.v); w.cold.wood = 236; hold(w, 'coal', 20); const h = has(); assert.equal(go({ k: 'wood', id: 'coal', n: 20 }), null); assert.equal(has(), h - 2); assert.equal(w.cold.wood, 240); assert.equal(go({ k: 'wood', id: 'coal', n: 1 }), 'brim');
  assert.equal(go({ k: 'food', id: 'coal', n: 1 }), 'bad'); assert.equal(go({ k: 'gold', id: 'coal', n: 1 }), 'bad'); assert.equal(go({ k: 'food', id: 'icepike', n: 1 }), 'count'); w.ents.get('player').x += 40; assert.equal(go({ k: 'wood', id: 'coal', n: 1 }), 'far'); assert.equal(w.now1('player', { op: 'cold.haul' }), 'none'); zero(w);
});
test('日出結算：沒斷貨加一夜，斷過就歸零，謝禮重新算', () => {
  const w = mk({ bots: 0 }).world; w.clock(at(w, 12)); Object.assign(w.cold, { wood: 240, oil: 240, food: 240, nights: 4, paid: true, done: 70, out: false }); w.events = []; w.clock(at(w, 9.5)); const e = w.events.filter(e => e.k === 'cold' && e.of === 'dawn'); assert.equal(e.length, 1); assert.deepEqual([e[0].ok, e[0].nights, w.cold.nights, w.cold.paid, w.cold.done], [true, 5, 5, false, 0]); w.cold.oil = 1; w.clock(at(w, 9.5)); assert.equal(w.cold.nights, 0);
});
test('寒意：夜裡在戶外變冷、靠火進屋喝湯就暖；白天不變冷；凍僵跑慢', () => {
  const w = mk({ bots: 0 }).world, e = w.ents.get('player'); w.clock(at(w, 22)); w.sky = 'clear'; w.cold.wood = 100; stand(w, { x: 24, n: 8 }); e.buffs = {}; for (let i = 0; i < Z.freeze * 240; i++) C.chill(w, e, .25); near(e.chill, 1, .01); near(C.slow(e), .88, .01); stand(w); for (let i = 0; i < 60; i++) C.chill(w, e, .25); assert.equal(e.chill, 0); w.cold.wood = 0; C.chill(w, e, .25); assert.ok(e.chill > 0); w.cold.wood = 9; e.chill = .5; stand(w, { x: 24, n: 8 }); e.buffs.stew = 60; C.chill(w, e, 1); assert.ok(e.chill < .5); e.buffs = {}; w.clock(at(w, 12)); e.chill = .5; C.chill(w, e, 1); assert.ok(e.chill < .5);
});
test('第 6 版存檔升級：公庫補上、東西不變；壞掉的公庫擋下來', () => {
  const h = mk(), s = { ...h.world.dump(), bots: {} }; delete s.cold; const r = unpack(pack(s, 1).replace('"v":7', '"v":6'), econ).state; assert.equal(r.cold.wood, Z.start); assert.deepEqual(r.folk.player, s.folk.player); for (const bad of [{ wood: -1 }, { oil: 999 }, { nights: 1.5 }, { last: { nobody: 1 } }, { out: 1 }]) { const q = h.world.dump(); Object.assign(q.cold, bad); assert.throws(() => unpack(pack({ ...q, bots: {} }, 1), econ)); } const t = h.save(h.world.now); assert.doesNotThrow(() => unpack(t, econ));
});
test('沒有玩家幫忙的十四天：居民自己守得住，但一直吃緊；每個人只補自己那一樣', () => {
  const h = mk(), w = h.world, w0 = process.env.TUNE?.split(',').map(Number), lo = {}, hi = {}, by = {}; let out = 0; if (w0) [Z.hold, Z.load] = w0; for (let i = 1; i <= 14 * 24; i++) { h.life.pass(w, T0 + i * H); for (const k of C.KINDS) { const v = C.level(w, k); lo[k] = Math.min(lo[k] ?? 1, v); hi[k] = Math.max(hi[k] ?? 0, v); if (!v) out++; } for (const id in w.cold.last) by[id] = 1; }
  console.log(C.KINDS.map(k => `${k} ${lo[k].toFixed(2)}–${hi[k].toFixed(2)}`).join('、'), `斷貨 ${out} 小時`, `出力 ${Object.keys(by).length} 人`, '連續', w.cold.nights); zero(w); for (const k of C.KINDS) { assert.ok(lo[k] > .03 && lo[k] < .45, `${k} ${lo[k]}`); assert.ok(hi[k] < .8, `${k} ${hi[k]}`); } assert.equal(Object.keys(by).length, Object.keys(Z.duty).length);
});
test('有人在看時：柴火見底，輪值的人真的走到營火旁把貨放下', () => {
  const h = mk({ now: T0 + 10 * H }), w = h.world; w.cold.wood = 30; const t0 = w.now, seen = new Set(); let n = 0; const fire = C.hearth(w); for (let i = 0; i < 60 * 600; i++) { const before = { ...w.cold.last }; h.frame({ dt: 1 / 60, now: w.now, c: { mx: 0, mz: 0 } }); for (const id in w.cold.last) if (w.cold.last[id] !== before[id]) { n++; const e = w.ents.get(id); assert.ok(Math.hypot(e.x - fire.x, e.z + fire.n) < Z.reach, id); seen.add(id + ':' + Z.duty[id]); } } console.log(`十分鐘 ${n} 趟`, [...seen].join(' ')); assert.ok(n >= 2 && w.cold.wood > 30); assert.ok(w.now > t0); zero(w);
});
