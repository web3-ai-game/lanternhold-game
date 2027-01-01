/* 分區反覆進出的記憶體測試：node test/shot.mjs <暫存>/z.jpg 1280 720 1 mouse "" test/zones.js。每圈繞遍大廳、礦坑、湖、雪原，貼圖與幾何數要回到同一水位 */
const go = async (x, n) => { await ev(`(() => { const e = __lh.world.ents.get('player'); e.x = ${x}; e.z = ${-n}; e.y = __lh.world.terrain.height(e.x, e.z); e.vx = e.vz = 0; __lh.cam.y = null; __lh.view.land.last = null; })()`); await sleep(900); }, st = [];
for (let k = 0; k < 7; k++) { for (const p of [[-36, -3], [126, -3], [-142, -99], [250, 250]]) await go(...p); st.push(await ev('(() => { const m = __lh.view.r.info.memory; return [m.geometries, m.textures, __lh.view.land.zones.filter(z => z.on).length]; })()')); }
log('每圈 [幾何, 貼圖, 開著的分區]', JSON.stringify(st));
