/* 走遍每一棟：真的用移動指令，從街上進門、上到最高、下到最低、再出門。鎮上的房子與玩家的十一種建築各三級都走 */
import test from 'node:test'; import assert from 'node:assert/strict';
import { map, abil, econ, T0 } from './data.mjs'; import { World, STEP } from '../web/js/sim/world.js'; import { shape } from '../web/js/sim/hold.js';
const fresh = () => new World(map, abil, { econ, seed: 7, now: T0 }), { hypot, atan2, abs } = Math;
/* 照路點走；每步都檢查沒站進牆裡、沒往下掉 */
export function walk(w, e, path, why = '') {
  let s = 0; for (const [i, q] of path.entries()) { let best = 1e9, stuck = 0; for (;;) { const dx = q[0] - e.x, dz = -q[1] - e.z, d = hypot(dx, dz); if (d < (i === path.length - 1 ? .12 : .16)) break; if (d < best - .01) { best = d; stuck = 0; } else if (++stuck > 90) return `${why} 卡在第 ${i}/${path.length} 點 差 ${d.toFixed(2)} 在 ${[e.x, -e.z, e.y].map(v => v.toFixed(2))} 往 ${q.map(v => v.toFixed(2))}`; const k = Math.min(1, d / .5); w.command(e.id, { mx: dx / d * k, mz: dz / d * k, walk: d < 1.2 }); w.step(); s += STEP; if (e.y < w.terrain.height(e.x, e.z, e.y) - .5) return why + ' 掉下去'; if (!w.terrain.free(e.x, e.z, e.rad * .9, e.y) && !w.terrain.free(e.x, e.z, e.rad * .9, w.terrain.height(e.x, e.z, e.y))) return `${why} 在牆裡 ${[e.x, -e.z, e.y].map(v => v.toFixed(2))}`; } if (q[2] !== undefined && abs(e.y - q[2]) > .6) return `${why} 第 ${i} 點高度差 ${(e.y - q[2]).toFixed(2)}`; } return s;
}
export function tour(w, e, r) {
  const f = r.fit(), [x, n] = r.world(r.S.door.u, r.S.front - 2.2 / r.s); e.x = x; e.z = -n; e.y = w.terrain.height(x, -n); e.vx = e.vz = e.vy = 0; if (!w.terrain.free(x, -n, .34, e.y)) return r.id + ' 門前被擋住'; let t = 0; const k1 = r.F.length - 1, far = k => { const l = f.spots.filter(s => s.k === k); return l.reduce((a, b) => hypot(b.u, b.v) > hypot(a.u, a.v) ? b : a, l[0]); };
  for (const k of [k1, 0]) { const s = far(k); if (!s) return `${r.id} 第 ${k} 層沒有位置`; const p = r.path(e.x, -e.z, e.y, k, s.u, s.v); if (!p) return `${r.id} 到不了第 ${k} 層`; const q = walk(w, e, p, `${r.id} ${r.name} 往第 ${k} 層`); if (typeof q === 'string') return q; if (abs(e.y - r.y(k)) > .2) return `${r.id} 沒站在第 ${k} 層`; t += q; }
  const p = r.exit(e.x, -e.z, e.y); if (!p) return r.id + ' 出不去'; const q = walk(w, e, [...p, [x, n]], `${r.id} ${r.name} 出門`); if (typeof q === 'string') return q; return w.terrain.room(e.x, -e.z, e.y) ? r.id + ' 沒出門' : t + q;
}
test('鎮上每一棟都進得去、上得去、下得去、出得來', () => {
  const w = fresh(), e = w.ents.get('player'), bad = []; let n = 0, t = 0; for (const r of w.terrain.rooms.values()) { assert.ok(r.F.length >= 2, r.id); const q = tour(w, e, r); if (typeof q === 'string') bad.push(q); else { n++; t += q; } } console.log(`鎮上 ${n}/${w.terrain.rooms.size} 間，走了 ${t.toFixed(0)} 秒`); assert.deepEqual(bad, []);
});
test('玩家的十一種建築各三級', () => {
  const w = fresh(), e = w.ents.get('player'), f = w.folk.get('player'), B = econ.hold.builds, bad = []; let n = 0; for (const b in B) for (const up of [0, 1]) for (let lv = 1; lv <= 3; lv++) { if (up && lv === 3) continue; const i = w.layout.mine.findIndex((p, i) => f.plots[i] && (!B[b].size || B[b].size === p.size)); assert.ok(i >= 0, b); const old = f.plots[i]; f.plots[i] = { ...old, b, lv, up: up ? { end: 1e15 } : null }; shape(w); const r = w.terrain.mine.find(q => q.id === 'm' + i); const q = r ? tour(w, e, r) : b + ' 沒有房間'; if (typeof q === 'string') bad.push(`${b} ${lv} 級${up ? '升級中' : ''}：${q}`); else n++; f.plots[i] = old; } console.log(`玩家的建築 ${n} 種狀態`); shape(w); assert.deepEqual(bad, []);
});
/* 每一間、每層、隔幾步站一次、轉八個方向：畫面四個角都還在屋裡，看不到牆外（鏡頭退出開著的門不算） */
test('在屋裡怎麼轉，鏡頭都不會切出牆或屋頂', async () => {
  const { FollowCam } = await import('../web/js/render/camera.js'), w = fresh(), T = w.terrain, bad = {}, seen = new Set(); let n = 0, out = 0, hid = 0;
  for (const R of T.rooms.values()) { if (seen.has(R.S.name)) continue; seen.add(R.S.name); for (let k = 0; k < R.F.length; k++) { const q = R.grid(k); for (let j = 1; j < q.h; j += 4) for (let i = 1; i < q.w; i += 4) { if (!q.a[j * q.w + i]) continue; const [x, z] = R.world(q.u0 + (i + .5) * .2, q.v0 + (j + .5) * .2), y = R.y0 + R.F[k].y * R.s;
    for (let a = 0; a < 8; a++) for (const pitch of [-.1, .2, .6]) { let L; const cam = { aspect: 1.6, fov: 65, near: .07, position: { set(...p) { cam.p = p; } }, lookAt(...p) { L = p; }, updateProjectionMatrix() {} }, c = new FollowCam(cam, T, a * Math.PI / 4); c.inn = 1; c.pitch = pitch; for (let s = 0; s < 40; s++) c.update({ x, y, z: -z }, .1); n++; if (c.cur < .85) hid++;
      const P = cam.p, f = P.map((v, i) => L[i] - v), l = hypot(...f), F = f.map(v => v / l), r = [-F[2], 0, F[0]], rl = hypot(...r), Rr = r.map(v => v / rl), U = [Rr[1] * F[2] - Rr[2] * F[1], Rr[2] * F[0] - Rr[0] * F[2], Rr[0] * F[1] - Rr[1] * F[0]], h = .07 * Math.tan(32.5 * Math.PI / 180), g = h * 1.6;
      if ([[1, 1], [1, -1], [-1, 1], [-1, -1]].some(([a, b]) => { const o = P.map((v, i) => v + F[i] * .07 + Rr[i] * g * a + U[i] * h * b), [u, v] = R.local(o[0], -o[2]); const f = (o[1] - R.y0) / R.s, S = R.S; let m = 0; while (m + 1 < R.F.length && f > R.F[m + 1].y) m++; return !R.zone(u, v) || f < R.F[0].y || R.zone(u, v) === 1 && f > (R.strip(u, v) >= 0 ? R.top(u, v, f) : R.F[m].y + R.F[m].ceil(S.slope === 'v' ? v - S.cv : u - S.cu)) + .01; }) && R.zone(...R.local(P[0], -P[2]))) { out++; bad[R.S.name + k] = (bad[R.S.name + k] || 0) + 1; } } } } }
  console.log(`鏡頭 ${seen.size} 種屋 ${n} 個角度，切出屋外 ${out}，退成第一人稱 ${(hid / n * 100).toFixed(1)}%`, JSON.stringify(bad)); assert.ok(out <= n * 1e-4, `切出 ${out}`);
});
