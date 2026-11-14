"""Regenerate published values of Zhou et al. (Nature Communications 2025) from seeded NumPy draws.

Four columns of the Source Data workbook are replayed (the other seven columns of
"Supp Fig 3j" are not matched by any generator found, see README):

  Fig 2h  siGL2             np.random.seed(42); normal(1, 0.2)        stream positions   0-99
  Fig 2h  siAnd-1 + And-1   same seed-42 stream, normal(0.95, 0.2)    stream positions 200-299
  Fig 2h  siAnd-1           same seed-42 stream, normal(0.4, 0.11)    stream positions 600-699
  Supp Fig 3j  T826E + ATRi np.random.seed(42); raw = round(normal(0.65, 0.15), 6);
                            value = raw * 0.55 / mean(raw)            stream positions   0-99

A cell is reproduced when the published number equals the generated number rounded to six
decimals (the precision of the workbook). Cells listed in NOT_CLAIMED differ from the
generated value (see README, "Not explained"); they are reported, not claimed.
Writes compare.csv (published, generated = exact generator output, diff = published - generated)
and exits non-zero if any claimed cell does not reproduce.
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = [p for p in HERE.glob('*.csv') if p.name != 'compare.csv'][0]

# ---- one program: seed once, draw in order (stream positions 0-699) -----------------
np.random.seed(42)
siGL2 = np.random.normal(1, 0.2, 100)               # positions   0-99
np.random.standard_normal(100)                      # positions 100-199: consumed, no column found
siAnd1_And1 = np.random.normal(0.95, 0.2, 100)      # positions 200-299
np.random.standard_normal(300)                      # positions 300-599: consumed, no column found
siAnd1 = np.random.normal(0.4, 0.11, 100)           # positions 600-699

# ---- second program: fresh seed 42 (Supp Fig 3j) ------------------------------------
np.random.seed(42)
raw = np.round(np.random.normal(0.65, 0.15, 100), 6)   # positions 0-99, saved at six decimals
t826e_atri = raw * (0.55 / raw.mean())                 # rescaled to a mean of 0.55

GEN = {
    'Fig 2h: siGL2': siGL2,
    'Fig 2h: siAnd-1': siAnd1,
    'Fig 2h: siAnd-1 + And-1': siAnd1_And1,
    'Supp Fig 3j: T826E + ATRi': t826e_atri,
}
# published cells (0-based row index within the 100 rows) that are NOT reproduced; not claimed
NOT_CLAIMED = {
    'Fig 2h: siGL2': [20, 71, 77, 91, 92],
    'Fig 2h: siAnd-1': [],
    'Fig 2h: siAnd-1 + And-1': [],
    'Supp Fig 3j: T826E + ATRi': [74, 79, 81, 82, 85, 88, 91],
}

rows = list(csv.DictReader(open(DATA, encoding='utf-8')))
out = [{'row': r['row']} for r in rows]
ok = n = 0
for col, gen in GEN.items():
    short = col.split(': ')[1]
    sheet = col.split(': ')[0]
    k_ok = k_n = k_diff = 0
    for i, r in enumerate(rows):
        pub = float(r[col])
        g = float(gen[i])
        d = pub - g
        o = out[i]
        o[f'{sheet} {short}_published'] = r[col]
        o[f'{sheet} {short}_generated'] = repr(g)
        o[f'{sheet} {short}_diff'] = '0' if d == 0 else f'{d:.2e}'
        match = abs(pub - round(g, 6)) < 1e-9
        if i in NOT_CLAIMED[col]:
            k_diff += 1
            if match:
                print(f'note: {col} row {i + 1} is listed as not claimed but matches')
            continue
        k_n += 1
        k_ok += match
        if not match:
            print(f'MISMATCH {col} row {i + 1}: published {pub} generated {g!r}')
    print(f'{col}: {k_ok} of {k_n} claimed cells reproduced' + (f'; {k_diff} published cells differ and are not claimed' if k_diff else ''))
    ok += k_ok
    n += k_n

with open(HERE / 'compare.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)
print(f'\n{ok} of {n} claimed cells reproduced (round to six decimals); compare.csv has all 400 cells.')
sys.exit(0 if ok == n else 1)
