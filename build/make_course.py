import os, sys, time, importlib, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import sys as _s, os as _o
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import site_style; site_style.apply()
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
out = os.path.join(here, "..", "site", "assets", "course"); os.makedirs(out, exist_ok=True); os.chdir(out)
mods = [m for m in sys.argv[1:] if not m.endswith(".gif")] or ["course_mech", "course_num"]
only = [m for m in sys.argv[1:] if m.endswith(".gif")]
for mod in mods:
    M = importlib.import_module(mod)
    for name, src in M.ALL.items():
        if only and name not in only: continue
        t0 = time.time()
        try:
            exec(compile(src, name, "exec"), {"__name__": "__main__"})
            print(f"{name}: {os.path.getsize(name)/1024:.0f} KB in {time.time()-t0:.1f}s", flush=True)
        except Exception as e:
            import traceback; traceback.print_exc(); print("FAILED", name)
        plt.close("all")
