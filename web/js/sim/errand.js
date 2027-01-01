/* 託付：居民每天請玩家幫的小忙，加上新手前五步。只用現有的規則與物品；沒做不扣東西，接了沒做完會留到做完為止。
   一件託付 { id, k 模板, by 誰託的, to 要找的人, met 找過的, at 地方, n 要幾個, got 做了幾個, st: open|on|done, coin, furn } */
import { count } from './bag.js';
const { hypot, abs, floor, min } = Math, D = w => w.econ.life?.errand, near = (w, e, id) => { const o = w.ents.get(id); return !!o && hypot(o.x - e.x, o.z - e.z) < D(w).reach && abs(o.y - e.y) < 2; };
export const fresh = () => ({ day: 0, id: 1, list: [], done: 0, first: 0, did: {} });
const get = (f, id, st) => f.errand?.list.find(q => q.id === id && q.st === st);
/* 做到幾分：[現在, 要多少] */
export function part(E, f, q) { const k = E.life.errand.kinds[q.k]; return k.goal === 'bring' ? [min(q.n, count(f.bag, k.item)), q.n] : k.goal === 'craft' ? [min(q.n, q.got, count(f.bag, k.item)), q.n] : k.goal === 'look' ? [q.got, 1] : [q.met.length, q.to.length]; }
export const ready = (E, f, q) => { const [a, b] = part(E, f, q); return q.st === 'on' && a >= b; };
/* 這個人跟玩家之間還有事：等著託付、等著收、等著被找 */
export function wants(w, who, id) { const X = w.folk.get(who)?.errand; if (!X) return false; const s = D(w).first[X.first]; return s?.who === id || X.list.some(q => q.st !== 'done' && (q.by === id || q.st === 'on' && q.to.includes(id) && !q.met.includes(id))); }
/* 材料找得到：接了要這樣東西的託付，同一類的採集點就換長幾處給他（霧天本來會整片都是霧菇）。只換種類，不多長、不送東西 */
const RAW = { iron_bar: 'ore_iron', parchment: 'frostleaf', potion: 'emberroot' };
/* 在不在城牆裡 */
export const within = (R, x, n) => { let c = false; for (let i = 0, j = R.length - 1; i < R.length; j = i++) { const [a, b] = R[i], [p, q] = R[j]; if ((b > n) !== (q > n) && x < (p - a) * (n - b) / (q - b) + a) c = !c; } return c; };
function grow(w, item, want = 7) {
  const N = w.econ.nodes, one = k => { const kind = Object.keys(N).find(n => N[n].item === k); if (!kind) return; const l = Object.keys(w.nodes).filter(id => { const s = w.layout.spots.get(id); return s.on === N[kind].on && !s.deep; }); const town = l.filter(id => { const s = w.layout.spots.get(id); return within(w.map.ring, s.x, s.n); }), fill = (l, want) => { let has = l.filter(id => w.nodes[id].k === kind).length; for (const id of l.filter(id => w.nodes[id].k !== kind)) { if (has >= want) break; w.nodes[id] = { k: kind, n: N[kind].hits }; has++; w.wild++; } }; fill(town, 3); fill(l, want); }; one(item); if (RAW[item]) one(RAW[item]); if (item === 'potion') one('frostleaf');
}
/* 換日：做完的與沒接的收掉，接了的留著，補滿四件。模板、託付的人都不重複 */
export function dawn(w) {
  if (!D(w)) return; const C = D(w), roll = l => l[floor(w.dice.roll('errand') * l.length)];
  for (const [id, f] of w.folk) { const X = f.errand; if (!X || X.day === w.day) continue; const all = [...w.folk.keys()].filter(k => w.folk.get(k).bot); if (!all.length) continue; X.day = w.day; const was = X.list.map(q => q.k); X.list = X.list.filter(q => q.st === 'on');
    while (X.list.length < C.each) { const busy = X.list.map(q => q.by), free = k => C.kinds[k].by.filter(b => w.folk.has(b) && !busy.includes(b)), l = Object.keys(C.kinds).filter(k => !X.list.some(q => q.k === k) && free(k).length); if (!l.length) break; const next = l.filter(k => !was.includes(k)), k = roll(next.length ? next : l), T = C.kinds[k], by = roll(free(k)), to = []; while (to.length < (T.to || 0)) { const l = all.filter(q => q !== by && !to.includes(q)); if (!l.length) break; to.push(roll(l)); } if (T.to && !to.length) break;
      const v = T.item ? w.econ.items[T.item].v * T.n : 0; X.list.push({ id: X.id++, k, by, to, met: [], at: T.goal === 'look' ? roll(Object.keys(C.places)) : null, n: T.n || 1, got: 0, st: 'open', coin: Math.round((T.coin + v * 1.2) / 50) * 50, furn: X.list.some(q => q.furn) ? null : roll(C.furn) }); } w.touch(id); }
}
export function take(w, e, f, o) { const q = get(f, o.id, 'open'); if (!q) return 'gone'; if (!near(w, e, q.by)) return 'far'; q.st = 'on'; const T = D(w).kinds[q.k]; if (T.item) grow(w, T.item); w.touch(e.id); w.tell(e.id, { k: 'errand', of: 'take', q: { ...q } }); return null; }
export function give(w, e, f, o) {
  const q = get(f, o.id, 'on'); if (!q) return 'gone'; if (!near(w, e, q.by)) return 'far'; if (!ready(w.econ, f, q)) return 'notyet'; const T = D(w).kinds[q.k]; if (T.item) w.burn(e.id, T.item, q.n, 'errand'); q.st = 'done'; f.errand.done++; w.mint(e.id, 'coin', q.coin, 'errand'); if (q.furn && f.home) w.mint(e.id, 'm_' + q.furn, 1, 'errand'); w.touch(e.id); w.tell(e.id, { k: 'errand', of: 'done', q: { ...q } }); return null;
}
/* 走到人面前說上話：送到、問到、通知到都算 */
export function meet(w, e, f, o) { if (!near(w, e, o.to)) return 'far'; if (!f.errand) return 'none'; for (const q of f.errand.list) if (q.st === 'on' && q.to.includes(o.to) && !q.met.includes(o.to)) { q.met.push(o.to); w.touch(e.id); step(w, e, f, q); } hook(w, e, 'meet', o.to); return null; }
const step = (w, e, f, q) => w.tell(e.id, { k: 'errand', of: ready(w.econ, f, q) ? 'ready' : 'step', q: { ...q } });
/* 走到地方看一眼 */
export function look(w) { for (const [id, f] of w.folk) for (const q of f.errand?.list || []) if (q.st === 'on' && q.at && !q.got) { const [x, n, r] = D(w).places[q.at], e = w.ents.get(id); if (hypot(e.x - x, e.z + n) < r) { q.got = 1; w.touch(id); step(w, e, f, q); } } }
/* 別的規則做成一件事就來這裡報一聲：採到 get、做好 craft、領物資 cache、喝湯 meal、說話 meet */
export function hook(w, e, k, id = '', n = 1) {
  const f = w.folk.get(e.id), X = f?.errand; if (!X) return; if (k === 'craft') for (const q of X.list) if (q.st === 'on' && D(w).kinds[q.k].goal === 'craft' && D(w).kinds[q.k].item === id && q.got < q.n) { q.got = min(q.n, q.got + n); w.touch(e.id); step(w, e, f, q); }
  const F = D(w).first; if (X.first >= F.length) return; const key = k + (id && '.' + id); X.did[key] = (X.did[key] || 0) + n; w.touch(e.id);
  for (let s; (s = F[X.first]) && step1(X, s) >= (s.n || 1);) { X.first++; if (F[X.first]?.item) grow(w, F[X.first].item); w.mint(e.id, 'coin', s.coin, 'errand'); const end = X.first === F.length; if (end && f.home) w.mint(e.id, 'm_' + D(w).last, 1, 'errand'); w.tell(e.id, { k: 'errand', of: end ? 'first' : 'next', i: X.first, coin: s.coin, ...(end ? { furn: D(w).last } : {}) }); }
}
/* 新手這一步做了多少 */
export const step1 = (X, s) => X.did[s.k + (s.who || s.item ? '.' + (s.who || s.item) : '')] || 0;
/* 存檔檢查 */
export const sane = (E, X) => { const C = E.life.errand, nat = v => Number.isSafeInteger(v) && v >= 0, R = id => E.life.roster.some(r => r.id === id), ids = l => Array.isArray(l) && l.every(R); return !!X && [X.day, X.id, X.done, X.first].every(nat) && !!X.did && Object.values(X.did).every(nat) && Array.isArray(X.list) && X.list.every(q => q && nat(q.id) && Object.hasOwn(C.kinds, q.k) && R(q.by) && ids(q.to) && ids(q.met) && (q.at === null || Object.hasOwn(C.places, q.at)) && nat(q.n) && nat(q.got) && nat(q.coin) && ['open', 'on', 'done'].includes(q.st) && (q.furn === null || Object.hasOwn(E.home.items, q.furn))); };
