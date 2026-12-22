# coding.sh <suffix>...: load, speed, coding section twice (thinking on, 5x), RAM guard 2.5 GB
cd /d/DualGPU/results/qwen4-strata-0237-20261221
for n in "$@"; do LOG=coding-$n.log; : > $LOG
( while ! grep -q "CODING DONE" $LOG; do f=$(powershell -NoProfile -Command "[math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB,1)"); if awk -v f="$f" 'BEGIN{exit !(f+0<2.5)}'; then curl -s -X POST -H "Content-Type: application/json" -d '{"slot":0}' http://127.0.0.1:7860/api/stop >/dev/null; echo "RAM GUARD: $f GB free, unloaded" >> $LOG; break; fi; sleep 5; done ) &
bash speed3.sh $n >> $LOG 2>&1
if grep -q "== $n: ready" $LOG && ! grep -q "RAM GUARD" $LOG; then
  P=$(curl -s http://127.0.0.1:7860/api/status | python -c "import sys,json;print(json.load(sys.stdin)['slots'][0]['port'])")
  for r in 1 2; do (cd /d/DualGPU && EVAL_THINKING=1 EVAL_TOKEN_SCALE=5 python -X utf8 -I -u tools/eval/run_eval_hard.py --port $P --label coding-$n-r$r --sections coding --out-dir D:/DualGPU/results/qwen4-strata-0237-20261221/hard) >> $LOG 2>&1; done
fi
echo "CODING DONE" >> $LOG; echo "### $n"; grep -E "==|read code|temp 0 write (code|prose|reason)|WRONG|overall|GUARD|Trace" $LOG | cut -c1-120; done
