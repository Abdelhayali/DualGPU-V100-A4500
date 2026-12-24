# waitq.sh <label> <answered so far> [seconds]: waits until the suite log has more answers than that (or the suite ends), prints the new lines
L=/d/DualGPU/results/v100-attention-tc-20261224/hard-$1.log; N=$2; S=${3:-540}; t=0
while [ $t -lt $S ]; do
  c=$(grep -c "right so far" $L); if [ "$c" -ge "$((N+${4:-1}))" ] || grep -q "HARD DONE\|RAM GUARD\|Traceback" $L; then break; fi
  sleep 4; t=$((t+4))
done
grep "right so far" $L | tail -n +$((N+1)) | sed -E 's/ +/ /g' | cut -c1-150
grep -E "^\s+[a-z]+\s+[0-9.]+\s+\(|overall|HARD DONE|RAM GUARD|Traceback|cut off" $L | tail -n 4 | sed -E 's/ +/ /g' | cut -c1-160
