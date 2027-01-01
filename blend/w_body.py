"""戰士的身體與裝備。單位公尺，面朝 +Y；x>0 是右手邊，標 mirror 的零件左右共用同一塊貼圖"""
from sculpt import *
import w_head as H_
J = {'root': (None, (0, 0, 0)), 'hips': ('root', (0, 0, .86)), 'spine': ('hips', (0, 0, .98)), 'chest': ('spine', (0, -.01, 1.16)), 'neck': ('chest', (0, -.01, 1.46)), 'head': ('neck', (0, .0, 1.53)), 'lamp': ('hips', (.268, .035, .885)), 'cape1': ('chest', (0, -.17, 1.44)), 'cape2': ('cape1', (0, -.27, 1.14))}
for s_, x_ in (('L', -1), ('R', 1)): J |= {'arm'+s_: ('chest', (x_*.262, -.015, 1.375)), 'fore'+s_: ('arm'+s_, (x_*.405, -.03, 1.12)), 'hand'+s_: ('fore'+s_, (x_*.500, .055, .90)), 'leg'+s_: ('hips', (x_*.118, 0, .84)), 'shin'+s_: ('leg'+s_, (x_*.135, .012, .46)), 'foot'+s_: ('shin'+s_, (x_*.142, -.012, .10))}
RD = (.515, .085); J |= {'shield': ('foreL', (-.655, .055, .97)), 'hammer': ('handR', (RD[0], RD[1], .86))}
ARM, FORE, HAND = [np.array(J[k][1]) for k in ('armR', 'foreR', 'handR')]; SH = J['shield'][1]; HZ = 1.86
rg = random.Random(11); wj = lambda a: rg.uniform(-a, a)
X, Y, Z = (lambda P: P[:, 0]), (lambda P: P[:, 1]), (lambda P: P[:, 2])
def rim(ds, dr, r): return np.hypot(ds, dr)-r            # 沿甲片邊緣捲一圈圓滾邊
def shell(ds, dr, th, k=.004): return smax(np.abs(ds)-th, dr, k)
def hexa(a, b, R): a, b = np.abs(a), np.abs(b); return np.maximum(a*.866+b*.5, b)-R*.866
def slab2(d2, y, h, rd=.004): q0, q1 = d2+rd, np.abs(y)-h+rd; return np.hypot(np.maximum(q0, 0), np.maximum(q1, 0))+np.minimum(np.maximum(q0, q1), 0)-rd
def bw(P, a, b, z0, z1): t = ss(z0, z1, Z(P)); return [{a: float(1-x), b: float(x)} for x in t]
def alongw(P, seq, k=.05):
    """沿手臂分權重：seq=[(骨頭, 起點, 方向)]"""
    W_ = np.zeros((len(P), len(seq))); W_[:, 0] = 1
    for i, (_, c, d) in enumerate(seq[1:], 1): t = ss(-k, k, (P-A(*c))@(np.array(d)/np.linalg.norm(d)).astype(np.float32)); W_ *= (1-t)[:, None]; W_[:, i] = t
    return [{seq[i][0]: float(x) for i, x in enumerate(r) if x > .01} for r in W_]
# ── 胸甲：鼓胸、收腰、三層腹甲
def chest0(P): q = P.copy(); q[:, 0] = np.abs(q[:, 0]); d = ell(q, (0, -.005, 1.315), (.235, .165, .180)); d = smin(d, ell(q, (0, .0, 1.06), (.172, .138, .20)), .06); d = smin(d, ell(q, (.088, .078, 1.330), (.112, .092, .095)), .022); return smin(d, cap(q, (0, .150, 1.36), (0, .135, 1.15), .012), .018)
def chest(P): z = Z(P); fr = np.modf((z-.905)/.066)[0]; low = ss(1.172, 1.160, z+.55*np.abs(X(P))**1.6*.5); d = chest0(P)-low*(.012*(1-fr)-.004); d = smax(d, z-1.478, .006); return smax(d, .905-z, .004)
cz = lambda P: Z(P)-(1.178-.26*np.abs(X(P))**1.35)
def cgold(P):
    c0 = chest0(P); a = smax(c0-.0125, np.abs(cz(P))-.0145, .005); b = smax(c0-.0115, np.abs(np.hypot(X(P)*.92, (Z(P)-1.520)*1.02)-.150)-.0125, .005); b = smax(b, -Y(P), .004); y = Y(P)-.176; h = hexa(X(P), Z(P)-1.268, .060); h2 = hexa(X(P), Z(P)-1.268, .043); m = slab2(np.maximum(h, -h2), y, .020, .005); k = slab2((np.abs(X(P))+np.abs(Z(P)-1.268))*.707-.0155, y, .021, .005)
    r = [cap(P, (s*.045, .172, 1.268+.018*t), (s*.108, .150, 1.274+.058*t), .0085, .003) for s in (-1, 1) for t in (-1, 0, 1)]; o = np.minimum.reduce([a, b, m, k]+r)
    for s in (-1, 1): o = np.minimum(o, ln(P-A(s*.135, .112, 1.418))-.014)
    return o
