"""雕刻工具：用距離場（SDF）雕高精度形體 → 抽成低面數網格 → 在貼圖每個像素回算到雕刻表面，依凹凸、朝向、遮蔽畫出手繪底色。
貼圖精度不受面數限制，五官、髮絲、甲片邊線都畫在 2048 貼圖上。"""
from kit import *
import openvdb, time as _t
A = lambda *a: np.array(a, np.float32)
def ln(v): return np.sqrt(np.einsum('ij,ij->i', v, v))
def rot(rx=0, ry=0, rz=0): return np.array(Euler((rx, ry, rz)).to_matrix(), np.float32)
def smin(a, b, k): h = np.clip(.5+.5*(b-a)/k, 0, 1); return b*(1-h)+a*h-k*h*(1-h)
def smax(a, b, k): return -smin(-a, -b, k)
def ss(a, b, v): t = np.clip((v-a)/(b-a), 0, 1); return t*t*(3-2*t)
def ell(P, c, r, R=None):
    q = P-A(*c); q = q if R is None else q@R; r = A(*r); k0 = ln(q/r); k1 = ln(q/(r*r))+1e-9; return np.where(k0 < 1e-3, -r.min(), k0*(k0-1)/k1)
def cap(P, a, b, ra, rb=None):
    a, b = A(*a), A(*b); rb = ra if rb is None else rb; ba = b-a; t = np.clip(((P-a)@ba)/max(float(ba@ba), 1e-9), 0, 1); return ln(P-a-t[:, None]*ba)-(ra+(rb-ra)*t)
def chain(P, pts, r, k=0): 
    d = cap(P, pts[0], pts[1], r[0], r[1])
    for i in range(1, len(pts)-1): e = cap(P, pts[i], pts[i+1], r[i], r[i+1]); d = smin(d, e, k) if k else np.minimum(d, e)
    return d
def box(P, c, h, r=0, R=None): q = P-A(*c); q = np.abs(q if R is None else q@R)-A(*h)+r; return ln(np.maximum(q, 0))+np.minimum(q.max(1), 0)-r
def cyl(P, c, ax, r, h, rd=0): q = P-A(*c); ax = A(*ax)/np.linalg.norm(ax); z = q@ax; x = ln(q-z[:, None]*ax)-r+rd; y = np.abs(z)-h+rd; return np.sqrt(np.maximum(x, 0)**2+np.maximum(y, 0)**2)+np.minimum(np.maximum(x, y), 0)-rd
def torus(P, c, ax, R, r, sq=(1, 1)): q = P-A(*c); ax = A(*ax)/np.linalg.norm(ax); z = q@ax; return np.hypot(ln(q-z[:, None]*ax)-R, z)-r
def bez(pts, n=6):
    p = [np.array(q, float) for q in pts]; o = []
    for i in range(n): t = i/(n-1); q = p; 
    for i in range(n):
        t = i/(n-1); q = p
        while len(q) > 1: q = [q[j]*(1-t)+q[j+1]*t for j in range(len(q)-1)]
        o.append(q[0])
    return np.array(o, np.float32)
