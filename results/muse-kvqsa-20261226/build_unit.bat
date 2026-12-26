@echo off
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul || exit /b 1
D:\pxa\cuda-12.9\bin\nvcc.exe -O3 -std=c++20 -arch=sm_86 -Xcompiler "/EHsc /Zc:preprocessor" -I D:\DualGPU\kernel\src-strata-0241-kvqsa\engine\src\glimmer -I D:\DualGPU\kernel\src-strata-0241-kvqsa\engine\include -o %~dp0..\..\kernel\build-kvqsa-unit.exe %~dp0kvqsa_unit.cu
