/* 要塞建設：地塊、建築、大廳與固定地點、追隨者、任務桌、訪客與買賣、戶外擺設。指令從 ops.js 進來。
   大廳、固定地點、訪客是大家共用的（world.town）；地塊、追隨者、任務、擺設各人一份（folk 裡）。
   時間到了沒，一律用時間戳算，離線照走。 */
import { plotRoom } from './rooms.js';
import { count, take, add } from './bag.js';
import * as M from './home.js';
const { hypot, floor, min, max, round, sin, cos, abs } = Math;
const roll = (w, k) => w.dice.roll(k), any = (w, k, l) => l[floor(roll(w, k) * l.length)];
export const WARD = 1, SITES = ['mine', 'herb', 'fish'];
/* ── 新存檔 ── */
export const fresh = H => ({ plots: H.plots.map(p => ({ open: !p.coin && !p.supply, b: null, lv: 0, up: null })), plans: {}, crew: Object.fromEntries(H.start.map(k => [k, { lv: 1, xp: 0, post: null }])), board: [...H.first], runs: [], guests: [], hired: 0, decor: { own: {}, set: [] }, stall: [], met: 0 });
export const town = () => ({ lv: 1, fund: {}, by: {}, sites: { mine: 1, herb: 1, fish: 1 }, work: null, visit: null });
/* ── 查詢 ── 畫面與規則共用 */
export const plotOf = (f, b) => f.plots?.find(p => p.b === b && p.lv > 0) || null;
export const level = (f, b) => plotOf(f, b)?.lv || 0;
/* 有沒有派對行的人駐在那棟 */
export const posted = (H, f, b) => Object.entries(f.crew || {}).some(([k, c]) => c.post === b && H.folk[k].trade === b);
const eff = (H, f, b, key) => { const l = level(f, b); return l ? H.builds[b][key][l - 1] : 0; };
export const crewMax = (H, f) => H.crew + eff(H, f, 'barracks', 'crew');
export const partyMax = (H, f) => H.party + eff(H, f, 'barracks', 'party');
export const rideK = (H, f) => { const l = eff(H, f, 'stable', 'speed'); return 1 + l + (l && posted(H, f, 'stable') ? .04 : 0); };
export const chestCap = (H, f, c) => { const l = H ? eff(H, f, 'store', 'cap') : 0; return c.cap + l + (l && posted(H, f, 'store') ? 250 : 0); };
/* 自家工坊對工單的加成：更快、排得更長、送得更多 */
export function shopOf(H, f, st) { const b = H && Object.keys(H.builds).find(k => H.builds[k].st === st), l = b ? level(f, b) : 0; if (!l) return { fast: 1, list: 0, bonus: 0, lv: 0 }; return { fast: 1 - H.shop.fast[l - 1] - (posted(H, f, b) ? .1 : 0), list: H.shop.list[l - 1], bonus: H.shop.bonus[l - 1], lv: l, out: H.builds[b].out?.[l - 1] || 0 }; }
export const myPlots = w => w.layout.mine;
const front = p => [p.door[0], p.door[1]];
/* 站在自家哪棟的門口 */
export function atDoor(w, e, f, b) { const i = f.plots?.findIndex(p => p.b === b && p.lv > 0); if (!(i >= 0)) return null; const p = myPlots(w)[i], [x, n] = front(p); return hypot(e.x - x, e.z + n) < 4 ? { x: p.x, n: p.n, yaw: p.yaw, plot: i } : null; }
const nearPlot = (w, e, i) => { const p = myPlots(w)[i], a = e.x - p.x, b = -e.z - p.n; return max(abs(a * p.c + b * p.s) - p.w / 2, abs(b * p.c - a * p.s) - p.d / 2) < 5; };
const inFort = (w, e) => { const F = w.map.fort; return e.x > F[0] && e.x < F[2] && -e.z > F[1] && -e.z < F[3]; };
/* ── 付錢 ── 全部夠才扣 */
export function lack(f, c) { if (f.coin < (c.coin || 0)) return 'coin'; if (f.supply < (c.supply || 0)) return 'supply'; for (const k in c.items || {}) if (count(f.bag, k) < c.items[k]) return 'mats'; return null; }
function pay(w, id, c, why) { const f = w.folk.get(id), no = lack(f, c); if (no) return no; if (c.coin) w.burn(id, 'coin', c.coin, why); if (c.supply) w.burn(id, 'supply', c.supply, why); for (const k in c.items || {}) w.burn(id, k, c.items[k], why); return null; }
/* ── 地塊與建築 ── */
export function open(w, e, f, o) { const H = w.econ.hold, p = f.plots[o.i], d = H.plots[o.i]; if (!inFort(w, e)) return 'far'; if (p.open) return 'same'; if (w.town.lv < d.hall) return 'hall'; const no = pay(w, e.id, d, 'plot'); if (no) return no; p.open = true; shape(w); w.tell('*', { k: 'fx', id: 'plot', i: o.i }); return null; }
export function plan(w, e, f, o) { const H = w.econ.hold, k = f.plans[o.b] || 1; if (o.lv !== k + 1) return 'plan'; if (w.town.lv < o.lv) return 'hall'; const no = pay(w, e.id, { coin: H.builds[o.b].up[o.lv - 1].plan }, 'plan'); if (no) return no; f.plans[o.b] = o.lv; return null; }
export function raise(w, e, f, o) {
  const H = w.econ.hold, p = f.plots[o.i]; if (!inFort(w, e)) return 'far'; if (!p.open) return 'locked'; if (p.up) return 'busyplot'; const b = p.b || o.b; if (!b) return 'bad'; if (p.b && o.b && o.b !== p.b) return 'taken'; const d = H.builds[b], to = p.lv + 1; if (d.size !== myPlots(w)[o.i].size) return 'size'; if (!p.b && f.plots.some(q => q.b === b)) return 'twice'; if (to > 3) return 'max'; if (to > (f.plans[b] || 1)) return 'plan'; if (w.town.lv < to) return 'hall';
  const no = pay(w, e.id, d.up[to - 1], 'build'); if (no) return no; p.b = b; p.up = { to, at: w.now, end: w.now + d.up[to - 1].t * 1000 }; shape(w); w.tell('*', { k: 'fx', id: 'plot', i: o.i }); return null;
}
/* 完工要走到地塊旁親手揭幕 */
export function finish(w, e, f, o) { const p = f.plots[o.i]; if (!p.up) return 'nothing'; if (w.now < p.up.end) return 'wait'; if (!nearPlot(w, e, o.i)) return 'far'; p.lv = p.up.to; p.up = null; shape(w); w.touch(e.id); w.tell('*', { k: 'fx', id: 'built', i: o.i }); w.tell(e.id, { k: 'built', b: p.b, lv: p.lv }); return null; }
export function raze(w, e, f, o) { const p = f.plots[o.i], H = w.econ.hold; if (!p.b) return 'nothing'; if (!nearPlot(w, e, o.i)) return 'far'; const st = H.builds[p.b].st; if (st === 'saw' && f.jobs.saw?.length) return 'jobs'; for (const c of Object.values(f.crew)) if (c.post === p.b) c.post = null; Object.assign(p, { b: null, lv: 0, up: null }); shape(w); w.touch(e.id); return null; }
/* ── 大廳：八個人往同一個箱子捐 ── */
export const need = (H, T) => { const c = H.hall[T.lv + 1]; return c ? { coin: c.coin, supply: c.supply, ...c.items } : null; };
export function donate(w, e, f, o) {
  const H = w.econ.hold, T = w.town, N = need(H, T), p = w.layout.hallDoor; if (!N) return 'max'; if (hypot(e.x - p.x, e.z + p.n) > 6) return 'far'; if (!Object.hasOwn(N, o.key)) return 'bad'; const left = N[o.key] - (T.fund[o.key] || 0); if (left <= 0) return 'enough'; const have = o.key === 'coin' || o.key === 'supply' ? f[o.key] : count(f.bag, o.key), n = min(o.n, left, have); if (!n) return o.key === 'coin' ? 'coin' : o.key === 'supply' ? 'supply' : 'mats';
  w.burn(e.id, o.key, n, 'hall'); T.fund[o.key] = (T.fund[o.key] || 0) + n; const by = T.by[e.id] ||= {}; by[o.key] = (by[o.key] || 0) + n; w.townRev++;
  if (Object.keys(N).every(k => (T.fund[k] || 0) >= N[k])) { T.lv++; T.fund = {}; T.by = {}; shape(w); w.tell('*', { k: 'hall', lv: T.lv }); w.tell('*', { k: 'fx', id: 'hall' }); const g = H.gift[T.lv]; for (const [id, q] of w.folk) { if (g && !q.crew[g]) q.crew[g] = { lv: T.lv * 2 - 1, xp: 0, post: null }; w.touch(id); if (g) w.tell(id, { k: 'folk', id: g }); fill(w, q); } } return null;
}
/* 固定地點：礦坑、藥草園、釣魚小屋。一次只修一處，時間到自動完成 */
export function site(w, e, f, o) { const H = w.econ.hold, T = w.town, to = T.sites[o.k] + 1; if (!inFort(w, e)) return 'far'; if (to > 3) return 'max'; if (T.work) return 'busysite'; if (T.lv < to) return 'hall'; const no = pay(w, e.id, H.sites.up[to], 'site'); if (no) return no; T.work = { k: o.k, end: w.now + H.sites.up[to].t * 1000 }; w.at(T.work.end, 'site'); w.townRev++; return null; }
export function siteDone(w) { const T = w.town; if (!T.work) return; T.sites[T.work.k] = min(3, T.sites[T.work.k] + 1); w.tell('*', { k: 'site', id: T.work.k, lv: T.sites[T.work.k] }); T.work = null; shape(w); }
/* ── 追隨者 ── */
export const away = (f, k) => f.runs.some(r => r.crew.includes(k));
export function post(w, e, f, o) { const c = f.crew[o.who]; if (!c) return 'bad'; if (away(f, o.who)) return 'away'; if (o.b === null) { c.post = null; w.touch(e.id); return null; } if (!level(f, o.b)) return 'nobuild'; for (const q of Object.values(f.crew)) if (q.post === o.b) q.post = null; c.post = o.b; w.touch(e.id); return null; }
function hire(w, id, k, lv = 1) { const f = w.folk.get(id); if (f.crew[k] || Object.keys(f.crew).length >= crewMax(w.econ.hold, f)) return false; f.crew[k] = { lv, xp: 0, post: null }; w.touch(id); w.tell(id, { k: 'folk', id: k }); return true; }
export const fee = (H, k) => 800 * (H.folk[k].q - 1) ** 2;
export function recruit(w, e, f, o) { const H = w.econ.hold; if (!atDoor(w, e, f, 'inn')) return 'far'; if (!f.guests.includes(o.who)) return 'gone'; if (f.hired === w.day) return 'today'; if (Object.keys(f.crew).length >= crewMax(H, f)) return 'crew'; const no = pay(w, e.id, { coin: fee(H, o.who) }, 'hire'); if (no) return no; f.guests = f.guests.filter(k => k !== o.who); f.hired = w.day; hire(w, e.id, o.who, min(H.cap, 1 + 2 * (level(f, 'inn') - 1))); return null; }
/* ── 任務桌 ──
   成功率：等級夠不夠佔五十、威脅有沒有人對付佔五十，再加品質、特長、兵營 */
