@echo off
rem Strata qwen4-opt (alesha-pro/Strata 3c7556d8) for both cards: one engine per card (A4500 sm_86, or V100 sm_70 with the experimental Volta switch), Qwen4 geometry q4_lite.
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul || exit /b 1
set CUDA=D:\pxa\cuda-12.9
rem usage: build-strata-q4.bat [v100|both]   (both: one engine for a layer split over the two cards)   (default: the A4500, sm_86)
set ARCH=86-real
set EXTRA=
set SUF=
if /i "%~1"=="v100" (set ARCH=70-real& set EXTRA=-DSTRATA_EXPERIMENTAL_SM60=ON& set SUF=-v100)
if /i "%~1"=="both" (set "ARCH=70-real;86-real"& set EXTRA=-DSTRATA_EXPERIMENTAL_SM60=ON& set SUF=-both)
set PATH=%CUDA%\bin;%PATH%
cmake -S D:\DualGPU\kernel\src-strata-q4\engine -B D:\DualGPU\kernel\build-strata-q4%SUF% -G Ninja -DCMAKE_BUILD_TYPE=Release ^
  -DSTRATA_ENABLE_CUDA=ON -DSTRATA_BUILD_TESTS=OFF -DSTRATA_NATIVE_EXPERTS=ON -DSTRATA_GEOMETRY=q4_lite ^
  -DSTRATA_BUILD_INKLING=OFF -DSTRATA_BUILD_INKLING2=OFF -DSTRATA_BUILD_HY4_FLASH=OFF ^
  -DCMAKE_CUDA_ARCHITECTURES=%ARCH% %EXTRA% -DCUDAToolkit_ROOT="%CUDA%" -DCMAKE_CUDA_COMPILER="%CUDA%\bin\nvcc.exe" || exit /b 1
cmake --build D:\DualGPU\kernel\build-strata-q4%SUF% --target strata -j 24 || exit /b 1
copy /y "%CUDA%\bin\cudart64_12.dll" D:\DualGPU\kernel\build-strata-q4%SUF%\ >nul
copy /y "%CUDA%\bin\cublas64_12.dll" D:\DualGPU\kernel\build-strata-q4%SUF%\ >nul
copy /y "%CUDA%\bin\cublasLt64_12.dll" D:\DualGPU\kernel\build-strata-q4%SUF%\ >nul
echo BUILD OK
