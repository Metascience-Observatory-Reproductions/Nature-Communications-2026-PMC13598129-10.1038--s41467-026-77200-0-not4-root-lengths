"""Consistency checks on the Fig. 1g / 1i source data that need no generator (except check 5,
which recomputes single draws to show which cells differ).

Reads figure1_source_data.csv, compare.csv (from replay.py) and figure1_points.csv (from
extract_figure_points.py). Writes figure_comparison.csv. Needs numpy and scipy.
"""

import csv
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
src = list(csv.DictReader(open(HERE / 'figure1_source_data.csv', encoding='utf-8')))
cmp_rows = list(csv.DictReader(open(HERE / 'compare.csv', encoding='utf-8')))
pts = list(csv.DictReader(open(HERE / 'figure1_points.csv', encoding='utf-8')))
COLS = {k.rsplit('_', 1)[1]: k for k in src[0] if k != 'sheet_row'}
REPRODUCED = {r['cell'] for r in cmp_rows if not r['recipe'].startswith('not reproduced')}


def column(letter):
    """{sheet_row: value} of one sheet column."""
    return {int(r['sheet_row']): float(r[COLS[letter]]) for r in src if r[COLS[letter]] != ''}


n_obs = 0


def obs(text):
    global n_obs
    n_obs += 1
    print(f'\n{n_obs}. {text}')


# 1 ------------------------------------------------------------------------------------
TOL = 0.005   # cm; 0.1 pt on the page (1 cm = 20.0 pt)
obs(f'Fig. 1g and 1i plot the Source Data values: dots per group, and file values with a plotted dot '
    f'within +/-{TOL} cm (one-to-one, after sorting both by height).')
fig_rows = []
for panel, letters in (('1g', 'FGHIJKLM'), ('1i', 'OPQRSTUV')):
    tot = dict(dots=0, values=0, agree=0, rep=0, rep_agree=0, other=0, other_agree=0, offsets=[])
    for gi, letter in enumerate(letters):
        col = column(letter)
        cells = sorted(col.items(), key=lambda kv: kv[1])
        dots = sorted(float(p['value_cm']) for p in pts if p['panel'] == panel and int(p['group_index']) == gi)
        name = COLS[letter].split('_')[1]
        agree = rep = rep_agree = 0
        if len(dots) == len(cells):
            for (row, v), d in zip(cells, dots):
                ok = abs(v - d) <= TOL
                agree += ok
                is_rep = f'{letter}{row}' in REPRODUCED
                rep += is_rep
                rep_agree += ok and is_rep
                tot['offsets'].append(d - v)
        print(f'   Fig. {panel} {name:<8} (column {letter}): {len(dots)} dots, {len(cells)} file values, '
              f'{agree} agree; reproduced cells {rep_agree} of {rep} agree')
        tot['dots'] += len(dots)
        tot['values'] += len(cells)
        tot['agree'] += agree
        tot['rep'] += rep
        tot['rep_agree'] += rep_agree
        tot['other'] += len(cells) - rep
        tot['other_agree'] += agree - rep_agree
    off = np.array(tot['offsets'])
    fig_rows.append({'panel': f'Fig. {panel}', 'plotted_points': tot['dots'], 'file_values': tot['values'],
                     'file_values_with_a_point': tot['agree'], 'reproduced_cells': tot['rep'],
                     'reproduced_cells_with_a_point': tot['rep_agree'], 'other_cells': tot['other'],
                     'other_cells_with_a_point': tot['other_agree'],
                     'points_without_a_file_value': tot['dots'] - tot['agree'], 'tolerance_cm': TOL,
                     'mean_offset_cm': f'{off.mean():.4f}', 'max_abs_offset_cm': f'{np.abs(off).max():.4f}'})
    print(f'   Fig. {panel} total: {tot["agree"]} of {tot["values"]} file values have a dot '
          f'({tot["rep_agree"]} of {tot["rep"]} reproduced cells, {tot["other_agree"]} of {tot["other"]} others); '
          f'{tot["dots"] - tot["agree"]} dots without a file value; dot minus file value: mean {off.mean():+.4f} cm, '
          f'largest {np.abs(off).max():.4f} cm')
