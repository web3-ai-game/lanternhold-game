/* 世界狀態。真人與 bot 只能送兩種東西：移動意圖 command({ mx, mz, walk, jump, face, cast }) 與一次性指令 order({ op, … })（見 ops.js）。
   位置、冷卻、金幣、物品只有這裡能改。時間與種子由外部給：step() 走固定一步，advance() 補上沒在玩的那段。 */
import { makeTerrain } from './terrain.js';
import { makeLayout } from './layout.js';
import { Dice } from './rng.js';
import { QUEUE, check, run } from './ops.js';
import { add, take, count } from './bag.js';
import * as W from './work.js';
import * as H from './hold.js';
import * as M from './home.js';
import * as K from './mart.js';
import * as X from './errand.js';
import * as C from './cold.js';
export { rng } from './rng.js';
export const STEP = 1 / 60;
const RUN = 7, RIDE = 14.2, WALK = 2.5, BACK = 4.5, ACC = 42, AIR = 7, G = 20, JUMP = 6.4;
const DAY = 864e5, RESET = 3 * 36e5, NONE = { slots: 40, start: { coin: 0, items: [] }, cache: null, items: {} };      // RESET：每天本地時間 3 點換日
const wrap = a => Math.atan2(Math.sin(a), Math.cos(a));
export class World {
  /* o：{ econ 物品與經濟表, seed, now（UTC 毫秒）, tz（比 UTC 快幾分鐘）, state（存檔內容，見 save.js） } */
  constructor(map, abil, o = {}) {
    this.map = map; this.abil = abil || { gcd: 1.5, bar: [] }; this.all = [...this.abil.bar, ...(this.abil.extra || [])]; this.econ = o.econ || NONE; this.layout = makeLayout(map); this.terrain = makeTerrain(map, this.layout); this.ents = new Map(); this.folk = new Map(); this.events = []; this.dirty = new Set(); this.sky = 'clear'; this.nodes = {}; this.wild = 1; this.town = H.town(); this.townRev = this.homeRev = this.martRev = 1; this.mart = this.econ.life ? K.fresh() : null; this.tz = o.tz || 0; this.cold = this.econ.life ? C.fresh(this.econ.life.cold, o.now || 0) : null; this.lift = M.newLift(this.terrain.home?.y0 || 0); if (this.terrain.home) this.terrain.home.lift = this.lift;      // wild：採集點每變一次加一，畫面靠它知道要重排
    if (o.state) return void this.restore(o.state, o.tz);
    this.tick = 0; this.t0 = o.now || 0; this.n = 0; this.tz = o.tz || 0; this.day = 1; this.dice = new Dice(o.seed || 1); this.sched = []; this.book = { made: {}, gone: {} }; this.at(this.dawn(), 'day'); W.dawn(this);
    this.add('player', 'guard', map.spawn, { rad: .34, turn: 11 }); this.add('deer', 'deer', map.deer, { rad: .55, turn: 3.2, run: 6.8, walk: 1.5 }); this.join('player'); if (this.econ.hold) { H.dawn(this); this.at(this.now + this.econ.hold.every * 1000, 'board'); } K.dawn(this); H.shape(this);
  }
  add(id, kind, s, o) { const z = -s.n; this.ents.set(id, { id, kind, x: s.x, z, y: this.terrain.height(s.x, z), vx: 0, vz: 0, vy: 0, yaw: s.yaw, ground: true, dist: 0, rad: .34, turn: 11, run: RUN, walk: WALK, back: false, mount: false, level: 1, hp: 100, rage: 0, cds: {}, gcd: 0, casting: null, act: null, ops: [], buffs: {}, fish: null, glide: false, dye: null, glyph: null, cmd: { mx: 0, mz: 0, walk: false, jump: false, face: null, cast: null, pull: false }, ...o }); }
  /* 入住：開一個錢包與背包，發起手物資 */
  join(id, r) { const E = this.econ, own = E.home && !r, f = { coin: 0, supply: 0, cacheAt: this.now - (E.cache ? E.cache.first * E.cache.every * 1000 : 0), bag: Array(E.slots).fill(null), skill: W.skills(), jobs: {}, rig: null, ...(E.hold ? H.fresh(E.hold) : {}), ...(own ? { home: M.fresh(E.home) } : {}), ...(E.life ? { mail: [], ...(r ? {} : { errand: X.fresh() }) } : {}), ...(r ? { bot: true, house: r.house } : {}) }; this.folk.set(id, f); if (own) M.gift(E.home, (k, n) => this.note('made', 'start', k, n)); if (r) { f.skill[r.pro] = E.life.start.skill; f.skill[r.alt] = E.life.start.alt; this.mint(id, 'coin', E.life.start.coin, 'start'); this.mint(id, 'potion', 2, 'start'); return f; } if (E.start.coin) this.mint(id, 'coin', E.start.coin, 'start'); for (const [k, n] of E.start.items) this.mint(id, k, n, 'start'); return f; }
  /* 居民入住：名冊前 n 位還沒來的，帶著起手的錢住進自己那間屋子。已經住下的不會被趕走 */
  settle(n) { const D = this.econ.life; for (const r of D ? D.roster.slice(0, n) : []) if (!this.folk.has(r.id)) { const h = this.houseOf(r), s = h.fit().spots.find(q => q.kind === 'bed') || h.fit().spots.filter(q => q.kind === 'stand').pop(), [x, n] = h.world(s.u, s.v); this.add(r.id, 'folk', { x, n, yaw: 0 }, { y: h.y(s.k), dye: r.dye === 'clear' ? null : r.dye }); this.join(r.id, r); } }
  /* 居民住的那一間（連棟街屋住第一戶） */
  houseOf(f) { const R = this.terrain.rooms; return R.get('p' + f.house) || R.get('p' + f.house + 'A'); }
  /* 金幣物品只從這兩個口進出，每筆記來源，總帳隨時對得起來 */
  mint(id, key, n, why) { const f = this.folk.get(id); if (key === 'coin' || key === 'supply') f[key] += n; else if (key.startsWith('m_')) f.home.own[key.slice(2)] = (f.home.own[key.slice(2)] || 0) + n; else if (key.startsWith('d_')) f.decor.own[key.slice(2)] = (f.decor.own[key.slice(2)] || 0) + n; else if (!add(f.bag, this.econ.items, key, n)) return false; this.note('made', why, key, n); this.touch(id); return true; }
  burn(id, key, n, why) { const f = this.folk.get(id); if (key === 'coin' || key === 'supply') { if (f[key] < n) return false; f[key] -= n; } else if (!take(f.bag, key, n)) return false; this.note('gone', why, key, n); this.touch(id); return true; }
  note(side, why, key, n) { const b = this.book[side][why] ||= {}; b[key] = (b[key] || 0) + n; }
  /* 對帳：每種東西「進的 − 出的 − 大家手上的」，全部是 0 才回空物件 */
  audit() { const d = {}; for (const [side, s] of [['made', 1], ['gone', -1]]) for (const w in this.book[side]) for (const k in this.book[side][w]) d[k] = (d[k] || 0) + s * this.book[side][w][k]; for (const f of this.folk.values()) { for (const k of ['coin', 'supply']) d[k] = (d[k] || 0) - f[k]; for (const q of f.bag) if (q) d[q.id] = (d[q.id] || 0) - q.n; if (f.decor) for (const [k, n] of [...Object.entries(f.decor.own), ...f.decor.set.map(q => [q.id, 1])]) d['d_' + k] = (d['d_' + k] || 0) - n; if (f.home) { for (const [k, n] of M.pieces(f.home)) d['m_' + k] = (d['m_' + k] || 0) - n; for (const q of M.held(f.home)) d[q.id] = (d[q.id] || 0) - q.n; } } K.afloat(this.mart, this.folk.values(), (k, n) => { d[k] = (d[k] || 0) - n; }); for (const k in d) if (!d[k]) delete d[k]; return d; }
  grow(id, s) { W.sprout(this, id, s); }
  touch(id) { this.dirty.add(id); }
  tell(to, o) { this.events.push({ to, ...o }); if (this.events.length > 2000) this.events.splice(0, 1000); }
  /* 世界時間（UTC 毫秒）與行事曆。同一時刻照排入的先後做 */
  get now() { return this.t0 + Math.round(this.n * 1000 / 60); }
  dawn() { const z = this.tz * 6e4 - RESET; return (Math.floor((this.now + z) / DAY) + 1) * DAY - z; }
  at(when, k, a) { const i = this.sched.findIndex(q => q.at > when); this.sched.splice(i < 0 ? this.sched.length : i, 0, a === undefined ? { at: when, k } : { at: when, k, a }); }
  due(to) { while (this.sched.length && this.sched[0].at <= to) { const q = this.sched.shift(); if (q.at > this.now) { this.t0 = q.at; this.n = 0; } if (q.k === 'day') { this.day++; this.at(this.dawn(), 'day'); W.dawn(this); H.dawn(this); K.dawn(this); X.dawn(this); this.tell('*', { k: 'day', day: this.day }); } else if (q.k === 'lot') K.expire(this, q.a); else if (q.k === 'site') H.siteDone(this); else if (q.k === 'board') { this.at(q.at + this.econ.hold.every * 1000, 'board'); for (const [id, f] of this.folk) { const n = f.board.length; H.fill(this, f); if (f.board.length !== n) this.touch(id); } } else if (q.k === 'node') W.regrow(this, q.a); } }
  /* 補時間：時間只往前。短的只撥鐘，超過 5 秒當成離開過，冷卻照走、讀條中斷 */
  advance(to, skip) {
    const s = (to - this.now) / 1000; if (!(s > 0)) return 0; this.due(to); this.t0 = to; this.n = 0; if (s <= 5) return s;
    return this.away(s, skip); }
  /* 離開了 s 秒：skip 裡的人已經自己算過了（居民的快轉） */
  away(s, skip) {
    for (const e of this.ents.values()) { if (skip?.has(e.id)) continue; W.tick(e, s); for (const k in e.cds) e.cds[k] = Math.max(0, e.cds[k] - s); e.gcd = 0; if (e.chill) e.chill = 0; e.casting = e.act = e.fish = null; e.rage = Math.max(0, e.rage - 1.5 * s); e.cmd = { mx: 0, mz: 0, walk: false, jump: false, face: null, cast: null, pull: false }; } return s;
  }
  /* 居民快轉時每做完一件事，冷卻與加成照走 */
  lapse(id, s) { const e = this.ents.get(id); W.tick(e, s); for (const k in e.cds) e.cds[k] = Math.max(0, e.cds[k] - s); e.gcd = 0; }
  /* 存檔用的純資料；restore 是反向。位置若落進新版地圖的牆裡才挪開 */
  dump() { return JSON.parse(JSON.stringify({ tick: this.tick, now: this.now, frac: this.n, t0: this.t0, tz: this.tz, day: this.day, seed: this.dice.seed, dice: this.dice.s, sched: this.sched, book: this.book, sky: this.sky, nodes: this.nodes, town: this.town, lift: this.lift, mart: this.mart, cold: this.cold, folk: Object.fromEntries(this.folk), ents: [...this.ents.values()] })); }
  restore(s, tz) {
    s = JSON.parse(JSON.stringify(s)); Object.assign(this, { tick: s.tick, t0: s.t0, n: s.frac, tz: tz ?? s.tz, day: s.day, sched: s.sched, book: s.book }); this.dice = new Dice(s.seed, s.dice); if (s.nodes) { this.sky = s.sky; this.nodes = s.nodes; for (const k in this.nodes) if (!this.layout.spots.has(k) || !this.econ.nodes?.[this.nodes[k].k]) delete this.nodes[k]; } else W.dawn(this); for (const k in s.folk) { this.folk.set(k, s.folk[k]); this.touch(k); } this.town = s.town || H.town(); if (this.econ.life) { this.mart = s.mart || K.fresh(); this.cold = s.cold || C.fresh(this.econ.life.cold, s.now); } if (s.lift) { this.lift = s.lift; const G = this.terrain.home; if (G) { G.lift = this.lift; if (this.lift.at !== null) this.lift.y = this.lift.py = G.F[this.lift.at].y; } } if (this.econ.hold) { if (!this.sched.some(q => q.k === 'board')) this.at(this.now + this.econ.hold.every * 1000, 'board'); if (!this.town.visit) H.dawn(this); } if (this.mart && !this.mart.van) K.dawn(this); H.shape(this);
    for (const e of s.ents) { this.ents.set(e.id, e); e.ops = this.folk.has(e.id) ? e.ops.filter(o => !check(this, o)) : []; if (e.casting && !(this.all.some(a => a.id === e.casting.id) ? Number.isFinite(e.casting.t) && Number.isFinite(e.casting.max) : W.sane(this, e.casting))) e.casting = null; if (e.fish && !this.econ.fish?.[e.fish.k]) e.fish = null; if (!this.terrain.free(e.x, e.z, e.rad, e.y)) { const q = this.terrain.rescue(e.x, e.z, e.rad, e.y), h = e.kind === 'deer' ? this.map.deer : this.map.spawn; [e.x, e.z, e.y] = q || [h.x, -h.n, this.terrain.height(h.x, -h.n)]; e.vx = e.vz = e.vy = 0; } }
  }
  /* 指令先檢查再收：不是有限數就當 0，長度超過 1 就縮回 1 */
  command(id, c) {
    const e = this.ents.get(id); if (!e || !c) return false; let mx = Number.isFinite(c.mx) ? c.mx : 0, mz = Number.isFinite(c.mz) ? c.mz : 0; const l = Math.hypot(mx, mz); if (l > 1) { mx /= l; mz /= l; }
    e.cmd = { mx, mz, walk: !!c.walk, jump: !!c.jump, face: Number.isFinite(c.face) ? c.face : null, cast: typeof c.cast === 'string' ? c.cast : null, pull: !!c.pull }; return true;
  }
  /* 一次性指令：格式不對當場退回，對的排隊等下一步。seq 由送的人編，結果事件帶同一個號碼 */
  order(id, o) {
    const e = this.ents.get(id); if (!e || !this.folk.has(id)) return false; const no = check(this, o) || (e.ops.length >= QUEUE ? 'flood' : null), seq = Number.isInteger(o?.seq) ? o.seq : 0; if (no) { this.tell(id, { k: 'ack', seq, op: String(o?.op).slice(0, 24), why: no }); return false; }
    const { op, ...a } = o; e.ops.push({ ...a, op, seq }); return true;
  }
  step() { this.tick++; if (this.tick % 15 === 0) { X.look(this); if (this.cold) { C.settle(this); for (const [id, f] of this.folk) if (!f.bot) C.chill(this, this.ents.get(id), .25); } } this.n++; this.due(this.now); M.tickLift(this, STEP); for (const e of this.ents.values()) { while (e.ops.length) { const o = e.ops.shift(), why = run(this, e, o); if (this.folk.get(e.id)?.bot) e.last = why; else this.tell(e.id, { k: 'ack', seq: o.seq, op: o.op, why }); } W.tick(e, STEP); this.act(e, STEP); if (e.fish) W.reel(this, e, STEP); this.move(e, STEP); } }
  /* 沒人在看的時候（離線、分頁藏起來）：居民不必一步一步走，但每段路照長度算時間、每個指令照樣檢查，讀條照秒數等。見 bot/life.js 的 pass() */
  clock(t) { this.due(t); this.t0 = t; this.n = 0; C.settle(this); }
  trek(id, path, v) { const e = this.ents.get(id); let d = 0, x = e.x, n = -e.z; for (const q of path) { d += Math.hypot(q[0] - x, q[1] - n); [x, n] = q; } if (path.length) { const p = path.length > 1 ? path[path.length - 2] : [e.x, -e.z]; e.yaw = Math.atan2(-(x - p[0]), n - p[1]) + 0; e.x = x; e.z = -n + 0; e.y = path[path.length - 1][2] ?? this.terrain.height(x, -n); e.rest = null; e.vx = e.vz = e.vy = 0; e.speed = 0; e.ground = true; e.dist += d; } return d / v; }
  now1(id, o) { const e = this.ents.get(id); return check(this, o) || run(this, e, o); }
  /* 讀條一次做完；回傳接下去那一份要幾秒，沒有了回 0 */
  cast1(id) { const e = this.ents.get(id), q = e.casting; e.casting = null; if (q && W.DONE[q.id]) W.DONE[q.id](this, e, q); return e.casting ? e.casting.max : 0; }
  reel1(id, pull) { const e = this.ents.get(id); let t = 0; while (e.fish && t < 90) { e.cmd = { mx: 0, mz: 0, walk: false, jump: false, face: null, cast: null, pull: pull(e.fish) }; W.reel(this, e, .05); t += .05; } e.fish = null; e.cmd.pull = false; return t; }
  /* 能不能放：回傳原因代碼，null 代表可以 */
  why(e, a) { return e.cds[a.id] > 0 ? 'cd' : a.gcd !== false && e.gcd > 0 ? 'gcd' : e.casting ? 'busy' : (a.cost || 0) > e.rage ? 'rage' : a.item && !this.has(e, a.item) ? 'empty' : null; }
  has(e, id) { const f = this.folk.get(e.id); return f ? count(f.bag, id) : 0; }
  act(e, dt) {
    for (const k in e.cds) if (e.cds[k] > 0) e.cds[k] = Math.max(0, e.cds[k] - dt); e.gcd = Math.max(0, e.gcd - dt); if (e.act && (e.act.t += dt) > 1.6) e.act = null; e.calm = (e.calm || 0) + dt; if (e.calm > 6) e.rage = Math.max(0, e.rage - 1.5 * dt);
    const c = e.cmd.cast; e.cmd.cast = null; if (c) { const a = this.all.find(q => q.id === c), no = a ? this.why(e, a) : 'none'; if (c === 'mount' && e.mount) this.ride(e, false); else if (no) e.err = { why: no, tick: this.tick }; else if (c === 'mount' && (this.terrain.room(e.x, -e.z, e.y) || !this.terrain.free(e.x, e.z, .62, e.y))) e.err = { why: 'tight', tick: this.tick }; else if ((e.fish = null) || e.mount && (this.ride(e, false), 0)) ; else if (a.cast) { e.casting = { id: a.id, t: 0, max: a.cast }; e.gcd = this.abil.gcd; } else this.fire(e, a); }
    if (e.casting) { if (Math.hypot(e.cmd.mx, e.cmd.mz) > .05 || !e.ground) { if (!W.DONE[e.casting.id]) e.err = { why: 'moved', tick: this.tick }; e.casting = null; } else if ((e.casting.t += dt) >= e.casting.max) { const q = e.casting, a = this.all.find(a => a.id === q.id); e.casting = null; if (a) this.fire(e, a); else { const no = W.DONE[q.id](this, e, q); if (no) e.err = { why: no, tick: this.tick }; } } }
  }
  ride(e, on) { e.mount = on; const f = this.folk.get(e.id); e.rideK = f && this.econ.hold ? H.rideK(this.econ.hold, f) : 1; e.fish = null; e.rad = on ? .6 : .34; e.act = null; }
  fire(e, a) {
    e.rage = Math.min(100, Math.max(0, e.rage - (a.cost || 0) + (a.gain || 0))); if (a.id === 'mount') { this.ride(e, true); return; } if (a.cd) e.cds[a.id] = e.glyph === a.id && a.glyph ? a.glyph : a.cd; if (a.gcd !== false) e.gcd = this.abil.gcd; if (a.item) { this.burn(e.id, a.item, 1, 'use'); e.hp = Math.min(100, e.hp + 40); } if (a.dash) e.dash = { v: a.dash[0], t: a.dash[1] }; e.calm = 0; e.act = { id: a.id, t: 0, tick: this.tick };
    if (a.id === 'recall') { const p = this.map.yard.platforms[0]; e.x = p.x; e.z = -(p.n - 2.8); e.y = this.terrain.height(e.x, e.z); e.yaw = Math.PI; e.vx = e.vz = 0; e.warp = this.tick; }
  }
  /* 玩家放的東西（採礦機）也擋路 */
  blocked(x, z, rad, e) { for (const f of this.folk.values()) if (f.rig && !(e && Math.abs(e.y - this.terrain.height(f.rig.x, -f.rig.n)) > 3)) { const a = Math.hypot(x - f.rig.x, z + f.rig.n); if (a < rad + .55 && (!e || a < Math.hypot(e.x - f.rig.x, e.z + f.rig.n))) return true; } return false; }
  move(e, dt) {
    const T = this.terrain, c = e.cmd; let m = Math.hypot(c.mx, c.mz), my = Math.atan2(-c.mx, -c.mz); e.back = c.face !== null && m > .05 && Math.abs(wrap(my - c.face)) > 1.9;
    if (m > .05 || c.jump) { e.rest = null; if (e.pose !== 'carry') e.pose = null; } if (e.mount && T.room(e.x, -e.z, e.y)) this.ride(e, false);
    let sp = m < .05 ? 0 : c.walk ? e.walk : m < .6 ? e.walk * (m / .6) : e.walk + ((e.mount ? RIDE * (e.buffs.ench_hoof ? 1.08 : 1) * (e.rideK || 1) : e.run * (e.buffs.swift ? 1.35 : e.buffs.stew ? 1.08 : 1) * C.slow(e)) - e.walk) * (m - .6) / .4;
    if (e.back) sp = Math.min(sp, BACK); let tx = m > .05 ? c.mx / m * sp : 0, tz = m > .05 ? c.mz / m * sp : 0, k = (e.ground ? e.mount ? 17 : ACC : AIR) * dt; if (e.dash) { tx = -Math.sin(e.yaw) * e.dash.v; tz = -Math.cos(e.yaw) * e.dash.v; k = 400 * dt; if ((e.dash.t -= dt) <= 0) e.dash = null; }
    if (e.glide) { sp = m > .05 ? 11 : 7; const g = m > .05 ? Math.atan2(-c.mx, -c.mz) : e.yaw; tx = -Math.sin(g) * sp; tz = -Math.cos(g) * sp; k = 14 * dt; }
    const dx = tx - e.vx, dz = tz - e.vz, dl = Math.hypot(dx, dz), q = dl > k ? k / dl : 1; e.vx += dx * q; e.vz += dz * q;
    if (!e.dash && !(W.DONE[e.casting?.id] || e.fish) && (m > .05 || c.face !== null)) { const d = wrap((m > .05 ? my + (e.back ? Math.PI : 0) : c.face) - e.yaw), t = (e.mount ? 4.2 : e.turn) * dt; e.yaw = wrap(e.yaw + Math.max(-t, Math.min(t, d))); }
    if (c.jump && e.ground) { e.vy = JUMP; e.ground = false; } c.jump = false;
    const ok = (x, z) => { if (!T.free(x, z, e.rad, e.y)) return false; if (e.kind !== 'folk') for (const o of this.ents.values()) if (o !== e && o.kind !== 'folk' && Math.abs(o.y - e.y) < 1.7) { const R = o.rad + e.rad, a = Math.hypot(x - o.x, z - o.z); if (a < R && a < Math.hypot(e.x - o.x, e.z - o.z)) return false; } return !this.blocked(x, z, e.rad, e); };
    const ox = e.x, oz = e.z, nx = e.x + e.vx * dt, nz = e.z + e.vz * dt;
    /* 貼著東西滑的時候記住往哪一邊：同一個方向頂著走，最多換一次邊。沒有這條，頂到牆角會每一步左右互換，人原地狂抖 */
    const go = m > .05 ? my : e.yaw; if (e.slip && (e.slipT <= 0 || Math.abs(wrap(go - e.slipA)) > .5)) e.slip = e.slipN = 0; const may = s => !e.slip || s === e.slip || e.slipN < 1, take = s => { if (!e.slip) e.slipA = go; else if (s !== e.slip) e.slipN++; e.slip = s; e.slipT = .3; };
    if (ok(nx, nz)) { e.x = nx; e.z = nz; if (e.slip) e.slipT -= dt; }
    else {        // 撞到就沿著面滑：在左右各試幾個偏角，取前進分量最大的
      const v = Math.hypot(e.vx, e.vz), a0 = Math.atan2(e.vz, e.vx); let hit = true;
      const sg = e.slip || 1; for (const q of [.25, -.25, .5, -.5, .8, -.8, 1.1, -1.1, 1.4, -1.4]) { const d = q * sg; if (!may(Math.sign(d))) continue; const s = v * Math.cos(d) * dt, x = e.x + Math.cos(a0 + d) * s, z = e.z + Math.sin(a0 + d) * s; if (ok(x, z)) { /* 找到能走的偏角後，往正面夾到剛好貼著面：偏角固定，滑行速度才不會每一步忽大忽小 */ let g = d, b = Math.abs(d) > .3 ? d - Math.sign(d) * .3 : 0, X = x, Z = z; for (let i = 0; i < 5; i++) { const f = (g + b) / 2, l = v * Math.cos(f) * dt, x1 = e.x + Math.cos(a0 + f) * l, z1 = e.z + Math.sin(a0 + f) * l; if (ok(x1, z1)) { g = f; X = x1; Z = z1; } else b = f; } e.x = X; e.z = Z; hit = false; take(Math.sign(d)); break; } }
      /* 正面撞上窄的東西（桶、攤位、柱子）：旁邊 2.4 公尺內有路就側移繞過去；整面牆找不到路，照樣停住 */
      if (hit && m > .05 && v > .05) { const fx = c.mx / m, fz = c.mz / m, sd = e.slip || e.side || 1, f = e.rad + .5; find: for (const g of [.6, 1.2, 1.8, 2.4]) for (const s of [sd, -sd]) { if (!may(s)) continue; const lx = -fz * s, lz = fx * s, u = Math.max(v, 1.5) * .5 * dt; if (ok(e.x + lx * g, e.z + lz * g) && ok(e.x + lx * g + fx * f, e.z + lz * g + fz * f) && ok(e.x + lx * u, e.z + lz * u)) { e.x += lx * u; e.z += lz * u; e.side = s; take(s); hit = false; break find; } } }
      if (hit && e.slip) e.slipT = .3;
      if (hit) { e.vx *= .5; e.vz *= .5; if (v > .3 && !T.free(e.x, e.z, e.rad, e.y)) { const q = T.rescue(e.x, e.z, e.rad, e.y); if (q) { [e.x, e.z, e.y] = q; e.vy = 0; e.ground = true; } } }
    }
    const h = T.height(e.x, e.z, e.y), up = T.home && this.lift.v > 0 && h === this.lift.y ? this.lift.v : 0;
    if (e.ground) { e.glide = false; if (h < e.y - .75) e.ground = false; else e.y += (h - e.y) * Math.min(1, dt * 18); }
    if (!e.ground) { e.vy -= G * dt; if (e.glide) e.vy = Math.max(e.vy, -1.5); e.y += e.vy * dt; if (e.y <= h && e.vy <= up) { e.y = h; e.vy = 0; e.ground = true; e.glide = false; } }
    const s = Math.hypot(e.x - ox, e.z - oz); e.speed = s / dt; e.dist += s; for (const k of ['x', 'y', 'z', 'vx', 'vy', 'vz', 'yaw']) e[k] += 0;      // 負零存檔會變正零，先抹平，讀檔後才會一模一樣
  }
}