cgem = lambda P: slab2(hexa(X(P), Z(P)-1.268, .046), Y(P)-.172, .016, .004)
# ── 腰帶、扣、小包
def wst(P, g=0): return ln(P*A(1, 1.24, 0)+A(0, .0, 0))-.182-g
belt = lambda P: np.minimum(slab2(wst(P, .016), Z(P)-.945, .036, .008), slab2(wst(P, .022), Z(P)-.975, .007, .005))
def buck(P): y = Y(P)-.172; h = hexa(X(P)*.86, Z(P)-.945, .066); return np.minimum.reduce([slab2(np.maximum(h, -hexa(X(P)*.86, Z(P)-.945, .046)), y, .017, .006), slab2((np.abs(X(P))+np.abs(Z(P)-.945))*.707-.021, y, .020, .006)]+[ln(P-A(s*x, y0, .945))-.011 for s in (-1, 1) for x, y0 in ((.118, .125), (.160, .080))])
pouch = lambda P: np.minimum.reduce([smin(box(P, (-.170, .105, .885), (.043, .034, .050), .018, rot(0, 0, .75)), box(P, (-.176, .112, .912), (.048, .038, .024), .012, rot(0, 0, .75)), .003), smin(box(P, (-.205, -.015, .885), (.032, .040, .046), .016), box(P, (-.212, -.015, .910), (.034, .044, .020), .010), .003)])
# ── 側裙甲：兩片疊
def tass(P):
    a = np.arctan2(X(P), Y(P)); r = np.hypot(X(P), Y(P)*1.12); o = []
    for z0, z1, R0, a1 in ((.805, .935, .205, .58), (.700, .835, .222, .52)): t = np.clip((.935-Z(P))/.24, 0, 1); ds = (r-R0-.030*t)*.95; dr = np.maximum(np.abs(a-1.42)*.21-a1*.21, np.maximum(z0+.06*np.abs(a-1.42)-Z(P), Z(P)-z1)); o.append((ds, dr))
    return o
tsteel = lambda P: np.minimum(*[shell(a, b, .007) for a, b in tass(P)]); tgold = lambda P: np.minimum(*[rim(a, b, .0105) for a, b in tass(P)])
# ── 手臂：鎖子袖、肘甲、喇叭臂甲、拳套
d1, d2 = (FORE-ARM)/np.linalg.norm(FORE-ARM), (HAND-FORE)/np.linalg.norm(HAND-FORE); at = lambda o, d, t: tuple(o+d*t)
def sleeve(P): return smin(smin(cap(P, at(ARM, d1, -.02), tuple(FORE), .104, .084), ell(P, at(ARM, d1, .14), (.100, .108, .125)), .03), cap(P, tuple(FORE), at(FORE, d2, .12), .084, .070), .02)
def fa(P): q = P-A(*FORE); t = q@A(*d2); return t, ln(q-t[:, None]*A(*d2))
def vrad(t): return .064+.046*ss(.17, .02, t)**1.2+.010*ss(.17, .215, t)
def vsteel(P): t, r = fa(P); s = P@np.cross(d2, (0, 1, 0)).astype(np.float32); return np.minimum(slab2((r-vrad(t))*.9, t-.115, .100, .007), slab2((r-vrad(t)-.007)*.9, t-.118, .034, .005))
def vgold(P): t, r = fa(P); return np.minimum.reduce([np.hypot((r-vrad(t)+.002)*.9, t-x)-.0125 for x in (.016, .213)]+[np.hypot((r-vrad(t)-.006)*.9, t-x)-.0065 for x in (.085, .151)])
EO = at(FORE, -d1*.0+np.array((.62, -.62, .0)), .040)
def elb(P): q = ell(P, EO, (.076, .076, .084)); dr = -((P-A(*FORE))@A(.70, -.71, .05))+.024; return q, dr
esteel = lambda P: shell(elb(P)[0], elb(P)[1], .008); egold = lambda P: np.minimum(rim(*elb(P), .0105), cap(P, tuple(np.array(EO)+np.array((.040, -.040, 0))), tuple(np.array(EO)+np.array((.085, -.085, .012))), .020, .003))
def rodp(a, r, z): a = math.radians(a); return (RD[0]+r*math.cos(a), RD[1]+r*math.sin(a), z)
FZ = (.930, .893, .856, .821)
def glove(P):
    d = box(P, (.552, .058, .878), (.030, .044, .066), .024, rot(0, 0, .25)); d = smin(d, cap(P, at(HAND, d2, -.05), (.540, .055, .905), .050, .044), .025)
    for i, z in enumerate(FZ): d = smin(d, chain(P, [rodp(8, .055, z+.004), rodp(62, .056, z+.001), rodp(120, .050, z-.003), rodp(178, .043, z-.005)], [.0225, .0225, .0215, .0185]), .005)
    return smin(d, chain(P, [(.532, .030, .925), rodp(-105, .052, .930), rodp(-165, .048, .945), rodp(-215, .046, .952)], [.026, .025, .023, .019]), .008)
