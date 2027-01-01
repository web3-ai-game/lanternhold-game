/* 指令協定。移動是「目前想往哪走」，每步覆蓋；這裡是一次性的指令，排隊、照順序各做一次，結果用事件回給送的人。
   每條先照欄位表檢查型別與範圍，再進規則；回傳原因代碼，null 代表成功。加指令只加這張表。 */
import * as B from './bag.js';
import * as W from './work.js';
import * as H from './hold.js';
import * as M from './home.js';
import * as K from './mart.js';
import * as X from './errand.js';
import * as C from './cold.js';
export const POSES = ['mine', 'herb', 'fish', 'tap', 'brew', 'chop', 'guard', 'call', 'sweep', 'carry', 'pull'];
export const PROTO = 1, QUEUE = 16;
const int = (lo, hi) => v => Number.isInteger(v) && v >= lo && v <= hi, slot = w => int(0, w.econ.slots - 1), qty = () => int(1, 1e9), who = () => v => typeof v === 'string' && v.length < 32, recipe = w => v => typeof v === 'string' && Object.hasOwn(w.econ.recipes || {}, v), lot = () => int(1, 200), key = t => w => v => typeof v === 'string' && !!w.econ.hold && Object.hasOwn(w.econ.hold[t], v), plot = w => int(0, (w.econ.hold?.plots.length || 0) - 1), num = () => v => Number.isFinite(v) && Math.abs(v) < 1000, idx = () => int(0, 199), piece = w => v => typeof v === 'string' && !!w.econ.home && Object.hasOwn(w.econ.home.items, v), idx2 = () => int(0, 999), col = w => int(0, (w.econ.home?.cols || 1) - 1), look = w => int(0, (w.econ.home?.looks || 1) - 1);
/* 物資箱裡現在有多少：照時間算，不用每步去加，離線也一樣 */
export const stored = (f, now, c, D) => c ? Math.min(H.chestCap(D, f, c), Math.max(0, Math.floor((now - f.cacheAt) / (c.every * 1000)))) : 0;
export const OPS = {
  'bag.move': { need: { from: slot, to: slot }, may: { n: qty }, run: (w, e, f, o) => { const no = B.move(f.bag, w.econ.items, o.from, o.to, o.n); if (!no) w.touch(e.id); return no; } },
  'bag.sort': { run: (w, e, f) => { B.sort(f.bag, w.econ.items); w.touch(e.id); return null; } },
  'bag.drop': { need: { slot }, may: { n: qty }, run: (w, e, f, o) => { const q = f.bag[o.slot]; if (!q) return 'empty'; const n = o.n ?? q.n, id = q.id; if (n > q.n) return 'count'; q.n -= n; if (!q.n) f.bag[o.slot] = null; w.note('gone', 'drop', id, n); w.touch(e.id); return null; } },
  'bag.use': { need: { slot }, run: (w, e, f, o) => { const q = f.bag[o.slot]; if (!q) return 'empty'; const u = w.econ.items[q.id].use; if (!u) return 'nouse'; if (!Object.hasOwn(W.USE, u)) { e.cmd.cast = u; return null; } if (u !== 'glider' && (e.casting || e.fish)) return 'busy'; const id = q.id, no = W.USE[u](w, e); if (no) return no; w.burn(e.id, id, 1, 'use'); w.tell(e.id, { k: 'used', id }); return null; } },
  gather: { need: { node: who }, run: (w, e, f, o) => W.gather(w, e, o) },
  craft: { need: { id: recipe }, may: { n: lot }, run: (w, e, f, o) => W.craft(w, e, o) },
  'order.put': { need: { id: recipe }, may: { n: lot }, run: (w, e, f, o) => W.place(w, e, o) },
  'order.take': { need: { st: who }, run: (w, e, f, o) => W.collect(w, e, o) },
  fish: { run: (w, e) => W.cast(w, e) },
  'rig.take': { run: (w, e) => W.empty(w, e) },
  stop: { run: (w, e) => { e.casting = null; e.fish = null; return null; } },
  give: { need: { to: who }, may: { coin: qty, slot, n: qty }, run: (w, e, f, o) => {
    const t = w.ents.get(o.to), g = w.folk.get(o.to); if (!g || g === f) return 'who'; if (Math.hypot(t.x - e.x, t.z - e.z) > 6) return 'far'; if ((o.coin === undefined) === (o.slot === undefined)) return 'bad';
    if (o.coin !== undefined) { if (f.coin < o.coin) return 'coin'; f.coin -= o.coin; g.coin += o.coin; } else { const q = f.bag[o.slot]; if (!q) return 'empty'; const n = o.n ?? q.n, id = q.id; if (n > q.n) return 'count'; if (!B.add(g.bag, w.econ.items, id, n)) return 'full'; q.n -= n; if (!q.n) f.bag[o.slot] = null; }
    w.touch(e.id); w.touch(o.to); w.tell(o.to, { k: 'gift', from: e.id, coin: o.coin }); return null;
  } },
  /* ── 要塞建設（hold.js）── */
  'plot.open': { need: { i: plot }, run: H.open }, 'plan.buy': { need: { b: key('builds'), lv: () => int(2, 3) }, run: H.plan }, 'build.up': { need: { i: plot }, may: { b: key('builds') }, run: H.raise }, 'build.done': { need: { i: plot }, run: H.finish }, 'build.raze': { need: { i: plot }, run: H.raze },
  'hall.give': { need: { key: who, n: qty }, run: H.donate }, 'site.up': { need: { k: () => v => H.SITES.includes(v) }, run: H.site },
  'crew.post': { need: { who: key('folk'), b: w => v => v === null || key('builds')(w)(v) }, run: H.post }, 'crew.hire': { need: { who: key('folk') }, run: H.recruit },
  'quest.go': { need: { id: key('quests'), crew: w => v => Array.isArray(v) && v.length > 0 && v.length < 4 && v.every(key('folk')(w)) }, run: H.depart }, 'quest.open': { need: { i: idx }, run: H.openChest },
  'shop.sell': { need: { slot }, may: { n: qty }, run: H.sell }, 'shop.buy': { need: { i: idx, id: who, n: lot }, run: H.buy }, 'guest.help': { run: H.help },
  'decor.buy': { need: { id: key('decor') }, run: H.shopDecor }, 'decor.put': { need: { x: num, n: num, yaw: num }, may: { id: key('decor'), i: idx }, run: H.putDecor }, 'decor.take': { need: { i: idx }, run: H.takeDecor },
  /* ── 自家屋子（home.js）── */
  'home.up': { run: M.up }, 'home.dig': { run: M.dig }, 'home.smash': { run: M.smash }, 'lift.go': { need: { f: () => int(0, 6) }, run: M.go }, 'lift.auto': { need: { on: () => v => typeof v === 'boolean' }, run: M.auto },
  'home.buy': { need: { id: piece }, run: M.buy }, 'home.put': { need: { k: () => int(0, 6), u: num, v: num, yaw: num, h: () => v => Number.isFinite(v) && v >= 0 && v < 20 }, may: { id: piece, i: idx2, col }, run: M.put }, 'home.take': { need: { i: idx2 }, run: M.take }, 'home.paint': { need: { i: idx2, col }, run: M.paint },
  'home.save': { need: { i: look }, run: M.save }, 'home.load': { need: { i: look }, run: M.load }, 'home.use': { need: { k: () => v => v === 'bed' || v === 'fire' }, run: M.use }, 'home.title': { need: { id: () => v => v === null || Object.hasOwn(M.TITLES, v) }, run: M.title },
  'home.stow': { need: { box: () => v => v === 'store' || v === 'shelf', slot, out: () => v => typeof v === 'boolean' }, may: { n: qty }, run: M.stow },
  /* ── 市集與鄰居（mart.js）── */
  'ah.list': { need: { slot, h: () => v => v === 12 || v === 24 || v === 48 }, may: { n: qty, bid: qty, buy: qty }, run: K.list }, 'ah.buy': { need: { id: qty }, run: K.buyNow }, 'ah.bid': { need: { id: qty, amt: qty }, run: K.bid }, 'ah.cancel': { need: { id: qty }, run: K.cancel },
  'mail.take': { need: { id: qty }, run: K.takeMail }, 'mail.all': { run: K.takeAll }, 'van.sell': { need: { i: idx, id: who, n: lot }, run: K.vanSell }, 'inn.meal': { run: K.meal },
  say: { need: { line: () => v => typeof v === 'string' && K.LINE.test(v) }, may: { to: who }, run: K.say }, rest: { need: { at: who, i: idx }, run: K.rest },
  /* ── 做事的姿勢 ── 純動作，不產生東西；走動就停，只有搬東西能邊走邊擺 */
  pose: { need: { k: () => v => v === null || POSES.includes(v) }, run: (w, e, f, o) => { if (o.k && (e.casting || e.fish || e.mount || e.rest)) return 'busy'; e.pose = o.k; return null; } },
  /* ── 託付（errand.js）── */
  'errand.take': { need: { id: qty }, run: X.take }, 'errand.give': { need: { id: qty }, run: X.give }, 'errand.meet': { need: { to: who }, run: X.meet },
  /* ── 過冬的公庫（cold.js）── */
  'cold.give': { need: { k: () => v => C.KINDS.includes(v), id: who, n: lot }, run: C.give }, 'cold.haul': { run: C.haul },
  'cache.take': { run: (w, e, f) => {
    const c = w.econ.cache, p = w.map.cache; if (!c || !p) return 'none'; if (Math.hypot(e.x - p.x, e.z + p.n) > c.reach && H.level(f, 'store') < 3) return 'far'; const n = stored(f, w.now, c, w.econ.hold); if (!n) return 'nothing';
    f.cacheAt = n >= H.chestCap(w.econ.hold, f, c) ? w.now : f.cacheAt + n * c.every * 1000; w.mint(e.id, 'supply', n, 'cache'); w.tell(e.id, { k: 'loot', id: 'supply', n }); X.hook(w, e, 'cache'); return null;
  } },
};
/* 收件：不認得的指令、少欄位、型別不對，一律退回，不猜 */
/* 真的執行。沒有自家屋子的人用不了 home.* */
export function run(w, e, o) { const f = w.folk.get(e.id); if (!f.home && o.op.startsWith('home.')) return 'nothome'; if (!w.mart && /^(ah|mail|van|inn)\./.test(o.op)) return 'none'; return OPS[o.op].run(w, e, f, o); }
export function check(w, o) { const d = o && typeof o === 'object' && typeof o.op === 'string' && Object.hasOwn(OPS, o.op) ? OPS[o.op] : null; if (!d) return 'bad'; for (const k in d.need || {}) if (!d.need[k](w)(o[k])) return 'bad'; for (const k in d.may || {}) if (o[k] !== undefined && !d.may[k](w)(o[k])) return 'bad'; return null; }
