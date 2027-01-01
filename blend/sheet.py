"""檢視用：把一份模組檔的每一件各算一小格，拼成一張。參數：輸出檔 模組檔 [只看哪幾件…]"""
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import numpy as np
a = sys.argv[sys.argv.index('--')+1:]; reset(); s = bpy.context.scene; s.render.engine = 'BLENDER_WORKBENCH'; bpy.ops.import_scene.gltf(filepath=os.path.join(GLB, a[1]+'.glb')); d = s.display.shading; d.color_type = 'VERTEX'; d.light = 'STUDIO'; d.show_cavity = True; d.show_shadows = True
O = [o for o in s.objects if o.type == 'MESH']; order = json.load(open(os.path.join(DEMO, 'data', a[1]+'.json')))['order']; pts = np.array([tuple(o.matrix_world @ v.co) for o in O for v in o.data.vertices])
for o in O:
    if o.data.color_attributes: o.data.color_attributes.active_color_index = 0
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera = c; c.data.lens = 50; W = 420; s.render.resolution_x = s.render.resolution_y = W; s.view_settings.view_transform = 'Standard'; T = []
for i, n in enumerate(order):
    if a[2:] and n not in a[2:]: continue
    p = pts[abs(pts[:, 0]-30*i) < 14]; lo, hi = p.min(0), p.max(0); m = V((lo+hi)/2); r = float(np.linalg.norm(hi-lo))/2; c.location = m+V((.55, -1, .55)).normalized()*r*3.0; c.rotation_euler = (m-c.location).to_track_quat('-Z', 'Y').to_euler(); f = f'/tmp/_sheet{i}.png'; s.render.filepath = f; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(f); q = np.empty(W*W*4, 'f'); im.pixels.foreach_get(q); T.append(q.reshape(W, W, 4)); os.remove(f)
k = min(6, len(T)); T += [np.zeros_like(T[0])]*(-len(T) % k); A = np.concatenate([np.concatenate(T[j:j+k], 1) for j in range(0, len(T), k)][::-1], 0); im = bpy.data.images.new('o', A.shape[1], A.shape[0]); im.pixels.foreach_set(A.ravel()); im.filepath_raw = a[0]; im.file_format = 'PNG'; im.save(); print('EXPORT- sheet', a[0], len(T))
