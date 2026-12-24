// attn_bench.cu: time of the attention the engine runs for a 16-token check on this card, as a function of how long the conversation is.
// Global layers: Q4_1 cache, every earlier position. Sliding-window layers are bounded by their window and not timed here.
#include <chrono>
#include <cstdio>
#include <random>
#include <vector>
#include "glimmer_kernels.cuh"
using namespace strata::glimmer;
int main() {
    const int T = 16, n_head = 32, n_kv = 2, D = 128, splits = 32, max_pos = 300000 + T;
    const int stride = kernels::kv_q4_1_stride(n_kv, D);
    std::mt19937 r(3);
    std::vector<uint8_t> hk(size_t(max_pos) * stride), hv(hk.size());
    for (size_t b = 0; b < hk.size() / 20; ++b) {
        for (auto* h : {&hk, &hv}) {
            __half d = __float2half(0.02f), m = __float2half(-0.15f);
            memcpy(&(*h)[b * 20], &d, 2); memcpy(&(*h)[b * 20 + 2], &m, 2);
            for (int i = 4; i < 20; ++i) (*h)[b * 20 + i] = uint8_t(r());
        }
    }
    std::vector<float> q(size_t(T) * n_head * D);
    std::normal_distribution<float> nd;
    for (auto& x : q) x = nd(r);
    uint8_t *dk, *dv; float *dq, *dout, *po, *pm, *pl; int* dpos;
    const size_t n_ml = size_t(16) * n_head * 64;
    cudaMalloc(&dk, hk.size()); cudaMalloc(&dv, hv.size()); cudaMalloc(&dq, q.size() * 4); cudaMalloc(&dout, q.size() * 4);
    cudaMalloc(&po, n_ml * D * 4); cudaMalloc(&pm, n_ml * 4); cudaMalloc(&pl, n_ml * 4); cudaMalloc(&dpos, 4);
    cudaMemcpy(dk, hk.data(), hk.size(), cudaMemcpyHostToDevice); cudaMemcpy(dv, hv.data(), hv.size(), cudaMemcpyHostToDevice);
    cudaMemcpy(dq, q.data(), q.size() * 4, cudaMemcpyHostToDevice);
    const float scale = 0.0883883f;
    for (int pos : {1000, 4096, 16000, 32000, 100000, 200000, 300000}) {
        cudaMemcpy(dpos, &pos, 4, cudaMemcpyHostToDevice);
        auto run = [&] {
            const dim3 g1(n_kv, (T + 1) / 2, splits);
            kernels::k_gqa_attention_q4_1_split_s1<2, false><<<g1, 256>>>(dq, dk, dv, po, pm, pl, dpos, T, n_head, n_kv, D, 0, 0, true, scale, splits);
            kernels::launch_gqa_split_reduce(po, pm, pl, dout, T, n_head, D, splits, splits, 0);
        };
        run(); cudaDeviceSynchronize();
        const int reps = pos > 50000 ? 3 : 10;
        auto t = std::chrono::steady_clock::now();
        for (int i = 0; i < reps; ++i) run();
        cudaDeviceSynchronize();
        const double ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - t).count() / reps;
        std::printf("position %6d: %.3f ms per global layer, %.1f ms for the 13 global layers (%s)\n", pos, ms, ms * 13, cudaGetErrorString(cudaGetLastError()));
    }
}
