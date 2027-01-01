# run.sh <label> <context> <direct|ram> "<sizes>" [extra engine args]: FROST3.5 in Tundra 0.3.1 on the A4500; speed test; RAM guard 5 GB; stops only the server it started
R=D:/DualGPU/results/tundra-frost35-20270102; L=$1; C=$2; IO=$3; Z=$4; shift 4; P=8920; X=/d/DualGPU/kernel/dl-tundra-031/ex
python -I $R/mk.py $R/$L.json $C $IO "$@"
cd $X; python terminal/strata.py serve --config $R/$L.json > $R/$L.server.log 2>&1 & S=$!
ram() { powershell -NoProfile -Command "[math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB,1)" | tr -d '\r'; }
stop() { w=$(cat /proc/$S/winpid 2>/dev/null); [ -n "$w" ] && taskkill //PID $w //T //F >/dev/null 2>&1; }
[ -n "$KEEP" ] || trap stop EXIT
( while kill -0 $S 2>/dev/null; do f=$(ram); awk -v f="$f" 'BEGIN{exit !(f+0<5)}' && { echo "RAM GUARD: $f GB free, stopped"; stop; }; sleep 5; done ) &
ok=; for i in $(seq 120); do sleep 2; kill -0 $S 2>/dev/null || break; curl -s -m 3 http://127.0.0.1:$P/v1/status | grep -q '"ready"\|"loaded": *true\|"ok"' && { ok=1; break; }; done
[ -n "$ok" ] || { echo "$L: not ready"; curl -s -m 3 http://127.0.0.1:$P/v1/status | head -c 400; tail -15 $R/$L.server.log | cut -c1-250; exit 1; }
echo "$(date +%T) $L ready: $(nvidia-smi -i 1 --query-gpu=memory.used,memory.free --format=csv,noheader), free RAM $(ram) GB"
python -X utf8 -I D:/DualGPU/results/nemochonk-speed-20261220/nc_speed.py $P 400 0 ${REPS:-2} | sed "s/^/$L /"
for n in $Z; do /d/Launcher/service/runtime/python/python.exe -c "
import sys,json;sys.path.insert(0,'D:/Launcher/service/gui');import speedtest
r=speedtest._one($P,'x',$n,300,'code');r['setup']='$L';open('$R/speed.jsonl','a').write(json.dumps(r)+'\n')
print('$L chat of',r.get('prompt_tokens'),'tokens: read %.0f tok/s, write %.1f tok/s'%(r.get('read_tps') or 0,r.get('gen_tps') or 0))"; done
echo "$L DONE, peak now $(nvidia-smi -i 1 --query-gpu=memory.used --format=csv,noheader)"
