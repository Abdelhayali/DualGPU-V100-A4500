@echo off
rem llama.cpp master 79513e8 (Glimmer 1.5 vision, q4_1 FA KV), both cards (sm_70 V100, sm_86 A4500).
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul || exit /b 1
set CUDA=D:\pxa\cuda-12.9
set PATH=%CUDA%\bin;%PATH%
rem HomeAI follow-up messages: accept Responses input items llama.cpp rejects (assistant without type, reasoning without text)
git -C D:\DualGPU\kernel\llama-master2 apply --check D:\DualGPU\kernel\patches\llama-79513e8-responses-lenient-input.patch 2>nul && git -C D:\DualGPU\kernel\llama-master2 apply D:\DualGPU\kernel\patches\llama-79513e8-responses-lenient-input.patch
rem lenient draft acceptance (LLAMA_SPEC_LENIENT=<logit margin>), unsplit output layer for -sm tensor + DFlash (LLAMA_META_MIRROR_OUTPUT=1), draft statistics in the log
git -C D:\DualGPU\kernel\llama-master2 apply --check D:\DualGPU\kernel\patches\llama-79513e8-lenient-accept-mirror-output.patch 2>nul && git -C D:\DualGPU\kernel\llama-master2 apply D:\DualGPU\kernel\patches\llama-79513e8-lenient-accept-mirror-output.patch
rem DFlash-2 with --split-mode tensor (kuraneko1/llama-cpp-dflash2-tp-patch 0001): draft pinned to one GPU, logits gathered before top-k
git -C D:\DualGPU\kernel\llama-master2 apply --check D:\DualGPU\kernel\patches\kuraneko1-dflash2-tp\0001-dflash2-tensor-parallel.patch 2>nul && git -C D:\DualGPU\kernel\llama-master2 apply D:\DualGPU\kernel\patches\kuraneko1-dflash2-tp\0001-dflash2-tensor-parallel.patch
rem lenient draft acceptance also while a lazy tool-call grammar waits for its trigger (tools in the request no longer force strict acceptance on plain text)
git -C D:\DualGPU\kernel\llama-master2 apply --check D:\DualGPU\kernel\patches\llama-79513e8-lenient-lazy-grammar.patch 2>nul && git -C D:\DualGPU\kernel\llama-master2 apply D:\DualGPU\kernel\patches\llama-79513e8-lenient-lazy-grammar.patch
cmake -S D:\DualGPU\kernel\llama-master2 -B D:\DualGPU\kernel\llama-master2\build -G Ninja -DCMAKE_BUILD_TYPE=Release ^
  -DGGML_CUDA=ON -DLLAMA_BUILD_UI=OFF -DLLAMA_CURL=OFF -DGGML_CUDA_FA_QUANTS="q4_0-q4_0;q8_0-q8_0;f16-f16;bf16-bf16;f8_e4m3-f8_e4m3;q4_1-q4_1;q8_0-f16;q4_1-f16" -DCMAKE_CUDA_ARCHITECTURES="70-real;86-real" ^
  -DCUDAToolkit_ROOT="%CUDA%" -DCMAKE_CUDA_COMPILER="%CUDA%\bin\nvcc.exe" || exit /b 1
cmake --build D:\DualGPU\kernel\llama-master2\build --target llama-server llama-bench -j 6 || exit /b 1
copy /y "%CUDA%\bin\cudart64_12.dll" D:\DualGPU\kernel\llama-master2\build\bin\ >nul
copy /y "%CUDA%\bin\cublas64_12.dll" D:\DualGPU\kernel\llama-master2\build\bin\ >nul
copy /y "%CUDA%\bin\cublasLt64_12.dll" D:\DualGPU\kernel\llama-master2\build\bin\ >nul
echo BUILD OK
