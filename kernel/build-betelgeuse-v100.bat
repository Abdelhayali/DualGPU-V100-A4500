call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul || exit /b 1
set CUDA=D:\pxa\cuda-12.9
set PATH=%CUDA%\bin;%PATH%
set B=D:\DualGPU\kernel\betelgeuse-0.10.0-src
cmake -G Ninja -S D:\DualGPU\kernel\src-betelgeuse-0.10.0 -B %B% -DCMAKE_BUILD_TYPE=Release -DGGML_CUDA=ON -DCMAKE_CUDA_ARCHITECTURES="70-real;86-real" -DGGML_CUDA_ARCHITECTURES="70;86" -DLLAMA_CURL=OFF -DCUDAToolkit_ROOT="%CUDA%" -DCMAKE_CUDA_COMPILER="%CUDA%\bin\nvcc.exe" || exit /b 1
cmake --build %B% --target bel-server -j 16 || exit /b 1
copy /y "%CUDA%\bin\cudart64_12.dll" %B%\bin\ >nul
copy /y "%CUDA%\bin\cublas64_12.dll" %B%\bin\ >nul
copy /y "%CUDA%\bin\cublasLt64_12.dll" %B%\bin\ >nul
