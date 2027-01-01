/* 登入與註冊。只負責表單：帳號對不對由伺服器說了算，連不上就照實說，不放行。
   伺服器：POST api/login、api/register，收 {name, pass}，成功回 200 並設好 cookie；失敗回 {err, retry}。api/google 是整頁跳轉 */
const W = {
  en: { gfail: 'Google sign-in didn’t finish. Try again.', tag: 'A snowbound town of 24 neighbours, and a house in it that’s yours.', in: 'Sign in', up: 'Create an account', name: 'Name', pass: 'Password', nameN: '3 to 16 letters or numbers', passN: 'At least 8 characters. There’s no email on file, so a lost password can’t be reset.', show: 'Show', hide: 'Hide', or: 'or', google: 'Continue with Google', askIn: 'New here?', askUp: 'Already have an account?', pc: 'Lanternhold plays on a computer with a keyboard and mouse. You can still set up your account here.', wait: 'One moment…', bad_name: 'Use 3 to 16 letters or numbers, no spaces.', bad_pass: 'Use at least 8 characters.', noname: 'Enter your name.', nopass: 'Enter your password.', bad_login: 'That name and password don’t match.', taken: 'That name is taken. Try another.', slow: s => `Too many tries. Wait ${s} seconds, then try again.`, down: 'Can’t reach Lanternhold right now. Try again in a minute.' },
  'zh-Hant': { gfail: 'Google 登入沒有完成，請再試一次。', tag: '大雪封山的小鎮，二十四位鄰居，還有一間你自己的屋子。', in: '登入', up: '建立帳號', name: '名字', pass: '密碼', nameN: '3 到 16 個字母、數字或中文', passN: '至少 8 個字。我們沒有你的信箱，忘記密碼就找不回來。', show: '顯示', hide: '隱藏', or: '或', google: '使用 Google 繼續', askIn: '第一次來？', askUp: '已經有帳號？', pc: '燈塢要用電腦的鍵盤和滑鼠玩。你可以先在這裡建好帳號。', wait: '請稍候…', bad_name: '請用 3 到 16 個字母、數字或中文，不能有空格。', bad_pass: '密碼至少要 8 個字。', noname: '請輸入名字。', nopass: '請輸入密碼。', bad_login: '名字或密碼不對。', taken: '這個名字有人用了，換一個試試。', slow: s => `試太多次了，請等 ${s} 秒再試。`, down: '現在連不上燈塢，請一分鐘後再試。' },
  'zh-Hans': { gfail: 'Google 登录没有完成，请再试一次。', tag: '大雪封山的小镇，二十四位邻居，还有一间你自己的屋子。', in: '登录', up: '创建账号', name: '名字', pass: '密码', nameN: '3 到 16 个字母、数字或中文', passN: '至少 8 个字。我们没有你的邮箱，忘记密码就找不回来。', show: '显示', hide: '隐藏', or: '或', google: '使用 Google 继续', askIn: '第一次来？', askUp: '已经有账号？', pc: '灯坞要用电脑的键盘和鼠标玩。你可以先在这里建好账号。', wait: '请稍候…', bad_name: '请用 3 到 16 个字母、数字或中文，不能有空格。', bad_pass: '密码至少要 8 个字。', noname: '请输入名字。', nopass: '请输入密码。', bad_login: '名字或密码不对。', taken: '这个名字有人用了，换一个试试。', slow: s => `试太多次了，请等 ${s} 秒再试。`, down: '现在连不上灯坞，请一分钟后再试。' },
};
const $ = q => document.querySelector(q), Q = new URLSearchParams(location.search), nameEl = $('#name'), passEl = $('#pass'), go = $('#go');
let L = Q.get('lang'), up = Q.has('new'), err = Q.get('e') === 'google' ? { all: 'gfail' } : {}, busy = false; try { L ||= localStorage.getItem('lh.lang.v2'); } catch { /* 無痕模式 */ } if (!W[L]) L = 'en';