class Locks:
    """髮束：每束是扁的漸尖曲線。回傳距離，並留下束號、橫向位置、沿長位置給上色用"""
    def __init__(s, m=.02): s.L = []; s.m = m
    def add(s, pts, r, nrm, wide=1.7): s.L.append((np.array(pts, np.float32), np.array(r, np.float32), np.array(nrm, np.float32)/np.linalg.norm(nrm), wide))
    def __call__(s, P, aux=False):
        n = len(P); D = np.full(n, s.m, np.float32); I = np.zeros(n, np.int32); U = np.zeros(n, np.float32); T = np.zeros(n, np.float32)
        if not n: return (D, I, U, T) if aux else D
        pl, ph = P.min(0), P.max(0)
        for q, (pt, r, nr, wd) in enumerate(s.L):
            lo, hi = pt.min(0)-r.max()*wd-s.m, pt.max(0)+r.max()*wd+s.m
            if (lo > ph).any() or (hi < pl).any(): continue
            ix = np.flatnonzero(((P > lo) & (P < hi)).all(1))
            if not len(ix): continue
            p = P[ix]; m = len(pt)-1; bd = np.full(len(ix), 9, np.float32); bu = np.zeros(len(ix), np.float32); bt = bu.copy()
            for i in range(m):
                a, ba = pt[i], pt[i+1]-pt[i]; L = max(float(np.linalg.norm(ba)), 1e-6); t = np.clip(((p-a)@ba)/(L*L), 0, 1); o = p-a-t[:, None]*ba; sd = np.cross(ba/L, nr); sd /= np.linalg.norm(sd)+1e-9; u = o@sd; rr = r[i]+(r[i+1]-r[i])*t; w2 = np.einsum('ij,ij->i', o, o)-u*u; d = np.sqrt(np.maximum(w2, 0)+(u/wd)**2)-rr; k = d < bd; bd = np.where(k, d, bd); bu = np.where(k, u/(rr*wd+1e-6), bu); bt = np.where(k, (i+t)/m, bt)
            k = bd < D[ix]; j = ix[k]; D[j] = bd[k]; I[j] = q+1; U[j] = bu[k]; T[j] = bt[k]
        return (D, I, U, T) if aux else D

class Part:
    """layers：[(材質名, 距離函式)]；k 是層與層交界的柔化。w：權重函式 P→[{骨頭:權重}]"""
    def __init__(s, name, layers, lo, hi, h, tris, w, k=0, mirror=False, dens=1, uv=None): s.__dict__.update(name=name, layers=layers, lo=lo, hi=hi, h=h*(1.5 if FAST else 1), tris=tris, w=w, k=k, mirror=mirror, dens=dens, uv=uv)
    def d(s, P):
        o = None
        for _, f in s.layers: e = f(P); o = e if o is None else (smin(o, e, s.k) if s.k else np.minimum(o, e))
        return o
    def ids(s, P): return np.argmin(np.stack([f(P) for _, f in s.layers]), 0)
def chunks(f, P, n=16000): return np.concatenate([f(P[i:i+n]) for i in range(0, len(P), n)])
TET = A((1, -1, -1), (-1, -1, 1), (-1, 1, -1), (1, 1, 1))
def grad(f, P, e=.0015): g = sum(t*chunks(f, P+t*e)[:, None] for t in TET); return g/(ln(g)[:, None]+1e-9)
def mesh(p):
    lo, hi, h = A(*p.lo), A(*p.hi), p.h; n = np.ceil((hi-lo)/h).astype(int)+1; ax = [lo[i]+np.arange(n[i], dtype=np.float32)*h for i in range(3)]; out_ = np.empty(n, np.float32); ny = n[1]*n[2]; st = max(1, 60000//ny); YZ = np.stack(np.meshgrid(ax[1], ax[2], indexing='ij'), -1).reshape(-1, 2)
    for i in range(0, n[0], st): xs = ax[0][i:i+st]; P = np.empty((len(xs)*ny, 3), np.float32); P[:, 0] = np.repeat(xs, ny); P[:, 1:] = np.tile(YZ, (len(xs), 1)); out_[i:i+st] = p.d(P).reshape(len(xs), n[1], n[2])
    g = openvdb.FloatGrid(h*3); g.copyFromArray(np.clip(out_, -h*3, h*3)); v, t, q = g.convertToPolygons(0, 0); v = v*h+lo; F = [tuple(x) for x in q.tolist()]+[tuple(x) for x in t.tolist()]
    me = bpy.data.meshes.new(p.name); me.from_pydata(v.tolist(), [], F); o = bpy.data.objects.new(p.name, me); bpy.context.scene.collection.objects.link(o); active(o); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, p.tris/(2*len(q)+len(t))); m.use_symmetry = False; bpy.ops.object.modifier_apply(modifier='d'); m = o.modifiers.new('t', 'TRIANGULATE'); bpy.ops.object.modifier_apply(modifier='t')
    me = o.data; v = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); f = np.empty(len(me.polygons)*3, np.int32); me.polygons.foreach_get('vertices', f); f = f.reshape(-1, 3); N_ = grad(p.d, v, .004); fn = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]])
    if (np.einsum('ij,ij->i', fn, N_[f].sum(1)) > 0).mean() < .5: f = f[:, ::-1]
    bpy.data.objects.remove(o); return v, f, N_
