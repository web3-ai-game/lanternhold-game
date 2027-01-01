/* 找路：一公尺一格的可走圖（data/nav.json，由 tools/nav.mjs 從地形與碰撞算好），A* 找出來再拉直。純函式。
   格值：0 走不進去、1 窄、2 可走、3 路面。玩家後來蓋的、擺的不在圖上，走到卡住再把那一格記成堵住，重找一次 */
import { segDist } from './terrain.js';
const { hypot, floor, abs, max, min } = Math, COST = [0, 2.6, 1.25, 1], D8 = [[1, 0, 1], [-1, 0, 1], [0, 1, 1], [0, -1, 1], [1, 1, 1.4142], [1, -1, 1.4142], [-1, 1, 1.4142], [-1, -1, 1.4142]];
const A64 = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_';
export const encode = g => { let s = ''; for (let i = 0; i < g.length; i += 3) s += A64[g[i] | (g[i + 1] || 0) << 2 | (g[i + 2] || 0) << 4]; return s; };
export function decode(s, N) { const g = new Uint8Array(N), T = new Uint8Array(128); for (let i = 0; i < 64; i++) T[A64.charCodeAt(i)] = i; for (let i = 0, j = 0; j < N; i++) { const v = T[s.charCodeAt(i)]; g[j++] = v & 3; if (j < N) g[j++] = v >> 2 & 3; if (j < N) g[j++] = v >> 4 & 3; } return g; }
export class Nav {
  constructor(d) { Object.assign(this, { x0: d.x0, n0: d.n0, w: d.w, h: d.h }); const N = this.N = d.w * d.h; this.g = decode(d.g, N); this.cost = new Float32Array(N); this.from = new Int32Array(N); this.mark = new Uint32Array(N); this.shut = new Uint32Array(N); this.gen = 0; this.heap = []; }
  cell(x, n) { const i = floor(x - this.x0), j = floor(n - this.n0); return i < 0 || j < 0 || i >= this.w || j >= this.h ? -1 : j * this.w + i; }
  at(x, n) { const c = this.cell(x, n); return c < 0 ? 0 : this.g[c]; }
  mid(c) { return [this.x0 + c % this.w + .5, this.n0 + floor(c / this.w) + .5]; }
  /* 最近一個走得到的格 */
  close(x, n, R = 6) { let c = this.cell(x, n); if (c >= 0 && this.g[c]) return c; let b = -1, bd = 1e9; for (let i = -R; i <= R; i++) for (let j = -R; j <= R; j++) { const k = this.cell(x + i, n + j); if (k < 0 || !this.g[k]) continue; const [a, m] = this.mid(k), d = hypot(a - x, m - n); if (d < bd) { bd = d; b = k; } } return b; }
  push(f, c) { const h = this.heap; let i = h.length; h.push([f, c]); while (i) { const p = i - 1 >> 1; if (h[p][0] <= f) break; h[i] = h[p]; i = p; } h[i] = [f, c]; }
  pop() { const h = this.heap, t = h[0], l = h.pop(); if (h.length) { let i = 0; for (;;) { let k = 2 * i + 1; if (k >= h.length) break; if (k + 1 < h.length && h[k + 1][0] < h[k][0]) k++; if (h[k][0] >= l[0]) break; h[i] = h[k]; i = k; } h[i] = l; } return t; }
  /* 回傳 [[x, n], …]（不含起點），找不到回 null。bans：暫時堵住的格 */
  find(x, n, X, M, bans = []) {
    const s = this.close(x, n), t = this.close(X, M); if (s < 0 || t < 0) return null; if (s === t) return [[X, M]]; const { g, w, cost, from, mark, shut } = this, G = ++this.gen, tx = t % w, ty = floor(t / w), h = c => { const a = abs(c % w - tx), b = abs(floor(c / w) - ty); return max(a, b) + .4142 * min(a, b); }; this.heap.length = 0; for (const b of bans) if (b !== t && b !== s) shut[b] = G;
    cost[s] = 0; from[s] = -1; mark[s] = G; this.push(h(s), s); let ok = false; while (this.heap.length) { const [, c] = this.pop(); if (shut[c] === G) continue; if (c === t) { ok = true; break; } shut[c] = G; const cx = c % w; for (const [a, b, l] of D8) { const X1 = cx + a, k = c + a + b * w; if (X1 < 0 || X1 >= w || k < 0 || k >= this.N || !g[k] || shut[k] === G) continue; if (a && b && (!g[c + a] || !g[c + b * w])) continue; const q = cost[c] + l * COST[g[k]]; if (mark[k] === G && q >= cost[k]) continue; mark[k] = G; cost[k] = q; from[k] = c; this.push(q + h(k), k); } }
    if (!ok) return null; const p = []; for (let c = t; c !== s; c = from[c]) p.push(this.mid(c)); p.reverse(); const inn = this.at(X, M) > 0; if (inn) p[p.length - 1] = [X, M]; return this.pull([x, n], p);
  }
  /* 拉直：直線經過的格都不比原路窄才跳過中間點 */
  see(a, b, lv) { const d = hypot(b[0] - a[0], b[1] - a[1]), k = Math.ceil(d / .4); for (let i = 1; i < k; i++) { const x = a[0] + (b[0] - a[0]) * i / k, n = a[1] + (b[1] - a[1]) * i / k, v = this.at(x, n); if (!v || v < lv) return false; } return true; }
  pull(a, p) { const out = []; let i = 0, c = a; while (i < p.length) { let j = i, lv = 3; for (let k = i; k < min(p.length, i + 14); k++) { lv = min(lv, this.at(...p[k])); if (this.see(c, p[k], min(2, lv))) j = k; } out.push(p[j]); c = p[j]; i = j + 1; } return out; }
  /* 離這條線多遠 */
  static off(x, n, a, b) { return segDist(x, n, a, b); }
}
export const length = (x, n, p) => p.reduce((s, q) => { const d = hypot(q[0] - x, q[1] - n); [x, n] = q; return s + d; }, 0);
