/* 每棟房子的內部：牆、樓層、樓梯、地窖、擺設、室內找路。純函式，碰撞、鏡頭、畫面、居民都問這裡。
   一種房型一份資料（data/rooms.json），擺設照用途清單自動排，種子不同位置就不同，排的時候保證門、樓梯、床邊都走得到。
   本地座標 u 向右、v 往屋後、門在 -v 那面，f 是離一樓地板的高度；全部是沒乘過房子縮放（s）的公尺。
   樓梯：所有樓層的梯段疊在同一塊地上，方向相同（t=0 低、t=1 高）。直梯靠牆，圓塔繞牆。 */
import { rng } from './rng.js';
const { abs, max, min, hypot, sin, cos, atan2, PI, floor, ceil, round, sign } = Math, SW = .96, RAD = Math.PI / 180, HEAD = 1.72, G = .2;
const seg = (u, v, a, b, c, d) => { const x = c - a, y = d - b, t = min(1, max(0, ((u - a) * x + (v - b) * y) / (x * x + y * y || 1))); return hypot(u - a - x * t, v - b - y * t); };
/* 房型：把資料補成好用的樣子，同一種只算一次 */
const memo = new WeakMap();
export function shell(D, name) {
  let m = memo.get(D); if (!m) memo.set(D, m = {}); if (m[name]) return m[name]; const q = D.shells[name], [cu, cv] = q.c, S = m[name] = { name, q, round: !!q.round, cu, cv, hw: q.hw, hd: q.hd, door: { u: q.door[0], w: q.door[1], h: q.door[2] }, front: -q.front, z: q.z, slope: q.roof?.[0] };
  const top = t => { if (!q.roof) return 99; const [, X, ZE, ZR, pw] = q.roof; return ZE + (ZR - ZE) * max(0, 1 - abs(t) / X) ** pw - .26 - .12 * max(0, 1 - abs(t) / X); }; S.roof = top;
  const F = S.F = [...(q.cel ? [[-(q.cel + .32), q.cel]] : []), ...q.lv].map(([y, h], k) => ({ y, h, k })); S.g = q.cel ? 1 : 0; F.forEach((f, k) => {
    f.R = q.round ? q.R[max(0, k - S.g)] : 0; f.cel = k < S.g; if (S.round || f.cel) { f.a = f.wa = f.R || (S.slope === 'v' ? q.hd : q.hw); f.kh = f.h; f.b = f.a; f.ceil = () => f.h; return; }
    const lim = S.slope === 'v' ? q.hd : q.hw, at = t => min(f.h, top(t) - f.y); f.ceil = at; f.a = lim; while (f.a > .8 && at(f.a) < 1.05) f.a -= .05; f.kh = at(f.a); f.wa = f.a; while (f.wa > .5 && at(f.wa) < HEAD) f.wa -= .02; f.b = f.a; while (f.b > .1 && at(f.b) < f.h - .02) f.b -= .05;
  });
  S.v0 = S.round ? cv - F[S.g].R : cv - q.hd; S.st = S.round ? arc(S) : run(S); if (!S.st) throw new Error('樓梯排不下 ' + name); return S;
}
/* 圓塔：貼著牆繞後半圈 */
function arc(S) { const ro = min(...S.F.map(f => f.R)) - .02, ri = ro - .92, a0 = 20 * RAD, a1 = 160 * RAD, m = (ri + ro) / 2, P = a => [S.cu + cos(a) * m, S.cv + sin(a) * m]; return { arc: true, ri, ro, a0, a1, w: ro - ri, P, len: m * (a1 - a0), p0: P(a0 - .30), p1: P(a1 + .30), mid: Array.from({ length: 9 }, (_, i) => P(a0 + (a1 - a0) * i / 8)) }; }
/* 直梯：試後牆與兩側、兩個方向，挑坡度最緩而且每層樓梯口都站得直的 */
function run(S) {
  const { F, cu, cv, hw, hd } = S, H = max(...F.slice(1).map((f, k) => f.y - F[k].y)); let best = null; for (const [ax, side] of [['u', 1], ['v', 1], ['v', -1]]) for (const dir of [1, -1]) {
    const E = ax === 'u' ? hw : hd, C = ax === 'u' ? cu : cv, X = (ax === 'u' ? hd : hw) - SW / 2, slope = S.slope === ax; let e = E - .84; for (const f of F.slice(1)) if (slope && !f.cel) e = min(e, f.wa - .47); if (!slope && F.some((f, k) => k && !f.cel && f.wa < X - .1)) continue; const L = min(e + E - .83, H * 1.45), b = e - L; if (L < H / 1.5) continue;
    let ok = true; for (let k = 1; k < F.length && ok; k++) if (!F[k].cel) for (let i = 0; i <= 10; i++) { const p = b + L * i / 10, y = F[k - 1].y + (F[k].y - F[k - 1].y) * i / 10; if (slope && S.roof(p) - y < 1.7) ok = false; } if (!ok) continue;
    const c = (ax === 'u' ? cv : cu) + side * X, A = C + dir * b, B = C + dir * e, near = ax === 'v' && min(A, B) - .7 < S.v0 + .9 && abs(c - S.door.u) < SW / 2 + S.door.w / 2 + .1; if (near) continue; const score = H / L + (ax === 'u' ? 0 : .06) + (dir < 0 ? .01 : 0); if (!best || score < best.score) best = { score, ax, side, dir, A, B, L, c, w: SW };
  }
  if (!best) return null; const o = best, Q = (p, q = o.c) => o.ax === 'u' ? [p, q] : [q, p]; o.P = t => Q(o.A + (o.B - o.A) * t); o.len = o.L; o.p0 = Q(o.A - o.dir * .42); o.p1 = Q(o.B + o.dir * .42); o.in = o.c - o.side * SW / 2; o.e = [Q(o.A, o.in), Q(o.B, o.in), Q(o.A, o.c + o.side * SW / 2), Q(o.B, o.c + o.side * SW / 2)]; o.mid = [o.P(0), o.P(1)]; return o;
}
const far = (o, u, v) => { if (o.r) return hypot(u - o.u, v - o.v) - o.r; const X = u - o.u, Q = v - o.v; return hypot(max(0, abs(X * o.c + Q * o.s) - o.w / 2), max(0, abs(Q * o.c - X * o.s) - o.d / 2)); };
export class Room {
  /* L：{ id, name 房型, use 用途, lv 等級, x, n, yaw, s, y0 一樓地板 } */
  constructor(D, L, dims) { Object.assign(this, L); this.D = D; this.S = shell(D, L.name); this.c = cos(L.yaw); this.sn = sin(L.yaw); this.dims = dims; this.F = this.S.F; this.g = this.S.g; const q = this.S; this.reach = (max(hypot(q.round ? q.F[0].R : max(abs(q.cu - q.hw), abs(q.cu + q.hw)), max(abs(q.front), q.round ? q.F[0].R : q.cv + q.hd))) + .5) * L.s; this.low = L.y0 + this.F[0].y * L.s; const f = this.F[this.F.length - 1]; this.high = L.y0 + (f.y + f.h) * L.s; }
  local(x, n) { const a = (x - this.x) / this.s, b = (n - this.n) / this.s; return [a * this.c + b * this.sn, b * this.c - a * this.sn]; }
  world(u, v) { u *= this.s; v *= this.s; return [this.x + u * this.c - v * this.sn, this.n + u * this.sn + v * this.c]; }
  y(k) { return this.y0 + this.F[k].y * this.s; }
  /* 0 外面、1 屋裡、2 門洞 */
  zone(u, v, m = 0) { const S = this.S; if (S.round ? hypot(u - S.cu, v - S.cv) < S.F[S.g].R + m : abs(u - S.cu) < S.hw + m && abs(v - S.cv) < S.hd + m) return 1; return v <= S.cv && v > S.front - .36 / this.s - m && abs(u - S.door.u) < S.door.w / 2 + .15 + m ? 2 : 0; }
  /* 在樓梯那一條上：回傳 0–1，不在就 -1 */
  strip(u, v) { const S = this.S, q = S.st; if (q.arc) { const a = u - S.cu, b = v - S.cv, r = hypot(a, b); if (r < q.ri || r > q.ro + .3) return -1; let t = atan2(b, a); if (t < -PI / 2) t += 2 * PI; return t < q.a0 || t > q.a1 ? -1 : (t - q.a0) / (q.a1 - q.a0); } const p = q.ax === 'u' ? u : v, x = q.ax === 'u' ? v : u; if (abs(x - q.c) > SW / 2 + .02) return -1; const t = (p - q.A) / (q.B - q.A); return t < 0 || t > 1 ? -1 : t; }
  height(u, v, f) {
    const F = this.F, z = this.zone(u, v); if (z === 2) return 0; const t = this.strip(u, v); let best = -Infinity, low = Infinity; const see = y => { if (y <= f + .65 && y > best) best = y; if (y < low) low = y; };
    if (t < 0) for (const q of F) see(q.y); else for (let k = 0; k + 1 < F.length; k++) see(F[k].y + t * (F[k + 1].y - F[k].y)); return best > -Infinity ? best : low;
  }
  level(f) { let k = 0; while (k + 1 < this.F.length && f > this.F[k + 1].y - .45) k++; return k; }
  /* 站不站得下：r 是半徑（沒乘縮放） */
  free(u, v, r, f) {
    const S = this.S, F = this.F, D = S.door, dw = D.w / 2 + .12, k = this.level(f), fl = F[k], gnd = abs(f) < .9; if (this.zone(u, v) === 2 && (S.round ? hypot(u - S.cu, v - S.cv) >= S.F[S.g].R : v < S.v0)) return gnd && abs(u - D.u) < dw - r;
    if (S.round) { const a = u - S.cu, b = v - S.cv, d = hypot(a, b), gate = gnd && b < 0 && abs(u - D.u) < dw - r; if (d > (this.strip(u, v) >= 0 ? S.st.ro : fl.R) - r && !gate) return false; }
    else { const at = S.slope === 'v'; if (abs(u - S.cu) > S.hw - r && (at || true)) return false; if (v - S.cv > S.hd - r) return false; if (v < S.v0 + r) { if (!gnd) return false; if (seg(u, v, S.cu - S.hw, S.v0, D.u - dw, S.v0) < r || seg(u, v, D.u + dw, S.v0, S.cu + S.hw, S.v0) < r) return false; } const t = at ? v - S.cv : u - S.cu; if (!fl.cel && k > S.g && f > fl.y - .3 && abs(t) > fl.wa) return false; }
    return this.rail(u, v, r, f, k) && this.stuff(k, u, v, r, f);
  }
  rail(u, v, r, f, k) {
    const S = this.S, q = S.st, F = this.F, n = F.length - 1, t = this.strip(u, v), flat = f < F[k].y + 1.5; r = min(r, .25); if (q.arc) {
      const a = u - S.cu, b = v - S.cv, d = hypot(a, b); let w = atan2(b, a); if (w < -PI / 2) w += 2 * PI; const E = z => [S.cu + cos(z) * q.ri, S.cv + sin(z) * q.ri, S.cu + cos(z) * (q.ro + .4), S.cv + sin(z) * (q.ro + .4)]; if (w > q.a0 && w < q.a1 && (abs(d - q.ri) < r || abs(d - q.ro) < r && t < 0)) return false;
      for (const [z, on] of [[q.a0, k === n && flat], [q.a1, k === 0 && flat]]) { const e = E(z); if (hypot(u - e[0], v - e[1]) < r) return false; if (on && seg(u, v, ...e) < r) return false; } return true;
    }
    const [a, b, c, d] = q.e; if (seg(u, v, ...a, ...b) < r) return false; if (k === n && flat && seg(u, v, ...a, ...c) < r) return false; if (k === 0 && flat && seg(u, v, ...b, ...d) < r) return false; return true;
  }
  stuff(k, u, v, r, f) { const y = this.F[k].y; for (const o of this.fit().solid[k]) if (f < y + o.h - .3 && far(o, u, v) < r) return false; return true; }
  /* 頭上的天花板（離一樓地板） */
  top(u, v, f) { const S = this.S, F = this.F, t = this.strip(u, v), k = this.level(f); if (this.zone(u, v) === 2) return S.door.h; if (t >= 0) { for (let i = 0; i + 1 < F.length; i++) { const y = F[i].y + t * (F[i + 1].y - F[i].y); if (y > f + .9) return y - .3; } const L = F[F.length - 1]; return L.y + L.ceil(S.slope === 'v' ? v - S.cv : u - S.cu); } return F[k].y + F[k].ceil(S.slope === 'v' ? v - S.cv : u - S.cu); }
  /* 鏡頭能不能在這裡 */
  /* 鏡頭盯著的那一點：在斜頂底下先降低、再往屋子中間靠，鏡頭才不會切出屋頂 */
  eye(x, n, y) { const [u, v] = this.local(x, n), f = (y - this.y0) / this.s, S = this.S; if (this.zone(u, v) !== 1) return null; for (let i = 0; i < 9; i++) { const U = u + (S.cu - u) * i / 8, V = v + (S.cv - v) * i / 8; for (const d of [0, .15, .3, .5]) if (this.air(U, V, f - d, .2)) { const w = this.world(U, V); return [w[0], this.y0 + (f - d) * this.s, -w[1]]; } } return null; }
  air(u, v, f, m = .18) {
    const S = this.S, D = S.door, z = this.zone(u, v), F = this.F; if (z === 2 && (S.round ? hypot(u - S.cu, v - S.cv) > S.F[S.g].R - m : v < S.v0 + m)) return abs(u - D.u) < D.w / 2 - .06 && f > .1 && f < D.h - .12; if (!z) return false; const t = this.strip(u, v); if (t >= 0) { for (let i = 0; i + 1 < F.length; i++) { const y = F[i].y + t * (F[i + 1].y - F[i].y); if (abs(f - y + .12) < .3) return false; } if (f > this.top(u, v, 99) - m || f < F[0].y + .1) return false; }
    let k = 0; while (k + 1 < F.length && f > F[k + 1].y) k++; const fl = F[k], x = S.slope === 'v' ? v - S.cv : u - S.cu; if (S.round) { if (hypot(u - S.cu, v - S.cv) > (t >= 0 ? S.st.ro : fl.R) - m) return false; } else if (abs(u - S.cu) > S.hw - m || abs(v - S.cv) > S.hd - m || !fl.cel && abs(x) > fl.a - m) return false; if (t < 0 && (f < fl.y + .1 || f > fl.y + fl.ceil(x) - (abs(x) > fl.b - .3 ? m * 3.2 : m))) return false;
    for (const o of this.fit().solid[k]) if (f < fl.y + o.h + .08 && far(o, u, v) < .1) return false; return true;
  }
  /* ── 擺設 ── 第一次有人靠近才排，結果只跟種子、用途、等級有關 */
  fit() { return this._fit ||= furnish(this); }
  /* ── 室內找路 ── 每層一張 20 公分的格子 */
  grid(k) {
    const g = (this._g ||= []); if (g[k]) return g[k]; const S = this.S, R = S.round ? S.F[k].R : 0, hw = R || S.hw, hd = R || S.hd, w = ceil(2 * hw / G), h = ceil(2 * hd / G), a = new Uint8Array(w * h), u0 = S.cu - hw, v0 = S.cv - hd, y = this.F[k].y; for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const u = u0 + (i + .5) * G, v = v0 + (j + .5) * G; if (this.strip(u, v) < 0 && this.free(u, v, .36, y)) a[j * w + i] = 1; } return g[k] = { a, w, h, u0, v0 };
  }
  cell(q, u, v, R = 9) { let b = -1, bd = 1e9; const i0 = floor((u - q.u0) / G), j0 = floor((v - q.v0) / G); for (let r = 0; r <= R; r++) { for (let j = j0 - r; j <= j0 + r; j++) for (let i = i0 - r; i <= i0 + r; i++) if (max(abs(i - i0), abs(j - j0)) === r && i >= 0 && j >= 0 && i < q.w && j < q.h && q.a[j * q.w + i]) { const d = hypot(q.u0 + (i + .5) * G - u, q.v0 + (j + .5) * G - v); if (d < bd) { bd = d; b = j * q.w + i; } } if (b >= 0 && r) break; } return b; }
  at(q, c) { return [q.u0 + (c % q.w + .5) * G, q.v0 + (floor(c / q.w) + .5) * G]; }
  /* 同一層從 a 走到 b：回傳轉折點，走不到回 null */
  walk(k, a, b) {
    const q = this.grid(k), s = this.cell(q, ...a), t = this.cell(q, ...b); if (s < 0 || t < 0) return null; if (s === t) return [this.at(q, t)]; const from = new Int32Array(q.a.length).fill(-2), Q = [s]; from[s] = -1; for (let h = 0; h < Q.length && from[t] === -2; h++) { const c = Q[h], x = c % q.w; for (const [i, j] of [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]]) { const X = x + i, d = c + i + j * q.w; if (X < 0 || X >= q.w || d < 0 || d >= q.a.length || !q.a[d] || from[d] !== -2) continue; if (i && j && (!q.a[c + i] || !q.a[c + j * q.w])) continue; from[d] = c; Q.push(d); } }
    if (from[t] === -2) return null; const p = []; for (let c = t; c >= 0; c = from[c]) p.push(c); p.reverse(); const see = (A, B) => { const m = ceil(hypot(B[0] - A[0], B[1] - A[1]) / .08); for (let i = 1; i < m; i++) { const x = floor((A[0] + (B[0] - A[0]) * i / m - q.u0) / G), y = floor((A[1] + (B[1] - A[1]) * i / m - q.v0) / G); if (!q.a[y * q.w + x]) return false; } return true; }, out = []; let i = 0; while (i < p.length - 1) { let j = i + 1; const A = this.at(q, p[i]); for (let m = p.length - 1; m > j; m--) if (see(A, this.at(q, p[m]))) { j = m; break; } out.push(this.at(q, p[j])); i = j; } return out;
  }
  /* 屋裡從 (u, v, f) 走到第 k 層的 (U, V)：回傳本地轉折點 [u, v, f]。door 代表門內一步 */
  route(u, v, f, k, U, V) {
    const st = this.S.st, F = this.F, out = [], add = (p, y) => out.push([p[0], p[1], y]); let c = this.level(f), a = [u, v]; const t = this.strip(u, v); if (t >= 0) { let i = 0; while (i + 2 < F.length && f > F[i + 1].y + t * (F[i + 2].y - F[i + 1].y) - .6) i++; const up = k > i; for (const [j, p] of [...st.mid.entries()].slice(up ? 0 : undefined).filter(([j]) => up ? j / (st.mid.length - 1) > t : j / (st.mid.length - 1) < t).sort((x, y) => up ? x[0] - y[0] : y[0] - x[0])) add(p, F[i].y + j / (st.mid.length - 1) * (F[i + 1].y - F[i].y)); c = up ? i + 1 : i; a = up ? st.p1 : st.p0; add(a, F[c].y); }
    while (c !== k) { const up = k > c, w = this.walk(c, a, up ? st.p0 : st.p1); if (!w) return null; for (const p of w) add(p, F[c].y); add(up ? st.p0 : st.p1, F[c].y); const i = up ? c : c - 1, n = st.mid.length - 1; for (let j = 0; j <= n; j++) { const e = up ? j : n - j; add(st.mid[e], F[i].y + e / n * (F[i + 1].y - F[i].y)); } c = up ? c + 1 : c - 1; a = up ? st.p1 : st.p0; add(a, F[c].y); }
    const w = this.walk(k, a, [U, V]); if (!w) return null; for (const p of w) add(p, F[k].y); return out;
  }
  /* 門外一步與門內一步（本地座標） */
  get out() { return [this.S.door.u, this.S.front - .75 / this.s]; }
  get inn() { return [this.S.door.u, this.S.v0 + .55]; }
  /* 世界座標版：從屋裡某點走到屋裡某點、進門、出門 */
  path(x, n, y, k, u, v) { const a = this.local(x, n), w = this.zone(...a) === 2 && a[1] < this.S.v0 + .1 || !this.zone(...a), r = w ? this.route(...this.inn, 0, k, u, v) : this.route(...a, (y - this.y0) / this.s, k, u, v); return r && [...(w ? [this.out, this.inn] : []).map(p => [...p, 0]), ...r].map(([a, b, f]) => [...this.world(a, b), this.y0 + f * this.s]); }
  exit(x, n, y) { const a = this.local(x, n); if (this.zone(...a) !== 1) return [this.world(...this.out)]; const r = this.route(...a, (y - this.y0) / this.s, this.g, ...this.inn); return r && [...r, [...this.inn, 0], [...this.out, 0]].map(([a, b, f]) => [...this.world(a, b), this.y0 + f * this.s]); }
}
/* ── 排家具 ── */
const TOPS = ['teaset', 'fruit', 'books', 'tablelamp', 'candles', 'vase'], HANG = { home: ['paint_lake', 'antlers', 'clock', 'mirror'], sleep: ['paint_keep', 'mirror', 'tapestry'], inn: ['antlers', 'clock', 'shieldwall', 'paint_lake', 'tapestry'], barracks: ['shieldwall', 'axewall', 'longbanner', 'longbanner'], armory: ['axewall', 'shieldwall'], hall: ['longbanner', 'longbanner', 'longbanner', 'tapestry', 'shieldwall', 'axewall', 'tapestry', 'clock'], hallup: ['tapestry', 'paint_keep', 'paint_lake', 'tapestry'], manor: ['tapestry', 'antlers', 'paint_keep'], master: ['mirror', 'tapestry'], library: ['paint_lake', 'clock'], belfry: ['longbanner', 'longbanner', 'tapestry', 'tapestry'], forge: ['shieldwall', 'axewall'], shop: ['clock', 'tapestry'], trade: ['clock', 'tapestry'], scribe: ['clock', 'paint_lake'], alch: ['herbs2'], guest: ['paint_lake', 'paint_keep', 'mirror'] };
function furnish(R) {
  const S = R.S, { F } = R, U = R.D.uses[R.use], solid = F.map(() => []), items = F.map(() => []), spots = [], lights = F.map(() => []), DIM = R.dims, r = rng(R.seed || 1), st = S.st, any = l => l[floor(r() * l.length)]; R._fit = { solid, items, spots, lights };
  for (let k = 0; k < F.length; k++) {
    const role = F[k].cel ? U[0] : U[min(U.length - 1, k - S.g + 1)], f = F[k], rad = f.R, hw = rad || S.hw, hd = rad || S.hd, T = hw * hd * (rad ? PI : 4), keep = [st.p0, st.p1].filter((_, i) => i === 0 ? k < F.length - 1 : k > 0); if (k === S.g) keep.push([S.door.u, S.v0 + .55], [S.door.u, S.v0 + 1.15]);
    /* 可走格：放一件就重算被它擋到的，走不通就不放 */
    const w = ceil(2 * hw / G), h = ceil(2 * hd / G), u0 = S.cu - hw, v0 = S.cv - hd, ok = new Uint8Array(w * h), P = c => [u0 + (c % w + .5) * G, v0 + (floor(c / w) + .5) * G]; let n0 = 0; for (let c = 0; c < w * h; c++) { const [u, v] = P(c); if (R.strip(u, v) < 0 && R.free(u, v, .36, f.y)) { ok[c] = 1; n0++; } }
    const near = (g, u, v, D = 1.1) => { let b = -1, bd = D; for (let c = 0; c < w * h; c++) if (g[c]) { const [a, e] = P(c), d = hypot(a - u, e - v); if (d < bd) { bd = d; b = c; } } return b; };
    const need = [], fits = o => { const g = ok.slice(); for (let c = 0; c < w * h; c++) if (g[c] && far(o, ...P(c)) < .37) g[c] = 0; let s = -1; const at = [...keep.map(p => [p, .34]), ...need, ...(o.need ? [[o.need, o.nr || 1.05]] : [])].map(([p, D]) => near(g, ...p, D)); if (at.some(c => c < 0)) return null; const seen = new Uint8Array(w * h), Q = [s = at[0] ?? g.indexOf(1)]; if (s < 0) return null; seen[s] = 1; let n = 0; for (let i = 0; i < Q.length; i++) { const c = Q[i], x = c % w; n++; for (const d of [1, -1, w, -w]) { const e = c + d; if (e < 0 || e >= w * h || abs(d) === 1 && floor(e / w) !== floor(c / w) || !g[e] || seen[e]) continue; seen[e] = 1; Q.push(e); } } if (at.some(c => !seen[c]) || n < n0 * .30) return null; return seen; };
    const box = (o, m = 0) => { const c = o.c, s = o.s, a = o.w / 2 + m, b = o.d / 2 + m; return [[-a, -b], [a, -b], [a, b], [-a, b], [0, -b], [0, b], [-a, 0], [a, 0], [0, 0]].map(([x, y]) => [o.u + x * c - y * s, o.v + x * s + y * c]); };
    const clear = (o, flat) => { for (const [u, v] of box(o)) { if (rad ? hypot(u - S.cu, v - S.cv) > rad - .02 : abs(u - S.cu) > S.hw - .02 || abs(v - S.cv) > S.hd - .02) return false; if (R.strip(u, v) >= 0) return false; const t = S.slope === 'v' ? v - S.cv : u - S.cu; if (!f.cel && !rad && (abs(t) > f.a - .02 || f.ceil(t) < o.h + .06)) return false; } if (flat) return true; for (const p of st.arc ? st.mid : [st.P(0), st.P(.25), st.P(.5), st.P(.75), st.P(1)]) if (far(o, ...p) < SW / 2 - .02) return false; for (const p of keep) if (far(o, ...p) < .42) return false; for (const q of solid[k]) for (const p of box(o)) if (far(q, ...p) < .02) return false; for (const q of solid[k]) for (const p of box(q)) if (far(o, ...p) < .02) return false; return true; };
    const wins = S.q.win.filter(q => q[0] === k - S.g && !f.cel), hid = (side, x, W, y1) => !rad && wins.some(q => q[1] === side && abs(q[2] - x) < q[4] / 2 + W / 2 - .05 && q[3] - q[5] / 2 < y1);
    const O = (id, u, v, yaw, H = 0) => { const d = DIM(id); return { id, k, u, v, yaw, c: cos(yaw), s: sin(yaw), w: d.w, d: d.d, h: d.h, y: H, ...(d.r ? { r: d.w / 2 } : {}) }; };
    const sides = [['b', 0], ['r', -PI / 2], ['l', PI / 2], ['f', PI]], wall = (id, gap, edge) => { const d = DIM(id), l = []; if (rad) { for (let i = 0; i < 28; i++) { const a = r() * 2 * PI, q = rad - .04 - d.d / 2 - d.w * d.w / 8 / rad - gap, o = O(id, S.cu + cos(a) * q, S.cv + sin(a) * q, a - PI / 2); l.push([r(), o]); } } else for (const [m, yaw] of sides) { const hz = m === 'b' || m === 'f', lim = (S.slope === 'v' ? hz : !hz) && !f.cel ? f.a : hz ? S.hd : S.hw, E = (hz ? S.hw : S.hd) - d.w / 2 - .05; if (E < 0) continue; for (let i = 0; i < 12; i++) { const x = edge ? (r() < .5 ? -1 : 1) * (E - r() * .25) : (r() * 2 - 1) * E, q = lim - d.d / 2 - .04 - gap, o = hz ? O(id, S.cu + x, S.cv + (m === 'b' ? q : -q), yaw) : O(id, S.cu + (m === 'r' ? q : -q), S.cv + x, yaw); o.side = m; const X = m === 'b' ? -x : m === 'l' ? -x : x; l.push([r() + (d.h > 1.1 && hid(m, X, d.w, d.h) ? 5 : 0) + (m === 'f' ? .25 : 0), o]); } } return l.sort((a, b) => a[0] - b[0]).map(q => q[1]); };
    const put = (o, g, flat) => { items[k].push(o); if (flat) return; if (g) ok.set(g); solid[k].push(o); if (o.need) need.push([o.need, o.nr || 1.05]); };
    { const g = fits({ u: 1e3, v: 1e3, r: .1 }); if (g) ok.set(g); }
    let last = null; const list = []; for (const [ids, where, n = 1] of R.D.sets[role]) for (let i = 0; i < n; i++) list.push([any(ids.split('|')), where, i, n]); for (let [id, where, i, n] of list) for (let tryB = 0; tryB < 2; tryB++) {
      const d = DIM(id); if (!d) throw new Error('沒有尺寸 ' + id); let c = []; if (where === 'rug') { const y = r() < .5 ? 0 : PI / 2; for (let q = 0; q < 14; q++) { const o = O(id, S.cu + (r() - .5) * hw * .5, S.cv + (r() - .6) * hd * .6, y); if (clear(o, true)) { o.flat = true; put(o, null, true); break; } } break; }
      if (where === 'wall') c = wall(id, 0); else if (where === 'corner') c = wall(id, 0, true); else if (where === 'keep') c = wall(id, 1.0).map(o => { o.need = [o.u - sin(o.yaw) * -1 * -(o.d / 2 + .5), o.v + cos(o.yaw) * (o.d / 2 + .5)]; return o; });
      else if (where === 'mid' || where === 'any') { for (let q = 0; q < 40; q++) { const m = where === 'mid' ? .15 + q / 40 : 1; c.push(O(id, S.cu + (r() * 2 - 1) * hw * .8 * m, S.cv + (r() * 2 - 1) * hd * .8 * m, floor(r() * 4) * PI / 2)); } }
      else if (where === 'by' && last) for (let q = 0; q < 10; q++) { const e = last, big = e.w > 1.8, a = big ? (i % 2 ? PI : 0) + 0 : i * 2 * PI / n + r() * 1.2, off = big ? (floor(i / 2) - (ceil(n / 2) - 1) / 2) * 1.05 + (r() - .5) * .3 : 0, D = (big ? e.d / 2 : /desk/.test(e.id) ? e.d / 2 : e.w / 2) + .10 + d.d / 2, x = big || /desk/.test(e.id) ? off : sin(a) * D, y = big || /desk/.test(e.id) ? (/desk/.test(e.id) ? -1 : cos(a)) * D : -cos(a) * D, u = e.u + x * e.c - y * e.s, v = e.v + x * e.s + y * e.c; c.push(O(id, u, v, atan2(e.u - u, -(e.v - v)))); }
      let done = null; for (const o of c) { if (!clear(o)) continue; if (/^(bed|cot|stool|chair|armchair|bench)/.test(id)) { o.need = [o.u, o.v]; if (/^(bed|cot)/.test(id)) o.nr = o.w / 2 + .75; } const g = fits(o); if (!g) continue; put(o, g); done = o; break; } if (done && where !== 'by') last = done; else if (!done && where !== 'by') last = null; if (!done) { if (id === 'bed_royal') { id = 'bed_oak'; tryB = -1; continue; } if (id === 'bed_oak') { id = 'cot'; tryB = 0; continue; } break; } tryB = 9;
      if (d.fire) lights[k].push({ u: done.u + sin(done.yaw) * .35, v: done.v - cos(done.yaw) * .35, y: d.fire, r: 5.5, c: 1.25, fire: true }); else if (d.light) lights[k].push({ u: done.u, v: done.v, y: d.h * .85, r: 3.4, c: .7 });
      if (d.top && T > 9 || /^(table|desk|cabinet|counter)/.test(id)) { const top = d.top || d.h, m = d.w > 1.8 ? 2 : 1; for (let q = 0; q < m; q++) { const t = any(TOPS), x = (q - (m - 1) / 2) * 1.0 + (r() - .5) * .2, o = O(t, done.u + x * done.c, done.v + x * done.s, done.yaw + (r() - .5) * .8, top); if (done.h + DIM(t).h > f.h) continue; items[k].push(o); if (/lamp|candle/.test(t)) lights[k].push({ u: o.u, v: o.v, y: top + .35, r: 2.6, c: .5 }); } }
    }
    /* 牆上掛的、天花板的燈 */
    if (!rad) for (const id of [...(HANG[role] || []), 'sconce', 'sconce', ...(T > 60 ? ['sconce', 'sconce', 'sconce', 'sconce'] : [])]) { const d = DIM(id); if (!d) continue; for (let q = 0; q < 16; q++) { const [m, yaw] = any(sides), hz = m === 'b' || m === 'f', sl = S.slope === 'v' ? hz : !hz; if (sl && f.kh < 1.9 && !f.cel) continue; const E = (hz ? S.hw : S.hd) - d.w / 2 - .15, x = (r() * 2 - 1) * E, X = m === 'b' || m === 'l' ? -x : x, H = min(f.h - d.h - .12, id === 'sconce' ? 1.55 : id === 'longbanner' ? .6 : 1.25); if (H < .4 || m === 'f' && k === S.g && abs(S.cu + x - S.door.u) < S.door.w / 2 + d.w / 2 + .2 || hid(m, X, d.w + .3, 9)) continue; const lim = hz ? S.hd : S.hw, o = hz ? O(id, S.cu + x, S.cv + (m === 'b' ? 1 : -1) * (lim - d.d / 2 - .11), yaw, H) : O(id, S.cu + (m === 'r' ? 1 : -1) * (lim - d.d / 2 - .11), S.cv + x, yaw, H); if (!sl && !f.cel && f.ceil(abs(x) + d.w / 2) < H + d.h) continue; if (items[k].some(p => !p.flat && p.y + p.h > H && far(p, o.u, o.v) < d.w / 2 + .1)) continue; if (st.ax && R.strip(o.u, o.v) >= 0) continue; items[k].push(o); if (id === 'sconce') lights[k].push({ u: o.u + sin(yaw) * .2, v: o.v - cos(yaw) * .2, y: H + .45, r: 3.2, c: .62 }); break; } }
    { const id = f.cel ? 'paperlamp' : T > 34 ? 'chandelier' : 'paperlamp', d = DIM(id), m = max(1, round(hw * 2 / 5.2)), c = f.h; if (c > 2.25 || true) for (let i = 0; i < m; i++) { const o = O(id, S.cu + (i - (m - 1) / 2) * 2 * hw / m, S.cv - hd * .12, 0, c - d.h - (c > 3 ? .5 : .08)); if (R.strip(o.u, o.v) >= 0) continue; o.hang = c; if (o.y > 1.75 || o.y > 1.3 && id === 'paperlamp') { items[k].push(o); lights[k].push({ u: o.u, v: o.v, y: o.y + .2, r: 4.6, c: .95 }); } else lights[k].push({ u: o.u, v: o.v, y: c - .3, r: 4, c: .6 }); } }
    /* 用得到的位置：床、椅、櫃檯後、爐邊。站點是旁邊走得到的格 */
    const seat = (o, kind, su = o.u, sv = o.v, D = 1.2) => { const c = near(ok, su, sv, D); if (c < 0) return; const p = P(c); spots.push({ kind, k, u: p[0], v: p[1], o, yaw: o.yaw }); }; for (const o of solid[k]) if (/^(bed_|cot)/.test(o.id)) seat(o, 'bed', o.u, o.v, 1.9); else if (/^(stool|chair|armchair|bench|throne)/.test(o.id)) seat(o, 'sit'); else if (o.id === 'counter') seat(o, 'keep', ...o.need); else if (/^hearth/.test(o.id)) seat(o, 'fire', o.u + sin(o.yaw) * 1.1, o.v - cos(o.yaw) * 1.1); else if (/^(workbench2|desk_oak|anvil|potionrack|stewpot|millstone|gearbox|loom)/.test(o.id)) seat(o, 'work', o.u + sin(o.yaw) * .9, o.v - cos(o.yaw) * .9);
    { const l = []; for (let c = 0; c < w * h; c++) if (ok[c]) l.push(c); for (let i = 0; i < 3 && l.length; i++) { const p = P(any(l)); spots.push({ kind: 'stand', k, u: p[0], v: p[1], yaw: r() * 6.28 }); } }
  }
  return R._fit;
}
/* 尺寸表：自製件、道具件、家具件 */
export function sizes(D, home) { const m = new Map(); return id => { let q = m.get(id); if (q) return q; const p = D.pieces[id], f = home?.items?.[id]; q = p ? { w: p[0], d: p[1], h: p[2], r: p[3] === 'c' } : f ? { w: f.w, d: f.d, h: f.h, top: f.top, light: f.light, fire: id === 'hearth2' ? .7 : id === 'brazier2' ? 1 : 0 } : null; if (!q) return null; m.set(id, q); return q; }; }
/* 全鎮的房間：地塊上的房子（連棟街屋拆成三戶）、大廳、廣場兵營、釣魚小屋。玩家蓋的由 hold.js 的 solids 補 */
const hash = s => { let h = 2166136261; for (const c of s) h = Math.imul(h ^ c.charCodeAt(0), 16777619); return h >>> 0; };
export function makeRooms(map, plots, raw) {
  const D = map.rooms, l = []; if (!D) return l; const dims = sizes(D, map.homeItems), add = (id, name, x, n, yaw, s, y, plot) => { const S = shell(D, name); l.push(new Room(D, { id, name, use: S.q.use, lv: 1, x, n, yaw, s, y0: y + S.z * s, seed: hash(id), plot }, dims)); };
  plots.forEach((p, i) => { if (p.kind.startsWith('site')) return; for (const name of D.split[p.kind] || [p.kind]) add('p' + i + (name.length > p.kind.length ? name.slice(-1) : ''), name, p.x + p.s * -.3, p.n + p.c * .3, p.yaw, p.scale, p.h - .03, i); });
  const T = map.town, U = map.hut, Y = map.yard.boxes[0]; add('hall', 'hall', T.x, T.n, PI / 2, 1, T.h); add('guard', 'guard', Y.x, Y.n, 0, 1, 0); add('fishhut', 'fishhut', U.x, U.n, -PI / 2, 1, 0); return l;
}
/* 玩家地塊上的建築 */
export function plotRoom(map, i, p, k, x, n, y) { const D = map.rooms, name = k.kind, S = shell(D, name); return new Room(D, { id: 'm' + i, name, use: D.body[k.add] || S.q.use, lv: k.lv, x, n, yaw: p.yaw, s: k.s, y0: y + S.z * k.s, seed: hash('m' + i + k.add + k.lv), mine: i }, map.roomDims ||= sizes(D, map.homeItems)); }
