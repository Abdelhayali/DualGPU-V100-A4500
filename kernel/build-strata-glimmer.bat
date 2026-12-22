@echo off
rem strata-glimmer: Muse Glimmer 1.5 engine of Niko1221/Strata PR #10460 (cobra91/Strata-DualGPU feat/muse-glimmer-gguf 733839e19), CUDA 12.9, sm_70 (V100) + sm_86 (A4500).
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul || exit /b 1
set CUDA=D:\pxa\cuda-12.9
set PATH=%CUDA%\bin;%PATH%
cmake -S D:\DualGPU\kernel\src-strata-glimmer\engine -B D:\DualGPU\kernel\build-strata-glimmer -G Ninja -DCMAKE_BUILD_TYPE=Release -DSTRATA_ENABLE_CUDA=ON -DSTRATA_BUILD_GLIMMER=ON -DSTRATA_BUILD_TESTS=OFF -DSTRATA_EXPERIMENTAL_SM60=ON -DSTRATA_BUILD_HY4_FLASH=OFF ^
  -DCMAKE_CUDA_ARCHITECTURES=70-real;86-real -DCUDAToolkit_ROOT="%CUDA%" -DCMAKE_CUDA_COMPILER="%CUDA%\bin\nvcc.exe" || exit /b 1
cmake --build D:\DualGPU\kernel\build-strata-glimmer --target strata-glimmer -j 6 || exit /b 1
echo BUILD OK
