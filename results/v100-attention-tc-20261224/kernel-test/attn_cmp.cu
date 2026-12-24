// attn_cmp.cu: the tensor-core attention kernel for Volta against the FP32 kernels the engine uses today.
// Same queries and caches through both, outputs compared; time per layer for a round of T positions (or a prompt chunk) at several
// conversation lengths. Usage: attn_cmp [query scale] [forced splits of the new kernel] [only cases with T == this]
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <random>
#include <vector>
#include "glimmer_kernels.cuh"
#include "glimmer_volta_attn.cuh"
using namespace strata::glimmer;

static double now_ms() { return std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now().time_since_epoch()).count(); }

int main(int argc, char** argv) {
    const float qscale = argc > 1 ? static_cast<float>(std::atof(argv[1])) : 3.0f;
    const int force = argc > 2 ? std::atoi(argv[2]) : 0, only_t = argc > 3 ? std::atoi(argv[3]) : 0;
    const int n_head = 32, n_kv = 2, D = 128, max_t = 2048, max_pos = 300000 + max_t;
    const float scale = 0.0883883f;
    std::mt19937 r(3);
    std::normal_distribution<float> nd;

    // global layers: 4-bit cache, every earlier position
    const int stride = kernels::kv_q4_1_stride(n_kv, D);
    std::vector<uint8_t> hk(size_t(max_pos) * stride), hv(hk.size());
    for (size_t b = 0; b < hk.size() / 20; ++b)
        for (auto* h : {&hk, &hv}) {
            const float lo = -1.5f - 0.5f * std::fabs(nd(r)), hi = 1.5f + 0.5f * std::fabs(nd(r));
            const __half d = __float2half((hi - lo) / 15.0f), m = __float2half(lo);
            memcpy(&(*h)[b * 20], &d, 2); memcpy(&(*h)[b * 20 + 2], &m, 2);
            for (int i = 4; i < 20; ++i) (*h)[b * 20 + i] = uint8_t(r());
        }
    // sliding-window layers: FP16 ring (the engine sizes it for the window plus the longest chunk)
    const int sw_win = 2048, ring = 4608;
    std::vector<__half> rk(size_t(ring) * n_kv * D), rv(rk.size());
    for (auto& x : rk) x = __float2half(nd(r));
    for (auto& x : rv) x = __float2half(nd(r));

    std::vector<float> q(size_t(max_t) * n_head * D);
    for (auto& x : q) x = nd(r) * qscale;

    uint8_t *dk, *dv; __half *drk, *drv; float *dq, *o_ref, *o_new, *po, *pm, *pl; int* dpos;
    const int part_rows = 16 * 64;
    const size_t n_ml = size_t(part_rows) * n_head, n_out = q.size();
    cudaMalloc(&dk, hk.size()); cudaMalloc(&dv, hv.size()); cudaMalloc(&drk, rk.size() * 2); cudaMalloc(&drv, rv.size() * 2);
    cudaMalloc(&dq, n_out * 4); cudaMalloc(&o_ref, n_out * 4); cudaMalloc(&o_new, n_out * 4);
    cudaMalloc(&po, n_ml * D * 4); cudaMalloc(&pm, n_ml * 4); cudaMalloc(&pl, n_ml * 4); cudaMalloc(&dpos, 4);
    cudaMemcpy(dk, hk.data(), hk.size(), cudaMemcpyHostToDevice); cudaMemcpy(dv, hv.data(), hv.size(), cudaMemcpyHostToDevice);
    cudaMemcpy(drk, rk.data(), rk.size() * 2, cudaMemcpyHostToDevice); cudaMemcpy(drv, rv.data(), rv.size() * 2, cudaMemcpyHostToDevice);
    cudaMemcpy(dq, q.data(), n_out * 4, cudaMemcpyHostToDevice);

    struct Case { const char* name; bool swa; int pos; int T; };
    const Case cases[] = {{"global", false, 0, 16}, {"global", false, 7, 16}, {"global", false, 200, 16}, {"global", false, 1000, 16},
                          {"global", false, 4096, 16}, {"global", false, 16000, 16}, {"global", false, 32000, 16}, {"global", false, 100000, 16},
                          {"global", false, 300000, 16}, {"window", true, 0, 16}, {"window", true, 300, 16}, {"window", true, 2040, 16},
                          {"window", true, 5000, 16}, {"window", true, 100000, 16}, {"global", false, 5000, 9}, {"window", true, 5000, 5},
                          {"global", false, 30000, 128}, {"global", false, 30000, 500}, {"window", true, 30000, 128},
                          {"global", false, 0, 2048}, {"global", false, 16000, 2048}, {"global", false, 100000, 2048},
                          {"window", true, 0, 2048}, {"window", true, 30000, 2048},
                          {"global", false, 0, 256}, {"global", false, 2000, 256}, {"global", false, 8000, 256}, {"global", false, 15000, 256},
                          {"window", true, 0, 256}, {"window", true, 8000, 256}, {"global", false, 8000, 1024}, {"window", true, 8000, 1024}};
    std::vector<float> a(n_out), b(n_out);
    std::printf("query scale %.1f, forced splits %d\n", qscale, force);
    for (const Case& c : cases) {
        const int T = c.T;
        if (only_t && T != only_t) continue;
        cudaMemcpy(dpos, &c.pos, 4, cudaMemcpyHostToDevice);
        const int old_splits = c.swa ? 8 : 32;
        auto run_old = [&] {
            if (T <= 16) {
                const dim3 g1(n_kv, (T + 1) / 2, old_splits);
                if (c.swa)
                    kernels::k_gqa_attention_fp16_split_s1<2, false><<<g1, 256>>>(dq, drk, drv, po, pm, pl, dpos, T, n_head, n_kv, D, sw_win, ring, true, scale, old_splits);
                else
                    kernels::k_gqa_attention_q4_1_split_s1<2, false><<<g1, 256>>>(dq, dk, dv, po, pm, pl, dpos, T, n_head, n_kv, D, 0, 0, true, scale, old_splits);
                kernels::launch_gqa_split_reduce(po, pm, pl, o_ref, T, n_head, D, old_splits, old_splits, 0);
            } else if (c.swa) {
                kernels::k_gqa_flash_prefill<<<dim3((T + 3) / 4, 2 * n_kv), 256>>>(dq, drk, drv, o_ref, dpos, T, n_head, n_kv, D, sw_win, ring, scale);
            } else {
                kernels::launch_gqa_flash_prefill_q4_1(dq, dk, dv, o_ref, dpos, T, n_head, n_kv, D, 0, 0, scale, 7, 0);
            }
        };
        auto run_new = [&] {
            if (c.swa)
                volta_attn::launch(volta_attn::kFmtFp16, dq, drk, drv, o_new, po, pm, pl, part_rows, dpos, T, n_head, n_kv, D, sw_win, ring, true, scale, 0, force);
            else
                volta_attn::launch(volta_attn::kFmtQ4_1, dq, dk, dv, o_new, po, pm, pl, part_rows, dpos, T, n_head, n_kv, D, 0, 0, true, scale, 0, force);
        };
        double t_old = 0, t_new = 0;
        for (int which = 0; which < 2; ++which) {
            auto& fn_time = which ? t_new : t_old;
            if (which) run_new(); else run_old();
            cudaDeviceSynchronize();
            const long long work = static_cast<long long>(c.pos + T) * T;
            const int reps = which ? (work > 20000000 ? 3 : 20) : (work > 4000000 ? 1 : work > 400000 ? 3 : 20);
            const double t0 = now_ms();
            for (int i = 0; i < reps; ++i) { if (which) run_new(); else run_old(); }
            cudaDeviceSynchronize();
            fn_time = (now_ms() - t0) / reps;
        }
        const cudaError_t err = cudaGetLastError();
        cudaMemcpy(a.data(), o_ref, n_out * 4, cudaMemcpyDeviceToHost); cudaMemcpy(b.data(), o_new, n_out * 4, cudaMemcpyDeviceToHost);
        double sd = 0, sv = 0, md = 0, mv = 0; size_t bad = 0;
        const size_t n = size_t(T) * n_head * D;
        for (size_t i = 0; i < n; ++i) {
            if (!std::isfinite(b[i])) { ++bad; continue; }
            const double dlt = double(a[i]) - b[i];
            sd += dlt * dlt; sv += double(a[i]) * a[i]; md = std::max(md, std::fabs(dlt)); mv = std::max(mv, std::fabs(double(a[i])));
        }
        std::printf("%-6s T %4d position %6d: old %9.3f ms  new %8.3f ms  x%5.1f (splits %2d) | relative rms %.2e, max diff %.4f of max %.2f, not finite %zu  (%s)\n",
                    c.name, T, c.pos, t_old, t_new, t_old / t_new, force > 0 ? force : volta_attn::splits_for(T, n_kv, part_rows),
                    std::sqrt(sd / std::max(sv, 1e-30)), md, mv, bad, cudaGetErrorString(err));
    }
}
