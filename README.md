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
| `renders/` | `parts_board.jpg`: front, back and 3/4 view of every model |
| `scripts/preview.py` | Renders preview images of any GLB (Blender) |

## Parts

![All parts: front, back and 3/4](renders/parts_board.jpg)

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

Large files (`.glb`, images) are stored with Git LFS. Run `git lfs install` before cloning.
