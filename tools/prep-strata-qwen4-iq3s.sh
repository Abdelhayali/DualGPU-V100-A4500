# UD-IQ3_S (unsloth Dynamic v3.5, 28 Dec 2026, shard 1) -> Strata form; the Q8 n-gram table is separate
set -e
T=D:/DualGPU/kernel/dl-strata-0237/control/tools; M=D:/DualGPU/models/qwen4-35b-a3b; O=$M/strata
python -I $T/qwen4_split_gguf.py --gguf $M/UD-IQ3_S/Qwen4-35B-A3B-UD-IQ3_S-00001-of-00002.gguf --out $O/Qwen4-35B-A3B-UD-IQ3_S-v35-trunk40.gguf
python -I $T/iq_pack.py --gguf $O/Qwen4-35B-A3B-UD-IQ3_S-v35-trunk40.gguf --out $O/pack-IQ3_S-v35 --compat-bf16
[ -d $O/pack-IQ3_S-v35/tokenizer ] || cp -r $O/pack-Q4_K_XL/tokenizer $O/pack-IQ3_S-v35/tokenizer
echo PREP DONE
