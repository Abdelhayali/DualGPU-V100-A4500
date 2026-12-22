cd /d/DualGPU/results/qwen4-strata-0237-20261221
ram() { powershell -NoProfile -Command "\$p=Get-Process strata; 'RAM engine {0:N1} GB, private {1:N1} GB, free {2:N1} GB' -f ((\$p|measure WorkingSet64 -Sum).Sum/1GB),((\$p|measure PrivateMemorySize64 -Sum).Sum/1GB),((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB)"; }
echo "== S4 now: $(ram)"
bash speed3.sh $1
echo "== $1: $(ram)"
P=$(curl -s http://127.0.0.1:7860/api/status | python -c "import sys,json;print(json.load(sys.stdin)['slots'][0]['port'])")
EVAL_THINKING=1 EVAL_TOKEN_SCALE=5 python -X utf8 -I wrongq.py $P $1
echo "S5 DONE"
