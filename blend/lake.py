"""湖邊：釣魚小屋、碼頭、小船。原點在世界原點，座標直接用地圖的 x、n"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arch
from arch import *
random.seed(52); reset(); h = m = arch.m = Mesh('lake'); lights = []; U = WORLD['hut']; T0 = frame((U['x'], U['n'], .15), -PI/2)      # 門朝西面向湖
W, D = U['d']-.3, U['w']-.3; T = T0
base(T, W, D, .95, 2, .95)
for i, (rz, w, d) in enumerate(((0, W, D), (PI/2, D, W), (PI, W, D), (-PI/2, D, W))): F = T @ frame((0, 0, 0), rz) @ frame((0, -d/2+.08, 0)); wood_wall(F, w-.2, .92, 3.1, 3, (0, 2), (1,) if i == 0 else (), box_=i != 2)
roof(m, T, W/2+.75, D/2+.65, 2.95, 7.0, 8, .55, .32, snow=.16); [gable(T @ frame((0, 0, 0), rz) @ frame((0, -D/2+.08, 0)), W/2+.5, 3.05, 6.8) for rz in (0, PI)]; door(at(T, 0, -D/2-.02), 1.2, 2.1, lights, z=.18)
P = at(T, 0, -D/2-.75); roof(m, P, 1.3, .62, 2.72, 3.7, 3, .42, .08, snow=.2); [(box(m, P, (s*1.1, -.42, 1.35), (.14, .14, 2.6), WOOD[0], .03), bar(m, P, (s*1.1, -.42, 2.05), (s*1.1, .3, 2.6), .08, .08, WOOD[1], .02), box(m, P, (s*1.1, -.42, .12), (.32, .32, .26), ROCK[1], .05)) for s in (-1, 1)]
chimney(T, 1.9, 1.4, 0, 7.0, .95); skirt(T, W, D); print('EXPORT- 煙囪', [[round(q, 2) for q in p] for p in SMOKE])
def post(p, z0):      # 碼頭燈：木柱、鐵彎勾、燈籠
    x, n, z = p; h.tube([(x, n, z0), (x, n, z+.75)], [.12, .09], WOOD[0], 8, smooth=False); F = frame((x, n, 0)); [box(m, F, (0, 0, q), (.28, .28, .09), IRON2, .015, k='metal') for q in (.75, z+.35)]; iron(m, [(x, n, z+.55), (x+.18, n, z+.78), (x+.42, n, z+.72), (x+.46, n, z+.46)], .028, 6); lampion(m, frame((x+.46, n, z)), .95); lights.append((V((x+.46, n, z)), 90)); box(m, F, (0, 0, z+.80), (.26, .26, .10), GOLD2, .03)
for x, n in ((-180.35, -124.7), (-180.35, -131.3), (-160.6, -124.5), (-160.6, -131.5)): post((x, n, 2.2), -2.5)
for p in WORLD['pier']:      # 高樁之間垂粗繩
    k = int(p['w']/3)
    for s in (-1, 1):
        q = [(p['x']-p['w']/2+.3+(p['w']-.6)*i/k, p['n']+s*p['d']/2) for i in range(0, k+1, 2)]
        if p['w'] > 10: [iron(m, [(a[0]+(b_[0]-a[0])*t/8, a[1], p['h']+.88-.42*math.sin(PI*t/8)) for t in range(9)], .035, 6, 'A88B5E') for a, b_ in zip(q, q[1:])]
for p in WORLD['pier']:
    n = round(p['w']/.42); [h.block(frame((p['x']-p['w']/2+(i+.5)*p['w']/n, p['n']+rnd(-.05, .05), p['h']-.06), rnd(-.02, .02)), (p['w']/n-.03, p['d']+rnd(-.05, .12), .12), WOOD[i % 3], .02, .008) for i in range(n)]
    for i in range(int(p['w']/3)+1):
        for s in (-1, 1): x = p['x']-p['w']/2+.3+(p['w']-.6)*i/int(p['w']/3); H = 1.05 if i % 2 == 0 else .15; h.tube([(x, p['n']+s*p['d']/2, -3.2), (x, p['n']+s*p['d']/2, p['h']+H)], [.17, .14], WOOD[0], 7, smooth=False); drift(h, x, p['n']+s*p['d']/2, p['h']+H-.03, .16, .16, .08, 6)
# 小船
T = frame((-171, -131.6, -.62), .12); prof = lambda t: (.72*math.sin(PI*min(1, .12+t*.88))**.6, .28*(abs(t-.5)*2)**2.4)
h.loft([[T @ V((-2.1+4.2*t, prof(t)[0]*x, prof(t)[1]+z)) for x, z in ((-1, .55), (-.8, .15), (-.4, -.05), (0, -.1), (.4, -.05), (.8, .15), (1, .55), (.9, .55), (.7, .18), (0, .03), (-.7, .18), (-.9, .55))] for t in (i/8 for i in range(9))], lambda i, j: tint(WOOD[j % 3], .1), smooth=False, cap=(1, 1)); [h.block(T @ frame((x, 0, .42)), (.28, 1.25, .07), WOOD[1], .02) for x in (-.8, .6)]
o = h.done(sharp=42); bake(o, 'lake', 2048, 20, near=.5, far=3.0, lights=lights); out([o], 'lake')