def gplate(P): d = [box(P, (.585, .055, .885), (.011, .042, .052), .007, rot(0, .10, .25))]+[ell(P, rodp(40, .076, z+.003), (.017, .019, .0165)) for z in FZ]+[ell(P, rodp(96, .073, z-.001), (.015, .012, .0145)) for z in FZ]; return np.minimum.reduce(d)
# ── 巨肩甲：四疊、釘排、藍琺瑯嵌帶、護頸立領、六角燈徽、金鹿角冠
PO = (.345, -.010, 1.405); UP = np.array((.50, 0, .866)); PR = rot(0, .42, 0)
def pau(P):
    o = []
    for r, dn, cut in (((.214, .228, .186), 0, .004), ((.196, .212, .172), .058, .022), ((.177, .193, .157), .108, .040), ((.158, .173, .141), .154, .056)): c = np.array(PO)+np.array((.34, 0, -.94))*dn; q = P-A(*c); ds = ell(P, tuple(c), r, PR); h = q@A(*UP); dr = -(h-cut+.046*np.abs(Y(P)-PO[1])/.2); o.append((ds, np.maximum(dr, .100-X(P)) if dn == 0 else np.maximum(dr, .205-X(P))))
    return o
def pazi(P, n): q = (P-A(*PO))@PR.astype(np.float32); a = np.arctan2(q[:, 1], q[:, 0]); return (np.modf(a/(2*PI)*n+n)[0]-.5)*2*PI/n*np.hypot(q[:, 0], q[:, 1])          # 沿甲緣等分，釘子用
def guard(P): y = Y(P)-PO[1]; z = Z(P)-1.50; return (X(P)-(.186+.30*z-1.1*y*y+.9*np.maximum(z, 0)**2))*.95, np.maximum(np.abs(y)-.118, np.maximum(Z(P)-(1.628-2.4*y*y), 1.455-Z(P)))
def psteel(P): L = pau(P); return np.minimum.reduce([shell(a, b, .0085) for a, b in L]+[shell(L[0][0]-.010, np.maximum(L[0][1]+.150, .02-X(P)), .006), shell(*guard(P), .0085)])
def penam(P): d, r = pau(P)[0]; return shell(d-.0095, np.maximum(r+.064, -(r+.138)), .0055)
def crest(P):
    d = chain(P, *CREST[0], .012)
    for q, r in CREST[1:]: d = smin(d, chain(P, q, r, .008), .012)
    u = P[:, 0]*38+P[:, 1]*52; return d-.0016*np.sin(u)*ss(.004, .03, Z(P)-1.60)          # 淺縱溝
CREST = [(bez([(.375, -.030, 1.560), (.470, -.070, 1.640), (.545, -.170, 1.700), (.500, -.255, 1.860)], 12), [.036, .035, .034, .032, .030, .027, .024, .021, .017, .013, .008, .002]), (bez([(.455, -.085, 1.640), (.535, -.080, 1.665), (.585, -.090, 1.760)], 8), [.022, .021, .019, .017, .014, .011, .007, .002]), (bez([(.500, -.160, 1.715), (.565, -.190, 1.735), (.600, -.225, 1.815)], 8), [.019, .018, .017, .015, .012, .009, .006, .002]), (bez([(.345, .055, 1.565), (.385, .110, 1.610), (.360, .150, 1.690)], 8), [.026, .024, .021, .018, .015, .011, .007, .002])]
def pgold(P):
    L = pau(P); d, r = L[0]; st = np.sqrt((d-.016)**2+(r+.034)**2+pazi(P, 22)**2)-.0115; g = guard(P); cr = crest(P); rib = np.minimum.reduce([ln(P-A(*q[0]))-R_[0]*1.45 for q, R_ in CREST[::3]])
    return np.minimum.reduce([rim(d-.002, r, .0185), rim(d-.013, r+.060, .0085), rim(d-.013, r+.142, .0085), np.maximum(st, .16-X(P)), rim(*g, .0115)]+[rim(a, b, .0130) for a, b in L[1:]]+[pboss(P), cr, rib])
BN = np.array((.80, 0, .60)); BT = np.array((-.60, 0, .80)); BC = np.array(PO)+np.array((.172, 0, .110))
def bl(P): q = P-A(*BC); return Y(P)-PO[1], q@A(*BT), q@A(*BN)
def pboss(P):
    y, v, n = bl(P); h = hexa(y, v, .080); m = np.minimum(slab2(np.maximum(h, -hexa(y, v, .056)), n, .028, .008), slab2(np.maximum(hexa(y, v, .066), -hexa(y, v, .052)), n, .035, .005)); a = np.arctan2(v, y); rr = np.hypot(y, v); ray = np.abs(np.modf(a/(2*PI)*6+6.5)[0]-.5)*2*PI/6*rr
    return np.minimum.reduce([m, np.maximum(slab2(ray-.016*np.clip((.128-rr)/.050, 0, 1), n, .017, .004), np.maximum(.070-rr, rr-.126))])
