/* 燈塢的伺服器：網頁檔＋帳號＋雲端存檔，零相依。node net/server.mjs
   環境變數：LH_HOST（預設 127.0.0.1）、LH_PORT（8795）、LH_DATA（帳號與存檔放哪，必填）、LH_ORIGIN（正式網址，例 https://lantern.example.com）、LH_PROXY=1（前面有反向代理）、LH_WEB（網頁資料夾）
   不需要任何 secret。遊戲首頁沒登入就轉去登入頁；寫入的請求只收自己網址開的頁面 */
import http from 'node:http'; import net from 'node:net'; import fs from 'node:fs/promises'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
import { Store, Limit } from './store.mjs'; import { LIMITS, BAD, nameKey, ipKey } from './common.mjs'; import { unpack } from '../web/js/sim/save.js';
const MIN = 6e4, MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.json': 'application/json', '.webp': 'image/webp', '.png': 'image/png', '.pk': 'application/octet-stream' };
export const loopback = h => h === 'localhost' || h === '::1' || net.isIPv4(h) && h.startsWith('127.');
const body = (q, max) => new Promise((ok, no) => { const l = []; let n = 0; q.on('data', d => { n += d.length; if (n > max) { no(Object.assign(new Error('big'), { code: 'big' })); q.pause(); } else l.push(d); }); q.on('end', () => { try { const o = JSON.parse(Buffer.concat(l).toString('utf8')); o && typeof o === 'object' ? ok(o) : no(Object.assign(new Error('json'), { code: 'json' })); } catch { no(Object.assign(new Error('json'), { code: 'json' })); } }); q.on('error', no); });

