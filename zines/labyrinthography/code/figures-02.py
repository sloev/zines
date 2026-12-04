"""Figures and data-driven layout for Labyrinthography, issue 02: five Gothic doubles.

    python3 figures-02.py            (after `make engine`)
    python3 figures-02.py letters    (also render the standing letters, slow)

The analysis decides the layout, by rules written down in the colophon:
  - books appear everywhere in order of their lean, coldest first;
  - the book whose moods linger most (largest z of 'recoil' against shuffles) is featured;
  - every instrument page leads with its most extreme book, drawn large, the others ranked after it;
  - instrument pages come in order of contrast: where the five differ most, first;
  - the centre spread shows all five walks at one scale, smallest to largest;
  - the back cover is the vocabulary record of the richest vocabulary.
Everything goes to build/issue-02/: figures, and .tex snippets that issue-02.tex inputs.
"""
import json
import os
import re
import sys

import numpy as np
import yaml

ROOT = os.path.dirname(os.path.abspath(__file__))   # the code/ folder
sys.path.insert(0, ROOT)
from labyrinth import draw, instruments, letters, sentiment, variants, walk   # noqa: E402
from labyrinth.build import load_book                                          # noqa: E402

OUT = os.path.join(ROOT, "build", "issue-02")
CMP = os.path.join(ROOT, "build", "compare-02")
os.makedirs(OUT, exist_ok=True)
SLUGS = ["frankenstein", "jekyll-and-hyde", "dorian-gray", "dracula", "turn-of-the-screw"]
LIVE_W = 121.5
CELL_W, CELL_H = 58.0, 48.0
SMALL = 27.5                       # four small cells in a row under a hero
LW = 0.1


def o(name):
    return os.path.join(OUT, name)


def numbers(path):
    """\\lab values of a numbers.tex as strings."""
    d = {}
    for line in open(path, encoding="utf-8"):
        m = re.match(r"\\expandafter\\def\\csname lab@(.+?)\\endcsname\{(.*)\}\s*$", line)
        if m:
            d[m.group(1)] = m.group(2)
    return d


def num(s):
    s = s.replace("\\,", "").replace("−", "-").replace("–", "-")
    return float(re.findall(r"-?\d+(?:\.\d+)?", s)[0])


def tex(s):
    s = s.replace("\\", "\\textbackslash{}")
    for a, b in (("&", "\\&"), ("%", "\\%"), ("$", "\\$"), ("#", "\\#"), ("_", ""), ("{", "\\{"), ("}", "\\}"),
                 ("“", "``"), ("”", "''"), ("‘", "`"), ("’", "'")):
        s = s.replace(a, b)
    return s


def plain_walk(book, drop=()):
    S = book.sentences
    names = sentiment.book_names([s.text for s in S]) | set(drop)
    sc = np.array([sentiment.score_text(s.text, names) for s in S], float)
    t = np.array([sentiment.turn(x) for x in sc])
    n = np.array([len(s.words) for s in S])
    return n, t, sc


# ------------------------------------------------------------------ data
cfg = {s: yaml.safe_load(open(os.path.join(ROOT, "books", f"{s}.yaml"))) for s in SLUGS}
books = {s: load_book(cfg[s]) for s in SLUGS}
C = numbers(os.path.join(CMP, "numbers.tex"))
B = {s: numbers(os.path.join(ROOT, "build", s, "numbers.tex")) for s in SLUGS}
J = {s: json.load(open(os.path.join(CMP, f"{s}.json"))) for s in SLUGS}
val = lambda s, k: num(C[f"c-{s}-{k}"])                                   # noqa: E731
title = {s: cfg[s]["title"] for s in SLUGS}
short = {"frankenstein": "Frankenstein", "jekyll-and-hyde": "Jekyll and Hyde", "dorian-gray": "Dorian Gray",
         "dracula": "Dracula", "turn-of-the-screw": "The Turn of the Screw"}
em = lambda s: f"\\emph{{{tex(short[s])}}}"                               # noqa: E731

# order: lean per sentence (warm share minus cold share), coldest first
lean = {s: val(s, "net") / val(s, "sentences") for s in SLUGS}
ORDER = sorted(SLUGS, key=lambda s: lean[s])
# featured: the moods that linger most
zrec = {s: val(s, "z-recoil") for s in SLUGS}
FEAT = max(SLUGS, key=lambda s: zrec[s])
# back cover: the richest vocabulary
RICH = max(SLUGS, key=lambda s: val(s, "types-6k"))
print("order", ORDER, "| featured", FEAT, zrec[FEAT], "| richest", RICH, flush=True)

