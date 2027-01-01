/* 規則還沒回話的那幾步，畫面這邊先走。走的就是規則那一份 move 與升降板程式，不另外寫近似公式：
   近似公式只要跟規則差一點，回話忽快忽慢時人就會在板子上、樓梯上、牆邊上下左右彈。只動複本，回話一到就從頭再算 */
import { World, STEP } from '../sim/world.js';
import { tickLift } from '../sim/home.js';
const MOST = 30;      // 規則卡住超過半秒就停著等
const wrap = a => Math.atan2(Math.sin(a), Math.cos(a)), mix = (p, e, a) => ({ x: p.x + (e.x - p.x) * a, y: p.y + (e.y - p.y) * a, z: p.z + (e.z - p.z) * a, yaw: p.yaw + wrap(e.yaw - p.yaw) * a });
export class Ghost {
  constructor({ map, abil, econ }, terrain) { this.w = Object.assign(Object.create(World.prototype), { map, abil, econ, terrain, all: [], events: [] }); this.ents = null; this.prev = {}; this.a = 0; }
  /* m：{ ents, prev, lift, me, at 快照停在一步的幾成, jump 還沒用掉的跳 }；sent：送出去還沒回話的 [[編號, 秒, 意圖], …] */
  run(m, sent) {
    const w = this.w, H = w.terrain.home; let acc = m.at * STEP, jump = !!m.jump, steps = 0, on = false; this.ents = m.ents; this.prev = m.prev; this.lift = m.lift; if (H && m.lift) H.lift = m.lift;
    for (const [, sec, c] of sent) {
      const dt = Math.max(0, Math.min(.1, sec || 0)); acc += dt; jump ||= !!c?.jump; if (acc < STEP) continue; if (steps >= MOST) { acc = STEP; break; }
      if (!on) { on = true; w.ents = this.ents = new Map(); this.prev = {}; for (const [id, e] of m.ents) w.ents.set(id, { ...e, cmd: { ...e.cmd }, dash: e.dash && { ...e.dash } }); w.folk = new Map(m.me ? [['player', m.me]] : []); w.lift = this.lift = { ...m.lift }; if (H) H.lift = w.lift; w.events.length = 0; }
      if (c) { w.command('player', { ...c, cast: null, jump }); jump = false; } let n = 0;
      while (acc >= STEP && n++ < 7) { for (const e of w.ents.values()) this.prev[e.id] = { x: e.x, y: e.y, z: e.z, yaw: e.yaw }; if (m.lift) tickLift(w, STEP); for (const e of w.ents.values()) w.move(e, STEP); acc -= STEP; steps++; } if (n >= 7) acc = 0;
    }
    this.a = Math.min(1, acc / STEP); const L = this.lift, py = L ? L.py ?? L.y : 0; this.board = L ? py + (L.y - py) * this.a : null;
  }
  /* 一個人這一刻該畫在哪裡 */
  pose(e) { const q = this.ents.get(e.id) || e; return mix(this.prev[e.id] || q, q, this.a); }
}
