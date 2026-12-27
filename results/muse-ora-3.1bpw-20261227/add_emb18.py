# add_emb18.py <glimmer_engine.cu>: the card reads an IQ3_XXS token_embd table itself (zero-copy, like Q4_K / Q6_K), so the on-card round loop works
import sys
p=sys.argv[1]; s=open(p,encoding='utf-8',newline='').read(); nl='\r\n' if '\r\n' in s else '\n'; s=s.replace('\r\n','\n')
def r(a,b):
    global s
    assert s.count(a)==1,(a,s.count(a)); s=s.replace(a,b)
r("    const size_t sb_bytes = (emb_qtype == 12) ? 144u : 210u;","    const size_t sb_bytes = (emb_qtype == 12) ? 144u : (emb_qtype == 18) ? 98u : 210u;")
r("""            v = fmaf(d * static_cast<float>(sc), static_cast<float>(q), -dmin * static_cast<float>(mn));
        } else {
            const uint16_t d_u16 = static_cast<uint16_t>(blk[208])""","""            v = fmaf(d * static_cast<float>(sc), static_cast<float>(q), -dmin * static_cast<float>(mn));
        } else if (emb_qtype == 18) {   // IQ3_XXS: fp16 d | 64 B grid indexes | 8 x u32 (4 x 7 sign bits + 4-bit scale)
            const float d = __half2float(__ushort_as_half(static_cast<uint16_t>(blk[0] | (blk[1] << 8))));
            const int ib = el >> 5, l = (el >> 3) & 3, j = el & 7;
            const uint8_t* a = blk + 66 + ib * 4;
            const uint32_t aux = a[0] | (static_cast<uint32_t>(a[1]) << 8) | (static_cast<uint32_t>(a[2]) << 16) | (static_cast<uint32_t>(a[3]) << 24);
            const uint32_t s7 = (aux >> (7 * l)) & 127u, sgn = s7 | ((__popc(s7) & 1u) << 7);
            const uint32_t g = strata::nemochonk::iq::c_iq3xxs_grid[blk[2 + ib * 8 + l * 2 + (j >> 2)]];
            const float m = d * (0.5f + static_cast<float>(aux >> 28)) * 0.5f * static_cast<float>((g >> (8 * (j & 3))) & 255u);
            v = ((sgn >> j) & 1u) ? -m : m;
        } else {
            const uint16_t d_u16 = static_cast<uint16_t>(blk[208])""")
r("    if (emb_qtype == 12 || emb_qtype == 14) {","    if (emb_qtype == 12 || emb_qtype == 14 || emb_qtype == 18) {")
r("qt == 8 || qt == 12 || qt == 14 || qt == 30) &&\n               (qt != 8 || (model","qt == 8 || qt == 12 || qt == 14 || qt == 18 || qt == 30) &&\n               (qt != 8 || (model")
r("((qt != 12 && qt != 14) || (model.cfg.n_embd","((qt != 12 && qt != 14 && qt != 18) || (model.cfg.n_embd")
open(p,'w',encoding='utf-8',newline='').write(s.replace('\n',nl))
s=open(p,encoding='utf-8',newline='').read().replace('\r\n','\n')
r("emb_qt == 12 || emb_qt == 14 || emb_qt == 30)","emb_qt == 12 || emb_qt == 14 || emb_qt == 18 || emb_qt == 30)")
r("((emb_qt != 12 && emb_qt != 14) ||","((emb_qt != 12 && emb_qt != 14 && emb_qt != 18) ||")
open(p,'w',encoding='utf-8',newline='').write(s.replace('\n',nl))
