# sp.sh <name> <ora|coder> <ctx>: speed on the A4500 (exact, 0.2.41 engine), four texts + one 16K read
N=$1; C=$3; X=D:/DualGPU/kernel; M=D:/Launcher/models
case $2 in ora) G=$M/muse-ora-3.1bpw/Muse-Glimmer-1.5-30B-Ora-3.1bpw.gguf; D=E:/Launcher/models/muse-glimmer-1.5/dflash-Muse-Glimmer-1.5-30B-INT4-Q4_K.gguf;;
coder) G=$M/muse-coder393/Muse-Glimmer-1.5-30B-Coder393-EfficientThink-Q3_LynnStyle-BF16emb.gguf; D=$M/muse-coder393/dflash-Muse-Glimmer-1.5-30B-Coder393-Assistant-Q4_K_M.gguf;; esac
shift 3
VQ_READ=1 python -X utf8 vq.py $N --port 8912 --card 1 --ctx $C --ctl $X/dl-strata-0241/control --exe $X/strata-glimmer-0241-ora/strata-glimmer.exe --gguf $G --draft $D --host-selector 0 --prefill-chunk 2048 GLIMMER_IQ2_INPLACE=1 GLIMMER_IQ_RESERVE_MIB=0 GLIMMER_ADAPT_K=1 GLIMMER_REWIND=3072 "$@" | tee -a speed.txt
