# run-hard.sh <label> <catalog preset> [flag=value ...]: hard suite (no expert section) on llama.cpp through the launcher, IQ3_XXS + its DFlash-2 drafter;
# thinking on, xhigh, full answer room (EVAL_TOKEN_SCALE=50), temperature 0, RAM guard 2.5 GB
R=D:/DualGPU/results/muse-glimmer15-gsq-rco-20261222; cd /d/DualGPU/results/muse-glimmer15-gsq-rco-20261222; L=$1; shift; LOG=$R/hard-$L.log; : > $LOG
P=$1; shift
python -X utf8 launch.py $P gsq-rco/Muse-Glimmer-1.5-30B-GSQ-RCO-IQ3_XXS.gguf gsq-rco/dflash-Muse-Glimmer-1.5-30B-Q4_K.gguf "$@" >> $LOG
grep -q "^ready" $LOG || { cat $LOG; exit 1; }
nvidia-smi --query-gpu=name,memory.used --format=csv,noheader >> $LOG
( while ! grep -q "HARD DONE" $LOG; do f=$(powershell -NoProfile -Command "[math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB,1)"); if awk -v f="$f" 'BEGIN{exit !(f+0<2.5)}'; then curl -s -X POST -H "Content-Type: application/json" -d '{"slot":0}' http://127.0.0.1:7860/api/stop >/dev/null; echo "RAM GUARD: $f GB free, unloaded" >> $LOG; break; fi; sleep 5; done ) &
(cd /d/DualGPU && EVAL_THINKING=1 EVAL_EFFORT=xhigh EVAL_TOKEN_SCALE=50 python -X utf8 -I -u tools/eval/run_eval_hard.py --port 8900 --label $L --no-expert --out-dir $R/hard) >> $LOG 2>&1
echo "HARD DONE" >> $LOG; tail -25 $LOG
