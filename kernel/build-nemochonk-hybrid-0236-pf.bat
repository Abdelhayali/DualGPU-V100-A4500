@echo off
rem Strata 0.2.36 (engine 0.1.87) NemoChonk engine (ncx runtime) with the hybrid two-card plan (kernel\patches\strata-0236-nemochonk-peer-hybrid.patch + strata-0236-nemochonk-hybrid-fast-prefill.patch, branch hybrid-0236-prefill), CUDA 12.9, sm_70 (V100) + sm_86 (A4500).
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul || exit /b 1
set CUDA=D:\pxa\cuda-12.9
set PATH=%CUDA%\bin;%PATH%
cmake -S D:\DualGPU\kernel\src-strata-0236\engine\src\nemochonk -B D:\DualGPU\kernel\build-nemochonk-hybrid-0236-pf -G Ninja -DCMAKE_BUILD_TYPE=Release ^
  -DCMAKE_CUDA_ARCHITECTURES="70;86" -DCUDAToolkit_ROOT="%CUDA%" -DCMAKE_CUDA_COMPILER="%CUDA%\bin\nvcc.exe" || exit /b 1
cmake --build D:\DualGPU\kernel\build-nemochonk-hybrid-0236-pf --target ncx -j 6 || exit /b 1
echo BUILD OK
