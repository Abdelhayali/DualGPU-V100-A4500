# llama.sh <label> <context> <kv type> [extra args]: Agnes 3.1 Flash IQ4_XS in llama.cpp 79513e8 on both cards, 20B word table in PC RAM; speed test; RAM guard 4 GB
R=D:/DualGPU/results/agnes-3.1-flash-20261231; L=$1; C=$2; K=$3; shift 3; P=8920; M=D:/DualGPU/models/agnes-3.1-flash
CUDA_DEVICE_ORDER=PCI_BUS_ID /d/DualGPU/kernel/llama-master2/build/bin/llama-server.exe -m $M/Agnes-3.1-Flash-IQ4_XS.gguf -c $C -ctk $K -ctv $K -np 1 -fa on --fit off -ngl all \
  -ot per_layer_token_embd=CPU --cache-ram 2048 -t 8 --jinja --host 127.0.0.1 --port $P "$@" > $R/llama-$L.server.log 2>&1 &
S=$!; trap 'kill $S 2>/dev/null' EXIT
ram() { powershell -NoProfile -Command "[math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB,1)" | tr -d '\r'; }
( while kill -0 $S 2>/dev/null; do f=$(ram); awk -v f="$f" 'BEGIN{exit !(f+0<4)}' && { echo "RAM GUARD: $f GB free, stopped"; kill $S; }; sleep 5; done ) &
for i in $(seq 300); do sleep 2; kill -0 $S 2>/dev/null || { echo "$L: did not start"; tail -8 $R/llama-$L.server.log | cut -c1-220; exit 1; }
  curl -s -m 3 http://127.0.0.1:$P/health | grep -q '"ok"' && break; done
echo "$(date +%T) $L: ready, $(nvidia-smi --query-gpu=index,memory.used,memory.free --format=csv,noheader | tr '\n' ';') free RAM $(ram) GB"
python -X utf8 -I D:/DualGPU/results/nemochonk-speed-20261220/nc_speed.py $P 400 0 ${REPS:-1} | sed "s/^/$L /"
for n in ${SIZES-32768}; do /d/Launcher/service/runtime/python/python.exe -c "
import sys,json;sys.path.insert(0,'D:/Launcher/service/gui');import speedtest
r=speedtest._one($P,'x',$n,300,'code');r['setup']='$L';open('$R/speed.jsonl','a').write(json.dumps(r)+'\n')
print('$L chat of',r.get('prompt_tokens'),'tokens: read %.0f tok/s, write %.1f tok/s'%(r.get('read_tps') or 0,r.get('gen_tps') or 0))"; done
echo "$L DONE"
