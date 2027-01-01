"""要塞的高細節零件庫：燈杆、鐵藝、木桶、貨箱、攤位、推車、帳篷…。道具與建築共用。每個函式把一件東西畫進網格 m，T 是擺放矩陣（正面朝本地 -Y）"""
from kit import *
IRON2, ROPE, CANVAS, HAY, SOIL2, PAPER, RED = '3B4250', 'B08D57', 'D9CDB2', 'C9A048', '4A3828', 'E9DDBE', 'A8402C'; LOGEND = 'C99F66'
KIT = {'order': [], 'solid': {}, 'halo': {}, 'fire': {}, 'tris': {}}; LIGHTS = []; NOW = [0.0, None]
def module(m, name, fn, solid=(), halo=()):
    """登記一件模組：放在 X=30*i，記下擋路範圍與發光點，寫進 json 給遊戲用。solid：('c',x,y,r) 圓、('l',x1,y1,x2,y2,r) 長條、('b',x,y,w,d) 方塊，最後可加遮擋高度"""
    i = len(KIT['order']); X = i*30.0; KIT['order'].append(name); f0 = len(m.f); l = []; fn(frame((X, 0, 0)), l); LIGHTS.extend(l); KIT['solid'][name] = [list(q) for q in solid]; KIT['halo'][name] = [[round(p.x-X, 2), round(p.y, 2), round(p.z, 2)] for p, w in l if w < 100]; KIT['fire'][name] = [[round(p.x-X, 2), round(p.y, 2), round(p.z, 2)] for p, w in l if w >= 100]; KIT['tris'][name] = sum(len(f)-2 for f in m.f[f0:])
def finish(m, name, res=2048, samples=24, near=.35, far=2.5):
    print('EXPORT- 三角', KIT['tris']); o = m.done(sharp=42); bake(o, name, res, samples, near=near, far=far, lights=LIGHTS); out([o], name); json.dump({k: v for k, v in KIT.items() if k != 'tris'}, open(os.path.join(DEMO, 'data', name+'.json'), 'w'), separators=(',', ':'))
def at(T, x=0, y=0, z=0, rz=0, rx=0, ry=0): return T @ frame((x, y, z), rz, rx, ry)
def iron(m, pts, r=.022, seg=5, col=IRON2): m.tube(pts, r, col, seg, 'metal')
TINY = .095      # 比這細的零件不倒角：遠看分不出來，省三分之二的面
def bar(m, T, a, b, w, h, col, ch=.015, **k): m.beam(T @ V(a), T @ V(b), w, h, col, 0 if min(w, h) < TINY else ch, up=T.to_3x3() @ V((0, 0, 1)) if abs((V(b)-V(a)).normalized().z) < .9 else T.to_3x3() @ V((0, -1, 0)), **k)
def box(m, T, p, d, col, ch=.02, rz=0, rx=0, ry=0, **k): m.block(T @ frame(p, rz, rx, ry), d, col, 0 if min(d) < TINY else ch, **k)
def lathe(m, T, prof, col, seg=10, k='main', smooth=False, cap=(1, 1), rot=0, **q): m.loft([[T @ V((r*math.cos(a), r*math.sin(a), z)) for a in (i*2*PI/seg+rot for i in range(seg))] for z, r in prof], col, k, cap, smooth, **q)
def rivets(m, T, pts, s=.035, col=GOLD): [m.block(T @ frame(p), (s, s, s), col, 0) for p in pts]
def snowcap(m, T, x, y, z, rx, ry, h=.1, n=None):
    """積雪：邊緣貼合、中間隆起，圓滑沒有稜"""
    big = rx > .5; n = n or (14 if big else 9); f = [1+.16*math.sin(i*2*PI/n*2+x*7)+.10*math.sin(i*2*PI/n*3+y*5) for i in range(n)]; prof = ((-.30, 1.02), (.10, .95), (.45, .78), (.78, .50), (.96, .22)) if big else ((-.25, 1.0), (.35, .90), (.85, .50))
    m.loft([[T @ V((x+math.cos(a)*rx*q*f[i], y+math.sin(a)*ry*q*f[i], z+h*t)) for i, a in enumerate(i*2*PI/n for i in range(n))] for t, q in prof], lambda i, j: tint((SNOW2, SNOW)[min(i, 1)], .015), cap=(0, 1), smooth=True)
def chain(m, a, b, s=.05):
    a, b = V(a), V(b); n = max(2, round((b-a).length/(s*1.25))); d = (b-a)/n
    for i in range(n): c = a+d*(i+.5); m.block(M.Translation(c) @ frame((0, 0, 0), PI/2*(i % 2)), (s*.9, s*.28, s*1.6), IRON2, 0, k='metal')
def curl(T, c, r0, r1, turns, a0, n=14, sx=1): return [T @ V((c[0]+sx*(r0+(r1-r0)*i/n)*math.cos(a0+turns*2*PI*i/n), c[1], c[2]+(r0+(r1-r0)*i/n)*math.sin(a0+turns*2*PI*i/n))) for i in range(n+1)]
def lampion(m, T, s=1.0, snow=True):
    """六角燈籠：金框、窗格、兩層翹簷頂、底墜。T 在燈心"""
    S = lambda prof, col, k='main', seg=6, **q: lathe(m, T, [(z*s, r*s) for z, r in prof], col, seg, k, rot=PI/6, **q)
    S(((-.27, .165), (0, .205), (.27, .165)), 'FFB648', 'glow'); c6 = [(math.cos(i*PI/3+PI/6), math.sin(i*PI/3+PI/6)) for i in range(6)]
    for x, y in c6:
        bar(m, T, (x*.18*s, y*.18*s, -.29*s), (x*.222*s, y*.222*s, 0), .034*s, .034*s, GOLD2, .008*s); bar(m, T, (x*.222*s, y*.222*s, 0), (x*.18*s, y*.18*s, .29*s), .034*s, .034*s, GOLD2, .008*s)
    for i in range(6):
        a, b = c6[i], c6[(i+1) % 6]; mid = ((a[0]+b[0])/2, (a[1]+b[1])/2); bar(m, T, (a[0]*.222*s, a[1]*.222*s, 0), (b[0]*.222*s, b[1]*.222*s, 0), .022*s, .026*s, GOLD2, .005*s); bar(m, T, (mid[0]*.175*s, mid[1]*.175*s, -.27*s), (mid[0]*.213*s, mid[1]*.213*s, 0), .014*s, .014*s, IRON2, 0, k='metal'); bar(m, T, (mid[0]*.213*s, mid[1]*.213*s, 0), (mid[0]*.175*s, mid[1]*.175*s, .27*s), .014*s, .014*s, IRON2, 0, k='metal')
    S(((-.30, .215), (-.33, .235), (-.38, .215), (-.42, .12), (-.47, .15), (-.52, .05), (-.64, .012)), GOLD2, cap=(1, 1), edge=lambda i, j: .5 if i in (0, 3) else 0)
    S(((.27, .24), (.30, .345), (.34, .33), (.42, .20), (.50, .145)), BLUE, 'metal', edge=lambda i, j: .8 if i == 0 else 0); S(((.49, .16), (.52, .19), (.56, .175), (.64, .09), (.70, .065)), BLUE, 'metal', edge=lambda i, j: .8 if i == 0 else 0); S(((.69, .075), (.73, .10), (.77, .06), (.83, .03)), GOLD, seg=6)
    for x, y in c6: bar(m, T, (x*.35*s, y*.35*s, .30*s), (x*.40*s, y*.40*s, .375*s), .03*s, .03*s, GOLD, .008*s); bar(m, T, (x*.335*s, y*.335*s, .32*s), (x*.15*s, y*.15*s, .50*s), .022*s, .022*s, GOLD2, .004*s)
    if snow: S(((.335, .30), (.40, .235), (.455, .165)), SNOW, seg=6, cap=(0, 0), smooth=True)
