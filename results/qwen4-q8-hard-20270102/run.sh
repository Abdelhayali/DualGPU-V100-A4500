# run.sh: wait for the FROST speed tests, unload Muse from the V100 (only when idle), hard suite on Qwen4 Q8_0 on both cards (thinking on, xhigh, temp 0, 50x room), then put Muse back.
# RAM guard 2.5 GB. Muse is put back whatever happens to the Q8 run.
cd /d/DualGPU; R=D:/DualGPU/results/qwen4-q8-hard-20270102; LOG=$R/hard.log; A=http://127.0.0.1:7860; : > $LOG
say() { echo "$(date +%T) $*" | tee -a $LOG; }
st() { curl -s -m 10 $A/api/status | python -c "import sys,json;print(json.load(sys.stdin)['slots'][0]['$1'])" | tr -d '\r'; }
post() { curl -s -m 60 -X POST -H "Content-Type: application/json" -d "$2" $A/api/$1 | head -c 300; echo; }
ram() { powershell -NoProfile -Command "[math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB,1)" | tr -d '\r'; }
wait_ready() { sleep 10; for i in $(seq 240); do h=$(st health); [ "$h" = ready ] && return 0; [ "$h" = stopped ] && return 1; sleep 5; done; return 1; }
until grep -q "262k-k8v4 DONE\|262k-k8v4: not ready" results/tundra-frost35-20270102/sweep.log; do sleep 5; done; sleep 10
busy() { curl -s -m 5 http://127.0.0.1:8900/v1/status | python -c "
import sys,json,time;t=(json.load(sys.stdin).get('last_timings') or {}).get('at',0);print(1 if time.time()-t<300 else 0)" | tr -d '\r'; }
l1=$(curl -s $A/api/status | md5sum >/dev/null; curl -s $A/api/status | python -c "import sys,json;print(json.load(sys.stdin)['log'][-1])"); sleep 20
l2=$(curl -s $A/api/status | python -c "import sys,json;print(json.load(sys.stdin)['log'][-1])")
while [ "$(busy)" = 1 ] || [ "$l1" != "$l2" ]; do say "Muse is in use, waiting"; l1=$l2; sleep 60; l2=$(curl -s $A/api/status | python -c "import sys,json;print(json.load(sys.stdin)['log'][-1])"); done
say "Muse idle; unloading. was: $(st preset)"; post stop '{"slot":0}'; sleep 12; say "free RAM $(ram) GB"
back() { post stop '{"slot":0}' >/dev/null; sleep 12
  post start '{"id":"muse-ud-iq3m","preset":"udiq3m-v100-alone-exact-448k","kernel":"strata-glimmer-0238-v100-lend","params":[{"flag":"--strata-config","value":"configs/strata/muse15-udiq3m-v100solo-loopoff-448k.json","on":true}],"slot":0}' >> $LOG
  wait_ready && say "MUSE BACK: $(st preset) $(st health)" || say "MUSE NOT BACK: $(st health)"; }
trap back EXIT
post start '{"id":"qwen4-35b-a3b","preset":"strata-0237-ud-q4kxl-a4500-exact-1m","kernel":"strata-q4-0177","params":[{"flag":"--strata-config","value":"configs/strata/qwen4-both-q8-0237-exact-dflash2-1m.json","on":true}],"slot":0}' | tee -a $LOG
wait_ready || { say "Q8 DID NOT LOAD: $(st health)"; exit 1; }
say "Q8 ready, free RAM $(ram) GB; $(nvidia-smi --query-gpu=index,memory.used --format=csv,noheader | tr '\n' ';')"; P=$(st port)
( while ! grep -q "HARD DONE" $LOG; do f=$(ram); awk -v f="$f" 'BEGIN{exit !(f+0<2.5)}' && { say "RAM GUARD: $f GB free, unloaded"; post stop '{"slot":0}' >/dev/null; break; }; sleep 5; done ) &
python -X utf8 -I results/nemochonk-speed-20261220/nc_speed.py $P 400 0 2 | sed "s/^/q8 /" | tee -a $LOG
/d/Launcher/service/runtime/python/python.exe -c "
import sys,json;sys.path.insert(0,'D:/Launcher/service/gui');import speedtest
for n in (32768,200000):
    r=speedtest._one($P,'x',n,300,'code');open('$R/speed.jsonl','a').write(json.dumps(r)+'\n')
    print('q8 chat of',r.get('prompt_tokens'),'tokens: read %.0f tok/s, write %.1f tok/s'%(r.get('read_tps') or 0,r.get('gen_tps') or 0))" | tee -a $LOG
EVAL_LIVE=$R/hard.live.txt EVAL_THINKING=1 EVAL_EFFORT=xhigh EVAL_TOKEN_SCALE=50 python -X utf8 -I -u tools/eval/run_eval_hard.py --port $P --label qwen4-q8-both-1m --no-expert --out-dir $R/hard >> $LOG 2>&1
say "HARD DONE"; grep -E "WRONG|overall" $LOG | cut -c1-200
