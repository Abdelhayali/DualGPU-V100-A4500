cd /d/DualGPU; R=results/muse-ud-q5kxl-20261231; N=kernel/strata-glimmer-0238-both-q5
mkdir -p $N && cp kernel/strata-glimmer-0238-both/*.dll $N/ && cp kernel/build-strata-0238-both/strata-glimmer.exe $N/
t() { python -X utf8 $R/ctxmax.py "$@" exe=D:/DualGPU/$N/strata-glimmer.exe 2>&1 | tail -4 | cut -c1-900 | tee -a $R/ctxmax.txt; grep -hoE 'volta_tc: [0-9]+ matrices.*|vision card failed.*' results/logs/ctx-$1.log | sort | uniq -c; }
t new-q5-300k-s20 $R/base.json 307200 split=20 lens=45
t new-q5-300k-s26 $R/base.json 307200 split=26 lens=45
t new-q8file-300k-s20 $R/base-q8file.json 307200 lens=45
