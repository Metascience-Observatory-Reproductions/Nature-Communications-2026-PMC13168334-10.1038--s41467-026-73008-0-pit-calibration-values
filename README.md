# Reproducing data in "Attention-enhanced variational learning for physically informed discovery of exceptionally hard multicomponent bulk metallic glasses" with a random number generator

**Summary**

- The 135 values of the column `PIT value` in sheet *Supplementary Figure 9c* of the paper's supplementary spreadsheet (`41467_2026_73008_MOESM4_ESM.xlsx`) are all equal to the output of NumPy's legacy Mersenne Twister, seed 0, at the printed 5 decimals: **135 of 135 cells**.
- Recipe: `value = 0.05 * (k + u)`, where `u` is draw number *i* of `np.random.RandomState(0).random_sample(135)` for row *i* and `k` is a bin number that rises from 0 to 19 down the column (the 20 bin counts are the only input taken from the published column).
- The paper presents the column as "the probability integral transform (PIT) distribution" of its model's uncertainty on the test set. It does not say that the values were simulated or drawn from a random generator.
- Supporting observations: the draws are used in stream order with no gaps (row *i* ↔ draw *i*); no other seed (0–100) or stream offset (0–3) reproduces more than 1 cell.
- A second sheet (*Supplementary Figure 21*, `Hardness (HV)`) is almost exactly a linear function of a Python `random` seed-42 stream, but it does **not** reproduce at its printed precision and is not claimed (see "Not explained").

## Paper

