"""燈塢建模工具：每片幾何都帶「底色＋刀痕亮邊」頂點色、沿長邊走的筆刷 UV，再烘一張三通道光照圖（近距遮蔽、燈籠光、遠距遮蔽）"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import json
from slim import slim
from pack import pack
INDIGO, INDIGO2, INDIGO3 = '22304F', '34466B', '1A2540'; COPPER, COPPER2, COPPER3 = '4E8C7A', '6FAE97', '2F5F58'; AMBER, IVORY = 'F2A541', 'E6DFD0'; BRONZE = '8A6A3C'; IRON = '3B4454'
STONE = ('8B9092', '7D868B', '9A9C98', '737F86', 'A39F94'); WORLD = json.load(open(os.path.join(DEMO, 'data', 'map.json'))); MAP = WORLD['yard']
WOOD = ('6B4528', '7D5433', '5A3A22'); ROCK = ('8F8A82', 'A39C8F', '7E7B79', '989080', '8A8C90'); ROOF = ('2F5C9A', '3768A8', '294F88', '4677B8'); GOLD, GOLD2 = 'E0A93A', 'B9812B'; STEEL, STEEL2, STEEL3 = 'A9B4C2', 'CDD5DE', '6F7B89'; PLASTER = 'DCC9A2'; SNOW, SNOW2 = 'DFE8F2', 'C6D6E8'; BLUE, BLUE2 = '234E8E', '2F66B0'
AUTO = {**{c: 'wood' for c in WOOD}, **{c: 'metal' for c in (GOLD, GOLD2, STEEL, STEEL2, STEEL3, BRONZE)}}      # 顏色決定材質：木紋、金屬反光、其餘
KIND = {}; FAST = 'fast' in sys.argv     # ./run.sh 名稱 fast：試形狀時用低取樣，交付前要跑一次完整的
def kind(k):
    if k not in KIND: m = KIND[k] = bpy.data.materials.new(k); m.use_nodes = True; m.use_backface_culling = False
    return KIND[k]
def rnd(a, b): return random.uniform(a, b)
def tint(h, j=.0, k=1.0):
    c = lin(h); g = k*(1+rnd(-j, j)); w = rnd(-j, j)*.35; return (max(c[0]*g*(1+w), 0), max(c[1]*g, 0), max(c[2]*g*(1-w), 0))
def frame(p=(0, 0, 0), rz=0, rx=0, ry=0): return M.Translation(p) @ Euler((rx, ry, rz)).to_matrix().to_4x4()
def look(a, b, up=(0, 0, 1)):   # 本地 X 沿 a→b
    a, b = V(a), V(b); x = (b-a).normalized(); u = V(up); u = V((0, 1, 0)) if abs(x.dot(u)) > .98 else u; y = u.cross(x).normalized(); z = x.cross(y)
    m = M((x, y, z)).transposed().to_4x4(); m.translation = (a+b)/2; return m, (b-a).length

class Mesh:
    def __init__(s, name): s.name = name; s.v = []; s.f = []; s.c = []; s.uv = []; s.k = []; s.sm = []; s.w = []; s.bone = None
    def face(s, idx, col, uv, edge=0, k='main', smooth=False): s.f.append(idx); s.c.append((*col, edge)); s.uv.append(uv); s.k.append(k); s.sm.append(smooth)
    def pts(s, ps, w=None): n = len(s.v); s.v += [tuple(p) for p in ps]; w = w or s.bone; s.w += (w if isinstance(w, list) else [w]*len(ps)); return n
    def block(s, mx, d, col, ch=.03, jit=0, skip='', j=.12, k='main', edge=1, taper=1):
        """倒角方塊：倒角面標成亮邊，就是雕刻刀收邊的那一刀。skip 可省略看不到的面：x X y Y z Z"""
        k = AUTO.get(col, k) if k == 'main' and isinstance(col, str) else k; mx = mx if isinstance(mx, M) else frame(mx); col = tint(col, j) if isinstance(col, str) else col; h = [q/2 for q in d]; ch = min(ch, min(h)*.8); co = {}
        off = {k3: V([rnd(-jit, jit) for _ in 'xyz']) for k3 in [(a, b, c) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]} if jit else None
        P = []; key = {}
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    g = (sx, sy, sz)
                    for a in range(3):
                        p = V([g[i]*(h[i]-(0 if i == a else ch)) for i in range(3)]); p += off[g] if off else V()
                        if taper != 1 and sz > 0: p.x *= taper; p.y *= taper
                        key[(g, a)] = len(P); P.append(p)
        n = s.pts([mx @ p for p in P]); ou, ov = rnd(0, 8), rnd(0, 8); order = sorted(range(3), key=lambda i: -d[i])
        def put(ks, e, ax):
            q = [key[z] for z in ks]; ps = [P[z] for z in q]; nn = (ps[1]-ps[0]).cross(ps[2]-ps[0]); ce = sum(ps, V())/len(ps)
            if nn.dot(ce-V()) < 0: q = q[::-1]; ps = ps[::-1]
            u, v = [i for i in order if i != ax]; s.face([n+z for z in q], col, [(p[u]/2+ou, p[v]/2+ov) for p in ps], e, k)
        sk = {'x': (0, -1), 'X': (0, 1), 'y': (1, -1), 'Y': (1, 1), 'z': (2, -1), 'Z': (2, 1)}; hide = {sk[c] for c in skip}
        def g3(a, sa, b, sb, c, sc): g = [0]*3; g[a] = sa; g[b] = sb; g[c] = sc; return tuple(g)
        for a in range(3):
            b, c = (a+1) % 3, (a+2) % 3
            for sa in (-1, 1):
                if (a, sa) in hide: continue
                put([(g3(a, sa, b, i, c, j2), a) for i, j2 in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 0, a)
            if ch > 0:
                for sa in (-1, 1):
                    for sb in (-1, 1):
                        if (a, sa) in hide or (b, sb) in hide: continue
                        put([(g3(a, sa, b, sb, c, -1), a), (g3(a, sa, b, sb, c, 1), a), (g3(a, sa, b, sb, c, 1), b), (g3(a, sa, b, sb, c, -1), b)], edge, a)
        if ch > 0:
            for g in [(a, b, c) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]:
                if not any((i, g[i]) in hide for i in range(3)): put([(g, 0), (g, 1), (g, 2)], edge, 0)
    def beam(s, a, b, w, h, col, ch=.02, up=(0, 0, 1), **kw): m, l = look(a, b, up); s.block(m, (l, w, h), col, ch, **kw)
    def loft(s, rings, col, k='main', cap=(1, 1), smooth=True, weights=None, usc=1, edge=None, close=True, flip=False, inside=False):
        """rings：每圈一串點（同數量）。u 沿圓周，排線就會繞著形體走"""
        k = AUTO.get(col, k) if k == 'main' and isinstance(col, str) else k; weights = [weights]*len(rings) if isinstance(weights, (str, dict)) else weights; m = len(rings[0]); ids = [s.pts(r, None if weights is None else (weights[i] if isinstance(weights[i], list) else [weights[i]]*m)) for i, r in enumerate(rings)]; vv = 0
        if close and m > 2:       # 封閉管自動判斷朝外：看第一段面的法線
            for i in range(len(rings)-1):
                A, B = [V(p) for p in rings[i]], [V(p) for p in rings[i+1]]; c = (sum(A, V())+sum(B, V()))/(2*m); d = sum(((A[(j+1) % m]-A[j]).cross(B[j]-A[j])).dot((A[j]+B[(j+1) % m])/2-c) for j in range(m))
                if abs(d) > 1e-9: flip = (d < 0) != inside; break
        ou, ov = rnd(0, 8), rnd(0, 8); cf = col if callable(col) else None; base = None if cf else (tint(col, 0) if isinstance(col, str) else col)
        for i in range(len(rings)-1):
            A, B = [V(p) for p in rings[i]], [V(p) for p in rings[i+1]]; dv = sum((A[j]-B[j]).length for j in range(m))/m; uu = 0
            for j in range(m if close else m-1):
                j2 = (j+1) % m; du = ((A[j]-A[j2]).length+(B[j]-B[j2]).length)/2; q = [ids[i]+j, ids[i]+j2, ids[i+1]+j2, ids[i+1]+j]; t = [(uu, vv), (uu+du, vv), (uu+du, vv+dv), (uu, vv+dv)]
                if flip: q = q[::-1]; t = t[::-1]
                s.face(q, cf(i, j) if cf else base, [(a/2*usc+ou, b/2*usc+ov) for a, b in t], edge(i, j) if edge else 0, k, smooth); uu += du
            vv += dv
        for e, i in ((cap[0], 0), (cap[1], len(rings)-1)):
            if e:
                q = [ids[i]+j for j in range(m)]; r = rings[i]; q, r = (q[::-1], r[::-1]) if (i == 0) != flip else (q, r); s.face(q, cf(i, 0) if cf else base, [(p[0]/2+ou, (p[1]+p[2])/2+ov) for p in r], 0, k, False)
    def tube(s, pts, rad, col, seg=8, k='main', cap=(1, 1), **kw):
        pts = [V(p) for p in pts]; rad = rad if hasattr(rad, '__len__') else [rad]*len(pts); u = None; R = []
        for i, p in enumerate(pts):
            t = (pts[min(i+1, len(pts)-1)]-pts[max(i-1, 0)]).normalized(); u = (t.orthogonal() if u is None else u-t*u.dot(t)).normalized(); w = t.cross(u)
            R.append([p+(u*math.cos(a)+w*math.sin(a))*rad[i] for a in (q*2*PI/seg for q in range(seg))])
        s.loft(R, col, k, cap, **kw)
    def poly(s, ps, col, k='main', edge=0, uv=None, w=None):
        k = AUTO.get(col, k) if k == 'main' and isinstance(col, str) else k; n = s.pts(ps, w); ps = [V(p) for p in ps]; x = (ps[1]-ps[0]).normalized(); nn = (ps[1]-ps[0]).cross(ps[2]-ps[0]).normalized(); y = nn.cross(x); s.face(list(range(n, n+len(ps))), tint(col, 0) if isinstance(col, str) else col, uv or [(p.dot(x)/2, p.dot(y)/2) for p in ps], edge, k)
    def done(s, sharp=None):
        me = bpy.data.meshes.new(s.name); me.from_pydata(s.v, [], s.f); ks = sorted(set(s.k), key=lambda x: (x != 'main', x)); [me.materials.append(kind(x)) for x in ks]
        uv = me.uv_layers.new(name='UVMap'); ca = me.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER'); U = np.zeros((len(me.loops), 2), np.float32); C = np.zeros((len(me.loops), 4), np.float32)
        for i, p in enumerate(me.polygons):
            p.material_index = ks.index(s.k[i]); p.use_smooth = s.sm[i]; a = p.loop_start; n = p.loop_total; U[a:a+n] = s.uv[i]; C[a:a+n] = s.c[i]
        uv.data.foreach_set('uv', U.ravel()); ca.data.foreach_set('color', C.ravel()); me.color_attributes.active_color = ca; o = bpy.data.objects.new(s.name, me); bpy.context.scene.collection.objects.link(o)
        if any(s.w):
            for i, w in enumerate(s.w):
                for b, x in ((w or {}).items() if not isinstance(w, str) else ((w, 1),)): (o.vertex_groups.get(b) or o.vertex_groups.new(name=b)).add([i], x, 'REPLACE')
        if sharp: active(o); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(sharp)) 
        me.validate(); return o

def ring(c, rx, ry, n=12, p=2.0, rot=0, z=(0, 0, 1), x=(1, 0, 0)):
    """超橢圓截面；z 是截面法線、x 是橫軸"""
    z = V(z).normalized(); x = V(x); x = (x-z*x.dot(z)).normalized(); y = z.cross(x); o = []
    for i in range(n):
        a = 2*PI*i/n+rot; ca, sa = math.cos(a), math.sin(a); o.append(V(c)+x*(math.copysign(abs(ca)**(2/p), ca)*rx)+y*(math.copysign(abs(sa)**(2/p), sa)*ry))
    return o
def lantern(m, p, r=.2, col=AMBER, cap=COPPER3, seg=10, cord=.25, k='glow'):
    """外掛圓燈籠：紙球＋竹骨＋六角銅蓋"""
    p = V(p); e = min(.012, r*.055); prof = [(-.86, .42), (-.55, .82), (0, 1), (.55, .82), (.86, .42)]; m.loft([ring(p+V((0, 0, z*r*.92)), q*r, q*r, seg) for z, q in prof], col, k, (1, 1))
    for z, q in prof[1:4]: R = q*r*1.015; m.loft([[p+V((math.cos(a)*(R+dx), math.sin(a)*(R+dx), z*r*.92+dz)) for a in (i*2*PI/seg for i in range(seg))] for dx, dz in ((0, -e), (e, 0), (0, e))], INDIGO3, cap=(0, 0), smooth=False)
    for sg in (-1, 1): m.loft([ring(p+V((0, 0, sg*r*(.78+h))), r*q, r*q, 6) for h, q in ((0, .58), (.10, .60), (.22, .34))][::sg], cap, smooth=False, edge=lambda i, j: .6 if i == 0 else 0)
    if cord: m.beam(p+V((0, 0, r*.95)), p+V((0, 0, r*.95+cord)), min(.022, r*.12), min(.022, r*.12), INDIGO3, 0)
    m.beam(p-V((0, 0, r*.95)), p-V((0, 0, r*1.75)), min(.035, r*.18), min(.035, r*.18), AMBER, 0)
def scales(m, c, rx, ry, rz, rows, per, col, size=.3, low=-.15, seed=None, droop=.35, w=None):
    """一團由葉片刀片疊出來的樹冠：每片是一刀，輪廓呈鋸齒"""
    c = V(c)
    for i in range(rows):
        t = i/(rows-1); el = (low+(1-low)*t)*PI/2; n = max(3, int(per*math.cos(el*.94)+.5))
        for j in range(n):
            a = 2*PI*(j+(i % 2)*.5+rnd(-.2, .2))/n; e = el+rnd(-.07, .07); d = V((math.cos(e)*math.cos(a), math.cos(e)*math.sin(a), math.sin(e))); p = c+V((d.x*rx, d.y*ry, d.z*rz)); nrm = V((d.x/rx, d.y/ry, d.z/rz)).normalized()
            out = V((math.cos(a), math.sin(a), 0)); tip = (out-nrm*out.dot(nrm)); tip = tip.normalized() if tip.length > .05 else V((1, 0, 0)); tip = (tip-V((0, 0, droop*(1-t)))+nrm*.28).normalized(); sd = nrm.cross(tip).normalized(); L = size*rnd(.8, 1.25); W = L*.40; b = p-tip*L*.35
            cc = tint(col[min(len(col)-1, int((t+rnd(-.2, .2))*len(col)))] if t > .05 else col[0], .16); q = [b, p+sd*W+nrm*.0, p+tip*L, p-sd*W]; mid = p+nrm*L*.13; n0 = m.pts(q+[mid], w)
            uvs = [(0, 0), (.1, .1), (.35, 0), (.1, -.1), (.12, 0)]
            for f in ((0, 3, 4), (3, 2, 4), (2, 1, 4), (1, 0, 4)): m.face([n0+z for z in f], cc, [(uvs[z][0]*size*2+j*.13, uvs[z][1]*size*2+i*.17) for z in f], .35 if f[0] in (3,) else 0)

def bake(o, name, res=1024, samples=48, near=.5, far=3.5, scale=.4, margin=4, lights=()):
    """R 近距遮蔽、G 燈籠光（除以 scale）、B 遠距遮蔽"""
    res, samples = (res//2, 8) if FAST else (res, samples); active(o); me = o.data; l = me.uv_layers.new(name='LM'); me.uv_layers.active = l; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=.0004, area_weight=0, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
    im = bpy.data.images.new(name, res, res, float_buffer=True, alpha=False); s = bpy.context.scene; s.cycles.samples = samples; s.cycles.use_denoising = False; s.render.bake.margin = min(margin, 2); s.cycles.device = 'CPU' if res >= 2048 or len(me.polygons) > 90000 else 'GPU'      # 大張用顯示卡會衝破整機記憶體上限
    def setup(mode):
        for m in me.materials:
            nt = m.node_tree; nt.nodes.clear(); L = nt.links.new; out = nt.nodes.new('ShaderNodeOutputMaterial'); t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; nt.nodes.active = t
            if mode == 'ao':
                cb = nt.nodes.new('ShaderNodeCombineColor'); e = nt.nodes.new('ShaderNodeEmission'); L(cb.outputs[0], e.inputs[0]); L(e.outputs[0], out.inputs[0])
                for i, d in ((0, near), (2, far)): a = nt.nodes.new('ShaderNodeAmbientOcclusion'); a.inputs['Distance'].default_value = d; a.samples = 12; L(a.outputs['AO'], cb.inputs[i])
            else: b = nt.nodes.new('ShaderNodeBsdfDiffuse'); b.inputs[0].default_value = (.55, .55, .55, 1); L(b.outputs[0], out.inputs[0])
    world((0, 0, 0), 0); setup('ao'); bpy.ops.object.bake(type='EMIT', uv_layer='LM'); a = np.array(im.pixels[:], np.float32).reshape(res, res, 4)[:, :, :3].copy()
    if lights:
        setup('lit'); L = []
        for p, pw in lights: d = bpy.data.lights.new('l', 'POINT'); d.energy = pw; d.shadow_soft_size = .12; q = bpy.data.objects.new('l', d); q.location = p; s.collection.objects.link(q); L.append(q)
        bpy.ops.object.bake(type='COMBINED', pass_filter={'DIRECT', 'INDIRECT', 'DIFFUSE'}, uv_layer='LM'); a[:, :, 1] = np.array(im.pixels[:], np.float32).reshape(res, res, 4)[:, :, 0]/scale; [bpy.data.objects.remove(q) for q in L]
    else: a[:, :, 1] = 0
    a = denoise(a, name, res); save(a, os.path.join(OUT, name+'_bake.webp'), srgb=False, q=86); print('EXPORT- bake', name, a.mean(axis=(0, 1)).round(3)); bpy.data.images.remove(im)
def clean():
    for m in KIND.values(): m.node_tree.nodes.clear(); o = m.node_tree.nodes.new('ShaderNodeOutputMaterial'); b = m.node_tree.nodes.new('ShaderNodeBsdfPrincipled'); m.node_tree.links.new(b.outputs[0], o.inputs[0])
def out(objs, name):
    clean(); bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active = objs[0]; f = os.path.join(GLB, name+'.glb')
    bpy.ops.export_scene.gltf(filepath=f, export_format='GLB', use_selection=True, export_apply=False, export_animations=False, export_yup=True, export_tangents=False, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_materials='EXPORT', export_image_format='NONE')
    n = 0; slim(f); pack(name)
    for o in objs:
        if o.type == 'MESH': o.data.calc_loop_triangles(); n += len(o.data.loop_triangles)
    print('EXPORT-', name, os.path.getsize(f)//1024, 'KB', n, 'tris')
def armature(name, bones):
    """每根骨頭都朝正上方：匯出到 three 後靜止旋轉全是單位矩陣，程式動畫才好寫。bones：{名字:(父, 位置)}"""
    a = bpy.data.armatures.new(name); o = bpy.data.objects.new(name, a); bpy.context.scene.collection.objects.link(o); active(o); bpy.ops.object.mode_set(mode='EDIT')
    for b, (p, h) in bones.items(): e = a.edit_bones.new(b); e.head = h; e.tail = V(h)+V((0, 0, .1)); e.roll = 0; e.parent = a.edit_bones[p] if p else None
    bpy.ops.object.mode_set(mode='OBJECT'); return o
def skin(o, arm): o.parent = arm; m = o.modifiers.new('a', 'ARMATURE'); m.object = arm

def G(x, n):
    """地面起伏：與 web/js/sim/terrain.js 的 ground() 是同一條公式，改一邊要改另一邊"""
    ss = lambda a, b, v: (lambda t: t*t*(3-2*t))(min(1, max(0, (v-a)/(b-a)))); return ss(15, 28, math.hypot(x-1, n))*(1-ss(12, 17, n))*(.5+.5*math.sin(x*.21+1)*math.cos(n*.17))*1.3
TRIM = None      # 屋頂端飾顏色；None 是金色
def roof(m, T, X, L, ZE, ZR, rows=8, tw=.56, sway=.45, over=.35, pw=1.3, cols=ROOF, trim=True, snow=.0):
    """陡屋頂：屋脊沿本地 Y、中段下凹，坡面上陡下緩、簷口外翹。大片厚瓦，一片一片疊"""
    ph = rnd(0, 6); cap_ = TRIM or GOLD; rz = lambda y: ZR+sway*(abs(y)/L)**2; ez = lambda y: ZE+sway*.55*(abs(y)/L)**2
    def S(sg, t, y, off=0): x = X*t; z = ez(y)+(rz(y)-ez(y))*max(0, 1-t)**pw; e = .01; z2 = ez(y)+(rz(y)-ez(y))*max(0, 1-t-e)**pw; n = V((-(z2-z)/(X*e), 0, 1)).normalized(); return T @ V((sg*(x+n.x*off), y, z+n.z*off))
    ys = [-L+2*L*i/14 for i in range(15)]
    for sg in (-1, 1):
        for off, c, fl in ((-.10, WOOD[2], sg < 0), (-.01, '1E3A63' if cols is ROOF else '262A33', sg > 0)): m.loft([[S(sg, t/8, y, off) for y in ys] for t in range(9)], c, cap=(0, 0), close=False, flip=fl)
        for r in range(rows):
            t0, t1 = 1-r/rows+.02, max(0, 1-(r+1.3)/rows); y = -L-(r % 2)*tw/2
            while y < L-.02:
                a, b = max(y, -L), min(y+tw*rnd(.85, 1.15), L); y += tw if b == L else b-max(y, -L) if a > y else b-y
                if b-a < .12: continue
                sn = snow and math.sin(a*1.15+sg*2.1+ph)+math.sin(r*.8+ph*1.7+a*.45)+rnd(-.45, .45) > 1.62-snow*4.2+r/rows*.9; c = tint(SNOW if sn else random.choice(cols), .12); e0 = .13+rnd(-.02, .025)+(.03 if sn else 0); g = .014; dz = rnd(-.02, .03); mid = t0+(t1-t0)*.16
                q = [S(sg, t0+dz*.6, a+g*2.4, e0*.55), S(sg, t0+dz*.6, b-g*2.4, e0*.55), S(sg, mid, b-g, e0), S(sg, mid, a+g, e0), S(sg, t1, b-g, .02), S(sg, t1, a+g, .02), S(sg, t0+dz*.6, a+g*2.4, -.02), S(sg, t0+dz*.6, b-g*2.4, -.02), S(sg, mid, a+g, 0), S(sg, mid, b-g, 0)]
                n = m.pts(q); uv = [(0, 0), (b-a, 0), (b-a, .1), (0, .1), (b-a, .6), (0, .6), (0, -.1), (b-a, -.1), (-.1, .1), (b-a+.1, .1)]; ou, ov = rnd(0, 8), rnd(0, 8)
                for f, e in (((3, 2, 4, 5), 0), ((0, 1, 2, 3), .8), ((6, 7, 1, 0), 0), ((8, 3, 5), .3), ((6, 0, 3, 8), .3), ((2, 9, 4), .3), ((1, 7, 9, 2), .3)): f = f[::-1] if sg < 0 else f; m.face([n+i for i in f], c if not e == .8 else tuple(min(1, z*1.1) for z in c), [(uv[i][0]/2+ou, uv[i][1]/2+ov) for i in f], e*.7)
    if not trim: return S
    for i in range(14): a, b = T @ V((0, ys[i], rz(ys[i])+.07)), T @ V((0, ys[i+1], rz(ys[i+1])+.07)); m.beam(a, b+(b-a)*.03, .34, .30, WOOD[0], .07)
    for i in range(1, 14, 3): m.block(T @ frame((0, ys[i], rz(ys[i])+.10)), (.44, .26, .40), cap_, .05) if not TRIM else None
    for sg in (-1, 1):
        for e in (-1, 1):      # 山牆封簷板：粗木＋金包邊
            y = e*(L+.10); P_ = [S(sg, t/6, e*L, .06)+(T.to_3x3() @ V((0, e*.10, 0))) for t in range(7)]; [m.beam(P_[i], P_[i+1]+(P_[i+1]-P_[i])*.05, .22, .40, WOOD[0], .06, up=T.to_3x3() @ V((0, 0, 1))) for i in range(6)]; m.block(M.Translation(P_[6]) @ T.to_3x3().to_4x4(), (.36, .34, .46), cap_, .07)
        for i in range(14): a, b = S(sg, 1.01, ys[i], -.04), S(sg, 1.01, ys[i+1], -.04); m.beam(a, b, .16, .20, WOOD[1], .04)
    for e in (-1, 1): p = T @ V((0, e*(L+.12), rz(L)+.12)); m.block(M.Translation(p) @ T.to_3x3().to_4x4(), (.46, .40, .56), cap_, .08); m.block(M.Translation(p+V((0, 0, .52))) @ T.to_3x3().to_4x4() @ frame((0, 0, 0), 0, 0, PI/4), (.34, .22, .34), cap_, .06) if not TRIM else None
    return S
def cone(m, c, r, h, rows=7, per=15, cols=ROOF, snow=0):
    """圓錐塔頂：收腰外翹的瓦錐＋金頂針"""
    c = V(c); f = lambda t, off=0: (r*(1-t)**1.35+.02+off*.8, h*t+off*.5); m.loft([ring(c+V((0, 0, f(t/8)[1])), f(t/8)[0], f(t/8)[0], 16) for t in range(9)], '1E3A63' if cols is ROOF else '262A33', cap=(1, 1))
    for q in range(rows):
        t0, t1 = max(0, q/rows-.02), min(.985, (q+1.28)/rows); n = max(6, int(per*(1-q/rows)**.8+3))
        for j in range(n):
            a0, a1 = 2*PI*(j+(q % 2)*.5+.03)/n, 2*PI*(j+(q % 2)*.5+.97)/n; sn = rnd(0, 1) < snow; cl = tint(SNOW if sn else random.choice(cols), .12); P_ = lambda t, a, o: c+V((f(t, o)[0]*math.cos(a), f(t, o)[0]*math.sin(a), f(t, o)[1])); md = t0+(t1-t0)*.16; e0 = .12+rnd(-.015, .02)
            ps = [P_(t0, a0, .05), P_(t0, a1, .05), P_(md, a1, e0), P_(md, a0, e0), P_(t1, a1, .015), P_(t1, a0, .015)]; k = m.pts(ps); w = r*(1-t0)*2*PI/n; uv = [(0, 0), (w, 0), (w, .1), (0, .1), (w, .7), (0, .7)]; o1 = rnd(0, 8)
            for g, e in (((0, 1, 2, 3), .6), ((3, 2, 4, 5), 0)): m.face([k+i for i in g], cl, [(uv[i][0]/2+o1, uv[i][1]/2+o1) for i in g], e)
    m.loft([ring(c+V((0, 0, h*.93+z)), q, q, 8) for z, q in ((0, .16), (.12, .20), (.24, .12), (.42, .15), (.55, .08), (1.15, .015))], GOLD, smooth=False)
    for i in range(16): a, b = 2*PI*i/16, 2*PI*(i+1)/16; m.beam(c+V((r*1.01*math.cos(a), r*1.01*math.sin(a), -.02)), c+V((r*1.01*math.cos(b), r*1.01*math.sin(b), -.02)), .16, .20, WOOD[1], .04)
def wallstones(m, T, w, z0, z1, rows, d=.5, lean=.0, cols=ROCK, lo=.7, hi=1.5, ch=.07, front=True):
    """大石塊牆面：T 的 X 沿牆、-Y 朝外；lean 是牆腳外張"""
    H = (z1-z0)/rows; m.block(T @ frame((0, d*.6, (z0+z1)/2)), (w, d*.5, z1-z0), '4A4A50', 0, 0, 'z')
    for r in range(rows):
        x = -w/2; off = lean*(1-(r+.5)/rows)
        while x < w/2-.02:
            L = min(rnd(lo, hi), w/2-x); L = w/2-x if w/2-x-L < lo*.5 else L; m.block(T @ frame((x+L/2, d/2-off+rnd(-.04, .03), z0+H*(r+.5))), (L-.02, d, H-.02), random.choice(cols), ch, .025, 'Yz', .13); x += L
def banner(m, T, w, h, col=BLUE, bone=None):
    """旗：X 橫、-Y 朝外、往下垂；底部燕尾，金邊、六角燈徽"""
    n = 6; f = lambda x, t: V((x*w/2, -.05-.05*math.sin(t*5+x*2)*t, -h*t-(.16*h*(1-abs(x)) if t > .99 else 0)*-1)); xs = [-1, -.5, 0, .5, 1]; R = [[T @ f(x, t/n) for x in xs] for t in range(n+1)]
    m.loft(R, lambda i, j: tint(BLUE2 if i < 1 else col, .05), cap=(0, 0), close=False, flip=True); m.loft([[v+T.to_3x3() @ V((0, .02, 0)) for v in q] for q in R], col, cap=(0, 0), close=False)      # 背面退 2 公分，烘焙才不會自己擋自己
    for sx in (-1, 1): [m.beam(T @ (f(sx, i/n)+V((0, -.012, 0))), T @ (f(sx, (i+1)/n)+V((0, -.012, 0))), .05, .03, GOLD, .008, up=T.to_3x3() @ V((0, -1, 0))) for i in range(n)]
    [m.beam(T @ (f(xs[i], 1)+V((0, -.012, 0))), T @ (f(xs[i+1], 1)+V((0, -.012, 0))), .05, .03, GOLD, .008, up=T.to_3x3() @ V((0, -1, 0))) for i in range(4)]
    c = V((0, -.13, -h*.45)); hx = [c+V((w*.27*math.sin(PI/3*i), 0, w*.27*math.cos(PI/3*i))) for i in range(6)]; [m.beam(T @ hx[i], T @ hx[(i+1) % 6], w*.07, .03, GOLD, .008, up=T.to_3x3() @ V((0, -1, 0))) for i in range(6)]; m.block(T @ frame(c, 0, 0, PI/4), (w*.18, .03, w*.18), GOLD, .01); m.beam(T @ V((-w*.62, -.05, .04)), T @ V((w*.62, -.05, .04)), .09, .09, WOOD[0], .02); [m.block(T @ frame((s*w*.64, -.05, .04)), (.12, .14, .14), GOLD, .03) for s in (-1, 1)]
def drift(m, x, y, z, rx, ry, h, n=10):
    """雪堆"""
    m.loft([[V((x+math.cos(a)*rx*q*(1+.12*math.sin(a*3+x)), y+math.sin(a)*ry*q*(1+.12*math.cos(a*2+y)), z+h*zz)) for a in (i*2*PI/n for i in range(n))] for zz, q in ((-.15, 1.05), (.35, .86), (.75, .58), (1, .22))], lambda i, j: tint((SNOW2, SNOW, SNOW)[min(i, 2)], .03), cap=(0, 1))
