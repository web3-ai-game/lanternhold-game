"""戰士的頭：濃眉、深眼窩、寬顎、短鬚、往後梳的頭髮。單位公分，原點在兩眼中間高度，放大 1.25 倍放到身上"""
from sculpt import *
SC = .0125; HO = A(0, .020, 1.660); rs = random.Random(7)
cm = lambda P: (P-HO)/SC
W = lambda p: tuple(np.array(p)*SC+HO)
def sx(P): Q = P.copy(); Q[:, 0] = np.abs(Q[:, 0]); return Q
EYE = (3.15, 7.25, -.05); ER = 1.42
def lens(Q, g=0): x, z = Q[:, 0]-3.2, Q[:, 2]+.10-(Q[:, 0]-3.2)*.13; return np.maximum(np.hypot(x, z+2.30)-2.78, np.hypot(x, z-2.05)-2.66)-g      # 杏仁形眼裂，外眼角微揚
def skull(Q):
    d = ell(Q, (0, -1.6, 3.4), (7.5, 9.4, 8.2)); d = smin(d, ell(Q, (0, 2.2, -3.0), (6.5, 6.2, 7.4)), 2.2); d = smin(d, chain(Q, [(6.2, .2, -3.0), (5.7, 1.2, -7.4), (2.3, 6.6, -10.2), (0, 7.4, -10.5)], [1.4, 1.75, 1.75, 1.7], .6), 1.6)
    d = smin(d, ell(Q, (0, 7.9, -10.5), (2.5, 1.75, 1.7)), .9); d = smin(d, ell(Q, (0, 7.2, -6.0), (3.1, 2.7, 3.0)), 1.6); d = smin(d, chain(Q, [(0, 8.6, 1.25), (2.0, 8.95, 1.25), (4.3, 7.75, 1.75), (5.9, 5.2, 1.2)], [1.0, 1.2, 1.0, .6], .3), 1.3)
    d = smax(d, -ell(Q, (3.25, 9.5, -.35), (1.9, 1.75, 1.15)), .9); d = smin(d, ell(Q, (0, 7.7, -1.6), (1.9, 2.0, 3.2)), .9); d = smin(d, chain(Q, [(3.2, 7.2, -3.0), (5.0, 5.9, -2.7), (6.5, 3.0, -1.9)], [.9, 1.2, .8], .4), 1.8); return smax(d, -ell(Q, (5.3, 6.6, -6.3), (1.4, 1.7, 2.1)), 1.6)                # 顴骨下微凹
def face(P):
    Q = sx(P); d = skull(Q); d = smin(d, chain(Q, [(0, 8.4, 1.5), (0, 9.7, -1.0), (0, 10.9, -3.0)], [.78, .80, .98], .3), .7); d = smin(d, ell(Q, (0, 11.0, -3.35), (1.18, 1.15, 1.0)), .4); d = smin(d, ell(Q, (1.28, 9.9, -3.75), (.80, 1.15, .78)), .35); d = smax(d, -ell(Q, (.62, 10.5, -4.55), (.40, .62, .42)), .22)
    d = smax(d, -chain(Q, [(1.95, 9.6, -3.5), (2.7, 9.1, -5.0), (3.3, 8.3, -6.8)], [.25, .32, .15]), .75); d = smin(d, chain(Q, [(0, 9.75, -5.95), (1.1, 9.7, -5.98), (2.35, 8.75, -6.45)], [.50, .50, .18]), .35); d = smin(d, chain(Q, [(0, 9.65, -7.15), (1.0, 9.5, -7.1), (2.1, 8.75, -6.65)], [.62, .55, .18]), .35); d = smax(d, -chain(Q, [(0, 10.3, -6.50), (1.2, 10.15, -6.45), (2.6, 8.95, -6.62)], [.17, .15, .12]), .18); d = smax(d, -cap(Q, (0, 10.0, -8.7), (1.2, 9.4, -8.6), .5, .3), .7); d = smax(d, -cap(Q, (0, 9.9, -10.6), (0, 9.6, -11.6), .16), .5)
    lid = ell(Q, EYE, (1.98, ER+.26, 1.62)); d = smin(d, lid, .45); d = smin(d, chain(Q, [(1.5, 8.4, .5), (3.2, 8.9, 1.05), (5.0, 7.6, .55)], [.18, .30, .22]), .35); cut = np.maximum(lens(Q), -(Q[:, 1]-6.6)); d = smax(d, -cut, .10)
    R = rot(0, -.12, -.35); ear = ell(Q, (7.5, -1.3, -.9), (.62, 1.75, 3.0), R); ear = smax(ear, -ell(Q, (8.35, -1.0, -.6), (.75, 1.05, 2.0), R), .3); ear = smin(ear, ell(Q, (7.4, -.2, -1.2), (.45, .5, .7)), .25); d = smin(d, ear, .5)
    nk = cap(Q, (0, -2.6, -5), (0, -4.4, -17), 6.3, 7.0); nk = smin(nk, cap(Q, (4.9, -3.2, -5.5), (1.6, 2.0, -16.5), 1.3, 1.1), .9); return smin(d, nk, 1.0)
