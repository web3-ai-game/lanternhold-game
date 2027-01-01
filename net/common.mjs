/* 兩種伺服器（本機的 server.mjs、Cloudflare 的 worker.mjs）共用的規矩：名字、密碼長度、限速次數、來源鍵 */
import net from 'node:net';
const MIN = 6e4; export const LIMITS = { pair: [5, 10 * MIN], acct: [30, 10 * MIN], ip: [30, 10 * MIN], reg: [10, 60 * MIN], regAll: [300, 60 * MIN], put: [90, 10 * MIN] };
export const BAD = { bad_name: 400, bad_pass: 400, bad_save: 400, taken: 409, conflict: 409, bad_login: 401, slow: 429 };
export const NAME = /^[\p{L}\p{N}_-]{3,16}$/u, PASS_MIN = 8, PASS_MAX = 128;
/* 名稱先做 NFKC 與小寫，避免用全形字或大小寫冒充別人 */
export const nameKey = n => typeof n === 'string' && n.length <= 64 && NAME.test(n = n.normalize('NFKC')) ? n.toLowerCase() : null;
export const passOk = p => typeof p === 'string' && p.length >= PASS_MIN && p.length <= PASS_MAX;
/* 限速用的來源鍵。IPv6 取 /64，同一個人換尾碼不算新來源 */
export function ipKey(ip = '') { ip = ip.replace(/^::ffff:(?=\d+\.)/i, ''); if (net.isIPv4(ip)) return ip; if (!net.isIPv6(ip)) return '?'; const [a, b] = ip.split('%')[0].split('::'), A = a ? a.split(':') : [], B = b ? b.split(':') : []; return (b === undefined ? A : [...A, ...Array(Math.max(0, 8 - A.length - B.length)).fill('0'), ...B]).slice(0, 4).map(x => parseInt(x, 16).toString(16)).join(':'); }
export const fail = code => Object.assign(new Error(code), { code });
