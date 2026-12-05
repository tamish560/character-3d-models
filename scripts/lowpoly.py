"""Make a light copy of a bloated (Tripo, ~2M triangle) GLB. The original file is never touched.

blender -b -P scripts/lowpoly.py -- <in.glb> <out.glb> <target_tris> [--rebake] [--tex 2048] [--compare out.png]

Default: decimate in steps (never more than 50% per step: one big cut breaks topology) and keep the
original UVs and textures. Fast, but the AI's UV seams can smear or crack.
--rebake: also give the light mesh a fresh UV map and bake colour, roughness, metal and normal from
the original onto it. Slower, but seams come out clean and fine surface detail lives on in the normal map.
--compare: render original (left) and light copy (right) side by side, so the loss can be judged by eye.
"""
import bpy, sys, json, math, time, os
from mathutils import Vector

a = sys.argv[sys.argv.index('--') + 1:]
def opt(name, default=None, flag=False):
    if name not in a: return default
    i = a.index(name)
    if flag: del a[i]; return True
    v = a[i + 1]; del a[i:i + 2]; return v
REBAKE = opt('--rebake', False, flag=True)
TEX = int(opt('--tex', 2048))
COMPARE = opt('--compare')
src, dst, target = a[0], a[1], int(a[2])
t0 = time.time()

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=src, merge_vertices=True)  # merged: UV islands stay one surface, no cracks
meshes = [o for o in sc.objects if o.type == 'MESH']
for o in sc.objects: o.select_set(o in meshes)
bpy.context.view_layer.objects.active = meshes[0]
if len(meshes) > 1: bpy.ops.object.join()
high = bpy.context.view_layer.objects.active
high.name = 'high'

def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
before = tris(high)

low = high.copy(); low.data = high.data.copy(); low.name = 'low'
sc.collection.objects.link(low)
bpy.ops.object.select_all(action='DESELECT'); low.select_set(True); bpy.context.view_layer.objects.active = low

steps = []
while tris(low) > target * 1.05:
    ratio = max(0.5, target / tris(low))
    m = low.modifiers.new('dec', 'DECIMATE'); m.decimate_type = 'COLLAPSE'; m.ratio = ratio
    m.use_collapse_triangulate = True
    bpy.ops.object.modifier_apply(modifier=m.name)
    steps.append(tris(low))
    if len(steps) > 12: break
for p in low.data.polygons: p.use_smooth = True
after = tris(low)

if REBAKE:
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 4
    prefs = bpy.context.preferences.addons['cycles'].preferences
    try:
        prefs.compute_device_type = 'METAL'; prefs.refresh_devices()
        for d in prefs.devices: d.use = d.type == 'METAL'
        sc.cycles.device = 'GPU'
    except Exception: sc.cycles.device = 'CPU'
    # fresh UV map on the light copy
    for uv in list(low.data.uv_layers): low.data.uv_layers.remove(uv)
    uv = low.data.uv_layers.new(name='baked'); low.data.uv_layers.active = uv; uv.active_render = True
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.004)
    bpy.ops.object.mode_set(mode='OBJECT')
    # new material with empty images
    mat = bpy.data.materials.new('baked'); mat.use_nodes = True
    nt = mat.node_tree; bsdf = nt.nodes['Principled BSDF']
    imgs = {}
    for ch, cs in (('color', 'sRGB'), ('rough', 'Non-Color'), ('metal', 'Non-Color'), ('normal', 'Non-Color')):
        im = bpy.data.images.new(f'{low.name}_{ch}', TEX, TEX); im.colorspace_settings.name = cs
        n = nt.nodes.new('ShaderNodeTexImage'); n.image = im; n.name = ch; imgs[ch] = (im, n)
    nt.links.new(imgs['color'][1].outputs[0], bsdf.inputs['Base Color'])
    nt.links.new(imgs['rough'][1].outputs[0], bsdf.inputs['Roughness'])
    nt.links.new(imgs['metal'][1].outputs[0], bsdf.inputs['Metallic'])
    nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(imgs['normal'][1].outputs[0], nm.inputs['Color'])
    nt.links.new(nm.outputs[0], bsdf.inputs['Normal'])
    low.data.materials.clear(); low.data.materials.append(mat)
    size = max(high.dimensions)
    def bake(kind, ch):
        nt.nodes.active = imgs[ch][1]
        bpy.ops.object.select_all(action='DESELECT'); high.select_set(True); low.select_set(True)
        bpy.context.view_layer.objects.active = low
        bpy.ops.object.bake(type=kind, use_selected_to_active=True, cage_extrusion=size * 0.01,
                            max_ray_distance=size * 0.04, margin=8)
    # colour / roughness / metal: route that input of the original material to emission and bake EMIT
    def route(input_name):
        for m in high.data.materials:
            t = m.node_tree; p = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
            out = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL')
            em = t.nodes.get('bake_em') or t.nodes.new('ShaderNodeEmission'); em.name = 'bake_em'
            inp = p.inputs[input_name]
            if inp.links: t.links.new(inp.links[0].from_socket, em.inputs['Color'])
            else:
                v = inp.default_value
                em.inputs['Color'].default_value = (v[0], v[1], v[2], 1) if hasattr(v, '__len__') else (v, v, v, 1)
                for l in list(em.inputs['Color'].links): t.links.remove(l)
            t.links.new(em.outputs[0], out.inputs['Surface'])
    def restore():
        for m in high.data.materials:
            t = m.node_tree; out = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL')
            p = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); t.links.new(p.outputs[0], out.inputs['Surface'])
    for name, ch in (('Base Color', 'color'), ('Roughness', 'rough'), ('Metallic', 'metal')):
        route(name); bake('EMIT', ch)
    restore()
    bake('NORMAL', 'normal')

bpy.ops.object.select_all(action='DESELECT'); low.select_set(True)
low.name = os.path.splitext(os.path.basename(dst))[0]
bpy.ops.export_scene.gltf(filepath=dst, export_format='GLB', use_selection=True,
                          export_image_format='JPEG' if REBAKE else 'AUTO', export_jpeg_quality=92)

if COMPARE:
    sc.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE'
    sc.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.42, 0.42, 0.44, 1)
    for rot, en in (((50, 0, 30), 3.0), ((60, 0, 200), 1.5)):
        l = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); l.data.energy = en
        l.rotation_euler = [math.radians(v) for v in rot]; sc.collection.objects.link(l)
    gap = high.dimensions.x * 1.15
    low.location = high.location + Vector((gap, 0, 0))
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in (high, low) for c in o.bound_box]
    lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
    ctr = (lo + hi) / 2
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
    span = hi - lo
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = 1.1 * max(span.x, 2 * 1.2 * max(span.y, span.z))
    d = Vector((0, -1, 0.35)).normalized(); cam.location = ctr + d * max(span) * 3
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); cam.data.clip_end = max(hi - lo) * 10
    sc.render.resolution_x, sc.render.resolution_y = 1600, 800
    sc.render.filepath = COMPARE; bpy.ops.render.render(write_still=True)

print('LOWPOLY', json.dumps({'in': src, 'out': dst, 'before': before, 'after': after, 'steps': steps,
                             'rebake': REBAKE, 'seconds': round(time.time() - t0)}), flush=True)
