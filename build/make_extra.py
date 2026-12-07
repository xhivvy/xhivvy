"""Run the example scripts of a module, save their figures into site/assets/<folder>/ and their printed
output into build/outputs/<name>.txt (shown on the site under the code). Usage: python3 make_extra.py course_diss diss"""
import os, sys, io, time, importlib, contextlib, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import site_style; site_style.apply()
mod, folder = sys.argv[1], sys.argv[2]
only = sys.argv[3:]
out = os.path.join(here, "..", "site", "assets", folder); os.makedirs(out, exist_ok=True)
outs = os.path.join(here, "outputs"); os.makedirs(outs, exist_ok=True)
M = importlib.import_module(mod)
os.chdir(out)
for name, src in M.ALL.items():
    if only and name not in only: continue
    t0 = time.time(); buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            exec(compile(src, name, "exec"), {"__name__": "__main__"})
        text = buf.getvalue()
        open(os.path.join(outs, os.path.splitext(name)[0] + ".txt"), "w").write(text)
        if name.endswith(".txt") and os.path.exists(name): os.remove(name)
        size = os.path.getsize(name) // 1024 if os.path.exists(name) else 0
        print(f"{name}: {size} KB in {time.time()-t0:.1f}s", flush=True)
        if text.strip(): print("   ", text.strip().replace("\n", "\n    "))
    except Exception:
        import traceback; traceback.print_exc(); print("FAILED", name)
    plt.close("all")
