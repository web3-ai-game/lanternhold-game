/* 房間：把主持人、存檔、訊息接起來。放在 Worker 裡跑，也能直接在頁面裡跑（?local=1，測試用），行為相同 */
import { Host } from './host.js';
import { Store, claim } from './store.js';
import { Cloud } from './cloud.js';
import { unpack } from '../sim/save.js';
const EVERY = 20000, SOON = 1200;      // 平常多久存一次；金錢物品有變動多久內存
export class Room {
  constructor(post) { this.post = post; this.q = Promise.resolve(); this.host = null; this.can = false; this.next = Infinity; this.now = 0; }
  /* 畫面幀直接算；其他的（牽涉存檔）排隊一件一件來 */
  on(m) { if (m.t === 'f') { if (this.host && !this.busy) this.frame(m); return; } this.q = this.q.then(() => this[m.t]?.(m)).catch(e => this.post({ t: 'err', of: m.t, code: e.code || 'fail', msg: String(e.message || e) })); }
  frame(m) { this.now = m.now; const s = this.host.frame(m); this.post({ t: 's', i: m.i, ...s }); if (this.host.changed) this.next = Math.min(this.next, m.now + SOON); if (m.now >= this.next) { this.next = m.now + EVERY; this.on({ t: 'save', now: m.now }); } }
  async init(m) {
    this.data = m.data; this.now = m.now; const st = this.store = new Store(m.acct); let note = null, text = null; this.busy = true;
    try { await st.init(); if (!this.held && !await claim(m.steal, () => { this.can = this.held = false; this.post({ t: 'lost' }); }, m.acct)) { this.post({ t: 'taken' }); return; } this.can = this.held = true; } catch (e) { note = 'nostore'; }
    /* 有登入：先跟雲端對過再開 */
    if (this.can && m.acct) { this.cloud = new Cloud(st, this.post); const c = await this.cloud.begin(m.pick); if (c) { this.cloud = null; this.can = false; this.post(c === 'out' ? { t: 'out' } : { t: 'clash', ...c }); return; } }
    /* 依序試：現在的 → 前一份 → 再前一份。壞掉的原檔另存一份，不蓋掉 */
    if (this.can) for (const k of ['main', 'back1', 'back2']) { const s = await st.get(k); if (!s) continue; try { unpack(s, m.data.econ); text = s; if (k !== 'main') note = 'backup'; break; } catch (e) { if (e.code === 'newer') { this.can = false; this.post({ t: 'newer' }); return; } if (k === 'main') { await st.put('broken', s); } note = 'broken'; } }
    if (text) await st.rotate(text); this.host = new Host(m.data, { text, seed: m.seed, now: m.now, tz: m.tz }); this.next = m.now + SOON; this.busy = false; this.post({ t: 'ready', fresh: !text, note, away: this.host.away, undo: this.can && !!await st.get('undo'), can: this.can, s: this.host.snap() });
  }
  async save(m) { if (!this.can || !this.host) { this.post({ t: 'saved', ok: false }); return; } const now = m.now ?? this.now; try { const text = this.host.save(now); await this.store.put('main', text); this.post({ t: 'saved', ok: true, at: now }); const up = this.cloud?.wrote(text, m.up); if (m.t === 'leave') this.post({ t: 'left', ok: this.cloud ? await up : true }); } catch (e) { this.post({ t: 'saved', ok: false, msg: String(e) }); } }
  /* 登出前：存好、送上雲端，再回報送到了沒 */
  leave(m) { return this.save(m); }
  export(m) { this.post({ t: 'file', text: this.host.save(m.now) }); }
  /* 換掉目前的世界：先驗新的、再把舊的收進 undo，最後才切換；中間任何一步失敗，舊的都還在 */
  async swap(text, m, keep = true) {
    const h = new Host(this.data, { text, seed: m.seed, now: m.now, tz: m.tz }); this.busy = true; try { if (this.can) { if (keep) await this.store.put('undo', this.host.save(m.now)); const text = h.save(m.now); await this.store.put('main', text); this.cloud?.wrote(text, true); if (!keep) await this.store.del('undo'); } this.host = h; } finally { this.busy = false; } this.post({ t: 'reset', of: m.t, undo: keep && this.can, away: h.away, s: h.snap() }); this.post({ t: 'saved', ok: this.can, at: m.now });
  }
  import(m) { return this.swap(m.text, m); }
  fresh(m) { return this.swap(null, m); }
  async undo(m) { const s = await this.store.get('undo'); if (s) await this.swap(s, m, false); }
}