# ------------------------------------------------------------------ figures for every book
walks = {s: walk.walk2d(*plain_walk(books[s])) for s in SLUGS}
for s in SLUGS:
    if os.path.exists(o(f"face-shape-{s}.pdf")) and "redraw" not in sys.argv[1:]:
        continue                     # already drawn; `python3 figures-02.py redraw` draws again
    book = books[s]
    paths = {rule: variants.build(book, rule) for rule in ("quarter", "graded", "rolling")}
    for rule, name in (("quarter", "right"), ("graded", "graded"), ("rolling", "rolling")):
        draw.draw_path(paths[rule].vertices2d(), o(f"{name}-{s}.pdf"), CELL_W, CELL_H, line_mm=LW)
        draw.draw_path(paths[rule].vertices2d(), o(f"atlas-{name}-{s}.pdf"), 24, 24, line_mm=0.08)
        if s == FEAT:
            draw.draw_path(paths[rule].vertices2d(), o(f"feat-{name}.pdf"), LIVE_W, 160, line_mm=0.12)
    v = walks[s].vertices().astype(float)
    draw.draw_path(v, o(f"shape-{s}.pdf"), CELL_W, CELL_H, line_mm=LW)
    # shafts
    marks = list(book.chapter_starts) + [len(book.sentences)]
    n, t, _ = plain_walk(book)
    nr, tr, _ = plain_walk(book, drop=("like",))
    v3, _ = walk.walk3d(n, t)
    v3r, _ = walk.walk3d(nr, tr)
    _, vs = draw.draw_mineshaft(v3, o(f"shaft-{s}.pdf"), 22, 40, elevation=14, lw_near=0.3, lw_far=0.1, marks=marks)
    draw.draw_mineshaft(v3r, o(f"shaftr-{s}.pdf"), 22, 40, elevation=14, lw_near=0.3, lw_far=0.1,
                        vertical_scale=vs, marks=marks)
    if s == FEAT:
        _, vs = draw.draw_mineshaft(v3, o("feat-shaft.pdf"), 52, 92, elevation=14, lw_near=0.4, lw_far=0.1, marks=marks)
        draw.draw_mineshaft(v3r, o("feat-shaftr.pdf"), 52, 92, elevation=14, lw_near=0.4, lw_far=0.1,
                            vertical_scale=vs, marks=marks)
        for rule in ("quarter", "graded", "rolling"):
            w3, _ = paths[rule].vertices3d()
            step = 4 if len(w3) > 20000 else 1
            w3 = w3[np.unique(np.r_[np.arange(0, len(w3), step), len(w3) - 1])]
            draw.draw_mineshaft(w3, o(f"feat-shaft-{rule}.pdf"), 36, 52, azimuth=35, elevation=24,
                                lw_near=0.3, lw_far=0.1)
    # instruments: a hero size and a small size of each
    instruments.tree_rings(book, o(f"rings-hero-{s}.pdf"), size=92)
    instruments.tree_rings(book, o(f"rings-{s}.pdf"), size=SMALL)
    instruments.loom(book, o(f"loom-hero-{s}.pdf"), wmm=40, hmm=140, rows=110, top=10)
    instruments.loom(book, o(f"loom-{s}.pdf"), wmm=17, hmm=140, rows=110, top=8)
    instruments.pronoun_walk(book, o(f"pron-hero-{s}.pdf"), LIVE_W, 92, line_mm=0.14)
    instruments.pronoun_walk(book, o(f"pron-{s}.pdf"), SMALL, SMALL, line_mm=0.1)
    instruments.clock(book, o(f"clock-hero-{s}.pdf"), size=92)
    instruments.clock(book, o(f"clock-{s}.pdf"), size=SMALL)
    instruments.echoes(book, o(f"echo-hero-{s}.pdf"), wmm=LIVE_W, hmm=40, lw=0.12)
    instruments.echoes(book, o(f"echo-{s}.pdf"), wmm=LIVE_W, hmm=16, lw=LW)
    instruments.tide(book, o(f"tide-hero-{s}.pdf"), wmm=LIVE_W, row_h=11, rows=3, gap=2)
    instruments.tide(book, o(f"tide-{s}.pdf"), wmm=LIVE_W, row_h=5, rows=3, gap=1.5)
    instruments.breath(book, o(f"breath-hero-{s}.pdf"), wmm=LIVE_W, row_h=14, rows=3, gap=2)
    instruments.breath(book, o(f"breath-{s}.pdf"), wmm=LIVE_W, row_h=7, rows=2, gap=1.5)
    nS = len(book.sentences)
    instruments.sky(book, o(f"sky-hero-{s}.pdf"), wmm=LIVE_W, cell=max(0.8, (LIVE_W * 55 / nS) ** 0.5))
    instruments.sky(book, o(f"sky-{s}.pdf"), wmm=LIVE_W, cell=max(0.45, (LIVE_W * 13 / nS) ** 0.5))
    instruments.light_meter(book, o(f"light-hero-{s}.png"), wmm=LIVE_W, hmm=40, rows=int(1200 * 40 / LIVE_W))
    instruments.light_meter(book, o(f"light-{s}.png"), wmm=LIVE_W, hmm=15, rows=int(1200 * 15 / LIVE_W))
    instruments.tree_rings(book, o(f"face-rings-{s}.pdf"), size=21)
    instruments.clock(book, o(f"face-clock-{s}.pdf"), size=21)
    draw.draw_path(v, o(f"face-shape-{s}.pdf"), 21, 21, line_mm=0.08)
    print("issue-02:", s, flush=True)

