/* 要塞建設的視窗：地塊與建築、大廳、任務桌與追隨者、買賣、擺設、開箱。只讀狀態、只送指令，能不能做由規則說了算 */
import { t, item, lang, say, pro, hs, hw } from './i18n.js';
import { count } from '../sim/bag.js';
import { ready, done, yields, ends } from '../sim/work.js';
import * as H from '../sim/hold.js';
import { Win, el } from './win.js';
import { Q, coins } from './bag.js';
export const url = id => `background-image:url(assets/ui/${id}.webp)`, p2 = v => String(v).padStart(2, '0'), min = Math.min, max = Math.max;
export const dur = ms => { const s = max(0, Math.ceil(ms / 1000)), h = Math.floor(s / 3600), m = Math.floor(s / 60) % 60; return h ? `${h}:${p2(m)}:${p2(s % 60)}` : `${m}:${p2(s % 60)}`; };
const nameB = b => hw('BUILD', b)[0];
export const color = q => Q[q] || Q[1], bt = (label, go, off, cls = '', x = '') => `<button class="bt ${cls}" data-go="${go}" ${off ? 'disabled' : ''} ${x}>${label}</button>`, face = (k, cls = '', x = '') => `<span class="fc ${cls}" data-tip="folk:${k}" ${x}><i style="${url('w_' + k)}"></i></span>`, cell = (id, n, tip = 'item:' + id) => `<span class="cell has" data-tip="${tip}" style="--i:url(../assets/ui/${id}.webp);--q:#0000"><i></i><s>${n > 1 ? n : ''}</s></span>`;
/* 共用底：內容沒變就不重畫（按鈕才不會在手底下換掉），倒數與進度條每次更新 */
export class Pane extends Win {
  constructor(id, title, hud, x = null, y = null) {
    super(id, title, x, y); this.hud = hud; this.link = hud.link; this.w = hud.w; const b = this.body; b.addEventListener('pointerdown', () => { this.down = true; addEventListener('pointerup', () => setTimeout(() => { this.down = false; }), { once: true }); }); b.addEventListener('click', e => { const o = e.target.closest('[data-go]'); if (!o || o.disabled) return; const [k, ...a] = o.dataset.go.split(':'); o.blur(); this.go(k, a, e); });
    b.addEventListener('pointerover', e => { const o = e.target.closest('[data-tip]'); if (o) hud.tipAt(o, this.tips(...o.dataset.tip.split(':'))); }); b.addEventListener('pointerout', () => hud.tipAt(null));
  }
  get m() { return this.w.me; } get H() { return this.w.econ.hold; } get e() { return this.hud.me; }
  onshow(v) { if (!v) this.hud.tipAt(null); }
  draw() { this.key = null; this.paint(); }
  paint() {
    const w = this.w; if (!w.town) return; const key = [w.rev, w.townRev, lang(), w.day, ...this.sig()].join(); if (key !== this.key && !this.down) { this.key = key; const sc = [...this.body.querySelectorAll('[data-keep]')].map(o => [o.dataset.keep, o.scrollTop]); this.hud.tipAt(null); this.body.innerHTML = this.html(); for (const [k, v] of sc) { const o = this.body.querySelector(`[data-keep="${k}"]`); if (o) o.scrollTop = v; } if (this.el.style.left) { const r = this.el.getBoundingClientRect(); this.put(r.left, r.top); } }
    for (const o of this.body.querySelectorAll('[data-end]')) { const s = dur(+o.dataset.end - w.now); if (o.textContent !== s) o.textContent = s; } for (const o of this.body.querySelectorAll('[data-from]')) o.style.width = `${max(0, min(1, (w.now - o.dataset.from) / (o.dataset.to - o.dataset.from))) * 100}%`;
  }
  /* 價目：缺的標紅 */
  cost(c) { const m = this.m, o = []; if (c.coin) o.push(`<span class="${m.coin < c.coin ? 'bad' : ''}">${coins(c.coin)}</span>`); if (c.supply) o.push(`<span class="co ${m.supply < c.supply ? 'bad' : ''}" data-tip="item:supply">${c.supply}<i class="su"></i></span>`); for (const k in c.items || {}) { const h = count(m.bag, k); o.push(`<span class="ci ${h < c.items[k] ? 'bad' : ''}" data-tip="item:${k}"><i style="${url(k)}"></i>${h}/${c.items[k]}</span>`); } return `<div class="cost">${o.join('')}</div>`; }
  bar(t0, t1) { return `<div class="pb"><i data-from="${t0}" data-to="${t1}"></i><b data-end="${t1}"></b></div>`; }
  tips(k, id) {
    const D = this.H; if (k === 'item') { const [n, x] = item(id), q = this.w.econ.items[id]?.q; return `<h3 style="color:${color(q)}">${n}</h3><div>${x}</div>`; }
    if (k === 'threat') return `<h3>${hw('THREAT', id)}</h3><div>${hs('skill')}: ${hw('COUNTER', id)}</div>`;
    if (k === 'folk') { const f = D.folk[id], c = this.m.crew[id], [a, b] = hw('TRAIT', f.trait); return `<h3 style="color:${color(f.q)}">${hw('FOLK', id)}</h3><p><span>${t('q')[f.q]}</span><span>${c ? hs('lv')(c.lv) : ''}</span></p>${f.c.map(q => `<p class="ic"><i style="${url('c_' + q)}"></i><span>${hw('COUNTER', q)} · ${hw('THREAT', q)}</span></p>`).join('')}<p class="ic"><i style="${url('r_' + f.trait)}"></i><span>${a}: ${b}</span></p><p><span>${hs('tradeof')}: ${nameB(f.trade)}</span></p>${c ? `<div>${this.where(id)}</div>` : ''}`; } return '';
  }
  where(k) { const c = this.m.crew[k]; return H.away(this.m, k) ? hs('away') : c.post ? hs('at')(nameB(c.post)) : hs('idle'); }
}
/* 每一級的效果，一句話 */
function effect(D, b, l) {
  const d = D.builds[b], i = l - 1; if (b === 'barracks') return hs('fxcrew')(d.crew[i], d.party[i]); if (b === 'stable') return hs('fxride')(Math.round(d.speed[i] * 100)); if (b === 'store') return hs('fxcap')(d.cap[i]) + (l > 1 ? ` · ${hs(l > 2 ? 'fxstore3' : 'fxstore2')}` : ''); if (b === 'inn') return hs('fxinn')(l + 1); if (b === 'trade') return hs('fxtrade')(3 + l * 2, Math.round(d.pay[i] * 100));
  return hs('fxshop')(Math.round(D.shop.fast[i] * 100), D.shop.list[i], D.shop.bonus[i]) + (d.out?.[i] ? ` · ${hs('fxmill')(d.out[i])}` : '');
}
/* ── 地塊與建築 ── 左邊六塊地，右邊是選中那塊 */
export class Build extends Pane {
  constructor(hud) { super('build', 'w_build', hud, null, 70); this.i = 1; this.b = null; this.n = 5; }
  open(i) { const same = this.on && this.i === i; this.i = i; this.b = null; if (same) this.show(false); else if (this.on) this.draw(); else this.show(true); }
  near() { const p = this.w.layout.mine[this.i]; return Math.hypot(this.e.x - p.door[0], this.e.z + p.door[1]) < 4; }
  sig() { const w = this.w, m = this.m; return [this.i, this.b, this.n, this.near(), m.plots.map(p => p.up && w.now >= p.up.end), ready(w.econ, m.jobs.saw, w.now)]; }
  go(k, a) {
    const L = this.link, i = this.i, p = this.m.plots[i]; if (k === 'sel') { this.i = +a[0]; this.b = null; this.draw(); } else if (k === 'pick') { this.b = a[0]; this.draw(); } else if (k === 'claim') L.order('plot.open', { i }); else if (k === 'raise') L.order('build.up', { i, ...(p.b ? {} : { b: this.b }) }); else if (k === 'plan') L.order('plan.buy', { b: a[0], lv: +a[1] }); else if (k === 'done') L.order('build.done', { i }); else if (k === 'raze') this.hud.ask.open(hs('askraze')(nameB(p.b)), () => L.order('build.raze', { i }));
    else if (k === 'post') L.order('crew.post', { who: a[0], b: a[1] || null }); else if (k === 'hire') L.order('crew.hire', { who: a[0] }); else if (k === 'n') { this.n = max(1, min(200, this.n + +a[0])); this.draw(); } else if (k === 'mill') L.order('order.put', { id: 'supply', n: this.n }); else if (k === 'take') L.order('order.take', { st: a[0] }); else if (k === 'work') this.hud.work.open(a[0]); else if (k === 'shop') this.hud.trade.show(true);
  }
  html() {
    const w = this.w, m = this.m, D = this.H, i = this.i, p = m.plots[i], L = w.layout.mine[i], T = w.town, left = m.plots.map((q, j) => { const z = w.layout.mine[j].size, dn = q.up && w.now >= q.up.end; return `<button class="pl${j === i ? ' on' : ''}${q.open ? '' : ' no'}" data-go="sel:${j}"><i style="${url(q.b ? 'b_' + q.b : 'b_plan')}"></i><b>${q.b ? nameB(q.b) : hw('SIZES', z)}</b><small class="${dn ? 'good' : ''}">${dn ? hs('ready') : q.up ? hs('busy') : q.b ? hs('lv')(q.lv) : q.open ? hs('vacant') : hs('lock')}</small></button>`; }).join('');
    let r = ''; if (!p.open) { const c = D.plots[i], no = T.lv < c.hall; r = `<div class="hd"><i class="big" style="${url('b_plan')}"></i><div><h3>${hw('SIZES', L.size)}</h3><p class="wt">${hs('claimt')}</p></div></div>${no ? `<p class="wt bad">${hs('needhall')(c.hall)}</p>` : ''}<div class="kf">${this.cost(c)}${bt(hs('claim'), 'claim', no || H.lack(m, c))}</div>`; }
    else if (!p.b) r = this.choose(L.size); else r = this.built(p); return `<div class="kb"><nav>${left}</nav><div class="kd" data-keep="d">${r}</div></div>`;
  }
  head(b, lv, x = '') { const [n, s] = hw('BUILD', b); return `<div class="hd"><i class="big" style="${url('b_' + b)}"></i><div><h3>${n}${lv ? `<em>${hs('lv')(lv)}</em>` : ''}</h3><p class="wt">${s}</p>${x}</div></div>`; }
  step(b, to) {
    const D = this.H, m = this.m, d = D.builds[b].up[to - 1], T = this.w.town, plan = (m.plans[b] || 1) >= to, hall = T.lv >= to; return `<div class="up"><h4>${to === 1 ? hs('raise') : `${hs('next')} · ${hs('lv')(to)}`}<span>${hs('time')} ${dur(d.t * 1000)}</span></h4><p class="fx">${effect(D, b, to)}</p>${hall ? '' : `<p class="wt bad">${hs('needhall')(to)}</p>`}${plan ? '' : `<div class="kf"><span class="ci"><i style="${url('b_plan')}"></i>${hs('bpneed')(to)}</span>${this.cost({ coin: d.plan })}${bt(hs('bp'), `plan:${b}:${to}`, !hall || m.coin < d.plan)}</div>`}<div class="kf">${this.cost(d)}${bt(hs(to === 1 ? 'raise' : 'up'), 'raise', !plan || !hall || H.lack(m, d))}</div></div>`;
  }
  choose(z) { const D = this.H, m = this.m, l = Object.keys(D.builds).filter(b => D.builds[b].size === z), has = b => m.plots.some(q => q.b === b); if (!this.b || !l.includes(this.b)) this.b = l.find(b => !has(b)); return `<h4>${hs('pick')}<span>${hw('SIZES', z)}</span></h4><div class="bl">${l.map(b => `<button class="${this.b === b ? 'on' : ''}" data-go="pick:${b}" ${has(b) ? 'disabled' : ''}><i style="${url('b_' + b)}"></i><b>${nameB(b)}</b></button>`).join('')}</div>${this.b ? this.head(this.b, 0) + this.step(this.b, 1) : ''}`; }
  built(p) {
    const w = this.w, m = this.m, D = this.H, b = p.b, at = this.near(); let o = this.head(b, p.lv, p.lv ? `<p class="fx">${effect(D, b, p.lv)}</p>` : '');
    if (p.up) { const dn = w.now >= p.up.end; return o + `<div class="up"><h4>${hs(dn ? 'ready' : 'busy')} · ${hs('lv')(p.up.to)}</h4>${dn ? `<p class="wt good">${hs('done')}</p><div class="kf">${bt(hs('unveil'), 'done')}</div>` : this.bar(p.up.at, p.up.end)}</div>`; }
    if (b === 'inn') o += `<h4>${hs('guests')}</h4>${m.guests.length ? `<div class="gs">${m.guests.map(k => `<div>${face(k)}<b style="color:${color(D.folk[k].q)}">${hw('FOLK', k)}</b>${this.cost({ coin: H.fee(D, k) })}${bt(hs('hire'), 'hire:' + k, !at || m.hired === w.day || m.coin < H.fee(D, k), 'sm')}</div>`).join('')}</div>` : `<p class="wt">${hs('noguests')}</p>`}${m.hired === w.day ? `<p class="wt">${hs('hired')}</p>` : ''}`;
    if (b === 'lumber') o += this.mill(at); else if (b === 'trade') o += `<div class="kf">${bt(hs('shop'), 'shop', !at)}</div>`; else if (D.builds[b].st) { const q = Object.keys(w.econ.pros).find(k => w.econ.pros[k] === D.builds[b].st); o += `<div class="kf">${bt(hs('work'), 'work:' + q)}</div>`; }
    const who = Object.keys(m.crew).find(k => m.crew[k].post === b), l = Object.keys(m.crew).filter(k => !H.away(m, k) && k !== who).sort((x, y) => (D.folk[y].trade === b) - (D.folk[x].trade === b)); o += `<h4>${hs('post')}<span>${hs('bonus')}</span></h4><div class="ps">${who ? `${face(who, 'on' + (D.folk[who].trade === b ? ' star' : ''))}<b>${hw('FOLK', who)}</b>${bt(hs('recall'), 'post:' + who, false, 'sm')}` : `<span class="fc no"></span><b class="dimt">${hs('nobody')}</b>`}<span class="sep"></span>${l.map(k => face(k, D.folk[k].trade === b ? 'star' : '', `data-go="post:${k}:${b}"`)).join('')}</div>`;
    o += p.lv < 3 ? this.step(b, p.lv + 1) : `<p class="wt c">${hs('maxed')}</p>`; return o + `<div class="kf end">${bt(hs('raze'), 'raze', !at, 'dim sm')}</div>`;
  }
  mill(at) {
    const w = this.w, m = this.m, E = w.econ, r = E.recipes.supply, S = H.shopOf(this.H, m, 'saw'), l = m.jobs.saw || [], have = count(m.bag, 'timber'), rd = ready(E, l, w.now), out = Math.floor(this.n * (r.out + S.out) * S.bonus); return `<h4>${hs('mill')}<span>${hs('have')(`${have} ${item('timber')[0]}`)}</span></h4><div class="ml">${cell('timber', this.n)}<b>→</b>${cell('supply', out)}<span class="tm">${dur(this.n * r.order.t * S.fast * 1000)}</span><span class="sep"></span><button class="kn" data-go="n:-5">−</button><b>${this.n}</b><button class="kn" data-go="n:5">+</button>${bt(hs('order'), 'mill', !at || have < this.n || l.length >= E.orders.list + S.list, 'sm')}${rd ? bt(`${hs('collect')} ${rd}`, 'take:saw', !at && H.level(m, 'store') < 2, 'sm') : ''}</div>${l.map(j => `<div class="mj"><span>${item('timber')[0]} ×${j.n}</span><u><i data-from="${j.t0}" data-to="${ends(j)}"></i></u><em data-end="${ends(j)}"></em></div>`).join('')}`;
  }
}
/* ── 大廳 ── 捐獻箱與固定地點 */
export class Hall extends Pane {
  constructor(hud) { super('hallw', 'w_hall', hud, null, 80); }
  near() { const p = this.w.layout.hallDoor; return Math.hypot(this.e.x - p.x, this.e.z + p.n) < 6; }
  sig() { return [this.near()]; }
  go(k, a) { if (k === 'give') this.link.order('hall.give', { key: a[0], n: +a[1] }); else if (k === 'site') this.link.order('site.up', { k: a[0] }); }
  html() {
    const w = this.w, T = w.town, D = this.H, m = this.m, N = H.need(D, T), at = this.near(), ic = k => k === 'coin' ? 'coins' : k, G = hs('gifts'); let o = `<div class="hl"><div><div class="hd"><i class="big" style="${url('b_hall')}"></i><div><h3>${t('w_hall')}<em>${hs('lv')(T.lv)}</em></h3><p class="wt">${N ? hs('fund') : hs('hallmax')}</p></div></div>`;
    if (N) { o += `<h4>${hs('next')} · ${hs('lv')(T.lv + 1)}</h4><p class="fx">${G[T.lv + 1]}</p>${Object.keys(N).map(k => { const g = T.fund[k] || 0, have = k === 'coin' || k === 'supply' ? m[k] : count(m.bag, k), left = N[k] - g, some = k === 'coin' ? 1000 : k === 'supply' ? 20 : 1, n = min(left, have), show = v => k === 'coin' ? coins(v) : v; return `<div class="fd${left ? '' : ' full'}"><i style="${url(ic(k))}" data-tip="item:${k}"></i><div><p><b>${item(k)[0]}</b><span>${show(g)} / ${show(N[k])}</span></p><u><s style="width:${g / N[k] * 100}%"></s></u><small>${hs('have')(show(have))}</small></div>${left ? bt(`${hs('give')} ${show(some)}`, `give:${k}:${some}`, !at || !n, 'sm') + bt(hs('all'), `give:${k}:${max(1, n)}`, !at || !n, 'sm') : '<b class="ok">✓</b>'}</div>`; }).join('')}${at ? '' : `<p class="wt bad c">${hs('standhall')}</p>`}`; }
    o += `</div><div><h4>${hs('sites')}<span>${hs('sitefx')}</span></h4>${H.SITES.map(k => { const l = T.sites[k], c = D.sites.up[l + 1], on = T.work?.k === k; return `<div class="st2"><i class="big" style="${url('b_' + k)}"></i><div><h3>${hw('SITE', k)}<em>${hs('lv')(l)}</em></h3>${on ? this.bar(T.work.end - c.t * 1000, T.work.end) : c ? `${T.lv < l + 1 ? `<p class="wt bad">${hs('needhall')(l + 1)}</p>` : ''}<div class="kf">${this.cost(c)}${bt(hs('up'), 'site:' + k, T.work || T.lv < l + 1 || H.lack(m, c), 'sm')}</div>` : `<p class="wt">${hs('maxed')}</p>`}</div></div>`; }).join('')}</div></div>`; return o;
  }
}
/* 任務在地圖上的位置（百分比） */
const PIN = { wall: [50, 27], wagon: [48, 70], wolves: [17, 44], tower: [69, 33], rats: [47, 48], shaft: [18, 21], grave: [82, 57], bandit: [33, 57], bridge: [60, 82], sled: [33, 30], rune: [56, 13], troll: [72, 17], ship: [20, 73], border: [86, 40], field: [76, 88], tree: [88, 74] };
/* ── 任務桌 ── 地圖插旗、挑人、看威脅與成功率；第二頁進行中，第三頁追隨者 */
export class Quest extends Pane {
  constructor(hud) { super('quest', 'w_quest', hud, null, 56); this.tab = 'board'; this.id = null; this.crew = []; }
  open(tab) { const same = this.on && (!tab || this.tab === tab); if (tab) this.tab = tab; if (same) this.show(false); else if (this.on) this.draw(); else this.show(true); }
  near() { const p = this.w.layout.table; return Math.hypot(this.e.x - p.x, this.e.z + p.n) < 4.2; }
  sig() { return [this.tab, this.id, this.crew, this.near(), this.m.runs.filter(r => this.w.now >= r.end).length]; }
  go(k, a) {
    const m = this.m, q = this.H.quests[this.id]; if (k === 'tab') this.tab = a[0]; else if (k === 'q') { this.id = a[0]; this.crew = []; } else if (k === 'add') { const c = a[0]; if (this.crew.includes(c)) this.crew = this.crew.filter(x => x !== c); else { if (this.crew.length >= q.size) this.crew.pop(); this.crew.push(c); } } else if (k === 'send') { this.link.order('quest.go', { id: this.id, crew: this.crew }); this.crew = []; return; } else if (k === 'chest') { this.link.order('quest.open', { i: +a[0] }); return; } else if (k === 'recall') { this.link.order('crew.post', { who: a[0], b: null }); return; } this.draw();
  }
  html() {
    const m = this.m, D = this.H, w = this.w, rd = m.runs.filter(r => w.now >= r.end).length, tab = (k, n) => `<button class="tb${this.tab === k ? ' on' : ''}" data-go="tab:${k}">${hs(k)}${n ? `<em>${n}</em>` : ''}</button>`; return `<div class="qw"><nav>${tab('board')}${tab('runs', rd)}${tab('folk')}<span>${hs('slots')(m.runs.length, H.partyMax(D, m))} · ${hs('limit')(Object.keys(m.crew).length, H.crewMax(D, m))}</span></nav>${this[this.tab]()}${this.tab !== 'folk' && !this.near() ? `<p class="wt bad c">${hs('stand')}</p>` : ''}</div>`;
  }
  rewards(q) { return `<div class="rw">${cell('coins', 0, 'item:coin')}<b>${coins(q.coin)}</b>${q.supply ? cell('supply', q.supply) : ''}${Object.entries(q.items).map(([k, n]) => cell(k, n)).join('')}${q.decor ? cell('d_' + q.decor, 0) : ''}${q.folk && !this.m.crew[q.folk] ? face(q.folk) : ''}</div>`; }
  board() {
    const m = this.m, D = this.H; if (!m.board.includes(this.id)) { this.id = m.board[0]; this.crew = []; } this.crew = this.crew.filter(k => !H.away(m, k)); const q = D.quests[this.id], pins = m.board.map(k => `<button class="pin${k === this.id ? ' on' : ''}" data-go="q:${k}" style="left:${PIN[k][0]}%;top:${PIN[k][1]}%"><i></i><em>${D.quests[k].lv}</em><b>${hw('QUEST', k)[0]}</b></button>`).join(''); if (!q) return `<div class="qb"><div class="mp"></div></div>`;
    const met = H.met(D, m, this.id, this.crew), p = H.odds(D, m, this.id, this.crew), full = m.runs.length >= H.partyMax(D, m), slots = Array.from({ length: q.size }, (_, i) => this.crew[i] ? face(this.crew[i], 'on', `data-go="add:${this.crew[i]}"`) : '<span class="fc no"></span>').join('');
    const l = Object.keys(m.crew).sort((a, b) => H.away(m, a) - H.away(m, b) || D.folk[b].c.some(c => q.th.includes(c)) - D.folk[a].c.some(c => q.th.includes(c)) || m.crew[b].lv - m.crew[a].lv); return `<div class="qb"><div><div class="mp">${pins}</div><div class="cr">${l.map(k => { const aw = H.away(m, k), hit = D.folk[k].c.filter(c => q.th.includes(c)); return `<div class="cc${aw ? ' aw' : ''}${this.crew.includes(k) ? ' in' : ''}">${face(k, '', aw ? '' : `data-go="add:${k}"`)}<em>${m.crew[k].lv}</em>${hit.map(c => `<i style="${url('c_' + c)}"></i>`).join('')}</div>`; }).join('')}</div></div>
      <div class="qd"><i class="art" style="${url('q_' + this.id)}"></i><h3>${hw('QUEST', this.id)[0]}<em>${hs('lv')(q.lv)}</em></h3><p class="wt">${hw('QUEST', this.id)[1]}</p><h4>${hs('threat')}<span>${dur(H.lasts(D, this.id, this.crew) * 1000)}</span></h4><div class="th">${q.th.map((k, i) => `<span class="${met[i] ? 'met' : ''}" data-tip="threat:${k}"><i style="${url('t_' + k)}"></i>${met[i] ? '<b>✓</b>' : ''}</span>`).join('')}</div><h4>${hs('party')}<span>${hs('addone')}</span></h4><div class="pt2">${slots}<div class="od ${p >= 80 ? 'good' : p >= 50 ? 'mid' : 'low'}"><b>${this.crew.length ? p : 0}%</b><small>${hs('chance')}</small></div></div><h4>${hs('reward')}</h4>${this.rewards(q)}<div class="kf end">${bt(hs('send'), 'send', !this.crew.length || !this.near() || full)}</div></div></div>`;
  }
  runs() { const m = this.m, D = this.H, now = this.w.now; return `<div class="rn" data-keep="r">${m.runs.length ? m.runs.map((r, i) => { const dn = now >= r.end; return `<div class="${dn ? 'dn' : ''}"><i class="art" style="${url('q_' + r.id)}"></i><div><h3>${hw('QUEST', r.id)[0]}<em>${r.p}%</em></h3><div class="fcs">${r.crew.map(k => face(k)).join('')}${this.rewards(D.quests[r.id])}</div>${dn ? `<div class="kf"><b class="good">${hs('back')}</b>${bt(hs('open'), 'chest:' + i, !this.near())}</div>` : this.bar(r.t0, r.end)}</div></div>`; }).join('') : `<p class="wt c">${hs('norun')}</p>`}</div>`; }
  folk() { const m = this.m, D = this.H; return `<div class="fl" data-keep="c">${Object.keys(m.crew).sort((a, b) => D.folk[b].q - D.folk[a].q || m.crew[b].lv - m.crew[a].lv).map(k => { const f = D.folk[k], c = m.crew[k]; return `<div>${face(k)}<div><h3 style="color:${color(f.q)}">${hw('FOLK', k)}<em>${hs('lv')(c.lv)}</em></h3><u><s style="width:${c.lv >= D.cap ? 100 : c.xp / (D.xp * c.lv) * 100}%"></s></u><p>${f.c.map(q => `<i style="${url('c_' + q)}" data-tip="threat:${q}"></i>`).join('')}<i style="${url('r_' + f.trait)}" data-tip="folk:${k}"></i><span>${this.where(k)}</span>${c.post ? bt(hs('recall'), 'recall:' + k, false, 'sm') : ''}</p></div></div>`; }).join('')}</div>`; }
}
/* ── 買賣 ── 訪客或自家交易站，看站在誰面前 */
export class Trade extends Pane {
  constructor(hud) { super('trade', 'w_trade', hud, null, 90); }
  sig() { const w = this.w, d = H.desk(w, this.e, this.m); return [!!d, d?.pay, this.atGuest()]; }
  atGuest() { const p = this.w.layout.guest; return Math.hypot(this.e.x - p.x, this.e.z + p.n) < 4; }
  go(k, a, e) { const L = this.link; if (k === 'sell') L.order('shop.sell', { slot: +a[0] }); else if (k === 'buy') L.order('shop.buy', { i: +a[0], id: a[1], n: +a[2] }); else if (k === 'help') L.order('guest.help'); }
  tips(k, id, n) { if (k !== 'sell') return super.tips(k, id); const [a, x] = item(id), d = H.desk(this.w, this.e, this.m); return `<h3 style="color:${color(this.w.econ.items[id].q)}">${a}</h3><div>${x}</div>${d ? `<p class="hint"><span>${coins(H.worth(this.w.econ, id, +n, d.pay))}</span></p>` : ''}`; }
  html() {
    const w = this.w, m = this.m, D = this.H, v = w.town.visit, g = this.atGuest() && v, d = H.desk(w, this.e, m), who = g ? hw('VISIT', v.k) : hw('BUILD', 'trade'), hd = `<div class="hd">${g ? `<span class="fc huge"><i style="${url('w_v_' + v.k)}"></i></span>` : `<i class="big" style="${url('b_trade')}"></i>`}<div><h3>${who[0]}</h3><p class="wt">${who[1]}</p></div></div>`;
    if (g && v.ask) { const [id, n] = v.ask, V = D.visits[v.k], did = m.met === w.day; return `<div class="td one">${hd}${did ? `<p class="wt c">${hs('thanks')}</p>` : `<p class="wt c big2">${hs('asks')(n, item(id)[0])}</p><h4>${hs('reward')}</h4><div class="rw">${cell('coins', 0, 'item:coin')}<b>${coins(V.coin)}</b>${cell('supply', V.supply)}${cell('d_' + V.decor, 0)}</div><div class="kf end">${this.cost({ items: { [id]: n } })}${bt(hs('help'), 'help', count(m.bag, id) < n)}</div>`}</div>`; }
    if (!d) return `<div class="td one">${hd}<p class="wt bad c">${hs('standtrade')}</p></div>`;
    return `<div class="td">${hd}<div class="t2"><div><h4>${hs('forsale')}</h4>${d.goods.map((q, i) => `<div class="gd${q.n ? '' : ' out'}">${cell(q.id, q.n)}<div><b style="color:${color(w.econ.items[q.id].q)}">${item(q.id)[0]}</b>${q.n ? coins(q.p) : `<small>${hs('soldout')}</small>`}</div>${q.n ? bt(hs('buy1'), `buy:${i}:${q.id}:1`, m.coin < q.p, 'sm') + bt(hs('buyn'), `buy:${i}:${q.id}:${q.n}`, m.coin < q.p * q.n, 'sm') : ''}</div>`).join('')}</div><div><h4>${hs('yours')}<span>${hs('sellhint')}</span></h4><div class="bg">${m.bag.map((q, i) => q ? `<button class="cell has" data-go="sell:${i}" data-tip="sell:${q.id}:${q.n}" style="--i:url(../assets/ui/${q.id}.webp);--q:${w.econ.items[q.id].q > 1 ? color(w.econ.items[q.id].q) : '#0000'}"><i></i><s>${q.n > 1 ? q.n : ''}</s></button>` : '<span class="cell"></span>').join('')}</div><div class="money">${coins(m.coin)}</div></div></div></div>`;
  }
}
/* ── 擺設 ── 目錄；擺的動作在 Placer */
export class Decor extends Pane {
  constructor(hud, place) { super('decor', 'w_decor', hud, 22, 170); this.place = place; }
  sig() { return []; }
  go(k, a) { if (k === 'buy') this.link.order('decor.buy', { id: a[0] }); else if (k === 'set') this.place.start(a[0]); }
  onshow(v) { super.onshow(v); if (!v) this.place.stop(); }
  html() { const m = this.m, D = this.H, T = this.w.town, F = hs('from'); return `<p class="wt">${hs('dmove')}</p><div class="dc" data-keep="g">${Object.keys(D.decor).map(k => { const d = D.decor[k], n = m.decor.own[k] || 0, lk = !d.from && T.lv < d.hall; return `<div class="${n ? 'has' : ''}${lk ? ' lk' : ''}"><i style="${url('d_' + k)}"></i><b>${hw('DECOR', k)}</b><small>${lk ? hs('needhall')(d.hall) : n ? hs('own')(n) : d.from ? F[d.from] : ''}</small>${d.from || lk ? '' : this.cost(d)}<div>${n ? bt(hs('set'), 'set:' + k, false, 'sm') : ''}${d.from || lk ? '' : bt(hs('buy'), 'buy:' + k, H.lack(m, d), 'sm dim')}</div></div>`; }).join('')}</div><p class="wt c">${hs('placed')(m.decor.set.length, 80)}</p>`; }
}
/* 擺設模式：拿在手上跟著滑鼠；沒拿東西時，點已擺好的可以搬、右鍵收起來 */
export class Placer {
  constructor(hud) { this.hud = hud; this.q = null; this.yaw = 0; this.tip = el('div', '', ''); this.tip.id = 'phint'; this.tip.hidden = true; document.querySelector('#hud').append(this.tip); }
  get yard() { return this.hud.yard; }
  start(id, i) { const w = this.hud.w, o = i === undefined ? null : w.me.decor.set[i]; if (o) this.yaw = o.yaw; else if (!this.q) this.yaw = Math.round((this.hud.me.yaw + Math.PI) / .2618) * .2618; this.q = { id: o ? o.id : id, i }; this.yard.hidden(i); this.yard.ghost(this.q.id); this.hud.decor.el.classList.add('faded'); this.tip.innerHTML = hs('dhint'); this.tip.hidden = false; }
  stop() { if (!this.q) return false; this.q = null; this.yard.ghost(null); this.yard.hidden(undefined); this.tip.hidden = true; this.hud.decor.el.classList.remove('faded'); return true; }
  turn(d) { this.yaw += d * .2618; }
  /* 指到哪一件擺好的 */
  over(mx, my) { const w = this.hud.w, p = this.yard.aim(mx, my); if (!p) return -1; let b = -1, bd = 9; w.me.decor.set.forEach((q, i) => { const d = Math.hypot(q.x - p.x, q.n - p.n) - Math.max(.55, w.layout.reach(q.id)); if (d < .25 && d < bd) { bd = d; b = i; } }); return b; }
  click(x, y, button, more) {
    if (this.q) { if (button === 2) { this.stop(); return true; } const p = this.yard.aim(x, y); if (!p) return true; const { id, i } = this.q, L = this.hud.link, no = this.why; if (no) { this.hud.fail(no); return true; } L.order('decor.put', { ...p, yaw: Math.atan2(Math.sin(this.yaw), Math.cos(this.yaw)), ...(i === undefined ? { id } : { i }) }); if (!(more && i === undefined && this.hud.w.me.decor.own[id] > 1)) this.stop(); return true; }
    if (!this.hud.decor.on) return false; const i = this.over(x, y); if (i < 0) return false; if (button === 2) this.hud.link.order('decor.take', { i }); else this.start(null, i); return true;
  }
  update(mx, my) { if (!this.q) return; const p = mx < 0 ? null : this.yard.aim(mx, my); this.why = this.yard.hold(p && { ...p, yaw: this.yaw, i: this.q.i }, this.hud.me); }
}
/* ── 開箱 ── */
export class Chest extends Pane {
  constructor(hud) { super('chest', 'w_quest', hud, null, null); }
  sig() { return [this.r?.quest]; }
  go() { this.show(false); }
  open(r) { this.r = r; this.show(false); this.el.style.left = ''; this.show(true); }
  html() { const r = this.r, m = this.m; if (!r) return ''; let i = 0; const a = h => `<div style="animation-delay:${.25 + i++ * .16}s">${h}</div>`, up = Object.fromEntries(r.lv); return `<div class="ch2 ${r.ok ? 'won' : 'lost'}"><i class="art" style="${url('q_' + r.quest)}"></i><i class="box" style="${url(r.ok ? 'chest_open' : 'chest')}"></i><h2>${hs(r.ok ? 'won' : 'lost')}</h2><p class="wt c">${r.ok ? hw('QUEST', r.quest)[0] : hs('lostx')}</p><div class="gets">${r.ok ? [r.coin && a(cell('coins', 0, 'item:coin') + `<b>${coins(r.coin)}</b>`), r.supply && a(cell('supply', r.supply) + `<b>${t('supply')}</b>`), ...Object.entries(r.items).map(([k, n]) => a(cell(k, n) + `<b>${item(k)[0]}</b>`)), r.decor && a(cell('d_' + r.decor, 0) + `<b>${hw('DECOR', r.decor)}</b>`), r.folk && a(face(r.folk) + `<b>${hs('joined')(hw('FOLK', r.folk))}</b>`)].filter(Boolean).join('') : ''}${a(`<b class="xp">+${r.xp} ${hs('xp')}</b>`)}${Object.keys(up).map(k => a(face(k) + `<b class="good">${hs('lvup')(hw('FOLK', k), up[k])}</b>`)).join('')}</div><div class="kf end">${bt(t('ok'), 'ok')}</div></div>`; }
}
