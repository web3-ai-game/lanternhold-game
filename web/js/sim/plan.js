/* 地勢規劃：山丘、溪谷、曲線道路、廣場與房基合成一張高度圖。順序是天然地形 → 溪谷 → 道路／廣場／房基各自整平，邊緣用坡接起來。純函式 */
import { ground, noise, ss, segDist } from './terrain.js';
const { hypot, abs, max, min, floor, cos, sin, sqrt } = Math, CELL = 8;
const rect = (x, n, [a, b, c, d]) => { const p = max(a - x, x - c), q = max(b - n, n - d); return hypot(max(p, 0), max(q, 0)) + min(max(p, q), 0); };
/* 控制點 → 平滑曲線，每 step 公尺一點 */
export function curve(p, step = 4) {
  const out = [p[0]]; let acc = 0, last = p[0]; for (let i = 0; i + 1 < p.length; i++) { const a = p[i - 1] || p[i], b = p[i], c = p[i + 1], d = p[i + 2] || c; for (let k = 1; k <= 24; k++) { const t = k / 24, f = j => .5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t * t * t), q = [f(0), f(1)]; acc += hypot(q[0] - last[0], q[1] - last[1]); last = q; if (acc >= step) { out.push(q); acc = 0; } } }
  const e = p[p.length - 1], z = out[out.length - 1]; if (hypot(z[0] - e[0], z[1] - e[1]) < step * .4) out.pop(); out.push(e); return out;
}
/* 轉過角度的方塊：點到邊的距離，負值在裡面 */
export function boxDist(b, x, n) { const dx = x - b.x, dn = n - b.n, c = b.c ?? 1, s = b.s ?? 0, p = abs(dx * c + dn * s) - b.w / 2, q = abs(dn * c - dx * s) - b.d / 2; return hypot(max(p, 0), max(q, 0)) + min(max(p, q), 0); }
const memo = new WeakMap();
export function makePlan(map) { let P = memo.get(map); if (!P) memo.set(map, P = build(map)); return P; }
function build(map) {
  const L = map.lake, S = map.spur, Y = map.yard.rect, F = map.fort, pads = [], grid = new Map(), sgrid = new Map(), none = [];
  const put = (g, o, x0, n0, x1, n1) => { for (let i = floor(x0 / CELL); i <= floor(x1 / CELL); i++) for (let j = floor(n0 / CELL); j <= floor(n1 / CELL); j++) { const k = i * 4096 + j; let l = g.get(k); if (!l) g.set(k, l = []); l.push(o); } }, at = (g, x, n) => g.get(floor(x / CELL) * 4096 + floor(n / CELL)) || none;
  function natural(x, n) {
    const sy = max(0, rect(x, n, Y)), f = 1 - ss(5, 48, rect(x, n, F)), m = ss(2, 20, sy); let h = ground(x, n) * (1 - ss(0, 20, sy)) + noise(x / 27, n / 27) * .30 * ss(3, 26, sy);
    if (f > 0 && m > 0) { h += f * m * (noise(x / 33 + 4, n / 33) * 1.15 + noise(x / 12, n / 12 + 8) * .42); for (const q of map.hills) { const e = hypot((x - q.x) / q.rx, (n - q.n) / q.rn) + noise(x / 11 + q.x, n / 11) * .13; if (e < 1) h += q.h * m * (1 - ss(.08, 1, e)); } }
    if (f < 1) h += (1 - f) * ((noise(x / 88 + 9, n / 88) + .55 * noise(x / 41, n / 41 + 5)) * 5.2 + noise(x / 17, n / 17) * .7 + 1.2);
    const e = hypot((x - L.x) / L.rx, (n - L.n) / L.rn); if (e < 2) { const k = 1 - ss(1.15, 2, e); h += (.15 - h) * k; h -= L.deep * (1 - ss(.70, 1.06, e)); }
    for (const p of map.pads) { const d = max(0, abs(x - p.x) - p.w / 2, abs(n - p.n) - p.d / 2), k = p.k || 12; if (d < k) h += ((p.h || 0) - h) * (1 - ss(0, k, d)); }
    const q = hypot((x - S.x) / S.rx, (n - S.n) / S.rn); if (q < 1) { const k = 1 - ss(.30, .97, q); h += S.h * k * (.86 + .24 * noise(x / 19, n / 19)) + 9 * k * (1 - abs(noise(x / 11 + 3, n / 11))); }
    const a = max(0, abs(x) - 190), b = max(0, abs(n) - 190), v = hypot(a, b) - 88; if (v > 0) { const k = ss(0, 125, v), g = 1 - abs(noise(x / 104, n / 104 + 2)), g2 = 1 - abs(noise(x / 31 + 7, n / 31)); h += k * (30 + 62 * g * g + 15 * g2) + ss(110, 420, v) * 150 * g * g; }
    return h;
  }
  const relax = (h, fix, k) => { for (let it = 0; it < k; it++) { const o = h.slice(); for (let i = 0; i < h.length; i++) if (!fix[i]) h[i] = .5 * o[i] + .25 * (o[max(0, i - 1)] + o[min(h.length - 1, i + 1)]); } };
  /* 溪：河床比兩岸低一公尺多，結了冰可以走；尾端匯進池塘 */
  const R = map.stream, sp = curve(R.p, 3), sh = sp.map(p => natural(...p)); for (let i = 1; i < sh.length; i++) sh[i] = min(sh[i], sh[i - 1]); relax(sh, [], 10); const pond = { ...R.pond, h: sh[sh.length - 1] - 1.15 }, stream = sp.map((p, i) => [p[0], p[1], sh[i] - 1.15]);
  for (let i = 0; i + 1 < stream.length; i++) { const a = stream[i], b = stream[i + 1]; put(sgrid, { a, b }, min(a[0], b[0]) - 9, min(a[1], b[1]) - 9, max(a[0], b[0]) + 9, max(a[1], b[1]) + 9); }
  const proj = (x, n, a, b) => { const dx = b[0] - a[0], dn = b[1] - a[1]; return min(1, max(0, ((x - a[0]) * dx + (n - a[1]) * dn) / (dx * dx + dn * dn || 1))); };
  function brook(x, n) { let d = 99, h = 0; for (const s of at(sgrid, x, n)) { const t = proj(x, n, s.a, s.b), e = hypot(x - s.a[0] - (s.b[0] - s.a[0]) * t, n - s.a[1] - (s.b[1] - s.a[1]) * t); if (e < d) { d = e; h = s.a[2] + (s.b[2] - s.a[2]) * t; } } const e = hypot(x - pond.x, n - pond.n) * (1 + .16 * noise(x / 5, n / 5)) - pond.r + 1.5; if (e < d) { d = e; h = pond.h; } return [d, h]; }
  /* 廣場與道路：高度沿線抹平、限制坡度；碰到廣場、整地、先鋪好的路就對齊 */
  const squares = map.squares.map(([x, n, r, h]) => ({ x, n, r, h: h ?? natural(x, n) })), paths = [];
  const nearest = (x, n, skip) => { let d = 99, o = null; for (const s of at(grid, x, n)) if (s.path !== skip) { const t = proj(x, n, s.a, s.b), e = hypot(x - s.a[0] - (s.b[0] - s.a[0]) * t, n - s.a[1] - (s.b[1] - s.a[1]) * t) - s.path.w / 2; if (e < d) { d = e; o = { d: e, h: s.a[2] + (s.b[2] - s.a[2]) * t, x: s.a[0] + (s.b[0] - s.a[0]) * t, n: s.a[1] + (s.b[1] - s.a[1]) * t, path: s.path }; } } return o; };
  for (const q of map.roads) {
    const p = curve(q.p), fix = [], h = p.map((v, i) => { for (const s of squares) if (hypot(v[0] - s.x, v[1] - s.n) < s.r + 1) { fix[i] = 1; return s.h; } const o = nearest(...v); if (o && o.d < 1) { fix[i] = 1; return o.h; } const k = map.pads.find(k => abs(v[0] - k.x) < k.w / 2 && abs(v[1] - k.n) < k.d / 2); if (k) { fix[i] = 1; return k.h || 0; } if (rect(...v, Y) < 3) fix[i] = 1; return natural(...v); });
    relax(h, fix, 7); for (let it = 0; it < 60; it++) for (let i = 0; i + 1 < h.length; i++) { const lim = .19 * hypot(p[i + 1][0] - p[i][0], p[i + 1][1] - p[i][1]), d = h[i + 1] - h[i]; if (abs(d) <= lim) continue; const e = (abs(d) - lim) * Math.sign(d); if (fix[i] && fix[i + 1]) continue; if (fix[i]) h[i + 1] -= e; else if (fix[i + 1]) h[i] += e; else { h[i] += e / 2; h[i + 1] -= e / 2; } }
    const path = { id: q.id, w: q.w, dirt: !!q.dirt, pts: p.map((v, i) => [v[0], v[1], h[i]]), s: [0] }; for (let i = 1; i < p.length; i++) path.s.push(path.s[i - 1] + hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1])); path.len = path.s[path.s.length - 1]; paths.push(path);
    for (let i = 0; i + 1 < p.length; i++) { const a = path.pts[i], b = path.pts[i + 1]; put(grid, { a, b, path }, min(a[0], b[0]) - 14, min(a[1], b[1]) - 14, max(a[0], b[0]) + 14, max(a[1], b[1]) + 14); }
  }
  /* 沿路走 s 公尺處的位置、方向、彎度 */
  function along(q, s) { let i = 0; while (i < q.s.length - 2 && q.s[i + 1] < s) i++; const P = q.pts, t = min(1, max(0, (s - q.s[i]) / (q.s[i + 1] - q.s[i]))), dir = k => { const a = P[max(0, k - 1)], b = P[min(P.length - 1, k + 1)], l = hypot(b[0] - a[0], b[1] - a[1]); return [(b[0] - a[0]) / l, (b[1] - a[1]) / l]; }, u = dir(i), v = dir(i + 1), ux = u[0] + (v[0] - u[0]) * t, un = u[1] + (v[1] - u[1]) * t, l = hypot(ux, un); return { x: P[i][0] + (P[i + 1][0] - P[i][0]) * t, n: P[i][1] + (P[i + 1][1] - P[i][1]) * t, ux: ux / l, un: un / l, a: Math.atan2(un, ux), k: (u[0] * v[1] - u[1] * v[0]) / (q.s[i + 1] - q.s[i]) }; }
  const padg = new Map();
  function addPad(p) { const r = hypot(p.w, p.d) / 2 + 6; pads.push(p); put(padg, p, p.x - r, p.n - r, p.x + r, p.n + r); }
  /* 門前小徑：從門口接到大路，坡度放寬一點，陡的地方由擺放程式鋪石階 */
  const tgrid = new Map(), trails = []; function addTrail(p, w) {
    const fix = [], h = p.map((v, i) => { for (const s of squares) if (hypot(v[0] - s.x, v[1] - s.n) < s.r + .5) { fix[i] = 1; return s.h; } const o = nearest(...v); if (o && o.d < .6) { fix[i] = 1; return o.h; } for (const k of at(padg, ...v)) if (boxDist(k, ...v) < .6) { fix[i] = 1; return k.h; } return natural(...v); }); relax(h, fix, 5);
    for (let it = 0; it < 80; it++) for (let i = 0; i + 1 < h.length; i++) { const lim = .36 * hypot(p[i + 1][0] - p[i][0], p[i + 1][1] - p[i][1]), d = h[i + 1] - h[i]; if (abs(d) <= lim || fix[i] && fix[i + 1]) continue; const e = (abs(d) - lim) * Math.sign(d); if (fix[i]) h[i + 1] -= e; else if (fix[i + 1]) h[i] += e; else { h[i] += e / 2; h[i + 1] -= e / 2; } }
    const path = { w, pts: p.map((v, i) => [v[0], v[1], h[i]]) }; trails.push(path); for (let i = 0; i + 1 < p.length; i++) { const a = path.pts[i], b = path.pts[i + 1]; put(tgrid, { a, b, path }, min(a[0], b[0]) - 4, min(a[1], b[1]) - 4, max(a[0], b[0]) + 4, max(a[1], b[1]) + 4); } return path;
  }
  /* 最後的高度：各整平面依遠近加權，自己的範圍內說了算 */
  function raw(x, n) {
    let h = natural(x, n); const [ds, hs] = brook(x, n); if (ds < 5) h += (hs - h) * (1 - ss(1.5, 5, ds)); let W = 0, H = 0; const add = (w, v) => { const u = w / (1.002 - w); W += u; H += u * v; };
    for (const l of [at(grid, x, n), at(tgrid, x, n)]) if (l.length) { const seen = []; for (const s of l) if (!seen.includes(s.path)) seen.push(s.path); for (const q of seen) { let d = 99, v = 0; for (const s of l) if (s.path === q) { const t = proj(x, n, s.a, s.b), e = hypot(x - s.a[0] - (s.b[0] - s.a[0]) * t, n - s.a[1] - (s.b[1] - s.a[1]) * t) - q.w / 2; if (e < d) { d = e; v = s.a[2] + (s.b[2] - s.a[2]) * t; } } const e = 1.3 + 4.2 * ss(2, 6, ds); if (d < e) add(1 - ss(.25, e, d), v); } }
    for (const s of squares) { const d = hypot(x - s.x, n - s.n) - s.r; if (d < 6) add(1 - ss(.3, 6, d), s.h); }
    for (const p of at(padg, x, n)) { const d = boxDist(p, x, n), k = p.k || 4.6; if (d < k) add(1 - ss(.5, k, d), p.h); }
    return (h + H) / (1 + W);
  }
  const road = (x, n, skip) => { const o = nearest(x, n, skip); let d = o ? o.d : 99; for (const s of squares) d = min(d, hypot(x - s.x, n - s.n) - s.r); return d; };
  return { raw, natural, trails, addTrail, paths, squares, stream, pond, brook, nearest, road, along, addPad, pads };
}
