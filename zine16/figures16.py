"""Figures for the 16-page A5 booklet, each drawn at its printed size so that no line
is thinner than about 0.1 mm (safe for copier and risograph).

    python3 zine16/figures16.py      (after `make`)
"""
import os
import sys

import numpy as np
import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from labyrinth import draw, instruments, sentiment, variants, walk   # noqa: E402
from labyrinth.build import load_book                                 # noqa: E402

OUT = os.path.join(ROOT, "build", "zine16")
os.makedirs(OUT, exist_ok=True)
SLUGS = ["the-trial", "bartleby", "yellow-wallpaper", "heart-of-darkness", "pride-and-prejudice"]
LIVE_W, LIVE_H = 121.5, 172.0            # live area of an A5 page (12 mm margins, 15 mm spine)
CELL_W, CELL_H = 58.0, 54.0              # a cell in the five-book grids

for slug in SLUGS:
    book = load_book(yaml.safe_load(open(os.path.join(ROOT, "books", f"{slug}.yaml"))))
    paths = {rule: variants.build(book, rule) for rule in ("quarter", "graded", "rolling")}
    if slug == "the-trial":
        draw.draw_path(paths["quarter"].vertices2d(), os.path.join(OUT, "trial-right.pdf"), LIVE_W, LIVE_H, line_mm=0.12)
        draw.draw_path(paths["graded"].vertices2d(), os.path.join(OUT, "trial-graded.pdf"), LIVE_W, LIVE_H, line_mm=0.12)
        draw.draw_path(paths["rolling"].vertices2d(), os.path.join(OUT, "trial-rolling.pdf"), LIVE_W, LIVE_H, line_mm=0.12)
    draw.draw_path(paths["quarter"].vertices2d(), os.path.join(OUT, f"right-{slug}.pdf"), CELL_W, CELL_H, line_mm=0.1)
    draw.draw_path(paths["graded"].vertices2d(), os.path.join(OUT, f"graded-{slug}.pdf"), CELL_W, CELL_H, line_mm=0.1)
    instruments.echoes(book, os.path.join(OUT, f"echo-{slug}.pdf"), wmm=LIVE_W, hmm=24, lw=0.1)
    instruments.pronoun_walk(book, os.path.join(OUT, f"pron-{slug}.pdf"), CELL_W, CELL_H, line_mm=0.12)
    instruments.clock(book, os.path.join(OUT, f"clock-{slug}.pdf"), size=52)
    instruments.loom(book, os.path.join(OUT, f"loom-{slug}.pdf"), wmm=21, hmm=148, rows=110, top=10)
    print("figures16:", slug)
