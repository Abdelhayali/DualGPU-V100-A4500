# runcfg.sh <label> <config-json or ""> : load UD-Q4_K_XL preset (optionally with another config), run the coding section (5x, thinking on)
cd /d/DualGPU
OUT=D:/DualGPU/results/qwen4-strata-0237-20261221/hard
health() { curl -s http://127.0.0.1:7860/api/status | python -c "import sys,json;print(json.load(sys.stdin)['slots'][0]['health'])" 2>/dev/null; }
for spec in "$@"; do
  label=${spec%%=*}; cfg=${spec#*=}
  curl -s -X POST -H "Content-Type: application/json" -d '{"slot":0}' http://127.0.0.1:7860/api/stop >/dev/null; sleep 15
  if [ -n "$cfg" ]; then P="[{\"flag\":\"--strata-config\",\"value\":\"$cfg\",\"on\":true}]"; else P="[]"; fi
  curl -s -X POST -H "Content-Type: application/json" -d "{\"id\":\"qwen4-35b-a3b\",\"preset\":\"strata-ud-q4kxl-a4500-1m\",\"kernel\":\"strata-q4-0177\",\"params\":$P,\"slot\":0}" http://127.0.0.1:7860/api/start >/dev/null
  sleep 30; until [ "$(health)" = ready ] || [ "$(health)" = stopped ]; do sleep 10; done
  echo "$(date +%T) == $label: $(health)"
  [ "$(health)" = ready ] || continue
  PORT=$(curl -s http://127.0.0.1:7860/api/status | python -c "import sys,json;print(json.load(sys.stdin)['slots'][0]['port'])")
  EVAL_THINKING=1 EVAL_TOKEN_SCALE=5 python -I -u tools/eval/run_eval_hard.py --port $PORT --label $label --sections coding --out-dir $OUT
done
echo "$(date +%T) ALL DONE"
