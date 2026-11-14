"""Search the seed-42 NumPy stream for any affine copy (value = a + b*draw) of the columns that
replay.py does not explain, allowing some cells to have been overwritten.

For each column and each start position 0-7999 of np.random.RandomState(42) (standard normal and
uniform draws), 60 random pairs of cells define a candidate (a, b); the number of cells within
the rounding tolerance of that map is counted. A true copy would give about 90-100 cells; a
chance fit gives 2-4. Output: the best count per column (also saved as screen/scan_seed42.txt).
Takes a few minutes; run with: python scan_stream.py
"""
import csv
from pathlib import Path

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

HERE = Path(__file__).resolve().parent
DATA = [p for p in HERE.glob('*.csv') if p.name != 'compare.csv'][0]
rows = list(csv.DictReader(open(DATA, encoding='utf-8')))
COLS = {k: [float(r[k]) for r in rows] for k in rows[0] if k != 'row'}
XLSX = HERE / 'sources' / '41467_2025_64380_MOESM8_ESM.xlsx'
if XLSX.exists():   # the other 100-row sheets of the workbook
    import openpyxl
    wb = openpyxl.load_workbook(XLSX, data_only=True)
    for sn in ('Fig 3g-h', 'Fig 4b', 'Supp Fig 4b'):
        sh = list(wb[sn].iter_rows(values_only=True))
        for c in range(1, max(len(r) for r in sh)):
            v = [r[c] for r in sh if c < len(r) and isinstance(r[c], (int, float))]
            if len(v) >= 50:
                COLS[f'{sn}: {sh[0][c]}'] = v
SKIP = {'row', 'Fig 2h: siGL2', 'Fig 2h: siAnd-1', 'Fig 2h: siAnd-1 + And-1', 'Supp Fig 3j: T826E + ATRi'}
N = 8000
lines = []
rng = np.random.default_rng(0)
for kind in ('normal', 'uniform'):
    rs = np.random.RandomState(42)
    stream = rs.standard_normal(N) if kind == 'normal' else rs.random_sample(N)
    for col in COLS:
        if col in SKIP:
            continue
        v = np.array(COLS[col])
        W = sliding_window_view(stream, len(v))
        best = (0, 0)
        for _ in range(60):
            i, j = rng.choice(len(v), 2, replace=False)
            b = (v[j] - v[i]) / (W[:, j] - W[:, i])
            a = v[i] - b * W[:, i]
            m = (np.abs(a[:, None] + b[:, None] * W - v) < (3e-6 if 'Fig 4b' not in col else 1e-9)).sum(1)
            k = int(m.argmax())
            best = max(best, (int(m[k]), k))
        lines.append(f'seed 42 {kind:7s} {col:34s} best: {best[0]:3d} of {len(v)} cells on one affine map (start {best[1]})')
        print(lines[-1], flush=True)
(HERE / 'screen').mkdir(exist_ok=True)
(HERE / 'screen' / 'scan_seed42.txt').write_text('\n'.join(lines) + '\n')
