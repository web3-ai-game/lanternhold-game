/* 燈塢在 Cloudflare 上的伺服器：帳號、雲端存檔、Google 登入。網頁檔由 Cloudflare 直接送，只有首頁、登入頁與 /api/ 會進來這裡。
   資料放 D1（net/schema.sql）。環境變數：ORIGIN（正式網址）、GOOGLE_ID（Google 的用戶端編號，公開值；沒填就不顯示 Google 按鈕）。不需要任何 secret。
   任何讀寫或驗證出錯一律當成拒絕 */
import crypto from 'node:crypto'; import { promisify } from 'node:util'; import { LIMITS, BAD, fail, NAME, PASS_MIN, nameKey, passOk, ipKey } from './common.mjs'; import { verify } from './google.mjs'; import { unpack } from '../web/js/sim/save.js';
import base from '../web/data/econ.json'; import hold from '../web/data/hold.json'; import home from '../web/data/home.json'; import life from '../web/data/life.json';
const econ = { ...base, hold, home, life }, DAY = 864e5, TTL = 30 * DAY, SESSIONS = 5, MAX = 9e5, scrypt = promisify(crypto.scrypt), N = 16384, rnd = n => crypto.randomBytes(n), sha = t => crypto.createHash('sha256').update(t).digest(), idOf = k => sha(k).toString('hex').slice(0, 32);
const kdf = (pw, salt, n) => scrypt(pw.normalize('NFKC'), salt, 32, { N: n, r: 8, p: 1, maxmem: 64 * 1024 * 1024 }), same = (a, b) => a.length === b.length && crypto.timingSafeEqual(a, b);
const json = (code, o, h = {}) => new Response(JSON.stringify(o), { status: code, headers: { 'content-type': 'application/json', 'cache-control': 'no-store', 'x-content-type-options': 'nosniff', ...h } });
const jar = (q, k) => (q.headers.get('cookie') || '').split(/; */).find(c => c.startsWith(k + '='))?.slice(k.length + 1);

class App {
  constructor(q, env) { this.q = q; this.db = env.DB; this.env = env; this.now = Date.now(); this.ip = ipKey(q.headers.get('cf-connecting-ip') || ''); this.https = env.ORIGIN.startsWith('https:'); this.ck = this.https ? '__Host-lh' : 'lh'; }
  one(sql, ...a) { return this.db.prepare(sql).bind(...a).first(); }
  run(sql, ...a) { return this.db.prepare(sql).bind(...a).run(); }
  cookie(v, age) { return `${this.ck}=${v}; Path=/; HttpOnly; SameSite=Lax; Max-Age=${age}${this.https ? '; Secure' : ''}`; }
  async body(max) { const b = await this.q.arrayBuffer().catch(() => { throw fail('json'); }); if (b.byteLength > max) throw fail('big'); let o; try { o = JSON.parse(new TextDecoder().decode(b)); } catch { throw fail('json'); } if (!o || typeof o !== 'object') throw fail('json'); return o; }
  /* 限速：先記一次再驗，平行猜密碼也繞不過；成功的退回。回傳還要等幾秒，0 是放行 */
  async hit(kind, key) { const [max, ms] = LIMITS[kind], t = this.now, r = await this.one('INSERT INTO hits (k, n, reset) VALUES (?1, 1, ?2) ON CONFLICT (k) DO UPDATE SET n = CASE WHEN reset <= ?3 THEN 1 ELSE n + 1 END, reset = CASE WHEN reset <= ?3 THEN ?2 ELSE reset END RETURNING n, reset', `${kind}|${key}`, t + ms, t); return r.n > max ? Math.max(1, Math.ceil((r.reset - t) / 1000)) : 0; }
  async hits(l) { return Math.max(...await Promise.all(l.map(([a, b]) => this.hit(a, b)))); }
  refund(l) { return this.db.batch(l.map(([a, b]) => this.db.prepare('UPDATE hits SET n = MAX(0, n - 1) WHERE k = ?').bind(`${a}|${b}`))); }
  async who() { const t = jar(this.q, this.ck); if (!/^[A-Za-z0-9_-]{43}$/.test(t || '')) return null; this.tok = sha(t).toString('base64'); return this.one('SELECT u.id, u.name FROM sessions s JOIN users u ON u.id = s.uid WHERE s.h = ? AND s.exp > ?', this.tok, this.now); }
  async session(id) { const t = rnd(32).toString('base64url'); await this.db.batch([this.db.prepare('INSERT INTO sessions (h, uid, exp) VALUES (?, ?, ?)').bind(sha(t).toString('base64'), id, this.now + TTL), this.db.prepare('DELETE FROM sessions WHERE uid = ?1 AND (exp <= ?2 OR h NOT IN (SELECT h FROM sessions WHERE uid = ?1 ORDER BY exp DESC LIMIT ?3))').bind(id, this.now, SESSIONS)]); return this.cookie(t, TTL / 1000); }
  async enter(u) { return json(200, { ok: true, name: u.name }, { 'set-cookie': await this.session(u.id) }); }
  no(err, retry) { return json(BAD[err] || 400, { err, retry }); }

