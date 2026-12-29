"""Draw the Source Data values of Fig. 1g and 1i on the published panels.

Reads sources/10.1038--s41467-026-77200-0.pdf (page 3), figure1_source_data.csv, compare.csv
(from replay.py) and figure_comparison.csv (from checks.py). Writes overlays/figure_1g_overlay.png
and overlays/figure_1i_overlay.png: left, the panel as published; right, the same crop with a short
horizontal dash at the height of every file value, across its group's column (the horizontal
position of a dot within a violin is not in the file). Red: cells replay.py reproduces; blue:
the file's other values. The y calibration is the panel's own tick marks (see
extract_figure_points.py); nothing is fitted to the data.

Run with --ticks to draw a mark at each labelled tick value instead (calibration check).
"""

import csv
import sys
from pathlib import Path

import fitz  # PyMuPDF
import matplotlib
import numpy as np

matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402

from extract_figure_points import PAGE, PANELS, PDF, TICK_VALUES, panel_geometry  # noqa: E402

import fetch_sources

fetch_sources.fetch()   # downloads what this script reads into sources/, if it is not there

HERE = Path(__file__).resolve().parent
ZOOM = 6   # pixels per PDF point
CROPS = {'1g': fitz.Rect(56, 366, 173, 492), '1i': fitz.Rect(175, 366, 292, 492)}
LETTERS = {'1g': 'FGHIJKLM', '1i': 'OPQRSTUV'}
CHECK_TICKS = '--ticks' in sys.argv

src = list(csv.DictReader(open(HERE / 'figure1_source_data.csv', encoding='utf-8')))
cols = {k.rsplit('_', 1)[1]: k for k in src[0] if k != 'sheet_row'}
cmp_rows = {r['cell']: r for r in csv.DictReader(open(HERE / 'compare.csv', encoding='utf-8'))}
reproduced = {c for c, r in cmp_rows.items() if not r['recipe'].startswith('not reproduced')}
figcmp = {r['panel']: r for r in csv.DictReader(open(HERE / 'figure_comparison.csv', encoding='utf-8'))}
page = fitz.open(PDF)[PAGE]
(HERE / 'overlays').mkdir(exist_ok=True)

for panel, crop in CROPS.items():
    yticks, xticks, c0, c1 = panel_geometry(page, PANELS[panel])

    def to_px(x_pt, y_pt):
        return (x_pt - crop.x0) * ZOOM, (y_pt - crop.y0) * ZOOM

    def y_of(value):   # cm -> PDF y, inverse of the tick calibration value = c0 + c1 * y
        return (value - c0) / c1

    pix = page.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=crop)
    img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)[:, :, :3]
    fig, axes = plt.subplots(1, 2, figsize=(2 * pix.width / 150 + 0.4, pix.height / 150 + 1.3), dpi=150)
    for ax in axes:
        ax.imshow(img)
        ax.set_axis_off()
    axes[0].set_title('published', fontsize=9)
    ax = axes[1]
    half = 2.9   # half-width of a dash in PDF points (groups are 10.8 pt apart)
    seeds = set()
    for gi, letter in enumerate(LETTERS[panel]):
        x = xticks[gi]
        for r in src:
            v = r[cols[letter]]
            if v == '':
                continue
            cell = f'{letter}{r["sheet_row"]}'
            red = cell in reproduced
            if red:
                seeds.add(int(cmp_rows[cell]['seed']))
            (xa, ya), (xb, _) = to_px(x - half, y_of(float(v))), to_px(x + half, 0)
            ax.plot([xa, xb], [ya, ya], color='#d62728' if red else '#1f77b4', lw=0.6,
                    alpha=0.9 if red else 0.75, solid_capstyle='butt')
    if CHECK_TICKS:
        for t in TICK_VALUES:
            (xa, ya), (xb, _) = to_px(PANELS[panel][0] - 4, y_of(t)), to_px(PANELS[panel][0] + 4, 0)
            ax.plot([xa, xb], [ya, ya], color='magenta', lw=0.8)
    ax.plot([], [], color='#d62728', lw=1.5, label='file value reproduced by replay.py')
    ax.plot([], [], color='#1f77b4', lw=1.5, label="file's other values")
    ax.legend(loc='lower center', bbox_to_anchor=(0.5, -0.13), fontsize=7, ncol=2, frameon=False)
    ax.set_title('with the Source Data values drawn on top', fontsize=9)
    fc = figcmp[f'Fig. {panel}']
    fig.suptitle(f'Fig. {panel}: {fc["file_values_with_a_point"]} of {fc["plotted_points"]} plotted points equal a '
                 f'Source Data value (\u00b1{fc["tolerance_cm"]} cm);\n{fc["reproduced_cells"]} of them '
                 f'reproduced by NumPy seeds {", ".join(map(str, sorted(seeds)))} (red)', fontsize=9)
    fig.tight_layout(rect=(0, 0.02, 1, 0.97))
    out = HERE / 'overlays' / (f'figure_{panel}_ticks_check.png' if CHECK_TICKS else f'figure_{panel}_overlay.png')
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print(f'wrote {out.relative_to(HERE)}')
