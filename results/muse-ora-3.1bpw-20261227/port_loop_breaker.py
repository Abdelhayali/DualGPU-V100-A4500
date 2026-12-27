"""Brings the loop breaker of our 0.2.38 build to the 0.2.41 engine and raises the longest watched cycle from 512 to 2048 tokens in both."""
import re
A='D:/DualGPU/kernel/src-strata-0238/engine/src/glimmer/glimmer_engine.cu'; B='D:/DualGPU/kernel/src-strata-0241/engine/src/glimmer/glimmer_engine.cu'
def rd(p): s=open(p,encoding='utf-8',newline='').read(); return s.replace('\r\n','\n'),'\r\n' if '\r\n' in s else '\n'
a,na=rd(A); b,nb=rd(B)
a=a.replace('p <= 512 that has','p <= 2048 that has').replace('kLoopMaxPeriod = 512','kLoopMaxPeriod = 2048'); assert 'kLoopMaxPeriod = 2048' in a
i=a.index('    // Loop breaker (GLIMMER_LOOP_BREAK=0'); j=a.index("    // Appends a written token to the answer's history",i); block=a[i:j]
k=re.search(r'(?:^//[^\n]*\n)*(?:__global__|template)[^\n;{]*\bk_top2\b',a,re.M) or re.search(r'^[^\n]*\bk_top2\(',a,re.M); s=k.start(); e=a.index('\n}\n',s)+3; kern=a[s:e]
print(kern[:700]); assert 'k_top2' not in b
if 'kMaxSoloVerify' not in b: raise SystemExit('kMaxSoloVerify missing')
def r(old,new,n=1):
    global b; assert b.count(old)>=1,old; 
    if n==1: assert b.count(old)==1,(b.count(old),old)
    b=b.replace(old,new,1)
m=re.search(r'^struct GlimmerEngine::Impl',b,re.M); assert m
anon=a.rfind('\nnamespace',0,s); print('kernel sits after:',a[anon:anon+60].strip())
b=b[:m.start()]+kern+'\n'+b[m.start():]
r('    std::vector<int32_t> read_argmax_ids(int count) {',block+'    std::vector<int32_t> read_argmax_ids(int count) {')
g=b.index('std::vector<int32_t> GlimmerEngine::generate('); head,gen=b[:g],b[g:]
def q(old,new):
    global gen; assert old in gen,old; gen=gen.replace(old,new,1)
q('    auto emit_one_width1 = [&](bool capture_taps) -> bool {','    impl_->loop_reset();\n    impl_->loop_push(tok);\n    auto emit_one_width1 = [&](bool capture_taps) -> bool {')
z=gen.index('auto emit_one_width1'); y=gen.index('++stats.rounds;',z); gen=gen[:y]+'impl_->loop_push(tok);\n        '+gen[y:]
q('can_cond_loop && rem_gen >= 16 &&','can_cond_loop && rem_gen >= 16 && !impl_->loop_active() &&')
q('[&]() -> bool { return user_cancelled; }','[&]() -> bool { return user_cancelled || impl_->loop_active(); }')
q("""                            generated.push_back(t);
                            if (suffix_active) burst_toks.push_back(t);
""","""                            generated.push_back(t);
                            impl_->loop_push(t);
                            if (suffix_active) burst_toks.push_back(t);
""")
v=gen.index('verified = impl_->read_argmax_ids(W);'); t=gen[v:]
for old,new in (("            if (from_suffix) stats.suffix_accepted += accepted;\n","            if (greedy_fast) impl_->loop_try_break(verified, accepted, true);\n            if (from_suffix) stats.suffix_accepted += accepted;\n"),
                ("                    if (pen_on) pen_hist.push_back(t);\n","                    if (pen_on) pen_hist.push_back(t);\n                    impl_->loop_push(t);\n")):
    assert old in t,old; t=t.replace(old,new,1)
gen=gen[:v]+t
open(B,'w',encoding='utf-8',newline='').write((head+gen).replace('\n',nb)); open(A,'w',encoding='utf-8',newline='').write(a.replace('\n',na))
