"""Port-side witness camera for checks only. Open the most recent M without rebuilding."""
from pathlib import Path
import bpy
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root/'scenes'/'M.blend'),load_ui=False)
s=bpy.context.scene
d=bpy.data.cameras.new('East quay')
cam=bpy.data.objects.new('Witness',d)
s.collection.objects.link(cam)
s.camera=cam
d.lens=42
for f,loc,look in [(-4,(25,13,8.5),(1.13,20.32,4.61)),(92,(25,13,8.5),(1.13,20.32,4.61)),
                    (94,(3.85,7.9,19.6),(1.092,19.51,2.236)),(186,(3.85,7.9,19.6),(1.092,19.51,2.236))]:
    cam.location=loc
    cam.rotation_euler=(Vector(look)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.keyframe_insert(data_path='rotation_euler',frame=f)
    cam.keyframe_insert(data_path='location',frame=f)
