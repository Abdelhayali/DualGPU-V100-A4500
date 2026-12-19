#!/bin/bash
cd /d/DualGPU; R=results/nemochonk-strata-20261219
for t in 128 512; do
  wmic process where "name='python.exe'" get commandline,processid 2>/dev/null | grep "serve.server" | grep -v openagentd | awk '{print $NF}' | while read p; do taskkill //PID $p //F //T >/dev/null 2>&1; done; taskkill //IM strata-nemochonk.exe //F >/dev/null 2>&1; for i in $(seq 1 30); do tasklist | grep -q strata-nemochonk || break; sleep 2; done; sleep 3
  rm -f results/logs/nc-pf-512k-t$t.log
  cd kernel/strata-control-0185; (NCX_PEER_HEAT=D:/DualGPU/models/nemochonk-strata/compact-use.bin CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=1,0 ./python/python.exe -m serve.server --engine strata --config D:/DualGPU/$R/nc-pf-512k-t$t.json --port 8910 --no-api-key --host 127.0.0.1 > D:/DualGPU/$R/serve-pf-t$t.log 2>&1 &); for i in $(seq 1 130); do sleep 5; curl -s localhost:8910/health 2>/dev/null | grep -q '"loaded": true' && break; grep -q -i "EngineDied\|Traceback" /d/DualGPU/$R/serve-pf-t$t.log && break; done; cd /d/DualGPU
  echo "== 512K, prefill batch $t"; grep "PLAN\|peer hybrid: [0-9]\|staging\|READY" results/logs/nc-pf-512k-t$t.log | cut -c1-190
  sed -i 's/"model":"nemochonk-nano-95b",//' $R/nc_prefill.py
  python -I $R/nc_prefill.py 8910 1500 8000 32000 2>&1
  python -I $R/nc_speed.py 8910 400 2>&1 | tail -4 | cut -c1-80
  grep "prefill:" results/logs/nc-pf-512k-t$t.log | tail -1 | cut -c1-140
done