export async function createServer({ host = '127.0.0.1', port = 8795, data, web = fileURLToPath(new URL('../web', import.meta.url)), origin = null, proxy = false, limits = {}, ttl, now = Date.now } = {}) {
  if (!data) throw new Error('要指定 LH_DATA'); if (!origin && (!loopback(host) || proxy)) throw new Error('對外開放要指定 LH_ORIGIN'); if (origin && new URL(origin).origin !== origin) throw new Error('LH_ORIGIN 只能是網址開頭，結尾不加斜線');
  web = path.resolve(web); const store = await new Store(data, { ttl, now }).open(), lim = Object.fromEntries(Object.entries({ ...LIMITS, ...limits }).map(([k, [n, ms]]) => [k, new Limit(n, ms, now)])), econ = JSON.parse(await fs.readFile(path.join(web, 'data/econ.json'), 'utf8')); for (const k of ['hold', 'home', 'life']) econ[k] = JSON.parse(await fs.readFile(path.join(web, `data/${k}.json`), 'utf8'));
  const secure = !!origin?.startsWith('https:'), CK = secure ? '__Host-lh' : 'lh', cookie = (v, age) => `${CK}=${v}; Path=/; HttpOnly; SameSite=Lax; Max-Age=${age}${secure ? '; Secure' : ''}`, token = q => (q.headers.cookie || '').split(/; */).find(c => c.startsWith(CK + '='))?.slice(CK.length + 1), ipOf = q => ipKey(proxy ? String(q.headers['x-forwarded-for'] || '').split(',').at(-1).trim() : q.socket.remoteAddress);
  const own = q => { const o = q.headers.origin; if (origin) return o === origin; const p = srv.address().port; return o === `http://127.0.0.1:${p}` || o === `http://localhost:${p}`; };
  const guard = async (ks, f) => { const s = Math.max(...ks.map(([l, k]) => l.retry(k))); if (s) return { error: 'slow', retry: s }; for (const [l, k] of ks) l.hit(k); const r = await f(); if (!r.error) for (const [l, k] of ks) l.refund(k); return r; };
  const API = {
    'GET config': async (q, send) => send(200, { google: false }),
    'GET me': async (q, send, me) => me ? send(200, { id: me.id.slice(0, 16), name: me.name }) : send(401, { err: 'out' }),
    'POST register': async (q, send) => { const { name, pass } = await body(q, 4096), ip = ipOf(q), s = Math.max(lim.reg.retry(ip), lim.regAll.retry('*')); if (s) return send(429, { err: 'slow', retry: s }); lim.reg.hit(ip); lim.regAll.hit('*'); const r = await store.register(name, pass); if (r.error) { lim.reg.refund(ip); lim.regAll.refund('*'); lim.ip.hit(ip); } enter(send, r); },
    'POST login': async (q, send) => { const { name, pass } = await body(q, 4096), ip = ipOf(q), k = nameKey(name) || '?'; enter(send, await guard([[lim.pair, k + '|' + ip], [lim.acct, k], [lim.ip, ip]], () => store.login(name, pass))); },
    'POST logout': async (q, send, me) => { if (me) await store.logout(token(q)); send(200, { ok: true }, { 'set-cookie': cookie('', 0) }); },
    'GET save': async (q, send, me) => { if (!me) return send(401, { err: 'out' }); const s = await store.save(me.id); send(200, s || { rev: 0, at: 0, text: null }); },
    'PUT save': async (q, send, me) => {
      if (!me) return send(401, { err: 'out' }); const s = lim.put.retry(me.id); if (s) return send(429, { err: 'slow', retry: s }); lim.put.hit(me.id); const { rev, text } = await body(q, 3e6); if (!Number.isSafeInteger(rev) || rev < 0 || typeof text !== 'string') return send(400, { err: 'bad_save' });
      try { unpack(text, econ); } catch { return send(400, { err: 'bad_save' }); } const r = await store.put(me.id, rev, text); send(r.error ? 409 : 200, r.error ? { err: r.error, rev: r.rev } : { ok: true, ...r });
    },
  };
  const enter = (send, r) => r.error ? send(BAD[r.error] || 400, { err: r.error, retry: r.retry }) : send(200, { ok: true, name: r.name }, { 'set-cookie': cookie(r.token, Math.floor(store.ttl / 1000)) });
  const srv = http.createServer(async (q, r) => {
    const send = (code, o, h = {}) => { r.writeHead(code, { 'content-type': 'application/json', 'cache-control': 'no-store', 'x-content-type-options': 'nosniff', ...h }); r.end(JSON.stringify(o)); };
    try {
      let p; try { p = decodeURIComponent(q.url.split('?')[0]); } catch { return send(400, { err: 'bad' }); }
      if (p.startsWith('/api/')) { const f = Object.hasOwn(API, `${q.method} ${p.slice(5)}`) && API[`${q.method} ${p.slice(5)}`]; if (!f) return send(404, { err: 'none' }); if (q.method !== 'GET' && !own(q)) return send(403, { err: 'origin' }); return await f(q, send, await store.who(token(q))); }
      if (q.method !== 'GET' && q.method !== 'HEAD') return send(405, { err: 'method' }); const gate = p === '/' || p === '/index.html', door = p === '/login.html', go = to => { r.writeHead(302, { location: to, 'cache-control': 'no-store' }); r.end(); };
      if (gate || door) { const me = await store.who(token(q)); if (gate && !me) return go('/login.html'); if (door && me) return go('/'); }
      const f = path.join(web, p.endsWith('/') ? p + 'index.html' : p), type = MIME[path.extname(f)]; if (!f.startsWith(web + path.sep) || p.includes('\0') || p.split('/').some(s => s.startsWith('.')) || !type) return send(404, { err: 'none' });
      const st = await fs.stat(f).catch(() => null); if (!st?.isFile()) return send(404, { err: 'none' }); const tag = `"${st.size.toString(36)}-${Math.floor(st.mtimeMs).toString(36)}"`, H = { 'content-type': type, etag: tag, 'cache-control': gate || door ? 'no-store' : p.startsWith('/assets/ui/') ? 'max-age=86400' : 'no-cache',      // 介面圖存一天：斷線時視窗外框才不會破。換圖要換檔名
        'x-content-type-options': 'nosniff', 'x-frame-options': 'DENY', 'referrer-policy': 'same-origin' };
      if (q.headers['if-none-match'] === tag && !gate && !door) { r.writeHead(304, H); return r.end(); } const b = q.method === 'HEAD' ? null : await fs.readFile(f); r.writeHead(200, { ...H, 'content-length': st.size }); r.end(b);
    } catch (e) { if (r.headersSent) return r.destroy(); if (e.code === 'json') return send(400, { err: 'bad' }); if (e.code === 'big') return send(413, { err: 'big' }, { connection: 'close' }); console.error(q.method, q.url.split('?')[0], e.message); send(500, { err: 'down' }); }
  });
  srv.requestTimeout = 30000; const sweep = setInterval(() => Object.values(lim).forEach(l => l.sweep()), 5 * MIN); sweep.unref(); srv.on('close', () => clearInterval(sweep)); await new Promise((ok, no) => { srv.once('error', no); srv.listen(port, host, ok); }); return srv;
}
if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) { const E = process.env, s = await createServer({ host: E.LH_HOST || '127.0.0.1', port: +(E.LH_PORT || 8795), data: E.LH_DATA, web: E.LH_WEB || undefined, origin: E.LH_ORIGIN || null, proxy: E.LH_PROXY === '1' }); console.log(`燈塢在 http://${s.address().address}:${s.address().port}`); for (const k of ['SIGINT', 'SIGTERM']) process.on(k, () => { s.close(() => process.exit(0)); s.closeIdleConnections(); setTimeout(() => process.exit(0), 5000).unref(); }); }
