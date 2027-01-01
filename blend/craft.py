"""專業用的東西：礦脈（鐵、煤、銀、水晶、採空）、四種藥草、五座工作台、成品箱、鎬／鐮／釣竿／浮標、滑翔翼、採礦機"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from detail import *
random.seed(83); reset(); m = Mesh('craft'); mod = lambda n, f, s=(), **k: module(m, n, f, s, **k)
CRAG = ('5F6470', '6E7480', '535864', '7C828C'); P2 = math.pi*2
def shard(T, c, r, h, lean=(0, 0), n=6, cols=CRAG, k='main', seed=0, tip=.28, edge=.6):
    """一塊有稜角的石柱：底寬頂窄、面不等寬"""
    q = random.Random(seed); b = [q.uniform(.78, 1.18) for _ in range(n)]; o = q.uniform(0, 6); R = lambda t, s: [T @ V((c[0]+lean[0]*t+math.cos(i*P2/n+o)*r*s*b[i], c[1]+lean[1]*t+math.sin(i*P2/n+o)*r*s*b[i]*.82, c[2]+h*t+(q.uniform(-.06, .06)*h if t > .5 else 0))) for i in range(n)]
    m.loft([R(0, 1.0), R(.34, 1.02), R(.72, .74), R(1, tip)], lambda i, j: tint(cols[(j+i) % len(cols)], .08) if cols is not None else 'FFFFFF', k, (0, 1), False, edge=lambda i, j: edge if i in (1, 2) else 0)
ROCKS = [((0, .30, -.25), .62, 1.55, (.10, .22), 7, 3), ((-.56, .12, -.25), .46, 1.05, (-.20, .08), 6, 5), ((.55, .10, -.25), .50, 1.18, (.18, .10), 6, 8), ((.08, -.30, -.25), .44, .82, (.02, -.12), 6, 11), ((-.78, -.18, -.2), .26, .52, (-.08, 0), 5, 13), ((.82, -.22, -.2), .24, .48, (.08, -.05), 5, 15)]
def crag(T):
    for c, r, h, l, n, sd in ROCKS: shard(T, c, r, h, l, n, seed=sd)
    for i in range(7): a = -2.7+i*.40; x, y = .92*math.cos(a), .62*math.sin(a)-.12; shard(T, (x, y, -.08), .10+.05*(i % 3), .20+.06*(i % 2), (.02, 0), 5, seed=30+i, tip=.5)
    snowcap(m, T, .1, .55, 1.20, .30, .22, .10)
# 礦瘤長在岩柱朝外的面上：位置寫死，四種礦共用
SEAM = [(-.18, -.58, .34, .17), (.22, -.62, .22, .15), (.10, -.52, .60, .13), (.52, -.34, .52, .17), (.74, -.26, .74, .13), (-.52, -.26, .46, .17), (-.70, -.22, .70, .12), (-.10, -.12, .92, .17), (.20, -.06, 1.14, .14), (-.34, -.18, .78, .11), (.44, -.42, .20, .12), (-.44, -.40, .16, .13)]
def nugget(T, x, y, z, r, cols, k, sd):
    q = random.Random(sd); n = 5; b = [q.uniform(.7, 1.2) for _ in range(n)]; m.loft([[T @ V((x+math.cos(i*P2/n+sd)*r*s*b[i], y+d*r, z+math.sin(i*P2/n+sd)*r*s*b[i])) for i in range(n)] for d, s in ((.7, .8), (-.1, 1.0), (-.55, .62), (-.75, .15))], lambda i, j: tint(cols[(i+j) % len(cols)], .10), k, (0, 1), False, edge=lambda i, j: .8, flip=True)
def vein(cols, k='metal', gl=None):
    def f(T, l):
        crag(T); [nugget(T, *s, cols, k, i+1) for i, s in enumerate(SEAM)]
        if gl: [nugget(T, x+.09, y-.02, z+.10, r*.42, gl, 'glow', i+40) for i, (x, y, z, r) in enumerate(SEAM[::3])]
    return f
S_ = [('c', 0, 0, .74)]
mod('iron', vein(('C8713A', 'E39A5A', '9C5230', 'D9B08A')), S_); mod('coal', vein(('14161C', '2A2E38', '0C0D12', '3C4250'), 'metal'), S_); mod('silver', vein(('DCE6F2', 'B4C4DA', 'F4F8FF', '8FA4C4')), S_)
def crystal(T, l):
    crag(T)
    for i, (x, y, z, r) in enumerate(SEAM):
        d = V((x*.75, y*.9-.15, .75)).normalized(); L = r*(5.2 if i % 3 == 0 else 3.4); a = V((x, y+.10, z-.05)); s = d.cross(V((0, 0, 1))).normalized(); u = s.cross(d); w = r*.56; R = lambda t, q: [T @ (a+d*L*t+(s*math.cos(j*PI/3)+u*math.sin(j*PI/3))*w*q) for j in range(6)]; m.loft([R(0, .8), R(.70, 1.0), R(1, .05)], lambda e, j: tint(('4AA8FF', '8FD4FF', '2E7FE0', 'BFEAFF')[(j+e) % 4], .06), 'glow' if i % 2 == 0 else 'metal', (0, 0), False)
mod('crystal', crystal, S_, halo=[(0, -.4, .8)])
mod('spent', lambda T, l: (crag(T), [nugget(T, x, y+.05, z, r*.8, ('3C414C', '474D59', '343842'), 'main', i+1) for i, (x, y, z, r) in enumerate(SEAM)]), S_)
# ── 藥草 ──
def blade(T, o, a, L, w, up, dr, cols, k='main', seg=4, both=True):
    """一片會彎的葉子：o 根部、a 方向、up 抬多高、dr 末端垂多少"""
    d = V((math.cos(a), math.sin(a), 0)); s = V((-d.y, d.x, 0)); C = [V(o)+d*L*t+V((0, 0, up*math.sin(min(1, t*1.15)*PI*.62)-dr*t**2.4)) for t in (i/seg for i in range(seg+1))]; W_ = [w*math.sin(PI*(.16+.84*i/seg))**.8 if i < seg else 0 for i in range(seg+1)]
    for i in range(seg):
        c = tint(cols[min(i, len(cols)-1)], .07); A, B = C[i], C[i+1]; g = V((0, 0, w*.30))
        for e in (-1, 1):
            q = [T @ (A-g*.5), T @ (A+s*e*W_[i]/2+g*.2), T @ (B+s*e*W_[i+1]/2+g*.2), T @ (B-g*.5)]; q = q[:3] if i == seg-1 else q; q = q if e < 0 else q[::-1]; m.poly(q, c, k)
            if both: m.poly(q[::-1], c, k)
def frostleaf(T, l):
    for ly, (n, L, w, up, dr) in enumerate(((7, .46, .20, .12, .16), (6, .36, .18, .24, .06), (4, .22, .13, .32, 0))): [blade(T, (0, 0, .02), i*P2/n+ly*.4+rnd(-.1, .1), L*rnd(.9, 1.1), w, up, dr, ('3E7FA8', '6FB4D8', 'A9E0F4', 'E8FAFF')) for i in range(n)]
    [m.tube([T @ V((0, 0, .1)), T @ V((.05*math.cos(i*2.1), .05*math.sin(i*2.1), .42+.05*i))], .012, '6FB4D8', 5) for i in range(3)]; [ball(m, T @ V((.05*math.cos(i*2.1), .05*math.sin(i*2.1), .45+.05*i)), .045, 'BFF0FF', 6, 'glow') for i in range(3)]
mod('frostleaf', frostleaf)
def emberroot(T, l):
    lathe(m, T, ((-.04, .13), (.05, .17), (.15, .13), (.21, .05)), lambda i, j: tint(('8E3A1E', 'B4502A', '702A18')[j % 3], .08), 7); [m.poly([T @ V((math.cos(a+d)*r_, math.sin(a+d)*r_, z)) for d, r_, z in ((-.10, .176, .04), (.10, .176, .05), (.03, .150, .14))], 'FF8A2A', 'glow') for a in (i*P2/5 for i in range(5))]
    [blade(T, (0, 0, .16), i*P2/6+rnd(-.15, .15), rnd(.30, .40), .13, .26, .05, ('5A2A1E', '8E3A24', 'D0602A', 'FFB04A')) for i in range(6)]; [m.tube([T @ V((.16*math.cos(a), .16*math.sin(a), .03)), T @ V((.28*math.cos(a+.3), .28*math.sin(a+.3), .05)), T @ V((.36*math.cos(a+.2), .36*math.sin(a+.2), -.03))], [.04, .028, .01], '6A2C1C', 5) for a in (i*P2/4+.3 for i in range(4))]
mod('emberroot', emberroot)
def snowbell(T, l):
    [blade(T, (0, 0, .01), i*P2/6, rnd(.26, .34), .10, .16, .08, ('2F6A4A', '4C9068', '7DBE8A')) for i in range(6)]
    for i in range(4):
        a = i*P2/4+.5; d = V((math.cos(a), math.sin(a), 0)); H = .46+.09*(i % 3); P = [d*.03, d*.05+V((0, 0, H*.6)), d*.10+V((0, 0, H)), d*.20+V((0, 0, H+.02)), d*.24+V((0, 0, H-.06))]; m.tube([T @ p for p in P], .012, '4C9068', 5); B = at(T, *(d*.24+V((0, 0, H-.20))))
        lathe(m, B, ((.14, .02), (.11, .055), (.05, .070), (0, .095)), lambda i, j: tint('F6FAFF' if j % 2 else 'D6E6FA', .03), 8, cap=(0, 1), smooth=False); ball(m, B @ V((0, 0, .02)), .026, 'FFE08A', 5, 'glow')
mod('snowbell', snowbell)
def mistcap(T, l):
    for i, (x, y, h, r) in enumerate(((0, 0, .44, .20), (.20, .08, .28, .13), (-.17, .10, .32, .14), (.06, -.18, .20, .10), (-.12, -.13, .16, .08))):
        B = at(T, x, y, 0, i, x*.6, y*.6); lathe(m, B, ((-.03, r*.36), (h*.5, r*.24), (h, r*.30)), 'D8D0E8', 7); lathe(m, B, ((h-.05*r/.2, r*.98), (h, r*1.05), (h+r*.38, r*.82), (h+r*.68, r*.42), (h+r*.78, r*.10)), lambda i, j: tint(('7A5AC8', '9474E0', '6446B0')[j % 3], .05), 10, smooth=False, cap=(0, 1)); lathe(m, B, ((h-.045*r/.2, r*.94), (h-.01, r*.30)), 'C8B8FF', 10, 'glow', cap=(0, 0)); [ball(m, B @ V((r*.74*math.cos(a), r*.74*math.sin(a), h+r*.42)), r*.10, 'E8DCFF', 5, 'glow') for a in (q*P2/4+i for q in range(4))]
mod('mistcap', mistcap)
# ── 工作台 ── 正面朝 −Y，人站在前面
def canopy(T, w=3.0, d=1.7, z0=2.35, z1=2.85, col=BLUE):
    for x in (-1, 1): [bar(m, T, (x*w/2, y, 0), (x*w/2, y, z), .15, .15, WOOD[0], .03) for y, z in ((-d/2, z0), (d/2, z1))]; bar(m, T, (x*w/2, -d/2-.15, z0-.04), (x*w/2, d/2+.15, z1+.04), .12, .13, WOOD[1], .02); [bar(m, T, (x*w/2, y, z-.55), (x*(w/2-.5), y, z-.03), .08, .08, WOOD[2], .01) for y, z in ((-d/2, z0), (d/2, z1))]
    [bar(m, T, (-w/2-.18, y, z), (w/2+.18, y, z), .12, .13, WOOD[1], .02) for y, z in ((-d/2, z0+.03), (d/2, z1+.03))]; n = 8; F = lambda i, t: T @ V((-w/2-.25+(w+.5)*i/n, -d/2-.32+(d+.6)*t, z0+.04+(z1-z0+.08)*t+.10-.09*math.sin(PI*t)))
    for i in range(n):
        c = tint(col if i % 2 else CANVAS, .04); [(m.poly([F(i, a), F(i+1, a), F(i+1, b), F(i, b)], c), m.poly([F(i, b), F(i+1, b), F(i+1, a), F(i, a)], c)) for a, b in ((0, .33), (.33, .66), (.66, 1))]; e = [F(i, 0), F(i+1, 0), F(i+1, 0)+V((0, 0, -.17)), (F(i, 0)+F(i+1, 0))/2+V((0, 0, -.27)), F(i, 0)+V((0, 0, -.17))]; m.poly(e, c); m.poly(e[::-1], c)
    snowcap(m, T, .3, d*.30, z1-.02, .9, .28, .12); snowcap(m, T, -.8, d*.28, z1-.03, .5, .26, .10)
def top(T, w=2.5, d=.95, z=.95, col=WOOD):
    [box(m, T, (0, -d/2+d*(i+.5)/4, z), (w, d/4-.012, .11), col[i % 3], .02, jit=.008) for i in range(4)]; [box(m, T, (x*(w/2-.16), y*(d/2-.12), z/2-.03), (.17, .17, z-.05), WOOD[0], .03) for x in (-1, 1) for y in (-1, 1)]; box(m, T, (0, 0, .26), (w-.3, d-.2, .07), WOOD[2], .02); [box(m, T, (0, y*(d/2-.05), z-.13), (w-.2, .07, .14), WOOD[1], .02) for y in (-1, 1)]
def candle(T, x, y, z, h=.14): lathe(m, at(T, x, y, z), ((0, .035), (h, .03)), 'F0E4C0', 7); lathe(m, at(T, x, y, z+h), ((.0, .010), (.03, .022), (.08, .003)), 'FFD070', 5, 'glow'); lathe(m, at(T, x, y, z), ((0, .06), (.015, .065)), GOLD2, 8, 'metal')
def lantern2(T, x, y, z, l): iron(m, [T @ V((x, y, z)), T @ V((x, y, z-.18))], .012); lathe(m, at(T, x, y, z-.46), ((0, .10), (.03, .11), (.24, .10), (.31, .03)), lambda i, j: tint(GOLD2 if i != 1 else 'FFC060', .03), 6, cap=(1, 1)); lathe(m, at(T, x, y, z-.42), ((0, .098), (.18, .092)), 'FFC860', 6, 'glow', cap=(0, 0)); l.append((T @ V((x, y-.25, z-.45)), 60))
def pallet(T, x, y): B = at(T, x, y, 0, .0); [box(m, B, (0, q*.30, .03), (.86, .10, .06), WOOD[0], .01) for q in (-1, 0, 1)]; [box(m, B, (-.36+.18*i, 0, .08), (.155, .84, .04), WOOD[(i+1) % 3], .008, jit=.004) for i in range(5)]
def smelter(T, l):
    lathe(m, T, ((-.2, 1.12), (.30, 1.10), (.36, 1.0), (1.30, .86), (1.42, .92), (1.55, .80), (2.0, .50), (2.1, .54)), lambda i, j: tint(ROCK[(i*3+j) % 5], .10), 12, rot=PI/12, edge=lambda i, j: .7 if i in (1, 4) else .25); lathe(m, T, ((2.1, .44), (2.9, .36), (2.96, .44), (3.1, .42)), lambda i, j: tint(ROCK[(i+j) % 5], .10), 8, edge=lambda i, j: .6 if i == 1 else .2)
    [lathe(m, T, ((z, r), (z+.09, r-.005)), IRON2, 12, 'metal', cap=(0, 0), rot=PI/12) for z, r in ((.52, 1.0), (1.12, .925))]; F = at(T, 0, -.95, 0); box(m, F, (0, .10, .78), (.86, .30, .80), '1A0E0A', .02); [box(m, F, (x*.50, -.02, .74), (.20, .36, .92), ROCK[1], .04) for x in (-1, 1)]; m.loft([[F @ V((x*math.cos(a), y, 1.14+.24*math.sin(a))) for a in (i*PI/8 for i in range(9))] for x, y in ((.40, -.20), (.62, -.20), (.62, .16), (.40, .16))], ROCK[3], cap=(0, 0), close=False, smooth=False)
    m.poly([F @ V((x, -.055, z)) for x, z in ((-.40, .42), (.40, .42), (.40, 1.12), (0, 1.32), (-.40, 1.12))], 'FF7A1E', 'glow'); flames(m, at(T, 0, -1.02, .40), .24, .62); heap(m, at(T, 0, -1.10, .36), .34, 'coal', 12); l.append((T @ V((0, -1.7, .9)), 220)); box(m, F, (0, -.34, .30), (1.25, .52, .16), ROCK[0], .04)
    # 風箱、鑄模槽、鉗子
    B = at(T, 1.45, .10, .0, PI/2+.2); [box(m, B, (0, 0, .62+z), (.55, 1.05, .06), WOOD[1], .02, rx=r) for z, r in ((-.14, -.04), (.20, .10))]; [m.loft([[B @ V((x*(.25-.03*(i % 2)), y, .62+z)) for x, y in ((-1, -.48), (1, -.48), (.5, .48), (-.5, .48))] for i, z in enumerate((-.10, -.03, .04, .11, .18))], '7A3A28', cap=(0, 0), smooth=False)]; [box(m, B, (x*.22, y*.40, .25), (.09, .09, .5), WOOD[0], .02) for x in (-1, 1) for y in (-1, 1)]; iron(m, [B @ V((0, .5, .62)), B @ V((0, .95, .50))], .05, 7)
    M_ = at(T, -1.45, -.35, 0, .35); box(m, M_, (0, 0, .28), (.62, .95, .50), ROCK[2], .05); [box(m, M_, (0, -.28+.28*i, .54), (.44, .16, .04), 'FFB040' if i == 1 else STEEL3, .01, k='glow' if i == 1 else 'metal') for i in range(3)]; iron(m, [T @ V((-1.05, -.95, 0)), T @ V((-.93, -.86, 1.05))], .022, 5); snowcap(m, T, .1, .5, 1.62, .4, .25, .12)
mod('smelter', lambda T, l: (smelter(T, l), pallet(T, 1.65, -1.2)), [('c', 1.65, -1.2, .52), ('c', 0, 0, 1.08), ('c', 1.45, .1, .55), ('c', -1.45, -.35, .52)], halo=[(0, -1.25, .85)])
def gear(T, r, w, n, col=GOLD2): lathe(m, T, ((-w/2, r*.80), (w/2, r*.80)), col, n*2, 'metal'); [box(m, T @ frame((0, 0, 0), i*P2/n), (r*.88, 0, 0), (r*.26, r*.24, w), col, 0, k='metal') for i in range(n)]; lathe(m, T, ((-w*.8, r*.22), (w*.8, r*.22)), STEEL3, 8, 'metal')
def workbench(T, l):
    canopy(T, 3.1, 1.75, col='7A4A2E'); top(at(T, 0, .12), 2.6, 1.0); G_ = at(T, -.75, -.02, 1.02); gear(at(G_, 0, 0, .05), .30, .09, 11); gear(at(G_, .40, .12, .05), .16, .09, 7, STEEL3); box(m, T, (.95, -.28, 1.08), (.30, .20, .18), IRON2, .02, k='metal'); box(m, T, (.95, -.44, 1.10), (.30, .06, .22), STEEL3, .015, k='metal'); iron(m, [T @ V((.72, -.50, 1.06)), T @ V((1.18, -.50, 1.06))], .018, 5, STEEL2)
    bar(m, T, (.10, -.20, 1.05), (.52, -.05, 1.05), .045, .045, WOOD[1]); box(m, T, (.55, -.04, 1.08), (.12, .22, .10), STEEL3, .015, rz=.35, k='metal'); [bar(m, T, (.15+.02*i, .32+.10*i, 1.04+.05*(i % 2)), (1.05, .30+.10*i, 1.04+.05*(i % 2)), .05, .07, WOOD[i % 3]) for i in range(3)]; barrel(m, at(T, -1.02, .32, .30), .17, .42, False); lathe(m, at(T, .05, .40, 1.01), ((0, .10), (.16, .11), (.22, .05), (.30, .05)), BRONZE, 9, 'metal')
    [box(m, T, (0, .80, 1.45+.28*i), (2.9, .06, .26), WOOD[i % 3], .015) for i in range(3)]; Bk = at(T, 0, .74, 0); iron(m, [Bk @ V((-1.1, 0, 2.05)), Bk @ V((-1.1, 0, 1.45))], .025, 5, WOOD[1]); box(m, Bk, (-1.1, -.03, 2.02), (.30, .08, .12), STEEL3, .01, k='metal'); m.poly([Bk @ V((x, -.02, z)) for x, z in ((-.70, 1.50), (-.12, 1.62), (-.12, 1.82), (-.70, 1.72))], STEEL2, 'metal'); box(m, Bk, (-.04, -.02, 1.73), (.20, .05, .22), WOOD[1], .02); [iron(m, [Bk @ V((.35+.22*i, -.02, 2.0)), Bk @ V((.35+.22*i, -.02, 1.56-.05*(i % 2)))], .02, 5, (STEEL2, GOLD2, STEEL3, WOOD[2])[i]) for i in range(4)]; lantern2(T, -.2, -.75, 2.36, l); crate(m, at(T, 1.0, .10, 0, .1), .5)
mod('workbench', lambda T, l: (workbench(T, l), pallet(T, 1.25, -1.15)), [('c', 1.25, -1.15, .52), ('b', 0, .1, 3.2, 1.6)])
def vial(T, x, y, z, s, col, k='main', kind_=0): B = at(T, x, y, z); lathe(m, B, [(q*s, r*s) for q, r in (((0, .10), (.03, .16), (.12, .17), (.20, .08), (.24, .05)) if kind_ == 0 else ((0, .07), (.02, .08), (.22, .08), (.26, .04)))], col, 9, k); lathe(m, B, [(q*s, r*s) for q, r in ((.24, .045), (.34, .045), (.36, .06), (.38, .05))], 'C4D8E4', 8); lathe(m, B, [(q*s, r*s) for q, r in ((.36, .04), (.44, .045))], '9A6D42', 6)
def lab(T, l):
    canopy(T, 3.1, 1.75, col='3F7A52'); top(at(T, 0, .12), 2.6, 1.0); T2 = at(T, 0, 0, 1.0)
    # 蒸餾器：銅鍋、鵝頸管、接液瓶，底下一盞小火
    lathe(m, at(T2, -.70, .10, .16), ((0, .14), (.05, .25), (.22, .28), (.34, .20), (.42, .08), (.52, .07)), lambda i, j: tint(COPPER3 if i % 2 else BRONZE, .05), 12, 'metal', smooth=True); m.tube([T2 @ V(p) for p in ((-.70, .10, .66), (-.66, .10, .78), (-.50, .08, .80), (-.30, .02, .62), (-.16, -.04, .42))], [.07, .065, .055, .04, .03], COPPER3, 8, 'metal'); vial(T2, -.14, -.06, .01, 1.0, '58E0A0', 'glow'); [iron(m, [T2 @ V((-.70+.2*math.cos(a), .10+.2*math.sin(a), 0)), T2 @ V((-.70+.17*math.cos(a), .10+.17*math.sin(a), .20))], .018) for a in (0, 2.1, 4.2)]; lathe(m, at(T2, -.70, .10, .01), ((0, .05), (.06, .09), (.14, .01)), 'FF9A3A', 6, 'glow')
    [vial(T2, x, y, .01, s, c, k, q) for x, y, s, c, k, q in ((.35, .18, 1.1, 'C8302A', 'main', 0), (.66, .22, .95, '3A7AD0', 'glow', 0), (.92, .10, 1.0, 'E0A93A', 'main', 1), (.52, -.12, .8, '8A5AD0', 'glow', 1), (1.12, .25, .85, '4EAF62', 'main', 0))]; lathe(m, at(T2, .16, -.22, .01), ((0, .09), (.04, .13), (.13, .16), (.12, .13), (.05, .09)), ROCK[1], 10); iron(m, [T2 @ V((.18, -.22, .08)), T2 @ V((.30, -.30, .28))], .025, 6, 'E8DCC0'); [box(m, T2, (.95+.03*i, -.22, .04+.06*i), (.34, .24, .055), (RED, BLUE, '3F7A52')[i], .01, rz=.15*i) for i in range(3)]
    for z in (1.62, 2.10): box(m, T, (0, .74, z), (2.7, .26, .06), WOOD[1], .015); [vial(T, -1.15+.29*i, .74, z+.03, .62+.12*((i*7) % 3), ('C8302A', 'E8C060', '3A7AD0', '4EAF62', 'D070B0', 'D8E4F0')[(i+int(z*3)) % 6], 'glow' if (i+int(z)) % 4 == 0 else 'main', i % 2) for i in range(9)]
    for i in range(5): x = -1.1+.55*i; [blade(at(T, x, -.86, 2.30, 0, PI), (0, 0, 0), k*P2/5, .20, .09, .16, .0, ('3A7C5E', '5E9A6A', '7FBF7A')) for k in range(5)]
    lantern2(T, .45, -.75, 2.36, l); sack(m, at(T, -.9, .05, .30), .26)
mod('lab', lambda T, l: (lab(T, l), pallet(T, 1.25, -1.15)), [('c', 1.25, -1.15, .52), ('b', 0, .1, 3.2, 1.6)])
def altar(T, l):
    [lathe(m, T, ((z, r), (z+.20, r-.03)), lambda i, j: tint(ROCK[(j+q) % 5], .08), 6, rot=PI/6, edge=lambda i, j: .7) for q, (z, r) in enumerate(((-.12, 1.45), (.08, 1.15), (.28, .85)))]; lathe(m, T, ((.48, .50), (.60, .36), (1.02, .34), (1.14, .62), (1.24, .66), (1.27, .60)), lambda i, j: tint(('6F7A8C', '8794A6', '5C6678')[j % 3], .06), 6, rot=PI/6, edge=lambda i, j: .6 if i in (3, 4) else .2); lathe(m, T, ((1.265, .56), (1.27, .50)), 'B08CFF', 6, 'glow', rot=PI/6, cap=(0, 0)); H = [T @ V((1.0*math.cos(i*PI/3+PI/6), 1.0*math.sin(i*PI/3+PI/6), .295)) for i in range(6)]
    [m.beam(H[i], H[(i+1) % 6], .06, .02, 'A070FF', 0, k='glow') for i in range(6)]; R = lambda z, r: [T @ V((r*math.cos(i*PI/3), r*math.sin(i*PI/3), z)) for i in range(6)]; m.loft([R(1.52, .03), R(1.80, .22), R(2.20, .25), R(2.62, .03)], lambda i, j: tint(('B48CFF', 'D8C4FF', '8A5AF0', 'F0E8FF')[(i+j) % 4], .05), 'glow', smooth=False)
    for i in range(3):
        a = i*P2/3+PI/2; P_ = [T @ V((r*math.cos(a), r*math.sin(a), z)) for r, z in ((1.18, -.05), (1.10, 1.0), (.98, 1.9), (.62, 2.70), (.36, 2.86))]; m.tube(P_, [.15, .13, .11, .08, .03], lambda i, j: tint(('6F7A8C', '8794A6', '5C6678')[j % 3], .06), 6, smooth=False); [lathe(m, at(T, r*math.cos(a), r*math.sin(a), z), ((-.05, q), (.05, q)), GOLD, 7, 'metal', cap=(0, 0)) for r, z, q in ((1.12, .72, .155), (1.0, 1.75, .135))]; ball(m, P_[-1], .055, 'D8C4FF', 6, 'glow')
    [candle(T, .95*math.cos(a), .95*math.sin(a), .28, .10+.06*(i % 3)) for i, a in enumerate((-2.0, -1.75, -1.1, -.85))]; B = at(T, 0, -.10, 1.27, .0, .16); box(m, B, (0, -.16, .05), (.56, .36, .05), '5A2A6A', .01); [box(m, B, (s*.14, -.16, .09), (.26, .32, .04), PAPER, .005, ry=s*.10) for s in (-1, 1)]; l.append((T @ V((0, -.9, 1.9)), 130)); snowcap(m, T, .9, .8, .05, .4, .3, .12)
mod('altar', lambda T, l: (altar(T, l), pallet(T, 1.85, -0.95)), [('c', 1.85, -0.95, .52), ('c', 0, 0, 1.28)], halo=[(0, 0, 2.05)])
def desk(T, l):
    canopy(T, 3.1, 1.75, col=BLUE); top(at(T, -.15, .12), 2.2, .95, .88); S = at(T, -.25, -.02, .98, 0, .24); box(m, S, (0, 0, .04), (1.05, .66, .06), WOOD[1], .02); m.poly([S @ V((x*.42, y*.27, .075)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], PAPER); [box(m, S, (-.05+.02*(i % 2), .18-.065*i, .078), (.56-.12*(i % 3), .014, .004), '4A3A2E', 0) for i in range(6)]; m.poly([S @ V((.24+.07*math.cos(a), -.18+.07*math.sin(a), .082)) for a in (i*PI/3 for i in range(6))], '3A7AD0')
    lathe(m, at(T, .52, -.10, .94), ((0, .08), (.10, .085), (.13, .05), (.16, .055)), '22304F', 8); iron(m, [T @ V((.52, -.10, 1.05)), T @ V((.60, -.04, 1.32))], .010, 4, 'E8E0D0'); m.poly([T @ V(p) for p in ((.545, -.085, 1.15), (.66, -.05, 1.30), (.66, .0, 1.46), (.58, -.045, 1.33))], 'F2F6FA'); m.poly([T @ V(p) for p in ((.58, -.045, 1.33), (.66, .0, 1.46), (.66, -.05, 1.30), (.545, -.085, 1.15))], 'F2F6FA'); candle(T, -1.0, .10, .94, .20); candle(T, -1.12, .22, .94, .13); [box(m, T, (.80, .28, .97+.075*i), (.40-.03*i, .28, .07), ('7A2E2A', '2F5C9A', '4C6A3A', '6A4A8A')[i], .01, rz=.12*(i % 3)) for i in range(4)]
    # 卷軸架
    [box(m, T, (x, .72, 1.75), (.06, .34, 1.0), WOOD[0], .015) for x in (-1.35, -.45, .45, 1.35)]; [box(m, T, (0, .72, z), (2.76, .34, .06), WOOD[1], .015) for z in (1.27, 1.75, 2.24)]
    for a in range(3):
        for b in range(2):
            for c in range(5): x = -1.18+.90*a+.15*(c % 5 if c < 3 else c-2.5); z = 1.36+.48*b+(.13 if c > 2 else 0); lathe(m, T @ frame((x, .84, z), 0, PI/2), ((0, .062), (.36, .062)), PAPER if (a+b+c) % 4 else 'D8C49A', 7); lathe(m, T @ frame((x, .60, z), 0, PI/2), ((-.02, .066), (.03, .066)), (RED, BLUE, GOLD)[(a+c) % 3], 7, cap=(0, 0))
    lathe(m, at(T, 0, -.62, 0), ((0, .24), (.05, .26), (.42, .20), (.46, .27), (.52, .27)), lambda i, j: tint(WOOD[j % 3], .05), 9); lantern2(T, -.55, -.75, 2.36, l)
mod('desk', lambda T, l: (desk(T, l), pallet(T, 1.25, -1.15)), [('c', 1.25, -1.15, .52), ('b', 0, .1, 3.2, 1.6), ('c', 0, -.72, .26)])
# 成品箱：工單做好了才出現
def order(T, l):
    crate(m, T, .72); [box(m, T, (0, 0, .375), d, BLUE, .01) for d in ((.14, .80, .80), (.80, .14, .80))]; [m.tube([T @ V((s*.02, 0, .77)), T @ V((s*.13, -.05, .92)), T @ V((s*.25, -.03, .88)), T @ V((s*.20, .02, .79)), T @ V((s*.02, 0, .78))], [.03, .045, .05, .045, .03], BLUE2, 6) for s in (-1, 1)]; ball(m, T @ V((0, 0, .80)), .055, GOLD, 7); ball(m, T @ V((0, -.415, .42)), .075, GOLD, 8, 'metal')
mod('ordercrate', order, halo=[(0, 0, .95)])
# ── 手上的工具 ── 握把在原點、柄朝 +Z
mod('pick', lambda T, l: (m.tube([T @ V((0, 0, -.42)), T @ V((0, 0, .62))], [.030, .026], WOOD[1], 7, smooth=False), box(m, T, (0, 0, .58), (.12, .11, .17), IRON2, .02, k='metal'), [m.tube([T @ V((s*x, 0, z)) for x, z in ((.03, .60), (.20, .61), (.36, .55), (.48, .44))], [.055, .050, .036, .006], STEEL2, 6, 'metal', smooth=False) for s in (-1, 1)], [lathe(m, at(T, 0, 0, z), ((-.03, .036), (.03, .036)), GOLD2, 7, 'metal', cap=(0, 0)) for z in (-.38, .44)], lathe(m, T, ((-.12, .036), (.12, .036)), '3A2A22', 7)))
mod('mallet', lambda T, l: (m.tube([T @ V((0, 0, -.13)), T @ V((0, 0, .30))], [.026, .022], WOOD[1], 7, smooth=False), box(m, T, (0, 0, .32), (.10, .24, .11), STEEL3, .02, k='metal'), [box(m, T, (0, y, .32), (.115, .03, .125), GOLD2, .008, k='metal') for y in (-.09, .09)], lathe(m, T, ((-.10, .031), (.08, .031)), '3A2A22', 7)))
mod('sickle', lambda T, l: (m.tube([T @ V((0, 0, -.14)), T @ V((0, 0, .16))], [.032, .028], WOOD[1], 7, smooth=False), lathe(m, at(T, 0, 0, .16), ((-.02, .036), (.03, .036)), GOLD, 7, 'metal'), [m.poly(q[::e], STEEL2, 'metal') for q in ((lambda A, B: [A[i], A[i+1], B[i+1], B[i]])([T @ V((.18*(1-math.cos(t*2.6))-.02, 0, .18+.34*math.sin(t*2.6))) for t in (k/8 for k in range(9))], [T @ V(((.18-.075*(1-t))*(1-math.cos(t*2.6))+.035*(1-t), 0, .18+(.34-.085*(1-t))*math.sin(t*2.6))) for t in (k/8 for k in range(9))]) for i in range(8)) for e in (1, -1)]))
mod('rod', lambda T, l: (m.tube([T @ V((0, 0, -.35)), T @ V((0, 0, .5)), T @ V((0, .02, 1.3)), T @ V((0, .10, 2.05))], [.030, .024, .015, .006], WOOD[1], 6, smooth=False), lathe(m, T, ((-.16, .036), (.16, .034)), '3A2A22', 7), lathe(m, T @ frame((0, -.07, .26), 0, PI/2), ((-.05, .075), (.05, .075)), GOLD2, 10, 'metal'), iron(m, [T @ V((.0, -.12, .26)), T @ V((.09, -.13, .30))], .010, 4), [lathe(m, at(T, 0, y, z), ((-.012, .030), (.012, .030)), GOLD, 6, 'metal', cap=(0, 0)) for y, z in ((.0, .7), (.02, 1.3), (.06, 1.75))]))
mod('bobber', lambda T, l: (lathe(m, T, ((-.10, .02), (-.05, .09), (.02, .11)), RED, 9), lathe(m, T, ((.02, .11), (.08, .085), (.12, .02)), 'F6F2E8', 9), iron(m, [T @ V((0, 0, .1)), T @ V((0, 0, .26))], .012, 5, GOLD2), ball(m, T @ V((0, 0, .28)), .035, 'FFC860', 6, 'glow')))
def glider(T, l):
    """鷂形滑翔翼：藍白帆布、木骨、垂帶。原點在人的雙手握把"""
    N = T @ V((0, -1.35, .75)); K = T @ V((0, 1.05, .62))
    for s in (-1, 1):
        tip = T @ V((s*2.25, .55, .52)); mid = T @ V((s*1.1, .72, .50)); q = [[N, T @ V((s*.75, -.72, .84)), T @ V((s*.40, .20, .90)), T @ V((0, 0, .92))], [T @ V((s*.75, -.72, .84)), T @ V((s*1.55, -.05, .72)), T @ V((s*1.1, .25, .76)), T @ V((s*.40, .20, .90))], [T @ V((s*1.55, -.05, .72)), tip, mid, T @ V((s*1.1, .25, .76))], [T @ V((0, 0, .92)), T @ V((s*.40, .20, .90)), T @ V((s*.45, .92, .56)), K], [T @ V((s*.40, .20, .90)), T @ V((s*1.1, .25, .76)), mid, T @ V((s*.45, .92, .56))]]
        for i, p in enumerate(q): c = tint((BLUE, CANVAS, BLUE, CANVAS, BLUE)[i], .04); m.poly(p, c); m.poly(p[::-1], c)
        m.tube([N, T @ V((s*.75, -.72, .82)), T @ V((s*1.55, -.05, .70)), tip], [.045, .04, .035, .02], WOOD[1], 6); bar(m, T, (0, .15, .86), (s*1.2, .12, .74), .05, .05, WOOD[2]); iron(m, [T @ V((s*.28, 0, 0)), T @ V((s*.62, .05, .80))], .018, 5); [m.poly(z, RED) for p in ([tip, T @ V((s*2.35, .95, .42)), T @ V((s*2.18, .95, .36))],) for z in (p, p[::-1])]
    bar(m, T, (-.42, 0, 0), (.42, 0, 0), .05, .05, WOOD[0]); m.tube([N, T @ V((0, 0, .90)), K], [.045, .04, .03], WOOD[1], 6); ball(m, N, .08, GOLD, 7)
mod('glider', glider)
def rig(T, l):
    """自動採礦機：三腳架、立式鑽頭、大飛輪、接料斗"""
    for i in range(3): a = i*P2/3+PI/2; bar(m, T, (.56*math.cos(a), .56*math.sin(a), 0), (.13*math.cos(a), .13*math.sin(a), 1.42), .10, .10, WOOD[0], .02); box(m, T, (.56*math.cos(a), .56*math.sin(a), .04), (.20, .20, .08), IRON2, .02, k='metal')
    box(m, T, (0, 0, 1.42), (.46, .40, .30), BRONZE, .04, k='metal'); rivets(m, T, [(x, -.21, z) for x in (-.17, .17) for z in (1.32, 1.52)], .04); lathe(m, T, ((.34, .07), (1.28, .07)), STEEL3, 8, 'metal'); lathe(m, T, ((-.02, .01), (.14, .13), (.18, .17), (.36, .18), (.42, .10)), lambda i, j: tint(STEEL2 if j % 2 else STEEL3, .04), 9, 'metal'); W_ = T @ frame((.34, 0, 1.42), 0, 0, PI/2); gear(W_, .34, .07, 12); lathe(m, at(T, 0, 0, 1.57), ((0, .12), (.10, .13), (.20, .07), (.34, .06), (.38, .09)), STEEL3, 9, 'metal')
    B = at(T, -.18, -.56, 0, .1); box(m, B, (0, 0, .17), (.56, .36, .30), WOOD[1], .02); heap(m, at(B, 0, 0, .30), .17, 'ore', 8); box(m, T, (0, -.215, 1.42), (.15, .03, .15), 'FFC060', .01, ry=PI/4, k='glow')
mod('rig', rig)
finish(m, 'craft', 1024)
