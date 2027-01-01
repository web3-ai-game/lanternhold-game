import { fail } from './common.mjs';
/* 驗 Google 的簽名與每一個欄位，少一項都不算 */
export async function verify(tok, aud, now, keys) {
  const p = tok.split('.'); if (p.length !== 3) throw fail('token'); const dec = s => JSON.parse(Buffer.from(s, 'base64url').toString('utf8')), h = dec(p[0]); if (h.alg !== 'RS256' || !h.kid) throw fail('alg'); const k = (await keys()).find(x => x.kid === h.kid && x.kty === 'RSA'); if (!k) throw fail('kid');
  const key = await globalThis.crypto.subtle.importKey('jwk', { kty: 'RSA', n: k.n, e: k.e }, { name: 'RSASSA-PKCS1-v1_5', hash: 'SHA-256' }, false, ['verify']); if (!await globalThis.crypto.subtle.verify('RSASSA-PKCS1-v1_5', key, Buffer.from(p[2], 'base64url'), new TextEncoder().encode(`${p[0]}.${p[1]}`))) throw fail('sig');
  const c = dec(p[1]), t = now / 1000; if (!['https://accounts.google.com', 'accounts.google.com'].includes(c.iss) || c.aud !== aud || !(c.exp > t) || !(c.iat < t + 300) || typeof c.sub !== 'string' || !/^\d{5,40}$/.test(c.sub)) throw fail('claims'); return c;
}
