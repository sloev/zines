"""Figures for Labyrinthography, Issue #1 (32 A5 pages), each drawn at its printed size
so that no line is thinner than about 0.1 mm (the shafts taper to 0.1 mm in the distance).

    python3 zines/labyrinthography/issue-01/figures.py          (after `make` and `python3 zines/labyrinthography/issue-00/figures.py`)
    python3 zines/labyrinthography/issue-01/figures.py letters  (also re-render the standing letters, slow)
"""
import os
import sys

import numpy as np
import yaml
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, ROOT)
from labyrinth import draw, instruments, letters, sentiment, variants, walk   # noqa: E402
from labyrinth.build import load_book                                          # noqa: E402

OUT = os.path.join(ROOT, "build", "zines", "labyrinthography", "issue-01")
os.makedirs(OUT, exist_ok=True)
SLUGS = ["the-trial", "bartleby", "yellow-wallpaper", "heart-of-darkness", "pride-and-prejudice"]
LIVE_W, LIVE_H = 121.5, 160.0        # live area of a page (12 mm margins, 15 mm spine), less kicker and caption
CELL_W, CELL_H = 58.0, 48.0          # one cell of a 2 x 3 grid
ATLAS = 26.0                          # one cell of the 5 x 4 atlas
FACE = 21.0                           # one cell of the five-faces table
SHAFT_W, SHAFT_H = 22.0, 40.0         # one shaft in a row of five
LW = 0.1


def path_of(o, name):
    return os.path.join(OUT, name)


def plain_walk(book, drop=()):
    S = book.sentences
    names = sentiment.book_names([s.text for s in S]) | set(drop)
    sc = np.array([sentiment.score_text(s.text, names) for s in S], float)
    t = np.array([sentiment.turn(x) for x in sc])
    n = np.array([len(s.words) for s in S])
    return n, t, sc


books = {}
for slug in SLUGS:
    books[slug] = load_book(yaml.safe_load(open(os.path.join(ROOT, "books", f"{slug}.yaml"))))

# one scale for all five 'true size' drawings: the largest fills its cell
walks = {s: walk.walk2d(*plain_walk(b)) for s, b in books.items()}
ext = max(max(np.ptp(w.vertices()[:, 0]), np.ptp(w.vertices()[:, 1])) for w in walks.values())

for slug, book in books.items():
    o = lambda name: os.path.join(OUT, name)                             # noqa: E731
    paths = {rule: variants.build(book, rule) for rule in ("quarter", "graded", "rolling")}
    if slug == "the-trial":
        for rule, name in (("quarter", "right"), ("graded", "graded"), ("rolling", "rolling")):
            draw.draw_path(paths[rule].vertices2d(), o(f"trial-{name}.pdf"), LIVE_W, LIVE_H + 6, line_mm=0.12)
    # the three walks, one cell each
    for rule, name in (("quarter", "right"), ("graded", "graded"), ("rolling", "rolling")):
        draw.draw_path(paths[rule].vertices2d(), o(f"{name}-{slug}.pdf"), CELL_W, CELL_H, line_mm=LW)
        draw.draw_path(paths[rule].vertices2d(), o(f"atlas-{name}-{slug}.pdf"), ATLAS, ATLAS, line_mm=0.08)
    # shape and true scale
    v = walks[slug].vertices().astype(float)
    draw.draw_path(v, o(f"shape-{slug}.pdf"), CELL_W, CELL_H, line_mm=LW)
    draw.draw_path(v, o(f"face-shape-{slug}.pdf"), FACE, FACE, line_mm=0.08)
    c = (v.min(0) + v.max(0)) / 2
    draw.draw_path(v, o(f"scale-{slug}.pdf"), CELL_W, CELL_H, line_mm=LW, fixed=(c, ext))
    # shafts: every word, and without 'like'
    marks = list(book.chapter_starts) + [len(book.sentences)]
    n, t, _ = plain_walk(book)
    nr, tr, _ = plain_walk(book, drop=("like",))
    v3, _ = walk.walk3d(n, t)
    v3r, _ = walk.walk3d(nr, tr)
    _, vs = draw.draw_mineshaft(v3, o(f"shaft-{slug}.pdf"), SHAFT_W, SHAFT_H, elevation=14,
                                lw_near=0.3, lw_far=0.1, marks=marks)
    draw.draw_mineshaft(v3r, o(f"shaftr-{slug}.pdf"), SHAFT_W, SHAFT_H, elevation=14,
                        lw_near=0.3, lw_far=0.1, vertical_scale=vs, marks=marks)
    if slug == "the-trial":
        _, vs = draw.draw_mineshaft(v3, o("trial-shaft.pdf"), 52, 92, elevation=14, lw_near=0.4, lw_far=0.1, marks=marks)
        draw.draw_mineshaft(v3r, o("trial-shaftr.pdf"), 52, 92, elevation=14, lw_near=0.4, lw_far=0.1,
                            vertical_scale=vs, marks=marks)
        for rule in ("quarter", "graded", "rolling"):
            w3, _ = paths[rule].vertices3d()
            step = 4 if len(w3) > 20000 else 1
            w3 = w3[np.unique(np.r_[np.arange(0, len(w3), step), len(w3) - 1])]
            draw.draw_mineshaft(w3, o(f"trial-shaft-{rule}.pdf"), 36, 52, azimuth=35, elevation=24,
                                lw_near=0.3, lw_far=0.1)
    # instruments
    instruments.tree_rings(book, o(f"rings-{slug}.pdf"), size=CELL_H)
    instruments.tree_rings(book, o(f"face-rings-{slug}.pdf"), size=FACE)
    instruments.loom(book, o(f"loom-{slug}.pdf"), wmm=21, hmm=140, rows=110, top=10)
    instruments.echoes(book, o(f"echo-{slug}.pdf"), wmm=LIVE_W, hmm=21, lw=LW)
    instruments.tide(book, o(f"tide-{slug}.pdf"), wmm=LIVE_W, row_h=6.5, rows=3, gap=1.8)
    instruments.breath(book, o(f"breath-{slug}.pdf"), wmm=LIVE_W, row_h=8, rows=2, gap=1.8)
    instruments.sky(book, o(f"sky-{slug}.pdf"), wmm=LIVE_W * 0.9, cell=1.1)
    instruments.pronoun_walk(book, o(f"pron-{slug}.pdf"), CELL_W, CELL_H, line_mm=0.12)
    instruments.clock(book, o(f"clock-{slug}.pdf"), size=CELL_H)
    instruments.clock(book, o(f"face-clock-{slug}.pdf"), size=FACE)
    instruments.light_meter(book, o(f"light-{slug}.png"), wmm=LIVE_W, hmm=7)
    print("issue1:", slug, flush=True)

