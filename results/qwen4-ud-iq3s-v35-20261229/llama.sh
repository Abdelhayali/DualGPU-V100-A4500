# llama.sh <label> <context> <kv type> [extra args]: Qwen4 UD-IQ3_S (v3.5) in llama.cpp 79513e8 on the A4500 alone, same Q8 n-gram table; same speed test as run.sh
# what does not fit the card goes to PC RAM by --fit; RAM guard 4 GB; only the server started here is stopped
R=D:/DualGPU/results/qwen4-ud-iq3s-v35-20261229; L=$1; C=$2; K=$3; shift 3; P=8920
B=/d/DualGPU/kernel/llama-master2/build/bin/llama-server.exe
CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=1 $B -m D:/Launcher/models/qwen4-35b-a3b/UD-IQ3_S/Qwen4-35B-A3B-UD-IQ3_S-00001-of-00002.gguf ${XM} --ple C:/ssd-models/qwen4-iq3/Qwen4-35B-A3B-ngram-Q8_0.gguf \
  -c $C -ctk $K -ctv $K -np 1 -fa on ${FIT:---fit on --fit-target 600} --jinja --host 127.0.0.1 --port $P "$@" > $R/llama-$L.server.log 2>&1 &
S=$!; trap 'kill $S 2>/dev/null' EXIT; low=99
for i in $(seq 150); do sleep 2; kill -0 $S 2>/dev/null || { echo "llama $L: did not start"; tail -8 $R/llama-$L.server.log | cut -c1-220; exit 1; }
  curl -s -m 3 http://127.0.0.1:$P/health | grep -q '"ok"' && break; done
ram() { powershell -NoProfile -Command "[math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB,1)" | tr -d '\r'; }
echo "$(date +%T) llama $L: ready, $(nvidia-smi -i 1 --query-gpu=memory.used,memory.free --format=csv,noheader), free RAM $(ram) GB"
( while kill -0 $S 2>/dev/null; do f=$(ram); awk -v f="$f" 'BEGIN{exit !(f+0<4)}' && { echo "RAM GUARD: $f GB free, stopped"; kill $S; }; sleep 5; done ) &
python -X utf8 -I D:/DualGPU/results/nemochonk-speed-20261220/nc_speed.py $P 400 0 ${REPS:-2} | sed "s/^/llama $L /"
for n in ${SIZES-32768 250000}; do /d/Launcher/service/runtime/python/python.exe -c "
import sys,json;sys.path.insert(0,'D:/Launcher/service/gui');import speedtest
r=speedtest._one($P,'x',$n,300,'code');r['setup']='llama-$L';open('$R/speed.jsonl','a').write(json.dumps(r)+'\n')
print('llama $L chat of',r.get('prompt_tokens'),'tokens: read %.0f tok/s, write %.1f tok/s'%(r.get('read_tps') or 0,r.get('gen_tps') or 0))"; done
echo "llama $L DONE"
