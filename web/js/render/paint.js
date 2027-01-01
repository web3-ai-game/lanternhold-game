/* 手繪厚塗材質：光影大多畫在底色裡（筆觸、凹處壓深、邊角提亮），即時光只補一層柔的明暗。不描邊、不走寫實高光。 */
import * as THREE from 'three/webgpu';
import { attribute, texture, uv, float, vec2, vec3, vec4, uniform, renderGroup, mix, step, floor, smoothstep, clamp, max, min, pow, exp, dot, normalize, length, abs, sin, cos, fract, normalView, normalWorld, positionLocal, positionWorld, positionView, positionGeometry, positionViewDirection, cameraPosition, cameraViewMatrix, time, fog, mx_noise_float, Fn, atan, asin, luminance, reflect, instanceIndex, hash, mod, faceDirection, screenCoordinate, textureLoad, ivec2, int, varying, normalLocal } from 'three/tsl';
const lin = h => { const c = new THREE.Color(h); return vec3(c.r, c.g, c.b); };
export const U = { sun: uniform(new THREE.Vector3(.58, .47, .60).normalize()), lamp: uniform(new THREE.Color('#FFB84A')), near: uniform(new THREE.Vector3(0, 0, 30)), fogK: uniform(1), gray: uniform(0), sunK: uniform(1), dye: uniform(new THREE.Color('#B3261E')), dyeK: uniform(0), flame: uniform(0), out: uniform(1), night: uniform(0), dusk: uniform(0), fire: uniform(1), west: uniform(new THREE.Vector3(1, 0, 0)), sunC: uniform(new THREE.Vector3(1.36, 1.05, .70)), lo: uniform(new THREE.Vector3(.38, .48, .78)), hi: uniform(new THREE.Vector3(1.30, 1.06, .78)), sky: uniform(new THREE.Vector3(.36, .46, .76)), amb: uniform(new THREE.Vector3(.36, .46, .76)), room: uniform(new THREE.Vector3(.30, .25, .24)), fur: uniform(new THREE.Vector3(.62, .50, .42)), y0: uniform(-1e4), house: uniform(new THREE.Vector4(0, 0, -1, -1)), cutA: uniform(new THREE.Vector4(0, 0, 1, 0)), cutB: uniform(new THREE.Vector4()), cutC: uniform(new THREE.Vector4(0, 0, 0, 0)), cutD: uniform(new THREE.Vector4()), cutE: uniform(new THREE.Vector4()), cutF: uniform(new THREE.Vector4()) };      // 日夜由 day.js 調，天氣、染色、附魔由 works.js 調
for (const k in U) U[k].setGroup(renderGroup);      // 一定要：放在物件群組時，不會動的網格（房子、地形、屋裡的牆）只送第一次的值，天氣與換樓層的光都不會跟著變
const SUN = U.sunC, SKY = U.sky, FIRE = vec3(1.0, .50, .16).mul(U.fire), DIM = mix(vec3(1), vec3(.12, .175, .33), U.night);      // 白天是斜陽：亮面偏金、暗面偏藍紫；夜裡換成月光，烘進貼圖的燈火加強。DIM 給不吃光照的東西（水、煙、雲）
/* 走近的那一棟：屋裡與門洞那塊空間，外殼、地形、雪都挖掉（見 render/rooms.js 的 hole）。
   A 位置與轉向、B 中心與半寬、C 地板高／最低處／圓的半徑／縮放（0 代表沒有）、D 門、E 屋頂斜面、F 門高／頂樓高／斜向／上層半徑 */
function hollow(p) {
  const { cutA: A, cutB: B, cutC: C, cutD: D, cutE: E, cutF: F } = U, s = max(C.w, .001), dx = p.x.sub(A.x).div(s), dn = p.z.negate().sub(A.y).div(s), u = dx.mul(A.z).add(dn.mul(A.w)), v = dn.mul(A.z).sub(dx.mul(A.w)), f = p.y.sub(C.x).div(s), a = u.sub(B.x), b = v.sub(B.y), t = abs(mix(a, b, F.z)), roof = min(F.y, E.y.add(E.z.sub(E.y).mul(pow(clamp(t.div(E.x).oneMinus(), 0, 1), E.w))).sub(.05));
  const box = abs(a).lessThan(B.z).and(abs(b).lessThan(B.w)).and(f.lessThan(roof)), tub = length(vec2(a, b)).lessThan(mix(C.z, F.w, smoothstep(2.4, 2.5, f))).and(f.lessThan(F.y)), door = abs(u.sub(D.x)).lessThan(D.y).and(v.greaterThan(D.z.sub(.5))).and(v.lessThan(D.w.add(.06))).and(f.lessThan(F.x)).and(f.greaterThan(-.02));
  return C.w.greaterThan(0).and(f.greaterThan(C.y)).and(C.z.greaterThan(0).select(tub, box).or(door));
}
const all = float(1).greaterThan(0);
export let brush;
export async function loadBrush() { brush = await new THREE.TextureLoader().loadAsync('assets/brush.webp'); brush.wrapS = brush.wrapT = THREE.RepeatWrapping; brush.colorSpace = THREE.NoColorSpace; brush.anisotropy = 8; return brush; }
export const horizon = Fn(([d]) => mix(mix(lin('#93AFD6'), lin('#F7D7A2'), pow(max(dot(d, U.sun), 0), 3).mul(.55)), lin('#1D3260'), U.night).add(vec3(1.15, .42, .12).mul(pow(max(dot(d, U.west), 0), 4)).mul(U.dusk).mul(.85)));
export function fogNode() { const v = positionWorld.sub(cameraPosition), d = length(v); return fog(mix(horizon(normalize(v)), lin('#A9BACD').mul(DIM), U.gray.mul(.8)).mul(mix(vec3(.10, .09, .13), vec3(1), U.out)), clamp(exp(pow(d.mul(.0027).mul(U.fogK), 1.45).negate()).oneMinus(), 0, U.gray.mul(.16).add(.80))); }

