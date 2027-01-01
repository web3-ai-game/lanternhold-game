import { Link } from './link/link.js';
import { rng } from './sim/rng.js';
import { View } from './render/scene.js';
import { FollowCam } from './render/camera.js';
import { Input } from './ui/input.js';
import { Hud } from './ui/hud.js';
import { btn } from './ui/win.js';
import { apply, t, lang, callMe } from './ui/i18n.js';
const $ = q => document.querySelector(q), Q = new URLSearchParams(location.search);
apply();
const view = new View($('#cv'), { forceGL: Q.get('gl') === '1' });
/* 整頁擋住的訊息：別的分頁開著、存檔太新、規則執行緒掛了 */
function halt(key, label, f) { const h = $('#halt'), b = btn(label, f); h.querySelector('p').dataset.t = key; h.querySelectorAll('.bt').forEach(x => x.remove()); h.firstElementChild.append(b); h.hidden = false; apply(); }
/* 兩邊進度不同：列出時間，讓玩家選 */
function clash(m, pick) { const h = $('#halt'), p = h.querySelector('p'), d = x => new Date(x).toLocaleString(lang(), { dateStyle: 'medium', timeStyle: 'short' }), b = (k, v) => btn(k, () => { h.hidden = true; pick(v); }); delete p.dataset.t; p.textContent = t('clash')(d(m.here), d(m.far)); h.querySelectorAll('.bt').forEach(x => x.remove()); h.firstElementChild.append(b('useHere', 'here'), b('useFar', 'far')); h.hidden = false; apply(); }
/* 有帳號伺服器就要登入。404 是沒有伺服器的試玩與測試，照舊只存本機 */
async function who() { const r = await fetch('api/me', { cache: 'no-store' }).catch(() => null); if (r?.status === 401) { location.replace('login.html'); return new Promise(() => { }); } if (!r || r.status === 404) return null; if (!r.ok) throw new Error(`api/me ${r.status}`); return r.json(); }
const reload = () => location.reload();
async function start() {
  const acct = await who(); if (acct) { callMe(acct.name); apply(); }
  const json = u => fetch(u).then(r => { if (!r.ok) throw new Error(`${u} ${r.status}`); return r.json(); }), [map, abil, econ, fort, props, houses, gothic, craft, build, hold, home, hut, under1, under2, furn, rooms, life, nav] = await Promise.all(['map', 'abilities', 'econ', 'fort', 'props', 'houses', 'gothic', 'craft', 'build', 'hold', 'home', 'hut', 'under1', 'under2', 'furn', 'rooms', 'life', 'nav'].map(f => json(`data/${f}.json`))); map.kits = { fort, props, houses, gothic, craft, build }; econ.hold = hold; map.home = home.site; map.den = { hut, under1, under2, furn }; econ.home = home; map.rooms = rooms; map.homeItems = home; econ.life = life; if (Q.has('bots')) life.bots = Math.max(0, Math.min(life.roster.length, +Q.get('bots') || 0)); map.nav = nav;
  const link = new Link({ map, abil, econ }, Q.get('local') === '1'), world = link.world; view.rand = rng(77); view.terrain = world.terrain; link.on.dead = () => halt('dead', 'reload', reload); link.on.lost = () => { off = true; halt('lost', 'here', reload); }; let off = false; link.acct = acct?.id; link.name = acct?.name; link.on.moved = () => { off = true; halt('moved', 'reload', reload); }; link.on.out = () => { off = true; location.replace('login.html'); };
  /* 規則與畫面同時載；存檔被別的分頁占著就先問 */
  const boot = link.start().then(async m => { while (m.t !== 'ready') m = await new Promise(ok => m.t === 'clash' ? clash(m, pick => link.start({ pick }).then(ok)) : halt(m.t, m.t === 'taken' ? 'here' : 'reload', m.t === 'taken' ? () => { $('#halt').hidden = true; link.start({ steal: true }).then(ok); } : reload)); return m; });
  await view.init(); await view.load(map, world.layout, p => { $('.bar b').style.width = `${p * 90}%`; }); const first = await boot;
  let me = world.ents.get('player'), deer = world.ents.get('deer'); const cam = new FollowCam(view.cam, world.terrain, me.yaw), inp = new Input($('#cv')), hud = new Hud(link, me, inp, view.cam), works = view.works(world); hud.onfx = e => works.event(e); hud.cam = cam; hud.yard = view.yard; hud.den = view.den; hud.crowd = view.crowd; hud.hero = view.actors.player.g; $('#nosave').hidden = link.can; apply();
  const fit = () => { view.resize(); const r = $('.hole').getBoundingClientRect(); view.setPortrait(r.left + r.width / 2, r.top + r.height / 2, r.width / 2 + 1); }; fit(); view.land.update({ x: me.x, y: me.y, z: me.z }, view.cam, true); addEventListener('resize', fit);
  await new Promise(r => setTimeout(r, 30)); { const t0 = performance.now(); view.warm(); view.warmed = [performance.now() - t0]; await view.r.backend.device?.queue?.onSubmittedWorkDone?.(); view.warmed.push(performance.now() - t0); }
  let last = performance.now(), n = 0, slow = 0, busy = 0, opened = false, warp = me.warp || 0; const ft = [], away = s => { const m = Math.floor(s / 60); if (m >= 10) { hud.loot(null, t('away')(Math.floor(m / 60), m % 60)); hud.loot('supply', t('stock')(hud.stock)); } };
  const G = globalThis.__lh = { world, link, view, cam, inp, hud, ft, ready: false, freeze: false };
  /* 換了一座世界：人、鹿、鏡頭全部重新對上 */
  const seat = () => { me = hud.me = hud.work.me = world.ents.get('player'); deer = world.ents.get('deer'); warp = me.warp || 0; cam.heading = me.yaw; cam.off = 0; cam.y = null; view.land.last = null; };
  link.on.reset = m => { seat(); hud.menu.show(false); hud.loot(null, t({ import: 'imported', fresh: 'begun', undo: 'undone' }[m.of])); if (m.away > 600) setTimeout(() => away(m.away), 300); };
  addEventListener('visibilitychange', () => { if (document.hidden) link.ask('save', { up: true }); }); addEventListener('pagehide', () => link.ask('save', { up: true }));
  function frame(now) {
    /* 高更新率的螢幕（120Hz 以上）每兩三格畫一格：穩穩的 60 比忽快忽慢的 90 順，顯卡也輕鬆一半 */
    const raw = now - last; if (raw < 9.5) return; last = now; const dt = Math.min(raw / 1000, .1); if (off) return;
    if (me.warp && me.warp !== warp) { warp = me.warp; cam.heading = me.yaw; cam.off = 0; cam.y = null; }
    cam.look(inp.dx, inp.dy, inp.steer); inp.dx = inp.dy = 0; cam.zoom(inp.z); inp.z = 1; const c = inp.command(cam, dt); link.frame(dt, c, G.freeze); const a = link.a; for (const id in view.actors) view.actors[id].prev = link.prev[id] || null;
    const P = view.sync('player', me, a, dt), dx = me.x - deer.x, dz = me.z - deer.z, dd = Math.hypot(dx, dz); let look = null; if (dd < 9) { let y = Math.atan2(-dx, -dz) - deer.yaw; y = Math.atan2(Math.sin(y), Math.cos(y)); if (Math.abs(y) < 2.1) look = [y, dd < 4 ? -.18 : 0]; }
    const A = view.sync('deer', deer, a, dt, look); if (deer.speed > .8) for (const [hx, hz, s] of A.anim.hit) { const cy = Math.cos(deer.yaw), sy = Math.sin(deer.yaw), x = hx * s; view.bloomAt(deer.x + x * cy + hz * sy, deer.y, deer.z - x * sy + hz * cy); }
    works.update(dt, me, P, a); view.ride(me, dt); cam.inn = view.rooms.k; cam.ride(!!me.mount, me.speed, dt); cam.update(P.base, dt, !inp.btn && Math.hypot(c.mx, c.mz) > .05); P.g.visible = cam.cur > .85 || !!me.mount; hud.update(); view.crowd.update(dt, link.prev, a); view.land.stock(hud.stock, now / 1000); if (n % 6 === 0) $('#cv').style.cursor = !inp.btn && !me.fish && inp.mx >= 0 && hud.use.pick(inp.mx, inp.my, me) ? 'pointer' : ''; view.frame(dt, cam); ft.push(raw); if (ft.length > 240) ft.shift();
    if (!opened) { opened = true; $('.bar b').style.width = '100%'; setTimeout(() => { $('#load').classList.add('off'); G.ready = true; if (first.note === 'backup') hud.loot(null, t('frombackup')); else if (first.note === 'broken') hud.loot(null, t('allbroken')); away(first.away); }, 350); setTimeout(() => $('#hint').classList.add('off'), first.fresh ? 14000 : 0); }
    /* 連續兩秒低於 48fps，而且顯卡真的忙不過來，才降解析度，最低 1 倍。瀏覽器省電時會把網頁鎖在 30 格，那時降畫質沒有用，只會變糊 */
    slow = raw > 21 && raw < 400 ? slow + raw : Math.max(0, slow - raw * 2); if (slow > 2000 && view.dpr > 1 && !document.hidden) { slow = 0; const t0 = performance.now(), q = view.r.backend.device?.queue, drop = () => { view.dpr = Math.max(1, view.dpr - .25); view.resize(); }; if (q) q.onSubmittedWorkDone().then(() => { busy = performance.now() - t0 > raw * .7 ? busy + 1 : 0; if (busy > 1) { busy = 0; drop(); } }); else drop(); }
    if (++n % 30 === 0 && Q.has('stats')) { const i = view.r.info, s = ft.slice(-60), f = 1000 * s.length / s.reduce((x, y) => x + y, 0); $('#stats').hidden = false; $('#stats').textContent = `${view.api} ${f.toFixed(0)}fps  dpr ${view.dpr.toFixed(2)}\n${(i.render.triangles / 1000).toFixed(0)}k tri  ${i.render.drawCalls} draw`; }
  }
  view.r.setAnimationLoop(frame);
}
start().catch(e => { console.error(e); $('#load p').textContent = t('fail'); });
