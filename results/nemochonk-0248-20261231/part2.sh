E=D:/DualGPU/kernel/dl-strata-0248/nemo/strata-nemochonk.exe
python -X utf8 nemotry.py v0248-peerpool-128k --exe $E --read 8000,30000 --reps 1 --ctx 131072 --add "--peer-pool"
python -X utf8 nemotry.py v0248-peerpool-v100main-512k --exe $E --read 8000,30000,100000 --reps 1 --gpu 0,1 --add "--peer-pool"