class PaintModel extends THREE.LightingModel {
  constructor(o) { super(); this.o = o; }
  start(b) { this.s2 = float(1).toVar(); this.sh = float(0).toVar(); this.nl = float(0).toVar(); this.pt = vec3(0).toVar(); super.start(b); }
  direct({ lightDirection, lightColor, lightNode }) { const nl = dot(normalView, lightDirection); if (lightNode.light.userData.far) this.s2.assign(lightColor.r); else if (lightNode.light.isDirectionalLight) { this.sh.addAssign(lightColor.r); this.nl.addAssign(nl); } else this.pt.addAssign(lightColor.mul(clamp(nl.mul(.6).add(.4), 0, 1))); }
  indirect() {}
  finish(b) { const d = length(positionWorld.xz.sub(U.near.xy)); b.context.outgoingLight.assign(this.o.shade(mix(this.sh, this.s2, smoothstep(U.near.z.mul(.82), U.near.z.mul(.98), d)).mul(U.out), this.nl, this.pt)); }
}
class PaintMaterial extends THREE.NodeMaterial { static get type() { return 'PaintMaterial'; } constructor(o) { super(); this.lights = true; this.fog = true; this.o = o; } setupLightingModel() { return new PaintModel(this.o); }
  customProgramCacheKey() { return super.customProgramCacheKey() + '|' + this.id; } }      // 貼圖藏在 shade 裡，three 看不到；不分開會互相拿錯貼圖
