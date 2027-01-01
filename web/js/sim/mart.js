/* 拍賣行、信件、外地商隊、旅店、說話與進出家門。指令從 ops.js 進來，真人與 bot 同一套。
   寄賣中的貨、出價押著的錢、信裡的東西都還算在帳上（goods 與 purse 給總帳用），只有掛單費、成交稅、飯錢真的消失。 */
import { hook } from './errand.js';
import { add, take, count } from './bag.js';
const { hypot, max, min, ceil, floor, round, abs } = Math, HOUR = 36e5;
const roll = (w, k) => w.dice.roll(k);
export const fresh = () => ({ seq: 1, lots: [], hist: {}, van: null, k: {}, sunk: 0 });
const near = (e, p, R) => !!p && hypot(e.x - p.x, e.z + p.n) < R;
const L = w => w.econ.life, reach = w => L(w).mart.reach;
export const atHouse = (w, e) => near(e, w.layout.mart?.ah, reach(w));
export const atPost = (w, e) => (w.layout.posts || []).some(p => near(e, p, 3)) && !w.terrain.home?.under(e.x, -e.z, e.y);
/* ── 對帳用 ── 每種東西有多少停在市場與信件裡 */
export function afloat(m, folk, inc) { for (const l of m?.lots || []) { inc(l.item, l.n); if (l.top) inc('coin', l.top.amt); } for (const f of folk) for (const q of f.mail || []) { if (q.coin) inc('coin', q.coin); if (q.item) inc(q.item, q.n); } }
/* ── 行情 ── hist[物品] = [[第幾天, 件數, 總價, 最低單價, 最高單價], …]，留最近幾天 */
function trade(w, item, n, amt) { const m = w.mart, h = m.hist[item] ||= [], u = amt / n; let q = h[h.length - 1]; if (!q || q[0] !== w.day) { h.push(q = [w.day, 0, 0, u, u]); while (h.length && h[0][0] <= w.day - L(w).mart.days) h.shift(); } q[1] += n; q[2] += amt; q[3] = min(q[3], u); q[4] = max(q[4], u); }
/* 單價參考：近三天的成交均價，沒成交過就用底價 */
export function ref(w, item) { const h = w.mart?.hist[item]; let n = 0, c = 0; for (const q of h || []) if (q[0] > w.day - 3) { n += q[1]; c += q[2]; } return n ? c / n : w.econ.items[item].v; }
/* ── 信件 ── */
export function send(w, to, m) { const f = w.folk.get(to); f.mail.push({ id: w.mart.seq++, at: w.now, ...m }); w.touch(to); w.tell(to, { k: 'mail', of: m.k, item: m.item, n: m.n, coin: m.coin, what: m.what, count: m.count }); }
function open1(w, e, f, q) { if (q.item && !add(f.bag, w.econ.items, q.item, q.n)) return 'full'; if (q.coin) f.coin += q.coin; f.mail.splice(f.mail.indexOf(q), 1); w.touch(e.id); if (q.coin) w.tell(e.id, { k: 'loot', id: 'coin', n: q.coin }); if (q.item) w.tell(e.id, { k: 'loot', id: q.item, n: q.n }); return null; }
export function takeMail(w, e, f, o) { if (!atPost(w, e)) return 'far'; const q = f.mail.find(q => q.id === o.id); return q ? open1(w, e, f, q) : 'gone'; }
export function takeAll(w, e, f) { if (!atPost(w, e)) return 'far'; if (!f.mail.length) return 'nothing'; let any = 0; for (const q of [...f.mail]) if (!open1(w, e, f, q)) any++; return any ? null : 'full'; }
/* ── 拍賣 ── lot：{ id, by 誰賣, item, n, bid 起標, buy 直購（0 是只競標）, top 目前最高出價, end, at } */
export const feeOf = (E, item, n, h) => max(1, ceil(E.items[item].v * n * E.life.mart.fee[h]));
export const floorBid = (E, l) => l.top ? max(l.top.amt + 1, ceil(l.top.amt * E.life.mart.up)) : l.bid;
export function list(w, e, f, o) {
  const m = w.mart, C = L(w).mart; if (!atHouse(w, e)) return 'far'; const q = f.bag[o.slot]; if (!q) return 'empty'; const n = o.n ?? q.n, item = q.id; if (n > q.n) return 'count'; const buy = o.buy || 0, bid = o.bid || buy; if (!bid || buy && bid > buy) return 'price'; if (m.lots.filter(l => l.by === e.id).length >= C.most) return 'lots'; const fee = feeOf(w.econ, item, n, o.h); if (f.coin < fee) return 'coin';
  w.burn(e.id, 'coin', fee, 'fee'); q.n -= n; if (!q.n) f.bag[o.slot] = null; const l = { id: m.seq++, by: e.id, item, n, bid, buy, top: null, at: w.now, end: w.now + o.h * HOUR }; m.lots.push(l); w.at(l.end, 'lot', l.id); w.martRev++; w.touch(e.id); return null;
}
const pull = (w, l) => { w.mart.lots.splice(w.mart.lots.indexOf(l), 1); w.sched = w.sched.filter(q => !(q.k === 'lot' && q.a === l.id)); w.martRev++; };
function sold(w, l, who, amt) { const tax = max(1, floor(amt * L(w).mart.cut)); w.note('gone', 'tax', 'coin', tax); trade(w, l.item, l.n, amt); if (amt > tax) send(w, l.by, { k: 'sold', from: who, coin: amt - tax, what: l.item, count: l.n, tax }); else send(w, l.by, { k: 'sold', from: who, what: l.item, count: l.n, tax }); send(w, who, { k: 'won', from: l.by, item: l.item, n: l.n, paid: amt }); }
const outbid = (w, l) => { if (l.top) send(w, l.top.who, { k: 'outbid', coin: l.top.amt, what: l.item, count: l.n }); l.top = null; };
export function buyNow(w, e, f, o) { const l = w.mart.lots.find(l => l.id === o.id); if (!atHouse(w, e)) return 'far'; if (!l) return 'gone'; if (l.by === e.id) return 'own'; if (!l.buy) return 'price'; if (f.coin < l.buy) return 'coin'; pull(w, l); outbid(w, l); f.coin -= l.buy; w.touch(e.id); sold(w, l, e.id, l.buy); return null; }
export function bid(w, e, f, o) {
  const l = w.mart.lots.find(l => l.id === o.id); if (!atHouse(w, e)) return 'far'; if (!l) return 'gone'; if (l.by === e.id) return 'own'; if (l.top?.who === e.id) return 'top'; if (l.buy && o.amt >= l.buy) return buyNow(w, e, f, o); if (o.amt < floorBid(w.econ, l)) return 'low'; if (f.coin < o.amt) return 'coin';
  outbid(w, l); f.coin -= o.amt; l.top = { who: e.id, amt: o.amt }; w.martRev++; w.touch(e.id); return null;
}
export function cancel(w, e, f, o) { const l = w.mart.lots.find(l => l.id === o.id); if (!atHouse(w, e)) return 'far'; if (!l) return 'gone'; if (l.by !== e.id) return 'own'; if (l.top) return 'bids'; pull(w, l); send(w, e.id, { k: 'back', item: l.item, n: l.n }); return null; }
/* 時間到：有人出價就成交，沒有就退貨 */
export function expire(w, id) { const l = w.mart.lots.find(l => l.id === id); if (!l) return; pull(w, l); if (l.top) sold(w, l, l.top.who, l.top.amt); else send(w, l.by, { k: 'late', item: l.item, n: l.n }); }
/* ── 外地商隊 ── 每天帶一張收購單。昨天沒收滿的漲價、收滿的降價；總預算大約是鎮上昨天花掉的錢加每人一份，錢才不會越滾越多 */
export function dawn(w) {
  const D = L(w), m = w.mart; if (!D || !m) return; const V = D.van, E = w.econ.items, [lo, hi] = V.swing; for (const q of m.van || []) { const r = q.got / q.n, k = (m.k[q.id] ?? 1) * (r > .9 ? .9 : r < .35 ? 1.12 : 1); m.k[q.id] = round(min(hi, max(lo, k)) * 1000) / 1000; } for (const id in m.k) if (!(m.van || []).some(q => q.id === id)) m.k[id] = round((m.k[id] + (1 - m.k[id]) * .15) * 1000) / 1000;
  const spent = ['fee', 'tax', 'meal', 'order'].reduce((s, k) => s + (w.book.gone[k]?.coin || 0), 0), pot = max(0, spent - m.sunk) + V.each * w.folk.size; m.sunk = spent; const l = Object.keys(E).filter(k => E[k].v >= 25 && !['idol', 'boot', 'shingle', 'timber', 'stew'].includes(k)), out = []; while (out.length < V.kinds && l.length) { const id = l.splice(floor(roll(w, 'van') * l.length), 1)[0], p = max(1, round(E[id].v * (m.k[id] ?? 1) * (.95 + roll(w, 'van') * .1))); out.push({ id, p, n: max(1, min(60, round(pot / V.kinds / p))), got: 0 }); } m.van = out; w.martRev++;
}
export function vanSell(w, e, f, o) { const q = w.mart.van?.[o.i]; if (!near(e, w.layout.mart.van, reach(w))) return 'far'; if (!q || q.id !== o.id) return 'gone'; const n = min(o.n, q.n - q.got); if (!n) return 'enough'; if (count(f.bag, q.id) < n) return 'mats'; w.burn(e.id, q.id, n, 'van'); w.mint(e.id, 'coin', n * q.p, 'van'); q.got += n; w.martRev++; w.tell(e.id, { k: 'loot', id: 'coin', n: n * q.p }); return null; }
/* ── 旅店的熱湯 ── 跑得快一點，跟自己煮的燉菜同一種效果 */
export function meal(w, e, f) { const c = L(w).meal; if (!near(e, w.layout.mart.inn, reach(w))) return 'far'; if (f.coin < c) return 'coin'; w.burn(e.id, 'coin', c, 'meal'); e.buffs.stew = w.econ.buffs.stew; w.tell(e.id, { k: 'used', id: 'stew' }); hook(w, e, 'meal'); return null; }
/* ── 說話 ── 只傳台詞代號，文字在畫面那邊翻。指名說給誰聽，對方的耳朵（ear）就收到 */
export const LINE = /^[a-z][a-zA-Z]{0,11}(\.\d{1,2}){0,2}$/;
export function say(w, e, f, o) { if (w.now - (e.sayAt || 0) < 900) return 'busy'; const t = o.to === undefined ? null : w.ents.get(o.to); if (o.to !== undefined && (!t || !w.folk.has(o.to) )) return 'who'; if (t && (hypot(t.x - e.x, t.z - e.z) > 14 || abs(t.y - e.y) > 3)) return 'far'; e.sayAt = w.now; w.tell('*', { k: 'say', id: e.id, line: o.line, ...(t ? { who: o.to } : {}) }); if (t) { t.ear ||= []; if (t.ear.length < 6) t.ear.push([e.id, o.line]); } return null; }
/* ── 坐下與躺下 ── 屋裡的椅子、床、爐邊，走到旁邊就能用；一動就起來。同一張椅子一次一個人 */
export function rest(w, e, f, o) { const r = w.terrain.rooms.get(o.at) || w.terrain.mine.find(q => q.id === o.at), s = r?.fit().spots[o.i]; if (!s || !s.o) return 'bad'; const [x, n] = r.world(s.u, s.v), y = r.y(s.k); if (hypot(e.x - x, e.z + n) > 1.5 || abs(e.y - y) > 1) return 'far'; if (e.mount) w.ride(e, false); const id = o.at + '.' + o.i; for (const q of w.ents.values()) if (q !== e && q.rest?.id === id) return 'busy'; const lie = s.kind === 'bed', [a, b] = r.world(s.o.u, s.o.v); if (s.kind !== 'sit' && !lie) return 'bad'; Object.assign(e, { rest: { id, k: s.kind, x: a, z: -b, y: y + (lie ? .55 : .45) * r.s, yaw: r.yaw + s.o.yaw }, casting: null, fish: null, act: null, pose: null, vx: 0, vz: 0 }); return null; }
/* ── 存檔檢查 ── 回傳第一個不對的地方 */
const num = Number.isFinite, nat = v => Number.isSafeInteger(v) && v >= 0;
export function sane(E, s) {
  const m = s.mart, has = k => Object.hasOwn(E.items, k), who = k => Object.hasOwn(s.folk, k); if (!m || !nat(m.seq) || !nat(m.sunk) || !Array.isArray(m.lots) || !m.hist || !m.k || !Object.values(m.k).every(num)) return 'mart';
  if (!m.lots.every(l => l && nat(l.id) && l.id < m.seq && who(l.by) && has(l.item) && nat(l.n) && l.n && nat(l.bid) && nat(l.buy) && num(l.end) && (!l.top || who(l.top.who) && nat(l.top.amt)))) return 'lots'; if (!Object.entries(m.hist).every(([k, h]) => has(k) && Array.isArray(h) && h.every(q => Array.isArray(q) && q.length === 5 && q.every(num)))) return 'hist'; if (m.van && !(Array.isArray(m.van) && m.van.every(q => q && has(q.id) && nat(q.n) && nat(q.p) && nat(q.got) && q.got <= q.n))) return 'van';
  for (const id in s.folk) { const f = s.folk[id]; if (!Array.isArray(f.mail) || !f.mail.every(q => q && nat(q.id) && typeof q.k === 'string' && (q.coin === undefined || nat(q.coin)) && (q.item === undefined || has(q.item) && nat(q.n) && q.n))) return `mail ${id}`; if (f.bot && !nat(f.house)) return `house ${id}`; } return null;
}
