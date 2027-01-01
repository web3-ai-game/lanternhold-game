"""模型封裝：GLB → web/assets/<名>.pk。頂點照第一次用到的順序重排，數值取差分、分位元組排開，最後 gzip。
位置精度 0.5 mm、材質 UV 1/8192，其餘無損。讀的那邊是 web/js/render/unpack.js，兩邊要一起改。
kit.out() 會自動呼叫，也能單獨跑：python3 blend/pack.py（全部重包）"""
import gzip, json, os, struct, sys
import numpy as np
T = {5126: np.float32, 5123: np.uint16, 5125: np.uint32, 5121: np.uint8, 5120: np.int8}; W = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}; Q = {'POSITION': 2000, 'TEXCOORD_0': 8192}
HERE = os.path.dirname(os.path.abspath(__file__)); GLB = os.path.join(HERE, 'glb'); OUT = os.path.join(HERE, '..', 'web', 'assets')
def planes(d):
    """整數差分 → zigzag → 低位元組排前面；回傳 (位元組數, 資料)"""
    d = d.astype(np.int64); z = ((d << 1) ^ (d >> 63)).astype(np.uint64); m = int(z.max()) if z.size else 0; n = max(1, (m.bit_length()+7)//8); return n, b''.join(((z >> np.uint64(8*i)) & np.uint64(255)).astype(np.uint8).T.tobytes() for i in range(n))
def pack(name):
    b = open(os.path.join(GLB, name+'.glb'), 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20+n]); B = b[28+n:]; A = j['accessors']; V = j['bufferViews']; D = {}
    for i, a in enumerate(A):
        v = V[a['bufferView']]; w = W[a['type']]; t = T[a['componentType']]; o = v.get('byteOffset', 0)+a.get('byteOffset', 0); st = (v.get('byteStride') or t().nbytes*w)//t().nbytes; D[i] = np.lib.stride_tricks.as_strided(np.frombuffer(B, t, offset=o), (a['count'], w), (st*t().nbytes, t().nbytes)).copy()
    prims = [p for m in j.get('meshes', []) for p in m['primitives']]; use = [i for p in prims for i in [*p['attributes'].values(), p['indices']]]; same = len(use) != len(set(use)); kind = {i: k for p in prims for k, i in p['attributes'].items()}      # 有共用頂點的（草木）照原順序，只取差分
    for p in [] if same else prims:
        I = D[p['indices']][:, 0].astype(np.int64); u, first, inv = np.unique(I, return_index=True, return_inverse=True); order = np.argsort(first); rank = np.empty_like(order); rank[order] = np.arange(len(order)); I = rank[inv.ravel()]; hi = np.maximum.accumulate(np.concatenate([[-1], I]))[:-1]+1; D[p['indices']] = (hi-I)[:, None]; kind[p['indices']] = 'i'
        for k, i in p['attributes'].items(): D[i] = D[i][u[order]]; A[i]['count'] = len(order); kind[i] = k
    S = b''; out = []
    for i, a in enumerate(A):
        d = D[i]; k = kind.get(i)
        if k == 'i': np_, s = planes(d); out.append({'e': 'i', 'n': np_})
        elif k in Q and d.dtype == np.float32: q = np.round(d*Q[k]).astype(np.int64); np_, s = planes(np.diff(q, axis=0, prepend=0)); out.append({'e': 'q', 'n': np_, 's': Q[k]})
        elif d.dtype == np.float32: s = d.astype('<f4').view(np.uint8).reshape(len(d), -1).T.tobytes(); out.append({'e': 'f'})
        else: np_, s = planes(np.diff(d.astype(np.int64), axis=0, prepend=0)); out.append({'e': 'd', 'n': np_})
        S += s; [a.pop(q, 0) for q in ('byteOffset',)]
    j['pk'] = [{**e, 'st': V[a['bufferView']].get('byteStride', 0)} for e, a in zip(out, A)]; j.pop('bufferViews'); j.pop('buffers'); h = json.dumps(j, separators=(',', ':')).encode(); f = os.path.join(OUT, name+'.pk')
    r = gzip.compress(b'LHPK'+struct.pack('<I', len(h))+h+S, 9, mtime=0); open(f, 'wb').write(r); print('EXPORT- 封裝', name, len(b)//1024, '→', len(r)//1024, 'KB')
if __name__ == '__main__' and 'bpy' not in sys.modules:
    for f in sys.argv[1:] or sorted(q[:-4] for q in os.listdir(GLB) if q.endswith('.glb') and q[:-4] not in ('peaks', 'smoke')): pack(f)