def unwrap(o, k, v, a, b):
    """k 是要攤的面；從 a 點附近到 b 點附近沿最短路切開，再做最小拉伸攤平"""
    import heapq; me = o.data; E = np.empty(len(me.edges)*2, np.int32); me.edges.foreach_get('vertices', E); E = E.reshape(-1, 2); use = np.zeros(len(v), bool); f = np.empty(len(me.polygons)*3, np.int32); me.polygons.foreach_get('vertices', f); use[f.reshape(-1, 3)[k].ravel()] = True; adj = {}
    for i, (p, q) in enumerate(E.tolist()):
        if use[p]: w = float(np.linalg.norm(v[p]-v[q])); adj.setdefault(p, []).append((q, w, i)); adj.setdefault(q, []).append((p, w, i))
    near = lambda c: min(adj, key=lambda i: float(((v[i]-c)**2).sum())); st, en = near(A(*a)), near(A(*b)); D = {st: 0}; pr = {}; hp = [(0, st)]
    while hp:
        d, x = heapq.heappop(hp)
        if x == en: break
        if d > D[x]: continue
        for y, w, i in adj[x]:
            if d+w < D.get(y, 9e9): D[y] = d+w; pr[y] = (x, i); heapq.heappush(hp, (d+w, y))
    while en != st: en, i = pr[en]; me.edges[i].use_seam = True
    active(o); me.polygons.foreach_set('select', k); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=0); bpy.ops.uv.unwrap(method='MINIMUM_STRETCH', iterations=12, margin=0); bpy.ops.object.mode_set(mode='OBJECT')
def build(parts, res):
    """全部零件抽網格、攤 UV、打包成一張；回傳唯一件物件與各頂點所屬零件"""
    V_, F_, N_, PI_, n = [], [], [], [], 0; t0 = _t.time()
    for i, p in enumerate(parts): v, f, nn = mesh(p); V_.append(v); F_.append(f+n); N_.append(nn); PI_.append(np.full(len(f), i)); n += len(v); print('EXPORT- 雕', p.name, len(f), 'tris', round(_t.time()-t0, 1), 's')
    v, f, nn, pi = np.concatenate(V_), np.concatenate(F_), np.concatenate(N_), np.concatenate(PI_); me = bpy.data.meshes.new('u'); me.from_pydata(v.tolist(), [], f.tolist()); o = bpy.data.objects.new('u', me); bpy.context.scene.collection.objects.link(o); me.uv_layers.new(name='UVMap'); active(o); vp = np.concatenate([np.full(len(x), i) for i, x in enumerate(V_)])
    own = np.array([p.uv is not None for p in parts])[pi]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.object.mode_set(mode='OBJECT'); me.polygons.foreach_set('select', ~own); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.smart_project(angle_limit=1.25, island_margin=.002, area_weight=.2); bpy.ops.object.mode_set(mode='OBJECT')
    for i, p in enumerate(parts):
        if p.uv is not None: unwrap(o, pi == i, v, *p.uv)
    U = np.empty(len(me.loops)*2, np.float32); me.uv_layers[0].data.foreach_get('uv', U); U = U.reshape(-1, 3, 2); T3 = v[f]
    for i, p in enumerate(parts):
        k = pi == i
        ar = lambda q: np.abs((q[:, 1, 0]-q[:, 0, 0])*(q[:, 2, 1]-q[:, 0, 1])-(q[:, 1, 1]-q[:, 0, 1])*(q[:, 2, 0]-q[:, 0, 0])).sum(); a3 = ln(np.cross(T3[k][:, 1]-T3[k][:, 0], T3[k][:, 2]-T3[k][:, 0])).sum(); U[k] *= math.sqrt(a3/ar(U[k]))*p.dens
    me.uv_layers[0].data.foreach_set('uv', U.ravel()); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=.0022, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
    U = np.empty(len(me.loops)*2, np.float32); me.uv_layers[0].data.foreach_get('uv', U); U = U.reshape(-1, 3, 2); print('EXPORT- UV', U.min().round(3), U.max().round(3), round(_t.time()-t0, 1), 's'); return o, v, f, nn, pi, vp, U
