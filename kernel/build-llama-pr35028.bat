@echo off
rem llama.cpp PR #35028 (NemoChonk / Mistral 5 Nano), commit 56489a5, both cards (sm_70 V100, sm_86 A4500).
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul || exit /b 1
set CUDA=D:\pxa\cuda-12.9
set PATH=%CUDA%\bin;%PATH%
cmake -S D:\DualGPU\kernel\llama-pr35028 -B D:\DualGPU\kernel\llama-pr35028\build -G Ninja -DCMAKE_BUILD_TYPE=Release ^
  -DGGML_CUDA=ON -DLLAMA_BUILD_UI=OFF -DLLAMA_CURL=OFF -DCMAKE_CUDA_ARCHITECTURES="70-real;86-real" ^
  -DCUDAToolkit_ROOT="%CUDA%" -DCMAKE_CUDA_COMPILER="%CUDA%\bin\nvcc.exe" || exit /b 1
cmake --build D:\DualGPU\kernel\llama-pr35028\build --target llama-server llama-bench -j 12 || exit /b 1
copy /y "%CUDA%\bin\cudart64_12.dll" D:\DualGPU\kernel\llama-pr35028\build\bin\ >nul
copy /y "%CUDA%\bin\cublas64_12.dll" D:\DualGPU\kernel\llama-pr35028\build\bin\ >nul
copy /y "%CUDA%\bin\cublasLt64_12.dll" D:\DualGPU\kernel\llama-pr35028\build\bin\ >nul
echo BUILD OK
