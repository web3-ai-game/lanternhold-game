/* W/S 前進倒退、A/D 轉身（按住右鍵時改成平移）、Q/E 平移、左右鍵同按前進、NumLock 自動跑、空白鍵跳、數字鍵技能、G 坐騎、M 地圖、B 背包、K 專業、P 建築、L 任務、H 擺設、R 轉擺設、F 互動、Esc 選單 */
const wrap = a => Math.atan2(Math.sin(a), Math.cos(a)), C = /^(Key[WASDQE]|Arrow\w+|Space|Shift\w+|NumLock|Digit\d|Key[GMBFKPLHR]|Escape)$/;
export class Input {
  constructor(el) {
    this.k = {}; this.jump = false; this.cast = null; this.dx = this.dy = 0; this.z = 1; this.btn = 0; this.auto = false; this.at = null;
    this.mx = this.my = -1; this.travel = 0;
    addEventListener('keydown', e => { if (e.target.tagName === 'INPUT' || !C.test(e.code) || e.metaKey || e.ctrlKey || e.altKey) return; e.preventDefault(); if (e.repeat) return; if (e.code === 'Space') this.jump = true; else if (e.code === 'NumLock') this.auto = !this.auto; else if (e.code === 'KeyG') this.cast = 'mount'; else if (e.code === 'KeyM') this.onmap?.(true); else if (/^(Key[BFKPLHR]|Escape)$/.test(e.code)) { this.k[e.code] = 1; this.onkey?.(e.code); } else if (/^Digit/.test(e.code)) this.onslot?.((+e.code[5] + 9) % 10, true); else this.k[e.code] = 1; if (/^Key[WS]$/.test(e.code)) this.auto = false; });
    addEventListener('keyup', e => { this.k[e.code] = 0; if (/^Digit/.test(e.code)) this.onslot?.((+e.code[5] + 9) % 10, false); }); addEventListener('blur', () => { this.k = {}; this.btn = 0; this.at = null; });
    el.addEventListener('contextmenu', e => e.preventDefault()); el.addEventListener('wheel', e => { e.preventDefault(); if (this.onwheel?.(e.deltaY)) return; this.z *= Math.exp(Math.max(-60, Math.min(60, e.deltaY)) * .0022); }, { passive: false });
    el.addEventListener('pointerdown', e => { try { el.setPointerCapture(e.pointerId); } catch { /* 指標已放開 */ } this.btn = e.buttons; this.at = [e.clientX, e.clientY]; this.travel = 0; });
    el.addEventListener('pointerleave', () => { this.mx = -1; });
    el.addEventListener('pointermove', e => { this.btn = e.buttons; this.mx = e.clientX; this.my = e.clientY; if (this.at && e.buttons) this.travel += Math.abs(e.clientX - this.at[0]) + Math.abs(e.clientY - this.at[1]); if (!this.at || !e.buttons) return; this.dx += (e.clientX - this.at[0]) * .0052; this.dy += (e.clientY - this.at[1]) * .0052; this.at = [e.clientX, e.clientY]; });
    for (const t of ['pointerup', 'pointercancel']) el.addEventListener(t, e => { this.btn = e.buttons; if (t === 'pointerup' && this.travel < 6) this.onclick?.(e.clientX, e.clientY, e.button, e.shiftKey); if (!e.buttons) this.at = null; });
  }
  get steer() { return (this.btn & 2) > 0; }
  /* 換成世界方向的指令，順便轉動鏡頭朝向 */
  command(cam, dt) {
    const k = this.k, on = (...a) => a.some(c => k[c]), rmb = (this.btn & 2) > 0; let x = (on('KeyE') ? 1 : 0) - (on('KeyQ') ? 1 : 0), z = (on('KeyS', 'ArrowDown') ? 1 : 0) - (on('KeyW', 'ArrowUp') || this.btn === 3 || this.auto ? 1 : 0), turn = (on('KeyA', 'ArrowLeft') ? 1 : 0) - (on('KeyD', 'ArrowRight') ? 1 : 0), face = null; if (rmb) { x -= turn; turn = 0; } cam.heading += turn * 3.0 * dt;
    const l = Math.hypot(x, z); if (l > 1) { x /= l; z /= l; } if (rmb || turn || l > .05) face = wrap(cam.heading); const h = cam.heading, c = Math.cos(h), s = Math.sin(h), r = { mx: x * c + z * s, mz: -x * s + z * c, walk: on('ShiftLeft', 'ShiftRight'), jump: this.jump, face, cast: this.cast, pull: !!this.pull?.(!!k.KeyF || (this.btn & 1) > 0) }; this.jump = false; this.cast = null; return r;
  }
}
