/* 測試共用：讀進跟網頁同一份資料 */
import { readFileSync, existsSync } from 'node:fs';
const U = f => new URL('../web/data/' + f, import.meta.url); export const J = f => JSON.parse(readFileSync(U(f)));
const home = J('home.json'); export const map = { ...J('map.json'), home: home.site, homeItems: home, rooms: J('rooms.json'), kits: Object.fromEntries(['fort', 'props', 'houses', 'gothic', 'craft', 'build'].filter(k => existsSync(U(k + '.json'))).map(k => [k, J(k + '.json')])) };
map.nav = J('nav.json');
export const abil = J('abilities.json'), econ = { ...J('econ.json'), hold: J('hold.json'), home, life: J('life.json') }, nav = J('nav.json'), T0 = Date.UTC(2026, 11, 27, 1);
