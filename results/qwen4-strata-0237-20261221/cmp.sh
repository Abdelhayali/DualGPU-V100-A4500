cd /d/DualGPU
R=D:/DualGPU/results/qwen4-strata-0237-20261221
health() { curl -s http://127.0.0.1:7860/api/status | python -c "import sys,json;print(json.load(sys.stdin)['slots'][0]['health'])" 2>/dev/null; }
port() { curl -s http://127.0.0.1:7860/api/status | python -c "import sys,json;print(json.load(sys.stdin)['slots'][0]['port'])"; }
export EVAL_THINKING=1 EVAL_TOKEN_SCALE=5
until grep -q "overall\|Traceback" $R/repro991.log; do sleep 3; done
echo "$(date +%T) == trace on the old engine"
python -I $R/trace-search.py $(port) old0174
curl -s -X POST -H "Content-Type: application/json" -d '{"slot":0}' http://127.0.0.1:7860/api/stop >/dev/null; sleep 15
curl -s -X POST -H "Content-Type: application/json" -d '{"id":"qwen4-35b-a3b","preset":"strata-0237-ud-q4kxl-both-exact-dflash2-1m","kernel":"strata-q4-0177","params":[],"slot":0}' http://127.0.0.1:7860/api/start >/dev/null
sleep 30; until [ "$(health)" = ready ] || [ "$(health)" = stopped ]; do sleep 10; done; echo "$(date +%T) == S4 back: $(health)"
python -I $R/trace-search.py $(port) s4
echo CMP DONE
