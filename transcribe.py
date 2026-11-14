"""Transcribe the published values from the Source Data workbook into the CSV.

Reads sources/41467_2025_64380_MOESM8_ESM.xlsx (Nature Communications Source Data file
for this paper, kept locally, not committed) and writes the CSV with the paper's own column
names. Only needed to rebuild the CSV; replay.py and checks.py read the CSV.
"""
import csv
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
XLSX = HERE / 'sources' / '41467_2025_64380_MOESM8_ESM.xlsx'
OUT = HERE / 'Nature-Communications-2025-PMC12540712-10.1038--s41467-025-64380-4-and-1-uds-edu-levels.csv'

wb = openpyxl.load_workbook(XLSX, data_only=True)
cols = {}

ws = wb['Fig 2h']                                   # header row 1, data rows 2-101, columns B-D
rows = list(ws.iter_rows(values_only=True))
for c in (1, 2, 3):
    cols[f'Fig 2h: {rows[0][c]}'] = [r[c] for r in rows[1:101]]

ws = wb['Supp Fig 3j']                              # headers rows 1-2, data rows 3-102, columns B-I
rows = list(ws.iter_rows(values_only=True))
group = None
for c in range(1, 9):
    group = rows[0][c] or group                     # merged group label (shScr, Vec, T826A, T826E)
    cols[f'Supp Fig 3j: {group} {rows[1][c]}'] = [r[c] for r in rows[2:102]]

with open(OUT, 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['row'] + list(cols))
    for i in range(100):
        w.writerow([i + 1] + [repr(float(cols[k][i])) for k in cols])
print(f'wrote {OUT.name}: {len(cols)} columns x 100 rows')
