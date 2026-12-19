#!/bin/bash
# hard suite at 512K: no draft layer, then DMTP-5 with margin 3 + guards
cd /d/DualGPU; R=results/nemochonk-strata-20261219
one(){ tag=$1; cfg=$2; shift 2
  wmic process where "name='python.exe'" get commandline,processid 2>/dev/null | grep "serve.server" | awk '{print $NF}' | while read p; do taskkill //PID $p //F //T >/dev/null 2>&1; done; taskkill //IM strata-nemochonk.exe //F >/dev/null 2>&1; for i in $(seq 1 30); do tasklist | grep -q strata-nemochonk || break; sleep 2; done; sleep 3
  L=$(python -I -c "import json;print(json.load(open('D:/DualGPU/$R/$cfg'))['log'])"); rm -f "$L"
  cd kernel/strata-control-0185; (env "$@" NCX_PEER_HEAT=D:/DualGPU/models/nemochonk-strata/compact-use.bin CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=1,0 ./python/python.exe -m serve.server --engine strata --config D:/DualGPU/$R/$cfg --port 8910 --no-api-key --host 127.0.0.1 > D:/DualGPU/$R/serve-$tag.log 2>&1 &); for i in $(seq 1 130); do sleep 5; curl -s localhost:8910/health 2>/dev/null | grep -q '"loaded": true' && break; grep -q -i "EngineDied\|Traceback" /d/DualGPU/$R/serve-$tag.log && break; done; cd /d/DualGPU
  echo "== $tag loaded: $(curl -s -m 5 localhost:8910/health | head -c 120)"
  EVAL_THINKING=1 EVAL_TOKEN_SCALE=50 EVAL_EFFORT=xhigh python -I tools/eval/run_eval_hard.py --port 8910 --label nemochonk-compact-$tag-xhigh --out-dir D:/DualGPU/$R/hard > $R/hard-$tag.log 2>&1
  tail -11 $R/hard-$tag.log
}
one 512k-nodraft nc-hard-512k-nodraft.json NCX_DUMMY=1
#                                                                                                                       
