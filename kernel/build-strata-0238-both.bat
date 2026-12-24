@echo off
rem strata-glimmer 0.1.90 (Niko1221/Strata v0.2.38) + the Volta FP16 tensor-core projection (kernel\patches\strata-0238-glimmer-volta-tc-margin-vision.patch), CUDA 12.9, sm_70 + sm_86 (both cards in one engine). %1 = target
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul || exit /b 1
set CUDA=D:\pxa\cuda-12.9
set PATH=%CUDA%\bin;%PATH%
cmake -S D:\DualGPU\kernel\src-strata-0238\engine\src\glimmer -B D:\DualGPU\kernel\build-strata-0238-both -G Ninja -DCMAKE_BUILD_TYPE=Release -DSTRATA_ENABLE_CUDA=ON -DGLIMMER_VOLTA_TEST=ON -DSTRATA_GLIMMER_AVX2=ON -DGLIMMER_VISION_CUDA_ARCHITECTURES="70-real;86-real" ^
  -DCMAKE_CUDA_ARCHITECTURES="70-real;86-real" -DCUDAToolkit_ROOT="%CUDA%" -DCMAKE_CUDA_COMPILER="%CUDA%\bin\nvcc.exe" || exit /b 1
cmake --build D:\DualGPU\kernel\build-strata-0238-both --target %1 -j 6 || exit /b 1
echo BUILD OK
