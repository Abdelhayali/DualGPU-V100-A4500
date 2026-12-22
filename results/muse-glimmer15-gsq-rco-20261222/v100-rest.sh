# v100-rest.sh: the V100 suite was stopped after 62 of 72 answers (its build read pictures on the CPU without AVX2, > 8 min per picture): run the last two
# sections with the picture reader on the A4500, then retry the question missed in part 1 and any missed here
R=D:/DualGPU/results/muse-glimmer15-gsq-rco-20261222; cd /d/DualGPU/results/muse-glimmer15-gsq-rco-20261222; P=8910
L=muse15-iq3xxs-strata0238tc-exact-v100; C=$R/strata-v100-visA4500.json; LOG=hard-$L-part2.log; : > $LOG
(cd /d/DualGPU/kernel/dl-strata-0238/control && exec python -m serve.server --engine strata --config "$C" --port $P --no-api-key --host 127.0.0.1) > hard-$L-part2.server.log 2>&1 &
for i in $(seq 100); do sleep 3; curl -s -m 3 http://127.0.0.1:$P/v1/models | grep -q muse && break; done
(cd /d/DualGPU && EVAL_THINKING=1 EVAL_EFFORT=xhigh EVAL_TOKEN_SCALE=50 python -X utf8 -I -u tools/eval/run_eval_hard.py --port $P --label $L-part2 --sections vision longctx --out-dir $R/hard) >> $LOG 2>&1
echo "HARD DONE" >> $LOG
X=$(grep WRONG $LOG | sed -E 's/^ *\[[0-9]+\] *[a-z]+ +//; s/ +WRONG.*//')
WRONG=$(printf "Zentrolite\n%s" "$X" | sed '/^$/d') bash wrong-retry.sh $L $P
W=$(netstat -ano | grep "127.0.0.1:$P .*LISTENING" | awk '{print $5}' | head -1); [ -n "$W" ] && taskkill //T //F //PID $W >/dev/null 2>&1
cat $LOG retry-$L/retry.log | cut -c1-160