def eyes(P): Q = sx(P); return ln(Q-A(*EYE))-ER
fs = lambda P: face(cm(P))*SC*.92; es = lambda P: eyes(cm(P))*SC
def onface(phi, z, off=0):
    """從頭的中軸往外找皮膚表面"""
    r = np.arange(15, 2, -.05); d = np.array((math.sin(phi), math.cos(phi))); p = np.stack([r*d[0], r*d[1], np.full(len(r), z)], 1).astype(np.float32); i = int(np.argmax(face(p) < 0)); return np.array((*(d*(r[i]+off)), z))
# 頭髮：從額前往後腦梳，一束壓一束
HC, HR = np.array((0, -1.6, 3.4)), np.array((7.5, 9.4, 8.2)); H = Locks(.03); B = Locks(.03); wj = lambda a: rs.uniform(-a, a)
def crown(u, v, off): u, v = math.radians(u), math.radians(v); return HC+HR*np.array((math.sin(u), math.cos(u)*math.cos(v), math.cos(u)*math.sin(v)))*(1+off/8)
def lock(S_, p, r, nr, wide=1.7): S_.add([W(q) for q in p], np.array(r)*SC, nr, wide)
for row, (v0, L, o0, o1, r0) in enumerate(((128, 78, .3, .7, .80), (104, 84, .4, 1.0, .82), (80, 88, .5, 1.3, .80), (55, 92, .6, 1.7, .78), (31, 96, .5, 2.1, .72))):
    for i in range(13):
        u = (i-6)*10.5+(row % 2)*5+wj(3); v = v0+abs(u)*.20+wj(6); k = rs.uniform(.8, 1.25); tw = wj(7); q = [crown(u*(1+.06*t)+tw*t*t, v+L*t, -.5+o0+(o1-o0)*math.sin(min(t*1.9, 1.57))+.5*math.sin(t*3.1)+(.35 if t == 1 else 0)) for t in (0, .14, .32, .52, .74, 1)]; lock(H, q, [.12, r0*k*.75, r0*k, r0*k*.95, r0*k*.6, .05], crown(u, v+L*.5, 1)-HC, 1.9)
for sg in (-1, 1):
    for i, (z, x) in enumerate(((7.4, 5.7), (6.4, 6.4), (5.4, 6.8), (4.4, 7.1), (3.5, 7.25), (2.6, 7.3))):      # 兩側往後梳過耳上
        k = rs.uniform(.85, 1.15); dz = wj(.3); q = [(sg*x*.93, 5.0-.42*i, z-.6), (sg*(x+.55), 2.8, z+.2), (sg*(x+.95), -1.2, z+.5+dz), (sg*(x+.75), -5.0, z-.7-.35*i), (sg*(x-.6), -8.6, z-3.2-.65*i), (sg*(x-2.2), -10.6, z-6.2-.7*i)]; lock(H, q, [.08, .60*k, .82*k, .80*k, .55*k, .05], (sg, -.1, .15), 1.9)
