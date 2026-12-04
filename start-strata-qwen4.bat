@echo off
rem Qwen4-35B-A3B on the Strata engine (alesha-pro/Strata qwen4-opt), OpenAI API on http://127.0.0.1:<port>/v1
rem Usage: start-strata-qwen4.bat [a4500|v100|v100solo|a4500-q4|v100-q4|v100solo-q4|both-q4] [port]     (v100solo: engine + picture reader both on the V100; default a4500, port 8902)
rem Files: tools\prep-strata-qwen4.bat makes the packs; kernel\build-strata-q4.bat [v100] builds the engines, tools\build-strata-vision.bat the picture reader (it runs on the other card).
setlocal
set CARD=%~1
if "%CARD%"=="" set CARD=a4500
set PORT=%~2
if "%PORT%"=="" set PORT=8902
rem the CPU share of prompt reading is slower than the GPU on this 2.0 GHz Xeon
set STRATA_PREFILL_CPU_SHARE=0
cd /d D:\DualGPU\kernel\src-strata-q4\terminal
python -m serve.server --engine strata --config D:\DualGPU\configs\strata\qwen4-%CARD%.json --port %PORT% --no-api-key