# ------------------------------------------------------------------ the centre spread: five walks at one scale
from labyrinth.draw import Fit, _surface, _polyline   # noqa: E402

by_size = sorted(SLUGS, key=lambda s: np.ptp(walks[s].vertices(), axis=0).max())
ext = {s: np.ptp(walks[s].vertices().astype(float), axis=0) + 1 for s in SLUGS}
PANO_AVAIL, LABEL_H, GAP = 150.0, 6.0, 6.0


def page_rows(group, sc):
    """Best split of one page's books (in size order) into one or two rows at scale sc: rows or None."""
    options = [[group]] + [[group[:m], group[m:]] for m in range(1, len(group))]
    for rows in options:
        wide = all(sum(ext[s][0] * sc for s in r) + GAP * (len(r) - 1) <= LIVE_W - 2 for r in rows)
        tall = sum(max(ext[s][1] for s in r) * sc + LABEL_H for r in rows) + GAP * (len(rows) - 1) <= PANO_AVAIL
        if wide and tall:
            return rows
    return None


best = None
for k in range(1, 5):
    for scale in np.linspace(0.6, 0.005, 1200):
        rl, rr = page_rows(by_size[:k], scale), page_rows(by_size[k:], scale)
        if rl and rr:
            if best is None or scale > best[0]:
                best = (scale, k, rl, rr)
            break
scale, k, rows_l, rows_r = best
for side, rows in (("left", rows_l), ("right", rows_r)):
    heights = [max(ext[s][1] for s in r) * scale for r in rows]
    total = sum(heights) + LABEL_H * len(rows) + GAP * (len(rows) - 1)
    surf, ctx = _surface(o(f"pano-{side}.pdf"), LIVE_W, total)
    y0 = 0.0
    with open(o(f"pano-{side}.tex"), "w") as f:
        for r, rh in zip(rows, heights):
            widths = [ext[s][0] * scale for s in r]
            gap = (LIVE_W - sum(widths)) / (len(r) + 1)
            x = gap
            for s, w in zip(r, widths):
                v = walks[s].vertices().astype(float)
                h = ext[s][1] * scale
                fit = Fit(v[:, 0].min() - 0.5, v[:, 1].min() - 0.5, v[:, 0].max() + 0.5, v[:, 1].max() + 0.5,
                          x, y0 + rh - h, w, h)
                ctx.set_line_width(LW)
                _polyline(ctx, [fit(a, b) for a, b in v])
                ctx.stroke()
                f.write(f"\\node[anchor=north,font=\\monofont\\fontsize{{5.8}}{{7}}\\selectfont] at ({x + w / 2:.1f},"
                        f"{-(y0 + rh + 1.5):.1f}) {{{tex(short[s]).upper()}}};\n")
                x += w + gap
            y0 += rh + LABEL_H + GAP
    surf.finish()
mm_per_k = scale * 1000
print("panorama: scale", scale, "split", rows_l, rows_r, flush=True)

# ------------------------------------------------------------------ standing letters (slow)
if "letters" in sys.argv[1:]:
    for s in SLUGS:
        p = variants.build(books[s], "quarter")
        ps = p.with_lengths(letters.set_widths(p.text))
        letters.render(ps, o(f"letters-{s}.png"), "high", W=1800, H=1150, scene_radius=60, width_in=LIVE_W / 25.4)
        print("letters:", s, flush=True)
    p = variants.build(books[FEAT], "graded")
    ps = p.with_lengths(letters.set_widths(p.text))
    letters.render(ps, o("letters-feat-graded.png"), "high", W=1800, H=1150, scene_radius=60, width_in=LIVE_W / 25.4)

