"""檢視用：把一份大模組檔（每件隔 100 公尺）的某一件從指定位置看出去。參數：輸出檔 模型 第幾件 相機xyz 目標xyz [鏡頭mm] [不畫高於幾公尺]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
a = sys.argv[sys.argv.index('--')+1:]; reset(); s = bpy.context.scene; bpy.ops.import_scene.gltf(filepath=os.path.join(GLB, a[1]+'.glb')); X = 100*int(a[2]); f = [float(x) for x in a[3:9]]; s.render.engine = 'BLENDER_WORKBENCH'; d = s.display.shading; d.color_type = 'VERTEX'; d.light = 'STUDIO'; d.show_cavity = True; d.show_shadows = True; d.show_backface_culling = True
for o in s.objects:
    if o.type == 'MESH' and o.data.color_attributes: o.data.color_attributes.active_color_index = 0
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(c); p, q = V(f[:3])+V((X, 0, 0)), V(f[3:])+V((X, 0, 0)); c.location = p; c.rotation_euler = (q-p).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = float(a[9]) if len(a) > 9 else 28; c.data.clip_end = 300; c.data.clip_start = float(a[10]) if len(a) > 10 else .1; s.camera = c
s.render.resolution_x, s.render.resolution_y = 1200, 800; s.view_settings.view_transform = 'Standard'; s.render.filepath = a[0]; bpy.ops.render.render(write_still=True); print('EXPORT- view', a[0])
