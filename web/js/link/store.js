/* 存檔放哪：IndexedDB。main 是現在的，back1、back2 是前兩次開遊戲時的，undo 是匯入或重來之前的那份 */
const open = n => new Promise((ok, no) => { const r = indexedDB.open(n, 1); r.onupgradeneeded = () => r.result.createObjectStore('saves'); r.onsuccess = () => ok(r.result); r.onerror = () => no(r.error); r.onblocked = () => no(new Error('blocked')); });
export class Store {
  /* 每個帳號各開一個庫，同一台電腦換人登入也不會混在一起 */
  constructor(acct) { this.name = acct ? 'lanternhold-' + acct : 'lanternhold'; }
  async init() { this.db = await open(this.name); }
  tx(mode, f) { return new Promise((ok, no) => { const t = this.db.transaction('saves', mode, { durability: 'strict' }), r = f(t.objectStore('saves')); t.oncomplete = () => ok(r?.result); t.onerror = t.onabort = () => no(t.error || new Error('abort')); }); }
  get(k) { return this.tx('readonly', s => s.get(k)); }
  put(k, v) { return this.tx('readwrite', s => s.put(v, k)); }
  del(k) { return this.tx('readwrite', s => s.delete(k)); }
  /* 往後輪一格：同一筆交易做完，中途斷掉就整筆不算 */
  rotate(text) { return this.tx('readwrite', s => { const r = s.get('back1'); r.onsuccess = () => { if (r.result) s.put(r.result, 'back2'); s.put(text, 'back1'); }; }); }
}
/* 同一份存檔同時只准一個分頁寫。拿不到回 false；steal 是把別的分頁擠掉。lost：被別人擠掉時通知 */
export function claim(steal, lost, acct) {
  const L = globalThis.navigator?.locks; if (!L) return Promise.resolve(true);
  return new Promise(ok => { L.request('lanternhold-save' + (acct ? '-' + acct : ''), steal ? { steal: true } : { ifAvailable: true }, k => { if (!k) { ok(false); return; } ok(true); return new Promise(() => { }); }).catch(() => lost()); });
}
