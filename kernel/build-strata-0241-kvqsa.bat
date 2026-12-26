@echo off
rem strata-glimmer 0.1.93 (Niko1221/Strata v0.2.41) + picture reader on a second card + sparse reading (kernel\patches\glimmer_kvqsa.cuh), CUDA 12.9, sm_70 + sm_86. %1 = target
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul || exit /b 1
set CUDA=D:\pxa\cuda-12.9
set PATH=%CUDA%\bin;%PATH%
cmake -S D:\DualGPU\kernel\src-strata-0241-kvqsa\engine\src\glimmer -B D:\DualGPU\kernel\build-strata-0241-kvqsa -G Ninja -DCMAKE_BUILD_TYPE=Release -DSTRATA_ENABLE_CUDA=ON -DSTRATA_GLIMMER_AVX2=ON -DGLIMMER_VISION_CARD_TEST=ON ^
  -DCMAKE_CUDA_ARCHITECTURES="70-real;86-real" -DCUDAToolkit_ROOT="%CUDA%" -DCMAKE_CUDA_COMPILER="%CUDA%\bin\nvcc.exe" || exit /b 1
cmake --build D:\DualGPU\kernel\build-strata-0241-kvqsa --target %1 -j 6 || exit /b 1
echo BUILD OK
