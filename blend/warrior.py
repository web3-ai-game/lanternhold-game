"""戰士：雕刻頭與身體 → 一張手繪貼圖 → 上骨架。參數 head 只做頭（試臉用）；look 檔名 出檢視圖"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculpt import *
import time as _t, w_head as H_
random.seed(3); reset(); AR = sys.argv[sys.argv.index('--')+1:]; HEAD = 'head' in AR; RES = 1024 if FAST else 2048
BODY = 'body' in AR; parts = [] if BODY else list(H_.PARTS); MAT = dict(H_.MAT)
if not HEAD: import w_body as B_; parts += B_.PARTS; MAT |= B_.MAT
t0 = _t.time(); o, v, f, nn, pi, vp, U = build(parts, RES)
mir = np.array([p.mirror for p in parts])[pi]; flip = A(-1, 1, 1); MF = f[mir]; OBJ = [o]
if len(MF): m = bpy.data.meshes.new('mi'); m.from_pydata((v*flip).tolist(), [], MF[:, ::-1].tolist()); mo = bpy.data.objects.new('mi', m); bpy.context.scene.collection.objects.link(mo); OBJ.append(mo)
AO = ao(OBJ, o, 512 if FAST else 1024, 12 if FAST else 48, .07, .40); print('EXPORT- AO', round(_t.time()-t0, 1), 's')
ID, BC = raster(U, RES); ys, xs = np.nonzero(ID >= 0); T = ID[ys, xs]; bc = BC[ys, xs]; P = np.einsum('ij,ijk->ik', bc, v[f[T]]).astype(np.float32); Nn = np.einsum('ij,ijk->ik', bc, nn[f[T]]).astype(np.float32); Nn /= ln(Nn)[:, None]+1e-9; k = AO.shape[0]; fx, fy = np.clip((xs+.5)/RES*k-.5, 0, k-1.001), np.clip((ys+.5)/RES*k-.5, 0, k-1.001); ix, iy = fx.astype(int), fy.astype(int); u, w = (fx-ix)[:, None], (fy-iy)[:, None]; ao1 = (AO[iy, ix]*(1-u)+AO[iy, ix+1]*u)*(1-w)+(AO[iy+1, ix]*(1-u)+AO[iy+1, ix+1]*u)*w; print('EXPORT- 像素', len(P), round(_t.time()-t0, 1), 's')
C = np.zeros((len(P), 3), np.float32); ME = np.zeros(len(P), np.float32); pt = pi[T]
for i, p in enumerate(parts):
    s = np.flatnonzero(pt == i); Q, n, e1, e2 = geo(p.d, P[s], Nn[s]); l = p.ids(Q)
    for j, (mt, _) in enumerate(p.layers): z = l == j; C[s[z]], ME[s[z]] = MAT[mt](Q[z], n[z], e1[z], e2[z], ao1[s[z], 0], l[z]) if z.any() else (0, 0)
    print('EXPORT- 上色', p.name, len(s), round(_t.time()-t0, 1), 's')
img = np.zeros((RES, RES, 3), np.float32); img[:] = C.mean(0); img[ys, xs] = np.clip(C, 0, 1); put(img, 'warrior_paint', 90); bk = AO[:, :, :3].copy(); r2 = RES//k; me = np.zeros((RES, RES), np.float32); me[ys, xs] = ME; bk[:, :, 1] = me.reshape(k, r2, k, r2).mean((1, 3)); put(bk, 'warrior_bake', 86, False)
# 合併、上骨架
allv, allf, alln, allu, W_ = [v], [f], [nn], [U], []
for i, p in enumerate(parts): W_ += p.w(v[vp == i])
if len(MF):
    us = np.unique(MF); mp = np.full(len(v), -1); mp[us] = np.arange(len(us))+len(v); allv.append(v[us]*flip); allf.append(mp[MF][:, ::-1]); alln.append(nn[us]*flip); allu.append(U[mir][:, ::-1]); sw = lambda b: b[:-1]+{'L': 'R', 'R': 'L'}[b[-1]] if b[-1] in 'LR' else b; W_ += [{sw(b): x for b, x in W_[i].items()} for i in us]
v, f, nn, U = [np.concatenate(x) for x in (allv, allf, alln, allu)]; me = bpy.data.meshes.new('body'); me.from_pydata(v.tolist(), [], f.tolist()); me.uv_layers.new(name='UVMap').data.foreach_set('uv', U.astype(np.float32).ravel()); me.shade_smooth(); me.normals_split_custom_set_from_vertices(nn.tolist()); b = bpy.data.objects.new('body', me); bpy.context.scene.collection.objects.link(b)
for i, d in enumerate(W_):
    for bn, x in d.items():
        if x > .01: (b.vertex_groups.get(bn) or b.vertex_groups.new(name=bn)).add([i], x, 'REPLACE')
[bpy.data.objects.remove(q) for q in OBJ]; EX = [b]
if not HEAD: EX += B_.extra()
if 'look' in AR: f_ = AR[AR.index('look')+1]; tz = 1.655; shot(EX, 'warrior_paint', f_, [((0, 1.5, tz+.03), (0, 0, tz)), ((-.95, 1.15, tz+.08), (0, 0, tz)), ((1.5, .1, tz+.03), (0, 0, tz))] if HEAD else [((-.35, 2.1, 1.75), (0, 0, 1.48)), ((-.7, 5.0, 1.35), (0, 0, .93)), ((-2.9, -4.1, 1.7), (0, 0, .93)), ((3.4, 3.6, 1.3), (0, 0, .93))], lens=125 if HEAD else 70)
if not HEAD and not BODY: b.data.materials.clear(); b.data.materials.append(kind('paint')); a = armature('warrior_rig', B_.J); [skin(q, a) for q in EX]; out([a]+EX, 'warrior')
print('EXPORT- 面數', len(f), round(_t.time()-t0, 1), 's')
