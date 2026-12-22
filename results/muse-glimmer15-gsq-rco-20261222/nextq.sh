# nextq.sh <hard label> <questions already reported>: waits (up to ~9 min) for the next answered question of that hard suite run and prints
# every new line since then (question lines, the reason of a miss, section scores, the end of the run)
R=D:/DualGPU/results/muse-glimmer15-gsq-rco-20261222; L=$R/hard-$1.log; N=$2
for i in $(seq 108); do
  n=$(grep -cE "RIGHT|WRONG" $L 2>/dev/null)
  if [ "${n:-0}" -gt "$N" ] || grep -qE "HARD DONE|RAM GUARD|Traceback" $L 2>/dev/null; then break; fi
  sleep 5
done
awk -v N="$N" '/RIGHT|WRONG/{c++} c>N || /HARD DONE|RAM GUARD|Traceback|overall|cut off/' $L | grep -E "RIGHT|WRONG|why:|\[error\]|overall|RAM GUARD|HARD DONE|cut off|Traceback|^  [a-z]+ +[0-9.]+ +\(" | cut -c1-700
echo "-- $(nvidia-smi -i 0 --query-gpu=temperature.gpu,memory.used --format=csv,noheader), free RAM $(powershell -NoProfile -Command "[math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB,1)") GB"
