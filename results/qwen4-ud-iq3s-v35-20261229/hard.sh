# hard.sh <label> <port>: full hard suite (no expert section) on the server at <port>; thinking on, xhigh, temperature 0, full answer room (50x);
# answers are written live to hard-<label>.live.txt; ends with "HARD DONE"
R=D:/DualGPU/results/qwen4-ud-iq3s-v35-20261229; L=$1; P=$2; LOG=$R/hard-$L.log; : > $LOG
(cd /d/DualGPU && EVAL_LIVE=$R/hard-$L.live.txt EVAL_THINKING=1 EVAL_EFFORT=xhigh EVAL_TOKEN_SCALE=50 python -X utf8 -I -u tools/eval/run_eval_hard.py --port $P --label qwen4-ud-iq3s-v35-$L --no-expert --out-dir $R/hard) >> $LOG 2>&1
echo "HARD DONE" >> $LOG
