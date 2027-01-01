"""要塞結構模組：三種城牆（扶壁火把、掛旗、木造護廊）、塔、大門、路緣、鋪石、界樁、藥床、立石、雪堆。牆沿本地 X、正面朝 -Y；每件原點在腳下"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from detail import *
random.seed(33); reset(); w = Mesh('fort'); HW = 5.4; CAP = 'B5AEA0'
def B(T, p, d, c, ch=.05, rz=0, **k): box(w, T, p, d, c, ch, rz, **k)
def torch(T, l):
    iron(w, [T @ V((0, .1, -.35)), T @ V((0, -.28, -.18)), T @ V((0, -.34, .02))], .03, 6); lathe(w, at(T, 0, -.34, 0), ((0, .06), (.10, .13), (.16, .14), (.17, .10)), IRON2, 8, 'metal'); flames(w, at(T, 0, -.34, .10), .15, .55, 5); l.append((T @ V((0, -.5, .5)), 130))
def shield(T, s=.5, c=BLUE2):
    P = [(-.42, .46), (0, .55), (.42, .46), (.42, -.05), (.24, -.42), (0, -.62), (-.24, -.42), (-.42, -.05)]; R = lambda k, y: [T @ V((x*s*k, y, z*s*k)) for x, z in P[::-1]]; w.loft([R(1, .02), R(1, -.06), R(.84, -.08)], GOLD, 'metal', cap=(0, 0), smooth=False); w.loft([R(.84, -.08), R(.45, -.14)], c, cap=(0, 1), smooth=False); w.block(T @ frame((0, -.15, 0), 0, 0, PI/4), (.24*s, .05, .24*s), GOLD, .01)
def wall(kind_):
    def f(T, l):
        for rz in (0, PI): wallstones(w, T @ frame((0, 0, 0), rz) @ frame((0, -.72, 0)), 8, 0, HW, 7, .8, .42, lo=.8, hi=1.7, ch=.08)
        for rz in (0, PI): F = T @ frame((0, 0, 0), rz); [B(F, (-3.5+q, -.98, HW-.10), (.99, .52, .28), CAP, .05, jit=.01) for q in range(8)]; [B(F, (-3.6+.8*q, -1.0, HW-.38), (.26, .36, .34), ROCK[q % 5], .05) for q in range(10)]
        for q in range(8): B(T, (-3.5+q, 0, HW+.10), (.985, 1.9, .24), ROCK[(q*2) % 5], .05, jit=.01)
        if kind_ < 2:
            for i in range(4): x = -3+2*i; [B(T, (x-.32+.64*q, -.72, HW+.55), (.62, .52, .72), ROCK[(i+q) % 5], .07, jit=.02, skip='z') for q in (0, 1)]; B(T, (x, -.72, HW+1.12), (1.22, .52, .44), ROCK[(i+3) % 5], .07, jit=.02); B(T, (x, -.72, HW+1.42), (1.36, .70, .18), CAP, .05); snowcap(w, T, x, -.72, HW+1.50, .54, .28, .16); B(T, (x+1, -.72, HW+.32), (.82, .44, .22), CAP, .04)
        for i in range(4): x = -3+2*i; box(w, T, (x, .80, HW+.68), (.16, .16, .95), WOOD[0], .03); box(w, T, (x, .80, HW+1.18), (.22, .22, .08), GOLD2, .02)
        [bar(w, T, (-4, .80, HW+z), (4, .80, HW+z), .12, .14, WOOD[1], .03) for z in (.62, 1.02)]
        if kind_ == 0:
            for q in range(5): B(T, (0, -.78-.13*(5-q), .48+q*.96), (1.75-.10*q, 1.0+.0*q, .94), ROCK[(q*2) % 5], .09, jit=.03, skip='Yz')
            B(T, (0, -1.10, HW-.42), (1.80, .90, .24), CAP, .06, rx=.25); snowcap(w, T, 0, -1.25, HW-.30, .75, .30, .14); torch(at(T, 0, -1.56, 3.1), l); [box(w, T, (s*2.6, -.98, 3.0), (.20, .30, 1.15), '1A1410', .02) for s in (-1, 1)]; [[B(T, (s*2.6+a*.26, -1.0, 3.0), (.26, .36, 1.35), CAP, .04) for a in (-1, 1)] for s in (-1, 1)]; [B(T, (s*2.6, -1.0, 3.78), (.85, .40, .24), CAP, .04) for s in (-1, 1)]
        elif kind_ == 1: [banner(w, at(T, s*2.0, -1.12, HW-.70), 1.25, 2.9) for s in (-1, 1)]; shield(at(T, 0, -1.10, 3.7), 1.05); [bar(w, T, (s*.75, -1.12, 2.9), (-s*.75, -1.16, 4.6), .05, .05, WOOD[1], .01) for s in (-1, 1)]
        else:      # 木造護廊：出挑、瓦頂、支撐
            for i in range(5): x = -4+2*i; x = max(-3.88, min(3.88, x)); bar(w, T, (x, -.95, HW-1.55), (x, -2.05, HW-.15), .20, .24, WOOD[0], .04); bar(w, T, (x, 1.0, HW+.02), (x, -2.25, HW+.02), .24, .24, WOOD[0], .05); box(w, T, (x, -2.12, HW+1.55), (.22, .22, 2.9), WOOD[0], .04); box(w, T, (x, .75, HW+1.75), (.22, .22, 3.3), WOOD[0], .04); bar(w, T, (x, -2.12, HW+2.2), (x, -1.4, HW+3.0), .12, .14, WOOD[1], .03)
            [box(w, T, (-3.86+.275*i, -2.16, HW+.62), (.26, .10, 1.15), WOOD[(i*2) % 3], .02, jit=.012) for i in range(29)]; [bar(w, T, (-4, -2.22, HW+z), (4, -2.22, HW+z), .12, .16, WOOD[0], .03) for z in (.12, 1.18, 2.92)]; bar(w, T, (-4, .75, HW+3.3), (4, .75, HW+3.3), .16, .18, WOOD[0], .03); [box(w, T, (0, -2.05+.42*i, HW+.18), (7.9, .40, .07), WOOD[i % 3], .015) for i in range(7)]
            S = lambda x, t: T @ V((x, 1.35-4.1*t, HW+4.25-1.55*t+.35*(t-.5)**2)); [w.loft([[S(x, q/6)+V((0, 0, o)) for x in (-4, 4)] for q in range(7)], c, cap=(0, 0), close=False, flip=fl) for o, c, fl in ((0, 'C29A66', True), (.03, '1E3A63', False))]; [w.beam(S(x, .02)+V((0, 0, -.09)), S(x, .98)+V((0, 0, -.09)), .12, .16, 'A67C4C', .02) for x in (-3.6, -2.4, -1.2, 0, 1.2, 2.4, 3.6)]
            for r in range(6):
                for i in range(12): x0 = -4+8*i/12+.012; x1 = x0+8/12-.024; t1 = 1-r/6; t0 = max(0, t1-.20); c = tint(SNOW if rnd(0, 1) < .20 else random.choice(ROOF), .10); q = [S(x0, t1)+V((0, 0, .04)), S(x1, t1)+V((0, 0, .04)), S(x1, t1-.03)+V((0, 0, .15)), S(x0, t1-.03)+V((0, 0, .15)), S(x1, t0)+V((0, 0, .05)), S(x0, t0)+V((0, 0, .05))]; n = w.pts(q); o = rnd(0, 8); [w.face([n+k for k in fc], c, [(uv[0]/2+o, uv[1]/2+o) for uv in us], e) for fc, us, e in (((0, 1, 2, 3), ((0, 0), (.6, 0), (.6, .1), (0, .1)), .6), ((3, 2, 4, 5), ((0, 0), (.6, 0), (.6, .8), (0, .8)), 0))]
            lampion(w, at(T, 0, -1.7, HW+2.0), .7, False); iron(w, [T @ V((0, -1.7, HW+3.0)), T @ V((0, -1.7, HW+2.55))], .015, 4); l.append((T @ V((0, -1.7, HW+1.9)), 80)); [shield(at(T, s*2.2, -2.24, HW+.66), .62, (BLUE2, RED)[s > 0 and 0]) for s in (-1, 1)]
        for y, s in ((-1.4, 1), (1.4, .8)): [snowcap(w, T, x, y, 0, 1.2*s, .55, .45*s) for x in (-3.0, -.9, 1.4, 3.2)]
    return f
def wallF(T, l): B(T, (0, 0, HW/2), (8, 1.75, HW), '8F8A82', .10, skip='z'); B(T, (0, 0, HW+.12), (8, 1.9, .34), 'C9CCCF', .06); [B(T, (-3+2*i, -.62, HW+.85), (1.2, .6, 1.2), 'A39C8F', .06, skip='z') for i in range(4)]
def tower(T, s, H, rh, far, l):
    F0 = lambda z: at(T, 0, 0, z)
    if far: B(T, (0, 0, H/2), (s+.3, s+.3, H), '948D83', .12, skip='z')
    else:
        for rz in range(4):
            F = T @ frame((0, 0, 0), rz*PI/2) @ frame((0, -s/2, 0)); wallstones(w, F, s, 0, H, 10, .6, .30, lo=.7, hi=1.4, ch=.08); [box(w, F, (0, -.05, z), (.22, .30, 1.1), 'FFA840' if z > 4 else '1A1410', 0, k='glow' if z > 4 else 'main') for z in (2.6, 5.2)]; [[B(F, (a*.28, -.08, z), (.28, .36, 1.35), CAP, .04) for a in (-1, 1)] for z in (2.6, 5.2)]; [B(F, (0, -.08, z+.78), (.90, .40, .26), CAP, .05) for z in (2.6, 5.2)]
            for i in range(5): x = -s/2+s*i/4; bar(w, F, (x, .1, H-.85), (x, -.52, H-.10), .20, .22, WOOD[0], .04)
            B(F, (0, -.10, 3.85), (s+.1, .30, .22), CAP, .05); snowcap(w, F, rnd(-.8, .8), -.55, 0, 1.3, .55, .45)
        for a in (-1, 1):
            for b in (-1, 1): [B(T, (a*s/2, b*s/2, q*.95+.47), (.92-(q % 2)*.14, .92-(q % 2)*.14, .93), 'A39C8F' if q % 2 else CAP, .09, jit=.02, skip='z') for q in range(int(H/.95))]
    for a in (-1, 1):
        for b in (-1, 1): B(T, (a*(s/2+.32), b*(s/2+.32), H+1.25), (.36, .36, 2.2), WOOD[0], .06, skip='zZ'); (box(w, T, (a*(s/2+.32), b*(s/2+.32), H+.30), (.46, .46, .16), GOLD2, .03) if not far else None)
    B(T, (0, 0, H+.05), (s+1.3, s+1.3, .30), WOOD[1], .08); B(T, (0, 0, H+2.3), (s+1.2, s+1.2, .30), WOOD[0], .08); B(T, (0, 0, H+1.3), (s-.3, s-.3, 1.9), '3A2C28', 0, skip='zZ')
    for rz in range(4):
        F = T @ frame((0, 0, H), rz*PI/2)
        if far: B(F, (0, -s/2-.30, .72), (s+.4, .18, .85), WOOD[1], .04)
        else: n = 11; [box(w, F, (-s/2-.1+(s+.2)*(i+.5)/n, -s/2-.42, .66), ((s+.2)/n-.015, .10, .95), WOOD[(i*2) % 3], .02, jit=.012) for i in range(n)]; [bar(w, F, (-s/2-.3, -s/2-.50, z), (s/2+.3, -s/2-.50, z), .10, .15, WOOD[0], .03) for z in (.28, 1.12)]; [bar(w, F, (a*(s/2+.3), -s/2-.36, 1.55), (a*(s/2-.35), -s/2-.36, 2.2), .12, .14, WOOD[1], .03) for a in (-1, 1)]; shield(at(F, 0, -s/2-.56, .70), .62); snowcap(w, F, s*.2, -s/2-.42, 1.18, s*.24, .07, .05)
        w.poly([F @ V((x, -s/2+.12, z)) for x, z in ((-s*.36, .5), (s*.36, .5), (s*.36, 2.1), (-s*.36, 2.1))], 'FFA840', 'glow'); [box(w, F, (x, -s/2+.05, 1.35), (.10, .12, 1.7), WOOD[0], .02) for x in ((-s*.18, 0, s*.18) if not far else ())]
    e, zb = s/2+1.05, H+2.45; f = lambda t: (e*(1-t)**1.30+.03, zb+rh*t); w.loft([[T @ V((a*f(t/6)[0], b*f(t/6)[0], f(t/6)[1])) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for t in (range(7) if not far else (0, 2, 4, 6))], '2F5C9A' if far else '1E3A63', cap=(1, 1), smooth=False)
    if not far:
        for sd in range(4):
            R = T @ frame((0, 0, 0), sd*PI/2)
            for q in range(8):
                t0, t1 = max(0, q/8-.015), min(.99, (q+1.25)/8); r0, z0 = f(t0); r1, z1 = f(t1); tm = t0+(t1-t0)*.16; rm, zm = f(tm); n = max(1, round(2*r0/.55))
                for j in range(n):
                    u0, u1 = -1+2*j/n+.012, -1+2*(j+1)/n-.012; c = tint(SNOW if rnd(0, 1) < .16 else random.choice(ROOF), .12); o = rnd(.10, .15); k = w.pts([R @ V(p) for p in ((u0*r0, -r0-.05, z0), (u1*r0, -r0-.05, z0), (u1*rm, -rm-o, zm+o*.5), (u0*rm, -rm-o, zm+o*.5), (u1*r1, -r1-.02, z1), (u0*r1, -r1-.02, z1))]); ou = rnd(0, 8); wd = (u1-u0)*r0; uv = [(0, 0), (wd, 0), (wd, .1), (0, .1), (wd, .7), (0, .7)]
                    for fc, ed in (((0, 1, 2, 3), .6), ((3, 2, 4, 5), 0)): w.face([k+i for i in fc], c, [(uv[i][0]/2+ou, uv[i][1]/2+ou) for i in fc], ed)
            for q in range(6): (r0, z0), (r1, z1) = f(q/6), f((q+1)/6); w.beam(R @ V((-r0, -r0, z0+.08)), R @ V((-r1, -r1, z1+.08)), .24, .24, GOLD2 if q == 0 else WOOD[0], .05)
            G_ = R @ V((-e-.02, -e-.02, zb+.12)); iron(w, [G_, G_+(R.to_3x3() @ V((-.22, -.22, .10))), G_+(R.to_3x3() @ V((-.30, -.30, .38)))], [.07, .05, .012], 6, GOLD)
        lampion(w, at(T, s/2+.55, -s/2-.55, H-.75), .7, False); l.append((T @ V((s/2+.55, -s/2-.7, H-.8)), 70)); iron(w, [T @ V((s/2+.45, -s/2-.45, H-.05)), T @ V((s/2+.55, -s/2-.55, H-.2))], .02, 4)
    lathe(w, at(T, 0, 0, zb+rh*.95), ((0, .22), (.2, .27), (.36, .14), (.55, .2), (.75, .1), (1.6, .015)), GOLD, 8 if not far else 4)
def gate(T, l):
    go = 2.35; [tower(at(T, s*4.1, 0), 3.3, 7.4, 4.0, 0, l) for s in (-1, 1)]; arc = [(-go, 0), (-go, 1.2), (-go, 2.4), (-go*.96, 3.1), (-go*.82, 3.8), (-go*.5, 4.5), (0, 4.85), (go*.5, 4.5), (go*.82, 3.8), (go*.96, 3.1), (go, 2.4), (go, 1.2), (go, 0)]
    for i in range(12): a, b = arc[i], arc[i+1]; w.beam(T @ V((a[0], 0, a[1])), T @ V((b[0], 0, b[1])), 2.5, .62, ROCK[i % 5], .09, up=T.to_3x3() @ V((0, -1, 0)), jit=.03)
    for rz in (0, PI):
        F = T @ frame((0, 0, 0), rz); wallstones(w, F @ frame((0, -.72, 0)), go*2+.6, 4.9, 6.9, 4, .8, 0, lo=.6, hi=1.2, ch=.08); w.block(F @ frame((0, -1.0, 5.75)), (.95, .32, 1.05), GOLD, .12, taper=1.15); w.block(F @ frame((0, -1.18, 5.8), 0, 0, PI/4), (.42, .12, .42), BLUE2, .05); [banner(w, F @ frame((s*4.1, -2.2, 6.3)), 1.5, 3.9) for s in (-1, 1)]; [torch(at(F, s*2.85, -1.32, 2.9), l) for s in (-1, 1)]; [shield(at(F, s*1.6, -1.16, 5.85), .8) for s in (-1, 1)]; [B(F, (-2.6+.65*i, -1.0, 6.98), (.28, .5, .34), ROCK[i % 5], .05) for i in range(9)]
    for i in range(9): x = -go+.26+i*(2*go-.52)/8; box(w, T, (x, .1, 4.85), (.14, .14, 1.9), STEEL3, .03); lathe(w, at(T, x, .1, 3.9), ((0, .10), (-.3, .01)), STEEL2, 4)
    [bar(w, T, (-go, .1, z), (go, .1, z), .12, .14, STEEL3, .03) for z in (4.15, 4.7)]
    for s in (-1, 1): D_ = at(T, s*go, .35, 0, -s*1.25); [box(w, D_, (-s*(.16+.30*j), 0, 1.75), (.29, .13, 3.4), WOOD[j % 3], .025) for j in range(7)]; [box(w, D_, (-s*1.05, y, z), (2.0, .05, .20), IRON2, .015, k='metal') for z in (.5, 1.8, 3.1) for y in (-.10, .10)]
    B(T, (0, 0, 7.12), (go*2+1, 2.2, .30), CAP, .08); [(B(T, (-2+1.33*i, y, 7.75), (.95, .5, .95), ROCK[i], .08, jit=.02), snowcap(w, T, -2+1.33*i, y, 8.22, .4, .22, .14)) for i in range(4) for y in (-.75, .75)]
for i in range(3): module(w, 'wall%d' % i, wall(i))
module(w, 'wallF', wallF); module(w, 'tower', lambda T, l: tower(T, 3.6, 7.6, 4.2, 0, l)); module(w, 'towerF', lambda T, l: tower(T, 3.6, 7.6, 4.2, 1, l)); module(w, 'gate', gate)
def curb(T, l):
    x = -1.0
    while x < .92: L = min(rnd(.34, .62), 1.0-x); L = 1.0-x if 1.0-x-L < .2 else L; box(w, T, (x+L/2, rnd(-.03, .03), .05), (L-.02, .30, .30), random.choice(ROCK), .055, rz=rnd(-.04, .04), jit=.022, skip='z'); x += L
[module(w, n, curb) for n in ('curb', 'curb1')]
module(w, 'post', lambda T, l: (B(T, (0, 0, .10), (.42, .42, .28), ROCK[1], .07, skip='z'), B(T, (0, 0, .72), (.15, .15, 1.25), WOOD[0], .03, skip='z'), box(w, T, (0, 0, 1.38), (.21, .21, .12), GOLD2, .03), [w.poly([T @ V(p) for p in q], BLUE2) for q in (((.08, 0, 1.28), (.52, .02, 1.14), (.08, 0, .94)), ((.08, 0, .94), (.52, .02, 1.14), (.08, 0, 1.28)))], iron(w, [T @ V((.10*math.cos(a), .10*math.sin(a), .9+.03*math.sin(a*2))) for a in (i*PI/3 for i in range(7))], .02, 4, ROPE)))
def sign(T, l):
    [(B(T, (s*.72, 0, .95), (.15, .17, 1.9), WOOD[0], .03, skip='z'), box(w, T, (s*.72, 0, 1.94), (.22, .24, .12), GOLD2, .03), B(T, (s*.72, 0, .1), (.34, .36, .28), ROCK[2], .06, skip='z')) for s in (-1, 1)]; [box(w, T, (0, 0, 1.02+.215*i), (1.38, .08, .205), WOOD[(i+1) % 3], .012, jit=.006) for i in range(4)]; [bar(w, T, (-.95, 0, z), (.95, 0, z), .12, .12, WOOD[0], .02) for z in (.88, 1.80)]; shield(at(T, 0, -.10, 1.38), .55); [box(w, T, (s*.45, -.055, 1.38), (.22, .02, .06), PAPER, 0) for s in (-1, 1)]; [chain(w, T @ V((s*.4, -.02, .82)), T @ V((s*.4, -.02, .62)), .04) for s in (-1, 1)]; box(w, T, (0, 0, .52), (1.0, .06, .22), WOOD[1], .015); snowcap(w, T, .1, 0, 1.86, .7, .10, .08); snowcap(w, T, 0, .1, 0, .9, .5, .2)
module(w, 'sign', sign)
def rock(H, sd):
    def f(T, l):
        for q in range(3 if sd else 4):
            a = q*2.2+sd; d = .0 if q == 0 else .72; s = 1 if q == 0 else rnd(.42, .62); c = (d*math.cos(a), d*math.sin(a)); n = 7; r_ = [rnd(.82, 1.2) for _ in range(n)]; P = lambda z, k: [T @ V((c[0]+math.cos(i*2*PI/n+q)*k*s*r_[i], c[1]+math.sin(i*2*PI/n+q)*k*s*r_[i], z*s*H+rnd(-.03, .03))) for i in range(n)]; w.loft([P(-.3, .92), P(.25, .98), P(.30, .90), P(.62, .78), P(.68, .66), P(1.0, .34)], lambda i, j: tint(ROCK[(i*2+j+q) % 5] if i < 4 else SNOW2, .10), smooth=False, cap=(0, 1), edge=lambda i, j: .55 if i in (1, 3) else .1); snowcap(w, T, c[0], c[1], s*H*.97, .40*s, .36*s, .14); snowcap(w, T, c[0]+.4*s, c[1]-.5*s, -.02, .8*s, .5*s, .24)
    return f
module(w, 'rock0', rock(1.35, 0)); module(w, 'rock1', rock(1.0, 1))
def bed(T, l):
    [[box(w, T, (-1.72+.69*i, s*.80, .24), (.66, .15, .52), WOOD[(i+j_) % 3], .03, jit=.012, skip='z') for i in range(6)] for j_, s in enumerate((-1, 1))]; [box(w, T, (s*2.08, 0, .26), (.18, 1.75, .60), WOOD[0], .04, skip='z') for s in (-1, 1)]; [box(w, T, (a*2.08, b*.82, .34), (.24, .24, .78), WOOD[1], .04) for a in (-1, 1) for b in (-1, 1)]; box(w, T, (0, 0, .24), (4.0, 1.45, .40), SOIL2, .05, skip='z')
    for i in range(14): x = -1.8+.277*i; w.loft([ring(T @ V((x, y, .43)), .10, .10, 5) if False else [T @ V((x+dx, y, .43+dz)) for dx, dz in ((-.10, 0), (0, .07), (.10, 0))] for y in (-.70, .70)], '5A4330', cap=(0, 0), close=False)
    for i in range(8):
        for j in range(2):
            c = (-1.75+.5*i+rnd(-.06, .06), -.34+.68*j+rnd(-.06, .06), .44); g = ('5E9A52', '4C8A6A', '7FA34E')[i % 3]; P = lambda p: T @ (V(c)+V(p))
            for ly, (n, r, h) in enumerate(((6, .30, .10), (5, .20, .24))):
                for k in range(n): a = k*2*PI/n+i+ly; d = V((math.cos(a), math.sin(a), 0)); s_ = V((-d.y, d.x, 0))*.075; q = [P(-s_*.35), P(s_*.35), P(d*r*.6+s_+V((0, 0, h))), P(d*r+V((0, 0, h*.55))), P(d*r*.6-s_+V((0, 0, h)))]; cc = tint(g, .12, .85+.25*ly); w.poly(q, cc); w.poly(q[::-1], cc)
            w.loft([[P((r*math.cos(a), r*math.sin(a), z)) for a in (q*2*PI/6 for q in range(6))] for z, r in ((.18, .02), (.30, .085), (.42, .05), (.50, .01))], ('8FE3FF', 'FFD27A', 'E59AC0')[(i//2) % 3], 'glow', cap=(0, 1), smooth=False)
    box(w, T, (1.6, -.95, .55), (.32, .04, .22), PAPER, 0); box(w, T, (1.6, -.93, .35), (.05, .05, .7), WOOD[1], 0); snowcap(w, T, -1.4, -1.0, 0, .8, .35, .2); snowcap(w, T, 1.0, 1.0, 0, 1.0, .35, .22)
module(w, 'bed', bed)
def stone(T, l):
    P = lambda z, a, b, dx: [T @ (V((dx+q.x, q.y, z))) for q in ring((0, 0, 0), a, b, 9, 3.2)]; w.loft([P(*q) for q in ((-.5, .95, .55, 0), (.3, .92, .52, 0), (1.0, .88, .50, .02), (1.06, .84, .47, .02), (1.9, .82, .46, .04), (3.1, .74, .40, .08), (3.16, .68, .36, .08), (3.9, .50, .28, .02), (4.1, .2, .16, 0))], lambda i, j: tint(ROCK[(i*3+j) % 5], .10), smooth=False, cap=(0, 1), edge=lambda i, j: .55 if i in (2, 5) else .15)
    for z, r in ((2.1, .36), (1.15, .18), (3.0, .16)): hx = [T @ V((.04+r*math.sin(PI/3*i), -.51 if z < 2.5 else -.44, z+r*math.cos(PI/3*i))) for i in range(6)]; [w.beam(hx[i], hx[(i+1) % 6], .07, .05, '8FE3FF', 0, k='glow', up=T.to_3x3() @ V((0, -1, 0))) for i in range(6)]
    bar(w, T, (.04, -.50, 2.82), (.04, -.50, 1.36), .05, .04, '8FE3FF', 0, k='glow'); snowcap(w, T, 0, 0, 0, 1.4, 1.0, .5); snowcap(w, T, .04, 0, 3.95, .45, .28, .2); [box(w, T, (a, b, .12), (.45, .38, .34), ROCK[i], .08, rz=i, jit=.03) for i, (a, b) in enumerate(((1.2, .3), (-1.1, -.5), (-.9, .7)))]
module(w, 'stone', stone)
# 鋪石：4.16 公尺見方一個循環、切成 16 格；石頭按列錯縫，中心落在哪格就歸哪格，拼起來沒有接縫
P4 = 4.16; NR = 12; RH = P4/NR; cells = [[] for _ in range(16)]; EDGE = [[rnd(-.022, .022) for _ in range(40)] for _ in range(NR)]
for r in range(NR):
    n = random.choice((8, 9, 9, 10)); cut = sorted((i+rnd(-.22, .22))*P4/n for i in range(n)); off = rnd(0, P4/n)
    for i in range(n): a = cut[i]+off; b = (cut[(i+1) % n]+off)+(P4 if i == n-1 else 0); c = (a+b)/2 % P4; y = (r+.5)*RH; cells[int(c/1.04) % 4*4+int(y/1.04) % 4].append((c, y, b-a, RH, random.choice(('9A948A', 'A8A196', '8A8681', '9C907E', '8E9196', '7E7B79', 'AFA48F'))))
def pave(k):
    def f(T, l):
        cx, cy = (k//4+.5)*1.04, (k % 4+.5)*1.04
        for x, y, L, W_, col in cells[k]:
            T2 = at(T, x-cx, y-cy, rnd(0, .02), rnd(-.05, .05), rnd(-.025, .025), rnd(-.02, .02)); a, b = L/2-.016, W_/2-.014; ch = .055; oct_ = lambda s, z, g=0: [T2 @ V((px*s, py*s, z)) for px, py in ((-a+ch, -b), (a-ch, -b), (a, -b+ch), (a, b-ch), (a-ch, b), (-a+ch, b), (-a, b-ch), (-a, -b+ch))]; c = tint(col, .12); w.loft([oct_(1, -.03), oct_(.985, .018), oct_(.80, .046)], c, cap=(0, 1), smooth=False, edge=lambda i, j: .65 if i == 1 else 0)
    return f
[module(w, 'pave%d' % k, pave(k)) for k in range(16)]
[module(w, 'drift%d' % i, lambda T, l, i=i: [snowcap(w, T, rnd(-.7, .7)*a, rnd(-.3, .3), -.03, rnd(.7, 1.2)*a, rnd(.4, .7)*a, rnd(.18, .34)*a, 10) for a in ((1, .8, .6), (1.3, 1, .7), (.7, .6, .5))[i]]) for i in range(3)]
# 石橋半邊：本地 X 沿路、-Y 朝外、橋面 z=0；拱洞、外張的橋身、矮欄與兩端燈柱
def bridge(T, l):
    AR, AZ = 1.75, -2.15; arch = lambda x: AZ+math.sqrt(max(0, AR*AR-x*x)) if abs(x) < AR else -9; box(w, T, (0, -.30, -.2), (8.6, .5, .3), '4A4A50', 0)
    for s_ in (-1, 1): box(w, T, (s_*3.1, -.55, -1.3), (2.6, .5, 2.3), '4A4A50', 0)
    box(w, T, (0, -.42, -1.6), (3.6, .1, 2.0), '14161E', 0)
    for r in range(6):
        z = -.18-.38*r; o = .72+.10*r; x = -4.4
        while x < 4.38:
            L = min(rnd(.5, 1.05), 4.4-x); L = 4.4-x if 4.4-x-L < .3 else L; c = x+L/2; top = arch(max(0, abs(c)-L*.35)); x += L
            if z-.05 < top+.30: continue
            B(T, (c, -o+rnd(-.05, .03), z), (L-.025, .55, .355), random.choice(ROCK), .08, jit=.03, rz=rnd(-.02, .02))
    for i in range(9): a = PI*(i+.5)/9; w.block(T @ frame((AR*math.cos(a)*1.10, -1.0, AZ+AR*math.sin(a)*1.10), 0, 0, PI/2-a) if False else T @ frame((AR*math.cos(a)*1.10, -1.0, AZ+AR*math.sin(a)*1.10), 0, 0, -(a-PI/2)), (.60, .70, .46), random.choice((CAP, 'A39C8F', ROCK[2])), .08, jit=.02)
    x = -4.4
    while x < 4.38: L = min(rnd(.7, 1.2), 4.4-x); L = 4.4-x if 4.4-x-L < .4 else L; B(T, (x+L/2, -.42, .05), (L-.02, .95, .20), CAP, .05, jit=.02); x += L
    x = -3.9
    while x < 3.88: L = min(rnd(.55, 1.0), 3.9-x); L = 3.9-x if 3.9-x-L < .3 else L; H = rnd(.44, .54); B(T, (x+L/2, -.42+rnd(-.03, .03), .14+H/2), (L-.03, .42, H), random.choice(ROCK), .08, jit=.03, skip='z'); B(T, (x+L/2, -.42, .70), (L-.015, .54, .16), CAP, .05, jit=.02, rz=rnd(-.02, .02)); x += L
    [snowcap(w, T, x, -.42, .77, rx, .24, .12) for x, rx in ((-2.6, .8), (-.4, .55), (1.9, 1.0))]
    for s_ in (-1, 1):
        [B(T, (s_*4.2, -.42, -.05+.36*q), (.72-.05*(q % 2), .72-.05*(q % 2), .38), ROCK[(q+1) % 5], .05, jit=.02) for q in range(4)]; B(T, (s_*4.2, -.42, 1.30), (.86, .86, .18), CAP, .06); lampion(w, at(T, s_*4.2, -.42, 1.76), .62); l.append((T @ V((s_*4.2, -.42, 1.72)), 60))
module(w, 'bridge', bridge, solid=(('l', -4.2, -.42, 4.2, -.42, .36, 0),))
# 擋土牆：頂 z=0、往下埋；牆身內傾、頂石參差
def retain(T, l):
    wallstones(w, T @ frame((0, .12, 0)), 3.1, -2.5, -.10, 7, .5, .34, lo=.42, hi=1.0, ch=.08); x = -1.55
    while x < 1.5: L = min(rnd(.38, .8), 1.55-x); L = 1.55-x if 1.55-x-L < .25 else L; H = rnd(.16, .34); B(T, (x+L/2, rnd(-.05, .05), -.10+H/2), (L-.02, .56, H), random.choice(ROCK), .07, jit=.03, rz=rnd(-.06, .06), skip='z'); x += L
    [snowcap(w, T, rnd(-1.0, 1.0), .02, .12, rnd(.4, .7), .22, .12) for _ in range(2)]; [B(T, (rnd(-1.3, 1.3), -.62-rnd(0, .3), -1.3), (rnd(.3, .5), .4, .34), ROCK[i], .1, rz=rnd(0, 3), jit=.04) for i in range(2)]
module(w, 'retain', retain, solid=(('l', -1.35, .05, 1.35, .05, .30, 0),))
def step(T, l):
    x = -.98
    while x < .9: L = min(rnd(.5, 1.0), .98-x); L = .98-x if .98-x-L < .35 else L; B(T, (x+L/2, rnd(-.03, .03), -.06), (L-.02, .56, .34), random.choice(('9A948A', 'A8A196', 'AFA48F', '8E9196')), .055, jit=.02, rz=rnd(-.03, .03), skip='z'); x += L
    if rnd(0, 1) < .7: s_ = random.choice((-1, 1)); snowcap(w, T, s_*.86, 0, .08, .24, .26, .08)
[module(w, n, step) for n in ('step0', 'step1')]
def flag(T, l):
    for cx, cy, r_ in ((0, 0, .42), (.62, .30, .30), (-.30, .66, .27)): n = 7; k = [rnd(.8, 1.15) for _ in range(n)]; P = lambda z, q: [T @ V((cx+math.cos(i*2*PI/n)*r_*q*k[i], cy+math.sin(i*2*PI/n)*r_*q*k[i], z)) for i in range(n)]; w.loft([P(-.08, 1), P(.025, 1), P(.05, .88)], tint(random.choice(('9A948A', 'A8A196', 'AFA48F')), .12), cap=(0, 1), smooth=False, edge=lambda i, j: .6 if i == 1 else 0)
[module(w, n, flag) for n in ('flag0', 'flag1')]
def stump(T, l):
    n = 11; k = [1+.16*math.sin(i*2*PI/n*3)+rnd(-.05, .05) for i in range(n)]; P = lambda z, q: [T @ V((math.cos(i*2*PI/n)*q*k[i], math.sin(i*2*PI/n)*q*k[i], z)) for i in range(n)]; w.loft([P(-.2, .62), P(.05, .46), P(.22, .37), P(.52, .34)], lambda i, j: tint(('4A3A2E', '5A4636')[j % 2], .1), 'wood', cap=(0, 0), smooth=False); w.loft([P(.52, .34), P(.54, .30), P(.545, .12)], lambda i, j: tint(('C49A62', 'A87C48')[min(i, 1)], .06), cap=(0, 1), smooth=False); snowcap(w, T, .1, .08, .53, .22, .18, .08); snowcap(w, T, -.4, .3, -.03, .5, .4, .16)
module(w, 'stump', stump, solid=(('c', 0, 0, .42),))
def log(T, l):
    n = 9; P = lambda x, q, dz=0: [T @ V((x, math.cos(i*2*PI/n)*q, .27+dz+math.sin(i*2*PI/n)*q)) for i in range(n)]; w.loft([P(-1.9, .30), P(-.8, .29, .02), P(.6, .26), P(1.9, .22, -.04)][::-1], lambda i, j: tint(('4A3A2E', '5A4636', '3E3128')[j % 3], .1), 'wood', cap=(0, 0), smooth=False); [w.loft([P(x, q, dz), P(x*1.004, q*.5, dz)][::1 if x < 0 else 1], 'B88C54', cap=(0, 1), smooth=False) for x, q, dz in ((-1.9, .30, 0), (1.9, .22, -.04))]; bar(w, T, (.4, .1, .4), (.7, .5, .95), .12, .12, '4A3A2E', .03); bar(w, T, (-.7, -.1, .4), (-1.0, -.55, .8), .10, .10, '4A3A2E', .03); [snowcap(w, T, x, 0, .50, rx, .17, .12) for x, rx in ((-1.2, .55), (.1, .6), (1.3, .4))]; snowcap(w, T, .2, -.35, -.03, 1.1, .4, .18)
module(w, 'log', log, solid=(('l', -1.75, 0, 1.75, 0, .30),))
finish(w, 'fort', 2048, 24, .45, 3.0)
