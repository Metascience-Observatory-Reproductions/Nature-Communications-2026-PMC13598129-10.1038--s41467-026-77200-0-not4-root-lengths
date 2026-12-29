# Reproducing data in "TOR–NOT4 signalling couples translation to co-translational quality control in plants" with a random number generator

**Summary**

- 295 per-seedling primary root lengths in the paper's Source Data file (sheet `Figure 1`, the data behind Fig. 1g and Fig. 1i) equal the output of NumPy's legacy random number generator, at all 3 printed decimals.
- Seven columns are `np.random.uniform(low, high, n)` from seeds 2, 3, 5, 6, 7, 8 and 9, each drawn from the start of its stream (whole columns M, S and V; most of K, L, T and U, see "Not explained"), several of them capped at a round bound (4.2, 3.9, 4.1 or 5.3). Seed 5 then continues with four blocks of 10 `np.random.normal` values that fill 10 rows near the end of four more columns.
- The paper presents these values as measurements: "Representative image and quantification of primary root (PR) lengths of 14-day-old seedlings" (Fig. 1 legend) and "Root length was measured using ImageJ" (Methods). It says nothing about simulated values.
- The published Fig. 1g and 1i plot exactly these values: every one of the 612 dots in the two panels has a Source Data value at its height (±0.005 cm). The flat tops at 4.2 cm in Fig. 1g (not4ac, not4abc) are the capped generated cells. Tukey letters recomputed from the file equal the published ones.

## Paper

