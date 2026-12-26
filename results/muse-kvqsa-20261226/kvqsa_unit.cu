// Checks the kernels of glimmer_kvqsa.cuh against a plain CPU calculation with the real index files of one layer, and times them.
#include "glimmer_kvqsa.cuh"
#include <chrono>
#include <cmath>
#include <random>
#include <thread>
using namespace strata::glimmer;
static float __uint_as_float_h(uint32_t v){float f;memcpy(&f,&v,4);return f;}
static void ck(cudaError_t e){ if(e!=cudaSuccess){ printf("CUDA %s\n",cudaGetErrorString(e)); exit(1);} }
int main(int argc,char**argv){
    const std::string dir=argv[1]; const int H=6656,L=19,CTX=307200,RB=160; const float eps=1e-5f;
    int dev=-1,n; ck(cudaGetDeviceCount(&n)); for(int i=0;i<n;i++){cudaDeviceProp p; cudaGetDeviceProperties(&p,i); if(p.major>=8)dev=i;} ck(cudaSetDevice(dev));
    std::vector<void*> mem; auto alloc=[&](size_t b){void*p; ck(cudaMalloc(&p,b)); mem.push_back(p); return (uint8_t*)p;};
    kvqsa::State s; kvqsa::init(s,dir,{L},52,H,CTX,RB,alloc); auto&y=s.layers[L];
    const auto wk=kvqsa::detail_q::read_f32(dir+"/19-key.f32",128*H), wq=kvqsa::detail_q::read_f32(dir+"/19-query.f32",512*H);
    const auto kn=kvqsa::detail_q::read_f32(dir+"/19-key_norm.f32",128), qn=kvqsa::detail_q::read_f32(dir+"/19-query_norm.f32",128);
    std::mt19937 r(1); std::normal_distribution<float> g(0,1);
    int*pos=(int*)alloc(4); float*dx=(float*)alloc((size_t)2048*H*4);
    auto setpos=[&](int p){ck(cudaMemcpy(pos,&p,4,cudaMemcpyHostToDevice));};
    // 1. a conversation of 24,006 tokens read in chunks of odd sizes, then cut back and continued: keys must match the CPU
    const int N=24006; std::vector<float> X((size_t)N*H); for(auto&v:X)v=g(r);
    std::vector<std::pair<int,int>> parts={{0,2048},{2048,2047},{4095,3},{4098,2048},{6146,2048}}; for(int p=8194;p<N;){int t=std::min(2048,N-p);parts.push_back({p,t});p+=t;}
    parts.push_back({N-9,9}); parts.push_back({N-6,1}); parts.push_back({N-5,5});
    for(auto [p,t]:parts){ setpos(p); ck(cudaMemcpy(dx,&X[(size_t)p*H],(size_t)t*H*4,cudaMemcpyHostToDevice)); kvqsa::update(s,L,dx,pos,t,eps,0,false); }
    const int NB=(N+3)/4; std::vector<__half> hb((size_t)NB*128); ck(cudaMemcpy(hb.data(),y.blk,hb.size()*2,cudaMemcpyDeviceToHost));
    std::vector<float> B((size_t)NB*128); double worst=0;
    auto keys=[&](int lo,int hi,double&worst){ for(int b=lo;b<hi;b++){ float m[128]={}; int c=0; for(int j=0;j<4&&b*4+j<N;j++,c++) for(int d=0;d<128;d++){float a=0;const float*x=&X[(size_t)(b*4+j)*H],*w=&wk[(size_t)d*H];for(int i=0;i<H;i++)a+=x[i]*w[i];m[d]+=a;}
        float q=0; for(float&v:m){v/=c;q+=v*v;} q=1/std::sqrt(q/128+eps); for(int d=0;d<128;d++){B[(size_t)b*128+d]=m[d]*q*kn[d]; worst=std::max(worst,(double)std::fabs(B[(size_t)b*128+d]-__half2float(hb[(size_t)b*128+d])));} } };
    { std::vector<std::thread> th; std::vector<double> ws(12,0); for(int i=0;i<12;i++) th.emplace_back([&,i]{keys(NB*i/12,NB*(i+1)/12,ws[i]);}); for(auto&t:th)t.join(); for(double v:ws)worst=std::max(worst,v); }
    printf("keys: %d blocks, largest difference %.5f (values about 0.25) %s\n",NB,worst,worst<0.01?"OK":"WRONG");
    // 2. choice of blocks and copy, for rounds of 1, 7, 16 and 64
    std::vector<uint32_t> C((size_t)CTX*RB/4); for(size_t i=0;i<C.size();i++)C[i]=(uint32_t)(i*2654435761u);
    uint8_t*ca=alloc(C.size()*4); ck(cudaMemcpy(ca,C.data(),C.size()*4,cudaMemcpyHostToDevice));
    for(int T:{1,7,16,64}) for(int p:{100,13000,N-64}) if(!getenv("DBG")||(T==1&&p>13000)){
        setpos(p); ck(cudaMemcpy(dx,&X[(size_t)p*H],(size_t)T*H*4,cudaMemcpyHostToDevice)); kvqsa::update(s,L,dx,pos,T,eps,0,true); kvqsa::select(s,L,ca,ca,pos,T,eps,0); ck(cudaDeviceSynchronize());
        kvqsa::Ctl c; int p2; ck(cudaMemcpy(&c,s.ctl,sizeof c,cudaMemcpyDeviceToHost)); ck(cudaMemcpy(&p2,s.pos2,4,cudaMemcpyDeviceToHost));
        const int start=std::max(0,p-s.pin)/4*4, old=start/4; std::vector<int> ids(c.n_sel); if(c.n_sel)ck(cudaMemcpy(ids.data(),s.ids,c.n_sel*4,cudaMemcpyDeviceToHost));
        std::vector<float> best(old,1e30f); float range=0;
        if(getenv("DBG")&&old>1024){ std::vector<__half> S(old); std::vector<uint32_t> M(64); std::vector<float> Q(512); std::vector<uint16_t> BN(old); cudaMemcpy(S.data(),s.score,old*2,cudaMemcpyDeviceToHost); cudaMemcpy(M.data(),s.smax,256,cudaMemcpyDeviceToHost); cudaMemcpy(Q.data(),s.qidx,2048,cudaMemcpyDeviceToHost); cudaMemcpy(BN.data(),s.bin,old*2,cudaMemcpyDeviceToHost);
            printf("smax0 %g thr %d q %g %g %g\n",__uint_as_float_h(M[0]),c.thr,Q[0],Q[1],Q[2]); for(int b=0;b<8;b++)printf("score %g bin %d | ",__half2float(S[b]),BN[b]); puts(""); }
        for(int t=0;t<T;t++){ std::vector<float> sc(old,0.f); for(int h=0;h<4;h++){float q[128],e=0; for(int d=0;d<128;d++){float a=0;const float*x=&X[(size_t)(p+t)*H],*w=&wq[(size_t)(h*128+d)*H];for(int i=0;i<H;i++)a+=x[i]*w[i];q[d]=a;e+=a*a;} e=1/std::sqrt(e/128+eps); for(int d=0;d<128;d++)q[d]*=e*qn[d];
            for(int b=0;b<old;b++){float a=0;for(int d=0;d<128;d++)a+=q[d]*B[(size_t)b*128+d];sc[b]+=std::max(0.f,a);}} float m=0;for(float v:sc)m=std::max(m,v);if(getenv("DBG")&&old>1024&&t==0){printf("cpu max %g:",m);for(int b=0;b<8;b++)printf(" %g",sc[b]);puts("");}range=std::max(range,m);for(int b=0;b<old;b++)best[b]=std::min(best[b],m-sc[b]); }
        std::vector<int> o(old); for(int i=0;i<old;i++)o[i]=i; std::sort(o.begin(),o.end(),[&](int a,int b){return best[a]<best[b];});
        const int want=std::min(old,s.budget); std::vector<char> in(old,0); for(int i:ids){ if(i<0||i>=old||in[i]){printf("bad id %d\n",i);return 1;} in[i]=1; }
        // everything clearly better than the cut must be in
        const float cut=want&&want<old?best[o[want-1]]:1e30f, tol=range/4095*2+0.02f; int miss=0,extra=0; for(int b=0;b<old;b++){ if(best[b]<cut-tol&&!in[b])miss++; if(best[b]>cut+tol&&in[b])extra++; }
        const int rows=p2+T; std::vector<uint8_t> O((size_t)rows*RB); ck(cudaMemcpy(O.data(),s.cv,O.size(),cudaMemcpyDeviceToHost)); int badrow=0;
        for(int i=0;i<rows;i++){int src=i<c.n_sel*4?ids[i/4]*4+i%4:start+i-c.n_sel*4; if(memcmp(&O[(size_t)i*RB],(uint8_t*)C.data()+(size_t)src*RB,RB))badrow++;}
        const bool ok=c.tail_start==start&&c.n_old==old&&!miss&&!extra&&!badrow&&p2==c.n_sel*4+p-start&&(old<=s.budget?c.n_sel==old:c.n_sel>want*0.97);
        printf("round %2d at %6d: old blocks %5d, chosen %4d of %4d, missed %d, wrong %d, bad rows %d %s\n",T,p,old,c.n_sel,want,miss,extra,badrow,ok?"OK":"WRONG");
    }
    // 3. time at full length
    for(int p:{20000,140000,300000}){ setpos(p); for(int T:{1,16}){ auto run=[&]{kvqsa::update(s,L,dx,pos,T,eps,0,true); kvqsa::select(s,L,ca,ca,pos,T,eps,0);}; for(int i=0;i<50;i++)run(); ck(cudaDeviceSynchronize()); auto a=std::chrono::steady_clock::now(); for(int i=0;i<300;i++)run(); ck(cudaDeviceSynchronize()); double ms=std::chrono::duration<double,std::milli>(std::chrono::steady_clock::now()-a).count()/300; printf("time at %d, round %d: %.3f ms a layer, %.2f ms for 13 layers\n",p,T,ms,ms*13);} }
    setpos(300000); { using namespace kvqsa::detail_q; const int T=16; const unsigned C2=s.chunks(); auto tm=[&](const char*n,auto f){for(int i=0;i<30;i++)f();cudaDeviceSynchronize();auto a=std::chrono::steady_clock::now();for(int i=0;i<200;i++)f();cudaDeviceSynchronize();printf("  %-10s %.1f us\n",n,std::chrono::duration<double,std::micro>(std::chrono::steady_clock::now()-a).count()/200);};
      tm("project",[&]{k_project<<<dim3(40,(T+15)/16),256>>>(dx,y.w,y.ring,y.tag,s.qidx,pos,T,H);}); tm("pool",[&]{k_pool<<<T/4+2,128>>>(y.ring,y.tag,y.kn,y.blk,pos,T,s.n_blk,eps);}); tm("begin",[&]{k_begin<<<1,64>>>(pos,s.ctl,s.smax,s.pin);});
      tm("score",[&]{k_score<<<dim3(C2,1),128>>>(s.qidx,y.blk,s.ctl,s.score,s.smax,T,s.n_blk);}); tm("bins",[&]{k_bins<<<C2,256>>>(s.score,s.smax,s.ctl,s.bin,s.hist,T,s.n_blk);}); tm("threshold",[&]{k_threshold<<<1,256>>>(s.hist,s.ctl,s.budget);});
      tm("count",[&]{k_count<<<C2,256>>>(s.bin,s.ctl,s.cnt);}); tm("offsets",[&]{k_offsets<<<1,256>>>(s.cnt,s.off,s.ctl,pos,s.pos2,C2,s.budget);}); tm("list",[&]{k_list<<<C2,256>>>(s.bin,s.ctl,s.off,s.ids,s.budget);});
      tm("gather",[&]{k_gather<<<(s.cap_rows+15)/16,256>>>(ca,ca,s.ck,s.cv,s.ids,s.ctl,s.pos2,T,RB);}); }
    for(void*p:mem)cudaFree(p);
}
