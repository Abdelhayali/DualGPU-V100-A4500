#!/bin/bash
# the 4 expert questions on each top model, loaded through the launcher: run_expert.sh -> expert.log, hard/<label>.json
cd /d/DualGPU; R=results/expert-20261220; L=$R/expert.log
load() {  # load <model id> <preset id>
python - "$1" "$2" <<'PY'
import json,sys,urllib.request,time
mid,pid=sys.argv[1:3]
c=json.load(open('D:/DualGPU/catalog.json',encoding='utf-8')); m=next(x for x in c['models'] if x['id']==mid); p=next(x for x in m['presets'] if x['id']==pid)
st=json.load(urllib.request.urlopen('http://127.0.0.1:7860/api/status'))
if st.get('preset')!=pid or st.get('health') not in ('ready','loading','starting'):
    urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:7860/api/start',json.dumps({"id":mid,"preset":pid,"kernel":p['kernel'],"params":{}}).encode(),{'Content-Type':'application/json'})).read()
    time.sleep(10)
for i in range(200):  # wait until this preset answers on the router
    st=json.load(urllib.request.urlopen('http://127.0.0.1:7860/api/status'))
    if st.get('preset')==pid and st['health']=='ready':
        try:
            urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:8899/v1/chat/completions',json.dumps({'messages':[{'role':'user','content':'Hi'}],'max_tokens':1}).encode(),{'Content-Type':'application/json'}),timeout=120).read(); break
        except Exception: pass
    if st['health']=='stopped': break
    time.sleep(5)
print(f"== {mid} / {pid}: {st['health']}",flush=True)
PY
}
run() {  # run <label> <effort>
  EVAL_THINKING=1 EVAL_TOKEN_SCALE=50 EVAL_EFFORT=$2 python -I tools/eval/run_eval_hard.py --port 8899 --sections expert --label $1 --out-dir D:/DualGPU/$R/hard
}
{
load muse-glimmer-1.5 glimmer15-a4500-dflash-lenient3-guard-q8-300k; run expert8-muse-glimmer15-300k-xhigh xhigh
load qwen4-v100 strata-lab-dflash2-iq3xxs-v100-maxspeed-1m; run expert8-qwen4-v100-maxspeed-iq3xxs-1m-xhigh xhigh
load nemochonk-nano-95b nemochonk-compact-hybrid-both-512k; run expert8-nemochonk-512k-medium medium
echo "== ALL DONE"
} >> $L 2>&1
