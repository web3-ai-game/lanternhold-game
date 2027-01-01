"""大廳：全要塞最大的一棟。石砌底層、木架上層、三座山牆、門樓鐘塔、兩座圓塔。原點在正中央，正門朝 +X（遊戲的東）；本地 X 沿正面、-Y 朝正門"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arch
from arch import *
random.seed(41); reset(); h = m = arch.m = Mesh('town'); L = []; T = frame((0, 0, 0), PI/2); W, D = 20.0, 12.0; Z1, Z2 = 4.2, 7.6
S4 = ((0, W, D), (PI/2, D, W), (PI, W, D), (-PI/2, D, W)); base(T, W, D, Z1, 8, 2.3)
def buttress(F, x, z=Z1): [box(m, F, (x, -.30-.13*(3-q), z*(q+.5)/4), (.80, .74+.18*(3-q), z/4-.02), ROCK[(q*2+int(x*3)) % 5], .08, jit=.02) for q in range(4)]; box(m, F, (x, -.34, z-.05), (.94, .92, .24), SILL, .06); snowcap(m, F, x, -.55, z+.05, .36, .26, .12)
for i, (rz, w, d) in enumerate(S4):
    F = T @ frame((0, 0, 0), rz) @ frame((0, -d/2, 0)); n = 9 if w > 15 else 5; [buttress(F, x) for x in ((-9.7, -5.0, 5.0, 9.7) if i == 0 else (-9.7, -5, 0, 5, 9.7) if i == 2 else (-5.6, 0, 5.6))]
    for x in ((-8.1, -6.6, 6.6, 8.1) if i == 0 else (-7.4, -2.5, 2.5, 7.4) if i == 2 else (-2.8, 2.8)): window(F @ frame((0, -.12, 0)), x, 2.45, .72, 1.75, False); [box(m, F, (x+a*.50, -.18, 2.45), (.26, .34, 2.1), SILL, .05) for a in (-1, 1)]; box(m, F, (x, -.18, 3.62), (1.35, .38, .30), SILL, .06)
    [box(m, F, (-w/2+w*(j+.5)/round(w), -.10, Z1+.06), (w/round(w)-.015, .62, .26), SILL, .05, jit=.01) for j in range(round(w))]; corbels(F @ frame((0, -.06, 0)), w, Z1+.32, 8 if w > 15 else 5); wood_wall(F @ frame((0, -.42, 0)), w+.7, Z1+.30, Z2, n, tuple(range(0, n, 2)) if i else (0, 2, 6, 8), (3, 4, 5) if i == 0 else ())
R = T @ frame((0, 0, 0), PI/2); roof(m, R, D/2+1.55, W/2+1.35, Z2-.25, 14.6, 11, .66, .55, snow=.12); [gable(T @ frame((0, 0, 0), rz) @ frame((0, -W/2-.40, 0)), D/2+1.2, Z2-.05, 14.2) for rz in (PI/2, -PI/2)]
for s in (-1, 1):      # 兩側前凸山牆
    P = at(T, s*7.3, -D/2-.42); box(m, P, (0, .2, (Z1+Z2)/2+.15), (4.7, 2.2, Z2-Z1-.3), CREAM, 0, skip='Y'); wood_wall(at(P, 0, -.92), 4.75, Z1+.30, Z2, 3, (0, 1, 2), box_=True); corbels(at(P, 0, -.60), 4.5, Z1+.30, 3); roof(m, at(P, 0, 1.0), 3.05, 2.55, Z2-.15, 12.4, 8, .56, .24, snow=.14); gable(at(P, 0, -1.0), 2.75, Z2, 12.0); banner(m, at(P, 0, -1.52, Z1+.2), 1.35, 3.1)
# 門樓：高出屋脊的石塔，上面是鐘燈
P = at(T, 0, -D/2-1.0); g = 2.05
for i, (rz, w) in enumerate(((0, 6.2), (PI/2, 4.6), (-PI/2, 4.6))):
    F = P @ frame((0, 0, 0), rz) @ frame((0, -(2.3 if i == 0 else 3.1), 0))
    if i == 0: [wallstones(m, F @ frame((s*(w/2+g)/2, 0, 0)), w/2-g, 0, 4.6, 9, .7, .15, lo=.5, hi=1.1, ch=.07) for s in (-1, 1)]; wallstones(m, F, w, 4.6, 9.2, 8, .7, .0, lo=.6, hi=1.2, ch=.07)
    else: wallstones(m, F, w, 0, 9.2, 17, .7, .15, lo=.6, hi=1.2, ch=.07)
    if i == 0: [window(F @ frame((0, -.05, 0)), x, 7.0, .74, 1.7, False) for x in (-1.0, 0, 1.0)]; [box(m, F, (x, -.16, 7.0), (.24, .34, 2.1), SILL, .05) for x in (-1.5, -.5, .5, 1.5)]; box(m, F, (0, -.16, 8.18), (3.5, .40, .30), SILL, .06)
    [box(m, F, (0, -.12, z), (w+.35, .42, .28), SILL, .06) for z in ((5.75, 9.2) if i == 0 else (9.2,))]
for a in (-1, 1): [box(m, P, (a*3.1, -2.3, .5+q*.98), (.95-.12*(q % 2), .95-.12*(q % 2), .96), SILL if q % 2 else ROCK[1], .09, jit=.02, skip='z') for q in range(9)]; [box(m, P, (a*3.1, 2.3, 7.0+q*.98), (.9, .9, .96), SILL if q % 2 else ROCK[1], .09, jit=.02) for q in range(2)]
F = at(P, 0, -2.3); arc = [(-g, 0), (-g, 1.3), (-g, 2.6), (-g*.93, 3.3), (-g*.66, 4.0), (0, 4.45), (g*.66, 4.0), (g*.93, 3.3), (g, 2.6), (g, 1.3), (g, 0)]
for i in range(10): a, b = arc[i], arc[i+1]; m.beam(F @ V((a[0], -.12, a[1])), F @ V((b[0], -.12, b[1])), 1.0, .56, ROCK[i % 5] if i % 2 else SILL, .09, up=UP(F), jit=.02)
box(m, F, (0, -.62, 4.75), (.85, .40, 1.0), GOLD, .10, taper=1.2); box(m, F, (0, -.86, 4.80), (.40, .10, .40), BLUE2, .05, ry=PI/4)
for s in (-1, 1):      # 雙開大門：直板、鐵條、金環
    [box(m, F, (s*(.17+.325*j), .30, 1.95), (.315, .16, 3.9), WOOD[(j*2+1) % 3], .03) for j in range(6)]; [box(m, F, (s*1.0, .19, z), (1.9, .07, .24), GOLD2, .02) for z in (.6, 2.0, 3.3)]; rivets(m, F, [(s*(.25+.38*j), .13, z) for z in (.6, 2.0, 3.3) for j in range(5)], .07, GOLD); lathe(m, F @ frame((s*.30, .12, 1.55), 0, PI/2), ((-.02, .17), (0, .20), (.03, .17)), GOLD, 10)
    lampion(m, at(F, s*2.95, -1.05, 3.15), 1.05); iron(m, [F @ V((s*2.95, -.2, 4.0)), F @ V((s*2.95, -.7, 4.25)), F @ V((s*2.95, -1.05, 4.05))], .045, 6); L.append((F @ V((s*2.95, -1.2, 3.1)), 150)); banner(m, at(F, s*2.62, -.55, 8.9), .95, 3.0)
for q in range(4): box(m, F, (0, -.75-.50*q, .56-.18*q-.13), (5.6+1.0*q, 1.7, .26), SILL, .06, jit=.01); [box(m, F, (s*(3.05+.5*q), -.75-.5*q, .5-.18*q), (.5, 1.0, .5), ROCK[q], .07) for s in (-1, 1)] if q == 0 else None
[(box(m, P, (0, 0, 9.42), (7.2, 5.6, .32), WOOD[0], .08)), [box(m, P, (a*3.2, b*2.4, 10.75), (.42, .42, 2.5), WOOD[0], .07) for a in (-1, 1) for b in (-1, 1)], [box(m, P, (a*1.1, b*2.45, 10.75), (.28, .28, 2.5), WOOD[1], .05) for a in (-1, 1) for b in (-1, 1)], [box(m, P, (a*3.25, 0, 10.75), (.28, .28, 2.5), WOOD[1], .05) for a in (-1, 1)]]
for rz, w, d in ((0, 6.6, 4.95), (PI, 6.6, 4.95), (PI/2, 4.9, 6.6), (-PI/2, 4.9, 6.6)): F2 = P @ frame((0, 0, 0), rz) @ frame((0, -d/2, 0)); [box(m, F2, (-w/2+w*(j+.5)/round(w*2.6), -.05, 10.0), (w/round(w*2.6)-.015, .11, .95), WOOD[(j*2) % 3], .02) for j in range(round(w*2.6))]; box(m, F2, (0, -.10, 10.5), (w+.2, .22, .16), WOOD[0], .03)
C = P @ V((0, 0, 9.6)); m.loft([ring(C+V((0, 0, z)), r, r, 6) for z, r in ((.2, .75), (1.1, 1.0), (2.0, .75))], 'FFC24A', 'glow'); [m.beam(C+V((1.02*math.cos(a), 1.02*math.sin(a), .1)), C+V((1.02*math.cos(a), 1.02*math.sin(a), 2.2)), .14, .14, GOLD2, .02) for a in (i*PI/3 for i in range(6))]; L.append((C+V((0, 0, 1.2)), 420)); box(m, P, (0, 0, 12.1), (7.3, 5.8, .34), WOOD[0], .08)
S = P @ frame((0, 0, 12.2)); e1, e2 = 4.35, 3.55; f = lambda t: ((e1*(1-t)**1.25+.04), (e2*(1-t)**1.25+.04), 6.4*t); m.loft([[S @ V((a*f(t/7)[0], b*f(t/7)[1], f(t/7)[2])) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for t in range(8)], '1E3A63', smooth=False)
for sd in range(4):
    Q = S @ frame((0, 0, 0), sd*PI/2); ax = (lambda t: (f(t)[0], f(t)[1])) if sd % 2 == 0 else (lambda t: (f(t)[1], f(t)[0]))
    for q in range(10):
        t0, t1 = max(0, q/10-.012), min(.985, (q+1.25)/10); (a0, b0), (a1, b1) = ax(t0), ax(t1); z0, z1 = 6.4*t0, 6.4*t1; n = max(1, round(2*a0/.55))
        for j in range(n): u0, u1 = -1+2*j/n+.01, -1+2*(j+1)/n-.01; c = tint(SNOW if rnd(0, 1) < .13 else random.choice(ROOF), .12); o = rnd(.10, .15); k = m.pts([Q @ V(p) for p in ((u0*a0, -b0-.05, z0), (u1*a0, -b0-.05, z0), (u1*a0*.99, -b0*.985-o, z0+.10), (u0*a0*.99, -b0*.985-o, z0+.10), (u1*a1, -b1-.02, z1), (u0*a1, -b1-.02, z1))]); ou = rnd(0, 8); [m.face([k+i for i in fc], c, uv, ed) for fc, uv, ed in (((0, 1, 2, 3), [(ou, ou), (ou+.27, ou), (ou+.27, ou+.05), (ou, ou+.05)], .6), ((3, 2, 4, 5), [(ou, ou+.05), (ou+.27, ou+.05), (ou+.27, ou+.4), (ou, ou+.4)], 0))]
    for q in range(7): (a0, b0), (a1, b1) = ax(q/7), ax((q+1)/7); m.beam(Q @ V((-a0, -b0, 6.4*q/7+.08)), Q @ V((-a1, -b1, 6.4*(q+1)/7+.08)), .26, .26, GOLD if q in (0, 6) else WOOD[0], .05)
lathe(m, at(S, 0, 0, 6.2), ((0, .26), (.25, .32), (.42, .15), (.62, .24), (.85, .11), (2.1, .015)), GOLD, 8)
# 後側兩座圓塔
for s in (-1, 1):
    C2 = at(T, s*(W/2+.2), D/2-.6); n = 14; lathe(m, C2, ((-.1, 1.75), (10.6, 1.75)), '4A4A50', 14)
    for q in range(23):
        for i in range(n): a = (i+(q % 2)*.5)*2*PI/n; r = 2.12+(.16 if q < 2 else 0); box(m, C2, ((r-.18)*math.cos(a), (r-.18)*math.sin(a), .23+.46*q), (.48, 2*r*math.sin(PI/n)-.02, .445), ROCK[(i*3+q) % 5], .055, rz=a, jit=.022, skip='x')
    [window(C2 @ frame((2.14*math.cos(a), 2.14*math.sin(a), 0), a+PI/2), 0, z, .46, 1.05, False) for a, z in ((-PI/2+s*.5, 3.0), (-PI/2+s*1.1, 5.4), (-PI/2+s*.3, 7.4), (PI/2, 4.4), (PI/2-s*.9, 7.0))]; lathe(m, C2, ((10.3, 1.95), (10.42, 2.5), (10.68, 2.55), (10.74, 1.8)), SILL, 14, edge=lambda i, j: .6); [bar(m, C2, (1.95*math.cos(a), 1.95*math.sin(a), 9.7), (2.45*math.cos(a), 2.45*math.sin(a), 10.38), .18, .2, WOOD[0], .03) for a in (i*2*PI/14 for i in range(14))]
    [(box(m, C2 @ frame((0, 0, 0), a), (0, -2.05, 11.4), (.98, .12, 1.4), CREAM, 0), m.poly([C2 @ frame((0, 0, 0), a) @ V((x, -2.13, z)) for x, z in ((-.26, 11.0), (.26, 11.0), (.26, 11.95), (-.26, 11.95))], WARM, 'glow'), box(m, C2 @ frame((0, 0, 0), a+PI/14), (0, -2.12, 11.4), (.18, .2, 1.45), WOOD[0], .03)) for a in (i*2*PI/14 for i in range(14))]; cone(m, C2 @ V((0, 0, 12.1)), 2.95, 5.2, 9, 18, snow=.10)
chimney(T, -5.6, 2.6, 8.5, 16.0, 1.25); chimney(T, 4.2, 2.8, 8.5, 15.4, 1.1); skirt(T, W, D); [snowcap(m, T, x, y, 0, 1.5, .8, .5) for x, y in ((-9, -7.4), (9.2, -7.6), (-6, 7), (3, 7.2))]
print('EXPORT- 煙囪', [[round(q, 2) for q in p] for p in SMOKE]); o = h.done(sharp=42); bake(o, 'town', 2048, 24, near=.5, far=4.0, lights=L); out([o], 'town')
