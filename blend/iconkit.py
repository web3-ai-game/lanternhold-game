"""圖標共用工具：自己的模型 → 固定三點燈渲染 → 底色、氣勁、筆刷濾鏡後製。參數 fast 只算一半取樣"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
random.seed(2); S = 256; UI = os.path.join(OUT, 'ui'); os.makedirs(UI, exist_ok=True); s = reset(); s.render.film_transparent = True; s.cycles.samples = 24 if FAST else 64; s.cycles.use_denoising = True; s.view_settings.view_transform = 'Standard'; s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_mode = 'RGBA'
Yg, Xg = np.mgrid[0:S, 0:S].astype(np.float32); X, Y = (Xg-S/2+.5)/(S/2), (Yg-S/2+.5)/(S/2); Rr, An = np.hypot(X, Y), np.arctan2(Y, X)
_b = bpy.data.images.load(os.path.join(OUT, 'brush.webp')); BR = np.array(_b.pixels[:], np.float32).reshape(1024, 1024, 4)[:, :, :3]
def brush(ang=.6, sc=2.2, off=0): c, q = math.cos(ang), math.sin(ang); u = ((X*c+Y*q)*S*sc/2+off).astype(int) % 1024; v = ((-X*q+Y*c)*S*sc/2+off*2).astype(int) % 1024; return BR[v, u, 0]
def shader(o, em=0):
    for m in o.data.materials:
        m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new; out_ = nt.nodes.new('ShaderNodeOutputMaterial')
        if m.name.split('.')[0] == 'paint':
            t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(OUT, 'warrior_paint.webp'), check_existing=True); b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = .5; b.inputs['Specular IOR Level'].default_value = .25; e = nt.nodes.new('ShaderNodeEmission'); e.inputs[1].default_value = .38; ad = nt.nodes.new('ShaderNodeAddShader'); L(t.outputs[0], b.inputs['Base Color']); L(t.outputs[0], e.inputs[0]); L(b.outputs[0], ad.inputs[0]); L(e.outputs[0], ad.inputs[1]); L(ad.outputs[0], out_.inputs[0]); continue
        a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = o.data.color_attributes[0].name; k = m.name.split('.')[0]
        if k in ('glow', 'flame', 'lampglow'): e = nt.nodes.new('ShaderNodeEmission'); e.inputs[1].default_value = 1.6; L(a.outputs[0], e.inputs[0]); L(e.outputs[0], out_.inputs[0]); continue
        b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Metallic'].default_value = .55 if k == 'metal' else 0; b.inputs['Roughness'].default_value = .34 if k == 'metal' else .62; L(a.outputs[0], b.inputs['Base Color']); L(b.outputs[0], out_.inputs[0])
def light(p, col, e, size=2.5): d = bpy.data.lights.new('l', 'AREA'); d.energy = e; d.color = col; d.size = size; o = bpy.data.objects.new('l', d); s.collection.objects.link(o); o.location = p; o.rotation_euler = (-V(p)).to_track_quat('-Z', 'Y').to_euler(); return o
light((-3, -4, 5), (1, .93, .80), 620); light((0, -6, -1), (.6, .7, 1), 110, 5); RIM = light((4, 3, -1.5), (1, .5, .2), 900, 2); world((.35, .40, .55), .45)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); cam.data.type = 'ORTHO'; cam.location = (0, -12, 0); cam.rotation_euler = (PI/2, 0, 0); s.camera = cam
_glb = {}
def part(name, groups):
    """從角色 GLB 挑出綁在指定骨頭上的面，當圖標主體"""
    if name not in _glb: old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(GLB, name+'.glb')); _glb[name] = [o for o in bpy.data.objects if o not in old]; [setattr(o, 'hide_render', True) for o in _glb[name]]
    src = max((o for o in _glb[name] if o.type == 'MESH' and o.vertex_groups), key=lambda o: len(o.data.polygons)); me = src.data; nm = {g.index: g.name for g in src.vertex_groups}; keep = [any(nm[g.group] in groups and g.weight > .4 for g in v.groups) for v in me.vertices]; f = [p for p in me.polygons if all(keep[i] for i in p.vertices)]
    n = bpy.data.meshes.new('p'); mp = {}; vs = []; F_ = []
    for p in f: F_.append([mp.setdefault(i, len(mp)) for i in p.vertices])
    vs = [None]*len(mp); mw = src.matrix_world
    for i, k in mp.items(): vs[k] = mw @ me.vertices[i].co
    n.from_pydata(vs, [], F_); [n.materials.append(m.copy()) for m in me.materials]; ca = n.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER'); sc = me.color_attributes[0] if me.color_attributes else None; su = me.uv_layers[0].data; nu = n.uv_layers.new(name='UVMap').data; q = 0
    for a, b in zip(n.polygons, f):
        a.material_index = b.material_index; a.use_smooth = b.use_smooth
        for li in b.loop_indices:
            nu[q].uv = su[li].uv; ca.data[q].color = (1, 1, 1, 1) if sc is None else sc.data[li].color if sc.domain == 'CORNER' else sc.data[me.loops[li].vertex_index].color; q += 1
    o = bpy.data.objects.new('p', n); s.collection.objects.link(o); return o
def fit(o, rot, size=2.0, at=(0, 0)):
    R = Euler(rot).to_matrix(); P_ = [R @ v.co for v in o.data.vertices]; lo = V([min(p[i] for p in P_) for i in range(3)]); hi = V([max(p[i] for p in P_) for i in range(3)]); k = size/max(hi.x-lo.x, hi.z-lo.z); c = (lo+hi)/2
    for v, p in zip(o.data.vertices, P_): v.co = (p-c)*k+V((at[0], 0, at[1]))
    o.data.update(); return o
def render(objs, w=S, h=S, scale=2.0, rim=(1, .5, .2)):
    [shader(o) for o in objs]; RIM.data.color = rim; cam.data.ortho_scale = scale*(w/h if w > h else 1); s.render.resolution_x, s.render.resolution_y = w, h; f = os.path.join(bpy.app.tempdir, 'i.exr'); s.render.filepath = f; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(f, check_existing=False); a = np.array(im.pixels[:], np.float32).reshape(h, w, 4); bpy.data.images.remove(im); [bpy.data.objects.remove(o) for o in objs]; al = a[:, :, 3:]; return np.clip(a[:, :, :3]/np.maximum(al, 1e-4), 0, 4), al
def kuwahara(a, r=3):
    """手繪感：每個像素取四個鄰角裡最平整那塊的平均"""
    p = np.pad(a, ((r+1, r), (r+1, r), (0, 0)), 'edge').astype(np.float64); L = p.mean(2); I = lambda q: q.cumsum(0).cumsum(1); C, L1, L2 = I(p), I(L), I(L*L); h, w = a.shape[:2]; n = (r+1)**2; best = np.full((h, w), 1e9); out_ = np.zeros_like(a)
    for dy in (0, r):
        for dx in (0, r):
            y0, x0 = np.arange(h)+dy, np.arange(w)+dx; y1, x1 = y0+r+1, x0+r+1; g = lambda q: q[np.ix_(np.minimum(y1, h+2*r), np.minimum(x1, w+2*r))]-q[np.ix_(y0, np.minimum(x1, w+2*r))]-q[np.ix_(np.minimum(y1, h+2*r), x0)]+q[np.ix_(y0, x0)]; m = g(C)/n; v = g(L2)/n-(g(L1)/n)**2; k = v < best; best = np.where(k, v, best); out_ = np.where(k[..., None], m, out_)
    return out_.astype(np.float32)
C = lambda h: np.array(lin(h), np.float32)
def comp(name, sub, al, c0, c1, back=None, front=None):
    """c0 深底、c1 光暈；back、front 是加光圖層"""
    g = np.clip(1.15-np.hypot(X+.12, Y-.12)*1.0, 0, 1)[..., None]; b = brush(.7, 2.0, 40)[..., None]; bg = C(c0)*(1-g)+C(c1)*g; bg = bg*(.55+.9*b); bg = bg+(back if back is not None else 0); sh = np.roll(np.roll(al, -9, 0), 9, 1); bg = bg*(1-.55*sh); lum = sub.mean(2, keepdims=True); sub = np.clip(lum+(sub-lum)*1.25, 0, 4)*(.82+.36*brush(.7, 2.6, 7)[..., None]); a = bg*(1-al)+sub*al*1.18
    if front is not None: a = a+front
    a = a*np.clip(1.30-(np.maximum(abs(X), abs(Y))**4)[..., None]*.75, 0, 1.12); a = kuwahara(np.clip(a, 0, 3), 2); bl = (np.roll(a, 1, 0)+np.roll(a, -1, 0)+np.roll(a, 1, 1)+np.roll(a, -1, 1))/4; a = np.clip(a+(a-bl)*.9, 0, 1); a = a/(1+a*.0); save(a, os.path.join(UI, name+'.webp'), q=92); print('EXPORT- icon', name)
def burst(cx, cy, col, n=11, w=.16, r=1.3, seed=1): q = np.random.default_rng(seed); a = np.arctan2(Y-cy, X-cx); d = np.hypot(X-cx, Y-cy); o = np.zeros((S, S), np.float32); [o.__iadd__(np.clip(1-np.abs((a-t+PI) % (2*PI)-PI)/(w*q.uniform(.3, 1)), 0, 1)*np.clip(1-d/(r*q.uniform(.5, 1)), 0, 1)) for t in q.uniform(0, 2*PI, n)]; return (np.clip(o, 0, 1.4)+np.clip(1-d/.55, 0, 1)**2*1.6)[..., None]*C(col)*1.6
def swirl(col, turns=1.4, w=.11, n=3, k=1.2, r0=.35, r1=1.15): t = (An/(2*PI)*n+np.log(np.maximum(Rr, .02))*turns) % 1; return (np.clip(1-np.abs(t-.5)/(w*2.2), 0, 1)**1.5*np.clip((Rr-r0)*4, 0, 1)*np.clip((r1-Rr)*3, 0, 1)*(.4+1.0*brush(.2, 2, 3)))[..., None]*C(col)*k*2
def streak(col, ang, k=1.0, seed=3):
    u = X*math.cos(ang)+Y*math.sin(ang); v = -X*math.sin(ang)+Y*math.cos(ang); q = np.random.default_rng(seed); o = np.zeros((S, S), np.float32)
    for c, w, L in zip(q.uniform(-1, 1, 13), q.uniform(.02, .085, 13), q.uniform(-.2, .7, 13)): o += np.clip(1-np.abs(v-c)/w, 0, 1)*np.clip((L-u)*1.4, 0, 1)
    return np.clip(o, 0, 1.2)[..., None]*C(col)*k*1.8
def ringfx(cx, cy, col, rs=(.5, .8, 1.1), a0=-1, a1=1, k=1.2): a = np.arctan2(Y-cy, X-cx); d = np.hypot(X-cx, Y-cy); return sum(np.clip(1-np.abs(d-r)/(.055+.02*i), 0, 1)*np.clip((a-a0)*4, 0, 1)*np.clip((a1-a)*4, 0, 1)*(1-.22*i) for i, r in enumerate(rs))[..., None]*C(col)*k*1.8
def mk(f): m = Mesh('i'); f(m); return m.done(sharp=40)
