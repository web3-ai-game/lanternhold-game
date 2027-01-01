/* 存檔格式：外層 { game, v, at, sum, state }。讀檔順序：認格式 → 對校驗碼 → 舊版逐版升級 → 逐欄檢查 → 對總帳。
   任何一關不過就丟出原因代碼，不猜、不修、不蓋掉原檔。 */
import { skills, PROS } from './work.js';
import { fresh, town } from './hold.js';
import * as M from './home.js';
import * as K from './mart.js';
import * as X from './errand.js';
import * as C from './cold.js';
import { POSES } from './ops.js';
export const GAME = 'lanternhold', V = 7;
/* 升級表：MIG[n] 把第 n 版的 state 改成第 n+1 版 */
export const MIG = {
  /* 1 → 2（M3）：加上專業技能、工單、採礦機、狀態。採集點留空，讀進來時會照當天重長一次 */
  1: s => { for (const f of Object.values(s.folk || {})) Object.assign(f, { skill: skills(), jobs: {}, rig: null }); for (const e of s.ents || []) Object.assign(e, { buffs: {}, fish: null, glide: false, dye: null, glyph: null }); return { ...s, sky: 'clear', nodes: null }; },
  /* 2 → 3（M4）：加上大廳、地塊、追隨者、任務、擺設。採集點多了倒木，當天重長一次 */
  2: (s, E) => { for (const f of Object.values(s.folk || {})) Object.assign(f, fresh(E.hold)); return { ...s, nodes: null, town: town() }; },
  /* 3 → 4（M4.5）：每人一間屋子與起手家具（同時記進總帳）、升降板。升降板停在一樓，高度讀檔時對上 */
  3: (s, E) => { for (const f of Object.values(s.folk || {})) { f.home = M.fresh(E.home); M.gift(E.home, (k, n) => { const b = s.book.made.start ||= {}; b[k] = (b[k] || 0) + n; }); } return { ...s, lift: M.newLift(0) }; },
  /* 4 → 5（M5）：市場與每人一個信箱。居民由主持人照名冊補進來 */
  4: s => { for (const f of Object.values(s.folk || {})) f.mail = []; return { ...s, mart: K.fresh() }; },
  /* 5 → 6（v1）：每日託付。玩過的人不用再走新手五步 */
  5: (s, E) => { for (const f of Object.values(s.folk || {})) if (!f.bot) f.errand = { ...X.fresh(), first: E.life.errand.first.length }; return s; },
  /* 6 → 7（寒冬）：全鎮的公庫，從起始存量開始 */
  6: (s, E) => ({ ...s, cold: C.fresh(E.life.cold, s.now) }),
};
const canon = v => Array.isArray(v) ? `[${v.map(canon).join()}]` : v && typeof v === 'object' ? `{${Object.keys(v).sort().map(k => JSON.stringify(k) + ':' + canon(v[k])).join()}}` : JSON.stringify(v) ?? 'null';
/* 內容指紋：欄位順序不影響。用來比對兩個世界、抓檔案損壞；不是防作弊 */
export function digest(o) { let a = 0xdeadbeef, b = 0x41c6ce57; const s = canon(o); for (let i = 0; i < s.length; i++) { const c = s.charCodeAt(i); a = Math.imul(a ^ c, 2654435761); b = Math.imul(b ^ c, 1597334677); } a = Math.imul(a ^ a >>> 16, 2246822507) ^ Math.imul(b ^ b >>> 13, 3266489909); b = Math.imul(b ^ b >>> 16, 2246822507) ^ Math.imul(a ^ a >>> 13, 3266489909); return (b >>> 0).toString(16).padStart(8, '0') + (a >>> 0).toString(16).padStart(8, '0'); }
export const pack = (state, at) => JSON.stringify({ game: GAME, v: V, at, sum: digest(state), state });
export class SaveError extends Error { constructor(code, info) { super(info ? `${code}: ${info}` : code); this.code = code; } }
export function unpack(text, econ, mig = MIG, v = V) {
  let o; try { o = JSON.parse(text); } catch { throw new SaveError('broken'); } if (!o || o.game !== GAME || !Number.isInteger(o.v) || o.v < 1 || !o.state) throw new SaveError('alien'); if (o.v > v) throw new SaveError('newer'); if (digest(o.state) !== o.sum) throw new SaveError('broken');
  let s = o.state; for (let k = o.v; k < v; k++) { if (!mig[k]) throw new SaveError('old', k); s = mig[k](s, econ); } const no = inspect(s, econ); if (no) throw new SaveError('broken', no); return { state: s, at: o.at };
}
const num = Number.isFinite, nat = v => Number.isSafeInteger(v) && v >= 0;
/* 逐欄檢查，回傳第一個不對的地方 */
export function inspect(s, econ) {
  if (![s.tick, s.frac, s.day, s.seed].every(nat) || ![s.now, s.t0, s.tz].every(num)) return 'clock'; if (!s.dice || !Object.values(s.dice).every(nat)) return 'dice'; if (!Array.isArray(s.sched) || !s.sched.every((q, i) => q && num(q.at) && typeof q.k === 'string' && (!i || q.at >= s.sched[i - 1].at))) return 'sched'; if (s.nodes && !(Object.hasOwn(econ.sky || { clear: 1 }, s.sky) && Object.values(s.nodes).every(q => q && nat(q.n) && q.n)) || s.nodes === undefined) return 'nodes';
  if (!Array.isArray(s.ents) || !s.ents.length || !s.ents.every(e => e && typeof e.id === 'string' && ['x', 'y', 'z', 'vx', 'vy', 'vz', 'yaw', 'rad', 'hp', 'rage', 'gcd', 'dist', 'run', 'walk', 'turn'].every(k => num(e[k])) && (e.chill === undefined || num(e.chill) && e.chill >= 0 && e.chill <= 1) && Math.hypot(e.x, e.z) < 1000 && e.cds && Object.values(e.cds).every(num) && e.buffs && Object.values(e.buffs).every(num) && (e.pose === undefined || e.pose === null || POSES.includes(e.pose)) && e.cmd && Array.isArray(e.ops) && (!e.fish || ['x', 'n', 't', 'at', 'ten', 'got', 'tug', 'next'].every(k => num(e.fish[k]))))) return 'ents'; if (new Set(s.ents.map(e => e.id)).size !== s.ents.length || !['player', 'deer'].every(k => s.ents.some(e => e.id === k))) return 'ents';
  const sum = {}, inc = (k, n) => { sum[k] = (sum[k] || 0) + n; }; if (!s.folk?.player || !s.book?.made || !s.book.gone) return 'folk';
  for (const id in s.folk) { const f = s.folk[id]; if (!s.ents.some(e => e.id === id) || !nat(f.coin) || !nat(f.supply) || !num(f.cacheAt) || !Array.isArray(f.bag) || f.bag.length !== econ.slots) return `folk ${id}`; if (!f.skill || !PROS.every(p => nat(f.skill[p]) && f.skill[p] <= (econ.cap || 100)) || !f.jobs || f.rig && !(['x', 'n', 'yaw', 'at'].every(k => num(f.rig[k])) && nat(f.rig.got))) return `skill ${id}`; for (const l of Object.values(f.jobs)) if (!Array.isArray(l) || !l.every(j => j && Object.hasOwn(econ.recipes || {}, j.id) && nat(j.n) && nat(j.got) && num(j.t0) && j.t > 0)) return `jobs ${id}`; const no = econ.hold && holdings(econ, s, f); if (no) return `${no} ${id}`; if (f.decor) for (const [k, n] of [...Object.entries(f.decor.own), ...f.decor.set.map(q => [q.id, 1])]) inc('d_' + k, n); if (econ.home && !f.bot) { if (!M.sane(econ, f.home) || !M.saneLift(s.lift)) return `home ${id}`; for (const [k, n] of M.pieces(f.home)) inc('m_' + k, n); for (const q of M.held(f.home)) inc(q.id, q.n); } inc('coin', f.coin); inc('supply', f.supply); for (const q of f.bag) { if (q === null) continue; if (!q || !Object.hasOwn(econ.items, q.id) || !nat(q.n) || !q.n || q.n > econ.items[q.id].stack) return `bag ${id}`; inc(q.id, q.n); } }
  if (econ.life && !X.sane(econ, s.folk.player.errand)) return 'errand'; if (econ.life && !C.sane(econ, s.cold)) return 'cold'; if (econ.life) { const no = K.sane(econ, s); if (no) return no; K.afloat(s.mart, Object.values(s.folk), inc); }
  for (const [k, g] of [['made', -1], ['gone', 1]]) for (const w in s.book[k]) for (const i in s.book[k][w]) { if (!nat(s.book[k][w][i])) return 'book'; inc(i, g * s.book[k][w][i]); } return Object.values(sum).some(n => n) ? 'book' : null;
}

