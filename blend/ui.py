"""介面框體：用高度場雕出浮雕（單位＝畫面上的 1px），鋪成網格交給 Cycles 打光，再畫磨損與筆觸。
參數：要做的件名（unit map bar slot round knob hex cast plate tip），不給就全做；fast 取樣減半"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
UI = os.path.join(OUT, 'ui'); os.makedirs(UI, exist_ok=True); WANT = [a for a in sys.argv[sys.argv.index('--')+1:] if a != 'fast']
s = reset(); s.render.film_transparent = True; s.cycles.samples = 20 if FAST else 56; s.cycles.use_denoising = True; s.cycles.max_bounces = 5; s.view_settings.view_transform = 'Standard'; s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_mode = 'RGBA'
H2 = lambda h: np.array(lin(h), np.float32)
# 材質：底色、金屬度、粗糙度、自發光
M = {'gold': (H2('E8BC66'), 1, .25, 0), 'gold2': (H2('B98A48'), 1, .36, 0), 'pale': (H2('FBE9B8'), 1, .20, 0), 'iron': (H2('6B7078'), 1, .42, 0), 'dark': (H2('2A2724'), .6, .55, 0), 'enamel': (H2('123F96'), .15, .10, 0), 'enamel2': (H2('0B2458'), .15, .14, 0), 'bone': (H2('E3CFA4'), 0, .42, 0), 'horn': (H2('8A6A44'), 0, .45, 0), 'wood': (H2('4A2F1C'), 0, .6, 0), 'amber': (H2('FF7A14'), 0, .08, 1.15), 'ember': (H2('FF7A1C'), 0, .2, 1.3), 'black': (H2('0C0A09'), .2, .5, 0), 'fur': (H2('A8713A'), 0, .6, 0), 'snout': (H2('D2A56E'), 0, .6, 0)}
KEY = list(M)
# 環境反射：左上大片天光、右側冷光條、下方爐火暖光。金屬好不好看全看它反射到什麼
def env():
    w, h = 512, 256; u, v = np.meshgrid((np.arange(w)+.5)/w*2*PI-PI, (np.arange(h)+.5)/h*PI-PI/2); d = np.stack([np.sin(u)*np.cos(v), np.cos(u)*np.cos(v), np.sin(v)], -1)      # +Y 是鏡頭看出去的方向
    e = np.zeros((h, w, 3), np.float32); z = d[..., 2:]; f = -d[..., 1:2]; e += np.array([.16, .13, .11])+np.clip(z, 0, 1)*np.array([.55, .66, .90])+np.clip(-z, 0, 1)**1.5*np.array([.42, .20, .07])
    def soft(p, r, col, edge=.10): p = np.array(p, float); p /= np.linalg.norm(p); a = np.arccos(np.clip(d@p, -1, 1)); return np.clip((r-a)/edge, 0, 1)[..., None]*np.array(col)
    e += soft((-.7, -.75, .85), .50, (4.6, 4.2, 3.5))+soft((.95, -.5, .35), .26, (1.1, 1.5, 2.2))+soft((.25, -.55, -1), .42, (1.5, .72, .24))+soft((-.1, -1, .25), .20, (.8, .74, .66), .25); return e
W_ = s.world; W_.use_nodes = True; nt = W_.node_tree; nt.nodes.clear(); o_ = nt.nodes.new('ShaderNodeOutputWorld'); bg = nt.nodes.new('ShaderNodeBackground'); te = nt.nodes.new('ShaderNodeTexEnvironment'); e_ = env(); im_ = bpy.data.images.new('env', 512, 256, float_buffer=True); im_.pixels = np.dstack([e_, np.ones(e_.shape[:2])]).astype(np.float32).ravel(); te.image = im_
# Blender 的 equirect 中心是 +Y；這裡的 u=0 也對到 +Y
nt.links.new(te.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], o_.inputs[0]); bg.inputs[1].default_value = 1.0
sun = bpy.data.lights.new('k', 'SUN'); sun.energy = 2.6; sun.angle = .10; sun.color = (1, .94, .82); so = bpy.data.objects.new('k', sun); s.collection.objects.link(so); so.rotation_euler = (-V((-.62, -1.0, .95))).to_track_quat('-Z', 'Y').to_euler()
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); cam.data.type = 'ORTHO'; cam.location = (0, -10, 0); cam.rotation_euler = (PI/2, 0, 0); s.camera = cam
mt = bpy.data.materials.new('ui'); mt.use_nodes = True; nt = mt.node_tree; nt.nodes.clear(); L = nt.links.new; out_ = nt.nodes.new('ShaderNodeOutputMaterial'); b = nt.nodes.new('ShaderNodeBsdfPrincipled'); L(b.outputs[0], out_.inputs[0]); ca = nt.nodes.new('ShaderNodeVertexColor'); ca.layer_name = 'col'; pa = nt.nodes.new('ShaderNodeVertexColor'); pa.layer_name = 'par'; sp = nt.nodes.new('ShaderNodeSeparateColor'); L(pa.outputs[0], sp.inputs[0]); L(ca.outputs[0], b.inputs['Base Color']); L(sp.outputs[0], b.inputs['Metallic']); L(sp.outputs[1], b.inputs['Roughness']); L(ca.outputs[0], b.inputs['Emission Color']); L(sp.outputs[2], b.inputs['Emission Strength'])
_b = bpy.data.images.load(os.path.join(OUT, 'brush.webp')); BR = np.array(_b.pixels[:], np.float32).reshape(1024, 1024, 4)[:, :, 0]
def blur(a, r):
    r = int(round(r))
    if r < 1: return a
    for ax in (0, 1):
        for _ in range(2): p = np.pad(a, [(r+1, r) if i == ax else (0, 0) for i in range(a.ndim)], 'edge').cumsum(ax, dtype=np.float64); n = a.shape[ax]; a = ((np.take(p, range(2*r+1, 2*r+1+n), ax)-np.take(p, range(n), ax))/(2*r+1)).astype(np.float32)
    return a
SM = lambda a, b, v: (lambda t: t*t*(3-2*t))(np.clip((v-a)/(b-a), 0, 1))
class Art:
    """一張浮雕。x 向右、y 向下，和 CSS 同向；k 是每 1px 取幾個樣"""
    def __init__(s_, name, w, h, k=3): s_.name, s_.w, s_.h, s_.k = name, w, h, k; s_.W, s_.H = int(w*k), int(h*k); y, x = np.mgrid[0:s_.H, 0:s_.W].astype(np.float32); s_.x, s_.y = (x+.5)/k, (y+.5)/k; s_.z = np.zeros_like(s_.x); s_.sd = np.full_like(s_.x, 99); s_.m = np.zeros(s_.x.shape, np.int8); s_.glow = []
    # 距離函式
    def circ(s_, cx, cy, r): return np.hypot(s_.x-cx, s_.y-cy)-r
    def rect(s_, x0, y0, x1, y1, r=0): qx, qy = np.abs(s_.x-(x0+x1)/2)-(x1-x0)/2+r, np.abs(s_.y-(y0+y1)/2)-(y1-y0)/2+r; return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0))+np.minimum(np.maximum(qx, qy), 0)-r
    def hexa(s_, cx, cy, r, flat=False): a, b_ = np.abs(s_.x-cx), np.abs(s_.y-cy); a, b_ = (b_, a) if flat else (a, b_); return np.maximum(a, a*.5+b_*.866)-r*.866      # r 是到尖角的距離，尖角朝上
    def poly(s_, P):
        P = [tuple(map(float, p)) for p in P]; d = np.full_like(s_.x, 1e9); sg = np.ones_like(s_.x)
        for i in range(len(P)):
            ax, ay = P[i]; bx, by = P[i-1]; ex, ey = bx-ax, by-ay; wx, wy = s_.x-ax, s_.y-ay; t = np.clip((wx*ex+wy*ey)/(ex*ex+ey*ey+1e-9), 0, 1); d = np.minimum(d, (wx-ex*t)**2+(wy-ey*t)**2); c1, c2, c3 = s_.y >= ay, s_.y < by, ex*wy > ey*wx; fl = (c1 & c2 & c3) | (~c1 & ~c2 & ~c3); sg = np.where(fl, -sg, sg)
        return sg*np.sqrt(d)
    def line(s_, P, R):
        """粗細會變的曲線：回傳負的圓管高度當距離，管內高度另存在 tube"""
        d = np.full_like(s_.x, 99)
        for i in range(len(P)-1):
            (ax, ay), (bx, by) = P[i], P[i+1]; ex, ey = bx-ax, by-ay; t = np.clip(((s_.x-ax)*ex+(s_.y-ay)*ey)/(ex*ex+ey*ey+1e-9), 0, 1); d = np.minimum(d, np.hypot(s_.x-ax-ex*t, s_.y-ay-ey*t)-(R[i]+(R[i+1]-R[i])*t))
        return d
    # 堆疊
    def put(s_, sd, h, mat, over=True):
        on = (sd < 0) & ((h > s_.z) if over else (sd < 0)); s_.z = np.where(on, h, s_.z); s_.m = np.where(on, KEY.index(mat), s_.m).astype(np.int8); s_.sd = np.minimum(s_.sd, sd); return s_
    def plate(s_, sd, mat, z=2, bev=2, rnd=0, over=True): t = np.clip(-sd/bev, 0, 1); return s_.put(sd, z*(1-rnd+rnd*0)+0*t if bev <= 0 else z-(bev*.9)*(1-(np.sqrt(1-(1-t)**2) if rnd else t)), mat, over)
    def bead(s_, d, r, mat, z=0, over=True): return s_.put(np.abs(d)-r if False else d, z+np.sqrt(np.maximum(r*r-np.minimum(d+r, r)**2, 0)), mat, over)      # d：到曲線邊緣的距離（內負）
    def wire(s_, sd, r, mat, z=0): d = np.abs(sd)-r; return s_.bead(d, r, mat, z)                       # 沿著輪廓線走一條圓金線
    def tube(s_, P, R, mat, z=0): rr = max(R); d = s_.line(P, R); return s_.put(d, z+np.sqrt(np.maximum(rr*rr-np.minimum(d+rr, rr)**2, 0)), mat)
    def dome(s_, sd, R, H, mat, z=0): t = np.clip(-sd/R, 0, 1); return s_.put(sd, z+H*np.sqrt(np.maximum(1-(1-t)**2, 0)), mat)
    def cut(s_, sd): s_.sd = np.maximum(s_.sd, -sd); return s_
    def carve(s_, sd, dep, soft=.8, mat=None):
        k = SM(soft, -soft, sd); s_.z = s_.z-dep*k
        if mat: s_.m = np.where(sd < 0, KEY.index(mat), s_.m).astype(np.int8)
        return s_
    def gem(s_, cx, cy, r, z, mat='amber'):
        s_.plate(s_.hexa(cx, cy, r+2.4), 'gold', z+1.6, 1.6); s_.carve(s_.hexa(cx, cy, r+.2), 1.4, .4); h = s_.hexa(cx, cy, r); s_.gems = getattr(s_, 'gems', [])+[(cx, cy, r, mat)]; s_.put(h, z+1.0+np.clip(-h, 0, r*.40)*.75, mat, False)
        if mat in ('amber', 'ember'): s_.glow.append((cx, cy, r))
        return s_
    def antler(s_, pts, r, z=2, mat='bone', tip=True):
        """一支角：主幹加分叉。pts 是 [主幹, 分叉…]，每條是點列；根粗尖細，尖端包金"""
        for q, P in enumerate(pts):
            P = spline(P); n = len(P); r0 = r*(1.25 if q == 0 else .85); R = [max(.6, r0*(1-(i/(n-1))**1.4*.84)*(1+.10*math.sin(i*2.1)*(1-i/n))) for i in range(n)]; bf = s_.z.copy(); s_.tube(P, R, mat, z); new = s_.z != bf; gr = BR[((s_.y*3.1+s_.x*1.1)*3).astype(int) % 1024, ((s_.x*.9+q*50)*3).astype(int) % 1024]; s_.z = np.where(new, s_.z-np.clip(.56-gr, 0, 1)*2.2, s_.z)
            if tip: a = int(n*.80); s_.tube(P[a:], [x+.35 for x in R[a:]], 'gold', z+.3)
        return s_
    def stag(s_, cx, cy, k, z):
        """正面鹿首浮雕"""
        X = lambda *P: [(cx+x*k, cy+y*k) for x, y in P]; f = lambda g: [(2*cx-x, y) for x, y in g]
        A_ = [X((4, -9), (8, -15), (15, -20), (19, -28), (16, -38)), X((8, -15), (8, -22), (6, -28)), X((14, -19), (21, -20), (27, -26)), X((19, -27), (25, -30), (27, -36))]
        for P in A_: pass
        s_.antler(A_, 2.5*k, z+1); s_.antler([f(P) for P in A_], 2.5*k, z+1)
        for sg in (1, -1): e = s_.poly([(cx+sg*x*k, cy+y*k) for x, y in ((5, -6), (12, -11), (20, -10), (15, -4), (8, -1))]); s_.dome(e, 3*k, 3*k, 'fur', z+.5); s_.carve(s_.poly([(cx+sg*x*k, cy+y*k) for x, y in ((9, -6), (13, -9), (18, -9), (14, -5.5))]), 1.4*k, .8*k)
        hd = s_.poly(X((-7, -9), (0, -11), (7, -9), (8.5, -2), (5.5, 6), (4.6, 14), (2.6, 18), (-2.6, 18), (-4.6, 14), (-5.5, 6), (-8.5, -2))); s_.dome(hd, 6*k, 7*k, 'fur', z+2)
        nb = s_.line(X((0, -3), (0, 5), (0, 13)), [3.4*k, 2.4*k, 3.0*k]); s_.dome(nb, 3.2*k, 1.5*k, 'snout', z+7.6*k); s_.plate(s_.poly(X((0, -11.5), (3.6, -7.5), (0, -2.2), (-3.6, -7.5))), 'gold', z+10.6*k, 1.2*k); s_.put(s_.poly(X((0, -9.8), (2.2, -7.4), (0, -4.2), (-2.2, -7.4))), z+10.9*k, 'enamel', False)
        for sg in (1, -1): s_.carve(s_.line(X((sg*3.4, .2), (sg*7, -2.0)), [1.7*k, 1.2*k]), 1.6*k, .6*k, 'black'); s_.put(s_.circ(cx+sg*5.0*k, cy-.8*k, 1.25*k), z+6.6*k, 'amber', False)
        s_.dome(s_.line(X((-1.6, 16), (1.6, 16)), [2.0*k, 2.0*k]), 2*k, 2*k, 'black', z+8.2*k); [s_.carve(s_.circ(cx+sg*1.9*k, cy+16.2*k, .8*k), 1.2*k, .4*k) for sg in (1, -1)]; return s_
    def done(s_, ink=1.5, glow=0):
        z = s_.z; k = s_.k; on = s_.sd < 0; q = np.random.default_rng(4); idx = s_.m; T = lambda j: np.array([M[n][j] for n in KEY], np.float32)[idx]; col = T(0); met, rough, em = T(1), T(2), T(3)
        br = lambda sc, o=0: BR[((s_.y*sc+o*77)*3).astype(int) % 1024, ((s_.x*sc*.6+s_.y*sc*.25+o*31)*3).astype(int) % 1024]
        dent = blur(q.normal(0, 1, z.shape).astype(np.float32), 2.2*k); dent /= dent.std()+1e-6; z = z+dent*.10*(em == 0)*np.where(met > .5, 1, .5)+(br(1.4)-.5)*.22*(met > .5)                 # 手敲痕與刷紋
        z = blur(z, .35*k); lo = blur(np.where(on, z, 0), 1.6*k); cv = np.clip((z-lo)/1.1, -1, 1)*(on); cav = np.clip(-cv, 0, 1)[..., None]; ed = np.clip(cv, 0, 1)[..., None]; g = ((em == 0)[..., None]).astype(np.float32)
        t = (br(.8, 2)-.5)[..., None]; col = col*(1+g*t*.55); col = col*(1-g*cav*np.array([.62, .74, .84], np.float32)); col = col*(1-g*ed*.5)+(col*1.5+.05)*g*ed*.5; rough = np.clip(rough+.30*cav[..., 0]*g[..., 0]-.05*ed[..., 0]+t[..., 0]*.18*g[..., 0], .06, 1)
        for cx, cy, r, gm in getattr(s_, 'gems', []):
            if gm != 'enamel': gy = np.clip((s_.y-cy)/r*.5+.5+(s_.x-cx)/r*.2, 0, 1)[..., None]; hx = (s_.hexa(cx, cy, r) < 0)[..., None]; col = np.where(hx, H2('B8330A')*(1-gy)+H2('FFC04A')*gy, col)
        # 網格：輪廓外多留兩格，邊緣透明度由距離場決定
        H, W = z.shape; keep = s_.sd < 2.0; vid = -np.ones((H, W), np.int32); ys, xs = np.nonzero(keep); vid[ys, xs] = np.arange(len(ys)); u = .01; co = np.stack([(xs+.5-W/2)/k*u, -np.where(on, z, 0)[ys, xs]*u, (H/2-ys-.5)/k*u], 1).astype(np.float32)
        a, b1, c, d = vid[:-1, :-1], vid[1:, :-1], vid[1:, 1:], vid[:-1, 1:]; ok = (a >= 0) & (b1 >= 0) & (c >= 0) & (d >= 0); F = np.stack([a[ok], b1[ok], c[ok], d[ok]], 1).astype(np.int32)
        me = bpy.data.meshes.new(s_.name); me.vertices.add(len(co)); me.vertices.foreach_set('co', co.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool))
        for n, v in (('col', np.dstack([np.clip(col, 0, 1), np.ones((H, W))])), ('par', np.dstack([met, rough, em, np.ones((H, W))]))): at = me.color_attributes.new(n, 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', v[ys, xs].astype(np.float32).ravel())
        me.materials.append(mt); ob = bpy.data.objects.new(s_.name, me); s.collection.objects.link(ob); cam.data.ortho_scale = max(W, H)/k*u; s.render.resolution_x, s.render.resolution_y = W, H; f = os.path.join(bpy.app.tempdir, 'u.exr'); s.render.filepath = f; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(f, check_existing=False); px = np.array(im.pixels[:], np.float32).reshape(H, W, 4)[::-1]; bpy.data.images.remove(im); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
        rgb = px[..., :3]/np.maximum(px[..., 3:], 1e-3); rgb = rgb/(1+np.maximum(rgb-.75, 0)*.55)                                            # 壓一點過亮
        rgb = rgb*(.90+.22*br(1.1, 5)[..., None]); lu = rgb.mean(2, keepdims=True); rgb = np.clip(lu+(rgb-lu)*1.08, 0, None); bl = blur(rgb, .7*k); rgb = np.clip(rgb+(rgb-bl)*.45, 0, 1)
        aa = lambda e: np.clip(.5-(s_.sd-e)*k*.75, 0, 1)[..., None]; body, al = aa(0), aa(ink); rgb = rgb*body+H2('0B0705')*(1-body)
        if glow:                                                                       # 燈的暈光烤進圖，暈到框外的部分用半透明
            for cx, cy, r in s_.glow: gl = np.exp(-(np.hypot(s_.x-cx, s_.y-cy)/(r*glow))**2)[..., None]; fd = np.clip(np.minimum.reduce([s_.x, s_.y, s_.w-s_.x, s_.h-s_.y])/8, 0, 1)[..., None]; gl = gl*fd; rgb = np.clip(rgb+H2('FF9A30')*gl*.40*al, 0, 1); al2 = np.maximum(al, gl*.55); rgb = rgb*np.where(al2 > 0, al/np.maximum(al2, 1e-4), 1)+H2('FFA840')*np.where(al2 > 0, 1-al/np.maximum(al2, 1e-4), 0); al = al2
        q8 = np.where(rgb <= .0031308, rgb*12.92, 1.055*np.power(np.maximum(rgb, 1e-6), 1/2.4)-.055); im = bpy.data.images.new('o', W, H, alpha=True); im.colorspace_settings.name = 'Non-Color'; im.alpha_mode = 'STRAIGHT'; im.pixels = np.dstack([q8, al])[::-1].astype(np.float32).ravel(); im.filepath_raw = os.path.join(UI, 'f_'+s_.name+'.webp'); im.file_format = 'WEBP'; im.save(quality=92); bpy.data.images.remove(im); print('EXPORT- ui', s_.name, W, H, len(F))
def spline(P, n=9):
    P = [np.array(p, float) for p in P]; P = [2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]; o = []
    for i in range(1, len(P)-2):
        for j in range(n): t = j/n; a, b_, c, d = P[i-1], P[i], P[i+1], P[i+2]; o.append(tuple(.5*(2*b_+(c-a)*t+(2*a-5*b_+4*c-d)*t*t+(3*b_-a-3*c+d)*t**3)))
    return o+[tuple(P[-2])]
def enamel_ring(a, cx, cy, r0, r1, n, z=3, skip=None):
    """金圈夾琺瑯，圈裡嵌一圈六角釘與刻線"""
    d = np.hypot(a.x-cx, a.y-cy); mid, w = (r0+r1)/2, (r1-r0)/2; a.put(np.abs(d-mid)-w, z+0*d, 'enamel'); ang = np.arctan2(a.y-cy, a.x-cx); wv = np.abs(np.abs(d-mid)-np.abs(((ang/(2*PI)*n) % 1)-.5)*2*w*.62)-.42; a.carve(np.maximum(wv, np.abs(d-mid)-w+2.8), -.55, .5, 'gold')
    a.wire(d-r1, 2.7, 'gold', z-.3); a.wire(d-r0, 2.2, 'gold', z-.1); a.wire(d-(r1-3.2), .55, 'pale', z+.1); a.wire(d-(r0+2.7), .5, 'pale', z+.1)
    for i in range(n):
        t = 2*PI*i/n-PI/2; x, y = cx+mid*math.cos(t), cy+mid*math.sin(t)
        if i % 3 == 0: a.dome(a.hexa(x, y, w*.56), w*.4, 1.7, 'pale', z)
def mirror(P, cx): return [[(2*cx-x, y) for x, y in q] for q in P]
def unit():
    """頭像框＋血條座。320×132；頭像洞心 (66,70) 半徑 42；血條洞 (118,58)-(300,76)；怒氣洞 (118,82)-(284,95)"""
    a = Art('unit', 332, 140); cx, cy = 66, 70
    body = a.poly([(70, 30), (296, 30), (306, 40), (306, 52), (316, 68), (304, 84), (296, 101), (284, 106), (70, 106)]); a.plate(body, 'gold2', 3.2, 2.6); a.plate(body+2.8, 'dark', 2.0, 1.2, over=False); a.wire(body+3.2, .8, 'pale', 2.2); a.wire(body+1.2, 1.5, 'gold', 2.0)
    nm = a.poly([(100, 34), (292, 34), (299, 42), (292, 52), (100, 52)]); a.plate(nm, 'enamel2', 1.9, .8, over=False); a.wire(nm, .8, 'gold', 1.6)
    for x in (118.5, 288): a.dome(a.hexa(x, 43, 2.4), 2, 1.4, 'pale', 2)
    for x0, y0, x1, y1 in ((112, 57, 301, 77), (112, 82, 285, 96)): c = a.poly([(x0, y0), (x1-5, y0), (x1+2, (y0+y1)/2), (x1-5, y1), (x0, y1)]); a.wire(c, 1.7, 'gold', 2.4); a.wire(c+1.5, .5, 'pale', 2.6); a.cut(c+1.6)
    a.gem(311, 67, 6.2, 3.4)
    enamel_ring(a, cx, cy, 44, 56, 24, 4.2); a.wire(a.circ(cx, cy, 58.6), .8, 'gold2', 2.4)
    A_ = [[(cx+7, 13), (cx+20, 7), (cx+36, 9), (cx+50, 19), (cx+62, 21)], [(cx+20, 7), (cx+26, 3), (cx+34, 2.5)], [(cx+36, 9), (cx+45, 7), (cx+53, 9)], [(cx+48, 17), (cx+58, 13), (cx+66, 13)]]; a.antler(A_, 3.4, 5.5); B_ = [[(cx-7, 13), (cx-20, 7), (cx-36, 14), (cx-48, 27), (cx-59, 38)], [(cx-20, 7), (cx-28, 3), (cx-36, 4)], [(cx-36, 14), (cx-46, 12), (cx-54, 16)], [(cx-47, 26), (cx-56, 24), (cx-62, 27)]]; a.antler(B_, 3.4, 5.5)
    a.plate(a.hexa(cx, 14, 13), 'gold', 8.4, 2.2); a.plate(a.hexa(cx, 14, 9.4), 'enamel', 7.6, .8, over=False); a.wire(a.hexa(cx, 14, 9.4), .7, 'pale', 7.6); a.gem(cx, 14, 4.6, 8.0)
    a.plate(a.hexa(cx, 120, 15.5), 'gold', 7.6, 2.2); a.plate(a.hexa(cx, 120, 11.6), 'enamel2', 6.2, 1.0, over=False); a.wire(a.hexa(cx, 120, 11.6), .8, 'pale', 6.4)
    for sg in (-1, 1): a.tube(spline([(cx+sg*13, 122), (cx+sg*24, 119), (cx+sg*34, 110), (cx+sg*37, 101)]), [2.2]*9+[1.7]*9+[.8]*10, 'gold', 5.4); a.dome(a.circ(cx+sg*24, 119.5, 2.6), 2.4, 2.2, 'pale', 6)
    a.cut(a.circ(cx, cy, 42.2)); a.done(glow=2.6)
def map_():
    """地圖框。212×244；洞心 (106,118) 半徑 76；名牌在下 (30..182, 200..226)"""
    a = Art('map', 212, 246); cx, cy = 106, 118; enamel_ring(a, cx, cy, 78.5, 93, 36, 4.2); a.wire(a.circ(cx, cy, 95.6), .9, 'gold2', 2.4)
    for i in range(12):                                                                 # 羅盤刻度
        t = PI/6*i; r = 80.5; a.tube([(cx+math.sin(t)*75.5, cy-math.cos(t)*75.5), (cx+math.sin(t)*r, cy-math.cos(t)*r)], [.5, 1.4] if i % 3 else [1.0, 2.6], 'pale', 4.4)
    for t in (PI/2, 3*PI/2): x, y = cx+math.sin(t)*85.8, cy-math.cos(t)*85.8; a.plate(a.hexa(x, y, 8.6), 'gold', 6.6, 1.8); a.gem(x, y, 4.0, 5.8, 'enamel')
    A_ = [[(cx+9, 22), (cx+26, 11), (cx+46, 12), (cx+66, 27), (cx+86, 33)], [(cx+26, 11), (cx+33, 5), (cx+42, 3)], [(cx+46, 12), (cx+57, 9), (cx+66, 12)], [(cx+64, 26), (cx+76, 21), (cx+86, 22)]]; a.antler(A_, 4.2, 5.8); a.antler(mirror(A_, cx), 4.2, 5.8)
    a.plate(a.hexa(cx, 20, 18), 'gold', 9.0, 2.6); a.plate(a.hexa(cx, 20, 13.4), 'enamel', 8.0, 1.0, over=False); a.wire(a.hexa(cx, 20, 13.4), .8, 'pale', 8.0)
    pl = a.poly([(24, 200), (188, 200), (200, 214), (188, 228), (24, 228), (12, 214)]); a.plate(pl, 'gold', 8.2, 2.6); a.plate(pl+4, 'enamel2', 6.8, 1.0, over=False); a.wire(pl+4, .8, 'pale', 6.8); a.wire(pl+1.3, .5, 'pale', 7.6)
    for sg in (-1, 1): a.gem(cx+sg*94, 214, 4.4, 7.4); a.tube(spline([(cx+sg*30, 231), (cx+sg*18, 238), (cx+sg*6, 236)]), [1.0]*9+[2.0]*10, 'gold', 5)
    a.dome(a.hexa(cx, 236, 6), 4, 3, 'gold', 5.5); a.cut(a.circ(cx, cy, 76.4)); a.done(glow=2.6)
def bar():
    """動作列底座。724×128；十格起點 x=105，格寬 46、間距 6.7；經驗條洞 (108,43)-(616,50)"""
    a = Art('bar', 724, 128, 2.5); cx = 362; bd = a.poly([(66, 36), (300, 36), (318, 26), (406, 26), (424, 36), (658, 36), (672, 54), (672, 104), (658, 120), (66, 120), (52, 104), (52, 54)]); a.plate(bd, 'gold2', 3.4, 2.8); a.wire(bd+1.4, 1.7, 'gold', 2.4); a.plate(bd+4.2, 'dark', 2.2, 1.2, over=False); a.wire(bd+4.4, .8, 'pale', 2.4)
    xp = a.rect(106, 42, 618, 51, 4.5); a.wire(xp, 1.5, 'gold', 2.4); a.cut(xp+1.4)
    for i in range(1, 10):
        x = 106+51.2*i
        if abs(x-cx) > 9: a.tube([(x, 42), (x, 51)], [.9, .9], 'pale', 2.8)
    rec = a.rect(96, 57.5, 628, 112.5, 5); a.plate(rec, 'black', 1.2, .8, over=False); a.wire(rec, 1.3, 'gold', 2.0)
    for sg in (-1, 1):                                                                  # 兩側鹿首盾
        x = cx+sg*306; P = [[(x+sg*18, 100), (x+sg*36, 98), (x+sg*48, 86), (x+sg*50, 70)], [(x+sg*36, 98), (x+sg*46, 100), (x+sg*53, 96)]]; a.antler(P, 3.0, 3.0, 'gold', False)
        a.plate(a.hexa(x, 82, 40), 'gold', 6.4, 3); a.wire(a.hexa(x, 82, 37), 1.0, 'pale', 6.0); a.plate(a.hexa(x, 82, 33), 'enamel', 4.6, 1.2, over=False); a.wire(a.hexa(x, 82, 32.6), 1.1, 'gold', 4.6)
        for i in range(6): t = PI/3*i; a.wire(a.circ(x+math.sin(t)*36.4, 82-math.cos(t)*36.4, .1), 1.7, 'pale', 6.0)
        a.stag(x, 84, 1.42, 5.4)
    a.plate(a.hexa(cx, 34, 19), 'gold', 6.4, 2.4); a.plate(a.hexa(cx, 34, 14.4), 'enamel', 5.4, 1.0, over=False); a.wire(a.hexa(cx, 34, 14.4), .8, 'pale', 5.4); a.gem(cx, 34, 6.6, 5.6)
    W_ = [[(cx+15, 31), (cx+32, 20), (cx+52, 22), (cx+72, 32)], [(cx+32, 20), (cx+40, 14), (cx+50, 13)], [(cx+52, 22), (cx+62, 19), (cx+71, 21)]]; a.antler(W_, 3.2, 4); a.antler(mirror(W_, cx), 3.2, 4); a.done(glow=2.4)
def slot():
    """方格框 54×54，洞 (5,5)-(49,49)"""
    a = Art('slot', 54, 54, 4); r = a.rect(1.4, 1.4, 52.6, 52.6, 6); a.plate(r, 'gold2', 2.6, 1.8); a.wire(r+1.5, 1.2, 'gold', 1.6); a.wire(r+3.4, .55, 'pale', 2.0)
    for x in (5, 49):
        for y in (5, 49): a.dome(a.hexa(x, y, 3.4), 2.6, 1.9, 'pale', 2.4)
    a.cut(a.rect(5.4, 5.4, 48.6, 48.6, 3.5)); a.done(1.0)
def round_():
    """圓格框 64×64，洞半徑 26：手機技能鍵"""
    a = Art('round', 64, 64, 4); d = a.circ(32, 32, 0); a.put(np.abs(d-28.4)-2.6, 2.0+0*d, 'gold2'); a.wire(d-29.8, 1.5, 'gold', 1.6); a.wire(d-26.8, .7, 'pale', 2.0)
    for i in range(6): t = PI/3*i; a.dome(a.hexa(32+math.sin(t)*28.6, 32-math.cos(t)*28.6, 3.2), 2.4, 1.9, 'pale', 2.4)
    a.cut(a.circ(32, 32, 26)); a.done(1.0)
def knob():
    """圓鈕底：語言、縮放、跳躍、搖桿頭"""
    a = Art('knob', 48, 48, 5); d = a.circ(24, 24, 0); a.put(d-22, 2.0+0*d, 'gold2'); a.wire(d-20, 2.2, 'gold', 2.0); a.dome(d-17.2, 14, 2.6, 'enamel2', 1.2); a.wire(d-17.2, .8, 'pale', 2.4)
    for i in range(6): t = PI/3*i; a.dome(a.circ(24+math.sin(t)*20, 24-math.cos(t)*20, 1.7), 1.6, 1.6, 'pale', 3.2)
    a.done(1.2)
def cast():
    """讀條框 292×46，洞 (30,15)-(262,33)"""
    a = Art('cast', 292, 46, 3); c = a.poly([(28, 10), (264, 10), (274, 24), (264, 38), (28, 38), (18, 24)]); a.plate(c, 'gold2', 3, 2.2); a.wire(c+1.3, 1.6, 'gold', 2.0); h = a.rect(30, 15, 262, 33, 3); a.wire(h, 1.1, 'pale', 2.8); a.cut(h+.8)
    for sg in (-1, 1): x = 146+sg*128; a.antler([[(x-sg*3, 15), (x-sg*14, 7), (x-sg*30, 5)], [(x-sg*14, 7), (x-sg*20, 3), (x-sg*28, 1.8)]], 2.2, 3); a.plate(a.hexa(x, 24, 14), 'gold', 5.6, 2); a.gem(x, 24, 6.8, 5)
    a.done(1.2, glow=2.2)
def tip():
    """說明框九宮格 96×96，邊寬 24"""
    a = Art('tip', 96, 96, 3); r = a.rect(3, 3, 93, 93, 5); a.wire(r+1.2, 1.6, 'gold', 1.6); a.wire(r+4.2, .6, 'gold2', 1.4)
    for x in (9, 87):
        for y in (9, 87): sx, sy = (1 if x < 48 else -1), (1 if y < 48 else -1); a.plate(a.hexa(x-sx*1, y-sy*1, 7), 'gold', 4, 1.6); a.gem(x-sx*1, y-sy*1, 2.8, 3.2, 'enamel'); a.tube([(x+sx*5, y-sy*4), (x+sx*13, y-sy*3.4)], [1.6, .6], 'pale', 2); a.tube([(x-sx*4, y+sy*5), (x-sx*3.4, y+sy*13)], [1.6, .6], 'pale', 2)
    a.done(1.0)
def win():
    """視窗框九宮格 192×192，邊寬 48；上緣中段另有名牌 plate"""
    a = Art('win', 192, 192, 3); r = a.rect(7, 7, 185, 185, 9); a.plate(np.abs(r+7)-7, 'gold2', 4.2, 2.4); a.wire(r+1.8, 2.0, 'gold', 2.8); a.plate(np.abs(r+7)-3.0, 'enamel2', 3.0, .8, over=False); a.wire(r+3.8, .7, 'pale', 3.4); a.wire(r+10.2, .7, 'pale', 3.4); a.wire(r+12.6, 1.7, 'gold', 2.4)
    for x in (14, 178):
        for y in (14, 178):
            sx, sy = (1 if x < 96 else -1), (1 if y < 96 else -1)
            for P in ([(x+sx*8, y-sy*4), (x+sx*18, y-sy*9), (x+sx*31, y-sy*7)], [(x-sx*4, y+sy*8), (x-sx*9, y+sy*18), (x-sx*7, y+sy*31)]): a.antler([P], 2.6, 4.6)
            a.plate(a.hexa(x, y, 13.5), 'gold', 8.2, 2.6); a.plate(a.hexa(x, y, 9.8), 'enamel', 7.0, .9, over=False); a.wire(a.hexa(x, y, 9.8), .7, 'pale', 7.2); a.gem(x, y, 4.4, 7.2)
    a.cut(a.rect(20.5, 20.5, 171.5, 171.5, 4)); a.done(1.4)
def plate():
    """視窗名牌 300×52，字區 (46..254, 12..40)"""
    a = Art('plate', 300, 52, 3); p = a.poly([(34, 9), (266, 9), (282, 26), (266, 43), (34, 43), (18, 26)]); a.plate(p, 'gold', 6.4, 2.8); a.plate(p+4.6, 'enamel2', 4.8, 1.0, over=False); a.wire(p+4.6, .9, 'pale', 5.0); a.wire(p+1.5, .5, 'pale', 5.8)
    for sg in (-1, 1): x = 150+sg*127; a.antler([[(x-sg*2, 15), (x-sg*16, 6), (x-sg*36, 5)], [(x-sg*16, 6), (x-sg*24, 2.4), (x-sg*33, 1.8)]], 2.2, 5.2); a.plate(a.hexa(x, 26, 13), 'gold', 8, 2.2); a.gem(x, 26, 6, 7.2)
    a.done(1.2, glow=2.0)
def btn():
    """長鈕九宮格 120×44，左右邊寬 22"""
    a = Art('btn', 120, 44, 3); p = a.poly([(14, 4), (106, 4), (116, 22), (106, 40), (14, 40), (4, 22)]); a.plate(p, 'gold2', 4.4, 2.4); a.wire(p+1.6, 1.3, 'gold', 3.4); a.plate(p+4.2, 'enamel', 3.2, 2.0, over=False); a.wire(p+4.4, .7, 'pale', 3.6)
    for x in (13, 107): a.dome(a.hexa(x, 22, 3.2), 2.4, 2, 'pale', 3.4)
    a.done(1.2)
ALL = {'win': win, 'plate': plate, 'btn': btn, 'unit': unit, 'map': map_, 'bar': bar, 'slot': slot, 'round': round_, 'knob': knob, 'cast': cast, 'tip': tip}
for n in WANT or ALL: ALL[n]()