# standing letters: readable text comes only from the public-domain books
for slug in ("bartleby", "yellow-wallpaper", "heart-of-darkness", "pride-and-prejudice"):
    src = os.path.join(ROOT, "build", "zines", "labyrinthography", "issue-00", f"letters-{slug}.png")
    im = Image.open(src)
    w, h = im.size
    im.crop(((w - h) // 2, 0, (w - h) // 2 + h, h)).save(os.path.join(OUT, f"letters-sq-{slug}.png"))

if "letters" in sys.argv[1:]:
    book = books["pride-and-prejudice"]
    for rule in ("quarter", "graded", "rolling"):
        p = variants.build(book, rule)
        ps = p.with_lengths(letters.set_widths(p.text, add_space=(rule == "rolling")))
        views = ("high", "stand") if rule == "quarter" else ("high",)
        for view in views:
            letters.render(ps, os.path.join(OUT, f"pp-{rule}-{view}.png"), view, W=1800, H=1150,
                           scene_radius=60 if rule != "rolling" else 45, width_in=LIVE_W / 25.4)
            print("letters:", rule, view, flush=True)


# ---------------------------------------------------------------- first steps, as a numbered diagram
book = books["pride-and-prejudice"]
n, t, sc = plain_walk(book)
S = book.sentences
K, best = 7, None
for a in range(0, len(S) - K):
    tt = t[a:a + K]
    if (tt != 0).sum() < 5 or n[a:a + K].max() > 9 or n[a:a + K].min() < 3:
        continue
    vv = walk.walk2d(n[a:a + K], tt).vertices()
    e = (vv.max(0) - vv.min(0)).max()
    if best is None or e < best[0]:
        best = (e, a)
a = best[1]
v = walk.walk2d(n[a:a + K], t[a:a + K]).vertices().astype(float)
v -= v.min(0)
unit = min(70 / max(v[:, 0].max(), 1), 46 / max(v[:, 1].max(), 1))
arrow = {1: "\\textsc{left}", -1: "\\textsc{right}", 0: "\\textsc{straight}"}
with open(os.path.join(OUT, "first-steps.tex"), "w") as f:
    f.write("% generated by zines/labyrinthography/issue-01/figures.py\n")
    f.write(f"\\begin{{tikzpicture}}[x={unit:.3f}mm,y={unit:.3f}mm,line width=0.9pt,line cap=round,line join=round]\n")
    f.write("\\draw " + " -- ".join(f"({x:.2f},{y:.2f})" for x, y in v) + ";\n")
    f.write(f"\\fill ({v[0][0]:.2f},{v[0][1]:.2f}) circle (0.9mm);\n")
    c = v.mean(0)
    for k in range(K):
        (x0, y0), (x1, y1) = v[k], v[k + 1]
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        dx, dy = x1 - x0, y1 - y0
        nx, ny = (-dy, dx) if abs(dx) + abs(dy) else (0, 1)
        if (mx + nx * 0.01 - c[0]) * nx + (my + ny * 0.01 - c[1]) * ny < 0:
            nx, ny = -nx, -ny
        L = (nx ** 2 + ny ** 2) ** 0.5 or 1
        f.write(f"\\node[font=\\monofont\\fontsize{{7}}{{8}}\\selectfont] at ({mx:.2f},{my:.2f}) "
                f"[shift={{({nx / L * 3.2:.2f}mm,{ny / L * 3.2:.2f}mm)}}] {{{k + 1}}};\n")
    f.write("\\end{tikzpicture}\n")
with open(os.path.join(OUT, "first-steps-list.tex"), "w") as f:
    for k in range(K):
        txt = S[a + k].text.replace("_", "").replace("“", "``").replace("”", "''").replace("’", "'").replace("‘", "`")
        f.write(f"\\step{{{k + 1}}}{{{arrow[int(np.sign(t[a + k]))]}}}{{{txt}}}\n")
    f.write(f"\\gdef\\stepch{{{S[a].chapter + 1}}}\n")