def lamp(m, T, lights, flag=True):
    """路燈：八角石座、包鐵木柱、彎臂、捲花鐵托、鐵鍊吊燈、小三角旗"""
    lathe(m, T, ((-.3, .62), (.10, .62), (.16, .56)), ROCK[2], 8, rot=PI/8, edge=lambda i, j: .8 if i == 1 else 0)
    for i in range(8): a = i*PI/4; box(m, T, (.60*math.cos(a), .60*math.sin(a), .07), (.24, .45, .26), ROCK[i % 5], .05, rz=a, jit=.015, skip='z')
    lathe(m, T, ((.14, .44), (.42, .40), (.50, .45), (.58, .45), (.64, .34)), 'B5AEA0', 8, rot=PI/8, edge=lambda i, j: .8 if i in (1, 3) else 0); [box(m, T, (.41*math.cos(a), .41*math.sin(a), .29), (.03, .16, .16), GOLD2, .01, rz=a, ry=.12) for a in (i*PI/2 for i in range(4))]
    lathe(m, T, ((.60, .205), (1.2, .175), (1.28, .195), (1.40, .195), (1.48, .165), (3.05, .135)), lambda i, j: tint(WOOD[(j+i) % 2], .07), 8, 'wood', rot=PI/8, edge=lambda i, j: .35 if j % 2 else 0)
    for z, r in ((.72, .225), (1.34, .215), (2.35, .175), (2.95, .165)): lathe(m, T, ((z-.05, r-.02), (z-.045, r), (z+.045, r), (z+.05, r-.02)), GOLD2 if z in (.72, 2.95) else IRON2, 8, 'metal', rot=PI/8, cap=(0, 0)); rivets(m, T, [(math.cos(a)*r, math.sin(a)*r, z) for a in (i*PI/4 for i in range(8))], .032, GOLD if z not in (.72, 2.95) else IRON2)
    lathe(m, T, ((3.02, .17), (3.08, .235), (3.20, .235), (3.25, .17), (3.32, .20), (3.40, .12), (3.46, .15), (3.52, .07), (3.76, .012)), GOLD, 8, rot=PI/8, edge=lambda i, j: .6 if i in (1, 3) else 0)
    P_ = [(-.42, 0, 2.70), (-.12, 0, 2.76), (.35, 0, 2.84), (.80, 0, 2.98), (1.10, 0, 3.16), (1.26, 0, 3.36), (1.22, 0, 3.52), (1.10, 0, 3.55)]; w = [.15, .17, .16, .14, .12, .10, .08, .05]
    for i in range(7): m.beam(T @ V(P_[i]), T @ (V(P_[i+1])+(V(P_[i+1])-V(P_[i]))*.12), w[i]*.85, w[i]*1.1, WOOD[1], .025, up=T.to_3x3() @ V((0, -1, 0)))
    box(m, T, (-.45, 0, 2.70), (.10, .17, .22), GOLD, .03); box(m, T, (.98, 0, 3.09), (.12, .15, .20), IRON2, .02, ry=-.5, k='metal'); iron(m, [T @ V((.14, 0, 1.95+.02))]+curl(T, (.42, 0, 2.28), .30, .30, .22, -PI*.62, 6)+curl(T, (.55, 0, 2.52), .22, .05, 1.15, -.35, 14), .024); iron(m, curl(T, (.36, 0, 2.58), .13, .03, 1.2, PI*1.1, 12), .017); iron(m, curl(T, (-.24, 0, 2.52), .13, .03, 1.2, .4, 12, -1), .017)
    lx = 1.02; chain(m, T @ V((lx, 0, 3.02)), T @ V((lx, 0, 2.86)), .055); lampion(m, at(T, lx, 0, 2.02), 1.12); lights.append((T @ V((lx, 0, 2.02)), 95)); snowcap(m, T, .45, 0, 2.95, .42, .09, .07, 7); snowcap(m, T, 0, .28, .13, .62, .34, .14); snowcap(m, T, -.3, -.42, .02, .55, .3, .16)
    if flag:      # 另一側的小旗
        R = [[T @ V((-.46-.02*q, x*(1-.0*q)*.24*(1-q/6*.55)+.02*math.sin(q*2), 2.58-.16*q)) for x in (-1, 0, 1)] for q in range(6)]; cl = lambda i, j: tint(GOLD if i in (0,) else BLUE2 if i % 2 else BLUE, .04); m.loft(R, cl, cap=(0, 0), close=False); m.loft(R, cl, cap=(0, 0), close=False, flip=True)
