/* 畫面這邊的接頭：把意圖送過去，把快照收進 world（只讀的鏡子）。規則跑在 Worker；?local=1 改在頁面裡跑 */
import { makeTerrain } from '../sim/terrain.js';
import { makeLayout } from '../sim/layout.js';
import { solids } from '../sim/hold.js';
import { solids as rooms } from '../sim/home.js';
const wrap = a => Math.atan2(Math.sin(a), Math.cos(a)), S1 = 1 / 60;
/* 某一刻該畫在哪裡。a ≤ 1：上一步與這一步之間。a > 1：規則還沒回話，照同一套加速、轉身的規則往前推；
   轉到要面對的方向就停、煞住了就停，不會甩過頭再彈回來。cmds：還沒回話的指令 [[幾步, 指令], …]；T：地形，落地時不沉進地裡 */
export function pose(p, e, a, cmds = null, T = null) {
  const dx = e.x - p.x, dy = e.y - p.y, dz = e.z - p.z; if (a <= 1) return { x: p.x + dx * a, y: p.y + dy * a, z: p.z + dz * a, yaw: p.yaw + wrap(e.yaw - p.yaw) * a };
  let { x, y, z, yaw } = e, left = a - 1, vx = dx / S1, vz = dz / S1; const free = Math.hypot(vx - e.vx, vz - e.vz) < .05, q = cmds ? cmds.map(c => [...c]) : [], still = e.casting || e.fish, acc = e.ground ? e.mount ? 17 : 42 : 7, rate = e.mount ? 4.2 : e.turn || 11;
  while (left > 1e-6) {
    while (q.length > 1 && q[0][0] <= 1e-6) q.shift(); const n = Math.min(left, 1, q.length > 1 ? q[0][0] : 1), t = n * S1, c = q[0]?.[1] || e.cmd || {}, m = Math.hypot(c.mx || 0, c.mz || 0), my = Math.atan2(-c.mx, -c.mz); left -= n; if (q.length) q[0][0] -= n;
    if (!still && !e.dash) { const face = c.face ?? null, back = face !== null && m > .05 && Math.abs(wrap(my - face)) > 1.9, to = m > .05 ? my + (back ? Math.PI : 0) : face; if (to !== null) yaw += Math.max(-rate * t, Math.min(rate * t, wrap(to - yaw))); }
    if (free && !e.dash && !e.glide) { const v = Math.hypot(vx, vz), ax = (m > .05 ? c.mx / m * v : 0) - vx, az = (m > .05 ? c.mz / m * v : 0) - vz, l = Math.hypot(ax, az), k = l > acc * t ? acc * t / l : 1; vx += ax * k; vz += az * k; } else if (m <= .05 && !e.dash && !e.glide) vx = vz = 0;
    x += vx * t; z += vz * t;
  }
  const n = a - 1, t = n * S1; if (e.ground) y += dy * .7 * (1 - .7 ** n) / .3; else { y += e.vy * t - (e.glide ? 0 : 10 * t * t); if (T) y = Math.max(y, T.height(x, z, e.y)); } return { x, y, z, yaw };
}
export class Link {
  constructor(data, local) {
    const { map, abil, econ } = data; this.data = data; this.on = {}; this.ops = []; this.seq = 0; this.saved = { ok: null, at: 0 }; this.can = false; this.undo = false; this.a = this.at = 0; this.sent = []; this.fno = 0; this.prev = {}; this.local = local;
    const layout = makeLayout(map); this.world = { map, abil, econ, layout, terrain: makeTerrain(map, layout), ents: new Map(), me: null, now: 0, day: 1, sky: 'clear', nodes: {}, wild: 0, town: null, townRev: 0 }; const W = this.world; W.folk = { get: () => W.me }; W.tz = -new Date().getTimezoneOffset();
  }
  async start(o) {
    if (this.post) ; else if (this.local) { const { Room } = await import('./room.js'); this.room = new Room(m => this.recv(m)); this.post = m => this.room.on(m); }
    else { const w = this.w = new Worker(new URL('./worker.js', import.meta.url), { type: 'module' }); w.onmessage = e => this.recv(e.data); w.onerror = e => this.emit('dead', e.message || 'worker'); this.post = m => w.postMessage(m); }
    const r = new Promise(ok => { this.boot = ok; }); this.post({ t: 'init', data: this.data, seed: crypto.getRandomValues(new Uint32Array(1))[0], ...this.time(), acct: this.acct, ...o }); return r;
  }
  time() { const d = new Date(); return { now: d.getTime(), tz: -d.getTimezoneOffset() }; }
  emit(k, v) { this.on[k]?.(v); }
  recv(m) {
    if (m.t === 's') { while (this.sent.length && this.sent[0][0] <= m.i) this.sent.shift(); this.take(m); } else if (m.t === 'ready') { this.can = m.can; this.undo = m.undo; this.take(m.s); this.boot(m); } else if (m.t === 'taken' || m.t === 'newer' || m.t === 'clash') this.boot(m); else if (m.t === 'cloud') { this.up = { ok: m.ok, at: m.at || this.up?.at || 0 }; this.emit('cloud', m); } else if (m.t === 'reset') { this.undo = m.undo; this.world.ents.clear(); this.sent = []; this.take(m.s); this.emit('reset', m); } else if (m.t === 'saved') { this.saved = { ok: m.ok, at: m.at || this.saved.at }; this.emit('saved', m); } else if (m.t === 'lost') { this.can = false; this.emit('lost'); } else this.emit(m.t, m);
  }
  /* 在頁面裡跑時 ents 就是世界本尊；從 Worker 來的是複本，抄進原本的物件，別人手上的參照才不會失效 */
  take(s) {
    const w = this.world; for (const e of s.ents) { const o = w.ents.get(e.id); if (this.local || !o) w.ents.set(e.id, e); else Object.assign(o, e); } this.prev = s.prev; this.at = s.a; w.now = s.now; w.day = s.day; w.sky = s.sky; if (s.nodes) { w.nodes = s.nodes; w.wild = (w.wild || 0) + 1; } if (s.lift) { w.lift = s.lift; if (w.terrain.home) w.terrain.home.lift = s.lift; } if (s.me) { w.me = s.me; w.rev = (w.rev || 0) + 1; rooms(w.terrain, w.econ.home, w.me.home); } if (s.cold) w.cold = s.cold; if (s.mart) { w.mart = s.mart; w.martRev = (w.martRev || 0) + 1; } if (s.town) { w.town = s.town; w.townRev++; if (w.me) solids(w.terrain, w.layout, w.town, w.me); } for (const e of s.ev) if (e.to === 'player' || e.to === '*') this.emit('ev', e);
  }
  order(op, a = {}) { this.ops.push({ ...a, op, seq: ++this.seq }); return this.seq; }
  /* 畫面要畫的時刻 = 手上快照的時刻 + 已經送出、還沒回話的時間。規則那邊晚幾格都一樣順著推，不會停一下再跳一下 */
  frame(dt, c, still) { let late = 0; for (const q of this.sent) late += q[1]; this.a = Math.min(6, this.at + late * 60); const i = ++this.fno; this.sent.push([i, dt, c]); if (this.sent.length > 30) this.sent.shift(); this.post({ t: 'f', i, dt, now: Date.now(), c, ops: this.ops, still }); this.ops = []; if (this.local) this.a = this.at; }
  /* 一個人現在該畫在哪裡。自己這一位連還沒回話的按鍵都算進去 */
  pose(e) { const p = this.prev[e.id] || e, me = e.id === 'player' && this.a > 1; return pose(p, e, this.a, me ? this.sent.map(q => [q[1] * 60, q[2]]) : null, me ? this.world.terrain : null); }
  ask(t, o = {}) { this.post({ t, seed: crypto.getRandomValues(new Uint32Array(1))[0], ...this.time(), ...o }); }
}
