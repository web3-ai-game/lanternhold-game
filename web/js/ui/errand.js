/* 託付的畫面：追蹤清單、頭上的驚嘆號、地圖目標、聊天視窗裡的卡片。規則在 sim/errand.js */
import { LANGS, lang, item, hw } from './i18n.js';
import { KIND, PLACE, FIRST, EW } from './errandwords.js';
import { part, ready, step1, within } from '../sim/errand.js';
import { count } from '../sim/bag.js';
import { NAME } from './lifewords.js';
import { el } from './win.js';
import { coins } from './bag.js';
const { hypot, abs, min } = Math, at = () => LANGS.findIndex(q => q[0] === lang()), fill = (s, o = {}) => s.replace(/\{(\w)\}/g, (_, k) => o[k] ?? ''), nm = id => NAME[id][at()].split(/[ ・]/)[0], $ = q => document.querySelector(q);
export const ew = (k, o) => fill(EW[k][at()], o), places = q => q.at ? PLACE[q.at][at()] : q.to.filter(k => !q.met.includes(k) || q.met.length === q.to.length).map(nm).join(at() ? '、' : ', ');
export const kind = (q, i) => fill(KIND[q.k][i][at()], { w: nm(q.by), p: places(q) });
export const furn = id => hw('FURN', id);
export class Errands {
  constructor(hud) {
    this.hud = hud; this.w = hud.w; const o = this.box = el('div', '', '<button class="eh"><b></b><i></i></button><div></div>'); o.id = 'track'; $('#mm').after(o); this.shut = innerHeight < 560; o.firstChild.addEventListener('click', e => { this.shut = !this.shut; this.key = ''; e.currentTarget.blur(); }); this.marks = Array.from({ length: 10 }, () => { const m = el('div', 'mk', ''); m.hidden = true; $('#tags').append(m); return m; });
  }
  get X() { return this.w.me.errand; }
  get D() { return this.w.econ.life?.errand; }
  /* 現在該找誰：'!' 有託付、'?' 可以交差、'…' 要找他說話 */
  sign(id) { const X = this.X, E = this.w.econ; if (!X) return ''; let s = ''; for (const q of X.list) { if (q.by === id && ready(E, this.w.me, q)) return '?'; if (q.st === 'on' && q.to.includes(id) && !q.met.includes(id)) s = '…'; else if (q.by === id && q.st === 'open') s ||= '!'; } const f = this.D.first[X.first]; return s || (f?.who === id ? '!' : ''); }
  of(id) { const X = this.X; return X?.list.find(q => q.by === id && q.st !== 'done'); }
  /* 去哪裡：給地圖與箭頭 [{ x, n }] */
  goal(q) {
    const w = this.w, m = w.me, E = w.econ, me = this.hud.me, who = id => { const e = w.ents.get(id); return e && { x: e.x, n: -e.z }; }, /* 隔著城牆的當作遠 200 公尺：直線近，走起來要繞城門 */ R = w.map.ring, side = within(R, me.x, -me.z), far = q => hypot(q.x - me.x, q.n + me.z) + (within(R, q.x, q.n) === side ? 0 : 200), near = l => l.sort((a, b) => far(a) - far(b))[0], raw = id => { if (id === 'silverfin') { const L = w.map.lake, p = w.map.hut; return { x: p.x - 6, n: p.n - 3, L }; } const k = Object.keys(E.nodes).find(k => E.nodes[k].item === id), l = []; for (const n in w.nodes) if (w.nodes[n].k === k) { const s = w.layout.spots.get(n); if (s && !s.deep) l.push({ x: s.x, n: s.n }); } return near(l); }, make = (id, n) => { const r = E.recipes[id]; for (const k in r.in) if (count(m.bag, k) < r.in[k] * n) return raw(k); const s = w.layout.stations.find(s => s.st === r.st); return { x: s.x, n: s.n }; };
    if (q.k in KIND && q.by) { const T = this.D.kinds[q.k]; if (ready(E, m, q)) return [who(q.by)]; if (T.goal === 'bring') return [raw(T.item)]; if (T.goal === 'craft') return [make(T.item, q.n - q.got)]; if (T.goal === 'look') { const [x, n] = this.D.places[q.at]; return [{ x, n }]; } return q.to.filter(k => !q.met.includes(k)).map(who); }
    if (q.k === 'meet') return [who(q.who)]; if (q.k === 'cache') return [w.map.cache]; if (q.k === 'get') return [raw(q.item)]; if (q.k === 'craft') return [make(q.item, 1)]; return [w.layout.mart.inn];
  }
  rows() {
    const X = this.X, w = this.w, E = w.econ, out = [], f = this.D.first[X.first]; if (f) { const n = f.n || 1; out.push({ t: fill(FIRST[X.first][0][at()], { w: f.who && nm(f.who) }), s: `${FIRST[X.first][1][at()]}${n > 1 ? ` (${min(n, step1(X, f))}/${n})` : ''}`, q: f, c: 'n' }); }
    for (const q of X.list) if (q.st === 'on') { const dn = ready(E, w.me, q), [a, b] = part(E, w.me, q); out.push({ t: kind(q, 0), s: dn ? ew('back', { w: nm(q.by) }) : kind(q, 2) + (b > 1 ? ` (${a}/${b})` : ''), q, c: dn ? 'r' : '' }); }
    const open = X.list.filter(q => q.st === 'open').length; if (open && !f) out.push({ t: ew('open', { n: open }), s: ew('openx'), c: 'o' }); if (!out.length) out.push({ t: ew('none'), s: '', c: 'o' }); return out;
  }
  draw() {
    const X = this.X; this.box.hidden = !X; if (!X) return; const me = this.hud.me, l = this.rows(), far = q => { const g = this.goal(q)?.filter(Boolean)[0]; return g ? `${Math.round(hypot(g.x - me.x, g.n + me.z))} m` : ''; }, f = this.D.first[X.first], head = f ? `${ew('first')} ${X.first + 1}/5` : `${ew('head')} ${X.list.filter(q => q.st === 'done').length}/${X.list.length}`, key = JSON.stringify([head, this.shut, l.map(r => [r.t, r.s])]);
    if (key !== this.key) { this.key = key; this.box.classList.toggle('shut', this.shut); this.box.querySelector('b').textContent = head; this.box.firstChild.setAttribute('aria-expanded', !this.shut); const b = this.box.lastChild; b.textContent = ''; for (const r of l) { const p = el('p', r.c, '<b></b><span></span><em></em>'); p.children[0].textContent = r.t; p.children[1].textContent = r.s; b.append(p); } } if (!this.shut) l.forEach((r, i) => { const o = this.box.lastChild.children[i]?.children[2], s = r.q ? far(r.q) : ''; if (o && o.textContent !== s) o.textContent = s; });
  }
  /* 頭上的記號：60 公尺內看得到，貼在名字上面 */
  heads(c, crowd) {
    const l = [], v = this.v ||= c.position.clone(), me = this.hud.me, tops = this.hud.tops; if (this.X && crowd?.on) for (const e of this.w.ents.values()) { if (e.kind !== 'folk') continue; const s = this.sign(e.id); if (!s || !crowd.head(e.id, v)) continue; const d = hypot(e.x - me.x, e.z - me.z); if (d > 60) continue; v.project(c); if (v.z > 1 || abs(v.x) > .97 || v.y > .95 || v.y < -.75) continue; const y = (1 - v.y) / 2 * innerHeight, t = tops?.get(e.id); l.push([d, s, (v.x + 1) / 2 * innerWidth, min(y - 4, t === undefined ? 1e9 : t - 2)]); }
    l.sort((a, b) => a[0] - b[0]); this.marks.forEach((m, i) => { const q = l[i]; if (m.hidden === !!q) m.hidden = !q; if (!q) return; if (m.textContent !== q[1]) { m.textContent = q[1]; m.className = 'mk' + (q[1] === '…' ? ' s' : ''); } m.style.transform = `translate(${q[2].toFixed(1)}px, ${q[3].toFixed(1)}px) translate(-50%, -100%) scale(${Math.max(.62, Math.min(1.15, 9 / (q[0] + 2))).toFixed(2)})`; });
  }
  /* 地圖：put(點, 顏色, 字) */
  map(put) { const X = this.X; if (!X) return; for (const q of X.list) { const e = this.w.ents.get(q.by); if (q.st === 'open' && e) put({ x: e.x, n: -e.z }, '#FFD23A', '!'); else if (q.st === 'on') { const dn = ready(this.w.econ, this.w.me, q); for (const p of this.goal(q)) if (p) put(p, dn ? '#FFD23A' : '#7FD4FF', dn ? '?' : '◆'); } } const f = this.D.first[X.first]; if (f) for (const p of this.goal(f)) if (p) put(p, '#7DF07A', '◆'); }
  news(e) { const H = this.hud, i = 'chart'; if (e.of === 'take') H.loot(i, ew('taken', { t: kind(e.q, 0) })); else if (e.of === 'ready') H.loot(i, ew('ready', { t: kind(e.q, 0) })); else if (e.of === 'step') { if (e.q.to.length) H.loot(i, ew('met', { w: nm(e.q.met.at(-1)) })); } else if (e.of === 'done') { H.banner(ew('done'), kind(e.q, 0)); H.loot('coins', coins(e.q.coin), true); if (e.q.furn) H.loot('m_' + e.q.furn, furn(e.q.furn)); } else { if (e.of === 'first') H.banner(ew('firstdone'), ew('firstx')); else H.loot(i, ew('next', { i: e.i })); H.loot('coins', coins(e.coin), true); if (e.furn) H.loot('m_' + e.furn, furn(e.furn)); } }
  /* 聊天視窗上半的卡片 */
  card(id) { const q = this.of(id); if (!q) return ''; const dn = ready(this.w.econ, this.w.me, q), [a, b] = part(this.w.econ, this.w.me, q); return `<div class="ec"><h4>${kind(q, 0)}</h4><p>${dn ? kind(q, 3) : kind(q, 1)}</p><div class="kf"><span>${ew('gets')} ${coins(q.coin)}${q.furn ? ` + ${furn(q.furn)}` : ''}</span><button class="bt sm" data-go="${q.st === 'open' ? 'take' : 'give'}:${q.id}" ${q.st === 'on' && !dn ? 'disabled' : ''}>${q.st === 'open' ? ew('take') : dn ? ew('give') : `${ew('wait')} ${a}/${b}`}</button></div></div>`; }
}
