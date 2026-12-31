cd /d/DualGPU; R=results/muse-ud-q5kxl-20261231; X=D:/DualGPU/kernel/strata-glimmer-0238-both-q5/strata-glimmer.exe; DR=E:/Launcher/models/muse-glimmer-1.5/dflash-Muse-Glimmer-1.5-30B-INT4-Q4_K.gguf
v() { n=$1; g=$2; s=$3; python -X utf8 $R/vq.py $n --port 8911 --cards 0,1 --exe $X --gguf $g --draft $DR --ctx 307200 --kv q4_1 --host-selector 0 --prefill-chunk 2048 --gpus 2 --split-layer $s GLIMMER_REWIND=3072 2>&1 | tail -2 | tee -a $R/speed.txt; }
Q5=D:/Launcher/models/muse-ud-q5kxl/Muse-Glimmer-1.5-30B-UD-Q5_K_XL.gguf; Q8=E:/Launcher/models/muse-glimmer-1.5-q8/Muse-Glimmer-1.5-30B-Q8_0.gguf
v q8-s20 $Q8 20; v q5-s20 $Q5 20; v q5-s26 $Q5 26
python -X utf8 $R/ctxmax.py new-q5-1m-s20 $R/base.json 1048576 split=20 lens=45 exe=$X 2>&1 | tail -4 | cut -c1-900 | tee -a $R/ctxmax.txt
