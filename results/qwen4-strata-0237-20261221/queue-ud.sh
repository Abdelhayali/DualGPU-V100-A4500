cd /d/DualGPU
while powershell -NoProfile -Command "if (Get-CimInstance Win32_Process | ? { \$_.CommandLine -like ('*run_eval_' + 'hard*') }) { exit 0 } else { exit 1 }"; do sleep 30; done
echo "$(date +%T) Q4_K_S accuracy test over, starting UD-Q4_K_XL"
/d/Launcher/service/runtime/python/python.exe -u results/qwen4-strata-0237-20261221/q4-test.py ud
P=$(curl -s http://127.0.0.1:7860/api/status | python -c "import sys,json;print(json.load(sys.stdin)['slots'][0]['port'])")
echo "$(date +%T) UD-Q4_K_XL accuracy test, port $P"
EVAL_THINKING=1 EVAL_EFFORT=xhigh python -I -u tools/eval/run_eval_hard.py --port $P --label qwen4-udq4kxl-0237-exact-xhigh --out-dir results/qwen4-strata-0237-20261221/hard
