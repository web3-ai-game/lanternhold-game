"""居民：把主角模型減面成近、遠兩份，畫法與貼圖都沿用主角。每個零件記一個編號（頂點色 R），讓畫面端按人藏起鬍子、頭髮、肩甲、披風、武器。
0 盔甲 1 頭髮 2 鬍子 3 肩甲 4 披風 5 錘 6 盾 7 毛領 8 頭臉；衣服在 wear.py：9 褲靴 10 上衣 11 長袍 12 圍裙 13 厚外套 16 扁帽 17 毛帽 18 長髮 19 掃帚 20 木箱 21 手槌 22 湯杓。用法：./run.sh folk"""
import bpy, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh, slim, pack, wear
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, 'glb', 'folk.glb')
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.join(H, 'glb', 'warrior.glb'))
rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); src = max((o for o in bpy.data.objects if o.type == 'MESH' and o.vertex_groups), key=lambda o: len(o.data.vertices))
for o in list(bpy.data.objects):
    if o not in (rig, src): bpy.data.objects.remove(o)
bpy.context.view_layer.objects.active = src; src.select_set(True)
if src.data.has_custom_normals: bpy.ops.mesh.customdata_custom_splitnormals_clear()
bm = bmesh.new(); bm.from_mesh(src.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.00015); bm.to_mesh(src.data); bm.free()
names = [g.name for g in src.vertex_groups]
def islands(me):
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); seen = set(); L = []
    for v in bm.verts:
        if v.index in seen: continue
        st = [v]; seen.add(v.index); I = []
        while st:
            a = st.pop(); I.append(a.index)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b.index not in seen: seen.add(b.index); st.append(b)
        L.append(I)
    bm.free(); return L
def part(me, I):
    w = {}; lo = [9]*3; hi = [-9]*3
    for i in I:
        v = me.vertices[i]
        for g in v.groups: w[names[g.group]] = w.get(names[g.group], 0)+g.weight
        for k in range(3): lo[k] = min(lo[k], v.co[k]); hi[k] = max(hi[k], v.co[k])
    b = max(w, key=w.get)
    if b.startswith('cape'): return 4
    if b == 'hammer': return 5
    if b == 'shield': return 6
    if b in ('armL', 'armR') and hi[2] > 1.7: return 3
    if b in ('head', 'neck'): return 8 if len(I) < 900 else 1 if hi[2] > 1.825 else 2 if hi[2] < 1.7 else 8      # Blender 的 Z 是高
    if b == 'chest' and hi[2] > 1.5: return 7
    return 0
me = src.data; tag = [0]*len(me.vertices); cnt = {}
for I in islands(me):
    p = part(me, I); cnt[p] = cnt.get(p, 0)+len(I)
    for i in I: tag[i] = p
print('EXPORT- 零件頂點', cnt); extra = wear.build(rig, [u.name for u in me.uv_layers])
def cut(name, quota, thin=1):
    """每種零件各自減到指定面數，再接回一塊"""
    L = []
    for p, n in quota.items():
        o = src.copy(); o.data = src.data.copy(); bpy.context.collection.objects.link(o); bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[v for v in bm.verts if tag[v.index] != p], context='VERTS'); bmesh.ops.triangulate(bm, faces=bm.faces); f = len(bm.faces); bm.to_mesh(o.data); bm.free()
        for m in list(o.modifiers): o.modifiers.remove(m)
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        if f > n: d = o.modifiers.new('d', 'DECIMATE'); d.ratio = n/f; d.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier='d')
        for q in list(o.data.color_attributes): o.data.color_attributes.remove(q)
        c = o.data.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); [setattr(q, 'color', (p*8/255, 0, 1, 1)) for q in c.data]; o.data.color_attributes.active_color = c; o.data.color_attributes.render_color_index = 0; L.append(o)
    for e in extra.values():
        o = e.copy(); o.data = e.data.copy(); bpy.context.collection.objects.link(o); L.append(o)
        if thin < 1: bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; d = o.modifiers.new('d', 'DECIMATE'); d.ratio = thin; d.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier='d')
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.join(); o = L[0]; o.name = o.data.name = name; bpy.ops.object.shade_smooth_by_angle(angle=.9)
    for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
    o.data.materials.clear(); m = bpy.data.materials.new(name); o.data.materials.append(m); a = o.modifiers.new('a', 'ARMATURE'); a.object = rig; o.parent = rig; print('EXPORT-', name, len(o.data.vertices), '點', len(o.data.polygons), '面'); return o
A = cut('near', {0: 4200, 8: 1500, 1: 620, 2: 420, 3: 1500, 4: 420, 5: 640, 6: 420, 7: 380}); B = cut('far', {0: 800, 8: 200, 1: 90, 2: 60, 3: 220, 4: 90, 5: 110, 6: 70, 7: 60}, .3); bpy.data.objects.remove(src); [bpy.data.objects.remove(o) for o in extra.values()]
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in (rig, A, B)]
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', use_selection=True, export_apply=False, export_animations=False, export_materials='EXPORT', export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_yup=True)
slim.slim(OUT); pack.pack('folk')
