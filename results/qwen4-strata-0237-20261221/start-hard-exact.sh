cd /d/DualGPU
until [ "$(curl -s http://127.0.0.1:7860/api/status | python -c "import sys,json;print(json.load(sys.stdin)['slots'][0]['health'])" 2>/dev/null)" = ready ]; do sleep 10; done
P=$(curl -s http://127.0.0.1:7860/api/status | python -c "import sys,json;print(json.load(sys.stdin)['slots'][0]['port'])")
echo "loaded, port $P"
EVAL_THINKING=1 EVAL_EFFORT=xhigh python -I -u tools/eval/run_eval_hard.py --port $P --label qwen4-q4ks-0237-exact-xhigh --out-dir results/qwen4-strata-0237-20261221/hard
