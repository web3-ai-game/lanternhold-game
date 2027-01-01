"""M4.5 自家屋子的外觀：木架小屋＋後面的升降井塔，五個等級各加一件外掛。門面朝 -Y；窗是真的挖空，屋裡看得到外面"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from homelib import *
rand(645); reset(); m = arch.m = Mesh('hut'); LP = ('3A5F96', '34548A', '456FA8', '2E4C7C')
WH = (1.02, 2.38)      # 窗的上下緣，寬 1.2
def shell(T, w, z0, z1, holes, y=0, studs=6):
    """一面外牆：石座、灰泥、木架；holes 是窗洞與門洞 (x0,x1,z0,z1)。T 的 -Y 朝外，牆厚 .5 往 +Y"""
    masonry(m, at(T, 0, -.10), w+.2, -.35, .95, [h for h in holes if h[2] < .9], (.85, .42), STN, .09); xs = sorted({-w/2, w/2, *[h[0] for h in holes], *[h[1] for h in holes]})
    for a, b in zip(xs, xs[1:]):
        hs = [h for h in holes if h[0] <= a+.01 and h[1] >= b-.01]; z = .9
        for h in hs + [(0, 0, z1, z1)]:
            if h[2] > z+.02: m.poly([T @ V(p) for p in ((a, 0, z), (b, 0, z), (b, 0, h[2]), (a, 0, h[2]))], CREAM)
            z = max(z, h[3])
    for z, t in ((.98, .20), (z1-.10, .26)):
        x = -w/2-.1
        for h in [q for q in sorted(holes) if q[2] < z < q[3]] + [(w/2+.1, 0, 0, 0)]:
            if h[0]-x > .1: box(m, T, ((x+h[0])/2, -.06, z), (h[0]-x, .22, t), WOOD[0], .04, jit=.008)
            x = h[1]
    P = [-w/2+w*i/studs for i in range(studs+1)]
    for x in P:
        if not any(h[0]-.16 < x < h[1]+.16 for h in holes): box(m, T, (x, -.05, (z1+.98)/2), (.20, .19, z1-1.1), WOOD[1], .035, jit=.008, skip='zZ')
    for i, (a, b) in enumerate(zip(P, P[1:])):
        if not any(h[0] < b-.1 and h[1] > a+.1 for h in holes): s = 1 if i % 2 else -1; c = (a+b)/2; bar(m, T, (c-s*(b-a)*.40, -.03, 1.1), (c+s*(b-a)*.40, -.03, z1-.26), .13, .13, WOOD[1], .025)
    for h in holes:
        if h[2] > .5: winframe(T, (h[0]+h[1])/2, (h[2]+h[3])/2, h[1]-h[0], h[3]-h[2])
def winframe(T, x, z, w, h):
    F = at(T, x, 0, z); [box(m, F, (0, .20, b*(h/2-.02)), (w+.30, .70, .12), WOOD[0], .025) for b in (-1, 1)]; [box(m, F, (a*(w/2-.02), .20, 0), (.12, .70, h), WOOD[0], .025) for a in (-1, 1)]; box(m, F, (0, .10, 0), (.05, .06, h), WOOD[2], 0); [box(m, F, (0, .10, b*h/6), (w, .06, .045), WOOD[2], 0) for b in (-1, 1)]; box(m, F, (0, -.18, -h/2-.10), (w+.46, .30, .08), SILL, .025)
    for a in (-1, 1): S = at(F, a*(w/2+.12), -.10, 0, a*.18); [box(m, S, (a*(.10+.10*i), 0, 0), (.095, .05, h+.04), LP[i], .010, jit=.004) for i in range(3)]; [box(m, S, (a*.20, -.035, b*h*.3), (.31, .025, .06), GOLD2, 0) for b in (-1, 1)]
    snowcap(m, F, 0, -.24, -h/2-.055, w*.45, .11, .06, 9)
HF = [(-3.8, -2.6, *WH), (2.6, 3.8, *WH), (-1.15, 1.15, -1, 2.62)]; HL = [(1.9, 3.1, *WH), (-3.1, -1.9, *WH)]; HR = [(-2.6, -1.4, *WH), (.8, 2.0, *WH)]
def hut(T, l):
    F = at(T, 0, -4.5); shell(F, 11, 0, 3.5, HF, studs=8); L_ = at(T, -5.5, 0, 0, -PI/2); shell(L_, 9, 0, 3.5, [(-b, -a, c, d) for a, b, c, d in HL], studs=6); shell(at(T, 5.5, 0, 0, PI/2), 9, 0, 3.5, HR, studs=6); [shell(at(T, s*4.65, 4.5, 0, PI), 1.7, 0, 3.5, [], studs=1) for s in (-1, 1)]
    for a in (-1, 1):
        for b in (-1, 1): [box(m, T, (a*5.5, b*4.5, -.25+.32*(q+.5)), (.66-.10*(q % 2), .56+.10*(q % 2), .30), SILL if q % 2 else ROCK[1], .05, jit=.015) for q in range(4)]; box(m, T, (a*5.52, b*4.52, 2.2), (.30, .30, 2.6), WOOD[0], .05)
    roof(m, at(T, 0, -.05), 6.45, 5.15, 3.42, 8.3, 8, .64, .42, snow=.17, cols=LP); gable(at(T, 0, -4.42), 6.15, 3.5, 8.05, sg=1); corbels(at(T, 0, -4.55), 10.4, 3.36, 7)
    # 門：兩側石框、拱、敞開靠牆的門扇、門前石階與遮雨篷
    G = at(F, 0, 0); [[box(m, G, (s*1.33, .16, .30+.48*q), (.36-.05*(q % 2), .72, .46), ROCK[(q+1) % 5], .05, jit=.012) for q in range(5)] for s in (-1, 1)]; k = 9; [box(m, G, (1.34*math.cos(a), .16, 2.36+.42*math.sin(a)), (.46, .72, .32), ROCK[i % 5] if i != 4 else GOLD, .05, ry=-a+PI/2, jit=.012) for i, a in enumerate(PI*(i+.5)/k for i in range(k))]
    D = at(G, 1.52, -.14, 0, .10); [box(m, D, (.11+.21*i, -.06, 1.22), (.20, .09, 2.36), PLANK[i % 4], .014, jit=.004) for i in range(5)]; [box(m, D, (.53, -.12, z), (1.0, .04, .12), IRON2, .01, k='metal') for z in (.42, 1.9)]; ball(m, D @ V((.94, -.15, 1.15)), .06, GOLD, 6)
    [box(m, G, (0, -.50-.42*q, -.06-.10*q), (3.0+.5*q, .62, .16), SILL, .04, jit=.01) for q in range(2)]; flat(m, G, -1.15, 1.15, -.25, .5, -.002, '6B4528'); [box(m, G, (-.9+.36*i, .1, -.03), (.35, .8, .06), PLANK[i % 4], .01) for i in range(6)]
    C = at(G, 0, -.05, 3.30); [bar(m, C, (s*1.55, .05, -.75), (s*1.55, -1.25, .02), .14, .15, WOOD[0], .03) for s in (-1, 1)]; [bar(m, C, (s*1.55, .1, 0), (s*1.55, -1.45, 0), .14, .16, WOOD[0], .03) for s in (-1, 1)]; roof(m, at(C, 0, -.62), 1.95, .88, 0.0, 1.05, 4, .42, .06, snow=.22, cols=LP); lampion(m, at(C, 0, -1.30, -.30), .72, False); iron(m, [C @ V((0, -1.30, .85)), C @ V((0, -1.30, .28))], .014, 4); l.append((C @ V((0, -1.4, -.5)), 90, ))
    # 煙囪在左牆（壁爐外面）
    H = at(T, -5.72, 0); [[box(m, H, (-.12+.02*q, y*.62*(1-.03*q), -.2+.46*(q+.5)), (.78-.02*q, 1.22-.05*q, .45), ROCK[(q*3+i) % 5], .05, jit=.02) for i, y in enumerate((-1, 1))] for q in range(8)]; chimney(H, .05, 0, 3.4, 8.9, 1.0)
    # 升降井塔
    K = at(T, 0, CV+.25); W, Dp = 7.6, 7.1
    for rz, w, d in ((PI/2, Dp, W), (PI, W, Dp), (-PI/2, Dp, W)): Q = K @ frame((0, 0, 0), rz) @ frame((0, -d/2, 0)); masonry(m, at(Q, 0, -.02), w+.1, -.35, 4.2, (), (1.0, .5), STN, .11); wood_wall(at(Q, 0, -.02), w-.1, 4.2, 6.7, 4, (1, 2), shut=False); corbels(at(Q, 0, -.02), w-.3, 4.25, 4)
    wood_wall(at(K, 0, -Dp/2+.2), W-.1, 5.6, 6.7, 4, (), (0, 1, 2, 3)); [[box(m, K, (a*W/2, b*Dp/2, -.3+.5*(q+.5)), (.62-.08*(q % 2), .54+.08*(q % 2), .48), SILL if q % 2 else ROCK[1], .06, jit=.02) for q in range(9)] for a in (-1, 1) for b in (-1, 1)]
    q0 = lambda t: (4.55*(1-t)**1.28+.55, 6.65+4.6*t); rows = 7
    m.loft([[K @ V((a*q0(t/6)[0], b*q0(t/6)[0]*.95, q0(t/6)[1]-.06)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for t in range(7)], '1E3A63', smooth=False, cap=(1, 1))
    for rz in range(4):
        Q = K @ frame((0, 0, 0), rz*PI/2)
        for r in range(rows):
            t0, t1 = max(0, r/rows-.02), min(1, (r+1.22)/rows); (a0, z0), (a1, z1) = q0(t0), q0(t1); f = .95 if rz % 2 == 0 else 1; g = 1 if rz % 2 == 0 else .95; n = max(3, round(2*a0/.74))
            for j in range(n):
                u0, u1 = -1+2*j/n+.01, -1+2*(j+1)/n-.01; sn = rnd(0, 1) < .15; c = tint(SNOW if sn else random.choice(LP), .12); o = rnd(.10, .15); k = m.pts([Q @ V(p) for p in ((u0*a0*g, -a0*f-.05, z0), (u1*a0*g, -a0*f-.05, z0), (u1*a0*g*.99, -a0*f*.985-o, z0+.10), (u0*a0*g*.99, -a0*f*.985-o, z0+.10), (u1*a1*g, -a1*f-.02, z1), (u0*a1*g, -a1*f-.02, z1))]); ou = rnd(0, 8); [m.face([k+i for i in fc], c, uv, ed) for fc, uv, ed in (((0, 1, 2, 3), [(ou, ou), (ou+.3, ou), (ou+.3, ou+.05), (ou, ou+.05)], .6), ((3, 2, 4, 5), [(ou, ou+.05), (ou+.3, ou+.05), (ou+.3, ou+.4), (ou, ou+.4)], 0))]
        for i in range(6): (a0, z0), (a1, z1) = q0(i/6), q0((i+1)/6); m.beam(K @ frame((0, 0, 0), 0) @ V(((-1, 1, 1, -1)[rz]*a0, (-1, -1, 1, 1)[rz]*a0*.95, z0+.08)), K @ V(((-1, 1, 1, -1)[rz]*a1, (-1, -1, 1, 1)[rz]*a1*.95, z1+.08)), .22, .22, GOLD if i in (0, 5) else WOOD[0], .04)
    lathe(m, at(K, 0, 0, 11.2), ((0, .62), (.14, .70), (.26, .40), (.44, .30), (.60, .42), (.76, .14)), GOLD, 8, edge=lambda i, j: .6 if i in (0, 3) else 0)
    # 塔側的齒輪架（齒輪本體是另一件，會轉）
    Q = at(T, 3.86, CV+.25, 4.95, PI/2); box(m, Q, (0, -.10, 0), (.34, .20, .34), IRON2, .03, k='metal'); [bar(m, Q, (s*1.5, -.02, -.5), (s*.1, -.12, 0), .12, .14, WOOD[0], .02) for s in (-1, 1)]
    skirt(at(T, 0, 0), 11.2, 9.2, back=4.4); [snowcap(m, T, s*(3.8+rnd(.2, .4)), 5.6+1.3*i, -.12, rnd(.35, .6), rnd(.6, .9), rnd(.2, .4)) for s in (-1, 1) for i in range(5)]; [snowcap(m, T, -3.4+1.4*i, 11.75, -.12, rnd(.6, .9), rnd(.35, .5), rnd(.2, .35)) for i in range(6)]
    woodpile(m, at(T, 6.15, -3.4, -.12, PI/2), .9, 5, 3); barrel(m, at(T, -6.15, -3.7, -.12), .36, .84); crate(m, at(T, -6.2, 3.4, -.12, .2), .7)
big(m, 'hut', hut)
def panes(T, l):
    """遠看窗裡透出來的光；走近、屋裡的模型載好就收起來"""
    for x, y, rz in ((-3.2, -4.3, 0), (3.2, -4.3, 0), (-5.3, -2.5, -PI/2), (-5.3, 2.5, -PI/2), (5.3, -2, PI/2), (5.3, 1.4, PI/2)): F = at(T, x, y, 1.7, rz); m.poly([F @ V((a*.58, 0, b*.66)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], WARM, 'glow')
    F = at(T, 0, -4.1); m.poly([F @ V((x, 0, z)) for x, z in ((-1.2, 0), (1.2, 0), (1.2, 2.5), (.7, 2.8), (-.7, 2.8), (-1.2, 2.5))], 'C8742A', 'glow')
big(m, 'panes', panes)
def cog(m, T, r, w, n, col=GOLD2, sp=6, rim=IRON2):
    """齒輪：本地 XZ 平面、軸沿 Y。輪圈、輻條、齒"""
    H = T @ frame((0, 0, 0), 0, PI/2); q = max(12, n); [m.loft([[H @ V((math.cos(i*P2/q)*a, math.sin(i*P2/q)*a, z)) for i in range(q)] for a, z in ((r*.72, -w/2), (r*.90, -w/2), (r*.90, w/2), (r*.72, w/2), (r*.72, -w/2))], col, 'metal', cap=(0, 0), smooth=False, edge=lambda i, j: .5 if i in (0, 2) else 0)]; [box(m, T @ frame((0, 0, 0), 0, 0, -i*P2/n), (r*.96, 0, 0), (r*.17, w*.9, r*P2/n*.52), col, 0, k='metal') for i in range(n)]; [box(m, T @ frame((0, 0, 0), 0, 0, -i*P2/sp), (r*.44, 0, 0), (r*.62, w*.55, r*.11), rim, 0, k='metal') for i in range(sp)]; lathe(m, H, ((-w*.75, r*.14), (-w*.7, r*.19), (w*.7, r*.19), (w*.75, r*.14)), rim, 9, 'metal')
big(m, 'bigcog', lambda T, l: cog(m, T, 1.25, .20, 18))
def up2(T, l):      # 門廊燈、窗台花箱、鋪石小徑
    F = at(T, 0, -4.5)
    for s in (-1, 1): iron(m, [F @ V((s*2.05, -.02, 2.6)), F @ V((s*2.05, -.42, 2.72)), F @ V((s*2.05, -.48, 2.52))], .022, 5); lampion(m, at(F, s*2.05, -.48, 2.02), .72, False); l.append((F @ V((s*2.05, -.62, 1.9)), 80))
    for Q in (at(F, -3.2), at(F, 3.2), at(T, 5.5, -2, 0, PI/2), at(T, 5.5, 1.4, 0, PI/2)):
        box(m, Q, (0, -.42, .72), (1.35, .30, .26), WOOD[1], .025); [box(m, Q, (x, -.42, .72), (.07, .34, .30), GOLD2, 0) for x in (-.5, .5)]
        for i in range(8): p = Q @ V((-.56+.16*i, -.42+rnd(-.05, .05), .90)); ball(m, p, .10, ('4E8A5A', '3F7A5C', '5E9A52')[i % 3], 5); ball(m, p+V((0, 0, .10)), .055, ('E8F2FF', 'F2D06B', 'E58A8A')[i % 3], 5)
def up3(T, l):      # 山牆長旗、屋角旗桿
    F = at(T, 0, -4.95); [banner(m, at(F, s*3.9, .10, 5.35), .85, 1.75) for s in (-1, 1)]
    for s in (-1, 1): B = at(T, s*3.5, CV+3.6, 6.9); lathe(m, B, ((-.4, .06), (3.0, .04)), WOOD[0], 6, 'wood'); lathe(m, at(B, 0, 0, 3.0), ((0, .05), (.08, .09), (.18, .03), (.34, .005)), GOLD, 6); R = [[B @ V((s*(.04+1.1*t), .12*math.sin(t*5), 2.9-.05*t-q*.66*(1-.75*t))) for q in (0, .5, 1)] for t in (0, .25, .5, .75, 1)]; c = lambda i, j: tint(GOLD if i == 3 else BLUE, .05); m.loft(R, c, cap=(0, 0), close=False); m.loft(R, c, cap=(0, 0), close=False, flip=True)
    [box(m, T, (s*5.62, y, 2.25), (.10, .5, .5), GOLD2, .03, rx=PI/4) for s in (1,) for y in (-3.4, -.3, 3.0)]
def up4(T, l):      # 屋脊金飾與門上的鹿首章
    for i in range(5): F = at(T, 0, -4.0+1.7*i, 8.62); box(m, F, (0, 0, .10), (.16, .36, .56), GOLD2, .04); ball(m, F @ V((0, 0, .46)), .12, GOLD, 6); [iron(m, [F @ V((0, s*.08, .30)), F @ V((0, s*.32, .48)), F @ V((0, s*.36, .78))], [.05, .038, .010], 5, GOLD) for s in (-1, 1)]
    F = at(T, 0, -5.02, 5.35); lathe(m, F @ frame((0, 0, 0), 0, PI/2), ((-.02, .72), (.06, .76), (.10, .60), (.12, .58)), lambda i, j: tint(GOLD if i < 2 else BLUE2, .04), 6, 'metal', rot=PI/6); m.loft([[F @ V((x*w, -.12-d, z)) for x, d in ((-1, 0), (-.5, .16), (.5, .16), (1, 0))] for z, w in ((-.42, .07), (-.10, .13), (.12, .16), (.24, .09))], GOLD, cap=(1, 1), smooth=False)
    for s in (-1, 1): iron(m, [F @ V(p) for p in ((s*.08, -.18, .22), (s*.34, -.20, .42), (s*.44, -.18, .82))], [.05, .04, .012], 5, GOLD); [iron(m, [F @ V(a), F @ V(b)], [.032, .008], 5, GOLD) for a, b in (((s*.24, -.2, .34), (s*.16, -.2, .66)), ((s*.38, -.19, .55), (s*.62, -.19, .72)))]
def up5(T, l):      # 塔頂燈石、屋簷燈串
    K = at(T, 0, CV+.25, 11.75); m.loft([[K @ V((q*.52*math.cos(i*PI/3), q*.52*math.sin(i*PI/3), z)) for i in range(6)] for z, q in ((.0, .3), (.5, 1), (1.05, .9), (1.75, .05))], lambda i, j: tint(('FFC860', 'FFE2A0', 'FFB040')[(i+j) % 3], .04), 'glow', smooth=False); [iron(m, [K @ V((.62*math.cos(a), .62*math.sin(a), -.2)), K @ V((.78*math.cos(a), .78*math.sin(a), .6)), K @ V((.42*math.cos(a), .42*math.sin(a), 1.5))], [.06, .05, .015], 5, GOLD) for a in (i*P2/3 for i in range(3))]; l.append((K @ V((0, 0, .8)), 260, 'fire'))
    for s in (-1, 1):
        A, B = V((s*6.3, -5.1, 3.45)), V((s*6.3, 4.9, 3.45)); P = [T @ (A.lerp(B, t)-V((0, 0, .5*math.sin(PI*((t*3) % 1))))) for t in (i/18 for i in range(19))]; m.tube(P, .012, IRON2, 4, 'metal')
        for i in range(1, 18, 2): ball(m, P[i]-V((0, 0, .10)), .085, ('FFC860', 'FFD98A')[i % 4 // 2], 6, 'glow')
for i, f in enumerate((up2, up3, up4, up5)): big(m, f'up{i+2}', f)
finish(m, 'hut', 2048, 24, near=.4, far=3.5)
