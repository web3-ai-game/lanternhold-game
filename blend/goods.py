"""M3 物品與專業圖標：礦、草、魚、成品、七個專業。能用遊戲裡的模型就直接用。參數 fast 只算一半取樣；後面可接要重算的名字"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from detail import *
from iconkit import *
ONLY = [a for a in sys.argv[sys.argv.index('--')+1:] if a != 'fast'] if '--' in sys.argv else []; O0 = V((0, 0, 0)); T0 = frame((0, 0, 0)); P2 = 2*PI
_o = json.load(open(os.path.join(DEMO, 'data', 'craft.json')))['order']; _q = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(GLB, 'craft.glb')); _src = [o for o in bpy.data.objects if o not in _q and o.type == 'MESH']; [setattr(o, 'hide_render', True) for o in _src]
def got(name):
    """從 craft.glb 切出一件"""
    X_ = 30*_o.index(name); src = _src[0]; me = src.data; mw = src.matrix_world; co = [mw @ v.co for v in me.vertices]; fs = [p for p in me.polygons if abs(co[p.vertices[0]].x-X_) < 14]; mp = {}; F_ = [[mp.setdefault(i, len(mp)) for i in p.vertices] for p in fs]; vs = [None]*len(mp)
    for i, k in mp.items(): vs[k] = co[i]-V((X_, 0, 0))
    n = bpy.data.meshes.new('g'); n.from_pydata(vs, [], F_); [n.materials.append(q.copy()) for q in me.materials]; ca = n.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER'); sc = me.color_attributes[0]; q = 0
    for a, b in zip(n.polygons, fs):
        a.material_index = b.material_index; a.use_smooth = b.use_smooth
        for li in b.loop_indices: ca.data[q].color = sc.data[li].color if sc.domain == 'CORNER' else sc.data[me.loops[li].vertex_index].color; q += 1
    o = bpy.data.objects.new('g', n); s.collection.objects.link(o); return o
def icon(name, objs, c0, c1, back=None, front=None, rim=(1, .6, .3)):
    if ONLY and name not in ONLY: [bpy.data.objects.remove(o) for o in objs]; return
    sub, al = render(objs, rim=rim); comp(name, sub, al, c0, c1, back, front)
want = lambda *n: not ONLY or any(x in ONLY for x in n)
def rock(m, c, r, cols, k='main', sd=1, sq=.85):
    q = random.Random(sd); n = 7; b = [q.uniform(.74, 1.2) for _ in range(n)]; o = q.uniform(0, 6); T = frame(c, q.uniform(0, 3), q.uniform(-.4, .4)); m.loft([[T @ V((math.cos(i*P2/n+o+z)*r*w*b[(i+j) % n], math.sin(i*P2/n+o+z)*r*w*b[(i+j) % n], z*r*sq)) for i in range(n)] for j, (z, w) in enumerate(((-.9, .45), (-.35, .95), (.3, 1), (.75, .66), (1, .2)))], lambda i, j: tint(cols[(i*2+j) % len(cols)], .08), k, smooth=False)
CR = ('5F6470', '787E8C', '4A4F5C')
def ore(cols, k='metal'):
    def f(m):
        for i, (x, y, z, r) in enumerate(((-.42, 0, -.36, .52), (.46, .05, -.38, .50), (.02, .3, .30, .56), (.10, -.45, -.50, .34))):
            rock(m, (x, y, z), r, CR, 'main', i+3); q = random.Random(i+9)
            for j in range(9): a, b = q.uniform(-2.6, -.5), q.uniform(-.7, 1.1); d = V((math.cos(a)*math.cos(b), math.sin(a)*math.cos(b), math.sin(b))); rock(m, V((x, y, z))+d*r*.80, r*q.uniform(.22, .36), cols, k, i*20+j)
    return f
B_, W_ = ('10182A', '3A5C8A'), ('1E120A', '6A4020')
if want('ore_iron'): icon('ore_iron', [fit(mk(ore(('C8713A', 'F0A860', 'A85A30'))), (.1, 0, .2), 1.82)], '1A0E08', '7A4322', rim=(1, .5, .2))
if want('coal'): icon('coal', [fit(mk(lambda m: [rock(m, c, r, ('14161C', '30343E', '0A0B0F', '444955'), 'metal', i) for i, (c, r) in enumerate((((-.45, 0, -.35), .52), ((.45, 0, -.40), .48), ((0, .3, .28), .55), ((.05, -.5, -.5), .35), ((.62, -.3, .15), .24)))]), (.1, 0, .2), 1.82)], '2A2C34', '8C8478', burst(0, -.1, 'FF7A30', 9, .2, 1.1, 4)*.35, rim=(1, .45, .15))
if want('ore_silver'): icon('ore_silver', [fit(mk(ore(('E8F0FA', 'B8C8DE', 'FFFFFF'))), (.1, 0, .9), 1.82)], '0C1626', '3F6A9A', rim=(.6, .8, 1))
def gem(m, col=('4AA8FF', '9ADCFF', '2468D8', 'D8F4FF', '3A88F0')):
    R = lambda z, r, o=0, n=8: [V((r*math.cos(i*P2/n+o), r*math.sin(i*P2/n+o), z)) for i in range(n)]; m.loft([R(-1.0, .02), R(-.35, .62), R(.12, .92), R(.30, .92), R(.55, .58)], lambda i, j: tint(col[(i*3+j*2) % 5], .04), 'metal', smooth=False)
if want('gem'): icon('gem', [fit(mk(gem), (.45, .0, .3), 1.7)], '0A1030', '2A4CA0', burst(0, 0, '7FC8FF', 11, .14, 1.4, 5)*.7, burst(-.28, .36, 'FFFFFF', 4, .10, .42, 2)*.5, rim=(.5, .8, 1))
for n, rot, c0, c1, rm in (('frostleaf', (.55, 0, .3), '0B1E2C', '3C7FA0', (.6, .9, 1)), ('emberroot', (.35, 0, .2), '200C06', '8A3C18', (1, .5, .2)), ('snowbell', (.15, 0, .3), '0E2018', '3E7A5A', (.8, 1, .8)), ('mistcap', (.30, 0, .2), '180F2C', '5A3E94', (.8, .6, 1))):
    if want(n): icon(n, [fit(got(n), rot, 1.86)], c0, c1, burst(0, .1, c1, 9, .2, 1.3, 6)*.5, rim=rm)
def fish(cols, long=1.0, fin='6F8CA8', spike=0, lamp_=0):
    def f(m):
        prof = [(-1.0, .05, .10), (-.80, .10, .16), (-.45, .19, .33), (0, .24, .42), (.40, .21, .37), (.72, .13, .22), (.88, .05, .10)]; R = [[V((x*long, y*math.sin(a), z*math.cos(a)*(1 if math.cos(a) > 0 else .92))) for a in (i*P2/12 for i in range(12))] for x, y, z in prof]; m.loft(R, lambda i, j: tint(cols[0 if j in (10, 11, 0, 1) else 2 if j in (4, 5, 6, 7) else 1], .06), 'metal', smooth=False)
        t = -.92*long; tail = [V((t, 0, 0)), V((t-.42, 0, .42)), V((t-.26, 0, 0)), V((t-.42, 0, -.42))]; [m.poly(q, fin) for a in ((0, 1, 2), (0, 2, 3)) for q in ([tail[i] for i in a], [tail[i] for i in a[::-1]])]
        for x0, x1, z, h in ((-.35, .30, .38, .22+.18*spike), (-.40, .0, -.34, -.18)):
            for i in range(5): a, b = x0+(x1-x0)*i/5, x0+(x1-x0)*(i+1)/5; q = [V((a*long, 0, z*.86)), V((b*long, 0, z*.90)), V((b*long-.10, 0, z+h*(.5+.5*math.sin(PI*(i+.6)/5)))), V((a*long-.10, 0, z+h*(.4+.5*math.sin(PI*(i+.3)/5))))]; m.poly(q, tint(fin, .1)); m.poly(q[::-1], tint(fin, .1))
        q = [V((.18*long, -.235, -.05)), V((-.12*long, -.34, -.24)), V((-.02*long, -.27, .06))]; m.poly(q, fin); m.poly(q[::-1], fin); ball(m, (.66*long, -.135, .06), .065, 'F8F4E0', 8); ball(m, (.685*long, -.185, .065), .038, '101014', 7); m.tube([V((.50*long, -.19, .22)), V((.45*long, -.22, 0)), V((.50*long, -.17, -.20))], .016, fin, 5)
        if lamp_: m.tube([V((.55, 0, .30)), V((.72, -.02, .62)), V((1.0, -.05, .66)), V((1.10, -.05, .48))], .025, fin, 6); ball(m, (1.11, -.05, .38), .12, 'FFE080', 8, 'glow'); [ball(m, (x, -.25+abs(x)*.05, -.05), .035, 'FFD060', 6, 'glow') for x in (-.5, -.3, -.1, .1, .3)]
    return f
for n, a, c, bk in (('silverfin', (('6F9CC8', 'DCE8F4', 'FFFFFF'), 1.0, '86A8CC'), ('0A1C2C', '2F6A8E'), None), ('icepike', (('2E7F9E', '7FD0E0', 'E0F8FA'), 1.25, '3AA0C0', 1), ('08202C', '2A7890'), None), ('lanternfish', (('3A2458', '6A3E8E', 'C87AA0'), .95, 'B05A90', 0, 1), ('0C0A20', '3A2A6A'), burst(.55, .28, 'FFC850', 10, .16, 1.0, 3)*.8)):
    if want(n): icon(n, [fit(mk(fish(*a)), (.05, -.42, .22), 1.86)], *c, bk, rim=(.6, .8, 1))
def boot(m):
    Lc = ('6A4A30', '58402C', '7A5638'); m.loft([ring((x, 0, z), rx, ry, 10) for x, z, rx, ry in ((0, .95, .33, .30), (.0, .88, .35, .31), (-.02, .4, .28, .26), (.02, .0, .30, .27), (.06, -.22, .36, .28))], lambda i, j: tint(Lc[(i+j) % 3], .1), smooth=False); m.loft([ring((x, 0, -.38), .02+h*.5, w, 8, x=(0, 0, 1), z=(1, 0, 0)) for x, h, w in ((-.32, .34, .20), (.0, .40, .28), (.42, .34, .29), (.78, .30, .25), (.98, .16, .12))], lambda i, j: tint(Lc[(i*2+j) % 3], .1), smooth=False); box(m, T0, (.33, 0, -.62), (1.32, .52, .10), '2E241C', .03); box(m, T0, (-.20, 0, -.73), (.34, .46, .16), '2E241C', .03); [box(m, T0, (.30, -.10*q, .55-.22*i), (.03, .22, .04), 'C9A878', .008, rx=.3*q) for i in range(4) for q in (-1, 1)]; box(m, T0, (.10, -.28, .2), (.24, .04, .26), '8A7A4A', .02, ry=.2); [m.tube([V((.9, -.05, -.36)), V((1.1, -.1, -.1)), V((1.0, -.2, .15))], .05, '4E7A4A', 5)]
if want('boot'): icon('boot', [fit(mk(boot), (.1, .08, .25), 1.8)], '14181A', '4A5648', rim=(.6, .8, .6))
def idol(m):
    G = lambda i, j: tint(('F0C050', 'C88A28', 'FFE08A')[(i+j) % 3], .05); lathe(m, T0, ((-1.0, .52), (-.86, .54), (-.80, .42), (-.72, .40)), G, 8, 'metal'); lathe(m, T0, ((-.72, .38), (-.35, .44), (.0, .34), (.12, .20)), G, 8, 'metal'); lathe(m, T0, ((.10, .20), (.22, .36), (.55, .38), (.75, .22), (.80, .10)), G, 8, 'metal'); [m.loft([ring(V((sg*(.20+.30*t), 0, .62+.36*t)), .10*(1-t)+.01, .10*(1-t)+.01, 6) for t in (0, .5, 1)], 'FFE08A', 'metal', smooth=False) for sg in (-1, 1)]; [ball(m, (sg*.15, -.35, .42), .07, '58E0D0', 7, 'glow') for sg in (-1, 1)]; box(m, T0, (0, -.37, .24), (.22, .06, .06), '6A3E10', .01); [m.tube([V((sg*.36, -.05, -.08)), V((sg*.46, -.24, -.32)), V((sg*.12, -.42, -.40))], .09, G, 7, 'metal', smooth=False) for sg in (-1, 1)]; ball(m, (0, -.50, -.40), .15, '40D8C8', 8, 'glow')
if want('idol'): icon('idol', [fit(mk(idol), (.12, 0, .25), 1.84)], '1C1004', '7A5010', burst(0, .1, '50E0D0', 12, .14, 1.4, 8)*.55, rim=(1, .8, .3))
def ingots(cols, hot=None):
    def f(m):
        for i, (x, y, z, r) in enumerate(((-.50, .1, -.40, .12), (.50, .0, -.40, -.10), (.0, -.05, .06, .05))): T = frame((x, y, z), PI/2+r); m.loft([[T @ V((sx*(.62-.10*t), sy*(.40-.10*t), .42*t)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for t in (0, .12, 1)], lambda a, b: tint(cols[(a+b) % len(cols)], .04), 'metal', smooth=False, edge=lambda a, b: .8); m.poly([T @ V((.18*math.cos(a), .18*math.sin(a), .425)) for a in (k*PI/3 for k in range(6))], cols[0], 'metal'); hot and i == 2 and m.poly([T @ V((.10*math.cos(a), .10*math.sin(a), .43)) for a in (k*PI/3 for k in range(6))], hot, 'glow')
    return f
for n, cols, hot, c in (('iron_bar', ('B4B9C6', 'DDE2EC', '8A909E'), None, ('1A0E08', '7A4A2A')), ('silver_bar', ('F4F8FF', 'FFFFFF', 'C4D4EA'), None, ('0A1022', '2C4C8A')), ('steel', ('6E9CD8', 'A8CCF4', '4A70A8'), 'FFB050', ('180C06', '6A3A1C'))):
    if want(n): icon(n, [fit(mk(ingots(cols, hot)), (.62, 0, .35), 1.86)], *c)
def fuse(m, p): m.tube([V(p), V(p)+V((.08, 0, .22)), V(p)+V((.26, -.05, .34))], .035, ROPE, 6); ball(m, V(p)+V((.30, -.06, .38)), .10, 'FFE890', 6, 'glow')
def blast(m): [m.tube([V((x, y, -.80)), V((x, y, .55))], .24, lambda i, j: tint('C03A26' if j % 2 else 'A02E1E', .05), 10, cap=(1, 1), smooth=False) for x, y in ((-.25, 0), (.25, 0), (0, -.40), (0, .40))]; [lathe(m, at(T0, 0, 0, z), ((0, .62), (.12, .62)), ROPE, 12) for z in (-.52, .16)]; fuse(m, (0, -.40, .55)); m.poly([V((x, -.655, z)) for x, z in ((-.16, -.36), (.16, -.36), (.16, .10), (-.16, .10))], PAPER)
if want('blast'): icon('blast', [fit(mk(blast), (.18, .30, .3), 1.84)], '200A06', '8A3218', burst(.42, .62, 'FFC050', 12, .16, .9, 5)*.9)
def rocket(m): lathe(m, T0, ((-.45, .24), (.45, .24)), lambda i, j: tint(BLUE if j % 2 else 'F0E8D0', .04), 10); lathe(m, T0, ((.42, .32), (.48, .32), (1.0, .02)), RED, 10); lathe(m, T0, ((-.55, .14), (-.45, .22)), IRON2, 10, 'metal'); [lathe(m, at(T0, 0, 0, z), ((0, .26), (.07, .26)), GOLD, 10, 'metal') for z in (-.42, .30)]; m.tube([V((.24, 0, .3)), V((.24, 0, -1.4))], .035, WOOD[1], 6); flames(m, at(T0, 0, 0, -.55, 0, PI), .24, .7)
if want('rocket'): icon('rocket', [fit(mk(rocket), (0, .72, .2), 1.95)], '0A0E28', '3A3E8A', streak('FFB040', PI/2-.72+PI, .5)+burst(.5, .5, 'FF70A0', 12, .10, .7, 6)*.5)
if want('rig'): icon('rig', [fit(got('rig'), (.15, 0, .45), 1.86)], *W_)
if want('glider'): icon('glider', [fit(got('glider'), (-1.0, .18, .5), 1.92)], '0E2038', '5A90C0', streak('E8F4FF', .3, .4), rim=(.8, .9, 1))
def flask(col, kind_=0, k='metal', cork='9A6D42'):
    def f(m):
        prof = (((-.80, .30), (-.70, .56), (-.30, .72), (.10, .60), (.36, .24), (.62, .20)), ((-.85, .42), (-.78, .50), (.0, .50), (.25, .40), (.42, .18), (.62, .18)), ((-.80, .62), (-.70, .68), (-.10, .40), (.30, .18), (.62, .18)))[kind_]; lathe(m, T0, prof, lambda i, j: tint(col, .06, (1.25, 1.9, .95)[(i+j) % 3]), 12, k, smooth=False); lathe(m, T0, ((.56, .25), (.68, .27), (.72, .22)), 'D8E8F0', 10, 'metal'); lathe(m, T0, ((.68, .17), (1.0, .20)), cork, 8); lathe(m, T0, ((.40, .235), (.50, .235)), GOLD, 10, 'metal')
    return f
if want('swift'): icon('swift', [fit(mk(flask('38C8E8', 1)), (.15, .28, .2), 1.84)], '08202C', '2A8098', streak('A0F0FF', .25, .55), rim=(.6, .9, 1))
if want('oil'): icon('oil', [fit(mk(lambda m: (lathe(m, T0, ((-.85, .50), (-.78, .62), (-.05, .66), (.22, .50), (.34, .30), (.56, .28), (.62, .36)), lambda i, j: tint(COPPER3 if i % 2 else BRONZE, .06), 12, 'metal'), m.tube([V((.55, 0, -.2)), V((.95, 0, .15)), V((1.05, 0, .55))], [.14, .10, .07], BRONZE, 8, 'metal'), m.tube([V((-.55, 0, .15)), V((-.98, 0, .1)), V((-.90, 0, -.45)), V((-.62, 0, -.5))], .07, GOLD2, 7, 'metal'), flames(m, at(T0, 1.05, 0, .55), .17, .55), lathe(m, at(T0, 0, -.60, -.35, 0, PI/2), ((0, .24), (.06, .22)), GOLD, 6, 'metal'))), (.15, 0, .15), 1.86)], '1A1006', '7A5418', burst(.60, .55, 'FFC050', 11, .16, 1.0, 3)*.8)
def pot(col):
    def f(m):
        lathe(m, T0, ((-.80, .52), (-.70, .66), (-.10, .78), (.20, .70), (.30, .62), (.40, .70)), lambda i, j: tint(('C8B89A', 'B09C7C')[(i+j) % 2], .05), 12, cap=(1, 0)); lathe(m, T0, ((.30, .60), (.31, .58)), col, 12, 'glow', cap=(0, 1)); [m.tube([V((.66*math.sin(a), -.66*math.cos(a), .40)), V((.76*math.sin(a), -.76*math.cos(a), .15)), V((.80*math.sin(a), -.80*math.cos(a), .10-L))], [.10, .11, .08], col, 7) for a, L in ((-.5, .30), (.0, .55), (.42, .20))]; m.tube([V((.1, .1, .2)), V((.55, .25, 1.05))], .055, WOOD[1], 7); [ball(m, V((.12, .1, .35)), .16, col, 7)]
    return f
for n, c, bg in (('dye_red', 'D83028', ('200808', '8A2A24')), ('dye_green', '3AAA48', ('0A1C0C', '2E7A3A')), ('dye_blue', '2E68E0', ('0A1028', '2C4CA0'))):
    if want(n): icon(n, [fit(mk(pot(c)), (.38, 0, .15), 1.80)], *bg)
def dust(m): lathe(m, T0, ((-.75, .30), (-.62, .36), (-.55, .28), (-.30, .70), (.0, .92), (.05, .84)), lambda i, j: tint(('7A8498', '98A4B8')[(i+j) % 2], .05), 12, 'metal'); lathe(m, T0, ((-.02, .82), (.18, .55), (.34, .26), (.42, .04)), lambda i, j: tint(('B48CFF', 'E8DCFF', '8A5AF0')[(i+j*2) % 3], .08), 11, 'glow', smooth=False); [rock(m, (.7*math.cos(i*2.4), -.35+.2*math.sin(i*1.7), .45+.09*i), .05+.02*(i % 3), ('E8DCFF', 'C0A0FF'), 'glow', i) for i in range(8)]
if want('dust'): icon('dust', [fit(mk(dust), (.32, 0, 0), 1.84)], '140A2C', '5A3AA8', burst(0, .15, 'C8A0FF', 13, .14, 1.4, 4)*.6, rim=(.8, .6, 1))
if want('ench_pick'): icon('ench_pick', [fit(got('pick'), (.1, .70, .2), 1.95)], '120A2C', '4A3AA0', swirl('A080FF', 1.4, .10, 3, .9), burst(.45, .40, 'D0B8FF', 6, .12, .6, 3)*.5, rim=(.7, .5, 1))
def hoof(m):
    P = [V((.72*math.sin(a), 0, -.72*math.cos(a)*-1)) for a in (PI*(-.80+1.6*i/16) for i in range(17))]; m.tube(P, [.17+.05*math.sin(PI*i/16) for i in range(17)], lambda i, j: tint(('A8B4C4', 'D0DAE8', '7C889A')[(i+j) % 3], .04), 6, 'metal', smooth=False); [ball(m, V((p.x*1.0, -.20, p.z)), .05, '80FFB0', 6, 'glow') for p in P[2:-1:2]]
if want('ench_hoof'): icon('ench_hoof', [fit(mk(hoof), (.15, .15, .35), 1.62)], '08201A', '2A7A5A', swirl('60F0A0', 1.2, .10, 3, .9)+streak('A0FFD0', .1, .25), rim=(.5, 1, .7))
if want('ench_flame'): icon('ench_flame', [fit(mk(lambda m: (flames(m, T0, .62, 1.75, 7), [rock(m, (.42*math.cos(a), .42*math.sin(a), .02), .28, ('3A2A2A', '5A3A30'), 'main', i) for i, a in enumerate(k*P2/7 for k in range(7))])), (.1, 0, .1), 1.9)], '240806', 'B03A10', swirl('FF9030', 1.6, .10, 4, .9))
def quill(m, o, a=(.55, .10, 1.35)):
    o = V(o); d = V(a); s_ = V((-d.z, 0, d.x)).normalized(); m.tube([o, o+d*.35, o+d], [.030, .024, .008], 'F0E8D8', 6); W2 = [0, .10, .17, .19, .16, .09, 0]
    for i in range(6): t0, t1 = .28+.72*i/6, .28+.72*(i+1)/6; [(m.poly(q, c), m.poly(q[::-1], c)) for e, c in ((1, tint('F6FAFF' if i % 2 else 'DCE8F6', .03)), (-1, tint('C4D4E8' if i % 2 else 'E8F0FA', .03))) for q in ([o+d*t0, o+d*t1, o+d*t1+s_*e*W2[i+1]+d*.05, o+d*t0+s_*e*W2[i]+d*.05],)]
if want('ink'): icon('ink', [fit(mk(lambda m: (lathe(m, T0, ((-.80, .62), (-.70, .72), (-.20, .66), (.02, .36), (.16, .32), (.22, .42), (.28, .40)), lambda i, j: tint(('2A3E78', '3E58A0', '1C2A58')[(i+j) % 3], .05), 8, 'metal'), lathe(m, T0, ((.281, .30), (.285, .28)), '0A0C18', 8), quill(m, (.0, 0, .05)))), (.12, 0, .1), 1.88)], '1C1408', '7A6030')
def scroll(m, y=0, z=0, w=1.6, r=.20, rz=0, rib=RED): T = frame((0, y, z), 0, 0, PI/2) if not rz else frame((0, y, z), rz) @ frame((0, 0, 0), 0, 0, PI/2); lathe(m, T, ((-w/2, r), (w/2, r)), lambda i, j: tint(PAPER if j % 2 else 'D8C8A0', .04), 12); [lathe(m, T, ((e*w/2-.01, r*.6), (e*w/2+.01, r*.6)), 'A89468', 12) for e in (-1, 1)]; lathe(m, T, ((-.10, r*1.06), (.10, r*1.06)), rib, 12, cap=(0, 0))
if want('parchment'): icon('parchment', [fit(mk(lambda m: (scroll(m, 0, -.30, rz=.10), scroll(m, .1, .10, rz=-.15, rib=BLUE), scroll(m, -.32, -.02, 1.4, .18, rz=.02, rib=GOLD))), (.30, .50, .2), 1.86)], '1C1408', '806438')
def sheet(m, draw, w=.92, h=.72):
    n = 8; Pn = lambda u, v, d=0: V((u*w, -.10*math.cos(u*PI*1.5)-d, v*h)); [m.poly([Pn(-1+2*i/n, -1), Pn(-1+2*(i+1)/n, -1), Pn(-1+2*(i+1)/n, 1), Pn(-1+2*i/n, 1)], tint(PAPER if i % 2 else 'E0D0A8', .03)) for i in range(n)]
    for e in (-1, 1): m.tube([Pn(e*1.03, -1.12), Pn(e*1.03, 1.12)], .09, 'CDB98A', 9); [ball(m, Pn(e*1.03, v), .10, GOLD, 7, 'metal') for v in (-1.18, 1.18)]
    draw(lambda pts, col, r=.022, k='main': m.tube([Pn(u, v, .02) for u, v in pts], r, col, 5, k), lambda u, v, r, col, k='main': ball(m, Pn(u, v, .02), r, col, 6, k))
def mapart(L, D): L([(-.8, -.5), (-.5, -.1), (-.6, .3), (-.2, .6)], '5A8AA8', .035); L([(-.1, -.7), (.1, -.3), (.5, -.2), (.8, .1)], '8A6A3A', .02); [L([(x-.10, y-.08), (x, y+.14), (x+.10, y-.08)], '6A5236', .020) for x, y in ((.1, .4), (.32, .5), (.55, .42))]; [L(p, 'C8302A', .035) for p in ([(.2, -.10), (.42, .16)], [(.2, .16), (.42, -.10)])]; [D(u, v, .045, 'FFB020', 'glow') for u, v in ((-.35, .1), (-.2, -.35), (.62, -.5), (.65, .1))]
if want('seekmap'): icon('seekmap', [fit(mk(lambda m: sheet(m, mapart)), (.28, .16, .12), 1.90)], '10182A', '3E6A8A', burst(0, 0, 'FFC860', 9, .2, 1.3, 4)*.4)
def tablet(rune, col):
    def f(m): R = lambda y, r: [V((r*math.sin(i*PI/3), y, r*math.cos(i*PI/3))) for i in range(6)]; m.loft([R(.18, .86), R(.10, .96), R(-.10, .96), R(-.18, .84), R(-.12, .74)][::-1], lambda i, j: tint(('6A7488', '8894A8', '545E72')[(i+j) % 3], .06), 'main', smooth=False); m.poly([V((.75*math.sin(i*PI/3), -.12, .75*math.cos(i*PI/3))) for i in range(6)][::-1], '3A4256'); m.poly([V((.75*math.sin(i*PI/3), -.12, .75*math.cos(i*PI/3))) for i in range(6)], '3A4256'); [m.tube([V((u, -.16, v)) for u, v in L], .05, col, 6, 'glow') for L in rune]; [box(m, T0, (.88*math.sin(a), -.15, .88*math.cos(a)), (.14, .10, .14), GOLD, .02, k='metal') for a in (i*PI/3 for i in range(6))]
    return f
if want('glyph_charge'): icon('glyph_charge', [fit(mk(tablet([[(-.42, -.30), (.05, .0), (-.42, .30)], [(-.05, -.30), (.42, .0), (-.05, .30)]], 'FFB040')), (.18, .12, .25), 1.72)], '1C0E06', '8A4A18', streak('FFB050', .1, .6), rim=(1, .6, .3))
if want('glyph_recall'): icon('glyph_recall', [fit(mk(tablet([[(-.40, -.05), (0, .36), (.40, -.05)], [(-.26, .02), (-.26, -.36), (.26, -.36), (.26, .02)], [(0, -.36), (0, -.08)]], '60C8FF')), (.18, -.12, -.2), 1.72)], '081426', '2C5C9A', swirl('70D0FF', 1.3, .10, 3, .8), rim=(.6, .8, 1))
# ── 七個專業 ──
if want('p_mine'): icon('p_mine', [fit(got('pick'), (.1, -.62, .2), 1.80, (-.02, .10)), fit(mk(ore(('C8713A', 'F0A860', 'A85A30'))), (.1, 0, .2), .95, (.34, -.52))], *W_)
if want('p_herb'): icon('p_herb', [fit(got('sickle'), (.1, .35, -.15), 1.70, (-.12, .06)), fit(got('frostleaf'), (.7, 0, 0), 1.10, (.32, -.42))], '0E2010', '4A7A38', rim=(.8, 1, .6))
if want('p_fish'): icon('p_fish', [fit(got('rod'), (.0, .75, 0), 2.0, (-.12, .12)), fit(mk(fish(('6F9CC8', 'DCE8F4', 'FFFFFF'), 1.0, '86A8CC')), (0, -.35, .2), 1.45, (.18, -.34))], '08202E', '2E7490', rim=(.6, .9, 1))
def gears(m):
    for (x, y, z, r, n, c) in ((-.30, 0, .10, .62, 11, GOLD2), (.52, -.1, -.42, .38, 8, STEEL3)): T = frame((x, y, z), 0, PI/2) @ frame((0, 0, 0), .2); lathe(m, T, ((-.10, r*.80), (.10, r*.80)), c, n*2, 'metal'); [box(m, T @ frame((0, 0, 0), i*P2/n), (r*.90, 0, 0), (r*.28, r*.28, .20), c, .02, k='metal') for i in range(n)]; lathe(m, T, ((-.16, r*.30), (.16, r*.30)), IRON2, 8, 'metal'); [box(m, T @ frame((0, 0, 0), i*P2/5), (r*.52, 0, .11), (r*.36, r*.12, .05), IRON2, 0, k='metal') for i in range(5)]
if want('p_eng'): icon('p_eng', [fit(mk(gears), (.12, .0, .25), 1.86)], '1A1410', '6E5230')
if want('p_alch'): icon('p_alch', [fit(mk(flask('48D078', 2)), (.15, -.18, .1), 1.70, (-.15, .05)), fit(mk(flask('B060E8', 0)), (.15, .2, .1), .95, (.50, -.48))], '0A1C12', '2E7A4A', rim=(.6, 1, .7))
def bigcry(m): R = lambda z, r: [V((r*math.cos(i*PI/3), r*math.sin(i*PI/3), z)) for i in range(6)]; m.loft([R(-1, .03), R(-.3, .42), R(.35, .46), R(1, .03)], lambda i, j: tint(('B48CFF', 'E4D4FF', '8A5AF0', 'F4ECFF')[(i*2+j) % 4], .05), 'metal', smooth=False); [m.loft([[V((x, 0, z))+V((q*.13*math.cos(k*PI/2), q*.13*math.sin(k*PI/2), h)) for k in range(4)] for h, q in ((-.26, .1), (0, 1), (.26, .1))], 'D0B0FF', 'glow', smooth=False) for x, z in ((-.72, .35), (.74, -.10), (-.60, -.55))]
if want('p_ench'): icon('p_ench', [fit(mk(bigcry), (.15, .12, .2), 1.80)], '140A30', '5A3AB0', swirl('B080FF', 1.5, .09, 3, .9), rim=(.7, .5, 1))
def note(L, D): [L([(-.7, .55-.26*i), (.55-.3*(i % 2), .55-.26*i)], '5A4632', .018) for i in range(5)]; D(.55, -.62, .13, 'C8302A')
if want('p_scribe'): icon('p_scribe', [fit(mk(lambda m: sheet(m, note, .8, .8)), (.25, -.12, -.1), 1.70, (-.05, -.08)), fit(mk(lambda m: quill(m, (0, -.6, 0))), (0, 0, 0), 1.15, (.32, .26))], '10182C', '3A5688')
