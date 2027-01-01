"""自家屋子共用：尺寸讀 web/data/home.json，跟 web/js/sim/homegeo.js 同一份。本地座標 X＝右（u）、Y＝往屋後（v）、Z＝離這一層地板多高"""
from arch import *
import arch
P2 = 2*PI; SITE = json.load(open(os.path.join(DEMO, 'data', 'home.json')))['site']; FL = SITE['floors']; BACK = 4; CV = 7.7; OUT_, IN_, LIFT = 3.3, 1.95, 1.85; GAP = 100; COOL = []
DARK = '2E2A2C'; STN = ('8F8A82', '9C958A', '7E7B79', '8A8478', 'A39C8F'); STN2 = ('6C7080', '7A7E8C', '5F6373', '84868F', '6A6A78'); DIRT = ('4A3A2C', '5A4735', '3E3026'); PLANK = ('7D5433', '6B4528', '8C6038', '74492B')
def rand(seed): random.seed(seed)
def big(m, name, fn, halo=()):
    """跟 detail.module 一樣登記，但房間很大，每件隔 100 公尺"""
    i = len(KIT['order']); X = i*float(GAP); KIT['order'].append(name); f0 = len(m.f); l = []; fn(frame((X, 0, 0)), l); LIGHTS.extend((p, w) for p, w, *q in l if q[:1] != ['cool']); COOL.extend((p, w) for p, w, *q in l if q[:1] == ['cool']); near = [[round(p.x-X, 2), round(p.y, 2), round(p.z, 2)] for p, w, *q in l if not q]; fire = [[round(p.x-X, 2), round(p.y, 2), round(p.z, 2)] for p, w, *q in l if q and q[0] == 'fire']; KIT['halo'][name] = near; KIT['fire'][name] = fire; KIT['tris'][name] = sum(len(f)-2 for f in m.f[f0:])
def tile(m, T, x0, x1, z0, z1, col, dep=.06, ch=.04, g=.012, e=.7, k='main', j=.10):
    """一塊貼面：面朝 -Y，只有正面與四條倒角（10 個三角形）。大面積石牆、地板都用它"""
    c = tint(col, j) if isinstance(col, str) else col; k = AUTO.get(col, k) if k == 'main' and isinstance(col, str) else k; x0 += g; x1 -= g; z0 += g; z1 -= g; ch = min(ch, (x1-x0)*.3, (z1-z0)*.3); o = [(x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1)]; d = [rnd(-.012, .012) for _ in '1234'] if dep > .03 else [0]*4; i = [(x0+ch, -dep+d[0], z0+ch), (x1-ch, -dep+d[1], z0+ch), (x1-ch, -dep+d[2], z1-ch), (x0+ch, -dep+d[3], z1-ch)]; ou, ov = rnd(0, 8), rnd(0, 8); uv = lambda p: (p[0]/2+ou, p[2]/2+ov)
    n = m.pts([T @ V(p) for p in o+i]); m.face([n+4, n+5, n+6, n+7], c, [uv(p) for p in i], 0, k)
    for a in range(4): b = (a+1) % 4; m.face([n+a, n+b, n+4+b, n+4+a], c, [uv(o[a]), uv(o[b]), uv(i[b]), uv(i[a])], e, k)
def masonry(m, T, w, z0, z1, holes=(), sz=(1.25, .62), cols=STN, dep=.07, back='3A383C', ch=.05, x0=None):
    """砌石牆：T 的 X 沿牆、-Y 朝看得到的那面，holes 是 (x0,x1,z0,z1) 的開口"""
    a0 = -w/2 if x0 is None else x0; n = max(1, round((z1-z0)/sz[1])); H = (z1-z0)/n
    for r in range(n):
        za, zb = z0+H*r, z0+H*(r+1); cut = sorted((h[0], h[1]) for h in holes if h[2] < zb-.05 and h[3] > za+.05); x = a0; seg = []
        for a, b in cut:
            if a > x: seg.append((x, a))
            x = max(x, b)
        if x < a0+w-.01: seg.append((x, a0+w))
        for a, b in seg:
            m.poly([T @ V(p) for p in ((a, 0, za), (b, 0, za), (b, 0, zb), (a, 0, zb))], back); x = a-(rnd(.2, .6)*sz[0] if r % 2 and b-a > sz[0] else 0)
            while x < b-.03:
                L = sz[0]*rnd(.72, 1.28); L = b-x if b-x-L < sz[0]*.35 else L; p = max(x, a); tile(m, T, p, min(x+L, b), za, zb, random.choice(cols), dep*rnd(.75, 1.2), ch); x += L
        for h in holes:      # 門洞頂端落在這一排中間：楣上補一條
            if za+.05 < h[3] < zb-.05: m.poly([T @ V(p) for p in ((h[0], 0, h[3]), (h[1], 0, h[3]), (h[1], 0, zb), (h[0], 0, zb))], back); q = (h[0]+h[1])/2; [tile(m, T, u, v, h[3], zb, random.choice(cols), dep, ch) for u, v in ((h[0], q), (q, h[1]))]
