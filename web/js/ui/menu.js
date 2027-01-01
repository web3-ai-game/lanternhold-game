/* 主選單：存檔、匯出、匯入、復原、重新開始。危險的動作先問一句，而且都留得住上一份 */
import { t } from './i18n.js';
import { Win, el, btn } from './win.js';
const $ = q => document.querySelector(q);
/* 確認框：全程只有一個 */
export class Ask extends Win {
  constructor() { super('ask', 'sure', null, null); this.p = el('p', 'q'); const r = el('div', 'row'); r.append(btn('yes', () => { const f = this.f; this.show(false); f?.(); }), btn('no', () => this.show(false), 'dim')); this.body.append(this.p, r); }
  open(text, f) { this.show(false); this.f = f; this.p.textContent = text; this.el.style.left = ''; this.show(true); }
  onshow(v) { if (!v) this.f = null; }
}
export class Menu extends Win {
  constructor(link, ask) {
    super('menu', 'menu', null, null); this.link = link; const b = this.body, f = this.file = el('input'); f.type = 'file'; f.accept = '.json,application/json'; f.hidden = true; f.addEventListener('change', async () => { const x = f.files[0]; f.value = ''; if (!x) return; if (x.size > 5e6) { this.say('e_alien', true); return; } const text = await x.text(); ask.open(t('askimport'), () => link.ask('import', { text })); });
    this.st = el('p', 'st'); this.un = btn('undo', () => ask.open(t('askundo'), () => link.ask('undo')), 'dim'); b.append(btn('resume', () => this.show(false)), btn('savenow', () => link.ask('save', { up: true })), btn('export', () => link.ask('export')), btn('import', () => f.click()), this.un, btn('fresh', () => ask.open(t('askfresh'), () => link.ask('fresh')), 'dim'), this.st, f); setInterval(() => { if (this.on) this.draw(); }, 1000);
    if (link.acct) { const go = async () => { await fetch('api/logout', { method: 'POST' }).catch(() => { }); location.replace('login.html'); }; this.me = el('p', 'st in'); this.cl = el('p', 'st in'); b.append(this.cl, this.me, btn('signout', () => link.ask('leave', { up: true }), 'dim')); link.on.left = m => m.ok ? go() : ask.open(t('askleave'), go); link.on.cloud = () => { if (this.on) this.draw(); }; }
    link.on.file = m => { const a = el('a'), d = new Date(), p = v => String(v).padStart(2, '0'); a.href = URL.createObjectURL(new Blob([m.text], { type: 'application/json' })); a.download = `lanternhold-${d.getFullYear()}${p(d.getMonth() + 1)}${p(d.getDate())}-${p(d.getHours())}${p(d.getMinutes())}.json`; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 5000); this.say('exported'); };
    link.on.err = m => { console.warn(m.of, m.code, m.msg); this.say({ alien: 'e_alien', newer: 'e_newer', broken: 'e_broken', old: 'e_old' }[m.code] || 'e_fail', true); }; link.on.saved = () => { $('#nosave').hidden = link.saved.ok !== false; if (this.on) this.draw(); };
  }
  say(k, bad) { this.msg = [k, bad, Date.now()]; this.show(true); this.draw(); }
  /* 狀態行：剛發生的事顯示 6 秒，平常顯示多久前存的 */
  draw() { if (this.me) { const u = this.link.up; this.me.textContent = t('signedas')(this.link.name); this.cl.textContent = t(!u ? 'clouding' : u.ok ? 'clouded' : 'cloudoff'); this.cl.classList.toggle('bad', u?.ok === false); } const s = this.link.saved, m = this.msg && Date.now() - this.msg[2] < 6000 ? this.msg : null; this.un.hidden = !this.link.undo; this.st.classList.toggle('bad', m ? !!m[1] : s.ok === false); this.st.textContent = m ? t(m[0]) : s.ok === false ? t('nosave') : s.at ? t('savedago')(Math.max(0, Math.round((Date.now() - s.at) / 1000))) : t('notyet'); }
}
