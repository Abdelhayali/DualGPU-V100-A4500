@echo off
rem Strata 0.2.41 NemoChonk engine (ncx runtime) with our two-card hybrid port (patches\strata-0241-nemochonk-peer-hybrid.patch):
rem .strata packs and GGUF files (IQ3_XXS and other i-quants) on two cards, the least-used experts in host RAM. CUDA 12.9, sm_70 (V100) + sm_86 (A4500).
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul || exit /b 1
set CUDA=D:\pxa\cuda-12.9
set PATH=%CUDA%\bin;%PATH%
cmake -S D:\DualGPU\kernel\src-strata-0241\engine\src\nemochonk -B D:\DualGPU\kernel\build-nemochonk-0241-hybrid -G Ninja -DCMAKE_BUILD_TYPE=Release ^
  -DCMAKE_CUDA_ARCHITECTURES="70;86" -DCUDAToolkit_ROOT="%CUDA%" -DCMAKE_CUDA_COMPILER="%CUDA%\bin\nvcc.exe" || exit /b 1
cmake --build D:\DualGPU\kernel\build-nemochonk-0241-hybrid --target ncx -j 6 || exit /b 1
echo BUILD OK
