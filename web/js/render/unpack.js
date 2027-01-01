/* 讀 blend/pack.py 的 .pk：解 gzip → 還原差分 → 拼回標準 GLB 交給 GLTFLoader */
const C = { 5126: Float32Array, 5123: Uint16Array, 5125: Uint32Array, 5121: Uint8Array, 5120: Int8Array }, W = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 };
export async function unpack(url) {
  const r = await fetch(url); if (!r.ok) throw new Error(`${url} ${r.status}`); return build(new Uint8Array(await new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()), url);
}
export function build(b, url = '') {
  const dv = new DataView(b.buffer, b.byteOffset); if (dv.getUint32(0, true) !== 0x4b50484c) throw new Error(`${url} 格式不對`); const hl = dv.getUint32(4, true), j = JSON.parse(new TextDecoder().decode(b.subarray(8, 8 + hl))), pk = j.pk; delete j.pk; let p = 8 + hl, at = 0; const views = [];
  j.bufferViews = j.accessors.map((a, i) => { const s = C[a.componentType].BYTES_PER_ELEMENT, st = pk[i].st || s * W[a.type], v = { buffer: 0, byteOffset: at, byteLength: st * a.count, ...(pk[i].st ? { byteStride: st } : {}) }; a.bufferView = i; at = at + v.byteLength + 3 & ~3; return v; }); j.buffers = [{ byteLength: at }];
  let h = new TextEncoder().encode(JSON.stringify(j)); const jl = h.length + 3 & ~3, out = new ArrayBuffer(28 + jl + at), u = new Uint8Array(out), o = new DataView(out); [0x46546C67, 2, out.byteLength, jl, 0x4E4F534A].forEach((x, i) => o.setUint32(i * 4, x, true)); u.fill(32, 20, 20 + jl); u.set(h, 20); o.setUint32(20 + jl, at, true); o.setUint32(24 + jl, 0x004E4942, true); const base = 28 + jl;
  j.accessors.forEach((a, i) => {
    const e = pk[i], w = W[a.type], n = a.count, T = C[a.componentType], v = j.bufferViews[i], d = new T(out, base + v.byteOffset, v.byteLength / T.BYTES_PER_ELEMENT), st = v.byteStride ? v.byteStride / T.BYTES_PER_ELEMENT : w;
    if (e.e === 'f') { const q = new Uint8Array(out, base + v.byteOffset, v.byteLength); for (let c = 0; c < w * 4; c++) for (let k = 0; k < n; k++) q[k * w * 4 + c] = b[p++]; return; }
    const N = e.n, L = n * w; for (let c = 0; c < w; c++) { let s = 0; const P = p + c * n; for (let k = 0; k < n; k++) { let z = 0; for (let f = 0; f < N; f++) z |= b[P + f * L + k] << 8 * f; z = z >>> 1 ^ -(z & 1); if (e.e === 'i') { d[k] = s - z; if (!z) s++; } else { s += z; d[k * st + c] = e.e === 'q' ? s / e.s : s; } } } p += N * L;
  }); return out;
}