/* 擋在鏡頭前的枝葉與雜物用網點淡出，不遮視線 */
const near0 = (a, b) => smoothstep(a, b, length(positionWorld.sub(cameraPosition))).greaterThan(fract(fract(dot(screenCoordinate.xy, vec2(.06711056, .00583715))).mul(52.9829189)).mul(.98).add(.01));
const col4 = () => attribute('color', 'vec4');
function strokes(scale, coord = uv()) { const a = texture(brush, coord.mul(scale)), b = texture(brush, coord.mul(scale * .21).add(vec2(.37, .61))); return { s: a.r.mul(.5).add(b.r.mul(.5)), h: a.g, e: a.b.sub(.5) }; }
/* 屋裡與地下：光幾乎全在光照圖裡（暖光 G、冷光 B），太陽只從一樓的窗戶進來。room：warm 沒有冷光、cool 有冷光、fur 家具（光照圖不含房間的燈，靠 U.fur 補） */
function indoor(alb, b, sh, nl, pt, q, mt, room, base, cap) {
  const n = normalWorld, sun = sh.mul(smoothstep(-.08, .6, nl.add(q.mul(.2)))).mul(smoothstep(U.y0.sub(.5), U.y0.sub(.1), positionWorld.y)), amb = (room === 'fur' ? U.fur : U.room).mul(mix(.72, 1.18, smoothstep(-.7, .9, n.y))).mul(room === 'warm' ? mix(.55, 1.05, b.b) : 1), g = b.g, warm = vec3(1.0, .64, .32).mul(g.mul(2.5).div(g.mul(.85).add(1)));
  let L = amb.add(warm).add(SUN.mul(sun).mul(.95)).add(pt); if (cap) L = L.div(max(L.x, max(L.y, L.z)).mul(.5).add(.72)); let col = alb.mul(L); if (room === 'cool') { const k = b.b; col = col.add(alb.mul(.9).add(.02).mul(vec3(.20, .86, 1.0)).mul(k.mul(3.0).div(k.mul(.9).add(1)))); }
  const r = reflect(normalize(positionWorld.sub(cameraPosition)), n), v = r.y.mul(.5).add(.5).add(q.mul(.16)); return mix(col, col.mul(mix(.55, 1.35, smoothstep(.34, .74, v))).add(base.mul(.35).mul(warm.add(amb).add(pt)).mul(pow(clamp(dot(normalView, positionViewDirection), 0, 1).oneMinus(), 2))), mt);
}
/* kind：main 石、布、雪；wood 加木紋；metal 加手繪式反光 */
export function paint({ kind = 'main', bake = null, scale = 1, soft = false, sway = 0, k = 1, fade = null, crag = false, room = null, vb = false, solid = false, cap = false } = {}) {
  const shade = (sh, nl, pt) => {
    const c0 = col4(), any = kind === 'mix', t3 = c0.a.mul(3), ki = t3.add(.02).floor(), c = any ? vec4(c0.rgb, clamp(t3.sub(ki).div(.9), 0, 1)) : c0, mt = any ? smoothstep(1.4, 1.6, ki) : float(kind === 'metal' ? 1 : 0), wd = any ? smoothstep(.4, .6, ki).mul(mt.oneMinus()) : float(kind === 'wood' ? 1 : 0);
    const { s, h, e } = strokes(scale), b = vb ? attribute('lit', 'vec3') : bake ? texture(bake, uv(1)) : vec3(1, 0, 1), ao = b.r, far = b.b, q = s.sub(.5);
    let alb = c.rgb.mul(q.mul(mix(.62, .34, mt).mul(k)).add(mix(1, .80, mt))).mul(e.mul(mix(1.5, .35, mt).mul(k)).add(1)); alb = alb.mul(mix(float(1), mix(.70, 1.16, smoothstep(.10, .62, h)), wd));
    alb = alb.mul(mix(vec3(1), vec3(1.07, 1.0, .90), smoothstep(.55, .8, s).mul(.6))).mul(mix(vec3(.94, .97, 1.10), vec3(1), smoothstep(.2, .5, s)));                    // 亮筆偏暖、暗筆偏冷
    if (any) { const w = positionWorld, cave = smoothstep(107, 109, w.x).mul(smoothstep(179, 178, w.x)).mul(smoothstep(29, 27, w.z.abs().sub(4))).mul(smoothstep(9, 8, w.y)).max(U.out.oneMinus()); alb = mix(alb, vec3(.12, .105, .09).mul(s.add(.5)), cave.mul(smoothstep(1.10, 1.17, c.b.div(c.r.add(.001)))).mul(smoothstep(.42, .52, c.g)).mul(mt.oneMinus())); }      // 礦坑裡沒有雪：道具上的積雪改成塵土
    alb = mix(alb, alb.mul(1.30).add(.030), c.a.mul(.95)); alb = alb.mul(mix(vec3(.34, .27, .36), vec3(1), smoothstep(.06, .82, ao.add(q.mul(.22)))));                       // 邊角提亮、凹處壓深色
    if (crag) { const y = normalWorld.y.add(q.mul(.55)).add(texture(brush, positionWorld.xz.mul(.06)).r.sub(.5).mul(.5)); alb = mix(alb.mul(vec3(.62, .70, .92)), mix(vec3(.46, .60, .82), vec3(.80, .86, .93), smoothstep(.3, .7, s)), smoothstep(.26, .44, y)); }      // 岩壁：石色壓藍、斜面掛雪，跟山壁接得起來
    if (room) return indoor(alb, b, sh, nl, pt, q, mt, room, c.rgb, cap);
    const n = normalWorld, lit = sh.mul(soft ? smoothstep(-.55, .85, nl.add(q.mul(.3))) : smoothstep(-.08, .72, nl.add(q.mul(.22)))), amb = SKY.mul(mix(.62, 1.12, smoothstep(-.6, .9, n.y))).mul(mix(.55, 1, far)).add(vec3(.10, .075, .05).mul(clamp(n.y.negate(), 0, 1)));
    let col = alb.mul(mix(amb, SUN.mul(U.sunK).add(amb.mul(.20)), lit)); const g = b.g.mul(.4); col = col.add(alb.mul(.85).add(.03).mul(FIRE).mul(g.mul(6.5).div(g.mul(2.4).add(1)))).add(alb.mul(.9).add(.02).mul(pt));
    const f = pow(clamp(dot(normalView, positionViewDirection), 0, 1).oneMinus(), 3);
    const metal = () => { const r = reflect(normalize(positionWorld.sub(cameraPosition)), n), v = r.y.mul(.5).add(.5).add(q.mul(.16)); return col.mul(mix(.42, 1.12, smoothstep(.34, .74, v))).add(c.rgb.mul(1.1).add(.06).mul(pow(max(dot(r, U.sun), 0), 14)).mul(sh.mul(.85).add(.15)).mul(.75).mul(DIM)).add(c.rgb.mul(SKY).mul(f).mul(.9)); }, plain = () => col.add(SKY.mul(f).mul(.10).mul(far));
    return any ? mix(plain(), metal(), mt) : kind === 'metal' ? metal() : plain();
  };
  const M = new PaintMaterial({ shade }); M.side = soft ? THREE.DoubleSide : THREE.FrontSide; if (!room && !solid) { M.maskNode = fade ? near0(...fade).and(hollow(positionWorld).not()) : hollow(positionWorld).not(); M.maskShadowNode = fade ? near0(...fade) : all; } else if (fade) M.maskNode = near0(...fade);
  if (sway) { const w = pow(max(positionGeometry.y, 0), 1.4).mul(sway), p = positionLocal, t = time.mul(1.4); M.positionNode = p.add(vec3(sin(t.add(p.x.mul(.55)).add(p.z.mul(.3))), 0, cos(t.mul(.8).add(p.z.mul(.7)))).mul(w)); }
  return M;
}
/* 角色：明暗、磨損、凹縫都已畫在貼圖上，即時光只負責把人放進場景 */
export function hero({ map, bake }) {
  const shade = (sh, nl, pt) => {
    const a0 = texture(map, uv()).rgb, part = attribute('part', 'vec2'), dyed = U.dye.mul(luminance(a0).mul(3.4).add(.06)), alb = mix(a0, dyed, smoothstep(.02, .38, part.x).mul(U.dyeK).mul(smoothstep(.0, .10, a0.b.sub(a0.r)))), b = texture(bake, uv()), met = b.g, n = normalWorld, lit = sh.mul(smoothstep(-.25, .75, nl)), amb = U.amb.mul(mix(.95, 1.42, smoothstep(-.7, .9, n.y))).mul(mix(.6, 1, b.b)).add(vec3(.12, .09, .06)), f = pow(clamp(dot(normalView, positionViewDirection), 0, 1).oneMinus(), 3), r = reflect(normalize(positionWorld.sub(cameraPosition)), n);
    let col = alb.mul(mix(amb, SUN.mul(U.sunK).mul(1.02).add(amb.mul(.16)), lit)).add(alb.mul(pt).mul(.9));
    col = col.mul(mix(float(1), mix(.62, 1.02, smoothstep(-.15, .75, r.y)), met)).add(alb.mul(1.4).add(.05).mul(met).mul(pow(max(dot(r, U.sun), 0), 18)).mul(sh.mul(.9).add(.1)).mul(.8).mul(DIM)).add(SKY.mul(f).mul(mix(.20, .55, met)).mul(b.b)); const fl = mx_noise_float(positionWorld.mul(7).sub(vec3(0, time.mul(2.6), 0))).mul(.5).add(.5); return col.add(mix(vec3(1.5, .30, .04), vec3(1.7, .95, .28), smoothstep(.55, .8, fl)).mul(part.y).mul(smoothstep(.38, .72, fl)).mul(U.flame).mul(.95));
  };
  return new PaintMaterial({ shade });
}
/* 居民：一種模型一次畫完全部人。骨架矩陣存在貼圖 rig（一人一列，每根骨頭三格），後面幾格是這個人的顏色與要藏的零件。底色沿用主角的貼圖，再換髮色、膚色、甲色、披風色 */
export function folk({ map, bake, rig, bones }) {
  const who = int(attribute('who', 'float').add(.5)), cell = x => textureLoad(rig, ivec2(x, who)), tag = attribute('color', 'vec4'), pid = floor(tag.r.mul(255 / 8).add(.5)), C = bones * 3;
  const pose = Fn(() => {
    const J = attribute('skinIndex', 'uvec4'), S = attribute('skinWeight', 'vec4'), p = vec4(positionGeometry, 1), n = attribute('normal', 'vec3'), r = [vec4(0).toVar(), vec4(0).toVar(), vec4(0).toVar()]; for (const k of ['x', 'y', 'z', 'w']) { const j = int(J[k]).mul(3), w = S[k]; for (let q = 0; q < 3; q++) r[q].addAssign(cell(j.add(q)).mul(w)); }
    const A = cell(int(C)), on = int(mix(A.x, A.y, step(15.5, pid)).add(.5)).shiftRight(int(mod(pid, 16).add(.5))).bitAnd(int(1)), hide = float(1).sub(float(on)), q = mix(p, vec4(0, 1.1, 0, 1), smoothstep(.4, .6, hide)); normalLocal.assign(normalize(vec3(dot(r[0].xyz, n), dot(r[1].xyz, n), dot(r[2].xyz, n)))); return vec3(dot(r[0], q), dot(r[1], q), dot(r[2], q));
  });
  const V3 = i => varying(cell(int(C + i)).rgb), hair = V3(2), cape = V3(3), steel = V3(4), skin4 = varying(cell(int(C + 5))), skin = skin4.rgb, cloth = V3(6), eq = (v, k) => step(abs(v.sub(k)), .5), S0 = floor(tag.g.mul(255 / 32).add(.5)), raw = i => cell(int(C + i)).rgb,
    /* 布色在頂點就選好，只送一個顏色出去（送太多欄會超過顯示卡上限） */
    dye = varying(raw(7).mul(eq(S0, 1)).add(raw(8).mul(eq(S0, 2))).add(raw(9).mul(eq(S0, 3))).add(vec3(.115, .055, .026).mul(eq(S0, 4))).add(vec3(.60, .30, .19).mul(raw(5)).mul(eq(S0, 5))).add(raw(10).mul(eq(S0, 6))).add(vec3(.30, .17, .075).mul(eq(S0, 7))).add(raw(2).mul(eq(S0, 0)))), op = varying(pid), info = varying(vec4(positionGeometry, tag.b)), shade0 = info.w, rest = info.xyz, is = k => eq(op, k);
  const shade = (sh, nl, pt) => {
    const a0 = texture(map, uv()).rgb, l = luminance(a0), b = texture(bake, uv()), met = b.g, blue = smoothstep(.0, .10, a0.b.sub(a0.r)), warm = smoothstep(.04, .16, a0.r.sub(a0.b)), flesh = is(8).mul(warm).mul(smoothstep(.10, .20, l)); let alb = mix(a0, cape.mul(l.mul(3.4).add(.06)), blue.mul(is(4).add(is(6)).clamp(0, 1))); alb = mix(alb, cloth.mul(l.mul(3.2).add(.05)), blue.mul(is(4).add(is(6)).clamp(0, 1).oneMinus())); alb = mix(alb, hair.mul(l.mul(5).add(.10)), is(1).add(is(2)).clamp(0, 1)); alb = mix(alb, alb.mul(skin), flesh); alb = mix(alb, vec3(.46, .235, .15).mul(skin).mul(l.mul(1.3).add(.62)), is(8).mul(smoothstep(1.668, 1.640, rest.y)).mul(skin4.a.oneMinus()).mul(.8)); alb = mix(alb, alb.mul(steel), met.mul(flesh.oneMinus()));
    /* 布料：每個人自己的顏色，加筆觸與織紋，不吃主角的貼圖 */
    const wb = texture(brush, vec2(rest.x.add(rest.z.mul(.7)), rest.y).mul(1.7)), wf = texture(brush, vec2(rest.x.sub(rest.z), rest.y).mul(5.3)), wear = step(8.5, op); alb = mix(alb, dye.mul(shade0.mul(1.5).sub(.08)).mul(wb.r.mul(.62).add(wf.r.mul(.30)).add(.56)), wear); const mt = met.mul(wear.oneMinus()), ao = mix(b.b, shade0.mul(1.2).clamp(0, 1), wear);
    const n = normalWorld, lit = sh.mul(smoothstep(-.25, .75, nl)), amb = U.amb.mul(mix(.95, 1.42, smoothstep(-.7, .9, n.y))).mul(mix(.6, 1, ao)).add(vec3(.12, .09, .06)), f = pow(clamp(dot(normalView, positionViewDirection), 0, 1).oneMinus(), 3), r = reflect(normalize(positionWorld.sub(cameraPosition)), n);
    let col = alb.mul(mix(amb, SUN.mul(U.sunK).mul(1.02).add(amb.mul(.16)), lit)).add(alb.mul(pt).mul(.9)); col = col.mul(mix(float(1), mix(.62, 1.02, smoothstep(-.15, .75, r.y)), mt)); return col.add(SKY.mul(f).mul(mix(.20, .55, mt)).mul(ao));
  };
  const M = new PaintMaterial({ shade }); M.positionNode = pose(); return M;
}
/* 遠山：岩壁與積雪逐像素畫，不靠三角面分色 */
export function mountain() {
  const shade = (sh, nl) => {
    const p = positionWorld, az = atan(p.x, p.z).div(6.28318), T = (a, b, o = 0) => texture(brush, vec2(az.mul(a).add(p.y.mul(b * .35)), p.y.mul(b).add(o))), a = T(14, .011), b = T(5, .0045, .3), c = T(40, .03, .6), n = normalWorld, q = a.r.mul(.5).add(b.r.mul(.8)).add(c.r.mul(.3)).sub(.8), e = a.b.add(c.b).sub(1), snow = smoothstep(-.05, .10, n.y.sub(.66).add(q.mul(.42)).add(smoothstep(20, 90, p.y).mul(.06)).add(smoothstep(12, 0, p.y).mul(.35)));
    const lit = smoothstep(-.10, .55, nl.add(q.mul(.40)).add(e.mul(1.2))), rock = mix(lin('#47566F'), lin('#8E93A0'), smoothstep(-.25, .35, q.add(e.mul(1.4)))), wh = mix(lin('#C3D6EA'), lin('#F4F8FC'), smoothstep(-.3, .3, q)); return mix(rock, wh, snow).mul(mix(U.lo, U.hi, lit));
  };
  return new PaintMaterial({ shade });
}
/* 地形：近處雪地與土路用筆觸，陡坡與高處換成山壁畫法。座標取世界位置，換塊也接得起來 */
export function land() {
  const shade = (sh, nl, pt) => {
    const p = positionWorld, c = col4(), n = normalWorld, xz = vec2(p.x, p.z.negate()), { s, e } = strokes(.42, xz.mul(.5)), fine = texture(brush, xz.mul(.62)), mid = texture(brush, xz.mul(.13).add(.4)), wide = texture(brush, xz.mul(.031)), q = s.sub(.5), near = smoothstep(60, 14, length(p.sub(cameraPosition)));
    const b0 = smoothstep(.66, .22, c.g), bare = smoothstep(.30, .62, b0.add(mid.r.sub(.5).mul(.55)).add(fine.r.sub(.5).mul(.30).mul(near))).mul(smoothstep(.02, .16, b0)), slush = smoothstep(.05, .42, b0.add(mid.r.sub(.5).mul(.4)));      // 泥雪交界用筆觸咬出不規則邊；外圍一圈是踩髒的雪
    const snowC = mix(lin('#A9BFDB'), lin('#E4EBF3'), smoothstep(.22, .74, wide.r.mul(.6).add(mid.r.mul(.4)).add(q.mul(.30)))), mudC = mix(lin('#4C3F33'), lin('#8A7862'), smoothstep(.22, .80, mid.r.mul(.5).add(fine.r.mul(.5)).add(q.mul(.3)))); let alb = mix(mix(snowC, lin('#9A9690'), slush.mul(.55)), mudC, bare).mul(q.mul(.30).add(1)).mul(e.mul(mix(.70, 1.3, bare)).add(1));
    const peb = smoothstep(.66, .80, texture(brush, xz.mul(.94).add(.7)).r).mul(bare).mul(near); alb = mix(alb, lin('#A49C90'), peb.mul(.38)); alb = alb.mul(mix(float(1), smoothstep(.10, .46, fine.g.mul(.6).add(fine.r.mul(.4))).mul(.34).add(.72), bare.mul(near)));
    const bump = fine.b.sub(.5).mul(1.6).add(e.mul(1.1)), lit = sh.mul(smoothstep(-.06, .80, nl.add(q.mul(.16)).add(bump.mul(.30)))), amb = SKY.mul(mix(.62, 1.10, smoothstep(-.6, .9, n.y))), spark = smoothstep(.90, .985, hash(xz.mul(38).floor().dot(vec2(1.0, 157.31)))).mul(smoothstep(.72, .9, fine.r)).mul(near).mul(slush.oneMinus()).mul(sh).mul(DIM), a = alb.mul(mix(amb, SUN.add(amb.mul(.20)), lit)).add(alb.mul(.9).add(.02).mul(pt)).add(spark.mul(.28));
    const T = (k, o = 0) => { const w = abs(n), x = texture(brush, vec2(p.z.mul(k), p.y.mul(k * .8)).add(o)), z = texture(brush, vec2(p.x.mul(k), p.y.mul(k * .8)).add(o)); return mix(x, z, w.z.div(w.x.add(w.z).add(.001))); }, t1 = T(.022), t2 = T(.007, .3), t3 = T(.07, .6), t4 = T(.21, .15), r = t1.r.mul(.5).add(t2.r.mul(.8)).add(t3.r.mul(.3)).sub(.8).add(t4.r.sub(.5).mul(.22)), g = t1.b.add(t3.b).add(t4.b).sub(1.5), crack = smoothstep(.40, .20, t3.g).mul(.5).add(smoothstep(.36, .16, t1.g).mul(.5)), snow = smoothstep(-.05, .10, n.y.sub(.64).add(r.mul(.46)).add(smoothstep(40, 130, p.y).mul(.06))), l2 = smoothstep(-.10, .55, nl.add(r.mul(.55)).add(g.mul(1.7))).mul(sh.mul(.8).add(.2));
    const rock = mix(lin('#3C4760'), lin('#8D8B92'), smoothstep(-.28, .34, r.add(g.mul(1.6)))).mul(crack.mul(.55).oneMinus()), wh = mix(lin('#B4CBE6'), lin('#F1F5FA'), smoothstep(-.3, .3, r)), m = mix(rock, wh, snow).mul(mix(U.lo, U.hi, l2)); return mix(a, m, smoothstep(.15, .75, c.a.add(r.mul(.35))));
  };
  const M = new PaintMaterial({ shade }); M.maskNode = hollow(positionWorld).not(); M.maskShadowNode = all; return M;
}
/* 湖：深青底、筆觸水紋、天光反射、岸邊薄冰 */
export function water() {
  const m = new THREE.MeshBasicNodeMaterial({ transparent: true }), p = positionWorld, t = time, a = texture(brush, vec2(p.x.mul(.055).add(t.mul(.010)), p.z.mul(.16).add(t.mul(.006)))), b = texture(brush, vec2(p.x.mul(.13).sub(t.mul(.013)), p.z.mul(.30))), d = length(positionGeometry.xz), v = normalize(cameraPosition.sub(p)), f = pow(clamp(v.y, 0, 1).oneMinus(), 3), w = a.r.mul(.6).add(b.r.mul(.4)), ice = smoothstep(.84, .95, d.add(a.r.sub(.5).mul(.16)));
  const deep = mix(lin('#0F3F5C'), lin('#2E7C96'), smoothstep(.3, .75, w)); let c = mix(deep, horizon(vec3(v.x.negate(), .12, v.z.negate())), f.mul(.75).add(.10)); c = c.add(vec3(1.0, .9, .7).mul(smoothstep(.70, .80, w)).mul(.28)); c = mix(c, mix(lin('#A9CBE2'), lin('#EAF4FB'), b.r), ice.mul(.9)); m.colorNode = c.mul(DIM); m.opacityNode = mix(.90, .97, ice); return m;
}
/* 溪水：uv.x 是離中線多遠、uv.y 是沿線公尺。兩岸結冰，中間流動；冰緣有裂紋 */
export function brook() {
  const m = new THREE.MeshBasicNodeMaterial({ transparent: true, side: THREE.DoubleSide }), p = positionWorld, u = uv(), t = time, d = abs(u.x), a = texture(brush, vec2(u.x.mul(.35), u.y.mul(.10).sub(t.mul(.055)))), b = texture(brush, p.xz.mul(.21)), c2 = texture(brush, p.xz.mul(.55).add(.3)), v = normalize(cameraPosition.sub(p)), f = pow(clamp(v.y, 0, 1).oneMinus(), 3), ice = smoothstep(.34, .44, d.add(b.r.sub(.5).mul(.55)));
  let c = mix(lin('#123F58'), lin('#3C8CA6'), smoothstep(.35, .75, a.r)); c = mix(c, horizon(vec3(v.x.negate(), .12, v.z.negate())), f.mul(.6).add(.08)).add(vec3(1.0, .93, .8).mul(smoothstep(.70, .82, a.r)).mul(.35)); const fl = mix(lin('#7FB0CF'), lin('#DCEBF6'), smoothstep(.3, .75, b.r.mul(.6).add(c2.r.mul(.4)))).mul(smoothstep(.40, .30, c2.g).mul(.28).oneMinus()), rim = smoothstep(.0, .5, ice).mul(smoothstep(1, .5, ice)); m.colorNode = mix(c, mix(fl, horizon(vec3(v.x.negate(), .2, v.z.negate())), f.mul(.35)), ice).add(rim.mul(.35)).mul(DIM); m.opacityNode = mix(.88, .97, ice); return m;
}
export function glow({ color = null, k = 1.5, scale = 2, cut = false } = {}) { const m = new THREE.MeshBasicNodeMaterial({ side: THREE.DoubleSide }); if (cut) m.maskNode = hollow(positionWorld).not(); const { s } = strokes(scale), f = clamp(dot(normalView, positionViewDirection).abs(), 0, 1), c = color || col4().rgb; m.colorNode = mix(c.mul(vec3(1.0, .55, .30)), c.mul(vec3(1.15, 1.08, .95)).add(.06), smoothstep(.1, .95, f.add(s.sub(.5).mul(.7)))).mul(k); return m; }
/* 火：愈高晃得愈大，底黃尖紅 */
export function fire() { const m = new THREE.MeshBasicNodeMaterial({ side: THREE.DoubleSide }), p = positionLocal, h = max(p.y.sub(1.15), 0), t = time, w = positionWorld; m.positionNode = p.add(vec3(sin(t.mul(7).add(h.mul(6)).add(p.x)).mul(h).mul(.17), sin(t.mul(9).add(p.x.mul(5))).mul(h).mul(.18), cos(t.mul(6.1).add(h.mul(5)).add(p.z)).mul(h).mul(.17))); const y = positionGeometry.y.sub(1.15).div(.9); m.colorNode = mix(vec3(2.1, 1.45, .55), vec3(1.7, .42, .06), smoothstep(.05, .75, y.add(texture(brush, uv().mul(2).sub(vec2(0, t.mul(.6)))).r.sub(.5).mul(.5)))).mul(col4().r.mul(.3).add(.75)); return m; }
/* 模組火焰：高度存在貼圖座標外，改用離火心的高度差（每朵火自己的本地高度） */
export function fire2() { const m = new THREE.MeshBasicNodeMaterial({ side: THREE.DoubleSide }), p = positionLocal, t = time, w = positionWorld, c = col4(), k = smoothstep(.05, .9, fract(positionGeometry.y.mul(.5)).mul(2)); m.positionNode = p.add(vec3(sin(t.mul(7).add(p.y.mul(6)).add(w.x)), 0, cos(t.mul(6.1).add(p.y.mul(5)).add(w.z))).mul(k).mul(.05)); m.colorNode = mix(c.rgb.mul(vec3(2.0, 1.5, .8)), vec3(1.9, .55, .08), smoothstep(.2, .9, texture(brush, uv().mul(1.6).sub(vec2(0, t.mul(.7)))).r)).mul(1.1); return m; }
export function flame() { const m = new THREE.MeshBasicNodeMaterial({ side: THREE.DoubleSide }), n = sin(time.mul(7).add(positionGeometry.y.mul(9))).mul(.10).add(sin(time.mul(11.3)).mul(.06)).add(1); m.colorNode = col4().rgb.mul(vec3(1.35, 1.12, .8)).mul(n).mul(1.5); return m; }
/* 半透明燈紙：肚裡的火離得越近越亮 */
export function paper(at) {
  const shade = (sh, nl, pt) => { const { s, e } = strokes(2.4), d = length(positionGeometry.sub(vec3(...at)).mul(vec3(1.5, 1, .82))), fl = sin(time.mul(6.3)).mul(.05).add(sin(time.mul(10.7)).mul(.035)).add(1), b = col4().rgb.mul(mix(.84, 1.12, s)).mul(e.mul(1.2).add(1)), lit = sh.mul(smoothstep(-.4, .8, nl)), body = b.mul(mix(SKY.mul(1.15), SUN.mul(.80), lit)), g = exp(d.mul(d).mul(-3.4)).mul(fl), g2 = exp(d.mul(-1.5)).mul(.42); return mix(body, mix(vec3(1.0, .48, .12), vec3(1.0, .84, .48), smoothstep(.25, .95, g)), clamp(g.mul(.80).add(g2), 0, .90)).mul(g.mul(.45).add(.92)).add(b.mul(pt).mul(.3)); };
  const M = new PaintMaterial({ shade }), f = clamp(dot(normalView, positionViewDirection), 0, 1); M.transparent = true; M.side = THREE.DoubleSide; M.opacityNode = mix(.95, .78, pow(f, 1.5)); M.depthWrite = true; return M;
}
/* 天空：手繪積雲與日暈 */
export function skyMat() {
  const m = new THREE.MeshBasicNodeMaterial({ side: THREE.BackSide, fog: false, depthWrite: false }), d = normalize(positionWorld.sub(cameraPosition)), el = asin(clamp(d.y, -1, 1)), az = atan(d.x, d.z), P = vec2(az.mul(1.273), el.mul(1.9)), a = texture(brush, P.mul(vec2(1, 1.4))), b = texture(brush, P.mul(vec2(.5, .7)).add(.3)), e = el.add(b.r.sub(.5).mul(.10)).add(a.r.sub(.5).mul(.04));
  let c = mix(horizon(d), lin('#7FB2E0'), smoothstep(.02, .26, e)); c = mix(c, lin('#3F7CC2'), smoothstep(.24, .62, e)); c = mix(c, lin('#24559C'), smoothstep(.6, 1.2, e));
  /* 夜空：深藍往上更暗、星星、幾道極光 */
  const nc = mix(mix(horizon(d), lin('#122450'), smoothstep(.02, .34, e)), lin('#070F28'), smoothstep(.3, 1.1, e)), sp = d.div(max(d.y.add(.35), .2)).xz.mul(64), si = sp.floor(), sr = hash(si.x.add(si.y.mul(157.31)).add(4000)), star = smoothstep(.965, 1, sr).mul(smoothstep(.42, .05, length(sp.fract().sub(vec2(hash(si.x.mul(3.7).add(si.y.mul(91.7)).add(900)).mul(.5).add(.25), .5))))).mul(sin(time.mul(1.3).add(sr.mul(900))).mul(.25).add(.75)).mul(smoothstep(.04, .3, el));
  const dh = normalize(d.xz.add(.0001)), aw = mx_noise_float(vec3(dh.mul(1.6), time.mul(.02))).mul(.16).add(mx_noise_float(vec3(dh.mul(5), time.mul(.05))).mul(.035)), ah = el.sub(.40).sub(aw), ray = texture(brush, vec2(az.mul(2.06901).add(time.mul(.004)), .31)).r.mul(.9).add(.25), aur = smoothstep(-.03, .015, ah).mul(exp(max(ah, 0).mul(-5.5))).mul(ray).mul(smoothstep(-.35, .35, mx_noise_float(vec3(dh.mul(.9).add(7), time.mul(.015)))));
  c = mix(c, nc.add(star.mul(vec3(1.3, 1.4, 1.7))).add(mix(vec3(.10, .62, .42), vec3(.34, .22, .62), smoothstep(.02, .30, ah)).mul(aur).mul(.42)), U.night);
  const q = d.div(max(d.y.add(.22), .08)).mul(vec3(.9, 0, .9)).add(vec3(time.mul(.004), 0, 0)), n = mx_noise_float(q.mul(1.1)).add(mx_noise_float(q.mul(2.7).add(5)).mul(.5)).add(mx_noise_float(q.mul(6.1).add(2)).mul(.22)).add(a.r.sub(.5).mul(.35)), up = mx_noise_float(q.mul(1.1).add(U.sun.mul(.22))).add(mx_noise_float(q.mul(2.7).add(5).add(U.sun.mul(.3))).mul(.5)), body = smoothstep(.06, .26, n).mul(smoothstep(.02, .16, el)), lt = clamp(n.sub(up).mul(1.1).add(.62), 0, 1);
  const cn = mix(lin('#0E1A38'), lin('#33476F'), lt).add(vec3(1.0, .36, .12).mul(U.dusk).mul(lt).mul(pow(max(dot(d, U.west), 0), 2)).mul(.7)); c = mix(c, mix(mix(lin('#8FAACB'), lin('#FFF6E4'), lt), cn, U.night), body.mul(mix(float(.92), float(.62), U.night))); c = mix(c, mix(lin('#A9BACD'), lin('#7F92AB'), smoothstep(.05, .7, e)).mul(DIM), U.gray); const s = max(dot(d, U.sun), 0); c = c.add(U.gray.oneMinus().mul(mix(vec3(1.0, .82, .52).mul(pow(s, 9).mul(.22).add(pow(s, 260).mul(.9))), vec3(.62, .78, 1.1).mul(pow(s, 40).mul(.10).add(smoothstep(.99955, .9997, s).mul(1.1))), U.night))); m.colorNode = c; return m;
}
/* 飄雪：跟著鏡頭繞圈的一盒雪花，不用每幀更新資料 */
export function snowfall() {
  const m = new THREE.MeshBasicNodeMaterial({ transparent: true, depthWrite: false, fog: false }), i = float(instanceIndex), r = k => hash(i.add(k * 977)), B = vec3(26, 14, 26), v = vec3(sin(time.mul(.5).add(r(4).mul(6))).mul(.5).add(time.mul(.55)), time.mul(r(5).mul(.6).add(.7)).negate(), time.mul(.25)), c = cameraPosition, o = vec3(r(1), r(2), r(3)).mul(B).add(v).sub(c), w = mod(o, B).sub(B.mul(.5)).add(c), sz = r(6).mul(.018).add(.010).mul(U.gray.mul(1.3).add(1));
  const R = vec3(cameraViewMatrix[0].x, cameraViewMatrix[1].x, cameraViewMatrix[2].x), Up = vec3(cameraViewMatrix[0].y, cameraViewMatrix[1].y, cameraViewMatrix[2].y); m.positionNode = w.add(R.mul(positionGeometry.x).add(Up.mul(positionGeometry.y)).mul(sz)); const dd = length(uv().sub(.5)).mul(2); m.colorNode = vec3(1.0, 1.02, 1.06).mul(DIM.mul(.7).add(.3)); const H = U.house, inside = smoothstep(0, .15, H.z.sub(abs(w.x.sub(H.x)))).mul(smoothstep(0, .15, H.w.sub(abs(w.z.sub(H.y))))).mul(smoothstep(U.y0.add(9), U.y0.add(8), w.y)); m.opacityNode = smoothstep(1, .3, dd).mul(.75).mul(smoothstep(.5, 2.2, length(w.sub(c)))).mul(inside.oneMinus()).mul(hollow(w).select(0, 1)); return m;      // 屋裡不飄雪，窗外照下
}
/* 柔光斑：火與燈籠的光暈、腳下接觸影共用 */
export function halo(color, k = 1, dark = false) { const m = new THREE.SpriteNodeMaterial({ transparent: true, depthWrite: false, fog: false }), d = length(uv().sub(.5)).mul(2); m.colorNode = dark ? vec3(0) : lin(color).mul(k); m.opacityNode = pow(clamp(d.oneMinus(), 0, 1), 2.2); if (!dark) m.blending = THREE.AdditiveBlending; return m; }
/* 一次畫很多顆光暈：base 是位置與大小 */
export function halos(color, k = 1) { const m = new THREE.SpriteNodeMaterial({ transparent: true, depthWrite: false, fog: false }), d = length(uv().sub(.5)).mul(2), a = attribute('base', 'vec4'); m.positionNode = a.xyz; m.scaleNode = vec2(a.w.mul(sin(time.mul(5.3).add(float(instanceIndex).mul(1.7))).mul(.05).add(1))); m.colorNode = lin(color).mul(k).mul(U.fire); m.opacityNode = pow(clamp(d.oneMinus(), 0, 1), 2.2).mul(smoothstep(1.2, 4, positionView.z.negate())); m.blending = THREE.AdditiveBlending; return m; }      // 貼著鏡頭時淡掉，才不會糊住整個人
/* 地下的水：池面有光透上來；瀑布是往下捲的筆觸 */
export function pool() { const m = new THREE.MeshBasicNodeMaterial({ transparent: true, depthWrite: false }), p = positionWorld, t = time, a = texture(brush, p.xz.mul(.11).add(vec2(t.mul(.012), t.mul(.008)))), b = texture(brush, p.xz.mul(.27).sub(vec2(t.mul(.015), 0))), w = a.r.mul(.6).add(b.r.mul(.4)), v = normalize(cameraPosition.sub(p)), f = pow(clamp(v.y, 0, 1).oneMinus(), 3); m.colorNode = mix(lin('#0E4A5E'), lin('#3FB6C4'), smoothstep(.3, .75, w)).add(vec3(.6, .95, 1).mul(smoothstep(.70, .80, w)).mul(.4)); m.opacityNode = mix(.62, .92, f); return m; }
export function fall() { const m = new THREE.MeshBasicNodeMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide }), u = uv(), t = time, a = texture(brush, vec2(u.x.mul(.55), u.y.mul(.16).add(t.mul(.42)))), b = texture(brush, vec2(u.x.mul(1.1).add(.3), u.y.mul(.10).add(t.mul(.60)))), w = a.r.mul(.55).add(b.r.mul(.45)), e = smoothstep(0, .16, u.x).mul(smoothstep(1, .84, u.x)); m.colorNode = mix(lin('#2C7C96'), lin('#D8F4FF'), smoothstep(.34, .72, w)).mul(1.05); m.opacityNode = e.mul(smoothstep(.22, .55, w).mul(.6).add(.36)); return m; }
/* 頭像背景：深藍帳幕加爐火暖光 */
export function backdrop() { const m = new THREE.MeshBasicNodeMaterial({ fog: false }), p = uv().sub(.5), a = texture(brush, uv().mul(vec2(.9, .5))), d = length(p.sub(vec2(.05, .04)).mul(vec2(1, 1.1))); m.colorNode = mix(lin('#4E83BE'), lin('#0C1B38'), smoothstep(.02, .30, d.add(a.r.sub(.5).mul(.12)))).mul(a.b.sub(.5).mul(1.6).add(1)).add(vec3(.42, .17, .04).mul(smoothstep(.30, .0, length(p.sub(vec2(-.16, -.16)))))); return m; }

