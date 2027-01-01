"""M4.5 屋裡與地下：一樓、B1–B6 六間房、每層一段升降井、平台、鏈條、齒輪、柵門、施工架。
分兩份檔：under1（一樓到 B3 與電梯零件）、under2（B4–B6），走近才下載，還沒挖到就不用載。參數 1 或 2 選哪一份"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from homelib import *
PART = '2' if '2' in sys.argv[sys.argv.index('--')+1:] else '1'; NAME = 'under'+PART; rand(77+int(PART)); reset(); m = arch.m = Mesh(NAME)
def box4(k): f = FL[k]; return -f['w']/2, f['w']/2, BACK-f['d'], BACK, f['h']      # 房間的 u0 u1 v0 v1 與挑高
def walls(T, k, fn, back=True):
    """四面牆各叫一次 fn(牆的座標系, 長度, 編號)；座標系 X 沿牆、-Y 朝房間。0 門那面（v 大）1 左 2 對面 3 右"""
    u0, u1, v0, v1, h = box4(k); w, d = u1-u0, v1-v0; c = (v0+v1)/2
    if back: fn(at(T, 0, v1, 0, 0), w, 0)
    fn(at(T, u0, c, 0, PI/2), d, 1); fn(at(T, 0, v0, 0, PI), w, 2); fn(at(T, u1, c, 0, -PI/2), d, 3)
DOORH = (-1.4, 1.4, 0, 2.7)
def doorway(T, h=2.7, cols=STN):
    """通往升降井的門洞：石框加木楣。T 在門那面牆的中央"""
    [[box(m, T, (s*1.56, .02, h*(q+.5)/5), (.32-.05*(q % 2), .34, h/5-.02), cols[q % 5], .045, jit=.01) for q in range(5)] for s in (-1, 1)]; box(m, T, (0, -.02, h+.17), (3.7, .40, .34), WOOD[0], .05); [box(m, T, (s*1.5, -.06, h+.17), (.12, .46, .40), IRON2, .02, k='metal') for s in (-1, 1)]; box(m, T, (0, -.24, h+.17), (.34, .06, .34), GOLD, .03, ry=PI/4)
# ── 一樓 ──
def room0(T, l):
    u0, u1, v0, v1, h = box4(0); random.seed(3); n = 20
    for i in range(n):      # 木地板：長條、錯縫
        x0 = u0+(u1-u0)*i/n; y = v0; first = True
        while y < v1-.02: L = min(rnd(.7, 2.4) if first else rnd(1.6, 3.2), v1-y); first = False; L = v1-y if v1-y-L < .8 else L; G = T @ M(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, -.03), (0, 0, 0, 1))); tile(m, G, x0, x0+(u1-u0)/n, y, y+L, random.choice(PLANK), .03, .02, .006, .6, j=.12); y += L
    flat(m, T, u0, u1, v0-.02, v1, -.035, '2A1C12'); WZ = (1.02, 2.38); V_ = lambda u: h+1.9*(1-abs(u)/5)
    H = {0: [DOORH], 1: [(-4+1.5-.6-0+0, 0, 0, 0)], 2: [], 3: []}
    def side(Q, w, i):
        hs = {0: [DOORH], 2: [(-1.15, 1.15, 0, 2.62), (2.6, 3.8, *WZ), (-3.8, -2.6, *WZ)], 1: [(-3.1, -1.9, *WZ), (1.9, 3.1, *WZ)], 3: [(-2.0, -.8, *WZ), (1.4, 2.6, *WZ)]}[i]; ks = [q for q in hs if q[2] < .5]
        xs = sorted({-w/2, w/2, *[q for a in hs for q in a[:2]]})
        for a, b in zip(xs, xs[1:]):      # 灰泥
            z = 0
            for q in sorted([q for q in hs if q[0] <= a+.01 and q[1] >= b-.01], key=lambda q: q[2])+[(0, 0, h+.02, 0)]:
                if q[2] > z+.02: m.poly([Q @ V(p) for p in ((a, 0, z), (b, 0, z), (b, 0, q[2]), (a, 0, q[2]))], tint('D8C49A', .03))
                z = max(z, q[3])
        x = -w/2; c = round(w/.42)
        for j in range(c):      # 下半截木板牆裙
            a, b = -w/2+w*j/c, -w/2+w*(j+1)/c
            if not any(q[0] < b-.05 and q[1] > a+.05 for q in ks): tile(m, Q, a, b, .16, .92, PLANK[(j*3) % 4], .035, .03, .006, .5)
        for z, t, d in ((.09, .18, .07), (.97, .10, .09), (h-.11, .20, .10)):
            x = -w/2
            for q in [q for q in sorted(hs) if q[2] < z < q[3]]+[(w/2, 0)]:
                if q[0]-x > .05: box(m, Q, ((x+q[0])/2, -d/2, z), (q[0]-x, d, t), WOOD[0], .02)
                x = q[1]
        for j in range(round(w/2)+1):      # 立柱
            x = -w/2+w*j/round(w/2)
            if not any(q[0]-.1 < x < q[1]+.1 for q in hs): box(m, Q, (x, -.05, (h+1.0)/2), (.18, .12, h-1.05), WOOD[1], .025, skip='zZ')
        for q in hs:
            if q[2] > .5: c = (q[0]+q[1])/2; box(m, Q, (c, -.07, q[2]-.05), (1.55, .24, .07), PLANK[2], .02); [box(m, Q, (s*.67+c, -.04, 1.7), (.13, .10, 1.46), WOOD[0], .02) for s in (-1, 1)]; box(m, Q, (c, -.04, q[3]+.07), (1.55, .10, .14), WOOD[0], .02); [m.loft([[Q @ V((c+s*(.66-.0*t+x*(.16+.10*t)), -.12-.02*math.sin(x*12), q[3]+.10-1.35*t)) for x in (-1, -.5, 0, .5, 1)] for t in (0, .35, .7, 1)], '9A3A2C', cap=(0, 0), close=False, flip=fl) for s in (-1, 1) for fl in (False, True)]; bar(m, Q, (c-.95, -.12, q[3]+.14), (c+.95, -.12, q[3]+.14), .035, .035, GOLD2)
    walls(T, 0, side); doorway(at(T, 0, v1)); D = at(T, 0, v0, 0, PI); [box(m, D, (s*1.24, -.04, 1.3), (.18, .12, 2.7), WOOD[0], .03) for s in (-1, 1)]; box(m, D, (0, -.04, 2.72), (2.7, .14, .2), WOOD[0], .03)
    for s in (-1, 1):      # 斜屋頂內側：木板、椽子
        for j in range(8):
            a, b = v0+(v1-v0)*j/8, v0+(v1-v0)*(j+1)/8
            for i in range(5): x0, x1 = 5*i/5, 5*(i+1)/5; q = [T @ V((s*x, y, V_(x))) for x, y in ((x0, a), (x1, a), (x1, b), (x0, b))]; m.poly(q if s < 0 else q[::-1], tint(PLANK[(i*3+j) % 4], .08, .78))
        for j in range(7): y = v0+.35+(v1-v0-.7)*j/6; m.beam(T @ V((s*5, y, V_(5)-.07)), T @ V((0, y, V_(0)-.07)), .13, .15, WOOD[0], .02)
    bar(m, T, (0, v0, V_(0)-.14), (0, v1, V_(0)-.14), .18, .22, WOOD[0], .03)
    for y in (-2.7, -1.15, .4, 1.95): box(m, T, (0, y, h+.10), (10, .20, .22), WOOD[0], .03); box(m, T, (0, y, h+1.0), (.14, .14, 1.7), WOOD[1], .02); [bar(m, T, (s*.1, y, h+.3), (s*1.5, y, V_(1.5)-.1), .10, .12, WOOD[1], .02) for s in (-1, 1)]
    for y, e in ((v0, 1), (v1, -1)): q = [T @ V((x, y, z)) for x, z in ((-5, h), (0, h+1.9), (5, h))]; m.poly(q if e > 0 else q[::-1], tint('D8C49A', .03, .9))
    # 壁爐：左牆，寬 2.3、深 .9
    F = at(T, -5, 0, 0, PI/2)
    for s in (-1, 1): [box(m, F, (s*.93, -.42, .24*(2*q+1)), (.42-.05*(q % 2), .86, .46), ROCK[(q+s) % 5], .05, jit=.012) for q in range(3)]
    box(m, F, (0, -.12, .72), (1.5, .22, 1.44), '1E1612', 0); box(m, F, (0, -.46, .06), (2.5, 1.02, .13), 'B5AEA0', .04); k = 7; [box(m, F, (.72*math.cos(a)*1.12, -.44, 1.30+.34*math.sin(a)), (.40, .82, .30), ROCK[i % 5] if i != 3 else GOLD2, .045, ry=-a+PI/2, jit=.01) for i, a in enumerate(PI*(i+.5)/k for i in range(k))]
    box(m, F, (0, -.48, 1.86), (2.5, 1.0, .16), WOOD[0], .04); [bar(m, F, (s*1.0, -.1, 1.5), (s*1.0, -.86, 1.78), .12, .12, WOOD[1], .02) for s in (-1, 1)]; [box(m, F, (0, -.30+.02*q, 2.1+.38*q), (1.9-.14*q, .62-.04*q, .37), ROCK[(q*2) % 5], .05, jit=.012) for q in range(6)]; [box(m, F, (s*(.62-.03*q), -.44, 2.1+.38*q), (.5, .44, .36), ROCK[(q+s) % 5], .045, jit=.012) for q in range(6) for s in (-1, 1)]
    heap(m, at(F, 0, -.42, .13), .40, 'coal', 12); [log(m, F @ V((-.5, -.38-.12*i, .25+.12*i)), F @ V((.5, -.46+.1*i, .27+.10*i)), .085, 8, '4A2E1E') for i in range(3)]; flames(m, at(F, 0, -.44, .26), .34, .86, 7); [iron(m, [F @ V((s*.42, -.86, .13)), F @ V((s*.42, -.86, .52))], .025, 5) for s in (-1, 1)]; l.append((F @ V((0, -1.25, .75)), 330, 'fire'))
    J = at(F, 0, -.55, 1.94); lathe(m, at(J, -.85, 0, 0), ((0, .09), (.10, .13), (.26, .07), (.30, .09)), BLUE2, 8); [box(m, J, (.45+.07*i, 0, .13+.01*(i % 2)), (.06, .2, .26), (RED, BLUE, '3F7A52', GOLD2)[i], .008) for i in range(4)]; lampion(m, at(J, .98, 0, .34), .42, False); m.loft([[J @ V((x*w, -.0, z)) for x in (-1, 1)] for z, w in ((.02, .2), (.4, .2))], BRONZE, close=False, cap=(0, 0)); ball(m, J @ V((-.3, 0, .15)), .13, GOLD2, 8)
    [box(m, F, (0, -.77, 2.75), (.9, .05, .62), BLUE2, .01), box(m, F, (0, -.80, 2.75), (.5, .03, .5), GOLD, .02, ry=PI/4)]
    for x, y, rz in ((-1.9, v1, 0), (1.9, v1, 0), (1.75, v0, PI), (-1.75, v0, PI)): Q = at(T, x, y, 0, rz); iron(m, [Q @ V((0, -.02, 2.5)), Q @ V((0, -.26, 2.6)), Q @ V((0, -.32, 2.42))], .018, 5); lampion(m, at(Q, 0, -.32, 2.0), .5, False); l.append((Q @ V((0, -.62, 1.9)), 55))
# ── 升降井 ──
def toward(P, d):      # 面朝 d 那一側，反了就翻過來
    n = (P[1]-P[0]).cross(P[2]-P[0]); return P if n.dot(d) > 0 else P[::-1]
def well(T, l, H, k, room=True):
    """一段井：從這層地板往上 H。含四面石牆、門洞、樓梯、欄杆、導軌"""
    C = at(T, 0, CV); R = OUT_; loops = 1 if not k or FL[k]['h'] <= 9 else 2; sz = (1.35, .66)
    for i, rz in enumerate((PI, PI/2, 0, -PI/2)): Q = C @ frame((0, 0, 0), rz) @ frame((0, R, 0)); masonry(m, Q, 2*R, 0, H, [DOORH] if i == 0 else (), sz, STN2 if k > 2 else STN, .06)
    # 門檻、門框內側、樓梯口平台
    paving(m, T, -1.4, 1.4, BACK, BACK+.42, (1.0, .42), STN); [flat(m, at(T, s*1.4, BACK+.2, 0, 0, 0, -s*PI/2), 0, 2.7, -.22, .22, 0, tint(STN[1], .05)) for s in (-1, 1)]; flat(m, T, -1.4, 1.4, BACK, BACK+.4, 2.7, STN[2], False); paving(m, C, -R, R, -R, -IN_+.02, (1.1, .68), STN); box(m, C, (0, -(R+IN_)/2, -.20), (2*R, R-IN_, .30), STN[2], .02, skip='Z')
    E = at(C, 0, -R, 0, PI); box(m, E, (0, -.05, 2.86), (3.3, .14, .28), WOOD[0], .03); [box(m, E, (s*1.5, -.05, 1.4), (.2, .14, 2.75), WOOD[0], .03) for s in (-1, 1)]; [lampbr(at(E, s*2.35), 2.35, l, .55, 170) for s in (-1, 1)]
    if k:
        T_ = 8*loops; drop = H; side = drop/((T_-2)/2); ns = max(5, round(side/.2)); yz = lambda p: H-(p-2)/(T_-2)*drop
        for s in range((T_-2)//2):
            for q in range(ns):
                a, b = 2+2*s+2*q/ns, 2+2*s+2*(q+1)/ns; z = yz((a+b)/2); hh = side/ns; P = [ringpt(a, IN_), ringpt(a, R), ringpt(b, R), ringpt(b, IN_)]; top = [C @ V((x, y, z)) for x, y in P]; lo = [C @ V((x, y, z-hh*1.05)) for x, y in P]; c = tint(STN[(s*3+q) % 5], .10)
                if cross2(P) > 0: m.poly(top, c)
                else: m.poly(top[::-1], c)
                m.poly(toward([lo[3], lo[2], top[2], top[3]], (top[2]+top[3]-top[0]-top[1])), tuple(x*.82 for x in c), edge=.2); m.poly(toward([lo[0], lo[3], top[3], top[0]], (top[0]+top[3]-top[1]-top[2])), tuple(x*.9 for x in c)); nose = [C @ V((x, y, z+.012)) for x, y in (ringpt(b-(b-a)*.16, IN_+.02), ringpt(b-(b-a)*.16, R-.01), ringpt(b, R-.01), ringpt(b, IN_+.02))]; m.poly(nose if cross2([ringpt(b-(b-a)*.16, IN_), ringpt(b-(b-a)*.16, R), ringpt(b, R), ringpt(b, IN_)]) > 0 else nose[::-1], tuple(min(1, x*1.25) for x in c), edge=.8)
                if q % 2 == 0: x, y = ringpt((a+b)/2, 1.90); bar(m, C, (x, y, z-.05), (x, y, z+.95), .05, .05, IRON2, k='metal')
            a, b = 2+2*s, 4+2*s; A, B = ringpt(a, IN_), ringpt(b, IN_); Ao, Bo = ringpt(a, R), ringpt(b, R); hh = side/ns; und = [C @ V((*A, yz(a)-.34)), C @ V((*Ao, yz(a)-.34)), C @ V((*Bo, yz(b)-.34)), C @ V((*B, yz(b)-.34))]; m.poly(und if cross2([A, Ao, Bo, B]) < 0 else und[::-1], '4A4440'); q = [C @ V((*A, yz(a)-.36)), C @ V((*B, yz(b)-.36)), C @ V((*B, yz(b)+.02)), C @ V((*A, yz(a)+.02))]; m.poly(toward(q, C @ V((*A, 0))-C @ V((*Ao, 0))), tint(STN[2], .05))
            A, B = ringpt(a, 1.90), ringpt(b, 1.90); [m.beam(C @ V((*A, yz(a)+z)), C @ V((*B, yz(b)+z)), t, t2, c, .012) for z, t, t2, c in ((.96, .10, .09, WOOD[1]), (.48, .035, .05, IRON2))]
    # 平台口的欄杆：中間 2.4 公尺是柵門
    for s in (-1, 1): [bar(m, C, (s*(1.24+.22*i), -1.90, 0), (s*(1.24+.22*i), -1.90, 1.0), .05, .05, IRON2, k='metal') for i in range(4)]; bar(m, C, (s*1.2, -1.90, 1.0), (s*1.95, -1.90, 1.0), .10, .09, WOOD[1], .012); box(m, C, (s*1.24, -1.90, .56), (.13, .13, 1.14), WOOD[0], .02); box(m, C, (s*1.24, -1.90, 1.17), (.17, .17, .10), GOLD2, .02)
    for a in (-1, 1):      # 導軌
        for b in (-1, 1): bar(m, C, (a*1.93, b*1.93, 0), (a*1.93, b*1.93, H), .13, .13, WOOD[0], .02); [box(m, C, (a*1.93, b*1.93, z), (.18, .18, .12), IRON2, .01, k='metal') for z in np.arange(.8, H, 2.4)]
    for i in range(int(H//4.4)): z = 4.4*(i+1)-.6; Q = C @ frame((0, 0, 0), (0, PI/2, PI, -PI/2)[i % 4]) @ frame((0, R, 0)); lampbr(Q, z+.4, l, .6, 230)
def cross2(P): return sum(P[i][0]*P[(i+1) % len(P)][1]-P[(i+1) % len(P)][0]*P[i][1] for i in range(len(P)))
def lampbr(Q, z, l, s=.55, pw=120): iron(m, [Q @ V((0, -.04, z+.15)), Q @ V((0, -.26, z+.24)), Q @ V((0, -.32, z+.05))], .018, 5); lampion(m, at(Q, 0, -.32, z-.36*s-.1), s, False); l.append((Q @ V((0, -.72, z-.5*s)), pw))
def core0(T, l):
    well(T, l, 6.4, 0); C = at(T, 0, CV); flat(m, C, -3.3, 3.3, -3.3, 3.3, 6.4, WOOD[2], False); [box(m, C, (0, y, 6.2), (6.6, .26, .34), WOOD[0], .04) for y in (-2.2, 0, 2.2)]
    # 左邊缺口的矮牆：鞋櫃、掛外套
    B = at(C, -2.78, -2.62); box(m, B, (0, .02, .42), (1.0, 1.32, .84), PLANK[1], .03); box(m, B, (0, .02, .88), (1.06, 1.38, .08), WOOD[0], .02); [box(m, B, (.51, y, .42), (.03, .56, .60), PLANK[2], .02) for y in (-.3, .34)]; [ball(m, B @ V((.55, y, .5)), .035, GOLD, 5) for y in (-.08, .12)]; lathe(m, at(B, -.1, -.3, .92), ((0, .10), (.16, .16), (.32, .09), (.38, .11)), BLUE2, 9); [m.tube([at(B, -.1, -.3, 1.28) @ V((0, 0, 0)), at(B, -.1, -.3, 1.28) @ V((.1*math.cos(a), .1*math.sin(a), .34))], [.012, .006], '4C9068', 4) for a in (0, 1.6, 3.2, 4.8)]; [ball(m, at(B, -.1, -.3, 1.62) @ V((.1*math.cos(a), .1*math.sin(a), 0)), .05, 'E8F2FF', 5) for a in (0, 1.6, 3.2, 4.8)]
def wheelhouse(T, l):      # 井頂：兩根橫軸、滑輪座
    C = at(T, 0, CV); [box(m, C, (s*1.35, 0, 5.75), (.24, 2.9, .30), WOOD[0], .04) for s in (-1, 1)]; [box(m, C, (s*1.35, y, 5.45), (.30, .24, .5), IRON2, .03, k='metal') for s in (-1, 1) for y in (-1.0, 1.0)]; [m.tube([C @ V((-1.5, y, 5.3)), C @ V((1.5, y, 5.3))], .06, STEEL3, 8, 'metal') for y in (-1.0, 1.0)]; box(m, C, (0, 0, 5.98), (3.2, 3.2, .1), WOOD[2], .02)
def pit(T, l):
    """最底層：井底凹槽、緩衝木、樓梯下方的地板"""
    C = at(T, 0, CV); paving(m, C, -3.3, 3.3, -IN_, 3.3, (1.1, .9), STN2, holes=[(-1.96, 1.96, -9, 1.96)]); flat(m, C, -1.96, 1.96, -1.96, 1.96, -1.2, '4A4440'); [m.poly([C @ frame((0, 0, 0), a) @ V(p) for p in ((-1.96, 1.96, -1.2), (1.96, 1.96, -1.2), (1.96, 1.96, 0), (-1.96, 1.96, 0))], STN2[2]) for a in (i*PI/2 for i in range(4))]; [box(m, C, (x, y, -.95), (.34, .34, .5), WOOD[0], .04) for x in (-1.2, 1.2) for y in (-1.2, 1.2)]
def cog(T, r, w, n, col=GOLD2, sp=6, rim=IRON2):
    H = T @ frame((0, 0, 0), 0, PI/2); q = max(12, n); m.loft([[H @ V((math.cos(i*P2/q)*a, math.sin(i*P2/q)*a, z)) for i in range(q)] for a, z in ((r*.72, -w/2), (r*.90, -w/2), (r*.90, w/2), (r*.72, w/2), (r*.72, -w/2))], col, 'metal', cap=(0, 0), smooth=False, edge=lambda i, j: .5 if i in (0, 2) else 0); [box(m, T @ frame((0, 0, 0), 0, 0, -i*P2/n), (r*.96, 0, 0), (r*.17, w*.9, r*P2/n*.52), col, 0, k='metal') for i in range(n)]; [box(m, T @ frame((0, 0, 0), 0, 0, -i*P2/sp), (r*.44, 0, 0), (r*.62, w*.55, r*.11), rim, 0, k='metal') for i in range(sp)]; lathe(m, H, ((-w*.75, r*.14), (-w*.7, r*.19), (w*.7, r*.19), (w*.75, r*.14)), rim, 9, 'metal')
def lift(T, l):
    """平台：3.7 見方，頂面 z=0。鐵框、木板、燈塢徽、四角燈柱、拉桿"""
    n = 9; [box(m, T, (-1.80+3.6*(i+.5)/n, 0, -.05), (3.6/n-.014, 3.56, .10), PLANK[i % 4], .014, jit=.003) for i in range(n)]; [bar(m, T, (s*1.80, -1.85, -.10), (s*1.80, 1.85, -.10), .12, .24, IRON2, .02, k='metal') for s in (-1, 1)]; [bar(m, T, (-1.85, s*1.80, -.10), (1.85, s*1.80, -.10), .12, .24, IRON2, .02, k='metal') for s in (-1, 1)]; [bar(m, T, (-1.8, y, -.22), (1.8, y, -.22), .16, .18, WOOD[0], .03) for y in (-1.1, 0, 1.1)]; flat(m, T, -1.75, 1.75, -1.75, 1.75, -.11, '2A1C12', False)
    G = T @ frame((0, 0, .004)); [m.beam(G @ V((1.05*math.cos(i*PI/3), 1.05*math.sin(i*PI/3), 0)), G @ V((1.05*math.cos((i+1)*PI/3), 1.05*math.sin((i+1)*PI/3), 0)), .10, .016, GOLD, 0) for i in range(6)]; [m.poly([G @ V((r*math.cos(a+d), r*math.sin(a+d), .008)) for d, r in ((0, .82), (.26, .46), (0, .18), (-.26, .46))], BLUE2) for a in (i*PI/3 for i in range(6))]
    for a in (-1, 1):
        for b in (-1, 1): box(m, T, (a*1.68, b*1.68, .55), (.15, .15, 1.1), WOOD[0], .03); box(m, T, (a*1.68, b*1.68, .08), (.24, .24, .16), IRON2, .02, k='metal'); box(m, T, (a*1.68, b*1.68, 1.14), (.21, .21, .08), GOLD2, .02); lampion(m, at(T, a*1.68, b*1.68, 1.42), .42, False) if b > 0 else ball(m, T @ V((a*1.68, b*1.68, 1.24)), .08, GOLD, 7)
    for s in (-1, 1): [bar(m, T, (s*1.70, -1.6, z), (s*1.70, 1.6, z), .06, .07, WOOD[1], .01) for z in (.55, .98)]
    [bar(m, T, (-1.6, 1.70, z), (1.6, 1.70, z), .06, .07, WOOD[1], .01) for z in (.55, .98)]; [box(m, T, (s*1.35, y, .03), (.24, .30, .10), IRON2, .02, k='metal') for s in (-1, 1) for y in (-1.0, 1.0)]; box(m, T, (1.28, 1.36, .46), (.40, .34, .92), IRON2, .04, k='metal'); box(m, T, (1.28, 1.36, .95), (.46, .40, .07), GOLD2, .02); [box(m, T, (1.28-.12+.12*(i % 3), 1.18, .40+.16*(i//3)), (.07, .02, .07), 'FFC860', .008, k='glow') for i in range(7)]
def lever(T, l): bar(m, T, (0, 0, 0), (0, 0, .52), .05, .05, STEEL2, .01, k='metal'); ball(m, T @ V((0, 0, .57)), .085, RED, 8); lathe(m, at(T, 0, 0, 0) @ frame((0, 0, 0), 0, 0, PI/2), ((-.06, .08), (.06, .08)), GOLD2, 9)
def chainseg(T, l): [m.block(at(T, 0, 0, .0625+.125*i, PI/2*(i % 2)), (.075, .024, .165), IRON2, 0, k='metal') for i in range(8)]
def gate(T, l):      # 一扇柵門：鉸鏈在 x=0，長 1.15
    [bar(m, T, (.06+.15*i, 0, .06), (.06+.15*i, 0, .92+.06*math.sin(i*.45)), .035, .035, IRON2, k='metal') for i in range(8)]; [bar(m, T, (0, 0, z), (1.15, 0, z), .05, .06, WOOD[1], .01) for z in (.14, .84)]; lathe(m, at(T, .57, 0, .52) @ frame((0, 0, 0), 0, PI/2), ((-.03, .15), (.03, .15)), GOLD, 6, rot=PI/6)
def slab(T, l):
    """還沒挖開的石板：樓梯口右端，裂著縫、透著光"""
    B = at(T, 2.80, CV-2.62); random.seed(5); [box(m, B, (x, y, z), (a, b, c), STN2[i % 5], .06, jit=.03) for i, (x, y, z, a, b, c) in enumerate(((.0, -.30, .42, 1.0, .72, .86), (.02, .36, .36, .98, .62, .74), (-.05, -.36, 1.12, .92, .60, .56), (.05, .30, .98, .84, .66, .52), (.02, -.02, 1.56, .72, .74, .36)))]; [m.beam(B @ V(a), B @ V(b), .035, .05, 'FFB040', 0, k='glow') for a, b in (((-.52, -.5, .84), (-.52, .1, .92)), ((-.52, .1, .92), (-.50, .5, .72)), ((-.52, .04, .2), (-.52, .06, .92)), ((-.50, -.1, .92), (-.44, -.3, 1.38)))]; [box(m, B, (-.62+rnd(-.1, .06), rnd(-.6, .6), .06), (.16, .18, .13), STN2[i % 5], .03, rz=rnd(0, 3), jit=.02) for i in range(6)]
def scaf(T, l):
    """施工架：撐木、滑輪、吊籃、碎石堆、告示燈。人在石板那一格裡挖"""
    B = at(T, 2.75, CV-2.62); [box(m, B, (x, y, 1.15), (.12, .12, 2.3), PLANK[i % 4], .02) for i, (x, y) in enumerate(((-.52, -.55), (-.52, .58), (.42, -.55), (.42, .58)))]; [bar(m, B, (x, -.62, z), (x, .66, z), .09, .10, WOOD[1], .015) for x in (-.52, .42) for z in (2.28,)]; [bar(m, B, (-.6, y, 2.36), (.5, y, 2.36), .09, .10, WOOD[1], .015) for y in (-.55, .58)]; bar(m, B, (-.52, -.55, .3), (-.52, .58, 1.0), .05, .08, 'E0A93A', .01); [box(m, B, (-.35+.22*i, 0, 2.44), (.20, 1.2, .04), PLANK[(i+1) % 4], .01) for i in range(4)]
    iron(m, [B @ V((0, 0, 2.36)), B @ V((0, 0, 1.3))], .014, 4, ROPE); lathe(m, at(B, 0, 0, .98), ((0, .20), (.30, .27)), lambda i, j: tint(PLANK[j % 4], .06), 9, 'wood', cap=(1, 0)); heap(m, at(B, 0, 0, 1.22), .22, 'ore', 9); heap(m, at(B, .1, -.35, 0), .40, 'ore', 16); lampion(m, at(B, -.62, .58, 1.75), .45, False); l.append((B @ V((-.85, .5, 1.6)), 90))
def rubble(T, l):      # B6 的樓梯口不會再往下：神龕
    B = at(T, 2.80, CV-2.62); box(m, B, (0, 0, .45), (1.0, 1.3, .9), STN2[1], .06); box(m, B, (0, 0, .95), (1.08, 1.36, .12), GOLD2, .03); crystal(m, B @ V((0, 0, 1.0)), .16, .62, cols=('FFC860', 'FFE2A0', 'FFB040')); [crystal(m, B @ V((.25*math.cos(a), .25*math.sin(a), 1.0)), .08, .30, (math.cos(a)*.4, math.sin(a)*.4, 1), cols=('FFC860', 'FFE2A0', 'FFB040')) for a in (0, 2.1, 4.2)]; l.append((B @ V((-.5, 0, 1.5)), 160, 'fire'))
def lampset(T, k, pts, z, l, s=.9, pw=420): [hanglamp(m, T, x, y, FL[k]['h'], z, l, s, pw) for x, y in pts]
# ── B1 酒窖 ──
def vat(T, r=.55, L=1.4): barrel(m, T @ frame((0, 0, 0), 0, 0, PI/2) @ frame((0, 0, -L/2)), r, L)
def room1(T, l):
    u0, u1, v0, v1, h = box4(1); paving(m, T, u0, u1, v0, v1, (1.1, .95), STN); random.seed(12)
    walls(T, 1, lambda Q, w, i: (masonry(m, Q, w, 0, h, [DOORH] if i == 0 else (), (1.0, .53), STN, .07), [box(m, Q, (x, -.12, h/2), (.42, .30, h), STN[2], .05, skip='zZ') for x in ((-w/2+.3, w/2-.3) if i == 0 else [-w/2+w*j/4 for j in range(5)])])); doorway(at(T, 0, v1))
    flat(m, T, u0, u1, v0, v1, h, '3E2C1E', False)
    for j in range(7): y = v0+.7+(v1-v0-1.4)*j/6; box(m, T, (0, y, h-.14), (u1-u0, .26, .28), WOOD[0], .04); [bar(m, T, (s*(u1-.05), y, h-.95), (s*(u1-.85), y, h-.24), .14, .15, WOOD[1], .03) for s in (-1, 1)]
    # 左邊：兩層大酒桶
    for i in range(5): y = -4.0+1.42*i; vat(at(T, -5.2, y, .74), .62, 1.5); [box(m, T, (-5.2+x, y+s*.48, .14), (.16, .34, .28), WOOD[0], .03) for x in (-.5, .5) for s in (-1, 1)]; lathe(m, at(T, -4.40, y, .40, 0, 0, PI/2), ((0, .05), (.14, .04)), GOLD2, 7); lathe(m, at(T, -4.30, y, .36), ((0, .02), (.12, .05)), GOLD2, 6)
    for i in range(4): vat(at(T, -5.25, -3.3+1.42*i, 1.84), .52, 1.35)
    # 右邊：銅蒸餾鍋、發酵桶、酒架
    B = at(T, 5.35, -4.35); lathe(m, B, ((0, .66), (.18, .62), (.34, .60)), ROCK[1], 10); lathe(m, B, ((.34, .52), (.62, .60), (1.1, .58), (1.45, .34), (1.62, .13), (1.9, .11)), COPPER3 if 0 else 'B8683A', 14, 'metal', smooth=True); [lathe(m, B, ((z, r), (z+.05, r)), GOLD2, 14, 'metal', cap=(0, 0)) for z, r in ((.60, .615), (1.08, .60))]; m.tube([B @ V(p) for p in ((0, 0, 1.88), (0, .22, 2.12), (0, .62, 2.08), (0, .98, 1.6), (0, 1.02, 1.28))], [.11, .10, .085, .07, .06], 'B8683A', 8, 'metal'); m.poly([B @ V((-.605, y, z)) for y, z in ((.16, .08), (-.16, .08), (-.16, .28), (.16, .28))], 'FF8A2A', 'glow'); l.append((B @ V((-1.1, 0, .45)), 120, 'fire'))
    for y in (-3.2, -2.05): Q = at(T, 5.35, y); lathe(m, Q, ((0, .50), (.55, .55), (1.15, .50)), lambda i, j: tint(PLANK[j % 4], .07), 14, 'wood', edge=lambda i, j: .3 if j % 2 else 0); [lathe(m, Q, ((z, r), (z+.07, r)), IRON2, 14, 'metal', cap=(0, 0)) for z, r in ((.10, .525), (.56, .565), (.98, .53))]; lathe(m, Q, ((1.15, .52), (1.20, .53), (1.24, .1)), PLANK[2], 12)
    R = at(T, 5.62, -.45, 0, -PI/2)
    for z in (.10, .62, 1.14, 1.66, 2.18): box(m, R, (0, 0, z), (1.6, .56, .05), WOOD[1], .012)
    [box(m, R, (x, 0, 1.15), (.07, .58, 2.26), WOOD[0], .015) for x in (-.8, 0, .8)]
    for r in range(4):
        for i in range(8): x = -.70+.2*i; F = at(R, x, -.05, .18+.52*r+.05, 0, PI/2); c = ('3F6B4A', '6A2A3A', '2F5A4A', '8A6A2C')[(i+r) % 4]; lathe(m, F, ((-.22, .065), (.10, .068), (.18, .03), (.30, .026)), c, 7)
    # 大箱子
    K = at(T, 4.9, 2.6, 0, -PI/2); box(m, K, (0, 0, .36), (1.0, 1.5, .72), PLANK[1], .03); m.loft([[K @ V((x*.52, y, .72+.34*math.sin(a))) for x, a in ((math.cos(q*PI/6), q*PI/6) for q in range(7))] for y in (-.76, .76)], lambda i, j: tint(PLANK[j % 4], .06), 'wood', cap=(1, 1), close=False, smooth=False); [m.loft([[K @ V((x*.545, y+d, .72+.365*math.sin(a))) for x, a in ((math.cos(q*PI/6), q*PI/6) for q in range(7))] for d in (-.05, .05)], IRON2, 'metal', cap=(0, 0), close=False, smooth=False) for y in (-.55, 0, .55)]; [box(m, K, (0, y, .36), (1.04, .10, .74), IRON2, .012, k='metal') for y in (-.55, .55)]; box(m, at(T, 4.9, 2.6), (0, -.54, .66), (.26, .08, .30), GOLD, .03); random.seed(2)
    [sack(m, at(T, x, y, 0, i), s) for i, (x, y, s) in enumerate(((-5.4, 3.3, .42), (-4.8, 3.5, .36), (-5.5, 2.6, .36)))]; [box(m, T, (x, -5.93, 1.72), (2.6, .30, .06), WOOD[1], .015) for x in (-2.2, 1.6)]; [lathe(m, at(T, x0+.32*i, -5.88, 1.75), ((0, .10), (.12, .12), (.22, .08), (.25, .10)), ('8A5A3C', 'B5AEA0', '4E6A8A', '9A6D42')[(i*3) % 4], 9) for x0 in (-3.2, .6) for i in range(7)]
    lampset(T, 1, ((-2.4, -3.6), (2.4, -3.6), (-2.4, .8), (2.4, .8)), 2.42, l, .55, 260); [torch(m, at(T, x, -6, 0, PI), l, 160, 2.45) for x in (-5.0, 4.6)]
# ── B2 工坊 ──（五座工作檯是規則擺的，這裡只做房間）
def room2(T, l):
    u0, u1, v0, v1, h = box4(2); random.seed(13); paving(m, T, u0, u1, v0, v1, (1.3, 1.15), STN)
    def side(Q, w, i):
        masonry(m, Q, w, 0, 1.5, [DOORH] if i == 0 else (), (1.1, .5), STN, .08); hs = [DOORH] if i == 0 else []
        n = round(w/2)
        for j in range(n):
            a, b = -w/2+w*j/n, -w/2+w*(j+1)/n
            for t in range(4):
                x0, x1 = a+(b-a)*t/4, a+(b-a)*(t+1)/4
                if not (i == 0 and x0 < 1.38 and x1 > -1.38): tile(m, Q, x0, x1, 1.5, h, PLANK[(j*4+t*3) % 4], .04, .03, .006, .5)
                else: tile(m, Q, x0, x1, 2.7, h, PLANK[(j+t) % 4], .04, .03, .006, .5)
        [box(m, Q, (-w/2+w*j/n, -.10, h/2+.75), (.26, .24, h-1.5), WOOD[0], .04, skip='zZ') for j in range(n+1) if not (i == 0 and abs(-w/2+w*j/n) < 1.5)]
        for x in ((-w/2-.0+w/4, w/4) if i == 0 else (0,)): box(m, Q, (x, -.10, 1.54), (w/2-3.0 if i == 0 else w, .26, .14), WOOD[0], .03) if i else None
        if i in (1, 3):      # 工具板
            B = at(Q, 4.6 if i == 1 else -4.6, -.10, 2.5); box(m, B, (0, 0, 0), (2.4, .06, 1.3), PLANK[2], .02); [iron(m, [B @ V((-.95+.38*k, -.07, .5)), B @ V((-.95+.38*k, -.07, -.15-.1*(k % 2)))], .028, 5, WOOD[1]) for k in range(6)]; [box(m, B, (-.95+.38*k, -.08, .42), ((.26, .08, .12), (.10, .07, .26), (.22, .05, .20))[k % 3], (STEEL3, STEEL2, GOLD2)[k % 3], .012, k='metal') for k in range(6)]
    walls(T, 2, side); doorway(at(T, 0, v1)); flat(m, T, u0, u1, v0, v1, h, '2E2118', False)
    for j in range(6): y = v0+1.1+(v1-v0-2.2)*j/5; box(m, T, (0, y, h-.16), (u1-u0, .30, .32), WOOD[0], .04)
    for x in (-4.2, 4.2): box(m, T, (x, (v0+v1)/2, h-.44), (.26, v1-v0, .26), WOOD[1], .03)
    H = at(T, -5.6, -9.0, 0); m.loft([[H @ V((a*w, .1+b*d, z)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z, w, d in ((3.15, 1.0, .9), (3.5, .55, .55), (h, .40, .45))], 'B8683A', 'metal', smooth=False, cap=(0, 0), edge=lambda i, j: .4)      # 爐子上方的銅煙罩
    G = at(T, 0, -3.4, h-.42); [cog(at(G, x, 0, z), r, .12, n, c) for x, z, r, n, c in ((-.9, -.0, .72, 14, GOLD2), (.24, .08, .46, 10, 'B8683A'), (.98, -.10, .36, 9, STEEL3))]; bar(m, G, (-1.8, .16, .1), (1.8, .16, .1), .14, .16, WOOD[0], .03)
    # 從 B1 下來的滑料槽：掛在門那面牆上
    Q = at(T, -5.6, 3.4, 0); m.loft([[Q @ V((x*.42, y, z+q)) for x, q in ((-1, .3), (-1, 0), (1, 0), (1, .3))] for y, z in ((.5, 3.7), (-.2, 3.0), (-.5, 2.75))], PLANK[1], cap=(0, 0), close=False, smooth=False); m.loft([[Q @ V((x*.42, y, z+q)) for x, q in ((-1, .3), (-1, 0), (1, 0), (1, .3))] for y, z in ((.5, 3.7), (-.2, 3.0), (-.5, 2.75))], PLANK[1], cap=(0, 0), close=False, smooth=False, flip=True); [bar(m, Q, (s*.42, .5, 2.2), (s*.42, -.3, 2.9), .08, .08, IRON2, .01, k='metal') for s in (-1, 1)]
    for y, i in ((v0+.18, 1), ): [box(m, T, (x, y, z), (2.4, .32, .06), WOOD[1], .015) for x in (-2.8, 2.7) for z in (2.35,)]; [crate(m, at(T, x, y, 2.38), .34) for x in (-3.5, -2.9, 2.2, 3.3)]
    lampset(T, 2, ((-2.6, -6.4), (2.6, -6.4), (-2.6, -.6), (2.6, -.6), (0, -3.4)), 2.55, l, .66, 420); [torch(m, at(T, u0*s*-1, y, 0, s*-PI/2), l, 220, 2.6) for s in (1, -1) for y in (-4.4, 2.6)]
# ── B3 收藏廊 ──
def room3(T, l):
    u0, u1, v0, v1, h = box4(3); random.seed(14); n = 12; c1, c2 = ('2C3E5E', '33476A', '283856'), ('B9BEC6', 'A8AEB8', 'C4C8CE'); st = (u1-u0)/n; ny = round((v1-v0)/st)
    for i in range(n):
        for j in range(ny): G = T @ M(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, -.02), (0, 0, 0, 1))); tile(m, G, u0+st*i, u0+st*(i+1), v0+st*j, v0+st*(j+1), (c1 if (i+j) % 2 else c2)[(i*j) % 3], .02, .02, .008, .5)
    R = at(T, 0, -4.5, .012); flat(m, R, -1.5, 1.5, -8.4, 7.4, 0, BLUE); [flat(m, R, s*1.5-.10, s*1.5+.10, -8.4, 7.4, .004, GOLD) for s in (-1, 1)]; [m.poly([R @ V((x, y0+y, .004)) for x, y in ((0, -.6), (.5, 0), (0, .6), (-.5, 0))], GOLD2) for y0 in range(-7, 8, 2)]
    def side(Q, w, i):
        masonry(m, Q, w, 0, h, [DOORH] if i == 0 else (), (1.5, .78), MB, .05); n = round(w/3.6); [box(m, Q, (x, -.07, z), (b-a, .16, t), c, .03) for z, t, c in ((h-.2, .4, 'A8AEB8'), (h-.46, .10, GOLD2), ) for a, b in ((-w/2, w/2),) for x in ((a+b)/2,)]
        for j in range(n+1):
            x = -w/2+w*j/n
            if i == 0 and abs(x) < 2: continue
            box(m, Q, (x, -.12, h/2), (.50, .26, h), 'A8AEB8', .05, skip='zZ'); box(m, Q, (x, -.17, 1.0), (.58, .36, .10), GOLD2, .02); box(m, Q, (x, -.17, h-.75), (.60, .38, .16), GOLD2, .03)
        for j in range(n):
            x = -w/2+w*(j+.5)/n
            if i == 0 and abs(x) < 2.6: continue
            if (j+i) % 2 == 0: banner(m, at(Q, x, -.12, h-.72), 1.25, 2.4, (BLUE, '7A2A2C', '2F6A4A')[(j+i) % 3])
            else: F = at(Q, x, -.06, 2.7); [box(m, F, (0, 0, s*.98), (1.75, .10, .12), GOLD2, .02) for s in (-1, 1)]; [box(m, F, (s*.82, 0, 0), (.12, .10, 1.9), GOLD2, .02) for s in (-1, 1)]; flat(m, at(F, 0, -.0, 0, 0, PI/2), -.8, .8, -.95, .95, .0, '24344F') if 0 else m.poly([F @ V((a*.78, -.01, b*.94)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], ('2A3F63', '5A2E34', '28503F')[(j+i*2) % 3]); lathe(m, at(F, 0, -.06, 0) @ frame((0, 0, 0), 0, PI/2), ((-.02, .46), (.05, .48), (.10, .16)), lambda i, j: tint((GOLD, BLUE2)[min(i, 1)], .04), 12, 'metal')
    walls(T, 3, side); doorway(at(T, 0, v1), cols=MB); flat(m, T, u0, u1, v0, v1, h, '3A3F4E', False); [box(m, T, (0, y, h-.12), (u1-u0, .5, .24), WOOD[0], .04) for y in (-10, -5, 0)]; [box(m, T, (x, (v0+v1)/2, h-.12), (.5, v1-v0, .24), WOOD[0], .04) for x in (-7.4, 0, 7.4)]
    for x in (-7.4, 7.4):
        for y in (-10, -5, 0): P = at(T, x, y); box(m, P, (0, 0, .14), (1.15, 1.15, .28), 'A8AEB8', .05); lathe(m, P, ((.28, .50), (.40, .46), (h*.5, .40), (h-.85, .38), (h-.70, .50), (h-.24, .58)), lambda i, j: tint(MB[j % 5], .06), 10, edge=lambda i, j: .4 if j % 2 else 0); [lathe(m, P, ((z, r), (z+.10, r)), GOLD2, 10, 'metal', cap=(0, 0)) for z, r in ((.42, .49), (h-.86, .44), (2.2, .45))]; [lampbr(at(P, 0, 0, 0, a) @ frame((0, -.42, 0)), 3.0, l, .5, 210) for a in (0, PI)]
    for x, y in ((-4.2, -5), (4.2, -5), (-4.2, -10.4), (4.2, -10.4)):      # 圓形展台：貼地的嵌線
        P = at(T, x, y, .012); lathe(m, P, ((0, 1.75), (.004, 1.62)), GOLD2, 28, cap=(0, 0)); lathe(m, P, ((.004, 1.1), (.008, 1.02)), GOLD2, 24, cap=(0, 0))
    for y in (-10.2, -4.2, 1.2): ringlamp(T, 0, y, h, 3.7, l, 1.0, 6, 520)
MB = ('B0B4BC', 'A2A7B1', 'BCC0C7', '989DA8', 'AAAEB6')
def ringlamp(T, x, y, top, z, l, r=1.0, n=6, pw=500):
    P = at(T, x, y, z); lathe(m, P, ((-.05, r), (-.05, r+.08), (.05, r+.08), (.05, r), (-.05, r)), GOLD2, 18, 'metal', cap=(0, 0)); [iron(m, [P @ V((r*math.cos(a), r*math.sin(a), .04)), P @ V((0, 0, .9))], .015, 4) for a in (i*P2/3 for i in range(3))]; iron(m, [P @ V((0, 0, .9)), T @ V((x, y, top))], .018, 4)
    for i in range(n): a = i*P2/n; Q = at(P, (r+.04)*math.cos(a), (r+.04)*math.sin(a)); lathe(m, Q, ((.05, .09), (.09, .10)), GOLD2, 7, 'metal'); lathe(m, Q, ((.09, .045), (.30, .04)), 'F0E4C0', 7); lathe(m, Q, ((.30, .012), (.36, .040), (.50, .004)), 'FFD070', 6, 'glow')
    l.append((P @ V((0, 0, -.35)), pw))
def rug(T, w, d, cols=(BLUE, GOLD)): flat(m, T, -w/2, w/2, -d/2, d/2, .0, cols[0]); [flat(m, T, -w/2+.12, w/2-.12, s*(d/2-.2)-.05, s*(d/2-.2)+.05, .004, cols[1]) for s in (-1, 1)]; [flat(m, T, s*(w/2-.2)-.05, s*(w/2-.2)+.05, -d/2+.12, d/2-.12, .004, cols[1]) for s in (-1, 1)]
# ── B4 地下溫室 ──
MOSS = ('4E6A52', '5A7A58', '42604C', '66866A')
def room4(T, l):
    u0, u1, v0, v1, h = box4(4); random.seed(15); P = [(o['u'], o['v']) for o in FL[4]['fix'] if 'w' in o]; paving(m, T, u0, u1, v0, v1, (1.5, 1.4), ('6E7668', '7A7F74', '646C62', '80867A', '5E6A5A'), .05, back='33402F', holes=[(3.8, 10.2, -13.2, -6.8)], ch=.07); W = (7, -10)
    walls(T, 4, lambda Q, w, i: cavewall(m, Q, -w/2, w/2, h+1.4, 1.25, .9, STN2, [(-1.45, 1.45, 0, 2.75)] if i == 0 else (), i+4, foot=(MOSS, 1.5))); doorway(at(T, 0, v1)); caveroof(m, T, u0-1, u1+1, v0-1, v1+1, h, 1.7, 1.3, STN2, 4)
    # 苗床
    for x, y in P:
        B = at(T, x, y); [box(m, B, (0, s*.80, .32), (3.0, .12, .64), PLANK[i], .02, jit=.006) for i, s in enumerate((-1, 1))]; [box(m, B, (s*1.45, 0, .32), (.12, 1.62, .64), PLANK[2], .02) for s in (-1, 1)]; [box(m, B, (a*1.46, b*.81, .37), (.17, .17, .76), WOOD[0], .03) for a in (-1, 1) for b in (-1, 1)]; G = [[B @ V((-1.4+2.8*i/7, .75-1.5*j/3, .58+.05*math.sin(i*2.1+j*1.7+x))) for j in range(4)] for i in range(8)]; m.loft(G, lambda i, j: tint(DIRT[(i+j) % 3], .10), cap=(0, 0), close=False, smooth=False); [ball(m, B @ V((rnd(-1.3, 1.3), rnd(-.6, .6), .61)), rnd(.03, .06), DIRT[1], 5) for _ in range(5)]
        lampion(m, at(B, 0, 0, 2.55), .62, False); iron(m, [B @ V((0, 0, 2.95)), B @ V((0, 0, h+.5))], .012, 4); l.append((B @ V((0, 0, 2.1)), 210))
    # 水池：石頭圍一圈，池底發藍光
    Q = at(T, *W); [box(m, Q, (4.85*math.cos(a), 4.85*math.sin(a), .20), (rnd(.6, .8), 1.12, rnd(.46, .66)), STN2[i % 5], .10, rz=a, jit=.05) for i, a in enumerate(k*P2/27 for k in range(27))]; lathe(m, Q, ((-.55, .05), (-.50, 2.4), (-.02, 4.6)), lambda i, j: tint(('1C4A5A', '245E6A')[min(i, 1)], .08), 20, cap=(0, 0), smooth=True, inside=True); [crystal(m, Q @ V((r*math.cos(a), r*math.sin(a), -.5)), .10, .5, (math.cos(a*3)*.4, math.sin(a*2)*.4, 1)) for a, r in ((i*2.4, .8+.22*i) for i in range(13))]; l.append((Q @ V((0, 0, .9)), 700, 'cool'))
    [(lathe(m, at(Q, r*math.cos(a), r*math.sin(a), .39), ((0, .0+s), (.012, s*.98)), ('4C8A5A', '5E9A62')[i % 2], 9), blossom(at(Q, r*math.cos(a), r*math.sin(a), .40), .13) if i % 2 else None) for i, (a, r, s) in enumerate(((.4, 3.2, .34), (.62, 2.6, .28), (2.6, 3.3, .36), (2.9, 2.8, .30), (4.4, 3.0, .32), (4.8, 3.5, .28)))]
    # 大蘑菇、垂藤、水晶
    for x, y, H, r in ((-12.9, 2.6, 2.6, 1.0), (-12.2, 1.2, 1.3, .55), (12.8, 2.4, 3.2, 1.2), (11.6, 3.2, 1.5, .6), (12.9, .2, 1.1, .5), (-13.1, -18.9, 3.4, 1.3), (-11.7, -19.1, 1.5, .6), (12.9, -18.6, 2.8, 1.1), (11.8, -19.2, 1.3, .5), (3.2, -19.2, 2.0, .8), (4.4, -19.3, 1.0, .42), (12.9, -4.2, 1.8, .7), (-13.2, -9.6, 1.6, .65), (-13.2, -4.4, 2.2, .8)): shroom(m, at(T, x, y), H, r, lean=rnd(-.08, .08)); l.append((T @ V((x-.6*(1 if x > 0 else -1), y, max(.6, H-.5))), 150*r, 'cool'))
    for i in range(46):
        x, y = rnd(u0+1, u1-1), rnd(v0+1, v1-1); L = rnd(.8, 2.4); a = rnd(0, 6); p = [T @ V((x+.10*math.sin(q*1.6+a), y+.10*math.cos(q*1.3+a), h+.8-L*q/5-.5)) for q in range(6)]; m.tube(p, [.03, .028, .025, .02, .016, .008], MOSS[i % 4], 4); [ball(m, p[q]+V((rnd(-.06, .06), rnd(-.06, .06), 0)), .07, MOSS[(i+q) % 4], 4) for q in (2, 3, 4)]; ball(m, p[5], .05, '9CF4F0', 5, 'glow') if i % 3 == 0 else None
    for i in range(9): x, y = rnd(u0+2, u1-2), rnd(v0+2, v1-2); [crystal(m, T @ V((x+rnd(-.4, .4), y+rnd(-.4, .4), h+.7)), rnd(.12, .22), rnd(.8, 1.5), (rnd(-.4, .4), rnd(-.4, .4), -1), ('6FE0C8', 'A6F4E2', '4CC0B0')) for _ in range(4)]; l.append((T @ V((x, y, h-1.0)), 240, 'cool'))
    [ferntuft(at(T, x, y), s) for x, y, s in ((-13.0, -14.4, 1.2), (-13.1, -1.4, 1.0), (13.0, -8.2, 1.1), (6.2, 3.4, .9), (-6.6, 3.4, 1.0), (0.6, -19.3, 1.1), (-6.4, -19.3, 1.0), (9.0, -19.4, .9), (13.1, -13.4, 1.2))]
def blossom(T, s, col='F2B8D8'): [m.poly([T @ V((0, 0, .03)), T @ V((s*math.cos(a-.35), s*math.sin(a-.35), .06)), T @ V((s*1.3*math.cos(a), s*1.3*math.sin(a), .12)), T @ V((s*math.cos(a+.35), s*math.sin(a+.35), .06))], col) for a in (i*P2/6 for i in range(6))]; ball(m, T @ V((0, 0, .07)), s*.3, 'FFE08A', 5, 'glow')
def leaf(T, a, L, w, up, cols, seg=3):
    d = V((math.cos(a), math.sin(a), 0)); s = V((-d.y, d.x, 0)); C = [d*L*t+V((0, 0, up*math.sin(min(1, t*1.15)*PI*.62)-.35*L*t**2.4)) for t in (i/seg for i in range(seg+1))]; W_ = [w*(.5, 1, .8, 0)[i] for i in range(seg+1)]
    for i in range(seg): c = tint(cols[i % len(cols)], .08); q = [T @ (C[i]-s*W_[i]/2), T @ (C[i]+s*W_[i]/2), T @ (C[i+1]+s*W_[i+1]/2), T @ (C[i+1]-s*W_[i+1]/2)]; q = q[:3] if i == seg-1 else q; m.poly(q, c); m.poly(q[::-1], c)
def ferntuft(T, s=1.0): [leaf(T, i*P2/9+rnd(-.2, .2), s*rnd(.6, .9), .20*s, s*rnd(.4, .8), ('3F6A4A', '4E8458', '6AA070')) for i in range(9)]
# ── B5 岩洞大廳 ──
def room5(T, l):
    u0, u1, v0, v1, h = box4(5); random.seed(16); paving(m, T, u0, u1, v0, v1, (1.9, 1.7), STN2, .05, back='2E2C34', holes=[(-5.4, 5.4, -28, -25.3)], ch=.08); st = 1.7
    walls(T, 5, lambda Q, w, i: cavewall(m, Q, -w/2, w/2, h+2, st, 1.6, STN2, [(-1.45, 1.45, 0, 2.75)] if i == 0 else (), i+20)); doorway(at(T, 0, v1)); caveroof(m, T, u0-1.5, u1+1.5, v0-1.5, v1+1.5, h, 2.4, 2.4, STN2, 20)
    for i, x in enumerate((-11, 11)):
        for j, y in enumerate((-22, -12, -2)):
            rockcol(m, at(T, x, y), .82, h+1.5, STN2, i*3+j, 9, 8, 2.1); P = at(T, x, y); lathe(m, P, ((3.0, .96), (3.06, 1.02), (3.24, 1.02), (3.30, .96)), GOLD2, 10, 'metal', cap=(0, 0)); [torch(m, at(P, 0, 0, 0, a) @ frame((0, -.88, 0)), l, 700, 3.0) for a in (0, PI/2, PI, -PI/2)]
    # 瀑布：岩縫、三道水簾、池子
    F = at(T, 0, -28, 0, PI); [box(m, F, (s*(2.3+rnd(0, .4)), .1, 1.0+1.7*q), (rnd(1.0, 1.6), rnd(.8, 1.1), 1.9), STN2[(q+s) % 5], .2, jit=.16) for q in range(6) for s in (-1, 1)]; box(m, F, (0, .3, 9.6), (4.6, 1.2, 1.4), STN2[1], .25, jit=.2)
    Q = at(T, 0, -26.6); [box(m, Q, (x, 1.32, .30), (1.05, .34, .64), STN2[i % 5], .08, jit=.03) for i, x in enumerate(np.arange(-5.0, 5.1, 1.1))]; [box(m, Q, (s*5.3, y, .30), (.36, .95, .64), STN2[i % 5], .08, jit=.03) for s in (-1, 1) for i, y in enumerate((-.9, 0, .9))]; flat(m, Q, -5.3, 5.3, -1.4, 1.3, -.25, '1C4A5A'); [spike(m, Q @ V((x, y, -.3)), r, H, STN2, seed=i) for i, (x, y, r, H) in enumerate(((-3.2, -.6, .5, 1.5), (3.4, -.5, .55, 1.7), (-4.4, .3, .3, .8), (4.5, .4, .3, .7), (2.2, .2, .25, .6)))]; [crystal(m, Q @ V((x, y, .1)), .14, .7, (rnd(-.4, .4), rnd(-.2, .4), 1)) for x, y in ((-4.6, -.6), (-4.2, -.9), (4.2, -.9), (4.8, -.4), (-2.4, .5), (1.4, .6))]; l.append((Q @ V((0, .6, 2.0)), 1500, 'cool')); l.append((Q @ V((0, 2.2, 6.5)), 1100, 'cool'))
    # 宴會區長毯、訓練場圓環
    rug(at(T, -4.6, -13, .012), 5.4, 14, ('7A2A2C', GOLD)); P = at(T, 6, -14, .012); [lathe(m, P, ((0, r+.10), (.004, r-.10)), c, 32, cap=(0, 0)) for r, c in ((4.2, 'E0A93A'), (2.4, '9C4A2C'))]; [flat(m, at(P, 0, 0, .006, a), 2.5, 4.1, -.07, .07, 0, '9C4A2C') for a in (i*PI/4 for i in range(8))]
    for i in range(30): x, y = rnd(u0+1.5, u1-1.5), rnd(v0+1.5, v1-1.5); spike(m, T @ V((x, y, h+1.6)), rnd(.25, .6), -rnd(1.2, 3.4), STN2, seed=i)
    for i in range(30): s = random.choice((-1, 1)); a = rnd(0, 1) < .6; x, y = (s*(u1-.15), rnd(v0+1, v1-1)) if a else (rnd(u0+1, u1-1), v0+.15); spike(m, T @ V((x, y, -.1)), rnd(.25, .45), rnd(.5, 1.9), STN2, seed=40+i) if not (not a and abs(x) < 6.5) else None
    for x, y in ((-6, -8), (0, -8), (6, -8), (-6, -18), (0, -18), (6, -18)): ringlamp(T, x, y, h+1.2, 5.6, l, 1.5, 9, 1900)
    [banner(m, at(T, s*(u1-.05), y, 7.4, -s*PI/2), 1.9, 3.8, c) for s in (-1, 1) for y, c in ((-7, BLUE), (-17, '7A2A2C'))]; [shroom(m, at(T, x, y), H, r) for x, y, H, r in ((-18.3, 3.0, 2.2, .8), (18.2, 2.8, 2.6, .9), (-18.4, -27, 2.0, .8), (18.3, -26.8, 2.4, .9))]
# ── B6 燈核 ──
LAMPC = ('FFC04A', 'FFD98A', 'FFA830', 'FFE8B0')
def room6(T, l):
    u0, u1, v0, v1, h = box4(6); random.seed(17); W = (0, -18); C6 = ('54586E', '60657C', '4A4E62', '6C7086', '585C74'); paving(m, T, u0, u1, v0, v1, (2.2, 2.0), C6, .05, back='1E1C28', holes=[(-3.5, 3.5, -21.5, -14.5)], ch=.07)
    walls(T, 6, lambda Q, w, i: cavewall(m, Q, -w/2, w/2, h+2.5, 2.1, 1.9, C6, [(-1.45, 1.45, 0, 2.75)] if i == 0 else (), i+31)); doorway(at(T, 0, v1), cols=C6); caveroof(m, T, u0-2, u1+2, v0-2, v1+2, h, 2.9, 3.2, C6, 31)
    Q = at(T, *W); [lathe(m, Q, ((z0, r), (z1-.08, r), (z1, r-.10)), lambda i, j: tint(MB[(j*2) % 5], .06), 24, cap=(0, 1), edge=lambda i, j: .8 if i == 1 else 0) for z0, z1, r in ((-.02, .40, 5.3), (.38, .85, 4.5), (.83, 1.35, 3.7))]; [lathe(m, Q, ((z, r), (z+.09, r)), GOLD2, 24, 'metal', cap=(0, 0)) for z, r in ((.14, 5.33), (.58, 4.53), (1.05, 3.73))]
    # 燈石：六角大晶體，金肋環抱
    R = lambda z, r, o=0: [Q @ V((r*math.cos(i*PI/3+o), r*math.sin(i*PI/3+o), z)) for i in range(6)]; m.loft([R(1.6, .5), R(4.4, 2.35), R(9.2, 2.6), R(12.4, 1.5), R(15.4, .05)], lambda i, j: tint(LAMPC[(i+j) % 4], .04), 'glow', smooth=False, cap=(1, 1)); [crystal(m, Q @ V((2.5*math.cos(a), 2.5*math.sin(a), 1.2)), .42+.1*(i % 2), 2.6+.9*(i % 3), (math.cos(a)*.38, math.sin(a)*.38, 1), LAMPC) for i, a in enumerate(k*P2/7+.3 for k in range(7))]
    for i in range(6): a = i*PI/3+PI/6; d = V((math.cos(a), math.sin(a), 0)); m.tube([Q @ (d*r+V((0, 0, z))) for r, z in ((3.4, 1.3), (3.7, 3.4), (3.2, 6.6), (3.35, 9.6), (2.3, 12.6), (.9, 14.6))], [.26, .22, .18, .17, .15, .06], GOLD, 7, 'metal'); [ball(m, Q @ (d*r+V((0, 0, z))), .30, GOLD2, 8, 'metal') for r, z in ((3.7, 3.4), (3.35, 9.6))]
    [lathe(m, Q, ((z, r), (z-.12, r+.12), (z+.12, r+.12), (z, r)), GOLD2, 24, 'metal', cap=(0, 0)) for z, r in ((3.4, 3.55), (9.6, 3.22))]; [l.append((Q @ V((r*math.cos(a), r*math.sin(a), z)), 3600, 'fire' if i == 0 and z < 4 else 'core')) for z, r in ((3.4, 5.4), (8.6, 5.0)) for i, a in enumerate(k*P2/5 for k in range(5))]
    # 地面嵌光：從燈石往六根柱子與四面放射
    for a in [math.atan2(y+18, x) for x in (-17, 17) for y in (-32, -18, -4)]+[PI/2, -PI/2]: G = at(Q, 0, 0, .012, a); L = 16.4 if abs(abs(a)-PI/2) > .1 else (19 if a > 0 else 24); flat(m, G, 5.5, L, -.16, .16, 0, GOLD2); flat(m, G, 5.7, L-.2, -.07, .07, .004, 'FFC04A', k='glow')
    [lathe(m, at(Q, 0, 0, .012), ((0, r+.16), (.004, r-.16)), GOLD2, 40, cap=(0, 0)) for r in (8.2, 13.6)]; [m.poly([at(Q, 0, 0, .02, a) @ V(p) for p in ((8.2, -.9, 0), (9.4, 0, 0), (8.2, .9, 0), (7.0, 0, 0))], LAMPC[0], 'glow') for a in (i*PI/3+PI/6 for i in range(6))]
    for i, x in enumerate((-17, 17)):
        for j, y in enumerate((-32, -18, -4)):
            P = at(T, x, y); box(m, P, (0, 0, .35), (3.1, 3.1, .7), MB[1], .12); lathe(m, P, ((.7, 1.36), (1.1, 1.2), (h*.5, 1.05), (h-2.2, 1.0), (h-1.6, 1.35), (h+.6, 1.7)), lambda i, j: tint(C6[j % 5], .07, 1.15), 12, edge=lambda i, j: .4 if j % 2 else 0); [lathe(m, P, ((z, r), (z-.02, r+.10), (z+.26, r+.10), (z+.24, r)), GOLD2, 12, 'metal', cap=(0, 0)) for z, r in ((1.0, 1.22), (5.4, 1.12), (h-2.3, 1.02))]
            for a in range(4): F = at(P, 0, 0, 0, a*PI/2) @ frame((0, -1.12, 0)); m.poly([F @ V((q*.30, -.02, 3.2+z)) for q, z in ((0, -1.4), (1, -.9), (1, .9), (0, 1.4), (-1, .9), (-1, -.9))], 'FFB040', 'glow'); [m.beam(F @ V((q[0]*.34, -.03, 3.2+q[1])), F @ V((q[2]*.34, -.03, 3.2+q[3])), .08, .08, GOLD, .01, up=UP(F)) for q in ((0, -1.5, 1, -.95), (1, -.95, 1, .95), (1, .95, 0, 1.5), (0, 1.5, -1, .95), (-1, .95, -1, -.95), (-1, -.95, 0, -1.5))]
            l.append((T @ V((x*.86, y, 3.2)), 900, 'warm')); A = P @ V((-(1 if x > 0 else -1)*1.1, 0, 13.2)); B = Q @ (V((x, y+18, 0)).normalized()*2.6+V((0, 0, 12.2))); [m.block(M.Translation(A.lerp(B, t)-V((0, 0, 1.6*math.sin(PI*t)))) @ (B-A).to_track_quat('X', 'Z').to_matrix().to_4x4() @ frame((0, 0, 0), 0, PI/2*(n % 2)), (.62, .10, .34), IRON2, .03, k='metal') for n, t in enumerate((k+.5)/26 for k in range(26))]
    for i in range(34): s = random.choice((-1, 1)); a = rnd(0, 1) < .6; x, y = (s*(u1-.2), rnd(v0+1, v1-1)) if a else (rnd(u0+1, u1-1), v0+.2); (crystal(m, T @ V((x, y, -.1)), rnd(.14, .30), rnd(.8, 2.4), (rnd(-.4, .4)-(s*.3 if a else 0), rnd(-.3, .3), 1), ('8A7CF0', 'B4A8FF', '6A5AD8')) if i % 2 else spike(m, T @ V((x, y, -.1)), rnd(.3, .6), rnd(.7, 2.6), C6, seed=80+i)); (l.append((T @ V((x*.94, y*.96, 1.6)), 300, 'cool')) if i % 6 == 1 else None)
    for i in range(34): spike(m, T @ V((rnd(u0+2, u1-2), rnd(v0+2, v1-2), h+2.2)), rnd(.3, .9), -rnd(1.6, 5.0), C6, seed=200+i)
def corek(k): return lambda T, l: well(T, l, FL[k]['h']+.8, k)
LIST1 = [('room0', room0), ('core0', core0), ('wheelhouse', wheelhouse), ('room1', room1), ('core1', corek(1)), ('room2', room2), ('core2', corek(2)), ('room3', room3), ('core3', corek(3)), ('pit', pit), ('lift', lift), ('lever', lever), ('chain', chainseg), ('gate', gate), ('slab', slab), ('scaf', scaf), ('cogA', lambda T, l: cog(T, .62, .16, 13)), ('cogB', lambda T, l: cog(T, .30, .14, 9, 'B8683A', 5))]
LIST2 = [('room4', room4), ('core4', corek(4)), ('room5', room5), ('core5', corek(5)), ('room6', room6), ('core6', corek(6)), ('shrine', rubble)]
for n, f in (LIST1 if PART == '1' else LIST2): big(m, n, f)
finish2(m, NAME, 2048, 24, 1.1 if PART == '1' else 3.0)
