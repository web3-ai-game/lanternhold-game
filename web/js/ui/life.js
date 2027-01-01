/* M5 市集與鄰居的視窗：拍賣行、信箱、商隊、聊天，還有頭上的對話泡泡。只讀狀態、只送指令 */
import { item, lang, hw, ls } from './i18n.js';
import { count } from '../sim/bag.js';
import { atHouse, atPost, ref, feeOf, floorBid } from '../sim/mart.js';
import { LINE, NAME } from './lifewords.js';
import { Pane, color, url } from './keep.js';
import { el } from './win.js';
import { coins } from './bag.js';
const { max, min, round, ceil, hypot } = Math, $ = q => document.querySelector(q), PAGE = 40;
const bt = (label, go, off, cls = 'sm') => `<button class="bt ${cls}" data-go="${go}" ${off ? 'disabled' : ''}>${label}</button>`, ic = (id, n) => `<span class="cell has" data-tip="item:${id}" style="--i:url(../assets/ui/${id}.webp);--q:#0000"><i></i><s>${n > 1 ? n : ''}</s></span>`;
export const who = id => NAME[id] ? hw('NAME', id) : id === 'player' ? ls('you') : id;
const kinds = E => { const o = {}; for (const k in E.nodes) o[E.nodes[k].item] = E.nodes[k].on === 'herb' ? 'herb' : 'ore'; for (const k of ['iron_bar', 'silver_bar', 'steel', 'gem', 'coal']) o[k] = 'ore'; for (const k of ['silverfin', 'icepike', 'lanternfish', 'idol', 'boot']) o[k] = 'fish'; for (const k in E.recipes) o[k] ||= 'made'; return o; };
/* ── 拍賣行 ── 瀏覽、上架、自己的 */
export class Mart extends Pane {
  constructor(hud) { super('mart', 'w_mart', hud, null, 78); this.tab = 't_buy'; this.cat = 'c_all'; this.sort = 's_unit'; this.page = 0; this.f = { slot: null, n: 1, bid: 0, buy: 0, h: 24 }; this.K = kinds(this.w.econ); this.body.addEventListener('input', e => this.typed(e.target)); this.body.addEventListener('keydown', e => { if (e.key === 'Escape') { e.stopPropagation(); e.target.blur(); } }); }
  sig() { return [this.w.martRev, this.tab, this.cat, this.sort, this.page, this.f.slot, this.f.h, atHouse(this.w, this.e)]; }
  mine() { return this.w.mart.lots.filter(l => l.by === 'player'); }
  go(k, a) {
    const L = this.link, w = this.w, f = this.f, lot = () => w.mart.lots.find(l => l.id === +a[0]), sure = (key, l, amt, fn) => { this.hud.ask.open('', fn); this.hud.ask.p.innerHTML = `${ls(key)(item(l.item)[0], l.n)}<span class="sum">${coins(amt)}</span>`; };
    if (k === 'tab') { this.tab = a[0]; this.page = 0; } else if (k === 'cat') { this.cat = a[0]; this.page = 0; } else if (k === 'sort') { this.sort = a[0]; this.page = 0; } else if (k === 'pg') this.page += +a[0]; else if (k === 'h') f.h = +a[0];
    else if (k === 'buy') { const l = lot(); if (l) sure('askbuy', l, l.buy, () => L.order('ah.buy', { id: l.id })); return; } else if (k === 'bid') { const l = lot(); if (!l) return; const amt = floorBid(w.econ, l); sure('askbid', l, amt, () => L.order('ah.bid', { id: l.id, amt })); return; } else if (k === 'cancel') { L.order('ah.cancel', { id: +a[0] }); return; }
    else if (k === 'slot') { const q = this.m.bag[+a[0]]; if (!q) return; f.slot = +a[0]; f.id = q.id; f.n = q.n; this.price(); } else if (k === 'post') { const q = this.m.bag[f.slot]; if (!q || q.id !== f.id) return; L.order('ah.list', { slot: f.slot, n: f.n, h: f.h, ...(f.buy ? { buy: f.buy } : {}), ...(f.bid ? { bid: f.bid } : {}) }); this.sent = [f.id, f.n]; f.slot = null; }
    this.draw();
  }
  price() { const f = this.f, u = ref(this.w, f.id); f.buy = max(1, round(u * f.n)); f.bid = max(1, round(f.buy * .8)); }
  /* 打字：只改表單，不重畫，游標才不會跑掉 */
  typed(o) { const f = this.f, k = o.dataset.f; if (!k) return; const v = max(0, parseInt(o.value.replace(/\D/g, '') || '0', 10)); if (k === 'n') { const q = this.m.bag[f.slot]; f.n = min(q?.n || 1, max(1, v)); if (v && v !== f.n) o.value = f.n; this.price(); for (const p of ['bid', 'buy']) this.fill(p); } else { const p = k.slice(0, 3), g = [...this.body.querySelectorAll(`[data-f^="${p}"]`)].map(i => +i.value.replace(/\D/g, '') || 0); f[p] = min(9e8, g[0] * 1e4 + g[1] * 100 + g[2]); } this.foot(); }
  fill(p) { const v = this.f[p], g = [Math.floor(v / 1e4), Math.floor(v / 100) % 100, v % 100]; this.body.querySelectorAll(`[data-f^="${p}"]`).forEach((i, j) => { i.value = g[j]; }); }
  foot() { const f = this.f, o = $('#mart .fee'); if (!o) return; const fee = feeOf(this.w.econ, f.id, f.n, f.h), bad = !(f.bid || f.buy) || f.buy && f.bid > f.buy; o.innerHTML = coins(fee); o.classList.toggle('bad', this.m.coin < fee); const each = $('#mart .unit'); each.innerHTML = f.buy ? `${coins(round(f.buy / f.n))} ${ls('each')}` : ls('nobuy'); $('#mart [data-go=post]').disabled = bad || this.m.coin < fee || !atHouse(this.w, this.e); }
  paint() { const k = this.key; super.paint(); if (k !== this.key && this.tab === 't_sell' && this.f.slot !== null) this.foot(); }
  tips(k, id, a) { if (k !== 'item') return super.tips(k, id); const [n, x] = item(id), q = this.w.econ.items[id].q; return `<h3 style="color:${color(q)}">${n}</h3><div>${x}</div><p class="hint"><span>${ls('going')}</span><span>${coins(round(ref(this.w, id)))}</span></p>`; }
  html() {
    const near = atHouse(this.w, this.e), n = this.mine().length, tab = (k, c) => `<button class="tb${this.tab === k ? ' on' : ''}" data-go="tab:${k}">${ls(k)}${c ? `<em>${c}</em>` : ''}</button>`;
    if (this.f.slot !== null && this.m.bag[this.f.slot]?.id !== this.f.id) this.f.slot = null; return `<div class="ah"><nav>${tab('t_buy')}${tab('t_sell')}${tab('t_mine', n)}<span>${coins(this.m.coin)}</span></nav>${this[this.tab](near)}${near ? '' : `<p class="wt bad c">${ls('stand')}</p>`}</div>`;
  }
  row(l, near, own) {
    const w = this.w, m = this.m, mine = l.by === 'player', top = l.top?.who === 'player', bid = floorBid(w.econ, l), q = w.econ.items[l.item].q; return `<div class="lot${mine ? ' me' : ''}">${ic(l.item, l.n)}<b style="color:${color(q)}">${item(l.item)[0]}${l.n > 1 ? ` ×${l.n}` : ''}</b><span>${own ? l.top ? ls('bids') : ls('nobid') : mine ? ls('own') : who(l.by)}</span><time data-end="${l.end}"></time><div>${coins(l.top ? l.top.amt : l.bid)}${top ? `<small class="good">${ls('top')}</small>` : `<small>${coins(ceil((l.top ? l.top.amt : l.bid) / l.n))} ${ls('each')}</small>`}</div>${own ? '' : bt(ls('bid'), `bid:${l.id}`, !near || mine || top || m.coin < bid)}<div>${l.buy ? `${coins(l.buy)}<small>${coins(ceil(l.buy / l.n))} ${ls('each')}</small>` : `<small>${ls('nobuy')}</small>`}</div>${own ? bt(ls('cancel'), `cancel:${l.id}`, !near || l.top) : bt(ls('buy'), `buy:${l.id}`, !near || mine || !l.buy || m.coin < l.buy)}</div>`;
  }
  head(own) { return `<div class="lot hdr"><i></i><b>${ls('h_item')}</b><span>${own ? '' : ls('h_who')}</span><time>${ls('h_left')}</time><div>${ls('h_bid')}</div>${own ? '' : '<i></i>'}<div>${ls('h_buy')}</div><i></i></div>`; }
  t_buy(near) {
    const unit = l => (l.buy || l.bid * 1.0001) / l.n, by = { s_unit: (a, b) => unit(a) - unit(b), s_end: (a, b) => a.end - b.end, s_name: (a, b) => item(a.item)[0].localeCompare(item(b.item)[0], lang()) || unit(a) - unit(b) }, all = this.w.mart.lots.filter(l => this.cat === 'c_all' || 'c_' + (this.K[l.item] || 'etc') === this.cat).sort((a, b) => by[this.sort](a, b) || a.id - b.id), pages = max(1, ceil(all.length / PAGE)); this.page = min(pages - 1, max(0, this.page)); const l = all.slice(this.page * PAGE, (this.page + 1) * PAGE), chip = (k, on, go) => `<button class="chp${on ? ' on' : ''}" data-go="${go}:${k}">${ls(k)}</button>`;
    return `<div class="fil"><div>${['c_all', 'c_ore', 'c_herb', 'c_fish', 'c_made', 'c_etc'].map(k => chip(k, this.cat === k, 'cat')).join('')}</div><div>${['s_unit', 's_end', 's_name'].map(k => chip(k, this.sort === k, 'sort')).join('')}</div></div>${this.head()}<div class="lots" data-keep="lots">${l.map(q => this.row(q, near)).join('') || `<p class="wt c">${ls('none')}</p>`}</div><div class="kf"><span class="wt">${ls('lots')(all.length)}</span>${pages > 1 ? `<div class="pgs">${bt('‹', 'pg:-1', !this.page)}<b>${this.page + 1} / ${pages}</b>${bt('›', 'pg:1', this.page >= pages - 1)}</div>` : ''}</div>`;
  }
  t_mine(near) { const l = this.mine().sort((a, b) => a.end - b.end); return `<div class="own">${this.head(true)}<div class="lots" data-keep="mine">${l.map(q => this.row(q, near, true)).join('') || `<p class="wt c">${ls('none')}</p>`}</div></div><div class="kf"><span class="wt">${ls('mylots')(l.length, this.w.econ.life.mart.most)}</span></div>`; }
  t_sell() {
    const m = this.m, f = this.f, q = f.slot === null ? null : m.bag[f.slot], w = this.w, cash = k => { const v = f[k], g = [Math.floor(v / 1e4), Math.floor(v / 100) % 100, v % 100]; return `<span class="cash">${['g', 's', 'c'].map((c, i) => `<input data-f="${k}${c}" inputmode="numeric" maxlength="${i ? 2 : 5}" value="${g[i]}" aria-label="${ls(k === 'bid' ? 'start' : 'buyout')} ${c}"><i class="c${c}"></i>`).join('')}</span>`; }; if (q) f.n = min(f.n, q.n);
    return `<div class="t2"><div class="fm">${q ? `<div class="hd">${ic(f.id, f.n)}<div><h3 style="color:${color(w.econ.items[f.id].q)}">${item(f.id)[0]}</h3><p class="wt">${ls('going')} ${coins(round(ref(w, f.id)))} ${ls('each')}</p></div></div><label><b>${ls('count')}</b><span class="cash"><input data-f="n" inputmode="numeric" maxlength="4" value="${f.n}"><em>/ ${q.n}</em></span></label><label><b>${ls('start')}</b>${cash('bid')}</label><label><b>${ls('buyout')}</b>${cash('buy')}</label><p class="wt"><span class="unit"></span> · ${ls('buyx')}</p><div class="hrs"><b>${ls('hours')}</b>${[12, 24, 48].map(h => `<button class="chp${f.h === h ? ' on' : ''}" data-go="h:${h}">${ls('hr')(h)}</button>`).join('')}</div><div class="kf"><span>${ls('fee')} <span class="fee"></span></span>${bt(ls('post'), 'post', false, '')}</div><p class="wt">${ls('feex')}</p>` : `<p class="wt c big2">${ls('pick')}</p>`}</div><div class="bg">${m.bag.map((b, i) => b ? `<button class="cell has${i === f.slot ? ' held' : ''}" data-go="slot:${i}" data-tip="item:${b.id}" aria-label="${item(b.id)[0]} ${b.n}" style="--i:url(../assets/ui/${b.id}.webp);--q:${w.econ.items[b.id].q > 1 ? color(w.econ.items[b.id].q) : '#0000'}"><i></i><s>${b.n > 1 ? b.n : ''}</s></button>` : '<span class="cell"></span>').join('')}</div></div>`;
  }
}
/* ── 信箱 ── */
export const subject = q => ls('m_' + q.k)(item(q.what || q.item)[0], q.count || q.n);
export class Mail extends Pane {
  constructor(hud) { super('mail', 'w_mail', hud, null, 96); }
  sig() { return [atPost(this.w, this.e)]; }
  go(k, a) { if (k === 'all') this.link.order('mail.all'); else this.link.order('mail.take', { id: +a[0] }); }
  html() { const l = [...this.m.mail].reverse(), near = atPost(this.w, this.e), sub = q => q.k === 'sold' ? ls('m_soldx')(who(q.from), coins(q.tax || 0)) : q.k === 'won' ? ls('m_wonx')(who(q.from), coins(q.paid || 0)) : ls(`m_${q.k}x`); return `<div class="mlb"><div class="lots" data-keep="ml">${l.map(q => `<div class="lt2">${q.item ? ic(q.item, q.n) : ic('coins', 0).replace('data-tip="item:coins"', '')}<div><b>${subject(q)}</b><small>${sub(q)}</small></div>${q.coin ? `<span>${coins(q.coin)}</span>` : ''}${bt(ls('m_take'), `take:${q.id}`, !near)}</div>`).join('') || `<p class="wt c big2">${ls('m_none')}</p>`}</div><div class="kf"><span class="money">${coins(this.m.coin)}</span>${bt(ls('m_all'), 'all', !near || !l.length, '')}</div>${near ? '' : `<p class="wt bad c">${ls('standm')}</p>`}</div>`; }
}
/* ── 商隊 ── */
export class Van extends Pane {
  constructor(hud) { super('van', 'w_van', hud, null, 96); }
  near() { const p = this.w.layout.mart.van; return hypot(this.e.x - p.x, this.e.z + p.n) < this.w.econ.life.mart.reach; }
  sig() { return [this.w.martRev, this.near()]; }
  go(k, a) { this.link.order('van.sell', { i: +a[0], id: a[1], n: +a[2] }); }
  html() { const m = this.m, near = this.near(); return `<div class="mlb"><p class="wt">${ls('v_x')}</p><div class="lots" data-keep="van">${(this.w.mart.van || []).map((q, i) => { const h = count(m.bag, q.id), left = q.n - q.got; return `<div class="lt2">${ic(q.id, 0)}<div><b style="color:${color(this.w.econ.items[q.id].q)}">${item(q.id)[0]}</b><small>${left ? ls('v_got')(q.got, q.n) : ls('v_full')} · ${ls('v_have')(h)}</small></div><span>${coins(q.p)}</span>${bt(ls('v_one'), `s:${i}:${q.id}:1`, !near || !left || !h)}${bt(ls('v_all'), `s:${i}:${q.id}:${max(1, min(200, h, left))}`, !near || !left || !h)}</div>`; }).join('') || `<p class="wt c">${ls('none')}</p>`}</div><div class="money">${coins(m.coin)}</div>${near ? '' : `<p class="wt bad c">${ls('standv')}</p>`}</div>`; }
}
/* ── 聊天 ── 靠近按 F。台詞照規則那邊的代號翻出來 */
export const line = k => LINE[k] ? hw('LINE', k) : '';
export class Talk extends Pane {
  constructor(hud) { super('talk', 'w_talk', hud, 24, 250); this.id = null; this.log = []; this.last = {}; this.met = {}; this.body.setAttribute('aria-live', 'polite'); }
  open(id) { if (this.hud.errands.sign(id) !== '') this.link.order('errand.meet', { to: id }); if (this.id !== id) { this.log = this.log.filter(q => q[0] === id || q[2] === id); this.id = id; } this.show(true); this.draw(); if (!(performance.now() - this.met[id] < 60000)) { this.met[id] = performance.now(); this.say('hi.' + Math.floor(Math.random() * 6)); } }
  say(k) { if (performance.now() - (this.sent || -1e4) < 950) return; this.sent = performance.now(); this.link.order('say', { line: k, to: this.id }); }
  hear(e) { if (e.who !== 'player' && e.id !== 'player') return; this.log.push([e.id, e.line, e.who]); while (this.log.length > 24) this.log.shift(); if (e.id !== 'player') this.last[e.id] = e.line; }
  next() { const q = /^c\.(\d+)\.(\d+)$/.exec(this.last[this.id] || ''), k = q && `c.${q[1]}.${+q[2] + 1}`; return k && LINE[k] ? k : null; }
  sig() { return [JSON.stringify(this.hud.errands.of(this.id)), this.m.bag.reduce((s, q) => s + (q ? q.n : 0), 0), this.id, this.log.length, this.log[this.log.length - 1], this.next()]; }
  go(k, a) { if (k === 'take' || k === 'give') this.link.order('errand.' + k, { id: +a[0] }); else if (k === 'chat') this.say('chat'); else if (k === 'more') { const n = this.next(); if (n) { this.say(n); this.last[this.id] = null; } } else if (k === 'bye') { this.say('bye'); this.show(false); return; } else this.say('ask.' + k[3]); this.draw(); }
  paint() { if (this.id) { const o = this.w.ents.get(this.id); if (!o || hypot(o.x - this.e.x, o.z - this.e.z) > 11 || Math.abs(o.y - this.e.y) > 3) { this.show(false); return; } } super.paint(); }
  html() { const r = this.w.econ.life.roster.find(q => q.id === this.id), l = this.log.filter(q => q[0] === this.id || q[2] === this.id).slice(-4), b = (k, go) => bt(ls(k), go, false, ''); return `<div class="tk"><div class="hd"><i class="big" style="${url('p_' + r.pro)}"></i><div><h3>${who(r.id)}</h3><p class="wt">${hw('JOBS', r.job)} · ${ls('k_lives')(r.house + 1)}</p></div></div>${this.hud.errands.card(r.id)}<div class="say">${l.map(([id, k]) => `<p class="${id === 'player' ? 'me' : ''}">${line(k)}</p>`).join('')}</div><div class="ks">${this.next() ? b('k_more', 'more') : b('k_chat', 'chat')}${b('k_ask0', 'ask0')}${b('k_ask2', 'ask2')}${b('k_ask1', 'ask1')}${b('k_bye', 'bye')}</div></div>`; }
}
/* ── 泡泡與邀請 ── 泡泡貼在說話的人頭上；邀請出現在畫面下方，25 秒沒回就收掉 */
export class Voices {
  constructor(hud) {
    this.hud = hud; this.b = new Map(); this.box = el('div', ''); this.box.id = 'says'; $('#tags').after(this.box); const o = this.inv = el('div', '', '<b></b><p></p><div></div>'); o.id = 'invite'; o.hidden = true; $('#hud').append(o); for (const [k, v] of [['k_yes', 'yes'], ['k_no', 'no']]) { const q = el('button', 'bt sm' + (v === 'no' ? ' dim' : ''), `<span data-l="${k}"></span>`); q.addEventListener('click', () => this.reply(v)); o.lastChild.append(q); }
  }
  reply(v) { if (!this.ask) return; this.hud.link.order('say', { line: v, to: this.ask.id }); this.ask = null; this.inv.hidden = true; }
  hear(e) {
    this.hud.talk.hear(e); const s = line(e.line); if (!s) return; if (e.who === 'player' && /^inv\./.test(e.line)) this.ask = { id: e.id, line: e.line, t: performance.now() + 24000 }; let q = this.b.get(e.id); if (!q) { if (this.b.size > 11) return; q = { o: el('div', 'bub' + (e.id === 'player' ? ' own' : ''), '<p></p>') }; this.box.append(q.o); this.b.set(e.id, q); } q.k = e.line; q.o.classList.toggle('to', e.who === 'player'); q.o.firstChild.textContent = s; q.end = performance.now() + 2600 + s.length * (lang() === 'en' ? 55 : 130); q.lang = lang();
  }
  update(c, me, crowd, hero) {
    const now = performance.now(), v = this.v ||= c.position.clone(); for (const [id, q] of this.b) { if (now > q.end) { q.o.remove(); this.b.delete(id); continue; } if (q.lang !== lang()) { q.lang = lang(); q.o.firstChild.textContent = line(q.k); } let on; if (id === 'player') { v.copy(hero.position); v.y += me.mount ? 3.5 : 2.35; on = true; } else on = !!crowd.head(id, v); let y = 0, x = 0; if (on) { const d = v.distanceTo(c.position); v.project(c); on = d < 24 && v.z < 1 && Math.abs(v.x) < .97 && v.y < .95 && v.y > -.7; x = (v.x + 1) / 2 * innerWidth; y = (1 - v.y) / 2 * innerHeight - 10; const tp = this.hud.tops?.get(id); if (tp !== undefined) y = min(y, tp - 9); } if (q.o.hidden === on) q.o.hidden = !on; if (on) { if (q.s !== q.o.firstChild.textContent) { q.s = q.o.firstChild.textContent; q.w = q.o.offsetWidth / 2; q.h = q.o.offsetHeight; } const w = q.w, X = max(w + 6, min(innerWidth - w - 6, x)); q.o.style.transform = `translate(${X.toFixed(1)}px, ${max(q.h + 8, this.hud.nudge(this.hud.occ || [], X, y, w, q.h + 8)).toFixed(1)}px) translate(-50%, -100%)`; } }
    const a = this.ask, o = this.inv; if (a && now > a.t) this.ask = null; if (o.hidden === !!this.ask) o.hidden = !this.ask; if (this.ask && this.ik !== this.ask.id + this.ask.t + lang()) { this.ik = this.ask.id + this.ask.t + lang(); o.children[0].textContent = ls('k_asks')(who(this.ask.id)); o.children[1].textContent = line(this.ask.line); o.querySelectorAll('[data-l]').forEach(s => { s.textContent = ls(s.dataset.l); }); }
  }
}
