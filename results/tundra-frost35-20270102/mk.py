# mk.py <out.json> <context> <ngram: direct|ram> [extra engine args...]: run config for FROST3.5 on the A4500 (GPU 1), from configs/prepare.py's output
import json,sys
X='D:/DualGPU/kernel/dl-tundra-031/ex/'
c=json.load(open(X+'qwen4.json',encoding='utf8'));a=c['args'];out,ctx,io,*extra=sys.argv[1:]
def s(k,v):a[a.index(k)+1]=v
s('--max-context',ctx);s('--ple-io',io);s('--ple-gguf','E:/tundra-frost/Qwen4-35B-A3B-ngram-IQ4_NL.gguf')
c['args']=a+extra;c['model_name']='qwen4-35b-a3b-frost3.5';c['log']=out.replace('.json','.engine.log')
json.dump(c,open(out,'w',encoding='utf8'),indent=1)
