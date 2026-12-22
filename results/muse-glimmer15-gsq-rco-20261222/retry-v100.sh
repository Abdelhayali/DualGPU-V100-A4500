# retry-v100.sh <hard label> <strata config>: once that V100 hard suite is done, start the same server again and retry the missed questions (wrong-retry.sh)
R=D:/DualGPU/results/muse-glimmer15-gsq-rco-20261222; L=$1; C=$2; P=8910; cd /d/DualGPU/results/muse-glimmer15-gsq-rco-20261222
until grep -q "HARD DONE" hard-$L.log; do sleep 5; done; sleep 12
CW=$(python -c "import json;print(json.load(open('$C'))['cwd'])" | tr -d '\r')
(cd "$CW" && exec python -m serve.server --engine strata --config "$C" --port $P --no-api-key --host 127.0.0.1) > retry-$L.server.log 2>&1 &
for i in $(seq 100); do sleep 3; curl -s -m 3 http://127.0.0.1:$P/v1/models | grep -q muse && break; done
bash wrong-retry.sh $L $P
W=$(netstat -ano | grep "127.0.0.1:$P .*LISTENING" | awk '{print $5}' | head -1); [ -n "$W" ] && taskkill //T //F //PID $W >/dev/null 2>&1
cat retry-$L/retry.log | cut -c1-160
