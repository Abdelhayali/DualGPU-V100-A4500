# serve-final.sh: publisher sampling (temp 1.0, top-p 0.95, top-k 20); final setup: 256K context, 8-bit KV, both cards, pictures on the V100, no drafter; RAM guard 4 GB
R=D:/DualGPU/results/agnes-3.1-flash-20261231; M=D:/DualGPU/models/agnes-3.1-flash; P=8920
CUDA_DEVICE_ORDER=PCI_BUS_ID /d/DualGPU/kernel/llama-master2/build/bin/llama-server.exe -m $M/Agnes-3.1-Flash-IQ4_XS.gguf --mmproj $M/mmproj-Agnes-3.1-Flash-F16.gguf -c 262144 -ctk q8_0 -ctv q8_0 -np 1 -fa on --fit off -ngl all \
  -ts 14,18 -b 512 -ub 512 -ot per_layer_token_embd=CPU --cache-ram 2048 -t 8 --jinja --temp 1.0 --top-p 0.95 --top-k 20 --min-p 0 --host 127.0.0.1 --port $P > $R/final-temp1.server.log 2>&1 &
S=$!; trap 'kill $S 2>/dev/null' EXIT
while kill -0 $S 2>/dev/null; do f=$(powershell -NoProfile -Command "[math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB,1)" | tr -d '\r')
  awk -v f="$f" 'BEGIN{exit !(f+0<4)}' && { echo "RAM GUARD: $f GB free, stopped"; exit 1; }; sleep 10; done; echo "server ended"