def raster(U, res, pad=3):
    """每個貼圖像素落在哪個三角形、重心座標多少；邊緣多畫 pad 像素避免接縫"""
    ID = np.full((res, res), -1, np.int32); BC = np.zeros((res, res, 3), np.float32); W = U*res-.5
    for ps in (0, pad):
        for i in range(len(W)):
            (x0, y0), (x1, y1), (x2, y2) = W[i].tolist(); D = (x1-x0)*(y2-y0)-(y1-y0)*(x2-x0)
            if abs(D) < 1e-6: continue
            l, r = max(0, math.ceil(min(x0, x1, x2)-ps)), min(res-1, math.floor(max(x0, x1, x2)+ps)); b, t = max(0, math.ceil(min(y0, y1, y2)-ps)), min(res-1, math.floor(max(y0, y1, y2)+ps))
            if l > r or b > t: continue
            X = np.arange(l, r+1, dtype=np.float32)[None]-x0; Y = np.arange(b, t+1, dtype=np.float32)[:, None]-y0; w1 = (X*(y2-y0)-Y*(x2-x0))/D; w2 = (Y*(x1-x0)-X*(y1-y0))/D; w0 = 1-w1-w2; a = abs(D); e = 1e-4
            if ps: m = (w0*a > -ps*math.hypot(x2-x1, y2-y1)) & (w1*a > -ps*math.hypot(x2-x0, y2-y0)) & (w2*a > -ps*math.hypot(x1-x0, y1-y0))
            else: m = (w0 >= -e) & (w1 >= -e) & (w2 >= -e)
            sub = ID[b:t+1, l:r+1]; m &= sub < 0; sub[m] = i; BC[b:t+1, l:r+1][m] = np.stack([np.broadcast_to(w0, m.shape)[m], np.broadcast_to(w1, m.shape)[m], np.broadcast_to(w2, m.shape)[m]], 1)
    return ID, BC
def ao(objs, o, res, samples, near, far):
    """用 Cycles 對成品算近、遠兩種遮蔽；objs 是一起擋光的物件"""
    active(o); me = o.data; me.materials.clear(); m = bpy.data.materials.new('ao'); me.materials.append(m); m.use_nodes = True; im = bpy.data.images.new('ao', res, res, float_buffer=True, alpha=False); s = bpy.context.scene; s.cycles.samples = samples; s.cycles.use_denoising = False; s.render.bake.margin = 6; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new; O = nt.nodes.new('ShaderNodeOutputMaterial'); t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; nt.nodes.active = t; cb = nt.nodes.new('ShaderNodeCombineColor'); e = nt.nodes.new('ShaderNodeEmission'); L(cb.outputs[0], e.inputs[0]); L(e.outputs[0], O.inputs[0])
    for i, d in ((0, near), (2, far)): q = nt.nodes.new('ShaderNodeAmbientOcclusion'); q.inputs['Distance'].default_value = d; q.samples = 16; L(q.outputs['AO'], cb.inputs[i])
    world((0, 0, 0), 0); bpy.ops.object.bake(type='EMIT'); a = np.array(im.pixels[:], np.float32).reshape(res, res, 4)[:, :, :3]; bpy.data.images.remove(im); me.materials.clear(); return a
_br = None
def noise(P, N_, sc, ch=0):
    """三向投影的筆觸噪點，平均 .5"""
    global _br
    if _br is None: b = bpy.data.images.load(os.path.join(OUT, 'brush.webp')); _br = np.array(b.pixels[:], np.float32).reshape(b.size[1], b.size[0], 4)[:, :, :3]; bpy.data.images.remove(b)
    n = _br.shape[0]; w = np.abs(N_)**4; w /= w.sum(1)[:, None]; g = lambda a, b: _br[(b*sc*n).astype(np.int64) % n, (a*sc*n).astype(np.int64) % n, ch]; return g(P[:, 1], P[:, 2])*w[:, 0]+g(P[:, 0], P[:, 2])*w[:, 1]+g(P[:, 0], P[:, 1])*w[:, 2]
