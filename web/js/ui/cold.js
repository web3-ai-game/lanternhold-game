/* 過冬的畫面：小地圖下的存量條、公庫視窗、結霜的畫面邊緣。只讀狀態、只送指令，規則在 sim/cold.js */
import { item, hw, ls } from './i18n.js';
import { count } from '../sim/bag.js';
import { KINDS, hearth, lasts, level, room, sun } from '../sim/cold.js';
import { Pane, color, url } from './keep.js';
import { coins } from './bag.js';
import { who } from './life.js';
import { el } from './win.js';
const { hypot, round, min, max, ceil } = Math, $ = q => document.querySelector(q), ICON = { wood: 'timber', oil: 'oil', food: 'stew' }, LOW = .3;
export const hours = ms => { const m = max(1, ceil(ms / 6e4)); return ls('c_hm')(Math.floor(m / 60), m % 60); };
const bar = (k, v) => `<i class="cb ${k}${v < LOW ? ' low' : ''}"><u style="width:${round(v * 100)}%"></u></i>`;
export const low = w => KINDS.filter(k => level(w, k) < LOW).sort((a, b) => level(w, a) - level(w, b));
export class Stock extends Pane {
  constructor(hud) {
    super('cold', 'w_cold', hud, null, 96); const b = this.tab = el('button', '', ''); b.id = 'frostbar'; $('#track').before(b); b.addEventListener('click', () => { b.blur(); this.show(!this.on); }); this.ice = el('div'); this.ice.id = 'ice'; $('#hud').prepend(this.ice);
  }
  get D() { return this.w.econ.life.cold; }
  near() { const p = hearth(this.w); return hypot(this.e.x - p.x, this.e.z + p.n) < this.D.reach && !this.e.mount; }
  sig() { const c = this.w.cold; return [this.near(), c.done, c.paid, c.nights, ...KINDS.map(k => [round(c[k]), round(lasts(this.w, k) / 6e5)])]; }
  go(k, [kind, id, n]) { this.link.order('cold.give', { k: kind, id, n: +n }); }
  html() {
    const w = this.w, c = w.cold, D = this.D, near = this.near(), s = sun(w), give = (k, id) => { const h = count(this.m.bag, id), r = room(w, k, id), n = min(h, r, 200), off = !near || n < 1, b = (t, q) => `<button class="bt" data-go="give:${k}:${id}:${q}" ${off ? 'disabled' : ''}>${t}</button>`; return `<div class="gv${h ? '' : ' no'}"><span class="cell has" data-tip="item:${id}" style="--i:url(../assets/ui/${id}.webp);--q:#0000"><i></i><s>${h}</s></span><div><b style="color:${color(w.econ.items[id].q)}">${item(id)[0]}</b><small>+${D.goods[k][id]} · ${coins(round(w.econ.items[id].v * D.pay))}</small></div>${b(ls('c_one'), 1)}${b(ls('c_all'), max(1, n))}</div>`; };
    return `<div class="cw"><p class="wt">${ls(s.night ? 'c_xn' : 'c_xd')}</p>${KINDS.map(k => { const v = level(w, k); return `<section><div class="ch2"><i class="ci2" style="${url(ICON[k])}"></i><b>${ls('c_' + k)}</b>${bar(k, v)}<em class="${v < LOW ? 'bad' : ''}">${c[k] > 0 ? ls('c_last')(hours(lasts(w, k))) : ls('c_out_' + k)}</em></div><div class="gs">${Object.keys(D.goods[k]).map(id => give(k, id)).join('')}</div><small class="crew">${ls('c_crew')} ${Object.keys(D.duty).filter(q => D.duty[q] === k).map(q => `${who(q)}<q>${hw('JOBS', this.hud.job(q))}</q>`).join(ls('c_sep'))}</small></section>`; }).join('')}<footer><span>${c.paid ? ls('c_thanks') : ls('c_goal')(min(D.goal, round(c.done)), D.goal)} ${c.paid ? '' : coins(D.prize)}</span><span>${ls('c_nights')(c.nights)}</span></footer>${near ? '' : `<p class="wt bad c">${ls('c_stand')}</p>`}</div>`;
  }
  /* 每秒幾次：存量條、剩多少時間天亮、結霜 */
  tick() {
    const w = this.w, e = this.e; this.tab.hidden = !w.cold; if (!w.cold) return; const s = sun(w), l = low(w), ill = (e.chill || 0) > .45, key = JSON.stringify([ceil(s.left / 6e4), s.night, l, ill, KINDS.map(k => round(level(w, k) * 100)), ls('w_cold')]);
    if (key !== this.k2) { this.k2 = key; this.tab.className = ill || l.length ? 'warn' : ''; this.tab.innerHTML = `<b>${ls(s.night ? 'c_night' : 'c_day')(hours(s.left))}</b><span>${KINDS.map(k => `<i class="ci2" style="${url(ICON[k])}"></i>${bar(k, level(w, k))}`).join('')}</span><small>${ill ? ls('c_chill') : l.length ? ls('c_low_' + l[0]) : ''}</small>`; this.tab.setAttribute('aria-label', ls('w_cold')); }
    const v = max(0, ((e.chill || 0) - .25) / .75); if (this.v !== v) { this.v = v; this.ice.style.opacity = (v * .9).toFixed(2); } if (ill && !this.told) this.hud.loot(null, ls('c_chill')); this.told = ill;
  }
  news(e) { const H = this.hud; if (e.of === 'give') { H.loot(ICON[e.kind], `+${round(e.n)} ${ls('c_' + e.kind)}`); H.loot('coins', coins(e.coin), true); } else if (e.of === 'goal') { H.banner(ls('c_goalx'), ls('c_goaly')); H.loot('coins', coins(e.coin), true); } else if (e.of === 'dusk') H.banner(ls('c_dusk'), ls('c_duskx')); else H.banner(ls(e.ok ? 'c_dawn' : 'c_bad'), e.ok ? ls('c_nights')(e.nights) : ls('c_badx')); }
}
