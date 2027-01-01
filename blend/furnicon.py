"""M4.5 家具圖標：從 furn.glb 切出每一件，轉成斜俯角渲染，縮到 144。參數 fast 只算一半取樣；後面可接要重算的名字"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from iconkit import *
ONLY = [a for a in sys.argv[sys.argv.index('--')+1:] if a != 'fast'] if '--' in sys.argv else []; IT = json.load(open(os.path.join(DEMO, 'data', 'home.json')))['items']; ORD = json.load(open(os.path.join(DEMO, 'data', 'furn.json')))['order']
bpy.ops.import_scene.gltf(filepath=os.path.join(GLB, 'furn.glb')); src = next(o for o in bpy.data.objects if o.type == 'MESH' and len(o.data.polygons) > 5000); src.hide_render = True; me = src.data; mw = src.matrix_world; co = [mw @ v.co for v in me.vertices]; sc = me.color_attributes[0]; by = {}
for p in me.polygons: by.setdefault(round(co[p.vertices[0]].x/100), []).append(p)
def got(i):
    mp = {}; F_ = [[mp.setdefault(j, len(mp)) for j in p.vertices] for p in by[i]]; vs = [None]*len(mp)
    for j, k in mp.items(): vs[k] = co[j]-V((100*i, 0, 0))
    n = bpy.data.meshes.new('g'); n.from_pydata(vs, [], F_); [n.materials.append(q.copy()) for q in me.materials]; ca = n.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER'); q = 0
    for a, b in zip(n.polygons, by[i]):
        a.material_index = b.material_index; a.use_smooth = b.use_smooth
        for li in b.loop_indices: ca.data[q].color = sc.data[li].color if sc.domain == 'CORNER' else sc.data[me.loops[li].vertex_index].color; q += 1
    o = bpy.data.objects.new('g', n); s.collection.objects.link(o); return o
BG = {'hearth': ('2A1810', '8A5A2E'), 'royal': ('141A38', '3E5AA0'), 'scholar': ('10242A', '3A7078'), 'lantern': ('2C1C08', 'A8742A'), 'hunt': ('1C1E26', '6A6250'), 'garden': ('10241A', '3E7050'), 'craft': ('201A14', '7A6A50'), 'deep': ('1A1430', '5A4A9A')}
for i, k in enumerate(ORD):
    if ONLY and k not in ONLY: continue
    at_ = IT[k]['at']; o = got(i); w, d = IT[k]['w'], IT[k]['d']; flat = k.startswith('rug')
    R = Euler((math.radians(60 if flat else 10 if at_ in ('wall', 'ceil') else 24), 0, 0)).to_matrix() @ Euler((0, 0, math.radians(0 if at_ == 'wall' or k == 'rug_long' else 28))).to_matrix()
    for v in o.data.vertices: v.co = R @ v.co
    o.data.update(); fit(o, (0, 0, 0), 1.72); sub, al = render([o], rim=(1, .62, .3)); c = BG[IT[k]['set']]; comp('m_'+k, sub, al, c[0], c[1]); f = os.path.join(UI, 'm_'+k+'.webp'); im = bpy.data.images.load(f, check_existing=False); im.scale(144, 144); im.filepath_raw = f; im.file_format = 'WEBP'; im.save(quality=86); bpy.data.images.remove(im)
