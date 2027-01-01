"""檢視用：把 GLB 匯進來快速算一張圖。參數：輸出檔 模型 相機xyz 目標xyz"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
a = sys.argv[sys.argv.index('--')+1:]; reset(); s = bpy.context.scene; s.render.engine = 'BLENDER_WORKBENCH'; bpy.ops.import_scene.gltf(filepath=os.path.join(GLB, a[1]+'.glb')); s.display.shading.color_type = 'VERTEX'; s.display.shading.light = 'STUDIO'; s.display.shading.show_cavity = True; s.display.shading.show_shadows = True
for o in s.objects:
    if o.type == 'MESH' and o.data.color_attributes: o.data.color_attributes.active_color_index = 0
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(c); f = [float(x) for x in a[2:8]]; c.location = f[:3]; c.rotation_euler = (V(f[3:])-V(f[:3])).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = 40; s.camera = c
s.render.resolution_x, s.render.resolution_y = 1100, 800; s.view_settings.view_transform = 'Standard'; s.render.filepath = a[0]; bpy.ops.render.render(write_still=True); print('EXPORT- view', a[0])
