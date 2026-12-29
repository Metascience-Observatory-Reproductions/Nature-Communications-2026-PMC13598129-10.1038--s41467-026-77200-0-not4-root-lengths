"""Read the plotted dots of Fig. 1g and Fig. 1i from the article PDF.

Input: sources/10.1038--s41467-026-77200-0.pdf (page 3), the PMC Open Access copy of the article.
Output: figure1_points.csv, one row per plotted dot: panel, group (x-axis label), x and y in PDF
points, and the dot's height converted to cm with the panel's own y-axis ticks.

Calibration: each panel has five y-axis tick marks (short horizontal lines left of the axis).
Their labels, drawn as outlines rather than text, read 2, 3, 4, 5, 6 from bottom to top in the
published figure ("Total root length (cm)"); the script pairs the tick marks with those values in
that order and fits value = c0 + c1 * y. Groups are the eight x-axis tick marks; each dot is
assigned to the nearest one. Dots are the grey filled circles (fill 0.839) of about 1.7-1.8 pt.
"""

import csv
from pathlib import Path

import fitz  # PyMuPDF
import numpy as np

import fetch_sources

fetch_sources.fetch()   # downloads what this script reads into sources/, if it is not there

HERE = Path(__file__).resolve().parent
PDF = HERE / 'sources' / '10.1038--s41467-026-77200-0.pdf'
PAGE = 2   # 0-based: page 3 of the article
TICK_VALUES = [2, 3, 4, 5, 6]   # printed y tick labels, bottom to top
PANELS = {   # plot area (x0, y0, x1, y1) in PDF points, read from the axis lines
    '1g': (80.0, 376.0, 171.0, 468.0),
    '1i': (198.8, 376.0, 289.5, 468.0),
}
GROUPS = ['Col-0', 'not4a', 'not4b', 'not4c', 'not4ab', 'not4bc', 'not4ac', 'not4abc']
GROUPS_1I = ['Col-0', 'not4ab', 'not4b', 'not4c', 'not4ab', 'not4bc', 'not4ac', 'not4abc']  # as printed


def panel_geometry(page, box):
    x0, y0, x1, y1 = box
    yticks, xticks = [], []
    for d in page.get_drawings():
        for it in d['items']:
            if it[0] != 'l':
                continue
            p, q = it[1], it[2]
            # y tick: horizontal, ~2.9 pt long, ending on the left axis
            if abs(p.y - q.y) < 0.01 and 2.5 < abs(p.x - q.x) < 3.2 and abs(max(p.x, q.x) - x0) < 1.0 and y0 < p.y < y1:
                yticks.append(p.y)
            # x tick: vertical, ~2.9 pt long, hanging below the bottom axis
            if abs(p.x - q.x) < 0.01 and 2.5 < abs(p.y - q.y) < 3.2 and abs(min(p.y, q.y) - y1) < 1.5 and x0 < p.x < x1:
                xticks.append(p.x)
    yticks = sorted(set(round(y, 3) for y in yticks), reverse=True)   # bottom first
    xticks = sorted(set(round(x, 3) for x in xticks))
    assert len(yticks) == len(TICK_VALUES), yticks
    assert len(xticks) == 8, xticks
    c1, c0 = np.polyfit(yticks, TICK_VALUES, 1)
    return yticks, xticks, c0, c1


def dots(page, box):
    x0, y0, x1, y1 = box
    out = set()
    for d in page.get_drawings():
        r = d['rect']
        if d.get('fill') is None or abs(d['fill'][0] - 0.839) > 0.01:
            continue
        if not (1.5 < r.width < 2.0 and 1.5 < r.height < 2.0):
            continue
        cx, cy = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
        if x0 < cx < x1 and y0 < cy < y1:
            out.add((round(cx, 4), round(cy, 4)))
    return sorted(out)


def main():
    page = fitz.open(PDF)[PAGE]
    rows = []
    for panel, box in PANELS.items():
        yticks, xticks, c0, c1 = panel_geometry(page, box)
        names = GROUPS if panel == '1g' else GROUPS_1I
        for cx, cy in dots(page, box):
            g = int(np.argmin([abs(cx - t) for t in xticks]))
            rows.append({'panel': panel, 'group_index': g, 'group': names[g], 'x_pt': cx, 'y_pt': cy,
                         'value_cm': round(c0 + c1 * cy, 5)})
        print(f'Fig. {panel}: {sum(r["panel"] == panel for r in rows)} dots; y ticks at {yticks} pt = '
              f'{TICK_VALUES} cm ({-1 / c1:.3f} pt per cm); group ticks at {xticks}')
    with open(HERE / 'figure1_points.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f'wrote figure1_points.csv ({len(rows)} dots)')


if __name__ == '__main__':
    main()
