/* 長夜與寒冬：全鎮共用一處公庫（工匠營地的營火），柴火、燈油、糧食一直在燒，夜裡燒得更兇。
   居民照崗位把貨扛來（haul），玩家拿身上的材料來補（give），守滿一夜的份量有謝禮。
   存量只記「上次算到幾點、那時剩多少」，要用的時候才往前算，離線也一樣。
   w.cold = { at, wood, oil, food, done 這一輪玩家補了幾分, paid 謝禮領了沒, nights 連續守住幾夜, out 這一輪有沒有斷過, last { 居民: 上次扛貨的時間 } } */
const { min, max, floor, hypot, round, abs } = Math, H = 36e5, DAY = 24 * H;
export const KINDS = ['wood', 'oil', 'food'];
const D = w => w.econ.life?.cold;
export const fresh = (C, now) => ({ at: now, ...Object.fromEntries(KINDS.map(k => [k, C.start])), done: 0, paid: false, nights: 0, out: false, last: {} });
/* 公庫就是工匠營地中間那堆營火；取暖的火是地圖上所有火盆與營火 */
export const hearth = w => w.layout.hearth ||= (() => { const [x, n] = w.map.works, l = fires(w).filter(o => o.kind === 'campfire'); return l.sort((a, b) => hypot(a.x - x, a.n - n) - hypot(b.x - x, b.n - n))[0]; })();
export const fires = w => w.layout.fires ||= w.layout.items.filter(o => o.kind === 'campfire' || o.kind === 'brazier');
/* 離天亮／天黑還有多久：{ night, left 毫秒 } */
export function sun(w, at = w.now) { const S = w.map.sun, h = ((at + w.tz * 6e4) % DAY + DAY) % DAY / H, night = h < S.from || h >= S.to; return { night, left: ((night ? S.from : S.to) - h + 24) % 24 * H || 24 * H }; }
export const level = (w, k) => w.cold ? w.cold[k] / D(w).cap : 1;
/* 照現在的燒法，這一樣還能撐幾毫秒 */
export function lasts(w, k) { let t = w.now, v = w.cold[k]; for (let i = 0; i < 12; i++) { const s = sun(w, t), r = rate(w, k, s.night), d = v / r * H; if (d <= s.left) return t + d - w.now; v -= r * s.left / H; t += s.left; } return t - w.now; }
const rate = (w, k, night) => D(w).burn[k][night ? 1 : 0] * (w.sky === 'snow' ? D(w).snow : 1);
/* 往前算到現在。每過一次日出就結算一夜 */
export function settle(w) {
  const c = w.cold; if (!c || w.now <= c.at) return; let t = c.at, dawn = null, dusk = false; while (t < w.now) { const s = sun(w, t), d = min(s.left, w.now - t); for (const k of KINDS) { c[k] = max(0, c[k] - rate(w, k, s.night) * d / H); if (!c[k]) c.out = true; } t += d; if (d < s.left) continue; if (s.night) { c.nights = c.out ? 0 : c.nights + 1; dawn = { ok: !c.out, nights: c.nights }; c.out = false; c.done = 0; c.paid = false; dusk = false; } else dusk = true; }
  c.at = w.now; if (dawn) w.tell('*', { k: 'cold', of: 'dawn', ...dawn }); else if (dusk) w.tell('*', { k: 'cold', of: 'dusk' });
}
const near = (w, e) => { const p = hearth(w); return hypot(e.x - p.x, e.z + p.n) < D(w).reach && !e.mount; };
/* 居民扛一趟：照崗位，只有輪到的人能做，兩趟之間要隔一段時間 */
export function haul(w, e, f) {
  const C = D(w), k = C.duty[e.id]; if (!f.bot || !k) return 'none'; if (!near(w, e)) return 'far'; settle(w); const c = w.cold; if (w.now - (c.last[e.id] ?? -1e15) < C.rest * 6e4) return 'busy'; c.last[e.id] = w.now; c[k] = min(C.cap, c[k] + C.load); return null;
}
/* 玩家補貨：東西燒掉記進總帳，照底價給錢；這一夜補滿份量多給一份謝禮 */
export const room = (w, k, id) => Math.ceil((D(w).cap - w.cold[k]) / D(w).goods[k][id] - 1e-9);
export function give(w, e, f, o) {
  const C = D(w); if (!C || f.bot) return 'none'; const u = Object.hasOwn(C.goods, o.k) && Object.hasOwn(C.goods[o.k], o.id) ? C.goods[o.k][o.id] : 0; if (!u) return 'bad'; if (!near(w, e)) return 'far'; settle(w); const c = w.cold, n = min(o.n, room(w, o.k, o.id)); if (n <= 0) return 'brim'; if (!w.burn(e.id, o.id, n, 'cold')) return 'count';
  c[o.k] = min(C.cap, c[o.k] + n * u); c.done += n * u; const coin = round(w.econ.items[o.id].v * n * C.pay); w.mint(e.id, 'coin', coin, 'cold'); w.tell(e.id, { k: 'cold', of: 'give', kind: o.k, n: n * u, coin }); if (!c.paid && c.done >= C.goal) { c.paid = true; w.mint(e.id, 'coin', C.prize, 'cold'); w.tell(e.id, { k: 'cold', of: 'goal', coin: C.prize }); } return null;
}
/* 身上的寒意 0–1：夜裡在戶外慢慢變冷，靠近火、進屋、喝過熱湯或烤過火就不冷。公庫沒柴，火就不暖 */
export const shelter = (w, e) => !!w.terrain.room(e.x, -e.z, e.y) || w.terrain.ceil(e.x, e.z, e.y) < Infinity;
export function chill(w, e, dt) {
  const C = D(w), v = e.chill || 0; if (!C) return; const warm = e.buffs.stew || e.buffs.warm || shelter(w, e) || w.cold.wood > 0 && fires(w).some(o => abs(o.x - e.x) < C.glow && hypot(o.x - e.x, o.n + e.z) < C.glow); e.chill = warm ? max(0, v - dt / 12) : sun(w).night ? min(1, v + dt / (C.freeze * 60) * (w.sky === 'snow' ? C.snow : 1)) : max(0, v - dt / 120);
}
/* 凍僵的人跑得慢一點 */
export const slow = e => e.chill > .6 ? 1 - (e.chill - .6) / .4 * .12 : 1;
export const sane = (E, c, v = n => Number.isFinite(n) && n >= 0) => { const C = E.life.cold; return !!c && [c.at, c.done, ...KINDS.map(k => c[k])].every(v) && KINDS.every(k => c[k] <= C.cap) && Number.isSafeInteger(c.nights) && c.nights >= 0 && typeof c.paid === 'boolean' && typeof c.out === 'boolean' && !!c.last && Object.entries(c.last).every(([k, t]) => Object.hasOwn(C.duty, k) && v(t)); };