for z, l, n_ in ((2.2, 8.0, 15), (-1.0, 9.0, 14), (-4.0, 7.5, 13)):         # 後頸：長短不一垂到領口
    for i in range(n_): a = (i/(n_-1)*2-1)*1.42+wj(.05); x, y = 6.9*math.sin(a), -1.7-8.8*math.cos(a); L = l*rs.uniform(.78, 1.12); sw = wj(.9); k = rs.uniform(.8, 1.2); fl = .5+.6*rs.random(); q = [(x*(1+.05*t)+sw*t*t, y*(1+.04*t)-fl*t**3, z+wj(.1)-L*t) for t in (0, .2, .45, .72, 1)]; lock(H, q, [.15, .85*k, .95*k, .62*k, .05], (math.sin(a), -math.cos(a), 0), 1.7)
# 鬍子：鬢角、下巴、八字鬍
zt = lambda a: -7.9-.1*0+min(1, abs(a)/.55)*1.3+max(0, abs(a)-.7)*4.0
for row in range(5):
    n_ = (19, 18, 17, 14, 11)[row]
    for i in range(n_):
        w_ = (1.50, 1.50, 1.42, 1.15, .85)[row]; a = (i/(n_-1)*2-1)*w_+wj(.05); top = zt(a); z = top+(-11.3-top)*(row/4.4); c = 1-min(1, abs(a)/1.25); p = onface(a, z, -.35); o = np.array((math.sin(a), math.cos(a), 0)); k = rs.uniform(.8, 1.2); L = (3.4+2.0*c+(.8*c if row > 2 else 0))*rs.uniform(.82, 1.12); dn = np.array((-math.sin(a)*(.42+wj(.08)), .06+.05*c, -1)); sw = wj(.35)
        sd = np.array((math.cos(a), -math.sin(a), 0)); q = [p, p+o*.62+dn*L*.22, p+o*.72+dn*L*.48+sd*sw*.4, p+o*.45+dn*L*.75+sd*sw, p+o*(.0+.5*c)+dn*L+sd*sw*.6]; lock(B, q, [.10, .52*k, .56*k, .36*k, .04], o+np.array((0, 0, .15)), 1.75)
for sg in (-1, 1):
    for i, (x0, z0, x1, z1) in enumerate(((.15, -5.2, 2.0, -6.5), (.30, -4.95, 3.0, -7.6), (.7, -4.8, 3.8, -8.9), (1.3, -4.75, 4.3, -9.9))): p0, p1 = np.array((sg*x0, 10.15-.3*i, z0)), np.array((sg*x1, 9.1-.75*i, z1)); m = (p0+p1)/2+np.array((sg*.15, .75, .50)); q = bez([p0, m, p1], 5); lock(B, q, [.12, .46, .50, .36, .05], (sg*.3, 1, .25), 1.6)
    for i in range(7): t = i/6; p = np.array((sg*(.95+4.1*t), 10.0-.15*t-2.3*t*t, .72+1.55*t-.95*t*t)); lock(B, [p+np.array((-sg*.3, -.25, -.25)), p+np.array((sg*.55, .20, .30-.35*t)), p+np.array((sg*1.5, .05-.45*t, .55-.80*t)), p+np.array((sg*2.3, -.45-.7*t, .55-1.35*t))], [.10, .42-.08*t, .34-.10*t, .04], (sg*.2, 1, .1), 1.45)
def scalp(P):
    Q = cm(P); q = sx(Q); d = ell(q, tuple(HC), tuple(HR+.75)); hl = np.maximum(-(Q[:, 2]-7.2+.45*np.maximum(q[:, 0]-3, 0)+np.maximum(0, 3.5-Q[:, 1])*1.7), Q[:, 1]-7.6); lo = -(Q[:, 2]+6.5-np.clip(Q[:, 1]+3, 0, 9)*1.55); return smax(smax(d, hl, .6), lo, .5)*SC*.9
def bmass(P):
    Q = cm(P); q = sx(Q); a = np.arctan2(q[:, 0], np.maximum(Q[:, 1], .01)); top = -7.75+np.minimum(1, a/.55)*1.0+np.maximum(0, a-.7)*4.2; d = skull(q)-.50; d = smax(d, Q[:, 2]-top, .5); d = smax(d, -(Q[:, 1]+.4), .4); d = smax(d, -(Q[:, 2]+12.6), .4); return smax(d, -ell(q, (0, 9.6, -6.6), (2.75, 2.2, 1.15)), .3)*SC*.9
