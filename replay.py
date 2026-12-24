"""Regenerate the Figure 1g and 1i root lengths of the Source Data file with NumPy.

Each generated column is NumPy's legacy global generator (np.random.seed, as in
RandomState) seeded with a small integer, drawn from the start of the stream:
  uniform(low, high, n), then clipped at a round bound, then rounded to 3 decimals.
Seed 5 also gives four blocks of 10 normal draws (draws 60-99 of its normal stream).

The script compares every generated cell with figure1_source_data.csv (a transcription of
sheet "Figure 1" of 41467_2026_77200_MOESM7_ESM.xlsx), writes compare.csv, and exits
non-zero unless every cell it counts is reproduced exactly at the printed 3 decimals.
Cells of the same blocks that are not reproduced are listed in compare.csv too, with
the reason, and are not counted.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent

# ---------------------------------------------------------------- the recipe -----------
# column of the sheet -> (panel, genotype, seed, low, high, n draws, bound kind, bound)
UNIFORM_COLUMNS = {
    'K': ('1g', 'not4bc', 2, 3.5324, 5.8873, 40, None, None),
    'L': ('1g', 'not4ac', 3, 2.9935, 4.6565, 40, 'upper', 4.2),
    'S': ('1i', 'not4ab', 6, 3.75541, 5.10358, 38, 'lower', 3.9),
    'T': ('1i', 'not4bc', 7, 3.9891, 5.351, 38, 'lower', 4.1),
    'U': ('1i', 'not4ac', 8, 3.8563, 5.3783, 38, 'upper', 5.3),
    'V': ('1i', 'not4abc', 9, 3.7903, 5.151, 38, 'lower', 3.9),
}
# which draw sits in which sheet row: draw i -> row 29 + i, except column L,
# where draws 16 and 27 are not in the sheet (rows 45-54 hold draws 17-26, rows 55-66 draws 28-39)
ROWS = {c: {i: 29 + i for i in range(v[5])} for c, v in UNIFORM_COLUMNS.items()}
ROWS['L'] = {i: 29 + i - (i > 16) - (i > 27) for i in range(40) if i not in (16, 27)}

GEN = {}   # cell -> dict(generated, recipe, ...)


def put(col, row, panel, genotype, seed, stream, draw, value, bound_kind, bound):
    GEN[f'{col}{row}'] = dict(col=col, row=row, panel=panel, genotype=genotype, seed=seed,
                              stream=stream, draw=draw, generated=float(value),
                              bound_kind=bound_kind, bound=bound)


for col, (panel, genotype, seed, low, high, n, kind, bound) in UNIFORM_COLUMNS.items():
    np.random.seed(seed)
    x = np.random.uniform(low, high, n)
    for i, row in ROWS[col].items():
        put(col, row, panel, genotype, seed, 'uniform', i, x[i], kind, bound)

# seed 5: Fig. 1g not4abc (column M), 40 more uniform draws, then 4 x 10 normal draws
np.random.seed(5)
m = np.random.uniform(3.1044, 4.6561, 40)           # column M, rows 29-68, upper bound 4.2
for i in range(40):
    put('M', 29 + i, '1g', 'not4abc', 5, 'uniform', i, m[i], 'upper', 4.2)
np.random.random_sample(40)                          # uniform draws 40-79: not found in the workbook
NORMAL_BLOCKS = [   # column, panel, genotype, loc, scale, first sheet row
    ('O', '1i', 'Col-0', 4.5558, 0.2972, 55),
    ('P', '1i', 'not4ab', 4.451, 0.329, 55),
    ('Q', '1i', 'not4b', 4.6194, 0.4282, 53),
    ('R', '1i', 'not4c', 4.49, 0.289, 57),
]
for k, (col, panel, genotype, loc, scale, row0) in enumerate(NORMAL_BLOCKS):
    z = np.random.normal(loc, scale, 10)             # normal draws 60+10k .. 69+10k
    for i in range(10):
        put(col, row0 + i, panel, genotype, 5, 'normal', 60 + 10 * k + i, z[i], None, None)

# ---------------------------------------------------- cells listed but not counted -----
NOT_REPRODUCED = {
    'K44': 'generated value above 5.0; cell holds another value',
    'K45': 'generated value above 5.0; cell holds another value',
    'K47': 'generated value above 5.0; cell holds another value',
    'K61': 'generated value above 5.0; cell holds another value',
    'K65': 'generated value above 5.0; cell holds another value',
    'K68': 'generated value above 5.0; cell holds another value',
    'L48': 'published = generated + 1.000',
    'U34': 'one unit of the last digit off (3.873 vs 3.874)',
    'O58': 'published = generated + 1.000',
    'P55': 'published = generated + 1.000',
    'P59': 'published = generated + 0.611',
    'R58': 'published = generated + 0.401',
    'R59': 'published = generated + 0.401',
    'R63': 'published = generated + 0.601',
    'R64': 'published = generated + 0.500',
}

# ---------------------------------------------------------------- comparison -----------
pub = {}
for r in csv.DictReader(open(HERE / 'figure1_source_data.csv', encoding='utf-8')):
    for name, v in r.items():
        if name != 'sheet_row' and v != '':
            pub[name.rsplit('_', 1)[1] + r['sheet_row']] = float(v)


def printed(g):
    """The value as the recipe prints it: clip at the column's bound, round to 3 decimals."""
    x = g['generated']
    if g['bound_kind'] == 'upper':
        x = min(x, g['bound'])
    elif g['bound_kind'] == 'lower':
        x = max(x, g['bound'])
    return round(x, 3)


