"""Regenerate the 'PIT value' column of Supplementary Fig. 9c (135 values) with NumPy only.

Recipe: u = np.random.seed(0); np.random.random_sample(135)  (legacy Mersenne Twister, seed 0)
        value_i = 0.05 * (k_i + u_i)           -> a uniform draw inside the 0.05-wide bin k_i
The bin index k_i is the only input not produced by the generator: the 20 bin counts below
are the histogram of the published column (the bins are filled in order, lowest first).
Writes compare.csv and exits non-zero unless every cell equals the published value at its
printed precision (5 decimals).
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CSV = HERE / "Nature-Communications-2026-PMC13168334-10.1038--s41467-026-73008-0-pit-calibration-values.csv"

BIN_WIDTH = 0.05
BIN_COUNTS = [5, 2, 4, 3, 12, 4, 11, 6, 13, 5, 9, 13, 5, 8, 4, 1, 6, 5, 11, 8]  # 20 bins, 135 rows
assert sum(BIN_COUNTS) == 135

rows = list(csv.DictReader(open(CSV, newline="")))
published = [float(r["PIT value"]) for r in rows]
assert len(published) == 135

k = np.repeat(np.arange(len(BIN_COUNTS)), BIN_COUNTS)
rs = np.random.RandomState(0)
u = rs.random_sample(135)
generated = BIN_WIDTH * (k + u)

bad = 0
with open(HERE / "compare.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["sheet_row", "bin", "u", "published", "generated", "diff"])
    for i, (r, p, g) in enumerate(zip(rows, published, generated)):
        ok = abs(round(g, 5) - p) < 1e-9
        bad += not ok
        d = p - g
        w.writerow([r["sheet_row"], int(k[i]), repr(float(u[i])), repr(p), repr(float(g)),
                    "0" if d == 0 else f"{d:.2e}"])
n = len(published)
print(f"Supplementary Fig. 9c 'PIT value': {n - bad} of {n} cells reproduced at the printed precision "
      f"(max |published - generated| = {max(abs(p - g) for p, g in zip(published, generated)):.2e})")
print(f"{n - bad} of {n} claimed values reproduced.")
sys.exit(1 if bad else 0)