def barrel(m, T, r=.42, H=1.0, lid=True, col=None):
    n = 14; f = lambda t: r*(.80+.27*math.sin(PI*min(1, max(0, t)))); m.loft([[T @ V((math.cos((j+d)*2*PI/n)*f(t)*(1 if e else .978), math.sin((j+d)*2*PI/n)*f(t)*(1 if e else .978), t*H)) for j in range(n) for d, e in ((.06, 1), (.94, 1))] for t in (0, .2, .5, .8, 1)], lambda i, j: tint((col or WOOD[(j//2*7) % 3]) if j % 2 == 0 else '2E1F14', .07), 'wood', cap=(0, 0), smooth=False)
    for t in (.07, .27, .73, .93): R = f(t)+.014; lathe(m, T, ((t*H-.038, R-.004), (t*H-.03, R+.006), (t*H+.03, R+.006), (t*H+.038, R-.004)), IRON2, 14, 'metal', cap=(0, 0), edge=lambda i, j: .4 if i != 1 else 0); rivets(m, T, [((R+.008)*math.cos(1.1+t*4), (R+.008)*math.sin(1.1+t*4), t*H)], .035, STEEL)
    if lid:
        for i in range(4): x = -r*.6+r*.4*i; w = math.sqrt(max(.01, (r*.76)**2-x*x)); box(m, T, (x, 0, H*.955), (r*.385, w*2, .04), WOOD[i % 3], .008)
def crate(m, T, s=.95, open_=False, fill=None):
    """木條箱：每面四片板、角柱、斜撐、鐵角"""
    q = s*.5; box(m, T, (0, 0, s*.5), (s*.90, s*.90, s*.92), '3A2A1C', 0, k='wood', skip='Z' if open_ else '')
    for a in range(4):
        F = T @ frame((0, 0, 0), a*PI/2); [box(m, F, (0, -q+.015, s*(.16+.226*i)), (s*.94, .05, s*.215), ('9A6D42', '8C6038', 'A77A4B')[(i+a) % 3], .010, k='wood', jit=.004) for i in range(4)]
        [box(m, F, (0, -q-.015, z), (s*1.0, .05, s*.12), WOOD[0], .014) for z in (s*.07, s*.93)]; bar(m, F, (-s*.38, -q-.012, s*.15), (s*.38, -q-.012, s*.85), .045, s*.11, WOOD[1], .012); box(m, F, (-q+.01, -q+.01, s*.5), (s*.12, s*.12, s*1.0), WOOD[0], .018); [box(m, F, (-q+.05, -q-.03, z), (s*.15, .03, s*.12), IRON2, .008, k='metal') for z in (s*.07, s*.93)]; rivets(m, F, [(-q+.06, -q-.05, s*.07), (-q+.06, -q-.05, s*.93), (q-.10, -q-.045, s*.07), (q-.10, -q-.045, s*.93)], .03, STEEL)
    if not open_: [box(m, T, (-s*.36+s*.24*i, 0, s*.985), (s*.225, s*.95, .05), ('9A6D42', '8C6038', 'A77A4B')[i % 3], .010, k='wood') for i in range(4)]; [box(m, T, (0, y, s*1.02), (s*.98, s*.12, .04), WOOD[0], .010) for y in (-s*.3, s*.3)]
    elif fill: heap(m, at(T, 0, 0, s*.80), s*.40, fill)
def ball(m, c, r, col, seg=7, k='main'): m.loft([ring(V(c)+V((0, 0, z*r)), q*r, q*r, seg) for z, q in ((-.92, .38), (-.4, .92), (.35, .94), (.92, .38))], col, k)
def heap(m, T, r, kind_, n=16):
    """一堆東西：蘋果、煤、礦石、藍晶、馬鈴薯、魚"""
    c = {'apple': (RED, 'B8542E', 'C9A03C'), 'coal': ('26282E', '33363E', '1D1F24'), 'ore': ('8A8C90', 'A07A4A', '7E7B79'), 'crystal': ('6FD8FF', '8FE3FF'), 'potato': ('B08D57', '9A7746', 'C2A36B'), 'cabbage': ('7FA34E', '5E9A52', '93B45E')}[kind_]
    for i in range(n):
        a = i*2.4; q = r*math.sqrt(i/n)*.92; z = (1-(q/r)**2)*r*.42; p = T @ V((q*math.cos(a), q*math.sin(a), z)); s = r*rnd(.20, .27)
        if kind_ in ('coal', 'ore'): m.block(M.Translation(p) @ frame((0, 0, 0), rnd(0, 3), rnd(0, 3)), (s*1.7, s*1.5, s*1.4), random.choice(c), s*.35, jit=s*.18)
        elif kind_ == 'crystal': m.loft([[p+V((math.cos(b)*s*w+dx*h, math.sin(b)*s*w, h)) for b in (j*PI/3 for j in range(6))] for h, w, dx in ((-s, .5, 0), (s*1.2, .55, rnd(-.4, .4)), (s*2.3, .05, .2))], random.choice(c), 'glow', smooth=False)
        else: ball(m, p, s, random.choice(c), 6)
def sack(m, T, s=.5, col=CANVAS, lean=0):
    lathe(m, T, ((0, s*.62), (s*.12, s*.80), (s*.55, s*.84), (s*1.0, s*.62), (s*1.22, s*.24), (s*1.30, s*.17), (s*1.38, s*.26), (s*1.52, s*.34)), lambda i, j: tint(col, .05, .9+.1*math.sin(j*2.1)), 10, smooth=True); lathe(m, T, ((s*1.27, s*.20), (s*1.31, s*.225), (s*1.35, s*.20)), ROPE, 8, cap=(0, 0)); m.block(T @ frame((s*.0, -s*.80, s*.55), 0, .1), (s*.5, .02, s*.4), BLUE2, .005)
def hay(m, T, w=1.15, d=.62, h=.55):
    box(m, T, (0, 0, h/2), (w, d, h), HAY, .06, jit=.035, skip='z'); [box(m, T, (x, 0, h/2), (.05, d+.04, h+.04), ROPE, .012) for x in (-w*.27, w*.27)]
    for i in range(26):
        a = rnd(0, 1); side = random.choice((-1, 1)); p = V((rnd(-w/2, w/2), side*d/2, rnd(.05, h))) if a < .55 else V((side*w/2, rnd(-d/2, d/2), rnd(.05, h))) if a < .75 else V((rnd(-w/2, w/2), rnd(-d/2, d/2), h)); o = V((p.x/w, p.y/d*1.6, (p.z-h*.4)/h)).normalized()*rnd(.06, .16)+V((rnd(-.06, .06), rnd(-.06, .06), rnd(-.05, .04))); s = V((rnd(-1, 1), rnd(-1, 1), rnd(-1, 1))).normalized()*.014; q = [T @ (p-s), T @ (p+s), T @ (p+o)]; c = tint(('D9B65C', 'B78F3C', 'E3C878')[i % 3], .1); m.poly(q, c); m.poly(q[::-1], c)
def log(m, a, b, r=.14, seg=9, col=None):
    a, b = V(a), V(b); d = (b-a).normalized(); m.tube([a, (a+b)/2+V((0, 0, r*rnd(-.1, .1))), b], [r, r*1.04, r*.95], col or ('5A4232', '66503C', '4E3A2C')[random.randrange(3)], seg, 'wood', cap=(0, 0), smooth=False)
    for p, s, q in ((a, -1, r), (b, 1, r*.95)): u = d.orthogonal().normalized(); w = d.cross(u); R = [p+d*.004*s+(u*math.cos(i*2*PI/seg)+w*math.sin(i*2*PI/seg))*q for i in range(seg)]; I_ = [p+d*.012*s+(u*math.cos(i*2*PI/seg)+w*math.sin(i*2*PI/seg))*q*.62 for i in range(seg)]; m.loft([R, I_], tint('A87C4C', .06), 'wood', cap=(0, 0), smooth=False, flip=s < 0); m.poly(I_ if s > 0 else I_[::-1], tint(LOGEND, .06), 'wood')
def woodpile(m, T, L=1.1, cols=6, rows=4, r=.13, snow=True):
    for q in range(rows):
        for i in range(cols-(q % 2)): x = (i-(cols-1-(q % 2))/2)*r*2.05; z = r+q*r*1.78; j = rnd(-.06, .06); log(m, T @ V((x, -L/2+j, z)), T @ V((x, L/2+j, z)), r*rnd(.88, 1.04), 8)
    for sx in (-1, 1): [box(m, T, (sx*(cols*r+.09), y, rows*r*.95), (.10, .10, rows*r*2.1), WOOD[0], .02) for y in (-L*.32, L*.32)]
    if snow: snowcap(m, T, 0, 0, rows*r*1.82+.06, cols*r*.88, L*.46, .13, 10)
def planks(m, T, L=2.4, n=5, rows=3):
    [box(m, T, (0, y, .06), (.12, 1.1, .12), WOOD[0], .02, rz=PI/2 if 0 else 0) for y in ()]; [box(m, T, (x, 0, .06), (.12, n*.24+.1, .12), WOOD[2], .02) for x in (-L*.35, L*.35)]
    for q in range(rows): [box(m, T, (rnd(-.05, .05), (i-(n-1)/2)*.235, .16+q*.095), (L*rnd(.94, 1.03), .215, .08), ('B98B58', 'A77A4B', 'C49A68')[(i+q) % 3], .014, k='wood') for i in range(n)]
def wheel(m, T, r=.55, w=.12, n=12, spokes=8):
    """車輪：輪面在本地 XZ，軸沿 Y"""
    R = [T @ V((r*math.cos(i*2*PI/n), 0, r*math.sin(i*2*PI/n))) for i in range(n)]; ax = T.to_3x3() @ V((0, 1, 0)); [m.beam(R[i], R[(i+1) % n]+(R[(i+1) % n]-R[i])*.05, w, .13, WOOD[i % 2], .02, up=ax.cross(R[(i+1) % n]-R[i])) for i in range(n)]
    O = [T @ V(((r+.075)*math.cos(i*2*PI/n), 0, (r+.075)*math.sin(i*2*PI/n))) for i in range(n)]; [m.beam(O[i], O[(i+1) % n], w+.02, .025, IRON2, 0, up=ax.cross(O[(i+1) % n]-O[i]), k='metal') for i in range(n)]; [m.beam(T @ V((.08*math.cos(a), 0, .08*math.sin(a))), T @ V(((r-.04)*math.cos(a), 0, (r-.04)*math.sin(a))), .05, .07, WOOD[1], .012, up=ax) for a in (i*2*PI/spokes for i in range(spokes))]
    H = T @ frame((0, 0, 0), 0, PI/2); lathe(m, H, ((-.13, .07), (-.12, .11), (.12, .11), (.13, .07)), WOOD[0], 8); [lathe(m, H, ((s*.13, .085), (s*.17, .075), (s*.20, .03)), GOLD2, 8) for s in (-1, 1)]
def cart(m, T, load='sacks'):
    """補給車：四輪、側板、車轅、滿載"""
    box(m, T, (0, 0, .74), (2.7, 1.25, .10), WOOD[2], .02); [box(m, T, (-1.15+.33*i, 0, .81), (.31, 1.28, .05), WOOD[i % 3], .012) for i in range(8)]
    for s in (-1, 1):
        for z in (.96, 1.18, 1.40): bar(m, T, (-1.35, s*.64, z), (1.35, s*.64, z), .055, .18, WOOD[1], .015, jit=.006)
        [box(m, T, (x, s*.70, 1.12), (.10, .09, .86), WOOD[0], .02) for x in (-1.25, -.42, .42, 1.25)]; [box(m, T, (x, s*.755, 1.12), (.13, .02, .10), IRON2, .006, k='metal') for x in (-1.25, -.42, .42, 1.25)]
        [wheel(m, at(T, x, s*.86, r+.07), r) for x, r in ((-.85, .56), (.9, .46))]; bar(m, T, (1.3, s*.36, .66), (3.0, s*.40, .50), .09, .11, WOOD[0], .025); lathe(m, at(T, 2.98, s*.40, .50, 0, 0, PI/2), ((-.08, .07), (.06, .07)), GOLD2, 8)
    for x in (-1.36, 1.36): [box(m, T, (x, 0, z), (.055, 1.24, .18), WOOD[1], .015) for z in (.96, 1.18)]
    [bar(m, T, (x, -.8, z), (x, .8, z), .10, .10, WOOD[0], .02) for x, z in ((-.85, .63), (.9, .53))]
    if load == 'sacks': [sack(m, at(T, x, y, z, i), s) for i, (x, y, z, s) in enumerate(((-.9, -.25, .85, .40), (-.85, .32, .85, .38), (-.25, -.3, .85, .42), (-.2, .3, .85, .40), (-.55, 0, 1.32, .36)))]; barrel(m, at(T, .55, .22, .84), .32, .78); crate(m, at(T, .95, -.28, .84, .2), .52)
    elif load == 'hay': [hay(m, at(T, x, y, z, r), 1.1, .56, .46) for x, y, z, r in ((-.65, -.28, .84, 0), (-.65, .30, .84, .04), (.55, -.28, .84, .03), (.55, .30, .84, 0), (-.1, 0, 1.30, .1))]
    else: heap(m, at(T, -.1, 0, .95), .95, load, 34)
    snowcap(m, T, .9, .2, 1.50, .3, .3, .09)
def awning(m, T, W, D, z0, z1, cols=(BLUE, CANVAS), n=8):
    """條紋遮棚：前低後高，前緣扇形垂邊"""
    S = lambda i, t: V((-W/2+W*i/n, D/2-D*t, z0+(z1-z0)*(1-t)-.10*math.sin(PI*t)))
    for i in range(n):
        c = tint(cols[i % len(cols)], .04); R = [[T @ S(i, t/4), T @ S(i+1, t/4)] for t in range(5)]; m.loft(R, c, cap=(0, 0), close=False); m.loft(R, tuple(q*.55 for q in c), cap=(0, 0), close=False, flip=True); a, b = S(i, 1), S(i+1, 1); q = [a, b, b-V((0, 0, .16)), (a+b)/2-V((0, 0, .30)), a-V((0, 0, .16))]; m.poly([T @ p for p in q][::-1], c); m.poly([T @ p for p in q], tuple(x*.6 for x in c)); [bar(m, T, tuple(q[j]+V((0, -.008, 0))), tuple(q[(j+1) % 5]+V((0, -.008, 0))), .02, .03, GOLD2, 0) for j in (2, 3)]
def stall(m, T, lights, goods='food', cols=(BLUE, CANVAS)):
    for x in (-1.45, 1.45):
        for y, h in ((-.95, 2.15), (.95, 2.85)): box(m, T, (x, y, h/2), (.14, .14, h), WOOD[0], .03, skip='z'); box(m, T, (x, y, h), (.19, .19, .10), GOLD2, .02); box(m, T, (x, y, .10), (.24, .24, .22), ROCK[1], .04, skip='z')
        bar(m, T, (x, -.95, 1.75), (x, .95, 2.4), .08, .08, WOOD[1], .02)
    awning(m, T, 3.3, 2.5, 2.18, 2.98, cols, 9); [bar(m, T, (-1.6, y, z), (1.6, y, z), .10, .12, WOOD[1], .02) for y, z in ((-.95, 2.12), (.95, 2.82))]; [box(m, T, (-1.3+.29*i, -.72, .46), (.27, .06, .84), WOOD[i % 3], .015, jit=.008) for i in range(10)]; box(m, T, (0, -.50, .92), (3.0, .85, .08), WOOD[1], .02); box(m, T, (0, -.74, .72), (2.95, .04, .06), GOLD2, .01); R = [[T @ V((x, -.76-.012*math.sin(x*9)*q, .90-.17*q)) for x in [i*.1-.5 for i in range(11)]] for q in range(4)]; m.loft(R, lambda i, j: tint(BLUE2 if i < 2 else GOLD, .03), cap=(0, 0), close=False)
    if goods == 'food': [(box(m, T, (x, -.52, 1.06), (.62, .62, .16), WOOD[i % 3], .02, rx=.22), heap(m, at(T, x, -.55, 1.10, 0, .22), .27, k, 14)) for i, (x, k) in enumerate(((-1.05, 'apple'), (-.32, 'cabbage'), (.42, 'potato')))]; [m.loft([[T @ V((.95+.13*math.cos(a)*q, -.55+.24*i+x_, 1.0+.075*math.sin(a)*q)) for a in (j*PI/4 for j in range(8))] for x_, q in ((-.10, .4), (-.05, 1), (.05, 1), (.10, .4))], 'B9803F') for i in range(3)]
    elif goods == 'arms':
        for i in range(3): bar(m, T, (-1.2+.28*i, -.78, .98), (-1.05+.28*i, -.22, 1.02), .09, .025, STEEL2, .010); bar(m, T, (-1.22+.28*i, -.86, .98), (-1.2+.28*i, -.78, .98), .22, .05, GOLD, .012)
        lathe(m, at(T, .15, -.55, 1.02), ((0, .22), (.12, .23), (.26, .17), (.33, .04)), STEEL, 10, smooth=True); box(m, T, (.15, -.78, 1.06), (.05, .05, .22), GOLD, .01); lathe(m, at(T, .95, -.52, 1.0, 0, -.35), ((0, .33), (.03, .34), (.08, .20), (.13, .06)), lambda i, j: tint(GOLD if i == 0 else BLUE2, .04), 12, 'metal')
    else: [lathe(m, at(T, -1.2+.27*i, -.52+(i % 2)*.16, .96), ((0, .08), (.13, .10), (.20, .04), (.30, .035), (.31, .05)), ('8FE3FF', '7FD36B', 'C79BFF', 'FFB648')[i % 4], 8, 'glow') for i in range(9)]
    for i in range(4): x = -1.1+.7*i; iron(m, [T @ V((x, .1, 2.42)), T @ V((x, .1, 2.18))], .010, 4); (lathe(m, at(T, x, .1, 1.94), ((0, .09), (.03, .13), (.18, .13), (.22, .10)), ('B9812B', IRON2)[i % 2], 9, 'metal') if i % 2 else m.loft([ring(T @ V((x, .1, z)), r, r, 7) for z, r in ((1.86, .02), (1.94, .07), (2.10, .055), (2.18, .015))], '9C5B3C'))
    lampion(m, at(T, 1.62, -1.02, 1.62), .62, False); iron(m, [T @ V((1.45, -.95, 2.05)), T @ V((1.62, -1.02, 2.12)), T @ V((1.62, -1.02, 2.0))], .012, 4); lights.append((T @ V((1.62, -1.1, 1.6)), 35)); crate(m, at(T, -1.1, .45, 0, .1), .6); barrel(m, at(T, .9, .55, 0), .30, .72); sack(m, at(T, .1, .5, 0), .36); snowcap(m, T, 0, .6, 2.86, 1.4, .5, .10, 10)
def tent(m, T, lights, cols=(BLUE, CANVAS)):
    """圓頂營帳：條紋布、金邊、門簾、地毯、拉繩與地樁"""
    n = 12; P_ = lambda i, z, r: V((r*math.cos((i+.5)*2*PI/n-PI/2), r*math.sin((i+.5)*2*PI/n-PI/2), z)); prof = ((0, 2.05), (1.55, 1.95), (1.62, 2.18), (2.3, 1.25), (3.0, .55), (3.55, .10))
    for i in range(n):
        c = tint(cols[i % 2], .04)
        for a in range(5):
            if a == 0 and i == n-1: continue
            (z0, r0), (z1, r1) = prof[a], prof[a+1]; q = [T @ P_(i, z0, r0), T @ P_(i+1, z0, r0), T @ P_(i+1, z1, r1), T @ P_(i, z1, r1)]; k = c if a != 1 else tint(GOLD, .02); m.poly(q, k if a != 1 else k, 'main'); m.poly(q[::-1], tuple(x*.5 for x in c))
        a, b = P_(i, 1.62, 2.18), P_(i+1, 1.62, 2.18); q = [a, b, b-V((0, 0, .18)), (a+b)/2-V((0, 0, .34)), a-V((0, 0, .18))]; m.poly([T @ p for p in q][::-1], tint(cols[(i+1) % 2], .04)); m.poly([T @ p for p in q], tint(cols[(i+1) % 2], .04, .5)); bar(m, T, tuple(a), tuple(b), .05, .07, GOLD, .012); bar(m, T, tuple(P_(i, 1.62, 2.18)), tuple(P_(i, 3.5, .14)), .035, .035, GOLD2, .006) if i % 2 else None
    for s in (-1, 1): a = P_(n-1 if s < 0 else n, 1.5, 1.96); R = [[T @ (V((a.x*(1+.35*q/5*(1 if 1 else 0)), a.y-.10*q/5-.03*math.sin(q*2+x*5), a.z-1.48*q/5))+V((-s*x*.35*(1-q/5*.8), 0, 0))) for x in (0, .5, 1)] for q in range(6)]; m.loft(R, tint(BLUE2, .03), cap=(0, 0), close=False); m.loft(R, tint(BLUE, .03), cap=(0, 0), close=False, flip=True)
    lathe(m, at(T, 0, 0, 3.5), ((0, .12), (.10, .16), (.2, .07), (.34, .10), (.5, .02)), GOLD, 8); bar(m, T, (0, 0, 3.9), (0, 0, 4.7), .05, .05, WOOD[0], .01); R = [[T @ V((.04+x*.9, .06*math.sin(x*5), 4.62-.25*x*.3-t*(.42-.38*x))) for x in (0, .33, .66, 1)] for t in (0, 1)]; m.loft(R, BLUE2, cap=(0, 0), close=False); m.loft(R, BLUE, cap=(0, 0), close=False, flip=True)
    for i in range(0, n, 2):
        if i == n-2 or i == 0: pass
        a = P_(i, 1.6, 2.16); d = V((a.x, a.y, 0)).normalized(); e = d*3.0; iron(m, [T @ a, T @ e], .012, 4, ROPE); box(m, T, (e.x, e.y, .10), (.07, .07, .34), WOOD[0], .015, rz=math.atan2(d.y, d.x), ry=-.35)
    box(m, T, (0, -.3, .03), (1.6, 2.6, .05), RED, .01); [box(m, T, (0, y, .06), (1.5, .08, .02), GOLD, 0) for y in (-1.45, .85)]; box(m, T, (0, 1.0, .35), (1.5, .75, .3), WOOD[1], .04); box(m, T, (0, 1.0, .55), (1.4, .7, .14), BLUE2, .05); snowcap(m, T, .6, .7, 2.15, .7, .5, .12); lights.append((T @ V((0, 0, 1.6)), 90))
def well(m, T, lights):
    for q in range(3):
        n = 12
        for i in range(n): a = (i+(q % 2)*.5)*2*PI/n; box(m, T, (1.0*math.cos(a), 1.0*math.sin(a), .16+q*.30), (.36, .50, .29), ROCK[(i+q) % 5], .05, rz=a, jit=.02)
    for i in range(10): a = (i+.25)*2*PI/10; box(m, T, (1.0*math.cos(a), 1.0*math.sin(a), 1.0), (.48, .63, .13), 'B5AEA0', .04, rz=a, jit=.01)
    lathe(m, T, ((.55, .82), (.56, .02)), '1C3A52', 12, cap=(0, 0)); [box(m, T, (s*1.0, 0, 1.6), (.18, .20, 2.4), WOOD[0], .04) for s in (-1, 1)]; [bar(m, T, (s*1.0, 0, 2.1), (s*.55, 0, 2.7), .10, .10, WOOD[1], .02) for s in (-1, 1)]; S = roof(m, T @ frame((0, 0, 0), PI/2), 1.15, 1.35, 2.62, 3.55, 4, .42, .10, snow=.25); log(m, T @ V((-.95, 0, 1.75)), T @ V((.95, 0, 1.75)), .11); iron(m, [T @ V((1.05, 0, 1.75)), T @ V((1.28, 0, 1.75)), T @ V((1.28, 0, 1.45)), T @ V((1.45, 0, 1.45))], .025, 6); [lathe(m, at(T, x, 0, 1.75, 0, 0, PI/2), ((-.03, .13), (.03, .13)), ROPE, 9) for x in (-.12, -.04, .04, .12)]; iron(m, [T @ V((0, -.12, 1.75)), T @ V((0, -.12, 1.42))], .018, 5, ROPE); lathe(m, at(T, 0, -.12, 1.08), ((0, .15), (.30, .20)), lambda i, j: tint(WOOD[j % 3], .06), 10, 'wood', cap=(1, 0)); [lathe(m, at(T, 0, -.12, 1.08), ((z-.02, r), (z+.02, r+.004)), IRON2, 10, 'metal', cap=(0, 0)) for z, r in ((.06, .165), (.24, .20))]; iron(m, [T @ V((-.19, -.12, 1.36)), T @ V((0, -.12, 1.48)), T @ V((.19, -.12, 1.36))], .012, 4); lampion(m, at(T, 0, .35, 2.25), .6, False); lights.append((T @ V((0, .35, 2.2)), 30)); snowcap(m, T, -.7, -.8, .02, .8, .5, .2)
def flames(m, T, r=.3, h=.9, n=6):
    for i in range(n): a = i*2*PI/n; c = V((r*.5*math.cos(a), r*.5*math.sin(a), 0)) if i else V(); H = h if i == 0 else h*rnd(.45, .75); m.loft([[T @ (c+V((q*r*math.cos(b), q*r*math.sin(b), H*t))) for b in (j*PI/3 for j in range(6))] for t, q in ((0, .42), (.22, .62), (.55, .40), (.85, .14), (1, .012))], 'FF8A2A' if i else 'FFC24A', 'flame')
def campfire(m, T, lights):
    [box(m, T, (.62*math.cos(a), .62*math.sin(a), .08), (.26, .30, .24), ROCK[i % 5], .06, rz=a, jit=.03) for i, a in enumerate(q*2*PI/11 for q in range(11))]; lathe(m, T, ((.0, .55), (.05, .5)), '2A2624', 10); [log(m, T @ V((.42*math.cos(a), .42*math.sin(a), .08)), T @ V((-.06*math.cos(a), -.06*math.sin(a), .42)), .065, 7, '3A2A22') for a in (i*2*PI/5 for i in range(5))]; flames(m, at(T, 0, 0, .10), .30, .80)
    [log(m, T @ V((.75*math.cos(a), .75*math.sin(a), 0)), T @ V((-.05*math.cos(a), -.05*math.sin(a), 1.75)), .04, 6) for a in (i*2*PI/3+.4 for i in range(3))]; chain(m, T @ V((0, 0, 1.62)), T @ V((0, 0, 1.25)), .05); lathe(m, at(T, 0, 0, .86), ((0, .13), (.05, .22), (.18, .26), (.30, .22), (.33, .25), (.36, .22)), IRON2, 12, 'metal', cap=(1, 0), smooth=True); lathe(m, at(T, 0, 0, .86), ((.29, .215), (.295, .01)), 'A8602C', 10, cap=(0, 0)); iron(m, [T @ V((-.25, 0, 1.16)), T @ V((0, 0, 1.30)), T @ V((.25, 0, 1.16))], .014, 4)
    for a, L in ((0.3, 1.5), (2.4, 1.4), (4.4, 1.6)): F = at(T, 1.65*math.cos(a), 1.65*math.sin(a), 0, a+PI/2); log(m, F @ V((-L/2, 0, .22)), F @ V((L/2, 0, .22)), .20, 9); snowcap(m, F, .2, .05, .40, .42, .14, .07)
    lights.append((T @ V((0, 0, .8)), 170))
def flagpole(m, T, H=5.6, w=1.25, h=2.7):
    lathe(m, T, ((-.2, .55), (.22, .52), (.30, .40), (.50, .36), (.56, .26)), ROCK[1], 8, rot=PI/8, edge=lambda i, j: .8 if i in (1, 3) else 0); lathe(m, T, ((.5, .13), (H*.5, .115), (H, .085)), lambda i, j: tint(WOOD[j % 2], .06), 8, 'wood'); [lathe(m, T, ((z-.05, .15), (z+.05, .15)), GOLD2, 8) for z in (.75, H*.5, H-.12)]; lathe(m, at(T, 0, 0, H), ((0, .13), (.12, .17), (.22, .07), (.34, .12), (.46, .05), (.85, .01)), GOLD, 8)
    for s in (-1, 1): iron(m, [T @ V((s*.06, 0, H+.05)), T @ V((s*.28, 0, H+.18)), T @ V((s*.42, 0, H+.45)), T @ V((s*.38, 0, H+.72))], [.045, .038, .028, .008], 5, GOLD); iron(m, [T @ V((s*.36, 0, H+.30)), T @ V((s*.58, 0, H+.42)), T @ V((s*.62, 0, H+.62))], [.03, .022, .006], 5, GOLD); chain(m, T @ V((s*w*.5, -.16, H-.28)), T @ V((0, -.1, H-.02)), .045)
    banner(m, at(T, 0, -.12, H-.35), w, h); [lathe(m, at(T, s*w*.5, -.18, H-.35-h-.05-(0)), ((0, .012), (-.05, .045), (-.16, .035), (-.24, .05)), GOLD, 6) for s in (-1, 1)]; snowcap(m, T, .1, .1, .30, .45, .4, .14)
def rack(m, T, L=2.4):
    for x in (-L/2, L/2): box(m, T, (x, 0, .85), (.20, .22, 1.7), WOOD[0], .04); box(m, T, (x, 0, .09), (.28, 1.0, .18), WOOD[1], .04); [bar(m, T, (x, s*.42, .18), (x, s*.08, .75), .09, .09, WOOD[1], .02) for s in (-1, 1)]; box(m, T, (x, 0, 1.74), (.28, .30, .14), GOLD2, .03)
    [bar(m, T, (-L/2, 0, z), (L/2, 0, z), .12, .15, WOOD[1], .03) for z in (.42, 1.32)]; rivets(m, T, [(x, -.09, 1.32) for x in (-L*.3, 0, L*.3)], .05)
    for i in range(5):
        x = -L/2+.35+i*(L-.7)/4; a, b = V((x, -.34, .06)), V((x+.03, -.10, 1.75))
        if i % 3 == 0: m.beam(T @ a, T @ (b+V((0, .05, .55))), .05, .05, WOOD[1], .012); m.loft([[T @ (b+V((dx, .05+dy, .50+h))) for dx, dy in ((-w, 0), (0, -.02), (w, 0), (0, .02))] for h, w in ((0, .03), (.10, .085), (.42, .004))], STEEL2, smooth=False); lathe(m, at(T, b.x, b.y+.05, b.z+.42), ((0, .04), (.05, .055), (.10, .035)), GOLD, 6)
        elif i % 3 == 1: d = (b-a).normalized(); m.beam(T @ (a+d*.05), T @ (a+d*1.15), .15, .035, STEEL2, .016, up=T.to_3x3() @ V((0, 1, 0))); m.beam(T @ (a+d*.05), T @ (a+d*1.12), .035, .042, STEEL3, .006, up=T.to_3x3() @ V((0, 1, 0))); box(m, T, tuple(a+d*1.18), (.36, .08, .08), GOLD, .02); m.beam(T @ (a+d*1.2), T @ (a+d*1.45), .055, .055, '5B3A22', .012); box(m, T, tuple(a+d*1.49), (.10, .10, .10), GOLD, .03)
        else:
            m.beam(T @ a, T @ b, .055, .055, WOOD[1], .012)
            for s in (-1, 1): q = [b+V((s*x_, -.02, z_-.10)) for x_, z_ in ((.03, .12), (.14, .16), (.34, .30), (.40, 0), (.34, -.24), (.14, -.06), (.03, -.04))]; q = q if s > 0 else q[::-1]; m.poly([T @ p for p in q], STEEL); m.poly([T @ (p+V((0, .03, 0))) for p in q[::-1]], STEEL3)
            box(m, T, tuple(b+V((0, -.01, -.06))), (.10, .10, .26), GOLD, .02)
    F = at(T, 0, .30, .55, PI, .18); lathe(m, F @ frame((0, 0, 0), 0, PI/2), ((-.02, .44), (.03, .45), (.06, .38), (.11, .16), (.17, .07)), lambda i, j: tint(GOLD if i in (0,) else (BLUE2 if j % 4 < 2 else STEEL), .04), 16, 'metal'); snowcap(m, T, .3, 0, 1.40, .5, .10, .06)
def dummy(m, T):
    box(m, T, (0, 0, .08), (1.1, .22, .16), WOOD[0], .04); box(m, T, (0, 0, .09), (.22, 1.1, .16), WOOD[0], .04); box(m, T, (0, 0, 1.0), (.16, .16, 1.9), WOOD[1], .03); [bar(m, T, (sx*.42, sy*.0, .16), (0, 0, .62), .07, .07, WOOD[2], .015) for sx in (-1, 1) for sy in (0,)]; bar(m, T, (-.78, 0, 1.48), (.78, 0, 1.48), .11, .11, WOOD[1], .025); [lathe(m, at(T, s*.76, 0, 1.48, 0, 0, PI/2), ((-.13, .11), (0, .13), (.13, .11)), HAY, 8) for s in (-1, 1)]
    lathe(m, at(T, 0, 0, .72), ((0, .20), (.10, .29), (.42, .34), (.78, .30), (.95, .14)), lambda i, j: tint('C2A36B', .05, .9+.1*math.sin(j*2)), 11, smooth=True); [lathe(m, at(T, 0, 0, .72), ((z-.03, r), (z+.03, r)), ROPE, 11, cap=(0, 0)) for z, r in ((.14, .315), (.44, .350), (.72, .322))]; ball(m, T @ V((0, 0, 1.86)), .20, 'C2A36B', 9); lathe(m, at(T, 0, 0, 1.90), ((0, .235), (.10, .24), (.22, .16), (.28, .03)), STEEL3, 10, smooth=True); box(m, T, (0, -.24, 1.90), (.05, .04, .22), GOLD2, .01); lathe(m, at(T, 0, -.335, 1.18, 0, PI/2), ((0, .20), (.012, .20), (.014, .12), (.016, .118), (.018, .05)), lambda i, j: tint((RED, RED, CANVAS, RED)[min(i, 3)], .03), 12)
    for i in range(14): a = rnd(0, 6.28); z = random.choice((.74, 1.62)); p = V((.18*math.cos(a), .18*math.sin(a), z)); q = [T @ p, T @ (p+V((.02, 0, .01))), T @ (p+V((.12*math.cos(a), .12*math.sin(a), rnd(-.1, .06))))]; m.poly(q, 'D9B65C'); m.poly(q[::-1], 'B78F3C')
def target(m, T):
    [bar(m, T, a, b, .08, .08, WOOD[0], .02) for a, b in (((-.5, -.1, 0), (-.08, .05, 1.7)), ((.5, -.1, 0), (.08, .05, 1.7)), ((0, .75, 0), (0, .08, 1.6)))]; F = at(T, 0, -.12, 1.05, 0, PI/2-.12); lathe(m, F, ((-.16, .60), (-.12, .64), (.0, .64), (.02, .60)), HAY, 16); lathe(m, F, ((.021, .58), (.025, .44), (.027, .30), (.029, .15), (.031, .01)), lambda i, j: tint((CANVAS, BLUE2, CANVAS, RED)[i], .03), 16, cap=(0, 0)); [iron(m, [F @ V((x, y, .02)), F @ V((x+.03, y+.05, .55))], .010, 4, WOOD[1]) for x, y in ((.1, .05), (-.18, .12), (.02, -.22))]
def notice(m, T, lights):
    for x in (-.95, .95): box(m, T, (x, 0, 1.1), (.16, .18, 2.3), WOOD[0], .03, skip='z'); box(m, T, (x, 0, .12), (.32, .34, .30), ROCK[2], .05, skip='z')
    [box(m, T, (0, 0, .86+.24*i), (1.8, .07, .225), WOOD[(i+1) % 3], .012, jit=.006) for i in range(5)]; [box(m, T, (0, -.03, z), (1.95, .12, .11), WOOD[0], .02) for z in (.70, 2.02)]; roof(m, at(T, 0, 0, 0, PI/2), .55, 1.25, 2.18, 2.62, 3, .40, .05, snow=.2)
    for i, (x, z, w, h, r) in enumerate(((-.62, 1.60, .34, .44, .06), (-.22, 1.52, .30, .40, -.05), (.20, 1.66, .38, .30, .03), (.62, 1.48, .32, .46, -.07), (-.55, 1.06, .36, .30, -.04), (-.08, 1.02, .28, .34, .08), (.40, 1.10, .34, .26, -.02))): F = at(T, x, -.045-.004*i, z, 0, 0, r); q = [F @ V((a*w/2, -.012*(b < 0)*rnd(.5, 2), b*h/2)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; m.poly(q, tint(PAPER, .06)); [box(m, F, (0, -.012, h*.25-.055*k), (w*rnd(.5, .75), .004, .014), '6B5540', 0) for k in range(3)]; box(m, F, (0, -.02, h*.42), (.035, .03, .035), RED if i % 2 else GOLD, .008)
    lampion(m, at(T, 1.22, -.1, 1.55), .55, False); iron(m, [T @ V((.95, -.08, 2.0)), T @ V((1.22, -.1, 2.08)), T @ V((1.22, -.1, 1.96))], .012, 4); lights.append((T @ V((1.22, -.2, 1.5)), 30)); snowcap(m, T, 0, 0, 0, 1.2, .5, .16)
def signpost(m, T):
    lathe(m, T, ((-.2, .32), (.14, .30), (.24, .18)), ROCK[3], 7); lathe(m, T, ((.1, .10), (2.7, .08)), lambda i, j: tint(WOOD[j % 2], .06), 7, 'wood'); lathe(m, at(T, 0, 0, 2.68), ((0, .10), (.08, .13), (.16, .05), (.32, .01)), GOLD, 7)
    for z, a, L, c in ((2.35, .3, 1.15, WOOD[1]), (1.98, 2.7, 1.0, 'A77A4B'), (1.62, -.9, .95, WOOD[1])): F = at(T, 0, 0, z, a, 0, .03); q = [(-.18, -.13), (L-.22, -.13), (L, 0), (L-.22, .13), (-.18, .13), (-.10, 0)]; [m.poly([F @ V((x, s*.045-(.09 if 0 else 0), y)) for x, y in (q if s < 0 else q[::-1])], c, 'wood') for s in (-1, 1)]; [m.beam(F @ V((q[i][0], 0, q[i][1])), F @ V((q[(i+1) % 6][0], 0, q[(i+1) % 6][1])), .11, .03, WOOD[0], .006, up=F.to_3x3() @ V((0, 0, 1)) if i in (0, 3) else F.to_3x3() @ V((1, 0, 0))) for i in range(6)]; [box(m, F, (.20+.13*k, -.05, rnd(-.01, .01)), (.05, .012, .11), PAPER, 0) for k in range(int((L-.5)/.13))]; box(m, F, (0, -.06, 0), (.07, .04, .07), IRON2, .01, k='metal')
    snowcap(m, T, .1, 0, .12, .42, .4, .14)
def table(m, T):
    [box(m, T, (0, -.33+.22*i, .78), (1.9, .21, .07), WOOD[i % 3], .014, jit=.005) for i in range(4)]; [bar(m, T, (x-.0, -s*.36, 0), (x, s*.30, .75), .09, .09, WOOD[0], .02) for x in (-.7, .7) for s in (-1, 1)]; bar(m, T, (-.7, 0, .36), (.7, 0, .36), .08, .08, WOOD[1], .02)
    for s in (-1, 1): box(m, T, (0, s*.78, .44), (1.9, .28, .06), WOOD[1], .015); [box(m, T, (x, s*.78, .21), (.08, .24, .42), WOOD[0], .015) for x in (-.7, .7)]
    [(lathe(m, at(T, x, y, .815), ((0, .055), (.13, .06)), WOOD[2], 8), lathe(m, at(T, x, y, .815), ((.125, .062), (.155, .055), (.17, .03)), 'F4EAD2', 7), iron(m, [at(T, x, y, .815) @ V(p) for p in ((.055, 0, .03), (.10, 0, .05), (.10, 0, .09), (.055, 0, .11))], .010, 4)) for x, y in ((-.6, -.2), (.15, .22), (.62, -.12))]; lathe(m, at(T, -.12, -.08, .815), ((0, .16), (.02, .19), (.03, .17)), 'B9B2A2', 10); m.loft([ring(T @ V((-.12, -.08, .84+z)), r, r*.75, 8) for z, r in ((0, .11), (.05, .13), (.10, .07))], 'B9803F'); lathe(m, at(T, .42, .05, .815), ((0, .05), (.12, .055), (.18, .02), (.24, .02)), '3F6B4A', 7)
def trough(m, T, fill='2C5E78'):
    [box(m, T, (0, s*.30, .36), (1.7, .08, .42), WOOD[1], .02) for s in (-1, 1)]; [box(m, T, (s*.84, 0, .34), (.09, .66, .52), WOOD[0], .02) for s in (-1, 1)]; box(m, T, (0, 0, .20), (1.6, .55, .08), WOOD[2], .01); m.poly([T @ V((x, y, .47)) for x, y in ((-.8, -.26), (.8, -.26), (.8, .26), (-.8, .26))], fill); [box(m, T, (x, 0, .36), (.07, .74, .46), IRON2, .01, k='metal') for x in (-.45, .45)]; [box(m, T, (x, 0, .06), (.14, .7, .14), WOOD[0], .02) for x in (-.6, .6)]
def anvil(m, T):
    log(m, T @ V((0, 0, 0)), T @ V((0, 0, .55)), .30, 10); [lathe(m, T, ((z-.03, .315), (z+.03, .315)), IRON2, 10, 'metal', cap=(0, 0)) for z in (.12, .44)]; box(m, T, (0, 0, .62), (.42, .30, .12), STEEL3, .03); box(m, T, (0, 0, .73), (.24, .17, .14), STEEL3, .02); box(m, T, (.02, 0, .87), (.62, .22, .16), STEEL, .025); m.loft([[T @ V((-.28-x, r*math.cos(a), .88+.6*r*math.sin(a))) for a in (i*PI/4 for i in range(8))] for x, r in ((0, .11), (.16, .075), (.32, .012))], STEEL, smooth=False); bar(m, T, (.05, -.06, .98), (.42, .12, 1.0), .045, .045, WOOD[1], .01); box(m, T, (.06, -.05, 1.0), (.11, .22, .11), STEEL3, .02, rz=.45)
def orecart(m, T, fill='ore'):
    [bar(m, T, (-1.6, s*.38, .05), (1.6, s*.38, .05), .06, .09, STEEL3, .015) for s in (-1, 1)]; [box(m, T, (-1.4+.56*i, 0, .0), (.17, 1.15, .09), WOOD[i % 3], .02) for i in range(6)]; F = lambda z, k: [T @ V((a*(.62+.16*k), b*(.36+.12*k), z)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; m.loft([F(.34, 0), F(1.0, 1)], lambda i, j: tint(WOOD[j % 3], .05), 'wood', cap=(1, 0), smooth=False)
    for z, k in ((.40, .1), (.97, .97)): q = F(z, k); [m.beam(q[i], q[(i+1) % 4], .07, .11, IRON2, .015, k='metal') for i in range(4)]
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): m.beam(T @ V((a*.63, b*.37, .34)), T @ V((a*.79, b*.49, 1.02)), .09, .09, IRON2, .015, k='metal'); lathe(m, at(T, a*.42, b*.40, .20, 0, PI/2), ((-.05, .17), (.05, .17)), IRON2, 10, 'metal', edge=lambda i, j: .6)
    heap(m, at(T, 0, 0, .95), .60, fill, 24)
def bench(m, T):
    [box(m, T, (0, -.12+.17*i, .46), (1.6, .155, .06), WOOD[i % 3], .014) for i in range(3)]; [box(m, T, (0, .28, .72+.17*i), (1.6, .05, .14), WOOD[(i+1) % 3], .014) for i in range(2)]
    for s in (-1, 1): box(m, T, (s*.66, .05, .22), (.12, .50, .44), ROCK[2], .04, skip='z'); box(m, T, (s*.66, .29, .68), (.09, .08, .62), IRON2, .015, k='metal'); iron(m, curl(T, (s*.66, -.0, .60), .12, .03, 1.0, .5, 10), .014)
def ladder(m, a, b, w=.5):
    a, b = V(a), V(b); s = (b-a).cross(V((0, 0, 1))).normalized()*w/2; [m.beam(a+s*k, b+s*k, .07, .07, WOOD[1], .015) for k in (-1, 1)]; n = int((b-a).length/.34); [m.beam(a.lerp(b, (i+.5)/n)-s, a.lerp(b, (i+.5)/n)+s, .045, .045, WOOD[0], .01) for i in range(n)]
def cliff(m, T, W=16, H=9, D=5, seed=0):
    """岩壁：幾塊大斜面岩互相壓疊成一道稜，前低後高、上窄下寬，岩階上壓雪。X 沿等高線、-Y 朝山下"""
    random.seed(900+seed); BD = H*.75; C_ = ('646B7C', '757A85', '828388', '586074', '8C8983')
    for r, (hk, n) in enumerate(((.46, round(W/3.4)), (1.0, round(W/4.2)))):
        for i in range(n):
            u = (i+.5+rnd(-.22, .22))/n*2-1; x = u*W*.46; h = H*hk*(1-.72*abs(u)**1.7)*rnd(.62, 1.12)+.8; w = W/n*rnd(.80, 1.12); k = random.choice((5, 6, 7)); b_ = [rnd(.78, 1.22) for _ in range(k)]; o = rnd(0, 6); ly = rnd(.18, .34)*h; tw = rnd(-.22, .22)*h; y0 = -D*.30+D*.42*r+rnd(-.5, .5); sl = [rnd(-.09, .09)*h for _ in range(k)]; tp = rnd(.22, .42)
            P = lambda t, s, j=0: [T @ V((x+tw*max(t, 0)**1.3+math.cos(q*2*PI/k+o)*w*s*b_[(q+j) % k], y0+ly*max(t, 0)+math.sin(q*2*PI/k+o)*w*.72*s*b_[(q+j) % k], h*t+(sl[q] if 0 < t else 0)*(1 if t < .9 else 1.5))) for q in range(k)]
            t1, t2 = rnd(.30, .44), rnd(.62, .76); s1, s2 = rnd(.80, .92), rnd(.54, .66); m.loft([P(-BD/h, 1.30), P(0, 1.10), P(t1, s1), P(t1+.05, s1-.13, 0), P(t2, s2), P(t2+.05, s2-.12), P(.97, tp), P(1.02, tp*.55)], lambda a, j: tint(C_[(j+i+r*2+(a > 3)) % 5], .08, .80+.05*a), smooth=False, cap=(0, 1), edge=lambda a, j: .7 if a in (2, 4, 6) else .22)
            for t, s in ((t1+.05, s1-.10), (t2+.05, s2-.08), (1.0, tp*.95)):
                c = V((x+tw*t**1.3, y0+ly*t-(.10*w if t < 1 else 0), h*t)); snowcap(m, T, c.x, c.y, c.z+.03*h, w*s*.80, w*s*.60, .04*h+.10, 9)
