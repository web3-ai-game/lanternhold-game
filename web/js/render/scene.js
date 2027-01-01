import * as THREE from 'three/webgpu';
import { pass, vec3, vec4, mix, smoothstep, length, screenUV, texture, luminance, vec2, screenSize, max, uniform } from 'three/tsl';
import { bloom } from 'three/addons/tsl/display/BloomNode.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { unpack } from './unpack.js';
import * as W from './paint.js';
import { GuardAnim, DeerAnim } from './anim.js';
import { Land, split } from './land.js';
import { Works } from './works.js';
import { Yard } from './yard.js';
import { Den } from './home.js';
import { Rooms } from './rooms.js';
import { Crowd } from './folk.js';
import { setDay } from './day.js';
import { clone } from 'three/addons/utils/SkeletonUtils.js';

const EXT = 'assets/';
export class View {
  constructor(canvas, { forceGL }) { this.canvas = canvas; this.forceGL = forceGL; this.dpr = Math.min(devicePixelRatio || 1, 1.5); this.actors = {}; }
  async init() {
    const r = this.r = new THREE.WebGPURenderer({ canvas: this.canvas, antialias: false, powerPreference: 'high-performance', forceWebGL: this.forceGL }); await r.init(); this.api = r.backend.isWebGPUBackend ? 'WebGPU' : 'WebGL2'; r.toneMapping = THREE.NoToneMapping; r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; r.info.autoReset = false;
    const s = this.scene = new THREE.Scene(); this.cam = new THREE.PerspectiveCamera(48, 1, .15, 1500); s.fogNode = W.fogNode(); this.open = new THREE.Group(); s.add(this.open);      // 地面上的東西都掛這裡：人在地下時整組不畫
    const sun = this.sun = new THREE.DirectionalLight(0xffffff, 1); sun.castShadow = true; const q = 3072; sun.shadow.mapSize.set(q, q); sun.shadow.bias = -.0005; sun.shadow.normalBias = .035; const c = sun.shadow.camera, S = this.SR = 30; c.left = c.bottom = -S; c.right = c.top = S; c.near = 1; c.far = 160; s.add(sun, sun.target);
    /* 遠處用的太陽：涵蓋方圓 170 公尺、只畫簡化量體，走遠了才重拍一張 */
    const far = this.sunF = new THREE.DirectionalLight(0xffffff, 1); far.userData.far = true; far.castShadow = true; far.shadow.mapSize.set(2048, 2048); far.shadow.bias = -.0012; far.shadow.normalBias = .25; const cf = far.shadow.camera; cf.left = cf.bottom = -170; cf.right = cf.top = 170; cf.near = 1; cf.far = 700; cf.layers.set(3); far.shadow.autoUpdate = false; s.add(far, far.target);
    this.resize();
  }
  resize() {
    const w = innerWidth, h = innerHeight; this.r.setPixelRatio(this.dpr); this.r.setSize(w, h, false); this.cam.aspect = w / h; this.cam.fov = w / h > 1.9 ? 46 : 52; this.cam.updateProjectionMatrix();
  }
  async load(map, lay, onp) {
    this.sunAt = map.sun; const gl = new GLTFLoader(), tl = new THREE.TextureLoader(); let done = 0; const T = 22, tick = p => p.then(x => { onp(++done / T); return x; });
    const bk = n => tl.loadAsync(EXT + n + '_bake.webp').then(t => { t.flipY = false; t.colorSpace = THREE.NoColorSpace; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; return t; }), tex = n => tick(bk(n)), model = async n => gl.parseAsync(await unpack(EXT + n + '.pk'), ''), glb = n => tick(model(n));
    const [, tG, tP, tH, tW, tA, tD, yard, hall, plants, fort, tF, warrior, deer, props, tPr, houses, tHo, gothic, tGo, craft, tCr, build, tBu] = await Promise.all([tick(Promise.all([W.loadBrush(), W.loadPine()])), tex('yard_ground'), tex('yard_props'), tex('hall'), tex('warrior'), tick(tl.loadAsync(EXT + 'warrior_paint.webp').then(t => { t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; })), tex('deer'), glb('yard'), glb('hall'), glb('plants'), glb('fort'), tex('fort'), glb('warrior'), glb('deer'), glb('props'), tex('props'), ...['houses', 'gothic', 'craft', 'build'].flatMap(k => [glb(k), tex(k)])]);
    this.bk = bk; this.model = model; const s = this.open, glow = W.glow({ cut: true }), set3 = (bake, scale) => ({ main: W.paint({ bake, scale }), wood: W.paint({ kind: 'wood', bake, scale }), metal: W.paint({ kind: 'metal', bake, scale }), glow, flame: W.fire() });
    const put = (root, m, cast = true, to = s) => { const l = []; root.traverse(o => o.isMesh && l.push(o)); for (const o of l) { const k = o.userData.k = o.material.name; o.material = m[k]; o.castShadow = cast && k !== 'glow' && k !== 'flame'; o.receiveShadow = o.castShadow || !cast; } to.add(root); return l; };
    /* 大模型切成一格一格，看不到的不畫、照不到影子的不投 */
    /* 切塊，順便分出遠處可以不畫的東西：庭院內的矮物件、貼地的石板、金屬飾條（lod：超過幾公尺就藏） */
    const cut = (l, c, yard = false) => { const lod = []; for (const o of l) { const k0 = o.userData.k, main = /main/.test(k0), metal = /metal/.test(k0), C = main ? c * 1.5 : 99, low = o.castShadow && main, band = (x, z, y) => low && y < .16 ? 1 : metal ? 3 : yard && y < 3 && z > -17.4 && /main|wood/.test(k0) ? 2 : 0; for (const [k, g] of split(o.geometry, (x, z, y) => { const b = band(x, z, y), D = b > 1 ? 48 : C; return (Math.floor(x / D + 50) * 99 + Math.floor(z / D + 50)) * 4 + b; })) { const m = new THREE.Mesh(g, o.material); const b = k % 4; if (b) lod.push({ m, d: [0, 46, 34, 50][b] * 2.8 }); m.castShadow = o.castShadow && b !== 1; m.receiveShadow = o.receiveShadow; o.parent.add(m); } o.removeFromParent(); } return lod; };
    const G = yard.scene.getObjectByName('yard_ground'); G.removeFromParent(); this.lod = cut(put(yard.scene, set3(tP, .9)), 23, true); cut(put(G, { main: W.paint({ bake: tG, scale: .42, k: .55 }) }, false), 34); hall.scene.position.set(-7.5, 0, -10.2); for (const o of put(hall.scene, set3(tH, 1))) { if (o.userData.k === 'metal') this.lod.push({ m: o, d: 140 }); }
    const L = this.land = new Land(this, map, this.terrain, lay); const kd = map.kits; L.modules(fort.scene, tF, kd.fort.order); L.modules(props.scene, tPr, kd.props.order); L.modules(houses.scene, tHo, kd.houses.order); L.modules(gothic.scene, tGo, kd.gothic.order); L.modules(craft.scene, tCr, kd.craft.order); L.modules(build.scene, tBu, kd.build.order); L.K.timber = L.K.log; L.kit(['fort', 'props', 'houses', 'gothic', 'craft', 'build'].flatMap(k => kd[k].order)); L.sails(kd.gothic.hub.mill); L.chest(); L.slabs(); L.plants(plants.scene); L.stacks.push(...[[-5.6, 2.6, 16.7], [4.2, 2.8, 16.1]].map(([a, b, y]) => ({ x: map.town.x - b, y: y + map.town.h, z: -(map.town.n + a) })), { x: -4.4, y: 9.6, z: -11.6 }, { x: map.hut.x + 1.4, y: 7.9, z: -(map.hut.n - 1.9) }, ...(lay.home ? [(H => { const [x, n] = H.world(-5.7, 0); return { x, y: H.y0 + 9.2, z: -n }; })(this.terrain.home)] : [])); L.proxies(L.shadowTree); L.dress(); L.water(); this.sky(); this.halos(map.yard);
    const zone = (id, x, n, r) => L.zone(id, x, n, r, async () => { const [t, g] = await Promise.all([bk(id), model(id)]), m = { ...set3(t, 1), glow: W.glow({ cut: true }), flame: W.fire() }; for (const k in m) m[k].tex = t; const o = new THREE.Group(); o.userData.lod = cut(put(g.scene, m, true, o), 24); if (id === 'town') o.position.set(x, map.town.h, -n); return o; }); zone('town', map.town.x, map.town.n, 190); zone('mine', 118, -3, 125); zone('lake', map.hut.x, map.hut.n, 170);
    const mounted = clone(deer.scene), dm = () => ({ main: W.paint({ bake: tD, scale: 3, solid: true }), metal: W.paint({ kind: 'metal', bake: tD, scale: 3, solid: true }), paper: W.paper([0, 1.17, 0]), flame: W.flame() });
    this.skin = { map: tA, bake: tW }; warrior.scene.traverse(o => o.isSkinnedMesh && this.mark(o)); this.actors.player = this.actor(warrior.scene, { paint: W.hero({ map: tA, bake: tW }), metal: W.paint({ kind: 'metal', scale: 2.6, k: .5, solid: true }), lampglow: W.glow({ color: W.U.lamp, k: 1.8, scale: 6 }) }, GuardAnim); this.actors.deer = this.actor(deer.scene, dm(), DeerAnim); this.mount = this.actor(mounted, dm(), DeerAnim); this.mount.g.visible = false; this.saddle();
    const PL = (col, i, d) => { const p = new THREE.PointLight(col, i, d, 1.5); this.scene.add(p); return p; }; this.lampL = PL('#ffb45c', .22, 4); this.fireL = PL('#ffa040', 1.7, 6.5); this.flowers(); this.portrait(); this.post();
  }
  /* 鞍具：鞍毯、鞍座、胸帶，掛在紙燈鹿背上；尺寸照鹿背量的（背高 1.42、半寬 .22） */
  saddle() {
    const g = new THREE.Group(), box = (w, h, d, x, y, z, c, k, rz = 0, rx = 0) => { const q = new THREE.BoxGeometry(w, h, d, 1, 1, 1), n = q.attributes.position.count, col = new THREE.Color(c), a = new Float32Array(n * 4); for (let i = 0; i < n; i++) a.set([col.r, col.g, col.b, .15], i * 4); q.setAttribute('color', new THREE.BufferAttribute(a, 4)); const m = new THREE.Mesh(q, k); m.position.set(x, y, z); m.rotation.set(rx, 0, rz); m.castShadow = m.receiveShadow = true; g.add(m); }, M = W.paint({ scale: 2.4, k: .7 }), Me = W.paint({ kind: 'metal', scale: 3 });
    box(.40, .045, .62, 0, 1.455, 0, '#234E8E', M); for (const s of [-1, 1]) { box(.045, .44, .62, s * .262, 1.25, 0, '#234E8E', M, s * .10); box(.05, .05, .66, s * .285, 1.03, 0, '#E0A93A', Me, s * .10); box(.05, .42, .05, s * .265, 1.25, -.32, '#E0A93A', Me, s * .10); box(.05, .42, .05, s * .265, 1.25, .32, '#E0A93A', Me, s * .10); box(.03, .42, .05, s * .335, 1.215, -.06, '#5B3A22', M, s * .16); box(.13, .035, .14, s * .375, 1.00, -.07, '#B9812B', Me); }
    box(.30, .07, .46, 0, 1.505, .02, '#5B3A22', M); box(.27, .15, .07, 0, 1.56, .25, '#6B4528', M, 0, .25); box(.10, .15, .07, 0, 1.56, -.20, '#6B4528', M, 0, -.3); box(.11, .04, .08, 0, 1.64, -.215, '#E0A93A', Me, 0, -.3);
    for (const K of [M, Me]) { const l = g.children.filter(m => m.material === K), at = { position: [], normal: [], uv: [], color: [] }; for (const m of l) { m.updateMatrix(); const q = m.geometry.applyMatrix4(m.matrix).toNonIndexed(); for (const n in at) at[n].push(...q.attributes[n].array); g.remove(m); } const q = new THREE.BufferGeometry(); for (const n in at) q.setAttribute(n, new THREE.Float32BufferAttribute(at[n], { uv: 2, color: 4 }[n] || 3)); const m = new THREE.Mesh(q, K); m.castShadow = true; m.receiveShadow = true; g.add(m); }
    const b = this.mount.bones.body, r = this.mount.anim.rest.body; g.position.set(-r.x, -r.y, -r.z); b.add(g); this.mount.g.scale.setScalar(1.24);
    const R = this.reins = new THREE.Group(), q = new THREE.BoxGeometry(.016, .022, 1), n = q.attributes.position.count, c = new THREE.Color('#5B3A22'); q.setAttribute('color', new THREE.Float32BufferAttribute(Array.from({ length: n }, () => [c.r, c.g, c.b, .15]).flat(), 4)); for (let i = 0; i < 2; i++) { const o = new THREE.Mesh(q, M); o.castShadow = true; o.frustumCulled = false; R.add(o); } R.visible = false; this.scene.add(R);
  }
  /* 每個頂點記下「多少屬於披風、多少屬於錘子」，染色與烈焰附魔靠它找範圍 */
  mark(o) { const g = o.geometry, I = g.attributes.skinIndex, K = g.attributes.skinWeight, n = I.count, a = new Float32Array(n * 2), B = o.skeleton.bones.map(b => /^cape/.test(b.name) ? 0 : b.name === 'hammer' ? 1 : -1); for (let i = 0; i < n; i++) for (let k = 0; k < 4; k++) { const b = B[I.getComponent(i, k)]; if (b >= 0) a[i * 2 + b] += K.getComponent(i, k); } g.setAttribute('part', new THREE.BufferAttribute(a, 2)); }
  actor(root, mats, Anim) {
    const g = new THREE.Group(), bones = {}; g.add(root); root.traverse(o => { if (o.isBone) bones[o.name] = o; if (o.isMesh) { const k = o.material.name; o.material = mats[k]; o.castShadow = k !== 'flame'; o.receiveShadow = k !== 'flame' && k !== 'lampglow'; o.frustumCulled = false; if (k === 'paper') o.renderOrder = 2; } });
    this.scene.add(g); return { g, bones, anim: new Anim(bones) };
  }
  sky() { const s = this.open, d = new THREE.Mesh(new THREE.SphereGeometry(1300, 40, 24), W.skyMat()); d.frustumCulled = false; d.renderOrder = -10; this.dome = d; s.add(d); const f = new THREE.InstancedMesh(new THREE.PlaneGeometry(2, 2), W.snowfall(), 2400), I = new THREE.Matrix4(); for (let i = 0; i < f.count; i++) f.setMatrixAt(i, I); f.frustumCulled = false; f.renderOrder = 5; s.add(f); this.snow = f; }
  halos(map) {
    const s = this.open, H = this.terrain.height, glow = (l, c, k) => { const g = new THREE.PlaneGeometry(1, 1), o = new THREE.Sprite(W.halos(c, k)); g.setAttribute('base', new THREE.InstancedBufferAttribute(new Float32Array(l.flat()), 4)); o.geometry = g; o.count = l.length; o.frustumCulled = false; s.add(o); };
    glow(map.fires.map(([x, n]) => [x, 1.75, -n, 4.2]), '#FF9A3C', .42); glow([...map.posts.map(([x, n]) => [x + (x < 0 ? 1.02 : -1.02), H(x, -n) + 2.02, -n, 2.4]), ...[-1, 1].map(q => [-7.5 + q * 1.62, 3.02, -5.72, 2.2])], '#FFB45C', .34);
  }
  /* 燈花：鹿蹄落地留下的六瓣光，慢慢熄 */
  flowers() {
    const N = 72, v = []; for (let i = 0; i < 6; i++) { const a = i * Math.PI / 3, c = Math.cos, q = Math.sin; v.push(0, .02, 0, c(a - .34) * .11, .035, q(a - .34) * .11, c(a) * .21, .075, q(a) * .21, 0, .02, 0, c(a) * .21, .075, q(a) * .21, c(a + .34) * .11, .035, q(a + .34) * .11); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(v, 3));
    const m = new THREE.MeshBasicNodeMaterial({ side: THREE.DoubleSide, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }); this.fm = new THREE.InstancedMesh(g, m, N); this.fm.frustumCulled = false; this.fl = Array.from({ length: N }, () => ({ t: 9 })); this.fi = 0; const D = this.fd = new THREE.Object3D(); D.scale.setScalar(0); D.updateMatrix(); for (let i = 0; i < N; i++) { this.fm.setMatrixAt(i, D.matrix); this.fm.setColorAt(i, new THREE.Color(0)); } this.scene.add(this.fm);
  }
  bloomAt(x, y, z, g) { Object.assign(this.fl[this.fi], { t: 0, g: !!g, x, y, z, r: this.rand() * 6.28, s: .75 + this.rand() * .5 }); this.fi = (this.fi + 1) % this.fl.length; }
  post() {
    const P = this.pipe = new THREE.RenderPipeline(this.r), sp = pass(this.scene, this.cam, { samples: 4 }), c = sp.getTextureNode('output'); let col = c.rgb; col = col.add(bloom(c, .42, .65, 1.0).rgb);
    const g = texture(W.brush, screenUV.mul(screenSize).div(900)).b.sub(.5).mul(.03).add(1), v = smoothstep(.95, .35, length(screenUV.sub(.5).mul(vec2(1.05, .95)))).mul(.26).add(.74), l = luminance(col); col = mix(vec3(l), col, 1.12).mul(g).mul(mix(vec3(.78, .84, .98), vec3(1), v)); 
    const R = this.pRect = uniform(new THREE.Vector4(-1, -1, .01, .01)), q = screenUV.sub(R.xy).div(R.zw), pd = length(q); const pc = texture(this.pr.texture, q.mul(.5).add(.5)).rgb; col = mix(col, pc.mul(smoothstep(1.05, .62, pd).mul(.35).add(.65)), smoothstep(1.02, .99, pd)); P.outputNode = vec4(max(col, 0), 1);
  }
  /* 即時頭像：角色的分身共用同一副骨架，另有一套固定打光。畫進小貼圖，後製時貼進頭像框的圓洞。只留頭胸肩，武器不會擋臉 */
  portrait() {
    const A = this.actors.player, s = this.pScene = new THREE.Scene(), n = 288; this.pr = new THREE.RenderTarget(n, n, { type: THREE.HalfFloatType, samples: 4 }); this.pCam = new THREE.PerspectiveCamera(24, 1, .1, 20);
    const l = this.pSun = new THREE.DirectionalLight(0xffffff, 1); s.add(l, l.target); const f = this.pFire = new THREE.PointLight('#ff9a40', 1.5, 4, 1.5); s.add(f); this.pClones = [];
    const keep = new Set(['head', 'neck', 'chest', 'spine', 'armL', 'armR']); A.g.traverse(o => { if (!o.isSkinnedMesh || o.geometry.attributes.position.count < 5000) return; const q = o.geometry, si = q.attributes.skinIndex, sw = q.attributes.skinWeight, ix = q.index, l = [], ok = i => { let b = 0; for (let k = 1; k < 4; k++) if (sw.getComponent(i, k) > sw.getComponent(i, b)) b = k; return keep.has(o.skeleton.bones[si.getComponent(i, b)].name); }; for (let i = 0; i < ix.count; i += 3) { const a = ix.getX(i), b = ix.getX(i + 1), d = ix.getX(i + 2); if (ok(a) && ok(b) && ok(d)) l.push(a, b, d); } const bust = q.clone(); bust.setIndex(l); const c = new THREE.SkinnedMesh(bust, o.material); c.bindMode = o.bindMode; c.bind(o.skeleton, o.bindMatrix); c.matrixAutoUpdate = c.matrixWorldAutoUpdate = false; c.frustumCulled = false; s.add(c); this.pClones.push([c, o]); });
    this.pBack = new THREE.Mesh(new THREE.PlaneGeometry(4, 4), W.backdrop()); s.add(this.pBack); this.pT = 0; this.pY = null;
  }
  renderPortrait(dt) {
    if (!this.pr) return; this.pT++; if (this.pT % 2) return; const A = this.actors.player, g = A.g, y = g.rotation.y, c = this.pCam, b = A.bones.head.getWorldPosition(this._v ||= new THREE.Vector3()), t = this._t ||= new THREE.Vector3(), at = r => t.set(-Math.sin(y + r), 0, -Math.cos(y + r)), hy = b.y - g.position.y; this.pY = this.pY === null ? hy : this.pY + (hy - this.pY) * .25; const Y = g.position.y + this.pY + .055;
    at(-.42).multiplyScalar(2.05); c.position.set(g.position.x + t.x, Y + .06, g.position.z + t.z); c.lookAt(g.position.x, Y, g.position.z); at(-.42).multiplyScalar(-1.3); this.pBack.position.set(g.position.x + t.x, Y, g.position.z + t.z); this.pBack.quaternion.copy(c.quaternion);
    for (const [q, o] of this.pClones) { q.matrixWorld.copy(o.matrixWorld); } at(.55); const S = W.U.sun.value, keep = (this._s ||= new THREE.Vector3()).copy(S); S.set(t.x, .75, t.z).normalize(); const L = this._l ||= [[W.U.sunC, new THREE.Vector3(1.36, 1.05, .70)], [W.U.sky, new THREE.Vector3(.36, .46, .76)], [W.U.amb, new THREE.Vector3(.36, .46, .76)], [W.U.night, 0]], now = L.map(([u, v]) => { const q = u.value.clone?.() ?? u.value; u.value.copy ? u.value.copy(v) : u.value = v; return q; }); this.pSun.target.position.copy(g.position); this.pSun.position.copy(g.position).addScaledVector(S, 5); at(-1.75).multiplyScalar(.8); this.pFire.position.set(g.position.x + t.x, Y - .1, g.position.z + t.z);
    const r = this.r; r.setRenderTarget(this.pr); r.render(this.pScene, c); r.setRenderTarget(null); S.copy(keep); L.forEach(([u], i) => { u.value.copy ? u.value.copy(now[i]) : u.value = now[i]; });
  }
  /* 頭像洞在畫面上的位置：由介面量好傳進來，單位是佔畫面的比例 */
  setPortrait(x, y, rad) { this.pRect.value.set(x / innerWidth, y / innerHeight, rad / innerWidth, rad / innerHeight); }
  sync(id, e, at, dt, look) {      // at：這一刻該畫在哪裡（link.pose）
    const A = this.actors[id]; A.g.position.set(at.x, at.y, at.z); (A.base ||= new THREE.Vector3()).copy(A.g.position); A.g.rotation.y = at.yaw; A.anim.update(e, dt, look); return A;
  }
  /* 騎乘：坐騎走自己的步伐，人跟著鹿背起伏；錘與盾掛在鞍側 */
  /* 專業的東西要等世界資料到了才擺 */
  works(world) { this.work = new Works(this, world); this.yard = this.work.yard = new Yard(this, world, this.work); this.den = this.work.den = new Den(this, world, this.work); this.rooms = this.work.rooms = new Rooms(this, world, this.den); this.crowd = new Crowd(this, world); return this.work; }
  ride(e, dt) {
    const K = 1.24, P = this.actors.player, m = this.mount, on = !!e.mount, b = P.bones, puff = () => { for (let i = 0; i < 9; i++) { const a = i * .7, r = .35 + (i % 3) * .3; this.bloomAt(P.base.x + Math.cos(a) * r, P.base.y, P.base.z + Math.sin(a) * r); } };
    if (on !== m.g.visible) {
      m.g.visible = this.reins.visible = on; const s = 1 / K; if (on) { m.bones.body.add(b.hammer, b.shield); b.hammer.scale.setScalar(s); b.shield.scale.setScalar(s); } else { b.handR.add(b.hammer); b.foreL.add(b.shield); b.hammer.scale.setScalar(1); b.shield.scale.setScalar(1); b.hammer.position.copy(P.anim.rest.hammer); b.shield.position.copy(P.anim.rest.shield); P.anim.air = 1; } P.anim.riding = on;
      if (this.rt !== undefined) { this.rt = 0; puff(); } else this.rt = 9;      // 進遊戲時就在騎：不用再演一次
    }
    this.rt = (this.rt ?? 9) + dt; if (!on) { if (this.rt < .3) P.g.position.y += this.seat * (1 - (this.rt / .3) ** 2); return; }      // 下來：人從鞍上落地，不是瞬間矮一截
    m.g.position.copy(P.g.position); m.g.rotation.y = P.g.rotation.y; const r = m.anim.rest.body, B = m.bones.body, q = Math.min(1, this.rt / .38), up = q * q * (3 - 2 * q); m.g.scale.setScalar(K * (.55 + .45 * up)); if (e.speed > .8) for (const [hx, hz, q] of m.anim.hit) { const y = m.g.rotation.y, c = Math.cos(y), t = Math.sin(y), x = hx * q * K, z = hz * K; this.bloomAt(P.base.x + x * c + z * t, P.base.y, P.base.z - x * t + z * c, e.buffs?.ench_hoof); }
    m.anim.size = K; m.anim.update(e, dt); P.anim.ride(e, dt, m.anim);
    /* 人坐在鞍上那一點：鹿背俯仰、側傾時跟著一起走；奔馳往下沉時膝蓋吸掉一部分 */
    const S = (this._sd ||= new THREE.Vector3()).set(0, 1.52 - r.y, -r.z).applyEuler(B.rotation).add(B.position).multiplyScalar(K); S.y += Math.max(0, -m.anim.bob) * .45 - .80; this.seat = S.y; S.applyAxisAngle(THREE.Object3D.DEFAULT_UP, m.g.rotation.y); P.g.position.x += S.x; P.g.position.z += S.z; P.g.position.y += S.y * up + Math.sin(q * Math.PI) * .22;
    /* 鞍側的錘與盾：慢半拍輕輕晃 */
    const g = m.anim.gal, w = Math.sin(m.anim.ph * Math.PI * 2 - 1.2) * g; b.hammer.position.set(.40, 1.02 - r.y, .34 - r.z); b.hammer.rotation.set(.95 + w * .05, 0, w * .03); b.shield.position.set(-.36, 1.24 - r.y, .50 - r.z); b.shield.rotation.set(w * .04, .10, -.10 - Math.abs(w) * .04);
    this.rein();
  }
  /* 韁繩：從鹿的嘴邊拉到兩隻手 */
  rein() {
    const M = this.mount, b = this.actors.player.bones, A = this._ra ||= new THREE.Vector3(), B = this._rb ||= new THREE.Vector3(); M.g.updateMatrixWorld(true); this.actors.player.g.updateMatrixWorld(true);
    this.reins.children.forEach((o, i) => { const x = i ? 1 : -1; M.bones.head.localToWorld(A.set(x * .06, -.02, -.16)); b[i ? 'handR' : 'handL'].localToWorld(B.set(0, -.06, 0)); o.position.copy(A).add(B).multiplyScalar(.5); o.scale.set(1, 1, A.distanceTo(B)); o.lookAt(B); });
  }
  /* 現在幾點（0–24，可帶小數）：天色、日月、燈火一起換 */
  clock(h) { return this.lit = setDay(h, this.sunAt); }
  /* 載入畫面還蓋著的時候，把場上每樣東西都畫過一次：顯卡程式先備好，走到哪裡都不會因為「第一次看到」而停住。燈的開關不動，動了等於全部重備 */
  warm(list = null) {
    const L = [], see = o => { for (let q = o; q; q = q.parent) if (!q.visible) return false; return true; }, all = []; (list || [this.scene]).forEach(r => r.traverse(o => all.push(o))); const lit = new Map(all.filter(o => o.isLight).map(o => [o, see(o)]));
    for (const o of all) { L.push([o, o.visible, o.frustumCulled]); o.visible = o.isLight ? lit.get(o) : true; o.frustumCulled = false; } this.cam.updateMatrixWorld(); this.sunF.shadow.needsUpdate = true; this.r.info.reset(); this.renderPortrait(0); this.pipe.render(); for (const [o, v, f] of L) { o.visible = v; o.frustumCulled = f; } this.sunF.shadow.needsUpdate = true;
  }
  frame(dt, cam) {
    const s = this.sun, p = this.actors.player.g.position; cam.cam.updateMatrixWorld(); const under = this.den?.under; if (!under) this.land.update(p, cam.cam); const dir = W.U.sun.value, step = this.SR * 2 / s.shadow.mapSize.x * 8, f = [Math.round((p.x - Math.sin(cam.yaw) * 14) / step) * step, Math.round((p.z - Math.cos(cam.yaw) * 14) / step) * step]; W.U.near.value.set(f[0], f[1], this.SR); const F = this.sunF, fx = Math.round(p.x / 24) * 24, fz = Math.round(p.z / 24) * 24; if (!under && (fx !== this.fx || fz !== this.fz || dir.x !== this.fd_)) { this.fx = fx; this.fz = fz; this.fd_ = dir.x; F.target.position.set(fx, 0, fz); F.position.copy(F.target.position).addScaledVector(dir, 330); F.shadow.needsUpdate = true; } s.target.position.set(f[0], p.y, f[1]); s.position.copy(s.target.position).addScaledVector(dir, 70);
    const A = this.actors; A.player.bones.lamp.getWorldPosition(this.lampL.position);  const t = performance.now() / 1000; const fa = this.fireAt; if (fa) this.fireL.position.copy(fa); else this.fireL.position.set(A.deer.g.position.x, A.deer.g.position.y + 1.05, A.deer.g.position.z); this.fireL.distance = fa ? 11 : 6.5; this.fireL.decay = fa ? .8 : 1.5; { const k = fa ? this.fireK * .55 : 1.7; this.fireL.intensity = k + (Math.sin(t * 6.3) * .25 + Math.sin(t * 10.7) * .18) * (fa ? k / 3 : 1); } /* 屋裡衰減放緩、強度放低：貼著燈也不會曝光過頭 */ this.dome.position.copy(this.cam.position); this.snow.visible = this.terrain.ceil(p.x, p.z) === Infinity && !this.rooms?.below;      // 自家屋子不在此列：雪照下，屋裡那一塊由材質挖掉
    /* 遠處的小東西不畫；鹿太遠就不投影、再遠就藏 */
    if ((this.lt = (this.lt || 0) + 1) % 8 === 1) { const c = this.cam.position, far = q => { if (!q.b) { q.m.updateWorldMatrix(true, false); q.m.geometry.computeBoundingBox(); q.b = q.m.geometry.boundingBox.clone().applyMatrix4(q.m.matrixWorld); } q.m.visible = q.b.distanceToPoint(c) < q.d; }; this.lod.forEach(far); for (const z of this.land.zones) z.on?.userData.lod?.forEach(far); const d = A.deer.g.position.distanceTo(c), k = 2; A.deer.g.visible = d < 80 * k && !(under && p.y - A.deer.g.position.y < -2); A.deer.g.traverse(o => { if (o.isMesh && o.receiveShadow) o.castShadow = d < 28 * k; }); }
    const D = this.fd, C = this._c ||= new THREE.Color(); this.fl.forEach((q, i) => { if (q.t > 5) return; q.t += dt; const k = Math.max(0, 1 - q.t / 4.6), g = Math.min(1, q.t * 7); D.position.set(q.x, q.y + .03, q.z); D.rotation.y = q.r; D.scale.setScalar(k > 0 ? q.s * g * (.55 + .45 * k) : 0); D.updateMatrix(); this.fm.setMatrixAt(i, D.matrix); this.fm.setColorAt(i, q.g ? C.setRGB(.25 * k * k, 1.5 * k, .75 * k * k) : C.setRGB(1.7 * k, .82 * k * k, .22 * k * k * k)); }); this.fm.instanceMatrix.needsUpdate = true; this.fm.instanceColor.needsUpdate = true;
    this.r.info.reset(); this.renderPortrait(dt); this.pipe.render();
  }
}
