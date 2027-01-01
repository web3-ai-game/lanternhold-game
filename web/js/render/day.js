/* 長夜：現實一天裡白天只有幾小時（map.json 的 sun）。算出這一刻的日光或月光、暗面顏色、燈火強度，寫進材質共用的參數 */
import { Vector3 } from 'three/webgpu';
import { U } from './paint.js';
const { sin, cos, min, max, PI } = Math, V = (x, y, z) => new Vector3(x, y, z), ss = (a, b, v) => { const t = min(1, max(0, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
export const DAY = V(.36, .46, .76);      // 戶外暗面此刻的顏色；屋裡、地下的光從這裡漸變過去
const C = { sky: [V(.072, .112, .285), V(.36, .46, .76)], lo: [V(.055, .085, .20), V(.38, .48, .78)], hi: [V(.15, .22, .42), V(1.30, 1.06, .78)], sun: V(1.36, 1.05, .70), low: V(1.30, .62, .30), moon: V(.24, .35, .66) }, c = V(0, 0, 0);
export const lightAt = (h, s) => min(ss(s.from - s.dusk, s.from + s.dusk, h), 1 - ss(s.to - s.dusk, s.to + s.dusk, h));
export function setDay(h, s) {
  const k = lightAt(h, s), up = k > .5, u = (h - s.from) / (s.to - s.from), v = (((h - s.to) % 24) + 24) % 24 / (24 - s.to + s.from), q = Math.round((up ? u : v) * (up ? 240 : 480)) / (up ? 240 : 480), a = up ? 1.75 - q * 1.9 : -.35 + q * 1.5, e = up ? .20 + .34 * sin(PI * min(1, max(0, q))) : .62 + .22 * sin(PI * q);      // 日月一格一格走，影子才不會一直微微抖
  U.sun.value.set(cos(e) * sin(a), sin(e), cos(e) * cos(a)); U.night.value = 1 - k; U.dusk.value = Math.max(0, 1 - Math.abs(k - .42) * 1.9) ** 1.5; const w = h < 12 ? 1.75 : -.15; U.west.value.set(sin(w), .02, cos(w)).normalize();
  const sun = U.sunC.value; if (up) sun.copy(C.low).lerp(C.sun, ss(.5, 1, k)).multiplyScalar(ss(.5, .85, k)); else sun.copy(C.moon).multiplyScalar(1 - ss(.15, .5, k)); DAY.copy(C.sky[0]).lerp(C.sky[1], k); U.sky.value.copy(DAY); U.amb.value.copy(DAY); U.lo.value.copy(C.lo[0]).lerp(C.lo[1], k); U.hi.value.copy(C.hi[0]).lerp(C.hi[1], k).addScaledVector(c.copy(C.low).multiplyScalar(.25), U.dusk.value); U.fire.value = 1 + (1 - k) * .55; return k;
}
