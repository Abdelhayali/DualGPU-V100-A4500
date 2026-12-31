# hard.sh: full hard suite (no expert section) on the final setup; thinking on, xhigh, temperature 1.0 seed 1 (top-p 0.95, top-k 20 from the server; at 0 it looped on question 1), full answer room (50x)
R=D:/DualGPU/results/agnes-3.1-flash-20261231; LOG=$R/hard.log; : > $LOG
for i in $(seq 90); do curl -s -m 3 http://127.0.0.1:8920/health | grep -q "\"ok\"" && break; sleep 2; done
(cd /d/DualGPU && EVAL_LIVE=$R/hard.live.txt EVAL_THINKING=1 EVAL_EFFORT=xhigh EVAL_TEMPERATURE=1 EVAL_SEED=1 EVAL_TOKEN_SCALE=50 python -X utf8 -I -u tools/eval/run_eval_hard.py --port 8920 --label agnes31-flash-iq4xs-256k-temp1 --no-expert --out-dir $R/hard) >> $LOG 2>&1
echo "HARD DONE" >> $LOG; tail -5 $LOG | cut -c1-300
