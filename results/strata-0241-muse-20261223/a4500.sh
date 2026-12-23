# A4500, exact, 128K, same flags: 3-bit 0.2.38 official - 0.2.41 - 0.2.41 - 0.2.38, then Meta INT4 Q4_K on 0.2.41
O="--exe D:/DualGPU/kernel/dl-strata-0238/ex/strata-glimmer.exe"; N="--exe D:/DualGPU/kernel/dl-strata-0241/ex/strata-glimmer.exe --ctl D:/DualGPU/kernel/dl-strata-0241/control"
F="--card 1 --port 8912 --host-selector 0 --prefill-chunk 2048"; M=D:/Launcher/models/muse-glimmer-1.5
export VQ_READ=1
python -X utf8 vq.py a-old1 $O $F; python -X utf8 vq.py a-new1 $N $F; python -X utf8 vq.py a-new2 $N $F; python -X utf8 vq.py a-old2 $O $F
python -X utf8 vq.py a-new-int4 $N $F --gguf $M/Muse-Glimmer-1.5-30B-INT4-Q4_K.gguf --draft $M/dflash-Muse-Glimmer-1.5-30B-INT4-Q4_K.gguf; echo A4500 DONE