# ------------------------------------------------------------------ first steps in the featured book
book = books[FEAT]
n, t, sc = plain_walk(book)
S = book.sentences
K, best = 7, None
for a in range(0, len(S) - K):
    tt = t[a:a + K]
    if (tt != 0).sum() < 5 or n[a:a + K].max() > 24 or n[a:a + K].min() < 4 or sum(n[a:a + K]) > 110:
        continue
    vv = walk.walk2d(n[a:a + K], tt).vertices()
    e = (vv.max(0) - vv.min(0)).max()
    if best is None or e < best[0]:
        best = (e, a)
a = best[1]
v = walk.walk2d(n[a:a + K], t[a:a + K]).vertices().astype(float)
v -= v.min(0)
unit = min(52 / max(v[:, 0].max(), 1), 46 / max(v[:, 1].max(), 1))
word = {1: "\\textsc{left}", -1: "\\textsc{right}", 0: "\\textsc{straight}"}
with open(o("first-steps.tex"), "w") as f:
    f.write(f"\\begin{{tikzpicture}}[x={unit:.3f}mm,y={unit:.3f}mm,line width=0.9pt,line cap=round,line join=round]\n")
    f.write("\\draw " + " -- ".join(f"({x:.2f},{y:.2f})" for x, y in v) + ";\n")
    f.write(f"\\fill ({v[0][0]:.2f},{v[0][1]:.2f}) circle (0.9mm);\n")
    c = v.mean(0)
    for i in range(K):
        (x0, y0), (x1, y1) = v[i], v[i + 1]
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        nx, ny = -(y1 - y0), x1 - x0
        if (mx - c[0]) * nx + (my - c[1]) * ny < 0:
            nx, ny = -nx, -ny
        L = (nx ** 2 + ny ** 2) ** 0.5 or 1
        f.write(f"\\node[font=\\monofont\\fontsize{{7}}{{8}}\\selectfont] at ({mx:.2f},{my:.2f}) "
                f"[shift={{({nx / L * 3.2:.2f}mm,{ny / L * 3.2:.2f}mm)}}] {{{i + 1}}};\n")
    f.write("\\end{tikzpicture}\n")
with open(o("first-steps-list.tex"), "w") as f:
    for i in range(K):
        f.write(f"\\step{{{i + 1}}}{{{word[int(np.sign(t[a + i]))]}}}{{{tex(S[a + i].text)}}}\n")
FS = dict(start=a + 1, chapter=S[a].chapter + 1, turns=[int(np.sign(x)) for x in t[a:a + K]],
          texts=[S[a + i].text for i in range(K)])

# ------------------------------------------------------------------ instrument pages, each led by its extreme
def cast_lead(s):
    lm = J[s]["loom"]
    top = max(lm["presence"], key=lm["presence"].get)
    return top, 100 * lm["presence"][top]


def dark_share(s):
    l, d = val(s, "light"), val(s, "dark")
    return 100 * d / max(l + d, 1)