/* 要塞建設的部分 */
function holdings(E, s, f) {
  const H = E.hold, has = (t, k) => Object.hasOwn(H[t], k), T = s.town, lv = v => Number.isInteger(v) && v >= 1 && v <= 3; if (!T || !lv(T.lv) || !['mine', 'herb', 'fish'].every(k => lv(T.sites?.[k])) || !T.fund || !Object.values(T.fund).every(nat) || !T.by || T.work && !(T.work.k in T.sites && num(T.work.end)) || T.visit && !has('visits', T.visit.k)) return 'town';
  const goods = l => Array.isArray(l) && l.every(g => g && Object.hasOwn(E.items, g.id) && nat(g.n) && nat(g.p) && g.p > 0); if (T.visit?.goods && !goods(T.visit.goods) || !goods(f.stall)) return 'goods';
  if (!Array.isArray(f.plots) || f.plots.length !== H.plots.length || !f.plots.every(p => p && (p.b === null ? !p.lv && !p.up : p.open && has('builds', p.b) && nat(p.lv) && p.lv <= 3 && (p.lv || p.up)) && (!p.up || p.up.to === p.lv + 1 && num(p.up.at) && num(p.up.end)))) return 'plots'; const B = f.plots.filter(p => p.b).map(p => p.b); if (new Set(B).size !== B.length || !f.plans || !Object.entries(f.plans).every(([k, v]) => has('builds', k) && lv(v))) return 'plans';
  if (!f.crew || !Object.entries(f.crew).every(([k, c]) => has('folk', k) && nat(c.lv) && c.lv >= 1 && c.lv <= H.cap && nat(c.xp) && (c.post === null || has('builds', c.post))) || !Array.isArray(f.guests) || !f.guests.every(k => has('folk', k)) || !nat(f.hired) || !nat(f.met)) return 'crew';
  if (!Array.isArray(f.board) || !f.board.every(k => has('quests', k)) || !Array.isArray(f.runs) || !f.runs.every(r => r && has('quests', r.id) && Array.isArray(r.crew) && r.crew.length && r.crew.every(k => Object.hasOwn(f.crew, k)) && num(r.t0) && num(r.end) && r.p >= 0 && r.p <= 100)) return 'runs'; const out = f.runs.flatMap(r => r.crew); if (new Set(out).size !== out.length) return 'runs';
  const D = f.decor; if (!D?.own || !Object.entries(D.own).every(([k, n]) => has('decor', k) && nat(n) && n) || !Array.isArray(D.set) || !D.set.every(q => q && has('decor', q.id) && [q.x, q.n, q.yaw].every(num))) return 'decor'; return null;
}