pgem = lambda P: (lambda b: np.maximum(slab2(hexa(b[0], b[1], .059), b[2], .034, .004), (np.maximum(np.abs(b[0]), np.abs(b[1])*.9)+b[2]*1.25-.066)*.62))(bl(P))
# ── 腿：厚布褲、腿甲、膝甲、脛甲、鐵靴
LEG, SHN, FT = [np.array(J[k][1]) for k in ('legR', 'shinR', 'footR')]
def pants(P): d = smin(cap(P, (.108, -.005, .885), (.133, .008, .50), .112, .082), cap(P, (.133, .008, .50), (.140, -.012, .25), .082, .066), .02); return d-.004*np.sin(Z(P)*95+3*np.sin(X(P)*22))*ss(.86, .74, Z(P))
def cui(P): q = P-A(.121, .0, 0); t = np.clip((.86-Z(P))/.36, 0, 1); r = ln(q*A(1, 1, 0))-(.122-.030*t); a = np.arctan2(X(P)-.121, Y(P)); return r*.95, np.maximum(np.abs(a-.22)*.10-.105, np.maximum(.575+.05*np.abs(a-.22)-Z(P), Z(P)-.800))
def shn(P): z = Z(P); t = np.clip((.43-z)/.33, 0, 1); r = ln((P-A(.139, -.006, 0)+A(0, .010, 0)*0)*A(1, .94, 0))-(.095-.024*ss(0, .75, t)+.012*ss(.75, 1, t)+.012*np.exp(-((t-.28)/.22)**2)*ss(.02, -.05, Y(P))); a = np.arctan2(X(P)-.139, Y(P)+.006); return (r-.016*np.exp(-(a/.20)**2)-.006*(np.abs(np.modf(t/.31+.02)[0]-.5) > .43)*(np.abs(a) > .30))*.88, np.maximum(.105-z, z-(.418+.035*np.cos(a)))
def knee(P): return ell(P, (.137, .060, .478), (.079, .066, .086)), np.maximum(.052-Y(P), 0*X(P)-.2)
def boot(P):
    d = chain(P, [(.140, -.072, .066), (.142, -.010, .080), (.147, .085, .062), (.152, .178, .046)], [.060, .074, .070, .052], .02); d = smin(d, cap(P, (.142, -.015, .06), (.141, -.012, .15), .074, .070), .03); y = Y(P); fr = np.modf((y+.40)/.052)[0]; d = d-.008*fr*ss(-.01, .03, y)*ss(.205, .165, y); return smax(d, .020-Z(P), .006)
def sole(P): d = chain(P*A(1, 1, 0), [(.140, -.075, 0), (.147, .085, 0), (.152, .182, 0)], [.068, .078, .058]); return slab2(d, Z(P)-.013, .013, .004)
lsteel = lambda P: np.minimum.reduce([shell(*cui(P), .0075), shell(*shn(P), .008), shell(*knee(P), .009), boot(P)])
def lgold(P): t = P-A(.147, .055, .0); return np.minimum.reduce([rim(*cui(P), .0105), rim(*shn(P), .0115), rim(*knee(P), .0105), smax(np.abs(shn(P)[0]-.012)-.005, np.maximum(np.abs(np.abs(np.arctan2(X(P)-.139, Y(P)+.006))-.46)*.09-.005, shn(P)[1]+.03), .002), cap(P, (.137, .118, .492), (.137, .158, .515), .022, .003), smax(np.abs(boot(P)-.002)-.007, np.abs(Y(P)-.118)-.010, .003)])
# ── 毛領
FUR = Locks(.03)
for row, (R, z, L, k0) in enumerate(((.105, 1.520, .085, .80), (.140, 1.512, .100, 1.0), (.170, 1.492, .115, 1.1), (.190, 1.462, .120, 1.05))):
    n_ = (28, 33, 37, 27)[row]; sp = 3.05 if row < 3 else 2.30
    for i in range(n_):
        a = (i/(n_-1)*2-1)*sp+wj(.05); k = k0*rg.uniform(.8, 1.25); o = np.array((math.sin(a)*1.18, -math.cos(a), 0)); f_ = max(0, -o[1]*0+math.cos(a)); b = np.array((o[0]*R, -.022+o[1]*R*.92, z+.016*math.cos(a))); s = np.array((-o[1], o[0], 0))*wj(.03); ln_ = L*rg.uniform(.8, 1.2)*(1-.38*max(0, o[1]))
        FUR.add([b, b+o*ln_*.35+np.array((0, 0, .014)), b+o*ln_*.75+s*.5+np.array((0, 0, -.004-.012*row)), b+o*ln_*1.05+s+np.array((0, 0, -.045-.012*row))], [.008, .019*k, .016*k, .0012], o*.5+np.array((0, 0, 1)), 1.5)
