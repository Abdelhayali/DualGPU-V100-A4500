# llama-hard.sh: (1) speed with the whole model on the A4500 at 262K (4-bit KV) and 131K (8-bit KV); (2) full hard suite on the 131K 8-bit setup
# (same KV precision as Strata's int8), picture model on the CPU; RAM guard 4 GB
cd /d/DualGPU/results/qwen4-ud-iq3s-v35-20261229; export FIT="--fit off -ngl all"
O="-ot per_layer_token_embd=CPU --cache-ram 2048 -t 8"
SIZES="32768 230000" bash llama.sh 262k-q4-fullcard 262144 q4_0 $O -b 64 -ub 64; sleep 4
SIZES=32768 bash llama.sh 131k-q8-fullcard 131072 q8_0 $O -b 128 -ub 128; sleep 4
P=8920; CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=1 /d/DualGPU/kernel/llama-master2/build/bin/llama-server.exe -m D:/Launcher/models/qwen4-35b-a3b/UD-IQ3_S/Qwen4-35B-A3B-UD-IQ3_S-00001-of-00002.gguf \
  --ple C:/ssd-models/qwen4-iq3/Qwen4-35B-A3B-ngram-Q8_0.gguf -c 131072 -ctk q8_0 -ctv q8_0 -np 1 -fa on $FIT $O -b 128 -ub 128 --jinja --mmproj D:/Launcher/models/qwen4-35b-a3b/mmproj-F16.gguf --no-mmproj-offload \
  --host 127.0.0.1 --port $P > llama-hard.server.log 2>&1 &
S=$!; trap 'kill $S 2>/dev/null' EXIT
for i in $(seq 150); do sleep 2; kill -0 $S 2>/dev/null || { echo "did not start"; tail -8 llama-hard.server.log; exit 1; }; curl -s -m 3 http://127.0.0.1:$P/health | grep -q '"ok"' && break; done
echo "$(date +%T) suite server ready: $(nvidia-smi -i 1 --query-gpu=memory.used,memory.free --format=csv,noheader)"
( while kill -0 $S 2>/dev/null; do f=$(powershell -NoProfile -Command "[math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB,1)" | tr -d '\r'); awk -v f="$f" 'BEGIN{exit !(f+0<4)}' && { echo "RAM GUARD: $f GB free, stopped"; kill $S; }; sleep 10; done ) &
bash hard.sh llama $P; echo "$(date +%T) suite finished"; tail -3 hard-llama.log | cut -c1-200