INSTR = {
    "vocab": dict(title="Vocabulary records", metric=lambda s: val(s, "types-6k"), unit="words in 6,000",
                  kind="disc",
                  cap=lambda h, l: (f"The dictionary as a record groove: commonest words at the centre, rarest at the rim; every "
                                    f"black dot is a word the book uses. In any 6,000 running words {em(h)} uses "
                                    f"{val(h, 'types-6k'):,.0f} different words, the most of the five; {em(l)} "
                                    f"{val(l, 'types-6k'):,.0f}. Rarest in {em(h)}: {C[f'c-{h}-rarest']}.")),
    "rings": dict(title="Tree rings", metric=lambda s: val(s, "wordlen"), unit="letters a word", kind="cell",
                  cap=lambda h, l: (f"Each chapter a ring, each sentence a grain as long as its words. {em(h)} has the longest "
                                    f"words, {C[f'c-{h}-wordlen']} letters on average; {em(l)} the shortest, "
                                    f"{C[f'c-{l}-wordlen']}.")),
    "loom": dict(title="The loom", metric=lambda s: cast_lead(s)[1], unit="\\% lead", kind="loom",
                 cap=lambda h, l: (f"The names a book uses most are threads; a black stitch wherever a name appears. "
                                   f"{tex(cast_lead(h)[0])} is in {cast_lead(h)[1]:.0f}\\,\\% of {em(h)}'s stretches, the most "
                                   f"constant presence of the five; {tex(cast_lead(l)[0])}, {em(l)}'s most present name, "
                                   f"in {cast_lead(l)[1]:.0f}\\,\\%.")),
    "echo": dict(title="Echoes", metric=lambda s: val(s, "echo-far"), unit="\\% far", kind="strip", ext="pdf",
                 cap=lambda h, l: (f"Each recurring word is one arch, spanning the longest time the book forgets it. In "
                                   f"{em(h)} {C[f'c-{h}-echo-far']}\\,\\% of the arches reach across more than a quarter "
                                   f"of the book, the most of the five; in {em(l)}, {C[f'c-{l}-echo-far']}\\,\\%. Longest "
                                   f"in {em(h)}: {C[f'c-{h}-echo-longest']}.")),
    "tide": dict(title="Tides of speech", metric=lambda s: val(s, "speech"), unit="\\% spoken", kind="strip", ext="pdf",
                 cap=lambda h, l: (f"The share of words inside quotation marks, read along each book in three rows. "
                                   f"{em(h)} is the most spoken, {C[f'c-{h}-speech']}\\,\\%; {em(l)} the least, "
                                   f"{C[f'c-{l}-speech']}\\,\\%.")),
    "breath": dict(title="Breath", metric=lambda s: val(s, "longbreath"), unit="\\% long", kind="strip", ext="pdf",
                   cap=lambda h, l: (f"Every clause, from one comma, dash or full stop to the next, is a stroke as tall as "
                                     f"it is long. {em(h)} holds its breath longest: {C[f'c-{h}-longbreath']}\\,\\% of its "
                                     f"clauses run to twenty words or more; {em(l)}, {C[f'c-{l}-longbreath']}\\,\\%.")),
    "sky": dict(title="The punctuation sky", metric=lambda s: val(s, "exclaim"), unit="\\% exclaim", kind="strip", ext="pdf",
                cap=lambda h, l: (f"One star per sentence: a dot for a full stop, a ring for a question, a bar for an "
                                  f"exclamation. {em(h)} cries out most, in {C[f'c-{h}-exclaim']}\\,\\% of its sentences; "
                                  f"{em(l)} in {C[f'c-{l}-exclaim']}\\,\\%. "
                                  f"{em(max(SLUGS, key=lambda s: val(s, 'questions')))} asks most "
                                  f"({C['c-' + max(SLUGS, key=lambda s: val(s, 'questions')) + '-questions']}\\,\\%).")),
    "pron": dict(title="The pronoun walk", metric=lambda s: val(s, "pr-I"), unit="\\% I", kind="cell",
                 cap=lambda h, l: (f"A second walk, steered by person: \\emph{{I}} north, \\emph{{you}} south, \\emph{{he}} "
                                   f"east, \\emph{{she}} west. {em(h)} says \\emph{{I}} most ({C[f'c-{h}-pr-I']}\\,\\% of its "
                                   f"pronouns) and heads {C[f'c-{h}-heading']}; {em(l)} says it least "
                                   f"({C[f'c-{l}-pr-I']}\\,\\%) and heads {C[f'c-{l}-heading']}.")),
    "clock": dict(title="The clock", metric=lambda s: val(s, "night"), unit="\\% night", kind="cell",
                  cap=lambda h, l: (f"Every time of day a book names, on a 24-hour dial with midnight at the top; further out "
                                    f"is later in the book. {em(h)} is the most nocturnal: {C[f'c-{h}-night']}\\,\\% of its "
                                    f"times are night, averaging {C[f'c-{h}-hour']}. {em(l)}: {C[f'c-{l}-night']}\\,\\%.")),
    "light": dict(title="The light meter", metric=dark_share, unit="\\% dark", kind="strip", ext="png",
                  cap=lambda h, l: (f"Light words (\\emph{{sun, lamp, candle, white}}) against dark ones (\\emph{{shadow, "
                                    f"fog, night, black}}): white where a book is bright, black where it is dark. {em(h)} is "
                                    f"the darkest, {C[f'c-{h}-dark']} dark words to {C[f'c-{h}-light']} light; {em(l)} the "
                                    f"lightest, {C[f'c-{l}-dark']} to {C[f'c-{l}-light']}.")),
}
contrast = {}
for key, d in INSTR.items():
    m = {s: d["metric"](s) for s in SLUGS}
    contrast[key] = max(m.values()) / max(min(m.values()), 0.1)
    d["rank"] = sorted(SLUGS, key=lambda s: -m[s])
    d["values"] = m
PAGES = sorted(INSTR, key=lambda k: -contrast[k])
print("instrument order", [(k, round(contrast[k], 2)) for k in PAGES], flush=True)


