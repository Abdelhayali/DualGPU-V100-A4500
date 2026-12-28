# Chats with pictures keep what was already read (strata-glimmer 0.2.38 and 0.2.41 sources). Usage: patch-glimmer-image-reuse.py <glimmer source folder>
import re, sys
D = sys.argv[1].rstrip("/")
def rd(p): return open(p, encoding="utf-8", newline="").read()
def one(s, a, b, n=1):
    assert s.count(a) == n, (s.count(a), a[:90]); return s.replace(a, b)

# ---- header
p = D + "/glimmer_engine.hpp"; raw = rd(p); crlf = "\r\n" in raw; s = raw.replace("\r\n", "\n")
s = one(s, "    void invalidate_cache();\n", """    void invalidate_cache();

    // Prefix reuse for prompts with pictures. A prompt is compared as one id per KV position: a text position is its token id,
    // a picture position is a negative id made from the picture file's hash and the offset inside the picture.
    // image_stream_ids appends the ids of one picture; n_tokens = 0 looks the length up and returns false for a picture not read yet.
    bool image_stream_ids(const std::string& image_path, int n_tokens, std::vector<int32_t>& ids);
    // Positions of `ids` still valid in the KV cache (whole pictures only); complete = false: more positions follow, n_total_min in all.
    int stream_reuse(const std::vector<int32_t>& ids, bool complete, int n_total_min) const;
    // For the next generate(): the ids of the positions before its pos0, and how many positions of the whole prompt are cached.
    void set_stream_prefix(std::vector<int32_t> ids, int cached);
""")
open(p, "w", encoding="utf-8", newline="").write(s.replace("\n", "\r\n") if crlf else s)

# ---- engine
p = D + "/glimmer_engine.cu"; raw = rd(p); crlf = "\r\n" in raw; s = raw.replace("\r\n", "\n")
s = one(s, "    std::vector<int32_t> cached_prompt;\n", """    std::vector<int32_t> cached_prompt;
    std::vector<int32_t> stream_prefix;          // see set_stream_prefix
    int stream_cached = 0;
    std::unordered_map<uint64_t, int> image_lengths;   // picture file hash -> KV positions
    int32_t unhashed_images = 0;
""")
if "#include <unordered_map>" not in s:
    s = s.replace("#include <vector>\n", "#include <unordered_map>\n#include <vector>\n", 1); assert "#include <unordered_map>" in s
s = one(s, "bool GlimmerEngine::encode_and_ingest_image(", """bool GlimmerEngine::image_stream_ids(const std::string& image_path, int n_tokens, std::vector<int32_t>& ids) {
    uint64_t hash = 0;
    const bool have_hash = nc_file_hash(image_path, hash);
    if (n_tokens <= 0) {
        if (!have_hash) return false;
        const auto it = impl_->image_lengths.find(hash);
        if (it == impl_->image_lengths.end()) return false;
        n_tokens = it->second;
    } else if (have_hash) {
        impl_->image_lengths[hash] = n_tokens;
    } else {
        hash = 0x9E3779B97F4A7C15ull ^ static_cast<uint64_t>(++impl_->unhashed_images);   // never matches a later request
    }
    for (int i = 0; i < n_tokens; ++i) {
        uint64_t x = hash + (static_cast<uint64_t>(i) + 1u) * 0x9E3779B97F4A7C15ull;
        x = (x ^ (x >> 30)) * 0xBF58476D1CE4E5B9ull;
        x = (x ^ (x >> 27)) * 0x94D049BB133111EBull;
        x ^= x >> 31;
        ids.push_back(-2 - static_cast<int32_t>(x & 0x3FFFFFFFull));
    }
    return true;
}

int GlimmerEngine::stream_reuse(const std::vector<int32_t>& ids, bool complete, int n_total_min) const {
    if (impl_->kv_corrupted || impl_->paged_batch_active || impl_->cached_prompt.empty() || ids.empty()) return 0;
    const int n = static_cast<int>(ids.size());
    const int lim = std::min({complete ? n - 1 : n, static_cast<int>(impl_->cached_prompt.size()), impl_->kv_valid_end});
    int cached = 0;
    while (cached < lim && impl_->cached_prompt[static_cast<size_t>(cached)] == ids[static_cast<size_t>(cached)]) ++cached;
    if (cached < n && ids[static_cast<size_t>(cached)] < 0) {
        while (cached > 0 && ids[static_cast<size_t>(cached - 1)] < 0) --cached;   // a picture is reused whole or read again
    }
    // The same two window checks as generate()'s own prefix reuse.
    if (cached > 0 && impl_->target_swa_ring_cap > 0 && impl_->target_swa_oldest > 0 &&
        std::max<int64_t>(0, static_cast<int64_t>(cached) + 1 - impl_->target_sw_win) < impl_->target_swa_oldest) {
        return 0;
    }
    if (cached > 0 && impl_->model.df_cfg.enabled) {
        const int64_t earliest_df = (impl_->draft_sw_win > 0)
            ? std::max<int64_t>(0, static_cast<int64_t>(n_total_min) + impl_->model.df_cfg.block_size - impl_->draft_sw_win)
            : 0;
        if (earliest_df < std::max(impl_->draft_kv_oldest, impl_->draft_kv_valid_from)) return 0;
    }
    return cached;
}

void GlimmerEngine::set_stream_prefix(std::vector<int32_t> ids, int cached) {
    impl_->stream_prefix = std::move(ids);
    impl_->stream_cached = cached;
}

bool GlimmerEngine::encode_and_ingest_image(""")