def furb(P): return torus(P*A(.86, 1.05, 1), (0, -.026, 1.492), (0, 0, 1), .135, .034)
# ── 披風與前後戰裙：薄片
def cap_(P): t = np.clip((1.485-Z(P))/.985, 0, 1); x = X(P); w = .235+.165*t; y = -(.150+.205*t**.80)+(x/.42)**2*(.12-.03*t)-.026*t*np.cos(x*41+1.2*np.sin(Z(P)*5))-.012*t*np.cos(x*17+2); hem = .490+.018*np.cos(x*41)+.022*np.abs(np.sin(x*24+1)); return (Y(P)-y)*.80, np.maximum(np.abs(x)-w, np.maximum(hem-Z(P), Z(P)-1.475)), t
cape = lambda P: (lambda q: shell(q[0], q[1], .0065, .003))(cap_(P)); ctrim = lambda P: (lambda q: smax(np.abs(q[0])-.0095, np.maximum(q[1], -(q[1]+.034)), .003))(cap_(P))
def tab_(P, s): t = np.clip((.935-Z(P))/.55, 0, 1); x = X(P); w = .092+.034*t; y = s*(.158+.060*t+.010*t*np.cos(x*45)-(x/.13)**2*.018); hem = .395+.35*np.abs(x) if s > 0 else .415+.35*np.abs(x); return (Y(P)-y)*.92, np.maximum(np.abs(x)-w, np.maximum(hem-Z(P), Z(P)-.945))
tab = lambda P: np.minimum(*[shell(*tab_(P, s), .006, .003) for s in (1, -1)]); ttrim = lambda P: np.minimum(*[(lambda q: smax(np.abs(q[0])-.0088, np.maximum(q[1], -(q[1]+.021)), .003))(tab_(P, s)) for s in (1, -1)])
# ── 鳶盾
def shl(P): u, v = Y(P)-SH[1], Z(P)-SH[2]; x = X(P)-SH[0]+.075; bow = -(.100-1.05*u*u-.12*v*v); w = .325*np.sqrt(np.clip(1-np.clip(-v+.02, 0, 9)**2/.70**2, 1e-4, 1)); dr = np.maximum((np.abs(u)-w)*np.where(v < -.35, .72, .92), np.maximum(v-(.430+.075*np.cos(u*9.5)-.03*np.abs(u)*3), -(v+.672))); return (x-bow)*.86, dr, u, v
swood = lambda P: (lambda q: shell(q[0], q[1], .013))(shl(P))
def srim(P): d, r, u, v = shl(P); o = rim(d, r+.004, .0265); return np.minimum.reduce([o, smax(np.abs(d+.010)-.011, np.maximum(np.abs(v-.215)-.024, r), .004), smax(np.abs(d+.010)-.011, np.maximum(np.abs(v+.215)-.024, r), .004), box(P, (-.545, .055, .893), (.015, .088, .015), .007), box(P, (-.685, .140, .893), (.150, .013, .026), .006), box(P, (-.685, -.030, .893), (.150, .013, .026), .006)])
def sgold(P): d, r, u, v = shl(P); h = hexa(u, v, .135); n = -(d+.0); b = slab2(np.maximum(h, -hexa(u, v, .098)), n-.022, .024, .008); k = slab2((np.abs(u)+np.abs(v))*.707-.034, n-.026, .026, .007); rv = np.minimum.reduce([np.sqrt((np.abs(u)-x)**2+(np.abs(v)-.215)**2+(n-.020)**2)-.015 for x in (.10, .205)]+[np.sqrt((np.abs(u)-x)**2+(v-y)**2+(n-.026)**2)-.012 for x, y in ((.255, .385), (.318, .20), (.318, 0), (.300, -.235), (.215, -.47), (.0, -.655))]); return np.minimum.reduce([b, k, rv, rim(d+.012, r+.052, .0075)])
sgem = lambda P: (lambda q: slab2(hexa(q[2], q[3], .104), -q[0]-.018, .020, .005))(shl(P))
# ── 戰錘「提燈巨錘」：八角錘頭、鏤空燈芯、背面鹿喙、金鹿角護樑。x 是厚度、y 是錘擊方向
hx = lambda P: P-A(RD[0], RD[1], HZ)
def octo(q, R): x, z = np.abs(X(q)), np.abs(Z(q)); return np.maximum(np.maximum(x, z)-R, (x+z)*.7071-R*1.19)
haft = lambda P: cyl(P, (*RD, 1.03), (0, 0, 1), .0205, .77, .006)-.0012*np.sin(Z(P)*9+X(P)*200)
def hwrap(P): z = Z(P); r = np.hypot(X(P)-RD[0], Y(P)-RD[1]); a = np.arctan2(Y(P)-RD[1], X(P)-RD[0]); f = np.abs(np.modf(z/.026+a/(2*PI)+10)[0]-.5); return np.minimum(slab2(r-.0275+.007*f, z-.875, .150, .004), slab2(r-.0265+.007*f, z-.43, .085, .004))
def hhead(P):
    q = hx(P); y = Y(q); ay = np.abs(y); f = y-.190; R = .112+.022*ss(.020, .060, np.abs(f)); front = slab2(octo(q, R), f, .078, .012); front = np.minimum(front, slab2(octo(q, .104), y-.276, .012, .006))
    st = np.minimum.reduce([np.maximum((np.maximum(np.abs(X(q)-a), np.abs(Z(q)-b))+(y-.286)*1.0-.030)*.70, .276-y) for a in (-.046, .046) for b in (-.046, .046)])                # 錘面四顆方錐
    frame_ = np.maximum(slab2(octo(q, .108), y, .100, .008), -(hexa(y, Z(q), .070)))                                                                                                      # 燈室：左右開六角窗
    c = q*A(1.55, 1, 1); beak = chain(c, bez([(0, -.075, .012), (0, -.21, .030), (0, -.315, .000), (0, -.375, -.135)], 8), [.098, .092, .083, .070, .054, .037, .020, .003])*.66; gr = .006*ss(.45, .5, np.abs(np.modf(ay/.040)[0]-.5)); r = np.hypot(X(q), y); lang = np.maximum(box(q, (0, 0, -.235), (.030, .020, .125), .006), -(cyl(q, (0, 0, -.24), (0, 0, 1), .018, .2)))
    return np.minimum.reduce([front, st, frame_, beak+gr, lang])
