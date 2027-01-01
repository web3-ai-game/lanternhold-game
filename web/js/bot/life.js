/* 居民的腦：照作息過日子（採集、製作、市場、旅店、串門子、回家睡覺），碰到人會打招呼、聊天、結伴。
   只送跟真人一樣的指令。狀態全是純資料，可以存檔；亂數走世界的骰子，同種子每次一樣。
   每件事拆成一串小任務（go 走到、op 指令、work 採一個點、craft、fish、wait、rest、follow…），有兩種做法：
   think() 是有人在看的時候，一步一步走；pass() 是離線或分頁藏起來，每個任務算出要花幾秒直接結算。規則與檢查兩邊相同。 */
import { Nav } from '../sim/nav.js';
import { count } from '../sim/bag.js';
import { ref, floorBid, feeOf } from '../sim/mart.js';
import { need } from '../sim/hold.js';
import { water } from '../sim/work.js';
import { wants } from '../sim/errand.js';
import { hearth, fires, level, sun } from '../sim/cold.js';
const { hypot, atan2, min, max, floor, abs, round, ceil, sin, cos, PI } = Math, HOUR = 36e5, MIN = 6e4, FAST = 5, SLOW = 2.1, RIGHT = { mine: 'vein', herb: 'herb' };
const face = (e, x, z) => atan2(-(x - e.x), -(z - e.z)), still = { mx: 0, mz: 0 };
export class Life {
  constructor(w, saved) {
    const D = this.D = w.econ.life; this.nav = new Nav(w.map.nav); this.b = {}; this.who = Object.fromEntries(D.roster.map(r => [r.id, r])); this.lastHi = 0; this.invAt = 0; this.shore = []; this.log = null; this.live = false;
    const L = w.map.lake; for (let i = 0; i < 160; i++) { const a = i / 160 * 2 * PI, x = L.x + cos(a) * L.rx, n = L.n + sin(a) * L.rn, c = this.nav.close(x, n, 5); if (c < 0) continue; const [X, N] = this.nav.mid(c), e = { x: X, z: -N, y: w.terrain.height(X, -N), yaw: atan2(-(L.x - X), L.n - N) }; if (this.shore.every(s => hypot(s[0] - X, s[1] - N) > 3) && water(w, e)) this.shore.push([X, N, e.yaw]); }
    for (const [id, f] of w.folk) if (f.bot && this.who[id]) { const s = saved?.b?.[id]; if (s && good(s)) this.b[id] = s; else this.start(w, id); } if (saved) { this.lastHi = +saved.lastHi || 0; this.invAt = +saved.invAt || 0; }
  }
  dump() { return { b: this.b, lastHi: this.lastHi, invAt: this.invAt }; }
  fresh() { return { q: [], act: 'idle', path: null, i: 0, best: 1e9, stuck: 0, tries: 0, bans: [], pause: 0, look: null, ans: [], hi: {}, cool: {}, day: 0, trips: 0, need: {}, pr: {}, t: 0, inv: null, stock: 0 }; }
  /* 剛入住：醒著的直接從一天的中途開始，不要全鎮的人一起從家門口湧出來 */
  start(w, id) { const b = this.b[id] = this.fresh(), e = w.ents.get(id); this.choose(w, id, b, true); if (b.act !== 'sleep') while (b.q[0]?.k === 'go') this.rough(w, id, b, e, b.q.shift()); }
  roll(w, id) { return w.dice.roll('bot.' + id); }
  pick(w, id, l) { return l[floor(this.roll(w, id) * l.length)]; }
  hour(w) { return ((w.now + w.tz * MIN) / HOUR) % 24; }
  /* 玩家跟前有事找他的人不睡，留在崗位上等 */
  up(w, id) { return this.live && wants(w, 'player', id); }
  awake(w, id) { if (this.up(w, id)) return true; const r = this.who[id], h = this.hour(w); return h >= r.wake && h < r.bed || h + 24 < r.bed; }
  room(w, id) { return w.terrain.rooms.get(id) || w.terrain.mine.find(r => r.id === id); }
  home(w, id) { return w.houseOf(w.folk.get(id)); }
  /* 附近的空地 */
  spot(w, id, x, n, R, r0 = 0) { for (let i = 0; i < 8; i++) { const a = this.roll(w, id) * 2 * PI, d = r0 + (R - r0) * Math.sqrt(this.roll(w, id)), c = this.nav.close(x + cos(a) * d, n + sin(a) * d, 2); if (c >= 0) return this.nav.mid(c); } return [x, n]; }
  /* ── 選下一件事 ── */
  choose(w, id, b, rough) {
    const e = w.ents.get(id), f = w.folk.get(id), r = this.who[id], h = this.hour(w), roll = () => this.roll(w, id), day = w.day; b.path = null; b.bans = []; b.tries = 0; b.with = null; if (e.pose) rough ? w.now1(id, { op: 'pose', k: null }) : w.order(id, { op: 'pose', k: null });
    if (b.day !== day) { b.day = day; b.trips = 0; const rich = min(4, 1 + f.coin / 9000); for (const k in this.D.want) { const v = this.D.want[k] * rich, n = floor(v) + (roll() < v % 1 ? 1 : 0); if (n) b.need[k] = min(k === 'potion' ? 6 : 3, (b.need[k] || 0) + n); } for (const k in b.pr) b.pr[k] += (1 - b.pr[k]) * .12; if (r.pro === 'ench' && roll() < .4) b.need.gem = 1; }
    if (!this.awake(w, id)) { const R = this.home(w, id), i = R.fit().spots.findIndex(s => s.kind === 'bed'), s = R.fit().spots[i] || R.fit().spots[0]; b.act = 'sleep'; b.q = [this.into(R, s), i >= 0 ? { k: 'rest', at: R.id, i, t: 600 } : { k: 'wait', t: 600 }]; return; }
    /* 上工與別的事輪流；上工比較久，所以白天大半時間人在崗位上 */
    if (this.up(w, id) || b.was !== 'shift' && (h > r.wake && h < (r.late || this.D.shift.end) || h + 24 < (r.late || 0))) { const q = this.shift(w, id, r); if (q) { b.act = b.was = 'shift'; b.q = q; return; } } b.was = '';
    const free = f.bag.filter(q => !q).length, cool = (k, m) => w.now - (b.cool[k] || 0) > m * MIN, l = [], add = (v, k, g) => { if (v > 0) l.push([v, k, g]); }, pl = w.ents.get('player'), act = Object.values(this.b), cnt = k => act.filter(q => q !== b && q.act === k).length, live = !rough && pl;
    for (const p of [r.pro, r.alt]) if (RIGHT[p] && free > 5) add(b.trips < 4 ? (p === r.pro ? 2.4 : 1.1) : 0, 'gather', () => this.gather(w, id, b, p)); else if (p === 'fish' && free > 5 && this.shore.length) add(b.trips < 3 && ['silverfin', 'icepike', 'lanternfish'].reduce((s, k) => s + count(f.bag, k), 0) < 24 ? (p === r.pro ? 2.2 : .9) : 0, 'fish', () => { const s = this.pick(w, id, this.shore); b.trips++; return [{ k: 'go', x: s[0], n: s[1], yaw: s[2] }, { k: 'fish', n: 4 + floor(roll() * 4) }]; });
    const c = this.recipe(w, f, r); if (c) add(3, 'craft', () => { const s = w.layout.stations.find(s => s.st === c.st), p = this.beside(w, id, s); return [{ k: 'go', x: p[0], n: p[1] }, { k: 'craft', id: c.id, n: c.n }]; });
    const goods = this.surplus(w, id, b).length, mail = f.mail.length; if (cool('mart', 45) && (mail || goods > 1 || cool('mart', 240))) add(mail ? 3.5 : 2.6, 'market', () => { b.cool.mart = w.now; return this.market(w, id); });
    const inn = this.room(w, 'p14'), sit = inn?.fit().spots.map((s, i) => [s, i]).filter(([s, i]) => s.kind === 'sit' && !act.some(q => q.q.some(t => t.k === 'rest' && t.at === 'p14' && t.i === i))) || [];
    if (inn && sit.length && cool('inn', 150)) add(h > 11 && h < 14 || h > 17 ? 2.6 : .7, 'inn', () => { b.cool.inn = w.now; const [s, i] = this.pick(w, id, sit), m = w.layout.mart.inn, p = this.spot(w, id, m.x, m.n - .6, 2.2, 1); return [...(f.coin > 900 ? [{ k: 'go', x: p[0], n: p[1] }, { k: 'op', o: { op: 'inn.meal' } }] : []), this.into(inn, s), { k: 'rest', at: 'p14', i, t: 90 + roll() * 150 }]; });
    const own = this.home(w, id), keep = own.fit().spots.some(s => s.kind === 'keep') ? own : null, ki = keep?.fit().spots.findIndex(s => s.kind === 'keep') ?? -1; if (ki >= 0 && h > 8 && h < 24 && !act.some(q => q !== b && q.act === 'mind' && q.q.some(t => t.room === keep.id))) add(1.6, 'mind', () => { const s = keep.fit().spots[ki]; return [this.into(keep, s), { k: 'wait', t: 200 + roll() * 200, yaw: keep.yaw + s.yaw + (s.kind === 'keep' ? 0 : PI), room: keep.id }]; });
    /* 寒冬：輪到的人照崗位備貨、扛去公庫；存量越低越急，過了 hold 就先做別的。夜裡大家輪流添火取暖 */
    const C = this.D.cold, kind = C.duty[id], lack = kind ? C.hold - level(w, kind) : 0; if (lack > 0 && cool('haul', C.rest + 5)) add(4 + lack * 30, 'haul', () => { b.cool.haul = w.now; const p = this.posts2(r), c = hearth(w), q = this.spot(w, id, c.x, c.n, 3.4, 2.2); return [...(p ? [{ k: 'go', ...p }, { k: 'pose', p: r.act, t: 18 + roll() * 14, yaw: p.yaw }] : []), { k: 'pose', p: 'carry', t: .3 }, { k: 'go', x: q[0], n: q[1], slow: true }, { k: 'pose', p: null, t: .5 }, { k: 'op', o: { op: 'cold.haul' } }, { k: 'pose', p: 'brew', t: 8 + roll() * 6, yaw: atan2(-(c.x - q[0]), c.n - q[1]) }, { k: 'wait', t: 10 + roll() * 15, yaw: atan2(-(c.x - q[0]), c.n - q[1]) }]; });
    if (sun(w).night && cool('fire', 40)) add(1.5, 'fire', () => { b.cool.fire = w.now; const l = fires(w).filter(o => o.x < 60 && o.x > -115 && o.n < 20), o = roll() < .4 ? hearth(w) : this.pick(w, id, l), p = this.spot(w, id, o.x, o.n, 3, 1.8), yaw = atan2(-(o.x - p[0]), o.n - p[1]); return [{ k: 'go', x: p[0], n: p[1] }, { k: 'pose', p: 'brew', t: 9 + roll() * 6, yaw }, { k: 'wait', t: 25 + roll() * 35, yaw }]; });
    const S = w.map.squares[1], many = cnt('square'); add(many < 4 ? 4 : many > 7 ? .3 : 1.2, 'square', () => { const yard = roll() < .35, at = () => { const p = yard ? this.spot(w, id, .4, -9, 7, 2) : this.spot(w, id, S[0], S[1], 9, 2); return [{ k: 'go', x: p[0], n: p[1], slow: true }, { k: 'wait', t: 25 + roll() * 45, yaw: atan2(-((yard ? .4 : S[0]) - p[0]), (yard ? -9 : S[1]) - p[1]) }]; }, p = at(); delete p[0].slow; return [...p, ...at(), ...at()]; });
    if (live) { const under = w.terrain.home?.under(pl.x, -pl.z, pl.y), near = act.filter(q => q !== b && q.act === 'near').length; if (!under) add(near < 4 ? 6 : .3, 'near', () => { const a = w.ents.get('player'), Q = w.terrain.room(a.x, -a.z, a.y), [x, n] = Q ? Q.world(...Q.out) : [a.x, -a.z], at = () => { const p = this.spot(w, id, x, n, 11, 3.5); return [{ k: 'go', x: p[0], n: p[1], slow: true }, { k: 'wait', t: 14 + roll() * 26 }]; }, p = at(); delete p[0].slow; return [...p, ...at(), ...at()]; }); }
    add(.9, 'stroll', () => { const p = this.pick(w, id, w.layout.plots.filter(p => p.ward !== 1)).door, q = this.spot(w, id, p[0], p[1], 6); return [{ k: 'go', x: q[0], n: q[1], slow: true }, { k: 'wait', t: 12 + roll() * 20 }]; });
    if (cool('visit', 120)) add(.8, 'visit', () => { b.cool.visit = w.now; const l = Object.keys(this.b).filter(k => k !== id && this.awake(w, k)); if (!l.length) return []; const at = l.filter(k => w.terrain.room(w.ents.get(k).x, -w.ents.get(k).z, w.ents.get(k).y) === this.home(w, k)), R = this.home(w, this.pick(w, id, at.length ? at : l)); return this.indoors(w, id, R, 60 + roll() * 80); });
    if (cool('home', 60)) add(h > 20 || h < 8 ? 1.6 : .6, 'home', () => { b.cool.home = w.now; return this.indoors(w, id, own, 80 + roll() * 120); });
    if (cool('gift', 600) && f.coin > 2500 && need(w.econ.hold, w.town)) add(.5, 'gift', () => { b.cool.gift = w.now; const d = w.layout.hallDoor, p = this.spot(w, id, d.x + 1.5, d.n, 2.4); return [{ k: 'go', x: p[0], n: p[1] }, { k: 'do', f: 'gift' }]; });
    let s = 0; for (const q of l) s += q[0]; let v = roll() * s; const q = l.find(q => (v -= q[0]) < 0) || l[l.length - 1]; b.act = q[1]; b.q = q[2]() || []; if (!b.q.length) { b.act = 'idle'; b.q = [{ k: 'wait', t: 12 }]; }
    /* 揪旁邊閒著的朋友一起去 */
    if (!rough && ['gather', 'fish', 'inn', 'stroll', 'near'].includes(b.act) && roll() < r.chat * .4) { const p = Object.keys(this.b).find(k => { const q = w.ents.get(k), o = this.b[k]; return k !== id && !o.with && ['wait'].includes(o.q[0]?.k) && ['square', 'near', 'stroll', 'idle'].includes(o.act) && hypot(q.x - e.x, q.z - e.z) < 10 && abs(q.y - e.y) < 2; }); if (p) { const o = this.b[p]; b.with = p; o.with = id; o.act = 'join'; o.q = [{ k: 'wait', t: 2.5 }, { k: 'follow', who: id, t: 150, act: b.act }]; o.path = null; b.q.unshift({ k: 'wait', t: 2.2, at: p }); this.say(b, 'go.' + floor(roll() * 3), p, 0); this.say(o, 'ok.' + floor(roll() * 3), id, 1500); } }
  }
  /* ── 崗位 ── 站一個地方、進一間屋子，或沿幾個點來回 */
  posts(r) { return (this.at ||= {})[r.id] ||= (() => { const mid = ([x, n]) => { const c = this.nav.close(x, n, 5); return c < 0 ? [x, n] : this.nav.mid(c); }, P = r.post; if (P === 'shore') { const s = [...this.shore].sort((a, b) => hypot(a[0] + 157, a[1] + 128) - hypot(b[0] + 157, b[1] + 128))[0]; return [{ x: s[0], n: s[1], yaw: s[2] }]; } return Array.isArray(P[0]) ? P.map(p => { const [x, n] = mid(p); return { x, n }; }) : [P].map(p => { const [x, n] = mid(p); return { x, n, yaw: atan2(-(p[2] - x), p[3] - n) }; }); })(); }
  /* 備貨的地方：在戶外有固定崗位的人先回崗位 */
  posts2(r) { return r.post.room ? null : this.posts(r)[0]; }
  shift(w, id, r) {
    const { t, n } = this.D.shift, T = () => t * (.7 + this.roll(w, id) * .6), P = r.post; if (P.room) { const R = this.room(w, P.room), s = R?.fit().spots.find(s => s.kind === 'keep') || R?.fit().spots.find(s => s.kind === 'work'); return s && [this.into(R, s), ...Array.from({ length: n }, () => ({ k: 'pose', p: r.act, t: T(), yaw: R.yaw + s.yaw + (s.kind === 'keep' ? 0 : PI) }))]; }
    const l = this.posts(r); if (l.length === 1) return [{ k: 'go', ...l[0] }, ...Array.from({ length: n }, () => ({ k: 'pose', p: r.act, t: T(), yaw: l[0].yaw }))];
    const i = floor(this.roll(w, id) * l.length), out = []; for (let j = 0; j < l.length * 2; j++) { const p = l[(i + j) % l.length]; if (r.act === 'carry') out.push({ k: 'pose', p: j ? 'carry' : null, t: .3 }); out.push({ k: 'go', x: p.x, n: p.n, slow: true }, r.act === 'carry' ? { k: 'pose', p: null, t: T() * .12 } : { k: 'pose', p: r.act, t: T() * .4 }); } return out;
  }
  into(R, s) { return { k: 'go', room: R.id, lv: s.k, u: s.u, v: s.v }; }
  indoors(w, id, R, t) { const l = R.fit().spots.map((s, i) => [s, i]).filter(([s]) => ['sit', 'fire', 'work', 'stand'].includes(s.kind)), [s, i] = this.pick(w, id, l), [s2] = this.pick(w, id, l); return [this.into(R, s), s.kind === 'sit' ? { k: 'rest', at: R.id, i, t } : { k: 'wait', t, yaw: R.yaw + s.yaw + (s.kind === 'stand' ? 0 : PI) }, this.into(R, s2), { k: 'wait', t: t * .4 }]; }
  beside(w, id, s) { const a = s.yaw || 0, k = this.nav.close(s.x + sin(a) * 1.7 + (this.roll(w, id) - .5) * 1.6, s.n - cos(a) * 1.7, 3); return k < 0 ? [s.x, s.n] : this.nav.mid(k); }
  /* ── 採集 ── 挑一帶沒人要去的，由近到遠連著採 */
  gather(w, id, b, pro) {
    const e = w.ents.get(id), f = w.folk.get(id), used = new Set(); for (const k in this.b) if (k !== id) for (const t of this.b[k].q) if (t.node) used.add(t.node);
    const l = []; for (const n in w.nodes) { const s = w.layout.spots.get(n), d = w.econ.nodes[w.nodes[n].k]; if (s.deep || s.on !== RIGHT[pro] || d.pro !== pro || f.skill[pro] < d.skill || used.has(n) || (s.far ??= !(this.nav.close(s.x, s.n, 2) >= 0 && hypot(...this.nav.mid(this.nav.close(s.x, s.n, 2)).map((v, i) => v - [s.x, s.n][i])) < 2.2))) continue; const have = count(f.bag, d.item); if (have > 20 || this.glut(w, d.item) || ref(w, d.item) < w.econ.items[d.item].v * .6 && have > 6) continue; l.push({ n, s, v: ref(w, d.item) / (30 + hypot(s.x - e.x, s.n + e.z)) / (1 + have / 25) }); }
    if (!l.length) return null; l.sort((a, b) => b.v - a.v); let at = l[floor(this.roll(w, id) * min(6, l.length))], out = [], left = 5 + floor(this.roll(w, id) * 4); b.trips++; while (at && left--) { l.splice(l.indexOf(at), 1); out.push({ k: 'go', x: at.s.x, n: at.s.n, near: 1.5, node: at.n }, { k: 'work', node: at.n }); const c = at.s; at = l.filter(q => hypot(q.s.x - c.x, q.s.n - c.n) < 45).sort((a, b) => hypot(a.s.x - c.x, a.s.n - c.n) - hypot(b.s.x - c.x, b.s.n - c.n))[0]; } return out;
  }
  /* 架上已經堆太多：比三天賣得掉的還多，就先別再採、別再掛 */
  glut(w, k) { const h = w.mart.hist[k] || [], sold = h.reduce((s, q) => s + (q[0] > w.day - 3 ? q[1] : 0), 0); return w.mart.lots.reduce((s, l) => s + (l.item === k ? l.n : 0), 0) > max(w.econ.items[k].v < 200 ? 16 : 5, sold * .8); }
  /* ── 製作 ── 會做的裡面最賺的；同一樣東西囤太多就不做 */
  recipe(w, f, r) { let best = null; for (const id in w.econ.recipes) { const q = w.econ.recipes[id]; if (q.only || q.pro !== r.pro && q.pro !== r.alt || f.skill[q.pro] < q.skill || w.econ.items[id] === undefined) continue; let n = 6; for (const k in q.in) n = min(n, floor(count(f.bag, k) / q.in[k])); if (n < 1 || count(f.bag, id) >= 8 || this.glut(w, id)) continue; const v = this.margin(w, id) + max(0, 12 - (f.skill[q.pro] - q.skill)) * 6; if (v > 0 && (!best || v > best.v)) best = { id, n, v, st: q.st }; } return best; }
  margin(w, id) { const q = w.econ.recipes[id]; let c = 0; for (const k in q.in) c += ref(w, k) * q.in[k]; return ref(w, id) * q.out * .95 - c; }
  keeps(w, id, b, k) { const f = w.folk.get(id), r = this.who[id]; let n = b.need[k] || 0; for (const c in w.econ.recipes) { const q = w.econ.recipes[c]; if ((q.pro === r.pro || q.pro === r.alt) && q.in[k] && !q.only && f.skill[q.pro] >= q.skill) n = max(n, q.in[k] * 3); } return n; }
  surplus(w, id, b, all) { const f = w.folk.get(id), left = {}, out = []; f.bag.forEach((q, slot) => { if (!q) return; const k = left[q.id] ??= this.keeps(w, id, b, q.id), n = max(0, q.n - k); left[q.id] = max(0, k - q.n); if (n && q.id !== 'boot' && (all || !this.glut(w, q.id))) out.push({ slot, id: q.id, n }); }); return out; }
  /* ── 市場 ── 收信、看行情、上架、買材料與日用品、賣給商隊 */
  market(w, id) { const M = w.layout.mart, at = (p, r) => { const q = this.spot(w, id, p.x - sin(p.yaw || 0) * 1.6, p.n + cos(p.yaw || 0) * 1.6, r); return { k: 'go', x: q[0], n: q[1], slow: false }; }, P = w.layout.posts[0]; const m = at(P, 1), a = at(M.ah, 1.8), v = at(M.van, 1.6); return [m, { k: 'do', f: 'mail' }, a, { k: 'do', f: 'sell' }, { k: 'wait', t: 3 }, { k: 'do', f: 'shop' }, { k: 'wait', t: 2 }, { ...m }, { k: 'do', f: 'mail' }, v, { k: 'do', f: 'van' }]; }
  todo(w, id, b, what) {
    const f = w.folk.get(id), E = w.econ, V = k => E.items[k].v, out = [], op = o => out.push({ k: 'op', o }), roll = () => this.roll(w, id);
    if (what === 'mail') { for (const q of f.mail) { if (q.k === 'late') b.pr[q.item] = max(.5, (b.pr[q.item] || 1) * .92); else if (q.k === 'sold') b.pr[q.what] = min(1.8, (b.pr[q.what] || 1) * 1.04); } if (f.mail.length) op({ op: 'mail.all' }); f.bag.forEach((q, slot) => { if (q && b.need[q.id] > 0 && E.items[q.id].use && !['rig', 'glider', 'rocket', 'blast'].includes(q.id)) { b.need[q.id]--; op({ op: 'bag.use', slot }); } else if (q?.id === 'boot') op({ op: 'bag.drop', slot }); }); }
    if (what === 'sell') { let room = this.D.mart.most - w.mart.lots.filter(l => l.by === id).length, coin = f.coin; const left = {}; for (const q of this.surplus(w, id, b)) { const mine = left[q.id] ??= 3 - w.mart.lots.filter(l => l.by === id && l.item === q.id).length, big = V(q.id) < 100 ? 10 : V(q.id) < 500 ? 4 : 1; for (let n = q.n; n > 0 && room > 0 && left[q.id] > 0;) { const m = min(n, big), u = this.ask(w, b, q.id), buy = max(1, round(u * m)), fee = feeOf(E, q.id, m, 24); if (coin < fee + 60) break; coin -= fee; op({ op: 'ah.list', slot: q.slot, n: m, h: 24, buy, bid: max(1, round(buy * (.7 + roll() * .2))) }); n -= m; room--; left[q.id]--; } } }
    if (what === 'shop') { let coin = f.coin - 300; const got = {}, buy = (k, want, cap) => { const l = w.mart.lots.filter(q => q.item === k && q.by !== id && q.buy && q.buy / q.n <= cap && !got[q.id]).sort((a, b) => a.buy / a.n - b.buy / b.n || a.id - b.id); for (const q of l) { if (want <= 0) return; if (q.n > want * 2.5 || q.buy > coin) continue; got[q.id] = 1; const low = floorBid(E, q); if (q.top?.who !== id && low < q.buy * .85 && roll() < .25) { op({ op: 'ah.bid', id: q.id, amt: low }); coin -= low; } else { op({ op: 'ah.buy', id: q.id }); coin -= q.buy; } want -= q.n; } };
      for (const k in b.need) if (b.need[k] > count(f.bag, k)) buy(k, b.need[k], V(k) * 1.6); const r = this.who[id], l = Object.keys(E.recipes).filter(c => { const q = E.recipes[c]; return !q.only && E.items[c] && (q.pro === r.pro || q.pro === r.alt) && f.skill[q.pro] >= q.skill; }).map(c => [this.margin(w, c) + roll() * 30, c]).sort((a, b) => b[0] - a[0]).slice(0, 3);
      for (const [, c] of l) { const q = E.recipes[c]; let cost = 0; for (const k in q.in) cost += V(k) * q.in[k]; const lim = min(1.6, max(.5, ref(w, c) * q.out * .95 / cost * .92)); for (const k in q.in) buy(k, q.in[k] * 4 - count(f.bag, k), V(k) * lim); } }
    if (what === 'van') { const s = this.surplus(w, id, b, true); (w.mart.van || []).forEach((q, i) => { let n = min(q.n - q.got, ceil(q.n / 5), s.filter(z => z.id === q.id).reduce((a, z) => a + z.n, 0)); if (n > 0 && q.p >= min(this.ask(w, b, q.id), V(q.id)) * .7) op({ op: 'van.sell', i, id: q.id, n: min(n, 200) }); }); }
    if (what === 'gift') { const N = need(E.hold, w.town), T = w.town, bots = k => Object.entries(T.by).reduce((s, [who, q]) => s + (w.folk.get(who)?.bot ? q[k] || 0 : 0), 0); for (const k in N || {}) { const cap = floor(N[k] * .6) - bots(k), n = min(cap, k === 'coin' ? floor(f.coin * .06) : k === 'supply' ? 0 : min(2, count(f.bag, k))); if (n > 0) op({ op: 'hall.give', key: k, n }); } }
    return out;
  }
  /* 開價：行情與底價的折衷，乘上自己賣得順不順；有人賣更便宜就貼著他，但不賤賣 */
  ask(w, b, k) { const v = w.econ.items[k].v, r = ref(w, k), u = v ** .4 * r ** .6 * (b.pr[k] || 1), low = w.mart.lots.reduce((m, l) => l.item === k && l.buy ? min(m, l.buy / l.n) : m, 1e9); return max(v * .5, min(v * 3, low < u && low > max(u * .75, v * .7) ? low * .98 : u)); }
  /* ── 說話 ── 排進去，時間到才開口 */
  say(b, line, to, wait = 0) { b.ans.push({ line, to, wait }); }
  hear(w, id, b, e) {
    const D = this.D.talk, r = this.who[id], roll = () => this.roll(w, id); for (const [from, line] of e.ear.splice(0)) {
      const [k, a, c] = line.split('.'), o = w.ents.get(from), human = !this.b[from]; if (!o) continue; if (b.act !== 'sleep') { b.look = from; b.pause = max(b.pause, human ? 7 : 2.6); } else continue; const later = 900 + roll() * 700;
      if (k === 'hi') { if (!b.ans.some(q => q.to === from)) this.say(b, 'hey.' + floor(roll() * D.hey), from, later); b.hi[from] = w.now; }
      else if (k === 'chat' && human) { this.say(b, this.topic(w, id), from, later); b.hi[from] = w.now; }
      else if (k === 'c') { const n = +c + 1; if (D.conv[+a] && n < D.conv[+a][1]) { b.pause = 6; this.say(b, `c.${a}.${n}`, from, 1700 + roll() * 900); } else if (human) this.say(b, 'hm.' + floor(roll() * D.hm), from, later); }
      else if (k === 'ask') { if (!human || !this.awake(w, id) || roll() > .45 + r.chat * .55) { this.say(b, 'no.' + floor(roll() * D.no), from, later); continue; } this.say(b, 'ok.' + floor(roll() * D.ok), from, later); this.drop(w, id, b); b.with = from; if (a === '1') { b.act = 'guest'; const H = w.terrain.home, p = H.world(-1.6 + roll() * 3.2, -1 + roll() * 1.5); b.q = [{ k: 'wait', t: 2 }, { k: 'go', x: p[0], n: p[1] }, { k: 'wait', t: 6 }, { k: 'tell', line: 'house.' + floor(roll() * D.house), to: from }, { k: 'wait', t: 150 }]; } else { b.act = 'join'; b.q = [{ k: 'wait', t: 1.6 }, { k: 'follow', who: from, t: 420, act: a === '0' ? 'gather' : 'walk' }]; } }
      else if (k === 'yes' && b.inv?.who === from && w.now < b.inv.until) { const what = b.inv.k; b.inv = null; this.say(b, 'lead.' + floor(roll() * D.lead), from, 700); this.drop(w, id, b); b.act = 'lead'; b.with = from; b.q = this.plan(w, id, b, what).map(t => t.k === 'go' ? { ...t, lead: from } : t); }
      else if (k === 'no' && b.inv?.who === from) { b.inv = null; this.say(b, 'fine.' + floor(roll() * D.fine), from, 700); }
      else if (k === 'bye') { this.say(b, 'bye.' + floor(roll() * D.bye), from, 700); if (b.with === from) { b.with = null; this.drop(w, id, b); b.q = [{ k: 'wait', t: 3 }]; } }
    }
  }
  /* 帶路：採集、旅店、湖邊 */
  plan(w, id, b, what) { const r = this.who[id]; if (what === 0) { const p = [r.pro, r.alt].find(p => RIGHT[p]); const q = p && this.gather(w, id, b, p); if (q) return q; } if (what === 1) { const R = this.room(w, 'p14'), l = R.fit().spots.map((s, i) => [s, i]).filter(([s]) => s.kind === 'sit'), [s, i] = this.pick(w, id, l); return [this.into(R, s), { k: 'rest', at: 'p14', i, t: 180 }]; } const s = this.pick(w, id, this.shore); return [{ k: 'go', x: s[0], n: s[1], yaw: s[2] }, { k: 'wait', t: 60, yaw: s[2] }]; }
  topic(w, id) { const C = this.D.talk.conv, l = C.map((q, i) => [q, i]).filter(([q]) => q[0] === 'any' || q[0] === w.sky || q[0] === 'night' && sun(w).night || w.cold && level(w, q[0]) < .35 || q[0] === this.who[id].pro); return `c.${this.pick(w, id, l)[1]}.0`; }
  drop(w, id, b) { const e = w.ents.get(id); b.q = []; b.path = null; b.bans = []; b.tries = 0; if (e.casting || e.fish) w.order(id, { op: 'stop' }); }
  /* 看到誰就打招呼；站著沒事的兩個人聊起來 */
  meet(w, id, b, e) {
    if (b.act === 'sleep' || b.ans.length || e.casting || e.fish) return; const D = this.D.talk, r = this.who[id], t = b.q[0], idle = !t || t.k === 'wait' || t.k === 'rest' || t.k === 'pose', R = w.terrain.room(e.x, -e.z, e.y);
    for (const [who, f] of w.folk) { if (who === id) continue; const o = w.ents.get(who), d = hypot(o.x - e.x, o.z - e.z); if (d > 8 || abs(o.y - e.y) > 1.8 || w.terrain.room(o.x, -o.z, o.y) !== R) continue; const last = b.hi[who] || 0, human = !f.bot;
      if (human) { const same = R && (R === this.home(w, id) ? 'home' : b.act === 'mind' ? 'shop' : null); if (w.now - last > (same ? 4 : 5) * MIN && w.now - this.lastHi > (same ? 1500 : 9000)) { b.hi[who] = this.lastHi = w.now; const n = same || (this.hour(w) < 11 ? 'morn' : this.hour(w) > 19 ? 'eve' : 'hi'); b.look = who; b.pause = max(b.pause, idle ? 3 : 1.8); this.say(b, `${n}.${floor(this.roll(w, id) * D[n])}`, who, 150); return; }
        if (idle && !b.with && d < 6.5 && w.now - last > 14000 && w.now - this.invAt > 6 * MIN && w.now - this.lastHi > 9000 && this.roll(w, id) < .1 * r.chat) { this.invAt = w.now; const k = [r.pro, r.alt].some(p => RIGHT[p]) && this.roll(w, id) < .5 ? 0 : 1 + floor(this.roll(w, id) * 2); b.inv = { who, k, until: w.now + 25000 }; b.look = who; b.pause = 9; this.say(b, 'inv.' + k, who, 200); return; }
        if (idle && d < 6 && w.now - last > 40000 && w.now - this.lastHi > 25000 && this.roll(w, id) < .12 * r.chat) { b.hi[who] = this.lastHi = w.now; b.look = who; b.pause = 4; this.say(b, 'rem.' + floor(this.roll(w, id) * D.rem), who, 200); return; } continue; }
      const p = this.b[who]; if (!p || p.act === 'sleep' || d > 5 || p.ans.length) continue; const calm = ['wait', 'rest', 'pose'].includes(p.q[0]?.k); if (idle && calm && w.now - last > 80000 && this.roll(w, id) < .12 * r.chat) { b.hi[who] = p.hi[id] = w.now; b.look = who; p.look = id; b.pause = p.pause = 6; this.say(b, this.topic(w, id), who, 100); return; }
      if (!idle && w.now - last > 6 * MIN && this.roll(w, id) < .1) { b.hi[who] = p.hi[id] = w.now; this.say(b, 'hi.' + floor(this.roll(w, id) * D.hi), who, 0); return; } }
  }
  /* ── 有人在看：一步一步來 ── */
  think(w, dt) { let i = 0; this.live = true; for (const id in this.b) { const e = w.ents.get(id); if (e) this.one(w, id, this.b[id], e, dt, (w.tick + i++) % 20 === 0); } }
  one(w, id, b, e, dt, slot) {
    if (e.ear?.length) this.hear(w, id, b, e); if (slot) this.meet(w, id, b, e); if (b.t > 0) b.t = b.act === 'sleep' && this.up(w, id) ? 0 : b.t - dt;
    if (b.ans.length) { const a = b.ans[0]; a.wait -= dt * 1000; if (a.wait <= 0) { b.ans.shift(); const o = a.to && w.ents.get(a.to); w.order(id, { op: 'say', line: a.line, ...(o && hypot(o.x - e.x, o.z - e.z) < 13 && abs(o.y - e.y) < 3 ? { to: a.to } : {}) }); this.log?.(id, a); } }
    if (b.pause > 0) { b.pause -= dt; const o = w.ents.get(b.look); w.command(id, { ...still, face: o && !e.rest ? face(e, o.x, o.z) : null }); if (!e.casting && !e.fish) return; }
    const t = b.q[0]; if (!t) { w.command(id, still); if (b.t > 0) return; this.choose(w, id, b, false); return; } const r = this.run(w, id, b, e, t, dt); if (r) { if (r === 'fail' && b.act === 'shift' && b.q.length > 2 && this.awake(w, id)) { b.q.shift(); b.path = null; b.tries = 0; b.bans = []; } else if (r === 'fail') { b.fails = (b.fails || 0) + 1; this.drop(w, id, b); b.with = null; b.t = 1.5; } else if (b.q[0] === t) { b.q.shift(); b.path = null; } }
  }
  run(w, id, b, e, t, dt) {
    const go = { ...still, face: t.yaw ?? null };
    switch (t.k) {
      case 'go': { if (!this.awake(w, id) && b.act !== 'sleep' && !b.with) return 'fail'; if (t.lead) { const o = w.ents.get(t.lead), d = o ? hypot(o.x - e.x, o.z - e.z) : 0; if (d > 13) { t.hold = (t.hold || 0) + dt; w.command(id, { ...still, face: face(e, o.x, o.z) }); return t.hold > 45 ? 'fail' : null; } if (d < 8) t.hold = 0; } return this.walk(w, id, b, e, t, dt); }
      case 'wait': if (t.at) { const o = w.ents.get(t.at); if (o) go.face = face(e, o.x, o.z); } w.command(id, go); t.t -= dt; return t.t <= 0 || b.act === 'sleep' && this.up(w, id);
      case 'pose': if (!t.on) { t.on = 1; w.order(id, { op: 'pose', k: t.p }); } w.command(id, go); t.t -= dt; return t.t <= 0 || !this.awake(w, id);
      case 'tell': this.say(b, t.line, t.to); return true;
      case 'do': b.q.splice(1, 0, ...this.todo(w, id, b, t.f)); return true;
      case 'op': w.command(id, still); if (!t.on) { t.on = 1; w.order(id, t.o); return null; } return true;
      case 'rest': if (!t.on) { w.command(id, still); t.on = 1; w.order(id, { op: 'rest', at: t.at, i: t.i }); return null; } w.command(id, still); t.t -= dt; if (b.act === 'sleep') return this.up(w, id) || t.t <= 0 && this.awake(w, id); return t.t <= 0 || !this.awake(w, id);
      case 'work': { w.command(id, still); if (e.casting) return null; if (!w.nodes[t.node] || (t.on = (t.on || 0) + 1) > 12) return true; if (t.on > 1 && e.last && e.last !== 'busy') return true; w.order(id, { op: 'gather', node: t.node }); return null; }
      case 'craft': w.command(id, still); if (e.casting) return null; if (t.on) return true; t.on = 1; w.order(id, { op: 'craft', id: t.id, n: t.n }); return null;
      case 'fish': if (e.fish) { w.command(id, { ...still, pull: pull(e.fish) }); return null; } w.command(id, still); if ((t.on = (t.on || 0) + dt) < .6) return null; t.on = 0; if (t.n-- <= 0) return true; w.order(id, { op: 'fish' }); return null;
      case 'follow': return this.follow(w, id, b, e, t, dt);
    } return true;
  }
  follow(w, id, b, e, t, dt) {
    const o = w.ents.get(t.who), mate = this.b[t.who]; if (!o || (t.t -= dt) <= 0 || mate && (mate.act === 'sleep' || mate.with !== id && !b.keep) || !this.awake(w, id)) { b.with = null; return true; } if (w.terrain.home?.under(o.x, -o.z, o.y)) { w.command(id, still); return null; }
    /* 同伴在採東西：旁邊有自己會採的就幫忙採 */
    if (t.act === 'gather' && o.casting?.id === 'gather' && !b.path) { const f = w.folk.get(id), l = Object.keys(w.nodes).filter(n => { const s = w.layout.spots.get(n), d = w.econ.nodes[w.nodes[n].k]; return !s.deep && n !== o.casting.node && d.pro && f.skill[d.pro] >= d.skill && !d.build && hypot(s.x - e.x, s.n + e.z) < 14; }); if (l.length) { const n = l[0], s = w.layout.spots.get(n); b.q.unshift({ k: 'go', x: s.x, n: s.n, near: 1.5 }, { k: 'work', node: n }); return null; } }
    const d = hypot(o.x - e.x, o.z - e.z); if (d < 3.2 && abs(o.y - e.y) < 1.5) { b.path = null; w.command(id, { ...still, face: face(e, o.x, o.z) }); return null; }
    if ((t.re = (t.re || 0) - dt) <= 0 || !b.path) { t.re = 1.2; const R = w.terrain.room(o.x, -o.z, o.y), go = R ? { room: R.id, lv: R.level((o.y - R.y0) / R.s), u: R.local(o.x, -o.z)[0], v: R.local(o.x, -o.z)[1] } : { x: o.x, n: -o.z }; b.path = this.route(w, e, go, b.bans); b.i = 0; b.best = 1e9; if (!b.path) { w.command(id, still); return null; } }
    const r = this.steer(w, id, b, e, d > 9 ? 1 : .8, dt, 2.2); if (r === 'stuck') { b.path = null; if (++b.tries > 5) { b.with = null; return 'fail'; } } return null;
  }
  /* ── 走路 ── 屋裡照房間的路點，屋外照可走圖 */
  route(w, e, t, bans) {
    const T = w.terrain, R0 = T.room(e.x, -e.z, e.y), R1 = t.room ? this.room(w, t.room) : null; if (t.room && !R1) return null; if (R0 && R0 === R1) return R0.path(e.x, -e.z, e.y, t.lv, t.u, t.v); const p = []; let x = e.x, n = -e.z; if (R0) { const q = R0.exit(x, n, e.y); if (!q) return null; p.push(...q); [x, n] = p[p.length - 1]; }
    const g = R1 ? R1.world(...R1.out) : [t.x, t.n]; if (hypot(g[0] - x, g[1] - n) > 1) { const o = this.nav.find(x, n, ...g, bans); if (!o) return null; for (const q of o) p.push([q[0], q[1]]); } else p.push(g); if (R1) { const q = R1.path(...g, R1.y0, t.lv, t.u, t.v); if (!q) return null; p.push(...q); } return p;
  }
  walk(w, id, b, e, t, dt) {
    if (!b.path) { if (b.tries > 4) return 'fail'; b.path = this.route(w, e, t, b.bans); b.i = 0; b.best = 1e9; b.stuck = 0; if (!b.path) return 'fail'; }
    const r = this.steer(w, id, b, e, t.slow ? .5 : .82, dt, t.near || .25); if (r === 'stuck') { b.path = null; b.tries++; return null; } if (r) { w.command(id, { ...still, face: t.yaw ?? null }); if (t.yaw !== undefined && abs(atan2(sin(t.yaw - e.yaw), cos(t.yaw - e.yaw))) > .15) return null; b.tries = 0; b.bans = []; return true; } return null;
  }
  steer(w, id, b, e, pace, dt, end) {
    const p = b.path, last = p.length - 1; for (;;) { const q = p[b.i]; if (!q) return true; const dx = q[0] - e.x, dz = -q[1] - e.z, d = hypot(dx, dz), fine = q[2] !== undefined, near = b.i === last ? end : fine ? .2 : .55; if (d < near) { if (b.i++ >= last) return true; b.best = 1e9; b.stuck = 0; continue; }
      if (d < b.best - .02) { b.best = d; b.stuck = 0; } else if ((b.stuck += dt) > 1.5) { const k = min(1, .9 / d), c = this.nav.cell(e.x + dx * k, -e.z - dz * k); if (c >= 0 && !fine) b.bans.push(c); return 'stuck'; }
      const in_ = fine || w.terrain.room(e.x, -e.z, e.y), k = in_ ? min(.62, .3 + d * .5) : b.i === last ? min(pace, .3 + d * .3) : pace; w.command(id, { mx: dx / d * k, mz: dz / d * k }); return null; }
  }
  /* ── 沒人在看：算時間、直接結算 ── */
  pass(w, to) { this.live = false;
    const ids = Object.keys(this.b), T = {}; if (!ids.length) { w.clock(to); return; } const from = w.now; for (const id of ids) { const b = this.b[id], e = w.ents.get(id); T[id] = from + max(0, b.t) * 1000 + (e.casting ? 3000 : 0); b.t = 0; b.pause = 0; b.path = null; b.ans = []; b.with = null; b.inv = null; if (e.fish) e.fish = null; }
    for (;;) { let id = null, t = to; for (const k of ids) if (T[k] < t) { t = T[k]; id = k; } if (id === null) break; if (t > w.now) w.clock(t); const b = this.b[id], e = w.ents.get(id); let s = .5; if (!b.q.length) this.choose(w, id, b, true); else s = max(.2, this.rough(w, id, b, e, b.q.shift())); w.lapse(id, s); T[id] = t + s * 1000; }
    w.clock(to); for (const id of ids) { this.b[id].t = (T[id] - to) / 1000; w.command(id, still); }
  }
  rough(w, id, b, e, t) {
    const drop = () => { b.q = []; return 5; };
    switch (t.k) {
      case 'go': { if (!this.awake(w, id) && b.act !== 'sleep') return drop(); const R = t.room && this.room(w, t.room); if (t.room && !R) return drop(); if (R) { const [x, n] = R.world(t.u, t.v), [a, c] = R.world(...R.out); return w.trek(id, [[a, c], [x, n, R.y(t.lv)]], 3.4) + 4; } let x = t.x, n = t.n; if (t.near) { const c = this.nav.close(x, n, 2); if (c >= 0) [x, n] = this.nav.mid(c); } return w.trek(id, t.yaw === undefined ? [[x, n]] : [[x + sin(t.yaw), n - cos(t.yaw)], [x, n]], 3.6); }
      case 'wait': if (b.act === 'sleep') return this.awake(w, id) ? 1 : (b.q.unshift(t), 600); return t.t * (t.t > 10 ? 6 : 1);
      case 'pose': if (!t.on) w.now1(id, { op: 'pose', k: t.p }); t.on = 1; return t.t;
      case 'rest': { if (!t.on) w.now1(id, { op: 'rest', at: t.at, i: t.i }); t.on = 1; if (b.act === 'sleep' && !this.awake(w, id)) { b.q.unshift(t); return 600; } return b.act === 'sleep' ? 5 : t.t * 6; }
      case 'do': b.q.unshift(...this.todo(w, id, b, t.f)); return 1;
      case 'op': { const no = w.now1(id, t.o), c = e.cmd.cast; e.cmd.cast = null; if (!no && c) { const a = w.all.find(q => q.id === c); if (a && !w.why(e, a)) w.fire(e, a); } return 1; }
      case 'work': { if (w.now1(id, { op: 'gather', node: t.node })) return 1; let s = e.casting?.max || 0, n = 0; while (e.casting && n++ < 12) s += w.cast1(id); return s; }
      case 'craft': { if (w.now1(id, { op: 'craft', id: t.id, n: t.n })) return 1; let s = e.casting?.max || 0, n = 0; while (e.casting && n++ < 60) s += w.cast1(id); return s; }
      case 'fish': { let s = 0; for (let i = 0; i < t.n; i++) { if (w.now1(id, { op: 'fish' })) break; s += w.reel1(id, pull) + 1; } return s + 1; }
    } return 1;
  }
}
/* 釣魚：咬鉤就提，張力放在中段偏上 */
const pull = f => f.ph === 'bite' ? f.t > .35 : f.ph === 'reel' && f.ten + f.tug * .12 < .58;
/* 存檔裡的狀態認不認得；不認得就重新開始這一天，不影響錢與東西 */
const KINDS = ['go', 'wait', 'tell', 'do', 'op', 'rest', 'work', 'craft', 'fish', 'follow', 'pose'];
const good = s => s && typeof s === 'object' && Array.isArray(s.q) && s.q.length < 60 && s.q.every(t => t && KINDS.includes(t.k)) && Array.isArray(s.ans) && Array.isArray(s.bans) && ['hi', 'cool', 'need', 'pr'].every(k => s[k] && typeof s[k] === 'object') && ['i', 'stuck', 'tries', 'pause', 't', 'day', 'trips'].every(k => Number.isFinite(s[k])) && (s.path === null || Array.isArray(s.path) && s.path.every(p => Array.isArray(p) && p.every(Number.isFinite)));