def fmtv(x):
    return f"{x:,.0f}" if x >= 100 else (f"{x:.1f}" if x < 10 else f"{x:.0f}")


with open(o("instruments.tex"), "w") as f:
    for key in PAGES:
        d = INSTR[key]
        hero, rest = d["rank"][0], d["rank"][1:]
        low = d["rank"][-1]
        lab = lambda s: f"{tex(short[s])}: {fmtv(d['values'][s])} {d['unit']}"     # noqa: E731
        f.write(f"\\zpage{{{d['title']} \\quad / \\quad led by {tex(short[hero])}}}{{%\n")
        if d["kind"] == "strip":
            ext = d["ext"]
            f.write(f"\\noindent\\mono{{{lab(hero)}}}\\par\\vspace{{0.8mm}}\\noindent\\includegraphics[width=\\textwidth]"
                    f"{{\\idir {key}-hero-{hero}.{ext}}}\\par\\vspace{{4mm}}\n")
            for s in rest:
                f.write(f"\\noindent\\mono{{{lab(s)}}}\\par\\vspace{{0.6mm}}\\noindent\\includegraphics[width=\\textwidth]"
                        f"{{\\idir {key}-{s}.{ext}}}\\par\\vspace{{2.2mm}}\n")
        elif d["kind"] == "loom":
            f.write(f"\\noindent\\fcell{{\\idir loom-hero-{hero}.pdf}}{{40mm}}{{{lab(hero)}}}\\hfill\n")
            f.write("\\hfill".join(f"\\fcell{{\\idir loom-{s}.pdf}}{{17mm}}{{{tex(short[s])}\\\\{fmtv(d['values'][s])}\\,\\%}}"
                                   for s in rest) + "\\par\n")
        else:
            if key == "vocab":
                f.write(f"\\begin{{center}}\\disc{{\\cdir vocab-{hero}.png}}{{96mm}}{{{lab(hero)}}}\\end{{center}}\\vspace{{1mm}}\n")
                f.write("\\noindent" + "\\hfill".join(f"\\disc{{\\cdir vocab-{s}.png}}{{{SMALL}mm}}{{{tex(short[s])}\\\\"
                                                      f"{fmtv(d['values'][s])}}}" for s in rest) + "\\par\n")
            else:
                big = "pron-hero" if key == "pron" else f"{key}-hero"
                f.write(f"\\begin{{center}}\\fcell{{\\idir {big}-{hero}.pdf}}{{{LIVE_W if key == 'pron' else 92}mm}}"
                        f"{{{lab(hero)}}}\\end{{center}}\\vspace{{1mm}}\n")
                f.write("\\noindent" + "\\hfill".join(f"\\fcell{{\\idir {key}-{s}.pdf}}{{{SMALL}mm}}{{{tex(short[s])}\\\\"
                                                      f"{fmtv(d['values'][s])}}}" for s in rest) + "\\par\n")
        f.write(f"\\zcap{{{d['cap'](hero, low)}}}\n}}\n\n")

# ------------------------------------------------------------------ who resembles whom
MEAS = [("warm \\%", "left"), ("cold \\%", "right"), ("words a sentence", "stride"), ("words a clause", "clause"),
        ("crossings a sentence", "crossings"), ("words in 6,000", "types-6k"), ("spoken \\%", "speech"),
        ("questions \\%", "questions"), ("exclamations \\%", "exclaim"), ("night \\%", "night"),
        ("\\emph{I} \\%", "pr-I"), ("\\emph{he} \\%", "pr-he"), ("\\emph{she} \\%", "pr-she")]
X = np.array([[val(s, k) for _, k in MEAS] for s in ORDER])
Z = (X - X.mean(0)) / np.where(X.std(0) > 0, X.std(0), 1)
D = np.sqrt(((Z[:, None, :] - Z[None, :, :]) ** 2).sum(-1))
pairs = [(D[i, j], ORDER[i], ORDER[j]) for i in range(5) for j in range(i + 1, 5)]
near, far = min(pairs), max(pairs)
dmax = D.max()
with open(o("resemble.tex"), "w") as f:
    f.write("\\begin{tikzpicture}[x=19mm,y=-19mm]\n")
    for i, s in enumerate(ORDER):
        f.write(f"\\node[anchor=east,font=\\monofont\\fontsize{{5.8}}{{7}}\\selectfont] at (-0.6,{i}) {{{tex(short[s]).upper()}}};\n")
        f.write(f"\\node[anchor=south west,rotate=40,font=\\monofont\\fontsize{{5.8}}{{7}}\\selectfont] at ({i - 0.2},-0.6) "
                f"{{{tex(short[s]).upper()}}};\n")
        for j in range(5):
            if i == j:
                f.write(f"\\draw[line width=0.3pt] ({j},{i}) circle (0.9mm);\n")
                continue
            r = 8.0 * (1 - D[i, j] / dmax) + 0.6
            f.write(f"\\fill ({j},{i}) circle ({r:.2f}mm);\n")
    f.write("\\end{tikzpicture}\n")
