/* 地形與碰撞的唯一來源：純函式，不碰畫面。座標同 three：x 右、z 朝南（z = -n）、y 上。
   高度每 40 公尺一格、1 公尺一點，走到才算；畫面近處用同一份格點，所以腳不會陷進雪裡。 */
import { Home } from './homegeo.js';
import { makeRooms } from './rooms.js';
const { hypot, floor, abs, max, min, sin, cos } = Math;
export const ss = (a, b, v) => { const t = min(1, max(0, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
const h2 = (i, j) => { let s = Math.imul(i, 374761393) + Math.imul(j, 668265263) | 0; s = Math.imul(s ^ s >>> 13, 1274126177); return ((s ^ s >>> 16) >>> 0) / 2147483648 - 1; };
export function noise(x, y) { const i = floor(x), j = floor(y), a = x - i, b = y - j, u = a * a * (3 - 2 * a), v = b * b * (3 - 2 * b), p = h2(i, j), q = h2(i + 1, j), r = h2(i, j + 1), s = h2(i + 1, j + 1); return p + (q - p) * u + (r - p + (p - q - r + s) * u) * v; }
/* 廣場的起伏公式與 blend/kit.py 的 G() 相同，改一邊要改另一邊 */
export const ground = (x, n) => ss(15, 28, hypot(x - 1, n)) * (1 - ss(12, 17, n)) * (.5 + .5 * sin(x * .21 + 1) * cos(n * .17)) * 1.3;
export function segDist(x, n, a, b) { const dx = b[0] - a[0], dn = b[1] - a[1], t = min(1, max(0, ((x - a[0]) * dx + (n - a[1]) * dn) / (dx * dx + dn * dn || 1))); return hypot(x - a[0] - dx * t, n - a[1] - dn * t); }
export const TILE = 40, CELL = 16;
class Grid { constructor() { this.m = new Map(); } add(o, x0, n0, x1, n1) { for (let i = floor(x0 / CELL); i <= floor(x1 / CELL); i++) for (let j = floor(n0 / CELL); j <= floor(n1 / CELL); j++) { const k = i * 4096 + j; let l = this.m.get(k); if (!l) this.m.set(k, l = []); l.push(o); } } at(x, n) { return this.m.get(floor(x / CELL) * 4096 + floor(n / CELL)) || none; } }
const none = [], hit = (o, x, n, rad) => { if (o.k === 'c') return hypot(x - o.x, n - o.n) < o.r + rad; if (o.k === 'l') return segDist(x, n, o.a, o.b) < o.r + rad; const X = x - o.x, Q = n - o.n, dx = max(0, abs(X * o.c + Q * o.s) - o.w / 2), dn = max(0, abs(Q * o.c - X * o.s) - o.d / 2); return dx * dx + dn * dn < rad * rad; };
export function makeTerrain(map, lay) {
  /* dyn：會變的擋路物，一組一組放（見 hold.js 的 solids） */
  const dyn = new Map(), moved = (x, n, rad, skip, up) => { for (const [k, g] of dyn) if (k !== skip && abs(x - g.x) < g.R + rad && abs(n - g.n) < g.R + rad) for (const o of g.l) if ((up === undefined || o.tall && up < o.tall) && hit(o, x, n, rad)) return true; return false; };
  const raw = lay.raw, E = map.size / 2, cave = map.cave, lake = map.lake, tiles = new Map(), G = new Grid(), Pf = new Grid(), M = 1.2, Y = map.yard.rect;
  for (const b of lay.boxes) { const c = abs(b.c ?? 1), t = abs(b.s ?? 0), p = (c * b.w + t * b.d) / 2 + M, q = (t * b.w + c * b.d) / 2 + M; G.add({ c: 1, s: 0, ...b, k: 0 }, b.x - p, b.n - q, b.x + p, b.n + q); } for (const c of lay.circles) G.add({ k: 1, ...c }, c.x - c.r - M, c.n - c.r - M, c.x + c.r + M, c.n + c.r + M);
  for (const c of lay.caps) { const n = Math.ceil(hypot(c.b[0] - c.a[0], c.b[1] - c.a[1]) / 12); for (let i = 0; i < n; i++) { const at = t => [c.a[0] + (c.b[0] - c.a[0]) * t, c.a[1] + (c.b[1] - c.a[1]) * t], a = at(i / n), b = at((i + 1) / n), r = c.r + M; G.add({ k: 2, a, b, r: c.r, tall: c.tall }, min(a[0], b[0]) - r, min(a[1], b[1]) - r, max(a[0], b[0]) + r, max(a[1], b[1]) + r); } }
  for (const p of lay.platforms) Pf.add(p, p.x - p.w / 2, p.n - p.d / 2, p.x + p.w / 2, p.n + p.d / 2);
  /* 礦道：回傳離通道邊緣多遠（負值在裡面）與頂高 */
  function inCave(x, n) { let d = 9, c = 0; if (x < 100 || x > 178 || n < -36 || n > 28) return [9, 0]; for (const [a, b, r, top] of cave.segs) { const q = segDist(x, n, a, b) - r; if (q < .2) c = max(c, top); d = min(d, q); } return [d, c]; }
  function tile(i, j) {
    const k = i * 512 + j; let t = tiles.get(k); if (t) return t; const N = TILE + 1, r = new Float32Array(N * N); let h = r; for (let a = 0; a < N; a++) for (let b = 0; b < N; b++) r[a * N + b] = raw(i * TILE + a, j * TILE + b);
    if (i * TILE < 178 && i * TILE + TILE > 98 && j * TILE < 30 && j * TILE + TILE > -38) { h = r.slice(); for (let a = 0; a < N; a++) for (let b = 0; b < N; b++) { const [d] = inCave(i * TILE + a, j * TILE + b); if (d < 1) h[a * N + b] = cave.floor + (r[a * N + b] - cave.floor) * ss(0, .9, d); } }
    tiles.set(k, t = { r, h }); return t;
  }
  function land(x, n, key = 'h') { const i = floor(x / TILE), j = floor(n / TILE), t = tile(i, j)[key], a = x - i * TILE, b = n - j * TILE, p = min(TILE - 1, floor(a)), q = min(TILE - 1, floor(b)), u = a - p, v = b - q, N = TILE + 1, A = t[p * N + q], B = t[(p + 1) * N + q], C = t[(p + 1) * N + q + 1], D = t[p * N + q + 1]; return u > v ? A + (B - A) * u + (C - B) * v : A + (D - A) * v + (C - D) * u; }
  /* 走得進去的房子：rooms 是鎮上固定的，mine 是玩家蓋的（hold.js 的 solids 換）。room() 找出這一點在哪一棟的牆內或門洞 */
  const rooms = new Map(), RG = new Grid(), mine = []; for (const r of makeRooms(map, lay.plots)) { rooms.set(r.id, r); RG.add(r, r.x - r.reach, r.n - r.reach, r.x + r.reach, r.n + r.reach); }
  const inside = (r, x, n, y) => abs(x - r.x) < r.reach && abs(n - r.n) < r.reach && (y === undefined || y > r.low - 1 && y < r.high) && r.zone(...r.local(x, n)) > 0;
  function room(x, n, y) { for (const r of RG.at(x, n)) if (inside(r, x, n, y)) return r; for (const r of mine) if (inside(r, x, n, y)) return r; return null; }
  const home = lay.home ? new Home(lay.home) : null;
  /* 自家屋子：腳在地面以下很多才算進了地下室；hut 是地面上房子那一塊 */
  const hut = (x, n, m = 0) => home && abs(x - home.x) < 13 && abs(n - home.n) < 13 && home.over(...home.local(x, n), m);
  const under = (x, n, feet) => !!home && feet !== undefined && !room(x, n, feet) && (hut(x, n, -.4) ? feet < home.y0 - .9 : home.near(x, n) && feet < base(x, n) - 1.5); if (home) {
    home.under = under;
    /* 人真的在自家屋子或地下室的範圍內。附近的溪谷和街道比屋子低，只看高度會把站在街上的人當成在地下，外面整個變黑 */
    home.beneath = (x, n, feet) => home.over(...home.local(x, n)) || under(x, n, feet);
  }
  const base = (x, n) => x > Y[0] && x < Y[2] && n > Y[1] && n < Y[3] ? ground(x, n) : land(x, n);
  const bare = (x, z) => { let h = base(x, -z); for (const p of Pf.at(x, -z)) if (abs(x - p.x) < p.w / 2 && abs(-z - p.n) < p.d / 2) h = max(h, p.h); return h; };      // 不管屋裡地板的地面高
  function height(x, z, feet) { const n = -z; if (home) { if (under(x, n, feet)) return home.height(...home.local(x, n), feet); if (hut(x, n)) return home.height(...home.local(x, n), feet ?? home.y0); } const R = room(x, n, feet); if (R) return R.y0 + R.height(...R.local(x, n), feet === undefined ? 0 : (feet - R.y0) / R.s) * R.s; let h = base(x, n); for (const p of Pf.at(x, n)) if (abs(x - p.x) < p.w / 2 && abs(n - p.n) < p.d / 2) h = max(h, p.h); return h; }
  function free(x, z, rad, feet, skip) {
    const n = -z; if (home) { if (under(x, n, feet)) return home.free(...home.local(x, n), rad, feet, skip); if (hut(x, n, rad) && !home.top(...home.local(x, n), rad, feet, skip)) return false; }
    const R = room(x, n, feet); if (R) return R.free(...R.local(x, n), rad / R.s, (feet - R.y0) / R.s);
    if (abs(x) > E - 4 || abs(n) > E - 4 || moved(x, n, rad, skip)) return false;
    for (const o of G.at(x, n)) {
      if (o.k === 0) { const X = x - o.x, Q = n - o.n, dx = max(0, abs(X * o.c + Q * o.s) - o.w / 2), dn = max(0, abs(Q * o.c - X * o.s) - o.d / 2); if (dx * dx + dn * dn < rad * rad) return false; }
      else if (o.k === 1) { const dx = x - o.x, dn = n - o.n, R = o.r + rad; if (dx * dx + dn * dn < R * R) return false; }
      else if (segDist(x, n, o.a, o.b) < o.r + rad) return false;
    }
    const wet = hypot((x - lake.x) / lake.rx, (n - lake.n) / lake.rn) < 1.3, up = wet && feet < lake.level + .5 ? 1.6 : .45;      // 人在淺水裡可以直接爬上碼頭
    const here = height(x, z, feet); if (here < lake.level && (here < lake.level - .55 || feet > here + .6) && wet) return false;      // 水深過膝不能再走，也不能從碼頭掉下水
    for (let i = 0; i < 8; i++) { const c = cos(i * Math.PI / 4), s = sin(i * Math.PI / 4), h = height(x + c * rad, z + s * rad, feet); if (h > feet + up) return false; const w = rad + .45; if (!hut(x + c * w, n - s * w) && base(x + c * w, n - s * w) > max(feet, here) + w * 1.02) return false; }
    return true;
  }
  /* 萬一卡進夾縫：找最近的空位，最遠 2 公尺 */
  function rescue(x, z, rad, feet) { for (let r = .15; r <= 2; r += .15) for (let i = 0; i < 16; i++) { const X = x + cos(i * Math.PI / 8) * r, Z = z + sin(i * Math.PI / 8) * r, h = height(X, Z, feet); if (abs(h - feet) < 2.2 && free(X, Z, rad, h)) return [X, Z, h]; } return null; }
  function ceil(x, z, y) { if (home && y !== undefined && (under(x, -z, y) || hut(x, -z))) return home.ceil(...home.local(x, -z), y); const R = y !== undefined && room(x, -z, y); if (R) return R.y0 + R.top(...R.local(x, -z), (y - R.y0) / R.s) * R.s; const [d, c] = inCave(x, -z); return d < .4 ? c : Infinity; }
  /* 從 p 往 d 走多遠會撞到地面、牆、屋或礦道頂（鏡頭用） */
  function ray(p, d, maxd, step = .2) {
    /* 在屋裡或地下室：鏡頭留在有空氣的地方 */
    if (home && (under(p[0], -p[2], p[1] - .6) || hut(p[0], -p[2], -.3))) { maxd = min(maxd, home.shaftRay(...home.local(p[0], -p[2]), d[0] * home.c - d[2] * home.s, -d[2] * home.c - d[0] * home.s)); for (let t = step; t <= maxd; t += step) if (!home.air(...home.local(p[0] + d[0] * t, -p[2] - d[2] * t), p[1] + d[1] * t)) return t - step; return maxd; }
    /* 平常離牆留 .45。人貼著牆時頭已經在這一圈裡，那面牆就只留「人離它多遠」，不然鏡頭會整個撞到臉上 */
    const gap = (o, x, n) => o.k === 0 ? hypot(max(0, abs((x - o.x) * o.c + (n - o.n) * o.s) - o.w / 2), max(0, abs((n - o.n) * o.c - (x - o.x) * o.s) - o.d / 2)) : o.k === 1 ? hypot(x - o.x, n - o.n) - o.r : segDist(x, n, o.a, o.b) - o.r, room0 = new Map(), keep = o => { let m = room0.get(o); if (m === undefined) room0.set(o, m = min(o.k === 0 ? .45 : .3, gap(o, p[0], -p[2]) - .03)); return m; };
    let R = room(p[0], -p[2], p[1] - .6), Z = 1, own = R; const top = ceil(p[0], p[2]) < Infinity;
    for (let t = step; t <= maxd; t += step) {
      const x = p[0] + d[0] * t, y = p[1] + d[1] * t, z = p[2] + d[2] * t, n = -z;
      /* 從屋裡看：待在有空氣的地方，只能從門洞出去；剛出門那一段不算撞到自家門框 */
      if (R) { const [u, v] = R.local(x, n), q = R.zone(u, v); if (q) { if (!R.air(u, v, (y - R.y0) / R.s)) return t - step; Z = q; continue; } if (Z !== 2) return t - step; R = null; }
      if (own) { const [u, v] = own.local(x, n), S = own.S; if (v > S.front - 1.1 && abs(u - S.door.u) < S.door.w / 2 + .5 && y > own.y0 + .3 && y < own.y0 + S.door.h * own.s - .1) continue; own = null; }
      if (y < height(x, z) + .25) return t - step; if (top) { const [e, c] = inCave(x, n); if (e > -.35 && x > 108 || c && y > c - .55 - max(0, 1.2 + e) * .8) return t - step; }
      if (moved(x, n, .35, null, y)) return t - step; for (const o of G.at(x, n)) if (o.tall && y < o.tall && gap(o, x, n) < keep(o)) { /* 取樣是一格 20 公分，再往回夾準，鏡頭才不會一階一階跳 */ let a = t - step, b = t; for (let i = 0; i < 5; i++) { const q = (a + b) / 2; if (gap(o, p[0] + d[0] * q, -p[2] - d[2] * q) < keep(o)) b = q; else a = q; } return a; }
    }
    return maxd;
  }
  function zone(x, z, y) { const n = -z; if (home) { if (under(x, n, y)) return 'b' + max(1, home.level(y)); if (hut(x, n, -.4)) return 'home'; } for (const [id, a, b, c, d] of map.zones) if (x > a && x < c && n > b && n < d) return id; return 'wild'; }
  return { map, dyn, home, rooms, mine, room, bare, height, free, rescue, ray, ceil, zone, raw, tile, land, inCave, tiles, near: (x, n) => G.at(x, n) };
}
