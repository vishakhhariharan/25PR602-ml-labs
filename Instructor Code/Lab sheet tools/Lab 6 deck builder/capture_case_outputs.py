"""Run each Lab 6 case script, saving every figure (150 dpi) and the printed output, for the slide deck."""
import contextlib
import io
import os
import runpy
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

lab6 = Path(sys.argv[1]).resolve()
out = Path(sys.argv[2]).resolve()
out.mkdir(exist_ok=True)
os.chdir(lab6)

for script in sorted(lab6.glob("case*.py")):
    case = script.name[4]                      # A ... F
    count = [0]

    def show(*_a, **_k):
        count[0] += 1
        for num in plt.get_fignums():
            plt.figure(num).savefig(out / f"case{case}_fig{count[0]}.png", dpi=150, bbox_inches="tight")
        plt.close("all")

    plt.show = show
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        runpy.run_path(str(script), run_name="__main__")
    (out / f"case{case}_output.txt").write_text(buf.getvalue(), encoding="utf-8")
    print(case, "figures:", count[0])
