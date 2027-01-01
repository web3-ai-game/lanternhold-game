/* 紙燈鹿的作息：站一會、走去下一個點，偶爾小跑。跟真人一樣只送移動指令。 */
export class DeerBot {
  constructor(id, path, rand) { this.id = id; this.path = path; this.rand = rand; this.i = 0; this.wait = 9; this.trot = false; this.stuck = 0; }
  dump() { const { i, wait, trot, stuck } = this; return { i, wait, trot, stuck }; }
  load(s) { if (Number.isInteger(s.i) && s.i >= 0 && s.i < this.path.length && [s.wait, s.stuck].every(Number.isFinite)) Object.assign(this, { i: s.i, wait: s.wait, trot: !!s.trot, stuck: s.stuck }); }
  think(w, dt) {
    const e = w.ents.get(this.id); if (this.wait > 0) { this.wait -= dt; w.command(this.id, { mx: 0, mz: 0 }); if (this.wait <= 0) { this.i = (this.i + 1) % this.path.length; this.trot = this.rand() < .45; this.stuck = 0; } return; }
    const [x, n] = this.path[this.i], dx = x - e.x, dz = -n - e.z, d = Math.hypot(dx, dz); this.stuck = e.speed < .2 ? this.stuck + dt : 0;
    if (d < .7 || this.stuck > 2.5) { this.wait = 4 + this.rand() * 6; w.command(this.id, { mx: 0, mz: 0 }); return; }
    const k = this.trot ? Math.min(.86, .35 + d * .12) : .6; w.command(this.id, { mx: dx / d * k, mz: dz / d * k, walk: !this.trot });
  }
}
