"""房屋構件：窗、木架牆、斗拱、門、山牆、煙囪、石基、牆腳積雪。畫進 arch.m；煙囪口記在 SMOKE"""
from detail import *
m = None; SMOKE = []; CREAM = 'E3D2AC'; SILL = 'B5AEA0'; WARM = 'FFB648'
UP = lambda T: T.to_3x3() @ V((0, -1, 0))
def window(T, x, z, w=.9, h=1.15, shut=True, box_=False, arch=False, col=WARM):
    F = at(T, x, 0, z); m.poly([F @ V((a*w/2, -.02, b*h/2)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], col, 'glow')
    [box(m, F, (0, -.07, b*(h/2+.05)), (w+.34, .20, .13), WOOD[0], .025) for b in (-1, 1)]; [box(m, F, (a*(w/2+.04), -.07, 0), (.12, .18, h+.1), WOOD[0], .025) for a in (-1, 1)]; box(m, F, (0, -.05, 0), (.05, .07, h), WOOD[2], .01); [box(m, F, (0, -.05, b*h/6), (w, .07, .045), WOOD[2], .01) for b in (-1, 1)]; box(m, F, (0, -.14, -h/2-.14), (w+.44, .32, .09), SILL, .025)
    if shut:
        for a in (-1, 1): S = at(F, a*(w/2+.10), -.09, 0, a*.22); [box(m, S, (a*(.11+.105*i), 0, 0), (.10, .05, h+.02), ('2F5C9A', '294F88', '3768A8')[i], .010, jit=.004) for i in range(3)]; [box(m, S, (a*.215, -.035, b*h*.3), (.33, .025, .06), GOLD2, .008) for b in (-1, 1)]
    if box_:
        box(m, F, (0, -.32, -h/2-.24), (w+.1, .26, .22), WOOD[1], .02)
        for i in range(6): p = F @ V((-w/2+.08+i*(w-.1)/5.2, -.34+rnd(-.05, .05), -h/2-.08)); ball(m, p, .085, ('5E9A52', '4C8A6A')[i % 2], 5); ball(m, p+V((rnd(-.04, .04), 0, .08)), .05, ('F2D06B', 'E58A8A', '8FB7F0')[i % 3], 5)
def wood_wall(T, w, z0, z1, n, wins=(), skipx=(), brace=True, **wk):
    """木架牆：灰泥板、上下橫樑、立柱、斜撐；wins 是開窗的格子"""
    H = z1-z0; bw = w/n; box(m, T, (0, .12, z0+H/2), (w, .16, H), CREAM, 0, skip='YzZ'); [box(m, T, (0, -.06, z), (w+.26, .30, t), WOOD[0], .05, jit=.01) for z, t in ((z0+.12, .28), (z1-.10, .28))]
    for j in range(n+1): box(m, T, (-w/2+j*bw, -.05, z0+H/2), (.24, .27, H-.1), WOOD[1], .04, jit=.01, skip='zZ')
    for j in range(n):
        c = -w/2+(j+.5)*bw
        if j in skipx: continue
        if j in wins: window(T, c, z0+H*.54, min(.95, bw-.75), min(1.2, H-.95), **wk)
        elif brace: s = 1 if j < n/2 else -1; bar(m, T, (c-s*bw*.36, -.03, z0+.28), (c+s*bw*.36, -.03, z1-.26), .15, .17, WOOD[1], .03); rivets(m, T, [(c-s*bw*.36, -.13, z0+.32), (c+s*bw*.36, -.13, z1-.30)], .05, GOLD2)
def corbels(T, w, z, n):
    for j in range(n+1): x = -w/2+j*w/n; bar(m, T, (x, .10, z-.50), (x, -.34, z-.04), .14, .16, WOOD[0], .03); box(m, T, (x, -.36, z+.02), (.17, .22, .20), GOLD2, .03)
def door(T, w=1.25, h=2.25, lights=None, lamp_=1, arch=True, z=0):
    F = at(T, 0, 0, z); n = max(4, round(w/.24)); [box(m, F, (-w/2+w*(i+.5)/n, -.02, h/2), (w/n-.012, .10, h), WOOD[i % 3], .016, jit=.004) for i in range(n)]; [box(m, F, (0, -.09, q), (w*.94, .045, .12), IRON2, .012, k='metal') for q in (h*.2, h*.78)]; rivets(m, F, [(x, -.12, q) for q in (h*.2, h*.78) for x in (-w*.38, -w*.13, w*.13, w*.38)], .045, STEEL); ball(m, F @ V((w*.34, -.12, h*.48)), .06, GOLD, 6)
    for s in (-1, 1): [box(m, F, (s*(w/2+.17), -.08, h*(q+.5)/4), (.34-.05*(q % 2), .42, h/4-.02), ROCK[(q+1) % 5], .05, jit=.015) for q in range(4)]
    k = 7 if arch else 0
    for i in range(k): a = PI*(i+.5)/k; box(m, F, ((w/2+.12)*math.cos(a), -.08, h-.04+.42*math.sin(a)), (.44, .44, .30), ROCK[i % 5] if i != k//2 else GOLD, .05, ry=-a+PI/2, jit=.012)
    if arch: box(m, F, (0, .0, h+.12), (w*.95, .12, .36), WOOD[0], .02)
    else: box(m, F, (0, -.10, h+.12), (w+.8, .44, .28), WOOD[0], .05)
    for q in range(max(1, round(z/.18))) if z else (0,): box(m, F, (0, -.42-.34*q, -.10-.18*q), (w+.75+.3*q, .75, .20), SILL, .04, jit=.01)
    if lights is not None:
        for s in ((-1, 1) if lamp_ > 1 else (1,)): x = s*(w/2+.62); iron(m, [F @ V((x, .02, h+.12)), F @ V((x, -.30, h+.22)), F @ V((x, -.38, h+.05))], .02, 5); lampion(m, at(F, x, -.38, h-.32), .62, False); lights.append((F @ V((x, -.44, h-.32)), 60))
def gable(T, X, ze, zr, pw=1.3, n=5, wn=True, sg=1):
    """山牆：灰泥三角加木架與圓窗。T 的 -Y 朝外，X 是屋簷半寬"""
    xs = [-X+2*X*i/12 for i in range(13)]; Z = lambda x: ze+(zr-ze)*max(0, 1-abs(x)/X)**pw; m.loft([[T @ V((x, .06, ze-.05)) for x in xs], [T @ V((x, .06, max(ze, Z(x)+.02))) for x in xs]], CREAM, cap=(0, 0), close=False); H = zr-ze
    for t in ((.05, .42) if H > 2.6 else (.05,)): xw = X*(1-t**(1/pw)) if t > .1 else X*.93; box(m, T, (0, -.05, ze+H*t), (xw*2, .24, .22), WOOD[0], .04)
    box(m, T, (0, -.04, ze+H*.42), (.20, .22, H*.80), WOOD[1], .04); [bar(m, T, (s*X*.55, -.03, ze+.10), (s*.10, -.03, ze+H*.46), .15, .17, WOOD[1], .03) for s in (-1, 1)]
    if wn: F = at(T, 0, -.10, ze+H*.52); R = min(.42, H*.13); m.poly([F @ V((R*math.cos(a), -.06, R*math.sin(a))) for a in (i*PI/5 for i in range(10))], WARM, 'glow'); [m.beam(F @ V((R*math.cos(a), -.08, R*math.sin(a))), F @ V((R*math.cos(a+PI/5), -.08, R*math.sin(a+PI/5))), .14, .12, GOLD, .02, up=UP(T)) for a in (i*PI/5 for i in range(10))]; [bar(m, F, (-R*math.cos(a), -.08, -R*math.sin(a)), (R*math.cos(a), -.08, R*math.sin(a)), .04, .04, GOLD2, 0) for a in (0, PI/3, 2*PI/3)]
def chimney(T, x, y, z0, z1, w=.85):
    n = max(3, round((z1-z0)/.42)); H = (z1-z0)/n
    for q in range(n): k = 1.12-.12*q/n; [box(m, T, (x+a*w*.25*k, y+b*w*.25*k, z0+H*(q+.5)), (w*.5*k-.01, w*.5*k-.01, H-.015), ROCK[(q*3+a+b*2) % 5], .035, jit=.018) for a in (-1, 1) for b in (-1, 1)]
    box(m, T, (x, y, z1+.08), (w*1.28, w*1.28, .18), SILL, .04); [box(m, T, (x+a*w*.36, y+b*w*.36, z1+.30), (.16, .16, .30), ROCK[1], .03) for a in (-1, 1) for b in (-1, 1)]; box(m, T, (x, y, z1+.50), (w*1.12, w*1.12, .12), ROCK[2], .03); snowcap(m, T, x, y, z1+.56, w*.52, w*.52, .16); SMOKE.append((x, y, z1+.7))
def base(T, W, D, h, rows, cut=()):
    """石牆基座四面；cut 是正面留給門的開口半寬"""
    for i, (rz, w, d) in enumerate(((0, W, D), (PI/2, D, W), (PI, W, D), (-PI/2, D, W))):
        F = T @ frame((0, 0, 0), rz) @ frame((0, -d/2, 0))
        if i == 0 and cut: g = cut; [wallstones(m, F @ frame((s*(w/2+g)/2, 0, 0)), w/2-g, 0, h, rows, .5, .12, lo=.55, hi=1.15, ch=.06) for s in (-1, 1)]
        else: wallstones(m, F, w, 0, h, rows, .5, .12, lo=.55, hi=1.15, ch=.06)
    for a in (-1, 1):
        for b in (-1, 1): k = max(2, round(h/.5)); [box(m, T, (a*W/2, b*D/2, h*(q+.5)/k), (.62-.08*(q % 2), .54+.08*(q % 2), h/k-.02), SILL if q % 2 else ROCK[1], .06, jit=.02, skip='z') for q in range(k)]
def skirt(T, W, D, seed=0, back=0):
    """牆腳積雪與散石"""
    for i in range(int((W+D)*1.1)): a = rnd(0, 1); s = random.choice((-1, 1)); x, y = (rnd(-W/2, W/2), s*(D/2+.25)) if a < W/(W+D) else (s*(W/2+.25), rnd(-D/2, D/2)); snowcap(m, T, x, y, 0, rnd(.4, .95), rnd(.3, .6), rnd(.14, .34)) if not (y < -D/2 and abs(x) < 1.3 or y > D/2 and abs(x) < back) else None

def warp(fn, lx=0, ly=0, tw=0, sag=0, wob=.0):
    """整棟歪、扭、屋脊下陷；1.6 公尺以下不動，門與碰撞範圍不受影響"""
    def f(T, l):
        n = len(m.v); X = T.translation.x; fn(T, l)
        def Q(p):
            x, y, z = p[0]-X, p[1], p[2]; k = max(0, z-1.6); q = min(1, k/2); a = tw*k; x, y = x*math.cos(a)-y*math.sin(a), x*math.sin(a)+y*math.cos(a)
            return (X+x+lx*k+wob*q*math.sin(z*.85+1), y+ly*k+wob*.6*q*math.cos(z*.7), z-sag*q*math.exp(-(x*x+y*y)/9)*min(1, z/8))
        m.v[n:] = [Q(p) for p in m.v[n:]]; l[:] = [(V(Q(p)), w) for p, w in l]; SMOKE[:] = [tuple(a-b for a, b in zip(Q((x+X, y, z)), (X, 0, 0))) for x, y, z in SMOKE]
    return f
def farhouse(T, x, y, W, D, zs, ZE, ZR, cross, cols, pl, pw=1.2, wood=None):
    """遠景版房屋：石底、木架、分格屋頂與成片積雪；約一千面，五十公尺外換上"""
    wd = wood or WOOD; P = at(T, x, y); box(m, P, (0, 0, zs/2), (W+.1, D+.1, zs), '8F8A82', .05, skip='z'); box(m, P, (0, 0, (zs+ZE)/2), (W+.35, D+.35, ZE-zs), pl, 0, skip='zZ')
    for rz, w, d in ((0, W, D), (PI/2, D, W), (PI, W, D), (-PI/2, D, W)):
        F = P @ frame((0, 0, 0), rz) @ frame((0, -d/2-.17, 0)); [box(m, F, (0, -.03, z), (w+.5, .2, .26), wd[0], 0) for z in ({zs, ZE-.1, zs+(ZE-zs)/2} if ZE-zs > 3.2 else {zs, ZE-.1})]; n = max(2, round(w/1.7)); fl = 2 if ZE-zs > 3.2 else 1; H = (ZE-zs)/fl
        for i in range(n+1): box(m, F, (-w/2+w*i/n, -.03, (zs+ZE)/2), (.22, .2, ZE-zs), wd[1], 0, skip='zZ')
        for k in range(fl):
            for i in range(n):
                c = -w/2+w*(i+.5)/n; z = zs+H*(k+.5)
                if (i+k) % 2 == 0 or n < 3: m.poly([F @ V((c+a, -.02, z+b)) for a, b in ((-.40, -.5), (.40, -.5), (.40, .45), (-.40, .45))], WARM, 'glow'); [box(m, F, (c+a, -.05, z), (.09, .1, 1.0), wd[2], 0, skip='zZ') for a in (-.42, 0, .42)]; box(m, F, (c, -.06, z-.55), (1.05, .16, .10), wd[2], 0)
                else: bar(m, F, (c-w/n*.38, -.02, z-H*.36), (c+w/n*.38, -.02, z+H*.36), .15, .16, wd[1], 0)
        if zs > 1.8: [m.poly([F @ V((q+a, .10, zs*.55+b)) for a, b in ((-.28, -.5), (.28, -.5), (.28, .5), (-.28, .5))], WARM, 'glow') for q in (-w*.3, w*.3)]
    if ZR-ZE < .5: return
    R = P @ frame((0, 0, 0), PI/2) if cross else P; a, b = ((D, W) if cross else (W, D)); X, L = a/2+.95, b/2+.85; ph = rnd(0, 6); nt, ny = 8, max(5, round(L*1.6)); Z = lambda t, yy: ZE-.15+.35*(yy/L)**2*.5+(ZR-ZE+.15+.35*(yy/L)**2)*max(0, 1-t)**pw
    for sg in (-1, 1):
        for i in range(nt):
            for j in range(ny):
                t0, t1 = 1-i/nt, 1-(i+1)/nt; y0, y1 = -L+2*L*j/ny, -L+2*L*(j+1)/ny; sn = math.sin(y0*1.15+sg*2.1+ph)+math.sin(i*.9+ph*1.7+y0*.45) > 1.15; c = tint(SNOW if sn else cols[(i*3+j*5+(j*j) % 3) % len(cols)], .10); q = [R @ V((sg*X*t, yy, Z(t, yy)+dz)) for t, yy, dz in ((t0, y0, .06), (t0, y1, .06), (t1, y1, 0), (t1, y0, 0))]; m.poly(q if sg > 0 else q[::-1], c); m.poly((q if sg < 0 else q[::-1]), wd[2])
    for e in (-1, 1):
        G = lambda x, z: R @ V((x, e*(b/2+.2), z)); q = [G(-X*t, Z(t, L)-.12) for t in (.95, .75, .5, .25, 0)]+[G(X*t, Z(t, L)-.12) for t in (.25, .5, .75, .95)]; m.poly(q if e > 0 else q[::-1], pl); K = R @ frame((0, 0, 0), 0 if e < 0 else PI) @ frame((0, -b/2-.24, 0)); box(m, K, (0, 0, (ZE+ZR)/2-.4), (.2, .16, (ZR-ZE)*.8), wd[1], 0); [bar(m, K, (s*X*.55, 0, ZE+.05), (s*.1, 0, ZE+(ZR-ZE)*.45), .15, .14, wd[1], 0) for s in (-1, 1)]; box(m, K, (0, 0, ZE+(ZR-ZE)*.38), (X*(1-.38**(1/pw))*1.9, .16, .2), wd[0], 0)
        Y = lambda t: R @ V((0, e*L, 0)); [m.beam(R @ V((s*X*t0, e*L, Z(t0, L)+.02)), R @ V((s*X*t1, e*L, Z(t1, L)+.02)), .18, .34, wd[0], 0, up=R.to_3x3() @ V((0, 0, 1))) for s in (-1, 1) for t0, t1 in ((1.0, .72), (.72, .42), (.42, 0))]
    m.beam(R @ V((0, -L, ZR+.1)), R @ V((0, L, ZR+.1)), .30, .26, wd[0], 0)
def farcone(T, x, y, r, z0, z1, cols, wall='948D83'):
    P = at(T, x, y); lathe(m, P, ((0, r+.2), (z0*.35, r+.05), (z0-1.4, r*.96)), lambda i, j: tint(wall, .07), 10); lathe(m, P, ((z0-1.4, r*1.05), (z0, r*1.05)), lambda i, j: tint(CREAM if j % 2 else WOOD[1], .05), 12, cap=(0, 0)); [m.poly([P @ frame((0, 0, 0), a) @ V((p, -r*1.06, z0-.7+q)) for p, q in ((-.28, -.4), (.28, -.4), (.28, .4), (-.28, .4))], WARM, 'glow') for a in (i*PI/3+PI/12 for i in range(6))]
    n = 10; f = lambda t: ((r+.7)*(1-t)**1.35+.02, z0+(z1-z0)*t); m.loft([[P @ V((f(t)[0]*math.cos(a), f(t)[0]*math.sin(a), f(t)[1])) for a in (i*2*PI/n for i in range(n))] for t in (0, .15, .3, .45, .6, .8, 1)], lambda i, j: tint(SNOW if (i*3+j*7) % 11 == 0 else cols[(i*2+j*3) % len(cols)], .08), smooth=False)