def hgold(P):
    q = hx(P); y = Y(q); x = np.abs(X(q)); h = hexa(y, Z(q), .092); r = np.hypot(X(q), y); z = Z(P)
    o = [slab2(octo(q, .121), y-.104, .013, .006), slab2(octo(q, .117), y+.100, .015, .006), slab2(np.maximum(octo(q, .1405), -octo(q, .10)), y-.262, .009, .004), slab2(np.maximum(h, -hexa(y, Z(q), .066)), x-.108, .014, .005)]
    o += [slab2((np.abs(y-.190)+np.abs(Z(q)))*.707-.026, x-.113, .009, .004), np.maximum(slab2(np.abs(hexa(y-.190, Z(q), .052))-.004, x-.113, .007, .002), 0*x-1)]                                      # 錘身側面嵌金徽
    o += [chain(q, bez(b, 7), R_) for b, R_ in (([(0, .00, .110), (0, .08, .215), (0, .19, .200), (0, .285, .215)], [.026, .024, .021, .018, .014, .009, .002]), ([(0, .115, .185), (0, .150, .235), (0, .185, .275)], [.015, .014, .012, .010, .008, .005, .002]), ([(0, .00, .110), (0, -.08, .205), (0, -.17, .185), (0, -.255, .225)], [.026, .023, .020, .017, .013, .008, .002]), ([(0, -.105, .175), (0, -.135, .225), (0, -.155, .260)], [.013, .012, .010, .009, .007, .005, .002]))]      # 金鹿角順著錘頂往前後掃
    o += [slab2(octo(q, .050), Z(q)-.118, .016, .006), chain(q, [(0, 0, .13), (0, 0, .185)], [.026, .002]), chain(q, [(0, 0, -.115), (0, 0, -.150), (0, 0, -.190)], [.058, .044, .034]), slab2(r-.037, Z(q)+.365, .015, .006)]
    o += [slab2(r-.034, z-1.040, .014, .006), slab2(r-.034, z-.712, .014, .006), slab2(r-.032, z-.530, .010, .005), slab2(r-.032, z-.332, .011, .005), slab2(r-.030, z-.250, .034, .010), chain(P, [(*RD, .222), (*RD, .172)], [.029, .003])]
    return np.minimum.reduce(o)
hgem = lambda P: np.minimum.reduce([slab2((np.abs(Y(hx(P))-.190)+np.abs(Z(hx(P))))*.707-.016, np.abs(X(hx(P)))-.113, .014, .003), ln((P-A(RD[0]+.030, RD[1], .250))*A(1, 1, .8))-.014, ln((P-A(RD[0]-.030, RD[1], .250))*A(1, 1, .8))-.014])
# ── 上色
STEELR = ('10141F', '3F4C61', '8595AC', 'F4F9FF'); GOLDR = ('3A1A08', '9A5A18', 'DFA03A', 'FFF2B4'); BLUER = ('060D22', '123470', '2760AE', '7DB6F0'); LEATH = ('1A0E08', '4A2C18', '7C4E2E', 'C79663'); FURR = ('211812', '66564A', 'AFA08E', 'FBF4E4'); PANTR = ('10131E', '333B50', '58637E', '9FAEC8'); WOODR = ('1D0F08', '55331C', '87582F', 'CC995C')
def metal(r, k=1):
    def f(P, n, e1, e2, a, ids): b = noise(P, n, .55); c = noise(P, n, 2.2); z = n[:, 2]+.10*(b-.5); t = tone(n, e1*1.25, e2*1.35, a, b, .0, 1.7, P, 1.0)-.14+.26*np.exp(-((z-.40)/.15)**2)-.17*np.exp(-((z+.04)/.17)**2)+.10*np.exp(-((z+.45)/.15)**2)+(c-.5)*.05; t -= .07*ss(.60, .80, noise(P, n, .8))*k; return grade(t, r), np.ones(len(P))
    return f
def cloth(r, mk=None):
    def f(P, n, e1, e2, a, ids):
        b = noise(P, n, .5); t = tone(n, e1*.8, e2*1.3, a, b, .35, 1.5, P, 1.1)-.06+(noise(P, n, 3)-.5)*.045+.10*ss(.55, 1.45, Z(P))-.05; c = grade(t, r)
        if mk is not None: m = mk(P, n)[:, None]; c = c*(1-m)+grade(t+.10, GOLDR)*m
        return c, np.zeros(len(P))
    return f