HAIR = ('140A07', '40210F', '74431F', 'C48B4C'); SKIN = ('4A2117', 'A3613F', 'CE9169', 'F6CFA6')
def paint_skin(P, n, e1, e2, a, ids):
    Q = cm(P); q = sx(Q); g = lambda c, r: np.exp(-(((q-A(*c))/A(*r))**2).sum(1)); br = noise(P, n, 2.6); t = tone(n, e1*.55, e2*.8, a, br*.55+.225, k=.70)-.03; t += .09*g((0, 11, -3), (1.3, 1.5, 2.2))+.05*g((4.9, 7, -2.0), (1.8, 2, 1.2))-.12*g((5.4, 6.0, -5.6), (1.6, 2.4, 1.8))+.05*g((0, 8, 5), (4, 4, 2)); t -= .20*g((3.2, 8.2, -.1), (2.4, 1.8, 1.5))+.10*g((0, 9.5, -8.7), (2, 2, .6)); c = grade(t, SKIN)
    def tn(c, w, h, k): return c*(1-(w*k)[:, None])+c*A(*lin(h))/.42*(w*k)[:, None]
    c = tn(c, np.clip(g((1.2, 11, -3.4), (1.5, 2.2, 1.5))+g((4.4, 7.4, -3.6), (2.6, 2.8, 2.0))*.42+g((7.8, -1, -1), (1.6, 3, 3.6)), 0, 1), 'D8765A', .50); c = tn(c, g((0, 9, 5.5), (6, 6, 3)), 'E8C08A', .35); c = tn(c, ss(-4.5, -8, Q[:, 2])*(1-ss(-12, -15, Q[:, 2])), '8A8C90', .35); c = tn(c, g((3.2, 8, -.6), (2.2, 2, 1.3)), '9A5A6A', .45)
    lp = np.minimum(chain(q, [(0, 10.15, -5.98), (1.1, 10.0, -6.0), (2.25, 8.95, -6.45)], [.42, .40, .12]), chain(q, [(0, 10.1, -7.08), (1.0, 9.95, -7.05), (2.0, 9.0, -6.68)], [.50, .44, .12])); c = tn(c, ss(.25, -.12, lp), 'B0604C', .60); sl = ss(.16, .02, np.abs(chain(q, [(0, 10.4, -6.50), (1.2, 10.2, -6.45), (2.6, 9.0, -6.62)], [0, 0, 0]))-.02); c *= (1-.72*sl)[:, None]
    L = lens(q); near = q[:, 1] > 6.5; up = Q[:, 2]-.02-(q[:, 0]-3.2)*.10 > -.05; c = np.where((near & up)[:, None], c*(1-.88*ss(.24, .08, L))[:, None], c); c = np.where((near & ~up)[:, None], c*(1-.45*ss(.14, .03, L))[:, None], c); cr = np.exp(-((L-.62)/.10)**2)*(near & up); c *= (1-.38*cr)[:, None]
    wr = np.minimum.reduce([chain(q, [(0, 9.4, z), (2.4, 8.9, z+.35), (4.6, 7.2, z-.1)], [0, 0, 0]) for z in (3.6, 5.0)]+[chain(q, [(.55, 9.9, .5), (.70, 9.7, 2.3)], [0, 0]), chain(q, [(1.7, 8.8, -1.75), (3.0, 8.3, -2.1), (4.5, 7.2, -1.6)], [0, 0, 0]), chain(q, [(5.2, 6.9, -.2), (6.3, 5.4, .2)], [0, 0]), chain(q, [(5.2, 6.9, -.6), (6.2, 5.4, -.9)], [0, 0])]); c *= (1-.26*np.exp(-(wr/.16)**2)+.07*np.exp(-((wr-.38)/.18)**2))[:, None]        # 抬頭紋、眉間紋、眼袋、魚尾紋
    s = np.abs((Q[:, 0]+3.9)*.94+(Q[:, 2]-1.0)*.33); on = (Q[:, 1] > 4)*ss(3.9, 3.2, Q[:, 2])*ss(-4.3, -3.3, Q[:, 2])*(1-ss(1.6, 1.0, np.abs(Q[:, 2]-.1))); c = c*(1+(on*(np.exp(-(s/.13)**2)*.42-np.exp(-((s-.30)/.13)**2)*.28))[:, None]); return c, np.zeros(len(P))
