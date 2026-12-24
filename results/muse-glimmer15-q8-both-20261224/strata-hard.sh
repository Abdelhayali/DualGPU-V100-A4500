# strata-hard.sh <label> <strata config json> <port>: hard suite (no expert section) through the Strata server; thinking on, xhigh, full answer room;
# every answer is also written to hard-<label>.live.txt while the model writes it
# (EVAL_TOKEN_SCALE=50), temperature 0; RAM guard 2.5 GB; the server is stopped at the end
R=D:/DualGPU/results/muse-glimmer15-q8-both-20261224; L=$1; C=$2; P=$3; LOG=$R/hard-$L.log; : > $LOG
CW=$(python -c "import json;print(json.load(open('$C'))['cwd'])" | tr -d '\r')
(cd "$CW" && exec python -m serve.server --engine strata --config "$C" --port $P --no-api-key --host 127.0.0.1) > $R/hard-$L.server.log 2>&1 &
for i in $(seq 400); do sleep 3; curl -s -m 3 http://127.0.0.1:$P/v1/models | grep -q muse && break; done   # a 28 GiB file can take 6 minutes to load from the disk
nvidia-smi --query-gpu=name,memory.used --format=csv,noheader >> $LOG
stop() { W=$(netstat -ano | grep "127.0.0.1:$P .*LISTENING" | awk '{print $5}' | head -1); [ -n "$W" ] && taskkill //T //F //PID $W >/dev/null 2>&1; }
( while ! grep -q "HARD DONE" $LOG; do f=$(powershell -NoProfile -Command "[math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB,1)"); if awk -v f="$f" 'BEGIN{exit !(f+0<2.5)}'; then stop; echo "RAM GUARD: $f GB free, stopped" >> $LOG; break; fi; sleep 5; done ) &
(cd /d/DualGPU && EVAL_LIVE=$R/hard-$L.live.txt EVAL_THINKING=1 EVAL_EFFORT=xhigh EVAL_TOKEN_SCALE=50 python -X utf8 -I -u tools/eval/run_eval_hard.py --port $P --label $L --no-expert --out-dir $R/hard) >> $LOG 2>&1
echo "HARD DONE" >> $LOG; stop
