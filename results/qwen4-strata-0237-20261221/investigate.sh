cd /d/DualGPU
OUT=results/qwen4-strata-0237-20261221/hard
port() { curl -s http://127.0.0.1:7860/api/status | python -c "import sys,json;print(json.load(sys.stdin)['slots'][0]['port'])"; }
health() { curl -s http://127.0.0.1:7860/api/status | python -c "import sys,json;print(json.load(sys.stdin)['slots'][0]['health'])" 2>/dev/null; }
echo "$(date +%T) A: 0.2.37 UD-Q4_K_XL DFlash2 (loaded), old test conditions (5x, no effort setting)"
EVAL_THINKING=1 EVAL_TOKEN_SCALE=5 python -I -u tools/eval/run_eval_hard.py --port $(port) --label A-0237-ud-dflash2-5x --sections coding --out-dir $OUT
echo "$(date +%T) A done; loading B: 0.2.37 with the old 99.1 config (MTP drafter, Q8 table)"
curl -s -X POST -H "Content-Type: application/json" -d '{"slot":0}' http://127.0.0.1:7860/api/stop >/dev/null; sleep 15
curl -s -X POST -H "Content-Type: application/json" -d '{"id":"qwen4-35b-a3b","preset":"strata-ud-q4kxl-a4500-1m","kernel":"strata-q4-0177","params":[{"flag":"--strata-config","value":"configs/strata/test-qwen4-a4500-0237-ud-q4kxl-oldcfg.json","on":true}],"slot":0}' http://127.0.0.1:7860/api/start; echo
sleep 30; until [ "$(health)" = ready ] || [ "$(health)" = stopped ]; do sleep 10; done
echo "$(date +%T) B $(health)"
EVAL_THINKING=1 EVAL_TOKEN_SCALE=5 python -I -u tools/eval/run_eval_hard.py --port $(port) --label B-0237-ud-oldcfg-5x --sections coding --out-dir $OUT
echo "$(date +%T) B done"
