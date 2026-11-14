"""Consistency checks that need no knowledge of the generator beyond the recipe in replay.py.
Run: python checks.py"""
import csv
import math
import random
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PIT = HERE / "Nature-Communications-2026-PMC13168334-10.1038--s41467-026-73008-0-pit-calibration-values.csv"


def col(path, name):
    return [float(r[name]) for r in csv.DictReader(open(path, newline=""))]


v = np.array(col(PIT, "PIT value"))
n = len(v)
u = np.random.RandomState(0).random_sample(n)
k = np.floor(v / 0.05 + 1e-9).astype(int)
gen = 0.05 * (k + u)

print("== Supplementary Fig. 9c, column 'PIT value' (n = %d) ==" % n)
# 1
ok = np.abs(np.round(gen, 5) - v) < 1e-9
print(f"1. RandomState(0) draw i, placed in 0.05-wide bin k_i, equals row i at 5 decimals: {ok.sum()} of {n} rows"
      f" (max |published - generated| = {np.abs(v - gen).max():.2e}; half the printed step is 5.0e-06)")
# 2
cnt = np.bincount(k, minlength=20)
print(f"2. Bin index k_i is non-decreasing down the column: {bool(np.all(np.diff(k) >= 0))}; "
      f"counts per 0.05 bin: {cnt.tolist()} (sum {cnt.sum()}). Each bin is used by consecutive rows.")
within = [np.all(np.diff(v[k == b]) >= 0) for b in range(20) if (k == b).sum() > 1]
print(f"   Within a bin the values are NOT sorted (bins with ascending order: {sum(within)} of {len(within)}); "
      f"the order within a bin is the order of the draws.")
# 3
per = 1e-5 / 0.05
print(f"3. Chance of one cell landing within +-5e-6 of its generated value given its bin: {per:.0e}; "
      f"for all {n} cells: 10^{n * math.log10(per):.0f}")
# 4 negative controls
best = []
for seed in range(0, 101):
    uu = np.random.RandomState(seed).random_sample(n + 3)
    for off in range(0, 4):
        g = 0.05 * (k + uu[off:off + n])
        best.append((int((np.abs(np.round(g, 5) - v) < 1e-9).sum()), seed, off))
best.sort(reverse=True)
print(f"4. Same recipe with seeds 0-100 and stream offsets 0-3: best = seed {best[0][1]}, offset {best[0][2]} "
      f"({best[0][0]} of {n}); next best {best[1][0]} of {n}")
# 5 screen blocks
for name, a, b in [("rows 16-27", 14, 26), ("rows 49-61", 47, 60), ("rows 76-88", 74, 87)]:
    print(f"5. screen block {name}: {int(ok[a:b].sum())} of {b - a} cells; all remaining rows also match: "
          f"{int(ok.sum() - ok[a:b].sum())} of {n - (b - a)}")
print("6. The paper (Methods, Train-test splitting) states the test set has 135 alloys; the column has "
      f"{n} values.")

# Supp 9a / 9b
rows = list(csv.DictReader(open(HERE / "supp_fig_9a_9b.csv", newline="")))
nom = np.array([float(r["Nominal confidence"]) for r in rows])
cov = np.array([float(r["Empirical coverage"]) for r in rows])
m = nom > 0
print("\n== Supplementary Fig. 9a / 9b ==")
print(f"7. MACE recomputed as mean |nominal - empirical coverage| over the 10 levels 0.05-0.95: "
      f"{np.abs(nom[m] - cov[m]).mean():.4f} (paper: MACE = 0.0559)")
print(f"8. Empirical coverage x 135 is an integer for every level: "
      f"{bool(np.all(np.abs(cov * n - np.round(cov * n)) < 5e-3))} -> counts {np.round(cov[m] * n).astype(int).tolist()}")
pit_cnt = []
for p in nom[m]:
    lo, hi = (1 - p) / 2, (1 + p) / 2
    pit_cnt.append(int(((v >= lo) & (v <= hi)).sum()))
print(f"9. Counts of PIT values inside the central interval [(1-p)/2, (1+p)/2]: {pit_cnt}")
same = [a == b for a, b in zip(pit_cnt, np.round(cov[m] * n).astype(int))]
print(f"   equal to the Fig. 9a counts at {sum(same)} of 10 levels (levels {nom[m][np.array(same)].tolist()}); "
      f"the other levels differ (a different coverage definition may be used).")
one = math.erf(1 / math.sqrt(2))
lo, hi = (1 - one) / 2, (1 + one) / 2
c1 = ((v >= lo) & (v <= hi)).sum()
print(f"10. Fraction of PIT values inside the central 68.3% interval: {c1}/{n} = {c1 / n:.2f} "
      f"(paper, Supplementary Table 3 discussion: 'within the reported +-1 sigma interval ... 0.62 over the full test set')")

# Supp 21
rows = list(csv.DictReader(open(HERE / "supp_fig_21_sampled.csv", newline="")))
H = np.array([float(r["Hardness (HV)"]) for r in rows])
D1 = np.array([float(r["D1"]) for r in rows])
r = random.Random(42)
s = np.array([r.random() for _ in range(1200)])
uu = s[200:400]
A = np.vstack([np.ones(len(H)), uu]).T
c = np.linalg.lstsq(A, H, rcond=None)[0]
d = H - A @ c
print(f"\n== Supplementary Fig. 21, 'Sampled datapoints' column 'Hardness (HV)' (n = {len(H)}) ==")
print(f"11. Hardness vs python random.Random(42) draws 200-399: correlation {np.corrcoef(H, uu)[0, 1]:.13f}; "
      f"least-squares map {c[0]:.6f} + {c[1]:.6f} * u")
print(f"12. Residual of that map: max {np.abs(d).max():.2e} HV, SD {d.std():.2e}; cells within the printed half step (5e-6) "
      f"of the map: {int((np.abs(d) < 5e-6).sum())} of {len(H)}. The map is not a round-number map and does not "
      f"reproduce the cells at their printed precision: NOT claimed as reproduced.")
print(f"13. All hardness values are integer multiples of 4e-5: {bool(np.all(np.abs(H / 4e-5 - np.round(H / 4e-5)) < 1e-6))}")
best = []
for seed in range(0, 101):
    rr = random.Random(seed)
    x = np.array([rr.random() for _ in range(600)])
    for off in (0, 200, 400):
        best.append((abs(np.corrcoef(H, x[off:off + len(H)])[0, 1]), seed, off))
best.sort(reverse=True)
print(f"14. Same correlation for seeds 0-100 at stream offsets 0, 200, 400: top = seed {best[0][1]} offset {best[0][2]} "
      f"({best[0][0]:.4f}); runner-up {best[1][0]:.3f}")
print(f"15. Column D1 (same sheet, same rows) vs the same draws: correlation {np.corrcoef(D1, uu)[0, 1]:.3f}; "
      f"D1 is mostly ascending ({int((np.diff(D1) > 0).sum())} of {len(D1) - 1} steps up)")
