"""Print the README's tables from compare.csv and figure_comparison.csv (markdown/HTML).

1. Published vs generated: the first two and last cell of each column's block.
2. Figure comparison: one row per panel.
3. Blocks by seed: one row per seed, with the draws used and where.
"""

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / 'compare.csv', encoding='utf-8')))
fig = list(csv.DictReader(open(HERE / 'figure_comparison.csv', encoding='utf-8')))


def shown(r):
    """Generated value as printed: clipped at the bound named in recipe, rounded to 3 decimals."""
    g = float(r['generated'])
    if r['recipe'].startswith('upper bound'):
        g = min(g, float(r['recipe'].split()[-1]))
    elif r['recipe'].startswith('lower bound'):
        g = max(g, float(r['recipe'].split()[-1]))
    return f'{g:.3f}'


print('<table>')
print('<tr><th rowspan="2">panel, genotype (column)</th><th rowspan="2">seed, stream</th>'
      '<th colspan="3">first cells</th><th colspan="3">last cell</th></tr>')
print('<tr><th>cell (draw)</th><th>published</th><th>generated</th>'
      '<th>cell (draw)</th><th>published</th><th>generated</th></tr>')
for col in 'KLMSTUVOPQR':
    rs = [r for r in rows if r['cell'][0] == col and not r['recipe'].startswith('not')]
    head = rs[:2]
    last = rs[-1]
    first = head[0]
    cells = [(r['cell'], r['draw'], r['published'], shown(r)) for r in head]
    lc = (last['cell'], last['draw'], last['published'], shown(last))
    label = f"Fig. {first['panel']} {first['genotype']} ({col})"
    for k, (c, d, p, g) in enumerate(cells):
        lead = (f'<tr><td rowspan="2">{label}</td><td rowspan="2">{first["seed"]}, {first["stream"]}</td>'
                if k == 0 else '<tr>')
        tail = (f'<td rowspan="2">{lc[0]} ({lc[1]})</td><td rowspan="2">{lc[2]}</td><td rowspan="2">{lc[3]}</td>'
                if k == 0 else '')
        print(f'{lead}<td>{c} ({d})</td><td>{p}</td><td>{g}</td>{tail}</tr>')
print('</table>')

print('\n| panel | plotted points | file values | file values with a point (±{} cm) | reproduced cells with a point '
      '| other cells with a point | points without a file value |'.format(fig[0]['tolerance_cm']))
print('|---|---|---|---|---|---|---|')
for f in fig:
    print(f"| {f['panel']} | {f['plotted_points']} | {f['file_values']} | {f['file_values_with_a_point']} | "
          f"{f['reproduced_cells_with_a_point']} of {f['reproduced_cells']} | {f['other_cells_with_a_point']} of "
          f"{f['other_cells']} | {f['points_without_a_file_value']} |")


def ranges(nums):
    nums = sorted(set(nums))
    out, start = [], nums[0]
    for a, b in zip(nums, nums[1:] + [None]):
        if b != a + 1:
            out.append(f'{start}-{a}' if a != start else f'{a}')
            if b is not None:
                start = b
    return ', '.join(out)


print('\n| seed | generator | blocks | cells reproduced (of cells holding a draw) | draws in the sheet (0-based) | where |')
print('|---|---|---|---|---|---|')
tot_b = tot_c = 0
for seed in sorted({int(r['seed']) for r in rows}):
    rs = [r for r in rows if int(r['seed']) == seed and not r['recipe'].startswith('not')]
    for stream in ('uniform', 'normal'):
        ss = [r for r in rs if r['stream'] == stream]
        if not ss:
            continue
        cols = sorted({r['cell'][0] for r in ss}, key='KLMOPQRSTUV'.index)
        where = '; '.join(
            f"Fig. {[r for r in ss if r['cell'][0] == c][0]['panel']} "
            f"{[r for r in ss if r['cell'][0] == c][0]['genotype']} {c}"
            f"{min(int(r['sheet_row']) for r in rows if r['cell'][0] == c)}:"
            f"{c}{max(int(r['sheet_row']) for r in rows if r['cell'][0] == c)}" for c in cols)
        gen = 'NumPy legacy `uniform`' if stream == 'uniform' else 'NumPy legacy `normal`'
        allr = [r for r in rows if int(r['seed']) == seed and r['stream'] == stream]
        print(f'| {seed} | {gen} | {len(cols)} | {len(ss)} of {len(allr)} | {ranges(int(r["draw"]) for r in allr)} | {where} |')
        tot_b += len(cols)
        tot_c += len(ss)
print(f'| **total** | | **{tot_b}** | **{tot_c} of {len(rows)}** | | |')