rows_out, tally = [], {}
order = 'KLMOPQRSTUV'
for cell, g in sorted(GEN.items(), key=lambda kv: (order.index(kv[1]['col']), kv[1]['row'])):
    p = pub.get(cell)
    if p is None:
        sys.exit(f'{cell}: generated but empty in the sheet')
    clipped = printed(g) != round(g['generated'], 3)
    if cell in NOT_REPRODUCED:
        recipe = 'not reproduced: ' + NOT_REPRODUCED[cell]
    elif clipped:
        recipe = f"{g['bound_kind']} bound {g['bound']}"
    else:
        recipe = 'round to 3 decimals'
    d = p - g['generated']
    rows_out.append({'cell': cell, 'panel': g['panel'], 'genotype': g['genotype'], 'sheet_row': g['row'],
                     'seed': g['seed'], 'stream': g['stream'], 'draw': g['draw'], 'recipe': recipe,
                     'published': repr(p), 'generated': repr(g['generated']),
                     'diff': '0' if d == 0 else f'{d:.2e}'})
    t = tally.setdefault(g['col'], [0, 0, 0, 0, g])
    if cell in NOT_REPRODUCED:
        t[2] += 1
        assert p != printed(g), cell
        continue
    t[1] += 1
    t[0] += p == printed(g)
    t[3] += clipped

with open(HERE / 'compare.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, list(rows_out[0]))
    w.writeheader()
    w.writerows(rows_out)

ok = n = listed = 0
for col in order:
    k_ok, k_n, k_listed, k_clip, g = tally[col]
    rng = f"rows {min(r['sheet_row'] for r in rows_out if r['cell'][0] == col)}-" \
          f"{max(r['sheet_row'] for r in rows_out if r['cell'][0] == col)}"
    print(f"Fig. {g['panel']} {g['genotype']:<8} column {col} ({rng}), seed {g['seed']} {g['stream']}: "
          f"{k_ok} of {k_n} reproduced" + (f" ({k_clip} at the bound {g['bound']})" if k_clip else '')
          + (f"; {k_listed} more listed, not reproduced" if k_listed else ''))
    ok += k_ok
    n += k_n
    listed += k_listed
print(f'\nwrote compare.csv ({len(rows_out)} cells); {listed} cells of these blocks are not reproduced (see compare.csv)')
print(f'{ok} of {n} counted cells reproduced exactly at the printed 3 decimals.')
sys.exit(0 if ok == n else 1)