def capemark(P, n): x, z = X(P), Z(P)-1.06; h = hexa(x, z, .118); d = np.minimum(np.abs(h+.010)-.0105, (np.abs(x)+np.abs(z))*.707-.034); d = np.minimum(d, np.maximum(np.abs(x)-.006, np.abs(np.abs(z)-.069)-.018)); return ss(.0025, -.0015, d)*(n[:, 1] < 0)
def mail(P, n, e1, e2, a, ids): q = (P-A(*FORE)); u = (q@A(*np.cross(d1, (0, 1, 0))))/.0135; w = Y(P)/.0135; s = (q@A(*d1))/.0105; an = np.arctan2(q@A(*np.cross(d1, (0, 1, 0))), Y(P)-ARM[1])*6.5; row = np.floor(s); fx, fy = np.modf(np.abs(an+.5*(row % 2))+50)[0]-.5, np.modf(s+50)[0]-.5; r = np.hypot(fx, fy); g = np.exp(-((r-.36)/.13)**2); t = tone(n, e1, e2, a, .5, k=1)-.22+g*.34-.10*(fy < -.1); return grade(t, STEELR), g*.6
def gem(P, n, e1, e2, a, ids): b = noise(P, n, 2.0); t = .52+n[:, 2]*.30+(b-.5)*.35+np.clip(e1, 0, .7)*.5; return grade(t, ('0A2A66', '1E6FD0', '58B8FF', 'E4FAFF')), np.zeros(len(P))
def leather(P, n, e1, e2, a, ids): b = noise(P, n, 1.2); return grade(tone(n, e1*1.2, e2*1.2, a, b, 0, 1.2, P)-.03, LEATH), np.zeros(len(P))
def wood(P, n, e1, e2, a, ids): st = np.sin((X(P)+Y(P))*420+4*np.sin(Z(P)*11)+Z(P)*8)*.5+.5; return grade(tone(n, e1, e2, a, noise(P, n, 2))-.02-.12*(st < .3), WOODR), np.zeros(len(P))
def shpaint(P, n, e1, e2, a, ids):
    d, r, u, v = shl(P); b = noise(P, n, .6); fr = np.modf((u+.65)/.108)[0]; gap = np.exp(-((fr-.5)*2/.13)**2*1.0)*0+ss(.045, .0, np.minimum(fr, 1-fr)); pl = np.modf(np.sin(np.floor((u+.65)/.108)*7.1)*9.7)[0]; g = np.sin(u*260+3*np.sin(v*9)+pl*9); t = tone(n, e1, e2, a, b, .5, 1.45, P, .6)+.02+pl*.05-.30*gap+.10*ss(.09, .05, np.minimum(fr, 1-fr))*(1-gap)-.03*(g < -.75); ct = grade(t, BLUER); wh = grade(t+.02, ('2A2A33', '8C8A86', 'CFC9BA', 'FFFBEF')); an = np.arctan2(u, v); ray = (np.abs(np.modf(np.abs(an)/(PI/3)+.5)[0]-.5) < .125) & (np.hypot(u, v) > .10) & (r < -.055); c = np.where(ray[:, None], wh, ct); ch = ss(.60, .72, noise(P, n, .8))*.55+ss(.25, .6, e1)*.35; c = c*(1-ch[:, None])+grade(t, WOODR)*ch[:, None]; bk = n[:, 0] > .2; c = np.where(bk[:, None], grade(t-.12, WOODR), c); return c, np.zeros(len(P))
