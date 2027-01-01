/* 畫面這邊的接頭：把意圖送過去，把快照收進 world（只讀的鏡子）。規則跑在 Worker；?local=1 改在頁面裡跑 */
import { makeTerrain } from '../sim/terrain.js';
import { makeLayout } from '../sim/layout.js';
import { solids } from '../sim/hold.js';
import { solids as rooms } from '../sim/home.js';
import { Ghost } from './ghost.js';
export class Link {
  constructor(data, local) {
    const { map, abil, econ } = data; this.data = data; this.on = {}; this.ops = []; this.seq = 0; this.saved = { ok: null, at: 0 }; this.can = false; this.undo = false; this.at = 0; this.sent = []; this.fno = 0; this.prev = {}; this.local = local;
    const layout = makeLayout(map); this.world = { map, abil, econ, layout, terrain: makeTerrain(map, layout), ents: new Map(), me: null, now: 0, day: 1, sky: 'clear', nodes: {}, wild: 0, town: null, townRev: 0 }; const W = this.world; W.folk = { get: () => W.me }; W.tz = -new Date().getTimezoneOffset(); this.ghost = new Ghost(data, W.terrain);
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
    const w = this.world; for (const e of s.ents) { const o = w.ents.get(e.id); if (this.local || !o) w.ents.set(e.id, e); else Object.assign(o, e); } this.prev = s.prev; this.at = s.a; this.jump = s.jump; w.now = s.now; w.day = s.day; w.sky = s.sky; if (s.nodes) { w.nodes = s.nodes; w.wild = (w.wild || 0) + 1; } if (s.lift) { w.lift = s.lift; if (w.terrain.home) w.terrain.home.lift = s.lift; } if (s.me) { w.me = s.me; w.rev = (w.rev || 0) + 1; rooms(w.terrain, w.econ.home, w.me.home); } if (s.cold) w.cold = s.cold; if (s.mart) { w.mart = s.mart; w.martRev = (w.martRev || 0) + 1; } if (s.town) { w.town = s.town; w.townRev++; if (w.me) solids(w.terrain, w.layout, w.town, w.me); } for (const e of s.ev) if (e.to === 'player' || e.to === '*') this.emit('ev', e);
  }
  order(op, a = {}) { this.ops.push({ ...a, op, seq: ++this.seq }); return this.seq; }
  /* 畫面要畫的時刻 = 手上快照的時刻 + 已經送出、還沒回話的時間；那幾步由 ghost 照規則先走 */
  frame(dt, c, still) { if (!this.local) this.guess(); const i = ++this.fno; this.sent.push([i, dt, c]); if (this.sent.length > 60) this.sent.shift(); this.post({ t: 'f', i, dt, now: Date.now(), c, ops: this.ops, still }); this.ops = []; if (this.local) this.guess(); }
  guess() { const w = this.world; this.ghost.run({ ents: w.ents, prev: this.prev, lift: w.lift, me: w.me, at: this.at, jump: this.jump }, this.local ? [] : this.sent); w.board = this.ghost.board; }
  /* 一個人現在該畫在哪裡 */
  pose(e) { return this.ghost.pose(e); }
  ask(t, o = {}) { this.post({ t, seed: crypto.getRandomValues(new Uint32Array(1))[0], ...this.time(), ...o }); }
}
