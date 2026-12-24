"""Search every Fig. 1g and 1i column for runs of 6 consecutive cells that follow a NumPy stream.

For each column of figure1_source_data.csv (panels 1g and 1i), every window of 6 consecutive
non-blank cells is compared with every window of 6 consecutive draws of NumPy's legacy
generator (RandomState(seed).random_sample and .standard_normal, first 300 draws, seeds 0-9,999).
An affine map value = a + b * draw fits a window exactly (to 3 decimals) only if the Pearson
correlation is above about 0.99999; windows with r > 0.99995 are written to
screen/window_scan.csv, grouped by column, seed, stream and the row-to-draw offset.

This is the evidence for the README's statements that columns F-J (Fig. 1g Col-0 to not4ab), the
other cells of columns O-R, and uniform draws 40-79 of seed 5 are not found. Single windows at an
unrelated seed are expected by chance (about 3 x 10^9 window pairs are tested).
Runs in about 10 seconds.
"""

import csv
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
W, SEEDS, LEN = 6, 10000, 300

src = list(csv.DictReader(open(HERE / 'figure1_source_data.csv', encoding='utf-8')))
cols = [k for k in src[0] if k[:2] in ('1g', '1i')]
win, meta = [], []
for k in cols:
    cells = [(int(r['sheet_row']), float(r[k])) for r in src if r[k] != '']
    for i in range(len(cells) - W + 1):
        w = np.array([v for _, v in cells[i:i + W]])
        if np.ptp(w) == 0:
            continue
        z = w - w.mean()
        win.append(z / np.linalg.norm(z))
        meta.append((k, cells[i][0], i))
win = np.array(win)
idx = np.arange(LEN - W + 1)[:, None] + np.arange(W)

hits = defaultdict(list)
for seed in range(SEEDS):
    for stream in ('uniform', 'normal'):
        rs = np.random.RandomState(seed)
        x = rs.random_sample(LEN) if stream == 'uniform' else rs.standard_normal(LEN)
        S = x[idx]
        S = S - S.mean(1, keepdims=True)
        S /= np.linalg.norm(S, axis=1, keepdims=True)
        R = win @ S.T
        for a, b in zip(*np.where(R > 0.99995)):
            col, row, pos = meta[a]
            hits[(col, seed, stream, int(b) - pos)].append((row, int(b), float(R[a, b])))

(HERE / 'screen').mkdir(exist_ok=True)
with open(HERE / 'screen' / 'window_scan.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['column', 'seed', 'stream', 'first_row', 'last_row', 'first_draw', 'windows', 'max_r'])
    for (col, seed, stream, off), v in sorted(hits.items(), key=lambda kv: (cols.index(kv[0][0]), -len(kv[1]))):
        w.writerow([col, seed, stream, min(r for r, _, _ in v), max(r for r, _, _ in v) + W - 1,
                    min(d for _, d, _ in v), len(v), f'{max(r for _, _, r in v):.7f}'])
print(f'{len(win)} windows of {W} cells x {SEEDS} seeds x 2 streams; wrote screen/window_scan.csv')
for (col, seed, stream, off), v in sorted(hits.items(), key=lambda kv: (cols.index(kv[0][0]), -len(kv[1]))):
    if len(v) >= 2:
        print(f'  {col}: seed {seed} {stream}, rows {min(r for r, _, _ in v)}-{max(r for r, _, _ in v) + W - 1}, '
              f'{len(v)} windows')
print('columns with no group of 2 or more windows:',
      ', '.join(c for c in cols if not any(k[0] == c and len(v) >= 2 for k, v in hits.items())))
