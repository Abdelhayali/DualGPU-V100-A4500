"""spy_server.py OUT <server args>: the normal server, with every line to and from the engine also written to OUT (to get the exact word numbers)."""
import os,runpy,subprocess,sys,threading
out=open(sys.argv.pop(1),'w',encoding='utf-8'); lk=threading.Lock(); sys.path.insert(0,os.getcwd())
def note(k,s):
    with lk: out.write(k+(s if isinstance(s,str) else s.decode('utf-8','replace')).rstrip('\n')+'\n'); out.flush()
class W:
    def __init__(s,f): s.f=f
    def write(s,x): note('> ',x); return s.f.write(x)
    def __getattr__(s,n): return getattr(s.f,n)
class R(W):
    def readline(s,*a): x=s.f.readline(*a); note('< ',x); return x
    def __iter__(s): return s
    def __next__(s):
        x=s.f.readline()
        if not x: raise StopIteration
        note('< ',x); return x
P=subprocess.Popen; init=P.__init__
def ni(self,args,*a,**k):
    init(self,args,*a,**k)
    if 'strata-glimmer' in str(args)[:200]:
        if self.stdin: self.stdin=W(self.stdin)
        if self.stdout: self.stdout=R(self.stdout)
P.__init__=ni
sys.argv[0]='serve.server'; runpy.run_module('serve.server',run_name='__main__',alter_sys=True)
