#pragma once
// engine/src/glimmer/glimmer_kvqsa.cuh
// Sparse reading of the 13 global (position-free) layers for writing rounds in long conversations.
//
// Idea from the KVQSA paper (arXiv 2612.38596): a small trained index per global layer says which earlier 4-token blocks matter.
// This is an own implementation for this engine, written from the paper's formulas; it contains no code of the paper's repository.
//
//   index key of a block  = rms_norm(mean of the 4 tokens' W_k x) * k_norm
//   score(token, block)   = sum over 4 heads of relu(rms_norm(W_q x)[head] * q_norm . block key)
//
// Difference to the paper: one choice of blocks per round instead of one per token. A block's value is its best score over the
// positions of the round, measured from each position's own maximum. The chosen blocks and the most recent tokens are copied, still
// quantized, into one short cache, and the engine's normal attention kernels read that. The global layers have no positions, so the
// order of the short cache does not matter; only the round's own tokens need the causal rule, and they sit at its end.
//
// Every kernel reads the position from the card and has a fixed grid, so the steps can be recorded in a CUDA graph.
// With fewer old blocks than the budget everything is chosen and the result is the full attention.

#include "glimmer_flash_attn_tc.cuh"

#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <stdexcept>
#include <string>
#include <vector>

namespace strata { namespace glimmer { namespace kvqsa {

inline constexpr int kDim = 128;       // index key size
inline constexpr int kHeads = 4;       // query heads of the index
inline constexpr int kBlk = 4;         // tokens per block
inline constexpr int kBins = 4096;     // score histogram
inline constexpr int kChunk = 256;     // blocks per CTA
inline constexpr int kRing = 8192;     // raw index keys kept for blocks that are not complete yet
inline constexpr int kMaxRows = 64;    // positions per round

struct Layer {
    __half* w = nullptr;     // [128 + 512, n_embd] key rows, then query rows
    float* kn = nullptr;     // [128]
    float* qn = nullptr;     // [128]
    __half* blk = nullptr;   // [n_blk, 128]
    __half* ring = nullptr;  // [kRing, 128]
    int* tag = nullptr;      // [kRing] position held by a ring slot
};

struct Ctl {                 // on the card
    int n_old;               // blocks before the recent window
    int tail_start;          // first token of the recent window
    int thr;                 // last histogram bin taken
    int n_sel;               // blocks chosen
};

struct State {
    bool on = false;
    int n_embd = 0, n_blk = 0, budget = 0, pin = 0, row_bytes = 0, cap_rows = 0;
    std::vector<Layer> layers;   // by layer index; w == nullptr when the layer has no index
    float* qidx = nullptr;       // [kMaxRows * 4, 128] scaled queries (as half pairs in the kernel)
    __half* score = nullptr;     // [kMaxRows, n_blk]
    uint32_t* smax = nullptr;    // [kMaxRows] float bits
    uint16_t* bin = nullptr;     // [n_blk]
    int* hist = nullptr;         // [kBins]
    int* cnt = nullptr;          // [chunks]
    int* off = nullptr;          // [chunks]
    int* ids = nullptr;          // [budget]
    Ctl* ctl = nullptr;
    int* pos2 = nullptr;         // position of the round's first token in the short cache
    uint8_t* ck = nullptr;       // short cache
    uint8_t* cv = nullptr;
    size_t bytes = 0;
    int chunks() const { return (n_blk + kChunk - 1) / kChunk; }
};

namespace detail_q {

// Index projections W x: outputs 0..127 are the raw key, 128..639 the 4 query heads. One CTA: 16 positions x 16 outputs on the tensor
// cores, 8 warps with an eighth of the input row each. Grid: (outputs / 16, T / 16), block 256.
__global__ void __launch_bounds__(256) k_project(const float* __restrict__ x, const __half* __restrict__ w, __half* __restrict__ ring,
                                                 int* __restrict__ tag, float* __restrict__ qraw, const int* __restrict__ d_pos, int T,
                                                 int n_embd) {
#if defined(__CUDA_ARCH__) && (__CUDA_ARCH__ >= 800)
    using namespace fatc::detail;
    const int o0 = static_cast<int>(blockIdx.x) * 16, r0 = static_cast<int>(blockIdx.y) * 16;
    const int tid = static_cast<int>(threadIdx.x), warp = tid >> 5, lane = tid & 31, g = lane >> 2, c = lane & 3;
    const int part = n_embd / 8, d0 = warp * part;
    const bool inA = r0 + g < T, inB = r0 + g + 8 < T;
    const float* xa = x + static_cast<size_t>(inA ? r0 + g : 0) * n_embd + d0 + 2 * c;
    const float* xb = x + static_cast<size_t>(inB ? r0 + g + 8 : 0) * n_embd + d0 + 2 * c;
    const __half* w0 = w + static_cast<size_t>(o0 + g) * n_embd + d0 + 2 * c;
    const __half* w1 = w0 + static_cast<size_t>(8) * n_embd;
    float acc[2][4] = {};
    for (int d = 0; d < part; d += 16) {
        const float2 a0 = *reinterpret_cast<const float2*>(xa + d), a1 = *reinterpret_cast<const float2*>(xa + d + 8);
        const float2 b0 = *reinterpret_cast<const float2*>(xb + d), b1 = *reinterpret_cast<const float2*>(xb + d + 8);
        const uint32_t a[4] = {inA ? pack_h2(a0.x, a0.y) : 0u, inB ? pack_h2(b0.x, b0.y) : 0u,
                               inA ? pack_h2(a1.x, a1.y) : 0u, inB ? pack_h2(b1.x, b1.y) : 0u};
        const uint32_t k0 = *reinterpret_cast<const uint32_t*>(w0 + d), k1 = *reinterpret_cast<const uint32_t*>(w0 + d + 8);
        const uint32_t k2 = *reinterpret_cast<const uint32_t*>(w1 + d), k3 = *reinterpret_cast<const uint32_t*>(w1 + d + 8);
        mma_f16_f32_m16n8k16(acc[0], a, k0, k1);
        mma_f16_f32_m16n8k16(acc[1], a, k2, k3);
    }
    __shared__ float sum[8][16][16];   // [warp][position][output]
    for (int n = 0; n < 2; ++n) {
        for (int e = 0; e < 2; ++e) {
            sum[warp][g][8 * n + 2 * c + e] = acc[n][e];
            sum[warp][g + 8][8 * n + 2 * c + e] = acc[n][2 + e];
        }
    }
    __syncthreads();
    const int row = r0 + (tid >> 4), o = o0 + (tid & 15);
    if (row >= T) return;
    float s = 0.0f;
    for (int v = 0; v < 8; ++v) s += sum[v][tid >> 4][tid & 15];
    if (o < kDim) {
        const int p = *d_pos + row, slot = p & (kRing - 1);
        ring[static_cast<size_t>(slot) * kDim + o] = __float2half(s);
        if (o == 0) tag[slot] = p;
    } else {
        qraw[(static_cast<size_t>(row) * kHeads - 1) * kDim + o] = s;
    }
#endif
}

// Mean of 4 raw keys, normalised, for every block the round touched. Grid: T / 4 + 2, block 128.
__global__ void __launch_bounds__(128) k_pool(const __half* __restrict__ ring, const int* __restrict__ tag, const float* __restrict__ kn,
                                              __half* __restrict__ blk, const int* __restrict__ d_pos, int T, int n_blk, float eps) {
    const int pos0 = *d_pos, end = pos0 + T;
    const int b = pos0 / kBlk + static_cast<int>(blockIdx.x), t = static_cast<int>(threadIdx.x);
    if (b * kBlk >= end || b >= n_blk) return;
    float s = 0.0f;
    int n = 0;
    for (int j = 0; j < kBlk; ++j) {
        const int p = b * kBlk + j, slot = p & (kRing - 1);
        if (p < end && tag[slot] == p) {
            s += __half2float(ring[static_cast<size_t>(slot) * kDim + t]);
            ++n;
        }
    }
    s = (n > 0) ? s / static_cast<float>(n) : 0.0f;
    __shared__ float part[4];
    float sq = s * s;
    for (int d = 16; d > 0; d >>= 1) sq += __shfl_xor_sync(0xffffffffu, sq, d);
    if ((t & 31) == 0) part[t >> 5] = sq;
    __syncthreads();
    const float inv = rsqrtf((part[0] + part[1] + part[2] + part[3]) / static_cast<float>(kDim) + eps);
    blk[static_cast<size_t>(b) * kDim + t] = __float2half(s * inv * kn[t]);
}

// Index queries, normalised in place. Grid: T * 4 heads, block 128.
__global__ void __launch_bounds__(128) k_query_norm(float* __restrict__ q, const float* __restrict__ qn, float eps) {
    const int t = static_cast<int>(threadIdx.x);
    float* r = q + static_cast<size_t>(blockIdx.x) * kDim;
    const float s = r[t];
    __shared__ float part[4];
    float sq = s * s;
    for (int d = 16; d > 0; d >>= 1) sq += __shfl_xor_sync(0xffffffffu, sq, d);
    if ((t & 31) == 0) part[t >> 5] = sq;
    __syncthreads();
    r[t] = s * rsqrtf((part[0] + part[1] + part[2] + part[3]) / static_cast<float>(kDim) + eps) * qn[t];
}

// Recent window and per-round reset.
__global__ void __launch_bounds__(64) k_begin(const int* __restrict__ d_pos, Ctl* __restrict__ ctl, uint32_t* __restrict__ smax, int pin) {
    const int t = static_cast<int>(threadIdx.x);
    smax[t] = 0u;
    if (t == 0) {
        const int start = max(0, *d_pos - pin) / kBlk * kBlk;
        ctl->tail_start = start;
        ctl->n_old = start / kBlk;
    }
}

// Scores of 256 blocks for 16 positions on the tensor cores: 4 warps, each 4 positions x 4 heads = 16 rows. Grid: (chunks, T / 16).
__global__ void __launch_bounds__(128) k_score(const float* __restrict__ q, const __half* __restrict__ blk, const Ctl* __restrict__ ctl,
                                               __half* __restrict__ score, uint32_t* __restrict__ smax, int T, int n_blk) {
#if defined(__CUDA_ARCH__) && (__CUDA_ARCH__ >= 800)   // the header above undefines its own switch
    using namespace fatc::detail;
    struct Sm { alignas(16) __half k[32][kDim]; };
    __shared__ Sm sm;
    const int n_old = ctl->n_old;
    const int b0 = static_cast<int>(blockIdx.x) * kChunk;
    if (b0 >= n_old) return;
    const int tid = static_cast<int>(threadIdx.x), warp = tid >> 5, lane = tid & 31, g = lane >> 2, c = lane & 3;
    const int tok0 = (static_cast<int>(blockIdx.y) * 4 + warp) * 4;   // first of this warp's 4 positions
    const bool work = tok0 < T;

    uint32_t qf[8][4] = {};
    if (work) {
        const int rA = tok0 * kHeads + g, rB = rA + 8, rmax = T * kHeads;
        for (int d = 0; d < 8; ++d) {
            float2 a0 = make_float2(0.f, 0.f), a1 = a0, e0 = a0, e1 = a0;
            if (rA < rmax) {
                const float* p = q + static_cast<size_t>(rA) * kDim + d * 16 + 2 * c;
                a0 = make_float2(p[0], p[1]); a1 = make_float2(p[8], p[9]);
            }
            if (rB < rmax) {
                const float* p = q + static_cast<size_t>(rB) * kDim + d * 16 + 2 * c;
                e0 = make_float2(p[0], p[1]); e1 = make_float2(p[8], p[9]);
            }
            qf[d][0] = pack_h2(a0.x, a0.y); qf[d][1] = pack_h2(e0.x, e0.y);
            qf[d][2] = pack_h2(a1.x, a1.y); qf[d][3] = pack_h2(e1.x, e1.y);
        }
    }
    const int tA = tok0 + (g >> 2), tB = tA + 2;
    float mA = 0.0f, mB = 0.0f;
    for (int tile = 0; tile < kChunk && b0 + tile < n_old; tile += 32) {
        __syncthreads();
        const int piece = tid & 15, j0 = tid >> 4;
        for (int p = 0; p < 4; ++p) {
            const int j = j0 + 8 * p, b = b0 + tile + j;
            uint4 v = make_uint4(0u, 0u, 0u, 0u);
            if (b < n_old) v = *reinterpret_cast<const uint4*>(blk + static_cast<size_t>(b) * kDim + piece * 8);
            *reinterpret_cast<uint4*>(&sm.k[j][piece * 8]) = v;
        }
        __syncthreads();
        if (!work) continue;
        float sc[4][4];
        for (int n = 0; n < 4; ++n) sc[n][0] = sc[n][1] = sc[n][2] = sc[n][3] = 0.0f;
#pragma unroll
        for (int d = 0; d < 8; ++d) {
#pragma unroll
            for (int np = 0; np < 2; ++np) {
                uint32_t b[4];
                ldsm_x4(b, &sm.k[8 * (2 * np + (lane >> 4)) + (lane & 7)][d * 16 + ((lane >> 3) & 1) * 8]);
                mma_f16_f32_m16n8k16(sc[2 * np + 0], qf[d], b[0], b[1]);
                mma_f16_f32_m16n8k16(sc[2 * np + 1], qf[d], b[2], b[3]);
            }
        }
        for (int n = 0; n < 4; ++n) {
            for (int e = 0; e < 2; ++e) {
                float a = fmaxf(sc[n][e], 0.0f), z = fmaxf(sc[n][2 + e], 0.0f);
                a += __shfl_xor_sync(0xffffffffu, a, 4);  a += __shfl_xor_sync(0xffffffffu, a, 8);
                z += __shfl_xor_sync(0xffffffffu, z, 4);  z += __shfl_xor_sync(0xffffffffu, z, 8);
                const int b = b0 + tile + 8 * n + 2 * c + e;
                if (b >= n_old) continue;
                mA = fmaxf(mA, a);
                mB = fmaxf(mB, z);
                if ((g & 3) == 0) {
                    if (tA < T) score[static_cast<size_t>(tA) * n_blk + b] = __float2half(a);
                    if (tB < T) score[static_cast<size_t>(tB) * n_blk + b] = __float2half(z);
                }
            }
        }
    }
    if (work && (g & 3) == 0) {
        mA = fmaxf(mA, __shfl_xor_sync(0x000f000fu, mA, 1));  mA = fmaxf(mA, __shfl_xor_sync(0x000f000fu, mA, 2));
        mB = fmaxf(mB, __shfl_xor_sync(0x000f000fu, mB, 1));  mB = fmaxf(mB, __shfl_xor_sync(0x000f000fu, mB, 2));
        if (c == 0) {
            if (tA < T) atomicMax(smax + tA, __float_as_uint(mA));
            if (tB < T) atomicMax(smax + tB, __float_as_uint(mB));
        }
    }
#endif
}

// One value per block for the round, as a histogram bin: 0 = best. Grid: chunks, block 256.
__global__ void __launch_bounds__(256) k_bins(const __half* __restrict__ score, const uint32_t* __restrict__ smax, const Ctl* __restrict__ ctl,
                                              uint16_t* __restrict__ bin, int* __restrict__ hist, int T, int n_blk) {
    const int b = static_cast<int>(blockIdx.x) * kChunk + static_cast<int>(threadIdx.x);
    if (b >= ctl->n_old) return;
    float below = 1e30f, range = 0.0f;
    for (int t = 0; t < T; ++t) {
        const float m = __uint_as_float(smax[t]);
        range = fmaxf(range, m);
        below = fminf(below, m - __half2float(score[static_cast<size_t>(t) * n_blk + b]));
    }
    const int v = (range > 0.0f) ? min(kBins - 1, static_cast<int>(fmaxf(0.0f, below) * ((kBins - 1) / range))) : 0;
    bin[b] = static_cast<uint16_t>(v);
    atomicAdd(hist + v, 1);
}

// Last bin that still fits in the budget; clears the histogram for the next layer. One block of 256.
__global__ void __launch_bounds__(256) k_threshold(int* __restrict__ hist, Ctl* __restrict__ ctl, int budget) {
    __shared__ int h[kBins];
    __shared__ int part[256];
    const int t = static_cast<int>(threadIdx.x);
    int s = 0;
    for (int i = 0; i < kBins / 256; ++i) {
        const int j = t * (kBins / 256) + i;
        h[j] = hist[j];
        hist[j] = 0;
        s += h[j];
    }
    part[t] = s;
    __syncthreads();
    if (t != 0) return;
    int sum = 0, i = 0;
    while (i < 256 && sum + part[i] <= budget) sum += part[i++];
    int thr = i * (kBins / 256) - 1;
    if (i < 256) {
        for (int j = i * (kBins / 256); j < (i + 1) * (kBins / 256) && sum + h[j] <= budget; ++j) {
            sum += h[j];
            thr = j;
        }
        if (sum == 0) ++thr;   // the best bin alone is over the budget: take it and cut it at the budget
        if (sum == 0) while (thr < kBins - 1 && h[thr] == 0) ++thr;
    }
    ctl->thr = thr;
}

__global__ void __launch_bounds__(256) k_count(const uint16_t* __restrict__ bin, const Ctl* __restrict__ ctl, int* __restrict__ cnt) {
    const int chunk = static_cast<int>(blockIdx.x), t = static_cast<int>(threadIdx.x);
    const int b = chunk * kChunk + t;
    const bool in = b < ctl->n_old && static_cast<int>(bin[b]) <= ctl->thr;
    __shared__ int part[8];
    const int n = __popc(__ballot_sync(0xffffffffu, in));
    if ((t & 31) == 0) part[t >> 5] = n;
    __syncthreads();
    if (t == 0) cnt[chunk] = part[0] + part[1] + part[2] + part[3] + part[4] + part[5] + part[6] + part[7];
}

// Where each chunk's choices start, and the position of the round in the short cache. One block of 256; up to 4096 chunks.
__global__ void __launch_bounds__(256) k_offsets(const int* __restrict__ cnt, int* __restrict__ off, Ctl* __restrict__ ctl,
                                                 const int* __restrict__ d_pos, int* __restrict__ pos2, int chunks, int budget) {
    __shared__ int h[4096];
    const int t = static_cast<int>(threadIdx.x);
    for (int j = t; j < chunks; j += 256) h[j] = cnt[j];
    __syncthreads();
    if (t == 0) {
        int sum = 0;
        for (int j = 0; j < chunks; ++j) { const int v = h[j]; h[j] = sum; sum += v; }
        const int n = min(sum, budget);
        ctl->n_sel = n;
        *pos2 = n * kBlk + (*d_pos - ctl->tail_start);
    }
    __syncthreads();
    for (int j = t; j < chunks; j += 256) off[j] = h[j];
}

__global__ void __launch_bounds__(256) k_list(const uint16_t* __restrict__ bin, const Ctl* __restrict__ ctl, const int* __restrict__ off,
                                              int* __restrict__ ids, int budget) {
    const int chunk = static_cast<int>(blockIdx.x), t = static_cast<int>(threadIdx.x);
    const int b = chunk * kChunk + t;
    const bool in = b < ctl->n_old && static_cast<int>(bin[b]) <= ctl->thr;
    __shared__ int part[8];
    const uint32_t m = __ballot_sync(0xffffffffu, in);
    if ((t & 31) == 0) part[t >> 5] = __popc(m);
    __syncthreads();
    int at = off[chunk] + __popc(m & ((1u << (t & 31)) - 1u));
    for (int w = 0; w < (t >> 5); ++w) at += part[w];
    if (in && at < budget) ids[at] = b;
}

// Copy the chosen rows and the recent rows. Rows are whole multiples of 16 bytes in every cache format. Grid: rows / 16, block 256.
__global__ void __launch_bounds__(256) k_gather(const uint8_t* __restrict__ ck, const uint8_t* __restrict__ cv, uint8_t* __restrict__ ok,
                                                uint8_t* __restrict__ ov, const int* __restrict__ ids, const Ctl* __restrict__ ctl,
                                                const int* __restrict__ pos2, int T, int row_bytes) {
    const int n_sel_rows = ctl->n_sel * kBlk, rows = *pos2 + T;
    const int dst = static_cast<int>(blockIdx.x) * 16 + static_cast<int>(threadIdx.x >> 4);
    if (dst >= rows) return;
    const int src = (dst < n_sel_rows) ? ids[dst / kBlk] * kBlk + dst % kBlk : ctl->tail_start + (dst - n_sel_rows);
    const size_t a = static_cast<size_t>(src) * row_bytes, o = static_cast<size_t>(dst) * row_bytes;
    for (int p = static_cast<int>(threadIdx.x & 15) * 16; p < row_bytes; p += 256) {
        *reinterpret_cast<uint4*>(ok + o + p) = *reinterpret_cast<const uint4*>(ck + a + p);
        *reinterpret_cast<uint4*>(ov + o + p) = *reinterpret_cast<const uint4*>(cv + a + p);
    }
}

inline std::vector<float> read_f32(const std::string& path, size_t n) {
    std::FILE* f = std::fopen(path.c_str(), "rb");
    if (!f) throw std::runtime_error("KVQSA: cannot open " + path);
    std::vector<float> v(n);
    const size_t got = std::fread(v.data(), sizeof(float), n, f);
    const bool more = std::fgetc(f) != EOF;
    std::fclose(f);
    if (got != n || more) throw std::runtime_error("KVQSA: wrong size: " + path);
    return v;
}

inline void check(cudaError_t e, const char* what) {
    if (e != cudaSuccess) throw std::runtime_error(std::string("KVQSA ") + what + ": " + cudaGetErrorString(e));
}

inline int env_int(const char* name, int dflt) {
    const char* v = std::getenv(name);
    return (v && *v) ? std::atoi(v) : dflt;
}

}  // namespace detail_q

// alloc(bytes) returns card memory owned by the caller's workspace.
template <class Alloc>
inline void init(State& s, const std::string& dir, const std::vector<int>& global_layers, int n_layers, int n_embd, int max_ctx,
                 int row_bytes, Alloc&& alloc) {
    using namespace detail_q;
    s.n_embd = n_embd;
    s.n_blk = (max_ctx + kBlk - 1) / kBlk;
    s.budget = std::max(1, env_int("GLIMMER_KVQSA_TOPK", 4096) / kBlk);
    s.pin = std::max(64, env_int("GLIMMER_KVQSA_PIN", 12288));
    s.row_bytes = row_bytes;
    s.cap_rows = s.budget * kBlk + s.pin + kBlk + kMaxRows;
    if (n_embd % 128 != 0 || row_bytes % 16 != 0 || s.chunks() > 4096) throw std::runtime_error("KVQSA: unsupported model or cache shape");
    auto take = [&](size_t bytes) { s.bytes += bytes; return static_cast<void*>(alloc(bytes)); };
    auto up = [&](const std::vector<float>& v) {
        auto* p = static_cast<float*>(take(v.size() * sizeof(float)));
        check(cudaMemcpy(p, v.data(), v.size() * sizeof(float), cudaMemcpyHostToDevice), "upload");
        return p;
    };
    s.layers.assign(static_cast<size_t>(n_layers), Layer{});
    for (int l : global_layers) {
        Layer& y = s.layers[static_cast<size_t>(l)];
        const std::string base = dir + "/" + std::to_string(l) + "-";
        y.kn = up(read_f32(base + "key_norm.f32", kDim));
        y.qn = up(read_f32(base + "query_norm.f32", kDim));
        std::vector<float> f = read_f32(base + "key.f32", static_cast<size_t>(kDim) * n_embd);
        const std::vector<float> q = read_f32(base + "query.f32", static_cast<size_t>(kDim) * kHeads * n_embd);
        f.insert(f.end(), q.begin(), q.end());
        std::vector<__half> h(f.size());
        for (size_t i = 0; i < f.size(); ++i) h[i] = __float2half(f[i]);
        y.w = static_cast<__half*>(take(h.size() * sizeof(__half)));
        check(cudaMemcpy(y.w, h.data(), h.size() * sizeof(__half), cudaMemcpyHostToDevice), "upload");
        const size_t blk_bytes = static_cast<size_t>(s.n_blk) * kDim * sizeof(__half);
        y.blk = static_cast<__half*>(take(blk_bytes));
        y.ring = static_cast<__half*>(take(static_cast<size_t>(kRing) * kDim * sizeof(__half)));
        y.tag = static_cast<int*>(take(kRing * sizeof(int)));
        check(cudaMemset(y.blk, 0, blk_bytes), "clear");
        check(cudaMemset(y.tag, 0xff, kRing * sizeof(int)), "clear");
    }
    s.qidx = static_cast<float*>(take(static_cast<size_t>(kMaxRows) * kHeads * kDim * sizeof(float)));
    s.score = static_cast<__half*>(take(static_cast<size_t>(kMaxRows) * s.n_blk * sizeof(__half)));
    s.smax = static_cast<uint32_t*>(take(kMaxRows * sizeof(uint32_t)));
    s.bin = static_cast<uint16_t*>(take(static_cast<size_t>(s.n_blk) * sizeof(uint16_t)));
    s.hist = static_cast<int*>(take(kBins * sizeof(int)));
    s.cnt = static_cast<int*>(take(static_cast<size_t>(s.chunks()) * sizeof(int)));
    s.off = static_cast<int*>(take(static_cast<size_t>(s.chunks()) * sizeof(int)));
    s.ids = static_cast<int*>(take(static_cast<size_t>(s.budget) * sizeof(int)));
    s.ctl = static_cast<Ctl*>(take(sizeof(Ctl)));
    s.pos2 = static_cast<int*>(take(sizeof(int)));
    s.ck = static_cast<uint8_t*>(take(static_cast<size_t>(s.cap_rows) * row_bytes));
    s.cv = static_cast<uint8_t*>(take(static_cast<size_t>(s.cap_rows) * row_bytes));
    check(cudaMemset(s.hist, 0, kBins * sizeof(int)), "clear");
    s.on = true;
    std::fprintf(stderr, "[glimmer] kvqsa on: %d layers, %d chosen + %d recent tokens per round, %.1f MiB\n",
                 static_cast<int>(global_layers.size()), s.budget * kBlk, s.pin, static_cast<double>(s.bytes) / (1024.0 * 1024.0));
}

inline bool has(const State& s, int l) { return s.on && s.layers[static_cast<size_t>(l)].w != nullptr; }

// Keep the index up to date: every token that enters the cache, prompt chunks included. with_queries (T <= kMaxRows) prepares select().
inline void update(const State& s, int l, const float* x_norm, const int* d_pos, int T, float eps, cudaStream_t st,
                   bool with_queries) {
    using namespace detail_q;
    const Layer& y = s.layers[static_cast<size_t>(l)];
    if (T > kRing) throw std::runtime_error("KVQSA: prompt chunk too large");
    k_project<<<dim3(with_queries ? 40u : 8u, static_cast<unsigned>((T + 15) / 16)), 256, 0, st>>>(x_norm, y.w, y.ring, y.tag, s.qidx,
                                                                                             d_pos, T, s.n_embd);
    k_pool<<<static_cast<unsigned>(T / kBlk + 2), 128, 0, st>>>(y.ring, y.tag, y.kn, y.blk, d_pos, T, s.n_blk, eps);
    check(cudaGetLastError(), "update");
}

// Fill the short cache for this layer and round. Afterwards s.ck / s.cv / s.pos2 stand in for the full cache and its position.
inline void select(const State& s, int l, const void* ck, const void* cv, const int* d_pos, int T, float eps,
                   cudaStream_t st) {
    using namespace detail_q;
    const Layer& y = s.layers[static_cast<size_t>(l)];
    const unsigned chunks = static_cast<unsigned>(s.chunks());
    k_query_norm<<<static_cast<unsigned>(T * kHeads), 128, 0, st>>>(s.qidx, y.qn, eps);
    k_begin<<<1, 64, 0, st>>>(d_pos, s.ctl, s.smax, s.pin);
    k_score<<<dim3(chunks, static_cast<unsigned>((T + 15) / 16)), 128, 0, st>>>(s.qidx, y.blk, s.ctl, s.score, s.smax, T, s.n_blk);
    k_bins<<<chunks, 256, 0, st>>>(s.score, s.smax, s.ctl, s.bin, s.hist, T, s.n_blk);
    k_threshold<<<1, 256, 0, st>>>(s.hist, s.ctl, s.budget);
    k_count<<<chunks, 256, 0, st>>>(s.bin, s.ctl, s.cnt);
    k_offsets<<<1, 256, 0, st>>>(s.cnt, s.off, s.ctl, d_pos, s.pos2, static_cast<int>(chunks), s.budget);
    k_list<<<chunks, 256, 0, st>>>(s.bin, s.ctl, s.off, s.ids, s.budget);
    k_gather<<<static_cast<unsigned>((s.cap_rows + 15) / 16), 256, 0, st>>>(
        static_cast<const uint8_t*>(ck), static_cast<const uint8_t*>(cv), s.ck, s.cv, s.ids, s.ctl, s.pos2, T, s.row_bytes);
    check(cudaGetLastError(), "select");
}

}}}  // namespace strata::glimmer::kvqsa