def paint_eye(P, n, e1, e2, a, ids):
    Q = cm(P); q = sx(Q); x, z = q[:, 0]-3.08, Q[:, 2]+.02; r = np.hypot(x, z)*.90; c = np.tile(A(*lin('C9C0B4')), (len(P), 1)); c *= (.38+.62*ss(.75, -.2, z)*ss(1.9, .8, np.abs(x+.0)))[:, None]; ir = ss(.70, .64, r)[:, None]; t = np.clip(.52-z*.62+.10*np.sin(np.arctan2(z, x)*17), 0, 1); ic = grade(t, ('06182C', '155088', '3E9AD8', 'A8E4FF')); ic *= (1-.75*ss(.46, .68, r))[:, None]; c = c*(1-ir)+ic*ir; c *= (1-.97*ss(.31, .25, r))[:, None]; hl = ss(.17, .11, np.hypot(Q[:, 0]-np.where(Q[:, 0] > 0, 3.08, -3.08)+.24, z-.27))[:, None]; c = c*(1-hl)+hl*A(1, 1, 1); return c, np.zeros(len(P))
def hairpaint(S_, ramp=HAIR, fr=9):
    def f(P, n, e1, e2, a, ids):
        D, I, U, T = [np.concatenate(z) for z in zip(*[S_(P[i:i+30000], True) for i in range(0, len(P), 30000)])]; h = lambda k: np.abs(np.modf(np.sin(I*12.9898+k)*43758.5453)[0]); v = h(1.7); w = U+.10*np.sin(T*7+v*9); st = .55*np.sin(w*fr+v*6)+.35*np.sin(w*fr*2.1+h(3)*9)+.30*np.sin(w*fr*4.3+h(5)*9); dk = np.clip(-st-.35, 0, 1); lt = np.clip(st-.25, 0, 1); up = np.clip(.40+n[:, 2]*.55+n[:, 1]*.30, 0, 1)
        t = .37+n[:, 2]*.14+n[:, 1]*.06+(v-.5)*.07+(a-.70)*.55-dk*.17+lt*(.07+.24*up*np.exp(-((T-.42)/.26)**2))+.13*up*np.exp(-((T-.40)/.20)**2)-np.abs(U)**4*.16-.13*ss(.14, 0, T)+.05*ss(.75, 1, T)-np.clip(-e1, 0, .9)*.30-np.clip(-e2, 0, 1)*.10-(I == 0)*.16; return grade(t, ramp), np.zeros(len(P))
    return f
def whead(P): t = ss(1.44, 1.52, P[:, 2]); u = ss(1.40, 1.46, P[:, 2]); return [{'head': float(a), 'neck': float((1-a)*b), 'chest': float((1-a)*(1-b))} for a, b in zip(t, u)]
rigid = lambda b: (lambda P: [{b: 1.0}]*len(P))
bl, bh = W((-9.6, -13, -14)), W((9.6, 12.8, 13))
PARTS = [Part('face', [('skin', fs), ('eye', es)], bl, bh, .0021, 4600, whead, dens=3.3, uv=(W((0, -11, -14)), W((0, -4, 11.8)))), Part('hair', [('hair', lambda P: smin(H(P), scalp(P), .0015))], W((-10, -15, -11)), W((10, 9.5, 15)), .0025, 3600, rigid('head'), dens=1.7), Part('beard', [('beard', lambda P: smin(B(P), bmass(P), .0015))], W((-9.5, -1.5, -17)), W((9.5, 13, 4.5)), .0022, 3000, rigid('head'), dens=2.2)]
MAT = {'skin': paint_skin, 'eye': paint_eye, 'hair': hairpaint(H), 'beard': hairpaint(B, ('180B07', '4C2611', '824A20', 'CF9450'), 8)}
