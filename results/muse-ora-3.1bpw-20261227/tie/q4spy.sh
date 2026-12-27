# q4.sh <label> <config> <port> [reps] [ENV=val|-draft ...]: asks the question "intervals" with a variant of a config, temperature 0 unless EVAL_TEMP is set
cd /d/DualGPU; R=results/muse-ora-3.1bpw-20261227; L=$1; C=$2; P=$3; N=$4; shift 4
python - "$C" "D:/DualGPU/$R/q4-$L.json" "$L" "$@" <<'PY'
import json,sys
c=json.load(open(sys.argv[1])); c['log']='D:/DualGPU/results/logs/q4-%s.log'%sys.argv[3]
for a in sys.argv[4:]:
    if a=='-draft': i=c['args'].index('--draft'); del c['args'][i:i+2]
    elif a.startswith('exe='): c['exe']=a[4:]
    elif a.startswith('model='): c['args'][c['args'].index('--model')+1]=a[6:]
    else: k,_,v=a.partition('='); c['env'][k]=v
json.dump(c,open(sys.argv[2],'w'),indent=1)
PY
CW=$(python -c "import json;print(json.load(open('D:/DualGPU/$R/q4-$L.json'))['cwd'])" | tr -d '\r')
(cd "$CW" && exec python D:/DualGPU/results/muse-ora-3.1bpw-20261227/tie/spy_server.py D:/DualGPU/results/muse-ora-3.1bpw-20261227/tie/wire-$L.txt --engine strata --config "D:/DualGPU/$R/q4-$L.json" --port $P --no-api-key --host 127.0.0.1) > $R/q4-$L.server.log 2>&1 &
for i in $(seq 60); do sleep 3; curl -s -m 3 http://127.0.0.1:$P/v1/models | grep -q muse && break; done
EVAL_THINKING=1 EVAL_EFFORT=${EFFORT:-xhigh} EVAL_TOKEN_SCALE=50 python -X utf8 -I -u tools/eval/rerun_tasks.py --port $P --reps $N --label $L --out $R/q4-$L.out.json intervals | grep -E "RIGHT|WRONG| of " | cut -c1-140 | sed "s/^/$L: /"
W=$(netstat -ano | grep "127.0.0.1:$P .*LISTENING" | awk '{print $5}' | head -1); [ -n "$W" ] && taskkill //T //F //PID $W >/dev/null 2>&1; sleep 4
