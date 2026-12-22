# b3.sh <suffix>...: load, speed, 240 paired questions (tools/eval/bench3), RAM guard 2.5 GB
cd /d/DualGPU/results/qwen4-strata-0237-20261221
until grep -q "CODING DONE" coding-s6-q8t-resident.log 2>/dev/null; do sleep 20; done
for n in "$@"; do LOG=b3-$n.log; : > $LOG
( while ! grep -q "B3 DONE" $LOG; do f=$(powershell -NoProfile -Command "[math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB,1)"); if awk -v f="$f" 'BEGIN{exit !(f+0<2.5)}'; then curl -s -X POST -H "Content-Type: application/json" -d '{"slot":0}' http://127.0.0.1:7860/api/stop >/dev/null; echo "RAM GUARD: $f GB free, unloaded" >> $LOG; break; fi; sleep 5; done ) &
until [ -d D:/DualGPU/models/qwen4-35b-a3b/strata/pack-Q8_0/tokenizer ] || [ "${n#q8}" = "$n" ]; do sleep 20; done
bash speed3.sh $n >> $LOG 2>&1
if grep -q "== $n: ready" $LOG && ! grep -q "RAM GUARD" $LOG; then
  powershell -NoProfile -Command "\$p=Get-Process strata; 'RAM engine {0:N1} GB, free {1:N1} GB' -f ((\$p|measure WorkingSet64 -Sum).Sum/1GB),((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB)" >> $LOG
  P=$(curl -s http://127.0.0.1:7860/api/status | python -c "import sys,json;print(json.load(sys.stdin)['slots'][0]['port'])")
  (cd /d/DualGPU/tools/eval/bench3 && python -X utf8 -u run.py --port $P --label B240-$n --items items20.jsonl --effort "" --max-tokens 100000) >> $LOG 2>&1
fi
echo "B3 DONE" >> $LOG
done
cd /d/DualGPU/tools/eval/bench3 && python -X utf8 score.py $(for n in "$@"; do echo B240-$n; done)
