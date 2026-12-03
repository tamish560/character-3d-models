"""Render front / side / back previews of one or more GLB or .blend files.

blender -b -P scripts/preview.py -- <out_prefix> <file.glb> [file2.glb ...] [--views front,left,back] [--res 900]
Writes <out_prefix>_<view>.png. All files are loaded together (useful for an assembled set).
Framing uses the combined bounding box of every mesh; the camera is orthographic.
"""
import bpy, sys, math
from mathutils import Vector

a = sys.argv[sys.argv.index('--') + 1:]
views = ['front', 'left', 'back']; res = 900
if '--views' in a: i = a.index('--views'); views = a[i + 1].split(','); del a[i:i + 2]
if '--res' in a: i = a.index('--res'); res = int(a[i + 1]); del a[i:i + 2]
out, files = a[0], a[1:]

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
for f in files:
    if f.endswith('.glb') or f.endswith('.gltf'): bpy.ops.import_scene.gltf(filepath=f)
    elif f.endswith('.blend'):
        with bpy.data.libraries.load(f) as (src, dst): dst.objects = src.objects
        for o in dst.objects:
            if o: sc.collection.objects.link(o)
meshes = [o for o in sc.objects if o.type == 'MESH' and not o.hide_render]
pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
ctr = (lo + hi) / 2; size = max(hi - lo) * 1.08

sc.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE'
sc.render.resolution_x = res; sc.render.resolution_y = res
sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.42, 0.42, 0.44, 1)
w.node_tree.nodes['Background'].inputs[1].default_value = 0.9
for rot, en in (((50, 0, 30), 3.0), ((60, 0, 200), 1.5), ((-20, 0, 120), 0.8)):
    l = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); l.data.energy = en
    l.rotation_euler = [math.radians(v) for v in rot]; sc.collection.objects.link(l)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = size
D = size * 3
dirs = {'front': Vector((0, -1, 0)), 'back': Vector((0, 1, 0)), 'left': Vector((-1, 0, 0)), 'right': Vector((1, 0, 0)),
        'q': Vector((-0.7, -0.7, 0)).normalized(), 'top': Vector((0, 0.001, 1)).normalized(),
        'qt': Vector((-0.6, -0.6, 0.55)).normalized(), 'under': Vector((0, 0.001, -1)).normalized()}
for v in views:
    d = dirs[v]; cam.location = ctr + d * D
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    cam.data.clip_end = D * 3
    sc.render.filepath = f'{out}_{v}.png'; bpy.ops.render.render(write_still=True)
print('bbox', tuple(round(x, 3) for x in lo), tuple(round(x, 3) for x in hi))