Maximillian A. Schwarze, Rory Osborne, Margot Raffeiner, Manuel González-Fuente, Anastasia Kanali, Mark Bailey, Ross D. Etherington, Lina Zhou, Suayib Üstün, Daniel J. Gibbs. "TOR–NOT4 signalling couples translation to co-translational quality control in plants". *Nature Communications* 17, 10101 (2026). DOI: [10.1038/s41467-026-77200-0](https://doi.org/10.1038/s41467-026-77200-0). Europe PMC: [PMC13598129](https://europepmc.org/article/PMC/PMC13598129).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Download the paper's Source Data file, `41467_2026_77200_MOESM7_ESM.xlsx` (64 MB), from the article page ([doi.org/10.1038/s41467-026-77200-0](https://doi.org/10.1038/s41467-026-77200-0), "Source data") or from the PMC Open Access copy: <https://pmc-oa-opendata.s3.amazonaws.com/PMC13598129.1/41467_2026_77200_MOESM7_ESM.xlsx>. Open sheet `Figure 1`. Row 26 labels the panels (`Figure 1g` in F26, `Figure 1i` in O26), row 28 holds the genotypes, and the values start in row 29. The generated cells are K29:K68, L29:L66, M29:M68 (Fig. 1g not4bc, not4ac, not4abc), S29:S66, T29:T66, U29:U66, V29:V66 (Fig. 1i not4ab, not4bc, not4ac, not4abc), and O55:O64, P55:P64, Q53:Q62, R57:R66 (10 rows near the end of Fig. 1i Col-0, not4ab, not4b, not4c). `figure1_source_data.csv` in this repository is a transcription of rows 29-68, columns F-V and X-AN, with one column per sheet column (`1g_not4bc_K` is column K).
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Nature-Communications-2026-PMC13598129-10.1038--s41467-026-77200-0-not4-root-lengths.git
   cd Nature-Communications-2026-PMC13598129-10.1038--s41467-026-77200-0-not4-root-lengths
   ```
3. **Install.** Python 3, then
   ```
   pip install -r requirements.txt
   ```
   The replay uses NumPy's legacy global generator (`np.random.seed`, the `RandomState` stream), whose output has not changed between NumPy versions.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   Fig. 1g not4bc   column K (rows 29-68), seed 2 uniform: 34 of 34 reproduced; 6 more listed, not reproduced
   Fig. 1g not4ac   column L (rows 29-66), seed 3 uniform: 37 of 37 reproduced (7 at the bound 4.2); 1 more listed, not reproduced
   Fig. 1g not4abc  column M (rows 29-68), seed 5 uniform: 40 of 40 reproduced (9 at the bound 4.2)
   Fig. 1i Col-0    column O (rows 55-64), seed 5 normal: 9 of 9 reproduced; 1 more listed, not reproduced
   Fig. 1i not4ab   column P (rows 55-64), seed 5 normal: 8 of 8 reproduced; 2 more listed, not reproduced
   Fig. 1i not4b    column Q (rows 53-62), seed 5 normal: 10 of 10 reproduced
   Fig. 1i not4c    column R (rows 57-66), seed 5 normal: 6 of 6 reproduced; 4 more listed, not reproduced
   Fig. 1i not4ab   column S (rows 29-66), seed 6 uniform: 38 of 38 reproduced (2 at the bound 3.9)
   Fig. 1i not4bc   column T (rows 29-66), seed 7 uniform: 38 of 38 reproduced (4 at the bound 4.1)
   Fig. 1i not4ac   column U (rows 29-66), seed 8 uniform: 37 of 37 reproduced (4 at the bound 5.3); 1 more listed, not reproduced
   Fig. 1i not4abc  column V (rows 29-66), seed 9 uniform: 38 of 38 reproduced (2 at the bound 3.9)

   wrote compare.csv (310 cells); 15 cells of these blocks are not reproduced (see compare.csv)
   295 of 295 counted cells reproduced exactly at the printed 3 decimals.
   ```
   Success is the last line `295 of 295 ...` and exit status 0. The script writes `compare.csv` with the published value, the generated value and their difference for every cell that holds a draw.
5. **Check it by hand, without this repository's code.** In a plain Python session:
   ```python
   import numpy as np
   np.random.seed(6)
   x = np.random.uniform(3.75541, 5.10358, 38)
   print(np.round(np.maximum(x[:5], 3.9), 3))
   ```
   prints `[4.959 4.203 4.863 3.9   3.901]`. These are cells S29, S30, S31, S32 and S33 of sheet `Figure 1` (Fig. 1i, second `not4ab` column): 4.959, 4.203, 4.863, 3.9, 3.901.

## Dataset

Sheet `Figure 1` of the Source Data file gives one value per seedling for Fig. 1g (½ MS medium, columns F-M: Col-0, not4a, not4b, not4c, not4ab, not4bc, not4ac, not4abc) and Fig. 1i (½ MS + 1% sucrose, columns O-V: Col-0, not4ab, not4b, not4c, not4ab, not4bc, not4ac, not4abc; the second label is `not4ab` both in the file and in the published panel). Columns X-AN hold Fig. 1j and 1k (days to flowering, rosette leaves).

What the paper says about these values:
- Fig. 1 legend: "f, g Representative image and quantification of primary root (PR) lengths of 14-day-old seedlings grown on ½ MS medium. White arrows highlight genotypes with significantly shorter PRs. Scale bar = 1 cm. h, i Same as in (f) and (g), but with 1% sucrose supplemented ½ MS." and "Statistically significant differences in (g), (i), (j) and (k) were calculated by one-way ANOVA followed by Tukey’s test".
- Methods (Phenotyping assays and seedling treatments): "Root length was measured using ImageJ."
- Results: "The not4a single mutant and associated combination mutants (not4ab, not4ac and not4abc) grown as seedlings on ½ MS media had significantly reduced primary root lengths and slower overall growth compared to Col-0 (Fig. 1f, g)."
- Data availability: "Source data are provided with this paper."
- Reporting Summary (supplementary file MOESM5), Blinding: "Quantitative measurements (for example root length, western blot quantification, qRT-PCR and RNA-seq analyses) were based on objective measurements rather than subjective scoring."

The article's only use of "random" is "random hexamer primers" (RNA-seq). It does not mention simulation, synthetic or example values.

## Finding

```python
import numpy as np

# Fig. 1g not4bc, sheet column K, rows 29-68: 40 values
np.random.seed(2)
not4bc_1g = np.random.uniform(3.5324, 5.8873, 40)
not4bc_1g = np.round(not4bc_1g, 3)

# Fig. 1g not4ac, column L: 40 values capped at 4.2
# (draws 16 and 27 are not in the sheet; the other 38 fill rows 29-66 in order)
np.random.seed(3)
not4ac_1g = np.random.uniform(2.9935, 4.6565, 40)
not4ac_1g = np.round(np.minimum(not4ac_1g, 4.2), 3)

# Fig. 1g not4abc, column M, rows 29-68: 40 values capped at 4.2
np.random.seed(5)
not4abc_1g = np.random.uniform(3.1044, 4.6561, 40)
not4abc_1g = np.round(np.minimum(not4abc_1g, 4.2), 3)

# 40 more uniform draws from seed 5 (not found in the workbook)
unused = np.random.random_sample(40)

# seed 5 continues with four blocks of 10 normal values, 10 rows near the
# end of four Fig. 1i columns
col0_1i_rows55to64 = np.round(np.random.normal(4.5558, 0.2972, 10), 3)    # column O
not4ab_1i_rows55to64 = np.round(np.random.normal(4.451, 0.329, 10), 3)    # column P
not4b_1i_rows53to62 = np.round(np.random.normal(4.6194, 0.4282, 10), 3)   # column Q
not4c_1i_rows57to66 = np.round(np.random.normal(4.49, 0.289, 10), 3)      # column R

# Fig. 1i not4ab (second not4ab column), column S, rows 29-66: 38 values, floor 3.9
np.random.seed(6)
not4ab_1i = np.random.uniform(3.75541, 5.10358, 38)
not4ab_1i = np.round(np.maximum(not4ab_1i, 3.9), 3)

# Fig. 1i not4bc, column T, rows 29-66: 38 values, floor 4.1
np.random.seed(7)
not4bc_1i = np.random.uniform(3.9891, 5.351, 38)
not4bc_1i = np.round(np.maximum(not4bc_1i, 4.1), 3)

# Fig. 1i not4ac, column U, rows 29-66: 38 values capped at 5.3
np.random.seed(8)
not4ac_1i = np.random.uniform(3.8563, 5.3783, 38)
not4ac_1i = np.round(np.minimum(not4ac_1i, 5.3), 3)

# Fig. 1i not4abc, column V, rows 29-66: 38 values, floor 3.9
np.random.seed(9)
not4abc_1i = np.random.uniform(3.7903, 5.151, 38)
not4abc_1i = np.round(np.maximum(not4abc_1i, 3.9), 3)
```

- **Distributions.** Uniform columns span about 1.3-2.4 cm (K 3.53-5.89, L 2.99-4.66, M 3.10-4.66, S 3.76-5.10, T 3.99-5.35, U 3.86-5.38, V 3.79-5.15). The bounds are round numbers: the upper cap 4.2 in L and M, floors 3.9 (S, V) and 4.1 (T), cap 5.3 (U). Every cell whose generated value passes the bound shows the bound itself. The normal blocks have means 4.45-4.62 and SDs 0.29-0.43.
- **Stream positions.** Each uniform column starts at draw 0 of its seed. Seed 5 is one program: after its 80 uniform draws, its normal stream is at draw 60, and the four normal blocks use normal draws 60-99 in the order O, P, Q, R.
- **Constants.** `low`, `high`, `loc` and `scale` are the roundest values (3-5 decimals) that reproduce every counted cell; the data fix them only within a few units of the 4th decimal.
- **Rows.** K, M (40 rows) and S-V (38 rows) take the draws in sheet order. L has 38 rows from 40 draws (16 and 27 absent). The normal blocks overwrite 10 consecutive rows each.
- The paper does not say that any root length was simulated.

To run and check it, see "How to reproduce".

## Published vs generated values

First two and last reproduced cell of each block (generated values as the recipe prints them: clipped, rounded to 3 decimals). All 310 cells are in `compare.csv`.

<table>
<tr><th rowspan="2">panel, genotype (column)</th><th rowspan="2">seed, stream</th><th colspan="3">first cells</th><th colspan="3">last cell</th></tr>
<tr><th>cell (draw)</th><th>published</th><th>generated</th><th>cell (draw)</th><th>published</th><th>generated</th></tr>
<tr><td rowspan="2">Fig. 1g not4bc (K)</td><td rowspan="2">2, uniform</td><td>K29 (0)</td><td>4.559</td><td>4.559</td><td rowspan="2">K67 (38)</td><td rowspan="2">3.915</td><td rowspan="2">3.915</td></tr>
<tr><td>K30 (1)</td><td>3.593</td><td>3.593</td></tr>
<tr><td rowspan="2">Fig. 1g not4ac (L)</td><td rowspan="2">3, uniform</td><td>L29 (0)</td><td>3.909</td><td>3.909</td><td rowspan="2">L66 (39)</td><td rowspan="2">3.368</td><td rowspan="2">3.368</td></tr>
<tr><td>L30 (1)</td><td>4.171</td><td>4.171</td></tr>
<tr><td rowspan="2">Fig. 1g not4abc (M)</td><td rowspan="2">5, uniform</td><td>M29 (0)</td><td>3.449</td><td>3.449</td><td rowspan="2">M68 (39)</td><td rowspan="2">4.2</td><td rowspan="2">4.200</td></tr>
<tr><td>M30 (1)</td><td>4.2</td><td>4.200</td></tr>
<tr><td rowspan="2">Fig. 1i not4ab (S)</td><td rowspan="2">6, uniform</td><td>S29 (0)</td><td>4.959</td><td>4.959</td><td rowspan="2">S66 (37)</td><td rowspan="2">4.23</td><td rowspan="2">4.230</td></tr>
<tr><td>S30 (1)</td><td>4.203</td><td>4.203</td></tr>
<tr><td rowspan="2">Fig. 1i not4bc (T)</td><td rowspan="2">7, uniform</td><td>T29 (0)</td><td>4.1</td><td>4.100</td><td rowspan="2">T66 (37)</td><td rowspan="2">4.417</td><td rowspan="2">4.417</td></tr>
<tr><td>T30 (1)</td><td>5.051</td><td>5.051</td></tr>
<tr><td rowspan="2">Fig. 1i not4ac (U)</td><td rowspan="2">8, uniform</td><td>U29 (0)</td><td>5.186</td><td>5.186</td><td rowspan="2">U66 (37)</td><td rowspan="2">4.267</td><td rowspan="2">4.267</td></tr>
<tr><td>U30 (1)</td><td>5.3</td><td>5.300</td></tr>
<tr><td rowspan="2">Fig. 1i not4abc (V)</td><td rowspan="2">9, uniform</td><td>V29 (0)</td><td>3.9</td><td>3.900</td><td rowspan="2">V66 (37)</td><td rowspan="2">4.822</td><td rowspan="2">4.822</td></tr>
<tr><td>V30 (1)</td><td>4.473</td><td>4.473</td></tr>
<tr><td rowspan="2">Fig. 1i Col-0 (O)</td><td rowspan="2">5, normal</td><td>O55 (60)</td><td>4.426</td><td>4.426</td><td rowspan="2">O64 (69)</td><td rowspan="2">4.79</td><td rowspan="2">4.790</td></tr>
<tr><td>O56 (61)</td><td>4.845</td><td>4.845</td></tr>
<tr><td rowspan="2">Fig. 1i not4ab (P)</td><td rowspan="2">5, normal</td><td>P56 (71)</td><td>4.957</td><td>4.957</td><td rowspan="2">P64 (79)</td><td rowspan="2">4.371</td><td rowspan="2">4.371</td></tr>
<tr><td>P57 (72)</td><td>5.05</td><td>5.050</td></tr>
<tr><td rowspan="2">Fig. 1i not4b (Q)</td><td rowspan="2">5, normal</td><td>Q53 (80)</td><td>5.514</td><td>5.514</td><td rowspan="2">Q62 (89)</td><td rowspan="2">4.315</td><td rowspan="2">4.315</td></tr>
<tr><td>Q54 (81)</td><td>4.768</td><td>4.768</td></tr>
<tr><td rowspan="2">Fig. 1i not4c (R)</td><td rowspan="2">5, normal</td><td>R57 (90)</td><td>4.82</td><td>4.820</td><td rowspan="2">R66 (99)</td><td rowspan="2">4.635</td><td rowspan="2">4.635</td></tr>
<tr><td>R60 (93)</td><td>4.29</td><td>4.290</td></tr>
</table>

## Figure 1 compared with the Source Data

`extract_figure_points.py` reads the 612 dots of Fig. 1g and 1i from the vector figure in the article PDF and converts their heights with each panel's own y-axis ticks; `checks.py` pairs them with the file's values group by group.

| panel | plotted points | file values | file values with a point (±0.005 cm) | reproduced cells with a point | other cells with a point | points without a file value |
|---|---|---|---|---|---|---|
| Fig. 1g | 311 | 311 | 311 | 111 of 111 | 200 of 200 | 0 |
| Fig. 1i | 301 | 301 | 301 | 184 of 184 | 117 of 117 | 0 |

- **Fig. 1g** plots the file's values: each of the 8 groups has as many dots as file values (37-40), and every dot sits within 0.0031 cm of its file value (dots lie 0.0016 cm lower on average). The violins of not4ac and not4abc end in a flat top at 4.2 cm, made by the 7 and 9 cells capped at 4.2.
- **Fig. 1i** plots the file's values in the same way (largest difference 0.0033 cm). The not4abc and not4ab (second) violins have their lowest dots at 3.9 cm, not4bc at 4.1 cm and not4ac its highest at 5.3 cm, the bounds of the generated columns.

## Figure overlays

Each dash marks the height of one Source Data value across its group's column (the horizontal position of a dot within a violin is not in the file): red for cells `replay.py` reproduces, blue for the file's other values.

![Fig. 1g: published, and with the Source Data values drawn on top](overlays/figure_1g_overlay.png)

Fig. 1g of Schwarze et al. 2026 (CC BY 4.0), with the Source Data values drawn on top.

![Fig. 1i: published, and with the Source Data values drawn on top](overlays/figure_1i_overlay.png)

Fig. 1i of Schwarze et al. 2026 (CC BY 4.0), with the Source Data values drawn on top.

## Blocks by seed

One generator, NumPy's legacy `RandomState` stream, with 7 seeds (2, 3, 5, 6, 7, 8, 9), built by `readme_tables.py` from `compare.csv`:

| seed | generator | blocks | cells reproduced (of cells holding a draw) | draws in the sheet (0-based) | where |
|---|---|---|---|---|---|
| 2 | NumPy legacy `uniform` | 1 | 34 of 40 | 0-39 | Fig. 1g not4bc K29:K68 |
| 3 | NumPy legacy `uniform` | 1 | 37 of 38 | 0-15, 17-26, 28-39 | Fig. 1g not4ac L29:L66 |
| 5 | NumPy legacy `uniform` | 1 | 40 of 40 | 0-39 | Fig. 1g not4abc M29:M68 |
| 5 | NumPy legacy `normal` | 4 | 33 of 40 | 60-99 | Fig. 1i Col-0 O55:O64; Fig. 1i not4ab P55:P64; Fig. 1i not4b Q53:Q62; Fig. 1i not4c R57:R66 |
| 6 | NumPy legacy `uniform` | 1 | 38 of 38 | 0-37 | Fig. 1i not4ab S29:S66 |
| 7 | NumPy legacy `uniform` | 1 | 38 of 38 | 0-37 | Fig. 1i not4bc T29:T66 |
| 8 | NumPy legacy `uniform` | 1 | 37 of 38 | 0-37 | Fig. 1i not4ac U29:U66 |
| 9 | NumPy legacy `uniform` | 1 | 38 of 38 | 0-37 | Fig. 1i not4abc V29:V66 |
| **total** | | **11** | **295 of 310** | | |

The seeds run in sheet order: 2, 3, 5 for the last three Fig. 1g columns and 6, 7, 8, 9 for the last four Fig. 1i columns. Seed 4 and seed 5's uniform draws 40-79 are not found in the workbook.

## Supporting observations

Observations 1-7 are printed by `python checks.py`; 8 is from the peer review file.

1. **The figure plots the file.** 311 of 311 Fig. 1g values and 301 of 301 Fig. 1i values have a dot within ±0.005 cm, including all 295 reproduced cells; no dot lacks a file value (`figure_comparison.csv`).
2. **Round bounds.** L has 7 cells equal to 4.2 and M has 9, the maxima of their columns (next values 4.171 and 4.19); S and V have 2 cells each at their minimum 3.9, T 4 at its minimum 4.1 and U 4 at its maximum 5.3. Each of these 28 cells is one whose generated value passes the bound. No other Fig. 1g column contains 4.2. The only value beyond a bound is L48 (4.465 = generated 3.465 + 1.000).
3. **Fig. 1i's first four columns repeat Fig. 1g's.** Read one row lower (1i row r against 1g row r+1), Fig. 1i Col-0, not4ab (second column), not4b and not4c share 15, 15, 16 and 22 identical values with Fig. 1g Col-0, not4a, not4b and not4c, although the legend describes a different medium (+1% sucrose). Another 9 cells differ by exactly +1.000 (O30, O33, O37, O40, O50, P37, P44, P45, P47), 4 by +0.500, +2.000 or −1.000 (P46, P50, P54, Q34), and 6 are the Fig. 1g value cut to 2 decimals (O36, O42, O43, O45, Q42, R41). The seed-5 normal blocks fill 10 rows near the end of each of the four columns.
4. **Column K.** The 6 cells of K that differ from the stream (K44, K45, K47, K61, K65, K68) are exactly the 6 draws whose generated value is above 5.0; the other 34 generated values are at most 4.9951.
5. **Column L and T67.** L holds seed 3's draws 0-15, 17-26 and 28-39; draws 16 and 27 (3.033 and 3.363) are nowhere in the column. T has a 39th cell, T67 = 4.498, which is not draw 38 of seed 7 (4.769).
6. **One seed-5 program.** After 80 `RandomState(5)` uniform draws the normal stream continues at normal draw 60, the first draw of the O block.
7. **The paper's statistics follow from the file.** One-way ANOVA and Tukey's test (α 0.05) on the file give Fig. 1g letters Col-0 a, not4a b, not4b a, not4c a, not4ab b, not4bc a, not4ac b, not4abc b (F = 26.34, p = 4.2 × 10⁻²⁸), as published, and one group "a" for Fig. 1i (F = 1.77, p = 0.093), the published "ns". Two of the four Fig. 1g groups lettered "b" (not4ac 3.79 ± 0.06 cm, not4abc 3.75 ± 0.06 cm, mean ± SEM) are the generated columns L and M.
8. **Peer review.** The Transparent Peer Review file (supplementary file MOESM6) contains no request for raw data and no remark on the Source Data values. Reviewer #3 wrote in the first round: "Figure 1g indicates that not all mutants have statistically significantly reduced primary root length. For example, this is evident for not4bc" ([review file](https://pmc-oa-opendata.s3.amazonaws.com/PMC13598129.1/41467_2026_77200_MOESM6_ESM.pdf)); the authors replied that they had "revised the broader phrasing elsewhere in the manuscript for greater precision".

## Earlier version

No preprint or thesis version of Fig. 1 was found (Europe PMC search for the first and senior authors with "NOT4"). The same senior author's earlier paper on the not4a line, "The Arabidopsis NOT4A E3 ligase promotes PGR3 expression and regulates chloroplast translation" (Nat. Commun. 2021, [10.1038/s41467-020-20506-4](https://doi.org/10.1038/s41467-020-20506-4)), was not compared. The present Methods state that the not4a allele was re-isolated after "the identification of an unrelated deletion affecting the PGR3 locus in previously used material" and that "All experiments reported here were performed using this independently re-isolated and validated not4a line"; the peer review file does not mention this.

## Not explained

- **Fig. 1g Col-0, not4a, not4b, not4c, not4ab (columns F-J)** and the cells of O-R outside the normal blocks: no generator found. Evidence: `rngdetect screen` (default mode, 34,246 streams of 1,105 seeds) of these columns (`screen/fig1g_*.screen.json`, `screen/fig1i_*.screen.json`: no hits except the seed-5 normal block in Q), and `search_windows.py` (every 6-cell window against NumPy uniform and normal streams of seeds 0-9,999; `screen/window_scan.csv`). Many O-R cells are Fig. 1g values (observation 3).
- **15 cells inside the generated blocks** (`compare.csv`, recipe "not reproduced"): K44, K45, K47, K61, K65, K68 hold other values where the generated value is above 5.0; L48, O58 and P55 equal the generated value + 1.000; P59, R58, R59, R63 and R64 equal it + 0.611, 0.401, 0.401, 0.601 and 0.500; U34 is 3.873 where the recipe gives 3.874 (one unit of the last digit).
- **L draws 16 and 27** are absent; **T67** (4.498) is not the next draw.
- **Seed 5 uniform draws 40-79** are not found in Fig. 1g or 1i (`screen/window_scan.csv`).
- The constants (for example 3.5324-5.8873) are not round; how they were chosen is not known.

## Open checks

- Other sheets of the Source Data file (Fig. 3, 4, S2 and S5 root and growth data) were covered only by the original screen, which reported hits in sheet `Figure 1` alone; they were not searched with the column-by-column methods used here.
- Fig. 1j and 1k (whole numbers of days and leaves, columns X-AN) were not tested beyond that screen.
- The 2021 paper by the same group on the not4a line was not compared.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-24).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | 41467_2026_77200_MOESM7_ESM.xlsx | `np.random.seed(2)`, then `3.5321 + 2.3555 * np.random.random_sample(15)` | `rng(2)`, then `3.5321 + 2.3555 * rand(15, 1)` | 0–14 | 15 of 15 |
| F1B2 | 41467_2026_77200_MOESM7_ESM.xlsx | `np.random.seed(2)`, then `3.5323 + 2.3552 * np.random.random_sample(32)` | `rng(2)`, then `3.5323 + 2.3552 * rand(32, 1)` | 19–31 | 13 of 13 |
| F2B1 | 41467_2026_77200_MOESM7_ESM.xlsx | `np.random.seed(5)`, then `3.104 + 1.551 * np.random.random_sample(27)` | `rng(5)`, then `3.104 + 1.551 * rand(27, 1)` | 15–26 | 12 of 12 |
| F2B2 | 41467_2026_77200_MOESM7_ESM.xlsx | `np.random.seed(5)`, then `np.random.normal(4.6194, 0.4282, 90)` | — | 80–89 | 10 of 10 |
| F3B1 | 41467_2026_77200_MOESM7_ESM.xlsx | `np.random.seed(6)`, then `3.75537 + 1.34823 * np.random.random_sample(38)` | `rng(6)`, then `3.75537 + 1.34823 * rand(38, 1)` | 0–37 | 36 of 36 |
| F4B1 | 41467_2026_77200_MOESM7_ESM.xlsx | `np.random.seed(7)`, then `3.9892 + 1.3617 * np.random.random_sample(38)` | `rng(7)`, then `3.9892 + 1.3617 * rand(38, 1)` | 0–37 | 34 of 34 |
| F5B1 | 41467_2026_77200_MOESM7_ESM.xlsx | `np.random.seed(8)`, then `3.856180557393533 + 1.5223170066372027 * np.random.random_sample(38)` | `rng(8)`, then `3.856180557393533 + 1.5223170066372027 * rand(38, 1)` | 0–37 | 30 of 34 |
| F6B1 | 41467_2026_77200_MOESM7_ESM.xlsx | `np.random.seed(9)`, then `3.7904 + 1.3606 * np.random.random_sample(38)` | `rng(9)`, then `3.7904 + 1.3606 * rand(38, 1)` | 0–37 | 36 of 36 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `figure1_source_data.csv` | sheet `Figure 1`, rows 29-68, columns F-V (Fig. 1g, 1i) and X-AN (Fig. 1j, 1k), transcribed |
| `transcribe.py` | writes `figure1_source_data.csv` from the Source Data file in `sources/` (not published) |
| `replay.py` | regenerates the 310 cells that hold a draw, writes `compare.csv`, exits non-zero on any mismatch |
| `compare.csv` | cell, panel, genotype, sheet row, seed, stream, draw, recipe, published, generated, diff |
| `checks.py` | the supporting observations; writes `figure_comparison.csv` |
| `extract_figure_points.py` | reads the Fig. 1g and 1i dots from the article PDF in `sources/`; writes `figure1_points.csv` |
| `figure1_points.csv` | the 612 plotted dots with their heights in cm |
| `figure_comparison.csv` | dots and file values per panel |
| `make_overlays.py`, `overlays/` | the two overlay images |
| `fetch_sources.py` | downloads the published PDF that the figure scripts read into `sources/` (public PMC Open Access copy, SHA-256 checked); the scripts call it themselves |
| `readme_tables.py` | prints this README's tables from `compare.csv` and `figure_comparison.csv` |
| `search_windows.py`, `screen/` | window search of every Fig. 1g/1i column, and the `rngdetect screen` inputs and outputs for the columns no block covers |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python make_overlays.py   # first downloads what it reads into sources/ (fetch_sources.py)
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Funding). "M.A.S. was supported by a BBSRC Midlands Integrative Biosciences Training Partnership (MIBTP) CASE PhD studentship, co-funded by Syngenta. Work in the lab of D.J.G. was supported by a European Research Council (ERC) Starting grant (GasPlant- 715441) and Biotechnology and Biological Sciences Research Council (BBSRC) grants BB/V008587/1, BB/Y006062/1 and BB/Y002512/1. S.Ü. and M.R. were supported by a European Research Council (ERC) Starting grant (DIVERSIPHAGY-948996)."
