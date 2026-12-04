@echo off
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul || exit /b 1
set "CUDA_PATH=D:\pxa\cuda-12.9"
set "PATH=%CUDA_PATH%\bin;%PATH%"
set "SRC=D:\DualGPU\kernel\src-strata-q4"
set "B=D:\DualGPU\kernel\build-strata-vision"
cmake -G Ninja -S "%SRC%\terminal\tools\vision" -B "%B%" -DCMAKE_BUILD_TYPE=Release -DSTRATA_VISION_CUDA=ON -DSTRATA_PORTABLE=ON "-DCMAKE_CUDA_ARCHITECTURES=70-real;86-real" -DCMAKE_C_COMPILER=cl -DCMAKE_CXX_COMPILER=cl "-DCMAKE_CUDA_COMPILER=%CUDA_PATH%/bin/nvcc.exe" "-DCUDAToolkit_ROOT=%CUDA_PATH%" || exit /b 1
cmake --build "%B%" --target strata-vision -j 8 || exit /b 1
copy /y "%B%\bin\strata-vision.exe" "D:\DualGPU\kernel\build-strata-q4\" && copy /y "%B%\bin\strata-vision.exe" "D:\DualGPU\kernel\build-strata-q4-v100\"
echo DONE
