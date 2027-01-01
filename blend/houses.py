"""建築區的房子：農舍、倉庫、法師塔、旅店、鐵匠鋪、穀倉、兵營，各有遠景簡化版；另有大中小三種工地。正面朝 -Y，原點在地塊正中央"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arch
from arch import *
random.seed(88); reset(); m = arch.m = Mesh('houses'); FAR = []
SM = {}
import kit; roof0, cone0 = roof, cone; BL = ('35588C', '3F659B', '2F4E7E', '4F739F', '46587A'); roof = lambda *a, **k: roof0(*a, **{'cols': BL, **k}); cone = lambda *a, **k: cone0(*(a if len(a) > 6 else (*a, BL)), **k)
WARP = {'cottage': dict(lx=.030, ly=-.01, tw=.010, sag=.35, wob=.08), 'store': dict(lx=-.028, tw=-.010, sag=.30, wob=.08), 'mage': dict(lx=.020, ly=.008, tw=.012, wob=.10), 'inn': dict(lx=-.014, ly=-.008, tw=.004, sag=.40, wob=.07), 'forge': dict(lx=.016, tw=.004, sag=.30, wob=.05), 'barn': dict(lx=.012, ly=.0, tw=-.003, sag=.50, wob=.05), 'barracks': dict(lx=.005, sag=.40, wob=.04)}
def house(name, fn, solid, far):
    SMOKE.clear(); module(m, name, warp(fn, **WARP[name]), solid); SM[name] = [[round(c, 2) for c in q] for q in SMOKE]; FAR.append((name, far))
# 農舍 5.2 × 5.0
def cottage(T, l):
    W, D = 5.2, 5.0; base(T, W, D, .95, 2, .95); sides = [(0, W, D), (PI/2, D, W), (PI, W, D), (-PI/2, D, W)]
    for i, (rz, w, d) in enumerate(sides): F = T @ frame((0, 0, 0), rz) @ frame((0, -d/2+.08, 0)); wood_wall(F, w-.2, .92, 3.0, 3, (0, 2) if i == 0 else (1,), (1,) if i == 0 else (), box_=i != 2)
    roof(m, T, W/2+.62, D/2+.55, 2.86, 6.3, 7, .52, .30, snow=.16); [gable(T @ frame((0, 0, 0), rz) @ frame((0, -D/2+.08, 0)), W/2+.45, 2.95, 6.1) for rz in (0, PI)]; door(at(T, 0, -D/2-.02), 1.15, 2.05, l, z=.18)
    P = at(T, 0, -D/2-.75); roof(m, P, 1.15, .62, 2.62, 3.5, 3, .42, .08, snow=.2); [(box(m, P, (s*.98, -.42, 1.30), (.13, .13, 2.5), WOOD[0], .03), bar(m, P, (s*.98, -.42, 2.0), (s*.98, .3, 2.55), .08, .08, WOOD[1], .02), box(m, P, (s*.98, -.42, .12), (.30, .30, .26), ROCK[1], .05)) for s in (-1, 1)]
    chimney(T, 1.75, 1.0, 0, 6.2, .85); woodpile(m, at(T, -W/2-.75, .7, 0, PI/2), .9, 6, 4, .12); barrel(m, at(T, W/2+.05, -D/2-.55), .32, .78); skirt(T, W, D)
house('cottage', cottage, [('b', 0, 0, 5.7, 5.5, 5.5), ('b', -3.3, .7, 1.2, 1.7)], (5.2, 5.0, 3.0, 6.3, 0))
# 倉庫 5.4 × 5.0：石砌底層、出挑閣樓、吊貨樑
def store(T, l):
    W, D = 5.4, 5.0; base(T, W, D, 2.7, 5, 1.35); door(at(T, 0, -D/2+.02), 2.1, 2.1, l, arch=False, z=.10); box(m, T, (0, -D/2-.05, 2.52), (W+.1, .4, .30), WOOD[0], .05)
    for i, (rz, w, d) in enumerate(((0, W, D), (PI/2, D, W), (PI, W, D), (-PI/2, D, W))): F = T @ frame((0, 0, 0), rz) @ frame((0, -d/2-.30, 0)); wood_wall(F, w+.5, 2.75, 4.7, 4, (0, 3) if i == 0 else (1, 2), (1, 2) if i == 0 else ()); corbels(F @ frame((0, .30, 0)), w, 2.74, 4)
    F = at(T, 0, -D/2-.32, 2.95); [box(m, F, (s*.42, -.04, .72), (.80, .10, 1.42), WOOD[1], .03) for s in (-1, 1)]; [bar(m, F, (s*.08, -.10, .1), (s*.76, -.10, 1.34), .06, .12, WOOD[0], .02) for s in (-1, 1)]; box(m, F, (0, -.12, 1.0), (1.5, .05, .10), IRON2, .012, k='metal')
    roof(m, T, W/2+1.0, D/2+.85, 4.55, 8.0, 7, .56, .30, snow=.12); [gable(T @ frame((0, 0, 0), rz) @ frame((0, -D/2-.28, 0)), W/2+.75, 4.68, 7.75, wn=rz == 0) for rz in (0, PI)]; bar(m, T, (0, -D/2+.3, 6.75), (0, -D/2-1.75, 6.85), .22, .26, WOOD[0], .05); H = at(T, 0, -D/2-1.55, 6.55); lathe(m, H @ frame((0, 0, 0), 0, 0, PI/2), ((-.06, .20), (-.03, .15), (.03, .15), (.06, .20)), WOOD[2], 10); iron(m, [H @ V((.15, 0, 0)), H @ V((.15, 0, -2.6))], .022, 5, ROPE); crate(m, at(T, .15, -D/2-1.55, 3.05, .4), .82); [iron(m, [T @ V((.15, -D/2-1.55, 4.2)), T @ V((.15+a*.36, -D/2-1.55+b*.36, 3.9))], .014, 4, ROPE) for a in (-1, 1) for b in (-1, 1)]
    crate(m, at(T, -2.2, -D/2-.75, 0, .2), .85); barrel(m, at(T, 2.15, -D/2-.65), .38, .92); sack(m, at(T, 2.75, -D/2-.85), .38); skirt(T, W, D)
house('store', store, [('b', 0, 0, 6.1, 5.7, 7), ('c', -2.2, -3.2, .6), ('c', 2.4, -3.2, .6)], (5.8, 5.4, 4.7, 8.0, 0))
# 法師塔 r=2.35
def mage(T, l):
    n = 14; h = .46; rows = 16; R = lambda z: 2.35-.35*min(1, z/6)+(.14 if z < .9 else 0); lathe(m, T, ((-.1, 1.9), (7.3, 1.75)), '4A4A50', 14)
    for q in range(rows):
        z = h*(q+.5); r = R(z)
        for i in range(n):
            a = (i+(q % 2)*.5)*2*PI/n
            if z < 2.4 and abs(math.atan2(math.sin(a+PI/2), math.cos(a+PI/2))) < .40: continue
            box(m, T, ((r-.18)*math.cos(a), (r-.18)*math.sin(a), z), (.50, 2*r*math.sin(PI/n)-.02, h-.018), ROCK[(i*3+q) % 5], .055, rz=a, jit=.022, skip='x')
    for z, r in ((.98, 2.42), (4.2, 2.30), (7.3, 2.42)): lathe(m, T, ((z-.11, r-.15), (z-.10, r), (z+.10, r+.02), (z+.13, r-.15)), SILL if z < 7 else WOOD[0], 14, edge=lambda i, j: .7 if i == 1 else 0)
    door(at(T, 0, -2.28), 1.1, 2.0, l, z=.18)
    for a, z in ((-.65, 3.1), (-2.5, 3.1), (.4, 5.4), (-PI/2, 5.5), (-2.75, 5.6), (1.8, 4.9)): window(T @ frame((R(z)*math.cos(a), R(z)*math.sin(a), 0), a+PI/2), 0, z, .52, 1.0, False, col='8FE3FF' if z > 4 else WARM)
    lathe(m, T, ((7.4, 2.15), (7.45, 2.75), (7.62, 2.80), (7.66, 2.15)), WOOD[1], 14); N8 = 8      # 頂層木造觀星閣
    for i in range(N8): a = (i+.5)*2*PI/N8; F = T @ frame((2.35*math.cos(a), 2.35*math.sin(a), 0), a+PI/2); box(m, F, (0, .08, 8.35), (1.85, .14, 1.5), CREAM, 0, skip='Y'); window(F, 0, 8.45, .72, .95, False, col='8FE3FF' if i % 2 else WARM); b = i*2*PI/N8; box(m, T, (2.52*math.cos(b), 2.52*math.sin(b), 8.35), (.24, .24, 1.6), WOOD[0], .04, rz=b); bar(m, T, (2.0*math.cos(b), 2.0*math.sin(b), 6.75), (2.68*math.cos(b), 2.68*math.sin(b), 7.42), .16, .18, WOOD[0], .03)
    lathe(m, T, ((9.0, 2.72), (9.2, 2.76)), WOOD[0], 8, rot=0); cone(m, T @ V((0, 0, 9.15)), 3.25, 4.6, 7, 17, snow=.10); F = at(T, 0, 0, 14.6); m.loft([[F @ V((q*math.cos(a), q*math.sin(a), z)) for a in (i*PI/3 for i in range(6))] for z, q in ((0, .03), (.45, .24), (.65, .24), (1.25, .01))], '8FE3FF', 'glow', smooth=False); [iron(m, curl(F @ frame((0, 0, 0), a), (.10, 0, .30), .28, .20, .48, -PI/2, 8), .03, 5, GOLD) for a in (i*2*PI/3 for i in range(3))]
    F = at(T, 2.9, -1.7, 0, .5); box(m, F, (0, 0, .42), (.9, .6, .10), WOOD[0], .02); [box(m, F, (s*.36, 0, .2), (.09, .5, .4), WOOD[1], .02) for s in (-1, 1)]; [lathe(m, at(F, -.25+.25*i, 0, .47), ((0, .08), (.12, .10), (.2, .035), (.3, .04)), ('8FE3FF', 'C79BFF', '7FD36B')[i], 8, 'glow') for i in range(3)]; skirt(T, 4.4, 4.4)
house('mage', mage, [('c', 0, 0, 2.55, 11), ('c', 2.9, -1.7, .55)], None)
# 旅店 8.6 × 7：二樓出挑、正面老虎窗、招牌
def inn(T, l):
    W, D = 8.6, 6.6; base(T, W, D, .95, 2, 1.05); S4 = ((0, W, D), (PI/2, D, W), (PI, W, D), (-PI/2, D, W))
    for i, (rz, w, d) in enumerate(S4):
        F = T @ frame((0, 0, 0), rz) @ frame((0, -d/2+.08, 0)); wood_wall(F, w-.2, .92, 3.15, 5 if w > 8 else 4, (0, 1, 3, 4) if i == 0 else (1, 2), (2,) if i == 0 else (), box_=i == 0); F2 = F @ frame((0, -.46, 0)); corbels(F @ frame((0, -.06, 0)), w, 3.2, 5); wood_wall(F2, w+.75, 3.2, 5.6, 5 if w > 8 else 4, (0, 1, 3, 4) if i == 0 else (0, 3))
    roof(m, T @ frame((0, 0, 0), PI/2), D/2+1.15, W/2+1.0, 5.4, 9.7, 9, .60, .36, snow=.12); [gable(T @ frame((0, 0, 0), rz) @ frame((0, -W/2-.38, 0)), D/2+.92, 5.55, 9.4) for rz in (PI/2, -PI/2)]
    P = at(T, 0, -D/2-.38); roof(m, at(P, 0, .55), 1.95, 1.85, 5.6, 8.5, 5, .50, .18, snow=.14); gable(at(P, 0, -.95), 1.75, 5.6, 8.2); box(m, P, (0, -.35, 5.2), (3.3, 1.2, .9), CREAM, 0); [box(m, P, (s*1.6, -.9, 5.2), (.26, .26, 1.0), WOOD[1], .04) for s in (-1, 1)]; window(at(P, 0, -.96), 0, 5.15, 1.2, .75, False)
    door(at(T, 0, -D/2-.02), 1.45, 2.25, l, 2, z=.18); [(box(m, T, (s*1.65, -D/2-1.42, 2.35), (.24, .24, 4.6), WOOD[0], .05), box(m, T, (s*1.65, -D/2-1.42, .20), (.50, .50, .44), ROCK[1], .07), bar(m, T, (s*1.65, -D/2-1.42, 3.7), (s*1.0, -D/2-1.42, 4.55), .13, .13, WOOD[1], .03)) for s in (-1, 1)]; box(m, T, (0, -D/2-1.42, 4.66), (3.9, .30, .26), WOOD[0], .05)
    F = at(T, -W/2-.05, -D/2-.5); iron(m, [F @ V((0, .3, 4.0)), F @ V((-.4, -.2, 4.25)), F @ V((-1.0, -.35, 4.15))], .035, 6); Sg = at(F, -.62, -.27, 3.45, .24); [chain(m, Sg @ V((s*.40, 0, .42)), Sg @ V((s*.40, 0, .72)), .05) for s in (-1, 1)]; box(m, Sg, (0, 0, 0), (1.15, .09, .82), WOOD[1], .03); [box(m, Sg, (0, 0, s*.40), (1.25, .14, .09), GOLD2, .02) for s in (-1, 1)]; [(lathe(m, at(Sg, -.05, s*.06, -.22, 0), ((0, .17), (.36, .19)), GOLD, 8), box(m, Sg, (.17, s*.07, -.04), (.08, .05, .26), GOLD, .02)) for s in (-1, 1)]
    chimney(T, 2.6, 1.3, 5.0, 10.4, 1.05); table(m, at(T, 3.1, -D/2-1.55, 0, .1)); barrel(m, at(T, -2.6, -D/2-.85), .40, .95); barrel(m, at(T, -3.4, -D/2-.8), .38, .9); barrel(m, at(T, -3.0, -D/2-.85, .94), .33, .75); skirt(T, W, D)
house('inn', inn, [('b', 0, 0, 9.4, 7.4, 8), ('c', 1.65, -4.72, .3), ('c', -1.65, -4.72, .3), ('b', 3.1, -4.85, 1.9, 1.8), ('l', -3.4, -4.1, -2.6, -4.15, .45)], (9.2, 7.2, 5.6, 9.7, 1))
# 鐵匠鋪 8.2 × 6.2：石屋加開放鍛爐棚
def forge(T, l):
    W, D = 5.2, 6.2; H = at(T, -1.7, 0); base(H, W, D, 3.0, 6, .95); [window(H @ frame((0, 0, 0), rz) @ frame((0, -d/2-.10, 0)), x, 1.8, .7, .95, True) for rz, d, x in ((0, D, -1.75), (0, D, 1.75), (-PI/2, W, -1.2), (-PI/2, W, 1.2), (PI, D, 0))]; door(at(H, 0, -D/2-.02), 1.2, 2.05, l, z=.10); box(m, H, (0, 0, 3.08), (W+.5, D+.5, .26), WOOD[0], .06); roof(m, H, W/2+.75, D/2+.65, 3.05, 6.7, 7, .56, .30, cols=('3B4A63', '46587A', '34425A', '51648A'), snow=.10); [gable(H @ frame((0, 0, 0), rz) @ frame((0, -D/2+.05, 0)), W/2+.5, 3.2, 6.5) for rz in (0, PI)]
    S = at(T, 2.65, -.3); [(box(m, S, (1.55, y, 1.35), (.24, .24, 2.7), WOOD[0], .05), box(m, S, (1.55, y, .16), (.48, .48, .36), ROCK[2], .07), bar(m, S, (1.55, y, 2.0), (.8, y, 2.9), .12, .12, WOOD[1], .03)) for y in (-2.5, 2.5)]; [bar(m, S, (1.55, -2.8, z), (1.55, 2.8, z), .20, .24, WOOD[1], .04) for z in (2.72,)]
    for i in range(8): y0 = -2.8+.7*i; [box(m, at(S, .28, y0+.35, 3.10, 0, 0, .28), (-1.45+.72*(k+.5)+0, 0, .05*(k % 2)), (.76, .68, .07), ('3B4A63', '46587A', '34425A', SNOW)[(i*3+k*5) % 4], .02, jit=.012) for k in range(4)]
    F = at(T, 1.75, 1.35); [box(m, F, (x, y, .24+.48*q), (.60, .56, .46), ROCK[(q+int(x*3)) % 5], .05, jit=.02) for q in range(2) for x in (-.6, 0, .6) for y in (-.3, .3)]; box(m, F, (0, 0, 1.0), (1.95, 1.3, .14), SILL, .04); heap(m, at(F, 0, -.05, 1.05), .55, 'coal', 18); lathe(m, F, ((1.07, .42), (1.17, .30), (1.20, .05)), 'FF7A2A', 9, 'glow'); flames(m, at(F, 0, 0, 1.10), .24, .60); l.append((F @ V((0, -.4, 1.7)), 260)); m.loft([[F @ V((a*w, .10+b*d, z)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z, w, d in ((2.1, .95, .62), (2.8, .48, .40), (3.0, .44, .38))], ROCK[2], smooth=False, cap=(0, 0), edge=lambda i, j: .4); [box(m, F, (a*.85, .10+b*.52, 1.58), (.16, .16, 1.1), IRON2, .03, k='metal') for a in (-1, 1) for b in (-1, 1)]; chimney(T, 1.75, 1.45, 2.95, 7.4, .95)
    anvil(m, at(T, 2.4, -1.0, 0, .5)); lathe(m, at(T, 3.5, -.2), ((0, .32), (.46, .40)), lambda i, j: tint(WOOD[j % 3], .06), 11, 'wood', cap=(1, 0)); lathe(m, at(T, 3.5, -.2), ((.38, .37), (.385, .01)), '1C3A52', 11, cap=(0, 0)); B_ = at(T, .95, .4, .7, .3); m.loft([[B_ @ V((y, q*.32*math.cos(a), q*.24*math.sin(a))) for a in (i*PI/4 for i in range(8))] for y, q in ((-.55, .6), (-.35, 1), (.2, .8), (.5, .15), (.8, .12))], '6B4528'); W_ = at(T, 1.02, -1.4, 0, PI/2)
    for i in range(5): x = -1.0+.42*i; bar(m, at(W_, 0, -.12), (x, 0, 1.4), (x, 0, 2.0+.1*(i % 2)), .035, .035, IRON2, .006, k='metal'); box(m, at(W_, 0, -.12), (x, -.01, 1.36), (.16, .06, .12) if i % 2 else (.07, .06, .24), STEEL, .015)
    box(m, at(W_, 0, -.05), (0, 0, 2.1), (2.3, .08, .12), WOOD[0], .02); rack(m, at(T, .75, -D/2-1.0), 2.2); banner(m, at(H, 2.1, -D/2-.55, 2.95), .8, 1.9); snowcap(m, T, 3.1, .5, 2.9, .9, 1.7, .16, 10); skirt(H, W, D)
house('forge', forge, [('b', -1.7, 0, 5.8, 6.8, 6), ('b', 1.75, 1.35, 1.95, 1.5, 7), ('c', 2.4, -1.0, .5), ('c', 3.5, -.2, .45), ('c', 4.2, -2.8, .28), ('c', 4.2, 2.2, .28), ('l', -.35, -4.1, 1.85, -4.1, .5)], (7.6, 6.2, 3.1, 6.7, 0))
# 穀倉 11 × 8.6
def barn(T, l):
    W, D = 9.2, 10.4; base(T, W, D, 1.2, 2, 1.75); S4 = ((0, W, D), (PI/2, D, W), (PI, W, D), (-PI/2, D, W))
    for i, (rz, w, d) in enumerate(S4):
        F = T @ frame((0, 0, 0), rz) @ frame((0, -d/2+.10, 0)); n = round(w/.36); [box(m, F, (-w/2+w*(j+.5)/n, .02+rnd(-.012, .012), 2.75), (w/n-.02, .10, 3.15), ('8A3B2E', '9C4636', '7A3328')[(j*5) % 3], .015, k='wood', skip='Yz') for j in range(n) if not (i == 0 and abs(-w/2+w*(j+.5)/n) < 1.75)]; [box(m, F, (0 if i or z > 4 else s*3.15, -.08, z), (w+.2 if i or z > 4 else 2.8, .22, .24), CANVAS, .04) for z in (1.32, 4.25) for s in ((-1, 1) if not i and z < 4 else (1,))]; k = 4 if w < 10 else 5
        for j in range(k+1): x = -w/2+w*j/k; box(m, F, (x, -.07, 2.75), (.24, .22, 3.1), CANVAS, .04) if not (i == 0 and abs(x) < 1.7) else None
        if i: [bar(m, F, (-w/2+w*(j+.08)/k, -.06, 1.5), (-w/2+w*(j+.92)/k, -.06, 4.1), .14, .15, CANVAS, .03) for j in range(k) if j % 2]; [window(F, -w/2+w*(j+.5)/k, 2.8, .8, .9, True) for j in range(k) if j % 2 == 0]
    for s in (-1, 1):      # 對開大門，半掩
        F = at(T, s*1.72, -D/2-.02, 0, s*.55); [box(m, F, (-s*(.14+.275*j), 0, 1.75), (.265, .09, 3.3), ('9C4636', '8A3B2E')[j % 2], .015, k='wood') for j in range(6)]; [box(m, F, (-s*.83, -.07, z), (1.65, .06, .18), CANVAS, .02) for z in (.25, 1.75, 3.25)]; bar(m, F, (-s*.1, -.08, .35), (-s*1.55, -.08, 1.65), .05, .16, CANVAS, .02); bar(m, F, (-s*1.55, -.08, 1.85), (-s*.1, -.08, 3.15), .05, .16, CANVAS, .02)
    m.poly([T @ V((x, -D/2+.9, z)) for x, z in ((-1.7, 0), (1.7, 0), (1.7, 3.4), (-1.7, 3.4))], '1E1612'); [box(m, T, (s*1.80, -D/2, 1.9), (.30, .42, 3.8), WOOD[0], .05) for s in (-1, 1)]; box(m, T, (0, -D/2-.03, 3.62), (3.95, .44, .32), WOOD[0], .05); hay(m, at(T, .6, -D/2+.35, 0, .3)); hay(m, at(T, -.5, -D/2+.5, 0, -.2))
    pw = .72; X, L, ZE, ZR = W/2+.75, D/2+.75, 4.15, 9.6; roof(m, T, X, L, ZE, ZR, 9, .66, .30, pw=pw, snow=.12)
    for rz in (0, PI):
        F = T @ frame((0, 0, 0), rz) @ frame((0, -D/2+.05, 0)); X2 = W/2; Z = lambda x: ZE+(ZR-ZE)*max(0, 1-abs(x)/X)**pw-.12; n = 26; [m.loft([[F @ V((x, 0, 4.2)), F @ V((x+2*X2/n-.02, 0, 4.2))], [F @ V((x, 0, max(4.25, Z(x)))), F @ V((x+2*X2/n-.02, 0, max(4.25, Z(x+2*X2/n))))]], ('8A3B2E', '9C4636', '7A3328')[(j*5) % 3], 'wood', cap=(0, 0), close=False) for j, x in enumerate(-X2+2*X2*j/n for j in range(n))]; box(m, F, (0, -.08, 6.9), (W*.72, .22, .22), CANVAS, .04); [bar(m, F, (s*W*.33, -.08, 4.4), (s*.7, -.08, 6.8), .15, .16, CANVAS, .03) for s in (-1, 1)]; window(F, 0, 5.55, 1.1, 1.3, True)
    bar(m, T, (0, -D/2, 8.4), (0, -D/2-1.7, 8.5), .22, .26, WOOD[0], .05); iron(m, [T @ V((0, -D/2-1.5, 8.4)), T @ V((0, -D/2-1.5, 5.6))], .022, 5, ROPE); hay(m, at(T, 0, -D/2-1.5, 5.05, .3), 1.0, .56, .5); [(lampion(m, at(T, s*2.35, -D/2-.42, 3.05), .7, False), l.append((T @ V((s*2.35, -D/2-.5, 3.0)), 70)), iron(m, [T @ V((s*2.35, -D/2, 3.7)), T @ V((s*2.35, -D/2-.42, 3.8)), T @ V((s*2.35, -D/2-.42, 3.6))], .022, 5)) for s in (-1, 1)]
    c = T @ V((0, 1.5, 9.7)); m.block(M.Translation(c), (1.5, 1.5, 1.4), 'D9CDB2', .05); cone(m, c+V((0, 0, .7)), 1.35, 1.9, 4, 9); [hay(m, at(T, -W/2-1.0, y, z, PI/2+r)) for y, z, r in ((-2.2, 0, 0), (-.9, 0, .1), (-1.5, .55, -.1))]; barrel(m, at(T, 3.6, -D/2-.65), .42, 1.0, False); skirt(T, W, D)
house('barn', barn, [('b', 0, 0, 9.8, 11, 8), ('b', -5.6, -1.5, 1.0, 2.8), ('c', 3.6, -5.85, .5)], (9.6, 10.8, 4.2, 9.6, 0))
# 兵營 12 × 8：石砌長屋、角塔、旗幟
def barracks(T, l):
    W, D = 11.0, 7.6; base(T, W, D, 3.4, 6, 1.1); S4 = ((0, W, D), (PI/2, D, W), (PI, W, D), (-PI/2, D, W))
    for i, (rz, w, d) in enumerate(S4):
        F = T @ frame((0, 0, 0), rz) @ frame((0, -d/2, 0)); [window(F @ frame((0, -.10, 0)), x, 2.05, .62, 1.15, False) for x in ((-4.2, -2.5, 2.5, 4.2) if i == 0 else (-2.0, 2.0) if i % 2 else (-4, 0, 4))]; corbels(F @ frame((0, .02, 0)), w, 3.42, 6 if w > 9 else 4); wood_wall(F @ frame((0, -.34, 0)), w+.6, 3.45, 5.7, 7 if w > 9 else 5, (1, 3, 5) if w > 9 else (1, 3))
        for x in ((-W/2+.1, -3.35, -1.65, 1.65, 3.35, W/2-.1) if w > 9 else ()): [box(m, F, (x, -.22-.10*(3-q), .52+q*1.0), (.62, .62+.16*(3-q), .98), ROCK[(q+int(x*2)) % 5], .07, jit=.02) for q in range(3)]; box(m, F, (x, -.26, 3.12), (.72, .72, .2), SILL, .05)
    roof(m, T @ frame((0, 0, 0), PI/2), D/2+1.15, W/2+1.0, 5.5, 10.2, 9, .64, .36, snow=.12); [gable(T @ frame((0, 0, 0), rz) @ frame((0, -W/2-.30, 0)), D/2+.92, 5.65, 9.9) for rz in (PI/2, -PI/2)]
    P = at(T, 0, -D/2-.34); roof(m, at(P, 0, .5), 1.9, 1.7, 5.75, 8.7, 5, .52, .16, snow=.14); gable(at(P, 0, -.9), 1.72, 5.7, 8.4); box(m, P, (0, -.3, 5.55), (3.2, 1.1, .5), CREAM, 0); box(m, P, (0, -.88, 5.35), (3.5, .28, .26), WOOD[0], .05); [bar(m, P, (s*1.5, 0, 4.3), (s*1.5, -.85, 5.25), .17, .18, WOOD[0], .04) for s in (-1, 1)]
    door(at(T, 0, -D/2-.10), 1.7, 2.45, l, 2, z=.36); box(m, T, (0, -D/2-.45, 3.72), (.62, .22, .70), GOLD, .08, taper=1.15); box(m, T, (0, -D/2-.58, 3.76), (.28, .08, .28), BLUE2, .04, ry=PI/4); [banner(m, at(T, x, -D/2-.78, 5.3), .95, 2.5) for x in (-3.35, 3.35)]
    C = at(T, W/2+.4, D/2-.6); n = 12      # 圓角塔
    for q in range(18):
        for i in range(n): a = (i+(q % 2)*.5)*2*PI/n; r = 1.75+(.12 if q < 2 else 0); box(m, C, ((r-.16)*math.cos(a), (r-.16)*math.sin(a), .23+.46*q), (.44, 2*r*math.sin(PI/n)-.02, .445), ROCK[(i*3+q) % 5], .05, rz=a, jit=.02, skip='x')
    lathe(m, C, ((-.1, 1.4), (8.4, 1.4)), '4A4A50', 12); [window(C @ frame((1.74*math.cos(a), 1.74*math.sin(a), 0), a+PI/2), 0, z, .42, .95, False) for a, z in ((-.6, 2.4), (-1.6, 4.6), (.5, 5.2), (1.6, 3.4), (-.4, 6.9), (-2.2, 7.0), (1.4, 7.0))]; lathe(m, C, ((8.1, 1.6), (8.2, 2.05), (8.42, 2.1), (8.46, 1.5)), SILL, 12, edge=lambda i, j: .6); cone(m, C @ V((0, 0, 8.42)), 2.35, 4.3, 7, 14, snow=.08); chimney(T, -3.2, 1.4, 5.2, 11.0, 1.0); rack(m, at(T, -3.4, -D/2-1.7), 2.2); [barrel(m, at(T, x, -D/2-1.2), .38, .9) for x in (4.6, 5.4)]; skirt(T, W, D)
house('barracks', barracks, [('b', 0, 0, 11.8, 8.6, 9), ('c', 5.9, 3.2, 1.95, 12), ('l', -4.5, -5.5, -2.3, -5.5, .5), ('l', 4.6, -5.0, 5.4, -5.0, .42)], (11.6, 8.2, 5.7, 10.2, 1))
# 工地：地基、鷹架、備料
def site(W, D, H):
    def f(T, l):
        for i, (rz, w, d) in enumerate(((0, W, D), (PI/2, D, W), (PI, W, D), (-PI/2, D, W))):
            F = T @ frame((0, 0, 0), rz) @ frame((0, -d/2, 0)); g = 1.0 if i == 0 else 0
            for s in (-1, 1) if g else (0,): wallstones(m, F @ frame((s*(w/2+g)/2, 0, 0)), (w/2-g) if g else w, 0, .5 if (i+s) % 2 else .95, 1 if (i+s) % 2 else 2, .5, .08, lo=.5, hi=1.0, ch=.06)
        box(m, T, (0, 0, .03), (W-.6, D-.6, .06), '6B5D50', 0); hs = [H, H*.72, H, H*.45]
        for k, (a, b) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))): box(m, T, (a*W/2, b*D/2, hs[k]/2), (.26, .26, hs[k]), WOOD[1], .04); box(m, T, (a*W/2, b*D/2, hs[k]+.02), (.34, .34, .12), 'C49A68', .02, k='wood')
        bar(m, T, (-W/2, D/2, H*.44), (W/2, D/2, H*.70), .22, .24, 'B98B58', .04, k='wood') if 0 else bar(m, T, (W/2, -D/2, H*.70), (W/2, D/2, H*.70), .22, .24, 'B98B58', .04, k='wood'); bar(m, T, (-W/2, -D/2, H*.43), (-W/2, D/2, H*.43), .20, .22, 'A77A4B', .04, k='wood'); [box(m, T, (-W/2+W*(j+.5)/round(W/1.1), D/2, H*.35), (.18, .18, H*.70), 'B98B58', .03, k='wood') for j in range(1, round(W/1.1)-1)]
        y = D/2+.85; n = max(2, round(W/2.0))      # 後側鷹架
        for j in range(n+1): x = -W/2+W*j/n; [log(m, T @ V((x, y+q, 0)), T @ V((x, y+q, H+.8)), .055, 6) for q in (0, .85)]; [log(m, T @ V((x, y-.15, z)), T @ V((x, y+1.0, z)), .045, 6) for z in (1.7, 3.3) if z < H+.5]
        for z in (1.78, 3.38):
            if z < H+.5: [box(m, T, (rnd(-.1, .1), y+.08+.22*k, z), (W+.5, .20, .05), ('B98B58', 'A77A4B')[k % 2], .01, k='wood', jit=.012) for k in range(4)]
        [bar(m, T, (-W/2+W*j/n, y+.9, .3), (-W/2+W*(j+1)/n, y+.9, 1.6), .05, .06, WOOD[1], .01) for j in range(n)]; ladder(m, T @ V((W/2-.4, y+1.5, 0)), T @ V((W/2-.4, y+.9, 2.7))); planks(m, at(T, -.3, .2, .05, .3), min(2.4, W*.45)); [box(m, T, (W*.28+.5*(i % 2), -D*.22+.42*(i//2), .28), (.46, .38, .34), ROCK[i % 5], .05, rz=rnd(-.1, .1), jit=.02) for i in range(4)]; crate(m, at(T, -W*.32, -D*.28, .06, .3), .7, True, 'coal'); barrel(m, at(T, -W*.10, -D*.34, .05), .32, .75, False)
        for s in (-1, 1): bar(m, T, (s*.95, -D/2-1.0, 0), (s*.95, -D/2-1.0, 1.5), .10, .10, WOOD[0], .02)
        box(m, T, (0, -D/2-1.04, 1.25), (2.1, .08, .55), 'B98B58', .02, k='wood'); box(m, T, (0, -D/2-1.10, 1.25), (.34, .04, .34), GOLD, .02, ry=PI/4); [snowcap(m, T, rnd(-W/2, W/2), rnd(-D/2, D/2), .06, rnd(.5, 1.1), rnd(.4, .8), rnd(.12, .25)) for _ in range(int(W))]
    return f
for n, W, D, H in (('siteS', 4.8, 4.6, 2.8), ('siteM', 7.6, 6.2, 3.6), ('siteL', 10, 8, 4.0)): module(m, n, site(W, D, H), [('b', 0, D/2, W+.5, .7), ('b', 0, D/2+1.3, W+.5, 1.2), ('b', -W/2, 0, .7, D), ('b', W/2, 0, .7, D), ('b', -(W/4+.5), -D/2, W/2-1, .7), ('b', W/4+.5, -D/2, W/2-1, .7), ('b', -.3, .2, 2.2, 1.6), ('c', W*.32, -D*.16, .7), ('c', -W*.32, -D*.28, .55), ('l', -.95, -D/2-1.0, .95, -D/2-1.0, .12)]); SM[n] = []
# 遠景版：跟近景同樣的歪斜，切換時不跳
ZS = {'cottage': .95, 'store': 2.7, 'inn': .95, 'forge': 2.6, 'barn': 1.2, 'barracks': 3.4}
def far(name, q):
    def f(T, l):
        if q is None: farcone(T, 0, 0, 2.3, 9.1, 13.8, BL); return
        W, D, ZE, ZR, cross = q; farhouse(T, 0, 0, W-.4, D-.4, min(ZS[name], ZE-.4), ZE, ZR, cross, BL, 'E3D2AC' if name != 'barn' else '8A3B2E', .72 if name == 'barn' else 1.3, None if name != 'barn' else (CANVAS, CANVAS, WOOD[2]))
        if name == 'barracks': farcone(T, 5.9, 3.2, 1.75, 8.4, 12.7, BL)
    return f
for n, q in FAR: module(m, n+'F', warp(far(n, q), **WARP[n]))
KIT['smoke'] = SM; finish(m, 'houses', 3072 if not FAST else 2048, 16, .45, 3.0)
