/* 專業：採集點、採礦採藥、釣魚、製作、工單、道具效果、天氣。全部從 ops.js 的指令進來，讀條共用 world.act 那一套。
   採集點的位置在 layout.spots（固定），這裡只記「哪個點現在長什麼、還剩幾下」。 */
import { hook } from './errand.js';
import { add, take, count } from './bag.js';
import * as H from './hold.js';
import * as M from './home.js';
const { hypot, floor, atan2, sin, cos, min, max, abs } = Math;
export const PROS = ['mine', 'herb', 'fish', 'eng', 'alch', 'ench', 'scribe'];
export const skills = () => Object.fromEntries(PROS.map(p => [p, 1]));
const roll = (w, k) => w.dice.roll(k), int = (w, k, [a, b]) => a + floor(roll(w, k) * (b - a + 1));
/* 按權重抽一個。list：[鍵, 權重] */
function pick(w, k, list) { let s = 0; for (const [, v] of list) s += v; let r = roll(w, k) * s; for (const [id, v] of list) if ((r -= v) < 0) return id; return list[list.length - 1][0]; }
const kinds = (w, on) => Object.entries(w.econ.nodes).filter(([, d]) => d.on === on).map(([k, d]) => [k, d.w[w.sky]]);
/* ── 天氣與採集點 ── */
/* 換日：天氣重抽，礦脈與藥草全部重長。礦點六成五有礦，藥草八成有草 */
export function dawn(w) {
  if (!w.econ.nodes) return; w.sky = pick(w, 'sky', Object.entries(w.econ.sky)); w.nodes = {}; w.sched = w.sched.filter(q => q.k !== 'node');
  for (const [id, s] of w.layout.spots) if (!s.deep && roll(w, 'node') < (s.on === 'vein' ? .65 : .8)) sprout(w, id, s); M.sprout(w); w.wild++;
}
export function sprout(w, id, s) { const k = pick(w, 'node', kinds(w, s.on === 'grow' ? 'herb' : s.on)); w.nodes[id] = { k, n: w.econ.nodes[k].hits }; }
const siteOf = (w, on) => ({ vein: 'mine', herb: 'herb' })[on], siteLv = (w, k) => w.town?.sites[k] || 1;
/* 採光的過 20–40 分鐘，在另一個空的點長出來 */
export function regrow(w, on) { const l = [...w.layout.spots].filter(([id, s]) => s.on === on && !w.nodes[id]); if (!l.length) return; const [id, s] = l[floor(roll(w, 'node') * l.length)]; sprout(w, id, s); w.wild++; }
function drain(w, id, n = 1) { const q = w.nodes[id]; if (!q) return; q.n -= n; w.wild++; if (q.n <= 0) { delete w.nodes[id]; const [a, b] = w.econ.back; w.at(w.now + floor((a + roll(w, 'node') * (b - a)) * 1000 * (w.econ.hold ? w.econ.hold.sites.back[siteLv(w, siteOf(w, w.layout.spots.get(id).on))] : 1)), 'node', w.layout.spots.get(id).on); } }
/* ── 技能 ── 需求剛好的漲得快，太簡單的漸漸不漲 */
export function learn(w, e, pro, need) { if (!pro) return; const f = w.folk.get(e.id), s = f.skill[pro]; if (s >= w.econ.cap) return; const d = s - need, p = (d < 10 ? 1 : d < 25 ? .6 : d < 45 ? .3 : .12) * (e.buffs.rest ? 1.6 : 1); if (roll(w, 'skill') < p) { f.skill[pro]++; w.touch(e.id); w.tell(e.id, { k: 'skill', pro, n: s + 1 }); } }
const near = (e, x, n) => hypot(e.x - x, e.z + n), turn = (e, x, n) => { e.yaw = atan2(-(x - e.x), e.z + n); };
/* 溫室的苗床在地底：頭頂上的人採不到，地底的人也採不到地面的 */
const level = (w, e, s) => s.deep ? abs(e.y - s.h) < 2 : !w.terrain.home?.under(e.x, -e.z, e.y);
/* 站在哪種工作台旁 */
export function station(w, e, st) { const hs = M.station(w, e, w.folk.get(e.id), st); if (hs) return hs; if (w.terrain.home?.under(e.x, -e.z, e.y)) return null; for (const s of w.layout.stations || []) if (s.st === st && near(e, s.x, s.n) < w.econ.reach.station) return s; const H_ = w.econ.hold, f = w.folk.get(e.id), b = H_ && Object.keys(H_.builds).find(k => H_.builds[k].st === st); return b ? H.atDoor(w, e, f, b) : null; }
/* 一手交料一手交貨：先在複本上做，放得下才算數 */
function swap(w, e, ins, outs, why, box) { const f = w.folk.get(e.id), b = f.bag.map(q => q && { ...q }), c = box && box.map(q => q && { ...q }); for (const k in ins) { const n = c ? min(ins[k], count(b, k)) : ins[k]; if (!take(b, k, n) || n < ins[k] && !take(c, k, ins[k] - n)) return 'mats'; } for (const k in outs) if (outs[k] && !add(b, w.econ.items, k, outs[k])) return 'full'; f.bag.splice(0, b.length, ...b); if (c) box.splice(0, c.length, ...c); for (const k in ins) w.note('gone', why, k, ins[k]); for (const k in outs) if (outs[k]) { w.note('made', why, k, outs[k]); w.tell(e.id, { k: 'loot', id: k, n: outs[k] }); } w.touch(e.id); return null; }
const quick = (e, t) => t / (e.buffs.oil ? 1.3 : 1) / (e.buffs.warm ? 1.1 : 1);
/* 在自家工坊做東西，材料先拿背包的，不夠再從地窖的儲物箱拿 */
const own = (w, e, s, k) => count(w.folk.get(e.id).bag, k) + (s.home ? M.stock(w.folk.get(e.id), k) : 0);
const begin = (w, e, c) => { if (e.mount) w.ride(e, false); e.casting = { t: 0, ...c }; e.act = null; return null; };
const busy = e => e.casting ? 'busy' : e.fish ? 'busy' : !e.ground ? 'air' : null;
/* ── 採集 ── */
export function gather(w, e, o) {
  const s = w.layout.spots.get(o.node), q = s && w.nodes[o.node]; if (!s) return 'bad'; if (!q) return 'gone'; if (near(e, s.x, s.n) > w.econ.reach.node || !level(w, e, s)) return 'far'; const no = busy(e); if (no) return no; const d = w.econ.nodes[q.k]; if (w.folk.get(e.id).skill[d.pro] < d.skill) return 'skill'; if (d.build && !H.level(w.folk.get(e.id), d.build)) return 'nomill'; turn(e, s.x, s.n); return begin(w, e, { id: 'gather', max: quick(e, d.t), node: o.node, pro: d.pro });
}
function reap(w, e, c) {
  const q = w.nodes[c.node], z = w.layout.spots.get(c.node); if (!q) return 'gone'; if (near(e, z.x, z.n) > w.econ.reach.node + .5) return 'far'; const d = w.econ.nodes[q.k], got = { [d.item]: int(w, 'loot', d.n) }; for (const [k, p] of d.extra) if (roll(w, 'loot') < p) got[k] = (got[k] || 0) + 1; if (e.buffs.ench_pick && roll(w, 'loot') < .35) got[d.item]++; { const s = siteOf(w, z.on), m = s && w.econ.hold ? w.econ.hold.sites.more[siteLv(w, s)] : 0; if (m && roll(w, 'loot') < m) got[d.item]++; }
  const no = swap(w, e, {}, got, 'gather'); if (no) return no; for (const k in got) hook(w, e, 'get', k, got[k]); learn(w, e, d.pro, d.skill); drain(w, c.node); if (w.nodes[c.node]) begin(w, e, { id: 'gather', max: quick(e, d.t), node: c.node, pro: d.pro }); return null;
}
/* ── 製作 ── */
export function craft(w, e, o) {
  const r = w.econ.recipes[o.id], f = w.folk.get(e.id), no = busy(e); if (no) return no; if (r.only) return 'only'; if (f.skill[r.pro] < r.skill) return 'skill'; const s = station(w, e, r.st); if (!s) return 'station'; for (const k in r.in) if (own(w, e, s, k) < r.in[k]) return 'mats'; turn(e, s.x, s.n); return begin(w, e, { id: 'craft', max: r.t * (s.fast || 1), r: o.id, left: o.n ?? 1, pro: r.pro });
}
function make(w, e, c) { const r = w.econ.recipes[c.r], f = w.folk.get(e.id), s = station(w, e, r.st); if (!s) return 'station'; const no = swap(w, e, r.in, { [c.r]: r.out }, 'craft', s.home ? f.home.store : null); if (no) return no; hook(w, e, 'craft', c.r, r.out); learn(w, e, r.pro, r.skill); if (c.left > 1 && Object.keys(r.in).every(k => own(w, e, s, k) >= r.in[k])) begin(w, e, { id: 'craft', max: r.t * (s.fast || 1), r: c.r, left: c.left - 1, pro: r.pro }); return null; }
/* 讀條走完；回傳原因代碼代表沒做成 */
export const DONE = { gather: reap, craft: make, dig: M.smashed };
/* 存檔裡的讀條是不是認得 */
export const sane = (w, c) => Number.isFinite(c.t) && Number.isFinite(c.max) && (c.id === 'gather' ? w.layout.spots.has(c.node) && (PROS.includes(c.pro) || c.pro === null) : c.id === 'craft' ? Object.hasOwn(w.econ.recipes || {}, c.r) && Number.isInteger(c.left) : c.id === 'dig');
/* ── 工單 ── 一個工作台一條隊伍，照順序做。做到第幾份用時間算，離線一樣前進；每兩份多送一份 */
export const done = (j, now) => max(0, min(j.n, floor((now - j.t0) / (j.t * 1000))));
export const yields = (E, j, k) => floor(k * (E.recipes[j.id].out + (j.x || 0)) * (j.b || E.orders.bonus));
export const ready = (E, l, now) => (l || []).reduce((s, j) => s + yields(E, j, done(j, now)) - j.got, 0);
export const ends = j => j.t0 + j.n * j.t * 1000;
export function place(w, e, o) {
  const E = w.econ, r = E.recipes[o.id], f = w.folk.get(e.id), l = f.jobs[r.st] ||= [], n = o.n ?? 1; if (!station(w, e, r.st)) return 'station'; const at = station(w, e, r.st); for (const k in r.in) if (own(w, e, at, k) < r.in[k] * n) return 'mats'; const S = H.shopOf(w.econ.hold, f, r.st), t = r.order.t * S.fast, fee = r.order.fee * n; if (f.coin < fee) return 'coin'; const t0 = l.length ? max(w.now, ends(l[l.length - 1])) : w.now; if (l.length >= E.orders.list + S.list || t0 + n * t * 1000 > w.now + E.orders.hours * 36e5) return 'queue';
  for (const k in r.in) { const q = r.in[k] * n, a = min(q, count(f.bag, k)); if (a) w.burn(e.id, k, a, 'order'); if (q > a) { take(f.home.store, k, q - a); w.note('gone', 'order', k, q - a); } } w.burn(e.id, 'coin', fee, 'order'); l.push({ id: o.id, n, t, t0, got: 0, ...(S.bonus ? { b: S.bonus } : {}), ...(S.out ? { x: S.out } : {}) }); return null;
}
export function collect(w, e, o) {
  const f = w.folk.get(e.id), l = f.jobs[o.st] || []; if (!station(w, e, o.st) && H.level(f, 'store') < 2) return 'station'; if (!ready(w.econ, l, w.now)) return 'nothing'; let any = 0;
  for (const j of l) { let n = yields(w.econ, j, done(j, w.now)) - j.got, k = 0; while (n && w.mint(e.id, j.id, 1, 'order')) { n--; k++; } if (k) { j.got += k; any += k; hook(w, e, 'craft', j.id, k); w.tell(e.id, { k: 'loot', id: j.id, n: k }); } if (n) break; } f.jobs[o.st] = l.filter(j => j.got < yields(w.econ, j, j.n)); w.touch(e.id); return any ? null : 'full';
}
/* ── 釣魚 ── 等咬鉤 → 及時提竿 → 拉扯：張力留在中段魚才會靠近，拉滿斷線，放太鬆魚跑掉 */
export const BAND = [.35, .8];
export function wet(w, x, n) { const L = w.map.lake; return hypot((x - L.x) / L.rx, (n - L.n) / L.rn) < .97 && w.terrain.height(x, -n) < L.level - .45; }
/* 正前方找得到水就把浮標丟過去；沒有就往左右各找一點 */
export function water(w, e) { const L = w.map.lake, P = w.layout.pool; if (P && abs(e.y - P.y) < 1.5 && w.terrain.home.dug >= 4) { for (const a of [0, .3, -.3, .6, -.6, .9, -.9]) for (const d of [5, 4, 3]) { const y = e.yaw + a, x = e.x - sin(y) * d, n = -e.z + cos(y) * d; if (hypot(x - P.x, n - P.n) < P.r - .6) return [x, n, P.y]; } return null; } if (hypot(e.x - L.x, -e.z - L.n) > L.rx + 14) return null; for (const a of [0, .3, -.3, .6, -.6, .9, -.9]) for (const d of [6.5, 5.2, 4.2]) { const y = e.yaw + a, x = e.x - sin(y) * d, n = -e.z + cos(y) * d; if (wet(w, x, n) && wet(w, x + .5, n) && wet(w, x - .5, n)) return [x, n]; } return null; }
export function cast(w, e) {
  const no = busy(e); if (no) return no; const p = water(w, e); if (!p) return 'water'; if (e.mount) w.ride(e, false); turn(e, p[0], p[1]); const s = w.folk.get(e.id).skill.fish; e.act = null; e.fish = { x: p[0], n: p[1], ...(p[2] === undefined ? {} : { y: p[2] }), ph: 'wait', t: 0, at: (3.5 + roll(w, 'fish') * 7) * [1, 1, .85, .7][siteLv(w, 'fish')], k: pick(w, 'fish', Object.entries(w.econ.fish).filter(([, d]) => d.skill <= s).map(([k, d]) => [k, d.w[w.sky] * (d.skill > 30 ? [1, 1, 1.3, 1.7][siteLv(w, 'fish')] : 1)])), ten: .5, got: .3, tug: 0, next: 0 }; return null;
}
export function reel(w, e, dt) {
  const f = e.fish, d = w.econ.fish[f.k], pull = e.cmd.pull, end = why => { e.fish = null; if (why) e.err = { why, tick: w.tick }; }; if (hypot(e.cmd.mx, e.cmd.mz) > .05 || !e.ground || e.mount) return end(null); f.t += dt;
  if (f.ph === 'wait') { if (f.t >= f.at) { f.ph = 'bite'; f.t = 0; } return; }
  if (f.ph === 'bite') { if (pull) { f.ph = 'reel'; f.t = 0; } else if (f.t > 1.8) end('slip'); return; }
  if ((f.next -= dt) <= 0) { f.next = .45 + roll(w, 'fish') * .8; f.tug = (roll(w, 'fish') * 2 - 1) * d.str; } f.ten = max(0, f.ten + ((pull ? .85 : -.72) + f.tug) * dt); f.got += (f.ten >= BAND[0] && f.ten <= BAND[1] ? .24 : f.ten < .08 ? -.22 : -.07) * dt;
  if (f.ten >= 1) return end('snap'); if (f.got <= 0) return end('slip'); if (f.got < 1) return; const no = swap(w, e, {}, { [f.k]: 1 }, 'fish'); end(no); if (!no) { learn(w, e, 'fish', d.skill); w.tell(e.id, { k: 'fx', id: 'splash', x: f.x, n: f.n }); }
}
/* ── 道具 ── 回傳原因代碼，null 代表用掉一個 */
const buff = id => (w, e) => { e.buffs[id] = w.econ.buffs[id]; return null; };
export const USE = {
  shingle: (w, e) => { w.mint(e.id, 'd_shingle', 1, 'sign'); return null; },
  swift: buff('swift'), stew: buff('stew'), oil: buff('oil'), ench_pick: buff('ench_pick'), ench_hoof: buff('ench_hoof'), ench_flame: buff('ench_flame'), seekmap: buff('seekmap'),
  dye_red: (w, e) => { if (e.dye === 'red') return 'same'; e.dye = 'red'; return null; }, dye_green: (w, e) => { if (e.dye === 'green') return 'same'; e.dye = 'green'; return null; }, dye_blue: (w, e) => { if (!e.dye) return 'same'; e.dye = null; return null; },
  glyph_charge: (w, e) => { if (e.glyph === 'charge') return 'same'; e.glyph = 'charge'; return null; }, glyph_recall: (w, e) => { if (e.glyph === 'recall') return 'same'; e.glyph = 'recall'; return null; },
  rocket: (w, e) => { w.tell('*', { k: 'fx', id: 'rocket', x: e.x, n: -e.z, y: e.y, s: floor(roll(w, 'fx') * 1e6) }); return null; },
  glider: (w, e) => { if (e.ground) return 'jump'; if (e.glide) return 'busy'; if (e.mount) return 'busy'; e.glide = true; return null; },
  /* 炸藥：身邊最近的礦脈一次採完，包包放不下就不點 */
  blast: (w, e) => {
    let id = null, b = w.econ.reach.node + .6; for (const [k, s] of w.layout.spots) if (s.on === 'vein' && w.nodes[k] && near(e, s.x, s.n) < b && level(w, e, s)) { b = near(e, s.x, s.n); id = k; } if (!id) return 'vein'; const q = w.nodes[id], d = w.econ.nodes[q.k], f = w.folk.get(e.id); if (f.skill.mine < d.skill) return 'skill'; const got = {}; for (let i = 0; i < q.n; i++) { got[d.item] = (got[d.item] || 0) + int(w, 'loot', d.n); for (const [k, p] of d.extra) if (roll(w, 'loot') < p) got[k] = (got[k] || 0) + 1; }
    const no = swap(w, e, {}, got, 'gather'); if (no) return no; const s = w.layout.spots.get(id); drain(w, id, q.n); learn(w, e, 'mine', d.skill); w.tell('*', { k: 'fx', id: 'blast', x: s.x, n: s.n }); return null;
  },
  /* 採礦機：一人一台，只能放在礦坑裡 */
  rig: (w, e) => { const f = w.folk.get(e.id); if (f.rig) return 'one'; const x = e.x - sin(e.yaw) * 1.5, n = -e.z + cos(e.yaw) * 1.5; if (w.terrain.inCave(x, n)[0] > -.9 || !w.terrain.free(x, -n, .62, e.y) || w.blocked(x, -n, .62)) return 'cave'; f.rig = { x, n, yaw: e.yaw, at: w.now, got: 0 }; w.touch(e.id); return null; },
};
export const mined = (E, r, now) => r ? min(E.rig.cap, floor((now - r.at) / (E.rig.every * 1000))) - r.got : 0;
/* 收採礦機：挖滿 24 份就報廢，零件收走 */
export function empty(w, e) { const f = w.folk.get(e.id), r = f.rig; if (!r || near(e, r.x, r.n) > w.econ.reach.node) return 'far'; let n = mined(w.econ, r, w.now), k = 0; if (!n) return 'nothing'; while (n && w.mint(e.id, w.econ.rig.item, 1, 'rig')) { n--; k++; } if (!k) return 'full'; r.got += k; w.tell(e.id, { k: 'loot', id: w.econ.rig.item, n: k }); if (r.got >= w.econ.rig.cap) { f.rig = null; w.tell(e.id, { k: 'worn' }); } w.touch(e.id); return null; }
/* 每步：狀態倒數 */
export function tick(e, dt) { for (const k in e.buffs) if ((e.buffs[k] -= dt) <= 0) delete e.buffs[k]; }
