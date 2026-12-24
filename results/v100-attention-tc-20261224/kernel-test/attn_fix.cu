// attn_fix.cu: where the fixed cost of a call of the new attention kernel comes from (position 0, nothing to compute)
#include <chrono>
#include <cstdio>
#include <vector>
#include "glimmer_kernels.cuh"
#include "glimmer_volta_attn.cuh"
using namespace strata::glimmer;
static double now_ms() { return std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now().time_since_epoch()).count(); }
__global__ void k_small(float* p) { __shared__ float s[64]; s[threadIdx.x & 63] = 1.0f; __syncthreads(); if (threadIdx.x == 0) p[blockIdx.x] = s[1]; }
__global__ void k_smem(float* p) { extern __shared__ float s[]; s[threadIdx.x] = 1.0f; __syncthreads(); if (threadIdx.x == 0) p[blockIdx.x] = s[1]; }
int main() {
    const int T = 16, n_head = 32, n_kv = 2, D = 128, S = 40;
    const size_t n_ml = size_t(16) * n_head * 64;
    uint8_t *dk, *dv; float *dq, *o, *po, *pm, *pl; int* dpos;
    cudaMalloc(&dk, 1 << 20); cudaMalloc(&dv, 1 << 20); cudaMalloc(&dq, 16 * n_head * D * 4); cudaMalloc(&o, 16 * n_head * D * 4);
    cudaMalloc(&po, n_ml * D * 4); cudaMalloc(&pm, n_ml * 4); cudaMalloc(&pl, n_ml * 4); cudaMalloc(&dpos, 4);
    cudaMemset(dk, 0, 1 << 20); cudaMemset(dv, 0, 1 << 20); cudaMemset(dq, 0, 16 * n_head * D * 4); cudaMemset(dpos, 0, 4);
    for (int kb : {8, 32, 64, 96}) cudaFuncSetAttribute(k_smem, cudaFuncAttributeMaxDynamicSharedMemorySize, 96 * 1024);
    auto attn = [&] { volta_attn::launch(volta_attn::kFmtQ4_1, dq, dk, dv, po, pm, pl, dpos, T, n_head, n_kv, D, 0, 0, true, 0.088f, S, S, 0); };
    auto old = [&] { kernels::k_gqa_attention_q4_1_split_s1<2, false><<<dim3(2, 8, 32), 256>>>(dq, dk, dv, po, pm, pl, dpos, T, n_head, n_kv, D, 0, 0, true, 0.088f, 32); };
    auto red = [&] { kernels::launch_gqa_split_reduce(po, pm, pl, o, T, n_head, D, S, S, 0); };
    auto small = [&] { k_small<<<80, 64>>>(o); };
    auto time = [&](const char* name, auto fn) {
        fn(); cudaDeviceSynchronize();
        const double t0 = now_ms();
        for (int i = 0; i < 200; ++i) fn();
        cudaDeviceSynchronize();
        std::printf("%-44s %7.1f us per call\n", name, (now_ms() - t0) * 1000.0 / 200);
    };
    time("small kernel (80 blocks)", small);
    for (int kb : {8, 32, 48, 64, 89, 96}) {
        char nm[64]; std::snprintf(nm, sizeof nm, "kernel with %d KB of shared memory", kb);
        time(nm, [&] { k_smem<<<80, 256, size_t(kb) * 1024>>>(o); });
        std::snprintf(nm, sizeof nm, "  the same, then a small kernel");
        time(nm, [&] { k_smem<<<80, 256, size_t(kb) * 1024>>>(o); small(); });
    }
    time("new attention kernel", attn);
    time("new attention kernel + small kernel", [&] { attn(); small(); });
    time("new attention kernel + reduce", [&] { attn(); red(); });
    time("old attention kernel", old);
    time("old attention kernel + reduce", [&] { old(); red(); });
    time("reduce", red);
    std::printf("%s\n", cudaGetErrorString(cudaGetLastError()));
}
