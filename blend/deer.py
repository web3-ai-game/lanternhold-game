"""紙燈鹿：竹骨紮出稜線、外糊半透明紙，肚裡一團燈火；背上剪紙鏤空的鹿斑會透光。面朝 +Y"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
random.seed(9); reset(); d = Mesh('deer')
J = {'root': (None, (0, 0, 0)), 'body': ('root', (0, -.05, 1.22)), 'rear': ('body', (0, -.42, 1.24)), 'chest': ('body', (0, .34, 1.24)), 'neck1': ('chest', (0, .50, 1.36)), 'neck2': ('neck1', (0, .70, 1.72)), 'head': ('neck2', (0, .84, 2.02)), 'tail': ('rear', (0, -.80, 1.34)), 'earL': ('head', (-.075, .80, 2.13)), 'earR': ('head', (.075, .80, 2.13)), 'bell': ('neck1', (0, .66, 1.40))}
for s, x in (('L', -1), ('R', 1)): J |= {'fa'+s: ('chest', (x*.15, .36, 1.10)), 'fb'+s: ('fa'+s, (x*.155, .33, .66)), 'fc'+s: ('fb'+s, (x*.155, .335, .17)), 'ha'+s: ('rear', (x*.155, -.46, 1.14)), 'hb'+s: ('ha'+s, (x*.165, -.40, .76)), 'hc'+s: ('hb'+s, (x*.165, -.60, .52)), 'hd'+s: ('hc'+s, (x*.165, -.54, .16))}
PAPER, RIB, CUT = 'F3E9D2', '7A5B34', 'FFD27A'; n = 10
def paper(cs, w, rib=.0085, every=1, cap=(1, 1), n=n, rot=0, ringrib=True, p=2.0, long=2):
    """cs：(中心, 半寬, 半高, 法線)；紙面＋沿稜線與環向的竹骨"""
    R = [ring(c, a, b, n, p, rot, z=nn, x=(1, 0, 0)) for c, a, b, nn in cs]; w = w if isinstance(w, list) else [w]*len(R); d.loft(R, lambda i, j: tint(PAPER, .035), 'paper', cap, smooth=False, weights=w)
    for i in range(len(R)):
        if ringrib and i % every == 0:
            for j in range(n): strip(R[i][j], R[i][(j+1) % n], rib, w[i], w[i], V(cs[i][0]))
        if i < len(R)-1:
            for j in range(0, n, long): strip(R[i][j], R[i+1][j], rib*.9, w[i], w[i+1], (V(cs[i][0])+V(cs[i+1][0]))/2)
    return R
def strip(a, b, r, wa, wb, cen, col=RIB):
    a, b = V(a), V(b)
    if (b-a).length < 1e-4: return
    t = (b-a).normalized(); o = ((a+b)/2-V(cen)); o = (o-t*o.dot(t)); o = o.normalized() if o.length > 1e-5 else t.orthogonal(); s = t.cross(o); q = [o*r*1.1, s*r-o*r*.5, -s*r-o*r*.5]
    d.loft([[a+x for x in q], [b+x for x in q]], col, 'main', (0, 0), smooth=False, weights=[wa, wb])
Y = (0, 1, 0)
# 身體：胸深腰細
body = [((0, -.80, 1.28), .055, .075), ((0, -.72, 1.26), .150, .175), ((0, -.54, 1.235), .215, .240), ((0, -.30, 1.215), .222, .235), ((0, -.05, 1.195), .220, .235), ((0, .18, 1.185), .228, .265), ((0, .38, 1.21), .212, .275), ((0, .52, 1.27), .155, .215), ((0, .60, 1.33), .095, .130)]
bw = ['rear', 'rear', 'rear', {'rear': .6, 'body': .4}, 'body', {'body': .5, 'chest': .5}, 'chest', 'chest', {'chest': .5, 'neck1': .5}]; paper([(c, a, b, Y) for c, a, b in body], bw, .0095)
# 頸與頭
nk = [((0, .47, 1.33), .125, .185, (0, .6, .8)), ((0, .56, 1.48), .105, .150, (0, .5, .87)), ((0, .65, 1.65), .085, .118, (0, .45, .89)), ((0, .73, 1.82), .072, .096, (0, .42, .9)), ((0, .79, 1.97), .066, .084, (0, .40, .92))]; paper(nk, [{'chest': .4, 'neck1': .6}, 'neck1', {'neck1': .5, 'neck2': .5}, 'neck2', {'neck2': .6, 'head': .4}], .0075, n=8, rot=PI/8, long=1)
hd = [((0, .755, 2.055), .050, .060, (0, .92, -.38)), ((0, .81, 2.06), .086, .092, (0, .94, -.34)), ((0, .90, 2.030), .080, .084, (0, .94, -.34)), ((0, 1.00, 1.985), .056, .060, (0, .93, -.36)), ((0, 1.10, 1.945), .043, .046, (0, .93, -.36)), ((0, 1.155, 1.925), .032, .034, (0, .93, -.36))]; paper(hd, 'head', .0065, n=8, rot=PI/8, long=1)
d.bone = 'head'; d.block(frame((0, 1.165, 1.925), 0, -.35), (.050, .022, .036), INDIGO3, .010)
for x in (-1, 1): q = [(x*.080, .855, 2.052), (x*.079, .905, 2.052), (x*.066, .935, 2.030), (x*.078, .895, 2.022)]; d.poly(q if x > 0 else q[::-1], INDIGO3); d.beam((x*.081, .848, 2.060), (x*.078, .915, 2.062), .010, .012, INDIGO3, .002)
d.bone = None
# 耳：摺紙菱形
for s, x in (('L', -1), ('R', 1)):
    b, m1, m2, t = V((x*.062, .80, 2.12)), V((x*.125, .845, 2.155)), V((x*.135, .765, 2.200)), V((x*.245, .775, 2.195)); d.bone = 'ear'+s
    for q in ((b, m1, t), (b, t, m2)): d.poly([p for p in q], PAPER, 'paper'); d.poly([p for p in q[::-1]], PAPER, 'paper')
    d.bone = None; [strip(p, q, .006, 'ear'+s, 'ear'+s, (0, .8, 2.0)) for p, q in ((b, m1), (m1, t), (t, m2), (m2, b), (b, t))]
# 腿：前三節、後四節，節點包銅繩
def leg(names, pts, rad):
    for i, nm in enumerate(names):
        a, b = V(pts[i]), V(pts[i+1]); ra, rm, rb = rad[i]; t = (b-a).normalized(); c = lambda q: a.lerp(b, q); w0 = {names[i-1]: .5, nm: .5} if i else nm
        paper([(c(-.03), ra*.80, ra*1.0, -t), (c(.22), rm, rm*1.28, -t), (c(.62), (rm+rb)/2*.92, (rm+rb)/2*1.1, -t), (c(.985), rb, rb*1.1, -t)], [w0, nm, nm, nm], .0055, n=6, rot=PI/6, long=1, every=3)
        if i: d.loft([ring(c(q), r, r*1.12, 6, 2, PI/6, z=-t) for q, r in ((-.035, ra*1.02), (-.02, ra*1.25), (.03, ra*1.25), (.045, ra*1.02))], BRONZE, smooth=False, weights=nm)
for s, x in (('L', -1), ('R', 1)):
    P = lambda k: J[k+s][1]; leg(['fa'+s, 'fb'+s, 'fc'+s], [P('fa'), P('fb'), P('fc'), (x*.155, .365, .055)], [(.088, .092, .046), (.043, .043, .031), (.031, .034, .034)]); leg(['ha'+s, 'hb'+s, 'hc'+s, 'hd'+s], [P('ha'), P('hb'), P('hc'), P('hd'), (x*.165, -.505, .055)], [(.115, .130, .082), (.080, .066, .043), (.041, .038, .031), (.031, .034, .034)])
    for b, y in (('fc'+s, .372), ('hd'+s, -.498)): d.bone = b; q = J[b][1][0]; [d.block(frame((q+dx, y+.01, .034), 0, .10), (.036, .098, .066), INDIGO3, .012, taper=.78) for dx in (-.021, .021)]; d.bone = None
# 角：竹條主幹＋分叉，叉間糊紙帆，尾端各掛一顆小燈
for x in (-1, 1):
    sp = [V(p) for p in ((x*.040, .785, 2.13), (x*.10, .72, 2.27), (x*.22, .62, 2.43), (x*.345, .58, 2.62), (x*.395, .64, 2.82), (x*.365, .74, 2.98))]; cr = [.017, .016, .0145, .013, .010, .006]; d.tube(sp, cr, BRONZE, 6, weights='head', smooth=False)
    T = [(sp[1], V((x*.115, .92, 2.42)), .011), (sp[2], V((x*.30, .79, 2.62)), .010), (sp[3], V((x*.52, .60, 2.80)), .009), (sp[4], V((x*.49, .58, 3.00)), .007)]
    for a, b, r in T: m = a.lerp(b, .5)+V((0, .0, -.035)); d.tube([a, m, b], [r, r*.85, r*.45], BRONZE, 5, weights='head', smooth=False)
    d.bone = 'head'
    for q in ((sp[1], T[0][0].lerp(T[0][1], .62)+V((0, 0, -.02)), sp[2]), (sp[2], T[1][0].lerp(T[1][1], .70)+V((0, 0, -.02)), sp[3]), (sp[3], T[2][0].lerp(T[2][1], .75)+V((0, 0, -.02)), sp[4]), (sp[4], T[3][0].lerp(T[3][1], .75), sp[5])): mid = (q[0]+q[1]+q[2])/3+V((x*.012, 0, 0)); [d.poly([q[i], q[(i+1) % 3], mid], PAPER, 'paper') for i in range(3)]
    for p, r in ((T[0][1], .034), (T[2][1], .038)): lantern(d, p-V((0, 0, .085)), r, cord=.045, seg=8, k='flame')
    d.bone = None
# 鹿斑：剪紙鏤空（菱形、月牙），沿背脊兩側
import bpy as _b
def skinpt(y, a):    # 身體表面點
    for i in range(len(body)-1):
        (c0, a0, b0), (c1, a1, b1) = body[i], body[i+1]
        if c0[1] <= y <= c1[1]: t = (y-c0[1])/(c1[1]-c0[1]); return V((0, y, c0[2]+(c1[2]-c0[2])*t)), a0+(a1-a0)*t, b0+(b1-b0)*t, bw[i] if t < .5 else bw[i+1]
def spot(y, a, r, k=4):
    c, rx, rz, w = skinpt(y, a); f = lambda yy, aa: (lambda q: q[0]+V((q[1]*math.cos(aa)*.985, 0, q[2]*math.sin(aa)*.985)))(skinpt(yy, aa)); o = f(y, a); nn = V((math.cos(a)/rx, 0, math.sin(a)/rz)).normalized(); u = V((0, 1, 0)); v = nn.cross(u); P_ = [o+nn*.006+(u*math.cos(t)*1.35+v*math.sin(t))*r for t in (i*2*PI/k for i in range(k))]; d.bone = w; d.poly(P_, CUT, 'flame'); d.bone = None
for sg in (0, 1):
    for i, y in enumerate((-.62, -.47, -.32, -.17, -.02, .13, .28, .43)):
        for a, r in ((1.12, .026), (.66, .034 if i % 2 else .024), (.20, .020 if i % 2 else .030)):
            if a == .20 and i in (0, 7): continue
            a += (i % 2)*.12; spot(y, PI-a if sg else a, r, 4 if (i+int(a*9)) % 3 else 6)
# 尾、頸繩、銅鈴、肚裡的燈火
d.bone = 'tail'
for q in range(5): a = (q-2)*.42; tip = V((math.sin(a)*.16, -.90-.05*math.cos(a), 1.30-.16*math.cos(a))); b = V((0, -.79, 1.36)); m = b.lerp(tip, .55); s = V((math.cos(a), 0, math.sin(a)))*.036; d.poly([b, m-s, tip, m+s], PAPER, 'paper'); d.beam(b, tip, .008, .008, RIB, 0)
d.bone = None
rp = ring((0, .605, 1.555), .118, .158, 10, 2, z=(0, .5, .87)); d.tube(rp+[rp[0]], .013, INDIGO2, 6, cap=(0, 0), weights='neck1'); d.bone = 'bell'; d.loft([ring((0, .735, 1.40+z), r, r, 8) for z, r in ((-.045, .040), (-.030, .036), (.010, .028), (.030, .012))], BRONZE, smooth=False, edge=lambda i, j: .8 if i == 0 else 0); d.beam((0, .725, 1.425), (0, .735, 1.475), .010, .010, INDIGO2, 0); d.block(frame((0, .735, 1.345)), (.016, .016, .03), AMBER, .004); d.bone = None
d.loft([ring((0, -.02+y, 1.17+z), r, r, 8) for z, r, y in ((-.10, .02, 0), (-.06, .058, 0), (0, .070, 0), (.07, .046, .01), (.14, .016, 0), (.175, .003, -.01))], 'FFB347', 'flame', weights='body')
d.bone = 'body'; d.block(frame((0, -.02, 1.045)), (.07, .07, .05), BRONZE, .012); d.beam((0, -.02, .985), (0, -.02, 1.05), .02, .02, BRONZE, 0); d.bone = None
o = d.done(); bake(o, 'deer', 512, 24, near=.12, far=.6); a = armature('deer_rig', J); skin(o, a); out([a, o], 'deer')
