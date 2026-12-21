cd /d/DualGPU/results/qwen4-strata-0237-20261221
bash speed3.sh s4-dflash2-peer
cd /d/DualGPU
P=$(curl -s http://127.0.0.1:7860/api/status | python -c "import sys,json;print(json.load(sys.stdin)['slots'][0]['port'])")
echo "$(date +%T) == coding on s4"
EVAL_THINKING=1 EVAL_TOKEN_SCALE=5 python -I -u tools/eval/run_eval_hard.py --port $P --label S4-0237-ud-exact-dflash2-peer --sections coding --out-dir D:/DualGPU/results/qwen4-strata-0237-20261221/hard
echo "$(date +%T) S4 DONE"
