# llama-hard.sh <label> <ctx> <ts>: hard suite (no expert section) on Muse Q8_0, both cards, our llama.cpp build with DFlash 15 and margin 3 + guards,
# 8-bit cache, pictures on the CPU; thinking on, xhigh, temperature 0, EVAL_TOKEN_SCALE=50; every answer is also written to hard-<label>.live.txt.
# RAM guard 2.5 GB; the server is stopped at the end.
R=D:/DualGPU/results/muse-glimmer15-q8-20261223; L=$1; C=$2; TS=$3; P=8911; LOG=$R/hard-$L.log; : > $LOG
M=D:/Launcher/models/muse-glimmer-1.5-unsloth; MI=D:/Launcher/models/muse-glimmer-1.5
LLAMA_SPEC_LENIENT=3.0 LLAMA_SPEC_LENIENT_COOLDOWN=2 D:/Launcher/kernels/llama-master2/build/bin/llama-server.exe -m $M/Muse-Glimmer-1.5-30B-Q8_0.gguf -ngl 999 -fa on -np 1 --jinja --host 127.0.0.1 --port $P \
  -dev CUDA0,CUDA1 -ts $TS -devd CUDA0 --model-draft $M/dflash-Muse-Glimmer-1.5-30B-Q4_K_M.gguf --spec-type draft-dflash --spec-draft-n-max 15 -ngld 999 -c $C -ctk q8_0 -ctv q8_0 \
  --mmproj $MI/mmproj-Muse-Glimmer-1.5-30B-INT4.gguf --no-mmproj-offload --image-max-tokens 4096 > $R/hard-$L.server.log 2>&1 &
for i in $(seq 100); do sleep 3; curl -s -m 3 http://127.0.0.1:$P/health | grep -q '"ok"' && break; done
nvidia-smi --query-gpu=name,memory.used --format=csv,noheader >> $LOG
stop() { W=$(netstat -ano | grep "127.0.0.1:$P .*LISTENING" | awk '{print $5}' | head -1); [ -n "$W" ] && taskkill //T //F //PID $W >/dev/null 2>&1; }
( while ! grep -q "HARD DONE" $LOG; do f=$(powershell -NoProfile -Command "[math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB,1)"); if awk -v f="$f" 'BEGIN{exit !(f+0<2.5)}'; then stop; echo "RAM GUARD: $f GB free, stopped" >> $LOG; break; fi; sleep 5; done ) &
(cd /d/DualGPU && EVAL_LIVE=$R/hard-$L.live.txt EVAL_THINKING=1 EVAL_EFFORT=xhigh EVAL_TOKEN_SCALE=50 python -X utf8 -I -u tools/eval/run_eval_hard.py --port $P --label $L --no-expert --out-dir $R/hard) >> $LOG 2>&1
echo "HARD DONE" >> $LOG; stop
