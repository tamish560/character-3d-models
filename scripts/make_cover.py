"""Make a new record-sleeve cover for models/props/record/record_sleeve.gltf.

blender -b -P scripts/make_cover.py -- <front.png> [back.png] [--out models/props/record/textures/cover_art.png]

Takes square front and back artwork (back defaults to the front) and writes the 2:1 image the
sleeve reads: back on the left half, front on the right half, flipped vertically to match the
sleeve's UV layout. Re-open record_sleeve.gltf and the new cover is on it.
"""
import bpy, sys, os
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'models', 'props', 'record', 'textures', 'cover_art.png')
if '--out' in a: i = a.index('--out'); out = a[i + 1]; del a[i:i + 2]
front = a[0]; back = a[1] if len(a) > 1 else a[0]
S = 1024
def square(path):
    im = bpy.data.images.load(os.path.abspath(path)); im.scale(S, S)
    return np.array(im.pixels[:], dtype=np.float32).reshape(S, S, 4)  # rows run bottom to top
px = np.concatenate([square(back), square(front)], axis=1)[::-1]  # back | front, then flip vertically
img = bpy.data.images.new('cover_art', 2 * S, S, alpha=False)
img.pixels.foreach_set(px.ravel()); img.filepath_raw = os.path.abspath(out); img.file_format = 'PNG'; img.save()
print('cover written', os.path.abspath(out))
