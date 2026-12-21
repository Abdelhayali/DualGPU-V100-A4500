# after question 16 (coding done) of the UD run on 0.2.37: stop it, load the old 99.1 setup, run the coding section there
cd /d/DualGPU
L=results/qwen4-strata-0237-20261221/ud-test.log
until grep -q "^\s*\[16\]" $L; do sleep 10; done
powershell -NoProfile -Command "Get-CimInstance Win32_Process | ? { \$_.CommandLine -like ('*run_eval_' + 'hard*') -or \$_.CommandLine -like ('*queue-u' + 'd.sh*') } | % { Stop-Process -Id \$_.ProcessId -Force }"
echo "$(date +%T) 0.2.37 coding done; loading the old engine (0.1.77, UD-Q4_K_XL, the 99.1 setup)"
curl -s -X POST -H "Content-Type: application/json" -d '{"slot":0}' http://127.0.0.1:7860/api/stop >/dev/null; sleep 15
curl -s -X POST -H "Content-Type: application/json" -d '{"id":"qwen4-35b-a3b","preset":"strata-ud-q4kxl-a4500-1m","kernel":"strata-q4-0177","params":[],"slot":0}' http://127.0.0.1:7860/api/start; echo
sleep 30
until [ "$(curl -s http://127.0.0.1:7860/api/status | python -c "import sys,json;print(json.load(sys.stdin)['slots'][0]['health'])" 2>/dev/null)" = ready ]; do sleep 10; done
P=$(curl -s http://127.0.0.1:7860/api/status | python -c "import sys,json;print(json.load(sys.stdin)['slots'][0]['port'])")
echo "$(date +%T) old engine ready, coding on port $P"
EVAL_THINKING=1 EVAL_EFFORT=xhigh python -I -u tools/eval/run_eval_hard.py --port $P --label qwen4-udq4kxl-0177-coding-xhigh --sections coding --out-dir results/qwen4-strata-0237-20261221/hard
echo "$(date +%T) old engine coding done"