def paving(m, T, x0, x1, y0, y1, sz=(1.1, 1.1), cols=STN, dep=.035, holes=(), back='34302E', brick=True, ch=.035, k='main', j=.10):
    """地板：T 的 XY 平面，朝上；頂面高度是 0。holes 是 (x0,x1,y0,y1)"""
    F = T @ frame((0, 0, 0), 0, -PI/2); n = max(1, round((y1-y0)/sz[1])); H = (y1-y0)/n      # F：本地 (x, -y, z) → 世界 (x, z, y)
    for r in range(n):
        ya, yb = y0+H*r, y0+H*(r+1); cut = sorted((h[0], h[1]) for h in holes if h[2] < yb-.05 and h[3] > ya+.05); x = x0; seg = []
        for a, b in cut:
            if a > x: seg.append((x, a))
            x = max(x, b)
        if x < x1-.01: seg.append((x, x1))
        for a, b in seg:
            m.poly([T @ V(p) for p in ((a, ya, -dep), (b, ya, -dep), (b, yb, -dep), (a, yb, -dep))], back); x = a-(sz[0]*.5 if brick and r % 2 else 0)
            while x < b-.03:
                L = sz[0]*(rnd(.8, 1.2) if brick else 1); L = b-x if b-x-L < sz[0]*.3 else L; p = max(x, a); q = min(x+L, b); G = T @ M(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, -dep), (0, 0, 0, 1))); tile(m, G, p, q, ya, yb, random.choice(cols), dep, ch, k=k, j=j); x += L
