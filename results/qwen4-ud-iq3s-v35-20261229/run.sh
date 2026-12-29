# run.sh: after the download: check, convert, load on the A4500 (1M context), speed with an almost empty, 32K, 250K and 900K chat
cd /d/DualGPU; R=D:/DualGPU/results/qwen4-ud-iq3s-v35-20261229; G=/d/Launcher/models/qwen4-35b-a3b/UD-IQ3_S/Qwen4-35B-A3B-UD-IQ3_S-00001-of-00002.gguf
say() { echo "$(date +%T) $*"; }
until [ "$(stat -c %s $G)" = 18365120608 ]; do sleep 5; pgrep -f UD-IQ3_S-00001 >/dev/null 2>&1; done; say downloaded
sha256sum $G | grep -q ^2a4b83f05d1f335012f9dc1368c8ddfc7ab409d4a00361c6fe8931e075be80bf && say "checksum OK" || { say "CHECKSUM WRONG"; exit 1; }
bash tools/prep-strata-qwen4-iq3s.sh > $R/prep.log 2>&1 && say converted || { say "CONVERT FAILED"; tail -5 $R/prep.log; exit 1; }
st() { curl -s http://127.0.0.1:7860/api/status | python -c "import sys,json;print(json.load(sys.stdin)['slots'][0]['$1'])" | tr -d '\r'; }
curl -s -X POST -H "Content-Type: application/json" -d '{"id":"qwen4-35b-a3b","preset":"strata-0237-ud-q4kxl-a4500-exact-1m","kernel":"strata-q4-0177","params":[{"flag":"--strata-config","value":"configs/strata/qwen4-a4500-ud-iq3s-v35-0237-exact-1m.json","on":true}],"slot":0}' http://127.0.0.1:7860/api/start; echo
sleep 15; until [ "$(st health)" = ready ] || [ "$(st health)" = stopped ]; do sleep 4; done; say "load: $(st health)"; [ "$(st health)" = ready ] || exit 1
nvidia-smi --query-gpu=index,memory.used,memory.free --format=csv,noheader; powershell -NoProfile -Command "'free RAM GB '+[math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB,1)"
P=$(st port); python -X utf8 -I results/nemochonk-speed-20261220/nc_speed.py $P 400 0 2
for n in 32768 250000 900000; do /d/Launcher/service/runtime/python/python.exe -c "
import sys,json;sys.path.insert(0,'D:/Launcher/service/gui');import speedtest
r=speedtest._one($P,'x',$n,300,'code');open('$R/speed.jsonl','a').write(json.dumps(r)+'\n')
print('chat of',r.get('prompt_tokens'),'tokens: read %.0f tok/s, write %.1f tok/s'%(r.get('read_tps') or 0,r.get('gen_tps') or 0))"; done
say "SPEED DONE"