with open(HERE / 'figure_comparison.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, list(fig_rows[0]))
    w.writeheader()
    w.writerows(fig_rows)
print('   wrote figure_comparison.csv')

# 2 ------------------------------------------------------------------------------------
obs('Round bounds. In each clipped column the bound value occurs several times and only L48 (generated 3.465, '
    'published 4.465) lies beyond it; every cell at the bound is one whose generated value passes it (compare.csv).')
for letter, kind, bound in (('L', 'max', 4.2), ('M', 'max', 4.2), ('S', 'min', 3.9), ('T', 'min', 4.1),
                            ('U', 'max', 5.3), ('V', 'min', 3.9)):
    v = np.array(list(column(letter).values()))
    at = int(np.sum(v == bound))
    beyond = int(np.sum(v > bound)) if kind == 'max' else int(np.sum(v < bound))
    nxt = (v[v < bound].max() if kind == 'max' else v[v > bound].min())
    gen_at = sum(1 for r in cmp_rows if r['cell'][0] == letter and r['recipe'].startswith(('upper', 'lower')))
    print(f'   column {letter} ({COLS[letter]}): {at} cells = {bound} ({kind} of the column), {beyond} beyond it, '
          f'nearest other value {nxt}; cells set to the bound by the recipe: {gen_at}')
others = {c: int(sum(np.array(list(column(c).values())) == b)) for c, b in (('F', 4.2), ('G', 4.2), ('H', 4.2),
                                                                         ('I', 4.2), ('J', 4.2), ('K', 4.2))}
print(f'   for comparison, cells equal to 4.2 in the other 1g columns: {others}')

# 3 ------------------------------------------------------------------------------------
obs('Fig. 1i Col-0, not4ab (2nd), not4b and not4c (columns O-R, sucrose medium) against Fig. 1g Col-0, '
    'not4a, not4b and not4c (columns F-I, no sucrose), compared one row lower (1i row r vs 1g row r+1).')
for a, b in (('F', 'O'), ('G', 'P'), ('H', 'Q'), ('I', 'R')):
    A, B = column(a), column(b)
    kinds = {'identical': [], '+1.000': [], '+0.500 or +2.000 or -1.000': [], 'cut to 2 decimals': [],
             'seed-5 normal block (replay.py)': [], 'other': []}
    for r, y in sorted(B.items()):
        cell = f'{b}{r}'
        x = A.get(r + 1)
        dd = None if x is None else round(y - x, 3)
        if cell in {c['cell'] for c in cmp_rows}:
            kinds['seed-5 normal block (replay.py)'].append(cell)
        elif dd == 0:
            kinds['identical'].append(cell)
        elif dd == 1.0:
            kinds['+1.000'].append(cell)
        elif dd in (0.5, 2.0, -1.0):
            kinds['+0.500 or +2.000 or -1.000'].append(cell)
        elif x is not None and y == np.floor(x * 100) / 100 and y != x:
            kinds['cut to 2 decimals'].append(cell)
        else:
            kinds['other'].append(cell)
    print(f'   {COLS[b]} vs {COLS[a]}: ' + '; '.join(f'{k} {len(v)}' for k, v in kinds.items()) + f' (of {len(B)})')
    for k in ('+1.000', '+0.500 or +2.000 or -1.000', 'cut to 2 decimals'):
        if kinds[k]:
            print(f'      {k}: {", ".join(kinds[k])}')

# 4 ------------------------------------------------------------------------------------
obs('Column K (Fig. 1g not4bc, seed 2): the 6 cells that differ from the stream are exactly the 6 draws whose '
    'generated value is above 5.0.')
k_rows = [r for r in cmp_rows if r['cell'][0] == 'K']
over = sorted(r['cell'] for r in k_rows if float(r['generated']) > 5.0)
miss = sorted(r['cell'] for r in k_rows if r['recipe'].startswith('not reproduced'))
print(f'   generated > 5.0: {over}; not reproduced: {miss}; same set: {over == miss}')
print(f'   largest generated value among the 34 reproduced cells: '
      f'{max(float(r["generated"]) for r in k_rows if not r["recipe"].startswith("not")):.4f}')
print('   published values in those 6 cells: ' + ', '.join(f'{r["cell"]} {r["published"]}' for r in k_rows
                                                         if r['cell'] in miss))

# 5 ------------------------------------------------------------------------------------
obs('Column L (Fig. 1g not4ac, seed 3) holds draws 0-15, 17-26 and 28-39 (38 cells); draws 16 and 27 are '
    'not in the sheet. Column T (Fig. 1i not4bc, seed 7) has a 39th cell, T67, that is not draw 38.')
u3 = np.random.RandomState(3).random_sample(40)
u7 = np.random.RandomState(7).random_sample(39)
L = column('L')
d16, d27 = round(2.9935 + 1.663 * u3[16], 3), round(2.9935 + 1.663 * u3[27], 3)
print(f'   draw 16 -> {d16}, draw 27 -> {d27}; found in column L: {d16 in L.values()}, {d27 in L.values()}')
print(f'   T67 = {column("T")[67]}; draw 38 of seed 7 -> {max(3.9891 + 1.3619 * u7[38], 4.1):.3f}')

# 6 ------------------------------------------------------------------------------------
obs('Seeds by column, left to right (compare.csv): Fig. 1g not4bc, not4ac, not4abc = seeds 2, 3, 5; '
    'Fig. 1i not4ab, not4bc, not4ac, not4abc = seeds 6, 7, 8, 9; seed 5 continues into normal draws 60-99 '
    'for the last rows of Fig. 1i Col-0, not4ab, not4b, not4c.')
for letter in 'KLMSTUVOPQR':
    rs = [r for r in cmp_rows if r['cell'][0] == letter]
    print(f'   {COLS[letter]}: seed {rs[0]["seed"]} {rs[0]["stream"]} draws {min(int(r["draw"]) for r in rs)}-'
          f'{max(int(r["draw"]) for r in rs)}, rows {min(int(r["sheet_row"]) for r in rs)}-'
          f'{max(int(r["sheet_row"]) for r in rs)}')
rs = np.random.RandomState(5)
rs.random_sample(80)
print(f'   after 80 uniform draws, RandomState(5).standard_normal() continues at normal draw 60: '
      f'{np.isclose(rs.standard_normal(), np.random.RandomState(5).standard_normal(61)[60])}')

# 7 ------------------------------------------------------------------------------------
obs('Statistics in the caption: one-way ANOVA followed by Tukey\'s test, shown as compact letters '
    '(Fig. 1g: a b a a b a b b; Fig. 1i: "ns"). Recomputed from the file:')


def cld(groups, names):
    """Compact letter display from Tukey HSD (alpha 0.05), insert-and-absorb algorithm."""
    res = stats.tukey_hsd(*groups)
    k = len(groups)
    sig = res.pvalue < 0.05
    letters = [set(range(k))]
    for i in range(k):
        for j in range(i + 1, k):
            if not sig[i, j]:
                continue
            new = []
            for s in letters:
                if i in s and j in s:
                    new += [s - {i}, s - {j}]
                else:
                    new.append(s)
            new = [s for s in new if not any(s < t for t in new)]
            letters = [s for n_, s in enumerate(new) if s not in new[:n_]]
    letters.sort(key=lambda s: min(s))
    return [''.join('abcdefgh'[n] for n, s in enumerate(letters) if g in s) for g in range(k)], res


for panel, letters_ in (('1g', 'FGHIJKLM'), ('1i', 'OPQRSTUV')):
    groups = [np.array(list(column(c).values())) for c in letters_]
    names = [COLS[c].split('_')[1] for c in letters_]
    f, p = stats.f_oneway(*groups)
    lab, _ = cld(groups, names)
    print(f'   Fig. {panel}: F = {f:.2f}, p = {p:.2g}; letters ' + ', '.join(f'{n} {l}' for n, l in zip(names, lab)))
    print('      mean +/- SEM (cm): ' + ', '.join(f'{n} {g.mean():.2f}+/-{stats.sem(g):.2f} (n={len(g)})'
                                                  for n, g in zip(names, groups)))
print(f'\n{n_obs} observations.')