g = s.index("std::vector<int32_t> GlimmerEngine::generate("); h, t = s[:g], s[g:]
t = one(t, "    const int start_pos = (pos0_override >= 0) ? pos0_override : 0;\n", """    const int start_pos = (pos0_override >= 0) ? pos0_override : 0;
    // A prompt with pictures: prompt_ids is the text after the last picture, stream_prefix the ids of the positions before it.
    std::vector<int32_t> stream_prefix;
    stream_prefix.swap(impl_->stream_prefix);
    const bool have_stream = pos0_override > 0 && stream_prefix.size() == static_cast<size_t>(pos0_override);
    const int stream_skip = have_stream ? std::max(0, std::min(impl_->stream_cached - pos0_override, n_prompt - 1)) : 0;
    impl_->stream_cached = 0;
""")
t = one(t, "std::max<int64_t>(0, static_cast<int64_t>(pos0_override) + 1 - impl_->target_sw_win) < impl_->target_swa_oldest",
           "std::max<int64_t>(0, static_cast<int64_t>(pos0_override) + stream_skip + 1 - impl_->target_sw_win) < impl_->target_swa_oldest")
t = one(t, "    int cached = 0;\n    if (!impl_->kv_corrupted", "    int cached = stream_skip;\n    if (!impl_->kv_corrupted")
t = one(t, "int pos = (pos0_override >= 0) ? pos0_override : cached;", "int pos = start_pos + cached;")
t = one(t, "for (int off = (pos0_override >= 0 ? 0 : cached); off < n_prompt;", "for (int off = cached; off < n_prompt;")
t = one(t, """        if (pos0_override < 0 && !impl_->paged_batch_active) {
            impl_->cached_prompt = prompt_ids;
""", """        if ((pos0_override < 0 || have_stream) && !impl_->paged_batch_active) {
            impl_->cached_prompt = std::move(stream_prefix);
            impl_->cached_prompt.insert(impl_->cached_prompt.end(), prompt_ids.begin(), prompt_ids.end());
            impl_->kv_valid_end = static_cast<int>(impl_->cached_prompt.size());
""")
t = one(t, """    if (pos0_override < 0 && !impl_->paged_batch_active) {
        impl_->cached_prompt = prompt_ids;
""", """    if ((pos0_override < 0 || have_stream) && !impl_->paged_batch_active) {
        impl_->cached_prompt = std::move(stream_prefix);
        impl_->cached_prompt.insert(impl_->cached_prompt.end(), prompt_ids.begin(), prompt_ids.end());
""")
# stream_prefix must be empty on a plain text prompt
t = one(t, "    impl_->stream_cached = 0;\n", "    impl_->stream_cached = 0;\n    if (!have_stream) stream_prefix.clear();\n")
s = h + t
open(p, "w", encoding="utf-8", newline="").write(s.replace("\n", "\r\n") if crlf else s)

