/* 自家屋子的形狀：地上一層＋地下六層疊在同一個位置，中間一座升降井，樓梯繞著井往下轉。純函式，碰撞、鏡頭、畫面、擺設都問這裡。
   本地座標 u 右、v 往屋後，門在 -v 那面；y 是絕對高度。同一個 (u, v) 有好幾層，要靠腳的高度分辨在哪一層。
   尺寸與 blend/home.py、blend/under.py 相同（都讀 data/home.json 的 site） */
const { abs, max, min, floor, hypot, sin, cos, PI } = Math;
export const CORE = { v: 7.7, out: 3.3, in: 1.95, lift: 1.85, gate: 1.2, door: 1.4, head: 2.7, wall: .4 };      // 升降井中心、樓梯外緣、欄杆外緣、平台半寬、柵門半寬、通往房間的門洞半寬與高
export const BACK = 4, SLAB = .8;
export function plan(site, y0) { let y = y0; return site.floors.map((f, k) => { if (k) y -= SLAB + f.h; return { k, y, w: f.w, d: f.d, h: f.h, u0: -f.w / 2, u1: f.w / 2, v0: BACK - f.d, v1: BACK, fix: f.fix || [], loops: k && f.h > 9 ? 2 : 1 }; }); }
/* 繞井一圈是 8：正面 0–2（平台口），右 2–4，後 4–6，左 6–8。往下走是數字變大 */
export function turn(du, dv) { const r = max(abs(du), abs(dv)) || 1; if (-dv >= abs(du) - 1e-9) return du / r + 1; if (du >= abs(dv)) return 3 + dv / r; if (dv >= abs(du)) return 5 - du / r; return 7 - dv / r; }
export const rect = (o, u, v) => { const X = u - o.u, Q = v - o.v; return hypot(max(0, abs(X * o.c + Q * o.s) - o.w / 2), max(0, abs(Q * o.c - X * o.s) - o.d / 2)); };
export const far = (o, u, v) => o.r ? hypot(u - o.u, v - o.v) - o.r : rect(o, u, v);
export class Home {
  constructor(L) {
    Object.assign(this, { x: L.x, n: L.n, yaw: L.yaw, c: cos(L.yaw), s: sin(L.yaw), y0: L.y0 }); this.F = plan(L.site, L.y0); this.dug = 0; this.lift = { y: L.y0, v: 0, at: 0 }; this.fur = this.F.map(() => []); this.eyes = []; this.R = 0; for (const f of this.F) this.R = max(this.R, hypot(f.w / 2, max(abs(f.v0), 12)));
  }
  local(x, n) { const a = x - this.x, b = n - this.n; return [a * this.c + b * this.s, b * this.c - a * this.s]; }
  world(u, v) { return [this.x + u * this.c - v * this.s, this.n + u * this.s + v * this.c]; }
  near(x, n) { return hypot(x - this.x, n - this.n) < this.R + 2; }
  /* 地面上房子占的範圍（含牆）；升降井那一塊；井裡的平台 */
  over(u, v, m = 0) { return abs(u) < (v < BACK + CORE.wall ? 5.5 : 3.8) + m && v > -4.5 - m && v < 11.5 + m; }
  core(u, v) { return abs(u) <= CORE.out && abs(v - CORE.v) <= CORE.out; }
  well(u, v) { return abs(u) < CORE.in && abs(v - CORE.v) < CORE.in; }
  /* 腳在 feet 的人在第幾層；樓梯上算下面那一層 */
  level(feet) { let k = 0; while (k < this.dug && feet < this.F[k].y - .9) k++; return k; }
  /* 樓梯環：同一個位置有好幾圈，取腳下最近的那一圈 */
  ring(u, v, feet) {
    const p = turn(u, v - CORE.v); let best = -Infinity, low = Infinity; const see = y => { if (y <= feet + .65 && y > best) best = y; if (y < low) low = y; };
    for (let k = 0; k <= this.dug; k++) { const f = this.F[k]; if (p <= 2) see(f.y); if (k < this.dug) { const g = this.F[k + 1], T = 8 * g.loops; for (let t = p; t < T; t += 8) if (t > 2) see(f.y - (t - 2) / (T - 2) * (f.y - g.y)); } } return best > -Infinity ? best : low;
  }
  height(u, v, feet) {
    if (this.core(u, v)) { if (this.well(u, v)) return feet > this.lift.y - .7 ? this.lift.y : this.F[this.dug].y - 1.2; return this.ring(u, v, feet); }
    let h = this.F[this.dug].y; for (let k = 0; k <= this.dug; k++) if (this.F[k].y <= feet + .65) { h = this.F[k].y; break; } return h;
  }
  /* 平台停好、柵門開著的那一層 */
  gate(feet) { const l = this.lift; return !l.v && l.at !== null && abs(feet - this.F[l.at].y) < .7 && abs(l.y - this.F[l.at].y) < .02; }
  /* 升降井四周：欄杆、柵門、門洞上下的實牆、最底層還沒挖開的石板 */
  shaft(u, v, rad, feet) {
    const dv = v - CORE.v, box = (a, b, c, d) => hypot(max(0, a - u, u - b), max(0, c - dv, dv - d)) < rad, I = CORE.lift, O = CORE.in, W = CORE.out, k = this.level(feet), f = this.F[k];
    if (box(-O, -I, -O, O) || box(I, O, -O, O) || box(-O, O, I, O) || box(-O, -CORE.gate, -O, -I) || box(CORE.gate, O, -O, -I)) return false; if (!this.gate(feet) && box(-CORE.gate, CORE.gate, -O, -I)) return false;
    if (abs(feet - f.y) < 1 && (k === 0 && box(-W - .5, -W + 1, -W - .1, -O + .1) || k === this.dug && box(W - 1, W + .5, -W - .1, -O + .1))) return false; return true;
  }
  /* 地面下：房間四面牆、門洞、井、固定的東西、家具 */
  free(u, v, rad, feet, skip) {
    if (!this.shaft(u, v, rad, feet)) return false; const k = this.level(feet), f = this.F[k], flat = abs(feet - f.y) < 1.2, D = CORE.door, box = (a, b, c, d) => hypot(max(0, a - u, u - b), max(0, c - v, v - d)) < rad;
    const V1 = BACK + CORE.wall; if (box(-60, -D, BACK, V1) || box(D, 60, BACK, V1) || !flat && box(-D, D, BACK, V1)) return false;
    if (v > BACK) { if (v > V1 && (abs(u) > CORE.out - rad || v > CORE.v + CORE.out - rad)) return false; return true; }
    if (!k || u < f.u0 + rad || u > f.u1 - rad || v < f.v0 + rad) return false; return this.stuff(k, u, v, rad, feet, skip);
  }
  /* 地上：外牆由一般碰撞管，這裡只管屋裡的東西 */
  top(u, v, rad, feet, skip) { if (v > BACK + .2 && !this.shaft(u, v, rad, feet)) return false; return v > 6 || this.stuff(0, u, v, rad, feet, skip); }
  stuff(k, u, v, rad, feet, skip) { const y = this.F[k].y; for (const o of this.F[k].fix) if (o.hi === undefined || feet < y + o.hi - .3) if (far({ c: 1, s: 0, ...o }, u, v) < rad) return false; for (const o of this.fur[k]) if (o.i !== skip && feet < y + o.hi - .3 && far(o, u, v) < rad) return false; return true; }
  ceil(u, v, y) { if (this.core(u, v)) return this.y0 + 6.4; const k = this.level(y), f = this.F[k]; return f.y + f.h; }
  /* 鏡頭能不能在這裡：離牆、天花板留 m，也不鑽進燈籠與高家具。eyes 由畫面那邊填，[u, v, 離地, 半徑] */
  air(u, v, y, m = .3) {
    const kk = this.level(y), y0 = this.F[kk].y; for (const p of this.eyes[kk] || []) if (hypot(u - p[0], v - p[1], y - y0 - p[2]) < p[3]) return false; for (const o of this.fur[kk]) if (y < y0 + o.hi + .1 && far(o, u, v) < .12) return false;
    if (v > BACK - .05) { const o = CORE.out - m, d = v - CORE.v; if (v < BACK + CORE.wall + m) { if (abs(u) > CORE.door - .15) return false; for (let k = 0; k <= this.dug; k++) if (y > this.F[k].y + .1 && y < this.F[k].y + CORE.head - .15) return true; return false; } if (abs(u) > o || d > o || y > this.y0 + 6.2 - m || y < this.F[this.dug].y + .1) return false; if (this.well(u, v)) { const l = this.lift.y; return !(y > l - .35 && y < l + .1); } const p = turn(u, d), s = this.ring(u, v, y - .1); if (y < s + .15) return false; const up = this.ringUp(p, y); return y < up - .45; }
    for (let k = 0; k <= this.dug; k++) { const f = this.F[k]; if (y > f.y + .1 && y < f.y + f.h - (k ? m : .45)) { if (u < f.u0 + m || u > f.u1 - m || v < f.v0 + m) return false; for (const o of f.fix) if (max(o.hi || 0, o.eye || 0) > 1.2 && y < f.y + max(o.hi || 0, o.eye || 0) && far({ c: 1, s: 0, ...o }, u, v) < .3) return false; return true; } } return false;
  }
  /* 人在升降板上：鏡頭留在井裡。板子一路走，繞井的樓梯一圈圈掃過去，照一般規則鏡頭會跟著一進一出 */
  shaftRay(u, v, du, dv) { const w = v - CORE.v, I = CORE.lift - .12; if (abs(u) >= I || abs(w) >= I) return Infinity; const t = (q, d) => abs(d) < 1e-6 ? Infinity : ((d > 0 ? I : -I) - q) / d; return min(t(u, du), t(w, dv)); }
  ringUp(p, y) { let b = Infinity; const see = h => { if (h > y && h < b) b = h; }; for (let k = 0; k <= this.dug; k++) { const f = this.F[k]; if (p <= 2) see(f.y); if (k < this.dug) { const g = this.F[k + 1], T = 8 * g.loops; for (let t = p; t < T; t += 8) if (t > 2) see(f.y - (t - 2) / (T - 2) * (f.y - g.y)); } } return b; }
}
