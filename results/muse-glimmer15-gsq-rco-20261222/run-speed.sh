# run-speed.sh: speed of IQ3_XXS with the lenient (default) and exact (SAFE) presets
cd /d/DualGPU/results/muse-glimmer15-gsq-rco-20261222
M=gsq-rco/Muse-Glimmer-1.5-30B-GSQ-RCO-IQ3_XXS.gguf; DR=gsq-rco/dflash-Muse-Glimmer-1.5-30B-Q4_K.gguf
for p in glimmer15-a4500-dflash-safe-q8-300k glimmer15-a4500-dflash-lenient3-guard-q8-300k; do
 python -X utf8 launch.py $p $M $DR; nvidia-smi --query-gpu=name,memory.used --format=csv,noheader
 powershell -NoProfile -Command "'RAM free {0:N1} GB' -f ((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB)"
 python -X utf8 speed.py 8900 $p || curl -s http://127.0.0.1:7860/api/status | tail -c 1500
done