def flat(m, T, x0, x1, y0, y1, z, col, up=True, k='main'): p = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]; m.poly([T @ V(q) for q in (p if up else p[::-1])], col, k)
def nz(*p): return N.noise(V(p))
def cavewall(m, T, x0, x1, h, st=1.5, amp=.9, cols=STN2, holes=(), seed=0, foot=None):
    """岩壁：面朝 -Y，只往外凹（+Y），不會擋到人。T 的 X 沿牆"""
    def grid(a, b, cuts):      # 格線對齊門洞邊，門框外才不會被岩壁蓋住
        q = [a, *cuts, b]; return [q[i]+(q[i+1]-q[i])*j/n for i in range(len(q)-1) for n in [max(1, round((q[i+1]-q[i])/st))] for j in range(n)]+[b]
    X = grid(x0, x1, sorted(c for q in holes for c in q[:2])); Z = grid(0, h, sorted({c for q in holes for c in q[2:] if c > .01})); nx, nz_ = len(X)-1, len(Z)-1; P = [[None]*(nz_+1) for _ in range(nx+1)]
    for i in range(nx+1):
        for k in range(nz_+1):
            x, z = X[i], Z[k]; e = 0 < i < nx; near = min([max(q[0]-x, x-q[1], z-q[3], 0) for q in holes] or [9]); f = max(0, min(1, near/1.6)); q = nz(x*.16+seed, z*.22, seed*3.1)*.9+nz(x*.55+seed, z*.6, 7.7)*.5; d = f*(amp*max(0, min(1.4, .55+q))+(.35*(z/h)**2)*amp); jx = f*nz(x*3.1, z*2.7, seed+1.3)*st*.42 if e else 0; jz = f*nz(x*2.3, z*3.3, seed+9.3)*st*.42 if 0 < k < nz_ else 0; P[i][k] = V((x+jx+(0 if e else (1 if i else -1)*amp*1.8), d, z+jz))      # 兩端多伸出去，跟隔壁那面牆交叉，牆角才不透光
    I = {}      # 頂點共用：平緩處圓滑、轉折處才有稜（done 會照角度分）
    def at_(i, k):
        if (i, k) not in I: I[i, k] = m.pts([T @ P[i][k]])
        return I[i, k]
    ou = rnd(0, 8)
    for i in range(nx): q = [V((P[i][0].x, -.2, -.012)), V((P[i+1][0].x, -.2, -.012)), V((P[i+1][0].x, P[i+1][0].y+.3, -.012)), V((P[i][0].x, P[i][0].y+.3, -.012))]; m.poly([T @ v for v in q], tint(cols[i % len(cols)], .05)) if P[i][0].y+P[i+1][0].y > .02 else None      # 岩壁往外凹，地板要跟著接過去
    for i in range(nx):
        for k in range(nz_):
            a, b, c, d = P[i][k], P[i+1][k], P[i+1][k+1], P[i][k+1]; ce = (a+b+c+d)/4
            if any(q[0] < ce.x < q[1] and q[2] < ce.z < q[3] for q in holes): continue
            t = ce.z/h; cl = shade3(cols, ce.x*.10, ce.z*.35, seed, .84+.26*min(1, t*1.6))
            if foot: w = max(0, min(1, (foot[1]*(1+nz(ce.x*.4, 0, seed))-ce.z)/.9)); g = lin(foot[0][(i//2+k) % len(foot[0])]); cl = tuple(x*(1-w)+y*w for x, y in zip(cl, g))
            ids = ((i, k), (i+1, k), (i+1, k+1), (i, k+1)); pp = (a, b, c, d)
            for f in ((0, 1, 2), (0, 2, 3)) if (i+k) % 2 else ((0, 1, 3), (1, 2, 3)): m.face([at_(*ids[q]) for q in f], tuple(x*rnd(.96, 1.04) for x in cl), [(pp[q].x/2+ou, pp[q].z/2+ou) for q in f], 0, 'main', True)
def shade3(cols, x, y, seed, k=1):
    """幾個岩石色之間慢慢過渡，不要一面一個色"""
    v = (nz(x+seed, y, 3.3)*.5+.5)*len(cols)*1.6; i = int(v); f = v-i; a, b = lin(cols[i % len(cols)]), lin(cols[(i+1) % len(cols)]); return tuple((p*(1-f)+q*f)*k for p, q in zip(a, b))
def caveroof(m, T, x0, x1, y0, y1, h, st=2.0, amp=1.4, cols=STN2, seed=0):
    """岩頂：朝下，只往上凹；四邊多伸出一點跟岩壁咬合"""
    nx, ny = max(2, round((x1-x0)/st)), max(2, round((y1-y0)/st)); P = [[V((x0+(x1-x0)*i/nx+nz(i*1.7, j*1.3, seed)*st*.35, y0+(y1-y0)*j/ny+nz(i*1.1, j*2.1, seed+4)*st*.35, h+amp*max(0, .5+nz(i*st*.13+seed, j*st*.13, 2.2)*1.1+nz(i*st*.5, j*st*.5, seed)*.4))) for j in range(ny+1)] for i in range(nx+1)]
    for i in range(nx+1):      # 四邊壓到岩壁頂以下再外伸，牆角才不露空；+Y 是井口，只壓不伸
        for j in range(ny+1):
            if i in (0, nx) or j in (0, ny): P[i][j] += V(((i == nx)*1.5-(i == 0)*1.5, -(j == 0)*1.5, h-.25-P[i][j].z))
    n0 = m.pts([T @ P[i][j] for i in range(nx+1) for j in range(ny+1)]); I = lambda i, j: n0+i*(ny+1)+j; ou = rnd(0, 8)
    for i in range(nx):
        for j in range(ny):
            e = ((i, j), (i, j+1), (i+1, j+1), (i+1, j)); c = P[i][j]; cl = shade3(cols, c.x*.09, c.y*.09, seed, .74)
            for f in ((0, 1, 2), (0, 2, 3)): m.face([I(*e[q]) for q in f], tuple(x*rnd(.96, 1.04) for x in cl), [(P[e[q][0]][e[q][1]].x/2+ou, P[e[q][0]][e[q][1]].y/2+ou) for q in f], 0, 'main', True)
def rockcol(m, T, r, h, cols=STN2, seed=0, n=9, rows=7, flare=1.7):
    q = random.Random(seed); b = [q.uniform(.86, 1.12) for _ in range(n)]; f = lambda t: r*(1+(flare-1)*(abs(2*t-1)**4)*(1 if t > .5 else .55)); m.loft([[T @ V((math.cos(a)*f(t)*b[(i+j//2) % n]*(1+q.uniform(-.05, .05)), math.sin(a)*f(t)*b[(i+j//2) % n], h*t)) for i, a in enumerate((i*P2/n+j*.13 for i in range(n)))] for j, t in enumerate(k/rows for k in range(rows+1))], lambda i, j: tint(cols[(i*2+j) % len(cols)], .08, .84+.05*i), smooth=False, cap=(0, 0), edge=lambda i, j: .35 if (i+j) % 3 == 0 else 0)
def spike(m, p, r, h, cols=STN2, n=6, k='main', seed=0, lean=(0, 0)):
    """石筍（h>0）或鐘乳石（h<0）"""
    q = random.Random(seed); b = [q.uniform(.75, 1.2) for _ in range(n)]; p = V(p); m.loft([[p+V((math.cos(i*P2/n+seed)*r*s*b[i]+lean[0]*t, math.sin(i*P2/n+seed)*r*s*b[i]+lean[1]*t, h*t)) for i in range(n)] for t, s in ((0, 1.1), (.35, .7), (.72, .34), (1, .03))], lambda i, j: tint(cols[(i+j) % len(cols)], .08), k, (0, 0), False, edge=lambda i, j: .3 if j % 2 else 0)
def crystal(m, p, r, h, d=(0, 0, 1), cols=('8FE3FF', 'C4F0FF', '5AB8F0'), k='glow', n=6):
    p, d = V(p), V(d).normalized(); s = d.orthogonal().normalized(); u = d.cross(s); R = lambda t, q: [p+d*h*t+(s*math.cos(j*P2/n)+u*math.sin(j*P2/n))*r*q for j in range(n)]; m.loft([R(0, .75), R(.70, 1), R(1, .06)], lambda i, j: tint(cols[(i+j) % len(cols)], .05), k, (0, 0), False)
def shroom(m, T, h, r, cap=('3FA6B8', '58C4CE', '2F8AA4'), under='9CF4F0', stem='CFE4E0', lean=0):
    B = at(T, 0, 0, 0, 0, lean); lathe(m, B, ((-.05, r*.30), (h*.5, r*.18), (h, r*.24)), stem, 7); lathe(m, B, ((h-.10*r, r*.96), (h, r*1.04), (h+r*.36, r*.80), (h+r*.62, r*.40), (h+r*.70, r*.08)), lambda i, j: tint(cap[(i+j) % 3], .06), 10, cap=(0, 0), edge=lambda i, j: .5 if i == 0 else 0); lathe(m, B, ((h-.09*r, r*.93), (h-.02, r*.26)), under, 10, 'glow', cap=(0, 0)); [ball(m, B @ V((r*.72*math.cos(a), r*.72*math.sin(a), h+r*.40)), r*.09, 'DFFFF8', 5, 'glow') for a in (q*P2/5+h for q in range(5))]
def hanglamp(m, T, x, y, top, z, l, s=.8, pw=260):
    """從天花板垂下來的燈籠：top 是天花板高度、z 是燈心"""
    iron(m, [T @ V((x, y, top)), T @ V((x, y, z+.70*s))], .014, 4); lampion(m, at(T, x, y, z), s, False); l.append((T @ V((x, y, z-.45*s)), pw))
def torch(m, T, l, pw=420, z=2.2):
    """牆上的火把：T 的 -Y 朝房間"""
    box(m, T, (0, -.03, z-.25), (.18, .06, .42), IRON2, .01, k='metal'); bar(m, T, (0, -.05, z-.35), (0, -.30, z+.05), .07, .07, WOOD[1], .015); lathe(m, at(T, 0, -.32, z+.04), ((0, .07), (.10, .13), (.20, .15), (.21, .11)), IRON2, 8, 'metal'); flames(m, at(T, 0, -.32, z+.18), .12, .42, 4); l.append((T @ V((0, -.75, z+.35)), pw, 'fire'))
def ringpt(p, r):
    """繞井一圈 8 等分的反函式：p → 方形環上的點（dv 從井心量）"""
    p %= 8; return (-r+r*p, -r) if p <= 2 else (r, -r+r*(p-2)) if p <= 4 else (r-r*(p-4), r) if p <= 6 else (-r, r-r*(p-6))
def finish2(m, name, res, samples, scale, near=.5, far=5.0):
    """屋裡與地下的光照圖：R 近距遮蔽×遠距遮蔽、G 暖光（燈、火）、B 冷光（蘑菇、水、水晶）。有冷光的檔 B 才是冷光，否則是遠距遮蔽"""
    print('EXPORT- 三角', KIT['tris']); o = m.done(sharp=42); P = os.path.join(OUT, name+'_bake.webp'); bake(o, name, res, samples, near=near, far=far, scale=scale, lights=LIGHTS)
    if COOL:
        a = load(P); [o.data.uv_layers.remove(q) for q in [o.data.uv_layers['LM']]]; random.seed(1); bake(o, name, res, samples, near=near, far=far, scale=scale, lights=COOL); b = load(P); a[:, :, 0] *= .45+.55*a[:, :, 2]; a[:, :, 2] = b[:, :, 1]; save(a, P, srgb=False, q=86)
    out([o], name); json.dump({k: v for k, v in KIT.items() if k not in ('tris', 'solid')}, open(os.path.join(DEMO, 'data', name+'.json'), 'w'), separators=(',', ':'))
def load(p): im = bpy.data.images.load(p); im.colorspace_settings.name = 'Non-Color'; w, h = im.size; a = np.array(im.pixels[:], np.float32).reshape(h, w, 4)[:, :, :3].copy(); bpy.data.images.remove(im); return a