def grade(t, cs, at=(0, .36, .70, 1)):
    """暗→中→亮→高光的手繪色階；暗部偏冷、亮部偏暖都寫在色票裡"""
    c = np.array([lin(h) for h in cs], np.float32); t = np.clip(t, 0, 1); return np.stack([np.interp(t, at, c[:, i]) for i in range(3)], 1).astype(np.float32)
def geo(f, P, N_, step=4):
    """把像素推到雕刻表面，量法線、細邊、粗邊凹凸"""
    c = np.floor((P-P.min(0))/.03).astype(np.int64); od = np.argsort(c[:, 0]*1000000+c[:, 1]*1000+c[:, 2], kind='stable'); inv = np.argsort(od); P = P[od]; N_ = N_[od]      # 先按位置排好，每批只碰到附近的髮束
    for _ in range(step): P -= np.clip(chunks(f, P), -.006, .006)[:, None]*N_
    n = grad(f, P, .0011); d0 = chunks(f, P); lap = lambda h: sum(chunks(f, P+A(*e)*h) for e in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)))-6*d0; a, b = lap(.0022)/.0022, lap(.007)/.007; return P[inv], n[inv], a[inv], b[inv]
def tone(n, e1, e2, a, br, z0=0, z1=1.8, P=None, k=1):
    """手繪明暗：頂亮底暗、凸邊提亮、凹縫壓深、筆觸"""
    key = n[:, 2]*.62+n[:, 1]*.30+.12*np.abs(n[:, 0]); g = 0 if P is None else (ss(z0, z1, P[:, 2])-.5)*.16; return .50+key*.27*k+np.clip(e1, 0, .7)*.42+np.clip(e2, 0, .8)*.20+np.clip(e1, -1, 0)*.50+np.clip(e2, -1, 0)*.34+(a-.72)*.62+(br-.5)*.30+g
def put(a, name, q=90, srgb=True): save(np.clip(a, 0, 1), os.path.join(OUT, name+'.webp'), srgb=srgb, q=q)
def shot(objs, tex, f, cams, w=620, h=760, lens=70):
    """檢視圖：柔光加太陽，接近遊戲裡的亮法"""
    s = bpy.context.scene; im = bpy.data.images.load(os.path.join(OUT, tex+'.webp'), check_existing=False); m = bpy.data.materials.new('v'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new; O = nt.nodes.new('ShaderNodeOutputMaterial'); t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; b = nt.nodes.new('ShaderNodeBsdfDiffuse'); e = nt.nodes.new('ShaderNodeEmission'); e.inputs[1].default_value = .55; ad = nt.nodes.new('ShaderNodeAddShader'); L(t.outputs[0], b.inputs[0]); L(t.outputs[0], e.inputs[0]); L(b.outputs[0], ad.inputs[0]); L(e.outputs[0], ad.inputs[1]); L(ad.outputs[0], O.inputs[0])
    for o in objs:
        if not o.data.materials: o.data.materials.append(m)
        elif o.name.startswith('body') or o.name in ('u', 'mi'): o.data.materials[0] = m
    s.cycles.samples = 16; s.cycles.use_denoising = True; s.view_settings.view_transform = 'Standard'; world((.32, .36, .46), .7); d = bpy.data.lights.new('s', 'SUN'); d.energy = 1.5; q = bpy.data.objects.new('s', d); s.collection.objects.link(q); q.rotation_euler = (V((.5, -.75, -.85))).to_track_quat('-Z', 'Y').to_euler(); c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera = c; c.data.lens = lens; s.render.resolution_x, s.render.resolution_y = w, h; R = []
    for i, (p, tg) in enumerate(cams): c.location = p; c.rotation_euler = (V(tg)-V(p)).to_track_quat('-Z', 'Y').to_euler(); s.render.filepath = f'{f}_{i}.png'; s.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True); g = bpy.data.images.load(f'{f}_{i}.png', check_existing=False); R.append(np.array(g.pixels[:], np.float32).reshape(h, w, 4))
    a = np.concatenate(R, 1); g = bpy.data.images.new('g', a.shape[1], h); g.pixels = a.ravel(); g.filepath_raw = f+'.png'; g.file_format = 'PNG'; g.save(); print('EXPORT- 檢視', f+'.png')