Anurag Bajpai, Jaemin Wang, Barak Ratzker, Bilgehan Murat Şeșen, Florian Kark, Dierk Raabe. "Attention-enhanced variational learning for physically informed discovery of exceptionally hard multicomponent bulk metallic glasses". *Nature Communications* 17, 4266 (2026). DOI: [10.1038/s41467-026-73008-0](https://doi.org/10.1038/s41467-026-73008-0). Europe PMC: [PMC13168334](https://europepmc.org/article/PMC/PMC13168334).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Table or Dataset

The values are in the supplementary spreadsheet `41467_2026_73008_MOESM4_ESM.xlsx`, sheet *Supplementary Figure 9c*: one column, `PIT value`, 135 numbers between 0.021 and 0.983, printed with up to 5 decimals. The paper says (Results, "VIBANN model performance"): "Supplementary Fig. 9c provides the probability integral transform (PIT) distribution, which is broadly distributed over the unit interval without strong pile-up at 0 or 1, consistent with uncertainty estimates that are neither systematically under-dispersed nor dominated by extreme overconfidence." The same paragraph says: "The calibration analysis in Supplementary Fig. 9 evaluates whether the Monte Carlo dropout uncertainty is statistically consistent with the observed prediction errors." The test set has 135 alloys (Methods, "Train-test splitting and sample weighting": "corresponding to 538 and 135 alloys, respectively").

Data and code are said to be deposited: "have been deposited in Zenodo at 10.5281/zenodo.19548005. Source data are provided with this paper." (Data availability). The Results text says "Source data are provided as a Source Data file." This repository did not download the Zenodo deposit, so it cannot say whether that deposit contains the PIT values or the code that made them.

The paper's only statements about random generators concern the inference procedure: "Independent random seeds were used across stochastic forward passes to avoid correlation between uncertainty samples." (Methods, "Monte Carlo dropout uncertainty estimation"), and for the latent-space points, "Sampling of the new points was carried out using Markov-chain Monte Carlo (MCMC)" (Results, "Inverse design via latent space optimization"). Neither concerns the PIT column. The Methods name Python 3.13 and NumPy 2.2.2.

## Finding

```python
import numpy as np
BIN_COUNTS = [5, 2, 4, 3, 12, 4, 11, 6, 13, 5, 9, 13, 5, 8, 4, 1, 6, 5, 11, 8]   # 20 bins of width 0.05, 135 rows
k = np.repeat(np.arange(20), BIN_COUNTS)           # bin number of row i (non-decreasing)
u = np.random.RandomState(0).random_sample(135)    # i.e. np.random.seed(0); np.random.rand(135)
pit = 0.05 * (k + u)                               # printed to 5 decimals
```

- Every one of the 135 rows equals `0.05 * (k + u[i])` rounded to 5 decimals. The largest difference between published and generated value is 4.9e-06, within half the printed step (5e-06).
- The values lie in 20 bins of width 0.05, bins filled in ascending order (the bin number never decreases down the column). Inside a bin the order follows the draws, so the column is not sorted within bins. The bin counts (5, 2, 4, 3, 12, ...) are taken from the published column; the generator does not produce them. Only the position inside each bin comes from the generator.
- Stream positions: row *i* (0-based) uses draw *i*, for all 135 draws, so a single program drew them in order from one seeding. The screen's finding listed only three 12–13-value blocks (sheet rows 16–27, 49–61, 76–88, 38 cells); the other 97 rows were not reported but reproduce in the same way (`checks.py`, item 5).
- The paper does not say these values were simulated or drawn from a generator; it describes them as the PIT distribution of the model's predictions on the test set.
- Seeds 0–100 at stream offsets 0–3 were tried with the same recipe: only seed 0 at offset 0 reproduces (135 cells; the runner-up reproduces 1 cell).

Run `python replay.py`. It writes `compare.csv` and prints, ending with:

```
135 of 135 claimed values reproduced.
```

Stream bookkeeping is under **Technical notes**.

## Published vs generated values

Built from `compare.csv` (first and last rows, and the first and last row of each of the three blocks the screen found: rows 16–27, 49–61, 76–88; all 135 rows are in `compare.csv`).

<table>
<tr><th>sheet row</th><th>bin k (0.05 wide)</th><th>draw u = RandomState(0) #row-2</th><th>PIT value (published)</th><th>0.05·(k+u) (generated, 5 decimals)</th></tr>
<tr><td>2</td><td>0</td><td>0.54881</td><td>0.02744</td><td>0.02744</td></tr>
<tr><td>3</td><td>0</td><td>0.71519</td><td>0.03576</td><td>0.03576</td></tr>
<tr><td>4</td><td>0</td><td>0.60276</td><td>0.03014</td><td>0.03014</td></tr>
<tr><td>5</td><td>0</td><td>0.54488</td><td>0.02724</td><td>0.02724</td></tr>
<tr><td>16</td><td>4</td><td>0.07104</td><td>0.20355</td><td>0.20355</td></tr>
<tr><td>27</td><td>4</td><td>0.63992</td><td>0.232</td><td>0.23200</td></tr>
<tr><td>49</td><td>8</td><td>0.12893</td><td>0.40645</td><td>0.40645</td></tr>
<tr><td>61</td><td>8</td><td>0.24443</td><td>0.41222</td><td>0.41222</td></tr>
<tr><td>76</td><td>11</td><td>0.73926</td><td>0.58696</td><td>0.58696</td></tr>
<tr><td>88</td><td>11</td><td>0.52325</td><td>0.57616</td><td>0.57616</td></tr>
<tr><td>133</td><td>19</td><td>0.42877</td><td>0.97144</td><td>0.97144</td></tr>
<tr><td>134</td><td>19</td><td>0.13547</td><td>0.95677</td><td>0.95677</td></tr>
<tr><td>135</td><td>19</td><td>0.29828</td><td>0.96491</td><td>0.96491</td></tr>
<tr><td>136</td><td>19</td><td>0.56996</td><td>0.9785</td><td>0.97850</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. All 135 rows equal `0.05·(k+u)` at 5 decimals; maximum |published − generated| = 4.94e-06.
2. The bin number never decreases down the column; counts per bin are 5, 2, 4, 3, 12, 4, 11, 6, 13, 5, 9, 13, 5, 8, 4, 1, 6, 5, 11, 8. Within bins the values are not sorted (only 1 of 19 multi-row bins is ascending).
3. Given its bin, the chance that one value lands within ±5e-6 of its generated value by accident is 2e-4; for 135 values, about 10^-499.
4. Seeds 0–100 with stream offsets 0–3: only seed 0, offset 0 matches (135 of 135; the next best matches 1).
5. The column has 135 values, the size of the test set stated in the Methods.
6. Supplementary Fig. 9a/9b: the paper's MACE = 0.0559 is recomputed from the Fig. 9a sheet as 0.0559 (mean |nominal − empirical coverage| over the ten levels). The coverages are exact multiples of 1/135 (counts 7, 32, 45, 60, 73, 86, 96, 107, 115, 127).
7. Counting PIT values inside the central interval [(1−p)/2, (1+p)/2] gives counts 5, 26, 45, 63, 73, 86, 96, 105, 112, 131. These equal the Fig. 9a counts at 4 of the 10 levels (p = 0.25, 0.45, 0.55, 0.65) and differ at the other six. Fig. 9a may use a different coverage definition or a different calculation; this is not resolved.
8. 99 of 135 PIT values (0.73) lie inside the central 68.3% interval; the paper writes "The fraction of predictions lying within the reported ±1σ interval decreases from 0.62 over the full test set" (Results, calibration discussion). The two quantities are not necessarily the same measure.

## Not explained

- **Supplementary Fig. 21, sheet column `Hardness (HV)` under "Sampled datapoints" (200 values, rows 3–202).** The screen matched it to Python's `random.Random(42)` stream, draws 200–399, with a map `1584.3835 + 479.4351·u`. The correlation with those draws is 0.9999999999983, and the seed and offset are unique among seeds 0–100 at offsets 0, 200 and 400 (runner-up correlation 0.21). But the map is not a round-number map, the residual is up to 4.8e-4 HV (SD 2.6e-4), and only 2 of 200 cells are within the printed half step (5e-6). All values are integer multiples of 4e-5 (`checks.py`, items 11–14). The kit's table under "Generator details" lists this block as 16 of 199 (with the screen's own, slightly different map); neither map reproduces the column. This is a near-match that has not been reproduced; it is not claimed. Column `D1` of the same block does not correlate with the same draws (r = −0.04, `checks.py`, item 15). The paper says these points come from MCMC in the latent space with a hardness utility from Monte Carlo dropout; how a near-linear map of a uniform stream could arise is unknown.
- The other columns of the PIT sheet: none (there is only one column).
- Why the Fig. 9a coverage differs from the PIT-based count at 6 of 10 levels (observation 7).
- Other sheets: `scan_sheets.py` tests every all-numeric column of the spreadsheet (seeds 0–100, NumPy legacy uniform stream aligned to the first data row, bin widths 1 down to 0.001); its saved output `screen/scan_sheets_output.txt` lists only the PIT column. This scan covers one specific structure and not every possible generator.

## Open checks

- Compare the PIT column with the Zenodo deposit (10.5281/zenodo.19548005) and its code, which this repository did not download.
- Ask what script created the PIT list for Supplementary Fig. 9c (the authors have not been contacted).
- Identify the source of the ±5e-4 residual in the Supplementary Fig. 21 hardness column.

## Technical notes

- `np.random.RandomState(0).random_sample(135)` is the legacy Mersenne Twister, 53-bit doubles, one double per row, no words consumed beforehand. It is *not* MATLAB's default stream (seed 5489), so no MATLAB or Octave replay is provided; the paper names Python/NumPy.
- The bin number is derived from the published value (`floor(value/0.05)`) only to produce the 20 bin counts hard-coded in `replay.py`; the generated value is then `0.05·(k+u)` from the generator.
- Rounding: the published cells are rounded to 5 decimals with trailing zeros dropped (for example 0.4051).

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper presents as data or results exactly from a standard random-number generator with a well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the authors probably used that language), so you do not need to trust any detection tool: run them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every cell it reports as reproduced equals the published value, and any published cell that does not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's output. It does not show how they got there. There can be innocent explanations, such as a placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed anonymisation. The sections above state what the paper says about the values and what is still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | 41467_2026_73008_MOESM4_ESM.xlsx [Supplementary Figure 21], column 'Hardness (HV)' | `random.seed(42)`, then 400 × `1584.3835183439198 + 479.4350093791692 * random.random()` | — | 200–399 | 16 of 199 |
| F2B1 | 41467_2026_73008_MOESM4_ESM.xlsx [Supplementary Figure 9c], column 'PIT value' | `np.random.seed(0)`, then `0.4 + 0.05 * np.random.random_sample(60)` | — | 47–59 | 13 of 13 |
| F2B2 | 41467_2026_73008_MOESM4_ESM.xlsx [Supplementary Figure 9c], column 'PIT value' | `np.random.seed(0)`, then `0.55 + 0.05 * np.random.random_sample(87)` | — | 74–86 | 13 of 13 |
| F2B3 | 41467_2026_73008_MOESM4_ESM.xlsx [Supplementary Figure 9c], column 'PIT value' | `np.random.seed(0)`, then `0.2 + 0.05 * np.random.random_sample(26)` | — | 14–25 | 12 of 12 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `Nature-Communications-2026-PMC13168334-10.1038--s41467-026-73008-0-pit-calibration-values.csv` | the published `PIT value` column (sheet *Supplementary Figure 9c*), transcribed |
| `supp_fig_9a_9b.csv` | sheets *Supplementary Figure 9a* and *9b*, transcribed |
| `supp_fig_21_sampled.csv` | the "Sampled datapoints" block of sheet *Supplementary Figure 21* (`D1`, `D2`, `Hardness (HV)`), transcribed |
| `replay.py` | regenerates the 135 values with NumPy and writes `compare.csv`; exits non-zero on any mismatch |
| `compare.csv` | published, generated (exact) and difference for every row |
| `checks.py` | the supporting observations above |
| `scan_sheets.py`, `screen/scan_sheets_output.txt` | optional scan of all other columns of the spreadsheet (needs openpyxl and `sources/`) |
| `requirements.txt`, `.gitignore` | dependencies; `sources/` (the downloaded spreadsheet) is not committed |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Acknowledgements). "This work was primarily supported by the research fellowship provided to A.B. by the Alexander von Humboldt Foundation (hosted by D.R.). B.R. is also grateful for the financial support of the Alexander von Humboldt Foundation fellowship (hosted by D.R.). D.R. is grateful for financial support from the European Union through the ERC Advanced grant ROC (Grant Agreement No. 101054368)."
