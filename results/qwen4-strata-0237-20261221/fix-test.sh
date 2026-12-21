cd /d/DualGPU
R=D:/DualGPU/results/qwen4-strata-0237-20261221
health() { curl -s http://127.0.0.1:7860/api/status | python -c "import sys,json;print(json.load(sys.stdin)['slots'][0]['health'])" 2>/dev/null; }
port() { curl -s http://127.0.0.1:7860/api/status | python -c "import sys,json;print(json.load(sys.stdin)['slots'][0]['port'])"; }
speed() { /d/Launcher/service/runtime/python/python.exe -c "
import sys,json,time;sys.path.insert(0,'D:/Launcher/service/gui');import speedtest
r=speedtest._one($(port),'x',32768,64,'code');r.update(setup='$1');open('$R/results.jsonl','a').write(json.dumps(r)+'\n')
print(time.strftime('%H:%M:%S'),'$1 read code',r.get('prompt_tokens'),'tokens: %.0f tok/s'%r.get('read_tps'))"
  /d/Launcher/service/runtime/python/python.exe -I D:/DualGPU/results/nemochonk-speed-20261220/nc_speed.py $(port) 400 0 2 | tee $R/write-$1-temp0.txt | sed "s/^/$1 temp 0 write /"; }
speed ud-now8
curl -s -X POST -H "Content-Type: application/json" -d '{"slot":0}' http://127.0.0.1:7860/api/stop >/dev/null; sleep 15
curl -s -X POST -H "Content-Type: application/json" -d '{"id":"qwen4-35b-a3b","preset":"strata-ud-q4kxl-a4500-1m","kernel":"strata-q4-0177","params":[{"flag":"--strata-config","value":"configs/strata/test-qwen4-a4500-0237-ud-exact19.json","on":true}],"slot":0}' http://127.0.0.1:7860/api/start >/dev/null
sleep 30; until [ "$(health)" = ready ] || [ "$(health)" = stopped ]; do sleep 10; done
echo "$(date +%T) == exact19: $(health)"
speed ud-exact19
echo "$(date +%T) == full accuracy test on exact19"
EVAL_THINKING=1 EVAL_TOKEN_SCALE=5 python -I -u tools/eval/run_eval_hard.py --port $(port) --label qwen4-udq4kxl-0237-exact19-thinking-on-5x --no-expert --out-dir $R/hard
echo "$(date +%T) ALL DONE"
