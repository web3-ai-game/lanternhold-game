"""GLB 瘦身：法線改 int8、光照 UV 改 uint16、頂點色與骨骼權重改 uint8，少約三成。kit.out() 會自動呼叫，也能單獨跑：python3 blend/slim.py 檔案…"""
import json, struct, sys
import numpy as np
T = {5126: np.float32, 5123: np.uint16, 5125: np.uint32, 5121: np.uint8, 5120: np.int8}; W = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
def slim(f):
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20+n]); B = b[28+n:]; O = b''; V = []
    if 'KHR_mesh_quantization' in j.get('extensionsUsed', []): return
    use = {i: k for m in j['meshes'] for p in m['primitives'] for k, i in p['attributes'].items()}
    for i, a in enumerate(j['accessors']):
        v = j['bufferViews'][a['bufferView']]; w = W[a['type']]; d = np.frombuffer(B, T[a['componentType']], a['count']*w, v.get('byteOffset', 0)+a.get('byteOffset', 0)).reshape(-1, w); k = use.get(i); st = None; new = None
        if k == 'NORMAL': d = np.hstack([np.round(np.clip(d, -1, 1)*127), np.zeros((len(d), 1))]).astype(np.int8); new = 5120; st = 4
        elif k == 'TEXCOORD_1': d = np.round(np.clip(d, 0, 1)*65535).astype(np.uint16); new = 5123
        elif k == 'COLOR_0' and d.dtype != np.uint8: d = np.round(d/(65535 if d.dtype == np.uint16 else 1)*255).clip(0, 255).astype(np.uint8); new = 5121
        elif k == 'WEIGHTS_0' and d.dtype == np.float32: q = np.round(d/d.sum(1, keepdims=True)*255).astype(int); q[np.arange(len(q)), q.argmax(1)] += 255-q.sum(1); d = q.astype(np.uint8); new = 5121      # 四個權重加起來仍要剛好是 1
        if new: a |= {'componentType': new, 'normalized': True}; [a.pop(q, 0) for q in ('min', 'max')]
        O += b'\0'*(-len(O) % 4); V.append({'buffer': 0, 'byteOffset': len(O), 'byteLength': d.nbytes} | ({'target': v['target']} if 'target' in v else {}) | ({'byteStride': st} if st else {})); a['bufferView'] = i; a.pop('byteOffset', 0); O += d.tobytes()
    O += b'\0'*(-len(O) % 4); j['bufferViews'] = V; j['buffers'] = [{'byteLength': len(O)}]; j['extensionsUsed'] = [*j.get('extensionsUsed', []), 'KHR_mesh_quantization']; j['extensionsRequired'] = [*j.get('extensionsRequired', []), 'KHR_mesh_quantization']; h = json.dumps(j, separators=(',', ':')).encode(); h += b' '*(-len(h) % 4)
    open(f, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28+len(h)+len(O))+struct.pack('<II', len(h), 0x4E4F534A)+h+struct.pack('<II', len(O), 0x004E4942)+O)
if __name__ == '__main__' and 'bpy' not in sys.modules:
    import os
    for f in sys.argv[1:]: a = os.path.getsize(f); slim(f); print(f, a//1024, '→', os.path.getsize(f)//1024, 'KB')