  async register() {
    const { name, pass } = await this.body(4096), key = nameKey(name); if (!key) return this.no('bad_name'); if (!passOk(pass)) return this.no('bad_pass'); const L = [['reg', this.ip], ['regAll', '*']], s = await this.hits(L); if (s) return this.no('slow', s);
    const salt = rnd(16), h = await kdf(pass, salt, N), u = { id: idOf('acct:' + key), name: name.normalize('NFKC') }, r = await this.run('INSERT INTO users (id, key, name, at, salt, hash, n) VALUES (?, ?, ?, ?, ?, ?, ?) ON CONFLICT DO NOTHING', u.id, key, u.name, this.now, salt.toString('base64'), h.toString('base64'), N); return r.meta.changes === 1 ? this.enter(u) : this.no('taken');
  }
  /* 帳號不存在、或只用 Google 登入的，也照樣算一次雜湊，回應時間與錯誤碼都看不出差別 */
  async login() {
    const { name, pass } = await this.body(4096), key = nameKey(name), L = [['pair', `${key || '?'}|${this.ip}`], ['acct', key || '?'], ['ip', this.ip]], s = await this.hits(L); if (s) return this.no('slow', s); const u = key && await this.one('SELECT id, name, salt, hash, n FROM users WHERE key = ?', key), real = !!(u?.hash && u.salt);
    const h = await kdf(passOk(pass) ? pass : 'x'.repeat(PASS_MIN), real ? Buffer.from(u.salt, 'base64') : Buffer.alloc(16), real ? u.n : N); if (!real || !passOk(pass) || !same(h, Buffer.from(u.hash, 'base64'))) return this.no('bad_login'); await this.refund(L); return this.enter(u);
  }
  async logout(me) { if (me) await this.run('DELETE FROM sessions WHERE h = ?', this.tok); return json(200, { ok: true }, { 'set-cookie': this.cookie('', 0) }); }
  async load(me) { const s = await this.one('SELECT rev, at, text FROM saves WHERE uid = ?', me.id); return json(200, s || { rev: 0, at: 0, text: null }); }
  /* rev 每寫一次加一。送來的 rev 要跟現在的一樣才收，不一樣代表別台電腦存過。另留一份一天前的 */
  async put(me) {
    const s = await this.hit('put', me.id); if (s) return this.no('slow', s); const { rev, text } = await this.body(MAX * 1.2); if (!Number.isSafeInteger(rev) || rev < 0 || typeof text !== 'string') return this.no('bad_save'); if (text.length > MAX) throw fail('big'); try { unpack(text, econ); } catch { return this.no('bad_save'); }
    const t = this.now, r = rev === 0 ? await this.one('INSERT INTO saves (uid, rev, at, text) VALUES (?, 1, ?, ?) ON CONFLICT (uid) DO NOTHING RETURNING rev', me.id, t, text) : await this.one('UPDATE saves SET prev_text = CASE WHEN prev_at IS NULL OR ?1 - prev_at > 86400000 THEN text ELSE prev_text END, prev_at = CASE WHEN prev_at IS NULL OR ?1 - prev_at > 86400000 THEN at ELSE prev_at END, rev = rev + 1, at = ?1, text = ?2 WHERE uid = ?3 AND rev = ?4 RETURNING rev', t, text, me.id, rev);
    if (r) return json(200, { ok: true, rev: r.rev, at: t }); const c = await this.one('SELECT rev FROM saves WHERE uid = ?', me.id); return json(409, { err: 'conflict', rev: c?.rev || 0 });
  }
  /* Google 登入：只拿一張 Google 簽名的身分證明（id_token），自己驗簽，不換 access token，所以不需要 secret。
     只要名字，不要信箱；存的是 Google 給的編號。state 與 nonce 放在十分鐘的 cookie，別人拿到連結也用不了 */
  google() {
    if (!this.env.GOOGLE_ID) return json(404, { err: 'none' }); const state = rnd(24).toString('base64url'), nonce = rnd(24).toString('base64url'), u = new URL('https://accounts.google.com/o/oauth2/v2/auth'); for (const [k, v] of Object.entries({ client_id: this.env.GOOGLE_ID, redirect_uri: this.env.ORIGIN + '/api/google/back', response_type: 'id_token', response_mode: 'form_post', scope: 'openid profile', prompt: 'select_account', state, nonce })) u.searchParams.set(k, v);
    return json(200, { to: u.href }, { 'set-cookie': `__Host-lhg=${state}.${nonce}; Path=/; HttpOnly; Secure; SameSite=None; Max-Age=600` });
  }
  async back() {
    const go = (to, ...ck) => { const h = new Headers({ location: to, 'cache-control': 'no-store' }); for (const c of ['__Host-lhg=; Path=/; HttpOnly; Secure; SameSite=None; Max-Age=0', ...ck]) h.append('set-cookie', c); return new Response(null, { status: 303, headers: h }); };
    try {
      if (!this.env.GOOGLE_ID) throw fail('off'); const s = await this.hit('ip', this.ip); if (s) throw fail('slow'); const f = new URLSearchParams(await this.q.text()), [state, nonce] = (jar(this.q, '__Host-lhg') || '').split('.'); if (!state || !nonce || f.get('state') !== state) throw fail('state');
      const c = await verify(f.get('id_token') || '', this.env.GOOGLE_ID, this.now, () => this.keys()); if (c.nonce !== nonce) throw fail('nonce'); await this.refund([['ip', this.ip]]); const u = await this.one('SELECT id, name FROM users WHERE google = ?', c.sub) || await this.join(c); return go('/', await this.session(u.id));
    } catch (e) { console.error('google', e.code || e.message); return go('/login.html?e=google'); }
  }
  async keys() { const r = await fetch('https://www.googleapis.com/oauth2/v3/certs', { cf: { cacheTtl: 3600, cacheEverything: true } }); if (!r.ok) throw fail('keys'); return (await r.json()).keys; }
  /* 第一次用 Google 來：用他的名字開帳號，撞名就加數字 */
  async join(c) {
    const s = await this.hits([['reg', this.ip], ['regAll', '*']]); if (s) throw fail('slow'); const raw = String(c.given_name || c.name || '').normalize('NFKC').replace(/[^\p{L}\p{N}_-]/gu, '').slice(0, 11), b = NAME.test(raw) ? raw : 'Lantern', id = idOf('google:' + c.sub);
    for (let i = 0; i < 6; i++) { const name = i || b === 'Lantern' ? b + crypto.randomInt(1000, 99999) : b, key = nameKey(name); if (!key) continue; const r = await this.run('INSERT INTO users (id, key, name, at, google) VALUES (?, ?, ?, ?, ?) ON CONFLICT DO NOTHING', id, key, name, this.now, c.sub); if (r.meta.changes === 1) return { id, name }; const u = await this.one('SELECT id, name FROM users WHERE google = ?', c.sub); if (u) return u; } throw fail('name');
  }
  async sweep() { await this.db.batch([this.db.prepare('DELETE FROM hits WHERE reset <= ?').bind(this.now), this.db.prepare('DELETE FROM sessions WHERE exp <= ?').bind(this.now)]); }
}
const LOCK = { 'cache-control': 'no-store', 'x-content-type-options': 'nosniff', 'x-frame-options': 'DENY', 'referrer-policy': 'same-origin' };
export default {
  async fetch(q, env, ctx) {
    const url = new URL(q.url), p = url.pathname, m = q.method;
    try {
      const a = new App(q, env);
      if (p.startsWith('/api/')) {
        const r = `${m} ${p.slice(5)}`; if (r === 'POST google/back') return await a.back(); if (r === 'GET config') return json(200, { google: !!env.GOOGLE_ID }); if (!['GET me', 'POST register', 'POST login', 'POST logout', 'POST google', 'GET save', 'PUT save'].includes(r)) return json(404, { err: 'none' });
        if (m !== 'GET' && q.headers.get('origin') !== env.ORIGIN) return json(403, { err: 'origin' }); if (r === 'POST register') return await a.register(); if (r === 'POST login') { if (Math.random() < .02) ctx.waitUntil(a.sweep()); return await a.login(); } if (r === 'POST google') return a.google();
        const me = await a.who(); if (r === 'POST logout') return await a.logout(me); if (!me) return json(401, { err: 'out' }); if (r === 'GET me') return json(200, { id: me.id.slice(0, 16), name: me.name }); return await (r === 'GET save' ? a.load(me) : a.put(me));
      }
      if (m !== 'GET' && m !== 'HEAD') return json(405, { err: 'method' }); const gate = p === '/' || p === '/index.html', door = p === '/login.html'; if (!gate && !door) return env.ASSETS.fetch(q);
      const me = await a.who(), go = to => new Response(null, { status: 302, headers: { location: to, 'cache-control': 'no-store' } }); if (gate && !me) return go('/login.html'); if (door && me) return go('/'); const f = await env.ASSETS.fetch(new Request(new URL(gate ? '/index.html' : '/login.html', url))), h = new Headers(f.headers); for (const k in LOCK) h.set(k, LOCK[k]); return new Response(f.body, { status: f.status, headers: h });
    } catch (e) { if (e.code === 'json') return json(400, { err: 'bad' }); if (e.code === 'big') return json(413, { err: 'big' }); console.error(m, p, e.message); return json(500, { err: 'down' }); }
  },
};
