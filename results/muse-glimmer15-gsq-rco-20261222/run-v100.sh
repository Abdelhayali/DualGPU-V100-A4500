# run-v100.sh: IQ3_XXS on the V100, lenient margin 3 (128K), drafter on the V100 too, then on the A4500; then exact with the drafter on the V100
cd /d/DualGPU/results/muse-glimmer15-gsq-rco-20261222
M=gsq-rco/Muse-Glimmer-1.5-30B-GSQ-RCO-IQ3_XXS.gguf; DR=gsq-rco/dflash-Muse-Glimmer-1.5-30B-Q4_K.gguf
one() { L=$1; shift; echo "== $L"; python -X utf8 launch.py "$@"; nvidia-smi --query-gpu=name,memory.used --format=csv,noheader; python -X utf8 speed.py 8900 $L || curl -s http://127.0.0.1:7860/api/status | tail -c 1500; }
V=glimmer15-uncensored-iq3s-v100-dflash-lenient3-guard-q8-128k
one v100-all-lenient3-128k $V $M $DR -devd=CUDA1
one v100-draftA4500-lenient3-128k $V $M $DR -devd=CUDA0
one v100-all-exact-128k glimmer15-a4500-dflash-safe-q8-300k $M $DR -dev=CUDA1 -devd=CUDA1 -mmdev=CUDA0 -c=131072
echo V100 DONE
