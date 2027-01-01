# hard.sh: after the Q8 run and with Muse back: FROST3.5 in Tundra 0.3.1 on the A4500, 1M context (int8 KV, 32K cells on the card), full hard suite (thinking on, xhigh, temp 0, 50x room). RAM guard 4 GB.
cd /d/DualGPU; R=D:/DualGPU/results/tundra-frost35-20270102; LOG=$R/hard.log; P=8920; : > $LOG
# the experts must fit in RAM, or the engine reads them from the disk (about 5x slower): wait for 36 GB free
until grep -q "MUSE BACK\|MUSE NOT BACK" results/qwen4-q8-hard-20270102/hard.log; do sleep 10; done
for i in $(seq 60); do f=$(powershell -NoProfile -Command "[math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB,1)" | tr -d "\r"); awk -v f="$f" 'BEGIN{exit !(f+0>=34)}' && break; sleep 5; done; echo "free RAM before start: $f GB" >> $LOG
rm -f $R/final-1m.engine.log $R/hard.live.txt
python -I $R/mk.py $R/final-1m.json 1048576 direct --kv-resident 32768 --vram-reserve-mib 512 --conversation-cache-mib 2048
cd kernel/dl-tundra-031/ex; python terminal/strata.py serve --config $R/final-1m.json > $R/final-1m.server.log 2>&1 & S=$!; cd /d/DualGPU
stop() { w=$(cat /proc/$S/winpid 2>/dev/null); [ -n "$w" ] && taskkill //PID $w //T //F >/dev/null 2>&1; }; trap stop EXIT
ram() { powershell -NoProfile -Command "[math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB,1)" | tr -d '\r'; }
( while kill -0 $S 2>/dev/null; do f=$(ram); awk -v f="$f" 'BEGIN{exit !(f+0<4)}' && { echo "RAM GUARD: $f GB free, stopped" >> $LOG; stop; }; sleep 5; done ) &
for i in $(seq 240); do sleep 3; kill -0 $S 2>/dev/null || break; grep -q "^ready:" $R/final-1m.server.log && break; done
grep -q "^ready:" $R/final-1m.server.log || { echo "FROST DID NOT LOAD" | tee -a $LOG; exit 1; }
grep -q "experts via mmap" $R/final-1m.engine.log && { echo "FROST DID NOT LOAD in RAM (experts on the disk)" | tee -a $LOG; exit 1; }
echo "$(date +%T) ready, free RAM $(ram) GB" | tee -a $LOG
EVAL_LIVE=$R/hard.live.txt EVAL_THINKING=1 EVAL_EFFORT=xhigh EVAL_TOKEN_SCALE=50 python -X utf8 -I -u tools/eval/run_eval_hard.py --port $P --label qwen4-frost35-a4500-1m --no-expert --out-dir $R/hard >> $LOG 2>&1
echo "$(date +%T) HARD DONE, free RAM $(ram) GB" | tee -a $LOG; grep -E "WRONG|overall|GUARD" $LOG | cut -c1-200
