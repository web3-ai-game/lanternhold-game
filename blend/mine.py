"""礦坑：木樑洞口、彎曲礦道、兩個礦室，發光礦脈、軌道、礦車、燈。座標直接用地圖的 x、n；通道形狀讀 map.json 的 cave，跟碰撞同一份"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from detail import *
import bmesh
random.seed(61); reset(); h = Mesh('mine'); lights = []; C = WORLD['cave']['segs']
def near(x, n):
    d, top = 9, 0; wt = 0
    for a, b, r, t in C:
        dx, dn = b[0]-a[0], b[1]-a[1]; q = min(1, max(0, ((x-a[0])*dx+(n-a[1])*dn)/(dx*dx+dn*dn or 1))); e = math.hypot(x-a[0]-dx*q, n-a[1]-dn*q)-r-.45; k = max(0, .8-e/r) if e < 0 else 0; d = min(d, e)
        if e < 0: u = 1-(1+e/(r+.45))**2.6; top = max(top, (t+.5)*max(.0, u)**.42)
    return d, top
# 平面格點：裡面的格子出地板與頂，邊緣接起來就是洞壁
st = .7; X0, N0 = 100, -38; nx, nn = int(80/st), int(66/st); top, idx, idf = {}, {}, {}; D_ = {}
for i in range(nx+1):
    for j in range(nn+1):
        x, n = X0+i*st, N0+j*st; d, t = near(x, n)
        if d < 0 and x > 104.6: D_[(i, j)] = (d, t)
def V3(i, j, up):
    key = (i, j, up)
    if key not in idx: d, t = D_[(i, j)]; x, n = X0+i*st, N0+j*st; j_ = N.noise(V((x*.8, n*.8, 2*up)))*.35; k = N.noise(V((x*.45, n*.45, 5)))*.55; z = max(.0, t+k*min(1, t/3)) if up else N.noise(V((x*.7, n*.7, 0)))*.05-.02; idx[key] = h.pts([(x+j_*up, n+N.noise(V((n*.8, x*.8, 3)))*.35*up, z)])
    return idx[key]
for i in range(nx):
    for j in range(nn):
        q = [(i, j), (i+1, j), (i+1, j+1), (i, j+1)]
        if all(k in D_ for k in q):
            for up in (0, 1):
                v = [V3(a, b, up) for a, b in q]; v = v[::-1] if up else v; x, n = X0+(i+.5)*st, N0+(j+.5)*st; c = tint(('5A534A', '6A6156', '776C5D')[min(2, int((N.noise(V((x*.35, n*.35, 9)))+.6)*2.4))] if not up else ('4F5464', '5B6070', '666A78', '6C6A70')[int((N.noise(V((x*.3, n*.3, 7)))+1)*1.99)], .05); P_ = [V(h.v[a]) for a in v]; nm = (P_[1]-P_[0]).cross(P_[2]-P_[0]); ax = max(range(3), key=lambda a: abs(nm[a])); uv = [[(p[a]/2) for a in range(3) if a != ax] for p in P_]
                for t in ((0, 1, 2), (0, 2, 3)): h.face([v[a] for a in t], c, [uv[a] for a in t], .12 if up else 0, 'main', not up)
# 邊界：頂與地板之間補牆
E_ = {}
for i in range(nx):
    for j in range(nn):
        q = [(i, j), (i+1, j), (i+1, j+1), (i, j+1)]
        if all(k in D_ for k in q):
            for a in range(4): e = (q[a], q[(a+1) % 4]); E_[e] = E_.get(e, 0)+1
for (a, b), _ in E_.items():
    if (b, a) not in E_ and not (X0+a[0]*st < 105.6 and X0+b[0]*st < 105.6): h.face([V3(*b, 0), V3(*a, 0), V3(*a, 1), V3(*b, 1)], tint('565B6A', .1), [(0, 0), (st/2, 0), (st/2, .5), (0, .5)], 0)
# 岩塊貼著洞壁堆疊：腳下大、往上小；頂上垂鐘乳石，地面散碎石。凸出量不超過通道半徑外的 0.45 公尺，不會擋路
RK = ('5B6070', '666A78', '737684', '4F5464', '6E6A70'); E2 = [(a, b) for a, b in E_ if (b, a) not in E_ and X0+a[0]*st > 107.5]
for q, (a, b) in enumerate(E2):
    ax, an, bx, bn = X0+a[0]*st, N0+a[1]*st, X0+b[0]*st, N0+b[1]*st; mx, mn = (ax+bx)/2, (an+bn)/2; g = [near(mx+.3, mn)[0]-near(mx-.3, mn)[0], near(mx, mn+.3)[0]-near(mx, mn-.3)[0]]; L_ = math.hypot(*g) or 1; ox, on = g[0]/L_, g[1]/L_; ya = math.atan2(on, ox); d0, tp = near(mx, mn); out_ = -d0
    if q % 2 == 0: w = rnd(1.1, 1.9); H_ = rnd(.8, 1.8); h.block(frame((mx+ox*(out_+w*.30), mn+on*(out_+w*.30), H_*.40), ya+rnd(-.4, .4), rnd(-.12, .12), rnd(-.12, .12)), (w, rnd(1.2, 2.1), H_), RK[q % 5], .20, .10)
    if q % 3 == 0: w = rnd(1.0, 1.6); z = rnd(1.6, 2.7); h.block(frame((mx+ox*(out_+w*.34), mn+on*(out_+w*.34), z), ya+rnd(-.5, .5), rnd(-.2, .2), rnd(-.25, .1)), (w, rnd(1.2, 2.0), rnd(1.0, 1.7)), RK[(q+2) % 5], .20, .10)
random.seed(77)
for cx, cn, R, tp in ((162, 12.5, 10.5, 9.5), (150.5, -23.5, 7, 7)):
    for i in range(int(R*2.4)):
        a = rnd(0, 6.28); r = R*math.sqrt(rnd(.12, 1)); x, n = cx+r*math.cos(a), cn+r*math.sin(a); d, t = near(x, n)
        if d > -1: continue
        L_ = rnd(.9, 2.6); r0 = rnd(.22, .48); sx, sn = rnd(-.2, .2), rnd(-.2, .2); h.loft([[V((x+sx*q+math.cos(k*PI/3+a)*r0*s*(1+.2*math.sin(k*2+a)), n+sn*q+math.sin(k*PI/3+a)*r0*s, t+.35-(L_+.35)*q)) for k in range(6)] for q, s in ((0, 1.9), (.22, 1), (.6, .55), (1, .04))], lambda i_, j: tint(RK[(j+i) % 5], .08, 1.0-.12*i_), smooth=False, edge=lambda i_, j: .3)
    for i in range(int(R*3.2)):
        a = rnd(0, 6.28); r = R*math.sqrt(rnd(.55, 1)); s = rnd(.14, .42); x, n = cx+r*math.cos(a), cn+r*math.sin(a)
        if near(x, n)[0] < -.3: h.block(frame((x, n, s*.22), rnd(0, 3), rnd(-.3, .3), rnd(-.3, .3)), (s*1.4, s*1.1, s), RK[i % 5], s*.22, s*.12)
def lamp(p, pw=120): p = V(p); h.loft([ring(p+V((0, 0, q)), r, r, 6) for q, r in ((-.2, .14), (0, .17), (.2, .14))], 'FFB648', 'glow'); h.loft([ring(p+V((0, 0, q)), r, r, 6) for q, r in ((.18, .20), (.24, .21), (.42, .03))], GOLD2, smooth=False); lights.append((p, pw*2.2))
def prop(p, yaw, w, H, lit): 
    T = frame((*p, 0), yaw)      # 本地 X 沿通道
    for s in (-1, 1): h.block(T @ frame((0, s*w, H/2), 0, s*.05), (.36, .36, H), WOOD[0], .06, .015); h.beam(T @ V((0, s*w, H*.72)), T @ V((0, s*(w-.8), H-.1)), .2, .2, WOOD[1], .04, up=T.to_3x3() @ V((1, 0, 0)))
    h.block(T @ frame((0, 0, H)), (.44, 2*w+.7, .42), WOOD[0], .07, .015)
    if lit: lamp(T @ V((0, .7, H-.62))); h.beam(T @ V((0, .7, H-.3)), T @ V((0, .7, H-.1)), .03, .03, STEEL3, 0)
for a, b, r, t in (C[0], C[1], C[2], C[4]):
    L = math.hypot(b[0]-a[0], b[1]-a[1]); y = math.atan2(b[1]-a[1], b[0]-a[0]); m = max(1, int(L/5.5))
    for i in range(m): k = (i+.6)/m; x = a[0]+(b[0]-a[0])*k; prop((x, a[1]+(b[1]-a[1])*k), y, r-.42, t*.74, i % 2 == 0) if x > 107 else None
# 軌道
pth = [(98, -3), (126, -3), (144, 6), (156, 10)]
for a, b in zip(pth, pth[1:]):
    a, b = V((*a, 0)), V((*b, 0)); d = (b-a).normalized(); s_ = V((-d.y, d.x, 0)); L = (b-a).length; [h.beam(a+s_*s*.45+V((0, 0, .13)), b+s_*s*.45+V((0, 0, .13)), .08, .10, STEEL3, .02) for s in (-1, 1)]; [h.beam(a+d*(i*.8)-s_*.75+V((0, 0, .05)), a+d*(i*.8)+s_*.75+V((0, 0, .05)), .2, .08, WOOD[i % 3], .02) for i in range(int(L/.8)+1)]
def cart(x, n, y):
    T = frame((x, n, 0), y); h.loft([[T @ V((a*u, b*v, z)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z, u, v in ((.42, .62, .42), (1.15, .92, .62), (1.15, .82, .52), (.95, .78, .48))], WOOD[1], cap=(1, 1), smooth=False); [h.loft([[T @ V((a*u, b*v, z+dz)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for dz in (-.06, .06)], STEEL3, cap=(0, 0), smooth=False) for z, u, v in ((.5, .67, .47), (1.12, .95, .65))]
    for a in (-1, 1):
        for b in (-1, 1): h.loft([[T @ V((a*.42+.22*math.cos(q), b*(.42+d), .36+.22*math.sin(q))) for q in (i*PI/5 for i in range(10))] for d in (0, .08)], STEEL3, smooth=False)
    for i in range(7): p = T @ V((rnd(-.55, .55), rnd(-.32, .32), rnd(1.0, 1.25))); h.block(frame(p, rnd(0, 3), rnd(0, 3)), (.32, .28, .26), random.choice(('7FD4F0', ROCK[2], ROCK[3])), .06)
cart(153, 9.4, .4)
def ore(x, n, s, col, e=.7):
    for i in range(7): a = rnd(0, 6.28); d = V((math.cos(a)*rnd(.2, .7), math.sin(a)*rnd(.2, .7), 1)).normalized(); b = V((x+rnd(-.5, .5)*s, n+rnd(-.5, .5)*s, -.1)); L = rnd(.6, 1.5)*s; r = rnd(.12, .22)*s; m, _ = look(b, b+d*L, (0, 1, 0)); P = lambda t, q: [m @ V((t*L-L/2, q*math.cos(k*PI/3), q*math.sin(k*PI/3))) for k in range(6)]; h.loft([P(0, r), P(.72, r*.9), P(1, .01)], lambda i_, j: tint(col, .12), 'glow' if i % 2 == 0 else 'main', smooth=False, edge=lambda i_, j: .5)
    h.block(frame((x, n, .1), rnd(0, 3)), (1.3*s, 1.1*s, .6*s), ROCK[2], .2, .08); lights.append(((x, n, 1.0), 90))
for x, n, s, c in ((168, 20, 1.3, '6FD8FF'), (153, 19, 1.1, 'FFC45A'), (171, 8, 1.4, '6FD8FF'), (160.5, 22, .9, 'C9A0FF'), (157, 3.6, .8, 'FFC45A'), (145.5, -27, 1.1, '6FD8FF'), (156, -26, 1.2, 'C9A0FF'), (151, -30, .9, 'FFC45A'), (132, 3.4, .55, '6FD8FF')): ore(x, n, s, c)
[lamp((x, n, z), 260) for x, n, z in ((162, 12.5, 5.6), (150.5, -23.5, 4.2))]
for x, n, z, H in ((162, 12.5, 6, 3.2), (150.5, -23.5, 4.6, 2.2)): h.beam((x, n, z), (x, n, z+H), .05, .05, STEEL3, 0)
# 洞口：大木門框、石砌翼牆、屋簷、旗
X, Nn = 105.4, -3; T = frame((X, Nn, 0), -PI/2)      # -Y 朝外（西）
for s in (-1, 1): h.block(T @ frame((s*2.95, 0, 2.5)), (.75, .8, 5.0), WOOD[0], .10, .02); h.block(T @ frame((s*2.95, -.02, .5)), (1.15, 1.2, 1.1), ROCK[1], .12, .02); [h.block(T @ frame((s*2.95, -.02, z)), (.86, .92, .20), GOLD2, .04) for z in (1.35, 4.0)]; h.beam(T @ V((s*2.9, -.05, 3.4)), T @ V((s*1.4, -.05, 4.75)), .36, .4, WOOD[1], .07, up=(1, 0, 0)); [h.block(T @ frame((s*(4.0+1.05*q), .35+.45*q, (5.4-1.15*q)/2)), (1.35, 1.6, 5.4-1.15*q), ROCK[q], .2, .06, 'z') for q in range(4)]; lamp(T @ V((s*2.3, -.75, 3.35)), 170); h.beam(T @ V((s*2.9, -.75, 3.85)), T @ V((s*2.2, -.75, 3.85)), .1, .1, WOOD[1], .02)
h.block(T @ frame((0, 0, 5.15)), (7.6, .95, .75), WOOD[0], .12, .02); h.block(T @ frame((0, -.55, 5.15)), (1.0, .2, 1.0), GOLD, .12); h.block(T @ frame((0, -.68, 5.15), 0, 0, PI/4), (.42, .12, .42), BLUE2, .05); [h.block(T @ frame((-3.4+1.36*q, .5+.1*(q % 2), 6.0+.25*(q % 2))), (1.5, 2.2, 1.3), ROCK[q % 5], .22, .08) for q in range(6)]; [drift(h, X+.5, Nn-3+1.5*q, 6.7, 1.0, .9, .4, 8) for q in range(5)]
o = h.done(sharp=42); bake(o, 'mine', 2048, 20, near=.6, far=3.5, lights=lights); out([o], 'mine')
