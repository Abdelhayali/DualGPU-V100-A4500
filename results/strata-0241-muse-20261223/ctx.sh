# INT4 on Strata 0.2.41, exact: largest context. Starts when the hard suite is done.
# one card (A4500) at 512K; then drafter + layer 0 on the V100, 51 layers + output on the A4500, at 1M
L=/d/DualGPU/results/muse-glimmer15-int4-strata0241-20261224/hard-muse15-int4-strata0241-exact-a4500-300k.log
until grep -q "HARD DONE\|RAM GUARD" $L; do sleep 3; done; sleep 10
M=D:/Launcher/models/muse-glimmer-1.5; export VQ_READ=1
N="--exe D:/DualGPU/kernel/dl-strata-0241/ex/strata-glimmer.exe --ctl D:/DualGPU/kernel/dl-strata-0241/control --port 8912 --host-selector 0 --prefill-chunk 2048 --gguf $M/Muse-Glimmer-1.5-30B-INT4-Q4_K.gguf --draft $M/dflash-Muse-Glimmer-1.5-30B-INT4-Q4_K.gguf"
python -X utf8 vq.py c-a4500-512k $N --card 1 --ctx 524288 2>&1 | tail -n 3
nvidia-smi --query-gpu=name,memory.used --format=csv,noheader
python -X utf8 vq.py c-draftv100-1m $N --cards 0,1 --card 1 --ctx 1048576 --gpus 2 --split-layer 1 GLIMMER_DRAFT_DEVICE=0 2>&1 | tail -n 3
echo CTX DONE
