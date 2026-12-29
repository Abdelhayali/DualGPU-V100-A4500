r() { python -X utf8 -u hy.py "$@" > out-$1.txt 2>&1; grep -vE 'trimmed' out-$1.txt >> speed.txt; grep -aE 'RESIDENT gpu_slots' ../logs/hy41-$1.log | cut -c1-200 >> speed.txt; }
r nd-auto base-nd.json lens=4,20
r nd-auto-cpu12 base-nd.json lens=20 STRATA_HY4_FLASH_CPU_MISS_MAX=12
r nd-auto-256k base-nd.json ctx=262144 lens=20
echo TUNE2 DONE >> speed.txt
