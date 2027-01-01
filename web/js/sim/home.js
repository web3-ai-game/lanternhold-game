/* 自家屋子的規則：房屋等級、往下挖、升降板、家具、整套擺法、舒適度、家具用途。形狀在 homegeo.js，指令從 ops.js 進來。
   家具記本地座標：k 第幾層、u 右、v 屋後、h 離地多高、yaw 朝向（0 是面向屋前）、col 配色。同一份狀態給碰撞與畫面 */
import { count, move, add } from './bag.js';
import { lack } from './hold.js';
import { CORE, BACK, far, rect } from './homegeo.js';
const { abs, max, min, hypot, sin, cos, round, sqrt, PI, floor, atan2 } = Math, r2 = v => round(v * 100) / 100 + 0, r3 = v => round(v * 1000) / 1000 + 0;
const RAD = PI / 180, TOP = 4.6;      // TOP：高房間裡，吊燈用鐵鍊降到這個高度
/* ── 新存檔 ── */
export const fresh = D => ({ lv: 1, dug: 0, hit: 0, dig: null, own: {}, set: D.start.map(([id, k, u, v, yaw, h]) => ({ id, k, u, v, yaw: r3(yaw * RAD), h, col: 0 })), store: Array(D.store).fill(null), shelf: Array(D.shelf).fill(null), looks: Array(D.looks).fill(null), title: null });
/* 起手家具要記進總帳：note(鍵, 數量) */
export const gift = (D, note) => { for (const [id] of D.start) note('m_' + id, 1); };
export const newLift = y => ({ y, py: y, v: 0, at: 0, to: null, ask: null, t: 0, dir: 1, auto: true, hold: 0 });
export const held = h => [...h.store, ...h.shelf].filter(Boolean);
export const pieces = h => [...Object.entries(h.own), ...h.set.map(q => [q.id, 1])];
/* ── 查詢 ── */
export const geo = w => w.terrain.home;
export function where(w, e) { const G = geo(w); if (!G) return null; const n = -e.z, [u, v] = G.local(e.x, n); if (!G.over(u, v, -.3) && !G.under(e.x, n, e.y)) return null; return { u, v, k: e.y > G.y0 - 1 ? 0 : G.level(e.y) }; }
const flat = (G, q, e) => abs(e.y - G.F[q.k].y) < 1;
/* 平台口：站在井邊或平台上 */
export function atLift(w, e) { const G = geo(w), p = where(w, e); if (!p) return null; const d = hypot(p.u, p.v - CORE.v); return d < 4.6 && (G.well(p.u, p.v) ? abs(e.y - G.lift.y) < .6 : abs(e.y - G.F[p.k].y) < .6 && p.v < CORE.v) ? p : null; }
export const slabAt = G => G.dug < G.F.length - 1 ? [CORE.out - .65, CORE.v - CORE.lift - .75, G.F[G.dug].y] : null;
export function atSlab(w, e) { const G = geo(w), p = where(w, e), s = p && slabAt(G); return !!s && hypot(p.u - s[0], p.v - s[1]) < 2.6 && abs(e.y - s[2]) < .8; }
const near = (G, q, p, R = 1.6) => p.k === q.k && far(q, p.u, p.v) < R;
export const box = (D, q) => { const d = D.items[q.id]; return { u: q.u, v: q.v, c: cos(q.yaw), s: sin(q.yaw), w: d.w, d: d.d, hi: q.h + d.h }; };
/* 身邊有沒有某種用途的家具；fire 也算屋裡的壁爐，store 也算地窖的大儲物箱 */
export function using(w, e, f, use) {
  const D = w.econ.home, G = geo(w), p = f.home && where(w, e); if (!p || !flat(G, p, e)) return null; let b = null, bd = 1.7; f.home.set.forEach((q, i) => { if (D.items[q.id].use !== use || q.k !== p.k) return; const g = far(box(D, q), p.u, p.v); if (g < bd) { bd = g; b = { i, u: q.u, v: q.v }; } });
  if (!b && use === 'fire' && p.k === 0 && hypot(p.u + 4.1, p.v) < 2.2) b = { i: -1, u: -4.5, v: 0 }; if (!b && use === 'store' && p.k === 1 && hypot(p.u - 4.9, p.v - 2.6) < 2.6) b = { i: -1, u: 4.9, v: 2.6 }; if (!b) return null; const [x, n] = G.world(b.u, b.v); return { ...b, x, n };
}
/* 屋裡的工作台：第二層固定五座；工作檯家具做什麼都快 */
export function station(w, e, f, st) {
  const D = w.econ.home, G = geo(w), p = D && f?.home && where(w, e); if (!p || !flat(G, p, e)) return null; if (st === 'pot') { const q = using(w, e, f, 'pot'); return q && { ...q, home: true, fast: 1 }; } if (p.k !== 2) return null; const s = D.stations.find(q => q.st === st); if (!s || hypot(p.u - s.u, p.v - s.v) > w.econ.reach.station) return null; const [x, n] = G.world(s.u, s.v); return { st, x, n, home: true, fast: D.bench[f.home.set.some(q => q.k === 2 && D.items[q.id].use === 'bench') ? 1 : 0] };
}
/* ── 付錢與施工 ── */
function pay(w, id, c, why) { const f = w.folk.get(id), no = lack(f, c); if (no) return no; if (c.coin) w.burn(id, 'coin', c.coin, why); if (c.supply) w.burn(id, 'supply', c.supply, why); for (const k in c.items || {}) w.burn(id, k, c.items[k], why); return null; }
export function up(w, e, f) { const D = w.econ.home, h = f.home, c = D?.up[h.lv + 1]; if (!D || !c) return 'max'; if (!where(w, e)) return 'nothome'; if (w.town.lv < c.hall) return 'hall'; const no = pay(w, e.id, c, 'home'); if (no) return no; h.lv++; w.touch(e.id); w.homeRev++; w.tell('*', { k: 'fx', id: 'homeup' }); w.tell(e.id, { k: 'homeup', lv: h.lv }); return null; }
export function dig(w, e, f) { const D = w.econ.home, h = f.home, c = D?.dig[h.dug + 1]; if (!D || !c) return 'max'; if (h.dig) return 'digging'; if (h.lv < c.lv) return 'homelv'; if (!where(w, e)) return 'nothome'; const no = pay(w, e.id, c, 'dig'); if (no) return no; h.dig = { at: w.now, end: w.now + c.t * 1000 }; h.hit = 0; w.touch(e.id); w.homeRev++; return null; }
/* 工人挖到剩最後一塊石板，要自己砸開 */
export function smash(w, e, f) { const h = f.home; if (!h?.dig) return 'nothing'; if (w.now < h.dig.end) return 'digwait'; if (!atSlab(w, e)) return 'far'; if (e.casting || e.fish) return 'busy'; if (!e.ground) return 'air'; const G = geo(w), s = slabAt(G), [x, n] = G.world(s[0] + .8, s[1]); if (e.mount) w.ride(e, false); e.yaw = atan2(-(x - e.x), e.z + n); e.act = null; e.casting = { id: 'dig', t: 0, max: 1.1 }; return null; }
export function smashed(w, e) { const f = w.folk.get(e.id), h = f.home; if (!h.dig || w.now < h.dig.end) return 'nothing'; if (!atSlab(w, e)) return 'far'; h.hit++; w.touch(e.id); const G = geo(w), s = slabAt(G), [x, n] = G.world(s[0], s[1]), done = h.hit >= w.econ.home.hits; w.tell('*', { k: 'fx', id: done ? 'slab' : 'chip', x, n, y: s[2] + 1 }); if (!done) { e.casting = { id: 'dig', t: 0, max: 1.1 }; return null; } h.dug++; h.hit = 0; h.dig = null; shape(w); trim(w, e.id, f, h.dug); w.homeRev++; w.tell(e.id, { k: 'dug', lv: h.dug }); sprout(w); return null; }
/* 挖開一層附一套內飾：裝備、旗幟、書與藥水。擺不下的就不給；給了就是玩家的，可以搬、收、換色 */
export function trim(w, id, f, k) { const D = w.econ.home, h = f.home; for (const [m, u, v, yaw, y = 0, col = 0] of D.trim[k] || []) { const q = tidy({ id: m, k, u, v, yaw: yaw * RAD, h: y, col }); if (D.items[m].at === 'wall') { const s = snapWall(geo(w), k, D.items[m].d, u, v, .6); if (!s) continue; Object.assign(q, tidy({ ...q, u: s.u, v: s.v, yaw: s.yaw })); } if (h.set.length >= D.max || fits(w, f, q)) continue; w.mint(id, 'm_' + m, 1, 'trim'); h.own[m]--; if (!h.own[m]) delete h.own[m]; h.set.push(q); } }
/* ── 升降板 ── 有人站上去就一層一層走，也能拉桿指定；有人在別層門口等就去接。停好才開柵門，門口有人就不走 */
const lane = p => abs(p.u) < CORE.gate + .1 && abs(p.v - CORE.v + CORE.lift) < .55;
export function tickLift(w, dt) {
  const G = geo(w), L = w.lift, D = w.econ.home?.lift; if (!G || !D) return; L.py = L.y; if (!G.dug) return; const on = [], door = [], calls = [];
  for (const e of w.ents.values()) { const n = -e.z; if (abs(e.x - G.x) > 14 || abs(n - G.n) > 14) continue; const [u, v] = G.local(e.x, n); if (!G.core(u, v)) continue; const p = { u, v, e }; if (G.well(u, v) && e.y > L.y - .3 && e.y < L.y + 2.5) on.push(p); if (L.v === 0 && L.at !== null && abs(e.y - G.F[L.at].y) < 1 && lane(p)) door.push(p); else if (e.ground && !G.well(u, v) && abs(u) < CORE.gate + .3 && v < CORE.v - CORE.in && hypot(e.vx, e.vz) < .4) { const k = G.level(e.y); if (k !== L.at && abs(e.y - G.F[k].y) < .3) calls.push(k); } }
  if (L.to === null) {
    L.t += dt; if (L.t < D.dwell * .4) return; let to = null; if (L.ask !== null && L.ask !== L.at) to = L.ask; else if (on.length) { if (L.auto && L.t >= (L.hold || D.dwell)) { if (L.at + L.dir > G.dug || L.at + L.dir < 0) L.dir *= -1; to = L.at + L.dir; } } else if (calls.length) to = calls.reduce((a, b) => abs(b - L.at) < abs(a - L.at) ? b : a);
    if (to === null) return;
    /* 門口站著人：輕輕往最近的一邊推開再走 */
    if (door.length) { for (const p of door) { const s = p.v - CORE.v + CORE.lift > 0 ? 1 : -1, d = s * dt * 1.6, [x, n] = G.world(p.u * (1 - dt), p.v + d); if (w.terrain.free(x, -n, p.e.rad, p.e.y)) { p.e.x = x; p.e.z = -n; } } return; }
    L.asked = to === L.ask; if (L.asked) L.ask = null; L.to = to; L.at = null; L.dir = G.F[to].y < L.y ? 1 : -1;
  }
  /* 加速、等速、減速，剛好停在樓面 */
  const goal = G.F[L.to].y, d = goal - L.y, s = d < 0 ? -1 : 1, v = min(D.v, abs(L.v) + D.a * dt, sqrt(2 * D.a * abs(d)) + .04), st = v * dt; if (abs(d) <= max(st, .004)) { L.y = goal; L.v = 0; L.at = L.to; L.to = null; L.t = 0; L.hold = L.asked ? D.hold : 0; w.tell('*', { k: 'fx', id: 'liftstop', at: L.at }); } else { L.v = s * v; L.y += s * st; }
  const dy = L.y - L.py; for (const { e } of on) if (e.ground) e.y += dy;
}
export function go(w, e, f, o) { const G = geo(w); if (!G || o.f > G.dug) return 'nofloor'; if (!atLift(w, e)) return 'far'; if (w.lift.at === o.f) return 'same'; w.lift.ask = o.f; if (w.lift.to === null) w.lift.t = max(w.lift.t, 2); return null; }
export function auto(w, e, f, o) { if (!atLift(w, e)) return 'far'; w.lift.auto = o.on; return null; }
/* ── 家具 ── */
export const priced = d => ({ coin: d.coin, supply: d.supply });
export function buy(w, e, f, o) { const d = w.econ.home.items[o.id]; if (f.home.lv < (d.lv || 1)) return 'homelv'; const no = pay(w, e.id, priced(d), 'furnish'); if (no) return no; w.mint(e.id, 'm_' + o.id, 1, 'furnish'); return null; }
/* 兩塊轉過的長方形有沒有疊到；圓形看成點 */
function clash(a, b, m = .02) { if (b.r) return rect(a, b.u, b.v) < b.r - m; const ax = [[a.c, a.s], [-a.s, a.c], [b.c, b.s], [-b.s, b.c]], du = b.u - a.u, dv = b.v - a.v; for (const [x, y] of ax) { const ra = abs(a.c * x + a.s * y) * a.w / 2 + abs(-a.s * x + a.c * y) * a.d / 2, rb = abs(b.c * x + b.s * y) * b.w / 2 + abs(-b.s * x + b.c * y) * b.d / 2; if (abs(du * x + dv * y) > ra + rb - m) return false; } return true; }
const span = q => [abs(q.c) * q.w / 2 + abs(q.s) * q.d / 2, abs(q.s) * q.w / 2 + abs(q.c) * q.d / 2], R0 = (u, v, w, d) => ({ u, v, w, d, c: 1, s: 0 });
const LANES = k => [R0(0, BACK - .7, 3.0, 1.4), ...(k ? [] : [R0(0, -3.3, 2.4, 1.4)])], WINDOWS = [R0(-3.2, -4, 1.5, .4), R0(3.2, -4, 1.5, .4), R0(-5, -2.5, .4, 1.5), R0(-5, 2.5, .4, 1.5), R0(5, -2, .4, 1.5), R0(5, 1.4, .4, 1.5)];
/* 貼牆：離最近的牆一公尺半內就吸過去，臉朝房間 */
export function snapWall(G, k, d, u, v, R = 1.5) { const F = G.F[k], l = [[u - F.u0, F.u0 + d / 2, null, PI / 2], [F.u1 - u, F.u1 - d / 2, null, -PI / 2], [v - F.v0, null, F.v0 + d / 2, PI], [F.v1 - v, null, F.v1 - d / 2, 0]].sort((a, b) => a[0] - b[0])[0]; return l[0] > R + d / 2 ? null : { u: l[1] ?? u, v: l[2] ?? v, yaw: l[3] }; }
/* 桌面：這個點下面最高的檯面 */
export function table(D, set, k, u, v, skip) { let b = null; set.forEach((q, i) => { const d = D.items[q.id]; if (i !== skip && q.k === k && d.top && rect({ ...box(D, q), w: d.w - .1, d: d.d - .1 }, u, v) === 0) b = { i, h: d.top }; }); return b; }
export const kids = (D, set, i) => { const q = set[i], d = D.items[q.id]; return d.top ? set.flatMap((o, j) => j !== i && o.k === q.k && D.items[o.id].at === 'table' && abs(o.h - d.top) < .02 && rect(box(D, q), o.u, o.v) === 0 ? [j] : []) : []; };
/* 能不能放：回傳原因代碼。q：{ id, k, u, v, yaw, h }；skip 是正在搬的那幾件 */
export function fits(w, f, q, skip = [], who = null) {
  const D = w.econ.home, d = D.items[q.id], G = geo(w), F = G.F[q.k], set = f.home.set, b = { ...box(D, q) }, [su, sv] = span(b); if (q.k > f.home.dug) return 'nofloor';
  if (b.u - su < F.u0 - .03 || b.u + su > F.u1 + .03 || b.v - sv < F.v0 - .03 || b.v + sv > F.v1 + .03) return 'inwall'; const lo = q.h, hi = q.h + d.h, others = set.filter((o, i) => !skip.includes(i) && o.k === q.k), over = (o, m = .02) => { const t = D.items[o.id]; return lo < o.h + t.h - m && hi > o.h + m; };
  if (d.at === 'floor' && q.h) return 'afloat';
  if (d.at === 'wall') { const s = snapWall(G, q.k, d.d, q.u, q.v, .02); if (!s || abs(sin((s.yaw - q.yaw) / 2)) > .02) return 'nowall'; if (hi > F.h || lo < .2) return 'afloat'; if (abs(q.u) < CORE.door + d.w / 2 && q.v > 3 && lo < CORE.head + .2 || !q.k && abs(q.u) < 1.2 + d.w / 2 && q.v < -3 && lo < 2.7) return 'indoor'; if (!q.k && hi > 1 && lo < 2.4 && WINDOWS.some(o => clash(b, o))) return 'window'; }
  if (d.at === 'table') { const t = table(D, set.map((o, i) => skip.includes(i) ? { ...o, k: -1 } : o), q.k, q.u, q.v); if (!t || abs(t.h - q.h) > .02) return 'afloat'; }
  if (d.at === 'ceil' && abs(q.h - min(F.h, TOP)) > .02) return 'afloat';
  if (d.at === 'ceil') { if (others.some(o => D.items[o.id].at === 'ceil' && clash(b, box(D, o)))) return 'taken2'; return null; }
  if (d.at !== 'table') for (const o of F.fix) if (lo < (o.hi ?? 9) && clash(b, { c: 1, s: 0, ...o })) return 'fixed';
  for (const o of others) { const t = D.items[o.id]; if (t.at === 'ceil') continue; if (d.flat && t.flat) { if (o.id === q.id && hypot(o.u - q.u, o.v - q.v) < .1) return 'taken2'; continue; } if (d.flat || t.flat || !over(o)) continue; if (clash(b, box(D, o))) return 'taken2'; }
  if (d.at === 'floor' && !d.flat) { for (const o of LANES(q.k)) if (clash(b, o)) return 'lane'; for (const e of w.ents.values()) { const p = where(w, e); if (p && p.k === q.k && abs(e.y - F.y) < 1.5 && rect(b, p.u, p.v) < e.rad + .02) return e === who ? 'self' : 'spot'; } if (sealed(w, q, others.map(o => box(D, o)).filter((_, i) => solid(D, others[i])), b, who)) return 'lane'; } return null;
}
const solid = (D, q) => { const d = D.items[q.id]; return d.at === 'floor' && !d.flat; };
/* 放下去會不會把路堵死：從井口灌水，門口與人站的地方要淹得到 */
function sealed(w, q, l, b, who) {
  const G = geo(w), F = G.F[q.k], S = .4, W = round(F.w / S), H = round(F.d / S), g = new Uint8Array(W * H), R = .36, mark = o => { const [a, c] = o.r ? [o.r, o.r] : span(o), i0 = max(0, floor((o.u - a - R - F.u0) / S)), i1 = min(W - 1, floor((o.u + a + R - F.u0) / S)), j0 = max(0, floor((o.v - c - R - F.v0) / S)), j1 = min(H - 1, floor((o.v + c + R - F.v0) / S)); for (let i = i0; i <= i1; i++) for (let j = j0; j <= j1; j++) if (far(o, F.u0 + (i + .5) * S, F.v0 + (j + .5) * S) < R) g[j * W + i] = 1; };
  for (const o of F.fix) mark({ c: 1, s: 0, ...o }); for (const o of l) mark(o); mark(b); const at = (u, v) => min(H - 1, max(0, floor((v - F.v0) / S))) * W + min(W - 1, max(0, floor((u - F.u0) / S))), Q = [at(0, BACK - .5)]; g[Q[0]] = 2;
  while (Q.length) { const c = Q.pop(), i = c % W; for (const n of [i ? c - 1 : -1, i < W - 1 ? c + 1 : -1, c - W, c + W]) if (n >= 0 && n < g.length && !g[n]) { g[n] = 2; Q.push(n); } }
  if (!q.k && g[at(0, F.v0 + .5)] !== 2) return true; if (who) { const p = where(w, who); if (p && p.k === q.k && p.v < BACK - .2 && g[at(p.u, p.v)] === 0) return true; } return false;
}
const tidy = q => ({ id: q.id, k: q.k, u: r2(q.u), v: r2(q.v), yaw: r3(atan2(sin(q.yaw), cos(q.yaw))), h: r2(q.h), col: q.col || 0 });
const reach = (w, e, q) => { const p = where(w, e); return p && p.k === q.k && hypot(p.u - q.u, p.v - q.v) < 14; };
/* 搬桌子時，桌上的東西跟著走 */
export function put(w, e, f, o) {
  const D = w.econ.home, h = f.home, old = o.i === undefined ? null : h.set[o.i]; if (o.i !== undefined && !old) return 'bad'; const id = old ? old.id : o.id; if (!id) return 'bad'; if (!old && !h.own[id]) return 'nodecor'; if (!old && h.set.length >= D.max) return 'many'; if (o.k > h.dug) return 'nofloor';
  const q = tidy({ id, k: o.k, u: o.u, v: o.v, yaw: o.yaw, h: o.h, col: old ? old.col : o.col ?? 0 }); if (!old && q.col && !palette(D, f).includes(q.col)) return 'nocol'; if (!reach(w, e, q)) return 'far'; const kin = old ? kids(D, h.set, o.i) : [], no = fits(w, f, q, old ? [o.i, ...kin] : [], e); if (no) return no;
  if (old) { const a = q.yaw - old.yaw, c = cos(a), s = sin(a); for (const j of kin) { const t = h.set[j], x = t.u - old.u, y = t.v - old.v; h.set[j] = tidy({ ...t, k: q.k, u: q.u + x * c - y * s, v: q.v + x * s + y * c, yaw: t.yaw + a }); } h.set[o.i] = q; } else { if (!--h.own[id]) delete h.own[id]; h.set.push(q); }
  shape(w); w.touch(e.id); return null;
}
const drop = (h, l) => { for (const i of [...l].sort((a, b) => b - a)) { const [q] = h.set.splice(i, 1); h.own[q.id] = (h.own[q.id] || 0) + 1; } };
export function take(w, e, f, o) { const h = f.home, q = h.set[o.i]; if (!q) return 'bad'; if (!reach(w, e, q)) return 'far'; drop(h, [o.i, ...kids(w.econ.home, h.set, o.i)]); shape(w); w.touch(e.id); return null; }
export function paint(w, e, f, o) { const q = f.home.set[o.i]; if (!q) return 'bad'; if (!palette(w.econ.home, f).includes(o.col)) return 'nocol'; q.col = o.col; shape(w); w.touch(e.id); return null; }
/* 整套擺法：記下一層的樣子，之後一鍵擺回；手上沒有的、擺不下的就跳過 */
export function save(w, e, f, o) { const p = where(w, e), h = f.home; if (!p) return 'nothome'; const l = h.set.filter(q => q.k === p.k); if (!l.length) return 'nothing'; h.looks[o.i] = { k: p.k, set: l.map(q => ({ ...q })) }; w.touch(e.id); return null; }
export function load(w, e, f, o) {
  const D = w.econ.home, p = where(w, e), h = f.home, L = h.looks[o.i]; if (!p) return 'nothome'; if (!L) return 'empty'; if (p.k !== L.k) return 'otherfloor'; drop(h, h.set.flatMap((q, i) => q.k === L.k ? [i] : [])); let ok = 0, miss = 0; const at = { floor: 0, wall: 1, ceil: 1, table: 2 };
  for (const q of [...L.set].sort((a, b) => at[D.items[a.id].at] - at[D.items[b.id].at])) { if (!h.own[q.id] || h.set.length >= D.max || fits(w, f, q, [], e)) { miss++; continue; } if (!--h.own[q.id]) delete h.own[q.id]; h.set.push({ ...q }); ok++; } shape(w); w.touch(e.id); w.tell(e.id, { k: 'look', ok, miss }); return null;
}
/* ── 舒適度 ── 光源三十分、種類四十分、同一套二十分、有用途的十分。只換外觀與稱號，不加戰力 */
export function cosy(D, h, k) { const l = h.set.filter(q => q.k === k), ids = new Set(l.map(q => q.id)), sets = {}; let light = k ? 0 : 1, use = new Set(k ? [] : ['fire']); for (const q of l) light += D.items[q.id].light || 0; for (const id of ids) { const d = D.items[id]; sets[d.set] = (sets[d.set] || 0) + 1; if (d.use) use.add(d.use); } const match = Object.entries(sets).sort((a, b) => b[1] - a[1])[0]; const p = { light: min(30, light * 4), kinds: min(40, ids.size * 2), match: min(20, match ? match[1] * 2 : 0), use: min(10, use.size * 2.5), set: match?.[0] || null }; return { ...p, sum: floor(p.light + p.kinds + p.match + p.use) }; }
export const best = (D, h) => { let b = 0; for (let k = 0; k <= h.dug; k++) b = max(b, cosy(D, h, k).sum); return b; };
export const palette = (D, f) => { const b = best(D, f.home); return D.colat.flatMap((v, i) => b >= v ? [i] : []); };
export const TITLES = { keeper: (D, h) => best(D, h) >= 50, host: (D, h) => best(D, h) >= 70, glow: (D, h) => best(D, h) >= 90, delver: (D, h) => h.dug >= 3, deeplord: (D, h) => h.dug >= 6, curator: (D, h) => new Set(h.set.map(q => q.id)).size >= 30 };
export const titles = (D, h) => Object.keys(TITLES).filter(k => TITLES[k](D, h));
export function title(w, e, f, o) { if (o.id !== null && !titles(w.econ.home, f.home).includes(o.id)) return 'notitle'; f.home.title = o.id; w.touch(e.id); return null; }
/* ── 用途 ── 床：熟練度漲得快；火：採集快；書架放銘文；箱子放東西 */
const buff = (w, e, k) => { e.buffs[k] = w.econ.buffs[k]; w.tell(e.id, { k: 'buff', id: k }); return null; };
export function use(w, e, f, o) { if (e.casting || e.fish) return 'busy'; if (!using(w, e, f, o.k)) return 'far'; return buff(w, e, o.k === 'bed' ? 'rest' : 'warm'); }
export function stow(w, e, f, o) {
  const D = w.econ.home, I = w.econ.items, h = f.home, box = h[o.box]; if (!using(w, e, f, o.box)) return 'far'; const [a, b] = o.out ? [box, f.bag] : [f.bag, box], q = a[o.slot]; if (!q) return 'empty'; const n = o.n ?? q.n; if (n > q.n) return 'count'; if (!o.out && o.box === 'shelf' && !D.onshelf.includes(q.id)) return 'notpaper'; if (!add(b, I, q.id, n)) return o.out ? 'full' : 'boxfull'; q.n -= n; if (!q.n) a[o.slot] = null; w.touch(e.id); return null;
}
export const stock = (f, k) => f.home ? count(f.home.store, k) : 0;
/* ── 溫室 ── 挖到第四層才長 */
export function sprout(w) { const h = w.folk.get('player')?.home; if (!h) return; for (const [id, s] of w.layout.spots) if (s.on === 'grow' && h.dug >= 4 && !w.nodes[id] && !w.sched.some(q => q.k === 'node' && q.a === 'grow')) w.grow(id, s); w.wild++; }
/* ── 會變的形狀 ── 挖到哪、家具擋哪。世界與畫面各自照同一份狀態排 */
export function solids(T, D, h) { const G = T.home; if (!G || !D || !h) return; G.dug = h.dug; G.fur = G.F.map(() => []); h.set.forEach((q, i) => { if (solid(D, q)) G.fur[q.k].push({ ...box(D, q), i }); }); }
export function shape(w) { const h = w.folk.get('player')?.home; if (h) solids(w.terrain, w.econ.home, h); }
/* ── 存檔檢查 ── */
export function sane(E, h) {
  const D = E.home, nat = v => Number.isSafeInteger(v) && v >= 0, num = Number.isFinite, has = k => Object.hasOwn(D.items, k), piece = q => q && has(q.id) && nat(q.k) && q.k <= 6 && [q.u, q.v, q.yaw, q.h].every(num) && nat(q.col) && q.col < D.cols, box = (l, n) => Array.isArray(l) && l.length === n && l.every(q => q === null || q && Object.hasOwn(E.items, q.id) && nat(q.n) && q.n && q.n <= E.items[q.id].stack);
  return !!h && nat(h.lv) && h.lv >= 1 && h.lv <= 5 && nat(h.dug) && h.dug <= 6 && nat(h.hit) && (h.dug === 0 || D.dig[h.dug].lv <= h.lv) && (!h.dig || num(h.dig.at) && num(h.dig.end) && h.dug < 6) && h.own && Object.entries(h.own).every(([k, n]) => has(k) && nat(n) && n) && Array.isArray(h.set) && h.set.every(q => piece(q) && q.k <= h.dug) && box(h.store, D.store) && box(h.shelf, D.shelf) && Array.isArray(h.looks) && h.looks.length === D.looks && h.looks.every(l => l === null || nat(l.k) && Array.isArray(l.set) && l.set.length <= D.max && l.set.every(piece)) && (h.title === null || Object.hasOwn(TITLES, h.title));
}
export const saneLift = l => !!l && [l.y, l.v, l.t].every(Number.isFinite) && [l.at, l.to].every(v => v === null || Number.isInteger(v) && v >= 0 && v <= 6) && (l.at === null) !== (l.to === null);
