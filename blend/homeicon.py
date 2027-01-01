"""M4.5 自家屋子的四張圖標：房屋、休息、爐火餘溫、燉湯。從 hut.glb、furn.glb 切出模型再打底色；湯碗自己做。參數 fast 只算一半取樣"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from detail import *
from iconkit import *
def load(name):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(GLB, name+'.glb')); o = next(o for o in bpy.data.objects if o not in old and o.type == 'MESH'); o.hide_render = True; me = o.data; mw = o.matrix_world; co = [mw @ v.co for v in me.vertices]; by = {}
    for p in me.polygons: by.setdefault(round(co[p.vertices[0]].x/100), []).append(p)
    return me, co, by, json.load(open(os.path.join(DEMO, 'data', name+'.json')))['order']
def cut(src, names):
    me, co, by, order = src; mp = {}; F_ = []; ps = []
    for k in names:
        for p in by[order.index(k)]: F_.append([mp.setdefault((k, j), len(mp)) for j in p.vertices]); ps.append(p)
    vs = [None]*len(mp)
    for (k, j), i in mp.items(): vs[i] = co[j]-V((100*order.index(k), 0, 0))
    n = bpy.data.meshes.new('g'); n.from_pydata(vs, [], F_); [n.materials.append(q.copy()) for q in me.materials]; ca = n.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER'); sc = me.color_attributes[0]; q = 0
    for a, b in zip(n.polygons, ps):
        a.material_index = b.material_index; a.use_smooth = b.use_smooth
        for li in b.loop_indices: ca.data[q].color = sc.data[li].color if sc.domain == 'CORNER' else sc.data[me.loops[li].vertex_index].color; q += 1
    o = bpy.data.objects.new('g', n); s.collection.objects.link(o); return o
def turn(o, yaw, tip=20):
    R = Euler((math.radians(tip), 0, 0)).to_matrix() @ Euler((0, 0, math.radians(yaw))).to_matrix()
    for v in o.data.vertices: v.co = R @ v.co
    o.data.update(); return o
def out144(k): f = os.path.join(UI, k+'.webp'); im = bpy.data.images.load(f, check_existing=False); im.scale(144, 144); im.filepath_raw = f; im.file_format = 'WEBP'; im.save(quality=86); bpy.data.images.remove(im)
def icon(k, o, c0, c1, back=None, front=None, rim=(1, .6, .3)): sub, al = render([o], rim=rim); comp(k, sub, al, c0, c1, back, front); out144(k)
H = load('hut'); icon('b_home', fit(turn(cut(H, ['hut']), 28), (0, 0, 0), 1.86), '0E1830', '4A70B0', streak('FFB050', .3, .25), rim=(1, .62, .3))
U = load('furn'); icon('rest', fit(turn(cut(U, ['bed_oak']), 32), (0, 0, 0), 1.7, (0, -.1)), '0C1030', '4A50A0', burst(.45, .5, 'A8C0FF', 9, .1, .9), rim=(.6, .75, 1))
icon('warm', fit(turn(cut(U, ['hearth2']), 18, 10), (0, 0, 0), 1.7), '2A0E04', 'B0561A', burst(0, -.3, 'FF9030', 13, .16, 1.4), rim=(1, .5, .15))
def bowl(m):
    T = frame((0, 0, 0)); n = 16; ring = lambda r, z: [V((math.cos(i*2*PI/n)*r, math.sin(i*2*PI/n)*r, z)) for i in range(n)]
    m.loft([ring(r, z) for z, r in ((-.62, .42), (-.55, .46), (-.48, .40), (-.30, .74), (.02, .98), (.16, 1.02), (.18, .94), (.02, .88))], lambda i, j: tint(('7A4A24', '8A5630', '5E3818')[(i+j) % 3], .05), 'wood', cap=(1, 0)); m.poly(ring(.90, .06), tint('C07028', .03))
    q = random.Random(4)
    for i in range(16): a, r = q.uniform(0, 6.28), q.uniform(.05, .72); T = frame((math.cos(a)*r, math.sin(a)*r, .09), q.uniform(0, 3), q.uniform(-.5, .5)); c = ('E8842A', 'D8C070', '6FA83A', 'E8E0D0', 'B0522A')[i % 5]; w = q.uniform(.09, .17); m.loft([[T @ V((math.cos(j*PI/3)*w*k, math.sin(j*PI/3)*w*k, z)) for j in range(6)] for z, k in ((-.06, .8), (.03, 1), (.09, .55))], lambda i, j: tint(c, .06), 'main', cap=(0, 1))
st = np.zeros((S, S), np.float32)
for x0, ph in ((-.36, 0), (.02, 2), (.38, 4)): st += np.clip(1-np.abs(X-x0-.09*np.sin(Y*7+ph))/.085, 0, 1)*np.clip((Y-.12)*3, 0, 1)*np.clip((.92-Y)*2.2, 0, 1)
o = mk(bowl); icon('stew', fit(turn(o, 12, 38), (0, 0, 0), 1.72, (0, -.22)), '20120A', '8A5426', None, (st*(.35+.6*brush(.4, 2, 9)))[..., None]*C('FFF0D8')*.55, rim=(1, .6, .25))
