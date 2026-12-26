import os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__))
for s in ('tasks_live.py', 'hard_live.py'): subprocess.run([sys.executable, '-u', os.path.join(H, s), *sys.argv[1:]])
