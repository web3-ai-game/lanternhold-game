#!/bin/bash
# Blender 單一佇列＋記憶體護欄：整機用量上限 85%。可用低於 20% 先等；執行中 Blender 超過 4GB 或系統可用低於 15% 就中止它
cd "$(dirname "$0")"; S=$1; shift; L=/tmp/oece_blender.lock
free() { memory_pressure -Q | awk '/percentage/{gsub("%","");print $NF}'; }
until mkdir $L 2>/dev/null; do P=$(cat $L/pid 2>/dev/null); [ -n "$P" ] && ! kill -0 $P 2>/dev/null && rm -rf $L; sleep 2; done; echo $$ > $L/pid; trap 'rm -rf $L' EXIT
for i in $(seq 60); do [ "$(free)" -ge 20 ] && break; [ $i = 1 ] && echo "EXPORT- 等記憶體 $(free)%"; [ $i = 60 ] && { echo "EXPORT- 記憶體不足，放棄"; exit 3; }; sleep 5; done
O=$(mktemp); nice -n 10 /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -t 10 -P blend/$S.py -- "$@" >$O 2>&1 </dev/null & B=$!; M=0
while kill -0 $B 2>/dev/null; do R=$(( $(ps -o rss= -p $B || echo 0)/1024 )); [ $R -gt $M ] && M=$R; if [ $R -gt 4096 ] || [ "$(free)" -lt 15 ]; then kill -9 $B; echo "EXPORT- 護欄中止 Blender ${R}MB 可用 $(free)%"; fi; sleep 1; done
grep -E "EXPORT-|Error|line [0-9]+, in|rror:" $O; echo "EXPORT- 峰值 ${M}MB 可用 $(free)%"; rm -f $O
