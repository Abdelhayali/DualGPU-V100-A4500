# tune.sh <base-suffix> <variant>...: load each speed variant, 3 reps at temp 0 and 0.7, average per text kind. RAM guard 2.5 GB. Log tune-<base>.log
cd /d/DualGPU/results/qwen4-strata-0237-20261221; B=$1; shift; LOG=tune-$B.log
free() { powershell -NoProfile -Command "[math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB,1)"; }
stop() { curl -s -X POST -H "Content-Type: application/json" -d '{"slot":0}' http://127.0.0.1:7860/api/stop >/dev/null; }
rm -f tune.stop; ( while [ ! -f tune.stop ]; do f=$(free); if awk -v f="$f" 'BEGIN{exit !(f+0<2.5)}'; then stop; echo "RAM GUARD $f GB, unloaded" >> $LOG; fi; sleep 5; done ) &
for v in "$@"; do
  n=$(python mkvar.py $B $v | tr -d "\r"); [ -n "$n" ] || { echo "BAD $v" >> $LOG; continue; }
  sed 's/ 400 \$t 2 / 400 $t 3 /' speed3.sh > speed3r.sh
  bash speed3r.sh $n > tune-$n.log 2>&1
  python - "$n" >> $LOG <<'P'
import re,sys
n=sys.argv[1]; s=open(f'tune-{n}.log',encoding='utf-8',errors='replace').read(); o=[]
m=re.search(r'tokens: (\d+) tok/s',s); o.append('read '+(m[1] if m else 'FAILED'))
for t in ('0','0.7'):
    for k in ('code','prose','reason'):
        x=[float(a) for a in re.findall(rf'temp {re.escape(t)} write {k} \d+: ([\d.]+)',s)]
        o.append(f't{t} {k} '+(f'{sum(x)/len(x):.0f} ({min(x):.0f}-{max(x):.0f})' if x else 'none'))
m=re.search(r'free RAM ([\d.]+)',s); print(n,'|',' | '.join(o),'| free RAM',m[1] if m else '?',flush=True)
P
  case $v in *save*) P=$(curl -s http://127.0.0.1:7860/api/status | python -c "import sys,json;print(json.load(sys.stdin)['slots'][0]['port'])")
    (cd ../../tools/eval/bench3 && python -X utf8 -u run.py --port $P --label LEARN-$n --items items20.jsonl --effort "" --max-tokens 100000 --limit 48) > learn-$n.log 2>&1; sleep 150; ls -la /d/DualGPU/models/qwen4-35b-a3b/strata/*learned.bin >> $LOG 2>&1;; esac
done
touch tune.stop; echo "TUNE DONE" >> $LOG
