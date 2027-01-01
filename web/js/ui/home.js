/* 自家屋子的視窗：房屋與往下挖、家具目錄、舒適度與整套擺法、升降板、儲物、燉鍋，以及拿著家具比位置。只讀狀態、只送指令 */
import { t, item, lang, hs, hw, why } from './i18n.js';
import { count } from '../sim/bag.js';
import { lack } from '../sim/hold.js';
import * as M from '../sim/home.js';
import { el } from './win.js';
import { Pane, url, bt, cell, dur, color } from './keep.js';
import { HOLD_COLS } from '../render/homecols.js';
const { min, max, round, floor, abs, sin, cos, atan2, PI } = Math, wrap = a => atan2(sin(a), cos(a)), QUART = PI / 2;
export const tag = k => k ? 'B' + k : '1F';
const AT = ['all', 'own', 'floor', 'table', 'wall', 'ceil'];
/* ── 自家屋子 ── 三頁：房屋、家具、舒適度 */
export class Home extends Pane {
  constructor(hud, furnish) { super('home', 'w_home', hud, 22, 150); this.place = furnish; this.tab = 'house'; this.at = this.at || [22, 150]; this.f = 'all'; }
  open(tab) { const same = this.on && this.tab === tab; this.tab = tab; if (same) this.show(false); else if (this.on) { if (tab !== 'furn') this.place.stop(); this.draw(); } else this.show(true); }
  onshow(v) { super.onshow(v); if (!v) this.place.stop(); }
  get h() { return this.m.home; } get D() { return this.w.econ.home; } get k() { const p = M.where(this.w, this.e); return p ? p.k : -1; }
  sig() { const h = this.h; return [this.tab, this.f, this.k, h.dig && this.w.now >= h.dig.end, this.w.town.lv]; }
  go(k, a) {
    const L = this.link; if (k === 'tab') { this.tab = a[0]; if (this.tab !== 'furn') this.place.stop(); this.draw(); } else if (k === 'at') { this.f = a[0]; this.draw(); } else if (k === 'up') L.order('home.up'); else if (k === 'dig') L.order('home.dig'); else if (k === 'buy') L.order('home.buy', { id: a[0] }); else if (k === 'set') { if (this.k < 0) this.hud.fail('nothome'); else this.place.start(a[0]); }
    else if (k === 'save') L.order('home.save', { i: +a[0] }); else if (k === 'load') L.order('home.load', { i: +a[0] }); else if (k === 'title') L.order('home.title', { id: a[0] || null });
  }
  tips(k, id) { if (k !== 'furn') return super.tips(k, id); const d = this.D.items[id], u = [d.use && hs('use_' + d.use), d.light && hs('lightk')].filter(Boolean); return `<h3>${hw('FURN', id)}</h3><p><span>${hw('SET', d.set)}</span><span>${hs('c_' + d.at)}</span></p>${u.map(s => `<div>${s}</div>`).join('')}`; }
  html() { const tb = k => `<button class="tb${this.tab === k ? ' on' : ''}" data-go="tab:${k}">${hs('t_' + k)}</button>`, c = this.k < 0 ? null : M.cosy(this.D, this.h, this.k); return `<div class="qw"><nav>${tb('house')}${tb('furn')}${tb('style')}<span>${c ? `${tag(this.k)} · ${hs('comfort')} <b class="good">${c.sum}</b>` : ''}</span></nav>${this[this.tab]()}</div>`; }
  house() {
    const h = this.h, D = this.D, m = this.m, T = this.w.town, c = D.up[h.lv + 1], at = this.k >= 0, F = this.w.terrain.home.F, n = Object.values(D.items).filter(d => (d.lv || 1) === h.lv + 1).length, to = Object.keys(D.dig).filter(k => D.dig[k].lv === h.lv + 1).map(k => 'B' + k).join(' · ');
    const up = c ? `<div class="up"><h4>${hs('next')} · ${hs('lv')(h.lv + 1)}</h4><p class="fx">${hs('housefx')(to, n)}</p>${T.lv < c.hall ? `<p class="wt bad">${hs('needhall')(c.hall)}</p>` : ''}<div class="kf">${this.cost(c)}${bt(hs('up'), 'up', !at || T.lv < c.hall || lack(m, c))}</div></div>` : `<p class="wt c">${hs('housemax')}</p>`;
    const rows = F.slice(1).map((q, j) => { const k = j + 1, d = D.dig[k], done = k <= h.dug, nx = k === h.dug + 1, on = nx && h.dig, rd = on && this.w.now >= h.dig.end; let r = ''; if (done) r = this.k === k ? `<small class="good">${hs('here')}</small>` : `<small>${hs('open1')} ✓</small>`; else if (rd) r = `<p class="wt good">${hs('breakit')}</p>`; else if (on) r = `<small>${hs('digging')}</small>${this.bar(h.dig.at, h.dig.end)}`; else if (nx) r = `${h.lv < d.lv ? `<p class="wt bad">${hs('needhouse')(d.lv)}</p>` : ''}<div class="kf">${this.cost(d)}<span class="tm">${dur(d.t * 1000)}</span>${bt(hs('digb'), 'dig', !at || h.lv < d.lv || lack(m, d), 'sm')}</div>`; else r = `<small>${h.lv < d.lv ? hs('needhouse')(d.lv) : hs('above')}</small>`;
      return `<div class="flr${done ? ' ok' : nx ? ' nx' : ' no'}"><em>B${k}</em><div><p><b>${hw('FLOOR', k)}</b><span>${hs('dims')(q.w, q.d, q.h)}</span></p><p class="wt">${hw('FLOORX', k)}</p>${r}</div></div>`; }).join('');
    return `<div class="hs2" data-keep="h"><div class="hd"><i class="big" style="${url('b_home')}"></i><div><h3>${hs('home')}<em>${hs('lv')(h.lv)}</em></h3><p class="wt">${hw('FLOORX', 0)}</p></div></div>${up}<h4>${hs('floors')}</h4>${rows}</div>${at ? '' : `<p class="wt bad c">${hs('inhouse')}</p>`}`;
  }
  furn() {
    const D = this.D, h = this.h, m = this.m, l = Object.keys(D.items).filter(k => this.f === 'all' || (this.f === 'own' ? h.own[k] : D.items[k].at === this.f)); return `<div class="fs2">${AT.map(k => `<button class="${this.f === k ? 'on' : ''}" data-go="at:${k}">${hs('c_' + k)}</button>`).join('')}</div><div class="dc" data-keep="g">${l.map(k => { const d = D.items[k], n = h.own[k] || 0, lk = h.lv < (d.lv || 1); return `<div class="${n ? 'has' : ''}${lk ? ' lk' : ''}"><i style="${url('m_' + k)}" data-tip="furn:${k}"></i><b>${hw('FURN', k)}</b><small>${n ? hs('own')(n) : lk ? hs('needhouse')(d.lv) : ''}</small>${lk ? '' : this.cost(M.priced(d))}<div>${n ? bt(hs('set'), 'set:' + k, false, 'sm') : ''}${lk ? '' : bt(hs('buy'), 'buy:' + k, lack(m, M.priced(d)), 'sm dim')}</div></div>`; }).join('') || `<p class="wt c">${hs('none')}</p>`}</div><p class="wt c">${hs('fhint')}<br>${hs('fcount')(h.set.length, D.max)}</p>`;
  }
  style() {
    const D = this.D, h = this.h, k = max(0, this.k), at = this.k >= 0, c = M.cosy(D, h, k), row = (n, v, mx, x = '') => `<div class="cz"><b>${hs(n)}${x ? `<small>${x}</small>` : ''}</b><u><s style="width:${v / mx * 100}%"></s></u><em>${floor(v)} / ${mx}</em></div>`, T = M.titles(D, h), b = M.best(D, h);
    return `<div class="hs2" data-keep="s"><h4>${hw('FLOOR', k)}<span>${hs('cnote')}</span></h4><div class="czs"><strong>${c.sum}</strong><div>${row('c_light', c.light, 30)}${row('c_kinds', c.kinds, 40)}${row('c_match', c.match, 20, c.set ? hw('SET', c.set) : '')}${row('c_use', c.use, 10)}</div></div><div class="sw">${HOLD_COLS.map((q, i) => { const no = b < D.colat[i]; return `<span class="${no ? 'no' : ''}"><i style="background:${q}"></i>${no ? hs('colneed')(D.colat[i]) : hw('COL', i)}</span>`; }).join('')}</div>
      <h4>${hs('looks')}</h4>${h.looks.map((l, i) => `<div class="lk2"><b>${hs('lookn')(i + 1)}</b><span>${l ? hs('looki')(tag(l.k), l.set.length) : hs('none')}</span>${bt(hs('keepit'), 'save:' + i, !at || !h.set.some(q => q.k === this.k), 'sm dim')}${bt(hs('restore'), 'load:' + i, !l || l.k !== this.k, 'sm')}</div>`).join('')}
      <h4>${hs('titles')}</h4><div class="tl">${Object.keys(M.TITLES).map(q => { const ok = T.includes(q), on = h.title === q; return `<button class="${on ? 'on' : ''}" data-go="title:${on ? '' : q}" ${ok ? '' : 'disabled'}><b>${hw('TITLE', q)}</b><small>${hw('TITLEX', q)}</small></button>`; }).join('')}</div></div>`;
  }
}
/* ── 升降板 ── 拉桿選樓層；走開就收 */
export class Lift extends Pane {
  constructor(hud) { super('lift', 'w_lift', hud, -290, 330); }
  sig() { const L = this.w.lift; return [L.at, L.to, L.ask, L.auto]; }
  paint() { if (!M.atLift(this.w, this.e)) { this.show(false); return; } super.paint(); }
  go(k, a) { if (k === 'f') this.link.order('lift.go', { f: +a[0] }); else if (k === 'auto') this.link.order('lift.auto', { on: !this.w.lift.auto }); }
  html() { const L = this.w.lift, n = this.m.home.dug, to = L.ask ?? L.to; return `<div class="lf"><p class="wt c">${L.to === null ? hs('stopped')(tag(L.at)) : hs('moving')(tag(L.to))}</p>${Array.from({ length: 7 }, (_, k) => `<button class="${L.at === k ? 'on' : ''}${to === k ? ' to' : ''}" data-go="f:${k}" ${k > n || L.at === k ? 'disabled' : ''}><em>${tag(k)}</em><b>${hw('FLOOR', k)}</b></button>`).join('')}<button class="au${L.auto ? ' on' : ''}" data-go="auto" aria-pressed="${L.auto}"><i></i><span><b>${hs('auto')}</b><small>${hs('autox')}</small></span></button></div>`; }
}
/* ── 儲物 ── 左邊箱子或書架、右邊背包，點一下搬過去 */
export class Stash extends Pane {
  constructor(hud) { super('stash', 'w_stash', hud, null, 120); this.b = 'store'; }
  open(b) { const same = this.on && this.b === b; this.b = b; if (same) this.show(false); else if (this.on) this.draw(); else this.show(true); }
  sig() { return [this.b]; }
  paint() { if (!M.using(this.w, this.e, this.m, this.b)) { this.show(false); return; } super.paint(); }
  go(k, a, e) { const out = k === 'out', s = +a[0], q = (out ? this.m.home[this.b] : this.m.bag)[s]; if (q) this.link.order('home.stow', { box: this.b, slot: s, out, ...(e.shiftKey && q.n > 1 ? { n: floor(q.n / 2) } : {}) }); }
  html() { const E = this.w.econ.items, g = (l, k) => `<div class="bg">${l.map((q, i) => q ? `<button class="cell has" data-go="${k}:${i}" data-tip="item:${q.id}" style="--i:url(../assets/ui/${q.id}.webp);--q:${E[q.id].q > 1 ? color(E[q.id].q) : '#0000'}"><i></i><s>${q.n > 1 ? q.n : ''}</s></button>` : '<span class="cell"></span>').join('')}</div>`, s = this.b === 'shelf'; return `<div class="t2 st3"><div><h4>${hs(s ? 'shelf' : 'chest')}</h4>${g(this.m.home[this.b], 'out')}</div><div><h4>${hs('pack2')}</h4>${g(this.m.bag, 'in')}</div></div><p class="wt c">${s ? hs('shelfx') + '<br>' : ''}${hs('stashx')}</p>`; }
}
/* ── 燉鍋 ── */
export class Cook extends Pane {
  constructor(hud) { super('cook', 'w_cook', hud, null, 170); this.n = 1; }
  sig() { return [this.n, !!this.e.casting]; }
  paint() { if (!M.station(this.w, this.e, this.m, 'pot')) { this.show(false); return; } super.paint(); }
  go(k, a) { if (k === 'n') { this.n = max(1, min(50, this.n + +a[0])); this.draw(); } else if (k === 'cook') this.link.order('craft', { id: 'stew', n: this.n }); else if (k === 'halt') this.link.order('stop'); }
  html() { const r = this.w.econ.recipes.stew, m = this.m, have = k => count(m.bag, k) + M.stock(m, k), [n, x] = item('stew'), ok = Object.keys(r.in).every(k => have(k) >= r.in[k] * this.n); return `<div class="hd">${cell('stew', r.out)}<div><h3>${n}</h3><p class="wt">${x}</p></div></div><div class="cost">${Object.entries(r.in).map(([k, v]) => `<span class="ci ${have(k) < v * this.n ? 'bad' : ''}" data-tip="item:${k}"><i style="${url(k)}"></i>${have(k)}/${v * this.n}</span>`).join('')}</div><div class="kf ml"><button class="kn" data-go="n:-1">−</button><b>${this.n}</b><button class="kn" data-go="n:1">+</button>${this.e.casting ? bt(t('no'), 'halt') : bt(hs('cookb'), 'cook', !ok)}</div>`; }
}
/* ── 拿著家具 ── 跟著滑鼠、靠牆就吸過去、對齊格線；擺不下時說原因。沒拿東西時指著擺好的家具 */
export class Furnish {
  constructor(hud) {
    this.hud = hud; this.q = null; this.yaw = 0; this.grid = true; this.col = 0; const b = this.bar = el('div'); b.id = 'fbar'; b.hidden = true; document.querySelector('#hud').append(b);
    b.addEventListener('click', e => { const o = e.target.closest('[data-f]'); if (!o || o.disabled) return; o.blur(); const [k, v] = o.dataset.f.split(':'); if (k === 'col') this.paint(+v); else if (k === 'turn') this.turn(+v); else if (k === 'grid') { this.grid = !this.grid; this.draw(); } else if (k === 'pack') { const i = this.q.i; this.stop(); this.hud.link.order('home.take', { i }); } });
  }
  get den() { return this.hud.den; } get w() { return this.hud.w; } get D() { return this.w.econ.home; } get h() { return this.w.me.home; }
  get k() { const p = M.where(this.w, this.hud.me); return p ? p.k : -1; }
  start(id, i) {
    const o = i === undefined ? null : this.h.set[i], fresh = !this.q; if (i !== undefined && !o) return; this.skip = o ? [i, ...M.kids(this.D, this.h.set, i)] : []; this.free = !!o; this.at = this.k; if (o) { this.yaw = o.yaw; this.col = o.col; } else { if (fresh) this.yaw = wrap(round((this.hud.me.yaw - this.w.terrain.home.yaw) / QUART) * QUART); if (!M.palette(this.D, this.w.me).includes(this.col)) this.col = 0; }
    this.q = { id: o ? o.id : id, i }; this.p = null; this.key = null; this.den.hide = new Set(this.skip); this.den.ghost(this.q.id); this.hud.home.el.classList.add('faded'); this.draw();
  }
  stop() { if (!this.q) return false; this.q = null; this.den.ghost(null); this.den.hide = null; this.hud.home.el.classList.remove('faded'); this.bar.hidden = true; this.hv = null; return true; }
  turn(d) { this.free = true; this.yaw = wrap(this.yaw + d * (this.grid ? QUART / 2 : QUART / 6)); }
  paint(c) { this.col = c; if (this.q.i !== undefined) this.hud.link.order('home.paint', { i: this.q.i, col: c }); this.draw(); }
  draw() { const b = this.bar, q = this.q, D = this.D, ok = M.palette(D, this.w.me); b.className = ''; b.innerHTML = `<p><b>${hw('FURN', q.id)}</b><span class="yn"></span></p><div>${HOLD_COLS.map((c, i) => `<button class="cs${this.col === i ? ' on' : ''}" data-f="col:${i}" style="--c:${c}" title="${ok.includes(i) ? hw('COL', i) : hs('colneed')(D.colat[i])}" aria-label="${hw('COL', i)}" ${ok.includes(i) ? '' : 'disabled'}></button>`).join('')}<span class="sep"></span><button class="kn" data-f="turn:1" aria-label="⟲">⟲</button><button class="kn" data-f="turn:-1" aria-label="⟳">⟳</button><button class="bt sm${this.grid ? '' : ' dim'}" data-f="grid" aria-pressed="${this.grid}">${hs('grid')}</button>${q.i === undefined ? '' : `<button class="bt sm dim" data-f="pack">${hs('pack')}</button>`}</div><small>${hs('fbar')}</small>`; b.hidden = false; this.say = null; this.lg = lang(); }
  /* 滑鼠指的地方換成能擺的座標：對齊格線、吸牆、夾在房間裡 */
  seat(p, d, k) {
    const F = this.w.terrain.home.F[k], g = this.grid ? (d.at === 'table' ? .05 : .25) : .01, S = v => round(v / g) * g, C = (v, a, b) => max(a, min(b, v)); if (d.at === 'wall') { const a = p.yaw, side = abs(sin(a)) > .5, e = max(d.w / 2, d.d / 2 + .06), u = side ? (sin(a) > 0 ? F.u0 + d.d / 2 : F.u1 - d.d / 2) : C(S(p.u), F.u0 + e, F.u1 - e), v = side ? C(S(p.v), F.v0 + e, F.v1 - e) : (abs(a) > 2 ? F.v0 + d.d / 2 : F.v1 - d.d / 2), top = min(F.h, 6) - d.h; return { u, v, yaw: a, h: C(round((p.h - d.h / 2) / (this.grid ? .1 : .01)) * (this.grid ? .1 : .01), .2, top) }; }
    let yaw = this.yaw, u = S(p.u), v = S(p.v); if (d.at === 'floor' && !d.flat && !this.free) { const s = M.snapWall(this.w.terrain.home, k, d.d, p.u, p.v, .45); if (s) { yaw = s.yaw; if (abs(sin(yaw)) > .5) u = s.u; else v = s.v; } } const c = abs(cos(yaw)), s = abs(sin(yaw)), a = (c * d.w + s * d.d) / 2, b = (s * d.w + c * d.d) / 2; if (d.at !== 'table') { u = C(u, F.u0 + a, F.u1 - a); v = C(v, F.v0 + b, F.v1 - b); } return { u, v, yaw, h: p.h };
  }
  /* 指到的東西擺在這裡行不行 */
  test(mx, my) {
    const { id, i } = this.q, d = this.D.items[id], k = this.k, a = mx < 0 || k < 0 ? null : this.den.aim(mx, my, k, d.at, this.h, this.skip); if (!a) { this.p = null; this.why = 'point'; return; } const s = this.seat(a, d, k), r2 = v => round(v * 100) / 100, q = { id, k, u: r2(s.u), v: r2(s.v), yaw: s.yaw, h: r2(s.h) }, key = [q.u, q.v, q.yaw, q.h, this.w.rev, floor(this.hud.f / 20)].join(); this.p = q; if (key === this.key) return; this.key = key;
    const e = M.where(this.w, this.hud.me); this.why = Math.hypot(q.u - e.u, q.v - e.v) > 13.8 ? 'far' : i === undefined && !this.h.own[id] ? 'nodecor' : M.fits(this.w, this.w.me, q, this.skip, this.hud.me);
  }
  click(x, y, button, more) {
    const L = this.hud.link; if (this.q) { if (button === 2) { this.stop(); return true; } this.key = null; this.test(x, y); if (this.why || !this.p) { if (this.why && this.why !== 'point') this.hud.fail(this.why); return true; } const { id, i } = this.q, { k, u, v, yaw, h } = this.p; L.order('home.put', { k, u, v, yaw: wrap(yaw), h, ...(i === undefined ? { id, col: this.col } : { i }) }); if (!(more && i === undefined && this.h.own[id] > 1)) this.stop(); return true; }
    if (!this.live) return false; const i = this.den.pick(x, y, this.k, this.h); if (i < 0) return false; if (button === 2) L.order('home.take', { i }); else if (!button) this.start(null, i); return true;
  }
  get live() { return this.hud.home.on && this.hud.home.tab === 'furn' && this.k >= 0; }
  update(mx, my) {
    const b = this.bar; if (!this.q) { if (this.hud.f % 5) return; const i = this.live && mx >= 0 && !this.hud.inp.btn ? this.den.pick(mx, my, this.k, this.h) : -1, id = i < 0 ? null : this.h.set[i].id, key = id && id + lang(); if (key === this.hv) return; this.hv = key; b.hidden = !id; if (id) { b.className = 'hv'; b.innerHTML = `<p><b>${hw('FURN', id)}</b></p><small>${hs('hover')}</small>`; } return; }
    if (this.k < 0 || this.k !== this.at || this.q.i !== undefined && this.h.set[this.q.i]?.id !== this.q.id) { this.stop(); return; } if (this.lg !== lang()) this.draw(); this.test(mx, my); this.den.hold(this.p, this.why); const s = !this.p ? hs({ floor: 'point', wall: 'pointw', ceil: 'pointc', table: 'pointt' }[this.D.items[this.q.id].at]) : this.why ? why(this.why) : hs('fits'); if (s !== this.say) { this.say = s; const o = b.querySelector('.yn'); o.textContent = s; o.className = 'yn ' + (!this.p ? '' : this.why ? 'bad' : 'good'); }
  }
}
