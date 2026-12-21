cd /d/DualGPU
health() { curl -s http://127.0.0.1:7860/api/status | python -c "import sys,json;print(json.load(sys.stdin)['slots'][0]['health'])" 2>/dev/null; }
curl -s -X POST -H "Content-Type: application/json" -d '{"slot":0}' http://127.0.0.1:7860/api/stop >/dev/null; sleep 15
curl -s -X POST -H "Content-Type: application/json" -d '{"id":"qwen4-35b-a3b","preset":"strata-ud-q4kxl-a4500-1m","kernel":"strata-q4-0177","params":[{"flag":"--strata-config","value":"configs/strata/qwen4-a4500-q4-1m.json","on":true}],"slot":0}' http://127.0.0.1:7860/api/start >/dev/null
sleep 30; until [ "$(health)" = ready ] || [ "$(health)" = stopped ]; do sleep 10; done; echo "$(date +%T) == old 99.1 setup (0.1.74): $(health)"
P=$(curl -s http://127.0.0.1:7860/api/status | python -c "import sys,json;print(json.load(sys.stdin)['slots'][0]['port'])")
EVAL_THINKING=1 EVAL_TOKEN_SCALE=5 python -I -u tools/eval/run_eval_hard.py --port $P --label repro-strata0226-a4500-q4kxl-mtp4-1m-thinking-on-5x --no-expert --out-dir D:/DualGPU/results/qwen4-strata-0237-20261221/hard
curl -s -X POST -H "Content-Type: application/json" -d '{"slot":0}' http://127.0.0.1:7860/api/stop >/dev/null; sleep 15
curl -s -X POST -H "Content-Type: application/json" -d '{"id":"qwen4-35b-a3b","preset":"strata-0237-ud-q4kxl-both-exact-dflash2-1m","kernel":"strata-q4-0177","params":[],"slot":0}' http://127.0.0.1:7860/api/start >/dev/null
sleep 30; until [ "$(health)" = ready ] || [ "$(health)" = stopped ]; do sleep 10; done; echo "$(date +%T) == S4 back: $(health)"; echo REPRO DONE
