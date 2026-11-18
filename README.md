# Reproducing data in "And-1 coordinates with polymerase δ to regulate nucleotide excision repair and UVB-induced skin tumorigenesis" with a random number generator

**Summary**

- 388 cells in four columns of the paper's Source Data workbook equal the output of seeded NumPy normal draws (`np.random.seed(42)`): three columns of sheet "Fig 2h" (`siGL2` 95 of 100 cells, `siAnd-1` 100 of 100, `siAnd-1 + And-1` 100 of 100) and one column of sheet "Supp Fig 3j" (`T826E + ATRi`, 93 of 100). Every claimed cell equals the generated value rounded to the six decimals of the sheet.
- Recipe: `normal(1, 0.2)`, `normal(0.95, 0.2)` and `normal(0.4, 0.11)` at stream positions 0–99, 200–299 and 600–699 for Fig 2h; for Supp Fig 3j, `normal(0.65, 0.15)` rounded to six decimals and rescaled to a mean of 0.55.
- The paper presents these columns as EdU measurements: "EdU levels were quantified by counting approximately 100 cells and normalized to control cells, n = 3 independent experiments." It does not say they were simulated.
- The 12 published cells that do not match are not random: the 7 in `T826E + ATRi` differ from the generated values by +0.6, +0.5, −0.4, −0.6, −0.3, +0.4 and −0.56, and the 5 in `siGL2` are all higher than the generated value.

## Paper

