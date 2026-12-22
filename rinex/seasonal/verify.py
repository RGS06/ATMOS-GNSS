"""Check published aggregate arithmetic without private datasets."""
import csv
import json
import math
from pathlib import Path

root = Path(__file__).parent
offsets = json.loads((root / "offsets.json").read_text())
with (root / "metrics.csv").open(newline="") as f:
    rows = list(csv.DictReader(f))


def check(x, y):
    if not math.isclose(x, y, abs_tol=1e-7):
        raise ValueError((x, y))


for method in ("smooth", "forward"):
    group = [r for r in rows if r["method"] == method]
    daily = [r for r in group if r["date"] != "All"]
    check(len(group), 84)
    check(len({(r["station"], r["date"]) for r in daily}), 60)
    check(sum(int(r["n"]) for r in daily), 16982)
    for r in daily:
        fit = "September" if r["window"] == "Post-monsoon" else "January"
        delta = offsets[fit][r["station"]][method]
        bias, sigma = float(r["bias"]), float(r["centered"])
        check(math.hypot(bias, sigma), float(r["corrected"]))
        check(math.hypot(bias + delta, sigma), float(r["raw"]))
    for r in group:
        if str(float(r["corrected"]) < 10) != r["below10"]:
            raise ValueError(r)
        if r["date"] != "All":
            continue
        subset = [v for v in daily if r["station"] in ("All", v["station"])
                  and (r["window"] in ("All", v["window"]) or
                       (r["window"] == "January fit" and v["window"] != "Post-monsoon"))]
        n = sum(int(v["n"]) for v in subset)
        check(n, int(r["n"]))
        for k in ("raw", "corrected"):
            check(math.sqrt(sum(int(v["n"]) * float(v[k])**2 for v in subset) / n), float(r[k]))
    print(method, sum(float(r["corrected"]) < 10 for r in daily), "of 60 below 10 mm")
