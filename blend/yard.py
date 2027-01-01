"""要塞場地：雪地、石板廣場、後方城牆與雙塔大門、火盆、旗杆、工單箱、武器架、柵欄"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from detail import lamp
from kit import *
random.seed(12); reset(); g = Mesh('yard_ground'); w = Mesh('yard_props'); lights = []
def road(x, n):    # 1＝石板路，0＝雪
    d = math.hypot((x-1)/12.0, (n+.5)/12.0); k = 1-d; gate = 1-abs(x-9)/2.7 if 4 < n < 23 else -1; door = 1-abs(x+7.5)/2.8 if 0 < n < 5 else -1; south = 1-abs(x-.4)/2.6 if n < -6 else -1; mine = 1-abs(n+2-(x-10)*.05)/2.1 if x > 9 else -1; west = 1-abs(n+1.7)/2.0 if x < -9 else -1
    return max(k*3.2, gate*1.3, door*1.3, south*1.3, mine*1.2, west*1.2)+N.noise(V((x*.5, n*.5, 0)))*.55
st = .55; X0, X1, Y0, Y1 = -34, 34, -26, 24; nx, ny = int((X1-X0)/st), int((Y1-Y0)/st); base = g.pts([V((X0+i*st, Y0+j*st, G(X0+i*st, Y0+j*st)+(N.noise(V((i*.3, j*.3, 0)))*.04-.02)-.07*min(1, max(0, road(X0+i*st, Y0+j*st)*3)))) for i in range(nx+1) for j in range(ny+1)])
for i in range(nx):
    for j in range(ny):
        a = base+i*(ny+1)+j; q = [a, a+ny+1, a+ny+2, a+1]; x, n = X0+(i+.5)*st, Y0+(j+.5)*st; r = road(x, n); n1 = N.noise(V((x*.18, n*.18, 3))); snow = V(tint(SNOW if n1 > -.1 else SNOW2, .03)); mud = V(tint('7A6A58' if n1 > 0 else '6B5D50', .07)); t = min(1, max(0, (r+.32)*2.6)); g.face(q, tuple(snow.lerp(mud, t)), [(g.v[z][0]/2, g.v[z][1]/2) for z in q], 0, 'main', True)
# 石板：抖動格點切出不規則厚石
def slab(q, dark=0):
    c = V((sum(p[0] for p in q)/4, sum(p[1] for p in q)/4)); r = road(c.x, c.y)
    if r < .10 or (r < .45 and rnd(0, 1) < .35) or not (-33.6 < c.x < 33.6 and -25.6 < c.y < 23.6): return
    z = G(c.x, c.y)+.02+rnd(0, .035); col = tint(random.choice(('9A948A', 'A8A196', '8A8681', '9C907E', '8E9196') if not dark else ('6F7480', '7A7F8A')), .10); o, inn = [], []
    for p in q: v = V(p)-c; o.append(c+v*.965); inn.append(c+v*.84)
    n = w.pts([(p.x, p.y, z-.05) for p in o]+[(p.x, p.y, z+rnd(.0, .02)) for p in o]+[(p.x, p.y, z+.045) for p in inn]); f2 = lambda k: (w.v[n+k][0]/2, w.v[n+k][1]/2); w.face([n+8, n+9, n+10, n+11], col, [f2(k) for k in (8, 9, 10, 11)], 0)
    for a in range(4): b = (a+1) % 4; w.face([n+4+a, n+4+b, n+8+b, n+8+a], col, [f2(k) for k in (4+a, 4+b, 8+b, 8+a)], .55); w.face([n+a, n+b, n+4+b, n+4+a], col, [f2(k) for k in (4+a, 4+b, 4+b, 4+a)], 0)
# 廣場：一圈圈環形石板，中央六角徽；路：抖動方石
cc = V((1, -.5)); RR = [1.5, 2.55, 3.6, 4.0, 5.1, 6.2, 7.3, 7.7, 8.8, 9.9, 11.0, 12.0]
for k in range(len(RR)-1):
    r0, r1 = RR[k], RR[k+1]; thin = r1-r0 < .6; n = max(6, int(2*PI*r1/(1.35 if not thin else .8))); of = rnd(0, 1); As = [2*PI*(i+of+rnd(-.13, .13))/n for i in range(n)]+[0]; As[n] = As[0]+2*PI
    for i in range(n): a, b = As[i], As[i+1]; slab([(cc.x+r*math.cos(t), cc.y+r*math.sin(t)) for r, t in ((r0, a), (r1, a), (r1, b), (r0, b))], thin)
for i in range(6): a, b = PI/3*i, PI/3*(i+1); slab([(cc.x+r*math.cos(t), cc.y+r*math.sin(t)) for r, t in ((.55, a), (1.48, a), (1.48, b), (.55, b))], i % 2)
hxr = lambda R, z: [V((cc.x+R*math.sin(PI/3*i), cc.y+R*math.cos(PI/3*i), z)) for i in range(6)]
w.poly(hxr(.56, .055)[::-1], '5C6270', edge=.1)
for R0, R1 in ((.54, .44), (.20, .05)): w.loft([hxr(R0+.01, .04), hxr(R0, .075), hxr(R1, .075), hxr(R1-.01, .04)], BRONZE, 'metal', cap=(0, 0), smooth=False, edge=lambda i, j: .5 if i != 1 else 0)
for i in range(6): a = PI/3*i; w.beam((cc.x+.18*math.sin(a), cc.y+.18*math.cos(a), .058), (cc.x+.45*math.sin(a), cc.y+.45*math.cos(a), .058), .05, .03, BRONZE, .01)
cs = 1.05; P_ = {}; pt = lambda i, j: P_.setdefault((i, j), (i*cs+rnd(-.2, .2), j*cs*.9+rnd(-.17, .17)))
for i in range(-32, 32):
    for j in range(-28, 26):
        q = [pt(i, j), pt(i+1, j), pt(i+1, j+1), pt(i, j+1)]
        if min(math.hypot(p[0]-cc.x, p[1]-cc.y) for p in q) > 11.7: slab(q)
def B(p, d, c, ch=.04, rz=0, **k): w.block(frame(p, rz), d, c, ch, **k)
# 城牆：厚石、垛口、扶壁、積雪；大門在 x=9
WN = 21.2; HW = 5.4; gx = 9.0; go = 2.35
for a, b in ((-34, gx-go-3.0), (gx+go+3.0, 34)):
    L = b-a; T = frame(((a+b)/2, WN, 0)); wallstones(w, T, L, 0, HW, 7, .8, .45, lo=1.1, hi=2.3, ch=.09); wallstones(w, frame(((a+b)/2, WN+.75, 0), PI), L, 0, HW, 5, .8, .45, lo=1.5, hi=2.7, ch=.09); w.block(T @ frame((0, .2, HW+.12)), (L, 2.0, .34), 'B5AEA0', .08, .01); x = a+.7
    while x < b-.4: B((x, WN-.45, HW+.80), (1.15, .62, 1.1), random.choice(ROCK), .10, jit=.03, skip='z'); B((x, WN-.45, HW+1.40), (1.30, .78, .18), 'B5AEA0', .05); drift(w, x, WN-.45, HW+1.47, .55, .33, .16, 7); x += 2.05
    x = a+4
    while x < b-2:
        for q in range(4): B((x, WN-.35-.10*(4-q), HW/4*(q+.5)-.2), (1.7-.10*q, 1.2, HW/4-.03), ROCK[(q+int(x)) % 5], .10, jit=.03, skip='Yz')
        B((x, WN-.42, HW-.25), (1.8, 1.2, .26), 'B5AEA0', .07); banner(w, frame((x, WN-1.50, HW-.55)), 1.15, 2.7) if int(x) % 2 == 0 or 1 else None; x += 8.6
    x = a
    while x < b: drift(w, x+rnd(-.3, .3), WN-.55, 0, rnd(1.2, 2.2), rnd(.5, .9), rnd(.35, .75)); x += rnd(1.6, 3.2)
def tower(cx, cy, s, H, roofh):
    for rz in range(4): T = frame((cx, cy, 0)) @ frame((0, 0, 0), rz*PI/2) @ frame((0, -s/2, 0)); wallstones(w, T, s, 0, H, int(H/.82), .6, .30, lo=.9, hi=1.7, ch=.09)
    for a in (-1, 1):
        for b in (-1, 1):
            for q in range(int(H/1.0)): B((cx+a*s/2, cy+b*s/2, q+.5), (.92-(q % 2)*.12, .92-(q % 2)*.12, .97), 'A39C8F' if q % 2 else 'B5AEA0', .10, jit=.02, skip='z')
            B((cx+a*(s/2+.12), cy+b*(s/2+.12), H+1.25), (.42, .42, 2.0), WOOD[0], .07)
    B((cx, cy, H+.12), (s+1.2, s+1.2, .40), 'B5AEA0', .10); B((cx, cy, H+2.3), (s+.9, s+.9, .34), WOOD[0], .08); B((cx, cy, H+1.3), (s-.5, s-.5, 1.9), '3A2C28', 0)
    for rz in range(4): T = frame((cx, cy, H)) @ frame((0, 0, 0), rz*PI/2); w.block(T @ frame((0, -s/2-.15, .72)), (s, .20, .75), WOOD[1], .05, .01); w.poly([T @ V((x, -s/2+.22, z)) for x, z in ((-s*.32, 1.1), (s*.32, 1.1), (s*.32, 2.0), (-s*.32, 2.0))], 'FFA840', 'glow'); w.block(T @ frame((0, -s/2-.02, 1.6)), (.18, .2, 1.2), WOOD[0], .03)
    # 四坡屋頂
    e, zb = s/2+.95, H+2.45; f = lambda t: (e*(1-t)**1.25+.03, zb+roofh*t); w.loft([[V((cx+a*f(t/6)[0], cy+b*f(t/6)[0], f(t/6)[1])) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for t in range(7)], '1E3A63', cap=(1, 1), smooth=False)
    for sd in range(4):
        R = frame((cx, cy, 0)) @ frame((0, 0, 0), sd*PI/2)
        for q in range(8):
            t0, t1 = max(0, q/8-.015), min(.99, (q+1.25)/8); r0, z0 = f(t0); r1, z1 = f(t1); tm = t0+(t1-t0)*.16; rm, zm = f(tm); n = max(1, round(2*r0/.62))
            for j in range(n):
                u0, u1 = -1+2*j/n+.012, -1+2*(j+1)/n-.012; sn = rnd(0, 1) < .13; c = tint(SNOW if sn else random.choice(ROOF), .12); o = rnd(.10, .15); k = w.pts([R @ V(p) for p in ((u0*r0, -r0-.05, z0+rnd(-.03, .03)), (u1*r0, -r0-.05, z0), (u1*rm, -rm-o, zm+o*.5), (u0*rm, -rm-o, zm+o*.5), (u1*r1, -r1-.02, z1), (u0*r1, -r1-.02, z1))]); ou = rnd(0, 8); wd = (u1-u0)*r0; uv = [(0, 0), (wd, 0), (wd, .1), (0, .1), (wd, .7), (0, .7)]
                for fc, ed in (((0, 1, 2, 3), .6), ((3, 2, 4, 5), 0)): w.face([k+i for i in fc], c, [(uv[i][0]/2+ou, uv[i][1]/2+ou) for i in fc], ed)
        for q in range(6): (r0, z0), (r1, z1) = f(q/6), f((q+1)/6); w.beam(R @ V((-r0, -r0, z0+.08)), R @ V((-r1, -r1, z1+.08)), .24, .24, GOLD2 if q == 0 else WOOD[0], .05)
    w.loft([ring((cx, cy, zb+roofh*.95+z), q, q, 8) for z, q in ((0, .22), (.2, .26), (.36, .14), (.55, .2), (.75, .1), (1.6, .015))], GOLD, smooth=False)
for sg in (-1, 1): tower(gx+sg*(go+1.75), WN-.1, 3.3, 7.4, 4.0)
tower(-24, WN+.2, 3.8, 8.2, 4.6)
arc = [(-go, 0), (-go, 2.4), (-go*.92, 3.5), (-go*.6, 4.4), (0, 4.85), (go*.6, 4.4), (go*.92, 3.5), (go, 2.4), (go, 0)]
for i in range(8): a, b = arc[i], arc[i+1]; w.beam((gx+a[0], WN-.75, a[1]), (gx+b[0], WN-.75, b[1]), 1.9, .62, ROCK[i % 4], .10, up=(0, -1, 0), jit=.03)
wallstones(w, frame((gx, WN+.1, 0)), go*2+.6, 4.9, 6.9, 3, .8, 0, ch=.09); wallstones(w, frame((gx, WN+.85, 0), PI), go*2+.6, 4.9, 6.9, 3, .8, 0, ch=.09); B((gx, WN, 7.05), (go*2+1, 1.7, .34), 'B5AEA0', .08); [B((gx-2+1.33*i, WN-.5, 7.7), (.95, .6, 1.0), ROCK[i], .1, jit=.02) for i in range(4)]
B((gx, WN-1.75, 5.15), (.85, .40, .95), GOLD, .12, taper=1.15); w.block(frame((gx, WN-1.98, 5.2), 0, 0, PI/4), (.38, .12, .38), BLUE2, .05)
for i in range(9): x = -go+.26+i*(2*go-.52)/8; H = 4.75-1.9*(abs(x)/go)**2.6; B((gx+x, WN+.55, 5.0-.2), (.17, .17, 1.7), STEEL3, .04)
B((gx, WN+.52, 4.35), (2*go, .14, .15), STEEL3, .03)
for sg in (-1, 1): banner(w, frame((gx+sg*(go+1.75), WN-2.12, 6.6)), 1.5, 3.7)
# 火盆
for x, n in MAP['fires']:
    for i in range(3): a = i*2*PI/3+.5; w.beam((x+.42*math.cos(a), n+.42*math.sin(a), 0), (x+.16*math.cos(a), n+.16*math.sin(a), .95), .10, .10, STEEL3, .025)
    w.loft([ring((x, n, z), r, r, 10) for z, r in ((.78, .16), (.90, .36), (1.16, .52), (1.22, .55), (1.24, .45), (1.12, .40))], STEEL3, cap=(1, 1), smooth=False, edge=lambda i, j: .7 if i in (2, 3) else 0); [B((x+.50*math.cos(a), n+.50*math.sin(a), 1.20), (.09, .09, .12), GOLD, .02, rz=a) for a in (i*2*PI/5 for i in range(5))]
    for i in range(6): a = i*1.05; w.beam((x+.28*math.cos(a), n+.28*math.sin(a), 1.12), (x-.12*math.cos(a), n-.12*math.sin(a), 1.42), .10, .10, '3A2A22', .02)
    for i in range(5):
        a = i*2*PI/5; c = V((x+.13*math.cos(a), n+.13*math.sin(a), 1.14)) if i else V((x, n, 1.18)); H = (.95 if i == 0 else rnd(.45, .7)); w.loft([ring(c+V((0, 0, H*t)), r, r, 6) for t, r in ((0, .13), (.22, .20), (.55, .13), (.85, .045), (1, .004))], 'FF8A2A' if i else 'FFC24A', 'flame')
    lights.append(((x, n, 1.95), 150))
# 燈杆：與路上同一件
for x, n in MAP['posts']: lamp(w, frame((x, n, G(x, n)-.03), 0 if x < 0 else PI), lights)
def crate(x, y, z, s, rz):
    T = frame((x, y, z+s/2), rz); w.block(T, (s*.93, s*.93, s*.93), '9A6D42', 0, k='wood')
    for a in (-1, 1):
        for b in (-1, 1): w.block(T @ frame((a*s*.44, b*s*.44, 0)), (.15*s, .15*s, s*1.02), WOOD[0], .02); w.block(T @ frame((a*s*.44, 0, b*s*.44)), (.14*s, s, .14*s), WOOD[0], .02); w.block(T @ frame((0, a*s*.44, b*s*.44)), (s, .14*s, .14*s), WOOD[0], .02)
        w.beam(T @ V((-s*.38, a*s*.47, -s*.38)), T @ V((s*.38, a*s*.47, s*.38)), .13*s, .06, WOOD[1], .015, up=T.to_3x3() @ V((0, 1, 0)))
def barrel(x, y, z, r=.42, H=1.0):
    w.loft([ring((x, y, z+t*H), r*q, r*q, 12) for t, q in ((0, .80), (.2, .95), (.5, 1.05), (.8, .95), (1, .80))], lambda i, j: tint(WOOD[j % 3], .08), 'wood', cap=(0, 1), smooth=False); [w.loft([ring((x, y, z+t*H+d), r*(q+.04), r*(q+.04), 12) for d in (-.045, .045)], STEEL3, cap=(0, 0), smooth=False, edge=lambda i, j: .4) for t, q in ((.17, .95), (.82, .95))]
# 工單箱：厚木金包角的大箱，旁邊堆貨
T = frame((-1.6, 7.6, 0), .10); w.block(T @ frame((0, 0, .42)), (1.45, .95, .78), WOOD[1], .06); lid = [T @ V((-.76+1.52*(k), 0, 0)) for k in (0, 1)]
w.loft([[T @ V((x, .50*math.cos(a), .80+.40*math.sin(a))) for a in (PI*i/8 for i in range(9))] for x in (-.76, .76)], WOOD[0], cap=(0, 0), close=False, flip=True); [w.poly([T @ V((x, .50*math.cos(a), .80+.40*math.sin(a))) for a in ((PI*i/8 for i in range(9)) if x > 0 else (PI*(8-i)/8 for i in range(9)))], WOOD[0]) for x in (-.76, .76)]
for x in (-.60, 0, .60): [w.beam(T @ V((x, .53*math.cos(PI*i/8), .80+.43*math.sin(PI*i/8))), T @ V((x, .53*math.cos(PI*(i+1)/8), .80+.43*math.sin(PI*(i+1)/8))), .17, .05, GOLD, .012, up=T.to_3x3() @ V((0, math.cos(PI*(i+.5)/8), math.sin(PI*(i+.5)/8)))) for i in range(8)]; w.block(T @ frame((x, -.49, .42)), (.17, .06, .80), GOLD, .015)
w.block(T @ frame((0, -.56, .80)), (.32, .10, .36), GOLD, .04); w.block(T @ frame((0, -.62, .77)), (.09, .05, .13), '2A2430', .01)
crate(.6, 8.2, 0, 1.0, .25); crate(.55, 8.25, 1.0, .68, -.3); barrel(1.65, 8.5, 0); barrel(-2.95, 6.95, 0, .36, .85)
# 武器架
w.beam((13.2, 5.4, 1.35), (15.6, 5.4, 1.35), .16, .18, WOOD[0], .04); w.beam((13.2, 5.4, .55), (15.6, 5.4, .55), .14, .16, WOOD[1], .04)
for x in (13.2, 15.6): B((x, 5.4, .85), (.24, .28, 1.75), WOOD[0], .05); B((x, 5.4, .1), (.34, 1.1, .2), WOOD[1], .05); B((x, 5.4, 1.78), (.32, .36, .16), GOLD2, .04)
for x, k in ((13.75, 0), (14.4, 1), (15.05, 0)):
    a, b = V((x, 5.05, .12)), V((x+.05, 5.30, 1.9)); d = (b-a).normalized()
    if k: w.beam(a, b+d*.35, .07, .07, WOOD[1], .015); [w.poly([b+V((0, -.05, .30)), b+V((s*.10, -.05, .22)), b+V((s*.46, -.05, .48)), b+V((s*.52, -.05, .05)), b+V((s*.40, -.05, -.28)), b+V((s*.10, -.05, -.04))][::s], STEEL) for s in (-1, 1)]; w.block(frame(b+V((0, 0, .12))), (.20, .16, .42), GOLD, .03)
    else: w.beam(a+d*.5, b+d*.10, .17, .05, STEEL2, .024, up=(0, 1, 0)); w.beam(a, a+d*.34, .06, .06, '5B3A22', .015); w.beam(a+d*.40+V((-.22, 0, 0)), a+d*.40+V((.22, 0, 0)), .08, .10, GOLD, .02); w.block(frame(a), (.12, .12, .12), GOLD, .03)
# 柵欄、推車、木料、旗杆
def fence(p, q):
    p, q = V(p), V(q); n = max(1, round((q-p).length/2.0)); pr = None
    for i in range(n+1):
        c = p.lerp(q, i/n); z = G(c.x, c.y); B((c.x, c.y, z+.62), (.22, .22, 1.35), WOOD[i % 3], .05, rz=rnd(-.3, .3), jit=.03); c = V((c.x, c.y, z))
        if pr is not None: [w.beam(pr+V((0, 0, h+rnd(-.05, .05))), c+V((0, 0, h+rnd(-.05, .05))), .09, .19, WOOD[1], .03, jit=.015) for h in (.42, .92)]
        pr = c
        drift(w, c.x+.3, c.y, z-.03, .7, .5, .22, 8) if i % 2 == 0 else None
for a, b in (((17.5, 12.5), (17.5, 1.5)), ((-17, 1), (-17, 13)), ((-13.5, -9.5), (-5, -13.5)), ((5.5, -13.5), (15, -9.5))): fence((*a, 0), (*b, 0))
c = V((16.2, -3.6, 0)); T = frame(c, .2); w.block(T @ frame((0, 0, .78)), (2.6, 1.35, .14), WOOD[1], .03)
for sg in (-1, 1):
    w.block(T @ frame((0, sg*.66, 1.02)), (2.6, .10, .44), WOOD[0], .03); w.beam(T @ V((-1.2, sg*.5, .7)), T @ V((-2.6, sg*.42, .55)), .10, .12, WOOD[0], .02); rr = [T @ V((.2+.62*math.cos(a), sg*.86, .62+.62*math.sin(a))) for a in (i*PI/6 for i in range(12))]; [w.beam(rr[i], rr[(i+1) % 12], .13, .15, WOOD[0], .03, up=T.to_3x3() @ V((0, 1, 0))) for i in range(12)]; [w.beam(rr[i], rr[i+6], .07, .08, WOOD[1], .015, up=T.to_3x3() @ V((0, 1, 0))) for i in range(6)]; w.block(T @ frame((.2, sg*.90, .62)), (.24, .16, .24), GOLD2, .04)
for i in range(5): a = T @ V((-1.0, -.42+.21*i, .97+(i % 2)*.17)); b = T @ V((1.25, -.40+.20*i, .99+(i % 2)*.17)); w.tube([a, b], .125, WOOD[i % 3], 8, smooth=False)
for x, n, s in ((-13.8, 11.0, 1), (20, 5.5, 1.3), (20.9, 4.2, .8), (-18.5, -10, 1.4), (13, -13.5, 1.2), (-20, 3.5, .9)):
    z = G(x, n); w.loft([[V((x+math.cos(a)*r*s*rnd(.85, 1.15), n+math.sin(a)*r*s*rnd(.85, 1.15), z+h*s)) for a in (i*2*PI/7 for i in range(7))] for h, r in ((-.2, .95), (.35, 1.0), (.8, .70), (1.05, .30))], lambda i, j: tint(SNOW if i == 2 else ROCK[j % 5], .1), smooth=False, cap=(0, 1)); drift(w, x-.3*s, n-.7*s, z, 1.1*s, .7*s, .35)
for x, n in ((-6.0+8.4, 11.4),): B((x, n, .2), (.8, .8, .4), ROCK[0], .1); w.tube([(x, n, 0), (x, n, 7.4)], [.13, .085], WOOD[0], 8, smooth=False); w.loft([ring((x, n, 7.4+z), r, r, 8) for z, r in ((0, .16), (.2, .2), (.4, .05), (.7, .01))], GOLD, smooth=False); R = [[V((x+.1+u*2.6, n+.16*math.sin(u*5), 7.1-t*1.5-.10*u+(.12*math.sin(t*3+u*4)))) for u in (0, .2, .4, .6, .8, 1)] for t in (0, .12, .5, .88, 1)]; cl = lambda i, j: tint(GOLD if i in (0, 3) else BLUE2 if j % 2 else '2A5CA6', .03); w.loft(R, cl, cap=(0, 0), close=False); w.loft(R, cl, cap=(0, 0), close=False, flip=True)
lights += [((-7.5+s*1.62, 5.6, 3.0), 110) for s in (-1, 1)]+[((-12.6, 4.1, 7.9), 40)]; og, ow = g.done(), w.done(sharp=42); oc = Mesh('occ'); oc.block(frame((-7.5, 10.2, 2.3)), (8.6, 7.6, 4.6), IVORY, 0); oc.block(frame((-7.5, 10.2, 5.2)), (10, 9, 1), IVORY, 0); oc.loft([ring((-12.6, 6.4, z), 1.8, 1.8, 12) for z in (0, 8)], IVORY); oc.done()
# 地面顏色在頂點取平均：雪與路的交界變成漸層，不是一格一格
ca = og.data.color_attributes[0].data; vi = np.array([l.vertex_index for l in og.data.loops]); cl = np.empty(len(ca)*4, np.float32); ca.foreach_get('color', cl); cl = cl.reshape(-1, 4); sm = np.zeros((len(og.data.vertices), 4)); ct = np.zeros(len(sm)); np.add.at(sm, vi, cl); np.add.at(ct, vi, 1); ca.foreach_set('color', (sm/np.maximum(ct, 1)[:, None])[vi].astype(np.float32).ravel())
bake(og, 'yard_ground', 1024, 40, near=.6, far=4.5, lights=lights); bake(ow, 'yard_props', 2048, 24, near=.45, far=3.5, lights=lights); out([og, ow], 'yard')
