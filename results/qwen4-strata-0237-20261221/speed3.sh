cd /d/DualGPU
R=D:/DualGPU/results/qwen4-strata-0237-20261221
health() { curl -s http://127.0.0.1:7860/api/status | python -c "import sys,json;print(json.load(sys.stdin)['slots'][0]['health'])" 2>/dev/null; }
port() { curl -s http://127.0.0.1:7860/api/status | python -c "import sys,json;print(json.load(sys.stdin)['slots'][0]['port'])"; }
for n in "$@"; do
  curl -s -X POST -H "Content-Type: application/json" -d '{"slot":0}' http://127.0.0.1:7860/api/stop >/dev/null; sleep 15
  curl -s -X POST -H "Content-Type: application/json" -d "{\"id\":\"qwen4-35b-a3b\",\"preset\":\"strata-0237-ud-q4kxl-a4500-exact-1m\",\"kernel\":\"strata-q4-0177\",\"params\":[{\"flag\":\"--strata-config\",\"value\":\"configs/strata/test-qwen4-0237-ud-exact-$n.json\",\"on\":true}],\"slot\":0}" http://127.0.0.1:7860/api/start >/dev/null
  sleep 30; until [ "$(health)" = ready ] || [ "$(health)" = stopped ]; do sleep 10; done
  echo "$(date +%T) == $n: $(health), free RAM $(powershell -NoProfile -Command "[math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB,1)") GB"
  [ "$(health)" = ready ] || continue
  /d/Launcher/service/runtime/python/python.exe -c "
import sys,json,time;sys.path.insert(0,'D:/Launcher/service/gui');import speedtest
r=speedtest._one($(port),'x',32768,64,'code');r.update(setup='ud-$n');open('$R/results.jsonl','a').write(json.dumps(r)+'\n')
print(time.strftime('%H:%M:%S'),'$n read code',r.get('prompt_tokens'),'tokens: %.0f tok/s'%r.get('read_tps'))"
  for t in 0 0.7; do /d/Launcher/service/runtime/python/python.exe -I D:/DualGPU/results/nemochonk-speed-20261220/nc_speed.py $(port) 400 $t 2 | tee $R/write-ud-$n-temp$t.txt | sed "s/^/$n temp $t write /"; done
done
echo "$(date +%T) ALL DONE"
