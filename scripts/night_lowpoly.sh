#!/bin/bash
# Overnight: make light copies of every bloated Tripo model. Originals are never touched.
#   scripts/night_lowpoly.sh ["2026-12-03 22:00:00"]
# Writes models_lowpoly/<same path>_low.glb (original UVs) and _low_rebake.glb (fresh UVs + baked maps),
# plus renders/lowpoly/<name>.png and <name>_rebake.png (left: original, right: light copy).
cd "$(dirname "$0")/.." || exit 1
START="${1:-$(date +%Y-%m-%d) 22:00:00}"
TARGET=$(date -j -f "%Y-%m-%d %H:%M:%S" "$START" +%s) || exit 1
until [ "$(date +%s)" -ge "$TARGET" ]; do sleep 30; done   # no RAM use before the start time

GUARD="/Users/tamish/Library/Application Support/Claude/scratch-workspaces/7b4d12b5-0dcb-4014-be17-e0c92269ba6d/d1fb97de-338d-4119-842b-31f8e8877f0a/scratch-2026-11-25-59ab04/blue-hour-bedroom/scripts/guarded.sh"
LOG=renders/lowpoly/log.txt
mkdir -p renders/lowpoly
echo "$(date '+%H:%M:%S') START" >> $LOG

# path  target_triangles   (props first, then the character parts)
# hair and beard are NOT here on purpose: the user wants them exactly as generated. They stay full detail
# and get parented rigidly to the head bone, so they cost almost nothing per frame.
while read -r P N; do
  [ -z "$P" ] && continue
  OUT="models_lowpoly/${P%.glb}"; mkdir -p "$(dirname "$OUT")"; B=$(basename "${P%.glb}")
  for MODE in plain rebake; do
    EXTRA=""; SUF="_low"; IMG="renders/lowpoly/$B.png"
    [ $MODE = rebake ] && EXTRA="--rebake --tex 2048" && SUF="_low_rebake" && IMG="renders/lowpoly/${B}_rebake.png"
    caffeinate -i "$GUARD" 20 1800 blender -b -P scripts/lowpoly.py -- "$P" "$OUT$SUF.glb" "$N" $EXTRA --compare "$IMG" 2>&1 \
      | grep -E "LOWPOLY|GUARD|Error|Traceback" >> $LOG
  done
done <<'LIST'
models/props/record/record_player.glb 200000
models/props/notebook/sketchbook_kraft.glb 80000
models/accessories/bracelet_red_thread.glb 5000
models/shoes/sneaker_left.glb 30000
models/clothes/belt/belt.glb 15000
models/clothes/boxers/boxers.glb 20000
models/clothes/vest/vest.glb 50000
models/clothes/shirt/shirt.glb 60000
models/clothes/trousers/trousers.glb 60000
models/head/head.glb 80000
models/body/body.glb 120000
LIST
du -sh models_lowpoly >> $LOG
echo "$(date '+%H:%M:%S') DONE" >> $LOG
