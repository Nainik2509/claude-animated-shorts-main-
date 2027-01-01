#!/bin/zsh
# Full overlap/pose check (every 2nd frame) + brand checks for all five location ranges -> qa/ovl-*.txt, review/overlap.txt
cd "$(dirname "$0")/../../.."
B=/Applications/Blender.app/Contents/MacOS/Blender; F=films/swiss-guinea-pig
rm -f $F/qa/ovl-*.txt
for r in "1 373 s1" "374 456 s3" "457 663 s4" "664 850 s5" "851 1122 s6"; do
  a=(${=r})
  OVL_STEP=${STEP:-2} $B -b -P $F/shots/film.py -- --preset preview --check --start $a[1] --end $a[2] --overlap $F/qa/ovl-$a[3].txt 2>&1 | grep -E "\[overlap\]|Error|Traceback"
done
$B -b -P $F/shots/film.py -- --preset preview --check --start 141 --end 373 --brand 2>&1 | grep -E "\[brand\]"
$B -b -P $F/shots/film.py -- --preset preview --check --start 664 --end 748 --brand 2>&1 | grep -E "\[brand\]"
