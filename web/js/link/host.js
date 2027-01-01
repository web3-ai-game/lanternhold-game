/* 主持人：擁有世界與 bot，吃進「過了多久、玩家想做什麼」，吐出畫面要的快照。瀏覽器、測試、以後的伺服器都用這一份 */
import { World, STEP } from '../sim/world.js';
import { pack, unpack } from '../sim/save.js';
import { DeerBot } from '../bot/deer.js';
import { Life } from '../bot/life.js';
import { dawn } from '../sim/errand.js';
const MOST = 5 * 864e5;      // 離線太久，居民只補最後這幾天，其餘日子只換日與到期
export class Host {
  constructor(data, o) { this.data = data; this.boot(o); }
  boot({ text, seed, now, tz, bots }) {
    const { map, abil, econ } = this.data, s = text ? unpack(text, econ).state : null, w = new World(map, abil, { econ, seed, now, tz, state: s }), b = new DeerBot('deer', map.deer.path, () => w.dice.roll('bot.deer')); if (s?.bots?.deer) b.load(s.bots.deer);
    this.wild = this.town = this.mart = -1; this.world = w; this.bots = { deer: b }; if (econ.life) { w.settle(bots ?? this.data.bots ?? econ.life.bots); dawn(w); this.life = new Life(w, s?.bots?.life); this.bots.life = this.life; } this.acc = 0; this.keep = { cast: null, jump: false }; this.prev = {}; for (const e of w.ents.values()) e.cmd = { mx: 0, mz: 0, walk: false, jump: false, face: null, cast: null }; if (s) this.away = this.skip(now); else this.away = 0; for (const id of w.folk.keys()) w.touch(id);
  }
  save(at) { return pack({ ...this.world.dump(), bots: Object.fromEntries(Object.entries(this.bots).map(([k, b]) => [k, b.dump()])) }, at); }
  /* 補時間：短的撥鐘就好，久的讓居民把這段日子過完 */
  skip(to) { const w = this.world, s = (to - w.now) / 1000; if (!this.life || s <= 5) return w.advance(to); if (to - w.now > MOST) w.clock(to - MOST); this.life.pass(w, to); w.away(s, new Set(Object.keys(this.life.b))); return s; }
  /* m：{ dt 秒, now, c 移動意圖, ops 一次性指令, still 停住 bot（測試用） } */
  frame(m) {
    const w = this.world, k = this.keep, dt = Math.max(0, Math.min(.1, m.dt || 0)); this.acc += dt; if (m.c) { k.cast = m.c.cast || k.cast; k.jump ||= !!m.c.jump; } for (const o of m.ops || []) w.order('player', o); let n = 0;
    if (this.acc >= STEP && m.c) { w.command('player', { ...m.c, cast: k.cast, jump: k.jump }); k.cast = null; k.jump = false; }
    while (this.acc >= STEP && n++ < 7) { for (const e of w.ents.values()) { const p = this.prev[e.id] ||= {}; p.x = e.x; p.y = e.y; p.z = e.z; p.yaw = e.yaw; } if (!m.still) for (const i in this.bots) this.bots[i].think(w, STEP); w.step(); this.acc -= STEP; } if (n >= 7) this.acc = 0;
    /* 分頁藏起來或電腦睡著：現實時間跑在前面就補上 */
    const gap = m.now - w.now; if (gap > 1500) this.skip(m.now); return this.snap();
  }
  snap() { const w = this.world, s = { a: this.acc / STEP, jump: this.keep.jump, tick: w.tick, now: w.now, day: w.day, ents: [...w.ents.values()], prev: this.prev, ev: w.events, sky: w.sky, lift: w.lift }; w.events = []; if (w.cold && (w.tick % 30 < 7 || s.ev.some(e => e.k === 'cold'))) s.cold = w.cold; if (w.wild !== this.wild) { this.wild = w.wild; s.nodes = w.nodes; } if (w.townRev !== this.town) { this.town = w.townRev; s.town = w.town; } if (w.dirty.has('player')) s.me = w.folk.get('player'); if (w.martRev !== this.mart) { this.mart = w.martRev; s.mart = w.mart; } this.changed = w.dirty.has('player'); w.dirty.clear(); return s; }
}
