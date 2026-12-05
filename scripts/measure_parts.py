"""Measure each part's shape profile straight from the GLB (no Blender scene, tiny RAM).
python (Blender's bundled one, for numpy):  measure_parts.py <part.glb> ...
Prints the width/depth profile by height so parts can be matched to the body by landmarks."""
import json, struct, sys
import numpy as np

def verts(path):
    b = open(path, 'rb').read()
    ln = struct.unpack_from('<I', b, 12)[0]; j = json.loads(b[20:20 + ln])
    bin0 = 20 + ln + 8
    out = []
    for m in j['meshes']:
        for p in m['primitives']:
            a = j['accessors'][p['attributes']['POSITION']]; bv = j['bufferViews'][a['bufferView']]
            off = bin0 + bv.get('byteOffset', 0) + a.get('byteOffset', 0)
            stride = bv.get('byteStride', 12)
            raw = np.frombuffer(b, dtype=np.uint8, count=a['count'] * stride, offset=off).reshape(-1, stride)[:, :12]
            out.append(raw.copy().view(np.float32).reshape(-1, 3))
    return np.concatenate(out)   # glTF: Y up

def profile(v, n=20):
    y = v[:, 1]; lo, hi = y.min(), y.max(); rows = []
    for i in range(n):
        a = lo + (hi - lo) * i / n; b = lo + (hi - lo) * (i + 1) / n
        s = v[(y >= a) & (y < b)]
        if len(s): rows.append((round((a + b) / 2, 3), round(float(np.ptp(s[:, 0])), 3), round(float(np.ptp(s[:, 2])), 3)))
    return rows

for p in sys.argv[1:]:
    v = verts(p)
    print(p, len(v), 'verts')
    for h, dx, dz in profile(v)[::-1]: print(f'  y={h:+.3f}  x-span={dx:.3f}  z-span={dz:.3f}')
