# nextq2.sh <hard label> <questions already reported> [min new]: like nextq.sh, but waits until at least <min new> more questions are answered
# (or a miss, a section end or the end of the run shows up), so quick sections are reported a few questions at a time
R=D:/DualGPU/results/muse-glimmer15-gsq-rco-20261222; L=$R/hard-$1.log; N=$2; M=${3:-1}
W0=$(grep -c "WRONG" $L 2>/dev/null); S0=$(grep -cE "^  [a-z]+ +[0-9.]+ +\(" $L 2>/dev/null)
for i in $(seq 108); do
  n=$(grep -cE "RIGHT|WRONG" $L 2>/dev/null); w=$(grep -c "WRONG" $L 2>/dev/null); s=$(grep -cE "^  [a-z]+ +[0-9.]+ +\(" $L 2>/dev/null)
  if [ "${n:-0}" -ge $((N + M)) ] || [ "${w:-0}" -gt "${W0:-0}" ] || [ "${s:-0}" -gt "${S0:-0}" ] || grep -qE "HARD DONE|RAM GUARD|Traceback" $L 2>/dev/null; then break; fi
  sleep 5
done
awk -v N="$N" '/RIGHT|WRONG/{c++} c>N || /HARD DONE|RAM GUARD|Traceback|overall|cut off/' $L | grep -E "RIGHT|WRONG|why:|\[error\]|overall|RAM GUARD|HARD DONE|cut off|Traceback|^  [a-z]+ +[0-9.]+ +\(" | cut -c1-700
echo "-- answered $(grep -cE "RIGHT|WRONG" $L); $(nvidia-smi -i 0 --query-gpu=temperature.gpu,memory.used --format=csv,noheader), free RAM $(powershell -NoProfile -Command "[math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB,1)") GB"
