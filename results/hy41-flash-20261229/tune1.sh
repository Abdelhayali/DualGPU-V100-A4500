G=/d/Launcher/models/hy4.1-flash/Hy4.1-flash-GSQ-RCO-IQ2_XXS.gguf
r() { cat $G > /dev/null; python -X utf8 -u hy.py "$@" > out-$1.txt 2>&1; grep -vE 'trimmed' out-$1.txt >> speed.txt; grep -aE 'RESIDENT gpu_slots|DFLY_STATS' ../logs/hy41-$1.log | cut -c1-230 | sed -n '1p;3p' >> speed.txt; }
r ev125 base-both.json lens=20 +--expert-vram=12.5 +--resident-experts=
r ev125-cpu12 base-both.json +--expert-vram=12.5 +--resident-experts= STRATA_HY4_FLASH_CPU_MISS_MAX=12
r ev125-nodraft base-both.json lens=20 +--expert-vram=13.5 +--resident-experts= -draft-model -draft-window +--draft=off
echo TUNE1 DONE >> speed.txt
