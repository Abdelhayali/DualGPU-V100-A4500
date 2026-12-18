@echo off
rem Maya v1.2.24 maya-nemochonk only: Mistral 5 Nano (NemoChonk-Nano-95B-A7B), both cards (sm_70 V100, sm_86 A4500).
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul || exit /b 1
set CUDA=D:\pxa\cuda-12.9
set PATH=%CUDA%\bin;%PATH%
cmake -S D:\DualGPU\kernel\src-maya8 -B D:\DualGPU\kernel\build-maya8 -G Ninja -DCMAKE_BUILD_TYPE=Release ^
  -DMAYA_ENABLE_CUDA=ON -DMAYA_NEMOCHONK_ONLY=ON -DMAYA_BUILD_TESTS=OFF ^
  -DCMAKE_CUDA_ARCHITECTURES="70-real;86-real" -DCUDAToolkit_ROOT="%CUDA%" -DCMAKE_CUDA_COMPILER="%CUDA%\bin\nvcc.exe" || exit /b 1
cmake --build D:\DualGPU\kernel\build-maya8 -j 12 || exit /b 1
copy /y "%CUDA%\bin\cudart64_12.dll" D:\DualGPU\kernel\build-maya8\ >nul
copy /y "%CUDA%\bin\cublas64_12.dll" D:\DualGPU\kernel\build-maya8\ >nul
copy /y "%CUDA%\bin\cublasLt64_12.dll" D:\DualGPU\kernel\build-maya8\ >nul
echo BUILD OK
