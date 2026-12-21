curl -s -X POST http://127.0.0.1:7860/api/start -H "Content-Type: application/json" -d '{"id":"nemochonk-nano-95b","preset":"nemochonk-compact-hybrid-both-512k","kernel":"strata-nemochonk","params":[{"flag":"--strata-config","value":"configs/strata/test-0236-pf-len1.json","on":true}],"slot":0}' >/dev/null
for i in $(seq 1 150); do sleep 4; h=$(curl -s http://127.0.0.1:7860/api/status | python -c "import json,sys;print(json.load(sys.stdin)['slots'][0]['health'])"); [ "$h" = ready ] && break; done; echo "model: $h"
cd /d/DualGPU/tools/eval
EVAL_THINKING=1 EVAL_EFFORT=medium python -I run_eval_hard.py --label nemochonk-0236-hybrid-pf-256k-dmtp5-len1-medium --port 8899 --no-expert --out-dir /d/DualGPU/results/nemochonk-strata-0236-20261221/hard
