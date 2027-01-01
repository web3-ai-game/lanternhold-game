/* 可重現的亂數 */
export function rng(seed) { let s = seed >>> 0; return () => { s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
/* 會跟著存檔走的亂數：每個用途一條獨立的流，多擲一次甲不會改變乙 */
export class Dice {
  constructor(seed, s) { this.seed = seed >>> 0; this.s = { ...s }; }
  roll(name) { let s = this.s[name] ?? [...name].reduce((h, c) => Math.imul(h ^ c.charCodeAt(0), 16777619), this.seed ^ 0x811C9DC5) >>> 0; s = s + 0x6D2B79F5 >>> 0; this.s[name] = s; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }
}
