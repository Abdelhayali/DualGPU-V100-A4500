@echo off
rem one.bat <name> (extra defines in the variable VX): builds <name>.cu with the engine's headers on the include path (sm_70)
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul || exit /b 1
set PATH=D:\pxa\cuda-12.9\bin;%PATH%
cd /d D:\DualGPU\kernel\volta-quick
nvcc -std=c++20 -O3 -arch=sm_70 --expt-relaxed-constexpr -Xcompiler=/MD -ID:\DualGPU\kernel\src-strata-0238\engine\include -ID:\DualGPU\kernel\src-strata-0238\engine\src\glimmer %VX% %2 %3 %4 -o %1.exe %1.cu > %1.txt 2>&1 || (type %1.txt & exit /b 1)
echo OK