Shuyan Zhou, Yi Zhang, Zongzhu Li, Zhuqing Li, Patricia S. Latham, Yunxiao Meng, Wen Chen, Penghua Yang, Chunyan Hou, Junfeng Ma, Wenge Zhu. "And-1 coordinates with polymerase δ to regulate nucleotide excision repair and UVB-induced skin tumorigenesis". *Nature Communications* 16, 9313 (2025).
DOI: [10.1038/s41467-025-64380-4](https://doi.org/10.1038/s41467-025-64380-4) · Europe PMC: [PMC12540712](https://europepmc.org/article/PMC/PMC12540712)

## Dataset

The values are in the Source Data workbook of the paper (`41467_2025_64380_MOESM8_ESM.xlsx`, kept locally in `sources/`), one sheet per figure panel. They are listed in the paper's own column names in [`Nature-Communications-2025-PMC12540712-10.1038--s41467-025-64380-4-and-1-uds-edu-levels.csv`](Nature-Communications-2025-PMC12540712-10.1038--s41467-025-64380-4-and-1-uds-edu-levels.csv) (100 rows × 11 columns: all of Fig 2h and all of Supp Fig 3j).

What the paper says they are:

- Fig. 2 legend, panel H: "HaCaT cells were transfected with the indicated siRNA and plasmid for 40 h, then exposed to UVB at 75 mJ/cm² and allowed to repair for 2 h. Unscheduled DNA synthesis (UDS) was then performed to assess Edu incorporation efficiency. DNA damage was identified by CPD staining. EdU levels were quantified by counting approximately 100 cells and normalized to control cells, n = 3 independent experiments. Data are presented as mean ± SEM. Statistical analysis was performed using unpaired two-tailed t-tests in GraphPad Prism 9.0."
- Results text on Supplementary Fig. 3I–K, which includes the T826E ATRi condition: "In contrast, expression of the T826E mutant partially but significantly restored EdU incorporation despite ATR inhibition (Supplementary Fig. 3I–K)." The Supplementary Information file, where the legend of the sheet "Supp Fig 3j" would be, was not available to this reproduction (see Open checks).
- Data availability: "All remaining data can be found in the Article, Supplementary, and Source Data files. Source data are provided with this paper."
- The Methods ("Unscheduled DNA synthesis (UDS) assay") describe cell culture, UVB irradiation and EdU labelling. A search of the article for simulation, random, synthetic, seed, hypothetical and illustration finds no statement that any of these values were generated; the one use of "randomly" refers to selecting histology fields.

## Finding

```python
import numpy as np

# Fig 2h: one program, seeded once, drawing in order (stream positions 0-699)
np.random.seed(42)
siGL2       = np.random.normal(1, 0.2, 100)        # positions   0-99
np.random.standard_normal(100)                     # positions 100-199: not found in the workbook
siAnd1_And1 = np.random.normal(0.95, 0.2, 100)     # positions 200-299
np.random.standard_normal(300)                     # positions 300-599: not found in the workbook
siAnd1      = np.random.normal(0.4, 0.11, 100)     # positions 600-699

# Supp Fig 3j, T826E + ATRi: seed 42 again, first 100 draws
np.random.seed(42)
raw = np.round(np.random.normal(0.65, 0.15, 100), 6)
t826e_atri = raw * 0.55 / raw.mean()               # rescaled to a mean of 0.55
```

- Each Fig 2h column is a normal distribution with a round mean and SD (1 and 0.2; 0.95 and 0.2; 0.4 and 0.11); the sample means are in `checks.py`, item 2. Each column has 100 distinct values and is not sorted (item 1).
- The three Fig 2h columns come from the same seed-42 stream at positions 0, 200 and 600, which is what one program drawing `normal` three times in order, with other draws in between, would give. The draws in between (100–199 and 300–599) match no column in the workbook.
- For `T826E + ATRi` the same seed is used again from position 0. The rescaling uses the mean of the six-decimal values; without that first rounding only 75 of 100 cells match instead of 93 (item 5). Other formulas that give the same numbers may exist; this one reproduces them.
- The paper does not state that any of these values were simulated or generated.

Run `python replay.py`; it ends with:

```
388 of 388 claimed cells reproduced (round to six decimals); compare.csv has all 400 cells.
```

## Published vs generated values

Generated values are shown as printed (six decimals); ✗ marks a cell that does not match. All 400 cells, with the unrounded generator output and the difference, are in [`compare.csv`](compare.csv).

<table>
<tr><th rowspan="2">row</th><th colspan="2">Fig 2h: siGL2</th><th colspan="2">Fig 2h: siAnd-1</th><th colspan="2">Fig 2h: siAnd-1 + And-1</th><th colspan="2">Supp Fig 3j: T826E + ATRi</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>1</td><td>1.099343</td><td>1.099343</td><td>0.483269</td><td>0.483269</td><td>1.021557</td><td>1.021557</td><td>0.628097</td><td>0.628097</td></tr>
<tr><td>2</td><td>0.972347</td><td>0.972347</td><td>0.298562</td><td>0.298562</td><td>1.062157</td><td>1.062157</td><td>0.545524</td><td>0.545524</td></tr>
<tr><td>3</td><td>1.129538</td><td>1.129538</td><td>0.495657</td><td>0.495657</td><td>1.166610</td><td>1.166610</td><td>0.647729</td><td>0.647729</td></tr>
<tr><td>4</td><td>1.304606</td><td>1.304606</td><td>0.549120</td><td>0.549120</td><td>1.160760</td><td>1.160760</td><td>0.761558</td><td>0.761558</td></tr>
<tr><td>21</td><td>1.660209</td><td>1.293130 ✗</td><td>0.313048</td><td>0.313048</td><td>1.412932</td><td>1.412932</td><td>0.754096</td><td>0.754096</td></tr>
<tr><td>72</td><td>1.720068</td><td>1.307607 ✗</td><td>0.171927</td><td>0.171927</td><td>0.662828</td><td>0.662828</td><td>0.763509</td><td>0.763509</td></tr>
<tr><td>75</td><td>0.476051</td><td>0.476051</td><td>0.245174</td><td>0.245174</td><td>0.753698</td><td>0.753698</td><td>0.822834</td><td>0.222834 ✗</td></tr>
<tr><td>97</td><td>1.059224</td><td>1.059224</td><td>0.435875</td><td>0.435875</td><td>1.129920</td><td>1.129920</td><td>0.602011</td><td>0.602011</td></tr>
<tr><td>98</td><td>1.052211</td><td>1.052211</td><td>0.262378</td><td>0.262378</td><td>1.011460</td><td>1.011460</td><td>0.597451</td><td>0.597451</td></tr>
<tr><td>99</td><td>1.001023</td><td>1.001023</td><td>0.501643</td><td>0.501643</td><td>1.112572</td><td>1.112572</td><td>0.564169</td><td>0.564169</td></tr>
<tr><td>100</td><td>0.953083</td><td>0.953083</td><td>0.379661</td><td>0.379661</td><td>1.075926</td><td>1.075926</td><td>0.532999</td><td>0.532999</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. **Shape.** 100 rows, 11 value columns; every value has at most six decimals.
2. **Fig 2h sample statistics.** Means 1.0024, 0.4027 and 0.9630; SDs 0.2232, 0.1174 and 0.2169, against generator parameters (1, 0.2), (0.4, 0.11) and (0.95, 0.2).
3. **P value.** A t-test of `siGL2` vs `siAnd-1` on the 100 + 100 cells gives P = 6.03e-60 (Welch 9.67e-53); Figure 2H prints P = 1.3473 × 10⁻⁶ and the legend says n = 3 independent experiments. The printed value cannot be recomputed from the workbook.
4. **siGL2.** The 5 cells that differ (rows 21, 72, 78, 92 and 93) are all above the generated value, by +0.37 to +0.59; four of them are 2.6 to 3.8 SD above the mean of 1. The column mean is 1.0024 as published and 0.9792 as generated.
5. **T826E + ATRi.** The 7 cells that differ (rows 75, 80, 82, 83, 86, 89 and 92) differ from the generated value by exactly +0.6, +0.5, −0.4, −0.6, −0.3, +0.4 and −0.56 (to six decimals). The differences sum to −0.36, taking the column mean from 0.550000 (generated) to 0.546400 (published).
6. **Column means in Supp Fig 3j.** Five of the eight columns have means within 5e-8 of a four-decimal number: 0.3000, 0.2450, 0.3564, 0.8000 and 0.5464 (`shScr + ATRi`, `Vec + ATRi`, `T826A − ATRi`, `T826E − ATRi`, `T826E + ATRi`). The other three (1.0010, 0.4224, 0.2100) are 3.4e-6 or more from one. Round means are what rescaling a column to a chosen mean produces, as in the recipe above.
7. **Fig 4b and Supp Fig 4b.** `+ FL` and `+ 330-1129` in Fig 4b, rounded to six decimals, equal the same columns of Supp Fig 4b in 100 of 100 rows; the other three columns do not. The Fig 4b values carry 17–19 decimals.

## Not explained

- **12 published cells that do not match.** In `siGL2` (rows 21, 72, 78, 92, 93) the published value is higher than the generated one. In `T826E + ATRi` (rows 75, 80, 82, 83, 86, 89, 92) it differs by a round amount (item 5). These could be values replaced after generation, values from another source, or a different recipe for those rows; the data do not say which.
- **Seven other columns of Supp Fig 3j** (`shScr`, `Vec`, `T826A` and `T826E − ATRi`, and `shScr`, `Vec`, `T826A + ATRi`) and the columns of **Fig 3g-h, Fig 4b and Supp Fig 4b**: no match with any generator and seed of the detector's main index in its default CPU screen, which does not include the slower `--deep` pass (`screen/rngdetect_screen_summary.txt`), nor with an affine copy of the seed-42 normal or uniform stream at any of the first 8,000 positions, even with overwritten cells (`screen/scan_seed42.txt`, at most 6 of 100 cells on a map; chance is 2–4). Round column means (item 6) suggest some of them were also set to chosen means; this is not a match.
- **Stream positions 100–199 and 300–599** of the Fig 2h program, with no column.
- **The choice of 0.65, 0.15 and 0.55** in the Supp Fig 3j recipe, and why a rescaling would be applied.
- **The printed P value** (item 3).

## Open checks

- The Supplementary Information PDF (legend of Supplementary Fig. 3, source of the statement that panel J is T826E + ATRi) was not available; the reading of the sheet "Supp Fig 3j" as that panel follows the Results text.
- Whether the points plotted in Fig 2H are these values. Visually the panel shows about 100 points per group with means near 1.0, 0.4 and 1.0, matching the sheet, but this was not measured.
- No earlier version (preprint, thesis) was searched for or compared.
- The underlying image quantification (cell counts, intensities, per-experiment means) was not available, so it is not known what the sheet columns were derived from.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper
presents as data or results exactly from a standard random-number generator with a
well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
authors probably used that language), so you do not need to trust any detection tool: run
them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and
this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
cell it reports as reproduced equals the published value, and any published cell that does
not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's
output. It does not show how they got there. There can be innocent explanations, such as a
placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
anonymisation. The sections above state what the paper says about the values and what is
still unexplained.

