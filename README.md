# Character 3D models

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
| `models/shoes/` | Paint-splattered white canvas sneakers (left + mirrored right) |
| `models/accessories/` | Red thread bracelet |
| `assembled/` | All parts fitted on the body in one `.blend` and `.glb` |
| `renders/` | Turnaround and parts boards |
| `scripts/` | Blender scripts that fit and assemble the parts |

## How the parts were made

- **Body and head:** Hunyuan3D v3 multiview (4 views each), from `references/base/`.
- **Every other part:** a four-view sheet made with Seedream 5.5 from the outfit sheets, cut into four views, then Hunyuan3D v3 multiview.
- **Bracelet:** built in Blender by script.
- **Assembly:** each part is scaled and placed on the body in Blender (`scripts/assemble.py`).

Large files (`.glb`, `.blend`, images) are stored with Git LFS. Run `git lfs install` before cloning.