def furpaint(P, n, e1, e2, a, ids): return H_.hairpaint(FUR, FURR, 7)(P, n, e1, e2, np.clip(a+.10, 0, 1), ids)
ENAMR = ('050B26', '10358A', '2C70D8', 'D2EEFF')
MAT = {'enamel': metal(ENAMR, .55), 'steel': metal(STEELR), 'gold': metal(GOLDR, .4), 'gem': gem, 'leather': leather, 'mail': mail, 'cloth': cloth(BLUER), 'cape': cloth(BLUER, capemark), 'trim': cloth(GOLDR), 'pants': cloth(PANTR), 'glove': leather, 'fur': furpaint, 'shield': shpaint, 'wood': wood, 'sole': lambda P, *a: (np.tile(A(*lin('1C1512')), (len(P), 1)), np.zeros(len(P)))}
# ── 權重
def wtorso(P): a, b = ss(.93, 1.03, Z(P)), ss(1.08, 1.20, Z(P)); return [{'hips': float(1-x), 'spine': float(x*(1-y)), 'chest': float(x*y)} for x, y in zip(a, b)]
def warm(P): return alongw(P, [('chest', ARM, d1), ('armR', ARM-d1*.02, d1), ('foreR', FORE, d1+d2)], .045)
def wleg(P): z = Z(P); a, b, c = ss(.90, .80, z), ss(.52, .42, z), ss(.135, .085, z); return [{'hips': float(1-x), 'legR': float(x*(1-y)), 'shinR': float(x*y*(1-w)), 'footR': float(x*y*w)} for x, y, w in zip(a, b, c)]
def wcape(P): q = np.clip((1.44-Z(P))/.92, 0, 1); f = np.minimum(1, q*1.8); g = np.clip((q-.33)/.60, 0, 1); return [{'chest': float(1-x), 'cape1': float(x*(1-y)), 'cape2': float(x*y)} for x, y in zip(f, g)]
def wtab(P): q = np.clip((.935-Z(P))/.5, 0, 1)*.66; sd = np.clip(.5+X(P)/.16, 0, 1); return [{'hips': float(1-f), 'legR': float(f*s), 'legL': float(f*(1-s))} for f, s in zip(q, sd)]
R1 = H_.rigid
PARTS = [
    Part('cuirass', [('steel', chest), ('gold', cgold), ('gem', cgem)], (-.27, -.20, .89), (.27, .21, 1.50), .0042, 2300, wtorso, dens=1.15),
    Part('belt', [('leather', lambda P: np.minimum(belt(P), pouch(P))), ('gold', buck)], (-.27, -.19, .82), (.22, .21, .995), .0036, 1200, R1('hips'), dens=1.1),
    Part('tasset', [('steel', tsteel), ('gold', tgold)], (.10, -.18, .67), (.29, .19, .955), .0042, 700, lambda P: [{'hips': 1-x, 'legR': x} for x in (ss(.90, .74, Z(P))*.55).astype(float)], mirror=True),
    Part('arm', [('mail', sleeve), ('steel', lambda P: np.minimum(vsteel(P), esteel(P))), ('gold', lambda P: np.minimum(vgold(P), egold(P)))], (.17, -.19, .86), (.60, .19, 1.49), .0042, 1900, warm, mirror=True),
    Part('hand', [('glove', glove), ('steel', gplate)], (.42, -.05, .775), (.62, .19, .985), .0030, 1500, R1('handR'), mirror=True, dens=1.15),
    Part('pauldron', [('steel', psteel), ('gold', pgold), ('gem', pgem), ('enamel', penam)], (.075, -.30, 1.13), (.63, .26, 1.89), .0045, 3900, lambda P: [{'chest': .35, 'armR': .65}]*len(P), mirror=True, dens=1.30),
    Part('leg', [('pants', pants), ('steel', lsteel), ('gold', lgold), ('sole', sole)], (.0, -.16, -.004), (.27, .25, .99), .0045, 2700, wleg, mirror=True),
    Part('fur', [('fur', lambda P: smin(FUR(P), furb(P), .003))], (-.38, -.33, 1.37), (.38, .22, 1.585), .0042, 2600, R1('chest')),
    Part('cape', [('cape', cape), ('trim', ctrim)], (-.43, -.44, .47), (.43, .06, 1.49), .0050, 1900, wcape, dens=.95),
    Part('tabard', [('cloth', tab), ('trim', ttrim)], (-.15, -.25, .38), (.15, .25, .955), .0045, 700, wtab),
    Part('shield', [('shield', swood), ('steel', srim), ('gold', sgold), ('gem', sgem)], (SH[0]-.24, SH[1]-.37, SH[2]-.74), (SH[0]+.15, SH[1]+.37, SH[2]+.55), .0058, 2100, R1('shield'), dens=.95),
    Part('hammer', [('wood', haft), ('leather', hwrap), ('steel', hhead), ('gold', hgold), ('gem', hgem)], (RD[0]-.16, RD[1]-.40, .15), (RD[0]+.16, RD[1]+.32, 2.15), .0045, 3600, R1('hammer'), dens=1.25)]
def extra():
    """腰燈：沿用會發光的材質"""
    g = Mesh('lampion'); g.bone = 'lamp'; x, y, z = J['lamp'][1]; g.beam((x, y, z), (x+.012, y, z-.06), .012, .012, GOLD, 0); T = V((x+.014, y, z-.125)); r6 = lambda dz, r: ring((T.x, T.y, T.z+dz), r, r, 8); g.loft([r6(d, r) for d, r in ((-.050, .034), (-.02, .044), (.02, .044), (.050, .034))], 'FFFFFF', 'lampglow', (0, 0)); g.loft([r6(d, r) for d, r in ((.046, .052), (.058, .054), (.074, .034), (.086, .012))], GOLD, smooth=False, edge=lambda i, j: .5 if i == 0 else 0); g.loft([r6(d, r) for d, r in ((-.082, .010), (-.070, .040), (-.056, .050), (-.046, .048))], GOLD, smooth=False)
    for i in range(8): a = i*PI/4; g.tube([(T.x+q*math.cos(a), T.y+q*math.sin(a), T.z+d) for d, q in ((-.05, .038), (-.02, .048), (.02, .048), (.05, .038))], .0045, GOLD2, 4)
    g.bone = 'hammer'; hc = V((RD[0], RD[1], HZ)); hr = lambda dx, r: [V((hc.x+dx, hc.y+r*math.sin(PI/3*i+PI/6)*1.0, hc.z+r*math.cos(PI/3*i+PI/6))) for i in range(6)]; g.loft([hr(d, r) for d, r in ((-.112, .022), (-.092, .060), (.092, .060), (.112, .022))], 'FFFFFF', 'lampglow', smooth=False); [g.beam(hc+V((sx*.106, sg*.052, -.046*sg*t)), hc+V((sx*.106, -sg*.052*0, .062*t)), .011, .011, GOLD, 0) for sx in (-1, 1) for sg, t in ((1, 1), (-1, 1))]
    g.bone = None; return [g.done(sharp=50)]
