cd /d/DualGPU
R=D:/DualGPU/results/qwen4-strata-0237-20261221
until grep -q "ud-exact19 temp 0 write short 2" $R/fix-test.log; do sleep 5; done
powershell -NoProfile -Command "Get-CimInstance Win32_Process | ? { \$_.CommandLine -like ('*fix-te' + 'st.sh*') -or \$_.CommandLine -like ('*run_eval_' + 'hard*') } | % { Stop-Process -Id \$_.ProcessId -Force }"
health() { curl -s http://127.0.0.1:7860/api/status | python -c "import sys,json;print(json.load(sys.stdin)['slots'][0]['health'])" 2>/dev/null; }
port() { curl -s http://127.0.0.1:7860/api/status | python -c "import sys,json;print(json.load(sys.stdin)['slots'][0]['port'])"; }
load() { curl -s -X POST -H "Content-Type: application/json" -d '{"slot":0}' http://127.0.0.1:7860/api/stop >/dev/null; sleep 15
  curl -s -X POST -H "Content-Type: application/json" -d "{\"id\":\"qwen4-a4500\",\"preset\":\"strata-0233-dflash2-q4ks-a4500-maxspeed-1m\",\"kernel\":\"strata-q4-0177\",\"params\":[{\"flag\":\"--strata-config\",\"value\":\"$1\",\"on\":true}],\"slot\":0}" http://127.0.0.1:7860/api/start >/dev/null
  sleep 30; until [ "$(health)" = ready ] || [ "$(health)" = stopped ]; do sleep 10; done; echo "$(date +%T) == $2: $(health)"; }
speed() { /d/Launcher/service/runtime/python/python.exe -c "
import sys,json,time;sys.path.insert(0,'D:/Launcher/service/gui');import speedtest
r=speedtest._one($(port),'x',32768,64,'code');r.update(setup='$1');open('$R/results.jsonl','a').write(json.dumps(r)+'\n')
print(time.strftime('%H:%M:%S'),'$1 read code',r.get('prompt_tokens'),'tokens: %.0f tok/s'%r.get('read_tps'))"
  /d/Launcher/service/runtime/python/python.exe -I D:/DualGPU/results/nemochonk-speed-20261220/nc_speed.py $(port) 400 0 2 | tee $R/write-$1-temp0.txt | sed "s/^/$1 temp 0 write /"; }
coding() { EVAL_THINKING=1 EVAL_TOKEN_SCALE=5 python -I -u tools/eval/run_eval_hard.py --port $(port) --label $1 --sections coding --out-dir $R/hard; }
load configs/strata/test-qwen4-a4500-0237-q4ks-exact19.json q4ks-exact19
speed q4ks-exact19; coding F-0237-q4ks-exact19
load configs/strata/qwen4-a4500-0233-dflash2-q4-k-s-bf16-maxspeed-1m.json q4ks-old-0233
coding G-0233-q4ks-old
echo "$(date +%T) ALL DONE"
