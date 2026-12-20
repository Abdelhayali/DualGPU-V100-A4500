#!/bin/bash
# run.sh <tag> <ctx> <tmax> [ENV=VAL ...] [-- extra engine args] : start the hybrid engine behind the Control server on 8910 and wait until it is loaded
cd /d/DualGPU; R=results/nemochonk-speed-20261220; tag=$1; ctx=$2; tmax=$3; shift 3
envs=(); extra=()
while [ $# -gt 0 ]; do if [ "$1" = "--" ]; then shift; extra=("$@"); break; fi; envs+=("$1"); shift; done
wmic process where "name='python.exe'" get commandline,processid 2>/dev/null | grep "serve.server" | grep -v openagentd | awk '{print $NF}' | while read p; do taskkill //PID $p //F //T >/dev/null 2>&1; done
taskkill //IM strata-nemochonk.exe //F >/dev/null 2>&1; for i in $(seq 1 30); do tasklist | grep -q strata-nemochonk || break; sleep 2; done; sleep 3
rm -f results/logs/ncs-$tag.log
python - "$tag" "$ctx" "$tmax" "${extra[@]}" <<'PY'
import json,sys
tag,ctx,tmax=sys.argv[1:4]; extra=sys.argv[4:]
c={"exe":"D:/DualGPU/kernel/strata-nemochonk-0185-hybrid/strata-nemochonk.exe",
 "args":["--model","D:/DualGPU/models/nemochonk-strata/NemoChonk-Nano-95B-A7B-Compact.strata","--ctx",ctx,"--peer-device","1","--tmax",tmax]+extra,
 "cwd":"D:/DualGPU/kernel/strata-control-0185","tokenizer":"D:/DualGPU/models/nemochonk-strata/serve-tokenizer","model_name":"nemochonk-nano-95b-a7b",
 "log":f"D:/DualGPU/results/logs/ncs-{tag}.log","cuda":12}
import os
if os.environ.get("NC_DMTP"): c["nemochonk_dmtp5"]="D:/DualGPU/models/nemochonk-strata/NemoChonk-Nano-95B-A7B-DMTP5.strata"
json.dump(c,open(f"D:/DualGPU/results/nemochonk-speed-20261220/cfg-{tag}.json","w"),indent=1)
PY
cd kernel/strata-control-0185
(env NCX_PEER_HEAT=D:/DualGPU/models/nemochonk-strata/compact-use.bin CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=1,0 "${envs[@]}" ./python/python.exe -m serve.server --engine strata --config D:/DualGPU/$R/cfg-$tag.json --port 8910 --no-api-key --host 127.0.0.1 > D:/DualGPU/$R/serve-$tag.log 2>&1 &)
for i in $(seq 1 150); do sleep 5; curl -s localhost:8910/health 2>/dev/null | grep -q '"loaded": true' && break; grep -q -i "EngineDied\|Traceback" /d/DualGPU/$R/serve-$tag.log && break; done
cd /d/DualGPU; grep "PLAN\|peer hybrid: [0-9]\|experts: PEER\|READY" results/logs/ncs-$tag.log | cut -c1-230
