/* 專業視窗：左邊七個專業、中間配方、右邊材料與製作、下面是這個工作台的工單。只送指令，能不能做由規則那邊說了算 */
import { t, item, lang, say, pro, node } from './i18n.js';
import { count } from '../sim/bag.js';
import { PROS, done, yields, ready, ends, station } from '../sim/work.js';
import { shopOf, level } from '../sim/hold.js';
import { stock } from '../sim/home.js';
import { Win, el, btn } from './win.js';
import { Q, coins } from './bag.js';
const img = id => `style="background-image:url(assets/ui/${id}.webp)"`, clk = ms => { const m = Math.max(1, Math.ceil(ms / 6e4)); return say('hm')(Math.floor(m / 60), m % 60); };
export class Work extends Win {
  constructor(link, me, tip) {
    super('work', 'pro', null, 62); this.link = link; this.w = link.world; this.me = me; this.tip = tip; this.p = 'mine'; this.r = {}; this.n = 1; const g = el('div', 'wk', '<nav></nav><div class="wl"></div><div class="wd"></div><div class="wo"></div>'); this.body.append(g); [this.nav, this.list, this.info, this.que] = g.children;
    this.tabs = PROS.map(p => { const b = el('button', 'pt', `<i ${img('p_' + p)}></i><b></b><u><s></s></u><em></em>`); b.addEventListener('click', () => { this.p = p; this.n = 1; b.blur(); this.draw(); }); this.nav.append(b); return b; });
    this.list.addEventListener('click', e => { const b = e.target.closest('[data-r]'); if (b) { this.r[this.p] = b.dataset.r; this.n = 1; this.draw(); } }); for (const o of [this.info, this.que]) { o.addEventListener('pointerover', e => { const i = e.target.closest('[data-i]'); if (i) { const id = i.dataset.i, [n, x] = item(id); this.tip(i, `<h3 style="color:${Q[this.w.econ.items[id].q]}">${n}</h3><div>${x}</div>`); } }); o.addEventListener('pointerout', () => this.tip(null)); }
  }
  open(p) { const same = this.on && this.p === p; this.p = p; this.n = 1; if (same) this.show(false); else if (this.on) this.draw(); else this.show(true); }
  onshow(v) { if (!v) this.tip(null); }
  draw() { this.key = null; this.paint(); }
  recipes() { return Object.entries(this.w.econ.recipes).filter(([, r]) => r.pro === this.p); }
  have(k) { const m = this.w.me; return count(m.bag, k) + (this.cellar ? stock(m, k) : 0); }
  most(r) { return Math.min(...Object.keys(r.in).map(k => Math.floor(this.have(k) / r.in[k]))); }
  /* 內容沒變就不重畫，按鈕才不會在手底下換掉；進度條每次更新 */
  paint() {
    const w = this.w, m = w.me, e = this.me, E = w.econ, st = E.pros[this.p], at = st && station(w, e, st), l = st ? m.jobs[st] || [] : [], rd = ready(E, l, w.now), key = [w.rev, lang(), this.p, this.r[this.p], !!at, rd, l.length, w.sky, !!e.casting, this.n].join();
    this.cellar = !!at?.home; if (key !== this.key) { this.key = key; this.full(m, E, st, at, l, rd); } this.que.querySelectorAll('.wj').forEach((o, i) => { const j = l[i]; if (!j) return; const d = done(j, w.now), k = Math.max(0, Math.min(1, (w.now - j.t0) / (j.n * j.t * 1000))); o.querySelector('u s').style.width = `${k * 100}%`; const s = d < j.n ? say('left')(d, j.n, clk(ends(j) - w.now)) : say('alldone')(d, j.n); if (o.lastChild.textContent !== s) o.lastChild.textContent = s; });
  }
  full(m, E, st, at, l, rd) {
    const p = this.p, sk = m.skill[p]; this.tabs.forEach((b, i) => { const q = PROS[i]; b.setAttribute('aria-current', q === p); b.children[1].textContent = pro(q)[0]; b.children[2].firstChild.style.width = `${m.skill[q]}%`; b.children[3].textContent = m.skill[q]; });
    const L = this.list, I = this.info; L.innerHTML = `<h4>${pro(p)[0]}<span>${say('skill')(sk, E.cap)}</span></h4>`; const rs = this.recipes(), row = (id, name, s, n, tag) => `<${tag} class="wr${sk < s ? ' no' : ''}${this.r[p] === id ? ' on' : ''}" ${tag === 'button' ? `data-r="${id}"` : ''}><i ${img(id)}></i><b>${name}</b><em>${sk < s ? s : n || ''}</em></${tag}>`;
    if (rs.length) { if (!this.r[p]) this.r[p] = rs[0][0]; L.insertAdjacentHTML('beforeend', rs.sort((a, b) => a[1].skill - b[1].skill).map(([id, r]) => row(id, item(id)[0], r.skill, this.most(r), 'button')).join('')); }
    const src = p === 'fish' ? Object.entries(E.fish).map(([k, d]) => [k, k, item(k)[0], d]) : Object.entries(E.nodes).filter(([, d]) => d.pro === p).map(([k, d]) => [k, d.item, node(k), d]); I.innerHTML = ''; const R = E.recipes[this.r[p]];
    /* 採集類：列出有什麼、要多少熟練度、什麼天氣最多 */
    if (src.length) { const best = d => { const v = Object.entries(d.w), x = Math.max(...v.map(q => q[1])), k = v.filter(q => q[1] === x); return k.length === 3 ? '' : say('best')(k.map(q => say('sky')[q[0]]).join(' / ')); }, h = `<h4>${say('finds')}</h4><div class="wf2">${src.map(([, it, n, d]) => `<div class="wr${sk < d.skill ? ' no' : ''}" data-i="${it}"><i ${img(it)}></i><b>${n}<small>${sk < d.skill ? say('req')(d.skill) : best(d)}</small></b></div>`).join('')}</div><p class="wt">${say({ mine: 'underfoot', herb: 'inbeds', fish: 'atlake' }[p])}</p>`; if (rs.length) L.insertAdjacentHTML('beforeend', h); else { L.insertAdjacentHTML('beforeend', h); } }
    if (R) this.recipe(I, m, E, R, this.r[p], sk, at); else { const best = src.map(q => q[1]); I.innerHTML = `<div class="wbig" ${img('p_' + p)}></div><h3>${pro(p)[0]}</h3><p class="wt c">${say({ herb: 'inbeds', fish: 'atlake' }[p])}</p><div class="wg">${best.map(k => `<span class="cell has" data-i="${k}" style="--i:url(../assets/ui/${k}.webp);--q:${E.items[k].q > 1 ? Q[E.items[k].q] : '#0000'}"><i></i><s>${count(m.bag, k) || ''}</s></span>`).join('')}</div>`; }
    this.queue(E, st, at, l, rd); this.el.classList.toggle('solo', !st);
  }
  recipe(I, m, E, r, id, sk, at) {
    const it = E.items[id], [n, x] = item(id), most = this.most(r), ok = sk >= r.skill, busy = !!this.me.casting; I.innerHTML = `<div class="wh"><span class="cell has" data-i="${id}" style="--i:url(../assets/ui/${id}.webp);--q:${it.q > 1 ? Q[it.q] : '#0000'}"><i></i><s>${r.out > 1 ? r.out : ''}</s></span><div><h3 style="color:${Q[it.q]}">${n}</h3><small class="${ok ? '' : 'bad'}">${say('req')(r.skill)}</small></div></div><p class="wt">${x}</p><h4>${say('needs')}</h4><div class="wm">${Object.entries(r.in).map(([k, v]) => { const h = this.have(k); return `<div class="${h < v ? 'no' : ''}" data-i="${k}"><i ${img(k)}></i><b>${item(k)[0]}</b><em>${h}/${v}</em></div>`; }).join('')}</div>`;
    const box = el('div', 'wn', '<button class="kn">−</button><input inputmode="numeric" maxlength="3"><button class="kn">+</button>'), [a, i, b] = box.children, set = v => { this.n = Math.max(1, Math.min(200, v | 0)); i.value = this.n; fee(); }; i.value = this.n; a.addEventListener('click', () => set(this.n - 1)); b.addEventListener('click', () => set(this.n + 1)); i.addEventListener('input', () => { this.n = Math.max(1, Math.min(200, i.value | 0)); fee(); }); i.addEventListener('change', () => set(+i.value)); i.addEventListener('keydown', e => { e.stopPropagation(); if (e.key === 'Enter') i.blur(); });
    const go = (op, o) => this.link.order(op, o), row = el('div', 'wb2'), b1 = btn('make', () => go('craft', { id, n: this.n })), b2 = btn('makeall', () => go('craft', { id, n: Math.max(1, Math.min(200, this.most(r))) })), b3 = btn('halt', () => go('stop')), o = btn('put', () => go('order.put', { id, n: this.n })); for (const q of [b1, b2, b3, o]) q.firstChild.textContent = say(q.firstChild.dataset.t); const off = !ok || !at; b1.disabled = off || busy || most < 1; b2.disabled = off || busy || most < 1; row.append(box, ...(busy ? [b3] : [b1, b2])); I.append(row);
    const S = shopOf(E.hold, m, r.st), f = el('div', 'wfee', '<span></span><i></i>'); f.append(o); I.append(f); const fee = () => { f.firstChild.innerHTML = say('order1')(Math.floor(this.n * r.out * (S.bonus || E.orders.bonus)), clk(this.n * r.order.t * S.fast * 1000)); f.children[1].innerHTML = coins(r.order.fee * this.n); o.disabled = off || most < this.n || m.coin < r.order.fee * this.n; }; fee(); if (!at) I.append(el('p', 'wt bad c', say('stand')(pro(r.pro)[1])));
  }
  queue(E, st, at, l, rd) {
    const O = this.que; O.innerHTML = ''; if (!st) return; const h = el('h4', '', `${say('orders')}<span>${pro(this.p)[1]}</span>`); O.append(h); if (rd) { const b = btn('get', () => this.link.order('order.take', { st })); b.firstChild.textContent = `${say('get')} · ${rd}`; b.disabled = !at && level(m, 'store') < 2; h.append(b); }
    if (!l.length) O.append(el('p', 'wt', say('noorder'))); else for (const j of l) { const n = yields(E, j, done(j, this.w.now)) - j.got; O.append(el('div', 'wj', `<span class="cell has" data-i="${j.id}" style="--i:url(../assets/ui/${j.id}.webp)"><i></i><s>${n || ''}</s></span><b>${item(j.id)[0]}</b><u><s></s></u><em></em>`)); }
  }
}
