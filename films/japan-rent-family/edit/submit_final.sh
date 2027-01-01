#!/bin/sh
# Final (preset cel = fast cel final, 1080x1920) through the shared queue, v2 (bean2) scripts. Run from the repo root.
Q="python3 templates/blender/tools/renderq.py submit --film japan-rent-family --preset cel --priority 50"
F=films/japan-rent-family
$Q --script $F/shots/home2.py    --out $F/frames/s01 --start 1   --end 95
$Q --script $F/shots/wedding2.py --out $F/frames/s02 --start 96  --end 193
$Q --script $F/shots/office2.py  --out $F/frames/s03 --start 194 --end 400
$Q --script $F/shots/wedding2.py --out $F/frames/s04 --start 401 --end 504
$Q --script $F/shots/school2.py  --out $F/frames/s05 --start 505 --end 634
$Q --script $F/shots/home2.py    --out $F/frames/s06 --start 635 --end 1322