# ---- main
p = D + "/glimmer_main.cpp"; raw = rd(p); crlf = "\r\n" in raw; s = raw.replace("\r\n", "\n")
v41 = "plan_patch_segments" in s
s = one(s, "        } img_inv_guard{engine};\n", """        } img_inv_guard{engine};
        std::vector<int32_t> stream;   // one id per KV position read so far (GlimmerEngine::image_stream_ids)
        int stream_cached = 0;         // positions of this prompt already in the KV cache
        int resume_ids = 0;            // the same, counted in prompt ids (a picture is one id)
        // The whole prompt as such ids, up to the first picture that was not read before; then how much of it is cached.
        auto find_stream_reuse = [&]() {
            if (!r.cache_prompt || r.pos0_override >= 0) return;
            constexpr int32_t kImg = 200090, kPatch = 200092, kStart = 200080, kEnd = 200081;
            std::vector<int32_t> v;
            v.reserve(r.ids.size() + 4096u * r.images.size());
            size_t k = 0;
            bool complete = true;
            int rest = 0;
            for (size_t i = 0; i < r.ids.size(); ++i) {
                if ((r.ids[i] == kPatch || r.ids[i] == kImg) && k < r.images.size()) {
                    if (v.empty() || v.back() != kStart) v.push_back(kStart);
                    if (!engine.image_stream_ids(r.images[k++], 0, v)) {
                        complete = false;
                        rest = static_cast<int>(r.ids.size() - i);
                        break;
                    }
                    if (i + 1 >= r.ids.size() || r.ids[i + 1] != kEnd) v.push_back(kEnd);
                } else {
                    v.push_back(r.ids[i]);
                }
            }
            if (k == 0) return;   // no placeholder in the prompt: read it all
            stream_cached = engine.stream_reuse(v, complete, static_cast<int>(v.size()) + rest);
            for (int i = 0; i < stream_cached; ++i) {
                if (v[static_cast<size_t>(i)] >= 0 || v[static_cast<size_t>(i - 1)] >= 0) ++resume_ids;
            }
            resume_ids = std::min(resume_ids, static_cast<int>(r.ids.size()) - 1);
            if (resume_ids > 0) {
                std::printf("RESUME %d\\n", resume_ids);
                std::fflush(stdout);
                std::fprintf(stderr, "[glimmer] pictures: %d of the prompt's positions are kept from the last request\\n", stream_cached);
            }
        };
""")
if v41:
    s = one(s, "                const size_t n_segs = plan.segments.size();\n", "                find_stream_reuse();\n                img_inv_guard.arm();\n                const size_t n_segs = plan.segments.size();\n")
    a = s.index("                        engine.prefill_tokens(seg.tokens.data(), seg_n, cur_pos,"); b = s.index("                        if (cancelled)", a)
    s = s[:a] + """                        const int skip = std::max(0, std::min(stream_cached - cur_pos, seg_n));
                        if (skip < seg_n) {
                            engine.prefill_tokens(seg.tokens.data() + skip, seg_n - skip, cur_pos + skip,
                                [&](int cdone, int /*ctotal*/) -> bool {
                                    if (control()) return false;
                                    const int cur_done = prior_pp_done + skip + cdone;
                                    const int cur_total = prior_pp_done + seg_n + rem_after;
                                    emit_pp_line(cur_done, cur_total, stream_cached);
                                    return !control();
                                });
                        }
                        stream.insert(stream.end(), seg.tokens.begin(), seg.tokens.end());
""" + s[b:]
    s = one(s, "                        if (!engine.encode_and_ingest_image(\n                                r.images[seg.image_index], cur_pos, n_img, verr,",
               "                        const size_t before = stream.size();\n                        if (cur_pos < stream_cached && engine.image_stream_ids(r.images[seg.image_index], 0, stream)) {\n                            n_img = static_cast<int>(stream.size() - before);   // still in the KV cache\n                        } else if (!engine.encode_and_ingest_image(\n                                r.images[seg.image_index], cur_pos, n_img, verr,")
    s = one(s, "                                    emit_pp_line(cur_done, cur_total, 0);\n", "                                    emit_pp_line(cur_done, cur_total, stream_cached);\n")
    s = one(s, "                        if (cancelled) { img_cancelled = true; break; }\n                        cur_pos += n_img;\n", "                        if (cancelled) { img_cancelled = true; break; }\n                        if (stream.size() == before) engine.image_stream_ids(r.images[seg.image_index], n_img, stream);\n                        cur_pos += n_img;\n")
    s = one(s, "emit_pp_line(prior_pp_done + done, prior_pp_done + total, stats.cached_tokens);", "emit_pp_line(prior_pp_done + done, prior_pp_done + total, r.images.empty() ? stats.cached_tokens : stream_cached);")
    s = one(s, "stats.drafts_accepted, stats.drafts_offered, stats.cached_tokens);\n        } catch", "stats.drafts_accepted, stats.drafts_offered, r.images.empty() ? stats.cached_tokens : resume_ids);\n        } catch")
