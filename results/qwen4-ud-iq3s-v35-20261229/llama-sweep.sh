# llama-sweep.sh: hand-set llama.cpp options on the A4500: which context and how many layers' experts in PC RAM; quick test, one round
cd /d/DualGPU/results/qwen4-ud-iq3s-v35-20261229; export FIT="--fit off -ngl all" REPS=1 SIZES=8192
O="-b 256 -ub 256 -ot per_layer_token_embd=CPU --cache-ram 2048 -t 8"
bash llama.sh 512k-q4-cmoe3 524288 q4_0 $O -ncmoe 3; sleep 4
bash llama.sh 1m-q4-cmoe12 1048576 q4_0 $O -ncmoe 12; sleep 4
bash llama.sh 512k-q4-cmoe5-mtp 524288 q4_0 $O -ncmoe 5 --spec-type draft-mtp --spec-draft-n-max 2
echo "SWEEP DONE"