with open(o("measures.tex"), "w") as f:
    f.write(", ".join(m for m, _ in MEAS))

# ------------------------------------------------------------------ where and when in the featured book
FB = B[FEAT]
nch = len(books[FEAT].chapters)
chx = [num(FB[f"chx-{c}"]) for c in range(1, nch + 1) if f"chx-{c}" in FB]
tl_ch = [0.0] + [num(x) for x in FB["tl-chapters"].split(",")] + [1.0]


def chapter_at(x):
    return int(np.searchsorted(tl_ch, x, side="right"))


events = [(num(FB["tl-dark"]), "darkest"), (num(FB["tl-coil"]), "coil"), (num(FB["tl-cor"]), "corridor"),
          (num(FB["tl-hub"]), "hub")]
with open(o("when.tex"), "w") as f:
    f.write("\\begin{tikzpicture}[x=100mm,y=1mm,font=\\figfont\\fontsize{7}{8}\\selectfont]\n")
    f.write("\\begin{scope}[yshift=10mm]\n")
    kt = np.loadtxt(os.path.join(ROOT, "build", FEAT, "knot-time.dat"), skiprows=1, ndmin=2)
    ks = 8.0 / max(kt[:, 1].max(), 1)
    for x, y in kt:
        if y > 0:
            f.write(f"\\fill ({x - 0.0125:.4f},0) rectangle ++(0.025,{y * ks:.2f});\n")
    f.write("\\node[anchor=west] at (1.01,1) {Knot I};\n\\end{scope}\n")
    f.write("\\draw[line width=0.4pt] (0,0) -- (1,0);\n")
    for i, x in enumerate(tl_ch):
        f.write(f"\\draw[line width=0.3pt] ({x:.4f},-1) -- ({x:.4f},1);\n")
        if i < len(tl_ch) - 1 and (nch <= 12 or i % 3 == 0):
            f.write(f"\\node[anchor=north west,inner sep=1pt] at ({x:.4f},-1.2) {{{i + 1}}};\n")
    f.write("\\node[anchor=west] at (1.01,0) {chapters};\n")
    for k_, (x, name) in enumerate(sorted(events)):
        d = 8 + 6 * (k_ % 2)
        f.write(f"\\draw[line width=0.3pt] ({x:.4f},-5) -- ({x:.4f},-{d}); \\node[anchor=north] at ({x:.4f},-{d}) {{{name}}};\n")
    ri, rj = num(FB["tl-ret-i"]), num(FB["tl-ret-j"])
    f.write(f"\\draw[line width=0.3pt] ({ri:.4f},-23) to[bend right=10] node[midway,below] {{return}} ({rj:.4f},-23);\n")
    f.write(f"\\fill ({ri:.4f},-23) circle (0.5mm); \\fill ({rj:.4f},-23) circle (0.5mm);\n")
    f.write("\\end{tikzpicture}\n")
bw = min(10.5, 100 / max(len(chx), 1))
with open(o("chx.tex"), "w") as f:
    top = max(chx)
    f.write(f"\\begin{{tikzpicture}}[x={bw:.2f}mm,y={40 / top:.2f}mm,font=\\figfont\\fontsize{{6.5}}{{7.5}}\\selectfont]\n")
    for c, v_ in enumerate(chx, 1):
        f.write(f"\\fill ({c - 0.32},0) rectangle ({c + 0.32},{v_});\n")
        if len(chx) <= 12 or c % 3 == 1:
            f.write(f"\\node[anchor=north] at ({c},0) {{{c}}};\n")
    f.write(f"\\draw[line width=0.3pt] (0.5,0) -- ({len(chx) + 0.5},0);\n\\end{{tikzpicture}}\n")
most_x = int(np.argmax(chx)) + 1
least_x = int(np.argmin(chx)) + 1

# ------------------------------------------------------------------ the layout and its words, as macros
def mac(name, value):
    return f"\\def\\{name}{{{value}}}\n"


