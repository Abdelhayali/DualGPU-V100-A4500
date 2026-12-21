cd /d/DualGPU
health() { curl -s http://127.0.0.1:7860/api/status | python -c "import sys,json;print(json.load(sys.stdin)['slots'][0]['health'])" 2>/dev/null; }
load() { curl -s -X POST -H "Content-Type: application/json" -d '{"slot":0}' http://127.0.0.1:7860/api/stop >/dev/null; sleep 15
  curl -s -X POST -H "Content-Type: application/json" -d "{\"id\":\"qwen4-35b-a3b\",\"preset\":\"$1\",\"kernel\":\"strata-q4-0177\",\"params\":[],\"slot\":0}" http://127.0.0.1:7860/api/start >/dev/null
  sleep 30; until [ "$(health)" = ready ] || [ "$(health)" = stopped ]; do sleep 10; done; echo "$(date +%T) == $1: $(health)"; }
load strata-ud-q4kxl-a4500-1m
P=$(curl -s http://127.0.0.1:7860/api/status | python -c "import sys,json;print(json.load(sys.stdin)['slots'][0]['port'])")
EVAL_THINKING=1 EVAL_TOKEN_SCALE=5 python -I -u tools/eval/run_eval_hard.py --port $P --label why-old0177-ifeval-search --sections ifeval search --out-dir D:/DualGPU/results/qwen4-strata-0237-20261221/hard 2>&1 | grep -E "WRONG|overall" | cut -c1-130
load strata-0237-ud-q4kxl-both-exact-dflash2-1m
echo "$(date +%T) OLD SEARCH DONE"
