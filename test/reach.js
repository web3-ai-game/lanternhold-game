/* 工作台旁站著有事找你的工匠：走到台前按 F 要開台子，走到人前要開聊天。
   CLOCK=11 node test/shot.mjs <暫存>/r.jpg 1280 720 1 mouse "" test/reach.js */
log(await ev(`(async () => { const L = await (await fetch('data/life.json')).json(), names = L.names || L.roster || L.folk;  __lh.freeze = true; const u = __lh.hud.use || __lh.use, w = __lh.world, me = w.ents.get('player'), old = u.sign, res = []; u.sign = () => true;
  for (const e of w.ents.values()) { if (e.kind !== 'folk') continue; const b = names.find(q => q.id === e.id), p = b?.post; if (!p || typeof p[0] !== 'number') continue;
    const s = w.layout.stations.map(s => [Math.hypot(s.x - p[0], s.n - p[1]), s]).sort((a, b) => a[0] - b[0])[0]; if (s[0] > 4) continue;
    e.x = p[0]; e.z = -p[1]; e.y = w.terrain.height(p[0], p[1], 1); e.rest = null; const at = (x, n) => { me.x = x; me.z = -n; me.y = w.terrain.height(x, n, 1); me.ground = true; me.mount = null; const o = u.near(me); return o && o.k + ':' + o.id; }, t = Math.atan2(p[0] - s[1].x, p[1] - s[1].n);
    let desk = 0, talk = 0, N = 12; for (let i = 0; i < N; i++) { const a = i / N * Math.PI * 2; if (at(s[1].x + Math.sin(a) * 1.4, s[1].n + Math.cos(a) * 1.4) === 'station:' + s[1].st) desk++; } for (const r of [1, 1.4]) if (at(p[0] + Math.sin(t) * r, p[1] + Math.cos(t) * r) === 'folk:' + e.id) talk++; res.push(e.id + '/' + s[1].st + ' 台距 ' + s[0].toFixed(1) + ' 開台 ' + desk + '/12 開聊天 ' + talk + '/2'); }
  u.sign = old; return res.join('；') || '沒找到人 ' + Object.keys(__lh) + ' | ' + Object.keys(w); })()`));
