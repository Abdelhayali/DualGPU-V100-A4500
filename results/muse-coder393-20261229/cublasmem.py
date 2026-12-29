# how much card memory cublasCreate and the first FP32 multiply take on the V100
import ctypes as C,os,subprocess
os.environ['CUDA_DEVICE_ORDER']='PCI_BUS_ID'
K='D:/DualGPU/kernel/strata-glimmer-0238-v100-lend/'; os.add_dll_directory(K)
rt=C.CDLL(K+'cudart64_12.dll'); bl=C.CDLL(K+'cublas64_12.dll')
free=lambda: int(subprocess.run('nvidia-smi -i 0 --query-gpu=memory.free --format=csv,noheader,nounits',capture_output=True,text=True).stdout)
p=C.c_void_p(); rt.cudaMalloc(C.byref(p),C.c_size_t(256<<20)); a=free(); print('context up, free',a)
h=C.c_void_p(); print('create',bl.cublasCreate_v2(C.byref(h))); b=free(); print('cublasCreate takes',a-b,'MiB')
one=C.c_float(1); zero=C.c_float(0); n=2048
r=bl.cublasSgemm_v2(h,0,1,n,n,n,C.byref(one),p,n,p,n,C.byref(zero),C.c_void_p(p.value+(64<<20)),n); rt.cudaDeviceSynchronize(); c=free(); print('first gemm',r,'takes',b-c,'MiB')
bl.cublasDestroy_v2(h); print('destroy gives back',free()-c)
