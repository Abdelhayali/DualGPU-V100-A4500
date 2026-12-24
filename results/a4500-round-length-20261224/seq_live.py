# seq_live.py <name> [options]: runs reuse_check.py and then tasks_live.py against the same running server, with the same options.
import subprocess,sys,os
d=os.path.dirname(os.path.abspath(__file__))
for s in ('reuse_check.py','tasks_live.py'):
    subprocess.run([sys.executable,os.path.join(d,s)]+sys.argv[1:])
