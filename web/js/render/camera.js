/* 跟隨鏡頭：右鍵拖曳連角色朝向一起轉；左鍵拖曳只看，放開後一走動就慢慢回到背後；滾輪縮放；被擋到就拉近 */
export class FollowCam {
  constructor(cam, terrain, yaw) { this.cam = cam; this.T = terrain; this.heading = yaw; this.off = 0; this.pitch = .15; this.dist = this.want = this.cur = 6.0; this.y = null; this.r = 0; }
  get yaw() { return this.heading + this.off; }
  look(dx, dy, steer) { if (steer) { this.heading += this.off - dx; this.off = 0; } else this.off -= dx; this.pitch = Math.max(-.35, Math.min(1.25, this.pitch + dy)); }
  zoom(k) { this.want = Math.max(1.8, Math.min(16, this.want * k)); }
  /* 騎上坐騎：看高一點、拉遠一點，跑快時視野張開 */
  ride(on, sp, dt) { this.r += ((on ? 1 : 0) - this.r) * (1 - Math.exp(-dt * 4)); const w = Math.max(0, sp - 8) * .9 * this.r; this.ex = (this.ex || 0) + (w - (this.ex || 0)) * (1 - Math.exp(-dt * 3)); const base = this.cam.aspect > 1.9 ? 46 : 52, f = base + this.ex + 13 * (this.inn || 0); const near = this.inn > .3 ? .07 : .15; if (near !== this.cam.near || Math.abs(f - this.cam.fov) > .02) { this.cam.near = near; this.cam.fov = f; this.cam.updateProjectionMatrix(); } }
  /* 看著誰的哪裡：平常是頭頂；在屋裡遇到斜頂或矮樑，慢慢讓到有空間的地方 */
  aim(p, dt) { const t = [p.x, this.y + 1.75 + this.r * .75, p.z], R = this.inn > .3 && this.T.room?.(p.x, -p.z, p.y), e = R && R.eye(...[t[0], -t[2], t[1]]), o = this.o ||= [0, 0, 0], k = 1 - Math.exp(-dt * 10); return t.map((q, i) => q + (o[i] += ((e ? e[i] - q : 0) - o[i]) * k)); }
  update(p, dt, recentre) {
    const k = 1 - Math.exp(-dt * 14); if (recentre) { this.off = Math.atan2(Math.sin(this.off), Math.cos(this.off)); this.off *= Math.exp(-dt * 3); } this.y = this.y === null ? p.y : this.y + (p.y - this.y) * k; this.dist += (this.want - this.dist) * k;
    const cy = Math.cos(this.yaw), sy = Math.sin(this.yaw), cp = Math.cos(this.pitch), t = this.aim(p, dt), d = [sy * cp, Math.sin(this.pitch), cy * cp], m = this.T.ray(t, d, this.dist + this.r * 2 + .3) - .3, g = Math.max(this.inn > .3 ? .05 : .9, Math.min(this.dist + this.r * 2, m)); const to = this.cur + (g - this.cur) * (1 - Math.exp(-dt * (g < this.cur ? 25 : 4))); this.cur = Math.max(this.cur * Math.exp(-dt * 9), Math.min(this.cur * Math.exp(dt * 2.4), to));      // 照比例限速：人在畫面上不會一格就放大或縮小一大截
    const c = this.cam; c.position.set(t[0] + d[0] * this.cur, t[1] + d[1] * this.cur, t[2] + d[2] * this.cur); c.lookAt(t[0] - d[0] * 4, t[1] - d[1] * 4 + .25, t[2] - d[2] * 4);
  }
}
