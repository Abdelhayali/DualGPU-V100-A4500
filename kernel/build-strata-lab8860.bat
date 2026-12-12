@echo off
rem Strata lab/best-qwen4-8860 (cobra91/Strata-DualGPU a5233a6) for the V100 + A4500 (sm_70 + sm_86), q4_lite geometry, our own build to edit V100 kernels.
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul || exit /b 1
set CUDA=D:\pxa\cuda-12.9
set PATH=%CUDA%\bin;%PATH%
set B=D:\DualGPU\kernel\build-strata-lab8860
cmake -G Ninja -S D:\DualGPU\kernel\src-strata-lab8860\engine -B %B% -DCMAKE_BUILD_TYPE=Release -DSTRATA_ENABLE_CUDA=ON ^
  -DSTRATA_BUILD_TESTS=OFF -DSTRATA_NATIVE_EXPERTS=ON -DSTRATA_PORTABLE=ON -DSTRATA_BUILD_HY4_FLASH=OFF -DSTRATA_EXPERIMENTAL_SM60=ON ^
  -DSTRATA_GEOMETRY=q4_lite -DCMAKE_CUDA_ARCHITECTURES=70-real;86-real -DCUDAToolkit_ROOT="%CUDA%" -DCMAKE_CUDA_COMPILER="%CUDA%\bin\nvcc.exe" || exit /b 1
cmake --build %B% --target strata -j 16 || exit /b 1
copy /y "%CUDA%\bin\cudart64_12.dll" %B%\ >nul
copy /y "%CUDA%\bin\cublas64_12.dll" %B%\ >nul
copy /y "%CUDA%\bin\cublasLt64_12.dll" %B%\ >nul
echo BUILD OK
