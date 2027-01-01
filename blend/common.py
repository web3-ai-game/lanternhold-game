"""共用：Blender 5.3 建模、貼磚 UV、Cycles 光照烘焙、GLB 匯出。座標 +Y 前 / +Z 上（匯出後 = three 的 -Z 前 / +Y 上）"""
import bpy, bmesh, math, random, os, sys, numpy as np
from mathutils import Vector as V, Matrix as M, noise as N, Euler
PI = math.pi
HERE = os.path.dirname(os.path.abspath(__file__)); DEMO = os.path.join(HERE, '..', 'web'); OUT = os.path.join(DEMO, 'assets'); GLB = os.path.join(HERE, 'glb'); os.makedirs(OUT, exist_ok=True)      # OUT 是上線的成品，GLB 是封裝前的模型原檔
SCALE = 2.0      # 烘焙貼圖存的是 亮度/SCALE

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
    for d in p.devices: d.use = d.type == 'METAL'
    s.cycles.device = 'GPU'; s.world = bpy.data.worlds.new('w'); return s
def world(col, k=1):
    w = bpy.context.scene.world; w.use_nodes = True; nt = w.node_tree; b = nt.nodes.get('Background') or nt.nodes.new('ShaderNodeBackground')
    o = next((n for n in nt.nodes if n.type == 'OUTPUT_WORLD'), None) or nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(b.outputs[0], o.inputs[0]); b.inputs[0].default_value = (*col, 1); b.inputs[1].default_value = k
def lin(h): return tuple((lambda c: c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4)(int(h[i:i+2], 16)/255) for i in (0, 2, 4))

MATS = {}
def mat(tile, tint, dirt=.5, rough=.8, metal=0, emit=0):
    """名字就是給瀏覽器的規格：tile|tint|rough|metal|emit"""
    k = f'{tile}|{tint}|{rough}|{metal}|{emit}'
    if k in MATS: return MATS[k]
    m = MATS[k] = bpy.data.materials.new(k); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); n = lambda t: nt.nodes.new('ShaderNode'+t); L = nt.links.new
    out = n('OutputMaterial'); c = lin(tint)
    if emit: e = n('Emission'); e.inputs[0].default_value = (*c, 1); e.inputs[1].default_value = emit; L(e.outputs[0], out.inputs[0]); return m
    b = n('BsdfPrincipled'); L(b.outputs[0], out.inputs[0]); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = 0
    g = n('NewGeometry'); a = n('TexNoise'); a.inputs['Scale'].default_value = .30; a.inputs['Detail'].default_value = 10; a.inputs['Roughness'].default_value = .60; L(g.outputs['Position'], a.inputs['Vector'])
    mp = n('Mapping'); mp.inputs['Scale'].default_value = (2.6, 2.6, .16); L(g.outputs['Position'], mp.inputs[0]); s = n('TexNoise'); s.inputs['Scale'].default_value = 1; s.inputs['Detail'].default_value = 6; L(mp.outputs[0], s.inputs['Vector'])
    ao = n('AmbientOcclusion'); ao.inputs['Distance'].default_value = .5; ao.samples = 8
    def ramp(v, lo, hi, x, y):
        r = n('MapRange'); r.interpolation_type = 'SMOOTHSTEP'; L(v, r.inputs[0]); r.inputs[1].default_value = lo; r.inputs[2].default_value = hi; r.inputs[3].default_value = x; r.inputs[4].default_value = y; return r.outputs[0]
    def mul(p, q): r = n('Math'); r.operation = 'MULTIPLY'; L(p, r.inputs[0]); L(q, r.inputs[1]); return r.outputs[0]
    f = mul(mul(ramp(a.outputs[0], .40, .74, 1, 1-dirt*.8), ramp(s.outputs[0], .54, .72, 1, 1-dirt*.7)), ramp(ao.outputs['AO'], .2, .95, 1-dirt*.7, 1))
    mx = n('Mix'); mx.data_type = 'RGBA'; L(f, mx.inputs[0]); mx.inputs[6].default_value = (c[0]*.26, c[1]*.19, c[2]*.13, 1); mx.inputs[7].default_value = (*c, 1); L(mx.outputs[2], b.inputs['Base Color']); return m