/* 炊煙：每根煙囪八團，各自往上飄、變大、變淡 */
export function smoke() {
  const m = new THREE.SpriteNodeMaterial({ transparent: true, depthWrite: false }), i = float(instanceIndex), h = i.div(8).floor(), k = fract(time.mul(.085).add(i.mul(.125)).add(hash(h).mul(.9))), wob = sin(k.mul(5).add(h.mul(1.7))).mul(.35), at = attribute('base', 'vec3');
  m.positionNode = at.add(vec3(k.mul(k).mul(3.4).add(wob.mul(k)), k.mul(6.2), k.mul(1.1))); m.scaleNode = vec2(k.mul(2.3).add(.55)); const u = uv().sub(.5), a = texture(brush, uv().mul(.33).add(vec2(hash(i), hash(i.add(9))))), d = length(u).mul(2).add(a.r.sub(.5).mul(.9)); m.colorNode = mix(lin('#7C86A0'), lin('#F2DFC4'), smoothstep(-.4, .5, u.y.sub(u.x).add(a.r.sub(.5)))).mul(DIM.add(.06)); m.opacityNode = smoothstep(1, .15, d).mul(smoothstep(0, .10, k)).mul(smoothstep(1, .30, k)).mul(.44); return m;
}
/* 貼地的圓斑：燈下暖光、物件腳下的接觸影 */
export function disc(color, k, dark = false) { const m = new THREE.MeshBasicNodeMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, fog: false }), d = length(uv().sub(.5)).mul(2), q = texture(brush, positionWorld.xz.mul(.24)).r.sub(.5), f = smoothstep(150, 70, length(positionWorld.sub(cameraPosition))); m.colorNode = dark ? lin(color) : lin(color).mul(k).mul(U.fire); m.opacityNode = pow(clamp(d.oneMinus(), 0, 1), dark ? 1.1 : 1.7).mul(dark ? k : q.mul(1.1).add(1)).mul(f); return m; }

