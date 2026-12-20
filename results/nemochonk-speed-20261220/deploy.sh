#!/bin/bash
# stop the test server + engine, then copy the fresh build into the engine folder
wmic process where "name='python.exe'" get commandline,processid 2>/dev/null | grep "serve.server" | grep -v openagentd | awk '{print $NF}' | while read p; do taskkill //PID $p //F //T >/dev/null 2>&1; done
taskkill //IM strata-nemochonk.exe //F >/dev/null 2>&1; for i in $(seq 1 30); do tasklist | grep -q strata-nemochonk || break; sleep 2; done; sleep 2
cp /d/DualGPU/kernel/build-nemochonk-hybrid/ncx.exe /d/DualGPU/kernel/strata-nemochonk-0185-hybrid/strata-nemochonk.exe && echo deployed
