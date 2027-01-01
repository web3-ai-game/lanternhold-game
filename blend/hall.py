"""要塞兵營（中型建築造型）：厚石牆基、粗木樑灰泥牆、藍瓦陡屋頂、圓塔、金包邊。原點在地塊中央，正面朝 -Y"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
random.seed(6); reset(); h = Mesh('hall'); lights = []; W, D = 8.0, 7.2; ZS, ZT = 2.3, 4.6
R = lambda a: frame((0, 0, 0), a); sides = [(frame((0, -D/2, 0)), W), (frame((0, D/2, 0), PI), W), (frame((-W/2, 0, 0), -PI/2), D), (frame((W/2, 0, 0), PI/2), D)]
def B(p, d, c, ch=.05, rz=0, **k): h.block(frame(p, rz), d, c, ch, **k)
for i, (T, w) in enumerate(sides):
    if i == 0: [wallstones(h, T @ frame((sg*(w/2+1.25)/2, 0, 0)), w/2-1.25, 0, ZS, 4, .55, .28) for sg in (-1, 1)]
    else: wallstones(h, T, w, 0, ZS, 4, .55, .28)
    for a, b in (((-w/2-.25, -1.7), (1.7, w/2+.25)) if i == 0 else ((-w/2-.25, w/2+.25),)): h.block(T @ frame(((a+b)/2, -.16, ZS+.10)), (b-a, .62, .24), 'B5AEA0', .06, .01)          # 腰線石
    n = 4 if w > 7.5 else 3; bw = w/n; H = ZT-ZS; h.block(T @ frame((0, .10, ZS+.2+H/2)), (w, .14, H), PLASTER, 0, 0, 'YzZxX', .02)
    for z, t in ((ZS+.38, .34), (ZT-.05, .40)): h.block(T @ frame((0, -.10, z)), (w+.3, .40, t), WOOD[0], .07, .015)
    for j in range(1, n): h.block(T @ frame((-w/2+j*bw, -.06, (ZS+ZT)/2+.15)), (.32, .34, H-.2), WOOD[1], .06, .012, 'zZ')
    for j in range(n):
        cx = -w/2+(j+.5)*bw
        if j in (0, n-1): s = 1 if j == 0 else -1; h.beam(T @ V((cx-s*bw*.36, -.05, ZS+.5)), T @ V((cx+s*bw*.30, -.05, ZT-.22)), .24, .24, WOOD[1], .05, up=T.to_3x3() @ V((0, -1, 0)))
    if i > 0:
        for sg in (-1, 1): c = V((sg*w*.23, -.30, 1.42)); q = [(-.34, -.5), (.34, -.5), (.34, .32), (0, .72), (-.34, .32)]; P_ = [T @ (c+V((a, .02, b))) for a, b in q]; h.poly(P_, 'FFB648', 'glow'); [h.beam(P_[a], P_[(a+1) % 5], .20, .17, 'B5AEA0', .04, up=T.to_3x3() @ V((0, -1, 0))) for a in range(5)]; h.beam(T @ (c+V((0, -.03, -.5))), T @ (c+V((0, -.03, .66))), .06, .06, STEEL3, .01); h.beam(T @ (c+V((-.34, -.03, 0))), T @ (c+V((.34, -.03, 0))), .06, .06, STEEL3, .01)
for sx in (-1, 1):
    for sy in (-1, 1):       # 角柱：粗木＋石腳＋金箍
        x, y = sx*W/2, sy*D/2; h.block(frame((x, y, ZS/2)), (1.02, 1.02, ZS+.1), ROCK[1], .12, .03, 'z', taper=.88); B((x, y, (ZS+ZT)/2+.15), (.52, .52, ZT-ZS), WOOD[0], .09, jit=.015); B((x, y, ZS+.42), (.62, .62, .20), GOLD, .05); B((x, y, ZT-.30), (.62, .62, .18), GOLD, .05)
# 山牆（前後）
Xr, Lr, ZE, ZR = 5.05, D/2+.95, 4.35, 9.7; pw = 1.3; zz = lambda x: ZE+(ZR-ZE)*max(0, 1-abs(x)/Xr)**pw
for sg in (-1, 1):
    T = frame((0, sg*D/2, 0), 0 if sg < 0 else PI); xs = [-3.95+7.9*i/16 for i in range(17)]; h.loft([[T @ V((x, .05, ZT)) for x in xs], [T @ V((x, .05, max(ZT+.01, zz(x)+.15))) for x in xs]], PLASTER, cap=(0, 0), close=False)
    h.block(T @ frame((0, -.10, 6.05)), (5.0, .36, .34), WOOD[0], .07, .01); h.block(T @ frame((0, -.10, 7.9)), (2.2, .34, .28), WOOD[0], .06, .01)
    for x in (-1.42, 1.42): h.block(T @ frame((x, -.06, 5.35)), (.28, .30, 1.4), WOOD[1], .05, .01)
    h.block(T @ frame((0, -.06, 8.55)), (.30, .30, 1.4), WOOD[1], .05, .01)
    c = V((0, -.06, 6.98)); q = lambda r, y: [T @ (c+V((r*math.cos(i*PI/8+PI/16), y, r*math.sin(i*PI/8+PI/16)))) for i in range(16)]      # 圓窗
    h.loft([q(.86, .05), q(.86, -.22), q(.78, -.28), q(.62, -.28), q(.58, -.02)], GOLD, cap=(0, 0), smooth=False, edge=lambda i, j: .7 if i == 1 else 0); h.poly(q(.62, -.06), 'FFB648', 'glow'); [h.beam(q(.6, -.12)[i], q(.6, -.12)[i+8], .07, .07, WOOD[2], .015, up=T.to_3x3() @ V((0, -1, 0))) for i in (0, 2, 4, 6)]
roof(h, frame((0, 0, 0)), Xr, Lr, ZE, ZR, 9, .62, .55, pw=pw, snow=.10)
# 正門：石拱＋厚木雙扇門＋鐵箍
y0 = -D/2; arc = [(-1.22, .5), (-1.22, 1.4), (-1.12, 2.15), (-.72, 2.80), (0, 3.08), (.72, 2.80), (1.12, 2.15), (1.22, 1.4), (1.22, .5)]
for i in range(8): a, b = arc[i], arc[i+1]; h.beam((a[0]*1.12, y0-.22, a[1]), (b[0]*1.12, y0-.22, b[1]), .78, .46, ROCK[i % 3], .08, up=(0, -1, 0), jit=.02)
h.block(frame((0, y0-.36, 3.32)), (.62, .60, .70), GOLD, .10, taper=1.15); h.block(frame((0, y0-.70, 3.36), 0, 0, PI/4), (.26, .10, .26), BLUE2, .04)
h.block(frame((0, y0+.18, 1.8)), (2.8, .1, 2.8), '2A2430', 0)
for i in range(8): x = -1.05+.3*i; H = 2.95-.62*(abs(x)/1.2)**2.2-.5; B((x, y0-.02, .5+H/2), (.285, .16, H), WOOD[i % 3], .035, j=.16)
for z in (.95, 2.05):
    for sg in (-1, 1): B((sg*.62, y0-.14, z), (1.0, .07, .17), STEEL3, .025); [B((sg*(.25+.26*k), y0-.19, z), (.08, .05, .08), STEEL, .02) for k in range(4)]
for sg in (-1, 1): h.loft([[V((sg*.20+.11*math.cos(a)*(1+q*.0), y0-.22-q, 1.5+.11*math.sin(a))) for a in (i*PI/5 for i in range(10))] for q in (0, .045)], GOLD, smooth=False)
for q in range(3): h.block(frame((0, y0-.72-.62*q+.0, .27-.09*q+.0)), (4.2+.6*q, 1.6 if q == 0 else .72, .54-.18*q), ('A39C8F', '989080', '8F8A82')[q], .06, .015, 'z', .04)
# 門側：旗、燈籠
for sg in (-1, 1):
    banner(h, frame((sg*2.52, y0-.52, 4.2)), 1.05, 2.0); h.beam((sg*1.62, y0-.1, 3.62), (sg*1.62, y0-.95, 3.78), .13, .15, WOOD[0], .03); p = V((sg*1.62, y0-.88, 3.02)); h.beam(p+V((0, 0, .36)), p+V((0, 0, .72)), .035, .035, STEEL3, 0)
    h.loft([ring(p+V((0, 0, z)), r, r, 6) for z, r in ((-.24, .17), (0, .20), (.24, .17))], 'FFB648', 'glow'); [h.loft([ring(p+V((0, 0, z+d)), r, r, 6) for d, r in q], GOLD2, smooth=False) for z, q in ((.24, ((-.03, .23), (.04, .24), (.18, .07))), (-.30, ((-.05, .12), (0, .22), (.07, .21))))]
    for i in range(6): a = i*PI/3; h.beam(p+V((.20*math.cos(a), .20*math.sin(a), -.25)), p+V((.20*math.cos(a), .20*math.sin(a), .26)), .035, .035, GOLD2, 0)
    lights.append((p+V((0, -.05, 0)), 110))
# 圓塔
tc = V((-5.1, -3.8, 0)); rr = lambda z: 1.72+.32*max(0, 1-z/1.4)**1.5; h.loft([ring(tc+V((0, 0, z)), rr(z)-.10, rr(z)-.10, 20) for z in (0, 1.4, 7.3)], '4A4A50', cap=(0, 0))
for r in range(12):
    H = .58; n = 10; a0 = (r % 2)*.5
    for j in range(n): a = 2*PI*(j+a0)/n; q = rr(r*H+.3); w = 2*q*math.sin(PI/n)*1.03; h.block(M.Translation(tc+V((math.cos(a)*(q-.16), math.sin(a)*(q-.16), H*(r+.5)))) @ frame((0, 0, 0), a+PI/2), (w-.02, .46+rnd(-.03, .05), H-.02), random.choice(ROCK), .07, .025, 'Yz', .13)
for z, q in ((7.05, 2.02), (3.6, 1.90)): h.loft([ring(tc+V((0, 0, z+d)), q+e, q+e, 20) for d, e in ((-.16, -.12), (-.10, 0), (.10, 0), (.16, -.12))], 'B5AEA0', smooth=False, edge=lambda i, j: .6 if i != 1 else 0)
for i in range(10): a = 2*PI*i/10; h.block(M.Translation(tc+V((1.80*math.cos(a), 1.80*math.sin(a), 7.78))) @ frame((0, 0, 0), a+PI/2), (.30, .30, 1.3), WOOD[0], .06)
h.loft([ring(tc+V((0, 0, z)), 1.62, 1.62, 20) for z in (7.2, 8.35)], 'FFB648', 'glow', (0, 0)); [h.beam(tc+V((1.74*math.cos(a), 1.74*math.sin(a), 7.75)), tc+V((1.74*math.cos(a+.628), 1.74*math.sin(a+.628), 7.75)), .10, .12, WOOD[2], .02) for a in (2*PI*i/10 for i in range(10))]
cone(h, tc+V((0, 0, 8.35)), 2.55, 4.7, 8, 19, snow=.10); lights.append((tc+V((0, -2.3, 7.9)), 60))
for z, a in ((2.4, -PI/2-.15), (5.1, -PI/2-.15), (5.1, -.4)): d = V((math.cos(a), math.sin(a), 0)); T = M.Translation(tc+d*(rr(z)+.02)+V((0, 0, z))) @ frame((0, 0, 0), a+PI/2); q = [(-.20, -.5), (.20, -.5), (.20, .35), (0, .62), (-.20, .35)]; P_ = [T @ V((x, -.07, y)) for x, y in q]; h.poly(P_, 'FFB648', 'glow'); [h.beam(P_[i], P_[(i+1) % 5], .16, .15, 'B5AEA0', .035, up=d) for i in range(5)]
p = tc+V((0, 0, 14.0)); h.beam(p, p+V((0, 0, 1.4)), .06, .06, WOOD[0], 0); fl = [[p+V((.05+x*1.35, .10*math.sin(x*5), 1.35-.05*x-t*(.62-.34*x))) for x in (0, .25, .5, .75, 1)] for t in (0, 1)]; h.loft(fl, BLUE2, cap=(0, 0), close=False); h.loft(fl, BLUE, cap=(0, 0), close=False, flip=True)
# 煙囪、側面老虎窗
for i in range(9): h.block(frame((3.0, 1.4, 5.7+i*.55)), (1.15-(i % 2)*.07, 1.05-(i % 2)*.07, .53), random.choice(ROCK), .08, .03, 'z')
B((3.0, 1.4, 10.55), (1.5, 1.4, .26), 'B5AEA0', .07); [B((3.0+a*.35, 1.4, 10.85), (.34, .34, .42), '9C5B3C', .05) for a in (-1, 1)]
for sg in (-1, 1):
    T = frame((sg*2.75, -.8, 5.5), sg*PI/2); h.block(T @ frame((0, .3, .55)), (1.5, 1.8, 1.3), PLASTER, .02); [h.block(T @ frame((x, -.62, .55)), (.2, .2, 1.4), WOOD[0], .04) for x in (-.72, .72)]; h.block(T @ frame((0, -.62, .0)), (1.7, .24, .22), WOOD[0], .05); q = [(-.42, .15), (.42, .15), (.42, .85), (0, 1.1), (-.42, .85)]; P_ = [T @ V((x, -.63, z)) for x, z in q]; h.poly(P_, 'FFB648', 'glow'); [h.beam(P_[i], P_[(i+1) % 5], .12, .12, WOOD[2], .025, up=T.to_3x3() @ V((0, -1, 0))) for i in range(5)]; h.beam(P_[3], (P_[0]+P_[1])/2, .06, .06, WOOD[2], .01, up=T.to_3x3() @ V((0, -1, 0))); roof(h, T @ frame((0, .25, 0)), 1.35, 1.15, 1.05, 2.35, 4, .42, .12, pw=1.2); lights.append((T @ V((0, -1.3, .6)), 25))
for x, y, a, b, c in ((0, D/2+.6, 4.6, .7, .5), (W/2+.55, .5, .7, 3.2, .45), (-W/2-.5, 1.6, .6, 2.0, .4), (3.6, y0-.55, 1.1, .5, .32)): drift(h, x, y, 0, a, b, c)
o = h.done(sharp=42); g = bpy.data.meshes.new('g'); g.from_pydata([(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [], [(0, 1, 2, 3)]); bpy.context.scene.collection.objects.link(bpy.data.objects.new('g', g)); bake(o, 'hall', 2048, 24, near=.5, far=3.5, lights=lights); out([o], 'hall')