ev_ch = {name: chapter_at(x) for x, name in events}
net, netr = num(FB.get("net", C[f"c-{FEAT}-net"])), val(FEAT, "net-r")
with open(o("layout.tex"), "w") as f:
    f.write("% generated by figures-02.py: the layout the analysis chose\n")
    f.write(f"\\input{{build/{FEAT}/numbers.tex}}\n")
    for i, s in enumerate(ORDER):
        f.write(mac(f"book{'ABCDE'[i]}", s))
        f.write(mac(f"short{'ABCDE'[i]}", tex(short[s])))
    f.write(mac("feat", FEAT) + mac("featTitle", tex(title[FEAT])) + mac("featShort", tex(short[FEAT])))
    f.write(mac("featAuthor", tex(cfg[FEAT]["author"])) + mac("featYear", cfg[FEAT]["year"]))
    f.write(mac("featZ", C[f"c-{FEAT}-z-recoil"]))
    second = sorted(SLUGS, key=lambda s: -zrec[s])[1]
    f.write(mac("secondShort", tex(short[second])) + mac("secondZ", C[f"c-{second}-z-recoil"]))
    f.write(mac("rich", RICH) + mac("richShort", tex(short[RICH])))
    f.write(mac("richTypes", C[f"c-{RICH}-types"]))
    f.write(mac("coldShort", tex(short[ORDER[0]])) + mac("warmShort", tex(short[ORDER[-1]])))
    f.write(mac("smallShort", tex(short[by_size[0]])) + mac("largeShort", tex(short[by_size[-1]])))
    f.write(mac("nearA", tex(short[near[1]])) + mac("nearB", tex(short[near[2]])))
    f.write(mac("farA", tex(short[far[1]])) + mac("farB", tex(short[far[2]])))
    f.write(mac("firstInstr", INSTR[PAGES[0]]["title"]) + mac("lastInstr", INSTR[PAGES[-1]]["title"]))
    f.write(mac("stepsCh", FS["chapter"]))
    f.write(mac("mostX", most_x) + mac("mostXv", f"{max(chx):.2f}") + mac("leastX", least_x)
            + mac("leastXv", f"{min(chx):.2f}"))
    for name, c in ev_ch.items():
        f.write(mac(f"ev{name.capitalize()}", c))
    f.write(mac("shaftWord", "climbs" if net > 0 else "sinks"))
    f.write(mac("shaftWordR", ("still " if (net > 0) == (netr > 0) else "") + ("climbs" if netr > 0 else "sinks")))
    f.write(mac("warmLinger", "Warmth lingers too" if num(FB["pp-L"]) > num(FB["base-L"]) else "Warmth does not"))
    chn = [c.strip().rstrip(".").title() for c in books[FEAT].chapters]
    f.write("\\def\\chname#1{\\ifcase#1\\or " + "\\or ".join(tex(c) for c in chn) + "\\fi}\n")
    f.write(mac("lingerWord", "more" if num(FB["pp-R"]) > num(FB["base-R"]) else "less"))
# the other four books' letters, two to a page, in the order of their lean
others = [s for s in ORDER if s != FEAT]
for part, pair in (("a", others[:2]), ("b", others[2:])):
    with open(o(f"letters-{part}.tex"), "w") as f:
        f.write("\\begin{center}")
        f.write("\\par\\vspace{3mm}\n".join(f"\\fcell{{\\idir letters-{s}.png}}{{112mm}}{{{tex(short[s])}}}" for s in pair))
        f.write("\\end{center}\n")
        f.write(f"\\zcap{{The busiest junctions of {em(pair[0])} and {em(pair[1])}, from above, in right angles: every "
                f"sentence a line of standing letters, every crossing two sentences passing through each other.}}\n")
# the centre spread's captions
small, large = by_size[0], by_size[-1]
longest = max(SLUGS, key=lambda s: val(s, "words"))
with open(o("pano-cap.tex"), "w") as f:
    f.write(mac("panoCapL", f"Every walk at the same scale, one millimetre for every {1 / scale:.0f} words of walking, "
                            f"so that size compares. Left to right, smallest to largest."))
    f.write(mac("panoCapR", f"{em(small)}, {C[f'c-{small}-words']} words, against {em(large)}, "
                            f"{C[f'c-{large}-words']}." + (
                            f" {em(longest)}, the longest book at {C[f'c-{longest}-words']} words, walks a smaller field "
                            f"than {em(large)}: a walk that keeps turning back on itself stays near home."
                            if longest != large else "")))
json.dump(dict(order=ORDER, featured=FEAT, richest=RICH, instruments=PAGES, contrast=contrast, by_size=by_size,
               near=near[1:], far=far[1:], first_steps=FS, events=ev_ch, chx=chx),
          open(o("layout.json"), "w"), indent=1, default=str)
print("done", flush=True)
