call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul || exit /b 1
set CUDA=D:\pxa\cuda-12.9
set PATH=%CUDA%\bin;%PATH%
set CUDACXX=%CUDA%\bin\nvcc.exe
set CUDA_PATH=%CUDA%
set VCPKG_ROOT=D:\tools\vcpkg
set B=D:\DualGPU\kernel\src-volta-revival\build-v100
cd /d D:\DualGPU\kernel\src-volta-revival
cmake -S . -B %B% -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_CUDA_ARCHITECTURES=70 -DNINFER_BUILD_APPS=ON -DBUILD_TESTING=OFF -DNINFER_BUILD_BENCHMARKS=OFF -DCUDAToolkit_ROOT=%CUDA% -DCMAKE_CUDA_COMPILER=%CUDA%\bin\nvcc.exe -DCMAKE_TOOLCHAIN_FILE=D:/tools/vcpkg/scripts/buildsystems/vcpkg.cmake -DVCPKG_TARGET_TRIPLET=x64-windows || exit /b 1
cmake --build %B% --target ninfer-serve -j 12 || exit /b 1
copy /y "%CUDA%\bin\cudart64_12.dll" %B%\apps\ >nul
copy /y "%CUDA%\bin\cublas64_12.dll" %B%\apps\ >nul
copy /y "%CUDA%\bin\cublasLt64_12.dll" %B%\apps\ >nul
