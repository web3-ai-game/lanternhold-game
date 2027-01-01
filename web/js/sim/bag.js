/* 背包：固定格數的陣列，每格是 null 或 { id, n }。每個動作不是全成就是全不動，不會做一半。
   defs：物品表，stack 是一格最多疊幾個 */
const cap = (defs, id) => defs[id]?.stack || 1;
export const count = (bag, id) => bag.reduce((s, q) => s + (q && q.id === id ? q.n : 0), 0);
export const room = (bag, defs, id) => bag.reduce((s, q) => s + (!q ? cap(defs, id) : q.id === id ? cap(defs, id) - q.n : 0), 0);
export function add(bag, defs, id, n) {
  if (!defs[id] || room(bag, defs, id) < n) return false; const m = cap(defs, id);
  for (const q of bag) if (n && q && q.id === id) { const k = Math.min(n, m - q.n); q.n += k; n -= k; }
  for (let i = 0; n && i < bag.length; i++) if (!bag[i]) { const k = Math.min(n, m); bag[i] = { id, n: k }; n -= k; }
  return true;
}
/* 從後面的格子先扣，前面排好的不會被挖洞 */
export function take(bag, id, n) { if (count(bag, id) < n) return false; for (let i = bag.length - 1; n && i >= 0; i--) if (bag[i]?.id === id) { const k = Math.min(n, bag[i].n); bag[i].n -= k; n -= k; if (!bag[i].n) bag[i] = null; } return true; }
/* 搬、併、拆、換。n 省略就是整疊 */
export function move(bag, defs, from, to, n) {
  const a = bag[from], b = bag[to]; if (!a || from === to) return 'empty'; n ??= a.n; if (n > a.n) return 'count';
  if (!b) { bag[to] = { id: a.id, n }; a.n -= n; } else if (b.id === a.id) { const k = Math.min(n, cap(defs, a.id) - b.n); if (!k) return 'full'; b.n += k; a.n -= k; } else if (n === a.n) { bag[to] = a; bag[from] = b; return null; } else return 'full';
  if (!a.n) bag[from] = null; return null;
}
/* 整理：併疊，品質高的在前，同品質照物品表的順序 */
export function sort(bag, defs) { const sum = new Map(), ord = Object.keys(defs); for (const q of bag) if (q) sum.set(q.id, (sum.get(q.id) || 0) + q.n); bag.fill(null); for (const [id, n] of [...sum].sort(([a], [b]) => defs[b].q - defs[a].q || ord.indexOf(a) - ord.indexOf(b))) add(bag, defs, id, n); }