export function odds(H, f, id, crew) {
  const q = H.quests[id]; if (!crew.length) return 0; let s = 0, used = new Set(); for (const k of crew) { const c = f.crew[k]; s += 50 / q.size * min(1.1, (c.lv + 3) / (q.lv + 3)) + 2 * (H.folk[k].q - 2) + (H.folk[k].trait === 'hardy' ? H.trait.hardy / q.size : 0); }
  /* 一個人一種本事只擋一個威脅 */
  const left = [...q.th]; for (const k of crew) for (const c of H.folk[k].c) { const i = left.indexOf(c); if (i >= 0 && !used.has(k + c)) { left.splice(i, 1); used.add(k + c); } } s += 50 * (q.th.length - left.length) / q.th.length; if (posted(H, f, 'barracks')) s += 5; return max(5, min(100, round(s)));
}
export const met = (H, f, id, crew) => { const l = [...H.quests[id].th]; return H.quests[id].th.map(t => { const i = crew.findIndex(k => H.folk[k].c.includes(t)); return i >= 0 && l.includes(t); }); };
export const lasts = (H, id, crew) => round(H.quests[id].t * (crew.some(k => H.folk[k].trait === 'swift') ? 1 - H.trait.swift : 1));
export function depart(w, e, f, o) {
  const H = w.econ.hold, q = H.quests[o.id], p = w.layout.table; if (hypot(e.x - p.x, e.z + p.n) > 4.2) return 'far'; if (!f.board.includes(o.id)) return 'gone'; if (f.runs.length >= partyMax(H, f)) return 'party'; const c = o.crew; if (!c.length || c.length > q.size || new Set(c).size !== c.length) return 'bad'; for (const k of c) { if (!f.crew[k]) return 'bad'; if (away(f, k)) return 'away'; }
  for (const k of c) f.crew[k].post = null; f.board = f.board.filter(k => k !== o.id); f.runs.push({ id: o.id, crew: [...c], t0: w.now, end: w.now + lasts(H, o.id, c) * 1000, p: odds(H, f, o.id, c) }); w.touch(e.id); return null;
}
/* 開箱：回來才擲骰。失敗只是沒獎品，人照樣長經驗、不會受傷 */
export function openChest(w, e, f, o) {
  const H = w.econ.hold, r = f.runs[o.i], p = w.layout.table; if (!r) return 'bad'; if (hypot(e.x - p.x, e.z + p.n) > 4.2) return 'far'; if (w.now < r.end) return 'wait'; const q = H.quests[r.id], ok = r.won ??= roll(w, 'quest') * 100 < r.p, T = k => r.crew.some(c => H.folk[c].trait === k), got = { coin: 0, supply: 0, items: {}, xp: (60 + 40 * q.lv) * (ok ? 1 : .5) * (T('mentor') ? 1 + H.trait.mentor : 1), lv: [], folk: null, decor: null };
  if (ok) { const b = f.bag.map(v => v && { ...v }); for (const k in q.items) if (!add(b, w.econ.items, k, q.items[k])) return 'full'; got.coin = round(q.coin * (T('lucky') ? 1 + H.trait.lucky : 1)); got.supply = q.supply; got.items = q.items; w.mint(e.id, 'coin', got.coin, 'quest'); w.mint(e.id, 'supply', got.supply, 'quest'); for (const k in q.items) w.mint(e.id, k, q.items[k], 'quest'); if (q.decor && roll(w, 'quest') < .6) { got.decor = q.decor; w.mint(e.id, 'd_' + q.decor, 1, 'quest'); } if (q.folk && !f.crew[q.folk] && roll(w, 'quest') < .5 && hire(w, e.id, q.folk, max(1, q.lv - 1))) got.folk = q.folk; }
  for (const k of r.crew) { const c = f.crew[k]; c.xp += round(got.xp); while (c.lv < H.cap && c.xp >= H.xp * c.lv) { c.xp -= H.xp * c.lv; c.lv++; got.lv.push([k, c.lv]); } if (c.lv >= H.cap) c.xp = 0; } f.runs.splice(o.i, 1); w.touch(e.id); w.tell(e.id, { k: 'chest', quest: r.id, ok, ...got, xp: round(got.xp) }); w.tell('*', { k: 'fx', id: 'chest', ok }); return null;
}
/* 任務板：缺了就補，挑跟目前隊伍等級差不多的 */
export function fill(w, f) { const H = w.econ.hold, l = Object.values(f.crew).map(c => c.lv).sort((a, b) => b - a), top = l.slice(0, 3).reduce((a, b) => a + b, 0) / min(3, l.length || 1), n = H.board[w.town.lv - 1]; while (f.board.length < n) { const L = Object.keys(H.quests).filter(k => !f.board.includes(k) && !f.runs.some(r => r.id === k)).map(k => [k, H.quests[k].lv]), ok = L.filter(([, v]) => v <= top + 2.5 && v >= top - 5), s = ok.length ? ok : L.sort((a, b) => a[1] - b[1]).slice(0, 3); if (!s.length) break; f.board.push(any(w, 'quest', s)[0]); } }
/* ── 訪客與買賣 ── */
const stock = (w, l, n, ask) => { const p = [...l], o = []; while (o.length < n && p.length) { const id = p.splice(floor(roll(w, 'visit') * p.length), 1)[0], v = w.econ.items[id].v; o.push({ id, n: v > 300 ? 2 : v > 100 ? 5 : 12, p: max(1, round(v * ask * (.9 + roll(w, 'visit') * .2))) }); } return o; };
export function dawn(w) {
  const H = w.econ.hold; if (!H) return; const T = w.town, k = any(w, 'visit', Object.keys(H.visits).filter(k => k !== T.visit?.k)), v = H.visits[k]; T.visit = v.goods ? { k, goods: stock(w, v.goods, 5, H.deal.ask) } : { k, ask: any(w, 'visit', v.ask) }; w.townRev++;
  for (const [id, f] of w.folk) { const inn = level(f, 'inn'), tr = level(f, 'trade'); f.guests = []; if (inn) { const l = Object.keys(H.folk).filter(q => !f.crew[q] && H.folk[q].q <= 1 + inn); for (let i = 0; i < inn + 1 + posted(H, f, 'inn') && l.length; i++) f.guests.push(l.splice(floor(roll(w, 'visit') * l.length), 1)[0]); } f.stall = tr ? stock(w, Object.keys(w.econ.items).filter(q => !['boot', 'idol', 'rig', 'glider'].includes(q)), 3 + tr * 2, H.builds.trade.ask[tr - 1]) : []; fill(w, f); w.touch(id); }
}
const guestAt = (w, e) => { const p = w.layout.guest; return hypot(e.x - p.x, e.z + p.n) < 4; };
/* 你站在哪個櫃檯前：訪客或自家交易站 */
export function desk(w, e, f) { const H = w.econ.hold, T = w.town, l = level(f, 'trade'); if (guestAt(w, e) && T.visit?.goods) return { goods: T.visit.goods, pay: H.deal.pay }; if (l && atDoor(w, e, f, 'trade')) return { goods: f.stall, pay: H.builds.trade.pay[l - 1] + (posted(H, f, 'trade') ? .05 : 0) }; return null; }
export const worth = (E, id, n, k) => max(1, floor(E.items[id].v * n * k));
export function sell(w, e, f, o) { const d = desk(w, e, f), q = f.bag[o.slot]; if (!d) return 'far'; if (!q) return 'empty'; const n = o.n ?? q.n, id = q.id; if (n > q.n) return 'count'; q.n -= n; if (!q.n) f.bag[o.slot] = null; w.note('gone', 'sell', id, n); const c = worth(w.econ, id, n, d.pay); w.mint(e.id, 'coin', c, 'sell'); w.tell(e.id, { k: 'loot', id: 'coin', n: c }); return null; }
export function buy(w, e, f, o) { const d = desk(w, e, f), g = d?.goods[o.i]; if (!d) return 'far'; if (!g || g.id !== o.id) return 'gone'; if (o.n > g.n) return 'count'; const c = g.p * o.n; if (f.coin < c) return 'coin'; if (!w.mint(e.id, g.id, o.n, 'buy')) return 'full'; w.burn(e.id, 'coin', c, 'buy'); g.n -= o.n; if (d.goods === w.town.visit?.goods) w.townRev++; w.tell(e.id, { k: 'loot', id: g.id, n: o.n }); return null; }
/* 需要幫忙的旅人：給了東西就回禮，一天一次 */
export function help(w, e, f) { const H = w.econ.hold, v = w.town.visit; if (!guestAt(w, e)) return 'far'; if (!v?.ask) return 'gone'; if (f.met === w.day) return 'today'; const V = H.visits[v.k], no = pay(w, e.id, { items: { [v.ask[0]]: v.ask[1] } }, 'help'); if (no) return no; f.met = w.day; w.mint(e.id, 'coin', V.coin, 'help'); w.mint(e.id, 'supply', V.supply, 'help'); w.mint(e.id, 'd_' + V.decor, 1, 'help'); w.tell(e.id, { k: 'loot', id: 'coin', n: V.coin }); w.tell(e.id, { k: 'loot', id: 'd_' + V.decor, n: 1 }); return null; }
/* ── 戶外擺設 ── */
export function shopDecor(w, e, f, o) { const H = w.econ.hold, d = H.decor[o.id]; if (d.from) return 'noshop'; if (w.town.lv < d.hall) return 'hall'; const no = pay(w, e.id, d, 'decor'); if (no) return no; w.mint(e.id, 'd_' + o.id, 1, 'decor'); return null; }
/* 能不能擺：自己那一區、離路與門口有空、地不能太陡、不壓到人與別的東西。skip 是正在移動的那一件 */
export function fits(w, f, id, x, n, yaw, skip = -1, who = null) {
  const T = w.terrain, L = w.layout, C = L.yard, R = L.reach(id), y = T.height(x, -n); if (hypot(x - C[0], n - C[1]) > w.econ.hold.area) return 'yard'; if (L.road(x, n) < .1 + R * .7) return 'road'; for (const p of L.mine) { if (hypot(x - p.door[0], n - p.door[1]) < 1.5 + R) return 'door'; const a = x - p.x, b = n - p.n; if (max(abs(a * p.c + b * p.s) - p.w / 2, abs(b * p.c - a * p.s) - p.d / 2) < R * .8) return 'onplot'; }
  if (T.room(x, n)) return 'spot'; const g = max(.25, R * .92); if (!T.free(x, -n, g, y, skip < 0 ? null : `d${skip}`)) return 'spot'; for (let i = 0; i < 8; i++) if (abs(T.height(x + cos(i * .785) * R, -n - sin(i * .785) * R) - y) > .16 + R * .30) return 'slope'; for (const e of w.ents.values()) if (e !== who && hypot(e.x - x, e.z + n) < R + e.rad + .1) return 'spot'; if (who && hypot(who.x - x, who.z + n) < R + who.rad + .1) return 'self'; return null;
}
const MAXSET = 80;
export function putDecor(w, e, f, o) { const D = f.decor, old = o.i === undefined ? null : D.set[o.i]; if (o.i !== undefined && !old) return 'bad'; const id = old ? old.id : o.id; if (!id) return 'bad'; if (!old && !D.own[id]) return 'nodecor'; if (!old && D.set.length >= MAXSET) return 'many'; if (hypot(e.x - o.x, e.z + o.n) > 16) return 'far'; const no = fits(w, f, id, o.x, o.n, o.yaw, old ? o.i : -1, e); if (no) return no; const q = { id, x: round(o.x * 100) / 100 + 0, n: round(o.n * 100) / 100 + 0, yaw: round(o.yaw * 1000) / 1000 + 0 }; if (old) D.set[o.i] = q; else { if (!--D.own[id]) delete D.own[id]; D.set.push(q); } shape(w); w.touch(e.id); return null; }
export function takeDecor(w, e, f, o) { const D = f.decor, q = D.set[o.i]; if (!q) return 'bad'; if (hypot(e.x - q.x, e.z + q.n) > 16) return 'far'; D.set.splice(o.i, 1); D.own[q.id] = (D.own[q.id] || 0) + 1; shape(w); w.touch(e.id); return null; }
/* ── 會變的擋路物 ── 建築、擺設、大廳升級加上的東西。世界與畫面兩邊各自照同一份狀態排 */
export function solids(terrain, layout, T, f) {
  const D = terrain.dyn; D.clear(); const put = (k, kind, x, n, yaw, s, R) => { const l = layout.shape(kind, x, n, yaw, s); if (l.length) D.set(k, { x, n, R: R ?? layout.reach(kind) * s, l }); };
  layout.mine.forEach((p, i) => { const q = f?.plots?.[i], k = q && look(q, p.size); if (!k) return; const at = [p.x - p.s * .3, p.n + p.c * .3, p.yaw]; put('p' + i, k.kind, ...at, k.s, 11); if (k.lv > 1) put('p' + i + 'b', 'u2_' + k.add, ...at, k.s, 11); if (k.lv > 2) put('p' + i + 'c', 'u3_' + k.add, ...at, k.s, 11); if (k.scaf) put('p' + i + 's', k.scaf, ...at, 1, 11); });
  /* 蓋好的（包含正在升級的）都走得進去；同一棟沒變就留著，擺設不用重排 */
  if (terrain.rooms.size) { const old = new Map(terrain.mine.map(r => [r.key, r])); terrain.mine.length = 0; layout.mine.forEach((p, i) => { const q = f?.plots?.[i], k = q && look(q, p.size); if (!k?.lv) return; const x = p.x - p.s * .3, n = p.n + p.c * .3, key = i + k.add + k.lv; let r = old.get(key); if (!r) { r = plotRoom(terrain.map, i, p, k, x, n, terrain.bare(x, -n) - .03); r.key = key; } terrain.mine.push(r); }); }
  (f?.decor?.set || []).forEach((q, i) => put('d' + i, q.id, q.x, q.n, q.yaw, 1)); layout.grades.forEach((o, i) => { if (o.lv <= T.lv && !o.air) put('g' + i, o.kind, o.x, o.n, o.yaw, o.s); });
}
const BODY = { barracks: ['barracks', .95], stable: ['barn', .93], inn: ['inn', .9], trade: ['shop', 1], store: ['store', 1], ench: ['mage', 1] };
/* 這塊地現在長什麼樣：圍樁空地、工地（新蓋的）、或哪一棟第幾級（升級中多一座鷹架） */
export function look(q, size) { const Z = (size || 's').toUpperCase(); if (!q.b) return { kind: 'h_lot' + Z, s: 1, lot: true }; if (!q.lv) return { kind: 'site' + Z, s: 1, site: true }; const [kind, s] = BODY[q.b] || ['h_' + q.b, 1]; return { kind, s, lv: q.lv, add: q.b, scaf: q.up ? 'h_scaf' + Z : null }; }
export function shape(w) { w.townRev++; const f = w.folk.get('player'); if (!f) return; solids(w.terrain, w.layout, w.town, f); M.solids(w.terrain, w.econ.home, f.home); }
