"""Transcribe Figure 1g-k of the Source Data workbook into figure1_source_data.csv.

Reads sources/41467_2026_77200_MOESM7_ESM.xlsx (the paper's "Source Data" file, sheet
"Figure 1", rows 28-68, columns F-V and X-AN). Each output column is named
<panel>_<header in row 28>_<sheet column>, e.g. 1g_not4bc_K. Blank cells stay blank.
Needs openpyxl; only used to make the CSV, which is committed.
"""
import csv
from pathlib import Path

import openpyxl
from openpyxl.utils import column_index_from_string, get_column_letter

HERE = Path(__file__).resolve().parent
PANELS = {'1g': ('F', 'M'), '1i': ('O', 'V'), '1j': ('X', 'AE'), '1k': ('AG', 'AN')}

wb = openpyxl.load_workbook(HERE / 'sources' / '41467_2026_77200_MOESM7_ESM.xlsx', read_only=True, data_only=True)
rows = list(wb['Figure 1'].iter_rows(min_row=1, max_row=68, values_only=True))
cols = []
for panel, (c0, c1) in PANELS.items():
    for j in range(column_index_from_string(c0), column_index_from_string(c1) + 1):
        cols.append((f'{panel}_{rows[27][j - 1]}_{get_column_letter(j)}', j - 1))
with open(HERE / 'figure1_source_data.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['sheet_row'] + [name for name, _ in cols])
    for i in range(28, 68):
        r = rows[i]
        w.writerow([i + 1] + ['' if j >= len(r) or r[j] is None else repr(r[j]) for _, j in cols])
print('wrote figure1_source_data.csv:', len(cols), 'columns, rows 29-68')
