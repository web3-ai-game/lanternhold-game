"""居民的衣服：用主角的骨架，一圈一圈拉出褲子、上衣、長袍、圍裙、厚外套、帽子與工具。給 folk.py 用。
頂點色：R 零件編號 ×8/255，G 顏色欄 ×32/255（0 貼圖 1 上衣 2 褲子 3 圍裙 4 皮革 5 膚色 6 滾邊 7 木頭），B 明暗。"""
import bpy, math
from mathutils import Vector as V
TOP, LEG, APR, HIDE, SKIN, TRIM, WOOD = range(1, 8); PI = math.pi; sm = lambda a, b, x: (lambda t: t*t*(3-2*t))(max(0, min(1, (x-a)/(b-a))))
class Wear:
    def __init__(s, rig, uvs): s.rig = rig; s.uvs = uvs; s.obs = {}
    def begin(s, part): s.part = part; s.v = []; s.f = []; s.w = []; s.c = []
    def add(s, p, w, slot, sh=1.): s.v.append(tuple(p)); s.w.append(w); s.c.append((slot, sh)); return len(s.v)-1
    def loft(s, rings, n=14, cap=(False, False)):
        """rings：[(中心, 半寬向量, 半深向量, 權重（dict 或 f(點)）, 顏色欄, 明暗, 皺褶)]"""
        R = []
        for c, a, b, w, slot, sh, fold in rings:
            r = []
            for i in range(n):
                t = 2*PI*i/n; k = 1+fold*math.cos(t*n/2); p = V(c)+V(a)*math.cos(t)*k+V(b)*math.sin(t)*k; r.append(s.add(p, w(p) if callable(w) else w, slot, sh*(1+fold*3.2*math.cos(t*n/2))))
            R.append(r)
        for p, q in zip(R, R[1:]):
            for i in range(n): s.f.append((p[i], p[(i+1) % n], q[(i+1) % n], q[i]))
        if cap[0]: s.f.append(tuple(reversed(R[0])))
        if cap[1]: s.f.append(tuple(R[-1]))
        return R
    def tube(s, path, n=10, cap=(False, True)):
        """path：[(點, 半徑, 權重, 欄, 明暗)]，截面垂直路徑"""
        P = [V(q[0]) for q in path]; out = []
        for i, q in enumerate(path):
            d = (P[min(i+1, len(P)-1)]-P[max(i-1, 0)]).normalized(); a = d.cross(V((0, 1, 0))).normalized(); b = d.cross(a); r = q[1] if isinstance(q[1], tuple) else (q[1], q[1]); out.append((P[i], a*r[0], b*r[1], q[2], q[3], q[4], 0))
        return s.loft(out, n, cap)
    def box(s, c, h, w, slot, sh=1.):
        I = [s.add((c[0]+x*h[0], c[1]+y*h[1], c[2]+z*h[2]), w, slot, sh*(.8 if z < 0 else 1.08)) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]; s.f += [tuple(I[k] for k in q) for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
    def end(s):
        import bmesh
        me = bpy.data.meshes.new(f'w{s.part}'); me.from_pydata(s.v, [], s.f); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(me.name, me); bpy.context.collection.objects.link(o)
        for u in s.uvs: me.uv_layers.new(name=u)
        c = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT')
        for q, (k, sh) in zip(c.data, s.c): q.color = (s.part*8/255, k*32/255, max(0, min(1, sh*.72)), 1)
        G = {b.name: o.vertex_groups.new(name=b.name) for b in s.rig.data.bones}
        for i, w in enumerate(s.w):
            t = sum(w.values())
            for k, x in w.items():
                if x > .001: G[k].add([i], x/t, 'REPLACE')
        s.obs[s.part] = o
X, Y = V((1, 0, 0)), V((0, 1, 0))
def skirt(hip, knee, low):
    """裙襬跟著兩條腿走：越低越聽腿的，中間兩邊各半"""
    def f(p):
        r = sm(-.10, .10, p.x); d = sm(hip, knee, p.z)*.92; k = sm(knee+.10, low, p.z)*.75; return {'hips': 1-d, 'legR': d*(1-k)*r, 'legL': d*(1-k)*(1-r), 'shinR': d*k*r, 'shinL': d*k*(1-r)}
    return f
def torso(w, g, slot, trim, low=.80, neck=.078, col=1.):
    """軀幹：下襬到脖子。g 是整體放寬多少"""
    H, S, C = {'hips': 1}, {'spine': 1}, {'chest': 1}; f = skirt(.95, .50, .40); R = [(low, .205, .158, f, trim, .78, .02), (low+.035, .203, .156, f, trim, .95, .02), (low+.036, .200, .153, f, slot, .80, .02), (.92, .186, .142, H, slot, .92, .01), (1.00, .170, .128, {'hips': .5, 'spine': .5}, slot, .82, 0), (1.10, .178, .130, S, slot, .98, 0), (1.22, .200, .142, {'spine': .4, 'chest': .6}, slot, 1.04, 0), (1.33, .212, .146, C, slot, 1.08, 0), (1.41, .186, .124, C, slot, 1.06, 0), (1.455, .118, .098, C, slot, .98, 0), (1.475, neck+.012, neck+.010, C, trim, 1.05*col, 0), (1.50, neck, neck, {'chest': .5, 'neck': .5}, trim, .80*col, 0)]
    w.loft([((0, .012 if z < 1.3 else -.006, z), X*(a+g), Y*(b+g), q, k, sh, fo) for z, a, b, q, k, sh, fo in R], 20)
def sleeves(w, g, slot, trim, hand=True):
    for s, c in ((1, 'R'), (-1, 'L')):
        A, F, H = {'arm'+c: 1}, {'fore'+c: 1}, {'hand'+c: 1}; P = lambda x, y, z: (x*s, y, z)
        w.tube([(P(.135, -.01, 1.405), .075+g, {'chest': 1}, slot, .86), (P(.205, -.01, 1.385), .088+g, {'chest': .5, 'arm'+c: .5}, slot, 1.06), (P(.265, -.012, 1.335), .083+g, A, slot, 1.08), (P(.33, -.02, 1.235), .070+g, A, slot, 1.0), (P(.385, -.028, 1.145), .061+g, {'arm'+c: .6, 'fore'+c: .4}, slot, .88), (P(.42, -.01, 1.075), .059+g, F, slot, .98), (P(.475, .04, .965), .051+g, F, slot, .94), (P(.476, .041, .962), .056+g, F, trim, 1.05), (P(.492, .054, .925), .055+g, F, trim, .9), (P(.492, .054, .925), .034, F, trim, .5)], 11)
        if hand:
            w.tube([(P(.487, .050, .935), .030, H, SKIN, .8), (P(.500, .060, .900), (.038, .028), H, SKIN, 1.), (P(.512, .072, .862), (.046, .026), H, SKIN, 1.05), (P(.520, .085, .825), (.043, .024), H, SKIN, 1.), (P(.520, .104, .795), (.036, .021), H, SKIN, .92), (P(.512, .122, .780), (.022, .014), H, SKIN, .85)], 9); w.tube([(P(.488, .085, .885), .015, H, SKIN, .95), (P(.478, .112, .855), .014, H, SKIN, 1.), (P(.480, .126, .828), .009, H, SKIN, 1.)], 6)
def belt(w, z, a, b, g=.0):
    f = {'hips': .5, 'spine': .5}; w.loft([((0, .012, z+d), X*(a+e), Y*(b+e), f, HIDE, sh, 0) for d, e, sh in ((-.026, .002, .7), (-.024, .014, 1.), (.024, .014, 1.1), (.026, .002, .8))], 20); w.box((0, b+.024, z), (.026, .006, .024), f, TRIM, 1.3); w.box((.12, b+.006, z-.045), (.04, .03, .045), f, HIDE, 1.05)
def build(rig, uvs):
    w = Wear(rig, uvs)
    w.begin(9)       # 褲子與靴子
    for s, c in ((1, 'R'), (-1, 'L')):
        L, S, F = {'leg'+c: 1}, {'shin'+c: 1}, {'foot'+c: 1}; P = lambda x, y, z: (x*s, y, z); w.tube([(P(.085, .005, .94), .105, {'hips': 1}, LEG, .8), (P(.105, .003, .84), .104, {'hips': .4, 'leg'+c: .6}, LEG, .9), (P(.118, .004, .68), .090, L, LEG, 1.), (P(.127, .010, .50), .071, {'leg'+c: .6, 'shin'+c: .4}, LEG, .92), (P(.131, .004, .42), .070, S, LEG, .95), (P(.134, .000, .36), .068, S, LEG, .8), (P(.134, .000, .37), .082, S, HIDE, 1.15), (P(.134, -.002, .32), .084, S, HIDE, 1.05), (P(.135, -.006, .22), .068, S, HIDE, .95), (P(.138, -.010, .12), .060, {'shin'+c: .5, 'foot'+c: .5}, HIDE, .9), (P(.140, -.004, .06), .066, F, HIDE, .9), (P(.140, .0, .004), .070, F, HIDE, .6)], 12)
        w.loft([((.140*s, y, z), X*a, V((0, 0, 1))*b, F, HIDE, sh, 0) for y, z, a, b, sh in ((-.075, .048, .045, .044, .7), (.03, .058, .058, .056, .95), (.10, .050, .060, .047, 1.1), (.165, .038, .052, .035, 1.05), (.20, .030, .030, .022, .9))], 10, (True, True))
    w.end()
    w.begin(10); torso(w, 0, TOP, TRIM, .74); sleeves(w, 0, TOP, TRIM); belt(w, 1.0, .170, .128); w.end()                                        # 平民上衣
    w.begin(11); torso(w, .004, TOP, TRIM, .88, .082); sleeves(w, .010, TOP, TRIM); f = skirt(.98, .52, .18)                                       # 長袍
    w.loft([((0, .012, z), X*a, Y*b, f, k, sh, fo) for z, a, b, k, sh, fo in ((.045, .300, .275, TRIM, .55, .05), (.095, .298, .270, TRIM, .85, .05), (.096, .292, .264, TOP, .72, .05), (.30, .262, .232, TOP, .88, .045), (.55, .232, .196, TOP, .96, .035), (.78, .208, .164, TOP, 1., .02), (.98, .176, .134, TOP, .85, 0))], 24); w.loft([((0, .012, z), X*(.172+e), Y*(.130+e), {'hips': .5, 'spine': .5}, TRIM, sh, 0) for z, e, sh in ((.965, .012, .7), (.985, .022, 1.), (1.015, .022, 1.1), (1.03, .010, .8))], 20)
    for x in (-.035, .035): w.box((x, .172, .84), (.016, .006, .13), skirt(.98, .52, .18)(V((x, .17, .75))), TRIM, 1.1)
    w.loft([((0, y, z), X*a, Y*b, {'chest': 1}, TRIM, sh, 0) for y, z, a, b, sh in ((-.01, 1.375, .235, .165, .7), (-.012, 1.42, .205, .150, 1.05), (-.02, 1.475, .135, .120, 1.12), (-.02, 1.50, .098, .092, .8))], 18); w.end()
    w.begin(12)      # 圍裙：前面一片，肩帶與背後的結
    def flap(p): return {'chest': 1} if p.z > 1.2 else {'spine': 1} if p.z > 1.03 else skirt(.95, .50, .40)(p)
    G = [(1.36, .095, .150, 1.05), (1.24, .115, .158, 1.02), (1.10, .150, .148, .96), (1.00, .170, .140, .86), (.90, .185, .158, .98), (.72, .200, .176, 1.), (.52, .205, .186, .95), (.50, .205, .186, .7)]; R = []
    for z, a, y, sh in G: R.append([w.add(V((a*math.sin(t*1.15)/math.sin(1.15), .012+(y+.012)*math.cos(t*.95)**.8, z)), flap(V((a*t, y, z))), APR, sh*(1-.12*abs(t)+.08*math.cos(t*9)*(z < .95))) for t in (-1, -.66, -.33, 0, .33, .66, 1)])
    for p, q in zip(R, R[1:]): w.f += [(p[i], p[i+1], q[i+1], q[i]) for i in range(6)]
    for s in (1, -1): w.tube([((.085*s, .148, 1.35), .012, {'chest': 1}, HIDE, 1.), ((.095*s, .105, 1.44), .012, {'chest': 1}, HIDE, 1.1), ((.085*s, .0, 1.475), .012, {'chest': 1}, HIDE, 1.1), ((.075*s, -.128, 1.42), .013, {'chest': 1}, HIDE, 1.), ((.03*s, -.158, 1.30), .013, {'chest': 1}, HIDE, 1.), ((-.05*s, -.146, 1.15), .013, {'spine': 1}, HIDE, .95), ((-.10*s, -.105, 1.02), .013, {'spine': 1}, HIDE, .9)], 5)
    w.box((.0, .192, .80), (.075, .008, .055), skirt(.95, .50, .40)(V((0, .19, .8))), APR, .8); w.loft([((0, .012, z), X*(.172+e), Y*(.130+e), {'hips': .5, 'spine': .5}, HIDE, sh, 0) for z, e, sh in ((.985, .012, .7), (.990, .020, 1.), (1.010, .020, 1.1), (1.015, .012, .8))], 18); w.end()
    w.begin(13); torso(w, .030, TOP, TRIM, .86, .100, 1.1); sleeves(w, .020, TOP, TRIM); f = skirt(.98, .52, .30)                                  # 厚外套：毛領、毛邊
    w.loft([((0, .012, z), X*a, Y*b, f, k, sh, fo) for z, a, b, k, sh, fo in ((.44, .262, .228, TRIM, .6, .03), (.455, .276, .242, TRIM, .95, .03), (.505, .274, .240, TRIM, 1.1, .03), (.52, .250, .216, TOP, .78, .025), (.72, .238, .194, TOP, .95, .02), (.90, .220, .176, TOP, 1., .01), (.99, .204, .160, TOP, .86, 0))], 22); belt(w, 1.0, .200, .158)
    w.loft([((0, y, z), X*a, Y*b, {'chest': 1}, TRIM, sh, fo) for y, z, a, b, sh, fo in ((-.012, 1.385, .205, .150, .7, .03), (-.014, 1.41, .222, .172, .95, .04), (-.02, 1.455, .185, .160, 1.15, .04), (-.02, 1.495, .130, .125, 1., .03), (-.02, 1.485, .095, .092, .6, 0))], 20)
    for z in (1.28, 1.16, .88): w.box((.02, .190 if z > 1 else .206, z), (.018, .012, .012), {'chest': 1} if z > 1.2 else {'spine': 1} if z > 1 else {'hips': 1}, WOOD, 1.2)
    w.end(); H = {'head': 1}
    w.begin(16); w.loft([((0, y, z), X*a, Y*b, H, k, sh, 0) for y, z, a, b, k, sh in ((-.01, 1.755, .124, .146, TRIM, .7), (-.01, 1.758, .134, .156, TRIM, 1.), (-.012, 1.795, .134, .156, TRIM, 1.05), (-.014, 1.80, .150, .170, APR, .9), (-.03, 1.845, .152, .170, APR, 1.05), (-.045, 1.875, .10, .12, APR, 1.15), (-.045, 1.885, .012, .012, APR, 1.1))], 16, (False, True)); w.end()                      # 扁帽
    w.begin(17); w.loft([((0, y, z), X*a, Y*b, H, k, sh, fo) for y, z, a, b, k, sh, fo in ((-.02, 1.700, .126, .140, TRIM, .6, 0), (-.02, 1.705, .148, .164, TRIM, .95, .03), (-.02, 1.775, .152, .168, TRIM, 1.15, .03), (-.02, 1.785, .132, .150, TOP, .8, 0), (-.03, 1.86, .118, .134, TOP, 1.05, 0), (-.04, 1.915, .06, .07, TOP, 1.12, 0), (-.04, 1.925, .01, .01, TOP, 1.1, 0))], 18, (False, True)); w.end()       # 毛帽
    w.begin(18); w.loft([((0, y, z), X*a, Y*b, q, 0, sh, fo) for y, z, a, b, q, sh, fo in ((-.055, 1.80, .085, .070, H, .8, 0), (-.085, 1.72, .112, .075, H, 1.05, .05), (-.100, 1.60, .118, .068, H, .95, .07), (-.125, 1.48, .115, .058, {'head': .4, 'chest': .6}, 1., .08), (-.160, 1.34, .095, .045, {'chest': 1}, .92, .08), (-.170, 1.22, .055, .030, {'chest': 1}, .8, .06), (-.168, 1.18, .012, .010, {'chest': 1}, .7, 0))], 14, (True, True)); w.end()       # 長髮
    q = {'hammer': 1}; w.begin(19); w.tube([((.51, .09, 1.62), .015, q, WOOD, 1.1), ((.51, .09, 1.0), .015, q, WOOD, 1.), ((.51, .09, .36), .016, q, WOOD, .9)], 7, (True, True)); w.loft([((.51, .09, z), X*a, Y*b, q, k, sh, fo) for z, a, b, k, sh, fo in ((.40, .022, .022, HIDE, .8, 0), (.36, .034, .028, HIDE, 1., 0), (.33, .05, .032, WOOD, 1.2, .05), (.14, .12, .045, WOOD, 1.35, .09), (.06, .14, .05, WOOD, 1.0, .10))], 14, (True, True)); w.end()        # 掃帚
    w.begin(21); w.tube([((.51, .09, .74), .014, q, WOOD, 1.1), ((.51, .09, 1.06), .013, q, WOOD, 1.)], 7, (True, True)); w.box((.51, .09, 1.09), (.032, .078, .034), q, TRIM, .55); w.end()      # 手槌
    w.begin(22); w.tube([((.51, .09, .98), .010, q, WOOD, 1.1), ((.51, .09, .56), .011, q, WOOD, 1.)], 6, (True, True)); w.loft([((.51, .09, z), X*a, Y*a, q, WOOD, sh, 0) for z, a, sh in ((.57, .020, .8), (.55, .042, 1.2), (.52, .040, 1.), (.50, .018, .8))], 9, (True, True)); w.end()      # 湯杓
    c = {'chest': 1}; w.begin(20); w.box((0, .37, 1.03), (.205, .150, .135), c, WOOD, .85)                                                          # 木箱
    for z in (.90, 1.03, 1.16): w.box((0, .37, z), (.215, .160, .022), c, WOOD, 1.15)
    for x in (-1, 1):
        for y in (-1, 1): w.box((.20*x, .37+.145*y, 1.03), (.022, .022, .145), c, WOOD, 1.25)
    w.end(); return w.obs