else:
    s = one(s, "                size_t img_idx = 0;\n                std::vector<int32_t> seg;\n", "                find_stream_reuse();\n                img_inv_guard.arm();\n                size_t img_idx = 0;\n                std::vector<int32_t> seg;\n")
    a = s.index("                        engine.prefill_tokens(seg.data(), seg_n, cur_pos, [&]"); b = s.index("                        if (cancelled)", a)
    s = s[:a] + """                        const int skip = std::max(0, std::min(stream_cached - cur_pos, seg_n));
                        if (skip < seg_n) {
                            engine.prefill_tokens(seg.data() + skip, seg_n - skip, cur_pos + skip, [&](int cdone, int /*ctotal*/) -> bool {
                                if (control()) return false;
                                const int cur_done = prior_pp_done + skip + cdone;
                                const int cur_total = prior_pp_done + seg_n + rem_after_seg;
                                emit_pp(cur_done, cur_total, stream_cached);
                                return !control();
                            });
                        }
                        stream.insert(stream.end(), seg.begin(), seg.end());
""" + s[b:]
    s = one(s, "                        if (!engine.encode_and_ingest_image(\n                                r.images[img_idx++], cur_pos, n_img, verr,",
               "                        const std::string& img_path = r.images[img_idx++];\n                        const size_t before = stream.size();\n                        if (cur_pos < stream_cached && engine.image_stream_ids(img_path, 0, stream)) {\n                            n_img = static_cast<int>(stream.size() - before);   // still in the KV cache\n                        } else if (!engine.encode_and_ingest_image(\n                                img_path, cur_pos, n_img, verr,")
    s = one(s, "                                    emit_pp(cur_done, cur_total, 0);\n", "                                    emit_pp(cur_done, cur_total, stream_cached);\n")
    s = one(s, "                        if (cancelled) { img_cancelled = true; break; }\n                        cur_pos += n_img;\n", "                        if (cancelled) { img_cancelled = true; break; }\n                        if (stream.size() == before) engine.image_stream_ids(img_path, n_img, stream);\n                        cur_pos += n_img;\n")
    s = one(s, "emit_pp(prior_pp_done + done, prior_pp_done + total, stats.cached_tokens);", "emit_pp(prior_pp_done + done, prior_pp_done + total, r.images.empty() ? stats.cached_tokens : stream_cached);")
    s = one(s, "stats.drafts_accepted, stats.drafts_offered, stats.cached_tokens);\n        } catch", "stats.drafts_accepted, stats.drafts_offered, r.images.empty() ? stats.cached_tokens : resume_ids);\n        } catch")
s = one(s, "                prep_ms = req_elapsed_ms();\n            }\n            bool emitted_resume = false;\n", """                prep_ms = req_elapsed_ms();
                if (r.cache_prompt && r.pos0_override < 0) engine.set_stream_prefix(std::move(stream), stream_cached);
            }
            bool emitted_resume = !r.images.empty();   // a prompt with pictures printed its own RESUME line
""")
# generate() has its own guard; when it returns, its cache state is right, also after a stop while writing
s = one(s, "            if (!cancelled) img_inv_guard.disarm();\n", "            img_inv_guard.disarm();\n")
open(p, "w", encoding="utf-8", newline="").write(s.replace("\n", "\r\n") if crlf else s)
print("patched", D, "0241" if v41 else "0238")
