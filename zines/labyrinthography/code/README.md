# Labyrinthography: code

Everything that makes the zine. Run `make` here (or `make labyrinthography` from the
repository root).

```
pip install numpy shapely pycairo pyyaml numba pillow wordfreq
apt-get install wamerican latexmk texlive-luatex   # dictionary for the vocabulary record; LuaLaTeX
make              # analyse the books, draw the figures, typeset every issue into ../issues/
make engine       # only the analysis (build/)
make issue-02     # one issue
make essay-book   # the essay book (essay-book/essay-book.pdf)
```

The first run downloads each issue's five texts from Project Gutenberg and the fonts into `cache/`, and
writes every figure and number into `build/` (both gitignored). The standing-letter renders
take several minutes per issue.

| file | what it is |
|---|---|
| `books/*.yaml` | the books (five per issue, listed in the Makefile): Gutenberg id, where the text starts and ends, chapter pattern |
| `labyrinth/` | the engine (below) |
| `tools/` | the 1-bit halftone screen (C, compiled on first use) |
| `issue-NN.tex` | an issue's pages in reading order, A5 |
| `issue-NN-A3.tex` | the print imposition: 32 A5 pages on four A3 sheets |
| `figures-NN.py` | the figures only that issue needs, drawn at printed size, into `build/issue-NN/`. From issue 02 on it also writes the layout the analysis chooses (`layout.tex`, `instruments.tex`): featured book, order of the books, order of the instrument pages and which book leads each |
| `essay-book/` | the essay book (LaTeX), and its PDF |
| `prototypes/`, `PLAN.md` | the first sketches and the original plan |

LaTeX finds the fonts by name: the Makefile sets `OSFONTDIR` to `cache/fonts`. To run
`lualatex` by hand, `export OSFONTDIR=$PWD/cache/fonts` first.

## The engine


| Module | What it does |
|---|---|
| `labyrinth/text.py` | Fetches and cleans the text, detects chapters and subtitles, splits sentences (initials such as "K." and honorifics don't end a sentence) |
| `labyrinth/sentiment.py` | AFINN-165 sentence score → turn (left / straight / right) |
| `labyrinth/walk.py` | The 2D walk (exact integer geometry) and the 3D mineshaft (left turns tilt up, right turns tilt down) |
| `labyrinth/analysis.py` | Global measures, the shuffle baseline (z-scores, empirical p), crossings, palimpsests, knots, hub, return, coil, darkest passage, corridor, chapter overlap |
| `labyrinth/draw.py` | Vector PDFs, pure black: the labelled maze (arrows white where they cross ink), knot zooms, the mineshaft |
| `labyrinth/build.py` | Runs everything for one `books/*.yaml`, writes `build/<slug>/` including `numbers.tex`, so every number in the prose is generated |
| `labyrinth/variants.py` | Turning-rule variations: quarter (90°), graded (VADER-normalised sentence valence × 90°), rolling (per word, running mean of the last 12 words) |
| `labyrinth/letters.py` | Standing letters for any path geometry, screened to 1-bit |
| `labyrinth/experiments.py` | Every rule from every view (plan, mineshaft, letters at eye level and from above) → `build/<slug>/variants/` |
| `labyrinth/vocab.py` | The vocabulary record: the dictionary (system word list, ranked by `wordfreq` commonness) as a spiral disc, common words at the centre; a book's words are black pixels |
| `labyrinth/instruments.py` | Tree rings (chapters as rings, word length as grain), the loom (the cast as woven cloth), echoes (each word's longest absence as an arch), the tide (speech inside quotation marks) |
| `labyrinth/instruments.py` (more) | Breath (clause lengths), the punctuation sky (how sentences end), the pronoun walk (I north, you south, he east, she west), the clock (times of day on a 24-hour dial), the light meter (light against dark words, screened to 1-bit) |
| `labyrinth/compare.py` | One issue's books side by side: drawings, records, rings, looms, echoes, tides and the numbers → `build/compare/` (issue 01) or `build/<--out>/` (`compare-02`) |
| `essay-book/` | `essay-book.tex`, `methods.tex` (definitions and the test), `trial.tex` (The Trial), `labyrinth.sty` (A5 page design) |


