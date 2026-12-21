"""Split the Lab 6 solution notebook into one standalone script per case study."""
import ast
import json
import re
import sys
from pathlib import Path

nb_path = Path(sys.argv[1])
out = nb_path.parent
cells = json.loads(nb_path.read_text(encoding="utf-8"))["cells"]
common = "".join(cells[1]["source"])
names = {"A": "caseA_solar_pv_linear_regression", "B": "caseB_transformer_dga_decision_tree",
         "C": "caseC_load_profiles_kmeans", "D": "caseD_motor_failure_logistic_regression",
         "E": "caseE_power_quality_svm", "F": "caseF_load_forecasting_neural_network"}


def comment(text):
    text = re.sub(r"<[^>]+>", "", text).strip()
    return "\n".join("# " + line if line else "#" for line in text.splitlines())


cur, parts = None, {}
for c in cells[2:]:
    src = "".join(c["source"])
    if c["cell_type"] == "markdown":
        m = re.search(r"Case Study ([A-F]): ([^<]+)", src)
        if m:
            cur = m.group(1)
            doc = f'"""\n25PR602 Lab 6 - Case Study {cur}: {m.group(2).strip()}\n\nKeep the CSV files in the same folder as this script.\n"""'
            # case F uses LinearRegression as its baseline; in the notebook it was imported in case A
            parts[cur] = [doc, common + ("\nfrom sklearn.linear_model import LinearRegression" if cur == "F" else "")]
            rest = re.sub(r"<h2[^>]*>.*?</h2>", "", src).strip()
            if rest:
                parts[cur].append(comment(rest))
        elif cur and "Summary" not in src[:60]:
            parts[cur].append(comment(src))
        elif "Summary" in src[:60]:
            cur = None
        continue
    if cur is None:
        continue
    # a bare expression at the end of a notebook cell is displayed; in a script it must be printed
    src = src.rstrip()
    last = ast.parse(src).body[-1]
    is_display = (isinstance(last, ast.Expr) and not (
        isinstance(last.value, ast.Call) and ast.unparse(last.value.func).startswith(
            ("print", "plt.", "ConfusionMatrixDisplay", "RocCurveDisplay", "plot_tree", "ax"))))
    if is_display:
        lines = src.splitlines()
        head, expr = lines[:last.lineno - 1], "\n".join(lines[last.lineno - 1:])
        src = "\n".join(head + [f"print({expr})"])
    parts[cur].append(src)

for k, body in parts.items():
    path = out / f"{names[k]}.py"
    path.write_text("\n\n".join(body) + "\n", encoding="utf-8")
    print("wrote", path.name)