/* 松枝卡片：葉形來自貼圖透明度，明暗照整棵樹的外形，朝上的地方多積一點雪 */
export let pine;
export async function loadPine() { pine = await new THREE.TextureLoader().loadAsync('assets/pine.webp'); pine.flipY = false; pine.colorSpace = THREE.SRGBColorSpace; pine.anisotropy = 8; return pine; }
export function leaf(sway = 0) {
  const t = texture(pine, uv()), shade = (sh, nl, pt) => { const c = col4(), n = normalWorld, q = texture(brush, positionWorld.xz.mul(.21).add(positionWorld.y.mul(.13))).r.sub(.5), cap = smoothstep(.62, .95, n.y.add(q.mul(.9)).add(luminance(t.rgb).mul(.8))), alb = mix(t.rgb.mul(c.r.mul(1.5)), vec3(.74, .82, .94), cap.mul(.50).mul(smoothstep(1.30, .95, c.r))), lit = sh.mul(smoothstep(-.45, .75, nl.add(q.mul(.3)))), amb = SKY.mul(mix(.50, 1.10, smoothstep(-.4, .9, n.y))).mul(mix(.55, 1, smoothstep(.4, 1.1, c.r))); return alb.mul(mix(amb, SUN.add(amb.mul(.2)), lit)).add(alb.mul(pt)); };
  const M = new PaintMaterial({ shade }); M.side = THREE.DoubleSide; M.opacityNode = clamp(t.a.sub(.42).mul(3.2).add(.5), 0, 1); M.alphaTest = .5; M.maskNode = near0(2.2, 5.5);
  if (sway) { const w = pow(max(positionGeometry.y, 0), 1.4).mul(sway), p = positionLocal, k = time.mul(1.4); M.positionNode = p.add(vec3(sin(k.add(p.x.mul(.55)).add(p.z.mul(.3))), 0, cos(k.mul(.8).add(p.z.mul(.7)))).mul(w)); } return M;
}
