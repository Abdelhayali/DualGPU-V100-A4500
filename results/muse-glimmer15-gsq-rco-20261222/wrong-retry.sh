# wrong-retry.sh <hard label> <port>: once that hard suite is done, ask every missed question again: once as in the suite (xhigh, temperature 0), then
# (WRONG="words of a question" names them by hand) 3 times each at xhigh, high, medium and low effort with different seeds at temperature 1.0 (the model's recommended setting)
R=D:/DualGPU/results/muse-glimmer15-gsq-rco-20261222; L=$1; P=$2; OUT=$R/retry-$L; mkdir -p $OUT; LOG=$OUT/retry.log; : > $LOG
[ -n "$WRONG" ] || { until grep -q "HARD DONE" $R/hard-$L.log; do sleep 5; done; sleep 3; }
[ -n "$WRONG" ] && printf "%s\n" "$WRONG" > $OUT/wrong.txt || python -X utf8 - "$L" > $OUT/wrong.txt <<'P'
import json,sys,glob
f=[x for x in glob.glob('D:/DualGPU/results/muse-glimmer15-gsq-rco-20261222/hard/*.json') if sys.argv[1] in x][0]
def walk(o):
    if isinstance(o,dict):
        if o.get('ok') is False and o.get('task'): print(o['task'])
        for v in o.values(): walk(v)
    elif isinstance(o,list):
        for v in o: walk(v)
walk(json.load(open(f,encoding='utf-8')))
P
sort -u -o $OUT/wrong.txt $OUT/wrong.txt
echo "missed: $(tr '\n' ';' < $OUT/wrong.txt)" >> $LOG
[ -s $OUT/wrong.txt ] || { echo "RETRY DONE (nothing missed)" >> $LOG; exit 0; }
mapfile -t W < <(tr -d '\r' < $OUT/wrong.txt)
one() { echo "== effort $1, temperature $2, seed $3" >> $LOG; (cd /d/DualGPU && EVAL_THINKING=1 EVAL_TOKEN_SCALE=50 EVAL_EFFORT=$1 EVAL_TEMPERATURE=$2 EVAL_SEED=$3 python -X utf8 -u tools/eval/rerun_tasks.py --port $P --reps 1 --label "$1-t$2-s$3" --out $OUT/$1-t$2-s$3.json "${W[@]}") >> $LOG 2>&1; }
one xhigh 0 1
for e in xhigh high medium low; do for s in 1 2 3; do one $e 1.0 $s; done; done
echo "RETRY DONE" >> $LOG
