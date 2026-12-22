# hard-only.sh <label>: full accuracy test (no expert section) on the loaded model, thinking on, 5x room, RAM guard 2.5 GB
cd /d/DualGPU/results/qwen4-strata-0237-20261221; L=$1; LOG=hard-$L.log; : > $LOG
P=$(curl -s http://127.0.0.1:7860/api/status | python -c "import sys,json;print(json.load(sys.stdin)['slots'][0]['port'])" | tr -d '\r')
( while ! grep -q "HARD DONE" $LOG; do f=$(powershell -NoProfile -Command "[math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB,1)"); if awk -v f="$f" 'BEGIN{exit !(f+0<2.5)}'; then curl -s -X POST -H "Content-Type: application/json" -d '{"slot":0}' http://127.0.0.1:7860/api/stop >/dev/null; echo "RAM GUARD: $f GB free, unloaded" >> $LOG; break; fi; sleep 5; done ) &
(cd /d/DualGPU && EVAL_THINKING=1 EVAL_TOKEN_SCALE=5 python -X utf8 -I -u tools/eval/run_eval_hard.py --port $P --label $L --no-expert --out-dir D:/DualGPU/results/qwen4-strata-0237-20261221/hard) >> $LOG 2>&1
echo "HARD DONE" >> $LOG
