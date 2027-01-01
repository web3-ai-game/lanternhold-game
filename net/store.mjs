/* 帳號、工作階段、雲端存檔。一個帳號一個檔，權限 600，先寫暫存檔再改名，斷電也不會留下半截檔案。
   密碼：scrypt + 每人一組鹽；工作階段：32 bytes 亂數，只存 sha256。任何讀寫或驗證出錯一律當成拒絕 */
import crypto from 'node:crypto'; import fs from 'node:fs/promises'; import path from 'node:path'; import { promisify } from 'node:util';
import { PASS_MIN, nameKey, passOk } from './common.mjs';
const scrypt = promisify(crypto.scrypt), KDF = { N: 32768, r: 8, p: 1, maxmem: 64 * 1024 * 1024 }, KEYLEN = 32, SESSIONS = 5, sha = t => crypto.createHash('sha256').update(t).digest(), same = (a, b) => a.length === b.length && crypto.timingSafeEqual(a, b), ID = /^[0-9a-f]{32}$/;
const idOf = key => sha('acct:' + key).toString('hex').slice(0, 32), read = async f => { try { return JSON.parse(await fs.readFile(f, 'utf8')); } catch (e) { if (e.code === 'ENOENT') return null; throw e; } };
async function write(f, d, fresh) {
  const t = `${f}.${crypto.randomBytes(6).toString('hex')}.tmp`, h = await fs.open(t, 'wx', 0o600); try { await h.writeFile(JSON.stringify(d)); await h.sync(); } finally { await h.close(); }
  try { if (fresh) { await fs.link(t, f); await fs.unlink(t); } else await fs.rename(t, f); } catch (e) { await fs.unlink(t).catch(() => { }); throw e; }      // link 遇到同名檔會失敗：兩個人同時搶同一個名字，只有一個成功
}
export class Store {
  constructor(dir, { ttl = 30 * 864e5, now = Date.now, hashing = 3 } = {}) { this.dir = path.join(dir, 'accounts'); this.saves = path.join(dir, 'saves'); this.ttl = ttl; this.now = now; this.busy = 0; this.wait = []; this.hashing = hashing; this.jobs = new Map(); }
  async open() { for (const d of [this.dir, this.saves]) { await fs.mkdir(d, { recursive: true, mode: 0o700 }); await fs.chmod(d, 0o700); for (const f of await fs.readdir(d)) if (f.endsWith('.tmp')) await fs.unlink(path.join(d, f)).catch(() => { }); } this.dummy = await this.hash(crypto.randomBytes(12).toString('hex')); return this; }
  /* scrypt 很吃 CPU 與記憶體：同時最多算幾個，排隊太長就直接拒絕 */
  async slot(f) { if (this.busy >= this.hashing) { if (this.wait.length >= 32) throw new Error('busy'); await new Promise(r => this.wait.push(r)); } else this.busy++; try { return await f(); } finally { const n = this.wait.shift(); if (n) n(); else this.busy--; } }
  async hash(pw, salt = crypto.randomBytes(16)) { const k = await this.slot(() => scrypt(pw.normalize('NFKC'), salt, KEYLEN, KDF)); return { salt: salt.toString('base64'), hash: k.toString('base64'), N: KDF.N }; }
  async verify(pw, h) { const k = await this.slot(() => scrypt(pw.normalize('NFKC'), Buffer.from(h.salt, 'base64'), KEYLEN, { ...KDF, N: h.N })); return same(k, Buffer.from(h.hash, 'base64')); }
  /* 同一個帳號的讀改寫排隊做 */
  line(id, f) { const p = (this.jobs.get(id) || Promise.resolve()).then(f, f), q = p.catch(() => { }).finally(() => { if (this.jobs.get(id) === q) this.jobs.delete(id); }); this.jobs.set(id, q); return p; }
  file(id) { if (!ID.test(id)) throw new Error('bad id'); return path.join(this.dir, id + '.json'); }
  async load(id) { const d = ID.test(id) ? await read(this.file(id)) : null; if (!d) return null; if (d.id !== id || !d.pass?.hash || !d.pass.salt || !Array.isArray(d.sessions)) throw new Error('store_read'); return d; }
  async register(name, pw) {
    const key = nameKey(name); if (!key) return { error: 'bad_name' }; if (!passOk(pw)) return { error: 'bad_pass' }; const id = idOf(key); if (await this.load(id)) return { error: 'taken' };
    const d = { v: 1, id, name: name.normalize('NFKC'), at: this.now(), pass: await this.hash(pw), sessions: [] }; try { await write(this.file(id), d, true); } catch (e) { if (e.code === 'EEXIST') return { error: 'taken' }; throw e; } return this.session(id);
  }
  /* 帳號不存在也照樣算一次雜湊，回應時間與錯誤碼都看不出差別 */
  async login(name, pw) { const key = nameKey(name), d = key && await this.load(idOf(key)), ok = await this.verify(passOk(pw) ? pw : 'x'.repeat(PASS_MIN), d?.pass || this.dummy); return !d || !ok || !passOk(pw) ? { error: 'bad_login' } : this.session(d.id); }
  session(id) { return this.line(id, async () => { const s = crypto.randomBytes(32), now = this.now(), d = await this.load(id); if (!d) return { error: 'bad_login' }; d.sessions = d.sessions.filter(x => x.exp > now).slice(-(SESSIONS - 1)); d.sessions.push({ h: sha(s).toString('base64'), exp: now + this.ttl }); await write(this.file(id), d); return { id, name: d.name, token: `${id}.${s.toString('base64url')}` }; }); }
  async who(token) {
    const m = typeof token === 'string' && /^([0-9a-f]{32})\.([A-Za-z0-9_-]{43})$/.exec(token); if (!m) return null; const d = await this.load(m[1]); if (!d) return null; const h = sha(Buffer.from(m[2], 'base64url')), now = this.now();
    return d.sessions.some(x => same(h, Buffer.from(x.h, 'base64')) && x.exp > now) ? { id: d.id, name: d.name } : null;
  }
  logout(token) { const id = String(token).split('.')[0]; return this.line(id, async () => { const d = await this.load(id); if (!d) return; const h = sha(Buffer.from(String(token).split('.')[1] || '', 'base64url')).toString('base64'); d.sessions = d.sessions.filter(x => x.h !== h); await write(this.file(id), d); }); }
  /* 雲端存檔：rev 每寫一次加一。送來的 rev 要跟現在的一樣才收，不一樣代表別台電腦存過。另留一份一天前的 */
  save(id) { this.file(id); return read(path.join(this.saves, id + '.json')); }
  put(id, rev, text) { return this.line(id, async () => { const f = path.join(this.saves, id + '.json'), old = await this.save(id), now = this.now(); if ((old?.rev || 0) !== rev) return { error: 'conflict', rev: old?.rev || 0 }; if (old) { const b = f.replace(/json$/, 'prev.json'), p = await read(b); if (!p || now - p.at > 864e5) await write(b, old); } await write(f, { rev: rev + 1, at: now, text }); return { rev: rev + 1, at: now }; }); }
}
/* 滑動視窗計數：每把鑰匙在 ms 內最多 max 次。先記再驗，平行猜密碼也繞不過 */
export class Limit {
  constructor(max, ms, now = Date.now) { this.max = max; this.ms = ms; this.now = now; this.m = new Map(); }
  recent(k) { const t = this.now() - this.ms, l = (this.m.get(k) || []).filter(x => x > t); if (l.length) this.m.set(k, l); else this.m.delete(k); return l; }
  hit(k) { const l = this.recent(k); l.push(this.now()); this.m.set(k, l); }
  refund(k) { const l = this.m.get(k); if (l) { l.pop(); if (!l.length) this.m.delete(k); } }
  retry(k) { const l = this.recent(k); return l.length >= this.max ? Math.max(1, Math.ceil((l[0] + this.ms - this.now()) / 1000)) : 0; }
  sweep() { for (const k of [...this.m.keys()]) this.recent(k); }
}
