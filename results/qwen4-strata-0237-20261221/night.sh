# night.sh <config suffix> [full]: load, RAM, speed, wrong questions x3, optional full accuracy test. RAM guard: free < 2.5 GB -> unload.
cd /d/DualGPU/results/qwen4-strata-0237-20261221
n=$1; LOG=night-$n.log; : > $LOG
( while ! grep -q "NIGHT DONE" $LOG; do f=$(powershell -NoProfile -Command "[math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB,1)"); if awk -v f="$f" 'BEGIN{exit !(f+0<2.5)}'; then curl -s -X POST -H "Content-Type: application/json" -d '{"slot":0}' http://127.0.0.1:7860/api/stop >/dev/null; echo "$(date +%T) RAM GUARD: $f GB free, unloaded" >> $LOG; break; fi; sleep 5; done ) &
bash speed3.sh $n >> $LOG 2>&1
powershell -NoProfile -Command "\$p=Get-Process strata -EA SilentlyContinue; 'RAM engine {0:N1} GB, free {1:N1} GB' -f ((\$p|measure WorkingSet64 -Sum).Sum/1GB),((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB)" >> $LOG
if grep -q "== $n: ready" $LOG && ! grep -q "RAM GUARD" $LOG; then
  P=$(curl -s http://127.0.0.1:7860/api/status | python -c "import sys,json;print(json.load(sys.stdin)['slots'][0]['port'])")
  export EVAL_THINKING=1 EVAL_TOKEN_SCALE=5
  python -X utf8 -I wrongq.py $P $n >> $LOG 2>&1
  [ "$2" = full ] && (cd /d/DualGPU && python -X utf8 -I -u tools/eval/run_eval_hard.py --port $P --label night-$n${3:+-$3} --no-expert --out-dir D:/DualGPU/results/qwen4-strata-0237-20261221/hard) >> $LOG 2>&1
fi
echo "$(date +%T) NIGHT DONE" >> $LOG; tail -c 9000 $LOG | grep -E "==|RAM|read code|write|WRONG|RIGHT .*\||overall|scores|Trace|Error|DONE" | cut -c1-170
