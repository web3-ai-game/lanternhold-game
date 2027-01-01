"""技能圖標、頭像、動作列端飾。參數 fast 只算一半取樣"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from iconkit import *
W1 = 'warrior'
# 1 衝鋒：戰靴踏火
def boot(m):
    m.loft([ring((0, 0, z), a, b, 12, 2.4) for z, a, b in ((.25, .30, .34), (.7, .28, .33), (1.25, .36, .41), (1.35, .40, .46), (1.42, .37, .42))], lambda i, j: lin(GOLD) if i >= 2 else tint(STEEL if j % 3 else STEEL2, .05), 'metal', smooth=False, edge=lambda i, j: .6 if i == 2 else 0); m.loft([ring((0, y, z), a, b, 12, 2.6, z=(0, 1, 0)) for y, z, a, b in ((-.42, .20, .26, .20), (0, .26, .33, .27), (.45, .20, .33, .21), (.85, .13, .24, .13))], STEEL, smooth=False); m.block(frame((0, .22, .02)), (.70, 1.45, .13), '3A2A22', .04)
    for i in range(3): m.block(frame((0, .22+.26*i, .42-.09*i), 0, -.35), (.64-.06*i, .24, .10), GOLD if i == 0 else STEEL2, .04)
    m.block(frame((0, .40, .95), 0, .1), (.34, .10, .52), GOLD, .05); m.block(frame((0, .45, 1.0), 0, .1, PI/4), (.17, .08, .17), BLUE2, .03)
sub, al = render([fit(mk(boot), (.15, .30, PI/2+.5-PI), 1.85, (.10, .0))], rim=(1, .45, .1)); comp('charge', sub, al, '2A0E08', 'C8501A', streak('FFB04A', .32), burst(.35, -.72, 'FFC060', 9, .14, .75, 5)*.8)
# 2 重擊
sub, al = render([fit(part(W1, ('hammer',)), (.0, .74, PI/2+.25), 3.7, (-.62, -1.02))], rim=(1, .4, .1)); comp('smash', sub, al, '2B1408', 'B4541C', burst(.35, .42, 'FF9A3A', 13, .17, 1.5, 2))
# 3 盾擊
sub, al = render([fit(part(W1, ('shield',)), (.12, .42, PI/2-.45), 2.05, (-.12, -.04))], rim=(1, .85, .4)); comp('bash', sub, al, '1C1A12', '8C7024', burst(.42, .20, 'FFE08A', 12, .15, 1.2, 8)*.6, burst(.50, .22, 'FFF0B0', 9, .11, .62, 4)*.7)
# 4 裂地：石錐與熔縫
def quake(m):
    for i in range(9): a = i/9*2*PI+.2; r = .35+.38*(i % 3)/2; H = 1.5-r*1.0+rnd(0, .35); m.loft([ring((math.cos(a)*r*(1+t*.5), math.sin(a)*r*.5, -.7+H*t*1.25), .27*(1-t)**.8+.01, .24*(1-t)**.8+.01, 5, rot=a) for t in (0, .35, .75, 1)], lambda q, j: tint(('6E5A4C', '8A7260', '54453E')[j % 3], .1), smooth=False)
sub, al = render([fit(mk(quake), (.25, 0, 0), 2.2, (0, -.16))], rim=(1, .35, .05)); ck = np.clip(1-np.abs(np.sin(An*4+Rr*3))/.12, 0, 1)*np.clip(1.2-Rr, 0, 1); comp('quake', sub, al, '1E0D08', 'A83A10', burst(0, -.5, 'FF6A1A', 12, .2, 1.6, 6), (np.clip(-Y-.35, 0, 1)*brush(.1, 3)*2.4)[..., None]*C('FF7A20'))
# 5 旋身斬：雙刃斧
def axe(m):
    m.tube([(0, 0, -1.1), (0, 0, .95)], .055, WOOD[1], 8, smooth=False); m.block(frame((0, 0, .62)), (.24, .20, .42), GOLD, .05); m.block(frame((0, 0, 1.0)), (.10, .10, .24), GOLD, .03, taper=.3)
    for sg in (-1, 1):
        q = [(.10, .74), (.34, .86), (.74, 1.12), (.86, .62), (.74, .10), (.34, .40), (.10, .50)]; P_ = [V((sg*x, 0, z)) for x, z in q]; c = V((sg*.42, 0, .62)); k = [p+(c-p)*.22 for p in P_]
        for y in (-1, 1): [m.poly((lambda l: l if (y < 0) == (sg > 0) else l[::-1])([P_[i], P_[(i+1) % 7], k[(i+1) % 7]+V((0, y*.06, 0)), k[i]+V((0, y*.06, 0))]), STEEL2) for i in range(7)]; [m.poly((lambda l: l if (y < 0) == (sg > 0) else l[::-1])([k[i]+V((0, y*.06, 0)), k[(i+1) % 7]+V((0, y*.06, 0)), c+V((0, y*.07, 0))]), STEEL if i % 2 else STEEL3) for i in range(7)]
sub, al = render([fit(mk(axe), (0, .75, .2), 2.15, (.0, .0))], rim=(1, .35, .2)); comp('whirl', sub, al, '240A0C', '9C2A20', swirl('FF6A3A', 1.7, .13, 2, .8, .2, 1.4), swirl('FFD0A0', 1.7, .05, 2, .55, .55, 1.3))
# 6 戰吼：號角
def horn(m):
    pts = [V((-1.0+2.0*t, 0, .55*math.cos(t*2.6)-.1)) for t in (i/12 for i in range(13))]; r = [.06+.34*(1-i/12)**1.5 for i in range(13)]; m.tube(pts, r, 'D9C39A', 12, cap=(1, 1)); 
    for i in (0, 4, 8, 11): d = (pts[min(i+1, 12)]-pts[max(i-1, 0)]).normalized(); m.loft([ring(pts[i]+d*q, r[i]*1.13, r[i]*1.13, 12, z=d) for q in (-.06, .06)], GOLD, smooth=False)
    d = (pts[1]-pts[0]).normalized(); m.loft([ring(pts[0]-d*.07, r[0]*.86, r[0]*.86, 12, z=d), ring(pts[0]-d*.075, r[0]*.80, r[0]*.80, 12, z=d)], '2A1A14')
sub, al = render([fit(mk(horn), (.0, -.35, .5), 1.95, (.10, -.12))], rim=(1, .3, .15)); comp('shout', sub, al, '2A0808', 'A02418', ringfx(-.55, .25, 'FF8A4A', (.45, .75, 1.05), 1.2, 3.1), None)
# 7 挑釁：黑暗中的頭盔與紅眼
def helm(m):
    m.loft([[V((r*math.sin(a), -r*1.05*math.cos(a), z)) for a in (i*PI/8 for i in range(16))] for z, r in ((-.75, .56), (-.2, .66), (.25, .70), (.60, .58), (.85, .30), (.95, .06))], lambda i, j: tint(STEEL3 if j % 2 else '5A6472', .05), 'metal', smooth=False); m.block(frame((0, -.72, -.10), 0, .02), (.16, .12, .95), GOLD, .04); m.block(frame((0, -.66, .22)), (1.10, .16, .16), GOLD, .04)
    for sg in (-1, 1): m.block(frame((sg*.27, -.68, .02), 0, 0, sg*.28), (.36, .06, .13), '0A0608', .02); m.poly([(sg*.13, -.73, -.03), (sg*.40, -.72, .06), (sg*.36, -.72, .10), (sg*.14, -.73, .04)][::sg], 'FF2A10', 'glow'); m.loft([ring((sg*(.62+.55*t), .0, .35+.75*t**1.5), .15*(1-t)+.01, .15*(1-t)+.01, 8, z=(sg*.7, 0, .7)) for t in (0, .3, .65, 1)], 'D9C39A'); [m.block(frame((sg*(.12+.13*i), -.70+.03*i, -.42)), (.05, .06, .42), '0A0608', .01) for i in range(3)]
sub, al = render([fit(mk(helm), (.12, 0, .32), 2.05, (0, .0))], rim=(1, .12, .06)); comp('taunt', sub*np.array([.95, .82, .82], np.float32), al, '180406', '8C1410', None, sum(np.clip(1-np.hypot((X-x)/.34, (Y-.02)/.16), 0, 1)**2 for x in (-.34, .12))[..., None]*C('FF3A14')*1.6)
# 8 盾牆：正面塔盾＋藍色氣場
sub, al = render([fit(part(W1, ('shield',)), (0, 0, PI/2), 2.12, (0, 0))], rim=(.3, .6, 1)); hx = np.maximum(np.abs(X)*.866+np.abs(Y)*.5, np.abs(Y)); comp('wall', sub, al, '08142C', '2A62B8', burst(0, 0, '4AA0FF', 14, .2, 1.7, 9)*.6, (np.clip(1-np.abs(hx-.80)/.05, 0, 1)*.9)[..., None]*C('9AD4FF'))
# 9 治療藥水
def flask(m):
    m.loft([ring((0, 0, z), r, r, 16) for z, r in ((-.78, .34), (-.70, .56), (-.35, .72), (.0, .66), (.28, .36), (.40, .24))], 'C81E1E', cap=(1, 0)); m.loft([ring((0, 0, z), r, r, 16) for z, r in ((.38, .23), (.72, .21), (.78, .30), (.86, .30), (.88, .22))], 'B8CCD8'); m.loft([ring((0, 0, z), r, r, 10) for z, r in ((.80, .19), (1.12, .22))], '9A6D42', smooth=False); m.loft([ring((0, 0, z), .27, .27, 16) for z in (.34, .46)], GOLD, smooth=False)
sub, al = render([fit(mk(flask), (.18, .22, 0), 2.05, (0, -.02))], rim=(1, .4, .5)); hl = (np.clip(1-np.hypot((X+.30)/.13, (Y+.02)/.30), 0, 1)*1.5+np.clip(1-np.hypot((X-.22)/.36, (Y+.52)/.18), 0, 1)*.5)[..., None]*C('FFB0A0'); bub = sum(np.clip(1-np.abs(np.hypot(X-x, Y-y)-r)/.022, 0, 1) for x, y, r in ((.05, -.25, .08), (.22, -.10, .055), (-.12, -.48, .06), (.10, .04, .04)))[..., None]*C('FFC0B0')*.7; comp('potion', sub, al, '14100E', '4A3A30', None, hl+bub)
# 10 返回大廳：發光燈石
def stone(m):
    m.loft([[V((r*math.cos(PI/3*i+PI/6), y, r*math.sin(PI/3*i+PI/6))) for i in range(6)] for y, r in ((.18, .70), (.10, .92), (-.10, .95), (-.20, .80))][::-1], lambda i, j: tint(('6F7A8C', '8794A6', '5C6678')[j % 3], .08), smooth=False, edge=lambda i, j: .6 if i == 0 else 0); hx_ = [V((.44*math.cos(PI/3*i+PI/6), -.23, .44*math.sin(PI/3*i+PI/6))) for i in range(6)]; [m.beam(hx_[i], hx_[(i+1) % 6], .09, .05, '9AE8FF', .01, up=(0, -1, 0), k='glow') for i in range(6)]; m.block(frame((0, -.24, 0), 0, 0, PI/4), (.24, .05, .24), 'D8FAFF', .02, k='glow')
    for i in range(6): a = PI/3*i+PI/6; m.beam((.52*math.cos(a), -.22, .52*math.sin(a)), (.70*math.cos(a), -.21, .70*math.sin(a)), .06, .04, '6AC8F0', .01, up=(0, -1, 0), k='glow')
sub, al = render([fit(mk(stone), (.18, .16, -.28), 1.75, (0, 0))], rim=(.3, .8, 1)); comp('recall', sub, al, '061A2A', '1A6A94', swirl('4AC8F0', 1.3, .12, 3, .9, .3, 1.5), np.clip(1-Rr/.62, 0, 1)[..., None]**2*C('8AE4FF')*.7)
# 背包、坐騎
def bag(m):
    m.loft([ring((0, 0, z), a, b, 14, 2.6) for z, a, b in ((-.80, .55, .34), (-.66, .78, .48), (-.20, .86, .52), (.25, .74, .44), (.48, .52, .32))], tint('8A5A34'), smooth=True); m.loft([ring((0, -.06, z), a, b, 14, 2.6) for z, a, b in ((-.02, .80, .52), (.05, .82, .54), (.42, .66, .44), (.66, .40, .26))], tint('A06C40')); m.block(frame((0, -.60, .06)), (.30, .12, .34), GOLD, .05); m.block(frame((0, -.62, -.28)), (.16, .08, .44), WOOD[2], .03); [m.block(frame((sg*.46, -.50, -.22), sg*.25), (.13, .10, .92), WOOD[2], .03) for sg in (-1, 1)]; [m.block(frame((sg*.48, -.55, -.42), sg*.25), (.20, .08, .18), GOLD, .03) for sg in (-1, 1)]; R = [V((.26*math.cos(a), 0, .62+.30*math.sin(a))) for a in (PI*i/8 for i in range(9))]; m.tube(R, .055, WOOD[2], 8)
sub, al = render([fit(mk(bag), (.18, 0, .30), 2.0, (0, 0))], rim=(1, .7, .4)); comp('bag', sub, al, '15110E', '54442E')
sub, al = render([fit(part('deer', ('head', 'neck2', 'earL', 'earR')), (0, -.10, -PI/2-.65+PI), 2.5, (.0, .0))], rim=(1, .6, .2)); comp('mount', sub*np.array([1.05, .95, .78], np.float32), al, '1A1030', '6A3A9A', burst(0, -.3, 'FFB060', 10, .22, 1.5, 3)*.5)
# 頭像
sub, al = render([fit(part(W1, ('head', 'neck', 'chest', 'armL', 'armR')), (.02, 0, PI-.42), 3.5, (.0, -.78))], scale=1.9, rim=(1, .7, .4)); comp('face', sub*1.1, al, '10203A', '4A78A8')
# 動作列端飾：正面青銅鹿首，襯六角銅盾
def plaque(m):
    f = lambda y, r: [V((r*math.sin(PI/3*i), y, r*math.cos(PI/3*i)*1.05-.42)) for i in range(6)]; m.loft([f(.62, .60), f(.50, .60), f(.44, .54), f(.44, .46), f(.50, .43)][::-1], GOLD, smooth=False, edge=lambda i, j: .5); m.poly(f(.47, .44)[::-1], BLUE)
o = part('deer', ('head', 'neck2', 'earL', 'earR')); o2 = fit(o, (-.10, 0, PI), 1.80, (0, .02)); cl = o2.data.color_attributes[0].data
for c in cl: L_ = sum(c.color[:3])/3; c.color = (*[x*(.55+.75*min(1, L_)) for x in lin('C98F38')], 1)
for m in o2.data.materials: m.name = 'metal'
pl = mk(plaque); sub, al = render([o2, pl], rim=(.6, .75, 1)); a = np.clip(kuwahara(np.clip(sub*1.2, 0, 1), 1), 0, 1)
ed = al.copy()
for dx, dy in [(int(round(4*math.cos(t))), int(round(4*math.sin(t)))) for t in (i*PI/8 for i in range(16))]: ed = np.maximum(ed, np.roll(np.roll(al, dx, 1), dy, 0))
ed[:8] = al[:8]; ed[-8:] = al[-8:]
a = a*al*1.35+C('140C06')*(1-al); al = ed; a = np.clip(a, 0, 1); q = np.where(a <= .0031308, a*12.92, 1.055*np.power(np.maximum(a, 1e-6), 1/2.4)-.055); im = bpy.data.images.new('e', S, S, alpha=True); im.colorspace_settings.name = 'Non-Color'; im.pixels = np.dstack([q, al]).astype(np.float32).ravel(); im.filepath_raw = os.path.join(UI, 'stag.png'); im.file_format = 'PNG'; im.save(); print('EXPORT- icon stag')
