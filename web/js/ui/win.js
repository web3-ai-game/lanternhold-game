/* 視窗：金框、名牌、關閉鈕，抓名牌可以拖。文字都掛 data-t，換語言時一起換 */
const $ = (q, o = document) => o.querySelector(q); let z = 10; const all = [];
export const el = (tag, cls, html) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html !== undefined) e.innerHTML = html; return e; };
export const btn = (key, fn, cls = '') => { const b = el('button', 'bt ' + cls, `<span data-t="${key}"></span>`); b.addEventListener('click', () => { b.blur(); fn(); }); return b; };
export class Win {
  constructor(id, title, x, y) {
    const w = this.el = el('section', 'win', `<div class="wb"></div><div class="wf"></div><header><h2 data-t="${title}"></h2></header>`); w.id = id; w.hidden = true; w.setAttribute('role', 'dialog'); this.body = $('.wb', w); this.at = [x, y]; const c = el('button', 'kn wx', '×'); c.dataset.a = 'close'; c.addEventListener('click', () => this.show(false)); w.append(c); $('#hud').append(w); all.push(this); w.addEventListener('pointerdown', () => { w.style.zIndex = ++z; }); w.addEventListener('contextmenu', e => e.preventDefault());
    const h = $('header', w); h.addEventListener('pointerdown', e => { if (e.button) return; const r = w.getBoundingClientRect(), dx = e.clientX - r.left, dy = e.clientY - r.top; h.setPointerCapture(e.pointerId); const mv = q => this.put(q.clientX - dx, q.clientY - dy), up = () => { h.removeEventListener('pointermove', mv); h.removeEventListener('pointerup', up); h.removeEventListener('pointercancel', up); }; h.addEventListener('pointermove', mv); h.addEventListener('pointerup', up); h.addEventListener('pointercancel', up); }); addEventListener('resize', () => { if (this.on) { const r = w.getBoundingClientRect(); this.put(r.left, r.top); } });
  }
  get on() { return !this.el.hidden; }
  put(x, y) { const w = this.el; w.style.left = `${Math.max(4, Math.min(innerWidth - w.offsetWidth - 4, x))}px`; w.style.top = `${Math.max(16, Math.min(innerHeight - w.offsetHeight - 4, y))}px`; }
  show(v) { if (v === this.on) return; const w = this.el; w.hidden = !v; if (v) { w.style.zIndex = ++z; this.draw?.(); if (!w.style.left) { const [x, y] = this.at; this.put(x < 0 ? innerWidth - w.offsetWidth + x : x === null ? (innerWidth - w.offsetWidth) / 2 : x, y < 0 ? innerHeight - w.offsetHeight + y : y === null ? (innerHeight - w.offsetHeight) / 2 : y); } } this.onshow?.(v); }
}
/* Esc：有開著的就全關，回傳有沒有關到 */
export const closeAll = () => { const l = all.filter(w => w.on); l.forEach(w => w.show(false)); return l.length > 0; };