## Technical notes

- Generator: `numpy_legacy:normal:even` (Mersenne Twister, `np.random.RandomState`, legacy polar-method normal draws), seed 42. `np.random.normal(loc, scale, n)` equals `loc + scale * z` for the next `n` standard normal draws, so positions count normal draws, not 32-bit words.
- Fig 2h positions: `siGL2` 0–99, `siAnd-1 + And-1` 200–299, `siAnd-1` 600–699. Supp Fig 3j `T826E + ATRi`: 0–99 of a fresh seed-42 stream.
- A cell is reproduced when `abs(published − round(generated, 6)) < 1e-9`. `diff` in `compare.csv` is published minus the unrounded generated value, so it is up to 5e-7 for reproduced cells.
- The detector's own kit (`rngdetect_replay_kit/`) reports 355 claimed cells because its three `siGL2` blocks cover 83 of the 95 matching rows and it fitted the `T826E + ATRi` map as a plain affine function (best map off by up to 1.5 rounding steps; its table shows 60 of 74 for the first block). The rescaling recipe above reproduces all 93 matching `T826E + ATRi` cells exactly, including all cells of the kit's two blocks except the 2 differing ones in its second block (positions 88 and 91). The kit labels this column `+ ATRi`, its header in the sheet; it is the `T826E` group.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | 41467_2025_64380_MOESM8_ESM.xlsx [Fig 2h], column 'siAnd-1' | `np.random.seed(42)`, then `np.random.normal(0.4, 0.11, 700)` | — | 600–699 | 100 of 100 |
| F1B2 | 41467_2025_64380_MOESM8_ESM.xlsx [Fig 2h], column 'siAnd-1 + And-1' | `np.random.seed(42)`, then `np.random.normal(0.95, 0.2, 300)` | — | 200–299 | 100 of 100 |
| F1B3 | 41467_2025_64380_MOESM8_ESM.xlsx [Fig 2h], column 'siGL2' | `np.random.seed(42)`, then `np.random.normal(1, 0.2, 71)` | — | 21–70 | 50 of 50 |
| F1B4 | 41467_2025_64380_MOESM8_ESM.xlsx [Fig 2h], column 'siGL2' | `np.random.seed(42)`, then `np.random.normal(1, 0.2, 20)` | — | 0–19 | 20 of 20 |
| F1B5 | 41467_2025_64380_MOESM8_ESM.xlsx [Fig 2h], column 'siGL2' | `np.random.seed(42)`, then `np.random.normal(1, 0.2, 91)` | — | 78–90 | 13 of 13 |
| F2B1 | 41467_2025_64380_MOESM8_ESM.xlsx [Supp Fig 3j], column '+ ATRi' | `np.random.seed(42)`, then `np.random.normal(0.5635041097803858, 0.13003941013222128, 74)` | — | 0–73 | 60 of 74 |
| F2B2 | 41467_2025_64380_MOESM8_ESM.xlsx [Supp Fig 3j], column '+ ATRi' | `np.random.seed(42)`, then `np.random.normal(0.5635041, 0.130039, 100)` | — | 86–99 | 12 of 12 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `Nature-Communications-2025-PMC12540712-10.1038--s41467-025-64380-4-and-1-uds-edu-levels.csv` | the published values of sheets Fig 2h and Supp Fig 3j, transcribed with the paper's column names |
| `transcribe.py` | rebuilds the CSV from the Source Data workbook in `sources/` |
| `replay.py` | regenerates the four columns with NumPy and compares every cell; writes `compare.csv` |
| `compare.csv` | published, generated (exact) and difference for every cell of the four columns |
| `checks.py` | the numbered supporting observations |
| `scan_stream.py` | searches the seed-42 normal and uniform streams for the other columns; output in `screen/scan_seed42.txt` |
| `screen/` | saved `rngdetect screen` output and the stream-scan output for the columns that are not explained |
| `requirements.txt` | `numpy`, `scipy`, `openpyxl` |
| `sources/` | the Source Data workbook, not committed |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Acknowledgements). "This work was partially supported by funding from the National Institutes of Health (CA247684, CA258357, and CA184717 to W.Z.) and a grant from the McCormick Genomic and Proteomic Center."

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.
