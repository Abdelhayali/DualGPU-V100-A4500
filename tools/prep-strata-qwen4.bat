@echo off
rem Turns the unsloth Qwen4-35B-A3B UD-IQ3_XXS GGUF into Strata's form (models\qwen4-35b-a3b\strata), as in alesha-pro/Strata's README:
rem a 40-layer trunk GGUF, a pack (--compat-bf16: these files have Q8_0 projections the engine reads as BF16), the MTP runtime
rem pack (needs MTP\mtp-Qwen4-35B-A3B-Q8_0.gguf from unsloth) and a uniform 40x256 expert profile for the VRAM expert cache.
setlocal
set T=D:\DualGPU\kernel\src-strata-q4\terminal\tools
set M=D:\DualGPU\models\qwen4-35b-a3b
set O=%M%\strata
if not exist %O% mkdir %O%
python %T%\qwen4_split_gguf.py --gguf %M%\UD-IQ3_XXS\Qwen4-35B-A3B-UD-IQ3_XXS-00001-of-00002.gguf --out %O%\Qwen4-35B-A3B-UD-IQ3_XXS-trunk40.gguf || exit /b 1
python %T%\iq_pack.py --gguf %O%\Qwen4-35B-A3B-UD-IQ3_XXS-trunk40.gguf --out %O%\pack-IQ3_XXS --compat-bf16 || exit /b 1
python %T%\qwen4_mtp_rt.py --gguf %M%\MTP\mtp-Qwen4-35B-A3B-Q8_0.gguf --out %O%\mtp-rt-q4_0 --experts q4_0 || exit /b 1
python -c "import struct;p=[(l,e) for e in range(256) for l in range(40)];f=open(r'%O%\expert-profile-40x256-uniform.bin','wb');f.write(b'STRP'+struct.pack('<5I',1,40,256,len(p),len(p)));[f.write(struct.pack('<2H',l,e)) for l,e in p]"
