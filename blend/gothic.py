"""第二批房子，陰鬱高瘦的木石風：歪扭小樓、厚石矮屋、角塔小宅、三層莊屋、曼薩爾店鋪、風車、鐘樓議事廳、連棟街屋。石材、木料、窗光、積雪與第一批共用；整棟會歪、會扭、屋脊下陷。正面朝 -Y"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arch, detail, kit
from arch import *
random.seed(131); reset(); m = arch.m = Mesh('gothic'); FAR = []; SM = {}
DARK = ('3F2D24', '4C382B', '33261F'); [kit.AUTO.__setitem__(c, 'wood') for c in DARK]; arch.WOOD = kit.WOOD = DARK; W0 = DARK; kit.TRIM = '33261F'
SLATE = ('3B4A63', '46587A', '34425A', '51648A'); GREY = ('474D59', '555C68', '3B404B', '626974'); SHAKE = ('5A4C42', '6A594B', '4B4039', '5E5B58')
PL, WP = {}, {}
def house(name, fn, solid, far, plaster='CDBE9F', **w): arch.CREAM = PL[name] = plaster; WP[name] = w; SMOKE.clear(); module(m, name, warp(fn, **w), solid); SM[name] = [[round(c, 2) for c in q] for q in SMOKE]; FAR.append((name, far))
def four(T, W, D, o=0):
    for i, (rz, w, d) in enumerate(((0, W, D), (PI/2, D, W), (PI, W, D), (-PI/2, D, W))): yield i, T @ frame((0, 0, 0), rz) @ frame((0, -d/2-o, 0)), w+2*o
def finial(T, x, y, z, h=1.0): F = at(T, x, y, z); lathe(m, F, ((-.1, .10), (.05, .13), (.14, .05), (.30, .08), (.38, .03), (h, .008)), IRON2, 6, 'metal'); [iron(m, [F @ V((s*.03, 0, .32)), F @ V((s*.20, 0, .40)), F @ V((s*.24, 0, .56)), F @ V((s*.14, 0, .60))], .018, 4) for s in (-1, 1)]
def lancet(T, x, z, w=.55, h=1.5, col=WARM, stone=True):
    """尖拱窗：石框、鉛條菱格"""
    F = at(T, x, 0, z); O = lambda k, y: [F @ V((a*(w/2+k), y, b)) for a, b in ((-1, -h/2-k*.6), (1, -h/2-k*.6), (1, h*.18), (.62, h*.36+k*.6), (0, h/2+k*1.1), (-.62, h*.36+k*.6), (-1, h*.18))]
    m.poly(O(0, -.03), col, 'glow'); [m.beam(O(.07, -.07)[i], O(.07, -.07)[(i+1) % 7], .26, .17, SILL if stone else W0[0], .04, up=UP(T), jit=.01) for i in range(1, 7)]; box(m, F, (0, -.15, -h/2-.10), (w+.5, .36, .15), SILL, .04)
    for s in (-1, 1): [bar(m, F, (-s*w/2, -.05, b), (s*w/2, -.05, b+w*.9), .025, .03, '23201E', 0) for b in (-h*.42, -h*.14, h*.10)]
def dormer(T, x, y, z, w=1.15, h=1.0, cols=SLATE, d=1.5):
    P = at(T, x, y, z); box(m, P, (0, d/2, h/2), (w, d, h), arch.CREAM, 0, skip='z'); [box(m, P, (s*w/2, -.02, h/2), (.16, .18, h+.05), W0[0], .03) for s in (-1, 1)]; box(m, P, (0, -.03, 0), (w+.2, .24, .16), W0[1], .03); window(P, 0, h*.52, w-.42, h-.34, False); roof(m, at(P, 0, d/2-.1), w/2+.30, d/2+.32, h-.06, h+w*1.05, 3, .34, .06, cols=cols, snow=.18, pw=1.2); m.poly([P @ V(p) for p in ((-w/2, .0, h-.05), (w/2, .0, h-.05), (0, .0, h+w*.85))], arch.CREAM)
def oriel(T, x, z0, z1, w=1.7, d=.75, cols=SLATE):
    """凸窗：三面玻璃、下有曲木托、上有小斜頂"""
    P = at(T, x, 0, 0); H = z1-z0; A = [(-w/2, .1), (-w*.30, -d), (w*.30, -d), (w/2, .1)]; m.loft([[P @ V((a, b, z)) for a, b in A] for z in (z0, z1)], arch.CREAM, cap=(1, 1))
    for i in range(3): a, b = V((*A[i], 0)), V((*A[i+1], 0)); c = (a+b)/2; e = math.atan2(b.y-a.y, b.x-a.x); window(at(P, c.x, c.y, 0, e), 0, z0+H*.54, (b-a).length-.34, H*.62, False)
    for a, b in A[0:4]: box(m, P, (a, b, z0+H/2), (.15, .15, H), W0[0], .03)
    for z in (z0, z1): [bar(m, P, (*A[i], z), (*A[i+1], z), .22, .18, W0[0], .03) for i in range(3)]
    [bar(m, P, (s*w*.28, .1, z0-.75), (s*w*.28, -d+.1, z0-.05), .15, .17, W0[1], .03) for s in (-1, 1)]; m.loft([[P @ V((a*k, .15+(b-.15)*k, z)) for a, b in [(p*1.14, q-.14) for p, q in A]] for z, k in ((z1+.06, 1), (z1+.42, .62), (z1+.95, .10))], lambda i, j: tint(cols[(i+j) % 4], .1), cap=(0, 1), smooth=False, edge=lambda i, j: .4); snowcap(m, P, 0, -d*.55, z1+.30, w*.36, .24, .12)
def hang(T, x, z, l, s=.62): iron(m, [T @ V((x, .02, z)), T @ V((x, -.35, z+.14)), T @ V((x, -.52, z)), T @ V((x, -.52, z-.14))], .024, 5); lampion(m, at(T, x, -.52, z-.50), s, False); l.append((T @ V((x, -.6, z-.5)), 60))
def quoin(T, W, D, z0, z1):
    for a in (-1, 1):
        for b in (-1, 1): k = max(2, round((z1-z0)/.48)); [box(m, T, (a*W/2, b*D/2, z0+(z1-z0)*(q+.5)/k), (.66-.16*(q % 2), .50+.16*(q % 2), (z1-z0)/k-.02), SILL if q % 2 else ROCK[1], .06, jit=.02) for q in range(k)]
def rtower(C, r, H, n=11, row=.45, skip=None):
    rows = round(H/row); lathe(m, C, ((-.1, r-.32), (H, r-.32)), '4A4A50', n)
    for q in range(rows):
        for i in range(n):
            a = (i+(q % 2)*.5)*2*PI/n; k = r+(.12 if q < 2 else 0)
            if skip and skip(a, row*q): continue
            box(m, C, ((k-.16)*math.cos(a), (k-.16)*math.sin(a), row*(q+.5)), (.44, 2*k*math.sin(PI/n)-.02, row-.015), ROCK[(i*3+q) % 5], .05, rz=a, jit=.022, skip='x')
def crest(T, L, z, sag=.4):      # 屋脊鐵飾，沿本地 Y
    [lathe(m, at(T, 0, y, z+sag*(abs(y)/L)**2+.10), ((0, .05), (.10, .07), (.34, .006)), IRON2, 5, 'metal') for y in (-L+.4+(2*L-.8)*i/max(2, round(L*1.6)) for i in range(max(2, round(L*1.6))+1))]
# 1 歪扭小樓：石底、出挑二樓、陡到不像話的屋頂
def crook(T, l):
    W, D = 4.4, 4.6; base(T, W, D, 2.55, 5, .95); quoin(T, W+.1, D+.1, 0, 2.5); door(at(T, 0, -D/2-.02), 1.15, 2.05, l, z=.18); [lancet(F @ frame((0, -.10, 0)), x, 1.55, .5, 1.1) for i, F, w in four(T, W, D) if i for x in ((-.9, .9) if i == 2 else (0,))]
    for i, F, w in four(T, W, D, .42): wood_wall(F, w, 2.62, 4.95, 3, (1,) if i % 2 else (0, 2), (1,) if i == 0 else (), shut=i > 0); corbels(F @ frame((0, .42, 0)), w-.7, 2.62, 3)
    oriel(at(T, 0, -D/2-.42), 0, 3.0, 4.7, 1.55, .6); roof(m, T, W/2+1.05, D/2+1.0, 4.8, 11.2, 11, .46, .34, cols=SLATE, snow=.10, pw=1.22); [gable(T @ frame((0, 0, 0), rz) @ frame((0, -D/2-.42, 0)), W/2+.72, 4.95, 10.7, 1.22) for rz in (0, PI)]
    dormer(T @ frame((0, 0, 0), PI/2), .1, -1.95, 6.1, 1.0, .95); dormer(T @ frame((0, 0, 0), -PI/2), -.3, -1.9, 6.4, .95, .9); chimney(T, 1.35, 1.35, 4.6, 11.0, .72); finial(T, 0, -D/2-.95, 11.45, 1.3); crest(T, D/2+.6, 11.15); hang(at(T, 0, -D/2-.1), -1.35, 2.35, l); barrel(m, at(T, 1.75, -D/2-.6), .34, .82); woodpile(m, at(T, -W/2-.65, .6, 0, PI/2), .9, 6, 4, .12); skirt(T, W, D)
house('crook', crook, [('b', 0, 0, 5.0, 5.2, 9), ('b', -2.95, .6, 1.0, 1.9), ('c', 1.75, -2.9, .38)], ([(0, 0, 5.2, 5.4, 4.9, 11.2, 0)], []), 'BFB49C', lx=.042, ly=-.012, tw=.016, sag=.25, wob=.10)
# 2 厚石矮屋：大斜頂幾乎拖到地，側面一根巨大的煙囪
def stonecot(T, l):
    W, D = 6.2, 4.8; base(T, W, D, 2.25, 4, 1.0); quoin(T, W+.15, D+.15, 0, 2.2); door(at(T, .0, -D/2-.05), 1.2, 1.95, l, z=.10); [lancet(at(T, x, -D/2-.12), 0, 1.35, .62, .95) for x in (-2.0, 2.0)]; [lancet(F @ frame((0, -.10, 0)), 0, 1.35, .6, 1.0) for i, F, w in four(T, W, D) if i == 1]
    R = T @ frame((0, 0, 0), PI/2); roof(m, R, D/2+1.15, W/2+.75, 1.95, 6.9, 9, .50, .55, cols=SHAKE, snow=.16, pw=1.55); [gable(T @ frame((0, 0, 0), rz) @ frame((0, -W/2-.05, 0)), D/2+.85, 2.2, 6.5, 1.55) for rz in (PI/2, -PI/2)]; dormer(T, 1.6, -2.0, 2.75, 1.15, .85, SHAKE, 1.7); dormer(T, -1.5, -1.9, 2.85, .95, .8, SHAKE, 1.6)
    C = at(T, -W/2-.45, .5); [box(m, C, (rnd(-.03, .03), a, .36+.44*q), (1.25-.05*q if q < 7 else .9, .8 if q < 7 else .55, .42), ROCK[(q*2+int(a > 0)) % 5], .08, jit=.03) for q in range(8) for a in ((-.42, .42) if q < 7 else (-.24, .24))]; chimney(C, 0, 0, 3.6, 7.9, .95); [snowcap(m, C, 0, s*.62, 3.25, .5, .26, .14) for s in (-1, 1)]
    P = at(T, 0, -D/2-.85); [box(m, P, (s*.95, -.25, 1.1), (.18, .18, 2.2), W0[1], .04) for s in (-1, 1)]; roof(m, P, 1.35, .85, 2.15, 3.35, 3, .42, .10, cols=SHAKE, snow=.22, pw=1.1); hang(at(T, 0, -D/2-1.55), 0, 2.45, l, .55); woodpile(m, at(T, 2.6, D/2+.7, 0), 1.4, 7, 4, .13); chop(m, at(T, 2.9, -D/2-1.2)) if hasattr(detail, 'chop') else None; skirt(T, W, D)
house('stonecot', stonecot, [('b', 0, 0, 6.7, 5.3, 6), ('b', -3.55, .5, 1.3, 1.7), ('c', -.95, -3.5, .2), ('c', .95, -3.5, .2), ('b', 2.6, 3.1, 1.6, 1.0)], ([(0, 0, 6.6, 5.2, 2.3, 6.9, 1)], []), 'C9BDA4', lx=-.02, ly=.015, tw=-.008, sag=.55, wob=.06)
# 3 角塔小宅：木架屋配一座圓石塔樓梯間
def turret(T, l):
    W, D = 5.2, 4.6; H = at(T, .5, .3); base(H, W, D, 1.0, 2, .95); R = H @ frame((0, 0, 0), PI/2)
    for i, F, w in four(H, W, D, -.08): wood_wall(F, w, .95, 3.2, 4 if i % 2 == 0 else 3, (0, 3) if i == 0 else (1,), (1, 2) if i == 0 else (), box_=i == 0)
    roof(m, R, D/2+.85, W/2+.75, 3.05, 7.7, 8, .48, .32, cols=GREY, snow=.12, pw=1.2); [gable(H @ frame((0, 0, 0), rz) @ frame((0, -W/2+.02, 0)), D/2+.60, 3.2, 7.35, 1.2) for rz in (PI/2, -PI/2)]; door(at(H, .1, -D/2-.02), 1.15, 2.05, l, z=.18); dormer(H, 1.3, -1.75, 3.9, 1.05, .95, GREY)
    C = at(T, -2.45, -1.5); rtower(C, 1.35, 4.95); [lancet(C @ frame((1.34*math.cos(a), 1.34*math.sin(a), 0), a+PI/2), 0, z, .42, 1.05) for a, z in ((-1.9, 1.7), (-.9, 3.6), (-2.7, 3.7), (2.6, 2.4))]; N = 8
    lathe(m, C, ((4.9, 1.2), (4.95, 1.62), (5.12, 1.64), (5.14, 1.2)), W0[0], 12)
    for i in range(N): a = (i+.5)*2*PI/N; F = C @ frame((1.42*math.cos(a), 1.42*math.sin(a), 0), a+PI/2); box(m, F, (0, .06, 5.85), (1.12, .12, 1.45), arch.CREAM, 0, skip='Y'); (window(F, 0, 5.9, .52, .85, False) if i % 2 else bar(m, F, (-.42, -.03, 5.3), (.42, -.03, 6.4), .12, .13, W0[1], .02)); b = i*2*PI/N; box(m, C, (1.54*math.cos(b), 1.54*math.sin(b), 5.85), (.17, .17, 1.5), W0[0], .03, rz=b); bar(m, C, (1.25*math.cos(b), 1.25*math.sin(b), 4.35), (1.60*math.cos(b), 1.60*math.sin(b), 4.95), .13, .14, W0[0], .02)
    cone(m, C @ V((0, 0, 6.5)), 2.15, 4.9, 9, 13, GREY, .08); finial(C, 0, 0, 11.3, 1.1); chimney(H, 1.9, .9, 3.2, 8.1, .75); finial(H, W/2+.7, 0, 7.95, .9); finial(H, -W/2-.7, 0, 7.95, .9); hang(at(H, .1, -D/2-.05), 1.25, 2.5, l); barrel(m, at(T, 3.1, -2.75), .34, .82); skirt(H, W, D)
house('turret', turret, [('b', .5, .3, 5.6, 5.1, 7), ('c', -2.45, -1.5, 1.6, 10), ('c', 3.1, -2.75, .38)], ([(.5, .3, 5.2, 4.8, 3.2, 7.7, 1)], [(-2.45, -1.5, 1.45, 6.5, 11.4)]), 'D0C2A3', lx=-.018, ly=-.010, tw=.006, sag=.30, wob=.05)
# 4 三層莊屋：逐層出挑、歪出去的前山牆、矮側翼
def manor(T, l):
    W, D = 6.8, 5.8; H = at(T, -1.5, .2); base(H, W, D, 2.8, 5, 1.05); quoin(H, W+.12, D+.12, 0, 2.75); door(at(H, 1.2, -D/2-.06), 1.35, 2.2, None, z=.18); [lancet(at(H, x, -D/2-.12), 0, 1.6, .58, 1.35) for x in (-2.3, -1.0)]; [lancet(F @ frame((0, -.10, 0)), x, 1.6, .55, 1.3) for i, F, w in four(H, W, D) if i > 1 for x in (-1.5, 1.5)]
    for i, F, w in four(H, W, D, .36): wood_wall(F, w, 2.85, 5.05, 5 if i % 2 == 0 else 4, (1, 4) if i == 0 else (1, 2), (0,) if i == 0 else (), shut=i != 0); corbels(F @ frame((0, .36, 0)), w-.6, 2.86, 5)
    for i, F, w in four(H, W, D, .70): wood_wall(F, w, 5.1, 7.15, 5 if i % 2 == 0 else 4, (0, 2, 4) if i == 0 else (0, 3), (), shut=False); corbels(F @ frame((0, .34, 0)), w-.6, 5.12, 5)
    R = H @ frame((0, 0, 0), PI/2); roof(m, R, D/2+1.45, W/2+1.35, 6.95, 12.6, 10, .56, .42, cols=SLATE, snow=.10, pw=1.18); [gable(H @ frame((0, 0, 0), rz) @ frame((0, -W/2-.72, 0)), D/2+1.15, 7.15, 12.2, 1.18) for rz in (PI/2, -PI/2)]
    P = at(H, -1.35, -D/2-.70); roof(m, at(P, 0, 1.0), 2.05, 2.15, 6.95, 11.2, 8, .50, .20, cols=SLATE, snow=.12, pw=1.12); gable(at(P, 0, -.42), 1.85, 7.1, 10.9, 1.12); box(m, P, (0, -.15, 7.0), (3.5, .6, .35), W0[0], .05); oriel(at(P, 0, .0), 0, 3.3, 5.0, 1.9, .65); dormer(H, 2.1, -3.0, 8.0, 1.1, 1.0)
    G = at(T, 3.75, .7); base(G, 3.6, 4.4, 2.3, 4); quoin(G, 3.7, 4.5, 0, 2.3); lancet(at(G, .1, -2.32), 0, 1.35, .75, 1.2); roof(m, G @ frame((0, 0, 0), PI/2), 2.75, 2.3, 2.15, 5.6, 6, .5, .2, cols=SHAKE, snow=.18, pw=1.2); gable(G @ frame((0, 0, 0), PI/2) @ frame((0, -1.85, 0)), 2.45, 2.3, 5.3, 1.2)
    S = at(H, 1.2, -D/2-1.1); [box(m, S, (s*1.12, -.35, 1.25), (.42, .42, 2.5), ROCK[1], .07, jit=.02) for s in (-1, 1)]; roof(m, S, 1.6, 1.1, 2.5, 4.3, 4, .44, .12, cols=SLATE, snow=.2, pw=1.1); gable(at(S, 0, -.8), 1.4, 2.5, 4.1, 1.1, wn=False); hang(at(S, 0, -.95), 0, 2.75, l, .6); chimney(H, 2.7, 1.2, 6.6, 13.2, .95); chimney(H, -3.0, 1.0, 6.6, 12.9, .75); finial(H, -W/2-1.3, 0, 12.95, 1.3); finial(H, W/2+1.3, 0, 12.95, 1.3); finial(P, 0, -1.1, 11.35, 1.1); crate(m, at(T, 3.1, -2.3, 0, .3), .8); barrel(m, at(T, 4.3, -2.2), .38, .9); skirt(H, W, D); skirt(G, 3.6, 4.4)
house('manor', manor, [('b', -1.5, .2, 7.3, 6.3, 11), ('b', 3.75, .7, 4.1, 4.9, 5), ('c', -1.42, -4.25, .32), ('c', .82, -4.25, .32), ('l', 3.1, -2.3, 4.3, -2.25, .5)], ([(-1.5, .2, 7.8, 6.8, 7.1, 12.6, 1), (3.75, .7, 3.8, 4.6, 2.3, 5.6, 1)], []), 'C4B79C', lx=.022, ly=-.012, tw=.007, sag=.35, wob=.08)
# 5 曼薩爾店鋪：鼓肚屋頂、櫥窗、雨篷、陽台、外梯
def shop(T, l):
    W, D = 7.4, 6.0; base(T, W, D, .8, 1, 1.1); door(at(T, 0, -D/2-.04), 1.4, 2.2, None, arch=False, z=.18)
    for i, F, w in four(T, W, D, -.05):
        if i: wood_wall(F, w, .78, 3.15, 4, (1, 2) if i == 2 else (0, 3), shut=True); continue
        box(m, F, (0, .12, 2.0), (w, .16, 2.4), W0[1], 0, skip='Y'); [box(m, F, (0, -.08, z), (w+.2, .3, .26), W0[0], .05) for z in (.88, 3.06)]
        for s in (-1, 1):
            window(F, s*2.25, 1.82, 2.1, 1.35, False); [box(m, F, (s*2.25+a, -.09, 1.82), (.06, .1, 1.35), W0[2], .01) for a in (-.35, .35)]; [box(m, F, (s*x, -.08, 1.95), (.24, .26, 2.2), W0[0], .04) for x in (.92, 3.55)]
            for k in range(8): x = s*2.25-1.25+.3125*(k+.5); c = ('8A3B2E', CANVAS)[k % 2]; m.loft([[F @ V((x-.15, -.12, 2.98)), F @ V((x+.15, -.12, 2.98))], [F @ V((x-.15, -1.05, 2.60)), F @ V((x+.15, -1.05, 2.60))], [F @ V((x-.15, -1.07, 2.42)), F @ V((x+.15, -1.07, 2.42))]], c, cap=(0, 0), close=False, flip=True); m.loft([[F @ V((x-.15, -.12, 2.96)), F @ V((x+.15, -.12, 2.96))], [F @ V((x-.15, -1.04, 2.58)), F @ V((x+.15, -1.04, 2.58))]], '6A5A48', cap=(0, 0), close=False)
            [bar(m, F, (s*2.25+a, -.1, 2.2), (s*2.25+a, -1.02, 2.58), .04, .04, IRON2, 0, k='metal') for a in (-1.15, 1.15)]; snowcap(m, F, s*2.25+.3, -.45, 2.82, .7, .28, .10)
            [lathe(m, at(F, s*2.25+a, -.30, 1.06), ((0, .09), (.12, .11), (.2, .05), (.27, .06)), ('7FD36B', 'E59AC0', '8FE3FF', 'FFD27A')[int((a+1)*2) % 4], 7) for a in (-.8, -.3, .3, .75)]
    pw = .60; X, L, ZE, ZR = W/2+.75, D/2+.8, 3.05, 9.4; roof(m, T, X, L, ZE, ZR, 10, .56, .30, cols=GREY, pw=pw, snow=.10)
    for rz in (0, PI):
        F = T @ frame((0, 0, 0), rz) @ frame((0, -D/2-.18, 0)); Z = lambda x: ZE+(ZR-ZE)*max(0, 1-abs(x)/X)**pw-.14; xs = [-W/2+W*i/16 for i in range(17)]; m.loft([[F @ V((x, .06, 3.1)) for x in xs], [F @ V((x, .06, max(3.12, Z(x)))) for x in xs]], arch.CREAM, cap=(0, 0), close=False); [box(m, F, (0, -.04, z), (w, .24, .22), W0[0], .04) for z, w in ((3.25, W), (5.55, W-.5), (7.35, W*.72))]; [box(m, F, (x, -.03, (3.2+Z(x))/2), (.2, .2, Z(x)-3.2), W0[1], .03) for x in (-2.6, -1.25, 1.25, 2.6)]; [bar(m, F, (s*2.5, -.02, 5.6), (s*1.35, -.02, 7.25), .14, .15, W0[1], .03) for s in (-1, 1)]; [window(F, x, 6.35, .8, 1.05, False) for x in (-.62, .62)]
        if rz: window(F, 0, 4.4, 1.0, 1.2); continue
        m.poly([F @ V((x, -.0, z)) for x, z in ((-.6, 3.4), (.6, 3.4), (.6, 5.3), (-.6, 5.3))], WARM, 'glow'); [box(m, F, (x, -.05, 4.35), (.08, .1, 1.95), W0[2], .01) for x in (-.62, 0, .62)]; [box(m, F, (0, -.05, z), (1.3, .1, .07), W0[2], .01) for z in (3.9, 4.6, 5.3)]; [window(F, x, 4.4, .75, 1.1) for x in (-1.95, 1.95)]
        box(m, F, (0, -.72, 3.30), (3.6, 1.35, .16), W0[1], .03); [bar(m, F, (x, -.05, 2.75), (x, -1.2, 3.25), .14, .16, W0[0], .03) for x in (-1.5, 1.5)]; [box(m, F, (x, -1.34, 3.85), (.11, .11, 1.0), W0[0], .02) for x in (-1.75, -.6, .6, 1.75)]; [bar(m, F, (-1.8, -1.34, z), (1.8, -1.34, z), .09, .10, W0[1], .02) for z in (4.32, 3.6)]; [bar(m, F, (s*1.75, -1.34, z), (s*1.75, -.05, z), .09, .10, W0[1], .02) for s in (-1, 1) for z in (4.32, 3.6)]; [box(m, F, (-1.5+.33*k, -1.34, 3.95), (.05, .05, .7), W0[2], .01) for k in range(10)]; snowcap(m, F, -1.0, -1.34, 4.36, .6, .10, .08); banner(m, at(F, 0, -1.42, 3.95), .9, 1.0)
    [dormer(T @ frame((0, 0, 0), rz), x, -3.05, 5.2, 1.1, 1.0, GREY, 1.6) for rz in (PI/2, -PI/2) for x in (-1.5, 1.5)]; chimney(T, -1.7, 1.5, 7.6, 11.0, .85); finial(T, 0, -D/2-.75, 9.6, 1.1); hang(at(T, 0, -D/2-.05), 3.6, 3.1, l); crest(T, D/2+.4, 9.35, .3); crate(m, at(T, 3.2, -D/2-.85, 0, .15), .7, True, 'apple'); barrel(m, at(T, -3.3, -D/2-.8), .36, .88); skirt(T, W, D)
house('shop', shop, [('b', 0, 0, 7.8, 6.5, 8), ('c', 3.2, -3.85, .5), ('c', -3.3, -3.8, .42)], ([(0, 0, 7.4, 6.2, 5.5, 9.4, 0)], []), 'B9B19C', lx=-.016, ly=-.010, tw=-.006, sag=.28, wob=.06)
# 6 風車：石底、木板塔身、環形走道；葉片是另一件，會轉
HUB = (0, -2.75, 9.35)
def mill(T, l):
    N = 8; R = lambda z: 2.75-.135*(z-3.0); rtower(T, 3.0, 3.15, 16, .45, lambda a, z: z < 2.2 and abs(math.atan2(math.sin(a+PI/2), math.cos(a+PI/2))) < .28); door(at(T, 0, -2.88), 1.2, 2.05, l, z=.18); [lancet(T @ frame((3.02*math.cos(a), 3.02*math.sin(a), 0), a+PI/2), 0, 1.7, .5, 1.0) for a in (-.35, -2.8, 1.5)]
    lathe(m, T, ((3.1, 2.6), (3.12, 3.55), (3.28, 3.58), (3.30, 2.6)), W0[1], N, rot=PI/8, edge=lambda i, j: .4)
    for i in range(N):
        a = i*2*PI/N; b = (i+1)*2*PI/N; c = (a+b)/2; P = lambda t, r, z: (r*math.cos(t), r*math.sin(t), z); k = PI/8; A, B_ = a+k, b+k
        for q in range(12): z0, z1 = 3.3+.47*q, 3.3+.47*(q+1); m.loft([[T @ V(P(A, R(z0)+.10, z0)), T @ V(P(B_, R(z0)+.10, z0))], [T @ V(P(A, R(z1)+.02, z1+.04)), T @ V(P(B_, R(z1)+.02, z1+.04))]], tint(('6A594B', '5A4C42', '75655A', '5E5B58')[(q*3+i) % 4], .08), 'wood', cap=(0, 0), close=False, edge=lambda i, j: .25)
        m.beam(T @ V(P(A, R(3.2)+.10, 3.2)), T @ V(P(A, R(9.0)+.08, 9.0)), .24, .24, W0[0], .04); bar(m, T, P(A, 2.75, 2.35), P(A, 3.35, 3.1), .16, .18, W0[0], .03); box(m, T, P(A, 3.42, 3.75), (.12, .12, .95), W0[0], .02, rz=A); [bar(m, T, P(A, 3.42, z), P(B_, 3.42, z), .08, .09, W0[1], .015) for z in (3.72, 4.18)]
    for a, z in ((-PI/2, 5.2), (0, 5.6), (PI, 5.4), (PI/2, 5.0), (0, 7.6), (PI, 7.7)): window(T @ frame(((R(z)*math.cos(PI/8)+.12)*math.cos(a), (R(z)*math.cos(PI/8)+.12)*math.sin(a), 0), a+PI/2), 0, z, .62, .95, False)
    lathe(m, T, ((8.9, 1.7), (8.95, 2.30), (9.12, 2.32), (9.14, 1.7)), W0[0], N, rot=PI/8); cone(m, T @ V((0, 0, 9.1)), 2.55, 3.5, 7, 14, SHAKE, .12); finial(T, 0, 0, 12.5, 1.0); bar(m, T, (0, -.6, HUB[2]), (0, HUB[1]+.18, HUB[2]), .34, .34, W0[0], .06); [snowcap(m, T, 3.15*math.cos(a), 3.15*math.sin(a), 3.28, .5, .22, .1) for a in (.4, 2.2, 4.0)]; [sack(m, at(T, x, -3.6), .40) for x in (1.6, 2.2)]; skirt(T, 5.4, 5.4)
house('mill', mill, [('c', 0, 0, 3.2, 10), ('l', 1.6, -3.6, 2.2, -3.6, .4)], ([], [(0, 0, 2.6, 9.1, 12.6)]))
def sails(T, l):
    lathe(m, T @ frame((0, 0, 0), 0, PI/2), ((-.25, .22), (.0, .34), (.20, .30), (.36, .10)), IRON2, 8, 'metal')
    for q in range(4):
        F = T @ frame((0, 0, 0), 0, 0, q*PI/2+.35); bar(m, F, (0, -.05, 0), (0, -.05, 5.3), .17, .20, W0[0], .04); [bar(m, F, (-.10, -.02, z), (1.05, .14, z), .06, .06, W0[1], .01) for z in (1.0, 1.7, 2.4, 3.1, 3.8, 4.5, 5.2)]; [bar(m, F, (x, .02+.12*x, .95), (x, .02+.12*x, 5.25), .05, .06, W0[1], .01) for x in (.5, 1.05)]
        for k, (z0, z1) in enumerate(((1.0, 2.35), (2.45, 3.8), (3.85, 5.15))):
            if q == 2 and k == 1: continue
            for fl in (0, 1): m.loft([[F @ V((.06, .03, z0)), F @ V((1.0, .13, z0+.05*k))], [F @ V((.06, .08, (z0+z1)/2)), F @ V((.98, .20, (z0+z1)/2))], [F @ V((.06, .03, z1)), F @ V((1.0, .13, z1))]], ('D9CDB2', 'CFC0A0')[k % 2], cap=(0, 0), close=False, flip=bool(fl), smooth=True)
module(m, 'sails', sails); SM['sails'] = []
# 7 鐘樓議事廳：高窄石廳、扶壁、尖塔
def belfry(T, l):
    W, D = 6.6, 10.4; H = at(T, 1.5, .3); base(H, W, D, 4.3, 8, 1.2); door(at(H, 0, -D/2-.08), 1.7, 2.6, l, 2, z=.36); quoin(H, W+.15, D+.15, 0, 4.3)
    for i, F, w in four(H, W, D):
        if i == 0: [lancet(F @ frame((0, -.12, 0)), x, 2.3, .55, 1.8) for x in (-2.1, 2.1)]; continue
        xs = (-3.6, -1.2, 1.2, 3.6) if i % 2 else (-1.5, 1.5); [lancet(F @ frame((0, -.12, 0)), x, 2.55, .72, 2.1) for x in xs]
        for x in ((-4.8, -2.4, 0, 2.4, 4.8) if i % 2 else (0,)): [box(m, F, (x, -.20-.16*(3-q), .55+q*1.08), (.60, .5+.30*(3-q), 1.06), ROCK[(q*2+int(x)) % 5], .08, jit=.025) for q in range(4)]; box(m, F, (x, -.22, 4.28), (.74, .7, .2), SILL, .05, rx=.3); snowcap(m, F, x, -.45, 3.75, .34, .22, .1)
    box(m, H, (0, 0, 4.36), (W+.6, D+.6, .24), W0[0], .06); roof(m, H, W/2+.95, D/2+.8, 4.3, 11.4, 12, .56, .30, cols=SLATE, snow=.10, pw=1.14); [gable(H @ frame((0, 0, 0), rz) @ frame((0, -D/2-.02, 0)), W/2+.70, 4.5, 11.0, 1.14) for rz in (0, PI)]; [dormer(H @ frame((0, 0, 0), rz), x, -2.35, 5.9, .95, .95, SLATE, 1.5) for rz in (PI/2, -PI/2) for x in (-2.6, 1.0, 3.6)]; crest(H, D/2+.5, 11.35, .3); finial(H, 0, D/2+.7, 11.6, 1.2)
    C = at(T, -3.55, -3.2); s = 3.3; base(C, s, s, 8.8, 17); quoin(C, s+.1, s+.1, 0, 8.8); [lancet(F @ frame((0, -.12, 0)), 0, z, .5, 1.5) for i, F, w in four(C, s, s) if i != 1 for z in (2.2, 5.0)]; [box(m, F, (0, -.05, z), (w+.35, .42, .24), SILL, .06) for i, F, w in four(C, s, s) for z in (3.6, 6.4, 8.8)]
    for i, F, w in four(C, s, s):      # 鐘面
        if i == 1: continue
        K = at(F, 0, -.16, 7.6); m.poly([K @ V((.78*math.cos(a), -.02, .78*math.sin(a))) for a in (q*PI/8 for q in range(16))], 'FFE2A8', 'glow'); [m.beam(K @ V((.84*math.cos(a), -.05, .84*math.sin(a))), K @ V((.84*math.cos(a+PI/8), -.05, .84*math.sin(a+PI/8))), .18, .16, GOLD2, .03, up=UP(F)) for a in (q*PI/8 for q in range(16))]; [box(m, K, (.62*math.cos(a), -.05, .62*math.sin(a)), (.14, .05, .05), '2A211C', 0, ry=-a) for a in (q*PI/6 for q in range(12))]; bar(m, K, (0, -.08, 0), (.30, -.08, .30), .05, .07, '2A211C', 0); bar(m, K, (0, -.08, 0), (-.06, -.08, .60), .04, .05, '2A211C', 0)
    for i, F, w in four(C, s, s, .10): [box(m, F, (x, .0, 9.85), (.26, .26, 2.0), W0[0], .05) for x in (-w/2+.05, 0)]; [bar(m, F, (x, .0, 10.0), (x+e*.7, .0, 10.75), .14, .16, W0[1], .03) for x, e in ((-w/2+.05, 1), (0, 1), (0, -1), (w/2-.05, -1))]; box(m, F, (0, 0, 9.15), (w, .16, .5), W0[1], .03)
    box(m, C, (0, 0, 8.95), (s+.5, s+.5, .2), W0[0], .05); box(m, C, (0, 0, 10.95), (s+.7, s+.7, .28), W0[0], .06); lathe(m, at(C, 0, 0, 9.55), ((0, .62), (.08, .60), (.35, .42), (.75, .34), (.88, .16), (1.0, .05)), GOLD2, 12, 'metal', smooth=True); lampion(m, at(C, .9, -.9, 10.1), .7, False); l.append((C @ V((.9, -.9, 10.0)), 70))
    m.loft([[C @ V((a*k, b*k, z)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z, k in ((11.0, 2.35), (11.6, 1.75), (12.8, 1.15), (15.0, .55), (18.2, .03))], '262A33', cap=(0, 1), smooth=False)
    for i, F, w in four(C, 0, 0):      # 尖塔瓦：四面各自疊
        pr = lambda t: (2.35-.60*min(1, t/.085) if t < .085 else 1.75-.60*(t-.085)/.165 if t < .25 else 1.15-.60*(t-.25)/.305 if t < .555 else .55-.52*(t-.555)/.445)
        for q in range(15):
            t0, t1 = q/15, min(1, (q+1.3)/15); w0, w1 = pr(t0), pr(t1); n = max(1, round(w0*2/.5))
            for j in range(n):
                a, b = -1+2*j/n+.02, -1+2*(j+1)/n-.02; g = tint(SNOW if rnd(0, 1) < .10 else random.choice(SLATE), .12); z0, z1 = 11+7.2*t0, 11+7.2*t1; k = m.pts([F @ V(p) for p in ((a*w0, -w0-.05, z0-.02), (b*w0, -w0-.05, z0-.02), (b*w0, -w0-.13, z0+.06), (a*w0, -w0-.13, z0+.06), (b*w1, -w1-.02, z1), (a*w1, -w1-.02, z1))]); o = rnd(0, 8); wd = (b-a)*w0; uv = [(0, 0), (wd, 0), (wd, .1), (0, .1), (wd, .6), (0, .6)]; [m.face([k+e for e in fc], g, [(uv[e][0]/2+o, uv[e][1]/2+o) for e in fc], ed) for fc, ed in (((0, 1, 2, 3), .6), ((3, 2, 4, 5), 0))]
    finial(C, 0, 0, 18.0, 1.8); [finial(C, a*2.2, b*2.2, 11.15, .9) for a in (-1, 1) for b in (-1, 1)]; [banner(m, at(H, x, -D/2-.5, 4.1), .8, 2.2) for x in (-2.9, 2.9)]; skirt(H, W, D)
house('belfry', belfry, [('b', 1.5, .3, 8.2, 11.0, 10), ('b', -3.55, -3.2, 3.8, 3.8, 17)], ([(1.5, .3, 7.0, 10.8, 4.4, 11.4, 0), (-3.55, -3.2, 3.5, 3.5, 10.9, 11.0, 0)], [(-3.55, -3.2, 1.75, 11.0, 18.2)]), 'C9BDA4', lx=.006, ly=.0, tw=.002, sag=.35, wob=.03)
# 8 連棟街屋：三戶高低不齊擠在一起
def row(T, l):
    D = 6.2; x = -5.6
    for k, (W, zs, zr, cols, pl, y, ln) in enumerate(((3.9, (2.6, 5.0), 9.8, GREY, 'BFB49C', .2, 0), (3.6, (2.8, 5.1, 7.2), 12.6, SLATE, 'CDBE9F', -.25, 1), (3.7, (2.5, 4.7), 9.2, SHAKE, 'B9A98C', .35, 2))):
        H = at(T, x+W/2, y); x += W; arch.CREAM = pl; base(H, W, D, zs[0], 5, .9 if k != 1 else None) if k != 1 else base(H, W, D, zs[0], 5, .9); dx = (-.0, 0, .0)[k]; door(at(H, dx, -D/2-.05), 1.1, 2.0, l if k != 1 else None, z=.18); quoin(H, W+.04, D+.08, 0, zs[0])
        for q in range(len(zs)-1):
            o = .30*(q+1)
            for rz in (0, PI): F = H @ frame((0, 0, 0), rz) @ frame((0, -D/2-o, 0)); wood_wall(F, W+.05, zs[q]+.05, zs[q+1], 3, (0, 2) if (q+k) % 2 or rz else (1,), (1,) if (q+k) % 2 == 0 and not rz and k == 0 else (), shut=k != 1); corbels(F @ frame((0, .32, 0)), W-.2, zs[q]+.06, 3)
            for s in (-1, 1): F = H @ frame((s*W/2, 0, 0), s*PI/2); (wood_wall(F, D+2*o, zs[q]+.05, zs[q+1], 4, (1, 2)) if k != 1 and s == k-1 or k == 1 and q else None)
        o = .30*(len(zs)-1); ze = zs[-1]; roof(m, H, W/2+.42, D/2+o+.65, ze-.15, zr, 9, .46, .22, cols=cols, snow=.12, pw=1.12); [gable(H @ frame((0, 0, 0), rz) @ frame((0, -D/2-o, 0)), W/2+.22, ze, zr-.35, 1.12) for rz in (0, PI)]; finial(H, 0, -D/2-o-.6, zr+.15, 1.1); chimney(H, (.9, -1.0, .8)[k], 1.6, ze, zr+.7, .68)
        if k == 0: oriel(at(H, 0, -D/2-.30), 0, 3.0, 4.75, 1.5, .55, cols)
        if k == 2: dormer(H @ frame((0, 0, 0), PI/2), -.8, -1.5, 5.5, 1.0, .9, cols)
        if k == 1: F = at(H, 0, -D/2-.1); iron(m, [F @ V((1.2, 0, 2.62)), F @ V((1.2, -.9, 2.75)), F @ V((1.2, -1.15, 2.6))], .035, 5); box(m, F, (1.2, -.75, 2.18), (.08, .9, .62), W0[1], .03); [chain(m, F @ V((1.2, y0, 2.48)), F @ V((1.2, y0, 2.72)), .04) for y0 in (-.45, -1.0)]; box(m, F, (1.2, -.75, 2.18), (.14, .34, .34), GOLD, .03, rx=PI/4); hang(F, -1.25, 2.6, l)
    barrel(m, at(T, -5.9, -D/2-.45), .36, .88); crate(m, at(T, 1.75, -D/2-.75, 0, .2), .7); planks(m, at(T, 5.1, D/2+.9, 0, .1), 1.8); skirt(T, 11.2, D+.4)
house('row', row, [('b', 0, .05, 11.8, 6.9, 9), ('c', -5.9, -3.55, .4), ('c', 1.75, -3.85, .5)], ([(-3.65, .2, 3.9, 6.8, 5, 9.8, 0), (.1, -.25, 3.6, 7.2, 7.2, 12.6, 0), (3.75, .35, 3.7, 6.8, 4.7, 9.2, 0)], []), lx=.012, ly=-.010, tw=.003, sag=.25, wob=.09)
# 遠景版：跟近景同樣的歪斜，切換時不跳
ZS = {'crook': 2.6, 'stonecot': 2.2, 'turret': 1.0, 'manor': 2.8, 'shop': .8, 'row': 2.6}; FC = {'stonecot': SHAKE, 'turret': GREY, 'shop': GREY, 'mill': SHAKE}
def far(name, q):
    def f(T, l):
        c = FC.get(name, SLATE)
        for k, (x, y, W, D, ZE, ZR, cross) in enumerate(q[0]): farhouse(T, x, y, W-.2, D-.2, min(ZE-1.2, ZS.get(name, ZE)) if name != 'belfry' else ZE-(.4 if k == 0 else 2), ZE, ZR, cross, (GREY, SLATE, SHAKE)[k] if name == 'row' else SHAKE if name == 'manor' and k else c, PL[name], .6 if name == 'shop' else 1.2, W0)
        for x, y, r, z0, z1 in q[1]: farcone(T, x, y, r, z0, z1, c, '6A594B' if name == 'mill' else '948D83')
    return f
for n, q in FAR: arch.CREAM = PL[n]; module(m, n+'F', warp(far(n, q), **WP[n]))
KIT['smoke'] = SM; KIT['hub'] = {'mill': HUB}; finish(m, 'gothic', 3072 if not FAST else 2048, 16, .45, 3.0)
