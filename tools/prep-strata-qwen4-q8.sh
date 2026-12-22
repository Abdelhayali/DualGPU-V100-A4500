# Q8_0 (unsloth, shard 1) -> Strata form in models/qwen4-35b-a3b/strata, with Strata 0.2.37's tools; the Q8 / BF16 n-gram table is separate
set -e
T=D:/DualGPU/kernel/dl-strata-0237/control/tools; M=D:/DualGPU/models/qwen4-35b-a3b; O=$M/strata
python $T/qwen4_split_gguf.py --gguf $M/Q8_0/Qwen4-35B-A3B-Q8_0-00001-of-00002.gguf --out $O/Qwen4-35B-A3B-Q8_0-trunk40.gguf
python $T/iq_pack.py --gguf $O/Qwen4-35B-A3B-Q8_0-trunk40.gguf --out $O/pack-Q8_0 --compat-bf16
[ -d $O/pack-Q8_0/tokenizer ] || cp -r $O/pack-Q4_K_XL/tokenizer $O/pack-Q8_0/tokenizer
echo PREP DONE
