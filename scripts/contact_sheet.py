"""Stack images into a grid. blender -b -P scripts/contact_sheet.py -- <out.png> <cols> <scale> img1 img2 ...
Missing images become grey tiles. All tiles take the size of the first image times scale."""
import bpy, sys
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
out, cols, scale, files = a[0], int(a[1]), float(a[2]), a[3:]
tiles = []
for f in files:
    try:
        im = bpy.data.images.load(f); w, h = im.size
        px = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(px); tiles.append(px.reshape(h, w, 4))
    except Exception: tiles.append(None)
h0, w0 = next(t for t in tiles if t is not None).shape[:2]
step = int(round(1 / scale)); th, tw = h0 // step, w0 // step
rows = (len(tiles) + cols - 1) // cols
sheet = np.full((rows * (th + 6), cols * (tw + 6), 4), 1.0, np.float32)
for i, t in enumerate(tiles):
    r, c = divmod(i, cols)
    tile = np.full((th, tw, 4), 0.5, np.float32) if t is None else t[::step, ::step][:th, :tw]
    y0 = (rows - 1 - r) * (th + 6)   # Blender images start at the bottom row
    sheet[y0:y0 + th, c * (tw + 6):c * (tw + 6) + tw] = tile
H, W = sheet.shape[:2]
o = bpy.data.images.new('sheet', W, H, alpha=True); o.pixels.foreach_set(sheet.ravel())
o.filepath_raw = out; o.file_format = 'PNG'; o.save(); print('SHEET', out, W, H)
