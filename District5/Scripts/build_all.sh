#!/bin/bash
# Rebuild all (or matching) models on 4 cores: ./build_all.sh 'SM_*'
cd "$(dirname "$0")"; PY=${BL:-python3}
for i in 0 1 2 3; do $PY 03_build_models.py --only "${1:-SM_*}" --shard $i/4 2>&1 | grep -E "Error|Trace|File|missing|line " & done; wait
