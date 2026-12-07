import os, sys, time, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import sys as _s, os as _o
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import site_style; site_style.apply()
sys.path.insert(0, os.path.dirname(__file__))
from anim_code import ALL
out = os.path.join(os.path.dirname(__file__), "..", "site", "assets", "anim")
os.makedirs(out, exist_ok=True)
os.chdir(out)
only = sys.argv[1:]
for name, src in ALL.items():
    if only and name not in only: continue
    t0 = time.time()
    exec(compile(src, name, "exec"), {"__name__": "__main__"})
    plt.close("all")
    print(f"{name}: {os.path.getsize(name)/1024:.0f} KB in {time.time()-t0:.1f}s")
