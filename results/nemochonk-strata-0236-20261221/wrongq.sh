# usage: wrongq.sh <config> ... : per setup load, speed test, 7 wrong questions x3 (5 min stop per answer)
R=/d/DualGPU/results/nemochonk-strata-0236-20261221
Q=("roman_parse" "Write exactly 3 sentences about the ocea" "Write a haiku-like poem of exactly 3 lin" "Describe a cat in exactly 25 words" "Write three bullet points ('- ') about r" "Spell the word 'strawberry' backwards" "Output the numbers from 1 to 20, separat")
for C in "$@"; do
  if [ "$C" = old ]; then P='[]'; else P='[{"flag":"--strata-config","value":"configs/strata/test-0236-'$C'.json","on":true}]'; fi
  curl -s -X POST http://127.0.0.1:7860/api/stop -H "Content-Type: application/json" -d '{"slot":0}' >/dev/null; sleep 8
  curl -s -X POST http://127.0.0.1:7860/api/start -H "Content-Type: application/json" -d "{\"id\":\"nemochonk-nano-95b\",\"preset\":\"nemochonk-compact-hybrid-both-512k\",\"kernel\":\"strata-nemochonk\",\"params\":$P,\"slot\":0}" >/dev/null
  for i in $(seq 1 150); do sleep 4; h=$(curl -s http://127.0.0.1:7860/api/status | python -c "import json,sys;print(json.load(sys.stdin)['slots'][0]['health'])"); [ "$h" = ready ] && break; done
  echo "== $C: $h"
  python /d/DualGPU/results/nemochonk-speed-20261220/nc_speed.py 8900 400 0 2 2>&1 | grep -E "tok/s" | sed 's/^/  speed /'
  cd /d/DualGPU/tools/eval
  for q in "${Q[@]}"; do for r in 1 2 3; do
    f=$R/wq-$C-$(echo "$q" | tr -cd 'a-z' | cut -c1-12)-$r
    EVAL_THINKING=1 EVAL_EFFORT=medium timeout 1800 python rerun_tasks.py --port 8899 --reps 1 --label wq-$C --out $f.json "$q" > $f.log 2>&1 || echo "  ${q:0:30} run $r: LOOP (stopped after 30 min)"
    grep -aE "RIGHT|WRONG" $f.log | sed -E "s/^ *\[1\] [a-z]+ +//" | sed "s/^/  run $r: /" | cut -c1-105
  done; done
done