class Part:
    """一個物件：往裡面丟幾何"""
    def __init__(s, name): s.name = name; s.bm = bmesh.new(); s.mats = []
    def mi(s, m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def add(s, verts, faces, m, smooth=False):
        i = s.mi(m); vs = [s.bm.verts.new(v) for v in verts]
        for f in faces:
            try: q = s.bm.faces.new([vs[k] for k in f]); q.material_index = i; q.smooth = smooth
            except ValueError: pass
        return vs
    def box(s, c, d, m, r=(0, 0, 0), b=.012, jit=0):
        t = bmesh.new(); bmesh.ops.create_cube(t, size=1)
        for v in t.verts: v.co = V((v.co.x*d[0], v.co.y*d[1], v.co.z*d[2]))+V([random.uniform(-jit, jit) for _ in 'xyz'])
        if b: bmesh.ops.bevel(t, geom=t.edges[:], offset=min(b, min(d)*.4), segments=1, affect='EDGES')
        s.merge(t, M.Translation(c) @ Euler(r).to_matrix().to_4x4(), m)
    def merge(s, t, mx, m, smooth=False):
        t.verts.ensure_lookup_table(); t.verts.index_update(); s.add([mx @ v.co for v in t.verts], [[v.index for v in f.verts] for f in t.faces], m, smooth); t.free()
    def tube(s, pts, rad, m, seg=10, cap=True, smooth=True):
        pts = [V(p) for p in pts]; rad = rad if hasattr(rad, '__len__') else [rad]*len(pts); vs = []; fs = []; u = None
        for i, p in enumerate(pts):
            t = (pts[min(i+1, len(pts)-1)]-pts[max(i-1, 0)]).normalized(); u = (t.orthogonal() if u is None else u-t*u.dot(t)).normalized(); w = t.cross(u)
            vs += [p+(u*math.cos(a)+w*math.sin(a))*rad[i] for a in (k*2*PI/seg for k in range(seg))]
        for i in range(len(pts)-1): fs += [[i*seg+k, i*seg+(k+1) % seg, (i+1)*seg+(k+1) % seg, (i+1)*seg+k] for k in range(seg)]
        if cap: fs += [list(range(seg))[::-1], [(len(pts)-1)*seg+k for k in range(seg)]]
        s.add(vs, fs, m, smooth)
    def done(s, uvs=True, tile=2.0):
        s.bm.normal_update(); me = bpy.data.meshes.new(s.name); s.bm.to_mesh(me); s.bm.free(); [me.materials.append(m) for m in s.mats]
        o = bpy.data.objects.new(s.name, me); bpy.context.scene.collection.objects.link(o)
        if uvs: boxuv(o, tile)
        return o
def boxuv(o, tile=2.0):
    me = o.data; l = me.uv_layers.new(name='UVMap'); mw = o.matrix_world
    for f in me.polygons:
        n = f.normal; a = max(range(3), key=lambda i: abs(n[i])); 
        for li in f.loop_indices:
            p = mw @ me.vertices[me.loops[li].vertex_index].co; l.data[li].uv = ((p.y, p.z), (p.x, p.z), (p.x, p.y))[a][0]/tile, ((p.y, p.z), (p.x, p.z), (p.x, p.y))[a][1]/tile
def active(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
def lightmap(o, name, res=1024, samples=96, margin=6):
    """把 Cycles 的完整光照（含間接光、髒污）烘到第二組 UV"""
    active(o); me = o.data; l = me.uv_layers.new(name='LM'); me.uv_layers.active = l; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=.0025, area_weight=0); bpy.ops.object.mode_set(mode='OBJECT')
    im = bpy.data.images.new(name, res, res, float_buffer=True, alpha=False)
    for m in me.materials:
        t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; t.name = 'BAKE'; m.node_tree.nodes.active = t
    s = bpy.context.scene; s.cycles.samples = samples; s.cycles.use_denoising = False; s.render.bake.margin = margin
    bpy.ops.object.bake(type='COMBINED', pass_filter={'DIRECT', 'INDIRECT', 'DIFFUSE', 'EMIT'}, uv_layer='LM')
    a = np.array(im.pixels[:], np.float32).reshape(res, res, 4)[:, :, :3]; a = denoise(a, name, res); save(a/SCALE, os.path.join(OUT, name+'.webp'))
    for m in me.materials: m.node_tree.nodes.remove(m.node_tree.nodes['BAKE'])
    print('EXPORT- bake', name, 'mean', a.mean(axis=(0, 1)).round(3))
def denoise(a, name, res):   # 3x3 中值濾掉烘焙雪花點
    p = np.pad(a, ((1, 1), (1, 1), (0, 0)), 'edge'); st = np.stack([p[i:i+res, j:j+res] for i in range(3) for j in range(3)]); return np.median(st, axis=0)*.7+a.clip(0, np.max(st[[1, 3, 5, 7]], axis=0))*.3
def save(a, path, srgb=True, q=88):
    a = np.clip(a, 0, 1); a = np.where(a <= .0031308, a*12.92, 1.055*np.power(np.maximum(a, 1e-6), 1/2.4)-.055) if srgb else a
    h, w = a.shape[:2]; im = bpy.data.images.new('s', w, h, alpha=False); im.colorspace_settings.name = 'Non-Color'; im.pixels = np.dstack([a, np.ones((h, w), np.float32)]).astype(np.float32).ravel()
    im.filepath_raw = path; im.file_format = 'WEBP' if path.endswith('webp') else 'PNG'; im.save(quality=q) if path.endswith('webp') else im.save(); bpy.data.images.remove(im)
def export(objs, name, anim=False):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.gltf(filepath=os.path.join(GLB, name+'.glb'), export_format='GLB', use_selection=True, export_apply=not anim, export_animations=anim, export_yup=True, export_tangents=False, **({'export_animation_mode': 'ACTIONS'} if anim else {}))
    print('EXPORT-', name, os.path.getsize(os.path.join(GLB, name+'.glb'))//1024, 'KB', sum(len(o.data.polygons) for o in objs if o.type == 'MESH'), 'faces')
def shot(path, cam, tgt, w=900, h=900, lens=50, samples=48):
    s = bpy.context.scene; c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(c); c.location = cam; c.rotation_euler = (V(tgt)-V(cam)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = lens; s.camera = c
    s.render.resolution_x, s.render.resolution_y, s.cycles.samples, s.cycles.use_denoising = w, h, samples, True; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.render.filepath = path; bpy.ops.render.render(write_still=True); print('EXPORT- shot', path)
