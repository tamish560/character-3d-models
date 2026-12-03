# Character 3D models

![Character turnaround](references/outfit/v2_sheetA_turnaround.png)

A skinny South Asian guy. His body, head, hair, beard, each clothing layer and his shoes are separate 3D models (GLB), so each part can be swapped, refit or rigged on its own.

## Layout

| Folder | What |
|---|---|
| `references/base/` | Base body image plus front/back/left/right views of the body and head |
| `references/outfit/` | Character sheets the outfit comes from (turnaround, poses, head angles, details) |
| `references/parts/` | Four-view sheet per part (front, back, left, right) used to generate that part |
| `models/body/` | Full body in boxers, A-pose |
| `models/head/` | Head (face) as a separate high-detail model |
| `models/hair/` | Curly hair |
| `models/beard/` | Full short beard |
| `models/clothes/vest/` | White ribbed tank vest (layer 1) |
| `models/clothes/boxers/` | Black boxer briefs (layer 1) |
| `models/clothes/trousers/` | Black pleated wide-leg trousers (layer 2) |
| `models/clothes/belt/` | Black belt with silver buckle (layer 3) |
| `models/clothes/shirt/` | Open pinstripe overshirt, rolled sleeves (layer 3) |
| `models/shoes/` | Paint-splattered white canvas sneaker (left; mirror for right) |
| `models/accessories/` | Red thread bracelet |
| `models/props/record/` | Record and sleeve, with a swappable cover and labels |
| `models/props/notebook/` | Kraft spiral sketchbook (`sketchbook_kraft.glb`) and a white spiral notepad |
| `models/props/stationery/` | 3 pens, 4 pencils, eraser, pencil cup (one file each, plus the full set) |
| `renders/` | `parts_board.jpg` (every character part) and `props_board.jpg` (every prop) |
| `scripts/preview.py` | Renders preview images of any GLB or glTF (Blender) |
| `scripts/make_cover.py` | Puts new artwork on the record sleeve |

## Parts

![All parts: front, back and 3/4](renders/parts_board.jpg)

## Props

![Props: record, sleeve, notepad, pens and pencils](renders/props_board.jpg)

The kraft sketchbook was generated on Higgsfield (Tripo H3.1, detailed) from a clean picture made with Seedream 5.5 from the reference photo (`references/props/sketchbook_clean.png`). The other props come from free libraries. Sources and licenses are in [CREDITS.md](CREDITS.md). The record and notepad are CC-BY, so credit the authors wherever they appear.

### Changing the cover for a song

The sleeve is saved as glTF with its images as separate files, so a cover is one image swap. With square artwork for the front (and optionally the back):

```bash
blender -b -P scripts/make_cover.py -- front.png back.png
```

This writes `models/props/record/textures/cover_art.png`. Re-open `record_sleeve.gltf` and the new cover is on it. Leave out `back.png` to use the front on both sides. The record's labels are `textures/label_a.png` and `label_b.png`; replace those with square label art (no script needed).

Keep one copy of the `record/` folder per song if several covers need to exist at once.

## How the parts were made

Every model was generated on Higgsfield with **Tripo H3.1** at detailed geometry and detailed texture (PBR).

- **Body and head:** multiview from the 4 views in `references/base/`.
- **Hair, shirt, sneaker:** multiview from 3–4 views in `references/parts/views/`.
- **Vest, trousers, boxers, beard, belt, bracelet:** a single front image each.
- **Part references:** four-view sheets made with Seedream 5.5 from the outfit sheets (`references/parts/*_sheet.png`).

The parts are **not fitted to the body yet**. Each GLB comes out at its own scale, about 1 unit tall, facing +X. Fitting and rigging are left for the 3D artist.

Known issues:
- The beard is longer than the "short beard" on the sheet and is a front-facing shell.
- The belt is a straight strap, not a closed loop.
- The bracelet is flat.
- Only the left sneaker exists; mirror it for the right foot.
- The kraft sketchbook is one solid mesh: it can't be opened, and its covers flare slightly apart at the bottom. Like the character parts, it is about 1 unit tall and faces +X.

Large files (`.glb`, images) are stored with Git LFS. Run `git lfs install` before cloning.
