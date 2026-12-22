# livetest.sh <config> <task...>: start the server, ask the named hard-suite questions once with live saving (EVAL_LIVE), stop the server
R=D:/DualGPU/results/muse-glimmer15-gsq-rco-20261222; C=$1; shift; P=8910
CW=$(python -c "import json;print(json.load(open('$C'))['cwd'])" | tr -d '\r')
(cd "$CW" && exec python -m serve.server --engine strata --config "$C" --port $P --no-api-key --host 127.0.0.1) > $R/livetest.server.log 2>&1 &
for i in $(seq 100); do sleep 3; curl -s -m 3 http://127.0.0.1:$P/v1/models | grep -q muse && break; done
rm -f $R/livetest.live.txt
(cd /d/DualGPU && EVAL_LIVE=$R/livetest.live.txt EVAL_THINKING=1 EVAL_EFFORT=xhigh EVAL_TOKEN_SCALE=50 python -X utf8 -u tools/eval/rerun_tasks.py --port $P --reps 1 --label livetest --out $R/livetest.json "$@") 2>&1 | cut -c1-300
W=$(netstat -ano | grep "127.0.0.1:$P .*LISTENING" | awk '{print $5}' | head -1); [ -n "$W" ] && taskkill //T //F //PID $W >/dev/null 2>&1