function draw() {
  const t = W[L]; document.documentElement.lang = L; for (const e of document.querySelectorAll('[data-t]')) e.textContent = e.dataset.t === 'title' ? t[up ? 'up' : 'in'] : t[e.dataset.t];
  for (const b of document.querySelectorAll('#langs button')) b.setAttribute('aria-current', b.dataset.l === L);
  const say = k => k && (typeof t[k] === 'function' ? t[k](err.retry || 60) : t[k]) || '';
  for (const [el, n, k, hint] of [[nameEl, $('#name-note'), err.name, up && t.nameN], [passEl, $('#pass-note'), err.pass, up && t.passN]]) { n.textContent = say(k) || hint || ''; n.classList.toggle('bad', !!k); el.setAttribute('aria-invalid', !!k); }
  $('#msg').textContent = say(err.all); passEl.autocomplete = up ? 'new-password' : 'current-password'; const s = passEl.type === 'text'; $('#eye').textContent = s ? t.hide : t.show; $('#eye').setAttribute('aria-pressed', s);
  go.firstElementChild.textContent = busy ? t.wait : t[up ? 'up' : 'in']; go.setAttribute('aria-busy', busy); $('#ask').textContent = up ? t.askUp : t.askIn; $('#swap').textContent = up ? t.in : t.up;
}
for (const b of document.querySelectorAll('#langs button')) b.onclick = () => { L = b.dataset.l; try { localStorage.setItem('lh.lang.v2', L); } catch { /* 同上 */ } draw(); };
$('#swap').onclick = () => { up = !up; err = {}; draw(); nameEl.focus(); };
$('#eye').onclick = () => { passEl.type = passEl.type === 'text' ? 'password' : 'text'; draw(); passEl.focus(); };
nameEl.oninput = () => { if (err.name || err.all) { err = { pass: err.pass }; draw(); } }; passEl.oninput = () => { if (err.pass || err.all) { err = { name: err.name }; draw(); } };
$('#google').onclick = async () => { if (busy) return; busy = true; err = {}; draw(); let to = null; try { const r = await fetch('api/google', { method: 'POST' }); to = r.ok && (await r.json()).to; } catch { /* 連不上 */ } if (to) location.assign(to); else { busy = false; err = { all: 'down' }; draw(); } };
$('#door').onsubmit = async e => {
  e.preventDefault(); if (busy) return; const name = nameEl.value.trim().normalize('NFKC'), pass = passEl.value; err = {};
  if (!name) err.name = 'noname'; else if (up && !/^[\p{L}\p{N}_-]{3,16}$/u.test(name)) err.name = 'bad_name'; if (!pass) err.pass = 'nopass'; else if (up && pass.length < 8) err.pass = 'bad_pass';
  if (err.name || err.pass) { draw(); (err.name ? nameEl : passEl).focus(); return; }
  busy = true; draw(); let r = null, d = null; try { r = await fetch(up ? 'api/register' : 'api/login', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ name, pass }) }); d = await r.json(); } catch { /* 連不上或回的不是 JSON：下面當成失敗 */ }
  if (r?.ok && d?.ok === true) { location.assign('./'); return; }
  busy = false; const k = d?.err; err = k === 'taken' || k === 'bad_name' ? { name: k } : k === 'bad_pass' ? { pass: k } : { all: k === 'bad_login' || k === 'slow' ? k : 'down', retry: d?.retry }; draw(); (err.name ? nameEl : passEl).focus();
};
draw(); fetch('api/config').then(r => r.json()).then(c => { if (c.google === true) for (const e of document.querySelectorAll('.or, #google')) e.hidden = false; }).catch(() => { /* 沒開 Google 就不顯示 */ });

/* 雪：遠近三層，近的大而快。切到別的分頁就停，系統要求少動畫時只畫一格 */
const cv = $('#snow'), c = cv.getContext('2d'), still = matchMedia('(prefers-reduced-motion: reduce)'); let F = [], w = 0, h = 0, last = 0;
function size() { const d = Math.min(devicePixelRatio || 1, 2); w = cv.clientWidth; h = cv.clientHeight; cv.width = w * d; cv.height = h * d; c.setTransform(d, 0, 0, d, 0, 0); F = Array.from({ length: Math.min(190, w * h / 9000) }, () => { const z = Math.random() ** 2; return { x: Math.random() * w, y: Math.random() * h, z, r: .7 + z * 2.4, v: 16 + z * 46, p: Math.random() * 7 }; }); }
function snow(now) { const dt = Math.min((now - last) / 1000, .05); last = now; c.clearRect(0, 0, w, h); c.fillStyle = '#F2F6FF'; for (const f of F) { f.y += f.v * dt; f.x += (Math.sin(now / 1400 + f.p) * 9 - 7 - f.z * 12) * dt; if (f.y > h + 4) { f.y = -4; f.x = Math.random() * w; } if (f.x < -4) f.x = w + 4; c.globalAlpha = .35 + f.z * .5; c.beginPath(); c.arc(f.x, f.y, f.r, 0, 7); c.fill(); } if (!still.matches) requestAnimationFrame(snow); }
size(); addEventListener('resize', () => { size(); if (still.matches) snow(last); }); requestAnimationFrame(t => { last = t; snow(t); });

