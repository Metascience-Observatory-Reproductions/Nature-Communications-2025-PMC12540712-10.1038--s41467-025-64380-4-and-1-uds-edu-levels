"""Consistency checks that need no generator beyond the values replay.py already regenerates.
Prints numbered observations; every number quoted in the README comes from this output."""
import csv
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
DATA = [p for p in HERE.glob('*.csv') if p.name != 'compare.csv'][0]
rows = list(csv.DictReader(open(DATA, encoding='utf-8')))
col = {k: np.array([float(r[k]) for r in rows]) for k in rows[0] if k != 'row'}
raw_text = {k: [r[k] for r in rows] for k in rows[0] if k != 'row'}

# regenerate (same recipe as replay.py)
np.random.seed(42)
g_gl2 = np.random.normal(1, 0.2, 100)
np.random.standard_normal(100)
g_and1_and1 = np.random.normal(0.95, 0.2, 100)
np.random.standard_normal(300)
g_and1 = np.random.normal(0.4, 0.11, 100)
np.random.seed(42)
raw = np.round(np.random.normal(0.65, 0.15, 100), 6)
g_t826e = raw * (0.55 / raw.mean())

print('1. Shape of the transcribed data')
print(f'   {len(rows)} rows, {len(col)} value columns; every value has at most 6 decimals:',
      all(len(t.split(".")[-1]) <= 6 for v in raw_text.values() for t in v))
for k in list(col)[:3]:
    print(f'   {k}: {len(set(col[k]))} distinct values of 100; sorted: {bool((np.diff(col[k]) >= 0).all() or (np.diff(col[k]) <= 0).all())}')

print('\n2. Fig 2h: sample statistics of the three columns (paper: "mean ± SEM", n = 3 experiments)')
for k, mu, sd in [('Fig 2h: siGL2', 1, .2), ('Fig 2h: siAnd-1', .4, .11), ('Fig 2h: siAnd-1 + And-1', .95, .2)]:
    x = col[k]
    print(f'   {k:26s} mean {x.mean():.4f}  SD {x.std(ddof=1):.4f}  SEM(n=100) {x.std(ddof=1)/10:.4f}   generator parameters: mean {mu}, SD {sd}')

print('\n3. Fig 2h: the printed P value cannot be recomputed from the 100-cell columns')
a, b, c = (col['Fig 2h: siGL2'], col['Fig 2h: siAnd-1'], col['Fig 2h: siAnd-1 + And-1'])
t = stats.ttest_ind(a, b)
w = stats.ttest_ind(a, b, equal_var=False)
print(f'   siGL2 vs siAnd-1, unpaired two-tailed t-test on 100 vs 100 cells: t = {t.statistic:.2f}, P = {t.pvalue:.2e} (Welch P = {w.pvalue:.2e})')
print('   Figure 2H prints P = 1.3473 x 10^-6 (read from the PDF); legend: n = 3 independent experiments, unpaired two-tailed t-tests.')
print(f'   siGL2 vs siAnd-1 + And-1: P = {stats.ttest_ind(a, c).pvalue:.3f}; siAnd-1 vs siAnd-1 + And-1: P = {stats.ttest_ind(b, c).pvalue:.2e}')

print('\n4. Fig 2h siGL2: the 5 published cells that differ from the generated value')
bad = [i for i in range(100) if abs(col['Fig 2h: siGL2'][i] - round(g_gl2[i], 6)) > 1e-9]
for i in bad:
    print(f'   row {i+1:3d}: published {col["Fig 2h: siGL2"][i]:.6f}  generated {g_gl2[i]:.6f}  published - generated {col["Fig 2h: siGL2"][i]-g_gl2[i]:+.4f}  (published is {(col["Fig 2h: siGL2"][i]-1)/0.2:.2f} SD above 1)')
print(f'   column mean published {col["Fig 2h: siGL2"].mean():.6f}, generated {g_gl2.mean():.6f}; all 5 published values are higher: {all(col["Fig 2h: siGL2"][i] > g_gl2[i] for i in bad)}')
print(f'   largest generated value among the other 95 rows: {np.delete(g_gl2, bad).max():.4f}; largest published value among them: {np.delete(col["Fig 2h: siGL2"], bad).max():.4f}')

print('\n5. Supp Fig 3j "T826E + ATRi": 7 published cells differ from the rescaled draw by round amounts')
k = 'Supp Fig 3j: T826E + ATRi'
bad = [i for i in range(100) if abs(col[k][i] - round(g_t826e[i], 6)) > 1e-9]
for i in bad:
    print(f'   row {i+1:3d}: published {col[k][i]:.6f}  generated {g_t826e[i]:.6f}  published - generated {col[k][i]-g_t826e[i]:+.6f}')
d = col[k][bad] - g_t826e[bad]
print(f'   sum of the 7 differences {d.sum():+.6f}; rescaled draw mean {g_t826e.mean():.6f} -> published column mean {col[k].mean():.6f}')
raw_u = np.random.RandomState(42).normal(0.65, 0.15, 100)
n_u = int((np.abs(np.round(raw_u * (0.55 / raw_u.mean()), 6) - col[k]) < 1e-9).sum())
print(f'   cells matching: {100 - len(bad)} of 100 with raw saved at 6 decimals before rescaling; {n_u} of 100 without that first rounding')

print('\n6. Supp Fig 3j: column means (round numbers would fit columns rescaled to a chosen mean)')
for name in [n for n in col if n.startswith('Supp Fig 3j')]:
    m = col[name].mean()
    r4 = round(m, 4)
    print(f'   {name:30s} mean {m:.8f}  nearest 4-decimal value {r4:.4f}  distance {abs(m-r4):.1e}  SD {col[name].std(ddof=1):.4f}')

print('\n7. Source Data sheets Fig 4b and Supp Fig 4b: shared columns (not replayed; other columns do not match)')
import openpyxl
x = HERE / 'sources' / '41467_2025_64380_MOESM8_ESM.xlsx'
if x.exists():
    wb = openpyxl.load_workbook(x, data_only=True)
    f4 = list(wb['Fig 4b'].iter_rows(values_only=True))
    s4 = list(wb['Supp Fig 4b'].iter_rows(values_only=True))
    names = f4[0][1:6]
    for j in range(5):
        u = np.array([r[1 + j] for r in f4[1:101]], float)
        v = np.array([r[2 + j] for r in s4[1:101]], float)
        same = int((np.abs(np.round(u, 6) - v) < 1e-9).sum())
        print(f'   {names[j]:12s} Fig 4b rounded to 6 decimals equals Supp Fig 4b in {same} of 100 rows; Fig 4b values have up to '
              f'{max(len(repr(t).split(".")[-1]) for t in u)} decimals')
else:
    print('   sources/41467_2025_64380_MOESM8_ESM.xlsx not present; skipped')
