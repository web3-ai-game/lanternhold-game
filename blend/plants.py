"""植物：雪松（三種）、雪地草、小灌木。原點在根部"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
random.seed(21); reset(); objs = []; PINE = ('1E4A40', '2A6350', '3A7C5E', '529670')
def cards(name, items, trunk=None, core=None):
    """一張張枝葉卡片。items：(根部, 向外方向, 長, 寬, 下垂, 段數, 貼圖左右半, 明暗)。法線取整棵的外形方向，受光柔順；葉片貼圖在 web/assets/pine.webp"""
    P, F, U, C_, N_ = [], [], [], [], []
    for o, d, L, w, dr, seg, half, sh, up in items:
        o, d = V(o), V(d); s_ = V((-d.y, d.x, 0)).normalized(); n0 = len(P)
        for i in range(seg+1):
            t = i/seg; p = o+d*(L*t)+V((0, 0, up*L*math.sin(t*PI)*.5-dr*L*t**1.8))
            for j, e in enumerate((-1, 0, 1)): P.append(p+s_*(e*w/2)-V((0, 0, abs(e)*w*.16))); U.append(((.25+e*.245 if half == 0 else .75+e*.245), .01+.98*t)); k = sh*(.62+.50*t); C_.append((k, k, k)); N_.append((V((p.x, p.y, 0)).normalized()*.75+s_*e*.30+V((0, 0, .60))).normalized())
        for i in range(seg):
            for j in range(2): a = n0+i*3+j; F.append((a, a+1, a+4, a+3))
    me = bpy.data.meshes.new(name+'_l'); me.from_pydata(P, [], F); me.materials.append(kind('leaf')); uv = me.uv_layers.new(name='UVMap'); ca = me.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER')
    for i, l in enumerate(me.loops): uv.data[i].uv = U[l.vertex_index]; ca.data[i].color = (*C_[l.vertex_index], 0)
    me.shade_smooth(); me.normals_split_custom_set_from_vertices([tuple(x) for x in N_]); lf = bpy.data.objects.new(name+'_l', me); bpy.context.scene.collection.objects.link(lf); t = Mesh(name); trunk and trunk(t); core and core(t); tk = t.done(); active(tk); lf.select_set(True); bpy.ops.object.join(); tk.name = name; objs.append(tk)
def pine(name, H, R, tiers, seg=11, cs=3, lean=0):
    """雪松：一輪一輪的枝，由下往上變短變翹；樹心用深色圓錐擋光"""
    it = []; fk = 1.7 if cs == 1 else 1
    for q in range(tiers):
        u = q/(tiers-1); z = H*(.12+.80*u**.88); r = R*((1-u)**.86*.95+.13); n = max(4, int(seg*(1-u*.52)+.5)); of = rnd(0, 1)
        for j in range(n): a = 2*PI*(j+of)/n+rnd(-.14, .14); d = V((math.cos(a), math.sin(a), 0)); L = r*rnd(.86, 1.16); it.append((V((lean*u, 0, z+rnd(-.10, .10)*H/tiers))+d*.04, d, L, L*rnd(.78, .95)+.14, .42*(1-u*.9)+rnd(-.05, .05), cs, 0, rnd(.86, 1.14)*(.80+.34*u), .30))
    for j in range(4): a = j*PI/2+.4; it.append((V((lean, 0, H*.905)), V((math.cos(a)*.34, math.sin(a)*.34, .94)), H*.115, H*.060, 0, 1, 0, .74, 0))
    cards(name, it, lambda t: t.loft([ring((.05*math.sin(z*2)+lean*z, 0, z*H*.94), r, r, 8) for z, r in ((-.05, .20*R), (.03, .13*R), (.16, .085*R), (.5, .06*R), (1, .015))], lambda i, j: tint(WOOD[j % 3], .1, .8), 'wood', cap=(0, 0), smooth=True), lambda t: t.loft([ring((lean*z, 0, H*z), r, r, 7) for z, r in ((.12, R*.24*fk), (.16, R*.34*fk), (.5, R*.17*fk), (.80+.12*(fk > 1), .02))], '1C4034', cap=(1, 0), smooth=True))
pine('pine_a', 9.0, 2.75, 15, 11, 3); pine('pine_b', 6.6, 2.2, 13, 10, 3, .15); pine('pine_far', 9.9, 2.65, 10, 7, 1)
pine('bush', 1.15, .78, 6, 9, 2)
t = Mesh('tuft')
for i in range(8):
    a = i*2*PI/8+rnd(-.3, .3); L = rnd(.22, .46); d = V((math.cos(a), math.sin(a), 0)); s = V((-d.y, d.x, 0))*.030; c = tint(('B79A5E', '9C8A55', '7E8A58')[i % 3], .1); k0 = tuple(x*.5 for x in c); m1 = d*(.05+L*.22)+V((0, 0, L*.62)); n = t.pts([d*.04-s, d*.04+s, m1+s*.8, m1-s*.8, d*(.05+L*.62)+V((0, 0, L))]); t.face([n, n+1, n+2, n+3], k0, [(0, 0), (.05, 0), (.05, .2), (0, .2)]); t.face([n+3, n+2, n+4], c, [(0, .2), (.05, .2), (.02, .4)])
objs.append(t.done()); out(objs, 'plants')
