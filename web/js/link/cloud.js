/* 雲端存檔：本機那份照舊每次都存，這裡再把它送上帳號。rev 是雲端的版號，dirty 表示本機有還沒送出去的。
   連不上就先玩本機的，下次存檔再送；版號對不上代表別台電腦存過，停下來問玩家，不自己決定 */
const GAP = 15000, URL_ = new URL('../../api/save', import.meta.url).href;
async function call(method, o) { const r = await fetch(URL_, { method, cache: 'no-store', ...(o ? { headers: { 'content-type': 'application/json' }, body: JSON.stringify(o) } : {}), signal: AbortSignal.timeout(12000) }), d = await r.json(); return { code: r.status, ...d }; }
export class Cloud {
  constructor(store, post) { this.st = store; this.post = post; this.meta = { rev: 0, dirty: false }; this.n = 0; this.last = 0; this.off = false; }
  /* 決定開哪一份。回傳 null 就照本機的開；{ here, far } 是兩邊都有新進度，要問；'out' 是登入過期 */
  async begin(pick) {
    const st = this.st, here = await st.get('main'); this.meta = await st.get('cloud') || { rev: 0, dirty: !!here }; let far; try { far = await call('GET'); } catch { return null; } if (far.code === 401) return 'out'; if (far.code !== 200) return null;
    const at = t => { try { return JSON.parse(t).at; } catch { return 0; } }, take = async () => { this.meta = { rev: far.rev, dirty: false }; await st.tx('readwrite', s => { if (here) s.put(here, 'undo'); s.put(far.text, 'main'); s.put(this.meta, 'cloud'); }); };
    if (!far.text) { this.meta = { rev: 0, dirty: !!here }; } else if (!here) await take(); else if (far.rev === this.meta.rev) { /* 本機就是最新的 */ } else if (!this.meta.dirty || pick === 'far' || here === far.text) await take(); else if (pick === 'here') { this.meta = { rev: far.rev, dirty: true }; await st.put('undo', far.text); await st.put('cloud', this.meta); } else return { here: at(here), far: at(far.text) };
    return null;
  }
  /* 本機存好之後呼叫。now 表示不等，立刻送（離開、登出、按了存檔） */
  async wrote(text, now) { this.text = text; this.n++; if (!this.meta.dirty) { this.meta.dirty = true; await this.st.put('cloud', this.meta); } if (now || Date.now() - this.last > GAP) return this.push(); }
  async push() {
    if (this.off || !this.meta.dirty || !this.text) return !this.meta.dirty; if (this.busy) { await this.busy; return this.push(); } let done; this.busy = new Promise(r => { done = r; }); this.last = Date.now(); const n = this.n;
    try { const r = await call('PUT', { rev: this.meta.rev, text: this.text }); if (r.code === 200 && r.ok === true) { this.meta = { rev: r.rev, dirty: n !== this.n }; await this.st.put('cloud', this.meta); this.post({ t: 'cloud', ok: true, at: r.at }); return !this.meta.dirty; } if (r.code === 409) { this.off = true; this.post({ t: 'moved' }); } else if (r.code === 401) { this.off = true; this.post({ t: 'out' }); } else this.post({ t: 'cloud', ok: false }); return false; }
    catch { this.post({ t: 'cloud', ok: false }); return false; } finally { this.busy = null; done(); }
  }
}
