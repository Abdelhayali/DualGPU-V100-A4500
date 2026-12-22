# coding-sampled.sh <suffix> <passes> <temp>: load, then the coding section <passes> times at <temp> with seeds 1..n (temp 0 = greedy). RAM guard 2.5 GB
cd /d/DualGPU/results/qwen4-strata-0237-20261221; n=$1; k=$2; T=$3; LOG=codingT$T-$n.log; : > $LOG
( while ! grep -q "SAMPLED DONE" $LOG; do f=$(powershell -NoProfile -Command "[math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB,1)"); if awk -v f="$f" 'BEGIN{exit !(f+0<2.5)}'; then curl -s -X POST -H "Content-Type: application/json" -d '{"slot":0}' http://127.0.0.1:7860/api/stop >/dev/null; echo "RAM GUARD: $f GB free, unloaded" >> $LOG; break; fi; sleep 5; done ) &
bash speed3.sh $n >> $LOG 2>&1
if grep -q "== $n: ready" $LOG; then
  P=$(curl -s http://127.0.0.1:7860/api/status | python -c "import sys,json;print(json.load(sys.stdin)['slots'][0]['port'])" | tr -d '\r')
  for r in $(seq 1 $k); do grep -q "RAM GUARD" $LOG && break
    (cd /d/DualGPU && EVAL_THINKING=1 EVAL_TOKEN_SCALE=5 EVAL_TEMPERATURE=$T EVAL_SEED=$r python -X utf8 -I -u tools/eval/run_eval_hard.py --port $P --label codingT$T-$n-s$r --sections coding --out-dir D:/DualGPU/results/qwen4-strata-0237-20261221/hard) >> $LOG 2>&1; done
fi
echo "SAMPLED DONE" >> $LOG
